"""The Archive: a house on the west side of the square where everything that somebody once stopped for may stay. Water on the left, the hall with its drawers in the middle, a glasshouse for what has wings on the right.
Built by make_neon.py archive.  One looks in from the square, as into a doll's house: u runs to the right (the world's -z), v is up, w = 0 is the open side and w = -5.3 the back wall. neon/neon_map.gd and neon/neon_archive.gd know the measures"""
import math

import numpy as np

import make_neon as m
from make_neon import AMBER, CREAM, CYAN, DARK, LIME, NAVY, PINK, PLUM, RED, RUST, STEEL, TAU, TEAL, VIOLET, WHITE, lantern, plantpot, rgb, tint
from neon_home import COPPER, HONEY, OAK, SOFT, WOOD, boards, bulbs, cushion, lit, quad, round_hole
from neon_rooms import books, panel, round_door

X0, Z0, LONG, HIGH, D = -10.3, -2.0, 8.0, 4.7, -5.3
GLASS = -3.6                                     # the front of the big tank
BRASS, INK, STONE = rgb('c99a4a'), rgb('2a2f5a'), rgb('8f88a8')


def archive(k):
    m.R = np.random.default_rng(91)
    # seen from the square the water is on the left: u = 0 lies at z = -2, so the order along u is wings, hall, water
    for i, (name, fill) in enumerate((('wings', wings), ('hall', hall), ('water', water))): k.on('arch_' + name, (X0, 0, Z0 - i * LONG), 'x'); shell(k, i); fill(k)
    portal(k)


def arch_way(k, u, s, col, w0=-.05, w1=-2.75, top=3.0):
    """one side of the wall between two rooms, with a way through that ends in a half circle"""
    mid, r = (w0 + w1) / 2, (w0 - w1) / 2; y = top - r; quad(k, [(u, .1, w1), (u, .1, D), (u, HIGH, D), (u, HIGH, w1)], (s, 0, 0), col, .7)
    for i in range(20):
        a, b = math.pi * i / 20, math.pi * (i + 1) / 20; P = [(u, y + r * math.sin(a), mid + r * math.cos(a)), (u, y + r * math.sin(b), mid + r * math.cos(b)), (u, HIGH, mid + r * math.cos(b)), (u, HIGH, mid + r * math.cos(a))]; quad(k, P, (s, 0, 0), col, .7)


def shell(k, i):
    wall = [rgb('4f7a68'), rgb('7a5a72'), rgb('35617a')][i]; L = LONG; n = 16
    for a in range(n):                                                                           # a floor of large tiles, each room in its own two colours
        for b in range(11):
            c = [(rgb('6f8f78'), rgb('c9c8a8')), (rgb('5a4468'), rgb('c9a888')), (rgb('2f5a72'), rgb('7fb0b8'))][i][(a + b) % 2]; k.box((a + .5) * L / n, .13, -(b + .5) * 5.3 / 11, L / n - .012, .07, 5.3 / 11 - .012, tint(c, m.R.uniform(.86, 1.08)), .3, .008)
    k.box(L / 2, -1.55, -.02, L + .1, 3.0, .1, rgb('14122c'), .9)
    for u in ((-4.1,) if i == 0 else (L + 4.1,) if i == 2 else ()): k.box(u, 2, -.02, 8.0, 12, .1, rgb('14122c'), .9)
    k.box(L / 2, .05, .02, L, .2, .1, WOOD, .6, .02); lit(k, L / 2, .17, .05, L - .1, .025, .02, .9)
    if i: k.box(L / 2, HIGH + .1, D / 2, L, .2, -D, tint(wall, .6), .8); k.box(L / 2, HIGH + .02, .03, L, .4, .14, WOOD, .6, .03); lit(k, L / 2, HIGH - .2, .04, L - .3, .02, .02, .9)
    for u, s, last in ((.0, 1, i == 0), (L, -1, i == 2)):
        u += s * .07
        if last: quad(k, [(u, .1, 0), (u, .1, D), (u, HIGH, D), (u, HIGH, 0)], (s, 0, 0), wall, .7)
        else: arch_way(k, u, s, wall)
    if i < 2:                                                                                    # the rim of the way through
        mid, r = -1.4, 1.35; y = 3.0 - r; pts = [(L, .14, mid + r)] + [(L, y + r * math.sin(a), mid + r * math.cos(a)) for a in np.linspace(0, math.pi, 22)] + [(L, .14, mid - r)]; k.tube(pts, .1, OAK, .45, n=10); k.tube([(p[0], p[1], p[2] * .965 - .05) for p in pts], .018, WHITE, 1, 'home', (1.5, .3), 6)


# ------------------------------------------------------------------ water
def water(k):
    L = LONG; b = D; q = m.R
    k.box(L / 2, .42, GLASS - .1, L - .1, .6, .26, tint(STONE, .7), .6, .04); k.box(L / 2, 4.42, GLASS - .1, L - .1, .6, .26, tint(STONE, .6), .6, .04); k.box(L / 2, .74, GLASS + .0, L - .1, .05, .16, BRASS, .3, .015); k.glow(L / 2, 4.1, GLASS + .0, L - .2, .03, .04, CYAN, 1.5)
    for u in (.1, 2.7, 5.3, L - .1): k.tube([(u, .7, GLASS), (u, 4.2, GLASS)], .05, BRASS, .3, n=10); [k.ball((u, y, GLASS), .075, BRASS, .3, n=10) for y in (.78, 4.1)]
    # the water itself: bands that grow lighter towards the top
    for i in range(14): y0, y1 = .7 + i * .25, .7 + (i + 1) * .25; t = i / 13; c = rgb('0f3a5c') * (1 - t) + rgb('2f9ab0') * t; quad(k, [(0, y0, b + .05), (L, y0, b + .05), (L, y1, b + .05), (0, y1, b + .05)], (0, 0, 1), c, 1, 'glow', [(.16 + .30 * t, 0)] * 4)
    for i in range(7): u = .7 + i * 1.1 + q.uniform(-.2, .2); quad(k, [(u - .15, .8, b + .1), (u + .25, .8, b + .1), (u + .75, 4.2, b + .1), (u + .35, 4.2, b + .1)], (0, 0, 1), rgb('5fd0e0'), 1, 'glow', [(.02, 0), (.02, 0), (.42, 0), (.42, 0)])      # light that falls in from above
    for i in range(60): u = q.uniform(.1, L - .1); k.soft((u, .74 + .1 * math.sin(u * 1.3) + .06, q.uniform(b + .2, GLASS - .3)), (q.uniform(.3, .9), .22, .5), tint(rgb('c9b48a'), q.uniform(.5, .8)), .95, 2, n=8)
    for c0, n in ((1.15, 26), (4.1, 34), (6.9, 28)):                                            # reefs of cubes
        for i in range(n): a = q.normal(0, .33); y = .85 + abs(q.normal(0, .36)) * max(.1, 1 - abs(a)); s = q.uniform(.09, .2); k.box(c0 + a, y, b + .85 + q.normal(0, .2), s, s, s, [PINK, VIOLET, rgb('ff8a5a'), CYAN, rgb('ffd06a'), rgb('5a6ab8')][int(q.integers(6))] * q.uniform(.5, 1.0), 1, 0, 'voxel', (q.uniform(.05, .18), 0))
    for i in range(22):
        u = q.choice([.5, 2.2, 3.0, 5.5, 6.1, 7.6]) + q.normal(0, .12); h = q.uniform(.8, 2.4); w = q.uniform(b + .3, GLASS - .35); k.tube([(u, .8, w), (u + q.uniform(-.1, .1), .8 + h * .5, w), (u + q.uniform(-.25, .25), .8 + h, w)], [.03, .045, .004], tint(rgb('3fae7a'), q.uniform(.6, 1.2)), .6, n=5, curve=8)
    for u in (1.9, 5.0, 7.2): [k.ball((u + .06 * math.sin(i * 2), .9 + i * .24, b + .6), .022 + .003 * i, rgb('bff4ff'), 1, 'glow', (.8, i * .1), 7) for i in range(13)]
    k.box(L / 2, 2.4, GLASS - .02, L - .2, 3.3, .012, CYAN * .5, .1, 0, 'glass')
    # four small desks with a brass plate before the glass, one for each who lives here
    for i in range(4): desk(k, plate_u(i), GLASS + .42, CYAN)
    seat(k, 4.15, -1.95)
    for u in (1.4, 6.9): lamp_globe(k, u, 3.5, -1.5, rgb('bff0ff'))
    k.soft((4.15, .175, -1.9), (3.2, .03, 1.7), rgb('2f6f86'), .98, 3, n=36); k.soft((4.15, .19, -1.9), (2.7, .03, 1.3), rgb('5fa8b0'), .98, 3, n=36)
    for u, s in ((.5, 1.7), (7.5, 1.5)): plantpot(k, u, .165, -2.9 if u < 1 else -.7, s, TEAL)
plate_u = lambda i: 1.0 + i * 1.95
def desk(k, u, w, col):
    k.turn((u, .165, w), [(.13, 0), (.13, .03), (.03, .06), (.03, .72), (0, .72)], BRASS, .3, n=16); M, o = k.M.copy(), k.o.copy(); k.o = o + M @ np.array([u, .93, w]); a = .6; k.M = M @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    k.box(0, 0, 0, .46, .3, .035, WOOD, .5, .012); k.box(0, 0, .02, .4, .24, .008, BRASS * 1.1, .25); k.glow(0, -.135, .025, .4, .012, .006, col, 1.5)
    for i, n in enumerate((.3, .22, .26, .14)): k.box(-.16 + n / 2 - .01, .075 - i * .045, .026, n, .014, .003, INK, .6)
    k.M, k.o = M, o
def seat(k, u, w):
    """a long bench with a soft top"""
    k.box(u, .36, w, 2.3, .08, .5, OAK, .5, .02); k.soft((u, .42, w), (2.24, .11, .48), rgb('c86a7a'), .97, 6, n=32, wave=.004)
    for s in (-1, 1): k.turn((u + s * .95, .165, w), [(.1, 0), (.1, .02), (.04, .05), (.04, .16), (.08, .18), (0, .18)], BRASS, .3, n=14)
def lamp_globe(k, u, v, w, col):
    k.tube([(u, HIGH, w), (u, v + .2, w)], .012, BRASS, .3, n=6); k.ball((u, v, w), .2, col, 1, 'glow', (1.3, u * .3), 18); k.turn((u, v, w), [(.2, -.02), (.222, 0), (.2, .02)], BRASS, .3, n=24); k.turn((u, v + .17, w), [(.09, 0), (.06, .06), (0, .07)], BRASS, .3, n=16)


# ------------------------------------------------------------------ hall
def hall(k):
    L = LONG; b = D; q = m.R; wall = rgb('7a5a72'); du, dv, dr = 1.2, 1.09, .95
    round_hole(k, du, dv, dr - .1, 0, 2.5, .1, HIGH, b, wall, .7); quad(k, [(2.5, .1, b), (L, .1, b), (L, HIGH, b), (2.5, HIGH, b)], (0, 0, 1), wall, .7)
    M, o = k.M.copy(), k.o.copy(); k.o = o + M @ np.array([du, 0, b]); round_door(k, rgb('8a4a5a')); k.M, k.o = M, o
    k.turn((du, 3.2, b + .03), [(.42, 0), (.45, .04), (.5, 0)], BRASS, .3, n=36, axis=2); k.turn((du, 3.2, b + .035), [(.42, 0), (0, .001)], rgb('fff0cf'), 1, 'home', (1.0, 0), 30, 2); [k.tube([(du, 3.2, b + .05), (du + r * math.sin(a), 3.2 + r * math.cos(a), b + .05)], .014, INK, n=5) for r, a in ((.3, .4), (.22, 2.2))]; [k.ball((du + .36 * math.sin(a), 3.2 + .36 * math.cos(a), b + .045), .016, INK, n=6) for a in np.arange(12) / 12 * TAU]
    # the wall of drawers: small ones above, each with a plate, a few of them glow because something in them is awake
    u0, u1, f = 2.65, 7.8, b + .5; k.box((u0 + u1) / 2, 2.05, b + .2, u1 - u0, 3.8, .42, WOOD, .6, .02)
    for j in range(13):
        v = .32 + j * .27; h = .25; n = 17; s = (u1 - u0 - .1) / n
        for i in range(n):
            u = u0 + .05 + (i + .5) * s; awake = q.random() < .07; k.box(u, v, b + .43 + (.05 if q.random() < .05 else 0), s - .025, h - .02, .05, tint([HONEY, OAK, rgb('9a5a4c')][(i * 5 + j * 3) % 3], q.uniform(.75, 1.15)), .5, .01)
            k.box(u, v + .035, b + .463, .12, .055, .008, CREAM * .95, .8) if not awake else k.box(u, v + .035, b + .463, .12, .055, .008, [CYAN, PINK, AMBER, LIME][int(q.integers(4))], 1, 0, 'glow', (1.4, q.uniform())); k.ball((u, v - .05, b + .475), .016, BRASS, .3, n=7)
    k.box((u0 + u1) / 2, 3.98, b + .26, u1 - u0 + .14, .09, .6, HONEY, .5, .02); k.box((u0 + u1) / 2, .2, b + .28, u1 - u0 + .1, .1, .62, tint(WOOD, .8), .6, .02); books(k, u0 + .1, u1 - 1.0, 4.03, b + .25, .42, .3); k.ball((u1 - .5, 4.28, b + .28), .24, rgb('4f86a8'), .3, n=20); k.turn((u1 - .5, 4.28, b + .28), [(.25, -.012), (.262, 0), (.25, .012)], BRASS, .3, n=26)
    for s in (-.2, .2): k.tube([(3.55 + s, .17, b + 1.05), (3.55 + s, 3.9, b + .56)], .03, OAK, .5, n=8)                 # a ladder on rollers
    for i in range(11): t = (i + .7) / 11.6; k.tube([(3.35, .17 + 3.73 * t, b + 1.05 - .49 * t), (3.75, .17 + 3.73 * t, b + 1.05 - .49 * t)], .02, HONEY, .5, n=7)
    k.tube([(u0, 3.84, b + .56), (u1, 3.84, b + .56)], .022, BRASS, .3, n=8)
    # a counter with rounded ends, and on it what one needs for putting things in order
    cu, cw = 4.95, -2.65; k.soft((cu, .6, cw), (2.5, .9, .72), tint(OAK, .8), .5, 7, n=44); k.soft((cu, 1.08, cw), (2.66, .09, .86), HONEY, .35, 7, n=44); lit(k, cu, 1.0, cw + .385, 2.0, .02, .02, 1.6)
    for i in range(9): k.box(cu - .96 + i * .24, .58, cw + .355, .2, .66, .03, tint(rgb('7a3f5c'), q.uniform(.8, 1.15)), .6, .01)
    for i, (x, h) in enumerate(((-.95, 5), (-.7, 3))): [k.box(cu + x + q.uniform(-.02, .02), 1.145 + j * .04, cw + .05, .22, .036, .17, tint(SOFT[int(q.integers(7))], .85), .8, .005) for j in range(h)]
    k.turn((cu + .95, 1.12, cw), [(.1, 0), (.1, .02), (.02, .04), (.02, .34), (0, .34)], BRASS, .3, n=16); k.turn((cu + .95, 1.44, cw + .03), [(.07, .12), (.17, 0), (.165, 0), (.06, .115)], rgb('3f8a6a'), .3, n=22); k.ball((cu + .95, 1.45, cw + .03), .06, AMBER, 1, 'glow', (2.4, 0), 10)
    k.box(cu + .3, 1.135, cw + .08, .42, .02, .3, CREAM, .9, .004); k.box(cu + .09, 1.15, cw + .08, .01, .012, .3, rgb('c2504e'), .6); [k.box(cu + .2 + (i % 2) * .22, 1.147, cw - .02 + (i // 2) * .05, .14, .002, .012, INK, .6) for i in range(8)]
    k.turn((cu - .2, 1.12, cw + .12), [(0, 0), (.045, 0), (.05, .045), (.025, .06), (.025, .075), (0, .075)], INK, .15, n=16); k.tube([(cu - .2, 1.18, cw + .12), (cu - .13, 1.36, cw + .05), (cu - .06, 1.46, cw + .0)], [.004, .018, .004], rgb('bfe8ff'), .7, n=6, curve=10); k.ball((cu - .48, 1.17, cw + .1), .05, BRASS, .25, n=14, squash=.8); k.ball((cu - .48, 1.22, cw + .1), .012, BRASS, .25, n=8)
    k.turn((cu, .175, -1.2), [(1.5, 0), (1.5, .014), (0, .014)], rgb('6a3f66'), .98, n=52); k.turn((cu, .185, -1.2), [(1.25, 0), (1.25, .012), (1.12, .012), (1.12, 0)], rgb('e0b070'), .98, n=52); k.turn((cu, .188, -1.2), [(.5, 0), (.5, .01), (0, .01)], rgb('c86a7a'), .98, n=40)
    for u, w in ((2.3, -1.7), (4.95, -1.5), (7.3, -1.7)): lamp_globe(k, u, 3.55, w, rgb('ffd9a0'))
    for i, u in enumerate((.75, 7.45)): case(k, u, -.95, i)
    plantpot(k, 2.25, .165, b + .45, 1.6, RUST); plantpot(k, .35, .165, b + .5, 1.2, COPPER)
def case(k, u, w, i):
    """a small glass case on a foot, with a light of its own. What lies in it was lost once"""
    k.turn((u, .165, w), [(.24, 0), (.24, .05), (.08, .1), (.07, .66), (.22, .72), (.24, .76), (0, .76)], tint(OAK, .8), .5, n=22); k.turn((u, .925, w), [(.22, 0), (.235, .02), (.0, .02)], BRASS, .3, n=24); k.turn((u, .94, w), [(.21, 0), (.21, .3), (.15, .42), (0, .46)], rgb('bfe8ff') * .5, .1, 'glass', n=26); k.turn((u, .95, w), [(.2, 0), (.2, .008), (.18, .008)], AMBER, 1, 'glow', (1.5, .2), 24)
    if i: k.tube([(u - .08, 1.0, w), (u + .05, 1.05, w), (u + .09, 1.02, w)], .012, BRASS, .3, n=7); k.turn((u - .1, 1.0, w), [(.045, -.01), (.055, 0), (.045, .01), (.03, 0), (.045, -.01)], BRASS, .3, n=18)
    else: k.box(u, 1.03, w, .11, .11, .11, PINK * .8, 1, 0, 'voxel', (.5, 0)); k.box(u + .02, 1.14, w, .05, .05, .05, CYAN, 1, 0, 'voxel', (.6, 0))


# ------------------------------------------------------------------ wings
def leaf(k, base, way, long, wide, col):
    """a large leaf that bends over under its own weight"""
    b = np.array(base, float); d = np.array([math.cos(way), 0, math.sin(way)]); s = np.array([-d[2], 0, d[0]]); R_ = []
    for i in range(8): t = i / 7; c = b + d * long * t * .9 + np.array([0, long * (.75 * t - .85 * t * t), 0]); w = wide * math.sin(math.pi * min(1, t * .92 + .06)) ** .8; R_.append((c - s * w + np.array([0, w * .25, 0]), c, c + s * w + np.array([0, w * .25, 0])))
    for a, e in zip(R_, R_[1:]):
        for j in (0, 1):
            P = [a[j], a[j + 1], e[j + 1], e[j]]; n = np.cross(P[1] - P[0], P[3] - P[0]); n = n / max(1e-9, np.linalg.norm(n)); n = n if n[1] > 0 else -n; c2 = tint(col, 1.0 if j else .86)
            quad(k, P, n, c2, .5); quad(k, [p - n * .004 for p in P], -n, tint(col, .6), .6)
def wings(k):
    L = LONG; b = D; q = m.R; iron = rgb('e6e0cc'); night = rgb('2a4f6a')
    # walls and roof of glass: one sees a garden at dusk behind them
    for i in range(10): y0, y1 = .9 + i * .38, .9 + (i + 1) * .38; t = i / 9; c = rgb('3f7f78') * (1 - t) + rgb('4a5fa0') * t; quad(k, [(0, y0, b), (L, y0, b), (L, y1, b), (0, y1, b)], (0, 0, 1), c, 1, 'glow', [(.30 - .1 * t, 0)] * 4)
    for i in range(26): u = q.uniform(.1, L - .1); h = q.uniform(.4, 1.9); k.soft((u, .9 + h * .4, b + .03), (q.uniform(.4, 1.0), h, .03), tint(rgb('1f5a50'), q.uniform(.6, 1.2)), 1, 2.1, 'glow', (.35, 0), 12)
    k.box(L / 2, .5, b + .1, L, .85, .24, tint(rgb('8a7f9a'), .8), .9, .03); k.box(L / 2, .94, b + .12, L, .06, .32, iron, .4, .02)
    for i in range(9): u = i * L / 8; k.box(u, 2.8, b + .05, .07, 3.8, .08, iron, .4, .015)
    for v in (2.1, 3.3, HIGH - .02): k.box(L / 2, v, b + .05, L, .06, .08, iron, .4, .015)
    k.box(L / 2, HIGH + .08, .03, L, .2, .14, iron, .4, .03); k.box(L / 2, HIGH + .75, b / 2 - .4, L, .14, .14, iron, .4, .03)
    for i in range(9): u = i * L / 8; k.tube([(u, HIGH, .0), (u, HIGH + .75, b / 2 - .4), (u, HIGH, b)], .035, iron, .4, n=7)
    for (w0, v0, w1, v1) in ((0, HIGH, b / 2 - .4, HIGH + .75), (b / 2 - .4, HIGH + .75, b, HIGH)): quad(k, [(0, v0, w0), (L, v0, w0), (L, v1, w1), (0, v1, w1)], (0, -1, 0), night, 1, 'glow', [(.22, 0)] * 4)
    bulbs(k, [(.2, HIGH - .1, -.5), (4.0, HIGH + .1, -2.6)], 11, .35); bulbs(k, [(4.0, HIGH + .1, -2.6), (L - .2, HIGH - .1, -.5)], 11, .35)
    # beds along the glass, a tree in the middle, and much too much that grows
    bed = b + .78; k.box(L / 2, .36, bed, L - .5, .44, .86, tint(rgb('a8684a'), .8), .85, .05); k.box(L / 2, .585, bed, L - .6, .03, .74, rgb('3a2a2c'), .98); k.box(L / 2, .585, bed + .43, L - .46, .07, .08, tint(rgb('c98a5a'), .9), .7, .02)
    greens = [rgb(h) for h in ('3f9a5f', '5fb86a', '2f8a78', '8fc85a', '4fa890')]
    for i in range(15):
        u = .6 + i * .49; n = int(q.integers(5, 9)); g = greens[int(q.integers(5))]; l = q.uniform(.6, 1.25)
        if abs(u - 4.1) < .5: continue
        for j in range(n): leaf(k, (u, .6, bed + q.uniform(-.15, .1)), j / n * TAU + q.uniform(-.3, .3), l * q.uniform(.75, 1.1), l * .17, tint(g, q.uniform(.75, 1.25)))
        if i % 3 == 1:
            h = q.uniform(.9, 1.5); k.tube([(u, .6, bed), (u + .06, .6 + h * .6, bed + .05), (u + .02, .6 + h, bed + .12)], .014, greens[0], .7, n=6, curve=8); c = [PINK, rgb('ffb04a'), VIOLET, rgb('ff7a6a')][(i // 3) % 4]
            for a in np.arange(6) / 6 * TAU: k.soft((u + .02 + .1 * math.cos(a), .6 + h, bed + .12 + .1 * math.sin(a)), (.15, .05, .15), c, .6, 2, n=9)
            k.ball((u + .02, .62 + h, bed + .12), .05, AMBER, 1, 'glow', (1.8, i * .1), 9)
    k.tube([(4.1, .6, bed), (4.0, 1.5, bed + .05), (4.25, 2.5, bed + .1), (4.15, 3.1, bed + .2)], [.16, .11, .09, .05], rgb('7a5a52'), .9, n=11, curve=12)
    for a, h, l in ((.3, 2.5, 1.0), (1.6, 2.7, 1.1), (2.8, 2.45, .9), (4.2, 2.8, .8)): k.tube([(4.2, h - .3, bed + .1), (4.2 + l * .5 * math.cos(a), h + .15, bed + .1 + l * .35 * math.sin(a)), (4.2 + l * math.cos(a), h + .3, bed + .15 + l * .6 * math.sin(a))], [.05, .035, .015], rgb('7a5a52'), .9, n=7, curve=8)
    for i in range(46): a = q.uniform(0, TAU); r = q.uniform(.1, 1.2); k.soft((4.2 + r * math.cos(a), 3.0 + .5 * (1 - r) + q.uniform(-.2, .25), bed + .25 + r * .55 * math.sin(a)), (.5, .26, .42), tint(greens[int(q.integers(5))], q.uniform(.7, 1.3)), .9, 2, n=9, wave=.02)
    for u, v in ((1.2, 3.7), (6.8, 3.6), (2.9, 4.0), (5.6, 4.05)):                                 # baskets that hang from the roof
        k.tube([(u, HIGH + .3, -2.1), (u, v, -2.1)], .01, iron, .4, n=5); k.soft((u, v - .08, -2.1), (.42, .28, .42), rgb('a8684a'), .9, 2.3, n=18)
        for j in range(11): a = j / 11 * TAU; k.tube([(u + .12 * math.cos(a), v, -2.1 + .12 * math.sin(a)), (u + .26 * math.cos(a), v - .1, -2.1 + .26 * math.sin(a)), (u + .28 * math.cos(a), v - q.uniform(.4, .9), -2.1 + .28 * math.sin(a))], [.012, .03, .006], tint(greens[j % 5], q.uniform(.7, 1.3)), .8, n=5, curve=8)
    for i in range(4): desk(k, plate_u(i), -3.55, LIME)
    seat(k, 4.85, -1.95); k.soft((4.85, .175, -1.9), (3.0, .03, 1.6), rgb('5f8f5a'), .98, 3, n=36); k.soft((4.85, .19, -1.9), (2.5, .03, 1.2), rgb('e0d8a8'), .98, 3, n=36)
    for u, s in ((.45, 1.9), (7.5, 1.6)): plantpot(k, u, .165, -3.0 if u > 1 else -2.2, s, COPPER)
    k.turn((6.9, .165, -1.0), [(.2, 0), (.22, .1), (.2, .24), (.12, .28), (.1, .3), (0, .3)], STEEL * 1.3, .3, n=18); k.tube([(7.08, .3, -1.0), (7.25, .42, -1.0), (7.3, .5, -1.0)], [.03, .02, .03], STEEL * 1.3, .3, n=8); k.tube([(6.72, .4, -1.0), (6.6, .5, -1.0), (6.72, .22, -1.0)], .014, STEEL * 1.3, .3, n=6, curve=8)


# ------------------------------------------------------------------ and from outside
def portal(k):
    """on the square: a round door of glass between two columns, an owl of light over it"""
    k.on('archdoor', (-8.78, 0, -18.8), 'x'); r, v = 1.0, 1.14
    k.box(0, 1.75, .05, 3.4, 3.5, .24, rgb('5f5478'), .8, .05); k.box(0, 3.56, .16, 3.8, .2, .5, tint(STONE, 1.05), .6, .04); k.box(0, .05, .45, 2.9, .12, .95, tint(STONE, .9), .7, .04)
    for s in (-1, 1):
        k.turn((s * 1.42, .1, .34), [(.24, 0), (.24, .1), (.17, .16), (.155, 1.6), (.16, 2.9), (.23, 3.04), (.25, 3.18), (.25, 3.36), (0, 3.36)], tint(STONE, 1.15), .5, n=24); lantern(k, s * 1.42, 2.3, .68, .14, rgb('bfeaff')); k.glow(s * 1.42, .32, .53, .2, .025, .03, CYAN, 1.4); plantpot(k, s * 1.95, 0, .5, 1.3, TEAL)
    k.turn((0, v, .16), [(r, .03), (r + .1, .08), (r + .18, .05), (r + .2, 0)], BRASS, .3, n=48, axis=2); k.turn((0, v, .2), [(r + .06, 0), (r + .09, .03), (r + .12, 0)], WHITE, 1, 'home', (1.9, .2), 44, 2)
    k.turn((0, v, .18), [(r, 0), (0, .001)], rgb('5fc0d8'), 1, 'glow', (.42, .1), 44, 2); k.turn((0, v, .2), [(r, 0), (0, .001)], CYAN * .6, .1, 'glass', n=44, axis=2)
    for a in range(4): q = a / 4 * math.pi + .39; k.tube([(-r * math.cos(q), v - r * math.sin(q), .2), (r * math.cos(q), v + r * math.sin(q), .2)], .022, BRASS, .3, n=6)
    k.ball((0, v, .21), .16, BRASS, .3, n=16, squash=1); k.turn((0, v, .2), [(.5, 0), (.52, .02), (.54, 0)], BRASS, .3, n=36, axis=2)
    for i in range(5): plantpot(k, -1.3 + i * .65, 3.66, .2, .75, RUST)


# ------------------------------------------------------------------ and who lives in it with Miss Pane
def inkling(k):
    """the last drop of a pen: dark, soft and shiny, with a paper boat for a hat"""
    k.on('inkling'); ink, blue = rgb('20264e'), rgb('3f56a8')
    k.turn((0, 0, 0), [(0, .07), (.17, .075), (.27, .13), (.315, .25), (.305, .38), (.25, .52), (.185, .64), (.15, .74), (.1, .82), (0, .85)], ink, .1, n=40)
    k.turn((0, 0, 0), [(.301, .15), (.318, .25), (.309, .36)], blue, .1, n=40); k.soft((-.14, .6, .17), (.07, .14, .04), rgb('bfd0ff'), 1, 2, 'glow', (.9, 0), 12)        # what shines on it
    for s, w in ((-1, .09), (1, .065)): k.soft((s * .13, .045, .05), (w * 2, .09, .26), ink, .12, 2.2, n=16)                                                      # the left foot is a little thin
    for s in (-1, 1):
        k.tube([(s * .27, .42, .02), (s * .36, .36, .08), (s * .37, .27, .16)], [.045, .038, .042], ink, .12, n=9, curve=8)
        k.soft((s * .095, .45, .255), (.115, .15, .07), rgb('fff8ea'), .25, 2.1, n=18); k.soft((s * .088, .44, .292), (.06, .085, .03), ink, .1, 2.1, n=14); k.box(s * .088 - .016, .468, .31, .02, .02, .006, WHITE, 1, 0, 'glow', (1.6, 0)); k.soft((s * .175, .36, .235), (.07, .04, .03), rgb('ff8ab0'), .8, 2.2, n=10)
    k.tube([(-.035, .345, .292), (0, .328, .298), (.035, .345, .292)], .0075, rgb('fff8ea'), .6, n=6, curve=8)
    # the boat: one sheet, folded; lines of writing are still on it
    paper = rgb('fff3df'); y = .76; hull = [(-.34, y + .15, 0), (-.2, y - .02, .13), (.2, y - .02, .13), (.34, y + .15, 0)]
    for s in (-1, 1):
        P = [(x, v, w * s) for x, v, w in hull]; n = np.array([0, -.35, s]); n /= np.linalg.norm(n); quad(k, P, n, paper, .9); quad(k, [np.array(p) - n * .006 for p in P], -n, tint(paper, .8), .9)
        k.put('wall', [(-.15, y + .05, .02 * s), (.15, y + .05, .02 * s), (0, y + .33, 0)], [(0, .1, s)] * 3, [(0, 0), (1, 0), (.5, 1)], np.append(tint(paper, .96), .9))
        for i in range(3): u = .2 - i * .03; quad(k, [(-u, y + .03 + i * .03, s * (.121 - i * .027)), (u * .6, y + .03 + i * .03, s * (.121 - i * .027)), (u * .6, y + .036 + i * .03, s * (.118 - i * .027)), (-u, y + .036 + i * .03, s * (.118 - i * .027))], n, blue, .7)
    k.turn((0, 0, 0), [(.16, .71), (.175, .725), (.16, .74)], rgb('ff6a8a'), .6, n=26)
    k.tube([(.37, .27, .16), (.38, .5, .2), (.33, .72, .2)], [.012, .012, .009], BRASS, .3, n=7); k.tube([(.33, .72, .2), (.3, .86, .2), (.36, 1.0, .19)], [.006, .035, .004], rgb('bfe8ff'), .8, n=6, curve=8)


def build():
    for n, f in (('archive', archive), ('inkling', inkling)): q = m.Kit(); f(q); q.save('neon_' + n)
