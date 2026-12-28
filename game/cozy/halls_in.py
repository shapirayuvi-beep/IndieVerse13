"""The halls under a roof in the new look: the tea house, the observatory and the parts they share."""
import math
import numpy as np
from panda3d.core import NodePath
from . import assets3d, geo, look
from .halls_art import _run, flame, unit


def pool(h, x, y, r, col, k=0.2, z=0.035):
    """a round patch of lamp light on the floor, soft to its rim"""
    n = 28; a = np.arange(n) / n * math.tau; V = [(x, y, z)]; C = [np.asarray(col) * k]
    for f, m in ((0.35, 0.62), (0.7, 0.2), (1.0, 0.0)):
        V += [(x + math.cos(q) * r * f, y + math.sin(q) * r * f, z) for q in a]; C += [np.asarray(col) * k * m] * n
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [t for j in range(2) for i in range(n) for p, q in [(1 + j * n + i, 1 + j * n + (i + 1) % n)] for t in ((p, p + n, q + n), (p, q + n, q))]; h.shafts.append((np.array(V), np.array(F), np.array(C)))


def lights(h, a, b, sag, n=26, cols=((1.0, 0.78, 0.42), (1.0, 0.60, 0.36), (0.95, 0.86, 0.60))):
    """a string of little bulbs hanging between two hooks"""
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, 40); P = a + (b - a) * t[:, None]; P[:, 2] -= sag * 4 * t * (1 - t); V, F = geo.cylinder(1, 1, 5)
    from .fine import Fine
    f = Fine(True) if h.wires is None else h.wires; h.wires = f; d = np.array([-(b - a)[1], (b - a)[0], 0]); d /= np.linalg.norm(d) + 1e-9
    for p, q in zip(P, P[1:]):
        w = 0.012; f.add(np.array([p + (0, 0, w), p - (0, 0, w), q - (0, 0, w), q + (0, 0, w), p + d * w, p - d * w, q - d * w, q + d * w]), np.array([(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0), (4, 5, 6), (4, 6, 7), (6, 5, 4), (7, 6, 4)]), (0.10, 0.08, 0.07))
    bv, bf = geo.ico(1)
    for i in range(n):
        s = (i + 0.5) / n; p = a + (b - a) * s; p[2] -= sag * 4 * s * (1 - s) + 0.07; h.gl.add(bv * (0.045, 0.045, 0.06), bf, cols[i % len(cols)], o=tuple(p), fix=False)


def tree(h, S, x, y, z, s, i=0, tint=None):
    S.put(('hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d')[i % 4] if i else 'hearth_tree', x, y, z, i * 83, s, tint=tint)


# ---------------------------------------------------------------- the Kettle Tea House
def cozy(h, S):
    h.wires = None; rng = np.random.default_rng(3); L, H = 24.0, 7.5; by = 41.0
    h.theme.update(fog=(0.004, (0.30, 0.19, 0.13)), amb=((0.30, 0.22, 0.17), (0.19, 0.12, 0.08), (0.34, 0.20, 0.11)), sun=0.0)
    for i in range(12):
        for j in range(13):
            S.put('tea_floor_b' if i in (5, 6) or j in (0, 8, 9) else 'tea_floor', -22 + 4 * i, 1.9 + 3.85 * j, 0, 0, sy=0.9625)
    names = ('tea_wall', 'tea_wall_b', 'tea_wall', 'tea_wall'); _run(S, 0, 50, -L + 0.2, 90, names, 1, 4.0, 'y', gaps=[(y, 4.0) for y in (5, 13, 21, 29, 37)]); _run(S, 0, 50, L - 0.2, -90, names, 2, 4.0, 'y', gaps=[(y, 4.0) for y in (5, 13, 21, 29, 37)])
    for y in (5, 13, 21, 29, 37):
        for s in (-1, 1):
            S.put('tea_window', s * (L - 0.2), y, 0, -90 * s); pool(h, s * (L - 2.9), y, 3.2, (1.0, 0.62, 0.3), 0.14)
    _run(S, -L, L, 0.2, 180, names, 3, 4.0); _run(S, -L, L, 49.8, 0, names, 5, 4.0)
    for y, d in ((0.2, 180), (49.8, 0)):                          # both gables, each half the other turned to face it
        for m in (1, -1):
            S.put('tea_gable', 0, y, H, d, sx=m)
    slope = math.degrees(math.atan2(6.4, 23.8)); n = 3; ln = math.hypot(6.4, 23.8)
    for j in range(5):
        yy = 5 + 10 * j
        for s in (-1, 1):
            S.put('tea_frame', 0, yy, 0, 0 if s < 0 else 180)
            for k in range(3):
                t = (k + 0.5) / 3; S.put('tea_roof_light' if k == 1 and j % 2 == 0 else 'tea_roof', s * 23.8 * (1 - t), yy, H + 6.4 * t + 0.42, 0 if s < 0 else 180, roll=-slope)
            for k in range(1, 6):
                S.put('tea_purlin', s * 23.8 * (1 - k / 6), yy, H + 6.4 * k / 6 + 0.08, 0)
    S.put('hall_exit', 0, 0.28, 0, 180, glow=(1.0, 0.78, 0.5))
    # the four stalls
    aw = [(1.0, 0.50, 0.42), (0.52, 0.80, 0.62), (1.05, 0.80, 0.42), (0.68, 0.62, 0.95)]
    for i, (x, y) in enumerate(((-13, 12), (13, 12), (-13, 25), (13, 25))):
        S.put('tea_stall' if i % 3 else 'tea_stall_b', x, y); S.put('tea_awning', x, y, tint=aw[i]); S.put('hall_pendant', x, y, 2.05, 20 * i, 0.55); pool(h, x, y - 1.5, 3.6, (1.0, 0.6, 0.3), 0.3)
    S.put('tea_fountain', 0, 18); pool(h, 0, 18, 8.0, (1.0, 0.6, 0.3), 0.16)
    V = [(0, 18, 0.5)] + [(math.cos(a) * 3.48, 18 + math.sin(a) * 3.48, 0.5) for a in np.linspace(0, math.tau, 40, endpoint=False)]; F = [(0, 1 + i, 1 + (i + 1) % 40) for i in range(40)]
    if look.ACTIVE:
        from .halls_out import water
        water(h, V, F, (0.10, 0.24, 0.24)); rows = [((2.93 + 0.30 * t ** 0.6 - 0.03 * k, 18 - 0.10 - 0.05 * t, 3.70 - 3.2 * t ** 1.6), (2.93 + 0.30 * t ** 0.6 - 0.03 * k, 18 + 0.10 + 0.05 * t, 3.70 - 3.2 * t ** 1.6)) for k in (0,) for t in np.linspace(0, 1, 9)]; f = look.falling_water(rows); f.reparentTo(h.node)
    for i, (x, y) in enumerate(((-6, 31), (6, 31), (-6, 6), (-18, 36), (18, 36), (-18, 4), (18, 4))):
        S.put('tea_planter', x, y); tree(h, S, x, y, 0.7, 0.44 + 0.04 * (i % 3), i, None)
    # the nook by the stove
    nx, ny = -16.0, 44.0; S.put('home_rug_star', nx, ny, 0.0, 10)
    for i, a in enumerate((0.6, 2.2, 3.8)):
        ax, ay = nx + math.cos(a) * 1.9, ny + math.sin(a) * 1.9; S.put('home_armchair', ax, ay, 0, math.degrees(a) - 90, 1.0)
    S.put('tea_stove', nx - 3.0, 49.62); h.fires.append((nx - 3.0, 48.2, 0.42, 0.66, 0.62, 5)); pool(h, nx - 3, 46.6, 3.6, (1.0, 0.5, 0.2), 0.5); S.put('tea_table', nx + 0.1, ny + 0.1, 0, 40, 0.8)
    # the tea bar, the wall of tins behind it, pots and herbs over it
    S.put('tea_bar', 0, by); S.put('tea_kettle', 5.8, by, 1.13, 0, 0.9)
    for k in range(5):
        S.put(('tea_dresser', 'tea_dresser_b')[k % 2], -8.2 + 4.1 * k, 49.62)
    for k, x in enumerate((-4.6, 0, 4.6)):
        S.put('tea_pots' if k != 1 else 'tea_herbs', x, by + 1.6, 3.6, 0); S.put('hall_pendant', x + 2.3 if k < 2 else -6.9, by - 0.2, 2.9, 30 * k, 0.8); pool(h, x, by - 1.6, 3.0, (1.0, 0.6, 0.3), 0.26)
    for nm, (x, _, _) in h.jar_pos.items():
        c = h.jar_col[nm]; S.put('tea_leaves', x, by - 0.2, 1.13, 0, tint=tuple(0.9 * v for v in c)); S.put('tea_jar', x, by - 0.2, 1.13)
    for y in (15, 35):
        for x in (-8.5, 8.5):
            S.put('tea_herbs', x * 0.62, y, 5.2, 0, 1.1)
    # cafe tables between the posts: chairs of every make
    for i, (x, y) in enumerate(h.cafe):
        S.put(('tea_table', 'tea_table_b')[i % 2], x, y, 0, 50 * i, 1.05)
        for k in range(3):
            a = 0.5 + 2.1 * k + i; q = 'abcd'[(i * 3 + k) % 4]; S.put('tea_chair_' + q, x + math.cos(a) * 0.86, y + math.sin(a) * 0.86, 0, math.degrees(a) - 90 + rng.uniform(-14, 14), 1.05)
        S.put('hall_pendant', x, y, 2.9, 0, 0.8); pool(h, x, y, 2.8, (1.0, 0.6, 0.3), 0.34)
    for i, y in enumerate((5, 15, 25, 35, 45)):                    # lanterns on the posts, lights strung between the frames
        for s in (-1, 1):
            S.put('hall_lantern', s * 8.5 - s * 0.32, y, 3.0, 90 * -s, 0.8); pool(h, s * 7.6, y, 2.6, (1.0, 0.6, 0.3), 0.2)
            lights(h, (s * 8.4, y, 5.6), (s * 23.4, y, 6.4), 0.9, 22)
        if i < 4:
            lights(h, (-8.4, y, 5.7), (-8.4, y + 10, 5.7), 0.8, 16); lights(h, (8.4, y, 5.7), (8.4, y + 10, 5.7), 0.8, 16)
        lights(h, (-8.4, y, 5.8), (8.4, y, 5.8), 0.9, 24)
    h.node.attachNewNode(h.wires.node('wires')); w = 0.4; S.shade(h.node, -24, 0, 24, 50, [(-24, 0, -23.8, 50), (23.8, 0, 24, 50), (-24, 49.8, 24, 50), (-24, 0, 24, 0.2)])


# ---------------------------------------------------------------- the Clockwork Observatory
def one(h, name, x, y, z, deg=0.0, s=1.0, tint=None):
    """a copy that stays on its own, because it moves"""
    n = NodePath('part-' + name); n.reparentTo(h.node); assets3d.load(name).copyTo(n).setScale(s); n.setPos(x, y, z); n.setH(deg)
    for k in (0, 1, 2):                          # a room is small: one step of the mesh is enough
        for c in n.findAllMatches(f'**/lod{k}'):
            if k:
                c.removeNode()
    if tint is not None:
        n.setColorScale(*tint, 1)
    return n


def gears(h, at, deg, train):
    """wheels that really mesh. train: (letter, turned from, direction to it in degrees) with the first at the middle; the first turns 9 degrees a second"""
    N = dict(a=20, b=14, c=9); M = 0.26; hold = h.node.attachNewNode('gears'); hold.setPos(*at); hold.setH(deg); done = []
    for nm, src, way in train:
        n = N[nm]
        if src is None:
            x, z, turn, sp = 0.0, 0.0, 0.0, 9.0
        else:
            px, pz, pt, ps, pn = done[src]; a = math.radians(way); r = (pn + n) * M / 2 * 1.01; x, z = px + math.cos(a) * r, pz + math.sin(a) * r
            turn = a + math.pi + (pn * (a - pt) - math.pi) / n; sp = -ps * pn / n          # a tooth of one stands in a gap of the other
        g = one(h, 'clock_gear_' + nm, x, 0, z); g.reparentTo(hold); g.setR(-math.degrees(turn)); h.spin.append((g, 0, 0, -sp)); done.append((x, z, turn, sp, n))
    return hold


def puzzle(h, S):
    from .halls_out import sky
    C, R = (0.0, 26.0), 22.0; W = 341.5 / 26; h.wires = None
    h.theme.update(fog=(0.004, (0.05, 0.08, 0.15)), amb=((0.40, 0.45, 0.58), (0.34, 0.25, 0.16), (0.36, 0.42, 0.52)), sun=0.0)
    sky(h, (0.015, 0.025, 0.07), (0.03, 0.06, 0.14), (0.10, 0.15, 0.26), None, cloud=(0.16, 0.2, 0.32), under=(0.05, 0.07, 0.14), cover=0.34, seed=9, stars=2600)
    for i in range(2):
        S.put('clock_corridor', 0, 2.5 * i)
    S.put('clock_mouth', 0, 4.35, 0, 180); S.put('hall_exit', 0, 0.3, 0, 180, glow=(0.5, 0.8, 0.9))
    walls = 'ABACABACABAAA' ; walls = walls + walls[::-1]
    for i in range(26):
        a = -90 + 9.25 + W * (i + 0.5); b = math.radians(a); r = R * math.cos(math.radians(W / 2)); S.put({'A': 'clock_wall', 'B': 'clock_wall_b', 'C': 'clock_wall_c'}[walls[i]], C[0] + math.cos(b) * r, C[1] + math.sin(b) * r, 0, a - 90, lv=1 if walls[i] == 'B' else None)
        S.put('clock_dome_open' if i in (18, 19, 20) else ('clock_dome', 'clock_dome_b')[i % 2], *C, 0, a); S.put('hall_sconce', C[0] + math.cos(b) * (r - 0.12), C[1] + math.sin(b) * (r - 0.12), 5.0, a - 90, 1.2)
        if walls[i] != 'B':
            pool(h, C[0] + math.cos(b) * (r - 1.8), C[1] + math.sin(b) * (r - 1.8), 3.4, (1.0, 0.64, 0.32), 0.30)
    for q in (-85.4, -94.6):                       # the narrow pieces of the dome over the mouth of the corridor
        S.put('clock_dome', *C, 0, q)
    S.put('clock_cap', *C)
    for i in range(24):
        S.put('clock_floor', *C, 0, 7.5 + 15 * i)
    # the great clock and its works on both sides
    cy, cz = C[1] + R - 0.75, 5.5; S.put('clock_face', 0, cy + 0.35, cz)
    for nm, sp in (('clock_hour', 3.0), ('clock_minute', 36.0)):
        h.spin.append((one(h, nm, 0, cy + 0.10 - 0.06 * (sp > 9), cz), 0, 0, sp))
    for s in (-1, 1):
        a = math.radians(90 - s * 27); gears(h, (C[0] + math.cos(a) * (R - 1.15), C[1] + math.sin(a) * (R - 1.15), 4.2), math.degrees(a) - 90, [('a', None, 0), ('b', 0, 38 if s > 0 else 142), ('c', 1, 100), ('c', 0, -160 if s > 0 else -20), ('b', 0, 115 if s > 0 else 65)])
        a = math.radians(90 - s * 68); gears(h, (C[0] + math.cos(a) * (R - 1.1), C[1] + math.sin(a) * (R - 1.1), 5.6), math.degrees(a) - 90, [('b', None, 0), ('c', 0, 25), ('c', 0, 160), ('b', 0, -75)])
    # the orrery: four arms on one axle
    ox, oy, oz = 0.0, 32.0, 11.0; S.put('clock_orrery', ox, oy, oz, lv=0)
    for i, (k, sp) in enumerate((('a', 34), ('b', 21), ('c', 12), ('d', -8))):
        h.spin.append((one(h, 'clock_planet_' + k, ox, oy, oz, 95 * i), sp, 0, 0))
    pool(h, ox, oy, 11.0, (1.0, 0.74, 0.42), 0.34)
    for k, (x, y, z, a, sp) in enumerate([(C[0] + math.cos(q * 0.45 + 0.4) * (9 + 7 * ((q * 5) % 7) / 7), C[1] + math.sin(q * 0.45 + 0.4) * (9 + 7 * ((q * 5) % 7) / 7), 4.0 + (q * 3 % 5) * 0.8, q * 31, 22 + 3 * (q % 7)) for q in range(12)]):
        n = one(h, 'clock_cube', x, y, z, a, 1.0, ((0.45, 0.95, 0.90), (1.0, 0.86, 0.50), (1.0, 0.58, 0.62), (0.50, 0.66, 1.0))[k % 4]); n.setP(a * 1.7); h.spin.append((n, sp, sp * 0.6, 0)); h.bob.append((n, z, 0.3, 0.6 + 0.05 * k, k))
    S.put('clock_deck', -12.0, 37.0); S.put('clock_steps', -12.0 + 2.5 + 3.4, 37.0); S.put('clock_scope', -12.0, 37.0, 2.42, 52, 1.0)
    S.put('clock_lever', 6.5, 15.5); S.put('clock_frame', 0, 25.0)
    for i, (nm, x, y, d) in enumerate(h.extra):
        S.put(nm, x, y, 0, d); pool(h, x, y - 0.4, 3.0, (1.0, 0.66, 0.34), 0.34)
    for i in range(26):
        if walls[i] == 'B':
            b = math.radians(-90 + 9.25 + W * (i + 0.5)); r = R * math.cos(math.radians(W / 2)) - 0.42; S.put('clock_ladder', C[0] + math.cos(b + 0.05) * r, C[1] + math.sin(b + 0.05) * r, 0, math.degrees(b) - 90)
    S.shade(h.node, -22, 4, 22, 48, dark=0.6)
