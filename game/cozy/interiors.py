"""Furniture and set pieces inside the genre halls (halls.py) and their cities (cities.py): gates, fires, curtains, teapots,
statues, gears, floating islands. Each function builds around the origin of the Kit it gets, with its front toward -y, and
keeps to the size of the plain shape it stands in for, because the colliders in halls.py and cities.py stay as they are."""
import math
import numpy as np
from . import organic, homestead
from .bazaar import arch_wall, lit_arch, loft, rounded, pool
from .geo import Builder, rot_x, rot_y, rot_z, geodesic, vertex_normals
from .kit import Kit
from .organic import Shape, PLAIN, STONE, WOOD, LEAF, made_of

BRASS = np.array([0.82, 0.62, 0.3])


def _to(k, name):
    """the same place, but its shapes go to the extra Builder of that name (metal, glass), if the kit has one"""
    b = getattr(k, name, None)
    if b is None or type(b).__name__ == 'Nil':          # no such Builder, or the pencil that draws nothing (halls_art.NIL)
        return k
    q = Kit(b, b, k.M, k.o, k.rng); q.smooth = True
    return q


# ---------------------------------------------------------------- doors and gates
def arch_line(k, w, h, y, t, col, n=15):
    """a thin glowing line along a round-topped arch, seen from -y"""
    def curve(w, h):
        r = w / 2; a = np.linspace(0, math.pi, n)
        return np.array([(r, 0)] + [(r * math.cos(q), h - r + r * math.sin(q)) for q in a] + [(-r, 0)])
    O, I = curve(w, h), curve(w - 2 * t, h - t); m = len(O); i = np.arange(m - 1)
    V = np.array([(p[0], y, p[1]) for p in np.concatenate([O, I])]); F = np.concatenate([np.stack([i, i + m + 1, i + m], 1), np.stack([i, i + 1, i + m + 1], 1)])
    k.shape(Shape(V, F, np.tile([0, -1.0, 0], (len(V), 1)), np.tile(np.asarray(col, float), (len(V), 1))), glow=True)


def city_gate(k, col, stone):
    """the tall arch at the back of a hall: a carved frame, and rounded frames of light that lead inward"""
    col = np.asarray(col, float); stone = np.asarray(stone, float)
    arch_wall(k, 6.4, 7.5, 4.3, 6.3, 1.1, stone, y=-0.5, p=5.0, z=-0.02, bevel=0.2, n=17)
    arch_wall(k, 5.1, 6.85, 4.32, 6.31, 0.25, stone * 1.25, y=-0.68, p=2.4, bevel=0.1, n=17)
    for s in (-1, 1):
        k.shape(organic.slab(1.5, 1.6, 0.7, stone * 0.85, bevel=0.1), s * 2.65, 0, 0)
        k.shape(organic.turned([(0.16, 0), (0.3, 0.12), (0.2, 0.3), (0.34, 0.62), (0.0, 1.02)], stone * 1.2, 14), s * 2.55, 0, 6.6)
    lit_arch(k, 0.12, 4.3, 6.25, np.clip(col * 0.55 + 0.12, 0, 1), col * 0.16 + 0.02, rows=5, cols=16)
    for i in range(5):
        arch_line(k, 4.0 - i * 0.66, 5.95 - i * 0.86, 0.1 - i * 0.012, 0.075, np.clip(col * (0.5 + i * 0.13) + 0.16, 0, 1))


def way_out(k, frame, outside):
    """the round-topped door you came in by, seen from inside; build it facing into the room"""
    f = np.asarray(frame, float); o = np.asarray(outside, float)
    arch_wall(k, 3.0, 3.45, 2.1, 2.85, 0.36, f, y=-0.26, p=5.0, bevel=0.1, n=13, mat=WOOD if f[0] > f[2] * 1.5 and f.max() < 0.7 else PLAIN)
    lit_arch(k, 0.0, 2.1, 2.84, np.clip(o * 1.05 + 0.04, 0, 1), o * 0.62, rows=3, cols=12)


# ---------------------------------------------------------------- light
def floor_light(k, x, y, w, l, lean, col, z=0.03):
    """the patch of moonlight a window lays on the floor: w wide at the wall, l long, sliding sideways by lean"""
    n = 6; V, C = [], []; t = np.linspace(0, 1, n)
    for u in t:
        for q in (-1.25, -1, 0, 1, 1.25):
            V.append((x + q * w / 2 * (1 + 0.35 * u) + lean * u, y + l * u, z)); C.append(np.asarray(col, float) * (0 if abs(q) > 1.1 else 1) * math.sin(math.pi * min(1, 0.12 + u * 0.88)) ** 0.8)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(4), indexing='ij'); a = (i * 5 + j).ravel(); s = 1 if l > 0 else -1
    F = np.concatenate([np.stack([a, a + 1, a + 6], 1), np.stack([a, a + 6, a + 5], 1)])[:, ::s]
    g = k.glass; g.soft(np.array(V, float), F, np.array(C), N=np.tile([0, 0, 1.0], (len(V), 1)), M=k.M, o=k.o)


_FIRE = {}


def fire(k, x, y, z, s=1.0):
    """a small fire of soft tongues, no flicker of its own"""
    if 0 not in _FIRE:
        b = Builder(); homestead.flames(Kit(b, b)); _FIRE[0] = organic.merge([Shape(V, F, N, C[:, :3]) for V, N, C, F in b.S[:4]])
    k.shape(_FIRE[0], x, y, z, k=s, glow=True)


def brazier(k, s=1.0):
    """an iron bowl on three bent legs with a fire in it"""
    iron = np.array([0.2, 0.17, 0.17])
    for i in range(3):
        a = i * math.tau / 3 + 0.5; c, q = math.cos(a), math.sin(a)
        k.shape(organic.tube([(c * 0.46 * s, q * 0.46 * s, 0), (c * 0.2 * s, q * 0.2 * s, 0.45 * s), (c * 0.34 * s, q * 0.34 * s, 1.12 * s)], 0.045 * s, iron, n=6, fine=3, tip=False, mat=PLAIN))
    k.shape(organic.turned([(0.05 * s, 0.85 * s), (0.36 * s, 1.0 * s), (0.5 * s, 1.32 * s), (0.54 * s, 1.32 * s), (0.46 * s, 1.24 * s), (0.0, 1.16 * s)], [iron, iron * 1.2, iron * 1.6, iron * 1.8, (0.5, 0.2, 0.08), (0.9, 0.42, 0.14)], 18))
    fire(k, 0, 0, 1.08 * s, 0.62 * s)


def candle_arm(k, x, y, z, n=1):
    """a brass dish with a dripping candle; the flame is the caller's"""
    _to(k, 'metal').shape(organic.turned([(0.03, -0.3), (0.05, -0.12), (0.17, 0.0), (0.18, 0.04), (0.05, 0.03)], BRASS * 0.8, 12), x, y, z)
    k.shape(organic.turned([(0.075, 0.02), (0.06, 0.09), (0.055, 0.24), (0.03, 0.26), (0, 0.24)], [(0.8, 0.72, 0.56), (0.9, 0.84, 0.7), (0.98, 0.9, 0.72), (1.0, 0.86, 0.6), (1.0, 0.75, 0.4)], 9), x, y, z)


# ---------------------------------------------------------------- the abandoned house
def curtain(k, x, y, z0, z1, w, col, R=None, seed=0):
    """a hanging curtain, gathered in folds and tied back a little below the middle"""
    n = 25; u = np.linspace(-1, 1, n); rng = np.random.default_rng(abs(seed)); ph = rng.uniform(0, 6); col = np.asarray(col, float); V, K = [], []
    for t, wide in ((0, 1.0), (0.3, 0.92), (0.62, 0.5), (0.68, 0.48), (0.85, 0.66), (1.0, 0.76)):
        f = np.sin(u * 13 + ph); z = z1 + (z0 - z1) * t
        V.append(np.stack([u * w / 2 * wide - w / 2 * (1 - wide) * 0.9, -0.1 - 0.09 * f, np.full(n, z) + 0.04 * f * (t == 1)], 1)); K.append((0.78 - 0.26 * f) * (1.0 - 0.15 * t))
    m = len(V); i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); a = (i * n + j).ravel()
    V = np.concatenate(V); F = np.concatenate([np.stack([a, a + n + 1, a + 1], 1), np.stack([a, a + n, a + n + 1], 1)]); N = vertex_normals(V, F)
    if N[:, 1].mean() > 0:
        F, N = F[:, ::-1], -N
    k.shape(Shape(V, F, N, np.clip(col * np.concatenate(K)[:, None], 0, 1)), x, y, 0, R)


def dust_sheet(k, r, h, seed=0):
    """something left under a white sheet: cloth that falls in folds to the floor"""
    c = np.array([0.72, 0.71, 0.68]); rng = np.random.default_rng(seed); q = rng.uniform(0.5, 0.75)
    s = organic.turned([(r * 1.12, 0.02), (r * 1.0, h * 0.22), (r * 0.86, h * 0.6), (r * 0.74, h * 0.88), (r * 0.5, h), (0, h * 1.02)], [c * 0.5, c * 0.72, c * 0.9, c, c * 1.12, c * 1.15], 40, crisp=9, wave=(7, 0.07))
    V = s.V * (1, q + 0.25, 1); V[:, 2] += 0.12 * h * np.sin(V[:, 0] / r * 1.6 + seed) * (V[:, 2] / h) ** 2
    k.shape(Shape(V, s.F, vertex_normals(V, s.F), np.clip(s.C, 0, 1)), R=rot_z(rng.uniform(0, 3)))


def armchair(k, col, wood=(0.3, 0.19, 0.12)):
    """a plump armchair facing -y, about 1.1 m wide"""
    c = np.asarray(col, float)

    def pad(sx, sy, sz, x, y, z, tone=1.0, R=None):
        k.shape(loft([rounded(sx * 0.9, sy * 0.9, min(sx, sy) * 0.3, 0, 4), rounded(sx, sy, min(sx, sy) * 0.34, sz * 0.25, 4), rounded(sx, sy, min(sx, sy) * 0.34, sz * 0.72, 4), rounded(sx * 0.82, sy * 0.82, min(sx, sy) * 0.28, sz, 4), rounded(0.02, 0.02, 0.005, sz * 1.03, 4)],
                     [c * 0.62 * tone, c * 0.88 * tone, c * 1.02 * tone, c * 1.15 * tone, c * 1.16 * tone], crisp=False, mat=PLAIN), x, y, z, R)
    pad(1.08, 1.0, 0.34, 0, 0, 0.12, 0.85); pad(0.7, 0.8, 0.2, 0, -0.08, 0.42, 1.1); pad(1.04, 0.3, 0.86, 0, 0.36, 0.36, 1.0, rot_x(-0.12))
    for s in (-1, 1):
        pad(0.24, 0.92, 0.4, s * 0.45, -0.04, 0.34, 0.98)
        for y in (-0.38, 0.38):
            k.shape(organic.turned([(0.03, 0), (0.05, 0.14)], wood, 8), s * 0.42, y, 0)


def fireplace(k, stone=(0.4, 0.38, 0.4), lit=True):
    """a stone hearth against a wall behind it (toward +y), 3 m wide and 3.4 m high with its chimney breast"""
    stone = np.asarray(stone, float)
    arch_wall(k, 2.9, 2.0, 1.6, 1.35, 0.8, stone, y=-0.8, p=8, bevel=0.1, n=11, inner=(0.16, 0.12, 0.11))
    k.shape(organic.slab(3.3, 1.0, 0.16, np.array([0.3, 0.2, 0.13]), bevel=0.04), 0, -0.5, 2.0); k.shape(organic.slab(3.1, 1.3, 0.12, stone * 0.8, bevel=0.04), 0, -0.75, 0)
    k.shape(loft([rounded(2.3, 0.7, 0.1, 2.16, 3), rounded(1.7, 0.6, 0.1, 3.4, 3), rounded(1.7, 0.6, 0.1, 5.9, 3)], [stone * 0.95, stone * 0.85, stone * 0.6]), 0, -0.3, 0)
    for i in range(3):
        k.shape(organic.tube([(-0.5, -0.4 + i * 0.12, 0.2 + 0.08 * (i % 2)), (0.5, -0.32 - i * 0.1, 0.24)], 0.08, (0.28, 0.18, 0.12), n=7))
    if lit:
        fire(k, 0, -0.36, 0.2, 0.75)


def piano(k):
    """a grand piano: a curved black case with its lid up, keys toward -x"""
    a = np.array([(-1.15, -0.8), (-1.15, 0.8), (0.0, 0.8), (0.55, 0.62), (0.75, 0.2), (1.0, -0.1), (1.3, -0.4), (1.25, -0.72), (0.9, -0.8)]); b = np.array([0.13, 0.11, 0.13])
    P = []
    for i in range(len(a)):
        p, q = a[i], a[(i + 1) % len(a)]; P += [p + (q - p) * t for t in (0, 0.33, 0.66)]
    P = np.array(P)[::-1]; ring = lambda s, z: np.column_stack([P * s, np.full(len(P), z)])
    k.shape(loft([ring(0.02, 0.8), ring(0.96, 0.8), ring(1.0, 0.84), ring(1.0, 1.1), ring(0.97, 1.13), ring(0.02, 1.13)], [b, b, b * 1.6, b * 2.2, b * 3.2, b * 1.3], mat=PLAIN))
    lid = loft([ring(1.0, 0), ring(1.0, 0.05), ring(0.02, 0.05)], [b * 2, b * 3, b * 2.4], mat=PLAIN); k.shape(lid, 0, 0.28, 1.68, rot_x(0.62))
    k.shape(organic.tube([(0.2, -0.55, 1.1), (0.2, -0.35, 1.75)], 0.025, b * 2, n=5, mat=PLAIN))
    for x, y in ((-0.85, -0.55), (-0.85, 0.55), (0.85, -0.5)):
        k.shape(organic.turned([(0.05, 0), (0.09, 0.1), (0.06, 0.2), (0.12, 0.7), (0.1, 0.82)], b * 1.8, 10), x, y, 0)


# ---------------------------------------------------------------- the duel hall
def duelist(k, col=(0.74, 0.71, 0.66), trim=(0.62, 0.16, 0.14)):
    """a carved guardian resting both hands on a sword that stands before it; 5.4 m tall, facing -y"""
    c = np.asarray(col, float); m = _to(k, 'metal')
    k.shape(made_of(organic.turned([(1.25, 0), (1.18, 0.3), (0.95, 1.6), (0.82, 2.7), (0.95, 3.4), (0.8, 3.85), (0.3, 4.1)], [c * 0.6, c * 0.78, c * 0.9, c * 0.95, c * 1.05, c * 1.1, c], 40, crisp=9, wave=(9, 0.045)), STONE), 0, 0.1, 0, np.diag([1.0, 0.72, 1.0]))
    for s in (-1, 1):
        k.shape(organic.boulder(c, seed=2, f=3, cuts=0, lump=0.02, size=(0.5, 0.45, 0.4)), s * 0.82, 0.05, 3.5)
        k.shape(organic.tube([(s * 0.95, 0.0, 3.5), (s * 1.02, -0.45, 2.75), (s * 0.18, -0.98, 2.42)], [0.27, 0.22, 0.17], c * 0.97, n=10, fine=4, tip=True, bands=0.02, mat=STONE))
    k.shape(organic.turned([(0.2, 3.9), (0.42, 4.15), (0.5, 4.5), (0.46, 4.85), (0.28, 5.12), (0, 5.2)], c * 1.05, 20, crisp=9))
    k.shape(organic.slab(0.7, 0.1, 0.1, c * 0.3, bevel=0.02), 0, -0.46, 4.52); k.shape(organic.slab(0.1, 0.1, 0.42, c * 0.35, bevel=0.02), 0, -0.47, 4.2)
    k.shape(organic.tube([(0, -0.45, 4.9), (0, -0.1, 5.42), (0, 0.45, 5.2), (0, 0.62, 4.5)], [0.07, 0.15, 0.16, 0.06], trim, n=8, fine=4, mat=PLAIN))
    sword(m, 0, -1.0, 0.0, 2.5, k)


def sword(m, x, y, z, h, k=None):
    """a standing sword, point down: h to the crossguard"""
    st = np.array([0.72, 0.76, 0.84]); w = h * 0.055
    P = [(w, 0), (0, w * 0.34), (-w, 0), (0, -w * 0.34)]; ring = lambda s, zz: np.array([(p[0] * s, p[1] * s, zz) for p in P])
    m.shape(loft([ring(0.02, 0), ring(0.9, h * 0.1), ring(1.0, h)], [st * 0.7, st, st * 1.1], mat=PLAIN), x, y, z)
    m.shape(organic.tube([(-h * 0.19, 0, h * 0.03), (0, 0, 0), (h * 0.19, 0, h * 0.03)], [w * 0.5, w * 0.75, w * 0.5], BRASS, n=8, fine=3, mat=PLAIN), x, y, z + h)
    m.shape(organic.turned([(w * 0.5, 0), (w * 0.42, h * 0.2), (w * 0.8, h * 0.23), (w * 0.8, h * 0.28), (0, h * 0.31)], [(0.35, 0.2, 0.15), (0.4, 0.24, 0.17), BRASS, BRASS * 1.1, BRASS], 10), x, y, z + h)


# ---------------------------------------------------------------- tea things
def teapot(k, s, col, lid=BRASS, water=False):
    """a round teapot whose belly has radius s, spout toward +x"""
    c = np.asarray(col, float)
    k.shape(organic.turned([(s * 0.5, 0), (s * 0.62, s * 0.06), (s * 0.94, s * 0.42), (s, s * 0.82), (s * 0.88, s * 1.24), (s * 0.55, s * 1.52), (s * 0.5, s * 1.56)], [c * 0.55, c * 0.68, c * 0.86, c, c * 1.1, c * 1.18, c * 0.8], 36, crisp=1.2))
    k.shape(organic.turned([(s * 0.52, s * 1.54), (s * 0.56, s * 1.6), (s * 0.4, s * 1.74), (s * 0.12, s * 1.82), (s * 0.07, s * 1.88)], [c * 0.75, c * 1.25, c * 1.12, c * 1.15, c], 28, crisp=1.2))
    k.shape(organic.turned([(s * 0.05, s * 1.86), (s * 0.13, s * 1.96), (s * 0.1, s * 2.07), (0, s * 2.1)], lid, 14))
    k.shape(organic.tube([(s * 0.8, 0, s * 0.55), (s * 1.2, 0, s * 0.72), (s * 1.42, 0, s * 1.2), (s * 1.72, 0, s * 1.5)], [s * 0.27, s * 0.2, s * 0.13, s * 0.1], c, n=14, fine=5, tip=False, bands=0, foot=0.9, mat=PLAIN))
    k.shape(organic.tube([(-s * 0.84, 0, s * 1.2), (-s * 1.3, 0, s * 1.36), (-s * 1.52, 0, s * 0.95), (-s * 1.3, 0, s * 0.52), (-s * 0.88, 0, s * 0.46)], [s * 0.08, s * 0.095, s * 0.1, s * 0.09, s * 0.07], c * 0.95, n=12, fine=6, tip=False, bands=0, foot=1, mat=PLAIN))
    if water:
        a = np.linspace(0, 1, 9); P = np.stack([s * (1.72 + 0.34 * a), 0 * a, s * 1.5 + s * 0.2 * a - s * 1.55 * a * a], 1)
        g = organic.tube(P, s * (0.05 + 0.03 * a), (0.62, 0.86, 0.95), n=8, tip=False, bands=0.1, foot=1, mat=PLAIN); k.shape(g, glow=True)


def basin(k, r, h, stone, water=(0.4, 0.66, 0.74)):
    """a round stone pool with a rolled rim"""
    c = np.asarray(stone, float); w = np.asarray(water, float); t = min(0.4, r * 0.12)
    k.shape(made_of(organic.turned([(r, 0), (r, h * 0.12), (r - t * 0.35, h * 0.22), (r - t * 0.35, h * 0.68), (r + 0.04, h * 0.82), (r, h), (r - t, h), (r - t, h * 0.5)], [c * 0.7, c * 0.85, c * 0.8, c * 0.92, c * 1.1, c * 1.15, c * 1.05, c * 0.6], 40), STONE))
    n = 40; a = np.arange(n) / n * math.tau; V, C = [(0, 0, h * 0.8)], [w * 1.15]
    for q, s in ((0.5, 1.0), (0.82, 0.86), (1.0, 0.62)):
        V += [(math.cos(b) * (r - t) * q, math.sin(b) * (r - t) * q, h * 0.8) for b in a]; C += [w * s] * n
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for q in range(2):
        F += [f for i in range(n) for f in ((1 + q * n + i, 1 + (q + 1) * n + i, 1 + (q + 1) * n + (i + 1) % n), (1 + q * n + i, 1 + (q + 1) * n + (i + 1) % n, 1 + q * n + (i + 1) % n))]
    k.shape(Shape(np.array(V, float), np.array(F), np.tile([0, 0, 1.0], (len(V), 1)), np.clip(np.array(C), 0, 1)), glow=True)


def planter(k, r, h, clay=(0.72, 0.42, 0.28)):
    """a big clay pot with earth in it"""
    c = np.asarray(clay, float)
    k.shape(organic.turned([(r * 0.68, 0), (r * 0.94, h * 0.72), (r * 0.94, h * 0.74), (r * 1.04, h * 0.76), (r * 1.04, h), (r * 0.86, h), (r * 0.84, h * 0.84), (0, h * 0.86)], [c * 0.65, c * 0.95, c * 0.8, c * 1.05, c * 1.15, c, (0.24, 0.16, 0.11), (0.3, 0.2, 0.14)], 24))


def lampshade(k, x, y, z, r, col, cord=1.0):
    """a hanging cloth lamp that glows from inside"""
    c = np.asarray(col, float)
    k.shape(organic.turned([(r, 0), (r * 0.97, r * 0.12), (r * 0.62, r * 0.75), (r * 0.18, r * 0.95), (0, r * 0.96)], [np.clip(c * 1.1, 0, 1), c, c * 0.74, c * 0.5, c * 0.4], 20, crisp=9, wave=(10, 0.03)), x, y, z, glow=True)
    k.shape(organic.turned([(0.016, 0), (0.016, cord)], (0.2, 0.16, 0.14), 5), x, y, z + r * 0.94)


# ---------------------------------------------------------------- the clock hall
def telescope(k):
    """a brass telescope on a wooden tripod, 3.4 m long, looking up toward +x"""
    m = _to(k, 'metal'); q = Kit(m.b, m.b, m.M @ rot_y(0.85), m.p(0, 0, 1.75)); q.smooth = True
    q.shape(organic.turned([(0.0, -1.5), (0.15, -1.5), (0.17, -1.3), (0.13, -1.26), (0.13, -0.9), (0.2, -0.86), (0.22, 0.4), (0.27, 0.44), (0.29, 1.6), (0.36, 1.66), (0.36, 1.8), (0.28, 1.78), (0, 1.7)], [BRASS * t for t in (0.7, 0.9, 1.1, 0.7, 0.9, 1.1, 0.95, 1.1, 0.95, 1.1, 1.15, 0.3, 0.2)], 22))
    m.shape(organic.turned([(0.12, 1.25), (0.2, 1.4), (0.2, 1.6), (0.08, 1.75)], BRASS * 0.85, 14))
    for i in range(3):
        a = i * math.tau / 3; k.shape(organic.tube([(math.cos(a) * 0.12, math.sin(a) * 0.12, 1.4), (math.cos(a) * 0.62, math.sin(a) * 0.62, 0)], [0.06, 0.045], (0.42, 0.27, 0.16), n=8, tip=False))


def clock_face(k, r):
    """a cream dial with a brass rim, facing -y; the hands are the caller's"""
    c = np.array([0.93, 0.88, 0.72]); m = _to(k, 'metal'); X = rot_x(math.pi / 2)
    k.shape(organic.turned([(r, -0.1), (r, 0.05), (r * 0.8, 0.08), (0, 0.1)], [c * 0.6, c * 0.8, c, c * 1.04], 48), R=X)
    m.shape(organic.turned([(r * 0.95, 0.05), (r * 0.97, 0.22), (r * 1.06, 0.26), (r * 1.12, 0.12), (r * 1.12, -0.1)], [BRASS * 0.7, BRASS * 1.1, BRASS * 1.15, BRASS, BRASS * 0.6], 56), R=X)
    for i in range(12):
        a = i / 12 * math.tau; big = i % 3 == 0
        k.shape(organic.slab(0.16 if big else 0.09, 0.05, r * (0.17 if big else 0.1), np.array([0.12, 0.24, 0.27]), bevel=0.015, z0=r * 0.74), 0, -0.11, 0, rot_y(a))


# ---------------------------------------------------------------- the sky gym
def isle(b, x, y, top, s, seed=0, grass=(0.4, 0.68, 0.32), earth=(0.6, 0.42, 0.29), deep=1.9):
    """a small floating island with a flat grassy top of width s at height top; the turf hangs over the edge"""
    rng = np.random.default_rng(seed); g, e = np.asarray(grass, float) * rng.uniform(0.94, 1.06), np.asarray(earth, float) * rng.uniform(0.92, 1.05); ph = rng.uniform(0, 6, 3); r = s * 0.24

    def loop(w, z, lump=0.0, hang=0.0):
        P = rounded(w, w, min(r, w * 0.4), z, 5); a = np.arctan2(P[:, 1], P[:, 0]); P[:, :2] *= (1 + lump * (np.sin(a * 5 + ph[0] + z) + 0.6 * np.sin(a * 9 + ph[1])))[:, None]
        P[:, 2] -= hang * (0.5 + 0.5 * np.sin(a * 9 + ph[2])); return P
    rock = loft([loop(s * 0.14, -deep, 0.1), loop(s * 0.46, -deep * 0.72, 0.06), loop(s * 0.6, -deep * 0.55, 0.05), loop(s * 0.82, -deep * 0.3, 0.03), loop(s * 0.95, -0.2, 0.02)], [e * 0.5, e * 0.7, e * 0.95, e * 0.86, e * 0.7], crisp=False, mat=STONE)
    turf = loft([loop(s * 0.93, -0.3, 0.0, 0.3), loop(s * 1.05, -0.24, 0.01, 0.28), loop(s * 1.07, -0.1, 0.01, 0.05), loop(s * 0.98, 0.0), loop(s * 0.6, 0.02), loop(0.02, 0.02)], [g * 0.5, g * 0.78, g * 1.0, g * 1.14, g * 1.1, g * 1.08], crisp=False, mat=LEAF)
    for q in (rock, turf):
        b.soft(q.V, q.F, q.C, N=q.N, o=(x, y, top))


def spring_pad(k, r=0.6, h=0.62, col=(0.92, 0.32, 0.36)):
    """a coil spring with a round cushion on top"""
    a = np.linspace(0, math.tau * 3, 44); _to(k, 'metal').shape(organic.tube(np.stack([np.cos(a) * r * 0.62, np.sin(a) * r * 0.62, 0.04 + (h - 0.18) * a / a[-1]], 1), 0.045, (0.74, 0.76, 0.82), n=6, tip=False, bands=0, mat=PLAIN))
    c = np.asarray(col, float); k.shape(organic.turned([(r * 0.9, h - 0.16), (r, h - 0.1), (r * 0.98, h - 0.02), (r * 0.7, h + 0.03), (0, h + 0.05)], [c * 0.6, c * 0.85, c, c * 1.12, c * 1.18], 26, crisp=9))


def person(b, x, y, z, turn, col, skin=(0.95, 0.78, 0.62), s=1.0):
    """a small seated onlooker, seen from afar: a rounded coat and a head"""
    c = np.asarray(col, float); key = tuple(np.round(c, 2))
    if key not in _FOLK:
        _FOLK[key] = organic.merge([organic.turned([(0.24, 0), (0.26, 0.12), (0.18, 0.46), (0.07, 0.58)], [c * 0.6, c * 0.85, c * 1.05, c * 1.1], 8, crisp=9),
                                    organic.moved(Shape(geodesic(1)[0] * 0.16, geodesic(1)[1], geodesic(1)[0], np.tile(np.asarray(skin, float), (12, 1))), 0, 0, 0.7)])
    q = _FOLK[key]; b.soft(q.V * s, q.F, q.C, N=q.N, M=rot_z(turn), o=(x, y, z))


_FOLK = {}


# ---------------------------------------------------------------- town things
def shroom(k, h, r, cap, squash=0.6):
    """a mushroom whose cap of radius r starts at height h and rises r * squash above it"""
    c, s = np.asarray(cap, float), np.array([0.93, 0.87, 0.76]); t = r * squash; q = max(0.28, r * 0.26)
    k.shape(organic.turned([(q * 1.45, 0), (q * 1.1, h * 0.14), (q * 0.9, h * 0.6), (q * 1.05, h * 0.95), (q * 1.7, h * 0.9), (r * 0.95, h - 0.02 * r)], [s * 0.7, s * 0.88, s, s * 0.85, s * 0.6, s * 0.78], 16, crisp=1.0))
    P = [(r * 0.95, 0), (r, t * 0.08), (r * 0.99, t * 0.2), (r * 0.88, t * 0.5), (r * 0.66, t * 0.77), (r * 0.36, t * 0.95), (0, t)]
    k.shape(organic.turned(P, [c * 0.62, c * 0.76, c * 0.88, c, c * 1.07, c * 1.13, c * 1.16], 24, crisp=9), 0, 0, h)
    D, F = geodesic(2)
    for i in range(9):
        u = ((i + 0.6) / 9) ** 0.6 * 0.88; a = i * 2.4; z = np.interp(u, [p[0] / r for p in P[::-1]], [p[1] for p in P[::-1]]); e = r * (0.13 - 0.05 * u) * (1 + 0.3 * (i % 2)); tilt = math.atan(u * squash * 1.5)
        k.shape(Shape(D * (e, e, e * 0.35), F, D, np.tile([1.0, 0.95, 0.86], (len(D), 1)) * (0.88 + 0.12 * D[:, 2:])), math.cos(a) * u * r, math.sin(a) * u * r, h + z, rot_z(a) @ rot_y(tilt))


def headstone(k, kind=0):
    """a weathered grave marker about 1.5 m high: a round-topped, shouldered or broken tablet on a foot"""
    c = np.array([0.44, 0.45, 0.47]); w = 0.45; a = np.linspace(0, math.pi, 9)
    if kind == 1:
        P = [(w, 0), (w, 0.95), (w * 0.72, 1.0), (w * 0.66, 1.2), (w * 0.35, 1.42), (0, 1.5), (-w * 0.35, 1.42), (-w * 0.66, 1.2), (-w * 0.72, 1.0), (-w, 0.95), (-w, 0)]
    elif kind == 2:
        P = [(w, 0), (w, 1.18), (w * 0.4, 1.05), (w * 0.15, 0.82), (-w * 0.3, 0.9), (-w, 0.6), (-w, 0)]
    else:
        P = [(w, 0)] + [(w * math.cos(t), 1.0 + w * math.sin(t)) for t in a] + [(-w, 0)]
    P = np.array(P); at = lambda s, y: np.column_stack([P[:, 0] * s, np.full(len(P), y), P[:, 1] * (1 - (1 - s) * 0.4)])
    m = at(0.02, -0.13); m[:, 2] = 0.55; e = at(0.02, 0.13); e[:, 2] = 0.55
    s = loft([m, at(0.9, -0.13), at(1.0, -0.08), at(1.0, 0.1), at(0.92, 0.13), e], [c * 1.0, c * 1.05, c * 1.25, c * 0.95, c * 0.8, c * 0.8])
    if (np.cross(s.V[s.F[0, 1]] - s.V[s.F[0, 0]], s.V[s.F[0, 2]] - s.V[s.F[0, 0]]) @ (0, -1, 0)) < 0:
        s = Shape(s.V, s.F[:, ::-1], -s.N, s.C)
    k.shape(s); k.shape(organic.slab(1.15, 0.5, 0.18, c * 0.8, bevel=0.05))
