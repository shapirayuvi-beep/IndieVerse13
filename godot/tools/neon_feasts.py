"""What stands in the street on the days of a festival: the long table, the stand for letters without names, a box for the Great Unpacking. Built by make_neon.py feasts.  Where it stands: neon/neon_feast.gd"""
import math

import numpy as np

import make_neon as m
from make_neon import AMBER, CREAM, CYAN, DARK, LIME, NAVY, PINK, PLUM, RED, RUST, STEEL, TAU, TEAL, VIOLET, WHITE, lantern, plantpot, rgb, tint
from neon_home import COPPER, HONEY, OAK, SOFT, WOOD, boards, bulbs, cushion

TOP = .78
Z0, STEP = 2.2, .733                     # the first dish and how far to the next: neon_feast.gd knows it too
ORDER = ['astra', 'bix', 'clover', 'crease', 'crumb', 'ember', 'heron', 'inkling', 'juniper', 'oswin', 'pane', 'pixel', 'tock']
dish_at = lambda i: ((.17 if i % 2 else -.17), Z0 - i * STEP)


def plate(k, u, v, w, r, col=CREAM): k.turn((u, v, w), [(0, 0), (r * .55, 0), (r * .8, .012), (r, .03), (r * .99, .037), (r * .75, .02), (0, .014)], col, .3, n=26)
def bowl(k, u, v, w, r, h, col): k.turn((u, v, w), [(0, 0), (r * .5, 0), (r * .55, .02), (r * .85, h * .55), (r, h), (r * .96, h + .008), (r * .82, h * .6), (0, h * .55)], col, .3, n=26)


def table(k):
    q = m.R = np.random.default_rng(81); k.on('feasttable', (0, 0, 0)); a, b = 3.0, -7.4
    for i in range(7):                                                                           # seven planks that do not quite end together
        x = -.45 + i * .15; z1, z0 = a + q.uniform(-.06, .05), b + q.uniform(-.05, .06); z = z0
        while z < z1 - .1: e = min(z1, z + q.uniform(2.2, 3.4)); k.box(x, TOP - .025, (z + e) / 2, .144, .05, e - z - .01, tint([HONEY, OAK, rgb('9a5f52')][int(q.integers(3))], q.uniform(.85, 1.25)), .5, .012); z = e
    for z in np.linspace(a - .5, b + .5, 6):
        for s in (-1, 1): k.tube([(s * .34, TOP - .04, z), (s * .42, .4, z), (s * .36, 0, z)], [.045, .03, .04], WOOD, .6, n=10, curve=8)
        k.box(0, .62, z, .78, .07, .07, WOOD, .6, .015)
    k.soft((0, TOP + .004, (a + b) / 2), (.46, .016, a - b - .3), rgb('7a3f6e'), .98, 7, n=40)     # a runner with a line of light sewn into it
    for s in (-1, 1): k.glow(s * .19, TOP + .012, (a + b) / 2, .012, .004, a - b - .5, PINK if s < 0 else CYAN, 1.1)
    for s in (-1, 1):
        for z0, z1 in ((3.0, .45), (.3, -2.2), (-2.35, -4.8), (-4.95, -7.4)):
            k.box(s * 1.0, .435, (z0 + z1) / 2, .32, .06, z0 - z1, tint(OAK, q.uniform(.8, 1.1)), .6, .015); k.soft((s * 1.0, .472, (z0 + z1) / 2), (.3, .05, z0 - z1 - .12), SOFT[int(q.integers(7))], .97, 5, n=30, wave=.004)
            for z in (z0 - .3, z1 + .3): k.box(s * 1.0, .2, z, .24, .42, .07, WOOD, .6, .015)
    for i in range(16):                                                                          # a place for each: plate, cup, napkin
        s = -1 if i % 2 == 0 else 1; z = 2.2 - (i // 2) * 1.257; c = SOFT[i % 7]; plate(k, s * .36, TOP, z, .1, tint(c, 1.1)); k.turn((s * .33, TOP, z - .2), [(.02, 0), (.034, .01), (.04, .075), (.036, .077), (.03, .02), (0, .018)], [CYAN, AMBER, PINK, LIME][i % 4] * .8, .2, n=14); k.box(s * .38, TOP + .008, z + .16, .09, .014, .09, CREAM, .95, .005)
        k.tube([(s * .41, TOP + .006, z + .13), (s * .3, TOP + .006, z + .14)], .005, STEEL, .2, n=5)
    for i in range(12):                                                                          # lights between the dishes
        x, z = -dish_at(i)[0] * .75, dish_at(i)[1] - STEP / 2
        if i % 2: k.turn((x, TOP, z), [(.05, 0), (.05, .012), (.018, .02), (.018, .05), (.03, .055), (0, .06)], COPPER, .3, n=14); k.tube([(x, TOP + .055, z), (x, TOP + .2, z)], .014, CREAM, .6, n=8); k.soft((x, TOP + .235, z), (.03, .06, .03), AMBER, 1, 2, 'glow', (2.6, i * .17), 10)
        else: k.turn((x, TOP, z), [(0, 0), (.045, 0), (.06, .05), (.045, .1), (.035, .12), (0, .12)], TEAL * 1.3, .25, n=14); [k.tube([(x, TOP + .1, z), (x + .05 * math.cos(t), TOP + .2, z + .05 * math.sin(t)), (x + .09 * math.cos(t), TOP + .25 + .03 * math.sin(t * 3), z + .09 * math.sin(t))], .004, rgb('4fae7a'), .7, n=4, curve=5) for t in np.arange(0, 6, 1.1)]; [k.ball((x + .09 * math.cos(t), TOP + .26 + .03 * math.sin(t * 3), z + .09 * math.sin(t)), .022, [PINK, AMBER, rgb('ff8a8a')][int(t) % 3], .8, n=7) for t in np.arange(0, 6, 1.1)]
    for i, who in enumerate(ORDER): u, w = dish_at(i); DISHES[who](k, u, TOP + .01, w)
    for i, (z, z2) in enumerate(((2.9, .2), (.2, -2.4), (-2.4, -5.0), (-5.0, -7.5))):                # lights that cross the street over it
        s = 1 if i % 2 else -1; bulbs(k, [(s * 2.3, 3.45, z), (-s * 2.3, 3.45, z2)], 11, .2); lantern(k, 0, 2.85, (z + z2) / 2, .15, [rgb('ffb060'), rgb('ff8a9a'), rgb('ffd080'), rgb('ff9a5a')][i])


def astra(k, u, v, w):
    plate(k, u, v, w, .17, rgb('3f9a9c'))
    for i in range(7): a = i / 6 * TAU; r = 0 if i == 6 else .095; k.soft((u + r * math.cos(a), v + .045, w + r * math.sin(a)), (.075, .06, .06), rgb('f6e6c8'), .6, 2.2, n=12); k.tube([(u + r * math.cos(a) - .028, v + .07, w + r * math.sin(a)), (u + r * math.cos(a) + .028, v + .07, w + r * math.sin(a))], .007, rgb('e8cfa0'), .7, n=5)
def bix(k, u, v, w): plate(k, u, v, w, .15); k.turn((u, v, w), [(.12, .02), (.125, .06), (.1, .12), (.105, .13), (.07, .17), (.02, .185), (0, .185)], rgb('8fff9a'), 1, 'glow', (.62, .2), 24); k.ball((u, v + .205, w), .024, RED, .3, n=10)
def clover(k, u, v, w):
    k.box(u, v + .012, w, .34, .022, .2, WOOD, .6, .01)
    for i in range(5): z = w - .07 + i * .035; k.tube([(u - .12, v + .045 + .012 * (i % 2), z), (u + .09, v + .04, z + .01)], [.022, .006], rgb('ff8a2a'), 1, 'glow', (1.15, i * .2), 8); k.tube([(u - .12, v + .05, z), (u - .17, v + .07, z + .01)], [.01, .004], rgb('5fae5a'), .7, n=5)
def crease(k, u, v, w):
    plate(k, u, v, w, .17, rgb('5a74c8')); [k.soft((u - .03, v + .03 + i * .018, w), (.2, .018, .19), rgb('e8b86a') * (1 - .07 * (i % 2)), .8, 2.6, n=18) for i in range(5)]
    for s in (-1, 1): k.put('wall', [(u + .09, v + .03, w - .07), (u + .09, v + .03, w + .07), (u + .09 + s * .045, v + .13, w)], [(s, .4, 0)] * 3, [(0, 0), (1, 0), (.5, 1)], np.append(rgb('f0cf8a'), .8)); k.put('wall', [(u + .09, v + .03, w - .07), (u + .09, v + .03, w + .07), (u + .09 + s * .045, v + .13, w)], [(-s, -.4, 0)] * 3, [(0, 0), (1, 0), (.5, 1)], np.append(rgb('f0cf8a'), .8))
def crumb(k, u, v, w):
    k.tube([(-.3, v + .05, w + .1), (-.1, v + .06, w - .02), (.12, v + .06, w + .05), (.32, v + .05, w - .09)], [.03, .055, .058, .055, .03], rgb('c98a45'), .85, n=12, curve=16)
    for i in range(7): x = -.22 + i * .075; z = w + np.interp(x, [-.3, -.1, .12, .32], [.1, -.02, .05, -.09]); k.tube([(x - .02, v + .108, z - .03), (x + .02, v + .112, z + .03)], .007, rgb('f4dca8'), .95, n=5)
def ember(k, u, v, w):
    bowl(k, u, v, w, .17, .08, COPPER); [(k.ball((u + r * math.cos(a), v + .1 + h, w + r * math.sin(a)), .052, rgb('c8453a'), .35, n=12, squash=.9), k.tube([(u + r * math.cos(a), v + .14 + h, w + r * math.sin(a)), (u + r * math.cos(a) + .01, v + .17 + h, w + r * math.sin(a))], .005, WOOD, n=5)) for r, a, h in ((.085, 0, 0), (.085, TAU / 3, 0), (.085, 2 * TAU / 3, 0), (0, 0, .06))]; k.turn((u, v + .05, w), [(.1, 0), (0, .001)], AMBER, 1, 'glow', (1.4, .1), 18)
def heron(k, u, v, w):
    k.turn((u, v, w), [(0, 0), (.13, 0), (.15, .03), (.15, .14), (.158, .145), (.158, .155), (.14, .155), (.138, .12), (0, .12)], rgb('ffb52e'), .25, n=28); k.turn((u, v + .125, w), [(.138, 0), (0, .001)], rgb('5f9a4a'), .3, n=24); [k.ball((u + .09 * math.cos(a), v + .13, w + .09 * math.sin(a)), .016, c, .6, n=7) for a, c in ((.4, RED), (1.9, AMBER), (3.3, CREAM), (4.8, RED))]
    k.tube([(u + .04, v + .13, w), (u + .15, v + .25, w + .05), (u + .2, v + .3, w + .07)], .009, STEEL, .2, n=6, curve=8); [k.tube([(u + s * .155, v + .1, w - .03), (u + s * .19, v + .1, w), (u + s * .155, v + .1, w + .03)], .009, NAVY, .4, n=6, curve=8) for s in (-1, 1)]
def inkling(k, u, v, w):
    plate(k, u, v, w, .17); k.soft((u - .06, v + .05, w), (.13, .09, .15), rgb('1c1e38'), .8, 2, n=16, wave=.005); k.soft((u + .065, v + .05, w), (.13, .09, .15), rgb('fff8ea'), .9, 2, n=16, wave=.005); [k.ball((u + .065 + dx, v + .085, w + .045), .009, rgb('1c1e38'), .5, n=6) for dx in (-.02, .02)]
def juniper(k, u, v, w): bowl(k, u, v, w, .16, .1, rgb('e6d6bc')); k.turn((u, v + .085, w), [(.145, 0), (0, .001)], rgb('e8a050'), 1, 'glow', (.55, .3), 22); [k.soft((u + .07 * math.cos(a), v + .092, w + .07 * math.sin(a)), (.06, .012, .035), rgb('f6ecb8'), .6, 2, n=10) for a in (.5, 2.4, 4.2)]; k.tube([(u + .05, v + .09, w), (u + .17, v + .17, w - .03)], .009, WOOD, .6, n=6)
def oswin(k, u, v, w):
    plate(k, u, v, w, .18, rgb('a58abf')); n = 12
    P = [(u + .15 * math.cos(i / n * math.pi), w - .15 * math.sin(i / n * math.pi)) for i in range(n + 1)]
    for (x0, z0), (x1, z1) in zip(P, P[1:]): k.put('wall', [(u, v + .075, w), (x0, v + .07, z0), (x1, v + .07, z1)], [(0, 1, 0)] * 3, [(0, 0), (1, 0), (1, 1)], np.append(rgb('a83a5a'), .35))
    k.box(u, v + .045, w, .3, .06, .01, rgb('c84a6a'), .4, .002); k.tube([(x, v + .07, z) for x, z in P], .021, rgb('d99a50'), .85, n=8); k.tube([(x, v + .035, z) for x, z in P], .03, rgb('c98a45'), .85, n=8)
    for t in (-.07, .02, .1): k.tube([(u + t, v + .08, w - .01), (u + t * .6, v + .082, w - .13)], .009, rgb('e6b46a'), .85, n=5)
def pane(k, u, v, w):
    bowl(k, u, v, w, .16, .09, rgb('5fa8b8')); q = np.random.default_rng(4)
    for i in range(16): a = q.uniform(0, TAU); k.tube([(u + .1 * math.cos(a + t) * (1 - .2 * t), v + .08 + .035 * math.sin(3 * t + i), w + .1 * math.sin(a + t) * (1 - .2 * t)) for t in np.linspace(0, 2.4, 7)], .006, rgb('dff8ff'), 1, 'glow', (.5, i * .1), 5, curve=12)
def pixel(k, u, v, w):
    k.box(u, v + .012, w, .3, .022, .3, WOOD, .6, .01); s = .036
    for h, n in ((0, 6), (1, 4), (2, 2)):
        for i in range(n):
            for j in range(n): k.box(u + (i - (n - 1) / 2) * s * 1.12, v + .042 + h * s, w + (j - (n - 1) / 2) * s * 1.12, s, s, s, tint(rgb('f0c05a'), .8 + .3 * ((i * 3 + j + h) % 3) / 2), .75, .004)
def tock(k, u, v, w):
    plate(k, u, v, w, .17, rgb('c9a05a'))
    for x, z, y in ((-.07, -.05, .02), (.07, -.05, .02), (0, .07, .02), (0, -.01, .05)):
        k.turn((u + x, v + y, w + z), [(0, 0), (.05, 0), (.052, .022), (.018, .024), (.016, .012), (0, .012)], rgb('b8763a'), .85, n=16); [k.box(u + x + .055 * math.cos(a), v + y + .011, w + z + .055 * math.sin(a), .02, .021, .02, rgb('b8763a'), .85, .003) for a in np.arange(8) / 8 * TAU]
DISHES = dict(astra=astra, bix=bix, clover=clover, crease=crease, crumb=crumb, ember=ember, heron=heron, inkling=inkling, juniper=juniper, oswin=oswin, pane=pane, pixel=pixel, tock=tock)


def envelope(k, c, turn, s, col, glow=.9):
    """a letter on its cord: a bright sheet with a folded flap"""
    M, o = k.M.copy(), k.o.copy(); k.o = o + M @ np.array(c); a, b = math.cos(turn), math.sin(turn); k.M = M @ np.array([[a, 0, b], [0, 1, 0], [-b, 0, a]])
    k.box(0, -.07 * s, 0, .2 * s, .13 * s, .012, col, 1, 0, 'glow', (glow, c[0] * .3))
    for w in (-1, 1): k.put('wall', [(-.1 * s, -.008, w * .008), (.1 * s, -.008, w * .008), (0, -.085 * s, w * .009)], [(0, 0, w)] * 3, [(0, 0), (1, 0), (.5, 1)], np.append(tint(col, .55), .8))
    k.box(0, -.078 * s, .012, .03 * s, .03 * s, .006, RED, 1, 0, 'glow', (1.3, 0)); k.M, k.o = M, o
def letters(k):
    """a stand with a lid like a letter box, and cords full of letters that run from it over the square"""
    q = m.R = np.random.default_rng(83); k.on('feastletters', (0, 0, 0)); red = rgb('b8404c')
    k.soft((0, .03, .2), (2.3, .04, 1.9), rgb('5a3f74'), .98, 6, n=34)
    k.box(0, .45, 0, 1.5, .86, .6, tint(red, .75), .6, .05); boards(k, -.72, .72, .1, .82, .305, red, .16); k.box(0, .9, .04, 1.66, .07, .78, HONEY, .45, .02); k.glow(0, .845, .41, 1.5, .025, .02, AMBER, 1.5)
    k.turn((0, .5, .33), [(.17, 0), (.19, .02), (.17, .03), (0, .03)], CREAM, .6, n=28, axis=2); k.put('wall', [(-.1, .55, .368), (.1, .55, .368), (0, .46, .369)], [(0, 0, 1)] * 3, [(0, 0), (1, 0), (.5, 1)], np.append(red, .6))
    for s in (-1, 1): k.tube([(s * .74, .9, -.2), (s * .74, 2.3, -.2)], .035, WOOD, .6, n=10)
    k.on('feastletters', (0, 2.28, -.2)); A = np.linspace(0, math.pi, 15)                          # the lid: half a barrel, like a letter box
    for i in range(14):
        a0, a1 = A[i], A[i + 1]; P = [(-.95, .36 * math.sin(a0), .52 * math.cos(a0)), (.95, .36 * math.sin(a0), .52 * math.cos(a0)), (.95, .36 * math.sin(a1), .52 * math.cos(a1)), (-.95, .36 * math.sin(a1), .52 * math.cos(a1))]; am = (a0 + a1) / 2; N = (0, math.sin(am), math.cos(am))
        for s, d in ((1, .02), (-1, 0)): k.put('wall', [np.array(P[t]) + np.array(N) * d for t in (0, 1, 2, 0, 2, 3)], [np.array(N) * s] * 6, [(P[t][0], a0) for t in (0, 1, 2, 0, 2, 3)], np.append(red * (1.0 if i % 2 else .82), .6))
    for s in (-1, 1): k.tube([(s * .95, .36 * math.sin(a), .52 * math.cos(a)) for a in A], .025, HONEY, .4, n=7); k.box(s * .95, 0, 0, .04, .04, 1.04, HONEY, .4, .01)
    k.glow(0, .0, .52, 1.8, .03, .03, PINK, 1.6)
    k.on('feastletters', (0, 0, 0))
    for i, x in enumerate((-.5, -.3, -.12)): k.box(x, .945 + i * .006, .02 + i * .02, .2, .012, .15, CREAM * (.9 + .05 * i), .9, .003)
    k.turn((.32, .935, .1), [(0, 0), (.05, 0), (.055, .05), (.03, .07), (.03, .08), (0, .08)], NAVY * 1.6, .15, n=16); k.tube([(.33, 1.0, .1), (.38, 1.2, .05), (.46, 1.32, .0)], [.004, .018, .004], rgb('ffe6f0'), .7, n=6, curve=10); lantern(k, .58, 1.12, -.02, .1, rgb('ffb060'))
    for (to, n) in (((-3.3, 3.5, -2.45), 6), ((3.0, 3.7, -2.5), 7), ((-1.9, 3.6, 3.2), 6), ((4.2, 3.9, 2.4), 8)):
        a, b = np.array((0, 2.62, -.2)), np.array(to, float); at = lambda t: a * (1 - t) + b * t - np.array([0, .5 * 4 * t * (1 - t) * .5, 0]); k.tube([at(t) for t in np.linspace(0, 1, 14)], .008, DARK, n=4); w = math.atan2(-(b - a)[2], (b - a)[0])
        for i in range(n): envelope(k, at((i + 1) / (n + .6)), w + q.uniform(-.3, .3), q.uniform(1.0, 1.35), [rgb('fff0d0'), rgb('ffd0e0'), rgb('c8f0ff'), rgb('e8d8ff')][int(q.integers(4))])


def box(k):
    """an open box with folded lids; what it holds is put on top by neon_feast.gd"""
    m.R = np.random.default_rng(85); k.on('feastbox', (0, 0, 0)); card = rgb('b98a5c'); s = .98
    k.box(0, .02, 0, s + .5, .03, s + .5, rgb('3f5a86'), .97, .01)
    for a, b, su, sw in ((0, s / 2, s, .03), (0, -s / 2, s, .03), (s / 2, 0, .03, s), (-s / 2, 0, .03, s)): k.box(a, .22, b, su, .38, sw, tint(card, m.R.uniform(.9, 1.1)), .95, .006)
    k.box(0, .37, 0, s - .05, .03, s - .05, tint(card, .7), .95)
    for (x, z, n) in ((0, s / 2, (0, .5, 1)), (s / 2, 0, (1, .5, 0)), (-s / 2, 0, (-1, .5, 0))):        # the lids hang outwards
        t = np.array([1, 0, 0]) if x == 0 else np.array([0, 0, 1]); d = np.array([n[0], -.9, n[2]]) * .22; p = np.array([x, .41, z]); P = [p - t * s / 2, p + t * s / 2, p + t * s / 2 + d, p - t * s / 2 + d]
        for g, e in ((1, .012), (-1, 0)): N = np.array([n[0], .9, n[2]]) * g; k.put('wall', [P[j] + N * e for j in (0, 1, 2, 0, 2, 3)], [N / np.linalg.norm(N)] * 6, [(P[j][0] + P[j][2], P[j][1]) for j in (0, 1, 2, 0, 2, 3)], np.append(tint(card, 1.1), .95))
    k.box(0, .24, s / 2 + .018, .3, .16, .006, CREAM, .9); k.box(0, .24, s / 2 + .023, .07, .07, .004, PINK, 1, 0, 'glow', (1.2, 0))
    for i in range(18): a = m.R.uniform(0, TAU); r = m.R.uniform(.36, .46); k.soft((r * math.cos(a), .4, r * math.sin(a)), (.12, .07, .1), tint(rgb('fff0dc'), m.R.uniform(.8, 1.05)), .98, 2, n=8)


def build():
    for n, f in (('table', table), ('letters', letters), ('box', box)): q = m.Kit(); f(q); q.save('neon_feast_' + n)
