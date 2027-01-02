"""What one can set up at home: one piece after the other, each in its own corner of one file (neon_furniture.glb, a piece is all meshes whose name begins with its id).
A piece stands on v = 0 in the middle of its ground and looks along +w. What is painted 'dye' takes the colour the player chooses. Sizes stand in data/neon/furniture.json."""
import math

import numpy as np

import make_neon as m
from make_neon import AMBER, BLUE, CREAM, CYAN, DARK, LIME, NAVY, PINK, PLUM, RED, RUST, STEEL, TAU, TEAL, VIOLET, WHITE, dots, plantpot, rgb, tint
from neon_home import COPPER, HONEY, OAK, SOFT, WOOD, bulbs, cushion, lit, quad

PALE = rgb('e2e2e2'); D = dict(mat='dye')                                                          # the dye lies over a pale ground


def furniture(k):
    m.R = np.random.default_rng(83)
    for f in PIECES: k.on(f.__name__); f(k)


def legs(k, x, z, h, r=.022, col=OAK, lean=.0):
    for a in (-1, 1):
        for c in (-1, 1): k.tube([(a * (x + lean), 0, c * (z + lean)), (a * x, h, c * z)], [r * .7, r], col, .5, n=8)
def armchair(k):
    k.soft((0, .36, .04), (.74, .26, .76), PALE, .96, 4.5, n=30, wave=.004, **D); k.soft((0, .7, -.32), (.86, .84, .28), PALE * .95, .96, 3.6, n=30, wave=.004, **D)
    for s in (-1, 1): k.soft((s * .42, .47, .03), (.22, .38, .8), PALE * .97, .96, 3.4, n=26, wave=.004, **D)
    legs(k, .3, .28, .26, .032); cushion(k, .02, .64, -.12, .4, CREAM)
def sofa(k):
    k.soft((0, .3, .03), (1.9, .26, .8), PALE * .9, .96, 7, n=40, wave=.004, **D)
    for s in (-1, 1): k.soft((s * .43, .46, .06), (.86, .2, .7), PALE, .96, 4.5, n=30, wave=.005, **D); k.soft((s * .43, .76, -.28), (.88, .58, .26), PALE * .97, .96, 3.8, n=30, wave=.005, **D); k.soft((s * .95, .46, .02), (.22, .5, .84), PALE * .95, .96, 3.4, n=26, wave=.004, **D)
    legs(k, .8, .28, .2, .03); cushion(k, -.66, .72, -.02, .4, CREAM); cushion(k, .62, .71, -.04, .36, AMBER * .95); k.soft((.3, .575, .1), (.5, .04, .74), rgb('e8d8c0'), .98, 5, n=30, wave=.012)
def beanbag(k):
    k.turn((0, 0, .02), [(.3, 0), (.42, .05), (.47, .15), (.45, .26), (.37, .36), (.2, .41), (0, .4)], PALE, .97, n=36, **D); k.turn((0, .2, -.14), [(.36, 0), (.37, .12), (.31, .28), (.2, .42), (.09, .52), (.05, .56), (.06, .6), (0, .61)], PALE * .97, .97, n=32, **D)
    for i in range(8): a = i * TAU / 8 + .2; k.tube([(math.cos(a) * .40, .05, .02 + math.sin(a) * .40), (math.cos(a) * .475, .15, .02 + math.sin(a) * .475), (math.cos(a) * .455, .26, .02 + math.sin(a) * .455)], .006, CREAM, .9, n=5)
def stool(k):
    legs(k, .15, .15, .44, .022, OAK, .05); k.turn((0, .2, 0), [(.17, -.01), (.18, 0), (.17, .01)], COPPER, .3, n=24); k.soft((0, .48, 0), (.42, .13, .42), PALE, .95, 3.2, n=26, wave=.003, **D)
def bench(k):
    for s in (-1, 1): k.tube([(s * .62, 0, .24), (s * .6, .42, .2), (s * .6, .44, -.2), (s * .62, .95, -.3)], .028, STEEL * .8, .35, n=8); k.tube([(s * .62, 0, -.26), (s * .6, .44, -.18)], .028, STEEL * .8, .35, n=8)
    for i in range(4): k.box(0, .46, .2 - i * .125, 1.44, .035, .11, PALE, .6, .01, **D)
    for i in range(3): k.box(0, .6 + i * .14, -.225 - i * .035, 1.44, .11, .03, PALE, .6, .01, **D)
    k.glow(0, .43, .265, 1.3, .015, .01, CYAN, 1.3)
def eggchair(k):
    k.turn((0, 0, -.1), [(.42, 0), (.43, .025), (.4, .05), (0, .05)], DARK, .5, n=30); k.tube([(0, .04, -.48), (0, 1.1, -.6), (0, 1.86, -.44), (0, 1.94, -.02), (0, 1.84, .05)], .03, COPPER, .3, n=10, curve=22); k.tube([(0, 1.86, .04), (0, 1.66, .02)], .01, DARK, .4, n=6)
    n = 26
    for i in range(n):                                                                          # a basket of thin canes, open in front
        a = -math.pi * .5 + math.pi * (.27 + 1.46 * (i + .5) / n) + math.pi * .0; P = []
        for t in np.linspace(.06, .97, 14): e = math.pi * t - math.pi / 2; c = math.cos(e) * .46; P.append((math.cos(a + math.pi) * c, .98 + math.sin(e) * .66, -math.sin(a + math.pi) * c * -1 * .9 + .02))
        k.tube(P, .009, PALE, .7, n=5, **D)
    for v, r in ((.55, .34), (.8, .445), (1.1, .452), (1.4, .35)): k.tube([(math.cos(a) * r, v, .02 + math.sin(a) * r * .9) for a in np.linspace(math.pi * .77, math.pi * 2.23, 26)], .012, PALE, .7, n=6, **D)
    k.soft((0, .52, .04), (.66, .2, .62), CREAM, .97, 3, n=28, wave=.004); k.soft((0, .86, -.24), (.56, .5, .18), CREAM, .97, 3, n=26, wave=.004); cushion(k, .12, .74, -.1, .32, AMBER * .95)
def lowtable(k):
    legs(k, .36, .2, .36, .024, OAK, .03); k.box(0, .375, 0, .96, .05, .58, PALE, .4, .022, **D); k.box(0, .17, 0, .7, .03, .4, OAK, .55, .01); k.box(.12, .2, 0, .26, .035, .2, RED * .8, .8, .005); k.box(.11, .235, .01, .24, .03, .19, TEAL, .8, .005)
def roundtable(k):
    k.turn((0, 0, 0), [(.26, 0), (.26, .03), (.05, .07), (.045, .62), (.12, .68), (0, .68)], OAK, .5, n=26); k.turn((0, 0, 0), [(.42, .68), (.46, .69), (.47, .715), (.46, .735), (0, .74)], PALE, .35, n=40, **D); lit(k, 0, .69, 0, .0, .0, .0); k.turn((0, .71, 0), [(.472, -.01), (.482, 0), (.472, .01)], WHITE, 1, 'home', (1.2, .2), 36)
def desk(k):
    k.box(0, .74, 0, 1.3, .055, .62, PALE, .4, .02, **D); k.box(.44, .38, 0, .34, .66, .54, tint(OAK, .95), .6, .012); [k.box(-.58, .36, z, .05, .72, .05, OAK, .6, .01) for z in (-.25, .25)]
    for i in range(3): k.box(.44, .17 + i * .21, .275, .3, .18, .02, HONEY, .5, .008); k.ball((.44, .17 + i * .21, .295), .016, COPPER, .3, n=8)
    k.box(-.1, .775, .08, .3, .012, .22, CREAM, .9, 0); k.box(-.32, .79, -.08, .2, .04, .15, SOFT[1], .8, .006); k.turn((.16, .768, -.14), [(.035, 0), (.045, .02), (.045, .1), (.038, .1), (.034, .02), (0, .02)], COPPER, .3, n=14); [k.tube([(.16 + .01 * i, .79, -.14), (.15 + .03 * i, .96, -.15 + .02 * i)], .006, [RED, CYAN, AMBER][i], .5, n=5) for i in range(3)]
def bookcase(k):
    from neon_rooms import books
    for s in (-1, 1): k.box(s * .56, .9, 0, .045, 1.8, .34, PALE, .5, .01, **D)
    k.box(0, 1.8, 0, 1.2, .05, .38, PALE, .5, .015, **D); k.box(0, .9, -.155, 1.1, 1.76, .02, tint(OAK, .7), .7)
    for j in range(4): k.box(0, .07 + j * .44, 0, 1.1, .035, .32, PALE, .5, .008, **D); books(k, -.52, .52, .09 + j * .44, .0, .38)
def teatrolley(k):
    for s in (-1, 1):
        for c in (-1, 1): k.tube([(s * .36, .08, c * .2), (s * .36, .82, c * .2)], .016, COPPER, .25, n=8); k.turn((s * .36, .065, c * .2 - .015), [(.06, 0), (.065, .015), (.06, .03)], DARK, .5, n=16, axis=2)
    for v in (.24, .74): k.box(0, v, 0, .78, .03, .46, PALE, .4, .012, **D)
    k.tube([(.36, .82, -.2), (.46, .9, -.2), (.46, .9, .2), (.36, .82, .2)], .014, COPPER, .25, n=7)
    k.turn((-.15, .755, 0), [(.07, 0), (.11, .03), (.12, .08), (.08, .14), (.03, .16), (.03, .18), (0, .19)], rgb('7fc0b8'), .2, n=22); k.tube([(-.25, .82, 0), (-.31, .86, 0), (-.34, .92, 0)], [.022, .016, .011], rgb('7fc0b8'), .2, n=8, curve=7); k.tube([(-.05, .88, 0), (.0, .88, 0), (.0, .8, 0), (-.04, .79, 0)], .011, rgb('7fc0b8'), .2, n=6, curve=9)
    for i in range(3): k.turn((.14 + .1 * (i % 2), .755, -.12 + .11 * i), [(.03, 0), (.045, .03), (.05, .07), (.045, .07), (.03, .01), (0, .01)], [CREAM, PINK, CREAM][i], .25, n=14)
    k.turn((.0, .255, 0), [(.17, 0), (.18, .012), (0, .015)], CREAM, .3, n=24); k.turn((.0, .27, 0), [(.13, 0), (.135, .05), (.12, .07), (0, .075)], rgb('c98a5a'), .7, n=22); [k.ball((math.cos(a) * .08, .355, math.sin(a) * .08), .018, RED, .3, n=8) for a in np.arange(6) * TAU / 6]
# ---- lamps
def floorlamp(k):
    k.turn((0, 0, 0), [(.17, 0), (.17, .02), (.03, .04), (0, .04)], DARK, .4, n=24); k.tube([(0, .03, 0), (0, 1.3, 0)], .014, COPPER, .25, n=8); k.turn((0, 1.18, 0), [(.24, 0), (.14, .32), (.135, .32), (.235, 0)], PALE, .9, 'lampdye', (1.0, .1), 30)
    k.ball((0, 1.3, 0), .06, WHITE, 1, 'light', (1.9, 0), 12)
def lantern(k):
    k.turn((0, 0, 0), [(.15, 0), (.16, .02), (.14, .05), (0, .05)], WOOD, .5, n=20); k.turn((0, .05, 0), [(.11, 0), (.19, .09), (.2, .19), (.17, .29), (.1, .34)], PALE, .9, 'lampdye', (1.25, .3), 26); [k.turn((0, .05, 0), [(r + .004, v - .006), (r + .01, v), (r + .004, v + .006)], WOOD, .6, n=26) for r, v in ((.168, .06), (.198, .15), (.19, .24))]; k.turn((0, .39, 0), [(.1, 0), (.11, .02), (.04, .04), (0, .04)], WOOD, .5, n=20); k.tube([(-.07, .42, 0), (0, .52, 0), (.07, .42, 0)], .008, COPPER, .3, n=6, curve=10)
def lavalamp(k):
    k.turn((0, 0, 0), [(.11, 0), (.12, .02), (.07, .14), (.075, .16), (0, .16)], COPPER, .2, n=24); k.turn((0, .16, 0), [(.072, 0), (.1, .08), (.085, .2), (.055, .34)], PALE, .2, 'lampdye', (.8, .1), 24); k.turn((0, .5, 0), [(.055, 0), (.045, .07), (0, .08)], COPPER, .2, n=20)
    for x, v, r in ((.02, .25, .05), (-.02, .34, .035), (.012, .43, .026)): k.ball((x, v, .05), r, WHITE, 1, 'light', (1.8, v), 10, 1.2)
def starlamp(k):
    k.turn((0, 0, 0), [(.16, 0), (.16, .025), (.0, .03)], DARK, .5, n=22); k.tube([(0, .02, 0), (0, .5, 0)], .014, STEEL, .3, n=7); S = ['.....#.....', '.....#.....', '....###....', '###########', '.#########.', '..#######..', '..#######..', '.####.####.', '.##.....##.', '#.........#']
    for j, l in enumerate(S):
        for i, c in enumerate(l):
            if c == '#': k.box((i - 5) * .075, 1.16 - j * .075, 0, .066, .066, .07, PALE, .9, .01, 'lampdye', (1.35, ((i + j) % 5) * .2))
def mushroomlamp(k):
    for x, z, s in ((0, 0, 1.0), (.2, .09, .55), (-.17, .12, .42)):
        k.tube([(x, 0, z), (x + .012, .2 * s, z), (x, .38 * s, z)], [.055 * s, .04 * s, .05 * s], CREAM, .6, n=12, curve=8); k.turn((x, .34 * s, z), [(0, .0), (.21 * s, .0), (.25 * s, .035 * s), (.21 * s, .13 * s), (.1 * s, .2 * s), (0, .215 * s)], PALE, .8, 'lampdye', (1.15, x), 26)
        for i in range(6): a = i * 2.4; r = (.09 + .02 * (i % 4)) * s; k.ball((x + math.cos(a) * r, .34 * s + (.19 - r * r * 4.6 / s) * s, z + math.sin(a) * r), .024 * s, WHITE, 1, 'light', (1.9, .2), 8, .5)
def heartsign(k):
    k.box(0, .05, 0, .8, .1, .2, DARK, .5, .02); H = ['.##...##.', '####.####', '#########', '#########', '.#######.', '..#####..', '...###...', '....#....']
    for j, l in enumerate(H):
        for i, c in enumerate(l):
            if c == '#': k.box((i - 4) * .085, .86 - j * .085, 0, .074, .074, .05, PALE, .9, .012, 'lampdye', (1.35, (i % 3) * .3))
    [k.tube([(s * .2, .1, -.03), (s * .2, .5, -.03)], .01, STEEL, .3, n=6) for s in (-1, 1)]
def cloudlamp(k):
    k.turn((0, 0, 0), [(.19, 0), (.19, .02), (.02, .03), (0, .03)], OAK, .5, n=22); k.tube([(0, .02, 0), (.0, 1.1, 0)], .012, COPPER, .3, n=7)
    for x, y, z, r in ((0, 1.24, 0, .17), (.19, 1.2, .02, .13), (-.2, 1.19, .0, .14), (.08, 1.34, -.02, .13), (-.09, 1.33, .03, .12), (.0, 1.18, .1, .12), (.1, 1.19, -.09, .11)): k.ball((x, y, z), r, PALE, .9, 'lampdye', (.95, .1), 14)
    for i in range(5): x = -.2 + i * .1; k.tube([(x, 1.1, 0), (x, .98 - .05 * (i % 2), 0)], .003, STEEL, n=4); k.ball((x, .95 - .05 * (i % 2), 0), .02, CYAN, 1, 'light', (1.5, i * .2), 7, 1.4)
# ---- green
def bigplant(k):
    k.turn((0, 0, 0), [(.17, 0), (.2, .04), (.24, .34), (.26, .36), (.22, .37), (0, .34)], PALE, .6, n=26, **D); g = rgb('3f9a6a')
    for i in range(13):
        a = i * 2.4; h = .75 + .5 * ((i * 7) % 5) / 5; t = .2 + .24 * ((i * 3) % 4) / 4; e = np.array([math.cos(a) * t, h, math.sin(a) * t]); k.tube([(0, .33, 0), (e[0] * .35, h * .75, e[2] * .35), tuple(e)], .01, tint(g, .8), .6, n=5, curve=7)
        d = np.array([math.cos(a), -.25, math.sin(a)]); q = np.array([-math.sin(a), 0, math.cos(a)]); c = tint(g, m.R.uniform(.8, 1.35))
        for s in (-1, 1): P = [e, e + d * .1 + q * .09 * s + (0, .03, 0), e + d * .2 + q * .075 * s + (0, .0, 0), e + d * .32 - (0, .05, 0)]; n = (0, 1, 0); quad(k, P, n, c, .5); quad(k, P, (0, -1, 0), tint(c, .7), .6)
def pixeltree(k):
    k.turn((0, 0, 0), [(.16, 0), (.18, .03), (.21, .26), (.22, .28), (0, .27)], PALE, .6, n=24, **D); s = .075
    for j in range(9): k.box(.01 * (j % 2), .28 + j * s, 0, s, s, s, tint(rgb('7a4a5a'), m.R.uniform(.8, 1.2)), 1, 0, 'voxel', (.1, 0))
    for x in range(-5, 6):
        for y in range(-4, 5):
            for z in range(-5, 6):
                r = math.sqrt(x * x + (y * 1.15) ** 2 + z * z)
                if 2.9 < r < 4.7 and m.R.random() < .62: k.box(x * s, 1.18 + y * s, z * s, s * .94, s * .94, s * .94, tint([PINK, rgb('ff8ad0'), rgb('ffc0e4'), VIOLET][int(m.R.integers(4))], m.R.uniform(.7, 1.1)), 1, 0, 'voxel', (.55 if y > 0 else .3, 0))
def cactus(k):
    k.turn((0, 0, 0), [(.09, 0), (.11, .02), (.13, .13), (.14, .15), (0, .14)], PALE, .6, n=22, **D); g = rgb('5aae7a')
    for P, r in (([(0, .12, 0), (0, .3, 0), (0, .44, 0)], [.07, .085, .05]), ([(.06, .26, 0), (.15, .28, 0), (.16, .4, 0)], [.03, .04, .03]), ([(-.06, .22, 0), (-.13, .24, 0), (-.14, .33, 0)], [.028, .036, .026])): k.tube(P, r, g, .7, n=12, curve=10); k.ball(P[-1], r[-1] * 1.02, g, .7, n=10)
    k.soft((0, .5, 0), (.11, .07, .11), PINK, .8, 2.2, 'glow', (1.0, .2), 12); [k.ball((math.cos(a) * .075, .2 + .035 * (i % 6), math.sin(a) * .075), .007, CREAM, .8, n=5) for i, a in enumerate(np.arange(18) * 2.4)]
def flowerbox(k):
    k.box(0, .2, 0, .96, .4, .36, PALE, .65, .02, **D); k.box(0, .4, 0, .9, .03, .3, rgb('3a2622'), .95)
    for i in range(16):
        x, z = -.41 + (i % 8) * .117, -.07 + .14 * (i // 8); h = m.R.uniform(.2, .42); k.tube([(x, .4, z), (x + .02, .4 + h, z)], .007, rgb('4fae7a'), .6, n=5); c = [PINK, AMBER, CYAN, CREAM, VIOLET][i % 5]
        for j in range(5): a = j * TAU / 5; k.ball((x + .02 + math.cos(a) * .034, .41 + h, z + math.sin(a) * .034), .024, tint(c, .9), .7, 'glow', (.75, i * .1), 7, .6)
        k.ball((x + .02, .42 + h, z), .018, AMBER, .7, n=7)
    for i in range(14): x = m.R.uniform(-.42, .42); z = m.R.uniform(-.1, .12); k.tube([(x, .4, z), (x + .05, .52, z + .03), (x + .1, .53, z + .06)], [.005, .018, .002], tint(rgb('4fae7a'), m.R.uniform(.7, 1.3)), .6, n=5, curve=5)
def fern(k): plantpot(k, 0, 0, 0, 2.1, col=rgb('c8906a'), leaf=rgb('4fbe8a'))
# ---- machines and toys
def roundtv(k):
    legs(k, .17, .13, .32, .018, OAK, .09); k.soft((0, .62, 0), (.82, .64, .5), PALE, .4, 3.2, n=36, **D); k.turn((-.08, .64, .235), [(.24, .02), (.26, .03), (.285, 0)], tint(CREAM, .6), .4, n=32, axis=2); k.disc(-.08, .64, .258, .242, PINK, .44, mat='screen')
    for i in range(3): k.turn((.27, .74 - i * .1, .22), [(.03, .0), (.032, .03), (0, .035)], COPPER, .3, n=14, axis=2)
    for s in (-1, 1): k.tube([(0, .92, 0), (s * .2, 1.22, -.02)], .006, STEEL, .3, n=5); k.ball((s * .2, 1.22, -.02), .016, COPPER, .3, n=8)
def arcadebox(k):
    c = PALE
    for s in (-1, 1): P = [(s * .32, 0, -.36), (s * .32, 0, .34), (s * .32, .82, .34), (s * .32, 1.0, .12), (s * .32, 1.42, .0), (s * .32, 1.62, .2), (s * .32, 1.74, .2), (s * .32, 1.74, -.36)]; [quad(k, [P[0], P[i], P[i + 1], P[i + 1]], (s, 0, 0), c, .5, 'dye') for i in range(1, 7)]; [k.box(s * .32, (P[i][1] + P[i + 1][1]) / 2, (P[i][2] + P[i + 1][2]) / 2, .035, abs(P[i + 1][1] - P[i][1]) + .03, abs(P[i + 1][2] - P[i][2]) + .03, DARK, .4, .01) for i in (1, 5)]
    k.box(0, .42, .3, .62, .84, .05, tint(DARK, 1.3), .5, .01); quad(k, [(-.31, .84, .34), (.31, .84, .34), (.31, 1.0, .1), (-.31, 1.0, .1)], (0, .8, .6), DARK * 1.4, .4); quad(k, [(-.29, 1.03, .1), (.29, 1.03, .1), (.29, 1.42, -.01), (-.29, 1.42, -.01)], (0, .25, .95), CYAN, .7, 'screen', [(0, 0), (1, 0), (1, 1), (0, 1)])
    k.box(0, 1.67, .1, .62, .16, .2, PINK, 1, 0, 'glow', (1.1, .2)); k.box(0, 1.755, -.08, .66, .03, .58, c, .5, .01, **D); k.box(0, .9, -.34, .62, 1.7, .03, DARK, .6)
    k.tube([(-.14, .91, .22), (-.14, 1.0, .25)], .01, STEEL, .3, n=6); k.ball((-.14, 1.02, .255), .032, RED, .25, n=12); [k.turn((.04 + i * .085, .915 - .0, .225), [(.026, 0), (.024, .018), (0, .02)], [LIME, AMBER, CYAN][i], 1, 'glow', (1.2, i * .3), 12) for i in range(3)]
    [k.glow(s * .345, .9, .02, .006, 1.2, .02, CYAN, 1.3) for s in (-1, 1)]
def jukebox(k):
    k.box(0, .5, 0, .84, 1.0, .5, PALE, .4, .04, **D); k.turn((0, .98, -.24), [(.42, 0), (.42, .48), (0, .48)], PALE, .4, n=40, axis=2, **D)
    for r, c in ((.37, AMBER), (.31, PINK), (.25, CYAN)): k.tube([(-r, .3, .26), (-r, .98, .26), *[(-math.cos(a) * r, .98 + math.sin(a) * r, .26) for a in np.linspace(.15, math.pi - .15, 14)], (r, .98, .26), (r, .3, .26)], .018, c, 1, 'glow', (1.5, r), 8)
    k.turn((0, .96, .245), [(.2, 0), (.2, .012), (0, .014)], DARK, .25, n=30, axis=2); k.turn((0, .96, .258), [(.07, 0), (0, .002)], AMBER, .6, n=20, axis=2); [k.box(-.15 + i * .06, .62, .26, .045, .05, .02, [CREAM, RED, CREAM, CYAN, CREAM, AMBER][i], .4, .008) for i in range(6)]; k.box(0, .38, .255, .42, .26, .02, tint(COPPER, .6), .4, .01); [k.box(0, .29 + i * .045, .27, .4, .015, .01, COPPER, .25) for i in range(5)]; k.box(0, .04, 0, .9, .08, .54, DARK, .5, .02)
def fridge(k):
    k.box(0, .74, -.02, .66, 1.4, .58, PALE, .3, .09, **D); k.box(0, .96, .29, .6, .86, .05, PALE, .3, .03, **D); k.box(0, .31, .29, .6, .38, .05, PALE, .3, .03, **D); [k.tube([(-.23, v0, .33), (-.23, v0 + .02, .37), (-.23, v1 - .02, .37), (-.23, v1, .33)], .014, STEEL, .2, n=7) for v0, v1 in ((.8, 1.06), (.32, .46))]; legs(k, .25, .2, .06, .03, STEEL)
    for i, (x, y) in enumerate(((.1, 1.2), (.19, 1.07), (.02, .98), (.16, .86))): k.box(x, y, .32, .07, .09 if i % 2 else .07, .012, [PINK, AMBER, CYAN, CREAM][i], .8, .004)
    k.box(0, 1.36, .315, .2, .03, .01, COPPER, .3)
def gramophone(k):
    k.box(0, .09, 0, .42, .16, .4, PALE, .5, .02, **D); k.turn((-.02, .175, .02), [(.16, 0), (.16, .012), (0, .014)], DARK, .25, n=28); k.turn((-.02, .19, .02), [(.05, 0), (0, .001)], RED, .6, n=16); k.tube([(.16, .18, -.14), (.17, .34, -.17), (.1, .44, -.12)], .014, COPPER, .25, n=8, curve=8)
    M, o = k.M.copy(), k.o.copy(); d = np.array([-.35, .5, .79]); d /= np.linalg.norm(d); x = np.cross((0, 1, 0), d); x /= np.linalg.norm(x); k.o = o + M @ np.array([.1, .42, -.12]); k.M = M @ np.stack([x, np.cross(d, x), d], 1)
    k.turn((0, 0, 0), [(.02, 0), (.03, .1), (.06, .2), (.13, .29), (.23, .34)], COPPER, .22, n=26, axis=2); k.turn((0, 0, 0), [(.225, .335), (.125, .283), (.055, .19), (.0, .1)], tint(COPPER, .7), .3, n=26, axis=2); k.M, k.o = M, o
def aquarium(k):
    k.box(0, .3, 0, 1.0, .6, .42, PALE, .5, .02, **D); [k.box(s * .25, .3, .22, .46, .5, .02, tint(OAK, 1.1), .5, .01) for s in (-1, 1)]; k.box(0, .64, 0, 1.0, .06, .44, DARK, .4, .01); k.box(0, 1.16, 0, 1.0, .05, .44, DARK, .4, .01); lit(k, 0, 1.13, 0, .9, .01, .3, 1.0)
    k.box(0, .9, -.2, .96, .46, .01, rgb('1c6a8a'), .6, 0, 'glow', (.55, .1)); k.box(0, .9, .205, .97, .46, .01, CYAN * .5, .1, 0, 'glass'); [k.box(s * .485, .9, 0, .02, .46, .42, DARK, .4) for s in (-1, 1)]; k.soft((0, .69, 0), (.95, .1, .38), rgb('e0c08a'), .95, 4, n=26, wave=.006)
    for i in range(9): x = -.4 + i * .1; h = .12 + .04 * ((i * 5) % 4); k.tube([(x, .7, -.08), (x + .03, .7 + h * .6, -.08), (x - .01, .72 + h, -.07)], [.01, .014, .003], [LIME, PINK, TEAL * 1.6][i % 3], .7, 'glow', (.5, i * .1), 5, 7)
    for x, y, z, c, s in ((-.25, .95, .05, AMBER, 1), (.1, 1.02, .0, PINK, -1), (.28, .86, .08, CYAN, 1), (-.06, .84, .1, CREAM, -1)): k.soft((x, y, z), (.1, .06, .03), c, .5, 2.2, 'glow', (.9, x), 12); k.soft((x - s * .06, y, z), (.045, .06, .012), c, .5, 2, 'glow', (.9, x), 8); k.ball((x + s * .03, y + .008, z + .014), .008, DARK, .2, n=6)
def gumball(k):
    k.turn((0, 0, 0), [(.19, 0), (.2, .03), (.06, .07), (.05, .48), (.13, .53), (.16, .56), (.16, .72), (.13, .76), (0, .76)], PALE, .3, n=28, **D); k.turn((0, 1.17, 0), [(.12, 0), (.13, .02), (.05, .07), (.02, .1), (0, .1)], PALE, .3, n=24, **D); k.ball((0, .97, 0), .23, CYAN * .5, .1, 'glass', n=22)
    for i in range(70): a = i * 2.4; h = i / 70; r = math.sqrt(max(0, .2 ** 2 - (h * .26 - .13 + .02) ** 2)) * (.55 + .45 * ((i * 7) % 5) / 4); k.ball((math.cos(a) * r, .82 + h * .22, math.sin(a) * r), .03, [PINK, AMBER, CYAN, LIME, VIOLET, RED, CREAM][i % 7], .25, n=8)
    k.box(0, .64, .155, .12, .1, .03, STEEL, .25, .01); k.box(0, .65, .18, .07, .016, .02, COPPER, .25, .004); k.box(0, .55, .15, .1, .05, .05, DARK, .4, .01)
def globe(k):
    k.turn((0, 0, 0), [(.15, 0), (.15, .02), (.025, .05), (.02, .14), (0, .14)], OAK, .5, n=20); k.ball((0, .34, 0), .17, rgb('2f6f86'), .3, n=26); k.tube([(math.cos(t) * .2, .34 + math.sin(t) * .2, 0) for t in np.linspace(-1.8, 1.6, 16)], .01, COPPER, .3, n=7)
    for i in range(9): a, e = i * 2.4, .9 * math.sin(i * 1.7); k.soft((math.cos(a) * math.cos(e) * .166, .34 + math.sin(e) * .166, math.sin(a) * math.cos(e) * .166), (.09, .07, .09), [rgb('7fb87a'), rgb('e0b06a')][i % 2], .8, 2.2, n=9)
def piano(k):
    k.box(0, .58, -.12, 1.3, 1.1, .36, PALE, .3, .025, **D); k.box(0, 1.14, -.12, 1.36, .04, .42, PALE, .3, .015, **D); k.box(0, .66, .17, 1.3, .07, .28, PALE, .3, .015, **D); [k.box(s * .6, .33, .24, .07, .62, .07, PALE, .3, .015, **D) for s in (-1, 1)]
    for i in range(22): k.box(-.57 + i * .0545, .71, .2, .05, .03, .19, CREAM, .25, .004)
    for i in range(21):
        if i % 7 not in (2, 6): k.box(-.543 + i * .0545, .735, .16, .028, .03, .11, DARK, .3, .003)
    k.box(0, .9, .075, .5, .24, .015, HONEY, .5, .005); k.box(-.08, .92, .088, .17, .22, .006, CREAM, .9); k.box(.1, .92, .088, .17, .22, .006, CREAM, .9); [k.turn((s * .48, 1.16, -.1), [(.04, 0), (.045, .01), (.015, .03), (.015, .07), (0, .07)], COPPER, .25, n=14) or k.tube([(s * .48, 1.22, -.1), (s * .48, 1.36, -.1)], .018, CREAM, .7, n=8) or k.ball((s * .48, 1.39, -.1), .018, AMBER, 1, 'light', (2.2, .2), 8, 1.6) for s in (-1, 1)]; k.box(0, .04, .18, .2, .03, .06, COPPER, .3, .01)
def cattree(k):
    k.box(0, .035, 0, .66, .07, .6, PALE, .97, .03, **D); k.tube([(-.16, .05, -.1), (-.16, .95, -.1)], .055, rgb('d8b888'), .95, n=12); k.tube([(.18, .05, .08), (.18, .55, .08)], .055, rgb('d8b888'), .95, n=12)
    k.box(-.12, .97, -.08, .46, .06, .44, PALE, .97, .03, **D); k.soft((-.12, 1.02, -.08), (.44, .09, .42), CREAM, .97, 3, n=22, wave=.004); k.box(.18, .57, .08, .38, .06, .38, PALE, .97, .03, **D); k.soft((.18, .61, .08), (.34, .06, .34), CREAM, .97, 3, n=20, wave=.004); k.tube([(-.3, .95, .1), (-.31, .74, .12)], .004, DARK, n=4); k.ball((-.31, .71, .12), .04, PINK, .9, n=10)
def easel(k):
    for s in (-1, 1): k.tube([(s * .3, 0, .12), (s * .05, 1.5, -.1)], .018, OAK, .5, n=7)
    k.tube([(0, 0, -.38), (0, 1.35, -.1)], .018, OAK, .5, n=7); k.box(0, .62, .07, .66, .04, .08, OAK, .5, .01); M, o = k.M.copy(), k.o.copy(); a = -.14; k.o = o + M @ np.array([0, .98, .02]); k.M = M @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    k.box(0, 0, 0, .72, .62, .03, CREAM, .9, .006); S = .045
    for x in range(-7, 8):
        for y in range(-6, 7):
            hill = -2 + 2 * math.sin(x * .5); c = rgb('ffb04a') if (x - 3) ** 2 + (y - 3) ** 2 < 5 else (rgb('7a4aa8') if y < hill - 2 else (rgb('b05ac0') if y < hill else rgb('ff8ab0') if y < 2 else rgb('6a7ae0'))); k.box(x * S, y * S, .017, S * .96, S * .96, .004, tint(c, m.R.uniform(.85, 1.05)), .8)
    k.M, k.o = M, o; k.box(.2, .66, .1, .2, .015, .07, OAK, .6, .005)
def robotbed(k):
    k.turn((0, 0, 0), [(.26, 0), (.3, .04), (.31, .12), (.27, .14), (.22, .08), (0, .07)], PALE, .6, n=30, **D); k.soft((0, .1, 0), (.44, .1, .44), CREAM, .97, 2.5, n=24, wave=.005); k.soft((0, .24, 0), (.27, .25, .25), rgb('e9e4f2'), .3, 2.8, n=24); k.box(0, .25, .12, .19, .1, .02, DARK, .2, .02); [k.glow(s * .045, .25, .133, .05, .012, .006, CYAN, 1.5) for s in (-1, 1)]; k.tube([(0, .36, 0), (0, .44, 0)], .006, STEEL, .3, n=5); k.ball((0, .45, 0), .02, AMBER, 1, 'glow', (1.6, .3), 8)
def radio(k):
    k.soft((0, .15, 0), (.44, .3, .2), PALE, .4, 4.5, n=30, **D); k.turn((-.09, .15, .092), [(.085, 0), (.09, .012), (.078, .014), (0, .012)], tint(COPPER, .7), .4, n=24, axis=2); [k.box(-.09, .1 + i * .025, .108, .13, .007, .006, COPPER, .3) for i in range(5)]; k.box(.1, .18, .1, .14, .07, .01, AMBER, 1, 0, 'glow', (1.0, .2)); k.turn((.1, .09, .095), [(.028, 0), (.028, .02), (0, .022)], CREAM, .3, n=14, axis=2); k.tube([(.16, .28, -.03), (.24, .56, -.05)], .005, STEEL, .3, n=5); k.tube([(-.14, .29, 0), (-.12, .36, 0), (.1, .36, 0), (.12, .29, 0)], .01, COPPER, .3, n=7, curve=12)
# ---- on the floor
def rugof(k, rs, n=52):
    for i, (r, c, dye) in enumerate(rs): k.turn((0, .004 * i, 0), [(r, 0), (r - .012, .008), (0, .009)], c, .99, n=n, mat='dye' if dye else 'wall')
def roundrug(k): rugof(k, ((.98, CREAM, 0), (.9, PALE, 1), (.62, CREAM, 0), (.54, PALE * .8, 1), (.22, AMBER * .9, 0)))
def longrug(k):
    k.box(0, .006, 0, 1.96, .012, .96, CREAM, .99, .003); k.box(0, .009, 0, 1.84, .012, .84, PALE, .99, .003, **D)
    for i in range(7): M = .24 * (i - 3); [k.box(M + .0, .016, q, .17 - abs(j) * .05, .004, .045, [CREAM, AMBER * .9][i % 2], .99) for j, q in ((-2, -.1), (-1, -.05), (0, 0), (1, .05), (2, .1))]
    for s in (-1, 1): k.box(s * .8, .016, 0, .04, .004, .78, CREAM, .99); [k.tube([(s * .98, .008, -.45 + i * .06), (s * 1.04, .006, -.45 + i * .06)], .006, CREAM, .99, n=4) for i in range(16)]
def pixelrug(k):
    G = ['..####..', '.######.', '##.##.##', '########', '########', '########', '#.####.#', '...##...']; s = .2
    for j in range(9):
        for i in range(9): pass
    for j, l in enumerate(G):
        for i, c in enumerate(l): on_ = c == '#'; k.box((i - 3.5) * s, .008, (j - 3.5) * s, s * .97, .014, s * .97, PALE if on_ else NAVY * 1.3, .99, .003, mat='dye' if on_ else 'wall')
def floorcushion(k): k.soft((0, .1, 0), (.62, .2, .62), PALE, .97, 3.4, n=30, wave=.005, **D); k.ball((0, .195, 0), .022, CREAM, .8, n=9)
def blankettent(k):
    for s in (-1, 1): k.tube([(s * .72, 0, .5), (s * .03, 1.55, -.0)], .022, OAK, .5, n=7); k.tube([(s * .72, 0, -.6), (-s * .03, 1.55, -.0)], .022, OAK, .5, n=7)
    for s in (-1, 1): P = [(s * .73, .02, .5), (s * .73, .02, -.6), (s * .02, 1.5, -.02), (s * .02, 1.5, .02)]; quad(k, P, (s * .9, .4, 0), PALE, .97, 'dye'); quad(k, [(x * .99, y, z) for x, y, z in P], (-s * .9, -.4, 0), tint(PALE, .8), .97, 'dye')
    quad(k, [(-.73, .02, -.6), (.73, .02, -.6), (.02, 1.5, -.02), (-.02, 1.5, -.02)], (0, .4, .9), PALE * .8, .97, 'dye'); k.soft((0, .09, -.06), (1.2, .18, .96), CREAM, .97, 5, n=30, wave=.006); cushion(k, -.3, .32, -.3, .38, SOFT[2]); cushion(k, .26, .31, -.32, .36, SOFT[1]); bulbs(k, [(-.7, .14, .52), (0, 1.5, .03)], 6, -.0, .026); bulbs(k, [(.7, .14, .52), (0, 1.5, .03)], 6, -.0, .026)


# ---- what can grow in a bed on the roof: as wide as the bed, v = 0 on the earth
def _rows(n=5, m_=3, su=.38, sw=.24):
    for i in range(n):
        for j in range(m_): yield (i / (n - 1) * 2 - 1) * su + m.R.uniform(-.03, .03), (j / (m_ - 1) * 2 - 1) * sw + m.R.uniform(-.03, .03), i * m_ + j
def _leaf(k, x, z, a, h, out, c, r=.02): k.tube([(x, 0, z), (x + math.cos(a) * out * .5, h * .7, z + math.sin(a) * out * .5), (x + math.cos(a) * out, h, z + math.sin(a) * out)], [r * .5, r, r * .15], c, .6, n=5, curve=6)
G_ = rgb('4fae7a')
def bed_tulips(k):
    for x, z, i in _rows():
        h = m.R.uniform(.3, .42); k.tube([(x, 0, z), (x + .01, h, z)], .009, G_, .6, n=5); c = [PINK, AMBER, RED, CREAM, VIOLET][i % 5]; k.turn((x + .01, h - .01, z), [(.012, 0), (.045, .03), (.05, .07), (.032, .11), (.012, .105)], c, .5, 'glow', (.62, i * .1), 10)
        [_leaf(k, x, z, a + i, h * .7, .07, tint(G_, m.R.uniform(.7, 1.2))) for a in (0, 2.6)]
def bed_berries(k):
    for x, z, i in _rows(4, 3):
        for q in range(7): a = q * .9 + i; _leaf(k, x, z, a, m.R.uniform(.08, .16), .11, tint(G_, m.R.uniform(.7, 1.25)), .032)
        for q in range(3): a = q * 2.1 + i; k.soft((x + math.cos(a) * .1, .05, z + math.sin(a) * .1), (.055, .07, .055), RED, .3, 2.3, 'glow', (.6, q * .3), 9); k.turn((x + math.cos(a) * .1, .078, z + math.sin(a) * .1), [(.022, 0), (.0, .012)], G_, .6, n=6)
def bed_glowcaps(k):
    for x, z, i in _rows(5, 3): h = m.R.uniform(.08, .34); k.tube([(x, 0, z), (x + .01, h, z)], [.018, .013], CREAM, .6, n=7); k.turn((x + .01, h - .012, z), [(0, 0), (.055, 0), (.066, .012), (.05, .045), (.0, .062)], [CYAN, VIOLET, BLUE, CYAN][i % 4], .6, 'glow', (.95, i * .13), 14)
    for i in range(26): x, z = m.R.uniform(-.4, .4), m.R.uniform(-.27, .27); k.soft((x, .01, z), (.09, .04, .09), tint(TEAL, m.R.uniform(.7, 1.3)), .9, 2, n=7)
def bed_sunflowers(k):
    for x, z, i in _rows(4, 2, .34, .15):
        h = m.R.uniform(.55, .85); k.tube([(x, 0, z), (x, h * .6, z), (x + .01, h, z + .03)], .013, G_, .6, n=6, curve=6); [_leaf(k, x, z, a + i, h * .55, .15, tint(G_, m.R.uniform(.7, 1.2)), .035) for a in (0.3, 3.3)]
        for q in range(12): a = q * TAU / 12; k.soft((x + math.cos(a) * .075, h + math.sin(a) * .075, z + .045), (.065, .065, .016), AMBER, .6, 2.2, 'glow', (.72, i * .2), 7)
        k.ball((x, h, z + .05), .048, rgb('5a3626'), .9, n=12, squash=.9)
def bed_ferns(k):
    for x, z, i in _rows(4, 3, .34, .2):
        for q in range(8): _leaf(k, x, z, q * TAU / 8 + i, m.R.uniform(.14, .3), m.R.uniform(.12, .2), tint([G_, rgb('6ad0a0'), rgb('3f8f8a')][i % 3], m.R.uniform(.7, 1.3)), .026)
def bed_pixelroses(k):
    s = .035
    for x, z, i in _rows(4, 3, .34, .2):
        h = int(m.R.integers(5, 10)); [k.box(x + s * (q % 3 == 1) * .3, (q + .5) * s, z, s * .8, s, s * .8, tint(G_, m.R.uniform(.7, 1.1)), 1, 0, 'voxel', (.12, 0)) for q in range(h)]; k.box(x + s, h * s * .5, z, s * 1.6, s, s, G_, 1, 0, 'voxel', (.15, 0)); c = [PINK, rgb('ff5a7a'), CREAM][i % 3]
        for a in (-1, 0, 1):
            for b_ in (-1, 0, 1):
                for e in (0, 1, 2):
                    if abs(a) + abs(b_) + abs(e - 1) < 3: k.box(x + a * s, (h + e + .5) * s, z + b_ * s, s * .93, s * .93, s * .93, tint(c, m.R.uniform(.65, 1.1)), 1, 0, 'voxel', (.6, 0))


PIECES = [armchair, sofa, beanbag, stool, bench, eggchair, floorcushion, blankettent, lowtable, roundtable, desk, bookcase, teatrolley, floorlamp, lantern, lavalamp, starlamp, mushroomlamp, heartsign, cloudlamp, bigplant, pixeltree, cactus, flowerbox, fern, roundtv, arcadebox, jukebox, fridge, gramophone, aquarium, gumball, globe, piano, cattree, easel, robotbed, radio, roundrug, longrug, pixelrug,
          bed_tulips, bed_berries, bed_glowcaps, bed_sunflowers, bed_ferns, bed_pixelroses]
