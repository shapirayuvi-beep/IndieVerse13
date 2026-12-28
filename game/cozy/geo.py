"""Procedural geometry: planet terrain, simple shapes and a mesh builder.
Colour lives in the vertices. Ground, rock and plants share smooth normals; boxes and crystals keep flat faces."""
import math
import numpy as np
from panda3d.core import (GeomVertexFormat, GeomVertexArrayFormat, GeomVertexData, Geom, GeomTriangles, GeomNode, Vec3, InternalName, LMatrix4f)
from .data import c as hexc

_af = GeomVertexArrayFormat()
_af.add_column(InternalName.get_vertex(), 3, Geom.NT_float32, Geom.C_point)
_af.add_column(InternalName.get_normal(), 3, Geom.NT_float32, Geom.C_normal)
_af.add_column(InternalName.get_color(), 4, Geom.NT_float32, Geom.C_color)
FMT = GeomVertexFormat.register_format(GeomVertexFormat(_af))


from .ahead import breathe

_NO_MOUNT = bool(__import__('os').environ.get('COZY_NO_MOUNT'))   # test switch: the old, smooth worlds


def _rng(seed):
    return np.random.default_rng(seed)


# ---------------- terrain ----------------
class Terrain:
    """Height field over the sphere, the same function for the mesh and for walking."""

    def __init__(self, p):
        self.p = p
        self.R = p['radius']
        self.amp = p['amp']
        r = _rng(p['seed'])
        n = 14
        v = r.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]
        self.dirs = v
        self.freq = r.uniform(2.5, 11.0, n)
        self.phase = r.uniform(0, math.tau, n)
        self.wt = (1.0 / self.freq) ** 0.9
        self.wt /= self.wt.sum()
        self.village = None  # unit vector, set by world
        self.flat_r = 0.44   # angular radius of the flat village area
        self.plots = []      # level places for the big landmarks, see add_plot

    # metres from a plot's centre: level up to the first, back to the natural ground at the second
    PLOT_LEVEL, PLOT_BLEND = 12.0, 16.0

    def add_plot(self, d, level=PLOT_LEVEL, blend=PLOT_BLEND, keep_height=False):
        """Make a level place around direction d. It sits at village height, or at the ground's own height with
        keep_height. Call it before the mesh is made: the mesh and walking read the same function."""
        d = np.asarray(d, float); d = d / np.linalg.norm(d)
        n0 = float(self.height_arr(d[None, :])[1][0]) if keep_height else 0.0
        self.plots.append((d, level / self.R, blend / self.R, n0))

    def plot_weight(self, d, plot):
        """1 on the level place, 0 outside its blend"""
        ang = np.arccos(np.clip(d @ plot[0], -1, 1))
        t = np.clip((ang - plot[1]) / (plot[2] - plot[1]), 0, 1)
        return 1 - t * t * (3 - 2 * t)

    def on_plot(self, d):
        """is direction d on the level part of a plot (where only the landmark may stand)?"""
        return any(float(np.dot(d, q[0])) > math.cos(q[1]) for q in self.plots)

    def raw(self, d):
        """d: (N,3) unit vectors -> noise in about [-1, 1]"""
        s = np.sin(d @ self.dirs.T * self.freq + self.phase) @ self.wt
        ridge = 1 - np.abs(np.sin(d @ self.dirs[:3].T * self.freq[:3] * 0.7 + self.phase[:3])).mean(axis=1)
        return (s * 2.0 + (ridge - 0.5) * 0.3)

    def flat_weight(self, d):
        if self.village is None:
            return np.ones(len(d))
        ang = np.arccos(np.clip(d @ self.village, -1, 1))
        t = np.clip((ang - self.flat_r * 0.55) / (self.flat_r * 0.6), 0, 1)
        return t * t * (3 - 2 * t)

    # how tall each world's mountain ranges stand (share of the radius); 0 = none
    MOUNT = {'hearth': 0.34, 'lumen': 0.31, 'bazaar': 0.24, 'ironpeak': 0.44, 'hollowmoon': 0.31, 'bloomfall': 0.3,
             'kettle': 0.26, 'tessera': 0.22, 'skyhop': 0.38}

    def _ranges(self):
        """mountain ranges in a loose crown behind the village (seen on the horizon from it) and one big massif on the far
        side (the planet's silhouette from space). Built once the village direction is known."""
        if getattr(self, '_rg_for', None) is self.village:
            return self._rg
        self._rg_for = self.village
        self._rg = []
        if self.village is None or self.MOUNT.get(self.p.get('id'), 0) <= 0:
            return self._rg
        r = _rng(self.p['seed'] + 404)
        vd = np.asarray(self.village, float)
        a = np.cross(vd, [0.3, 0.2, 0.93]); a /= np.linalg.norm(a)
        b = np.cross(vd, a)
        n = 3 + int(r.integers(0, 2))
        start = r.uniform(0, math.tau)
        for k in range(n):
            br = start + k * math.tau / n + r.uniform(-0.4, 0.4)
            ang = r.uniform(0.76, 0.92)
            t = a * math.cos(br) + b * math.sin(br)
            c = vd * math.cos(ang) + t * math.sin(ang); c /= np.linalg.norm(c)
            along = np.cross(c, t); along /= np.linalg.norm(along)          # ranges run around the village, not toward it
            across = np.cross(along, c); across /= np.linalg.norm(across)
            self._rg.append((c, along, across, r.uniform(0.34, 0.6), r.uniform(0.11, 0.16), r.uniform(0.75, 1.0)))
        c = -vd + a * r.uniform(-0.4, 0.4); c /= np.linalg.norm(c)
        along = np.cross(c, a); along /= np.linalg.norm(along)
        self._rg.append((c, along, np.cross(along, c), 0.75, 0.3, 1.25))
        self._rdirs = r.normal(size=(3, 3)); self._rdirs /= np.linalg.norm(self._rdirs, axis=1)[:, None]
        return self._rg

    def mountains(self, d):
        """extra height of the mountain ranges, in units of R * amp (0 near the village)"""
        rg = self._ranges()
        if not rg or _NO_MOUNT:
            return np.zeros(len(d))
        ang = np.arccos(np.clip(d @ np.asarray(self.village, float), -1, 1))
        t = np.clip((ang - 0.56) / 0.2, 0, 1)
        if not t.any():
            return np.zeros(len(d))          # all of it is near the village, where there are no mountains
        m = np.zeros(len(d))
        for c, along, across, la, wa, hk in rg:
            x = d @ along; y = d @ across; f = d @ c
            g = np.exp(-(x / la) ** 2 - (y / wa) ** 2) * (f > 0)
            m = np.maximum(m, g ** 0.85 * hk)
        rid = 1 - np.abs(np.sin(d @ self._rdirs.T * np.array([23.0, 37.0, 53.0]) + np.array([0.4, 1.9, 3.1])))
        rid = rid[:, 0] * 0.5 + rid[:, 1] * 0.32 + rid[:, 2] * 0.18
        m = m * (0.62 + 0.55 * rid) - 0.06 * (m > 0)
        m = np.clip(m, 0, None)
        k = self.MOUNT.get(self.p.get('id'), 0) / max(self.amp, 1e-3)
        return m * t * t * (3 - 2 * t) * k

    def height_arr(self, d):
        n = self.raw(d)
        w = self.flat_weight(d)
        n = n * w + self.mountains(d)
        for q in self.plots:
            k = self.plot_weight(d, q)
            n = n * (1 - k) + q[3] * k
        return self.R * (1 + self.amp * n), n

    def height(self, v):
        """v: Vec3 or tuple (any length) -> surface radius along that direction"""
        key = (float(v[0]), float(v[1]), float(v[2]))
        last = getattr(self, '_last', None)      # props ask twice for the same spot: may I stand here, and how high is it
        if last is not None and last[0] == key and last[1] == len(self.plots) and last[2] is self.village:
            return last[3]
        d = np.array(key, dtype=float)
        l = np.linalg.norm(d)
        if l < 1e-9:
            return self.R
        h, _ = self.height_arr((d / l)[None, :])
        self._last = (key, len(self.plots), self.village, float(h[0]))
        return self._last[3]


def icosphere(level):
    t = (1 + 5 ** 0.5) / 2
    verts = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
             (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    verts = [np.array(v, float) / np.linalg.norm(v) for v in verts]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(level):
        cache = {}
        nf = []

        def mid(a, b):
            k = (a, b) if a < b else (b, a)
            if k not in cache:
                m = verts[a] + verts[b]; verts.append(m / np.linalg.norm(m)); cache[k] = len(verts) - 1
            return cache[k]
        for a, b, cc in faces:
            ab, bc, ca = mid(a, b), mid(b, cc), mid(cc, a)
            nf += [(a, ab, ca), (b, bc, ab), (cc, ca, bc), (ab, bc, ca)]
        faces = nf
    return np.array(verts), np.array(faces)


_ICO = {}


def ico(level):
    if level not in _ICO:
        _ICO[level] = icosphere(level)
    return _ICO[level]


_GEO = {}


def geodesic(f):
    """a round ball whose triangle count (20 f^2) can be picked finely: f=3 gives 180, f=4 gives 320"""
    if f not in _GEO:
        V0, F0 = ico(0)
        key, V, F = {}, [], []

        def at(p):
            k = tuple(np.round(p, 6))
            if k not in key:
                key[k] = len(V); V.append(p / np.linalg.norm(p))
            return key[k]
        for a, b, c in F0:
            A, B, C = V0[a], V0[b], V0[c]
            g = {(i, j): at(A + (B - A) * i / f + (C - A) * j / f) for i in range(f + 1) for j in range(f + 1 - i)}
            for i in range(f):
                for j in range(f - i):
                    F.append((g[i, j], g[i + 1, j], g[i, j + 1]))
                    if i + j < f - 1:
                        F.append((g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]))
        _GEO[f] = (np.array(V), np.array(F))
    return _GEO[f]


def vertex_normals(V, F):
    """one soft normal per vertex: the average of the faces around it, big faces counting more"""
    breathe()
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vn = np.stack([np.bincount(F.ravel(), np.repeat(fn[:, k], 3), len(V)) for k in range(3)], axis=1)
    ln = np.linalg.norm(vn, axis=1); ln[ln == 0] = 1
    return vn / ln[:, None]


def weld(pos, nrm, col):
    """loose triangles (three corners each) to shared corners: the same picture, far fewer points for the card to work out"""
    a = np.round(np.concatenate([pos, nrm, col], 1) * 20000).astype(np.int64)
    key = a @ np.random.default_rng(5).integers(-2**40, 2**40, a.shape[1]) if len(a) else a
    _, first, back = np.unique(key, return_index=True, return_inverse=True)
    return pos[first], nrm[first], col[first], back.reshape(-1, 3)


def make_geom(pos, nrm, col, name='mesh', idx=None):
    """pos, nrm: (N,3) float; col: (N,4) float; triangles are consecutive triplets, or (T,3) indices in idx."""
    n = len(pos)
    vd = GeomVertexData(name, FMT, Geom.UH_static)
    vd.unclean_set_num_rows(n)
    data = np.empty((n, 10), dtype=np.float32)
    data[:, 0:3] = pos; data[:, 3:6] = nrm; data[:, 6:10] = col
    vd.modify_array(0).modify_handle().copy_data_from(data.tobytes())
    tris = GeomTriangles(Geom.UH_static)
    idx_type = Geom.NT_uint32 if n > 65000 else Geom.NT_uint16
    tris.set_index_type(idx_type)
    ia = tris.modify_vertices()
    ix = np.arange(n) if idx is None else np.asarray(idx).ravel()
    ia.unclean_set_num_rows(len(ix))
    ia.modify_handle().copy_data_from(ix.astype(np.uint32 if idx_type == Geom.NT_uint32 else np.uint16).tobytes())
    g = Geom(vd); g.add_primitive(tris)
    node = GeomNode(name); node.add_geom(g)
    return node


def _fields(p, V, P, n):
    """a soft brightness pattern drawn into the ground of some worlds: ripples in the sand, stripes on the fields"""
    d = P + 6.0 * np.sin(P[:, [1, 2, 0]] * 0.11)
    if p['id'] == 'kettle':       # ploughed stripes on the gentle ground
        s = np.sin(d @ np.array([0.62, 0.5, 0.35]) * 1.35)
        return 1 + 0.09 * s * np.clip(1.2 - np.abs(n) * 1.5, 0, 1)
    if p['id'] == 'bazaar':       # wind ripples
        return 1 + 0.05 * np.sin(d @ np.array([0.3, 0.75, 0.55]) * 1.7)
    return np.ones(len(V))


def planet_mesh(terrain, level=5, sea=None):
    """the ground of a planet: one smooth skin whose colours melt into each other"""
    p = terrain.p
    V, F = ico(level)
    h, n = terrain.height_arr(V)
    P = V * h[:, None]
    N = vertex_normals(P, F)
    slope = (N * V).sum(axis=1)  # 1 flat, 0 cliff
    low, high, rock, accent = [np.array(hexc(x)) for x in p['ground']]
    # broad drifts of colour, about 10 to 20 m wide, so the ground never looks like one flat paint
    drift = (np.sin(P @ np.array([0.21, 0.13, 0.17]) * 1.9 + 1.3) * np.sin(P @ np.array([-0.11, 0.19, 0.07]) * 2.6)
             + 0.5 * np.sin(P @ np.array([0.33, -0.27, 0.41]) * 1.7 + 0.6))
    t = np.clip((n + 0.6 + drift * 0.16) / 1.6, 0, 1)[:, None]
    t = t * t * (3 - 2 * t)
    col = low * (1 - t) + high * t
    # paler, drier tops on the gentle hills
    dry = np.clip((n - 0.25) / 0.6, 0, 1)[:, None] * 0.22
    col = col * (1 - dry) + (high * 0.6 + np.array([0.9, 0.84, 0.66]) * 0.4) * dry
    # a breath of the accent colour where the drifts meet
    bloom = np.clip(drift - 0.75, 0, 1)[:, None] * 0.35 * (slope > 0.9)[:, None]
    col = col * (1 - bloom) + accent * bloom
    # sunlit peaks: a lighter, slightly warm cap on the highest ground
    peak = np.clip((n - 0.55) / 0.35, 0, 1)[:, None] * 0.4
    col = col * (1 - peak) + (high * 0.6 + np.array([0.9, 0.87, 0.8]) * 0.4) * peak
    steep = np.clip((0.93 - slope) / 0.16, 0, 1)[:, None]
    col = col * (1 - steep) + rock * (0.85 + 0.15 * np.clip(n, -1, 1)[:, None]) * steep
    # hollows darker, ridges lighter: how far a point stands above the ones around it
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    cnt = np.bincount(E[:, 0], minlength=len(V))
    around = np.bincount(E[:, 0], h[E[:, 1]], len(V)) / cnt
    col *= (1 + np.clip((h - around) * 2.2, -0.16, 0.12))[:, None]
    col *= (0.82 + 0.18 * np.clip((n + 0.7) / 1.2, 0, 1))[:, None]
    col *= _fields(p, V, P, n)[:, None]
    if sea is not None:
        sand = np.array([0.86, 0.78, 0.56]) * 0.7 + low * 0.3
        shore = np.clip(1 - (h - sea) / (terrain.R * 0.012), 0, 1)[:, None]
        col = col * (1 - shore) + sand * shore
        under = np.clip((sea - h) / 0.5, 0, 1)[:, None]
        col = col * (1 - under) + (col * 0.55 + np.array([0.03, 0.075, 0.09])) * under
    cc = np.ones((len(V), 4)); cc[:, :3] = np.clip(col, 0, 1)
    return make_geom(P, N, cc, p['id'], F)


# ---------------- props ----------------
def basis_from_up(up, around=0.0):
    a, b, c = float(up[0]), float(up[1]), float(up[2])
    k = math.sqrt(a * a + b * b + c * c); a, b, c = a / k, b / k, c / k
    x = (-b, a, 0.0) if abs(c) < 0.9 else (0.0, -c, b)             # across the up line, then a second line across both
    k = math.sqrt(x[0] * x[0] + x[1] * x[1] + x[2] * x[2]); x0, x1, x2 = x[0] / k, x[1] / k, x[2] / k
    y0, y1, y2 = b * x2 - c * x1, c * x0 - a * x2, a * x1 - b * x0
    ca, sa = math.cos(around), math.sin(around)
    return np.array([[x0 * ca + y0 * sa, y0 * ca - x0 * sa, a], [x1 * ca + y1 * sa, y1 * ca - x1 * sa, b],
                     [x2 * ca + y2 * sa, y2 * ca - x2 * sa, c]])  # columns: local x, y, z(up)


def _rgba(col, n):
    """any colour, or list of colours, as (n, 4)"""
    c = np.clip(np.asarray(col, float), 0, 1)
    out = np.ones((n, 4)); out[:, :c.shape[-1]] = c
    return out


class Builder:
    """Collect triangles; transform with a 3x3 basis + offset. add() makes flat faces with one colour per call;
    soft() takes a ready skin with its own normals and a colour per vertex, and shares vertices between triangles."""

    def __init__(self):
        self.P, self.C, self.N = [], [], []
        self.S = []     # soft skins: (positions, normals, colours, triangle indices)

    def tris(self):
        """how many triangles are in here"""
        return sum(len(x) for x in self.P) + sum(len(x[3]) for x in self.S)

    def soft(self, V, F, col, N=None, M=None, o=(0, 0, 0)):
        """V (n,3), F (t,3) wound outward, col (3,), (n,3) or (n,4) (the 4th is the material, organic.py), N (n,3) or None for soft normals from the shape itself"""
        breathe()
        V = np.asarray(V, float); F = np.asarray(F)
        N = vertex_normals(V, F) if N is None else np.asarray(N, float)
        if M is not None:
            M = np.asarray(M, float)
            V = V @ M.T; N = N @ M.T
        self.S.append((V + np.asarray(o, float), N, _rgba(col, len(V)), F))

    def tri(self, a, b, cc, col):
        self.P.append(np.array([a, b, cc], float)[None]); self.C.append(np.asarray(col, float)[None]); self.N.append(None)

    def add(self, verts, faces, col, M=None, o=(0, 0, 0), jitter=0.0, rng=None, fix=True, smooth=False):
        breathe()
        V = np.asarray(verts, float)
        if M is not None:
            V = V @ np.asarray(M).T
        V = V + np.asarray(o, float)
        tris = []
        for f in faces:  # fan-triangulate polygons
            for k in range(1, len(f) - 1):
                tris.append((f[0], f[k], f[k + 1]))
        T = np.array(tris, dtype=np.int64)
        I0, I1, I2 = T[:, 0], T[:, 1].copy(), T[:, 2].copy()
        A, B, C = V[I0], V[I1], V[I2]
        if fix:  # make every triangle point away from the shape's centre
            n = np.cross(B - A, C - A)
            flip = ((n * ((A + B + C) / 3 - V.mean(axis=0))).sum(axis=1) < 0)
            I1, I2 = np.where(flip, I2, I1), np.where(flip, I1, I2)
            B, C = V[I1], V[I2]
        P = np.stack([A, B, C], axis=1)
        cols = np.tile(np.asarray(col, float), (len(T), 1))
        if jitter and rng is not None:
            cols = np.clip(cols * rng.uniform(1 - jitter, 1 + jitter, (len(T), 1)), 0, 1)
        Nrm = None
        if smooth:
            fn = np.cross(B - A, C - A)
            vn = np.zeros_like(V)
            for I in (I0, I1, I2):
                np.add.at(vn, I, fn)
            ln = np.linalg.norm(vn, axis=1); ln[ln == 0] = 1
            vn /= ln[:, None]
            Nrm = np.stack([vn[I0], vn[I1], vn[I2]], axis=1)
        self.P.append(P); self.C.append(cols); self.N.append(Nrm)

    def node(self, name='props'):
        breathe()
        if not self.P and not self.S:
            return GeomNode(name)
        P = np.concatenate(self.P) if self.P else np.zeros((0, 3, 3))  # (T,3,3)
        fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        ln = np.linalg.norm(fn, axis=1); ln[ln == 0] = 1
        fn /= ln[:, None]
        N = np.repeat(fn[:, None, :], 3, axis=1)
        if any(x is not None for x in self.N):
            Ns = list(self.N) + [None] * (len(self.P) - len(self.N))
            i = 0
            for p, nn in zip(self.P, Ns):
                if nn is not None:
                    N[i:i + len(p)] = nn
                i += len(p)
        C = np.concatenate(self.C) if self.C else np.zeros((0, 3))
        cc = np.ones((len(P) * 3, 4)); cc[:, :3] = np.repeat(C, 3, axis=0)
        if not self.S:
            return make_geom(P.reshape(-1, 3), N.reshape(-1, 3), cc, name)
        base = len(cc) + np.concatenate([[0], np.cumsum([len(x[0]) for x in self.S])[:-1]]).astype(int)
        sc = np.concatenate([x[2] for x in self.S])
        idx = np.concatenate([np.arange(len(cc)).reshape(-1, 3)] + [x[3] + k for x, k in zip(self.S, base)])
        return make_geom(np.concatenate([P.reshape(-1, 3)] + [x[0] for x in self.S]),
                         np.concatenate([N.reshape(-1, 3)] + [x[1] for x in self.S]), np.concatenate([cc, sc]), name, idx)


# primitive shapes in local space (z up); faces wound counter-clockwise seen from outside
def box(sx, sy, sz, z0=0.0):
    x, y = sx / 2, sy / 2
    v = [(-x, -y, z0), (x, -y, z0), (x, y, z0), (-x, y, z0), (-x, -y, z0 + sz), (x, -y, z0 + sz), (x, y, z0 + sz), (-x, y, z0 + sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def cone(r, h, n=7, z0=0.0, r2=0.0):
    v = [(r * math.cos(i / n * math.tau), r * math.sin(i / n * math.tau), z0) for i in range(n)]
    if r2 > 0:
        v += [(r2 * math.cos(i / n * math.tau), r2 * math.sin(i / n * math.tau), z0 + h) for i in range(n)]
        f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    else:
        v += [(0, 0, z0 + h)]
        f = [tuple(range(n - 1, -1, -1))] + [(i, (i + 1) % n, n) for i in range(n)]
    return v, f


def cylinder(r, h, n=8, z0=0.0):
    return cone(r, h, n, z0, r2=r)


def blob(r, level=1, seed=0, squash=1.0, z0=0.0):
    V, F = ico(level)
    rr = _rng(seed)
    V = V * (r * rr.uniform(0.85, 1.12, (len(V), 1)))
    V[:, 2] = V[:, 2] * squash + z0
    return V, [tuple(f) for f in F]


def octa(r, h, z0=0.0):
    v = [(r, 0, z0 + h * 0.4), (0, r, z0 + h * 0.4), (-r, 0, z0 + h * 0.4), (0, -r, z0 + h * 0.4), (0, 0, z0 + h), (0, 0, z0)]
    f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
    return v, f


def prism_roof(sx, sy, h, z0):
    x, y = sx / 2, sy / 2
    v = [(-x, -y, z0), (x, -y, z0), (x, y, z0), (-x, y, z0), (0, -y, z0 + h), (0, y, z0 + h)]
    f = [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1)]
    return v, f


def torus(R, r, n=24, m=6):
    v = []
    for i in range(n):
        a = i / n * math.tau
        for j in range(m):
            b = j / m * math.tau
            v.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    f = []
    for i in range(n):
        for j in range(m):
            a, b = i * m + j, ((i + 1) % n) * m + j
            c2, d = ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m
            f.append((a, b, c2, d))
    return v, f


def disc(r, n=16, z=0.0, thick=0.25):
    return cone(r, thick, n, z - thick, r2=r)


def rot_z(a):
    ca, sa = math.cos(a), math.sin(a)
    return np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]])


def rot_x(a):
    ca, sa = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])


def rot_y(a):
    ca, sa = math.cos(a), math.sin(a)
    return np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])


def to_mat4(M, o):
    """the transform that puts a node at basis M (its columns are x, y, z) and origin o"""
    m = np.eye(4); m[:3, :3] = np.asarray(M, float).T; m[3, :3] = o
    return LMatrix4f(*[float(x) for x in m.ravel()])


def to_vec3(a):
    return Vec3(float(a[0]), float(a[1]), float(a[2]))
