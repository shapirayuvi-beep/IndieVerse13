"""Lumen's own places: the crystal crown, the Game Match arena and the catalog monolith. Sizes and rules are in
design/assets/specs/signature-landmarks-assets.md (ASSET-004 to 006); the monolith follows the team's sketch.

Local frame as in signature.py: x right, y away from the visitor, z up, the front faces -y. The arena's stones, pedestal,
arrows and card frame are also used by the Game Match stage (stages.py), so the place you walk to and the place you play match."""
import math
import numpy as np
from panda3d.core import Filename, PNMImage, SamplerState, Texture, getModelPath
from . import organic, signature
from .data import GAMES, c as hexc
from .geo import rot_x, rot_y, rot_z
from .organic import PLAIN, STONE, Shape, made_of, mix

STONE_COL = np.array([0.19, 0.165, 0.285])
BRASS = np.array(hexc('#c8a04a'))
GOLD = np.array([1.0, 0.8, 0.42])
VIOLET, CYAN = np.array(hexc('#6c62b2')), np.array(hexc('#8ee4e0'))
SCREEN = np.array([0.62, 0.56, 0.86])

ARENA = (12.0, 214.0)            # metres from the pad, bearing
MONOLITH = (15.0, 179.0)
CROWN = (23.5, 240.0)
CROWN_TOP = 22.5                 # the automatic landing passes above this (game.py _over_landmark)
BEACON_BEARING = 34.0            # the comet beacon's place, so it does not stand in front of the monolith
CAVE_BEARING = 322.4             # the Hidden Gems cave's place, so it does not stand in front of the crown
ICONS = (3, 4)                   # columns, rows on the monolith's screen


# ---------------------------------------------------------------- shapes
def flat(polys, cols):
    """flat-faced Shape from polygons that share no points"""
    V, F, N, C = [], [], [], []
    for q, c in zip(polys, cols):
        q = np.asarray(q, float); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= max(1e-9, np.linalg.norm(n)); o = len(V)
        V += list(q); N += [n] * len(q); C += [np.clip(c, 0, 1)] * len(q)
        F += [(o, o + i, o + i + 1) for i in range(1, len(q) - 1)]
    return Shape(np.array(V), np.array(F), np.array(N), np.array(C))


def arc_stone(r0, r1, a0, a1, z0, z1, col, bevel=0.05, drop=None, n=2):
    """a paving stone: a piece of a flat ring with a lighter worn edge. drop(x, y) lowers it with the curve of the ground"""
    drop = drop or (lambda x, y: 0.0)

    def outline(b, z):
        g = b / r1
        A = np.linspace(a0 + g, a1 - g, n + 1)
        pts = [((r1 - b) * math.cos(a), (r1 - b) * math.sin(a)) for a in A] + [((r0 + b) * math.cos(a), (r0 + b) * math.sin(a)) for a in A[::-1]]
        return [(x, y, z + drop(x, y)) for x, y in pts]
    low, mid, top = outline(0, z0), outline(0, z1 - bevel), outline(bevel, z1)
    m = len(low); P, C = [], []
    for i in range(m):
        j = (i + 1) % m
        P += [(low[i], low[j], mid[j], mid[i]), (mid[i], mid[j], top[j], top[i])]; C += [np.multiply(col, 0.72), np.multiply(col, 1.4)]
    for i in range(n):
        P.append((top[i], top[i + 1], top[m - 2 - i], top[m - 1 - i])); C.append(np.asarray(col, float))
    return flat(P, C)


def paving(k, r0, r1, count, height, col, turn=0.0, drop=None, sink=0.5, joint=0.035):
    """one ring of paving stones"""
    rng = np.random.default_rng(int(r1 * 10)); w = math.tau / count
    for i in range(count):
        a = turn + i * w; s = arc_stone(r0 + joint / 2, r1 - joint / 2, a + joint / r1 / 2, a + w - joint / r1 / 2, height - sink, height + rng.uniform(-0.015, 0.015),
                                        np.multiply(col, rng.uniform(0.9, 1.1)), drop=drop, n=max(1, int(round(w * r1 / 0.9))))
        k.shape(made_of(s, STONE))


def band(k, r, w, z, col, n=72, drop=None, glow=False):
    """a thin flat ring let into the floor"""
    drop = drop or (lambda x, y: 0.0); a = np.linspace(0, math.tau, n, endpoint=False)
    V = np.concatenate([np.stack([np.cos(a) * q, np.sin(a) * q, np.full(n, z)], 1) for q in (r - w / 2, r + w / 2)])
    V[:, 2] += [drop(x, y) for x, y in V[:, :2]]
    i = np.arange(n); j = (i + 1) % n
    F = np.concatenate([np.stack([i, i + n, j + n], 1), np.stack([i, j + n, j], 1)])
    k.shape(Shape(V, F, np.tile([0, 0, 1.0], (2 * n, 1)), np.tile(np.asarray(col, float), (2 * n, 1))), glow=glow)


def glow_disc(k, r, z, inner, outer, n=28):
    """a lit round plate, bright in the middle"""
    a = np.linspace(0, math.tau, n, endpoint=False); V, C = [(0, 0, z)], [np.asarray(inner, float)]
    for t in (0.45, 1.0):
        V += [(math.cos(q) * r * t, math.sin(q) * r * t, z) for q in a]; C += [mix(inner, outer, t)] * n
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n; F += [(1 + i, 1 + n + i, 1 + n + j), (1 + i, 1 + n + j, 1 + j)]
    k.shape(Shape(np.array(V), np.array(F), np.tile([0, 0, 1.0], (len(V), 1)), np.array(C)), glow=True)


def heart(k, h, col, depth=0.16, glow=True):
    """a small solid heart h high, facing -y"""
    t = np.linspace(0, math.tau, 28, endpoint=False)
    P = np.stack([16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], 1) * h / 29.0
    P[:, 1] += h * 0.08
    polys, cols = [], []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        for s, tone in ((-1, 1.0), (1, 0.8)):
            q = [(0, s * depth * 0.75, 0), (a[0], s * depth / 2, a[1]), (b[0], s * depth / 2, b[1])]
            polys.append(q[::-1] if s < 0 else q); cols.append(np.multiply(col, tone))
        polys.append([(a[0], -depth / 2, a[1]), (a[0], depth / 2, a[1]), (b[0], depth / 2, b[1]), (b[0], -depth / 2, b[1])]); cols.append(np.multiply(col, 0.62))
    s = flat(polys, cols); c = np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]])
    out = np.einsum('ij,ij->i', c, s.V[s.F].mean(axis=1)) < 0
    F = s.F.copy(); F[out] = F[out][:, ::-1]
    k.shape(Shape(s.V, F, s.N, s.C), glow=glow)


def arrow(k, side, h, col=GOLD, with_heart=False):
    """a thick arrow head h high pointing left (-1) or right (1); with_heart sets a heart behind its point"""
    L, w = h * 0.68, h * 0.2
    for s in (-1, 1):
        d = organic.slab(L, w * 0.9, w, col, bevel=w * 0.2, edge=1.25, z0=-w / 2)
        k.shape(Shape(d.V, d.F, d.N, np.clip(d.C, 0, 1)), side * h * 0.02, 0, s * h * 0.23, rot_y(side * s * math.radians(45)), glow=True)
    if with_heart:
        heart(k.sub(-side * h * 0.3, 0, 0), h * 0.42, (1.0, 0.5, 0.56))


def card_frame(b, w, h, col=GOLD):
    """an ornate frame around a w by h card, into the Kit b, with its middle at the origin"""
    t = 0.05 * h
    for s in (-1, 1):
        b.shape(organic.slab(w + 2 * t, 0.09 * w, t, col, bevel=t * 0.28, edge=1.25, z0=-t / 2), 0, 0, s * (h + t) / 2)
        b.shape(organic.slab(t, 0.09 * w, h, col, bevel=t * 0.28, edge=1.25, z0=-h / 2), s * (w + t) / 2, 0, 0)
        b.shape(organic.slab(w * 0.98, 0.075 * w, t * 0.3, np.multiply(col, 0.62), bevel=0.004, z0=-t * 0.15), 0, 0, s * (h / 2 - t * 0.16))
        for q in (-1, 1):
            b.gem(s * (w + t) / 2, -0.02 * w, q * (h + t) / 2, t * 1.05, t * 2.6, np.multiply(col, 1.0), R=rot_z(math.pi / 4))
            b.shape(organic.slab(t * 1.5, 0.11 * w, h * 0.13, np.multiply(col, 0.88), bevel=t * 0.22, edge=1.3, z0=-h * 0.065), s * (w + t) / 2, 0, q * h * 0.3)
    b.shape(organic.slab(w * 0.36, 0.12 * w, t * 1.5, np.multiply(col, 0.92), bevel=t * 0.25, edge=1.3), 0, 0, h / 2 + t * 0.6)
    b.gem(0, -0.05 * w, h / 2 + t * 1.5, t * 0.95, t * 2.2, CYAN)


# ---------------------------------------------------------------- the crystal crown
def _spire(h, r, seed):
    """a flat-faced crystal, violet at the foot and cyan at the tip, lit from inside: pale only on its edge lines"""
    s = organic.crystal(h, r, (0.8, 0.8, 0.8), seed=seed, edge=0.6, glow=True)
    t = np.clip(s.V[:, 2] / h, 0, 1)[:, None]
    base = np.array([0.36, 0.2, 0.78]) * (1 - t) + np.array([0.26, 0.86, 0.95]) * t
    tone = s.C.mean(axis=1, keepdims=True) / (0.8 * (0.5 + 0.55 * t ** 1.3))
    return Shape(s.V, s.F, s.N, np.clip(base * np.clip(tone, 0.45, 1.3), 0, 0.92))


SPIRES = [  # x, y, height, lean out, bearing of the lean
    (0.9, 0.5, 22.0, 0.04, 0.4), (-2.2, 0.8, 16.5, 0.17, 2.9), (3.3, -0.6, 14.5, 0.22, 6.0), (-0.6, -2.4, 11.5, 0.24, 4.5),
    (1.2, 3.1, 12.5, 0.2, 1.3), (-3.9, -1.8, 8.5, 0.38, 3.6), (4.6, 2.0, 8.0, 0.42, 0.5)]


def crown(k):
    """seven big spires leaning out from one root, small ones between their feet"""
    rng = np.random.default_rng(41)
    for i, (x, y, h, lean, a) in enumerate(SPIRES):
        k.shape(_spire(h, 0.5 + h * 0.052, 60 + i), x, y, signature.ground(k, x, y) - 0.6, rot_z(a) @ rot_y(lean), glow=True)
    for i in range(16):
        a = i / 16 * math.tau + rng.uniform(-0.15, 0.15); r = rng.uniform(4.0, 6.6); h = rng.uniform(1.4, 3.8)
        x, y = r * math.cos(a), r * math.sin(a)
        k.shape(_spire(h, 0.12 + h * 0.09, 80 + i), x, y, signature.ground(k, x, y) - 0.2, rot_z(a) @ rot_y(rng.uniform(0.2, 0.55)), glow=True)
    for i in range(12):
        a = i / 12 * math.tau + 0.2; r = rng.uniform(3.2, 5.4); x, y = r * math.cos(a), r * math.sin(a)
        k.stone(x, y, signature.ground(k, x, y) - 0.1, rng.uniform(0.7, 1.3), STONE_COL * rng.uniform(0.85, 1.05), seed=i, f=3, squash=0.6)


# ---------------------------------------------------------------- the arena
def pedestal(k, r=1.45, h=0.95):
    """a round carved stone with brass bands and a lit top"""
    q = r / 1.45
    k.shape(made_of(organic.turned([(1.45 * q, -0.4), (1.45 * q, 0.12), (1.32 * q, 0.2), (1.2 * q, 0.26), (1.14 * q, h - 0.28), (1.3 * q, h - 0.16), (1.3 * q, h), (0, h)],
                                   STONE_COL * 1.05, n=28, crisp=0.6), STONE))
    for i in range(12):
        a = i / 12 * math.tau
        k.shape(made_of(organic.slab(0.42 * q, 0.1, h - 0.62, STONE_COL * (1.45 if i % 2 else 1.2), bevel=0.03), STONE), math.sin(a) * 1.17 * q, -math.cos(a) * 1.17 * q, 0.3, rot_z(a))
    m = k.sub(); m.b = k.metal
    for rr, z in ((1.33, 0.2), (1.31, h - 0.08)):
        m.ring(0, 0, z, rr * q, 0.035, BRASS, n=40, m=6)
    band(k, 1.02 * q, 0.07, h + 0.012, GOLD, n=40, glow=True)
    glow_disc(k, 0.92 * q, h + 0.008, (1.0, 0.9, 0.62), (0.55, 0.36, 0.3))


def arena_floor(k, scale=1.0, drop=None, inner=1.3):
    """three shallow round steps with brass between them, lowest in the middle; 4 m in radius at scale 1"""
    s = scale; m = k.sub(); m.b = k.metal
    for r0, r1, n, h, tone in ((inner, 2.35, 12, 0.05, 1.12), (2.43, 3.22, 18, 0.15, 0.95), (3.3, 4.0, 24, 0.26, 1.08)):
        paving(k, r0 * s, r1 * s, n, h * min(s, 1.3), STONE_COL * tone, turn=r1, drop=drop)
    for r, h in ((2.39, 0.1), (3.26, 0.2)):
        band(m, r * s, 0.12 * s, h * min(s, 1.3), BRASS, drop=drop)
    for i in range(12):                                              # small lit marks around the middle
        a = (i + 0.5) / 12 * math.tau; x, y = math.cos(a) * 1.92 * s, math.sin(a) * 1.92 * s
        w, l = 0.05 * s, (0.2 if i % 3 else 0.32) * s; u, v = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        o = np.array([x, y, 0.075 * min(s, 1.3) + (drop(x, y) if drop else 0)])
        k.shape(flat([[o - u * l, o + v * w, o + u * l, o - v * w][::-1]], [GOLD]), glow=True)


def arena(k):
    """the Game Match arena without its moving parts (the card, the sword and the arrows are placed by world.py)"""
    drop = lambda x, y: signature.ground(k, x, y)
    arena_floor(k, drop=drop)
    pedestal(k.sub(0, 0, signature.SINK))
    for i, a in enumerate((0.55, 1.05, 2.1, 2.6)):                    # low posts with a small light, open toward the pad
        x, y = 4.35 * math.cos(a), 4.35 * math.sin(a); p = k.sub(x, y, signature.ground(k, x, y), rot_z(a))
        p.shape(made_of(organic.slab(0.55, 0.55, 1.35 + 0.25 * (i in (1, 2)), STONE_COL, bevel=0.07, z0=-0.3), STONE))
        p.gem(0, 0, 1.62 + 0.25 * (i in (1, 2)), 0.16, 0.5, CYAN, glow=True)


# ---------------------------------------------------------------- the catalog monolith
MONO_H, MONO_W, MONO_D, MONO_IN = 7.0, 3.4, 1.7, 0.24


def _taper(s, h=MONO_H):
    """narrow a shape toward the top, as the whole slab does"""
    V = s.V.copy(); f = 1 - MONO_IN * np.clip(V[:, 2] / h, 0, 1); V[:, 0] *= f; V[:, 1] *= f
    return Shape(V, s.F, s.N, s.C)


def mono_front(z):
    """y of the slab's front face at height z"""
    return -MONO_D / 2 * (1 - MONO_IN * z / MONO_H)


SCREEN_BOX = (1.02, 2.15, 5.5)       # half width, bottom, top


def monolith(k):
    """the tapering slab with its frame, letters and turntable. The icons and the turning model are placed by world.py"""
    g = signature.SINK; k = k.sub(0, 0, g); m = k.sub(); m.b = k.metal
    k.shape(made_of(organic.slab(MONO_W + 0.8, MONO_D + 0.8, 0.95, STONE_COL * 0.9, bevel=0.1, z0=-0.6), STONE))
    k.shape(made_of(_taper(organic.slab(MONO_W, MONO_D, MONO_H, STONE_COL, bevel=0.14)), STONE))
    tilt = rot_x(-math.atan2(MONO_D / 2 * MONO_IN, MONO_H))
    hw, z0, z1 = SCREEN_BOX
    for s in (-1, 1):                                                  # brass edges down the slab and around the screen
        for front in (-1, 1):
            line = [(s * (MONO_W / 2 - 0.05) * f, front * (MONO_D / 2 - 0.05) * f, z) for z in (0.3, 3.0, MONO_H - 0.1) for f in (1 - MONO_IN * z / MONO_H,)]
            m.shape(organic.tube(line, [0.07] * 3, BRASS, n=6, bands=0, foot=1, tip=False, mat=PLAIN))
        a, b = z0 - 0.07, z1 + 0.07
        m.shape(organic.tube([(s * (hw + 0.07), mono_front(a) - 0.03, a), (s * (hw + 0.07), mono_front(b) - 0.03, b)], [0.08, 0.08], BRASS, n=6, bands=0, foot=1, tip=False, mat=PLAIN))
    for z in (z0 - 0.07, z1 + 0.07):
        m.shape(organic.tube([(-hw - 0.12, mono_front(z) - 0.03, z), (hw + 0.12, mono_front(z) - 0.03, z)], [0.08, 0.08], BRASS, n=6, bands=0, foot=1, tip=False, mat=PLAIN))
    signature.words(k, 'CATALOG', 0, mono_front(6.0) - 0.05, 5.78, 0.44, GOLD, depth=0.16, glow=True, R=tilt)
    top = k.sub(0, 0, MONO_H)
    top.shape(made_of(organic.slab(2.2, 1.0, 0.24, STONE_COL * 1.15, bevel=0.06), STONE), 0, 0, -0.08)
    c = m.sub(0, 0, MONO_H + 0.52, rot_x(math.pi / 2)); c.ring(0, 0, 0, 0.42, 0.075, BRASS, n=28, m=6)
    k.gem(0, 0, MONO_H + 0.52, 0.2, 0.6, CYAN, glow=True)
    for z in (1.15, 1.65):                                             # carved lines under the screen
        k.box(0, mono_front(z) - 0.01, z, 2.3, 0.05, 0.07, STONE_COL * 0.6)
    t = k.sub(0, -2.75, k.dip(0, -2.75))                               # the turntable
    t.shape(made_of(organic.turned([(0.95, -0.4), (0.95, 0.12), (0.62, 0.24), (0.5, 0.7), (0.95, 0.9), (1.2, 0.96), (1.2, 1.08), (0, 1.08)], STONE_COL * 1.05, n=28, crisp=0.6), STONE))
    tm = t.sub(); tm.b = k.metal; tm.ring(0, 0, 1.03, 1.2, 0.05, BRASS, n=40, m=6)
    band(t, 0.98, 0.05, 1.09, GOLD, n=40, glow=True); glow_disc(t, 0.8, 1.087, (0.8, 0.72, 1.0), STONE_COL * 1.3)
    for s in (-1, 1):
        arrow(t.sub(s * 1.55, 0, 1.75), s, 0.62)


def icon_sheet(folder):
    """the screen: 3 by 4 rounded pictures made from the games' covers, and a slider on the right as in the sketch"""
    W, H = 512, 836; cols, rows = ICONS; cell, step_x, step_y, x0, y0 = 128, 150, 196, 26, 36
    img = PNMImage(W, H); img.fill(*[float(x) * 0.34 for x in SCREEN])
    best = sorted(GAMES, key=lambda g: -g[5])[:cols * rows]
    mask = np.hypot(*np.meshgrid(*[np.maximum(np.abs(np.arange(cell) - cell / 2 + 0.5) - (cell / 2 - 26), 0)] * 2)) <= 26
    edge = tuple(float(x) for x in SCREEN * 1.05)
    for i, g in enumerate(best):
        src = PNMImage()           # found through the model path: the game may be started from any folder
        if not src.read(Filename(getModelPath().findFile(f'{folder}/{g[0]}.png'))):
            print('cover picture missing:', g[0]); continue
        w = src.getXSize(); sq = PNMImage(w, w); sq.copySubImage(src, 0, 0, 0, int(w * 0.1), w, w)
        ic = PNMImage(cell, cell); ic.quickFilterFrom(sq)
        x, y = x0 + (i % cols) * step_x, y0 + (i // cols) * step_y
        for r in range(cell):
            on = np.flatnonzero(mask[r])
            a, b = int(on[0]), int(on[-1]) + 1
            img.copySubImage(ic, x + a, y + r, a, r, b - a, 1)
            for e in (a - 3, a - 2, a - 1, b, b + 1, b + 2):
                img.setXel(x + e, y + r, *edge)
    for y in range(40, H - 40):
        lit = 1.0 if 60 < y < 200 else 0.5
        for x in range(480, 492):
            img.setXel(x, y, *[float(c) * lit for c in SCREEN])
    t = Texture('catalog-icons'); t.load(img); t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setAnisotropicDegree(4)
    return t
