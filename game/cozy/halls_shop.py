"""The Star Shop inside, in the new look: a warm trading hall under a painted dome, two arcades, the paint workshop, the flame room and the ship hangar.
Where things stand, what you can use and what stops you is decided in shophall.py; this only dresses it."""
import math
import numpy as np
from panda3d.core import SamplerState
from . import assets3d, geo, look
from .halls_art import flame, unit
from .halls_in import one, pool

TAU = math.tau


def shop(h, S):
    from . import decor, ships
    from .shophall import ARCADE, COUNTER, DECOR_SPOTS, HANGAR_TT, ROOM, SHIP_SPOTS
    cx, cy = COUNTER; rng = np.random.default_rng(9); h.wires = None
    h.theme.update(fog=(0.0035, (0.20, 0.13, 0.11)), amb=((0.40, 0.31, 0.27), (0.27, 0.19, 0.13), (0.40, 0.28, 0.21)), sun=0.0)
    # floors, in squares of 4 m: marble in the middle, slate under the ships, boards under the furniture
    for i in range(8):
        for j in range(10):
            x, y = -14 + 4 * i, 1.9 + 3.8 * j; mid = abs(x) < 5 or j == 0
            S.put('trade_floor' if mid else 'trade_slate' if x < 0 and y < ROOM else 'trade_boards', x, y, 0, 90 * ((i + j) % 2) if mid else 0, sx=1.0 if not (mid and (i + j) % 2) else 0.95, sy=0.95 if not (mid and (i + j) % 2) else 1.0)
    S.put('trade_carpet', 0, 7.2, 0.012); S.put('trade_round', cx, cy, 0.02)
    # the walls
    for s in (-1, 1):
        kinds = ('trade_window', 'trade_wall_b', 'trade_wall', 'trade_window', 'trade_wall_b', 'trade_wall', 'trade_window', 'trade_wall_b', 'trade_wall', 'trade_wall', 'trade_window', 'trade_wall')
        for k in range(12):
            S.put(kinds[k], s * 15.8, 38 / 12 * (k + 0.5), 0, -90 * s, sx=38 / 12 / 3.2, tint=(0.66, 0.68, 0.74) if s > 0 else None)          # the lamps of the furniture wing are strong
        for k in range(4):
            w = (15.8 - 1.45) / 4; S.put(('trade_wall', 'trade_wall_b', 'trade_window', 'trade_wall')[k], s * (1.45 + w * (k + 0.5)), 0.2, 0, 180, sx=w / 3.2)
            w = (15.8 - 4.6) / 4; S.put('trade_wall', s * (4.6 + w * (k + 0.5)), 37.8, 0, 0, sx=w / 3.2)
    S.put('hall_exit', 0, 0.3, 0, 180, glow=(1.0, 0.82, 0.60)); S.put('trade_wall', 0, 0.2, 3.7, 180, sx=2.95 / 3.2, sz=5.3 / 9); S.put('trade_door', 0, 38.0)
    for k in range(3):
        S.put('trade_wall', -3.1 + 3.1 * k, 37.8, 7.5, 0, sx=3.1 / 3.2, sz=1.5 / 9)
    # the ceiling: coffers round a square of 16 m, and in it the dome
    for i in range(8):
        for j in range(9):
            x, y = -14 + 4 * i, 3 + 4 * j
            if abs(x) > 8 or abs(y - cy) > 8:
                S.put('trade_coffer', x, y, 8.66)
    S.put('trade_coffer', 0, 0.5, 8.66, sx=8.0, sy=0.25); S.put('trade_coffer', 0, 37.5, 8.66, sx=8.0, sy=0.25); S.put('trade_domering', cx, cy, 9.0)
    for i in range(16):
        S.put('trade_dome', cx, cy, 9.0, 22.5 * i + 11.25)
    # the arcades of the two wings and the fronts of the two rooms at the back
    for s, spots, w in ((-1, (11.25, 17.75, 24.25), 6.5), (1, (9.7, 15.1, 20.5, 25.9), 5.4)):
        for y in spots:
            S.put('trade_arcade', s * ARCADE, y, 0, 90, sx=w / 6.5)
        for y in np.arange(spots[0] - w / 2, spots[-1] + w / 2 + 0.1, w):
            for q in (-1, 1):
                S.put('hall_sconce', s * ARCADE + q * 0.36, y, 2.35, 90 * q)
        S.put('trade_front', s * 10.5, ROOM); S.put('trade_beams', s * 10.5, 34.35, 5.75)
        for k in range(2):
            S.put('trade_screen', s * ARCADE, ROOM + 1.77 + 3.5 * k, 0, 90)
        for q in (-1, 1):
            S.put('hall_sconce', s * 10.5 + q * 3.3, ROOM - 0.36, 2.35, 0)
            S.put('hall_pendant', s * 10.5 + q * 2.2, 33.6, 3.55, 30 * q, 0.8, glow=(1.0, 0.72, 0.62) if s < 0 else (0.78, 0.66, 1.0)); pool(h, s * 10.5 + q * 2.2, 33.6, 2.6, (1.0, 0.62, 0.45) if s < 0 else (0.6, 0.45, 0.95), 0.12)
    for x, y, d in ((-15.7, 11, 90), (-15.7, 24, 90), (15.7, 11, -90), (15.7, 24, -90), (-8, 0.3, 180), (8, 0.3, 180)):
        S.put('hall_sconce', x, y, 2.9, d)
    # Astra's counter, star lanterns that turn slowly over it, warm light on the floor
    S.put('trade_counter', cx, cy); pool(h, cx, cy - 1.0, 7.2, (1.0, 0.68, 0.36), 0.20)
    for i in range(6):
        a = i / 6 * TAU + 0.3; n = one(h, 'trade_starlamp', cx + math.cos(a) * 5.0, cy + math.sin(a) * 5.0, 5.9, 0, 1.15); h.spin.append((n, 9 + i * 2, 0, 0)); _wire(h, cx + math.cos(a) * 5.0, cy + math.sin(a) * 5.0, 6.75, 11.6)
    # what is for sale, each on its own stand in its own light
    for x, y in SHIP_SPOTS:
        S.put('trade_stand', x, y); pool(h, x, y, 3.0, (0.62, 0.78, 1.0), 0.13)
    for x, y in DECOR_SPOTS:
        S.put('trade_dais', x, y); pool(h, x, y, 2.9, (1.0, 0.68, 0.36), 0.15)
    for y in (11.25, 17.75, 24.25):
        S.put('hall_pendant', -10.5, y, 4.4, 20 * y, 1.1, glow=(0.85, 0.92, 1.0)); _wire(h, -10.5, y, 5.9, 8.7)
    for y in (9.7, 15.1, 25.9):
        S.put('hall_pendant', 10.7, y, 4.4, 20 * y, 1.1); _wire(h, 10.7, y, 5.9, 8.7)
    # the workshop and the flame room
    S.put('trade_paints', -10.15, 37.3); S.put('trade_bench', -14.9, 33.9, 0, 0); S.put('trade_splash', -10.4, 34.0, 0.012)
    for i, t in enumerate(ships.TRAILS):
        x, y = 6.6 + i * 1.4, 37.1; outer, inner = (np.asarray(c, float) for c in t[3]); S.put('trade_tube', x, y); pool(h, x, y - 1.0, 1.5, outer, 0.24); _flame(h, x, y, outer, inner, i)
    # lamps in every mood, and the case of keepsakes
    for i, m in enumerate(decor.MOODS):
        S.put('trade_moodlamp', -14.2, 3.0 + i * 0.9, 0, 0, glow=m[3][0]); pool(h, -14.2, 3.0 + i * 0.9, 0.9, m[3][0], 0.16)
    S.put('trade_case', 13.2, 4.5); keeps = ('keep_books', 'keep_cauldron', 'keep_crystal', 'keep_fern', 'keep_ghost', 'keep_globe', 'keep_lamp', 'keep_record')
    for i, n in enumerate(keeps):
        lo, hi = assets3d.load(n).getTightBounds(); k = 0.62 / max(hi.x - lo.x, hi.y - lo.y, (hi.z - lo.z) * 0.72); sx = -1 if i % 2 == 0 else 1
        S.put(n, 13.2 + sx * 0.45 - (lo.x + hi.x) / 2 * k, 4.5 - 1.4 + 0.93 * (i // 2) - (lo.y + hi.y) / 2 * k, (1.2 if i % 2 else 1.1) - lo.z * k, 0, k)
    for x, y, n, s in ((4.4, 36.9, 'home_plant', 1.3), (-4.4, 36.9, 'home_plant_c', 1.3), (3.0, 0.9, 'home_plant_b', 1.3), (-3.0, 0.9, 'home_plant', 1.2), (15.0, 0.9, 'home_plant_c', 1.2)):
        S.put(n, x, y, 0, 60 * x, s)
    hangar(h, S); h.node.attachNewNode(h.wires.node('wires'))
    if look.ACTIVE:
        S.shade(h.node, -16, 0, 16, 38, [r for r in h.rects if r[3] < 38.5 and r[2] - r[0] < 40])
        S.marks = [m for m in S.marks if m[3] > 38]; S.shade(h.node, -11, 38, 11, 60, [r for r in h.rects if r[1] > 37.5])


def _wire(h, x, y, z0, z1):
    """a thin dark rod something hangs on"""
    from .fine import Fine
    if h.wires is None:
        h.wires = Fine(True)
    v, f = geo.box(0.022, 0.022, z1 - z0, z0); h.wires.add(v, f, (0.05, 0.04, 0.035), o=(x, y, 0))


def _flame(h, x, y, outer, inner, i):
    """the trail for sale turns up through its glass, thin and bright inside, wide and faint outside"""
    t = np.linspace(0, 1, 30); wide = 0.05 + 0.19 * np.sin(t * math.pi) ** 0.8; ring = np.arange(7) / 7 * TAU
    for turn, c, r in ((0.0, outer, 0.07), (math.pi, inner, 0.035), (2.0, outer * 0.6, 0.045)):
        P = np.column_stack([np.cos(t * 10 + turn + i) * wide, np.sin(t * 10 + turn + i) * wide, 0.5 + t * 2.4]); q = r * np.sin(np.clip(t * 1.02, 0, 1) * math.pi) ** 0.5 + 0.003
        V = (P[:, None, :] + np.stack([np.cos(ring), np.sin(ring), 0 * ring], 1)[None] * q[:, None, None]).reshape(-1, 3); a = np.arange(29)[:, None] * 7 + np.arange(7)[None]; b = np.arange(29)[:, None] * 7 + (np.arange(7)[None] + 1) % 7
        F = np.concatenate([np.stack([a, b, b + 7], -1).reshape(-1, 3), np.stack([a, b + 7, a + 7], -1).reshape(-1, 3)]); h.gl.add(V, F, tuple(np.minimum(c, 1.0)), o=(x, y, 0), fix=False)
    n = 20; a = np.arange(n + 1) / n * TAU; V = [(x + 0.4 * math.cos(q), y + 0.4 * math.sin(q), z) for z in (0.45, 2.98) for q in a]; F = [t for k in range(n) for t in ((k, k + 1, k + n + 2), (k, k + n + 2, k + n + 1))]; h.shafts.append((V, F, [tuple(outer * (0.045 + 0.05 * (abs(math.sin(q * 1.5)) ** 6))) for z in (0, 1) for q in a]))


def hangar(h, S):
    from .shophall import HANGAR_TT
    for i in range(5):
        for j in range(5):
            S.put('trade_plates', -8.8 + 4.4 * i, 40.2 + 4.4 * j, 0)
        y = 40.2 + 4.4 * i; S.put('trade_vault', 0, y)
        for s in (-1, 1):
            S.put('trade_hwall', s * 10.8, y, 0, -90 * s)
    for y in (38.75, 42.4, 46.8, 51.2, 55.6, 59.2):
        S.put('trade_rib', 0, y)
    S.put('trade_launch', 0, 59.75); S.put('trade_launch', 0, 38.25, 0, 180, sz=0.99); S.put('trade_turntable', *HANGAR_TT); pool(h, HANGAR_TT[0], HANGAR_TT[1], 8.5, (1.0, 0.86, 0.66), 0.13)
    for y in (45.5, 53.9):
        for x in (-5.5, 5.5):
            S.put('trade_hanglamp', x, y, 7.3); pool(h, x, y, 3.6, (1.0, 0.84, 0.62), 0.12)
    S.put('trade_arm', -9.0, 42.0, 0, 46); S.put('trade_arm', 9.0, 56.0, 0, 222); S.put('trade_console', 5.8, 43.0)
    for y in (44.0, 47.0):
        S.put('trade_tank', -9.6, y, 0, 90)
    lo, hi = assets3d.load('prop_crate').getTightBounds(); w = max(hi.x - lo.x, hi.y - lo.y)
    for x, y, s in ((-9.2, 52.0, 1.2), (-8.0, 53.2, 0.9), (-9.3, 54.4, 1.0), (8.8, 41.5, 1.1), (9.4, 46.0, 1.3)):
        S.put('prop_crate', x, y, -lo.z * s / w, math.degrees(x * 0.3), s / w)
    S.put('trade_tools', 10.2, 49.5, 0, -90); S.put('trade_tools', -10.2, 57.0, 0, 90); S.put('prop_barrel', 10.0, 52.2); S.put('prop_barrel', 9.6, 53.1, 0, 60)
    # the night behind the launch door: a deep sky with stars and a far amber world
    gl = h.gl; V = [(-4.6, 61.5, -0.2), (4.6, 61.5, -0.2), (4.6, 61.5, 9.2), (-4.6, 61.5, 9.2)]; gl.soft(np.array(V, float), np.array([(0, 1, 2), (0, 2, 3)]), np.array([(0.10, 0.08, 0.17), (0.05, 0.05, 0.13), (0.015, 0.018, 0.05), (0.03, 0.025, 0.07)]))
    rng = np.random.default_rng(4); bv, bf = geo.ico(1)
    for k in range(110):
        s = rng.uniform(0.008, 0.026) * (1.8 if k % 17 == 0 else 1); c = np.array(((1, 1, 0.95), (0.8, 0.88, 1.0), (1.0, 0.86, 0.7))[k % 3]) * rng.uniform(0.35, 1.0); gl.add(bv * s, bf, tuple(c), o=(rng.uniform(-4.5, 4.5), 61.4, rng.uniform(0.2, 9.0)), fix=False)
    bv, bf = geo.ico(3); n = bv / np.linalg.norm(bv, axis=1, keepdims=True); lit = np.clip(n @ (-0.62, -0.45, 0.64), 0, 1)[:, None]; band = 0.88 + 0.12 * np.sin(n[:, 2:3] * 13 + 1.6 * np.sin(n[:, :1] * 3)); gl.soft(bv * (1.15, 0.1, 1.15), np.asarray(bf), np.array([0.86, 0.50, 0.28]) * lit * band + (0.02, 0.018, 0.035), o=(1.9, 61.2, 6.1))
