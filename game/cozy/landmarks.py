"""Handcrafted landmarks: the big shapes you can see from far away on every planet, and the small told-a-story
spots you find when you walk out of the village.

Each planet gets a few large, deliberately placed formations with strong silhouettes (a giant old tree on a hill,
a ring of standing stones, sandstone mesas, jagged rock spires and a natural arch, a leaning ruined tower, a huge
blossom tree, a windmill and giant mushrooms, a floating ring of stone slabs, tall hoodoo pillars with platforms)
and a few quiet discoveries closer by (an old camp with a tent and a cold fire, a crashed old probe with a tilted
dish, a weathered signpost). Everything is made from simple shapes so it stays light to draw: one lit mesh and
one glowing mesh per planet. Some worlds also hide a small cave under a rock overhang, with a lamp left burning
inside. All of it is original to IndieVerse."""
import math
import numpy as np
from direct.interval.IntervalGlobal import LerpHprInterval
from . import bazaar, fourworlds, geo, hearth_art, homestead, lumen, lumen_art, organic, worlds_art
from .geo import Builder, basis_from_up, blob, rot_x, rot_y, rot_z
from .kit import Kit
from .data import c as hexc


def mixc(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def shade(c, k):
    return tuple(min(1.0, max(0.0, x * k)) for x in c)


# ------------------------------------------------------------------ shapes (local frame: z up, base at z = 0)
def spire(k, h, r, col, seed=0, lean=0.12, segs=5):
    """a weathered rock pillar in one piece: it swells and narrows in layers, leans a little and ends in a worn cap"""
    rng = np.random.default_rng(seed)
    n = segs * 5 + 1
    t = np.linspace(0, 1, n)
    x = np.cumsum(rng.uniform(-1, 1, n) * lean * r * 0.28); y = np.cumsum(rng.uniform(-1, 1, n) * lean * r * 0.28)
    x -= x[0]; y -= y[0]
    rr = r * (1.12 - 0.6 * t) * (1 + 0.1 * np.sin(t * segs * math.tau + seed)) * rng.uniform(0.95, 1.05, n)
    rr[-1] *= 0.72
    s = organic.tube(np.stack([x, y, -2.4 + (h + 2.4) * t], 1), rr, col, n=18, bands=0.03, foot=0.62, mat=organic.STONE)
    band = 1 + 0.1 * np.sin(s.V[:, 2] / h * segs * math.tau * 1.5 + 0.12 * s.V[:, 0])           # layers of stone
    s = organic.weather(organic.made_of(organic.Shape(s.V, s.F, s.N, s.C[:, :3] * band[:, None]), organic.STONE), r * 0.09, seed, 0.9 / max(r, 0.5))
    k.shape(organic.Shape(s.V, s.F, organic.vertex_normals(s.V, s.F), s.C))
    return (x[-1], y[-1], h)


def arch(k, span, height, thick, col, seed=0):
    """a natural stone arch in one piece, with thick feet and a lighter worn back"""
    a = np.linspace(0, math.pi, 17)
    path = np.stack([-np.cos(a) * span / 2, 0.12 * thick * np.sin(a * 3 + seed), np.sin(a) * height], 1)
    path = np.vstack([path[0] - (0, 0, 2.6), path, path[-1] - (0, 0, 2.6)])
    foot = 1.0 + 0.6 * (1 - np.sin(np.clip(np.concatenate([[0], a, [math.pi]]), 0, math.pi)))
    s = organic.tube(path, thick * 0.78 * foot * (1 + 0.07 * np.sin(np.arange(19) * 1.9 + seed)), col, n=18, bands=0.03, foot=1.0, tip=False, squash=1.15, fine=2, mat=organic.STONE)
    s = organic.weather(s, thick * 0.12, seed, 0.9 / thick)
    N = organic.vertex_normals(s.V, s.F)
    k.shape(organic.made_of(organic.Shape(s.V, s.F, N, np.clip(s.C[:, :3] * (0.86 + 0.2 * np.clip(N[:, 2:3], -0.8, 1) + 0.1 * np.clip(s.V[:, 2:3] / height, 0, 1)), 0, 1)), organic.STONE))
    for i, sx in enumerate((-1, 1, -1, 1)):
        k.stone(sx * (span / 2 + thick * (0.9 if i < 2 else -0.8)), thick * (0.7 - 1.3 * (i % 3)), k.dip(span / 2, 0), thick * (0.55 if i < 2 else 0.35), shade(col, 0.95), seed=seed + i)


def mesa(k, r, h, cols, seed=0):
    """a flat-topped butte: steep layered walls, a soft shoulder of fallen sand and a few boulders at its foot"""
    rng = np.random.default_rng(seed)
    pr, cc = [(r * 1.5, -3.2), (r * 1.3, h * 0.06), (r * 1.12, h * 0.2)], [cols[1], cols[1], cols[0]]
    layers = 6
    for i in range(layers):
        z0, z1 = h * (0.2 + 0.8 * i / layers), h * (0.2 + 0.8 * (i + 1) / layers)
        rr = r * (1.04 - 0.045 * i) * rng.uniform(0.97, 1.03); c = cols[i % len(cols)]
        pr += [(rr, z0 + (z1 - z0) * 0.12), (rr * 0.985, z0 + (z1 - z0) * 0.8), (rr * 0.94, z1)]; cc += [shade(c, 0.88), shade(c, 1.04), shade(c, 0.74)]
    pr += [(rr * 0.86, h * 1.015), (rr * 0.45, h * 1.03), (0, h * 1.03)]; cc += [shade(cols[0], 1.1)] * 3
    s = organic.turned(pr, cc, n=36, crisp=9)
    a = np.arctan2(s.V[:, 1], s.V[:, 0])
    w = 1 + 0.07 * np.sin(a * 3 + seed) + 0.045 * np.sin(a * 5 + 1.3 * seed) - 0.05 * np.clip(np.sin(a * 8 + seed), 0.5, 1)
    V = s.V * np.stack([w, w * 0.9, np.ones_like(w)], 1)
    k.shape(organic.made_of(organic.Shape(V, s.F, organic.vertex_normals(V, s.F), np.clip(s.C, 0, 1)), organic.STONE))
    for i in range(7):
        a = rng.uniform(0, math.tau); d = r * rng.uniform(1.25, 1.6)
        k.stone(math.cos(a) * d, math.sin(a) * d, k.dip(d, 0), rng.uniform(0.5, 1.2), shade(cols[1], 0.9), seed=seed + i)


def giant_tree(k, h, trunk, bark, leaves, seed=0, blossoms=None):
    """an old tree with a thick twisted trunk on spreading roots, a few big limbs and a wide crown leaning to one side"""
    rng = np.random.default_rng(seed); parts = []
    t = np.linspace(0, 1, 9); H = h * 0.62
    x = trunk * 0.55 * np.sin(t * 5 + seed); y = trunk * 0.45 * np.sin(t * 4 + 1 + seed)
    p = np.stack([x - x[0], y - y[0], -0.8 + (H + 0.8) * t], 1)
    parts.append(organic.tube(p, trunk * np.array([1.75, 1.2, 1.0, 0.92, 0.86, 0.8, 0.72, 0.6, 0.45]), bark, n=22, flare=0.16, bands=0.1, foot=0.7, tip=False, fine=3))
    for i in range(6):                                                                   # roots
        a = i / 6 * math.tau + rng.uniform(-0.25, 0.25); L = trunk * rng.uniform(2.4, 3.4)
        d = np.array([math.cos(a), math.sin(a), 0])
        q = np.array([d * trunk * 0.7 + (0, 0, trunk * 0.9), d * L * 0.5 + (0, 0, trunk * 0.32), d * L * 0.8 + (0, 0, 0.05), d * L + (0, 0, -0.5)])
        parts.append(organic.tube(q, trunk * np.array([0.5, 0.36, 0.24, 0.1]), bark, n=11, foot=0.9, fine=3))
    q = [(p[-1][0], p[-1][1], h * 0.8, h * 0.2, 0.72)]
    for i in range(7):
        a = i / 7 * math.tau + rng.uniform(-0.25, 0.25); d = h * rng.uniform(0.25, 0.36) * (1.15 if math.cos(a) > 0 else 0.92)
        c = (p[-1][0] + math.cos(a) * d, p[-1][1] + math.sin(a) * d, h * rng.uniform(0.58, 0.72), h * rng.uniform(0.13, 0.18), 0.7)
        q.append(c); s = p[4 + i % 4]; e = np.array(c[:3]) - (0, 0, h * 0.03)
        m = (s + e) / 2 + (0, 0, -h * 0.03)
        parts.append(organic.tube([s, (s + m) / 2, m, (m + e) / 2 + (0, 0, h * 0.01), e], trunk * np.array([0.42, 0.34, 0.28, 0.2, 0.1]), bark, n=10, foot=0.95, tip=False, fine=2))
    for i in range(6):
        a = i / 6 * math.tau + 0.4; d = h * rng.uniform(0.12, 0.24)
        q.append((p[-1][0] + math.cos(a) * d, p[-1][1] + math.sin(a) * d, h * rng.uniform(0.74, 0.86), h * rng.uniform(0.11, 0.15), 0.75))
    k.shape(organic.merge(parts))
    k.shape(organic.crown(q, leaves if blossoms is None else mixc(blossoms, leaves, 0.18), seed, f=5, rough=0.11,
                          top=None if blossoms is None else mixc(blossoms, (1, 1, 1), 0.3)))
    return tuple(p[-1])


def dead_tree(k, h, trunk, bark, seed=0):
    """a tall bare tree, twisted by the wind"""
    k.shape(organic.bare_tree(bark, seed + 3, 0), k=h / 3.6)


def crystal_cluster(k, h, col, glow_col, seed=0):
    """a crown of tall crystals: deep colour at the foot, brighter at the tips, thin pale edges"""
    rng = np.random.default_rng(seed)
    k.stone(0, 0, -0.4, h * 0.24, shade(col, 0.42), seed=seed, f=4, squash=0.45)
    for i in range(9):
        a = i * 2.4 + rng.uniform(-0.3, 0.3); d = h * (0.0 if i == 0 else rng.uniform(0.08, 0.17))
        hh = h * (1.0 if i == 0 else rng.uniform(0.32, 0.7))
        R = rot_z(a) @ rot_y(0.05 if i == 0 else rng.uniform(0.18, 0.5))
        k.shape(organic.crystal(hh, hh * 0.13, shade(col, rng.uniform(0.85, 1.08)), seed=seed * 10 + i), math.cos(a) * d, math.sin(a) * d, -0.5, R)
    k.gem(0, 0, h * 1.05, h * 0.03, h * 0.08, glow_col, glow=True)


def stone_circle(k, r, n, h, col, seed=0, lean=0.0, lintel=True):
    """a ring of old standing stones, some still carrying a stone across their tops"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        a = i / n * math.tau
        x, y = math.cos(a) * r, math.sin(a) * r
        lint = lintel and i % 3 == 0
        hh = h * (0.95 if lint or (lintel and i % 3 == 1) else rng.uniform(0.7, 1.05))
        R = rot_z(a + math.pi / 2) @ rot_x(0.0 if lint else rng.uniform(-lean, lean))
        k.shape(organic.boulder(shade(col, rng.uniform(0.9, 1.08)), seed + i, 5, cuts=2, lump=0.05, boxy=1.0, foot=0.72, moss=(0.36, 0.44, 0.27) if i % 2 else None,
                                size=(0.66 * h / 4, 0.44 * h / 4, hh / 2 + 0.4)), x, y, hh / 2 - 0.4, R)
        if lint:
            b = (i + 1) / n * math.tau
            mx, my = (math.cos(a) + math.cos(b)) / 2 * r, (math.sin(a) + math.sin(b)) / 2 * r
            k.shape(organic.boulder(col, seed + i + 40, 5, cuts=0, lump=0.035, boxy=1.0, foot=0.8,
                                    size=(r * math.sin(math.pi / n) + h / 6, 0.38 * h / 4, 0.26 * h / 4)), mx, my, h * 0.95 + 0.2 * h / 4, rot_z((a + b) / 2 + math.pi / 2))
    k.stone(0, 0, -0.1, r * 0.2, shade(col, 0.85), seed=seed, squash=0.35)


def ruined_tower(k, h, r, col, lamp_col=None, seed=0):
    rng = np.random.default_rng(seed)
    k.cyl(0, 0, -0.8, r * 1.15, 1.6, shade(col, 0.85), n=10, r2=r)
    k.cyl(0, 0, 0.6, r, h * 0.75, col, n=10, r2=r * 0.9, jit=0.05)
    top = 0.6 + h * 0.75
    for i in range(10):         # broken crown: uneven merlons
        a = i / 10 * math.tau
        if rng.random() < 0.3:
            continue
        hh = rng.uniform(0.4, 1.6)
        k.box(math.cos(a) * r * 0.85, math.sin(a) * r * 0.85, top, r * 0.45, r * 0.35, hh, shade(col, 0.95), R=rot_z(a + math.pi / 2), jit=0.05)
    for z in (h * 0.25, h * 0.5):
        a = rng.uniform(0, math.tau)
        k.box(math.cos(a) * r * 0.92, math.sin(a) * r * 0.92, z, r * 0.28, r * 0.2, r * 0.5, (0.08, 0.07, 0.08), R=rot_z(a + math.pi / 2))
    if lamp_col is not None:
        k.lantern(0, 0, top + 0.1, col=lamp_col, s=3.0)
    for i in range(6):          # fallen blocks round the base
        a = rng.uniform(0, math.tau); d = r * rng.uniform(1.4, 2.4)
        k.box(math.cos(a) * d, math.sin(a) * d, -0.3, r * 0.4, r * 0.3, r * 0.3, shade(col, 0.8), R=rot_z(rng.uniform(0, 3)) @ rot_x(rng.uniform(-0.3, 0.3)))


def windmill(k, h, body, roof, sail, seed=0):
    k.cyl(0, 0, -0.6, h * 0.2, h * 0.75 + 0.6, body, n=8, r2=h * 0.13, jit=0.04)
    k.cone(0, 0, h * 0.75, h * 0.17, h * 0.22, roof, n=8)
    k.box(0, -h * 0.13, 0.0, h * 0.09, 0.2, h * 0.14, shade(body, 0.5))
    hub = (0, -h * 0.18, h * 0.66)
    k.ball(*hub, h * 0.035, shade(roof, 0.8))
    for i in range(4):
        a = i / 4 * math.tau + 0.4
        R = rot_y(a)
        k.box(hub[0], hub[1] - 0.15, hub[2], h * 0.03, 0.12, h * 0.42, shade(sail, 0.7), R=R)
        off = R @ np.array([h * 0.055, 0, h * 0.1])
        k.box(hub[0] + off[0], hub[1] - 0.2, hub[2] + off[2], h * 0.08, 0.06, h * 0.3, sail, R=R)
    for z in (h * 0.25, h * 0.45):
        k.box(0, -h * 0.17 + 0.05, z, h * 0.05, 0.1, h * 0.07, (1.0, 0.82, 0.5), glow=True)


def mushroom(k, h, stem, cap, spots, seed=0):
    k.shape(organic.mushroom(cap, stem, seed, spots, n=24), k=h / 1.33)


def monolith_ring(k, r, n, h, col, glow_col, seed=0):
    """a ring of tall stone slabs floating above a low plinth, each with a glowing seam"""
    rng = np.random.default_rng(seed)
    k.cyl(0, 0, -0.6, r * 0.5, 1.2, shade(col, 0.8), n=32, r2=r * 0.42)
    k.gem(0, 0, h * 0.75, h * 0.08, h * 0.25, glow_col, glow=True)
    for i in range(n):
        a = i / n * math.tau
        z = h * 0.35 + math.sin(i * 1.7) * h * 0.08
        R = rot_z(a + math.pi / 2) @ rot_x(rng.uniform(-0.12, 0.12))
        x, y = math.cos(a) * r, math.sin(a) * r
        k.slab(x, y, z, h * 0.22, h * 0.08, h * 0.6, shade(col, rng.uniform(0.9, 1.1)), R=R, bevel=0.12, edge=1.45)
        k.box(x * 0.985, y * 0.985, z + h * 0.08, h * 0.03, h * 0.09, h * 0.42, glow_col, R=R, glow=True)


def stacked_stones(k, h, col, seed=0):
    """flat river stones balanced on each other, smaller toward the top"""
    rng = np.random.default_rng(seed)
    z = -0.3; i = 0
    while z < h:
        r = rng.uniform(0.85, 1.15) * (1.25 - 0.6 * max(0, z) / h)
        k.stone(rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), z + r * 0.4, r, shade(col, rng.uniform(0.85, 1.12)), seed=seed + i, f=4, squash=0.5, cuts=2, lump=0.06, foot=0.7)
        z += r * 0.8; i += 1


def hoodoo_platform(k, h, rock, grass, seed=0):
    """a rock pillar that carries a round shelf with a thick lip of grass"""
    spire(k, h - 0.5, 1.6, rock, seed=seed, lean=0.05, segs=4)
    k.shape(organic.boulder(shade(rock, 0.95), seed, 5, cuts=3, lump=0.06, size=(3.2, 3.1, 0.85), boxy=0.3, foot=0.6), 0, 0, h - 0.8)
    k.shape(organic.made_of(organic.boulder(grass, seed + 5, 6, cuts=0, lump=0.07, size=(3.4, 3.3, 0.55), boxy=0.25, foot=0.55), organic.LEAF), 0, 0, h - 0.15)
    k.ball(0.8, 0.4, h + 0.9, 0.35, (1.0, 0.84, 0.35), glow=True)


# ------------------------------------------------------------------ the small discoveries
def old_camp(k, rng, tent_col):
    k.roof(0, 0, 0, 2.6, 3.0, 1.9, tent_col)
    k.box(0, -1.5, 0, 0.9, 0.05, 1.1, shade(tent_col, 0.35))
    for i in range(7):               # fire ring and two logs
        a = i / 7 * math.tau
        k.stone(3.0 + math.cos(a) * 0.7, -1.2 + math.sin(a) * 0.7, 0.05, 0.24, (0.48, 0.45, 0.42), seed=i)
    k.cyl(3.0, -1.2, 0.05, 0.12, 0.9, (0.3, 0.2, 0.14), n=6, R=rot_y(1.2) @ rot_z(0.4))
    k.cyl(4.6, -1.0, 0.0, 0.2, 1.8, (0.45, 0.3, 0.2), n=7, R=rot_x(math.pi / 2) @ rot_y(0.0) @ rot_z(0.3))
    k.cyl(1.5, -2.5, 0.0, 0.2, 1.6, (0.42, 0.28, 0.19), n=7, R=rot_y(math.pi / 2) @ rot_x(0.2))
    k.lantern(1.6, -2.4, 0.4, s=1.0)
    k.box(-1.8, -1.0, 0, 0.6, 0.45, 0.45, (0.5, 0.36, 0.22), jit=0.05)        # a crate
    k.box(-1.8, -1.0, 0.45, 0.62, 0.47, 0.05, (0.35, 0.25, 0.16))


def old_probe(k, rng, metal):
    """a crashed old probe: a tilted dish on struts, a half-buried body, scattered panels"""
    t = k.sub(0, 0, 0, rot_x(0.35) @ rot_y(-0.25))
    t.cyl(0, 0, -0.5, 0.9, 1.5, shade(metal, 0.7), n=8, r2=0.8)
    t.box(0, 0, 1.0, 1.4, 1.4, 1.0, metal, jit=0.05)
    for s in (-1, 1):
        t.box(s * 1.8, 0, 1.4, 2.0, 0.08, 0.8, (0.18, 0.26, 0.42))
        t.box(s * 1.8, 0, 1.4, 2.04, 0.04, 0.05, shade(metal, 0.6))
    d = t.sub(0, -0.2, 2.1, rot_x(-0.9))
    d.lathe(0, 0, 0, [(0.05, 0.0), (0.9, 0.25), (1.6, 0.6), (1.65, 0.68)], shade(metal, 1.15), n=18)
    d.cyl(0, 0, 0, 0.04, 1.1, shade(metal, 0.5), n=4)
    d.ball(0, 0, 1.15, 0.1, (1.0, 0.35, 0.25), glow=True)
    for i in range(4):
        a = rng.uniform(0, math.tau); r = rng.uniform(2.5, 4.5)
        k.box(math.cos(a) * r, math.sin(a) * r, -0.05, rng.uniform(0.4, 0.9), rng.uniform(0.3, 0.6), 0.08, shade(metal, 0.8), R=rot_z(a) @ rot_x(0.2))


def signpost(k, wood, sign):
    k.cyl(0, 0, -0.4, 0.1, 2.6, wood, n=6)
    for i, (a, z) in enumerate(((0.3, 1.8), (2.2, 1.45), (4.0, 1.15))):
        R = rot_z(a)
        k.box(0.55 * math.cos(a), 0.55 * math.sin(a), z, 1.1, 0.06, 0.28, sign if i == 0 else shade(sign, 0.85), R=R)


# ------------------------------------------------------------------ the plan for every planet
# (kind, angle from the village in planet radii, size)
def cave(k, r, rock, lamp_col, inner=None, seed=0):
    """a rock overhang with a dark hollow under it: lumpy boulders in a horseshoe, a heavy roof stone, a lamp
    someone left burning inside and a few belongings (or glowing crystals) in the back"""
    rng = np.random.default_rng(seed)
    n = 11
    for row, (zf, rf) in enumerate(((0.0, 1.0), (0.5, 0.92))):
        for i in range(n):
            a = -0.3 * math.pi + 1.6 * math.pi * i / (n - 1)       # open toward -y
            rr = r * rf * rng.uniform(0.9, 1.08)
            k.stone(math.cos(a) * rr, math.sin(a) * rr * 0.85 + r * 0.25, zf * r - 0.4, r * rng.uniform(0.46, 0.6),
                    shade(rock, rng.uniform(0.85, 1.05)), seed=seed + row * 20 + i, f=4, squash=0.92)
    k.stone(0, r * 0.25, r * 0.98, r * 1.25, shade(rock, 1.08), f=7, squash=0.45, seed=seed + 50)    # the roof stone
    k.stone(r * 0.4, -r * 0.2, r * 1.32, r * 0.4, shade(rock, 0.95), f=4, squash=0.6, seed=seed + 51)
    k.box(0, r * 0.55, -0.3, r * 1.5, r * 0.3, r * 1.05, shade(rock, 0.3))                              # deep shade at the back
    k.box(0, r * 0.2, -0.32, r * 1.3, r * 0.8, 0.34, shade(rock, 0.42))                                   # trodden floor
    hz = r * 0.75
    k.cyl(-r * 0.15, r * 0.05, hz, 0.025, 0.5, (0.12, 0.1, 0.1), n=5)                                  # a lamp on a hook
    k.lantern(-r * 0.15, r * 0.05, hz - 0.45, col=lamp_col, s=1.4)
    k.ball(-r * 0.15, r * 0.05, hz - 0.2, 0.55, lamp_col, glow=True, squash=0.8)                    # its warm glow on the stone
    if inner == 'crystals':
        for j in range(6):
            a = rng.uniform(-0.6, 0.6)
            h = rng.uniform(0.7, 1.4)
            k.shape(organic.crystal(h, h * 0.2, (0.45, 0.72, 0.92), seed=j, glow=True), math.sin(a) * r * 0.6, r * 0.42 + rng.uniform(-0.1, 0.15) * r, -0.3,
                    R=rot_x(rng.uniform(-0.3, 0.3)), glow=True)
    else:
        k.box(r * 0.45, r * 0.35, -0.3, 0.7, 0.5, 0.5, (0.5, 0.36, 0.22), jit=0.04)                       # a crate
        k.box(r * 0.45, r * 0.35, 0.2, 0.72, 0.52, 0.05, (0.35, 0.25, 0.16))
        k.box(-r * 0.4, r * 0.3, -0.25, 1.4, 0.6, 0.12, (0.62, 0.36, 0.3))                               # a bedroll
        k.cyl(r * 0.1, -r * 0.05, -0.3, 0.32, 0.12, (0.32, 0.3, 0.28), n=8)                                # an old fire ring
    for j in range(5):                                                                                 # rubble at the mouth
        k.stone(rng.uniform(-r, r), -r * rng.uniform(0.55, 0.9), -0.1, rng.uniform(0.25, 0.55),
                shade(rock, rng.uniform(0.85, 1.0)), seed=seed + 60 + j)


PLAN = {
    'hearth': [('giant_tree', 0.42, 22), ('stones', 0.6, 9), ('camp', 0.24, 1), ('probe', 0.36, 1), ('sign', 0.17, 1), ('cave', 0.66, 4.2)],
    'lumen': [('crown', 0.42, 22), ('tower', 0.52, 15), ('probe', 0.3, 1), ('sign', 0.17, 1), ('cave', 0.74, 4.0)],
    'bazaar': [('mesa', 0.62, 11), ('mesa', 0.74, 8), ('windmill', 0.6, 8), ('probe', 0.3, 1), ('camp', 0.25, 1)],
    'ironpeak': [('spires', 0.44, 18), ('arch', 0.6, 15), ('tower', 0.75, 13), ('camp', 0.26, 1), ('cave', 0.54, 4.4)],
    'hollowmoon': [('dead_tree', 0.42, 18), ('tower', 0.56, 15), ('stones', 0.7, 9), ('probe', 0.3, 1), ('sign', 0.19, 1)],
    'bloomfall': [('blossom_tree', 0.42, 18), ('arch', 0.6, 14), ('stones', 0.74, 8), ('camp', 0.26, 1), ('sign', 0.17, 1)],
    'kettle': [('windmill', 0.44, 8), ('mushrooms', 0.56, 8), ('stacked', 0.7, 5), ('camp', 0.26, 1), ('sign', 0.17, 1), ('cave', 0.62, 3.8)],
    'tessera': [('monoliths', 0.74, 12), ('stacked', 0.55, 5), ('crystal', 0.62, 6), ('probe', 0.3, 1)],
    'skyhop': [('hoodoos', 0.5, 14), ('arch', 0.68, 12), ('probe', 0.32, 1), ('sign', 0.17, 1), ('cave', 0.56, 4.0)],
}


# landmarks with a place of their own: (planet, number in its plan) -> (metres from the pad, compass bearing)
PLACE = {('hearth', 0): (18.0, 240.0), ('lumen', 0): lumen.CROWN, ('lumen', 1): (24.0, 5.0), ('lumen', 2): (25.0, 285.0), ('lumen', 3): (7.0, 140.0),
         ('bazaar', 0): (25.0, 312.0), ('bazaar', 1): (26.0, 112.0), ('bazaar', 2): (20.0, 62.0), ('bazaar', 4): (15.0, 358.0)}


SIDE = {('hearth', 'probe'): 34.0}            # the probe lies opposite the campfire, never in one view with it


def _new(p):
    """does this planet wear the Blender models?"""
    return hearth_art.ready(p) or worlds_art.ready(p)


def build(world, p):
    """make the landmarks of planet p; returns (lit Builder, glowing Builder, list of landmark directions)"""
    rng = np.random.default_rng(p.d['seed'] + 777)
    b, gl = Builder(), Builder()
    low, high, rock, acc = [hexc(c) for c in p.d['ground']]
    warm = (1.0, 0.82, 0.48)
    lmd = world._landmark_dir(p) if p.d['kind'] in ('genre', 'shop') else None
    used = []
    dirs = []
    plan = PLAN.get(p.id, [])
    for n_i, (kind, ang_k, size) in enumerate(plan):
        ang = ang_k
        best = None
        fixed = (worlds_art.PLACE.get((p.id, n_i)) if worlds_art.ready(p) else None) or PLACE.get((p.id, n_i))
        if fixed:
            pick_br = math.radians(fixed[1]); ang = fixed[0] / p.R
            best = world._frame_at_raw(p, ang, pick_br)
        for tries in range(0 if fixed else 128):
            br = rng.uniform(0, math.tau)
            a_try = ang + 0.05 * (tries // 16)        # a little further out if the ring of places is in the way
            d = world._frame_at_raw(p, a_try, br)
            pick_br = br
            side = SIDE.get((p.id, kind))
            if side and abs((math.degrees(br) - side + 180) % 360 - 180) > 50:
                continue
            d = np.asarray(d, float); d /= np.linalg.norm(d)
            ok = True
            if lmd is not None and size <= 2:           # the small places stay off the line that comes over the pad to the door
                vd = np.asarray(p.pad_dir, float); a, c = d - vd * (d @ vd), lmd - vd * (lmd @ vd)
                if a @ c < -0.77 * np.linalg.norm(a) * np.linalg.norm(c):
                    continue
            if lmd is not None and math.acos(np.clip(d @ lmd, -1, 1)) < 0.32:
                ok = False
            if any(d @ q[0] > math.cos(q[2] + (0.04 if size <= 2 else 0.12)) for q in p.terrain.plots):
                ok = False                                # the level places belong to the big landmarks
            for u in used:
                if math.acos(np.clip(d @ u, -1, 1)) < 0.28:
                    ok = False
            h = p.terrain.height(d)
            if hasattr(p.terrain, 'mountains') and p.terrain.mountains(d[None, :])[0] * p.terrain.amp > 0.035:
                ok = False                                # not up on the mountain ranges
            if getattr(p, 'sea', None) and h < p.sea + 0.5:
                ok = False
            here = np.asarray([p.center.x, p.center.y, p.center.z]) + d * h
            clear = 6.0 + size * 0.3 if size > 2 else {'camp': 8.5, 'sign': 5.5}.get(kind, 6.0)
            for it in p.interactables:
                q = np.asarray([it.pos.x, it.pos.y, it.pos.z])
                if np.linalg.norm(q - here) < clear:
                    ok = False; break
            if ok:
                best = d; ang = a_try; break
        if best is None:
            if __import__('os').environ.get('COZY_LM_DEBUG'):
                print('landmark skipped', p.id, kind, 'interactables', len(p.interactables), 'R', p.R, 'sea', getattr(p, 'sea', None))
            continue
        d = best
        used.append(d)
        h = p.terrain.height(d)
        k = Kit(b, gl, M=basis_from_up(d, rng.uniform(0, math.tau)), o=d * (h - 0.2), rng=rng); k.smooth = True; k.R = p.R
        s = size
        if worlds_art.ready(p) and worlds_art.far_place(p, kind, d, world._facing_basis(p, d), k.M, s):
            dirs.append((kind, d, ang, pick_br)); continue
        if kind == 'giant_tree':
            if hearth_art.ready(p):
                hearth_art.great_tree(p, d, world._facing_basis(p, d))
            else:
                homestead.old_tree(k, s)
        elif kind == 'blossom_tree':
            giant_tree(k, s, s * 0.08, (0.45, 0.3, 0.24), mixc(high, low, 0.5), seed=n_i, blossoms=acc)
        elif kind == 'stones' and p.id == 'hearth':
            if hearth_art.ready(p):
                hearth_art.stones(p, d, s * 0.55)
            else:
                homestead.old_stones(k, mixc(rock, (0.6, 0.58, 0.55), 0.5), 4.0, s * 0.55)
        elif kind == 'stones':
            stone_circle(k, s * 0.55, 9, s * 0.45, mixc(rock, (0.6, 0.58, 0.55), 0.4), seed=n_i, lean=0.15 if p.id == 'hollowmoon' else 0.05)
        elif kind == 'crown' and worlds_art.ready(p):
            lumen_art.crown(p, d, world._facing_basis(p, d))
        elif kind == 'crown':
            k = Kit(b, gl, M=world._facing_basis(p, d), o=d * (h - 0.2), rng=rng); k.smooth = True; k.R = p.R
            lumen.crown(k)
        elif kind == 'crystal':
            crystal_cluster(k, s, mixc(acc, high, 0.35), acc, seed=n_i)
        elif kind == 'tower':
            ruined_tower(k, s, s * 0.16, mixc(rock, (0.55, 0.52, 0.5), 0.5), lamp_col=(0.75, 1.0, 0.5) if p.id == 'hollowmoon' else warm, seed=n_i)
        elif kind == 'mesa':
            mesa(k, s * 0.55, s, [mixc(rock, high, 0.3), mixc(rock, acc, 0.25), shade(rock, 1.1), mixc(high, (1, 1, 1), 0.15)], seed=n_i)
        elif kind == 'windmill':
            k = Kit(b, gl, M=world._facing_basis(p, d), o=d * (h - 0.2), rng=rng); k.smooth = True; k.R = p.R
            hub, sails = bazaar.windmill(k, s)
            root = p.node.attachNewNode('windmill'); root.setMat(geo.to_mat4(k.M, k.o))
            sb = Builder(); sails(Kit(sb)); n = root.attachNewNode(sb.node('sails')); n.setPos(*hub)
            LerpHprInterval(n, 26.0, (0, 0, 360), startHpr=(0, 0, 0)).loop()
        elif kind == 'spires':
            for j in range(5):
                a = j / 5 * math.tau + rng.uniform(-0.3, 0.3); r = s * rng.uniform(0.15, 0.45) if j else 0
                sub = k.sub(math.cos(a) * r, math.sin(a) * r, 0)
                spire(sub, s * (1.0 if j == 0 else rng.uniform(0.45, 0.8)), s * 0.09, mixc(rock, high, 0.35), seed=n_i * 10 + j)
        elif kind == 'arch':
            arch(k, s * 1.1, s * 0.75, s * 0.13, mixc(rock, high, 0.3), seed=n_i)
            if p.id == 'skyhop':
                homestead.grass_back(k, s * 1.1, s * 0.75, s * 0.13, high)
            if p.id == 'bloomfall':
                q = []
                for j in range(12):                       # a garland of blossom over the back of the arch
                    a = math.pi * (0.16 + 0.68 * (j + 0.5) / 12)
                    q.append((-math.cos(a) * s * 0.55, 0.3 * math.sin(j * 2.1), math.sin(a) * s * 0.75 + s * 0.09, s * rng.uniform(0.045, 0.07), 0.8))
                k.shape(organic.crown(q, acc, 5, f=3, top=mixc(acc, (1, 1, 1), 0.35)))
        elif kind == 'dead_tree':
            dead_tree(k, s, s * 0.07, (0.2, 0.18, 0.2), seed=n_i)
        elif kind == 'mushrooms':
            for j, (dx, dy, hs) in enumerate(((0, 0, 1.0), (s * 0.72, s * 0.2, 0.6), (-s * 0.5, s * 0.5, 0.42))):
                homestead.toadstool(k.sub(dx, dy, k.dip(dx, dy)), s * hs, (0.8, 0.28, 0.2), (0.94, 0.86, 0.72), seed=n_i * 5 + j)
        elif kind == 'stacked':
            for j, (x, y, q) in enumerate(((0, 0, 1.0), (2.9, 0.8, 0.55), (-2.4, 1.5, 0.36))):
                homestead.balanced(k.sub(x, y, k.dip(x, y)), s * q, mixc(rock, high, 0.3) if p.id == 'kettle' else mixc(rock, (0.72, 0.8, 0.76), 0.45), seed=n_i * 9 + j)
        elif kind == 'monoliths':
            homestead.slab_ring(k, mixc(rock, (0.36, 0.6, 0.62), 0.55), (0.92, 0.76, 0.42), s, s * 0.56)
        elif kind == 'hoodoos':
            for j in range(3):
                a = j / 3 * math.tau + 0.5; r = 0 if j == 0 else s * 0.55
                x, y = math.cos(a) * r, math.sin(a) * r
                homestead.sky_pillar(k.sub(x, y, k.dip(x, y)), s * (1.0, 0.74, 0.56)[j], fourworlds.ROCK, high, seed=n_i * 7 + j)
        elif kind == 'cave' and _new(p) and hearth_art.shelter(p, d, world._facing_basis(p, d)):
            pass
        elif kind == 'cave':
            k = Kit(b, gl, M=world._facing_basis(p, d), o=d * (h - 0.2), rng=rng); k.smooth = True; k.R = p.R     # its mouth looks toward the village
            homestead.cave(k, s, mixc(rock, high, 0.25), (0.8, 0.85, 1.0) if p.id == 'lumen' else warm,
                 inner='crystals' if p.id == 'lumen' else None, seed=n_i * 13)
        elif kind == 'camp' and _new(p) and hearth_art.camp(p, d, world._facing_basis(p, d)):
            pass
        elif kind == 'camp':
            homestead.camp(k, rng, mixc(acc, (0.8, 0.7, 0.55), 0.5))
        elif kind == 'probe' and _new(p) and hearth_art.probe(p, d, world._facing_basis(p, d)):
            pass
        elif kind == 'probe':
            homestead.probe(k, rng, (0.62, 0.6, 0.58))
        elif kind == 'sign':
            if not hearth_art.ready(p):                      # in the new look the finger post stands by the pad (hearth_art.dress)
                homestead.signpost(k, (0.42, 0.3, 0.2), (0.78, 0.62, 0.42))
        dirs.append((kind, d, ang, pick_br))
    return b, gl, dirs
