"""Bazaar's market square: the Star Shop with its ribbed dome and star, the four small shop fronts and the windmill.
Sizes and rules are in design/assets/specs/signature-landmarks-assets.md (ASSET-007, 008) and secondary-landmarks-assets.md.

Local frame as in signature.py: x right, y away from the visitor, z up, the front faces -y. Things that need see-through
light (glass, pools of lamp light) go to the extra Builder k.glass, drawn additively by world.py."""
import math
import numpy as np
from . import organic, ships, signature
from .data import c as hexc
from .geo import rot_x, rot_y, rot_z, vertex_normals
from .organic import PLAIN, STONE, WOOD, Shape, made_of, mix
from .signature import ground, words

SAND, BAND = np.array(hexc('#e2c288')), np.array(hexc('#9a6e4a'))
CLAY = np.array([0.8, 0.55, 0.37])
VIOLET, STAR = np.array(hexc('#5b3a86')), np.array(hexc('#e8b44e'))
BRICK, CREAM = np.array(hexc('#c4503e')), np.array([0.95, 0.88, 0.74])
BRASS, WOODC = np.array(hexc('#c8a04a')), np.array([0.45, 0.29, 0.17])
WARM, DEEP = np.array([1.0, 0.84, 0.52]), np.array([0.8, 0.42, 0.16])

SHOP_TOP = 20.5                  # the automatic landing passes above this
SHOP_DOOR = 7.0                  # metres from the middle of the shop to its door
GATE_BEARING = 34.0              # the teleport gate, across the pad from the shop

# the four shop fronts: metres from the pad, bearing, words of the prompt, lamp colour
FRONTS = {
    'hangar': (11.0, 290.0, 'Walk into your hangar', (0.95, 0.97, 1.0)),
    'paints': (11.0, 334.0, 'Walk into the paint workshop', (1.0, 0.5, 0.62)),
    'cabin': (11.0, 138.0, 'Walk into the furniture boutique', (1.0, 0.68, 0.28)),
    'trails': (11.0, 94.0, 'Walk into the engine trail stall', (0.72, 0.5, 1.0)),
}


# ---------------------------------------------------------------- shapes
def loft(rings, cols, crisp=True, mat=STONE):
    """a skin over closed loops of points, bottom to top. crisp keeps the corner between one band and the next"""
    n = len(rings[0]); i = np.arange(n); j = (i + 1) % n
    F0 = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)])
    if not crisp:
        V = np.concatenate(rings); F = np.concatenate([F0 + q * n for q in range(len(rings) - 1)])
        C = np.concatenate([np.tile(c, (n, 1)) for c in cols]); return made_of(Shape(V, F, vertex_normals(V, F), np.clip(C, 0, 1)), mat)
    V, F, N, C = [], [], [], []
    for q in range(len(rings) - 1):
        v = np.concatenate(rings[q:q + 2]); V.append(v); F.append(F0 + q * 2 * n); N.append(vertex_normals(v, F0))
        C += [np.tile(cols[q], (n, 1)), np.tile(cols[q + 1], (n, 1))]
    return made_of(Shape(np.concatenate(V), np.concatenate(F), np.concatenate(N), np.clip(np.concatenate(C), 0, 1)), mat)


def rounded(sx, sy, r, z, n=6):
    """a rounded rectangle as a loop of points at height z"""
    P = []
    for q, (cx, cy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for a in np.linspace(q * math.pi / 2, (q + 1) * math.pi / 2, n):
            P.append((cx * (sx / 2 - r) + r * math.cos(a), cy * (sy / 2 - r) + r * math.sin(a), z))
    return np.array(P)


def arch_wall(k, W, H, w, h, depth, col, y=0.0, p=6.0, z=0.0, inner=None, bevel=0.14, n=13, legs=3, mat=STONE, close=False):
    """a thick wall W by H with a round-topped opening w by h. p rounds its outline: 2 is an oval top, 9 nearly square.
    close=True shuts the back with a soft hump, for buildings seen from behind"""
    r = w / 2; zc = h - r; a = np.linspace(0, math.pi, n)
    I = [(r, zc * i / legs) for i in range(legs)] + [(r * math.cos(t), zc + r * math.sin(t)) for t in a] + [(-r, zc * i / legs) for i in range(legs - 1, -1, -1)]

    def outer(W_, H_):
        b = H_ - zc; q = (np.abs(np.cos(a) / (W_ / 2)) ** p + np.abs(np.sin(a) / b) ** p) ** (-1 / p)
        return [(W_ / 2, zc * i / legs) for i in range(legs)] + [(u * math.cos(t), zc + u * math.sin(t)) for u, t in zip(q, a)] + [(-W_ / 2, zc * i / legs) for i in range(legs - 1, -1, -1)]
    I = np.array(I); O1 = np.array(outer(W - 2 * bevel, H - bevel)); O = np.array(outer(W, H)); m = len(I)
    at = lambda P, yy: np.column_stack([P[:, 0], np.full(m, yy), P[:, 1]])
    I1 = I * ((r + 0.07) / r, 1)
    I1[:, 1] = np.where(I[:, 1] > zc, zc + (I[:, 1] - zc) * (r + 0.07) / r, I[:, 1])
    col = np.asarray(col, float); dark = np.asarray(inner if inner is not None else col * 0.55, float)
    rows = [(at(I, depth), dark * 0.7), (at(I, 0.07), dark), (at(I1, 0), col * 1.18), (at(O1, 0), col), (at(O, bevel), col * 1.2), (at(O, depth), col * 0.86)]
    if close:
        Ob = np.array(outer(W * 0.86, H * 0.86)); rows += [(at(Ob, depth + 0.7), col * 0.8), (at(Ob * (0.03, 0.5), depth + 0.95), col * 0.78)]
    V, F, N, C = [], [], [], []; i = np.arange(m - 1)
    F0 = np.concatenate([np.stack([i, i + 1, i + 1 + m], 1), np.stack([i, i + 1 + m, i + m], 1)])[:, ::-1]
    for q in range(len(rows) - 1):
        v = np.concatenate([rows[q][0], rows[q + 1][0]]); fade = np.tile(np.clip(0.8 + v[:, 2:3] / H * 0.35, 0, 1.1), (1, 3))
        V.append(v); F.append(F0 + q * 2 * m); N.append(vertex_normals(v, F0)); C.append(np.concatenate([np.tile(rows[q][1], (m, 1)), np.tile(rows[q + 1][1], (m, 1))]) * fade)
    k.shape(made_of(Shape(np.concatenate(V), np.concatenate(F), np.concatenate(N), np.clip(np.concatenate(C), 0, 1)), mat), 0, y, z)


def lit_arch(k, y, w, h, inner, outer, rows=4, cols=12):
    """a glowing round-topped opening that follows arch_wall's curve: bright low in the middle, deeper toward the frame"""
    r = w / 2; a = np.linspace(0, math.pi, cols + 1)
    rim = np.array([(r, 0), (r, (h - r) / 2)] + [(r * math.cos(t), h - r + r * math.sin(t)) for t in a] + [(-r, (h - r) / 2), (-r, 0), (0, 0)]); n = len(rim); c = np.array([0, h * 0.3])
    V, C = [(0, y, h * 0.3)], [np.asarray(inner, float)]
    for i in range(1, rows + 1):
        for q in c + (rim - c) * i / rows:
            t = min(1.0, math.hypot(q[0] / r, (q[1] - h * 0.3) / (h * 0.72))) ** 1.4
            V.append((q[0], y, q[1])); C.append(mix(inner, outer, t))
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for q in range(rows - 1):
        o = 1 + q * n; F += [f for i in range(n) for f in ((o + i, o + n + i, o + n + (i + 1) % n), (o + i, o + n + (i + 1) % n, o + (i + 1) % n))]
    k.shape(Shape(np.array(V, float), np.array(F), np.tile([0, -1.0, 0], (len(V), 1)), np.clip(np.array(C), 0, 1)), glow=True)


def window(k, x, y, z, w, h, col, R=None, inner=WARM, outer=DEEP):
    """a small deep window with a round top and a raised stone frame"""
    s = k.sub(x, y, z, R)
    arch_wall(s, w + 0.5, h + 0.3, w, h, 0.4, col, y=-0.3, p=2.6, bevel=0.07, n=9, legs=1)
    lit_arch(s, -0.02, w, h, inner, outer, rows=2, cols=8)


def awning(k, w, z0, z1, reach, stripes, a=BRICK, b=CREAM, scallop=0.3):
    """striped cloth from a wall (y = 0) at height z0 down to z1, reach metres out, with a scalloped hem"""
    s = w / stripes; t = np.linspace(0, 1, 4)
    for i in range(stripes):
        x0 = -w / 2 + i * s; c = np.asarray(a if i % 2 == 0 else b, float); V = []
        for u in t:
            z = z0 + (z1 - z0) * u - 0.12 * math.sin(u * math.pi)
            V += [(x0 + s * q, -reach * u, z - 0.05 * math.sin(q * math.pi)) for q in (0, 0.5, 1)]
        V += [(x0 + s * q, -reach - 0.03, z1 - scallop * d) for q, d in ((0.02, 0.45), (0.5, 1.0), (0.98, 0.45))]
        V = np.array(V); F = np.array([f for r in range(4) for q in range(2) for f in ((r * 3 + q, r * 3 + q + 4, r * 3 + q + 1), (r * 3 + q, r * 3 + q + 3, r * 3 + q + 4))])
        N = vertex_normals(V, F); up = N[4, 2] > 0
        F = F if up else F[:, ::-1]; N = N if up else -N
        tone = np.repeat([1.06, 1.0, 0.98, 1.05, 0.8], 3)[:, None]
        k.shape(Shape(V, F, N, np.clip(c * tone, 0, 1)))
        k.shape(Shape(V - (0, 0, 0.02), F[:, ::-1], -N, np.clip(c * 0.5 * tone, 0, 1)))


def plump_star(k, r, depth, x=0.0, y=0.0, z=0.0, col=STAR, inner=0.5, glow=True):
    """a fat five-point star with rounded tips, facing -y, painted with its own soft shading so it can glow"""
    n = 60; a = np.arange(n) / n * math.tau; f = (a / (math.tau / 10)) % 2; f = np.where(f > 1, 2 - f, f)          # 0 at a tip, 1 in a notch
    g = math.pi / 5; R = inner * math.sin(g) / (np.sin(f * g) * (1 - inner * math.cos(g)) + inner * math.sin(g) * np.cos(f * g))
    for _ in range(2):
        R = R * 0.5 + (np.roll(R, 1) + np.roll(R, -1)) * 0.25
    R *= 1 / R.max(); P = np.column_stack([np.sin(a) * R, np.cos(a) * R]) * r
    prof = [(0.0, -1.0), (0.4, -0.94), (0.74, -0.72), (0.94, -0.36), (1.0, 0.0), (0.94, 0.36), (0.74, 0.72), (0.4, 0.94), (0.0, 1.0)]
    V = np.concatenate([np.column_stack([P[:, 0] * s, np.full(n, d * depth), P[:, 1] * s]) for s, d in prof])
    i = np.arange(n); j = (i + 1) % n; F0 = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)])
    F = np.concatenate([F0 + q * n for q in range(len(prof) - 1)]); N = vertex_normals(V, F)
    if (N[4 * n] @ V[4 * n]) < 0:
        F, N = F[:, ::-1], -N
    tone = np.clip(0.86 + 0.26 * N[:, 2] - 0.1 * N[:, 0], 0.55, 1.2)[:, None]
    k.shape(Shape(V, F, N, np.clip(np.asarray(col) * tone + np.clip(tone - 0.95, 0, 1) * (0.25, 0.25, 0.18), 0, 1)), x, y, z, glow=glow)


def pool(k, x, y, r, col, strength=0.3, z=None):
    """a soft pool of lamp light on the ground"""
    n = 24; a = np.arange(n) / n * math.tau; V, C = [(x, y, 0)], [np.asarray(col) * strength]
    for t, s in ((0.4, 0.62), (0.75, 0.2), (1.0, 0.0)):
        V += [(x + math.cos(q) * r * t, y + math.sin(q) * r * t, 0) for q in a]; C += [np.asarray(col) * strength * s] * n
    V = np.array(V, float); V[:, 2] = [(ground(k, *v[:2]) if z is None else z) + 0.05 for v in V]
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for q in (0, n):
        F += [f for i in range(n) for f in ((1 + q + i, 1 + q + n + i, 1 + q + n + (i + 1) % n), (1 + q + i, 1 + q + n + (i + 1) % n, 1 + q + (i + 1) % n))]
    k.glass.soft(V, np.array(F), np.array(C), N=np.tile([0, 0, 1.0], (len(V), 1)), M=k.M, o=k.o)


def jar(k, x, y, z, r, col, seed=0):
    """a round clay jar with paint in it"""
    k.shape(organic.turned([(r * 0.55, 0), (r, r * 0.6), (r * 0.98, r * 1.1), (r * 0.66, r * 1.5), (r * 0.74, r * 1.62)], [CLAY * 0.6, CLAY * 0.9, CLAY, CLAY * 1.1, CLAY * 1.15], n=10), x, y, z)
    k.shape(organic.drum(r * 0.7, 0.04, col, 10), x, y, z + r * 1.58)


def crate(k, x, y, s, turn=0.0, fill=None):
    q = k.sub(x, y, ground(k, x, y) - 0.05, rot_z(turn))
    q.shape(made_of(organic.slab(s, s, s * 0.7, WOODC * 1.25, bevel=0.05), WOOD))
    if fill is not None:
        for i, (dx, dy) in enumerate(((-0.22, -0.2), (0.22, -0.18), (0, 0.2))):
            q.ball(dx * s, dy * s, s * 0.74, s * 0.24, fill[i % len(fill)])


def post(k, x, y, z0, h, r=0.1, col=WOODC):
    k.shape(organic.tube([(x, y, z0), (x + 0.02, y, z0 + h * 0.5), (x, y, z0 + h)], [r * 1.15, r, r * 0.95], col, n=7, tip=False))


# ================================================================ the Star Shop
def star_shop(k):
    """the round domed shop, 20 m to the top of its star; returns the distance to its door"""
    k.smooth = True
    fz = ground(k, 0, -SHOP_DOOR) + 0.12                       # the floor lies at the door's ground, the sides stand on a tall base
    s = k.sub(0, 0, fz)
    # stepped stone base, then the hall: sandstone with brown bands and round corners
    s.shape(loft([rounded(19.0, 12.6, 3.4, -3.4), rounded(18.6, 12.2, 3.2, 0.45), rounded(18.3, 11.9, 3.1, 0.6), rounded(17.4, 11.0, 2.8, 0.62)], [BAND * 0.6, BAND, BAND * 1.3, BAND * 1.15]))
    rows, cols = [], []
    for w, z, c in ((17.2, 0.6, SAND * 0.78), (17.0, 1.7, SAND * 0.9), (17.24, 1.72, BAND), (17.24, 2.02, BAND * 1.12), (17.0, 2.04, SAND * 0.92), (16.8, 4.5, SAND), (17.3, 4.55, BAND),
                    (17.5, 4.95, BAND * 1.15), (17.5, 5.25, SAND * 1.08), (17.1, 5.5, SAND * 1.12), (16.4, 5.5, SAND * 0.8), (15.6, 5.35, SAND * 0.7)):
        rows.append(rounded(w, w - 6.2, 2.7, z)); cols.append(c)
    s.shape(loft(rows, cols))
    s.shape(Shape(*_lid(rounded(15.7, 9.5, 2.5, 5.36), SAND * 0.74)))
    # the brick roof that climbs to the drum: three rings of tiles
    for i in range(3):
        r0, r1, z0 = 7.35 - i * 0.28, 7.0 - i * 0.28, 5.35 + i * 0.42
        s.shape(organic.turned([(r0, z0), (r0 + 0.06, z0 + 0.1), (r1, z0 + 0.46)], [BRICK * 0.6, BRICK * (0.86 + 0.08 * i), BRICK * 0.98], n=48, crisp=0.5, wave=(40, 0.02)), 0, 0.2, 0)
    # the drum with its ring of small windows
    c, D = 0.2, 6.5
    s.shape(organic.turned([(D, 6.2), (D, 6.4), (D - 0.2, 6.45), (D - 0.2, 7.9), (D + 0.05, 7.95), (D + 0.12, 8.3), (D - 0.1, 8.4)], [BAND, BAND * 1.15, SAND * 0.95, SAND * 1.05, BAND, BRASS, BRASS * 1.2], n=56, crisp=0.5), 0, c, 0)
    for i in range(14):
        a = (i + 0.5) / 14 * math.tau
        window(s, math.sin(a) * (D - 0.22), c - math.cos(a) * (D - 0.22), 6.58, 0.8, 1.15, SAND * 0.9, R=rot_z(a))
    # the ribbed dome, 13 m across
    n, Rd, Hd, z0 = 96, 6.35, 4.3, 8.35; a = np.arange(n) / n * math.tau; swell = 1 + 0.035 * np.abs(np.sin(a * 6))
    rings, cols = [], []
    for t in np.linspace(0, 1, 10):
        q = t * math.pi / 2 * 0.985; r = Rd * math.cos(q) ** 0.86 * (1 + 0.03 * math.sin(t * math.pi)); rings.append(np.column_stack([np.cos(a) * r * swell, np.sin(a) * r * swell, np.full(n, z0 + Hd * math.sin(q))]))
        cols.append(VIOLET * (0.8 + 0.55 * t))
    s.shape(loft(rings, cols, crisp=False, mat=PLAIN), 0, c, 0)
    m = _metal(s)
    for i in range(12):
        b = i / 12 * math.tau; P = []
        for t in np.linspace(0, 1, 9):
            q = t * math.pi / 2 * 0.985; r = Rd * math.cos(q) ** 0.86 * (1 + 0.03 * math.sin(t * math.pi)) + 0.02
            P.append((math.cos(b) * r, c + math.sin(b) * r, z0 + Hd * math.sin(q)))
        m.shape(organic.tube(P, [0.15, 0.15, 0.14, 0.13, 0.12, 0.11, 0.1, 0.09, 0.08], BRASS * 1.1, n=6, tip=False, bands=0, mat=PLAIN))
    # the stem and the star, 5 m across, standing clear of the dome
    m.shape(organic.turned([(1.0, 0), (1.05, 0.12), (0.5, 0.3), (0.26, 0.55), (0.36, 0.72), (0.24, 0.95), (0.22, 1.7), (0.34, 1.85), (0.2, 2.0), (0.18, 3.4)], [BRASS, BRASS * 1.2, BRASS, BRASS, BRASS * 1.2, BRASS, BRASS, BRASS * 1.2, BRASS, BRASS], n=16), 0, c, z0 + Hd - 0.12)
    top = SHOP_TOP - 0.5 - fz + 0.25
    plump_star(s, 2.62, 0.72, 0, c, top - 2.62)
    # the porch: a thick arch with the name over a lit door
    porch = s.sub(0, -SHOP_DOOR, -0.05)
    arch_wall(porch, 6.4, 6.0, 2.8, 3.8, 2.0, SAND * 1.02, p=5.0, bevel=0.2, n=17, inner=SAND * 0.5)
    arch_wall(porch, 3.6, 4.25, 2.8, 3.8, 0.35, BAND * 1.05, y=-0.13, p=2.2, bevel=0.1, n=17)
    lit_arch(porch, 1.2, 2.8, 3.8, (1.0, 0.9, 0.62), (0.86, 0.46, 0.2))
    words(porch, 'STAR SHOP', 0, -0.12, 4.52, 0.66, VIOLET * 0.62, depth=0.16)
    for x in (-1, 1):
        k.lantern(x * 2.45, -SHOP_DOOR - 0.25, fz + 2.5, col=tuple(WARM), metal=(0.2, 0.13, 0.1), s=1.25)
        porch.shape(organic.slab(0.3, 0.5, 0.12, WOODC, bevel=0.03), x * 2.45, -0.2, 2.4)
        # windows and an awning on each side of the porch, on the front wall
        window(s, x * 5.3, -5.62, 1.35, 1.5, 2.3, SAND * 0.86)
        awning(s.sub(x * 5.4, -5.35, 0), 3.7, 4.35, 3.55, 1.45, 7)
        for y in (-1.6, 2.2):
            window(s, x * 8.42, y, 2.3, 0.9, 1.5, SAND * 0.86, R=rot_z(x * math.pi / 2))
        # the awnings that step down at the sides, on posts, with a few goods below
        side = s.sub(x * 8.45, 0, 0, rot_z(x * math.pi / 2))
        awning(side, 6.6, 4.45, 3.7, 1.9, 9); awning(side.sub(0, -1.75, 0), 6.0, 3.3, 2.5, 1.75, 8, a=VIOLET * 1.25)
        for y in (-2.9, 2.9):
            post(side, y, -1.85, -2.2, 5.85); post(side, y * 0.98, -3.4, -2.8, 5.25)
        for i, (px, py) in enumerate(((x * 10.6, -1.7), (x * 10.8, 1.5))):
            crate(k, px, py, 0.95, 0.4 * i + 0.2, fill=[(0.9, 0.55, 0.2), (0.86, 0.3, 0.28), (0.62, 0.44, 0.8)])
    pool(k, 0, -SHOP_DOOR - 1.6, 3.4, (1.0, 0.72, 0.36), 0.32)
    # flat stones lead from the pad to the door
    rng = np.random.default_rng(4)
    for y in np.arange(-SHOP_DOOR - 0.6, -11.4, -0.92):
        for x in (-1.25, -0.02, 1.2):
            px, py = x + rng.uniform(-0.12, 0.12), y + rng.uniform(-0.1, 0.1) + 0.3 * (abs(x) < 0.5)
            q = organic.boulder(SAND * rng.uniform(0.72, 0.9), seed=int(rng.integers(6)), f=2, cuts=2, lump=0.1, size=(rng.uniform(0.5, 0.62), rng.uniform(0.36, 0.44), 0.13))
            k.shape(q, px, py, ground(k, px, py) - 0.02, rot_z(rng.uniform(-0.3, 0.3)))
    return SHOP_DOOR


def _lid(loop, col):
    V = np.concatenate([loop.mean(axis=0)[None], loop]); n = len(loop)
    return V, np.array([(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]), np.tile([0, 0, 1.0], (n + 1, 1)), np.column_stack([np.tile(np.clip(col, 0, 1), (n + 1, 1)), np.full(n + 1, STONE)])


def _metal(k):
    """the same place, but its lit shapes go to the shiny Builder"""
    if k.metal is None:
        return k
    m = k.sub(); m.b = k.metal
    return m


# ================================================================ the four shop fronts
def _lamps(k, x, y, z, col):
    for s in (-1, 1):
        k.lantern(s * x, y, z, col=tuple(col), metal=(0.2, 0.14, 0.12), s=1.0)
    pool(k, 0, y - 1.2, 3.0, col, 0.26)


def front_hangar(k, col):
    """a round clay hangar with a ship showing (world.py adds the ship)"""
    z = ground(k, 0, -1.8) - 0.05
    arch_wall(k, 7.0, 5.7, 4.3, 3.5, 4.6, CLAY, y=-1.6, z=z, p=2.5, bevel=0.3, n=19, inner=CLAY * 0.6, close=True)
    arch_wall(k, 5.0, 3.95, 4.3, 3.5, 0.3, SAND * 0.85, y=-1.75, z=z, p=2.2, bevel=0.1, n=17)
    lit_arch(k.sub(0, 0, z), 2.9, 6.0, 4.9, (0.5, 0.54, 0.62), (0.16, 0.17, 0.24))
    k.shape(organic.slab(4.3, 4.4, 0.14, (0.42, 0.4, 0.44), bevel=0.04), 0, 0.7, z)
    k.shape(organic.drum(1.5, 0.2, (0.3, 0.28, 0.36), 24), 0, 0.5, z + 0.12); k.ring(0, 0.5, z + 0.33, 1.42, 0.05, tuple(col), n=28, m=4, glow=True)
    for x in (-1.3, 0, 1.3):
        k.ball(x, 0.4, z + 3.2 - abs(x) * 0.3, 0.13, tuple(col), glow=True)
    words(k, 'HANGAR', 0, -1.7, z + 4.18, 0.62, CREAM * 0.92, depth=0.2, glow=True)
    k.shape(organic.tube([(2.2, 1.0, z + 4.2), (2.35, 1.0, z + 5.3), (2.6, 0.9, z + 5.9)], [0.3, 0.26, 0.34], BRASS * 0.8, n=10, tip=False, mat=PLAIN))
    _lamps(k, 2.75, -1.95, z + 2.0, col)
    crate(k, 3.5, -2.5, 0.8, 0.5)
    return z


def front_paints(k, col):
    """an open wooden workshop: shelves of jars under a striped awning"""
    z = ground(k, 0, -1.2) - 0.05
    k.shape(made_of(organic.slab(6.4, 3.6, 0.2, WOODC * 0.95, bevel=0.05), WOOD), 0, 0.4, z - 0.02)
    for i in range(7):
        k.shape(made_of(organic.slab(6.1, 0.16, 0.58, WOODC * (0.95 + 0.1 * (i % 2)), bevel=0.03), WOOD), 0, 2.05, z + 0.15 + i * 0.6)
    for x in (-3.05, 3.05):
        for i in range(2):
            k.shape(made_of(organic.slab(0.16, 2.0, 1.75, WOODC * (0.85 + 0.12 * i), bevel=0.03), WOOD), x, 1.05, z + 0.15 + i * 1.77)
        post(k, x, -1.3, z - 0.3, 3.9, 0.12); post(k, x, 2.0, z - 0.3, 4.6, 0.12)
    n = 0
    for h in (0.95, 1.85, 2.75):
        k.shape(made_of(organic.slab(5.8, 0.6, 0.09, WOODC * 1.3, bevel=0.02), WOOD), 0, 1.7, z + h)
        for x in np.linspace(-2.55, 2.55, 8):
            pal = ships.palette('manta', ships.PAINTS[n % len(ships.PAINTS)][0]); c = [pal['hull2'], pal['hull'], pal['accent']][n // 8]
            k.shape(organic.drum(0.21, 0.42, np.clip(np.multiply(c, 1.05), 0, 1), 7), x, 1.68, z + h + 0.09); n += 1
    for s in (-1, 1):                                          # two counters, the way in stays open between them
        k.shape(made_of(organic.slab(1.6, 0.8, 0.95, WOODC * 1.15, bevel=0.05), WOOD), s * 2.2, -0.9, z + 0.15)
    awning(k.sub(0, 2.1, z), 6.8, 4.5, 3.55, 3.9, 10, a=BRICK, b=CREAM)
    for x, c in ((-2.5, (0.25, 0.5, 0.95)), (-1.8, (0.98, 0.72, 0.2)), (2.2, (0.92, 0.3, 0.55))):
        jar(k, x, -0.9, z + 1.1, 0.3, c)
    b = k.sub(0, -1.95, z + 3.5)
    b.shape(made_of(organic.slab(4.2, 0.16, 1.0, WOODC * 0.75, bevel=0.05), WOOD)); words(b, 'PAINTS', 0, -0.12, 0.19, 0.62, CREAM * 0.92, depth=0.12, glow=True)
    for x in (-1.9, 1.9):
        post(b, x, 0.12, -0.2, 0.5, 0.06)
    _lamps(k, 3.05, -1.55, z + 2.35, col)
    return z


def front_cabin(k, col):
    """a small clay house with a tiled roof; an armchair stands in its open front"""
    z = ground(k, 0, -1.5) - 0.05
    arch_wall(k, 6.0, 4.0, 3.2, 2.75, 3.7, SAND * 1.02, y=-1.4, z=z, p=11, bevel=0.14, n=17, inner=SAND * 0.6, close=False)
    arch_wall(k, 3.8, 3.1, 3.2, 2.75, 0.3, BAND, y=-1.52, z=z, p=2.3, bevel=0.08, n=15)
    k.shape(organic.slab(5.9, 0.25, 3.9, SAND * 0.85, bevel=0.05), 0, 2.2, z)
    lit_arch(k.sub(0, 0, z), 2.0, 4.4, 3.7, (0.95, 0.66, 0.32), (0.42, 0.2, 0.1))
    k.shape(made_of(organic.slab(3.2, 3.5, 0.14, WOODC * 1.2, bevel=0.03), WOOD), 0, 0.3, z)
    k.shape(organic.drum(1.15, 0.05, BRICK * 0.9, 20), 0, 0.2, z + 0.13)
    # gable and tiles
    rise, half, zz = 1.9, 3.55, z + 3.85
    for y, f in ((-1.32, 1), (2.3, -1)):
        V = np.array([(-3.0, y, zz), (3.0, y, zz), (0, y, zz + rise * 0.92)]); F = np.array([(0, 1, 2)]) if f > 0 else np.array([(1, 0, 2)])
        k.shape(made_of(Shape(V, F, np.tile([0, -f, 0], (3, 1)).astype(float), np.array([SAND * 0.95, SAND * 0.95, SAND])), STONE))
    pitch = math.atan2(rise, half); L = math.hypot(rise, half); rows = 5
    for s in (-1, 1):
        for i in range(rows):
            u = (i + 0.5) / rows; g = k.sub(s * half * (1 - u), 0.45, zz - 0.12 + rise * u + 0.05, rot_y(s * pitch))
            for j in range(2):
                g.shape(organic.slab(L / rows * 1.22, 2.18, 0.13, BRICK * (0.84 + 0.1 * ((i * 3 + j * 5) % 4) / 1.5), bevel=0.04, edge=1.25), 0, (j - 0.5) * 2.2 + 0.12 * (i % 2) - 0.06, 0, rot_y(s * 0.06))
    k.shape(organic.tube([(0, -1.85, zz + rise + 0.06), (0, 0.5, zz + rise + 0.1), (0, 2.8, zz + rise + 0.06)], [0.17, 0.16, 0.17], BRICK * 0.8, n=8, tip=False, mat=PLAIN))
    k.shape(organic.slab(0.7, 0.7, 1.7, SAND * 0.8, bevel=0.06), -1.9, 1.4, zz + 0.4); k.shape(organic.slab(0.9, 0.9, 0.18, BAND, bevel=0.05), -1.9, 1.4, zz + 2.05)
    words(k, 'FURNITURE', 0, -1.5, z + 3.2, 0.6, VIOLET * 0.62, depth=0.16)
    # the armchair
    a, red = k.sub(0, 0.1, z + 0.18, rot_z(-0.25)), np.array([0.78, 0.33, 0.22])
    a.shape(organic.slab(1.15, 1.0, 0.42, red * 0.85, bevel=0.1), 0, 0, 0.14); a.shape(organic.slab(0.8, 0.85, 0.24, red * 1.12, bevel=0.1), 0, -0.1, 0.5)
    a.shape(organic.slab(1.15, 0.32, 1.15, red, bevel=0.13), 0, 0.45, 0.3, rot_x(-0.12))
    for s in (-1, 1):
        a.shape(organic.slab(0.28, 1.0, 0.72, red * 0.95, bevel=0.12), s * 0.62, -0.02, 0.14)
        for y in (-0.38, 0.38):
            a.cyl(s * 0.5, y, -0.04, 0.05, 0.2, tuple(WOODC * 0.7), n=8)
    post(k, 1.15, 0.8, z + 0.12, 1.5, 0.035, BRASS); k.shape(organic.turned([(0.34, 0), (0.18, 0.4)], [col, col], n=14), 1.15, 0.8, z + 1.5, glow=True)
    _lamps(k, 2.35, -1.75, z + 1.95, col)
    return z


def front_trails(k, col):
    """three tall glass tubes with coloured engine trails turning inside, in a wooden frame"""
    z = ground(k, 0, -0.8) - 0.05
    k.shape(organic.slab(6.6, 2.3, 0.4, BAND * 0.9, bevel=0.1), 0, 0.2, z - 0.15)
    m = _metal(k); picks = [ships.TRAIL['ion'][3], ships.TRAIL['violet'][3], ships.TRAIL['rose'][3]]
    for i, x in enumerate((-2.05, 0, 2.05)):
        H = 4.7 + 0.5 * (i == 1)
        arch_wall(k.sub(x, 0, z + 0.2), 2.05, H, 1.5, H - 0.32, 0.7, WOODC * 1.15, y=0.25, p=2.3, bevel=0.07, n=13, legs=2, mat=WOOD)
        k.shape(made_of(organic.slab(1.5, 0.1, H - 1.0, WOODC * 0.5, bevel=0.02), WOOD), x, 0.9, z + 0.2)
        lit_arch(k.sub(x, 0, z + 0.2), 0.86, 1.5, H - 0.32, WOODC * 0.55, WOODC * 0.3, rows=2)
        h = H - 1.35
        for zz in (0.2, 0.2 + h + 0.28):
            m.shape(organic.turned([(0.56, 0), (0.62, 0.06), (0.6, 0.22), (0.5, 0.3)], [BRASS * 0.8, BRASS, BRASS * 1.2, BRASS], n=18), x, 0.1, z + zz)
        t = np.linspace(0, 1, 22); outer, inner = picks[i]
        for turn, c, r in ((0.0, outer, 0.085), (math.pi, mix(outer, inner, 0.6), 0.05)):
            P = np.column_stack([np.cos(t * 13 + turn) * (0.12 + 0.2 * np.sin(t * math.pi)), np.sin(t * 13 + turn) * (0.12 + 0.2 * np.sin(t * math.pi)), 0.5 + t * (h - 0.05)])
            k.shape(organic.tube(P, np.full(22, r), c, n=4, tip=False, bands=0, foot=1.0, mat=PLAIN), x, 0.1, z, glow=True)
        g = organic.turned([(0.47, 0.48), (0.47, h + 0.48)], [np.multiply(outer, 0.12)] * 2, n=16); k.glass.soft(g.V + (0, 0, 0), g.F, g.C[:, :3], N=g.N, M=k.M, o=k.p(x, 0.1, z))
        for dx, w in ((-0.27, 0.1), (0.24, 0.05)):                      # two long glints on the glass
            V = np.array([(x + dx - w / 2, -0.32, z + 0.65), (x + dx + w / 2, -0.32, z + 0.65), (x + dx + w / 2, -0.32, z + h + 0.3), (x + dx - w / 2, -0.32, z + h + 0.3)])
            k.glass.soft(V, np.array([(0, 1, 2), (0, 2, 3)]), np.full((4, 3), 0.28), N=np.tile([0, -1.0, 0], (4, 1)), M=k.M, o=k.o)
    b = k.sub(0, 0.12, z + 5.35)
    b.shape(made_of(organic.slab(4.0, 0.2, 0.95, WOODC * 0.8, bevel=0.05), WOOD)); words(b, 'TRAILS', 0, -0.14, 0.17, 0.62, CREAM * 0.92, depth=0.12, glow=True)
    _lamps(k, 3.3, -0.35, z + 2.2, col)
    return z


BUILD = {'hangar': front_hangar, 'paints': front_paints, 'cabin': front_cabin, 'trails': front_trails}


# ================================================================ the windmill
def windmill(k, h=8.0):
    """a tapered clay windmill h high to the top of its cap; returns (hub place, a function that builds its sails)"""
    f = h / 8.0
    k.shape(organic.turned([(2.1 * f, -1.2), (1.95 * f, 0.7 * f), (1.8 * f, 0.78 * f), (1.65 * f, 2.4 * f), (1.35 * f, 5.6 * f), (1.5 * f, 5.7 * f), (1.5 * f, 5.95 * f)],
                           [BAND * 0.7, BAND, SAND * 0.95, SAND * 1.0, SAND * 1.1, BAND, BAND * 1.1], n=28))
    k.shape(organic.turned([(1.75 * f, 5.9 * f), (1.7 * f, 6.05 * f), (1.1 * f, 7.0 * f), (0.35 * f, 7.8 * f), (0, 7.95 * f)], [BRICK * 0.6, BRICK * 0.9, BRICK, BRICK * 1.1, BRICK * 1.15], n=28))
    window(k, 0, -1.68 * f, 0.35, 0.95 * f, 1.8 * f, SAND * 0.8); window(k, 0, -1.4 * f, 4.0 * f, 0.5 * f, 0.8 * f, SAND * 0.8)
    k.shape(organic.tube([(0, -0.8 * f, 6.2 * f), (0, -2.1 * f, 6.2 * f)], [0.2 * f, 0.16 * f], WOODC * 0.8, n=8, tip=False))

    def sails(s):
        s.smooth = True; s.ball(0, -0.05, 0, 0.32 * f, tuple(BRASS))
        for i in range(4):
            q = s.sub(0, 0, 0, rot_y(i * math.pi / 2)); L = 3.5 * f
            q.shape(organic.tube([(0, 0, 0), (0, 0, L)], [0.09 * f, 0.06 * f], WOODC, n=6, tip=False))
            u, v = np.meshgrid(np.linspace(0, 1, 4), np.linspace(0, 1, 6)); w = 0.95 * f * (0.75 + 0.25 * v)
            V = np.column_stack([(0.06 * f + u * w).ravel(), (-0.05 - 0.22 * f * np.sin(u * math.pi * 0.9) * np.sin(v * math.pi) + 0.12 * u).ravel(), (0.7 * f + v * (L - 0.75 * f)).ravel()])
            F = np.array([t for r in range(5) for c in range(3) for t in ((r * 4 + c, r * 4 + c + 1, r * 4 + c + 5), (r * 4 + c, r * 4 + c + 5, r * 4 + c + 4))])
            N = vertex_normals(V, F); C = np.where((np.arange(24) // 4 % 2 == 0)[:, None], CREAM, CREAM * 0.92)
            q.shape(Shape(V, F, N, C)); q.shape(Shape(V + (0, 0.015, 0), F[:, ::-1], -N, C * 0.8))
            for zz in (0.72, 2.1, 3.42):
                q.shape(organic.slab(1.0 * f, 0.05, 0.06, WOODC * 0.9, bevel=0.01), 0.5 * f, 0.06, zz * f)
    return (0, -2.15 * f, 6.2 * f), sails


signature.SIGNATURE['shop'] = star_shop
signature.TOP['shop'] = SHOP_TOP
