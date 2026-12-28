"""Furniture for your cabin, sold in the Star Shop. Each model is built around the origin with its
front facing -y and its base at z = 0, about life size (the cabin is 20 x 14 m)."""
import math
from .geo import rot_x, rot_y, rot_z
from .data import c as hexc

DECOR = [
    # id, name, price, blurb
    ('aquarium', 'Star Aquarium', 1200, 'A glowing tank with little planet fish and a sunken rocket.'),
    ('jukebox', 'Neon Jukebox', 1100, 'Chrome, neon tubes and a bubbling light that never stops.'),
    ('arcade', 'Arcade Cabinet', 1500, 'A tall cabinet with a glowing screen, a stick and two big buttons.'),
    ('telescope', 'Brass Telescope', 900, 'For looking at the stars from your own window.'),
    ('beanbag', 'Cloud Beanbag', 400, 'A soft cloud you can sink into after a long flight.'),
    ('planetlamp', 'Ringed Planet Lamp', 600, 'A floor lamp with a glowing planet and a golden ring.'),
    ('bonsai', 'Crystal Bonsai', 700, 'A tiny tree that grows glowing crystals instead of leaves.'),
    ('rocket', 'Model Rocket', 800, 'A big, shiny model of an old moon rocket on its launch stand.'),
    ('piano', 'Little Piano', 1300, 'An upright piano with candles on top. Nobody knows who tunes it.'),
    ('startree', 'Starfruit Tree', 1000, 'A potted tree with fruit that glows like little stars.'),
]
DECOR_INFO = {d[0]: d for d in DECOR}

MOODS = [
    # id, name, price, (string light colours), chandelier light, blurb
    ('warm', 'Cozy Amber', 0, [(1.0, 0.86, 0.55), (1.0, 0.7, 0.4), (1.0, 0.95, 0.8)], (1.25, 0.95, 0.6), 'Warm firelight and honey lights. The classic.'),
    ('aurora', 'Aurora', 600, [(0.4, 1.0, 0.8), (0.6, 0.5, 1.0), (0.45, 0.85, 1.0)], (0.75, 1.1, 1.05), 'Green and violet lights like the northern sky.'),
    ('sakura', 'Cherry Blossom', 600, [(1.0, 0.65, 0.8), (1.0, 0.85, 0.9), (1.0, 0.5, 0.65)], (1.3, 0.85, 0.95), 'Soft pink lights, like a spring evening.'),
    ('ocean', 'Deep Ocean', 600, [(0.35, 0.7, 1.0), (0.5, 1.0, 0.95), (0.7, 0.85, 1.0)], (0.7, 0.95, 1.3), 'Cool blue lights, like sitting under the sea.'),
    ('galaxy', 'Galaxy Night', 800, [(0.75, 0.45, 1.0), (1.0, 0.8, 0.35), (0.45, 0.6, 1.0)], (1.05, 0.8, 1.25), 'Purple and gold lights that twinkle like a nebula.'),
]
MOOD = {m[0]: m for m in MOODS}


def build(k, iid):
    globals()['_' + iid](k)


def _aquarium(k):
    wood, glass, water = hexc('#5a3a2a'), hexc('#bfefff'), hexc('#3aa8d8')
    k.box(0, 0, 0, 1.6, 0.7, 0.8, wood)
    k.box(0, 0, 0.8, 1.5, 0.6, 0.06, hexc('#2a2a30'))
    k.box(0, 0.24, 0.86, 1.44, 0.06, 0.9, water, glow=True)
    for x in (-0.71, 0.71):
        k.box(x, 0, 0.86, 0.02, 0.5, 0.9, hexc('#7ac8e8'), glow=True)
    k.box(0, 0, 0.86, 1.44, 0.54, 0.08, hexc('#e8d8a8'))
    k.box(0, -0.27, 1.62, 1.44, 0.02, 0.1, hexc('#9fd8f0'), glow=True)
    for x in (-0.74, 0.74):
        k.box(x, 0, 0.86, 0.05, 0.6, 0.98, hexc('#2a2a30'))
    k.box(0, 0, 1.8, 1.54, 0.64, 0.08, hexc('#2a2a30'))
    # planet fish, coral and a little sunken rocket
    for (x, z, r, col) in ((-0.4, 1.3, 0.09, hexc('#ff9a3a')), (0.1, 1.5, 0.07, hexc('#ffd24a')), (0.45, 1.2, 0.08, hexc('#ff6aa8'))):
        k.ball(x, -0.05, z, r, col, glow=True)
        k.cone(x + r, -0.05, z, r * 0.8, r * 1.2, col, n=4, R=rot_y(math.pi / 2), glow=True)
    for x in (-0.55, -0.35, 0.55):
        for j in range(3):
            k.cyl(x + j * 0.05, 0.1, 0.9, 0.03, 0.25 + j * 0.12, hexc('#ff7a8a'), n=5, R=rot_x(0.2 * (j - 1)))
    k.cyl(0.2, 0.1, 0.92, 0.07, 0.35, hexc('#f4f4f8'), n=8, R=rot_y(0.6))
    k.cone(0.4, 0.1, 1.12, 0.07, 0.15, hexc('#ff5a5a'), n=8, R=rot_y(0.6))
    for i in range(6):
        k.ball(-0.6 + i * 0.22, 0.12, 1.0 + (i % 3) * 0.22, 0.03, hexc('#ffffff'), glow=True)


def _jukebox(k):
    body, chrome, neon, neon2 = hexc('#7a2a3a'), hexc('#d8dce4'), hexc('#ff6ab8'), hexc('#6af0ff')
    k.box(0, 0, 0, 1.1, 0.7, 1.2, body)
    k.lathe(0, 0, 1.2, [(0.55, 0.0), (0.55, 0.3), (0.45, 0.55), (0.25, 0.68), (0.0, 0.7)], body, n=18, R=rot_x(0) @ rot_z(0))
    k.ring(0, -0.36, 1.25, 0.5, 0.05, neon, n=24, R=rot_x(math.pi / 2), glow=True)
    k.ring(0, -0.38, 1.25, 0.38, 0.04, neon2, n=24, R=rot_x(math.pi / 2), glow=True)
    k.box(0, -0.36, 1.1, 0.7, 0.04, 0.5, hexc('#ffe8a8'), glow=True)
    for i in range(5):
        k.box(-0.28 + i * 0.14, -0.39, 0.85, 0.08, 0.03, 0.12, [neon, neon2, hexc('#ffd24a')][i % 3], glow=True)
    k.box(0, -0.36, 0.25, 0.8, 0.04, 0.45, chrome)
    for i in range(6):
        k.box(-0.3 + i * 0.12, -0.39, 0.3, 0.04, 0.03, 0.35, hexc('#3a2a30'))
    for x in (-0.56, 0.56):
        k.box(x, -0.05, 0, 0.06, 0.72, 1.25, neon2, glow=True)


def _arcade(k):
    body, side, screen = hexc('#2a3a7a'), hexc('#ff5a6a'), hexc('#7affc8')
    for x in (-0.42, 0.42):
        k.mesh([(0, -0.45, 0), (0, 0.45, 0), (0, 0.45, 2.0), (0, -0.2, 2.0), (0, -0.35, 1.25), (0, -0.45, 1.05)],
               [(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)], side, x, 0, 0, fix=False)
    k.box(0, 0.05, 0, 0.8, 0.8, 1.0, body)
    k.box(0, 0.2, 1.0, 0.8, 0.5, 1.0, body)
    k.box(0, -0.3, 1.0, 0.8, 0.35, 0.12, hexc('#1a1a2a'), R=rot_x(-0.25))
    k.box(0, -0.12, 1.25, 0.7, 0.05, 0.55, screen, R=rot_x(-0.3), glow=True)
    k.box(0, -0.2, 1.92, 0.82, 0.3, 0.2, hexc('#ffd24a'), glow=True)
    k.cyl(-0.18, -0.36, 1.1, 0.02, 0.15, hexc('#202020'), n=5)
    k.ball(-0.18, -0.36, 1.27, 0.05, side)
    for (x, col) in ((0.08, hexc('#ffd24a')), (0.22, hexc('#5ad8ff'))):
        k.cyl(x, -0.36, 1.1, 0.05, 0.05, col, n=10)
    k.box(0, -0.42, 0.35, 0.3, 0.03, 0.2, hexc('#1a1a2a'))


def _telescope(k):
    brass, wood, dark = hexc('#e2b04a'), hexc('#6a4228'), hexc('#2a2a30')
    for a in (0, 2.1, 4.2):
        x, y = math.cos(a) * 0.4, math.sin(a) * 0.4
        k.mesh(*_stick((x, y, 0), (0, 0, 1.15), 0.035), wood, fix=True)
    k.ball(0, 0, 1.15, 0.08, brass)
    tk = k.sub(0, 0, 1.2, rot_x(math.radians(-55)))
    tk.cyl(0, -0.5, 0, 0.1, 1.3, brass, n=12, r2=0.07, R=rot_x(-math.pi / 2))
    tk.ring(0, -0.2, 0, 0.11, 0.025, dark, R=rot_x(math.pi / 2))
    tk.cyl(0, 0.8, 0, 0.12, 0.1, hexc('#bfefff'), n=12, R=rot_x(-math.pi / 2), glow=True)
    tk.cyl(0, -0.55, 0, 0.04, 0.15, dark, n=8, R=rot_x(math.pi / 2))


def _stick(a, b, r):
    import numpy as np
    a = np.asarray(a, float); b = np.asarray(b, float)
    d = b - a; L = np.linalg.norm(d)
    z = d / L
    x = np.cross(z, [0, 0, 1.0] if abs(z[2]) < 0.9 else [1.0, 0, 0]); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    v, f = [], []
    n = 5
    for e in (0, 1):
        for i in range(n):
            t = i / n * math.tau
            p = a + d * e + (x * math.cos(t) + y * math.sin(t)) * r
            v.append(tuple(p))
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
    return v, f


def _beanbag(k):
    cloud = hexc('#f6f4ff')
    for (x, y, z, r) in ((0, 0, 0.3, 0.55), (-0.35, 0.15, 0.4, 0.4), (0.35, 0.15, 0.4, 0.42), (0, 0.35, 0.6, 0.45), (0.0, -0.2, 0.25, 0.4)):
        k.ball(x, y, z, r, cloud, level=2, squash=0.75, seed=int(r * 50))
    k.ball(0.15, -0.25, 0.55, 0.16, hexc('#ffd24a'), level=1, squash=0.4)


def _planetlamp(k):
    brass, glowc = hexc('#e2b04a'), hexc('#ffb86a')
    k.cyl(0, 0, 0, 0.3, 0.05, brass, n=14)
    k.cyl(0, 0, 0.05, 0.03, 1.5, brass, n=6)
    k.ball(0, 0, 1.75, 0.28, glowc, level=2, glow=True)
    k.ring(0, 0, 1.75, 0.45, 0.025, brass, n=28, R=rot_x(0.4))
    k.ball(0.32, 0.2, 2.05, 0.06, hexc('#bfefff'), glow=True)


def _bonsai(k):
    pot, trunk, gems = hexc('#3a6a7a'), hexc('#5a3a2a'), [hexc('#8ff0ff'), hexc('#c8a0ff'), hexc('#ff9ad8')]
    k.box(0, 0, 0, 0.7, 0.45, 0.28, pot)
    k.box(0, 0, 0.28, 0.66, 0.4, 0.04, hexc('#6a5040'))
    k.cyl(0, 0, 0.3, 0.07, 0.45, trunk, n=6, R=rot_y(0.3))
    k.cyl(0.13, 0, 0.72, 0.05, 0.35, trunk, n=6, R=rot_y(-0.8))
    k.cyl(0.1, 0, 0.7, 0.04, 0.3, trunk, n=6, R=rot_y(0.9))
    for i, (x, z) in enumerate(((-0.2, 0.95), (0.35, 0.95), (0.05, 1.12), (0.25, 0.8), (-0.05, 0.82))):
        k.gem(x, 0, z, 0.08, 0.28, gems[i % 3], glow=True)


def _rocket(k):
    white, red, dark = hexc('#f4f4f8'), hexc('#d8433f'), hexc('#3a3a44')
    k.box(0, 0, 0, 0.9, 0.9, 0.12, dark)
    for (x, y) in ((-0.32, -0.32), (0.32, 0.32)):
        k.cyl(x, y, 0.12, 0.03, 1.9, hexc('#c8c8d0'), n=4)
    k.cyl(0, 0, 0.25, 0.18, 1.2, white, n=12)
    k.ring(0, 0, 0.7, 0.18, 0.02, red, n=16)
    k.cone(0, 0, 1.45, 0.18, 0.45, red, n=12)
    for a in range(4):
        r = a * math.pi / 2
        k.mesh([(0, 0, 0), (0.3, 0, -0.1), (0.3, 0, 0.15), (0, 0, 0.45)], [(0, 1, 2, 3), (3, 2, 1, 0)], red,
               math.cos(r) * 0.17, math.sin(r) * 0.17, 0.25, R=rot_z(r), fix=False)
    k.cone(0, 0, 0.12, 0.12, 0.13, dark, n=8)
    k.box(0, -0.4, 0.12, 0.4, 0.04, 0.16, hexc('#e2b04a'))


def _piano(k):
    wood, keys, black = hexc('#3a2420'), hexc('#f6f0e0'), hexc('#1a1414')
    k.box(0, 0.1, 0, 1.6, 0.6, 1.3, wood)
    k.box(0, -0.3, 0.7, 1.5, 0.3, 0.06, keys)
    for i in range(10):
        if i % 7 in (2, 6):
            continue
        k.box(-0.62 + i * 0.14, -0.32, 0.76, 0.06, 0.18, 0.05, black)
    k.box(0, -0.22, 0.95, 1.4, 0.04, 0.3, hexc('#e8d8a8'))
    k.box(0, -0.25, 0, 1.5, 0.12, 0.7, wood)
    for x in (-0.55, 0.55):
        k.cyl(x, 0.1, 1.3, 0.04, 0.25, hexc('#f6f0e0'), n=6)
        k.cone(x, 0.1, 1.55, 0.03, 0.08, hexc('#ffb84a'), n=4, glow=True)
    k.box(0, -0.8, 0, 0.7, 0.35, 0.48, wood)


def _startree(k):
    pot, leaf, fruit = hexc('#c8784a'), hexc('#3e8a46'), hexc('#ffe07a')
    k.cyl(0, 0, 0, 0.35, 0.5, pot, n=12, r2=0.42)
    k.cyl(0, 0, 0.45, 0.07, 1.0, hexc('#6a4228'), n=6)
    for (x, y, z, r) in ((0, 0, 1.6, 0.55), (-0.35, 0.1, 1.4, 0.4), (0.35, -0.05, 1.45, 0.42), (0.05, 0.2, 1.95, 0.35)):
        k.ball(x, y, z, r, leaf, level=1, seed=int(r * 30))
    for i, (x, y, z) in enumerate(((-0.45, -0.25, 1.3), (0.4, -0.35, 1.5), (0.1, -0.45, 1.85), (-0.2, -0.3, 1.75), (0.5, 0.1, 1.2))):
        k.star(x, y, z, 0.1, fruit, depth=0.05, glow=True)
