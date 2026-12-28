"""The small handmade things of the worlds: the cabin, the game stands, the bookcase and the campfire of the villages, Kettle's
clay houses, and the quiet places outside them (old camp, old probe, signpost, cave, standing stones, slab ring, stone pillars).
Local frame: x right, y away from the visitor, z up; the front faces -y. Every function takes a Kit; pieces that shine by
themselves go to its glow Builder. Rules: design/assets/specs/secondary-landmarks-assets.md."""
import math
import numpy as np
from . import models, organic
from .bazaar import loft, rounded
from .geo import rot_x, rot_y, rot_z
from .organic import LEAF, PLAIN, STONE, WOOD, Shape, made_of, merge, mix, moved

LOG, DARKW, PLANK = np.array([0.5, 0.33, 0.2]), np.array([0.3, 0.2, 0.13]), np.array([0.6, 0.41, 0.25])
SHINGLE, STONEC = np.array([0.3, 0.42, 0.34]), np.array([0.5, 0.47, 0.44])
WARM = (1.0, 0.82, 0.48)


def _wood(*a, **kw):
    return made_of(organic.slab(*a, **kw), WOOD)


def _flat(V, col, mat=PLAIN):
    """a flat polygon from its corners, seen from both sides"""
    V = np.asarray(V, float); n = np.cross(V[1] - V[0], V[2] - V[0]); n /= np.linalg.norm(n); m = len(V)
    F = np.array([(0, i, i + 1) for i in range(1, m - 1)])
    return made_of(Shape(np.vstack([V, V - n * 0.004]), np.vstack([F, F[:, ::-1] + m]), np.vstack([np.tile(n, (m, 1)), np.tile(-n, (m, 1))]), np.tile(np.asarray(col, float), (2 * m, 1))), mat)


def gable_roof(k, w, d, h, z, col, rows=4, cols=7, seed=0, over=0.45, ridge=LOG, thick=0.12):
    """a roof of thick overlapping shingles on both sides of a ridge that runs along x; w and d are the walls it covers"""
    rng = np.random.default_rng(seed); W, D = w / 2 + over, d / 2 + over; drop = h * (D / (d / 2)); a = math.atan2(h, d / 2); L = math.hypot(D, drop) / rows
    for s in (-1, 1):
        for r in range(rows):
            t = (r + 0.5) / rows; y, zz = D * t, z + h - drop * t + 0.05
            for c in range(cols):
                ww = 2 * W / cols; tone = np.asarray(col) * rng.uniform(0.84, 1.12) * (1.06 - 0.16 * t)
                q = k.sub(-W + (c + 0.5) * ww + rng.uniform(-0.02, 0.02), s * y, zz + 0.05, rot_z(0 if s < 0 else math.pi) @ rot_x(a + 0.07))
                q.shape(made_of(organic.slab(ww * 0.985, L * 1.28 + rng.uniform(-0.06, 0.1), thick, tone, bevel=0.035, edge=1.25), WOOD), rng.uniform(-0.02, 0.02), 0, 0)
    k.shape(organic.tube([(-W - 0.08, 0, z + h + 0.1), (0, 0, z + h + 0.04), (W + 0.08, 0, z + h + 0.1)], [0.13, 0.13, 0.13], ridge, n=8, tip=False))


# ================================================================ the villages
def kiosk(k, col=(0.5, 0.32, 0.2), roof=(0.85, 0.55, 0.3)):
    """a stand for one game's poster: a thick board between two posts under a small shingle roof"""
    col, roof = np.asarray(col, float), np.asarray(roof, float)
    for x in (-1.32, 1.32):
        k.shape(organic.tube([(x, 0.05, -0.5), (x * 1.01, 0.05, 1.5), (x, 0.05, 3.62)], [0.15, 0.125, 0.12], col * 0.85, n=8, tip=False))
        k.shape(organic.boulder(STONEC * 0.95, seed=int(x > 0), f=2, cuts=3, boxy=0.5, size=(0.34, 0.34, 0.24)), x, 0.05, 0.06)
        k.shape(organic.tube([(x, -0.02, 3.05), (x * 0.98, -0.42, 3.52)], [0.06, 0.05], col, n=6, tip=False))
    k.shape(_wood(2.56, 0.2, 3.02, col * 0.92, bevel=0.05), 0, 0.14, 0.58)
    k.shape(_wood(2.9, 0.34, 0.14, col * 1.05, bevel=0.04), 0, 0.0, 0.46)
    k.shape(_wood(2.9, 0.16, 0.18, col * 0.9, bevel=0.03), 0, 0.05, 3.5)
    gable_roof(k, 2.7, 0.75, 0.42, 3.6, roof, rows=2, cols=6, seed=3, over=0.3, ridge=roof * 0.75, thick=0.09)


def cabin(k):
    """the home cabin: stacked logs with dark ends on a stone base, a deep shingle roof, a lit window, a porch and a chimney"""
    rng = np.random.default_rng(4); W, D, r = 5.8, 4.4, 0.2
    for i in range(24):                                    # stone base
        a = i / 24 * math.tau; x = np.clip(math.cos(a) * 4.4, -W / 2, W / 2); y = np.clip(math.sin(a) * 3.5, -D / 2, D / 2)
        if y < -1.9 and abs(x) < 0.9:
            continue
        k.shape(organic.boulder(STONEC * rng.uniform(0.85, 1.1), seed=i % 7, f=2, cuts=3, boxy=0.4, size=(0.48, 0.4, 0.42)), x, y, 0.02, rot_z(i))
    k.shape(_wood(W - 0.1, D - 0.1, 3.0, DARKW * 0.9, bevel=0.03), 0, 0, 0.2)
    for row in range(8):
        z = 0.42 + row * 0.37; c = LOG * rng.uniform(0.9, 1.1); e = 0.34 + 0.1 * (row % 2)
        for s in (-1, 1):
            cuts = [(-W / 2 - e, -0.78), (0.78, W / 2 + e)] if s < 0 and row < 6 else [(-W / 2 - e, W / 2 + e)]
            for x0, x1 in cuts:
                k.shape(organic.tube([(x0, s * D / 2, z), (x1, s * D / 2, z)], [r, r], c, n=8, tip=False))
                for x in (x0, x1):
                    if abs(x) > 1:
                        k.shape(organic.drum(r * 0.96, 0.03, mix(LOG, (0.8, 0.62, 0.4), 0.55) if x > 0 else DARKW, 8), x, s * D / 2, z, rot_y(math.copysign(math.pi / 2, x)))
            k.shape(organic.tube([(s * W / 2, -D / 2 - e, z + 0.18), (s * W / 2, D / 2 + e, z + 0.18)], [r, r], c * 0.95, n=8, tip=False))
            k.shape(organic.drum(r * 0.96, 0.03, mix(LOG, (0.8, 0.62, 0.4), 0.45), 8), s * W / 2, -D / 2 - e, z + 0.18, rot_x(math.pi / 2))
    for s in (-1, 1):                                      # gable ends of upright planks
        for i in range(9):
            y = -D / 2 + (i + 0.5) * D / 9; h = 2.0 * (1 - abs(y) / (D / 2)) + 0.12
            k.shape(_wood(0.14, D / 9 - 0.02, h, PLANK * rng.uniform(0.8, 0.98), bevel=0.02), s * W / 2, y, 3.25)
    gable_roof(k, W + 0.2, D + 0.2, 2.05, 3.3, SHINGLE, rows=5, cols=8, seed=2, over=0.62, ridge=LOG * 0.8, thick=0.14)
    # door, window with shutters and light, porch
    k.shape(_wood(1.5, 0.18, 2.5, DARKW * 1.3, bevel=0.05), 0, -D / 2 - 0.1, 0.12)
    for i in range(3):
        k.shape(_wood(0.38, 0.1, 2.2, np.array([0.55, 0.3, 0.2]) * (0.95 + 0.07 * i), bevel=0.03), -0.4 + i * 0.4, -D / 2 - 0.2, 0.22)
    k.shape(_wood(0.5, 0.05, 0.5, (1.0, 0.85, 0.55), bevel=0.01), 0, -D / 2 - 0.25, 1.62, glow=True)
    k.ball(0.45, -D / 2 - 0.3, 1.25, 0.06, (0.85, 0.65, 0.3))
    for x in (-1.85, 1.85):
        k.shape(_wood(1.16, 0.16, 1.2, PLANK * 0.8, bevel=0.04), x, -D / 2 - 0.16, 1.2)
        for dx, dz in ((-0.24, 0.12), (0.24, 0.12), (-0.24, 0.62), (0.24, 0.62)):
            k.shape(organic.slab(0.42, 0.05, 0.44, WARM, bevel=0.01), x + dx, -D / 2 - 0.24, 1.2 + dz, glow=True)
        for s in (-1, 1):
            k.shape(_wood(0.36, 0.07, 1.22, SHINGLE * 1.15, bevel=0.03), x + s * 0.77, -D / 2 - 0.24, 1.2, rot_z(-s * 0.25))
        k.shape(_wood(1.3, 0.34, 0.26, PLANK * 0.95, bevel=0.04), x, -D / 2 - 0.42, 0.86)
        k.shape(organic.crown([(j * 0.26, 0, 0.1, 0.2, 0.8) for j in range(-2, 3)], (0.4, 0.52, 0.25), int(x) + 3, f=2, top=(0.95, 0.72, 0.36)), x, -D / 2 - 0.42, 1.12)
    k.shape(_wood(2.5, 1.0, 0.22, PLANK * 0.9, bevel=0.05), 0, -D / 2 - 0.75, -0.05)
    k.lantern(1.0, -D / 2 - 0.42, 2.2, col=WARM, metal=(0.16, 0.13, 0.12), s=1.0)
    for z in range(9):                                     # crooked stone chimney
        k.shape(organic.boulder(STONEC * rng.uniform(0.86, 1.12), seed=z, f=2, cuts=3, boxy=0.6, size=(0.5, 0.46, 0.36)), 2.0 + 0.04 * math.sin(z * 1.7), 1.0, 2.6 + z * 0.42, rot_z(z))
    k.shape(organic.slab(1.05, 1.0, 0.16, STONEC * 0.9, bevel=0.05), 2.0, 1.0, 6.3)
    for i in range(7):                                     # wood pile on the side
        k.shape(organic.tube([(3.3, -1.0, 0.18 + 0.3 * (i // 4)), (3.3, 0.5, 0.18 + 0.3 * (i // 4))], [0.15, 0.15], LOG * (0.85 + 0.04 * i), n=7, tip=False), 0.28 * (i % 4) + 0.14 * (i // 4))
    return (2.0, 1.0, 6.6)


def gate(k, stone=(0.42, 0.4, 0.55)):
    """the teleport gate's step and its two carved pillars; the ring of light between them is added by the world"""
    stone = np.asarray(stone, float); gold = np.array([0.95, 0.76, 0.31])
    k.shape(organic.turned([(3.05, -0.6), (3.05, 0.02), (2.96, 0.12), (2.45, 0.12), (2.45, 0.27), (2.37, 0.35), (0, 0.35)], [stone * 0.6, stone * 0.85, stone * 1.15, stone * 0.85, stone * 0.95, stone * 1.25, stone * 1.0], n=48, crisp=0.5))
    for x in (-2.35, 2.35):
        k.shape(organic.slab(0.95, 0.95, 0.5, stone * 0.9, bevel=0.07), x, 0, 0.1); k.shape(organic.slab(0.66, 0.66, 3.7, stone, bevel=0.08), x, 0, 0.55); k.shape(organic.slab(0.9, 0.9, 0.34, stone * 1.05, bevel=0.08), x, 0, 4.22)
        for y in (-1, 1):
            k.shape(organic.slab(0.09, 0.04, 2.7, (0.55, 0.95, 1.0), bevel=0.01), x, y * 0.335, 1.0, glow=True)
        k.gem(x, 0, 5.05, 0.3, 0.46, tuple(gold)); k.shape(organic.drum(0.3, 0.1, gold * 0.8, 14, bevel=0.03), x, 0, 4.56)


def bookcase(k):
    """an outdoor bookcase with a small roof: crooked books, one lying down, and a lamp"""
    rng = np.random.default_rng(3)
    k.shape(_wood(3.1, 0.12, 3.4, DARKW * 1.15, bevel=0.03), 0, 0.36, 0.1)
    for x in (-1.6, 1.6):
        k.shape(_wood(0.16, 0.95, 3.55, PLANK * 0.85, bevel=0.05), x, 0, 0)
    for z in (0.12, 1.22, 2.32, 3.4):
        k.shape(_wood(3.2, 0.9, 0.12, PLANK, bevel=0.04), 0, 0, z)
    cols = [(0.66, 0.22, 0.2), (0.24, 0.4, 0.52), (0.84, 0.64, 0.3), (0.24, 0.48, 0.42), (0.62, 0.36, 0.5), (0.86, 0.78, 0.62)]
    for z in (0.24, 1.34, 2.44):
        x = -1.45
        while x < 1.05:
            w = rng.uniform(0.13, 0.26); h = rng.uniform(0.62, 0.9); lean = 0.16 if rng.random() < 0.14 else 0.0
            k.shape(organic.slab(w, 0.56, h, np.array(cols[int(rng.integers(6))]) * rng.uniform(0.85, 1.1), bevel=0.025, edge=1.25), x + w / 2 + lean * 0.4, -0.08, z, rot_y(-lean)); x += w + 0.02 + lean * 0.8
        for j in range(2):
            k.shape(organic.slab(0.5, 0.42, 0.13, cols[(j + int(z * 3)) % 6], bevel=0.025), 1.25, -0.08, z + j * 0.13, rot_z(0.15 * j))
    k.lantern(0.0, -0.62, 2.62, col=WARM, metal=(0.16, 0.13, 0.12), s=0.9); k.shape(organic.tube([(0, 0.1, 3.5), (0, -0.62, 3.42), (0, -0.62, 3.24)], [0.05, 0.04, 0.03], DARKW, n=6, tip=False))
    gable_roof(k, 3.3, 1.0, 0.5, 3.5, (0.62, 0.36, 0.24), rows=2, cols=7, seed=6, over=0.3, ridge=DARKW * 1.2, thick=0.09)


def campfire(k):
    """a ring of stones with crossed logs and two log seats"""
    for i in range(10):
        a = i / 10 * math.tau; k.shape(organic.boulder(STONEC * (0.8 + 0.05 * (i % 4)), seed=i % 7, f=3, cuts=3, size=(0.3, 0.25, 0.2)), math.cos(a) * 1.02, math.sin(a) * 1.02, 0.1, rot_z(a))
    k.shape(organic.drum(0.9, 0.08, (0.13, 0.1, 0.09), 16), 0, 0, 0.02)
    for i in range(5):
        a = i / 5 * math.tau + 0.3; k.shape(organic.tube([(math.cos(a) * 0.72, math.sin(a) * 0.72, 0.1), (math.cos(a) * 0.05, math.sin(a) * 0.05, 0.62)], [0.1, 0.07], (0.26, 0.17, 0.12), n=7, tip=False))
    for x in (-2.6, 2.6):
        k.shape(organic.tube([(x, -1.0, 0.3), (x * 1.04, 0, 0.32), (x, 1.0, 0.3)], [0.3, 0.29, 0.31], LOG, n=11, tip=False, fine=2))
        for y in (-1.0, 1.0):
            k.shape(organic.drum(0.28, 0.03, mix(LOG, (0.85, 0.68, 0.45), 0.7), 11), x, y, 0.3, rot_x(-math.copysign(math.pi / 2, y)))


def flames(k):
    """soft tongues of fire, unlit"""
    for i in range(7):
        a = i * 2.4; r = 0.0 if i == 0 else 0.3; h = 1.6 if i == 0 else 0.85 + 0.12 * (i % 3); x, y = math.cos(a) * r, math.sin(a) * r
        t = np.linspace(0, 1, 9); P = np.column_stack([x * (1 - 0.5 * t) + 0.09 * np.sin(t * 4 + i), y * (1 - 0.5 * t), 0.1 + t * h])
        s = organic.tube(P, 0.3 * np.sin(math.pi * np.clip(t * 0.86 + 0.14, 0, 1)) ** 0.8 * (1.1 if i == 0 else 0.75) + 0.004, (1, 1, 1), n=10, bands=0, foot=1.0, mat=PLAIN)
        q = np.clip((s.V[:, 2] - 0.1) / h, 0, 1)         # pale at the foot, gold in the middle, deep orange at the tip
        k.shape(Shape(s.V, s.F, s.N, np.column_stack([np.interp(q, [0, 0.35, 0.7, 1], c) for c in ([1, 1, 1, 0.95], [0.95, 0.8, 0.52, 0.3], [0.66, 0.34, 0.14, 0.06])])), glow=True)


# ================================================================ Kettle's houses
WALLS = [(0.93, 0.82, 0.62), (0.9, 0.7, 0.5), (0.95, 0.87, 0.72)]


def _clay_house(i):
    """a small rounded clay house with a thick thatch hat, a crooked chimney and pumpkins by the door; about 4.3 m"""
    rng = np.random.default_rng(i); w = np.array(WALLS[i % 3]); parts = []; th = np.array([0.74, 0.52, 0.27]) * (0.95 + 0.06 * i)
    ring = lambda sx, sy, z: rounded(sx, sy, min(sx, sy) * 0.38, z, 4)
    parts.append(loft([ring(3.1, 2.7, -0.5), ring(3.2, 2.8, 0.3), ring(3.02, 2.62, 0.36), ring(2.95, 2.55, 1.5), ring(2.8, 2.4, 2.3)], [STONEC * 0.7, STONEC * 0.95, w * 0.84, w, w * 0.92], crisp=False, mat=PLAIN))
    parts.append(loft([ring(3.0, 2.6, 2.02), ring(3.95, 3.5, 1.86), ring(4.05, 3.6, 2.08), ring(3.4, 2.95, 2.75), ring(2.2, 1.8, 3.55), ring(1.0, 0.6, 4.05), ring(0.1, 0.08, 4.12)], [th * 0.45, th * 0.62, th * 0.95, th, th * 1.08, th * 1.15, th * 1.15], crisp=False, mat=WOOD))
    parts.append(moved(organic.tube([(-0.9, 0, 0), (0, 0.02, 0.05), (0.9, 0, 0)], [0.16, 0.19, 0.16], th * 1.05, n=8, tip=False), 0, 0, 4.0))
    door = np.array([0.42, 0.25, 0.17]); y = -1.32
    parts += [moved(_wood(0.92, 0.16, 1.62, w * 0.66, bevel=0.06), 0, y, 0.12), moved(_wood(0.72, 0.1, 1.46, door, bevel=0.04), 0, y - 0.09, 0.14)]
    for x in (-0.95, 0.95):
        parts += [moved(_wood(0.62, 0.14, 0.66, w * 0.62, bevel=0.05), x, y + 0.02, 0.98), moved(organic.slab(0.44, 0.06, 0.48, (1.0, 0.82, 0.5), bevel=0.01), x, y - 0.06, 1.07), moved(_wood(0.05, 0.05, 0.5, door, bevel=0.01), x, y - 0.1, 1.06)]
    p = np.array([(0.85, 0.35, 2.4), (0.9, 0.35, 3.6), (1.08 + 0.1 * i, 0.35, 4.3), (1.02, 0.35, 4.85)])
    parts += [organic.tube(p, [0.3, 0.28, 0.25, 0.27], STONEC * 1.02, n=9, tip=False, mat=STONE), moved(organic.drum(0.18, 0.04, (0.12, 0.1, 0.1), 9), *(p[-1] + (0, 0, 0.0)))]
    a = np.linspace(-1.25, 1.35, 6)
    for x, yy, r in ((1.75, -1.35, 0.32), (1.42, -1.72, 0.22), (-1.8, -1.1, 0.27)):
        parts.append(moved(organic.turned([(r * math.cos(t), r * 0.78 * math.sin(t)) for t in a], [np.array([0.86, 0.46, 0.16]) * (0.6 + 0.1 * j) for j in range(6)], n=16, crisp=9, wave=(8, 0.07)), x, yy, r * 0.62))
    return merge(parts)


def house(b, M, o, rng, s=1.0):
    models._place(b, np.asarray(M), o, rng, s, ('clay_house',), _clay_house, 3, 0.05)


models.PROPS['house'] = house


# ================================================================ quiet places outside the villages
def camp(k, rng, col):
    """an old tent of patched cloth over a pole frame, a cold fire, two logs and a crate"""
    col = np.asarray(col, float); L, W, H = 1.6, 1.45, 2.05; n = 9
    for s in (-1, 1):
        V, C = [], []
        for v in np.linspace(0, 1, 6):
            for u in np.linspace(-1, 1, n):
                sag = 0.16 * math.sin(v * math.pi) * (0.4 + 0.6 * math.cos(u * math.pi / 2)); V.append((s * (W * (1 - v) + 0.03) - s * sag, u * L * (1.0 + 0.05 * v), H * v + 0.02 - 0.1 * (1 - u * u) * v))
                C.append(col * (0.78 + 0.3 * v) * (0.86 if int((u + 1) * 2.49) % 2 else 1.04))
        F = np.array([f for r in range(5) for c in range(n - 1) for f in ((r * n + c, r * n + c + 1, r * n + n + c + 1), (r * n + c, r * n + n + c + 1, r * n + n + c))]); F = F if s > 0 else F[:, ::-1]
        V, C = np.array(V), np.array(C); N = organic.vertex_normals(V, F)
        k.shape(Shape(V, F, N, C)); k.shape(Shape(V - N * 0.02, F[:, ::-1], -N, C * 0.55))
    k.shape(_flat([(-W, L * 0.9, 0), (W, L * 0.9, 0), (0, L * 0.9, H * 0.95)], col * 0.5))
    k.shape(_flat([(-W * 0.9, -L * 0.96, 0), (-0.42, -L * 0.99, 0), (-0.06, -L * 1.0, H * 0.9)], col * 0.82)); k.shape(_flat([(W * 0.9, -L * 0.96, 0), (0.55, -L * 1.12, 0), (0.06, -L * 1.0, H * 0.9)], col * 0.74))
    for y in (-L * 1.04, L * 0.97):
        for s in (-1, 1):
            k.shape(organic.tube([(s * W * 1.0, y, -0.2), (-s * 0.14, y, H + 0.3)], [0.06, 0.045], LOG, n=6, tip=False))
    k.shape(organic.tube([(0, -L * 1.15, H + 0.02), (0, L * 1.08, H + 0.02)], [0.05, 0.05], LOG, n=6, tip=False))
    for i in range(8):
        a = i / 8 * math.tau; k.shape(organic.boulder(STONEC * (0.85 + 0.04 * (i % 4)), seed=i % 7, f=2, cuts=3, size=(0.25, 0.2, 0.17)), 3.0 + math.cos(a) * 0.66, -1.2 + math.sin(a) * 0.66, 0.08)
    for a in (0.3, 2.4, 4.3):
        k.shape(organic.tube([(3.0 + math.cos(a) * 0.45, -1.2 + math.sin(a) * 0.45, 0.08), (3.0, -1.2, 0.3)], [0.07, 0.05], (0.17, 0.13, 0.12), n=6, tip=False))
    for p, q in (((4.5, -2.0), (4.8, -0.3)), ((1.0, -2.7), (2.5, -3.0))):
        k.shape(organic.tube([(*p, 0.18), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0.21), (*q, 0.18)], [0.21, 0.2, 0.2], LOG * 0.95, n=9, tip=False, fine=2))
    k.lantern(1.8, -2.85, 0.4, s=1.0); k.shape(_wood(0.62, 0.5, 0.48, PLANK * 0.85, bevel=0.04), -1.9, -1.5, 0, rot_z(0.3))


def probe(k, rng, metal):
    """an old probe that landed long ago and leans in the ground: a ribbed body, a dented dish, two panels, moss at its foot"""
    m = np.asarray(metal, float); t = k.sub(0, 0, 0.1, rot_x(0.3) @ rot_y(-0.22))
    t.shape(made_of(organic.turned([(0.7, -0.9), (0.95, -0.3), (0.98, 0.3), (0.9, 0.36), (0.9, 0.62), (0.98, 0.68), (0.98, 1.2), (0.8, 1.5), (0.45, 1.66), (0, 1.7)], [m * 0.5, m * 0.62, m * 0.8, m * 0.5, m * 0.5, m * 0.8, m * 0.95, m * 1.0, m * 1.05, m * 1.05], n=20), PLAIN))
    t.shape(organic.turned([(0.24, -0.02), (0.24, 0.08), (0, 0.1)], [m * 0.5, (0.32, 0.42, 0.5), (0.4, 0.52, 0.6)], n=14), 0, -0.93, 0.98, rot_x(math.pi / 2))
    for s in (-1, 1):
        t.shape(organic.tube([(s * 0.9, 0, 0.9), (s * 1.35, 0, 1.0)], [0.07, 0.06], m * 0.6, n=6, tip=False)); q = t.sub(s * 2.3, 0, 0.6 + 0.1 * s, rot_x(0.25 * s) @ rot_y(0.12 * s))
        q.shape(organic.slab(1.95, 0.09, 0.95, m * 0.62, bevel=0.03))
        for x in (-0.63, 0, 0.63):
            for z in (0.06, 0.5):
                q.shape(organic.slab(0.56, 0.12, 0.38, np.array([0.17, 0.26, 0.4]) * (1 + 0.12 * ((x > 0) + (z > 0.3))), bevel=0.02), x, 0, z)
    d = t.sub(0, -0.1, 1.68, rot_x(0.75) @ rot_y(0.2)); w = np.array([0.86, 0.84, 0.78])
    d.shape(organic.turned([(0.16, -0.05), (0.5, 0.06), (1.05, 0.3), (1.5, 0.68), (1.54, 0.72), (1.46, 0.72), (1.0, 0.4), (0.5, 0.18), (0, 0.12)], [m * 0.6, m * 0.7, m * 0.8, m * 0.85, w, w * 0.95, w * 0.85, w * 0.75, w * 0.7], n=26, crisp=0.7))
    for a in (0.4, 2.5, 4.6):
        d.shape(organic.tube([(math.cos(a) * 1.1, math.sin(a) * 1.1, 0.46), (0, 0, 1.25)], [0.03, 0.025], m * 0.6, n=5, tip=False, mat=PLAIN))
    d.ball(0, 0, 1.28, 0.1, (1.0, 0.5, 0.3), glow=True)
    for i in range(7):
        a = i / 7 * math.tau; k.shape(organic.boulder((0.44, 0.4, 0.34), seed=i % 7, f=2, cuts=3, moss=(0.4, 0.48, 0.27) if i % 2 else None, size=(0.42, 0.34, 0.25)), math.cos(a) * 1.15, math.sin(a) * 1.15, 0.06, rot_z(i))
    for i in range(3):
        a = rng.uniform(0, math.tau); r = rng.uniform(2.6, 3.8); k.shape(organic.slab(rng.uniform(0.5, 0.9), rng.uniform(0.4, 0.6), 0.07, m * 0.78, bevel=0.02), math.cos(a) * r, math.sin(a) * r, 0.08, rot_z(a) @ rot_x(0.2))


def signpost(k, wood, sign):
    """a leaning post with three pointed boards"""
    wood, sign = np.asarray(wood, float), np.asarray(sign, float)
    k.shape(organic.tube([(0, 0, -0.5), (0.03, 0, 1.2), (0.1, 0.02, 2.75)], [0.14, 0.11, 0.09], wood, n=8, tip=False, fine=2))
    for i, (a, z) in enumerate(((0.3, 2.15), (2.4, 1.72), (4.3, 1.3))):
        q = k.sub(0.05, 0, z, rot_z(a) @ rot_y(0.05 * (i - 1))); c = sign * (1.0 - 0.08 * i); L = 1.35 - 0.12 * i
        P = np.array([(-0.22, 0), (L, 0), (L + 0.24, 0.17), (L, 0.34), (-0.22, 0.34)]); n = len(P)
        for y in (-0.16, -0.09):
            q.shape(_flat([(x, y, zz) for x, zz in P], c * (1.0 if y < -0.1 else 0.8), WOOD))
        V = np.array([(x, y, zz) for y in (-0.16, -0.09) for x, zz in P], float)
        F = np.array([f for j in range(n) for f in ((j, (j + 1) % n, (j + 1) % n + n), (j, (j + 1) % n + n, j + n))]); T = V[F].reshape(-1, 3); N = np.repeat(np.cross(T[1::3] - T[::3], T[2::3] - T[::3]), 3, 0); N /= np.linalg.norm(N, axis=1)[:, None]
        C = T - V.mean(axis=0); f2 = np.arange(len(T)).reshape(-1, 3)
        if (N * C).sum() < 0:
            N, f2 = -N, f2[:, ::-1]
        q.shape(made_of(Shape(T, f2, N, np.tile(c * 1.25, (len(T), 1))), WOOD))
        for j in range(3):
            q.shape(organic.slab(0.24 + 0.05 * j, 0.02, 0.05, wood * 0.6, bevel=0.005), 0.15 + j * 0.36, -0.17, 0.15)
    for i in range(4):
        a = i * 1.6; k.shape(organic.boulder(STONEC * 0.95, seed=i, f=2, cuts=3, size=(0.28, 0.22, 0.18)), math.cos(a) * 0.3, math.sin(a) * 0.3, 0.04)


def cave(k, r, rock, lamp, inner=None, seed=0):
    """one soft rock mound with a dark mouth, a lamp somebody left burning and a few belongings in it"""
    rock = np.asarray(rock, float); rng = np.random.default_rng(seed)
    # horseshoe of a few big soft stones, one heavy roof stone, a dark back wall
    for i in range(7):
        a = -0.24 * math.pi + 1.48 * math.pi * i / 6; x, y = math.cos(a) * r * 0.98, math.sin(a) * r * 0.82 + r * 0.3
        k.shape(organic.boulder(rock * rng.uniform(0.88, 1.06), seed=seed + i, f=5, cuts=3, lump=0.09, boxy=0.35, foot=0.6, moss=(0.4, 0.48, 0.27) if i % 2 else None, size=(r * 0.56, r * 0.5, r * 0.82)), x, y, r * 0.36, rot_z(a))
    k.shape(organic.boulder(rock * 1.05, seed=seed + 9, f=7, cuts=3, lump=0.07, boxy=0.25, foot=0.45, moss=(0.4, 0.48, 0.27), size=(r * 1.42, r * 1.2, r * 0.46)), 0, r * 0.3, r * 1.2)
    k.shape(organic.boulder(rock * 0.96, seed=seed + 10, f=4, cuts=3, lump=0.08, foot=0.6, size=(r * 0.5, r * 0.42, r * 0.28)), r * 0.45, 0, r * 1.62, rot_z(1.0))
    for zz, c in ((0.0, 0.2),):
        a = np.linspace(-0.2 * math.pi, 1.2 * math.pi, 15); V = [(math.cos(q) * r * 0.72, math.sin(q) * r * 0.6 + r * 0.34, z) for z in (-0.3, r * 1.05) for q in a]; m = len(a)
        F = np.array([f for i in range(m - 1) for f in ((i, i + 1, i + m), (i + 1, i + m + 1, i + m))]); N = np.array([(-math.cos(q), -math.sin(q), 0) for q in a] * 2)
        k.shape(made_of(Shape(np.array(V), F, N, np.vstack([np.tile(rock * 0.42, (m, 1)), np.tile(rock * 0.16, (m, 1))])), STONE))
    k.shape(organic.drum(r * 0.86, 0.1, rock * 0.55, 20), 0, r * 0.24, 0.12)
    x, y, z = -r * 0.2, r * 0.0, r * 0.52
    k.shape(organic.tube([(x, y, z + 0.5), (x, y, r * 0.95)], [0.02, 0.02], (0.12, 0.1, 0.1), n=4, tip=False)); k.lantern(x, y, z, col=lamp, s=1.3)
    if inner == 'crystals':
        for j in range(6):
            h = rng.uniform(0.7, 1.4); k.shape(organic.crystal(h, h * 0.2, (0.45, 0.72, 0.92), seed=j, glow=True), rng.uniform(-0.45, 0.45) * r, r * rng.uniform(0.4, 0.6), 0.1, rot_x(rng.uniform(-0.3, 0.3)), glow=True)
    else:
        k.shape(_wood(0.7, 0.5, 0.5, PLANK * 0.85, bevel=0.04), r * 0.42, r * 0.36, 0.2, rot_z(0.3))
        k.shape(made_of(organic.boulder((0.62, 0.36, 0.3), seed=2, f=3, cuts=0, lump=0.04, boxy=0.6, size=(0.75, 0.32, 0.12)), PLAIN), -r * 0.36, r * 0.38, 0.32, rot_z(0.2))
        k.shape(organic.tube([(-r * 0.36 - 0.62, r * 0.38 - 0.32, 0.42), (-r * 0.36 - 0.75, r * 0.38 + 0.2, 0.42)], [0.14, 0.14], (0.85, 0.75, 0.6), n=8, tip=False, mat=PLAIN))
        for i in range(6):
            a = i / 6 * math.tau; k.shape(organic.boulder(STONEC * 0.8, seed=i, f=1, cuts=2, size=(0.16, 0.13, 0.1)), r * 0.12 + math.cos(a) * 0.38, -r * 0.22 + math.sin(a) * 0.38, 0.22)
    for j in range(4):
        x = (-1) ** j * r * rng.uniform(0.85, 1.25); k.shape(organic.boulder(rock * rng.uniform(0.85, 1.0), seed=seed + 20 + j, f=3, cuts=3), x, -r * rng.uniform(0.35, 0.8), 0.05, k=rng.uniform(0.3, 0.55))


def old_stones(k, col, h=4.0, r=5.0, n=8):
    """a small circle of standing stones of uneven height, one of them fallen, moss on the weather side"""
    rng = np.random.default_rng(5); col = np.asarray(col, float)
    for i in range(n):
        a = (i + rng.uniform(-0.12, 0.12)) / n * math.tau; x, y = math.cos(a) * r, math.sin(a) * r; hh = h * (1.0, 0.72, 0.9, 0.6, 0.98, 0.8, 0.66, 0.86, 0.75)[i % 9]
        s = organic.boulder(col * rng.uniform(0.88, 1.08), seed=30 + i, f=5, cuts=2, lump=0.06, boxy=0.85, foot=0.7, moss=(0.38, 0.47, 0.26), size=(0.72 * rng.uniform(0.85, 1.2), 0.46, hh / 2 + 0.35))
        if i == 3:
            k.shape(s, x * 1.12, y * 1.12, 0.35 + k.dip(x, y), rot_z(a + 0.5) @ rot_y(math.pi / 2 - 0.06))
        else:
            k.shape(s, x, y, hh / 2 - 0.35 + k.dip(x, y), rot_z(a + math.pi / 2) @ rot_x(rng.uniform(-0.1, 0.1)) @ rot_y(rng.uniform(-0.07, 0.07)))
    k.shape(organic.boulder(col * 0.9, seed=3, f=4, cuts=2, lump=0.05, boxy=0.6, foot=0.7, size=(1.1, 0.8, 0.34)), 0, 0, 0.1)


def slab_ring(k, col, glow, h=12.0, r=7.0, n=8):
    """eight clean slabs hanging in a ring over a round plinth, each with one gold seam"""
    col = np.asarray(col, float)
    k.shape(organic.turned([(r * 0.62, -1.6), (r * 0.62, 0.32), (r * 0.6, 0.4), (r * 0.44, 0.4), (r * 0.44, 0.72), (r * 0.42, 0.8), (0, 0.8)], [col * 0.6, col * 0.9, col * 1.3, col * 0.85, col * 0.95, col * 1.3, col * 0.9], n=48, crisp=0.5))
    k.gem(0, 0, 3.0, 0.55, 1.3, tuple(np.clip(np.asarray(glow) * 1.08, 0, 1)), glow=True)
    for i in range(n):
        a = i / n * math.tau; z = h * 0.3 + (0.5 if i % 2 else -0.3); q = k.sub(math.cos(a) * r, math.sin(a) * r, z, rot_z(a - math.pi / 2) @ rot_x(0.08))
        w, d, hh = 2.5, 0.85, h * 0.62; t = col * (0.92 + 0.05 * (i % 3))
        for s in (-1, 1):
            q.shape(organic.slab(w / 2 - 0.07, d, hh, t, bevel=0.12, edge=1.45), s * (w / 4 + 0.035), 0, 0)
        q.shape(organic.slab(0.18, d * 0.7, hh * 0.9, glow, bevel=0.01), 0, 0, hh * 0.05, glow=True)


def toadstool(k, h, cap, stem, seed=0):
    """a giant mushroom h high: a round cap with soft raised spots, a rolled rim, gills below and a skirt on a thick stem"""
    rng = np.random.default_rng(seed); cap, stem = np.asarray(cap, float), np.asarray(stem, float); f = h / 8.0; a = rng.uniform(0, 6); bx, by = math.cos(a) * 0.7 * f, math.sin(a) * 0.7 * f
    k.shape(organic.tube([(0, 0, -1.2 * f), (0, 0, 0.3 * f), (bx * 0.3, by * 0.3, 2.4 * f), (bx, by, 5.4 * f)], np.array([1.5, 1.25, 0.92, 0.85]) * f, stem, n=22, fine=3, tip=False, bands=0.02, foot=0.8, mat=PLAIN))
    q = k.sub(bx, by, 5.2 * f, rot_y(0.07 * math.cos(a)) @ rot_x(-0.07 * math.sin(a))); R = 3.9 * f
    q.shape(organic.turned([(0.8 * f, -1.0 * f), (1.35 * f, -1.35 * f), (1.4 * f, -1.28 * f), (0.85 * f, -0.7 * f)], [stem * 0.8, stem * 0.95, stem, stem * 0.75], n=24, wave=(9, 0.05)))
    under = organic.turned([(0.7 * f, 0.35 * f), (R * 0.6, 0.12 * f), (R * 0.95, 0.02 * f)], [stem * 0.4, stem * 0.62, stem * 0.8], n=72, crisp=9)
    odd = (np.arange(len(under.V)) % 2)[:, None]; q.shape(Shape(under.V, under.F, under.N, np.clip(under.C[:, :3] * (0.8 + 0.3 * odd), 0, 1)))
    q.shape(organic.turned([(R * 0.95, 0.0), (R, 0.12 * f), (R * 0.99, 0.35 * f), (R * 0.9, 0.95 * f), (R * 0.72, 1.6 * f), (R * 0.48, 2.15 * f), (R * 0.22, 2.5 * f), (0, 2.6 * f)], [cap * 0.62, cap * 0.75, cap * 0.88, cap, cap * 1.05, cap * 1.1, cap * 1.15, cap * 1.16], n=44, crisp=9))
    prof = np.array([(0, 2.6), (0.22, 2.5), (0.48, 2.15), (0.72, 1.6), (0.9, 0.95), (0.99, 0.35)])
    for i in range(17):
        u = ((i + 0.6) / 17) ** 0.6 * 0.93; b = i * 2.4 + rng.uniform(-0.2, 0.2); z = np.interp(u, prof[:, 0], prof[:, 1]); dz = (np.interp(u + 0.03, prof[:, 0], prof[:, 1]) - np.interp(u - 0.03, prof[:, 0], prof[:, 1])) / 0.06 * f / R
        r = rng.uniform(0.26, 0.5) * f * (1 - 0.3 * u); q.shape(organic.boulder((1.0, 0.94, 0.84), seed=1, f=3, cuts=0, lump=0.04, foot=0.9, size=(r, r, r * 0.3)), math.cos(b) * u * R, math.sin(b) * u * R, z * f, rot_z(b) @ rot_y(-math.atan(dz)))


def balanced(k, h, col, seed=0):
    """flat river stones balanced on each other, h high; for a clean world pass a cooler colour"""
    rng = np.random.default_rng(seed); col = np.asarray(col, float); z = -0.35; x = y = 0.0; i = 0
    while z < h - 0.2:
        t = max(0.0, z) / h; r = (1.35 - 0.95 * t) * rng.uniform(0.88, 1.14) * (h / 5) ** 0.7; th = r * rng.uniform(0.3, 0.42)
        k.shape(organic.boulder(col * rng.uniform(0.84, 1.14), seed=seed + i, f=5, cuts=1, lump=0.045, foot=0.62, size=(r, r * rng.uniform(0.82, 0.98), th)), x, y, z + th, rot_z(rng.uniform(0, 6)) @ rot_x(rng.uniform(-0.05, 0.05)))
        z += th * 1.72; x += rng.uniform(-0.1, 0.1); y += rng.uniform(-0.1, 0.1); i += 1


def sky_pillar(k, h, rock, grass, seed=0):
    """a tall layered pillar with one thick cap of grass and a small round tree on it"""
    rng = np.random.default_rng(seed); rock, grass = np.asarray(rock, float), np.asarray(grass, float); n = 22; t = np.linspace(0, 1, n); R = h * 0.115
    prof = R * (1.5 - 1.0 * np.clip(t * 1.6, 0, 1) + 0.75 * np.clip((t - 0.6) / 0.4, 0, 1) ** 1.6) * (1 + 0.05 * np.where(np.arange(n) % 2, 1, -1))
    bend = np.column_stack([np.sin(t * 3 + seed) - math.sin(seed), np.cos(t * 2.6 + seed) - math.cos(seed)]) * R * 0.35
    s = organic.turned([(r, -2.2 + q * (h + 0.6)) for r, q in zip(prof, t)], [rock * (0.8 + 0.22 * q) * (1.05 if i % 2 else 0.84) for i, q in enumerate(t)], n=26, crisp=9, wave=(5, 0.06))
    V = s.V.copy(); q = np.clip((V[:, 2] + 2.2) / (h + 0.6), 0, 1); V[:, 0] += np.interp(q, t, bend[:, 0]); V[:, 1] += np.interp(q, t, bend[:, 1])
    k.shape(made_of(Shape(V, s.F, organic.vertex_normals(V, s.F), s.C), STONE)); x, y = bend[-1]; r = prof[-1]
    k.shape(made_of(organic.boulder(grass, seed + 5, 7, cuts=0, lump=0.08, size=(r * 1.35, r * 1.3, h * 0.055), foot=0.55), LEAF), x, y, h - 1.4)
    k.shape(organic.lollipop(grass * (0.55, 0.78, 0.55), (0.46, 0.34, 0.24), seed), x + r * 0.3, y, h - 0.95, k=h / 24)


def grass_back(k, span, height, thick, grass):
    """a thick strip of grass over the back of a natural arch"""
    a = np.linspace(math.pi * 0.2, math.pi * 0.8, 13); P = np.column_stack([-np.cos(a) * span / 2, 0.12 * thick * np.sin(a * 3), np.sin(a) * height + thick * 0.62])
    s = organic.tube(P, thick * (0.45 + 0.42 * np.sin((a - a[0]) / (a[-1] - a[0]) * math.pi) ** 0.7), grass, n=12, bands=0.05, foot=0.7, tip=False, mat=LEAF)
    V = s.V.copy(); mid = np.interp(V[:, 0], P[:, 0], P[:, 2]); V[:, 2] = mid + (V[:, 2] - mid) * 0.55
    k.shape(made_of(Shape(V, s.F, organic.vertex_normals(V, s.F), s.C), LEAF))


def old_tree(k, h=22.0, bark=(0.42, 0.29, 0.19), leaf=(0.22, 0.42, 0.26), sun=(0.56, 0.6, 0.27)):
    """Hearth's great tree: a leaning, twisted trunk on five roots, four main limbs, and nine clumps of leaves with sky between them"""
    rng = np.random.default_rng(12); T = 2.0; parts = []; bark = np.asarray(bark, float)
    p = np.array([(0, 0, -1.0), (0.15, 0, 0.6), (0.7, 0.1, 2.8), (1.1, 0.1, 5.0), (0.9, -0.1, 7.2), (0.5, 0, 9.0), (0.4, 0.1, 10.4)])
    parts.append(organic.tube(p, T * np.array([1.7, 1.16, 0.92, 0.84, 0.86, 0.8, 0.5]), bark, n=30, flare=0.18, bands=0.1, foot=0.66, tip=False, fine=3))
    for i, a in enumerate((0.2, 1.5, 2.7, 3.9, 5.2)):
        d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]) * rng.uniform(-0.8, 0.8); L = rng.uniform(4.6, 6.2)
        f = lambda r, z, w=0.0: d * r + s * w + (0, 0, z + k.dip(r, 0))
        parts.append(organic.tube([f(1.0, 2.0), f(2.0, 1.0, 0.2), f(L * 0.62, 0.4, 0.7), f(L * 0.85, 0.12, 1.2), f(L, -0.5, 1.5)], [0.95, 0.72, 0.46, 0.3, 0.12], bark, n=13, foot=0.88, fine=3))
    clumps = []
    limbs = [((-7.6, -1.6, 14.6), 3, 3.6), ((8.2, -1.2, 14.2), 4, 3.7), ((1.6, 7.0, 15.0), 5, 3.5), ((-0.6, -5.6, 16.4), 5, 3.5)]
    for e, j, R in limbs:
        s, e = p[j], np.array(e); m = s + (e - s) * 0.5 + (0, 0, -0.7)
        parts.append(organic.tube([s, s + (m - s) * 0.5 + (0, 0, 0.1), m, e - (0, 0, 1.4), e], [0.95, 0.72, 0.55, 0.36, 0.16], bark, n=12, foot=0.95, tip=False, fine=2)); clumps.append((*e, R, 0.66))
        t = e + np.array([-0.5 * e[1], 0.5 * e[0], 0]) / max(1e-6, np.linalg.norm(e[:2])) * 6.4 * (1 if j % 2 else -1) + (0, 0, rng.uniform(-0.6, 0.8))     # a side twig with its own clump
        parts.append(organic.tube([m, (m + t) / 2 + (0, 0, 0.2), t], [0.4, 0.26, 0.12], bark, n=8, foot=1.0, tip=False)); clumps.append((*t, R * 0.68, 0.66))
    parts.append(organic.tube([p[-1] - (0, 0, 0.6), (0.6, 0.4, 13.5), (0.2, 0.6, 17.4)], [0.8, 0.5, 0.2], bark, n=10, foot=1.0, tip=False)); clumps.append((0.3, 0.7, h - 3.0, 3.9, 0.74))
    k.shape(merge(parts))
    for i, (x, y, z, R, q) in enumerate(clumps):
        puff = [(x, y, z, R * 0.8, q)] + [(x + math.cos(a) * R * 0.55, y + math.sin(a) * R * 0.55, z - R * 0.08 + rng.uniform(-0.2, 0.25) * R, R * rng.uniform(0.44, 0.56), q) for a in np.arange(5) / 5 * math.tau + i]
        k.shape(organic.crown(puff, mix(leaf, sun, 0.12 * (i % 3)), i, f=5 if R > 3 else 4, rough=0.12, top=sun))
    return tuple(p[-1])
