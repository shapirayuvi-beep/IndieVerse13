"""The signature landmarks that are also the doors of their worlds: the skull (Hollowmoon), the sword in the boulder
(Ironpeak) and the lotus with its stone arch (Bloomfall). Built from the team's sketches; sizes and rules are in
design/assets/specs/signature-landmarks-assets.md and design/art/art-bible.md section 21.

Local frame, as in facades.py: x right, y away from the visitor, z up, the front faces -y. The ground is at ground(k, x, y).
Each function returns the distance from the origin to its door. Big rounded forms are sculpted as distance fields
(negative inside) and turned into one smooth skin by skin()."""
import math
import numpy as np
from panda3d.core import DynamicTextFont, GeomVertexReader, NodePath, TextFont, TextNode
from . import organic
from .data import c as hexc
from .geo import rot_x, rot_y, rot_z, vertex_normals
from .organic import LEAF, PLAIN, STONE, WOOD, Shape, made_of, mix

SINK = 0.25          # world.py sets the origin this far under the ground


def ground(k, x, y):
    """height of the walkable ground at (x, y) in the landmark's own frame"""
    return SINK + k.dip(x, y)


# ---------------------------------------------------------------- distance fields
def ellipsoid(P, c, r):
    q = (P - c) / r
    k0 = np.linalg.norm(q, axis=1); k1 = np.linalg.norm(q / r, axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def block(P, c, half, rnd):
    q = np.abs(P - c) - (np.asarray(half, float) - rnd)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - rnd


def rod(P, a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float)
    h = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(P - a - h[:, None] * (b - a), axis=1) - r


def join(a, b, k):
    """soft union"""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def carve(a, b, k):
    """a with b taken away, the rim rounded by k"""
    return -join(-a, b, k)


def waves(P, seed, freq, amount):
    r = np.random.default_rng(seed); d = np.zeros(len(P))
    for q in (1.0, 1.7, 2.9):
        a = r.normal(size=3); a /= np.linalg.norm(a)
        d += np.sin(P @ a * q * freq + r.uniform(0, 6.28)) / q
    return d * amount


def _grad(f, V, e=0.05):
    n = np.stack([f(V + np.eye(3)[i] * e) - f(V - np.eye(3)[i] * e) for i in range(3)], axis=1)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]


def skin(f, lo, hi, step):
    """the surface f = 0 inside the box lo..hi as (V, F, N): one point per grid cell the surface passes through"""
    lo = np.asarray(lo, float); n = np.ceil((np.asarray(hi, float) - lo) / step).astype(int) + 1
    G = np.stack(np.meshgrid(*[np.arange(m) for m in n], indexing='ij'), axis=-1)
    S = f(G.reshape(-1, 3) * step + lo).reshape(n)
    cells = n - 1; total = int(cells.prod())
    acc = np.zeros((total, 3)); cnt = np.zeros(total); quads = []
    for ax in range(3):
        u, w = np.eye(3, dtype=int)[(ax + 1) % 3], np.eye(3, dtype=int)[(ax + 2) % 3]
        s0, s1 = np.moveaxis(S, ax, 0)[:-1], np.moveaxis(S, ax, 0)[1:]
        hit = np.moveaxis((s0 < 0) != (s1 < 0), 0, ax)
        idx = np.argwhere(hit)
        a = S[tuple(idx.T)]; b = S[tuple((idx + np.eye(3, dtype=int)[ax]).T)]
        pt = idx + np.eye(3)[ax] * (a / (a - b))[:, None]
        ids, good = [], np.ones(len(idx), bool)
        for du, dw in ((1, 1), (0, 1), (0, 0), (1, 0)):
            q = idx - du * u - dw * w
            ok = ((q >= 0) & (q < cells)).all(axis=1); good &= ok
            i = np.ravel_multi_index(np.where(ok[:, None], q, 0).T, cells)
            np.add.at(acc, i[ok], pt[ok]); np.add.at(cnt, i[ok], 1)
            ids.append(i)
        Q = np.stack(ids, 1); flip = a >= 0
        Q[flip] = Q[flip][:, ::-1]
        quads.append(Q[good])
    Q = np.concatenate(quads); use = np.unique(Q); re = np.zeros(total, int); re[use] = np.arange(len(use))
    V = acc[use] / cnt[use][:, None] * step + lo; Q = re[Q]
    for _ in range(2):
        V = V - _grad(f, V) * np.clip(f(V), -step * 0.5, step * 0.5)[:, None]
    return V, np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), _grad(f, V)


def hollows(f, V, N, reach=(0.4, 1.0, 2.4), F=None):
    """painted shade: 0 in the open, toward 1 deep in a hollow"""
    o = np.zeros(len(V))
    for d in reach:
        o += np.clip((d - f(V + N * d)) / d, 0, 1.4)
    if F is not None:                   # spread over the neighbours, so the edge of a shade is soft
        E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = np.maximum(np.bincount(E[:, 0], minlength=len(V)), 1)
        for _ in range(3):
            o = o * 0.4 + 0.6 * np.bincount(E[:, 0], o[E[:, 1]], len(V)) / n
    return np.clip(o / len(reach), 0, 1)


def on_skin(f, p, toward=(0, 1, 0), reach=12.0):
    """walk from p along `toward` to the first point of the surface; returns (point, normal)"""
    p = np.asarray(p, float); t = np.asarray(toward, float); q = p.copy()
    for _ in range(60):
        d = float(f(q[None])[0])
        if abs(d) < 0.01 or np.linalg.norm(q - p) > reach:
            break
        q = q + t * d * 0.8
    return q, _grad(f, q[None])[0]


def facing(n):
    """a frame whose -y looks along n and whose z stays as upright as it can"""
    y = -np.asarray(n, float); x = np.cross(y, [0, 0, 1.0]); x /= np.linalg.norm(x)
    return np.stack([x, y, np.cross(x, y)], axis=1)


def vein(k, f, pts, r, col, glow=False, lift=0.0):
    """a thin line drawn on a sculpted surface: pts are (x, z) seen from the front"""
    P = []
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        for t in (0, 0.34, 0.67):
            P.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t))
    P.append(pts[-1])
    Q = []
    for x, z in P:
        q, n = on_skin(f, (x, -11, z)); Q.append(q + n * lift)
    m = len(Q)
    k.shape(organic.tube(Q, [r * (0.35 + 0.65 * math.sin(math.pi * (0.15 + 0.8 * i / (m - 1)))) for i in range(m)], col, n=5, bands=0, foot=1, mat=PLAIN), glow=glow)


# ---------------------------------------------------------------- letters
_FONT, _GLYPH = {}, {}


def glyph(font_path, ch):
    """one solid letter with capitals 1 high, standing on z = 0 with its left side at x = 0: (V, F, width)"""
    if (font_path, ch) in _GLYPH:
        return _GLYPH[font_path, ch]
    if font_path not in _FONT:
        fo = DynamicTextFont(font_path); fo.setRenderMode(TextFont.RM_solid); _FONT[font_path] = fo

    def read(c):
        tn = TextNode('glyph'); tn.setFont(_FONT[font_path]); tn.setText(c)
        root = NodePath('g'); root.attachNewNode(tn.generate()); V, F = [], []
        for gn in root.findAllMatches('**/+GeomNode'):
            T = gn.getMat(root)
            for i in range(gn.node().getNumGeoms()):
                ge = gn.node().getGeom(i).decompose(); rd = GeomVertexReader(ge.getVertexData(), 'vertex'); o = len(V)
                while not rd.isAtEnd():
                    q = T.xformPoint(rd.getData3()); V.append((q.x, q.y, q.z))
                for j in range(ge.getNumPrimitives()):
                    pr = ge.getPrimitive(j)
                    F += [[o + pr.getVertex(t + e) for e in range(3)] for t in range(0, pr.getNumVertices(), 3)]
        return np.array(V, float), np.array(F, int)
    if (font_path, 0) not in _GLYPH:
        _GLYPH[font_path, 0] = float(np.ptp(read('H')[0][:, 2]))
    V, F = read(ch); V = V / _GLYPH[font_path, 0]
    V[:, 0] -= V[:, 0].min(); V[:, 1] -= (V[:, 1].min() + V[:, 1].max()) / 2
    if ch not in 'QJ,':
        V[:, 2] -= V[:, 2].min()
    _GLYPH[font_path, ch] = (V, F, float(V[:, 0].max()))
    return _GLYPH[font_path, ch]


def words(k, text, x, y, z, h, col, depth=0.14, glow=False, R=None, special=None, gap=0.17):
    """a line of solid letters h high, centred on x, its feet at z. special: {letter: (width, function(kit, h))} draws
    something else in the place of a letter"""
    special = special or {}
    parts, w = [], 0.0
    for ch in text:
        if ch == ' ':
            w += 0.5; continue
        parts.append((ch, w)); w += (special[ch][0] if ch in special else glyph(k.font_path, ch)[2]) + gap
    w -= gap
    s = k.sub(x, y, z, R)
    for ch, at in parts:
        if ch in special:
            special[ch][1](s.sub((at + special[ch][0] / 2 - w / 2) * h, 0, h / 2), h); continue
        V, F, _ = glyph(k.font_path, ch)
        d = depth / max(1e-6, np.ptp(V[:, 1]))
        P = V[F].reshape(-1, 3) * (h, d, h) + ((at - w / 2) * h, 0, 0); T = np.arange(len(P)).reshape(-1, 3)
        n = np.repeat(np.cross(P[1::3] - P[::3], P[2::3] - P[::3]), 3, axis=0)
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        tone = np.where(np.abs(n[:, 1]) > 0.7, 1.0, 0.62)[:, None]
        s.shape(Shape(P, T, n, np.clip(np.asarray(col, float) * tone, 0, 1)), glow=glow)
    return w * h


# ---------------------------------------------------------------- shared pieces
def lit_arch(k, y, w, h, inner, outer, rows=9, cols=10):
    """a glowing round-topped opening: bright low in the middle, deeper toward the frame, so it reads as a lit room"""
    V, C = [], []
    r = w / 2
    for i in range(rows + 1):
        z = h * i / rows
        half = r if z < h - r else math.sqrt(max(1e-4, r * r - (z - (h - r)) ** 2))
        for j in range(cols + 1):
            x = half * (2 * j / cols - 1)
            t = np.clip(math.hypot(x / r, (z - h * 0.3) / (h * 0.72)), 0, 1) ** 1.4
            V.append((x, y, z)); C.append(mix(inner, outer, t))
    F = []
    for i in range(rows):
        for j in range(cols):
            a = i * (cols + 1) + j
            F += [(a, a + 1, a + cols + 2), (a, a + cols + 2, a + cols + 1)]
    V = np.array(V); k.shape(Shape(V, np.array(F), np.tile([0, -1.0, 0], (len(V), 1)), np.array(C)), glow=True)


def frame_arch(k, y, w, h, t, depth, col, n=11, seed=0):
    """rough stones around a round-topped opening w by h"""
    r = w / 2 + t / 2; rng = np.random.default_rng(seed)
    legs = max(2, int(round((h - w / 2) / (t * 1.5))))
    for s in (-1, 1):
        for i in range(legs):
            sz = (h - w / 2) / legs
            k.shape(organic.boulder(col, seed=seed + i * 2 + (s > 0), f=2, cuts=2, lump=0.06, boxy=0.85, size=(t * 0.62, depth / 2, sz * 0.56)), s * r, y, sz * (i + 0.5))
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        k.shape(organic.boulder(col, seed=seed + 40 + i, f=2, cuts=2, lump=0.06, boxy=0.85, size=(t * 0.62 * rng.uniform(0.95, 1.2), depth / 2, r * math.pi / n * 0.58)),
                r * math.cos(a), y, h - w / 2 + r * math.sin(a), R=rot_y(-a))


def leaves_of_door(k, y, w, h, cols, iron):
    """two plank doors standing open, one on each side of an opening"""
    for s in (-1, 1):
        d = k.sub(s * (w / 2 - 0.02), y, 0, rot_z(s * 1.15 if s > 0 else -1.15 + math.pi))
        for i in range(4):
            hh = h - w / 2 + math.sqrt(max(0, (w / 2) ** 2 - (w / 2 - (i + 0.5) * w / 8) ** 2)) - 0.1
            d.shape(made_of(organic.slab(w / 8 - 0.02, 0.12, hh, cols[i % len(cols)], bevel=0.03), WOOD), -s * 0 + (i + 0.5) * w / 8, 0, 0.02)
        for z in (0.6, h - w / 2 - 0.2):
            d.slab(w / 4, 0, z, w / 2, 0.18, 0.14, iron, bevel=0.03)


def board(k, w, h, wood, z=1.0, lean=0.0):
    """a wooden sign board on two posts, standing on the local ground; returns the kit of its face"""
    for s in (-1, 1):
        k.shape(organic.tube([(s * w * 0.38, 0.12, -1.0), (s * w * 0.38 + 0.03, 0.12, 1.0), (s * w * 0.38 - 0.02, 0.12, z + h + 0.25)], [0.17, 0.14, 0.12], mix(wood, (0, 0, 0), 0.3), n=8))
    f = k.sub(0, 0, z, rot_y(lean)); n = max(2, int(round(h / 0.55)))
    for i in range(n):
        d = 0.1 * math.sin(i * 2.7)
        f.shape(made_of(organic.slab(w + d, 0.16, h / n - 0.03, np.multiply(wood, 0.92 + 0.12 * (i % 2)), bevel=0.04), WOOD), d / 2, 0, h * i / n)
    return f


def lamp(k, x, y, z, col, s=1.0):
    k.lantern(x, y, z, col=col, metal=(0.12, 0.1, 0.1), s=s)


# ================================================================ Hollowmoon: the sleeping stone skull
TILT = rot_x(math.radians(8.0))           # the head leans back


def _skull(P):
    """the whole head in the landmark's frame"""
    Q = (P - (0, 1.0, 0)) @ TILT + (0, 1.0, 0)        # into the upright head
    X = np.abs(Q[:, 0]); M = np.column_stack([X, Q[:, 1:]])      # both halves are the same
    d = ellipsoid(Q, (0, 1.9, 7.9), (7.7, 7.2, 5.3))                                # cranium
    d = join(d, ellipsoid(Q, (0, 2.4, 1.4), (5.9, 5.2, 6.6)), 1.8)                   # the back of the head, sunk in the ground
    d = join(d, block(M, (0, -1.6, 3.2), (4.5, 3.7, 4.6), 1.9), 1.3)                 # face down to the upper jaw
    d = join(d, rod(M, (0.4, -4.75, 8.35), (3.0, -4.6, 8.8), 0.75), 1.0)            # brow
    d = join(d, rod(M, (3.0, -4.6, 8.8), (5.5, -2.9, 6.6), 0.75), 1.0)
    d = join(d, ellipsoid(M, (4.7, -2.7, 5.0), (3.0, 2.4, 1.5)), 1.3)               # cheekbones stick out at the sides
    d = join(d, rod(M, (6.9, -1.9, 5.2), (6.6, 1.8, 6.2), 0.7), 1.0)
    d = carve(d, ellipsoid(M, (7.9, 0.2, 7.9), (1.5, 3.2, 1.9)), 0.9)                # temples
    d = carve(d, ellipsoid(M, (6.0, -3.6, 1.9), (1.7, 2.6, 1.9)), 1.1)               # hollow cheeks under the bone
    d = carve(d, ellipsoid(M, (2.4, -5.6, 6.85), (1.72, 3.3, 1.62)), 0.3)         # eyes
    d = carve(d, rod(M, (0.05, -5.4, 6.25), (0.55, -5.2, 5.15), 0.58), 0.15)         # nose
    d = d + waves(P, 4, 0.8, 0.09) + waves(P, 9, 2.1, 0.035)                         # weather
    # the mouth: a wide low arch through the front, straight in the landmark's own frame so the way in is level
    hw = np.sqrt((np.abs(P[:, 0]) / 3.5) ** 2 + (np.maximum(P[:, 2] - 1.0, 0) / 3.05) ** 2)
    m = np.maximum((hw - 1) * 3.0, P[:, 1] + 3.0)
    return carve(d, m, 0.3)


def _tombstone(P):
    top = np.hypot(np.maximum(np.abs(P[:, 0]) - 0.9, 0), np.maximum(P[:, 2] - 2.3, 0)) - 1.75   # round shoulders
    d = np.where(P[:, 2] > 2.3, top, np.abs(P[:, 0]) - 2.65)
    e = np.stack([d + 0.2, np.abs(P[:, 1]) - 0.42], 1)
    d = np.linalg.norm(np.maximum(e, 0), axis=1) + np.minimum(e.max(axis=1), 0) - 0.2
    d = carve(d, ellipsoid(P, (2.75, -0.3, 3.0), (0.55, 0.8, 0.5)), 0.2)             # a chip out of one shoulder
    return d + waves(P, 21, 1.6, 0.03)


def bat(k, h):
    """a small friendly bat, wings out, in the place of a letter O"""
    dark = (0.16, 0.11, 0.2)
    k.shape(organic.boulder(dark, seed=1, f=3, cuts=0, lump=0.02, size=(0.2 * h, 0.12 * h, 0.27 * h), foot=0.9), 0, -0.1, 0)
    k.shape(organic.boulder((0.24, 0.17, 0.29), seed=2, f=3, cuts=0, lump=0.02, size=(0.19 * h, 0.14 * h, 0.17 * h), foot=0.9), 0, -0.12, 0.27 * h)
    for s in (-1, 1):
        k.cone(s * 0.12 * h, -0.12, 0.38 * h, 0.07 * h, 0.17 * h, dark, n=8)
        k.ball(s * 0.07 * h, -0.12 - 0.13 * h, 0.29 * h, 0.035 * h, (0.8, 1.0, 0.6), glow=True)
        e = [(0.1, 0.12), (0.34, 0.38), (0.62, 0.3), (0.7, 0.02), (0.56, -0.08), (0.46, -0.2), (0.34, -0.1), (0.24, -0.24), (0.1, -0.12)]
        V = np.array([(s * x * h, -0.09 - 0.05 * math.sin(x * 4), z * h) for x, z in e]); n = len(V)
        F = np.array([(0, j, j + 1) for j in range(1, n - 1)])
        for yy, ny in ((0, -1.0), (0.03, 1.0)):
            k.shape(Shape(V + (0, yy, 0), F if (s < 0) == (ny < 0) else F[:, ::-1], np.tile([0, ny, 0.0], (n, 1)), np.tile(np.multiply(dark, 1.5), (n, 1))))


def creature(k):
    """the grinning furry friend from the horror sketch: only its head and two paws show over a grave"""
    fur, light = (0.36, 0.3, 0.42), (0.52, 0.45, 0.58)
    q = [(0, 0, 0.55, 0.62, 0.95), (0, 0.05, -0.1, 0.66, 1.0), (-0.42, 0, 0.95, 0.24, 1.0), (0.42, 0, 0.95, 0.24, 1.0)]
    k.shape(organic.crown(q, fur, 3, f=5, top=light, rough=0.07))
    for s in (-1, 1):
        k.ball(s * 0.23, -0.5, 0.75, 0.19, (0.94, 0.93, 0.8), level=2)
        k.ball(s * 0.21, -0.67, 0.75, 0.07, (0.08, 0.07, 0.1))
        k.cone(s * 0.45, 0, 1.08, 0.13, 0.28, light, n=8, R=rot_y(s * 0.4))
        for j in range(3):
            k.ball(s * 0.55 + (j - 1) * 0.12, -0.55, 0.1, 0.09, light)
    n = 9                                                  # a wide grin: dark, with small round teeth
    a = np.linspace(-1, 1, n)
    V = np.array([(x * 0.38, -0.62 + 0.14 * x * x, 0.45 + 0.1 * x * x) for x in a] + [(x * 0.38, -0.64 + 0.16 * x * x, 0.45 + 0.1 * x * x - 0.2 * (1 - x * x)) for x in a])
    F = np.array([f for i in range(n - 1) for f in ((i, i + n, i + n + 1), (i, i + n + 1, i + 1))])
    k.shape(Shape(V, F, np.tile([0, -1.0, 0], (2 * n, 1)), np.tile((0.14, 0.06, 0.12), (2 * n, 1))))
    for x in (-0.24, -0.12, 0.0, 0.12, 0.24):
        k.ball(x, -0.65 + 0.9 * x * x, 0.43 + 0.7 * x * x, 0.05, (0.95, 0.93, 0.84), squash=1.2)


def skull(k):
    """Hollowmoon: a half-buried stone skull; you walk in through its mouth"""
    k.smooth = True
    stone, crack, moss = np.array(hexc('#6f7a72')), hexc('#363640'), np.array(hexc('#4a6250'))
    V, F, N = skin(_skull, (-9.6, -7.6, -2.6), (9.6, 10.2, 14.4), 0.33)
    o = hollows(_skull, V, N, F=F)
    tone = (1.12 - 0.86 * o) * (0.8 + 0.2 * np.clip(V[:, 2] / 6, 0, 1)) * (1 + 0.6 * waves(V, 31, 1.3, 0.1))
    C = np.clip(stone * 1.08 * tone[:, None], 0, 1)
    m = np.clip((N[:, 2] - 0.42 + waves(V, 12, 1.1, 0.16)) * 3.2, 0, 1) * np.clip((V[:, 2] - 6.5) / 3, 0, 1) * 0.85
    foot = np.clip((2.2 + waves(V, 17, 1.4, 0.6) - (V[:, 2] - k.dip(V[:, 0], V[:, 1]))) / 1.6, 0, 1) * 0.55 * (np.abs(V[:, 0]) > 3.7)
    m = np.maximum(m, foot)[:, None]
    C = C * (1 - m) + moss * 1.12 * (0.75 + 0.35 * tone[:, None]) * m
    k.shape(made_of(Shape(V, F, N, np.clip(C, 0, 1)), STONE))
    # cracks over the brow and down one cheek
    for pts in ([(-1.2, 9.3), (-1.9, 10.0), (-1.7, 10.8), (-2.6, 11.7)], [(-1.9, 10.0), (-2.9, 10.3), (-3.6, 11.0)],
                [(4.3, 8.9), (4.6, 9.9), (4.0, 10.6), (4.5, 11.5)], [(3.6, 4.6), (3.3, 3.9), (3.9, 3.2), (3.8, 2.2)]):
        vein(k, _skull, pts, 0.09, np.multiply(crack, 0.62))
    # upper teeth: long ones only at the sides, nothing low over the path
    tooth = np.array([0.62, 0.65, 0.56])
    for x, low, w in ((0.5, 3.45, 0.47), (1.45, 3.42, 0.46), (2.33, 2.75, 0.42), (3.05, 1.95, 0.38)):
        for s in (-1, 1):
            top = 4.45 - 0.1 * x * x
            k.shape(organic.boulder(tooth * (0.92 + 0.08 * math.sin(x * 9 + s)), seed=int(x * 10) + (s > 0), f=3, cuts=2, lump=0.05, boxy=0.7,
                                    size=(w, 0.42, (top - low) / 2), foot=0.8), s * x, -4.95 + 0.07 * x * x, (top + low) / 2)
    # deep in the eyes: soft green discs with a brighter middle
    for s in (-1, 1):
        q, _ = on_skin(_skull, (s * 2.4, -9, 6.95))
        n = 20; a = np.arange(n) / n * math.tau
        rings = ((0.0, (0.92, 1.0, 0.78)), (0.34, hexc('#c8eca4')), (0.7, (0.4, 0.62, 0.32)), (1.0, (0.13, 0.22, 0.14)))
        V = np.concatenate([np.stack([np.cos(a) * r, np.full(n, 0.1 * r * r), np.sin(a) * r], 1) for r, _ in rings])
        F = np.array([f for i in range(3) for j in range(n) for f in ((i * n + j, i * n + n + j, i * n + n + (j + 1) % n), (i * n + j, i * n + n + (j + 1) % n, i * n + (j + 1) % n))])
        F = F if np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]])[1] < 0 else F[:, ::-1]
        k.shape(Shape(V, F, np.tile([0, -1.0, 0], (4 * n, 1)), np.concatenate([np.tile(c, (n, 1)) for _, c in rings])), s * 2.4, q[1] - 0.8, 7.2, glow=True)
    # carved star in a plain ring on the brow
    q, n = on_skin(_skull, (0, -11, 9.95)); Rf = facing(n)
    b = k.sub(*(q + n * 0.02), Rf)
    b.ring(0, 0, 0, 0.98, 0.12, stone * 0.62, n=28, m=6, R=rot_x(math.pi / 2))
    b.star(0, 0, 0, 0.72, stone * 1.32, depth=0.16)
    # the room behind the teeth: dark walls, a lit door, two lanterns
    y = -3.1
    k.box(0, y + 0.35, -1.2, 7.6, 0.4, 6.0, (0.07, 0.06, 0.08))
    lit_arch(k.sub(0, y, 0.1), 0, 2.6, 3.5, (1.0, 0.78, 0.42), (0.62, 0.28, 0.08))
    frame_arch(k.sub(0, y - 0.1, 0.1), 0, 2.6, 3.5, 0.5, 0.7, stone * 0.8, seed=5)
    leaves_of_door(k.sub(0, y - 0.35, 0.15), 0, 2.6, 3.4, [(0.3, 0.2, 0.15), (0.25, 0.17, 0.13)], (0.14, 0.13, 0.15))
    for s in (-1, 1):
        k.cyl(s * 2.45, -4.7, 3.0, 0.03, 0.8, (0.1, 0.09, 0.1), n=5)
        lamp(k, s * 2.45, -4.7, 2.35, (1.0, 0.68, 0.3), 1.35)
    # tombstone on the crown, on a mossy ledge
    q, n = on_skin(_skull, (0, -0.8, 18), (0, 0, -1))
    for i, (x, y, r, h) in enumerate(((-2.5, -1.2, 0.8, 0.42), (1.9, -1.7, 1.0, 0.4), (2.6, -0.6, 0.6, 0.5), (-1.0, 0.0, 1.1, 0.4))):
        top, _ = on_skin(_skull, (x, y, 18), (0, 0, -1))      # tufts of moss and earth around its foot, no even brim
        k.shape(organic.boulder(moss * (0.95 + 0.1 * (i % 3)), seed=i + 7, f=3, cuts=0, lump=0.16, size=(r, r * 0.8, h)), x, y, top[2] - 0.05)
    t = k.sub(0, -1.1, q[2] - 0.25, rot_y(math.radians(-6)) @ rot_x(-math.radians(6)))
    V, F, N = skin(_tombstone, (-3.6, -1.5, -0.9), (3.6, 1.5, 4.6), 0.21)
    o = hollows(_tombstone, V, N, (0.3, 0.8))
    tone = (1.1 - 0.6 * o) * (0.82 + 0.05 * V[:, 2]) * (1 + waves(V, 5, 2.0, 0.05))
    mm = (np.clip((N[:, 2] - 0.4) * 2 + waves(V, 3, 2, 0.3), 0, 1) * 0.7)[:, None]
    t.shape(made_of(Shape(V, F, N, np.clip(np.array([0.6, 0.6, 0.56]) * tone[:, None] * (1 - mm) + moss * 1.1 * mm, 0, 1)), STONE))
    letter = (0.56, 0.78, 0.44)
    words(t, '1865', 0, -0.68, 2.6, 1.0, letter, 0.1, glow=True)
    words(t, 'ENTER', 0, -0.68, 1.3, 0.9, letter, 0.1, glow=True)
    # the sign on the left of the path, with bats for the letter O
    s = k.sub(-8.6, -6.1, ground(k, -8.6, -6.1), rot_z(-0.5))
    f = board(s, 5.4, 2.0, (0.4, 0.3, 0.22), z=1.0, lean=0.03)
    cream = (0.86, 0.82, 0.66)
    words(f, 'HORROR', 0, -0.14, 1.08, 0.66, cream, special={'O': (1.25, bat)})
    words(f, 'WORLD', 0, -0.14, 0.2, 0.62, cream)
    # a few crooked graves, and somebody behind one of them
    from . import models
    for x, y, a, z in ((8.6, -5.4, 0.3, 1.5), (10.4, -3.0, -0.3, 1.25), (-10.8, -2.2, 0.2, 1.3), (-9.6, 2.8, 0.5, 1.2)):
        g = k.sub(x, y, ground(k, x, y), rot_z(a) @ rot_y(0.1 * math.sin(x)))
        models.grave(k.b, g.M, g.o, np.random.default_rng(int(x * 10) % 97), z, tuple(stone * 0.95))
    creature(k.sub(8.75, -4.75, ground(k, 8.75, -4.75) + 1.15, rot_z(0.45)))
    return 4.6


# ================================================================ Ironpeak: the sword in the boulder
def _rock(P):
    d = ellipsoid(P, (0, 0.8, 2.6), (7.4, 8.4, 6.4))
    d = join(d, ellipsoid(P, (-4.9, 1.4, 1.8), (3.7, 4.8, 5.0)), 0.5)
    d = join(d, ellipsoid(P, (5.1, 1.9, 1.4), (3.6, 4.6, 4.5)), 0.45)
    d = join(d, ellipsoid(P, (1.8, 4.5, 2.0), (5.0, 4.4, 4.9)), 0.5)
    for n, h in (((-0.8, -0.3, 0.52), 7.6), ((0.8, -0.2, 0.56), 8.0), ((0.2, 0.75, 0.62), 8.2), ((-0.25, 0.1, 0.96), 8.3)):   # worn planes
        n = np.array(n) / np.linalg.norm(n); d = -join(-d, -(P @ n - h), 0.35)
    d = -join(-d, -((P @ np.array([0, -0.985, 0.17])) - 6.15), 0.3)                                     # the flat front that carries the words
    d = d + waves(P, 6, 0.9, 0.12) * np.clip((np.abs(P[:, 0]) - 3.4) / 2 + (P[:, 1] + 3) / 3, 0.12, 1) + waves(P, 8, 2.4, 0.03)
    for a, b, r in (((0.7, -2.5, 9.6), (3.6, -5.6, 7.0), 0.3), ((3.6, -5.6, 7.0), (6.4, -5.0, 3.2), 0.24), ((-0.8, -2.5, 9.6), (-4.0, -5.4, 7.2), 0.3),
                    ((-4.0, -5.4, 7.2), (-5.2, -5.4, 3.0), 0.25)):          # cracks running from the blade
        d = carve(d, rod(P, a, b, r), 0.12)
    # the cleft: wide enough to walk in, leaning shut toward the top
    x = P[:, 0] - 0.12 * np.sin(P[:, 2] * 1.9); z = P[:, 2]
    half = np.where(z < 2.2, 1.45, 1.45 * np.clip(1 - (z - 2.2) / 2.25, 0, 1) ** 0.62 - np.maximum(z - 4.3, 0))
    return carve(d, np.maximum((np.abs(x) - half) * 0.8, P[:, 1] + 3.4), 0.3)


def _facets(rows, cols, y0=0.0):
    """long flat strips between neighbouring columns of points: rows (m, c, 3), one colour (m, 3) or (3,) per strip"""
    rows = np.asarray(rows, float); m, c = rows.shape[:2]; out = []
    for j in range(c - 1):
        V = np.concatenate([rows[:, j], rows[:, j + 1]]); i = np.arange(m - 1)
        F = np.concatenate([np.stack([i, i + m, i + m + 1], 1), np.stack([i, i + m + 1, i + 1], 1)])
        N = vertex_normals(V, F)
        cc = np.broadcast_to(np.asarray(cols[j], float), (m, 3)); out.append(Shape(V, F, N, np.clip(np.concatenate([cc, cc]), 0, 1)))
    return organic.merge(out)


def _horn(k, pts, r, col, tip=None, flat=0.5, n=8):
    """a curved, pointed bar lying in the sword's plane, on both sides"""
    m = len(pts); rad = [r * (1 - (i / (m - 1)) ** 1.3 * 0.96) for i in range(m)]
    for s in (-1, 1):
        t = organic.tube([(s * x, 0, z) for x, z in pts], rad, (1, 1, 1), n=n, bands=0.05, foot=0.72, squash=flat, fine=4, mat=PLAIN)
        u = np.linspace(0, 1, len(t.V))[:, None]
        t.C[:, :3] = np.clip(t.C[:, :3] * (np.asarray(col) * (1 - u) + np.asarray(col if tip is None else tip) * u), 0, 1)
        k.shape(t)


def pennant(k, h, col, trim, mark):
    """a cloth banner on a pole: curved both ways, with a real edge, and a small gold sword on it"""
    k.shape(organic.tube([(0, 0, -1.2), (0, 0, h * 0.5), (0, 0, h)], [0.13, 0.1, 0.08], (0.24, 0.16, 0.14), n=8))
    k.shape(organic.tube([(-0.62, 0, h - 0.25), (0, 0, h - 0.2), (0.62, 0, h - 0.25)], [0.06, 0.06, 0.06], (0.24, 0.16, 0.14), n=6))
    k.gem(0, 0, h + 0.12, 0.14, 0.4, mark)
    m, c = 9, 6; u = np.linspace(-1, 1, c); t = np.linspace(0, 1, m)
    T, U = np.meshgrid(t, u, indexing='ij'); L = h * 0.56
    X = U * 0.5; Z = h - 0.27 - T * L + 0.35 * np.abs(U) * T ** 6 * -1 + 0.0
    Y = -0.1 - 0.13 * np.sin(T * 5.0 + U * 1.2) * T - 0.05 * np.cos(U * 3)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(m - 1), np.arange(c - 1), indexing='ij'); a = (i * c + j).ravel()
    F = np.concatenate([np.stack([a, a + c, a + c + 1], 1), np.stack([a, a + c + 1, a + 1], 1)]); N = vertex_normals(V, F)
    C = np.where(((np.abs(U) > 0.75) | (T > 0.93)).ravel()[:, None], np.asarray(trim, float), np.asarray(col, float)) * (0.82 + 0.25 * np.sin(T * 5 + U * 1.2 + 1).ravel() ** 2)[:, None]
    k.shape(Shape(V, F, N, np.clip(C, 0, 1))); k.shape(Shape(V + (0, 0.04, 0), F[:, ::-1], -N, np.clip(C * 0.85, 0, 1)))
    z = h * 0.68
    # a broad leaf-shaped blade with a guard of two raised horns: a sword, and never a cross
    P = np.array([(0, 0, -0.62), (0.17, 0, -0.18), (0.11, 0, 0.2), (0.36, 0, 0.5), (0.1, 0, 0.36), (0.07, 0, 0.62), (0, 0, 0.7), (-0.07, 0, 0.62), (-0.1, 0, 0.36), (-0.36, 0, 0.5), (-0.11, 0, 0.2), (-0.17, 0, -0.18)])
    T = np.array([(0, 1, 11), (1, 2, 10), (1, 10, 11), (2, 3, 4), (2, 4, 8), (2, 8, 10), (8, 9, 10), (4, 5, 7), (4, 7, 8), (5, 6, 7)])
    k.shape(Shape(P, T, np.tile([0, -1.0, 0], (12, 1)), np.tile(mark, (12, 1))), 0, -0.29, z)


def sword(k):
    """Ironpeak: a giant's sword in a cracked boulder; the door is the cleft under the blade"""
    k.smooth = True
    lo, hi, dark = np.array(hexc('#7e3a2e')), np.array(hexc('#b26446')), np.array(hexc('#4a302c'))
    V, F, N = skin(_rock, (-9.4, -7.6, -2.6), (9.4, 9.6, 9.9), 0.34)
    o = hollows(_rock, V, N, F=F)
    band = 0.5 + 0.5 * np.sin(V[:, 2] * 2.3 + waves(V, 3, 0.6, 1.1))                 # worn layers
    t = np.clip(0.25 + 0.45 * band + 0.4 * np.clip(N[:, 2], 0, 1), 0, 1)[:, None]
    C = (lo * (1 - t) + hi * t) * (1.12 - 0.9 * o)[:, None]
    # the rock is cut back a little darker where the words stand, so they can be read in full sun
    cut = np.clip((4.5 - np.abs(V[:, 0])) / 0.7, 0, 1) * np.clip((V[:, 2] - 4.7) / 0.5, 0, 1) * np.clip((7.1 - V[:, 2]) / 0.6, 0, 1) * (V[:, 1] < -3.5)
    C = C * (1 - 0.72 * cut[:, None]) + dark * 0.28 * cut[:, None]
    k.shape(made_of(Shape(V, F, N, np.clip(C, 0, 1)), STONE))
    # the door in the cleft
    y = -3.5
    k.box(0, y + 0.4, -1.2, 4.0, 0.4, 6.2, (0.09, 0.04, 0.03))
    lit_arch(k.sub(0, y, 0.1), 0, 2.6, 3.6, (1.0, 0.76, 0.36), (0.66, 0.24, 0.06))
    leaves_of_door(k.sub(0, y - 0.15, 0.15), 0, 2.5, 3.4, [(0.34, 0.2, 0.15), (0.28, 0.16, 0.12)], (0.2, 0.18, 0.2))
    # lintel and words
    for pts in ([(-0.6, 8.4), (-1.6, 7.3), (-3.4, 7.0), (-4.4, 5.6), (-4.1, 4.2)], [(0.8, 8.3), (2.0, 7.3), (4.2, 6.9), (4.9, 5.2), (4.4, 3.7), (4.9, 2.2)],
                [(-4.4, 5.6), (-5.8, 4.6), (-5.7, 3.0)]):
        vein(k, _rock, pts, 0.13, dark * 0.6)
    slope = rot_x(-math.atan2(0.17, 0.985))
    yf = lambda z: -(6.15 - 0.17 * z) / 0.985
    k.shape(made_of(organic.slab(4.7, 0.5, 0.95, dark * 0.95, bevel=0.14, edge=1.2), STONE), 0, yf(4.55) - 0.18, 4.08, R=slope)
    cream = np.array([1.0, 0.93, 0.78])
    words(k, 'ENTER', 0, yf(4.55) - 0.46, 4.25, 0.62, cream * 0.95, 0.14, R=slope)
    words(k, 'PVP WORLD', 0, yf(5.45) - 0.02, 5.4, 0.92, cream * 0.95, 0.26, R=slope)
    # ---- the sword, leaning a little, in its own metal
    metal = k.sub(0, 0.6, 8.2, rot_y(math.radians(4.0)) @ rot_x(math.radians(-1.5))); metal.b = k.metal
    blade, edge = np.array(hexc('#4c4a55')), np.array(hexc('#a9a3a8'))
    brass, wine = np.array(hexc('#c8a04a')), np.array(hexc('#6e2438'))
    z = np.array([-2.0, 0.5, 2.6, 4.4, 6.2, 8.0, 9.8]); w = np.array([0.7, 1.0, 1.35, 1.55, 1.75, 1.95, 2.05])
    th = np.array([0.35, 0.5, 0.56, 0.6, 0.62, 0.64, 0.64])
    heat = np.clip(1 - (z + 2) / 5, 0, 1)[:, None]
    c_blade = blade * (1 - heat * 0.5) + np.array([0.5, 0.2, 0.12]) * heat * 0.5
    for s in (-1, 1):
        xs = np.array([-1, -0.74, -0.16, 0.16, 0.74, 1]) * (1 if s < 0 else -1); ys = np.array([0, 0.5, 0.78, 0.78, 0.5, 0])
        rows = np.stack([np.stack([w[i] * xs, s * th[i] * ys, np.full(6, z[i])], 1) for i in range(len(z))])
        metal.shape(_facets(rows, [edge, c_blade, c_blade * 1.35, c_blade * 0.92, edge * 0.95]))
    ember = lambda t: tuple(mix((1.0, 0.55, 0.2), (0.62, 0.2, 0.08), t))
    for s in (-1, 1):                                        # an ember line down the spine, brighter near the rock
        for i in range(7):
            z0 = 0.2 + i * 1.25
            metal.box(0, s * 0.51 if i > 0 else s * 0.42, z0, 0.15 - i * 0.012, 0.05, 1.25, ember(i / 6), glow=True)
    for z0, w0, sc in ((3.3, 1.35, 0.85), (5.2, 1.55, 1.0), (7.1, 1.75, 1.15)):                  # flame barbs
        _horn(metal, [(w0 * 0.5, z0 - 0.5), (w0 + 0.35 * sc, z0 - 0.15), (w0 + 0.95 * sc, z0 + 0.55), (w0 + 0.75 * sc, z0 + 1.5 * sc)], 0.42 * sc, blade * 1.15, edge)
        for s in (-1, 1):
            metal.shape(organic.tube([(s * (w0 * 0.7), -0.42, z0 - 0.4), (s * (w0 + 0.3 * sc), -0.3, z0 - 0.05), (s * (w0 + 0.72 * sc), -0.2, z0 + 0.55)], [0.07, 0.06, 0.02], ember(0.5 + z0 / 18), n=5, fine=3, bands=0, foot=1, mat=PLAIN), glow=True)
    # guard: two great horns, a flame inside each, scrolls under it
    _horn(metal, [(0.0, 9.9), (1.9, 9.75), (3.4, 10.5), (4.05, 11.9), (3.55, 13.4)], 0.85, brass * 0.85, brass * 1.25, 0.62, 10)
    _horn(metal, [(0.7, 10.2), (1.75, 10.9), (1.95, 11.8), (1.45, 12.9)], 0.42, brass * 0.7, brass * 1.2, 0.6)
    _horn(metal, [(2.3, 10.1), (2.85, 11.0), (2.75, 11.8), (2.45, 12.4)], 0.3, brass * 0.7, brass * 1.2, 0.6)
    _horn(metal, [(0.4, 9.8), (2.2, 9.2), (2.9, 8.2), (2.3, 7.3), (1.7, 7.8)], 0.42, brass * 0.75, brass * 1.1, 0.6)
    for s in (-1, 1):
        metal.shape(organic.boulder(brass * 0.8, seed=2, f=5, cuts=0, lump=0.0, size=(0.95, 0.42, 1.1), foot=0.8), 0, s * 0.5, 10.1)
        metal.shape(organic.boulder(hexc('#c4503e'), seed=2, f=5, cuts=0, lump=0.0, size=(0.6, 0.35, 0.72), foot=0.75), 0, s * 0.86, 10.1)
    # grip and crest
    for i in range(9):
        metal.lathe(0, 0, 10.9 + i * 0.36, [(0.42, 0), (0.52, 0.09), (0.52, 0.27), (0.42, 0.36)], wine * (1.25 if i % 2 else 0.95), n=14)
    metal.lathe(0, 0, 14.1, [(0.45, 0), (0.75, 0.12), (0.75, 0.3), (0.4, 0.5)], brass, n=16)
    metal.shape(organic.boulder(brass * 0.95, seed=1, f=5, cuts=0, lump=0.0, size=(0.85, 0.55, 0.95), foot=0.75), 0, 0, 15.2)
    _horn(metal, [(0.3, 15.3), (1.0, 15.2), (1.45, 15.9), (1.15, 16.9)], 0.36, brass * 0.85, brass * 1.25, 0.6)
    _horn(metal, [(0.3, 14.8), (0.95, 14.6), (1.3, 14.0), (1.05, 13.6)], 0.24, brass * 0.8, brass * 1.1, 0.6)
    metal.shape(organic.tube([(0, 0, 15.9), (0, 0, 16.4), (0, 0, 17.0)], [0.4, 0.26, 0.05], brass * 1.1, n=10, bands=0, mat=PLAIN))
    for s in (-1, 1):
        metal.shape(organic.boulder((0.12, 0.08, 0.12), seed=1, f=4, cuts=0, lump=0.0, size=(0.26, 0.2, 0.46), foot=0.9), 0, s * 0.45, 15.2)
    # what is left of the arena: a low ring of old seats around the back
    for i in range(15):
        a = math.radians(-8 + 196 * i / 14)
        if i in (4, 11):
            continue
        for r, h in ((10.0, 0.55), (11.0, 1.05)):
            x, y2 = math.cos(a) * r, math.sin(a) * r
            k.shape(organic.boulder(mix(lo, hi, 0.55) * (0.85 + 0.1 * math.sin(i * 3 + r)), seed=i * 3 + int(r), f=3, cuts=2, lump=0.05, boxy=0.9, size=(1.15 if r < 10.5 else 1.25, 0.52, h * 0.5 + 0.55)),
                    x, y2, ground(k, x, y2) + h * 0.5 - 0.55, R=rot_z(a + math.pi / 2))
    cream, gold = np.array(hexc('#efe0c2')) * 0.92, (0.8, 0.6, 0.24)
    for i, (x, y2) in enumerate(((-7.6, -4.6), (7.6, -4.6), (-9.7, 0.6), (9.7, 0.6), (-8.0, 7.6), (8.0, 7.6))):
        b = k.sub(x, y2, ground(k, x, y2), rot_z(-0.35 * np.sign(x) * (1 if y2 < 0 else 1.6)))
        pennant(b, 5.6, *((wine, cream, gold) if i in (0, 1, 4, 5) else (cream, wine, gold)))
    for s in (-1, 1):                                       # braziers beside the path
        b = k.sub(s * 2.7, -6.9, ground(k, 2.7, -6.9)); iron = (0.2, 0.17, 0.18)
        b.lathe(0, 0, -0.5, [(0.32, 0), (0.12, 0.6), (0.1, 1.2), (0.4, 1.45), (0.46, 1.75), (0.38, 1.75), (0.0, 1.6)], iron, n=12)
        b.lathe(0, 0, 1.12, [(0.2, 0), (0.31, 0.2), (0.2, 0.52), (0.08, 0.78), (0, 0.95)], [(1.0, 0.8, 0.42), (1.0, 0.68, 0.26), (0.96, 0.46, 0.13), (0.8, 0.28, 0.07), (0.7, 0.2, 0.05)], n=10, glow=True)
    return 4.9


# ================================================================ Bloomfall: the lotus and the stone arch
def big_petal(L, W, e0, e1, e2, base, tip, seed=0, rows=10, cols=6):
    """a broad petal growing along +x: rising at angle e0 at its foot, e1 in the middle, e2 at the tip (radians).
    It is cupped across, thicker in the middle, and has a real edge. Gold light is painted near the foot of its inside."""
    r = np.random.default_rng(seed)
    t = np.linspace(0, 1, rows + 1); u = np.linspace(-1, 1, cols + 1)
    ang = np.where(t < 0.5, e0 + (e1 - e0) * t * 2, e1 + (e2 - e1) * (t * 2 - 1))
    st = L / rows; mid = (ang[1:] + ang[:-1]) / 2
    x = np.concatenate([[0], np.cumsum(np.cos(mid)) * st]); z = np.concatenate([[0], np.cumsum(np.sin(mid)) * st])
    half = W / 2 * np.sin(np.pi * np.clip(t * 0.80 + 0.2, 0, 1) ** 1.25) ** 0.72         # widest a little above the middle, one soft tip
    half[-1] = W * 0.012
    nx, nz = -np.sin(ang), np.cos(ang)                                                 # toward the inside of the flower
    cup = 0.42 * (1 - 0.45 * t)
    wob = 0.05 * W * np.sin(t * 7 + r.uniform(0, 6))
    T, U = np.meshgrid(t, u, indexing='ij')
    lift = (np.abs(U) ** 2.0) * (half * cup)[:, None] + wob[:, None] * U * np.abs(U) * 0.6
    V = np.stack([x[:, None] + nx[:, None] * lift, U * half[:, None], z[:, None] + nz[:, None] * lift], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(rows), np.arange(cols), indexing='ij'); a = (i * (cols + 1) + j).ravel(); c = cols + 1
    F = np.concatenate([np.stack([a, a + c, a + c + 1], 1), np.stack([a, a + c + 1, a + 1], 1)])
    N = vertex_normals(V, F)
    inward = np.stack([np.repeat(nx, c), np.zeros(len(V)), np.repeat(nz, c)], 1)
    if (N * inward).sum() < 0:
        F, N = F[:, ::-1], -N
    thick = (0.05 + 0.13 * (1 - U ** 2) * (1 - T)).ravel()[:, None]
    base, tip = np.asarray(base, float), np.asarray(tip, float); rose = base * (0.86, 0.6, 0.76)
    veins = 1 - 0.07 * np.cos(U * 17).clip(0, 1) * (1 - T)
    C = (rose * (1 - T[..., None]) ** 1.6 + base * (1 - (1 - T[..., None]) ** 1.6)) * veins[..., None]
    k = np.clip((T - 0.55) / 0.45, 0, 1)[..., None] ** 1.5; C = C * (1 - k) + tip * k
    rim = np.clip(np.abs(U) * 3 - 2.2, 0, 1)[..., None] * 0.35; C = C * (1 - rim) + tip * rim
    glow = np.clip(1 - T * 2.0, 0, 1)[..., None] * 0.7; Ci = C * (1 - glow) + np.array([1.0, 0.76, 0.34]) * glow
    back = -N * 0.7 + (0, 0, 0.45); back /= np.linalg.norm(back, axis=1)[:, None]          # light seems to pass a little through the petal
    n = len(V); edge = np.concatenate([np.arange(c) + 0, np.arange(1, rows + 1) * c + cols, np.arange(rows * c + cols - 1, rows * c - 1, -1), np.arange(rows - 1, 0, -1) * c])
    e2_ = np.roll(edge, -1)
    B = V - N * thick
    Fe = np.concatenate([np.stack([edge, e2_, e2_ + n], 1), np.stack([edge, e2_ + n, edge + n], 1)])
    q = np.cross(np.concatenate([V, B])[Fe[:, 1]] - np.concatenate([V, B])[Fe[:, 0]], np.concatenate([V, B])[Fe[:, 2]] - np.concatenate([V, B])[Fe[:, 0]])
    mid_ = np.concatenate([V, B])[Fe].mean(axis=1) - V.mean(axis=0)
    bad = (q * mid_).sum(axis=1) < 0; Fe[bad] = Fe[bad][:, ::-1]
    return Shape(np.concatenate([V, B]), np.concatenate([F, F[:, ::-1] + n, Fe]), np.concatenate([N, back]),
                 np.clip(np.concatenate([Ci.reshape(-1, 3), (C * 1.0).reshape(-1, 3)]), 0, 1))


def blossom(k, r, col, eye=(0.98, 0.78, 0.26), n=6):
    """a flat flower facing -y"""
    f = 2 if r > 0.6 else 1
    for i in range(n):
        a = i / n * math.tau + 0.3
        k.shape(organic.boulder(np.asarray(col) * (0.94 + 0.06 * (i % 2)), seed=1, f=f, cuts=0, lump=0.0, size=(r * 0.34, r * 0.14, r * 0.46), foot=0.92),
                math.sin(a) * r * 0.55, 0, math.cos(a) * r * 0.55, R=rot_y(a))
    k.shape(organic.boulder(eye, seed=1, f=2, cuts=0, lump=0.0, size=(r * 0.28, r * 0.22, r * 0.28), foot=0.9), 0, -r * 0.08, 0)


def _shore(a):
    """distance from the centre to the pond's edge toward angle a: near 12 m, but only 8.9 m on the side of the path"""
    off = np.abs((np.asarray(a, float) + math.pi / 2 + math.pi) % math.tau - math.pi)
    t = np.clip((off - math.radians(47)) / math.radians(28), 0, 1); t = t * t * (3 - 2 * t)
    return 8.75 + 3.0 * t + 0.22 * np.sin(np.asarray(a) * 5) * t


def pond(k):
    """the water as a skin that follows the curve of the ground: (V, F) in the landmark's frame"""
    n, m = 64, 9
    a = np.arange(n) / n * math.tau; R = _shore(a)
    V = [(0, 0, 0)] + [(math.cos(q) * R[i] * j / m, math.sin(q) * R[i] * j / m, 0) for j in range(1, m + 1) for i, q in enumerate(a)]
    V = np.array(V, float); V[:, 2] = ground(k, V[:, 0], V[:, 1]) + 0.07
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(m - 1):
        for i in range(n):
            p, q = 1 + j * n + i, 1 + j * n + (i + 1) % n
            F += [(p, p + n, q + n), (p, q + n, q)]
    return V, np.array(F)


def view_inside(k, w, h):
    """what shines in the arch: a golden morning over soft hills, painted in flat layers"""
    lit_arch(k, 0, w, h, (1.0, 0.86, 0.5), (0.86, 0.52, 0.2), rows=14, cols=12)
    r = w / 2
    for i, (z0, amp, col) in enumerate(((5.9, 0.35, (0.82, 0.64, 0.34)), (5.1, 0.3, (0.62, 0.6, 0.32)), (4.3, 0.25, (0.42, 0.53, 0.28)))):
        x = np.linspace(-r * 0.99, r * 0.99, 17); z = z0 + amp * np.sin(x * 1.3 + i * 2.2) + 0.12 * np.sin(x * 3.1 + i)
        V = np.concatenate([np.stack([x, np.full(17, -0.04 * (i + 1)), np.zeros(17)], 1), np.stack([x, np.full(17, -0.04 * (i + 1)), z], 1)])
        F = np.array([f for j in range(16) for f in ((j, j + 1, j + 18), (j, j + 18, j + 17))])
        C = np.concatenate([np.tile(np.multiply(col, 0.72), (17, 1)), np.tile(col, (17, 1))])
        k.shape(Shape(V, F, np.tile([0, -1.0, 0], (34, 1)), C), glow=True)


def lotus(k):
    """Bloomfall: a lotus the size of a house on a pond; the flowered stone arch in its heart is the door"""
    k.smooth = True
    pink, cream = np.array(hexc('#e69cc2')), np.array([0.97, 0.86, 0.86])
    stone, moss, gold = np.array(hexc('#8c7c6c')), np.array([0.42, 0.52, 0.28]), np.array([0.94, 0.7, 0.24])
    k.water = pond(k)
    front = -math.pi / 2
    off = lambda a: abs((a - front + math.pi) % math.tau - math.pi)
    # outer petals lie nearly flat on the water, middle ones open, inner ones stand as a cup
    for ring, (n, base, L, W, e, z0) in enumerate(((11, 4.6, 6.6, 4.5, (0.12, 0.2, 0.62), 0.25), (10, 4.0, 7.9, 5.0, (0.35, 0.95, 1.25), 0.3), (8, 3.7, 9.9, 5.6, (0.75, 1.32, 1.72), 0.35))):
        for i in range(n):
            a = front + (i + (0.5 if ring != 1 else 0.0)) / n * math.tau
            o = off(a)
            if o < (0.95, 0.6, 0.62)[ring]:
                continue                                       # the front petals part to open the path
            near = o < 1.25
            sc = (0.62 if ring == 0 else 0.8) if near else 1.0
            q = math.sin(i * 2.4 + ring)
            s = big_petal(L * sc * (1 + 0.05 * q), W * (0.8 if near else 1.0), *[v + 0.05 * q for v in e], pink * (1.0 - 0.05 * ring), cream, seed=ring * 20 + i)
            x, y = math.cos(a) * base, math.sin(a) * base
            k.shape(s, x, y, z0 + k.dip(x, y) * 0.5, R=rot_z(a))
    # the golden heart: a seed head behind the arch and a ring of stamens
    k.lathe(0, 1.9, 0, [(2.6, 0), (3.1, 1.6), (3.5, 3.0), (3.3, 3.35), (2.2, 3.5), (0, 3.55)], [gold * 0.62, gold * 0.8, gold, gold * 1.06, gold * 1.02, gold], n=28)
    for i in range(46):
        a = i * 2.39996; r = 3.5 + 0.55 * ((i * 7) % 5) / 5
        x, y = math.cos(a) * r, math.sin(a) * r
        if y < -1.2 and abs(x) < 3.0:
            continue
        h = 2.6 + 0.9 * math.sin(i * 1.7)
        k.shape(organic.tube([(x, y, 0), (x * 1.08, y * 1.08, h * 0.6), (x * 1.22, y * 1.22, h)], [0.06, 0.05, 0.045], gold * 0.85, n=5, bands=0, tip=False, mat=PLAIN))
        k.shape(organic.boulder(gold * 1.05, seed=1, f=1, cuts=0, lump=0, size=(0.15, 0.15, 0.24), foot=0.85), x * 1.23, y * 1.23, h + 0.1)
    # the arch, laid course by course from field stones
    rng = np.random.default_rng(11); H, ya, dep = 13.4, -1.7, 2.3
    z, row = -0.6, 0; inner_top = 8.0; rr = 2.3
    while z < H - 0.3:
        h = rng.uniform(0.98, 1.3); zc = z + h / 2
        out = 4.75 - 0.05 * max(0, zc) - 2.0 * max(0, (zc - 8.2) / 5.2) ** 2.0
        cut = rr if zc < inner_top - rr else math.sqrt(max(0, (rr + 0.12) ** 2 - (zc - inner_top + rr) ** 2)) if zc < inner_top + 0.1 else 0
        spans = [(-out, -cut), (cut, out)] if cut > 0.3 else [(-out, out)]
        for x0, x1 in spans:
            n = max(1, int(round((x1 - x0) / 1.45 + (0.3 if row % 2 else -0.2))))
            e = np.linspace(x0, x1, n + 1); e[1:-1] += rng.uniform(-0.16, 0.16, n - 1)
            for i in range(n):
                w = e[i + 1] - e[i]
                k.shape(organic.boulder(stone * rng.uniform(0.86, 1.14), seed=int(rng.integers(0, 999)), f=3, cuts=2, lump=0.06, boxy=0.85, moss=moss if rng.random() < 0.6 else None,
                                        size=(w * 0.54, dep / 2 * rng.uniform(0.94, 1.08), h * 0.55)), (e[i] + e[i + 1]) / 2, ya + rng.uniform(-0.06, 0.06), zc, R=rot_y(rng.uniform(-0.03, 0.03)))
        z += h; row += 1
    # inside it: the lit view, and the door you walk through
    k.box(0, ya + 0.85, -0.8, 5.2, 0.3, 9.9, stone * 0.75)
    view_inside(k.sub(0, ya + 0.5, 0.1), 5.3, 8.8)
    d = k.sub(0, ya - 0.1, 0.1)
    frame_arch(d, 0, 2.8, 3.8, 0.42, 0.7, stone * 1.05, n=9, seed=70)
    lit_arch(d.sub(0, 0.12, 0), 0, 2.8, 3.8, (1.0, 0.93, 0.68), (0.98, 0.7, 0.32))
    # flowers and leaves in the gaps, the biggest on top
    white, yel = (0.97, 0.92, 0.88), (0.98, 0.82, 0.34)
    for x, z, r, c in ((-1.5, 13.6, 0.85, yel), (1.4, 13.9, 0.95, white), (0.0, 13.1, 0.6, pink), (-3.0, 11.3, 0.72, white), (3.1, 11.0, 0.78, yel), (-4.1, 8.4, 0.75, pink), (4.2, 8.0, 0.66, white),
                       (2.1, 9.6, 0.42, pink), (-2.0, 9.4, 0.45, yel), (3.5, 5.2, 0.42, yel), (-3.6, 4.6, 0.46, white), (-3.0, 6.9, 0.38, yel), (3.0, 2.6, 0.4, pink)):
        f = k.sub(x, ya - dep / 2 - 0.16 if z < 12.5 else ya - 0.7, z, rot_z(-0.08 * x) @ rot_x(-0.12)); blossom(f, r, c)
        if z > 8:
            back = k.sub(x * 0.97, ya + dep / 2 + 0.16 if z < 12.5 else ya + 0.7, z, rot_z(math.pi)); blossom(back, r, c)
    ivy = [(-4.3, ya - 0.6, 7.0, 0.62, 0.8), (-4.1, ya - 0.8, 8.0, 0.55, 0.8), (-3.9, ya - 0.9, 6.1, 0.5, 0.9), (-3.4, ya - 0.7, 10.2, 0.6, 0.7), (-2.6, ya - 0.5, 11.9, 0.62, 0.6)]
    ivy2 = [(3.9, ya - 0.8, 6.4, 0.6, 0.8), (3.7, ya - 0.7, 9.6, 0.62, 0.7), (2.6, ya - 0.5, 12.2, 0.66, 0.6), (4.1, ya - 0.7, 4.0, 0.5, 0.9), (0.4, ya, 13.4, 0.7, 0.5)]
    for q in (ivy, ivy2):
        k.shape(organic.crown(q, (0.36, 0.52, 0.26), 4, f=3))
    # flush stepping stones from the shore to the door, water on both sides
    for i in range(6):
        y = -8.6 + i * 1.02
        for s, w in (((-1, 0.98), (1, 0.98)) if i % 2 else ((0, 1.3), (-1.55, 0.5), (1.55, 0.5))):
            x = s * (0.95 if i % 2 else 1.0)
            k.shape(organic.boulder(stone * (1.05 + 0.08 * math.sin(i * 5 + x)), seed=i * 3 + int(s * 2) + 5, f=3, cuts=1, lump=0.07, boxy=0.45, size=(w * 0.9, 0.47, 0.3), foot=0.8), x, y, ground(k, x, y) - 0.14)
    # shore stones, reeds and lily pads
    for i in range(44):
        a = front + (i + 0.5) / 44 * math.tau
        if off(a) < 0.3:
            continue
        r = float(_shore(a)) + 0.15; x, y = math.cos(a) * r, math.sin(a) * r
        k.shape(organic.boulder(stone * rng.uniform(0.85, 1.1), seed=i, f=2, cuts=2, moss=moss if i % 3 else None), x, y, ground(k, x, y) + 0.02, R=rot_z(i), k=rng.uniform(0.45, 0.8))
    for i in range(15):
        a = front + 0.62 + i / 14 * (math.tau - 1.24) + 0.1 * math.sin(i * 5); r = float(_shore(a)) - rng.uniform(0.9, 2.2); x, y = math.cos(a) * r, math.sin(a) * r
        w = rng.uniform(0.6, 1.05); n = 16
        q = np.linspace(0.25, math.tau - 0.25, n); V = np.array([(0, 0, 0.0)] + [(math.cos(p) * w, math.sin(p) * w, 0.05 + 0.03 * math.sin(p * 3)) for p in q])
        F = np.array([(0, j, j + 1) for j in range(1, n)])
        C = np.concatenate([[[0.5, 0.66, 0.34]], np.tile((0.28, 0.5, 0.28), (n, 1))])
        k.shape(made_of(Shape(V, F, np.tile([0, 0, 1.0], (n + 1, 1)), C), LEAF), x, y, ground(k, x, y) + 0.12, R=rot_z(i * 1.9))
        if i % 4 == 1:
            for j in range(7):
                k.shape(organic.petal(0.55, 0.17, 0.8, 0.3, pink, cream), x, y, ground(k, x, y) + 0.16, R=rot_z(j / 7 * math.tau))
    # the sign at the water's edge, with flowers for the letter O
    s = k.sub(-8.8, -7.0, ground(k, -8.8, -7.0), rot_z(-0.45))
    f = board(s, 4.6, 2.0, (0.55, 0.4, 0.26), z=1.0, lean=-0.02)
    paint = (0.98, 0.93, 0.8)
    flower = (1.05, lambda q, h: blossom(q.sub(0, -0.03, 0), h * 0.56, (0.95, 0.62, 0.78)))
    words(f, 'OPEN', 0, -0.14, 1.1, 0.68, paint, special={'O': flower})
    words(f, 'WORLD', 0, -0.14, 0.2, 0.66, paint, special={'O': flower})
    return 3.7


SIGNATURE = {'horror': skull, 'pvp': sword, 'open': lotus}
TOP = {'horror': 17.5, 'pvp': 25.0, 'open': 15.0}          # metres; the landing glide keeps above these
