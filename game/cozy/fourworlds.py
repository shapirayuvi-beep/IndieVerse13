"""The signature landmarks of Kettle, Tessera and Skyhop, which are also the doors of their halls: the teapot tea house,
the clockwork observatory with the puzzle cube above it, and the tower of grass-topped steps. Also the smaller shapes that
belong to these worlds and to Hearth: the cabin, the kiosks, the small clay houses, the camp and the windmill of Kettle.
Sizes and rules are in design/assets/specs/signature-landmarks-assets.md (ASSET-009 to 012) and secondary-landmarks-assets.md.

Local frame as in signature.py: x right, y away from the visitor, z up, the front faces -y. Glazed clay goes to the extra
Builder k.glaze (shiny, not metal), brass to k.metal, see-through light to k.glass. Parts that move are returned by the
function in MOVING and turned by world.py."""
import math
import numpy as np
from . import organic, signature
from .bazaar import arch_wall, awning, lit_arch, loft, pool, rounded, window
from .data import c as hexc
from .geo import rot_x, rot_y, rot_z, torus
from .organic import LEAF, PLAIN, STONE, WOOD, Shape, made_of, mix
from .signature import board, ground, words

CREAM, CLAY = np.array(hexc('#efe0c2')), np.array(hexc('#d0743a'))
BRASS, WOODC = np.array(hexc('#c8a04a')), np.array([0.45, 0.29, 0.17])
WARM, DEEP = np.array([1.0, 0.84, 0.52]), np.array([0.82, 0.44, 0.17])
TEAL, DARK, SEAM = np.array(hexc('#3f8f92')), np.array(hexc('#1f4a54')), np.array([0.86, 0.68, 0.34])
ROCK, GRASS = np.array(mix(hexc('#706e7a'), (0.8, 0.7, 0.52), 0.5)), np.array(hexc('#8cba6c')) * (0.86, 0.95, 0.8)
CORAL, PAPER = np.array([0.9, 0.42, 0.34]), np.array([0.96, 0.9, 0.76])

TEAPOT_DOOR, DOME_DOOR, TOWER_DOOR = 5.9, 5.6, 6.1


# ---------------------------------------------------------------- helpers
def _to(k, name):
    """the same place, but its shapes go to the extra Builder of that name (metal, glaze), if the kit has one"""
    b = getattr(k, name, None)
    if b is None:
        return k
    q = k.sub(); q.b = b
    return q


def smooth_line(P, n):
    """n points on a soft curve through the points P (any number of columns)"""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for u in np.linspace(0, len(P) - 1 - 1e-9, n):
        i = int(u); t = u - i; a, b, c, d = Q[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def stone_path(k, y0, y1, col, seed=4, w=1.25):
    """flat stones from the pad to a door, flush with the ground"""
    rng = np.random.default_rng(seed)
    for y in np.arange(y0, y1, -0.92):
        for x in (-w, 0.0, w):
            px, py = x + rng.uniform(-0.12, 0.12), y + rng.uniform(-0.1, 0.1) + (0.3 if x == 0 else 0)
            k.shape(organic.boulder(col * rng.uniform(0.86, 1.06), seed=int(rng.integers(6)), f=2, cuts=2, lump=0.1, size=(rng.uniform(0.5, 0.62), rng.uniform(0.36, 0.44), 0.13)),
                    px, py, ground(k, px, py) - 0.02, rot_z(rng.uniform(-0.3, 0.3)))


def round_words(k, text, r, z, h, col, y=0.0, gap=0.2, depth=0.14, lean=0.0):
    """raised letters that follow a round wall of radius r, centred over the door"""
    ws = [0.5 if ch == ' ' else signature.glyph(k.font_path, ch)[2] for ch in text]
    total = sum(ws) + gap * (len(ws) - 1); at = -total / 2
    for ch, w in zip(text, ws):
        a = (at + w / 2) * h / r; at += w + gap
        if ch != ' ':
            words(k.sub(math.sin(a) * r, y - math.cos(a) * r, z, rot_z(a) @ rot_x(lean)), ch, 0, 0, 0, h, col, depth=depth)


def round_window(k, r, col, inner=WARM, outer=DEEP):
    """a round window with a raised frame and a cross bar, facing -y"""
    n = 22; a = np.arange(n) / n * math.tau
    V, C = [(0, -0.05, 0)], [inner]
    for t in (0.5, 1.0):
        V += [(math.cos(q) * r * t, -0.05, math.sin(q) * r * t) for q in a]; C += [mix(inner, outer, t ** 1.6)] * n
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [f for i in range(n) for f in ((1 + i, 1 + n + i, 1 + n + (i + 1) % n), (1 + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n))]
    k.shape(Shape(np.array(V, float), np.array(F), np.tile([0, -1.0, 0], (len(V), 1)), np.array(C)), glow=True)
    k.shape(organic.turned([(r * 0.96, 0.35), (r * 0.96, -0.12), (r * 1.08, -0.2), (r * 1.26, -0.12), (r * 1.3, 0.35)], [col * 0.7, col * 0.95, col * 1.15, col, col * 0.8], n=26), R=rot_x(-math.pi / 2) @ rot_x(math.pi))
    for R in (rot_y(0), rot_y(math.pi / 2)):
        k.shape(organic.tube([R @ np.array([0, -0.1, -r]), R @ np.array([0, -0.1, r])], [0.05, 0.05], col * 0.8, n=6, tip=False))


def pumpkin(k, x, y, r, col=(0.86, 0.46, 0.16), z=None):
    a = np.linspace(-1.25, 1.35, 7)
    s = organic.turned([(r * math.cos(t), r * 0.78 * math.sin(t)) for t in a], [np.multiply(col, 0.55 + 0.09 * i) for i in range(7)], n=24, crisp=9, wave=(8, 0.07))
    z = (ground(k, x, y) if z is None else z) + r * 0.62
    k.shape(made_of(s, PLAIN), x, y, z); k.shape(organic.tube([(0, 0, r * 0.6), (0.05 * r, 0, r * 0.95), (0.25 * r, 0, r * 1.15)], [0.13 * r, 0.1 * r, 0.08 * r], (0.4, 0.42, 0.2), n=6), x, y, z)


# ================================================================ Kettle: the teapot tea house
def teapot(k):
    """a giant teapot, 13 m high and 20 m from spout to handle, with a round-topped door in its belly"""
    k.smooth = True
    fz = ground(k, 0, -TEAPOT_DOOR) + 0.05; Y = 1.15      # the pot stands a step behind its porch
    g = _to(k, 'glaze'); m = _to(k, 'metal'); s = k.sub(0, Y, fz); gs = g.sub(0, Y, fz); ms = m.sub(0, Y, fz)
    # the belly: one smooth curve, cream glaze with a clay band between two brass lines, darker and mossy at the foot
    prof = smooth_line([(4.55, -1.6), (4.75, 0.2), (5.6, 1.6), (6.1, 3.4), (5.95, 5.2), (5.1, 6.9), (3.9, 8.0), (3.55, 8.35)], 40)
    rows, cols = [], []
    band = (4.55, 5.85); marks = sorted(list(band))
    for r, z in prof:
        while marks and z >= marks[0]:                              # a clean colour edge at each side of the band
            q = marks.pop(0); i = np.interp(q, prof[:, 1], prof[:, 0]); inside = q == band[0]
            for dz, c in ((-0.004, CREAM * 1.03 if inside else CLAY * 1.02), (0.004, CLAY if inside else CREAM * 1.05)):
                rows.append((i, q + dz)); cols.append(c)
        c = CLAY if band[0] < z < band[1] else CREAM * np.interp(z, [-1, 1.2, 4, 8.4], [0.62, 0.86, 1.0, 1.06])
        rows.append((r, z)); cols.append(mix(c, (0.42, 0.43, 0.26), float(np.clip((0.9 - z) / 1.6, 0, 0.75))))
    gs.shape(organic.turned(rows, cols, n=72, crisp=9))
    for z in band:
        r = np.interp(z, prof[:, 1], prof[:, 0]); v, f = torus(r + 0.02, 0.07, 72, 6); ms.mesh(v, f, tuple(BRASS), 0, 0, z, fix=False, smooth=True)
    # painted leaves around the back and sides of the band
    for i in range(22):
        a = math.radians(38 + i * (284 / 21)); r = float(np.interp(5.2, prof[:, 1], prof[:, 0]))
        q = gs.sub(math.sin(a) * r, -math.cos(a) * r, 5.18, rot_z(a) @ rot_y(0.5 if i % 2 else -0.5))
        for d in (-0.75, 0.0, 0.75):
            q.shape(organic.boulder(CREAM * 1.02, seed=1, f=2, cuts=0, lump=0.0, size=(0.13, 0.05, 0.33), foot=0.95), math.sin(d) * 0.26, 0, math.cos(d) * 0.26 - 0.2, rot_y(d))
    # the lid, with a warm line of light under it, and its knob
    ls = organic.turned([(3.42, 8.34), (3.42, 8.62)], [WARM * 0.98, DEEP * 1.1], n=56); s.shape(ls, glow=True)
    lid = smooth_line([(3.95, 8.6), (4.12, 8.75), (3.98, 9.0), (3.2, 9.95), (2.0, 10.75), (0.9, 11.12)], 20)
    gs.shape(organic.turned(np.vstack([[(3.3, 8.62)], lid]), [CLAY * 0.45] + [CLAY * np.interp(z, [8.6, 11], [0.82, 1.12]) for z in lid[:, 1]], n=60, crisp=1.0))
    v, f = torus(3.72, 0.07, 60, 6); ms.mesh(v, f, tuple(BRASS), 0, 0, 9.35, fix=False, smooth=True)
    gs.shape(organic.turned(smooth_line([(0.95, 11.05), (0.55, 11.3), (0.62, 11.6), (1.05, 12.0), (1.1, 12.45), (0.7, 12.85), (0.0, 12.98)], 18), [CREAM * (0.82 + 0.012 * i) for i in range(18)], n=28, crisp=9))
    # spout on the right, handle on the left, both clear of the hills
    p = smooth_line([(4.7, 0, 2.5, 1.9), (6.6, 0, 3.0, 1.5), (7.9, 0, 4.6, 1.1), (8.6, 0, 6.6, 0.86), (9.6, 0, 8.3, 0.74), (10.0, 0, 8.75, 0.86)], 22)
    gs.shape(organic.tube(p[:, :3], p[:, 3], CREAM * 1.0, n=24, bands=0, foot=0.86, tip=False, mat=PLAIN))
    d = p[-1, :3] - p[-2, :3]; d /= np.linalg.norm(d); R = rot_y(math.atan2(d[0], d[2]))
    v, f = torus(0.84, 0.12, 30, 8); ms.mesh(v, f, tuple(BRASS), *p[-1, :3], R=R, fix=False, smooth=True)
    s.shape(organic.drum(0.78, 0.05, (0.2, 0.12, 0.08), 20), *(p[-1, :3] - d * 0.1), R)
    q = smooth_line([(-4.9, 0, 7.0), (-6.9, 0, 7.75), (-9.0, 0, 7.2), (-9.85, 0, 5.2), (-9.0, 0, 3.2), (-7.2, 0, 2.3), (-5.6, 0, 2.5)], 34)
    gs.shape(organic.tube(q, 0.56 + 0.16 * np.abs(np.linspace(-1, 1, 34)) ** 3, CLAY * 1.02, n=18, bands=0, foot=0.9, tip=False, mat=PLAIN))
    # two round windows, tilted with the belly, a small one high at the back
    for a in (-0.86, 0.86, 2.5, -2.5):
        z = 2.75; r = float(np.interp(z, prof[:, 1], prof[:, 0])) - 0.12
        round_window(s.sub(math.sin(a) * r, -math.cos(a) * r, z, rot_z(a) @ rot_x(0.2)), 0.82, CLAY * 0.9)
        b = k.sub(math.sin(a) * (r + 0.32), -math.cos(a) * (r + 0.32), fz + 1.22, rot_z(a)); b.o = b.o + k.p(0, Y, 0) - k.p(0, 0, 0); b.shape(made_of(organic.slab(1.9, 0.5, 0.36, WOODC * 1.15, bevel=0.05), WOOD))
        b.shape(organic.crown([(x, -0.02, 0.42, 0.24, 0.8) for x in (-0.65, -0.3, 0.05, 0.4, 0.7)], (0.42, 0.5, 0.24), 3, f=2, top=(0.92, 0.6, 0.28), rough=0.12))
    # the porch in the belly: a clay arch, the lit door, an awning and the name on a board
    o = k.sub(0, -TEAPOT_DOOR, fz - 0.05)
    arch_wall(o, 4.5, 4.75, 2.6, 3.4, 2.6, CREAM * 0.92, p=2.7, bevel=0.2, n=17, inner=CREAM * 0.45, mat=PLAIN)
    arch_wall(o, 3.4, 3.85, 2.6, 3.4, 0.35, CLAY * 0.95, y=-0.12, p=2.2, bevel=0.09, n=17, mat=PLAIN)
    lit_arch(o, 1.0, 2.6, 3.4, (1.0, 0.88, 0.58), (0.84, 0.44, 0.18))
    signature.leaves_of_door(o.sub(0, 0.1, 0), 0, 2.6, 3.4, [WOODC * 1.2, WOODC * 1.05], (0.2, 0.15, 0.12))
    awning(o.sub(0, 0.1, 0), 4.4, 4.95, 4.1, 1.05, 9, a=CLAY, b=CREAM)
    f = o.sub(0, 0.02, 5.08); f.shape(made_of(organic.slab(5.2, 0.24, 1.0, WOODC * 0.82, bevel=0.07), WOOD))
    words(f, 'TEA HOUSE', 0, -0.17, 0.2, 0.6, CREAM, depth=0.12)
    for x in (-1, 1):
        k.lantern(x * 2.05, -TEAPOT_DOOR - 0.32, fz + 2.35, col=tuple(WARM), metal=(0.2, 0.13, 0.1), s=1.1)
        o.shape(organic.slab(0.2, 0.55, 0.1, WOODC, bevel=0.03), x * 2.05, -0.15, 2.3)
    pool(k, 0, -TEAPOT_DOOR - 1.5, 3.2, (1.0, 0.7, 0.34), 0.3)
    # a stone foot with moss, open at the door
    rng = np.random.default_rng(8); stone = np.array([0.56, 0.47, 0.4])
    for i in range(34):
        a = (i + 0.5) / 34 * math.tau
        if abs(math.atan2(math.sin(a), math.cos(a))) < 0.5:
            continue
        r = 5.0 + rng.uniform(-0.1, 0.25); x, y = math.sin(a) * r, -math.cos(a) * r
        k.shape(organic.boulder(stone * rng.uniform(0.86, 1.1), seed=i % 9, f=3, cuts=3, moss=(0.44, 0.46, 0.22) if i % 3 else None, boxy=0.3), x, y, ground(k, x, y) + 0.18, rot_z(i), k=rng.uniform(0.62, 0.9))
    # a teacup with flowers, pumpkins, a bench and a string of lamps from the porch to two poles
    c = _to(k.sub(-4.7, -5.3, ground(k, -4.7, -5.3)), 'glaze')
    c.shape(organic.turned([(1.15, 0), (1.3, 0.1), (0.55, 0.16), (0.6, 0.3), (1.0, 0.75), (1.12, 1.35), (1.18, 1.38), (1.05, 1.3)], [CREAM * 0.8, CREAM, CREAM * 0.7, CREAM * 0.85, CLAY, CREAM, CREAM * 1.05, CREAM * 0.6], n=30))
    v, fa = torus(0.36, 0.085, 20, 8); c.mesh(v, fa, tuple(CREAM), -1.3, 0, 0.85, R=rot_x(math.pi / 2), fix=False, smooth=True)
    k.shape(organic.crown([(0, 0, 0.25, 0.75, 0.6), (0.5, 0.2, 0.2, 0.5, 0.7), (-0.45, -0.25, 0.22, 0.52, 0.7)], (0.45, 0.5, 0.24), 7, f=3, top=(0.95, 0.66, 0.3)), -4.7, -5.3, ground(k, -4.7, -5.3) + 1.3)
    for x, y, r in ((4.2, -5.6, 0.55), (5.0, -5.1, 0.72), (4.75, -6.2, 0.38), (-6.3, -4.2, 0.6), (6.6, 2.6, 0.7)):
        pumpkin(k, x, y, r)
    for x in (-1, 1):
        px, py = x * 6.4, -5.4 - 0.2 * x; z = ground(k, px, py)
        k.shape(organic.tube([(px, py, z - 0.6), (px + 0.04, py, z + 2.0), (px, py, z + 4.1)], [0.13, 0.1, 0.08], WOODC, n=8))
        k.string_lights((x * 2.6, -TEAPOT_DOOR + 0.2, fz + 5.4), (px, py, z + 4.0), 7, 0.5, [tuple(WARM), (1.0, 0.7, 0.4)], r=0.09)
    stone_path(k, -TEAPOT_DOOR - 0.6, -10.6, stone * 1.18)
    k.spout = (float(p[-1, 0]), Y, fz + float(p[-1, 2]) + 0.2)
    return TEAPOT_DOOR


# ================================================================ Tessera: the clockwork observatory and its cube
CUBE_AT, CUBE_EDGE = 20.1, 4.5


def gear(k, r, th, col, teeth=14, hole=0.35, spokes=5):
    """a flat gear facing -y with softened teeth, spokes and a hub"""
    n = teeth * 8; a = np.arange(n) / n * math.tau; w = np.clip(np.cos(a * teeth) * 2.4, -1, 1) * 0.5 + 0.5
    R = r * (0.86 + 0.14 * w); inner = np.full(n, r * (hole if not spokes else 0.66))
    rings = [np.column_stack([np.cos(a) * q, np.full(n, y), np.sin(a) * q]) for q, y in ((inner, th / 2), (inner, -th / 2), (R * 0.97, -th / 2), (R, -th / 2 + 0.05), (R, th / 2))]
    k.shape(_flip(loft(rings, [col * 0.6, col * 1.1, col, col * 1.2, col * 0.7], mat=PLAIN)))
    if spokes:
        k.shape(organic.turned([(r * 0.24, -th * 0.6), (r * 0.24, th * 0.6), (r * 0.1, th * 0.75), (0, th * 0.75)], [col * 0.8, col * 1.1, col * 1.15, col], n=18), R=rot_x(math.pi / 2))
        for i in range(spokes):
            k.sub(0, 0, 0, rot_y(i / spokes * math.tau)).shape(organic.slab(r * 0.13, th * 0.7, r * 0.52, col * 0.95, bevel=0.03, z0=r * 0.18))


def _flip(s):
    """turn a skin right side out if its normals look inward (checked on the outermost point)"""
    i = int(np.argmax(np.abs(s.V[:, 0])))
    return Shape(s.V, s.F[:, ::-1], -s.N, s.C) if s.N[i, 0] * s.V[i, 0] < 0 else s


def observatory(k):
    """a drum of cut slabs with light in its seams, a cream dome with an open slit, and a great tilted brass ring"""
    k.smooth = True
    fz = ground(k, 0, -DOME_DOOR) + 0.05; s = k.sub(0, 0, fz); m = _to(k, 'metal').sub(0, 0, fz)
    s.shape(organic.turned([(7.5, -3.0), (7.5, -0.16), (7.4, -0.1), (6.75, -0.1), (6.75, 0.02), (6.65, 0.08), (0, 0.08)], [DARK * 0.8, DARK * 1.5, TEAL * 1.3, TEAL * 0.8, TEAL * 0.95, TEAL * 1.35, TEAL * 0.85], n=64, crisp=0.5))
    # the drum: five courses of slabs with a dim gold core that shows through the joints
    s.shape(organic.turned([(4.72, 0.0), (4.72, 8.0)], [SEAM * 0.9, SEAM * 0.7], n=48), glow=True)
    rng = np.random.default_rng(3); z = 0.1; tones = [TEAL * 0.86, TEAL * 1.02, mix(TEAL, DARK, 0.55), TEAL * 0.95, mix(TEAL, CREAM, 0.35)]
    for row, h in enumerate((1.9, 1.35, 1.75, 1.2, 1.55)):
        n = 15; off = 0.5 * (row % 2) + 0.15 * row
        for i in range(n):
            a = (i + off) / n * math.tau; w = 2 * 4.9 * math.sin(math.pi / n)
            if row < 2 and abs(math.atan2(math.sin(a), math.cos(a))) < 0.3:
                continue
            out = 4.82 + rng.uniform(-0.05, 0.09)
            s.shape(organic.slab(w - 0.07, 0.5, h - 0.07, tones[int(rng.integers(5)) if (i + row) % 3 else 1], bevel=0.05, edge=1.5), math.sin(a) * out, -math.cos(a) * out, z, rot_z(a))
        z += h
    m.shape(organic.turned([(5.0, 7.75), (5.32, 7.85), (5.4, 8.1), (5.3, 8.35), (4.95, 8.42)], [BRASS * 0.7, BRASS, BRASS * 1.2, BRASS * 1.1, BRASS * 0.8], n=64))
    # the dome: tall, cream, with brass ribs; the slit runs from over the door to just past the top
    Rd, Hd, z0 = 4.92, 5.6, 8.3
    prof = [(Rd * math.cos(t) ** 0.9, z0 + Hd * math.sin(t)) for t in np.linspace(0, math.pi / 2 * 0.995, 18)]
    s.shape(organic.turned(prof, [CREAM * np.interp(z_, [z0, z0 + Hd], [0.76, 1.0]) * (0.95, 1.0, 0.98) for _, z_ in prof], n=64, crisp=9))
    at = lambda t, lift=0.0: ((Rd + lift) * max(0.0, math.cos(t)) ** 0.9 * (1 if t <= math.pi / 2 else -1), z0 + (Hd + lift) * math.sin(t))
    for i in range(10):
        b = (i + 0.5) / 10 * math.tau
        P = [(math.sin(b) * at(t, 0.02)[0], -math.cos(b) * at(t, 0.02)[0], at(t, 0.02)[1]) for t in np.linspace(0.02, 1.45, 11)]
        m.shape(organic.tube(P, np.linspace(0.11, 0.05, 11), BRASS, n=6, tip=False, bands=0, mat=PLAIN))
    T = np.linspace(0.34, math.pi / 2 - 0.02, 12); half = 0.62; V, C = [], []
    for t in T:
        r, zz = at(t, 0.07); e = float(np.clip((t - 0.34) / 1.2, 0, 1))
        for x, c in ((-half, DARK * 0.35), (-0.3, SEAM * 0.55), (0, mix(SEAM, WARM, 0.6) * (0.75 + 0.25 * e)), (0.3, SEAM * 0.55), (half, DARK * 0.35)):
            V.append((x, -math.sqrt(max(0.0, r * r - x * x)) if r > abs(x) else 0.0, zz)); C.append(c)
    F = [f for i in range(len(T) - 1) for j in range(4) for f in ((i * 5 + j, i * 5 + j + 1, i * 5 + j + 6), (i * 5 + j, i * 5 + j + 6, i * 5 + j + 5))]
    s.shape(Shape(np.array(V), np.array(F), np.tile([0, -0.7, 0.7], (len(V), 1)), np.clip(np.array(C), 0, 1)), glow=True)
    for x in (-half, half):
        m.shape(organic.tube([(x, -math.sqrt(max(0.0, at(t, 0.1)[0] ** 2 - x * x)), at(t, 0.1)[1]) for t in np.linspace(0.32, 1.42, 11)], np.full(11, 0.13), BRASS * 1.05, n=7, tip=False, bands=0, mat=PLAIN))
    # a thin beam of light from the slit to the cube
    n = 14; a = np.arange(n) / n * math.tau
    V = np.concatenate([np.column_stack([np.cos(a) * r, np.sin(a) * r, np.full(n, zz)]) for r, zz in ((0.5, z0 + Hd - 0.1), (0.75, 16.5 - fz))])
    i = np.arange(n); j = (i + 1) % n; F = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)])
    if k.glass is not None:
        k.glass.soft(V + (0, 0, fz), F, np.concatenate([np.tile(SEAM * 0.34, (n, 1)), np.tile(SEAM * 0.12, (n, 1))]), N=np.concatenate([np.column_stack([np.cos(a), np.sin(a), a * 0])] * 2), M=k.M, o=k.o)
    # the great ring, 16 m across, tilted sideways, on two arms, with three beads riding on it
    q = m.sub(0, 0, 8.9, rot_y(math.radians(24)) @ rot_x(math.radians(-7)))
    n = 96; a = np.arange(n) / n * math.tau
    rings = [np.column_stack([np.cos(a) * r, np.sin(a) * r, np.full(n, zz)]) for r, zz in ((7.45, -0.3), (7.85, -0.4), (8.0, -0.3), (8.0, 0.3), (7.85, 0.4), (7.45, 0.3), (7.45, -0.3))]
    q.shape(loft(rings, [BRASS * 0.8, BRASS * 0.85, BRASS * 1.15, BRASS * 1.15, BRASS * 1.2, BRASS, BRASS * 0.75], mat=PLAIN))
    for x in (-1, 1):
        q.shape(organic.tube([(x * 4.7, 0, 0), (x * 7.5, 0, 0)], [0.3, 0.2], BRASS * 0.9, n=10, tip=False, bands=0, mat=PLAIN))
    for i in range(24):
        if i % 2:
            q.shape(organic.slab(0.09, 0.05, 0.42, DARK, bevel=0.01), math.cos(i / 24 * math.tau) * 8.0, math.sin(i / 24 * math.tau) * 8.0, -0.21, rot_z(i / 24 * math.tau + math.pi / 2))
    for b, r, c in ((0.5, 0.75, TEAL * 1.15), (2.6, 0.55, CREAM), (4.4, 0.9, BRASS * 1.1)):
        q.ball(math.cos(b) * 7.75, math.sin(b) * 7.75, 0, r, tuple(np.clip(c, 0, 1)), level=3)
    # the round door in a gear, the name above it
    o = s.sub(0, -DOME_DOOR, -0.05)
    arch_wall(o, 4.7, 4.6, 2.8, 3.2, 1.6, TEAL * 0.9, p=3.0, bevel=0.16, n=19, inner=DARK * 0.8)
    lit_arch(o, 0.9, 2.8, 3.2, (1.0, 0.93, 0.66), (0.62, 0.62, 0.4))
    gk = m.sub(0, -DOME_DOOR - 0.12, 1.72); gear(gk, 2.3, 0.34, BRASS, teeth=18, hole=0.66, spokes=0)
    round_words(s, 'OBSERVATORY', 5.12, 5.15, 0.66, CREAM * 1.0, depth=0.18)
    for (a, zz, r, t) in ((1.25, 2.6, 1.5, 14), (1.68, 4.35, 0.95, 9), (-1.25, 3.0, 1.3, 12), (-1.7, 1.5, 1.05, 10)):
        gear(m.sub(math.sin(a) * 5.35, -math.cos(a) * 5.35, zz, rot_z(a)), r, 0.28, BRASS * (0.9 if t % 4 else 1.05), teeth=t)
    for x in (-1, 1):
        k.lantern(x * 2.75, -DOME_DOOR - 0.1, fz + 2.6, col=(1.0, 0.9, 0.62), metal=(0.14, 0.2, 0.22), s=1.1)
        s.shape(organic.slab(0.26, 0.7, 0.12, BRASS * 0.8, bevel=0.03), x * 2.75, -DOME_DOOR + 0.05, 2.5)
        for y, h in ((-6.2, 1.5), (-5.0, 2.3)):                    # a pair of low cut stones on each side of the way in
            px = x * (4.6 + (y + 6.2) * 0.9); s.shape(organic.slab(0.8, 0.8, h, TEAL * 0.95, bevel=0.07, edge=1.5), px, y, ground(k, px, y) - fz - 0.3, rot_z(x * 0.5))
    pool(k, 0, -DOME_DOOR - 1.4, 3.0, (0.95, 0.85, 0.5), 0.24)
    return DOME_DOOR


def cube_parts():
    """the seven unequal slabs of the puzzle cube: (low corner, high corner, colour, how far it is pushed out)"""
    e = CUBE_EDGE / 2; a, b, c, d = -0.4, 0.3, 0.9, -0.7
    return [((-e, -e, -e), (a, e, d), TEAL * 0.9, (0, 0, -1)), ((a, -e, -e), (e, b, 1.0), CREAM * 0.9, (0, -1, 0)), ((a, b, -e), (e, e, d), mix(TEAL, DARK, 0.6), (0, 0, 0)),
            ((-e, -e, d), (a, c, e), mix(TEAL, DARK, 0.45), (0, 0, 0)), ((-e, c, d), (a, e, e), CREAM * 0.94, (0, 1, 0)), ((a, b, d), (e, e, 1.0), TEAL * 1.02, (1, 0, 0)),
            ((a, -e, 1.0), (e, e, e), TEAL * 0.82, (0, 0, 1))]


def cube(k):
    """the puzzle cube around the origin, standing on its corner: interlocking slabs over a pale gold heart"""
    c = 1 / math.sqrt(3); q = k.sub(0, 0, 0, rot_x(-math.acos(c)) @ rot_z(math.pi / 4))
    for lo, hi, col, push in cube_parts():
        lo, hi = np.array(lo) + 0.045, np.array(hi) - 0.045; mid = (lo + hi) / 2 + np.array(push) * 0.16; sz = hi - lo
        q.shape(organic.slab(*sz, np.clip(col, 0, 1), bevel=0.09, edge=1.45), mid[0], mid[1], mid[2] - sz[2] / 2)
    e = CUBE_EDGE - 0.5; q.shape(organic.slab(e, e, e, SEAM, bevel=0.02, edge=1.0), 0, 0, -e / 2, glow=True)


# ================================================================ Skyhop: the stepped tower
# (x, y, foot, top, width, depth, turn)
STEPS = [(0.0, 1.75, -2.6, 4.7, 12.4, 12.6, 0.0), (1.7, 1.6, 4.4, 8.4, 9.6, 9.0, 0.16), (-1.7, 1.2, 8.1, 11.6, 7.8, 7.4, -0.2), (1.3, 0.9, 11.3, 14.2, 6.2, 5.8, 0.24),
         (-1.9, 0.6, 14.9, 16.6, 5.2, 4.9, -0.12), (1.5, 0.5, 17.4, 18.8, 4.3, 4.1, 0.3), (-0.5, 0.3, 19.5, 20.7, 3.4, 3.3, -0.1)]


def block(k, x, y, z0, z1, w, d, turn, seed=0, float_=False, col=ROCK):
    """a rounded block of layered pale stone with a thick lip of grass that hangs over its edge"""
    q = k.sub(x, y, 0, rot_z(turn)); h = z1 - z0; rng = np.random.default_rng(seed); n = 9
    r = min(w, d) * 0.24; rows, cols = [], []
    ph = rng.uniform(0, 6, 4)

    def loop(sx, sy, z, lump, hang=0.0):
        P = rounded(sx, sy, min(r, min(sx, sy) * 0.42), z, n); m = len(P); a = np.arctan2(P[:, 1], P[:, 0])
        e = 1 + lump * (np.sin(a * 5 + ph[0] + z * 0.4) + 0.7 * np.sin(a * 9 + ph[1] - z * 0.3)); P[:, :2] *= e[:, None]
        P[:, 2] -= hang * (0.5 + 0.5 * np.sin(a * 11 + ph[2]) * np.cos(a * 4 + ph[3]))
        return P
    layers = max(2, int(round(h / 0.95)))
    if float_:
        for f_, zz in ((0.12, z0 - 1.5), (0.5, z0 - 1.05), (0.82, z0 - 0.35)):
            rows.append(loop(w * f_, d * f_, zz, 0.03)); cols.append(col * (0.62 + 0.1 * f_))
    for i in range(layers):
        a, b = z0 + h * i / layers, z0 + h * (i + 1) / layers; t = col * rng.uniform(0.9, 1.06) * (0.82 + 0.18 * (i + 1) / layers if not float_ else 1.0)
        g = 1.0 + 0.018 * (-1) ** i
        rows += [loop(w * g * 0.975, d * g * 0.975, a + 0.03, 0.012), loop(w * g, d * g, a + 0.16, 0.012), loop(w * g, d * g, b - 0.12, 0.012), loop(w * g * 0.975, d * g * 0.975, b - 0.02, 0.012)]
        cols += [t * 0.74, t * 1.04, t * 1.0, t * 0.8]
    q.shape(loft(rows, cols, crisp=False))
    g = GRASS * rng.uniform(0.95, 1.05)
    lip = [loop(w * 0.96, d * 0.96, z1 - 0.62, 0.012, 0.5), loop(w + 0.42, d + 0.42, z1 - 0.5, 0.014, 0.5), loop(w + 0.56, d + 0.56, z1 - 0.2, 0.014, 0.12), loop(w + 0.34, d + 0.34, z1 + 0.05, 0.012),
           loop(w * 0.8, d * 0.8, z1 + 0.14, 0.01), loop(w * 0.03, d * 0.03, z1 + 0.18, 0.0)]
    q.shape(loft(lip, [g * 0.5, g * 0.72, g * 0.95, g * 1.1, g * 1.12, g * 1.14], crisp=False, mat=LEAF))


def kite(k, a, b, col, s=0.8):
    """a paper kite at b on a string from a, with a tail of three bows"""
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, 7)[:, None]
    P = a + (b - a) * t - np.array([0, 0, 0.5]) * np.sin(t * math.pi); k.shape(organic.tube(P, np.full(7, 0.018), (0.3, 0.28, 0.26), n=4, tip=False, bands=0, mat=PLAIN))
    q = k.sub(*b, rot_z(math.atan2(b[0], -b[1]) * 0.6) @ rot_x(0.35) @ rot_y(0.25))
    V = np.array([(0, 0, s), (-0.62 * s, 0.06, 0.25 * s), (0, 0.14 * s, -0.75 * s), (0.62 * s, 0.06, 0.25 * s), (0, -0.1 * s, 0.25 * s)])
    F = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]); T = V[F].reshape(-1, 3); I = np.arange(12).reshape(-1, 3)
    n = np.repeat(np.cross(T[1::3] - T[::3], T[2::3] - T[::3]), 3, axis=0); n /= np.linalg.norm(n, axis=1)[:, None]
    if n[0, 1] > 0:
        I, n = I[:, ::-1], -n
    C = np.repeat([col, PAPER, col, PAPER], 3, axis=0)
    q.shape(Shape(T, I, n, C)); q.shape(Shape(T + (0, 0.02, 0), I[:, ::-1], -n, C * 0.85))
    for i in range(3):
        for x in (-1, 1):
            q.shape(organic.boulder(col if i % 2 else PAPER, seed=1, f=1, cuts=0, lump=0, size=(0.13 * s, 0.03, 0.07 * s), foot=0.9), x * 0.12 * s + 0.12 * math.sin(i * 2), 0.1, (-1.1 - 0.4 * i) * s, rot_y(x * 0.4))


def bell(k, x, y, z, s=0.3):
    k.shape(organic.turned([(s * 0.95, -s), (s, -s * 0.9), (s * 0.7, -s * 0.3), (s * 0.5, s * 0.25), (s * 0.2, s * 0.5), (0, s * 0.52)], [BRASS * 0.7, BRASS * 1.2, BRASS, BRASS * 1.1, BRASS * 1.2, BRASS], n=16), x, y, z)


def tower(k):
    """seven grass-topped blocks, the upper three floating, 24 m to the tip of the wind vane; returns the distance to its door"""
    k.smooth = True
    fz = ground(k, 0, -TOWER_DOOR) + 0.05; m = _to(k, 'metal')
    for i, (x, y, z0, z1, w, d, a) in enumerate(STEPS):
        block(k, x, y, z0 if i else fz - 2.4, z1, w, d, a, seed=i + 2, float_=i > 3)
    # small steps climb from the ground on both sides
    for i, (x, y, h, w) in enumerate(((-8.1, -1.4, 2.9, 3.2), (-8.0, -4.3, 1.4, 2.6), (8.2, 0.4, 2.6, 3.1), (8.1, -2.7, 1.2, 2.6), (-3.4, 8.2, 3.0, 3.4), (4.0, 8.4, 1.8, 3.0))):
        g = ground(k, x, y); block(k, x, y, g - 1.0, g + h, w, w * 0.95, 0.2 * (-1) ** i, seed=20 + i)
    # the door in the lowest block
    o = k.sub(0, -TOWER_DOOR, fz - 0.05); pale = mix(ROCK, (0.9, 0.8, 0.62), 0.5)
    arch_wall(o, 4.6, 4.35, 2.6, 3.4, 1.8, pale * 0.95, p=2.6, bevel=0.2, n=17, inner=ROCK * 0.5)
    lit_arch(o, 1.0, 2.6, 3.4, (1.0, 0.9, 0.6), (0.86, 0.5, 0.2))
    signature.frame_arch(o, -0.05, 2.6, 3.4, 0.42, 0.5, pale * 1.05, n=9, seed=5)
    f = k.sub(0, -TOWER_DOOR + 0.1, fz + 4.62); f.shape(made_of(organic.slab(5.0, 0.26, 1.1, WOODC * 0.95, bevel=0.08), WOOD))
    words(f, 'SKY GYM', 0, -0.18, 0.22, 0.68, PAPER, depth=0.13)
    k.lantern(2.15, -TOWER_DOOR - 0.35, fz + 2.5, col=tuple(WARM), metal=(0.2, 0.15, 0.12), s=1.35)
    o.shape(organic.slab(0.24, 0.6, 0.12, WOODC, bevel=0.03), 2.15, -0.15, 2.42); pool(k, 0, -TOWER_DOOR - 1.4, 3.0, (1.0, 0.76, 0.4), 0.24)
    # trees and flowers on the steps
    trees = [(5.6, 2.9, 4.8, 0.78, 1), (-3.9, 3.6, 8.5, 0.7, 2), (3.4, 3.2, 11.7, 0.6, 3), (-3.2, 1.6, 16.7, 0.5, 4), (-4.6, -3.2, 4.8, 0.62, 5)]
    for x, y, z, s, sd in trees:
        k.shape(organic.lollipop((0.36, 0.6, 0.3) if sd % 2 else (0.46, 0.66, 0.3), (0.46, 0.34, 0.24), sd), x, y, z, k=s)
    rng = np.random.default_rng(6)
    for x, y, z0, z1, w, d, a in STEPS:
        for _ in range(4):
            t = rng.uniform(0, math.tau); k.ball(x + math.cos(t) * w * 0.42, y + math.sin(t) * d * 0.42, z1 + 0.2, 0.15, (0.97, 0.82, 0.34) if rng.random() < 0.6 else (0.96, 0.95, 0.88), squash=0.7)
    # kites and wind bells mark the way up
    for a, b, c in (((-5.8, -3.6, 4.9), (-8.2, -5.0, 8.4), CORAL), ((5.6, -1.8, 8.6), (8.6, -2.6, 11.6), np.array([0.95, 0.76, 0.32])), ((-4.6, -1.0, 11.8), (-7.6, -1.4, 14.6), np.array([0.52, 0.66, 0.78])), ((3.0, -0.8, 19.0), (6.0, -1.0, 20.6), CORAL)):
        kite(k, a, b, c, 0.95)
    for i, (x, y, z) in enumerate(((-3.6, -5.0, 4.5), (4.9, -3.3, 8.2), (-4.4, -2.4, 11.4), (3.3, -2.0, 14.0))):
        k.shape(organic.tube([(x, y + 0.9, z), (x, y + 0.1, z + 0.75), (x, y - 0.65, z + 0.6)], [0.09, 0.07, 0.05], WOODC, n=6, tip=False)); bell(m, x, y - 0.65, z + 0.2, 0.3)
    stone_path(k, -TOWER_DOOR - 0.6, -10.4, pale * 0.95)
    k.vane = (STEPS[-1][0], STEPS[-1][1], STEPS[-1][3])
    return TOWER_DOOR


def vane(k):
    """the brass wind vane with three cloth streamers, standing at the origin; world.py lets it swing a little"""
    m = _to(k, 'metal')
    m.shape(organic.turned([(0.34, 0), (0.38, 0.12), (0.12, 0.25), (0.08, 1.4), (0.2, 1.55), (0.08, 1.7), (0.06, 2.9), (0.17, 3.0), (0.17, 3.16), (0, 3.28)], [BRASS, BRASS * 1.2, BRASS, BRASS, BRASS * 1.2, BRASS, BRASS, BRASS * 1.2, BRASS * 1.2, BRASS], n=14))
    m.shape(organic.tube([(-1.35, 0, 2.3), (1.3, 0, 2.3)], [0.07, 0.07], BRASS, n=8, tip=False, bands=0, mat=PLAIN))
    m.shape(organic.drum(0.3, 0.62, BRASS * 1.1, 14, r2=0.0), 1.25, 0, 2.3, rot_y(math.pi / 2))
    m.slab(-1.45, 0, 1.98, 0.6, 0.06, 0.64, BRASS, bevel=0.02)
    for i, (c, L) in enumerate(((CORAL, 3.4), (PAPER, 2.8), (np.array([0.95, 0.76, 0.32]), 2.3))):
        t = np.linspace(0, 1, 9); z = 1.6 + 0.0 * t - 0.35 * i - 0.5 * t ** 2 + 0.2 * np.sin(t * 7 + i); x = -0.05 - t * L; y = 0.24 * np.sin(t * 6 + i * 2) * t; w = 0.17 * (1 - 0.55 * t)
        V = np.concatenate([np.column_stack([x, y, z + w]), np.column_stack([x, y, z - w])]); j = np.arange(8)
        F = np.concatenate([np.stack([j, j + 9, j + 10], 1), np.stack([j, j + 10, j + 1], 1)]); N = organic.vertex_normals(V, F); C = np.tile(c, (18, 1))
        k.shape(Shape(V, F, N, C)); k.shape(Shape(V - N * 0.012, F[:, ::-1], -N, C * 0.88))


signature.SIGNATURE.update(cozy=teapot, puzzle=observatory, platformer=tower)
signature.TOP.update(cozy=13.5, puzzle=24.5, platformer=24.5)
