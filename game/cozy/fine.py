"""The finish of rooms and streets: a Builder that takes the plain boxes, columns and balls halls.py and cities.py are
written with and lays them down as finished shapes. Boxes get soft bevels and a little painted shade at the foot, round
things get round skins, roofs get rows of tiles, and stone, wood and leaves get their own grain. Nothing here changes
where a thing stands or how big it is, so walls, steps and platforms still match their colliders.

Also here: the trees of those places, their distant peaks and skies, and small shared furniture."""
import math
import numpy as np
from . import organic
from .geo import Builder, geodesic, ico, vertex_normals, rot_x, rot_y, rot_z
from .organic import Shape, PLAIN, STONE, WOOD, LEAF

# ---------------------------------------------------------------- templates
_S = np.array([(x, y, z) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], float)     # the 8 corners of a box
_BC = np.repeat(_S, 3, axis=0)                                                          # 24 points: each corner, once per face
_BE = np.tile(np.eye(3), (8, 1))
_BN = _BC * _BE
_BIN = _BC * (1 - _BE)                                                                  # how the bevel pulls each point in


def _box_faces():
    flat, bev = [], []
    for ax in range(3):
        for s in (-1, 1):
            q = [i * 3 + ax for i in range(8) if _S[i][ax] == s]
            flat.append([q[0], q[1], q[3], q[2]])
    for ax in range(3):
        u, w = [a for a in range(3) if a != ax]
        for i in range(8):
            if _S[i][ax] < 0:
                j = next(j for j in range(8) if _S[j][ax] > 0 and _S[j][u] == _S[i][u] and _S[j][w] == _S[i][w])
                bev.append([i * 3 + u, j * 3 + u, j * 3 + w, i * 3 + w])
    bev += [[i * 3, i * 3 + 1, i * 3 + 2] for i in range(8)]
    P = _BC - 0.2 * _BIN

    def tris(polys):
        out = []
        for p in polys:
            for k in range(1, len(p) - 1):
                a, b, c = p[0], p[k], p[k + 1]
                n = np.cross(P[b] - P[a], P[c] - P[a])
                out.append((a, b, c) if n @ (_BN[a] + _BN[b] + _BN[c]) > 0 else (a, c, b))
        return out
    f = tris(flat)
    return np.array(f), np.array(f + tris(bev))


BOX_FLAT, BOX_BEVEL = _box_faces()
_DRUM = {}


def _drum_faces(n, tip):
    """rings of n points: 0 side foot, 1 side top, then (no tip) 2 the rim of the top; the last ring is the underside"""
    if (n, tip) not in _DRUM:
        i = np.arange(n); j = (i + 1) % n
        F = [np.stack([i, j, j + n], 1)] + ([] if tip else [np.stack([i, j + n, i + n], 1)])
        last = 2 * n
        if not tip:
            F += [np.stack([i + n, j + n, j + 2 * n], 1), np.stack([i + n, j + 2 * n, i + 2 * n], 1)]
            k = np.arange(1, n - 1); F.append(np.stack([0 * k + 2 * n, 2 * n + k, 2 * n + k + 1], 1)); last = 3 * n
        k = np.arange(1, n - 1); F.append(np.stack([0 * k + last, last + k + 1, last + k], 1))
        _DRUM[n, tip] = np.concatenate(F)
    return _DRUM[n, tip]


_CIRC = {}


def circle(n):
    if n not in _CIRC:
        a = np.arange(n) / n * math.tau; _CIRC[n] = np.stack([np.cos(a), np.sin(a)], 1)
    return _CIRC[n]


def guess(col, leafy=False):
    """stone, wood or leaves, from a colour: grey is stone, brown is wood, green (only on round things) is leaves"""
    r, g, b = [float(c) for c in col[:3]]
    hi, lo = max(r, g, b), min(r, g, b); sat = (hi - lo) / hi if hi > 0 else 0
    if leafy and g > r * 1.08 and g > b * 1.15:
        return LEAF
    if 0.24 < sat < 0.72 and hi < 0.68 and r > g > b * 1.05 and (g - b) < (r - b) * 0.8:
        return WOOD
    if sat < 0.24 and 0.2 < hi < 0.86:
        return STONE
    return PLAIN


class Fine(Builder):
    """a Builder for lit things. mats: read stone, wood and leaves from the colours (off for candy and glass places)"""
    fine = True

    def __init__(self, mats=True):
        super().__init__()
        self.mats = mats

    def add(self, verts, faces, col, M=None, o=(0, 0, 0), jitter=0.0, rng=None, fix=True, smooth=False):
        nv, nf = len(verts), len(faces)
        if type(col).__name__ == 'Nil':                 # a colour from a silent drawing module: a new-look hall is only being laid out (halls_art.py)
            return
        col = np.asarray(col, float)
        if fix and len(col) == 3 and not smooth:
            c = np.clip(col * rng.uniform(1 - jitter, 1 + jitter), 0, 1) if jitter and rng is not None else col
            if nv == 8 and nf == 6 and tuple(faces[0]) == (0, 3, 2, 1):
                return self._box(np.asarray(verts, float), c, M, o)
            if nv == 6 and nf == 5 and len(faces[2]) == 4:
                return self._roof(np.asarray(verts, float), c, M, o)
            top = len(faces[0])
            if top > 4 and tuple(faces[0]) == tuple(range(top - 1, -1, -1)) and nv in (top + 1, 2 * top) and nf in (top + 1, top + 2):
                return self._drum(np.asarray(verts, float), top, nv == top + 1, c, M, o)
            if isinstance(verts, np.ndarray) and nv in (42, 162, 642) and nf in (80, 320, 1280):
                return self._blob(verts, faces, c, M, o)
        super().add(verts, faces, col, M, o, jitter, rng, fix, smooth or (not fix and nf == nv and nv > 30 and len(faces[0]) == 4))

    def _put(self, V, F, col, k, N, M, o, mat):
        C = np.empty((len(V), 4)); C[:, :3] = np.clip(col[None, :] * k[:, None], 0, 1); C[:, 3] = mat if self.mats else 1.0
        if M is not None:
            M = np.asarray(M, float); V = V @ M.T; N = N @ M.T
        self.S.append((V + np.asarray(o, float), N, C, F))

    def _box(self, v, col, M, o):
        lo, hi = v[0], v[6]
        H = (hi - lo) / 2; mid = (hi + lo) / 2
        a, m, z = np.sort(H * 2)
        thin = a < 0.1 or m < 0.16 or z < 0.45
        b = 0.0 if thin else min(0.16, max(0.015, a * 0.17))
        V = _BC * H - _BIN * b + mid
        t = _BC[:, 2] * 0.5 + 0.5
        tall = H[2] * 2
        k = 1.0 + ((0.16 * t - 0.12) if tall > 0.5 else 0.0) + (0.05 if b else 0)
        k = np.broadcast_to(k, (24,)) if np.ndim(k) == 0 else k
        mat = guess(col)
        if mat == WOOD and m > 1.6:                      # a broad brown sheet is plaster or earth, not a plank
            mat = PLAIN
        if mat == WOOD and H[2] * 2 < z - 1e-6:          # the grain runs upward, so a lying beam goes without it
            mat = PLAIN
        if mat == STONE and (a < 0.12 or m > 3.2):       # nor does a whole wall read as one stone
            mat = PLAIN
        self._put(V, BOX_BEVEL if b else BOX_FLAT, col, k, _BN, M, o, mat)

    def _drum(self, v, n0, tip, col, M, o):
        r = math.hypot(v[0][0], v[0][1]); z0 = v[0][2]; z1 = v[-1][2]
        r2 = 0.0 if tip else math.hypot(v[n0][0], v[n0][1]); h = z1 - z0
        big = max(r, r2)
        n = max(n0, 6 if big < 0.08 else 8 if big < 0.2 else 12 if big < 0.7 else 18 if big < 2.5 else 28)
        if h < 0:                                        # hanging points: keep them as they were
            return super().add(v, [tuple(range(n0 - 1, -1, -1))] + ([(i, (i + 1) % n0, n0) for i in range(n0)] if tip else [tuple(range(n0, 2 * n0))] + [(i, (i + 1) % n0, n0 + (i + 1) % n0, n0 + i) for i in range(n0)]), col, M, o)
        cs = circle(n); up = np.zeros((n, 3)); up[:, 2] = 1
        L = math.hypot(h, r - r2) or 1.0
        side = np.column_stack([cs * (h / L), np.full(n, (r - r2) / L)])

        def ring(q, z):
            return np.column_stack([cs * q, np.full(n, z)])
        b = 0.0 if tip else min(0.1, r2 * 0.25, h * 0.3)
        if tip:
            V = [ring(r, z0), ring(0, z1), ring(r, z0)]; N = [side, side, -up]; K = [0.86, 1.1, 0.6]
        else:
            V = [ring(r, z0), ring(r2 + (r - r2) * b / max(h, 1e-6), z1 - b), ring(r2 - b, z1), ring(r, z0)]; N = [side, side, up, -up]; K = [0.88 if h > 0.5 else 1.0, 1.03, 1.05, 0.7]
        mat = guess(col, True)
        if mat == WOOD and big > 1.6:
            mat = PLAIN
        self._put(np.concatenate(V), _drum_faces(n, tip), col, np.repeat(K, n), np.concatenate(N), M, o, mat)

    def _blob(self, V, F, col, M, o):
        lo, hi = V.min(axis=0), V.max(axis=0); mid = (lo + hi) / 2; H = (hi - lo) / 2
        size = float(H.max()); mat = guess(col, True)
        f = 2 if size < 0.35 else 3 if size < 1.2 else 5
        if size < 0.12:
            f = 1
        D, F2 = geodesic(f)
        seed = float(V[0][0] * 91.7 + V[1][1] * 37.3)
        lump = 0.1 if mat == LEAF and size > 0.3 else 0.07 if mat == STONE and size > 0.25 else 0.0
        w = 1.0 + lump * (np.sin(D @ (3.1, 2.3, 4.1) + seed) + 0.7 * np.sin(D @ (-5.2, 6.1, 3.3) + seed * 1.7)) if lump else 1.0
        P = D * H * (np.asarray(w)[:, None] if lump else 1.0) + mid
        N = vertex_normals(P, F2) if lump else D / np.maximum(H, 1e-6)
        if not lump:
            N = N / np.linalg.norm(N, axis=1)[:, None]
        t = D[:, 2] * 0.5 + 0.5
        self._put(P, F2, col, 0.72 + 0.4 * t if mat == LEAF else 0.86 + 0.2 * t, N, M, o, mat)

    def _roof(self, v, col, M, o):
        """a gable roof as rows of tiles that overlap downhill, with a thick ridge and boarded ends"""
        x, y = v[2][0], v[2][1]; z0 = v[0][2]; h = v[4][2] - z0
        L = math.hypot(x, h); rows = int(np.clip(round(L / 0.62), 3, 9)); cols = int(np.clip(round(2 * y / 1.3), 3, 9))
        rng = np.random.default_rng(int(abs(x * 97 + y * 31 + h * 13) * 10)); lip = 0.11
        V, N, F, K = [], [], [], []

        def quad(p, n, k):
            i = len(V); q = np.asarray(p, float)
            if np.cross(q[1] - q[0], q[2] - q[0]) @ np.asarray(n) < 0:
                q = q[::-1]; k = k[::-1]
            V.extend(q); N.extend([n] * 4); K.extend(k); F.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])
        for s in (-1, 1):
            d = np.array([-s * x / L, 0, h / L]); n = np.array([s * h / L, 0, x / L]); foot = np.array([s * x, 0, z0])
            for r in range(rows):
                a, b = foot + d * L * r / rows - d * (0.18 if r == 0 else 0.05), foot + d * L * (r + 1) / rows
                off = 0.5 * (r % 2)
                e = np.unique(np.clip((np.arange(cols + 1) - off) / cols, 0, 1).tolist() + [0.0, 1.0]) * 2 * y - y
                for y0, y1 in zip(e[:-1], e[1:]):
                    k = rng.uniform(0.86, 1.1); w = lip * rng.uniform(0.85, 1.15); g = 0.02
                    A0, A1 = a + n * w + (0, y0 + g, 0), a + n * w + (0, y1 - g, 0); B0, B1 = b + n * 0.02 + (0, y0 + g, 0), b + n * 0.02 + (0, y1 - g, 0)
                    quad([A0, A1, B1, B0], n * 0.96 - d * 0.1, [k * 1.12, k * 1.12, k * 0.84, k * 0.84])
                    quad([a - n * 0.06 + (0, y0 + g, 0), a - n * 0.06 + (0, y1 - g, 0), A1, A0], -d, [k * 0.6] * 2 + [k * 0.85] * 2)
        i = len(V)
        for s in (-1, 1):                                # the two ends, a hand's breadth inside the tiles
            yy = s * (y - 0.06); t = [(-x, yy, z0), (x, yy, z0), (0, yy, z0 + h)]
            V.extend(t if s < 0 else t[::-1]); N.extend([(0, s, 0)] * 3); K.extend([0.6, 0.6, 0.72] if s < 0 else [0.72, 0.6, 0.6]); F.append((i, i + 1, i + 2)); i += 3
        V.extend([(-x, -y, z0), (x, -y, z0), (x, y, z0), (-x, y, z0)]); N.extend([(0, 0, -1)] * 4); K.extend([0.4] * 4); F.extend([(i, i + 2, i + 1), (i, i + 3, i + 2)])
        self._put(np.array(V, float), np.array(F), col, np.array(K), np.array(N, float), M, o, PLAIN)
        r = 0.13; e = y + 0.05
        self._put(_BC * (r, e, r) - _BIN * 0.05 + (0, 0, z0 + h + 0.05), BOX_BEVEL, col, np.full(24, 0.78), _BN, M, o, PLAIN)


class Glow(Builder):
    """a Builder for unlit things: big round shapes (clouds, haze) get their light and shade painted on"""

    def add(self, verts, faces, col, M=None, o=(0, 0, 0), jitter=0.0, rng=None, fix=True, smooth=False):
        if isinstance(verts, np.ndarray) and len(verts) in (42, 162) and fix and len(col) == 3 and np.ptp(verts[:, 0]) > 1.6:
            lo, hi = verts.min(axis=0), verts.max(axis=0); D, F = geodesic(5)
            P = D * (hi - lo) / 2 + (lo + hi) / 2; seed = float(verts[0][0])
            P = P + D * (hi - lo)[2] * 0.05 * np.sin(D @ (5.0, 4.0, 6.0) + seed)[:, None]
            t = np.clip(D[:, 2:3] * 0.6 + D[:, 0:1] * 0.25 + 0.5, 0, 1); c = np.asarray(col, float)
            C = c * (0.8 + 0.2 * t) * (1 - (1 - t) * (0.06, 0.03, -0.02))
            self.soft(P, F, np.clip(C, 0, 1), N=D, M=M, o=o)
            return
        super().add(verts, faces, col, M, o, jitter, rng, fix, smooth)


# ---------------------------------------------------------------- trees, few triangles each, made once per colour
_TREES = {}


def _fir(col, bark, seed):
    r = np.random.default_rng(seed); col = np.asarray(col, float); parts = [organic.made_of(organic.turned([(0.17, -0.3), (0.12, 1.2)], bark, 6), WOOD)]
    lean = r.uniform(-0.03, 0.03, 2)
    for i in range(4):
        rr = (1.18 - i * 0.25) * r.uniform(0.95, 1.05); z = 0.62 + i * 0.72; h = 1.25 - i * 0.1; t = col * (0.86 + 0.09 * i)
        s = organic.turned([(rr * 0.3, z + 0.2), (rr, z), (rr * 0.52, z + h * 0.42), (0, z + h)], [t * 0.45, t * 1.15, t * 0.92, t * 1.12], n=10, crisp=1.2, wave=(5, 0.09))
        N = s.N * 0.6 + np.array([0, 0, 0.3]) * (s.N[:, 2:3] > 0); N /= np.linalg.norm(N, axis=1)[:, None]
        parts.append(organic.made_of(organic.moved(Shape(s.V, s.F, N, np.clip(s.C, 0, 1)), lean[0] * z, lean[1] * z, 0, R=rot_z(r.uniform(0, 1.2))), LEAF))
    return organic.merge(parts)


def _round(col, bark, seed):
    r = np.random.default_rng(seed); a = r.uniform(0, 6)
    p = np.array([(0, 0, -0.3), (0.05, 0.03, 0.8), (0.1 * math.cos(a), 0.1 * math.sin(a), 1.7), (0.16 * math.cos(a), 0.16 * math.sin(a), 2.3)])
    q = [(0.1, 0.0, 2.75, 1.05, 0.88)] + [(math.cos(a + i * 2.1) * 0.72, math.sin(a + i * 2.1) * 0.72, 2.35 + 0.2 * i, 0.74, 0.86) for i in range(3)]
    return organic.merge([organic.tube(p, [0.27, 0.17, 0.14, 0.1], bark, n=7, flare=0.15, tip=False), organic.crown(q, col, seed, f=2, rough=0.07)])


def tree(b, kind, x, y, z, h, seed=0, col=(0.26, 0.46, 0.28), bark=(0.42, 0.3, 0.2)):
    """a fir or a round tree h high at x, y, z in the Builder b"""
    key = (kind, tuple(np.round(col, 2)), seed % 5)
    if key not in _TREES:
        _TREES[key] = (_fir if kind == 'fir' else _round if kind == 'round' else lambda c, w, s: organic.bare_tree(w, s, s % 3))(col, bark, seed % 5)
    s = _TREES[key]; k = h / float(s.V[:, 2].max()); a = seed * 1.7
    wide = 1.0 + 0.12 * math.sin(seed * 2.3)
    b.soft(s.V * (k * wide, k * wide, k), s.F, s.C, N=s.N, M=rot_z(a), o=(x, y, z))


# ---------------------------------------------------------------- far things, unlit
def peak(gl, x, y, z, r, h, col, haze, seed=0, snow=(0.95, 0.96, 1.0), line=0.62):
    """a far mountain with ridges: haze at its foot, its light side brighter, snow on top"""
    n, m = 18, 6; rng = np.random.default_rng(seed); a = np.arange(n) / n * math.tau; ph = rng.uniform(0, 6, 3)
    ridge = 1 + 0.16 * np.sin(a * 3 + ph[0]) + 0.1 * np.sin(a * 5 + ph[1]) + 0.05 * np.sin(a * 9 + ph[2])
    V, C = [], []; col, haze, snow = [np.asarray(c, float) for c in (col, haze, snow)]
    for i in range(m):
        t = i / (m - 1); q = r * (1 - t) ** 1.15 * (1 + (ridge - 1) * (0.4 + t))
        zz = z + h * t * (1 + 0.05 * np.sin(a * 4 + ph[1]) * (t < 1))
        V.append(np.stack([x + np.cos(a) * q, y + np.sin(a) * q, zz], 1))
        light = 1.0 + 0.16 * np.cos(a - 0.7) + 0.5 * (ridge - 1)
        c = haze * (1 - t) ** 1.5 + col * (1 - (1 - t) ** 1.5)
        s = np.clip((t - line + 0.4 * (ridge - 1)) * 6, 0, 1) if snow is not None else np.zeros(n)
        C.append(np.clip((c[None] * (1 - s[:, None]) + snow * s[:, None]) * light[:, None] ** min(1, t * 2), 0, 1))
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel()
    A, B = i * n + j, i * n + (j + 1) % n
    V = np.concatenate(V); F = np.concatenate([np.stack([A, B, B + n], 1), np.stack([A, B + n, A + n], 1)])
    gl.soft(V, F, np.concatenate(C), N=np.tile([0, 0, 1.0], (len(V), 1)))


def dome(gl, R, low, horizon, zenith, sun=None, n=48, rows=20):
    """the inside of the sky around the origin, its foot at height low; sun: (direction, colour, how wide its warmth spreads)"""
    e = np.linspace(-0.12, 1, rows) * math.pi / 2; a = np.arange(n) / n * math.tau
    E, A = np.meshgrid(e, a, indexing='ij'); D = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1).reshape(-1, 3)
    t = np.clip(np.sin(np.clip(E.ravel(), 0, 9)), 0, 1)[:, None] ** 0.62
    C = np.asarray(horizon, float) * (1 - t) + np.asarray(zenith, float) * t
    if sun is not None:
        d = np.asarray(sun[0], float); d = d / np.linalg.norm(d); g = np.clip(D @ d, 0, 1)[:, None] ** sun[2]
        C = C + (np.asarray(sun[1], float) - C) * g * sun[3]
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel()
    P, Q = i * n + j, i * n + (j + 1) % n
    gl.soft(D * R + (0, 0, low), np.concatenate([np.stack([P, Q + n, Q], 1), np.stack([P, P + n, Q + n], 1)]), np.clip(C, 0, 1), N=-D)


def orb(gl, at, r, col, edge=None, glow=None, sky=None, spread=2.6):
    """a sun or moon seen from the origin: a clean round disc, with a soft halo that melts into the sky colour"""
    at = np.asarray(at, float); d = at / np.linalg.norm(at); u = np.cross((0, 0, 1.0), d); u /= np.linalg.norm(u); w = np.cross(d, u); n = 48; c = circle(n)
    rim = c[:, :1] * u + c[:, 1:] * w; col = np.asarray(col, float); edge = col if edge is None else np.asarray(edge, float)

    def disc(rs, cs, back):
        V = np.concatenate([at * back + rim * q for q in rs]); C = np.concatenate([np.broadcast_to(k, (n, 3)) for k in cs])
        i = np.arange(n); j = (i + 1) % n
        F = np.concatenate([np.stack([p * n + i, p * n + j, (p + 1) * n + j], 1) for p in range(len(rs) - 1)] + [np.stack([p * n + i, (p + 1) * n + j, (p + 1) * n + i], 1) for p in range(len(rs) - 1)])
        gl.soft(V, F, C, N=np.tile(-d, (len(V), 1)))
    disc([0.0, r * 0.7, r], [col, col, edge], 1.0)
    return d


def cloud(gl, x, y, z, s, col, under, seed=0, turn=0.0):
    """a soft heap of cloud, flat underneath, painted lit from above"""
    rng = np.random.default_rng(seed); col, under = np.asarray(col, float), np.asarray(under, float); D, F = geodesic(3); ca, sa = math.cos(turn), math.sin(turn)
    for i in range(5):
        u = (i - 2) * 0.62 + rng.uniform(-0.12, 0.12); r = (1.0 - 0.24 * abs(i - 2)) * rng.uniform(0.85, 1.1)
        P = D * (r * 1.05, r * 0.9, r * 0.62); P[:, 2] = np.maximum(P[:, 2], -0.16 * r); v = rng.uniform(-0.15, 0.15)
        t = np.clip((P[:, 2] / r + 0.16) / 0.72, 0, 1)[:, None] ** 0.7
        Q = np.stack([(P[:, 0] + u) * ca - (P[:, 1] + v) * sa, (P[:, 0] + u) * sa + (P[:, 1] + v) * ca, P[:, 2]], 1)
        gl.soft(Q * s, F, under * (1 - t) + col * t, N=D, o=(x, y, z))


# ---------------------------------------------------------------- open ground
def ground_sheet(b, xs, ys, H, paint, mat=PLAIN, close=True):
    """rolling ground from a grid of heights H[x][y], softly shaded; paint(x, y, z, up) gives the colours"""
    nx, ny = len(xs), len(ys); X, Y = np.meshgrid(xs, ys, indexing='ij')
    V = np.stack([X, Y, H], -1).reshape(-1, 3).astype(float); i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing='ij'); a = (i * ny + j).ravel()
    F = np.concatenate([np.stack([a, a + ny, a + ny + 1], 1), np.stack([a, a + ny + 1, a + 1], 1)])
    N = vertex_normals(V, F); C = np.ones((len(V), 4)); C[:, :3] = np.clip(paint(V[:, 0], V[:, 1], V[:, 2], N[:, 2]), 0, 1); C[:, 3] = mat
    if hasattr(b, 'parts'):                      # a city: hand each square its own piece
        cen = V[F].mean(axis=1); key = np.floor(cen[:, :2] / b.size).astype(int)
        for k in sorted(set(map(tuple, key))):
            f = F[(key == k).all(axis=1)]; use, inv = np.unique(f, return_inverse=True)
            b._get((k[0] + 0.5) * b.size, (k[1] + 0.5) * b.size).soft(V[use], inv.reshape(-1, 3), C[use], N=N[use])
    else:
        b.soft(V, F, C, N=N)


def stream(gl, pts, w, deep, light):
    """still water along a line of points, paler toward its banks"""
    P = np.asarray(pts, float); T = np.gradient(P, axis=0); S = np.stack([T[:, 1], -T[:, 0]], 1); S /= np.linalg.norm(S, axis=1)[:, None]
    q = np.array([-1, -0.7, 0, 0.7, 1]); V = (P[:, None, :2] + S[:, None] * q[None, :, None] * w); V = np.concatenate([V, np.broadcast_to(P[:, None, 2:], V.shape[:2] + (1,))], -1)
    k = np.abs(q)[None, :, None] ** 3 * 0.8 + 0.12 * np.sin(np.arange(len(P)) * 1.3)[:, None, None]; C = np.asarray(deep) * (1 - k) + np.asarray(light) * k
    n = len(P); i, j = np.meshgrid(np.arange(n - 1), np.arange(4), indexing='ij'); a = (i * 5 + j).ravel()
    gl.soft(V.reshape(-1, 3), np.concatenate([np.stack([a, a + 1, a + 6], 1), np.stack([a, a + 6, a + 5], 1)]), np.clip(C.reshape(-1, 3), 0, 1), N=np.tile([0, 0, 1.0], (n * 5, 1)))


def falls(gl, x, y, z, w, h):
    """a waterfall facing -y: long soft streaks, a rounded lip and mist at the foot"""
    n, m = 40, 9; u = np.linspace(-1, 1, n); t = np.linspace(0, 1, m); U, T = np.meshgrid(u, t, indexing='ij')
    s = 0.5 + 0.28 * np.sin(U * 31) + 0.2 * np.sin(U * 17 + 1) + 0.1 * np.sin(U * 53)
    V = np.stack([x + U * w / 2 * (1 + 0.07 * np.sin(T * 5)), y + 1.6 * T ** 4 - 0.25 * s, z + h * T], -1).reshape(-1, 3)
    a, b, c = np.array([0.55, 0.74, 0.86]), np.array([0.9, 0.96, 1.0]), np.array([0.9, 0.94, 0.97]); mist = np.clip(1 - T * 5, 0, 1)[..., None]
    C = (a * (1 - s[..., None]) + b * s[..., None]) * (1 - mist) + c * mist
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'); k = (i * m + j).ravel()
    gl.soft(V, np.concatenate([np.stack([k, k + m, k + m + 1], 1), np.stack([k, k + m + 1, k + 1], 1)]), np.clip(C.reshape(-1, 3), 0, 1), N=np.tile([0, -1.0, 0], (len(V), 1)))
    for i in range(5):
        cloud(gl, x + (i - 2) * w * 0.22, y - 1.2, z + 0.5, 1.5, (0.96, 0.98, 1.0), (0.8, 0.88, 0.94), seed=i)


def tuft(b, x, y, z, col, seed=0, s=1.0):
    """a tuft of tall grass: seven bent blades seen from both sides"""
    key = ('tuft', tuple(np.round(col, 2)), seed % 6)
    if key not in _TREES:
        r = np.random.default_rng(seed); V, F, K = [], [], []
        for i in range(7):
            a = i * 0.9 + r.uniform(0, 0.5); h = r.uniform(0.35, 0.72); d = np.array([math.cos(a), math.sin(a), 0]); q = np.array([-d[1], d[0], 0]) * 0.035; o = len(V); p = d * 0.05
            V += [p - q, p + q, p + d * h * 0.18 + (0, 0, h * 0.62) - q * 0.8, p + d * h * 0.18 + (0, 0, h * 0.62) + q * 0.8, p + d * h * 0.52 + (0, 0, h)]; K += [0.55, 0.55, 1.0, 1.0, 1.35]
            f = [(o, o + 1, o + 3), (o, o + 3, o + 2), (o + 2, o + 3, o + 4)]; F += f + [t[::-1] for t in f]
        V = np.array(V); C = np.clip(np.asarray(col) * np.array(K)[:, None], 0, 1); _TREES[key] = Shape(V, np.array(F), np.tile([0, 0, 1.0], (len(V), 1)), C)
    q = _TREES[key]; b.soft(q.V * s, q.F, q.C, N=q.N, M=rot_z(seed * 1.3), o=(x, y, z - 0.03))


def flowers(b, x, y, ground, col, seed=0):
    """a patch of six small flowers on stems, on ground(x, y)"""
    r = np.random.default_rng(seed); D, F = geodesic(1); c = np.asarray(col, float)
    for i in range(6):
        px, py = x + r.uniform(-0.9, 0.9), y + r.uniform(-0.9, 0.9); z = ground(px, py); h = r.uniform(0.25, 0.42)
        s = organic.turned([(0.02, -0.05), (0.02, h)], (0.3, 0.46, 0.22), 4); b.soft(s.V, s.F, s.C, N=s.N, o=(px, py, z))
        f = organic.turned([(0.03, h), (0.13, h + 0.06), (0.11, h + 0.07), (0, h + 0.03)], [c * 0.8, c * 1.15, c * 1.1, (0.98, 0.84, 0.4)], 8, crisp=9, wave=(5, 0.2)); b.soft(f.V, f.F, np.clip(f.C, 0, 1), N=f.N * 0.3 + (0, 0, 0.8), o=(px, py, z))


def lake(gl, x, y, z, r, deep, light):
    """still water, deep in the middle and pale at the shore"""
    n = 40; c = circle(n); V, C = [(x, y, z)], [np.asarray(deep, float)]
    for t, s in ((0.45, 0.1), (0.7, 0.45), (0.86, 0.85), (1.0, 1.0)):
        V += [(x + p[0] * r * t, y + p[1] * r * t, z) for p in c]; C += [np.asarray(deep) * (1 - s) + np.asarray(light) * s] * n
    i = np.arange(n); j = (i + 1) % n; F = [np.stack([0 * i, 1 + i, 1 + j], 1)]
    for q in range(3):
        a = 1 + q * n; F += [np.stack([a + i, a + n + i, a + n + j], 1), np.stack([a + i, a + n + j, a + j], 1)]
    gl.soft(np.array(V, float), np.concatenate(F), np.array(C), N=np.tile([0, 0, 1.0], (len(V), 1)))


def far_tower(x, y, w, h, haze, col, seed=0):
    """the parts of soft() for a slim far tower that comes out of the haze, narrower toward its top"""
    s = organic.turned([(w * 0.62, -2), (w * 0.6, h * 0.55), (w * 0.44, h * 0.58), (w * 0.42, h * 0.85), (w * 0.2, h * 0.88), (0, h * (1.08 + 0.1 * (seed % 3)))], [haze, haze * 0.5 + col * 0.5, col * 0.9, col, col * 1.1, col * 1.2], 6)
    return s.V + (x, y, 0), s.F, np.clip(s.C, 0, 1), s.N
