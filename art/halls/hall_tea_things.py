"""What stands in the Kettle Tea House: market stalls, the tea bar, shelves with hundreds of tins, copper pots, herbs, the tiled stove, the great teapot fountain,
chairs of many makes, tables, planters, jars and the kettle. Fronts face -Y."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from rooms import *
reset(); made = []; R = random.Random(21)
oak = wood('toak', '#96683f', '#543521', '#c0905c', bump=.004).m; tim = wood('ttim', '#6b4730', '#33211a', '#94694a', bump=.006).m; grn = wood('tgreen', '#5a4030', '#2c1d15', '#8f7a5a', paint='#4c6b52', worn=.35, bump=.004).m; redp = wood('tred', '#5a4030', '#2c1d15', '#8f7a5a', paint='#9c4a34', worn=.35, bump=.004).m; bluep = wood('tblue', '#5a4030', '#2c1d15', '#8f7a5a', paint='#46647c', worn=.35, bump=.004).m; yel = wood('tyel', '#5a4030', '#2c1d15', '#8f7a5a', paint='#c49a4a', worn=.35, bump=.004).m
cop, br, fe = pal.copper, pal.brass, pal.iron; tl = tiles('stile', '#3f7470', '#d8c9a8', '#c98f3c', .3, 'XZ', .7).m; tls = tiles('stiles', '#3f7470', '#d8c9a8', '#c98f3c', .3, 'YZ', .7).m; tlb = tiles('btile', '#d9ccb0', '#a8543c', '#4d7a74', .235, 'XZ', .6).m; wall_ = stone('tstone', '#a08c74', '#6b5a48', '#c8b496', mossy=False, bump=.008).m; canvas = cloth('awn', '#d8cbb2', '#a8a090', bump=.003, stripes=7.0).m; cl = [cloth('c%d' % i, c, bump=.003).m for i, c in enumerate(('#9a4434', '#48685a', '#b98a3e', '#5b5a80'))]
leafm = flat('leaf', '#5b7a3c', .7).m; dry = flat('dry', '#8a8448', .8).m; lav = flat('lav', '#6e5a86', .8).m; rosy = flat('rosy', '#a2604a', .8).m; bun = flat('bun', '#b9793c', .6).m; straw = pal.rope; tinc = [flat('tin%d' % i, c, .4, .25).m for i, c in enumerate(('#8c3a30', '#3d5f58', '#b98f45', '#38496b', '#6b4a6a', '#c9bfa4', '#4f5f34'))]
def tin(x, y, z, k=1.0, sd=0):
    """a tea tin: round or square with a lid and a paper label"""
    m = tinc[sd % 7]; h = (.2 + .05 * (sd % 4)) * k; w = .075 * k
    P = [lathe([(w, 0), (w, h), (w * 1.06, h), (w * 1.06, h + .03), (w * .5, h + .045), (.0, h + .05)], m, at(x, y, z), sd, 12)] if sd % 3 else [slab((w * 1.8, w * 1.7, h), m, at(x, y, z + h / 2), sd, (0, 0, 0), .006, 0, segs=1), slab((w * 1.88, w * 1.78, .035), br, at(x, y, z + h + .015), sd, (0, 0, 0), .006, 0, segs=1)]
    return P + [slab((w * 1.15, .006, h * .45), pal.paper, at(x, y - w * (1.0 if sd % 3 else .87), z + h * .5), sd, (0, 0, 0), .002, 0, segs=1)]
def bunch(x, y, z, m, sd, L=.55):
    """herbs tied by their stalks, hanging head down"""
    r = random.Random(sd); P = [tube([(x, y, z), (x, y, z - .12)], .02, straw, sides=5)]
    for i in range(11): a = r.uniform(0, tau); s = r.uniform(.04, .13); P.append(tube([(x, y, z - .08), (x + cos(a) * s * .5, y + sin(a) * s * .5, z - L * .55), (x + cos(a) * s, y + sin(a) * s, z - L * r.uniform(.85, 1.1))], [.008, .03, .006], m, None, i, 4))
    return P
def goods(P, i, x, y, z):
    """what a stall sells: crates and bowls of buns, fruit, tins"""
    for j in range(4):
        cx = x - 1.65 + 1.1 * j; k = (i + j) % 4
        if k == 0: P += [bar(.8, .5, .03, oak, cx, y, z, 5), *[bar(.8, .025, .13, oak, cx, y + s * .24, z, 6) for s in (-1, 1)], *[bar(.025, .5, .13, oak, cx + s * .39, y, z, 7) for s in (-1, 1)]] + [ball((.085, .085, .07), flat('fruit%d' % (i % 3), ('#b3452c', '#c98a2c', '#7d8f3a')[i % 3], .4).m, at(cx - .29 + .145 * a + .07 * (b % 2), y - .15 + .15 * b, z + .1 + .05 * ((a + b) % 2)), a, 9) for a in range(5) for b in range(3)]
        elif k == 1: P += [lathe([(.1, 0), (.12, .02), (.05, .05), (.05, .2), (.33, .24), (.35, .27), (.0, .27)], pal.cream, at(cx, y, z), 8, 20)] + [ball((.1, .08, .06), bun, at(cx + cos(a) * .2, y + sin(a) * .2, z + .31, rz=a * 57), 9, 10) for a in np.linspace(0, tau, 7)[:-1]] + [ball((.1, .08, .06), bun, at(cx + cos(a) * .07, y + sin(a) * .07, z + .39), 9, 10) for a in (0, 2, 4)]
        elif k == 2:
            for a in range(4): P += tin(cx - .3 + .2 * a, y + .1, z, 1.0, a + i * 3 + j)
            for a in range(3): P += tin(cx - .2 + .2 * a, y + .1, z + .27, .9, a + i * 5 + j + 2)
            P += tin(cx + .1, y - .15, z, .8, i + 4)
        else: P += [lathe([(.16, 0), (.2, .03), (.21, .22), (.24, .25), (.22, .26), (.19, .18), (.0, .16)], straw, at(cx + q * .24, y, z), 9, 14, .006) for q in (-1, 1)] + [ball((.05, .05, .045), (leafm, dry, rosy)[a % 3], at(cx + q * .24 + cos(a * 2.4) * .11, y + sin(a * 2.4) * .11, z + .2), a, 7) for q in (-1, 1) for a in range(7)]
    return P
for i in range(2):                                                              # the stall without its awning
    P = [bar(4.8, 1.15, .07, oak, 0, 0, 1.0, 1, .015, cuts=(4, 0, 0)), bar(4.5, .9, .1, tim, 0, 0, .06, 2, .01)] + [bar(4.62, .07, .09, tim, 0, s * .46, .91, 3, .01) for s in (-1, 1)] + [bar(.62, .05, .8, (grn, redp)[i], -1.98 + .66 * q, s * .45, .13, 10 + q, .01, cuts=(0, 0, 3)) for q in range(7) for s in (-1, 1)] + [bar(.05, .85, .8, (grn, redp)[i], s * 2.3, 0, .13, 20, .01) for s in (-1, 1)]
    P += [bar(.14, .14, 3.5, tim, sx * 2.2, sy * 1.4, 0, 30 + sx + sy * 3, .015, rough=.006) for sx in (-1, 1) for sy in (-1, 1)] + [bar(4.6, .11, .13, tim, 0, sy * 1.4, 3.3, 34, .012) for sy in (-1, 1)] + [bar(.11, 2.9, .13, tim, sx * 2.2, 0, 3.32, 35, .012) for sx in (-1, 1)] + [bar(.1, .1, .75, tim, sx * 2.2, 0, 3.4, 36, .01) for sx in (-1, 1)] + [bar(5.1, .1, .1, tim, 0, 0, 4.1, 37, .012)]
    P += [tube([(sx * 2.2, sy * 1.4, 2.6), (sx * 1.7, sy * 1.4, 3.3)], .045, tim, sides=6, square=1) for sx in (-1, 1) for sy in (-1, 1)]
    for q in range(5): P += bunch(-1.7 + .85 * q, 1.32, 3.3, (dry, lav, leafm, rosy)[(q + i) % 4], q + 9 * i, .5)
    P += [tube([(-1.6 + .8 * q, -1.4, 3.3), (-1.6 + .8 * q, -1.4, 3.12)], .008, fe, sides=4) for q in (0, 1, 3, 4)] + [lathe([(.0, 0), (.1, .01), (.13, .06), (.12, .16), (.08, .2), (.09, .22), (.0, .24)], cop, at(-1.6 + .8 * q, -1.4, 2.88), q, 14) for q in (0, 1, 3, 4)]
    made.append(('tea_stall' + ('', '_b')[i], join(goods(P, i, 0, .05, 1.07)), {}, dict(size=5)))
def awn(u, v): s = 1 if v > .5 else -1; t = abs(v - .5) * 2; return ((u - .5) * 5.1, s * t * 2.05, 4.2 - .95 * t - .16 * sin(t * pi) + .05 * sin(u * tau * 4) * t)
P = [sheet(awn, canvas, nu=30, nv=22, thick=.02)]
for s in (-1, 1): P.append(sheet(lambda u, v: ((u - .5) * 5.1, s * (2.05 + .02 * v), 3.25 + .05 * sin(u * tau * 4) - v * (.2 + .09 * abs(sin(u * pi * 11)))), canvas, nu=66, nv=3, thick=.015))
made.append(('tea_awning', join(P), {}, dict(size=5)))
# the bar: tiled front, oak top, brass foot rail
P = [bar(14.0, 1.05, .98, tim, 0, .02, .08, 40, .01), bar(14.3, 1.35, .09, oak, 0, 0, 1.04, 41, .03, cuts=(12, 1, 0), rough=.004), bar(13.9, .9, .1, tim, 0, .05, 0, 42), mould(14.1, ((0, 0), (.05, .01), (.08, .06), (.09, .1), (0, .1)), oak, at(0, -.5, .94), 43)] + [slab((1.62, .03, .72), tlb, at(-6.12 + 1.75 * q, -.52, .52), 44 + q, (4, 0, 2), .006, .001) for q in range(8)] + [bar(.13, .08, .94, oak, -7.0 + 1.75 * q, -.52, .08, 54 + q, .012) for q in range(9)]
P += [tube([(-6.9, -.78, .24), (0, -.78, .24), (6.9, -.78, .24)], .028, br, sides=8)] + [tube([(-6.6 + 2.2 * q, -.52, .24), (-6.6 + 2.2 * q, -.78, .24)], .02, br, sides=6) for q in range(7)] + [slab((14.0, .03, .72), oak, at(0, .56, .52), 60, (12, 0, 2), .006)]
made.append(('tea_bar', join(P), {}, dict(size=9)))
for i in range(2):                                                              # dressers full of tins, 4 m wide, 4.3 m high
    m = (grn, oak)[i]; P = [bar(4.0, .04, 4.2, tim, 0, -.02, 0, 70, .004), bar(4.0, .55, .95, m, 0, -.3, .06, 71, .012), bar(4.1, .62, .06, oak, 0, -.31, 1.01, 72, .015), mould(4.1, CORNICE, m, at(0, -.36, 4.1), 73), bar(4.0, .36, .06, m, 0, -.18, 4.1, 74)] + [bar(.07, .36, 3.1, m, x, -.2, 1.05, 75 + q, .008) for q, x in enumerate((-1.96, -.66, .66, 1.96))] + [bar(3.96, .33, .04, m, 0, -.19, 1.05 + .5 * q, 80 + q, .008) for q in range(1, 6)]
    for q in range(4): x = -1.47 + .98 * q; P += [slab((.88, .03, .36), m, at(x, -.585, .76), 85, (3, 0, 1), .012), slab((.88, .03, .4), m, at(x, -.585, .33), 86, (3, 0, 1), .012), ball((.025, .03, .025), br, at(x, -.62, .76), seg=8), ball((.025, .03, .025), br, at(x + .3, -.62, .33), seg=8)]
    for q in range(6):
        x = -1.84
        while x < 1.86:
            k = R.uniform(.8, 1.15)
            if min(abs(x - .66), abs(x + .66)) > .12 and R.random() < .93: P += tin(x, -.2 + R.uniform(-.04, .03), 1.09 + .5 * q, k, R.randrange(99))
            x += R.uniform(.17, .22)
    if i: P += [lathe([(.0, 0), (.16, .01), (.2, .1), (.17, .25), (.08, .3), (.09, .33), (.0, .36)], cop, at(-1.5, -.42, 1.07), 5, 18)]
    made.append(('tea_dresser' + ('', '_b')[i], join(P), {}, dict(size=7)))
P = [tube([(-1.5, 0, 0), (1.5, 0, 0)], .03, fe, sides=8)] + [e for s in (-1, 1) for e in chain((s * 1.3, 0, .02), (s * 1.3, 0, 1.5), fe, .12, .01)]        # pots of copper on a rail
for q in range(8):
    x = -1.35 + .385 * q; k = (.9, 1.2, .75, 1.05)[q % 4]; P.append(tube([(x, 0, .04), (x + .03, 0, .0), (x, 0, -.08)], .008, fe, sides=5)); z = -.08
    P += [lathe([(.0, -.0), (.17 * k, .01), (.19 * k, .05), (.19 * k, .16), (.2 * k, .17), (.18 * k, .165), (.17 * k, .03), (0, .02)], cop, at(x, .02, z - .28 - .17 * k, rx=82, rz=20 * (q % 3 - 1)), q, 20), slab((.035, .012, .3), fe, at(x, .02, z - .14), q, (0, 0, 2), .004)] if q % 2 else [lathe([(0, 0), (.12 * k, .01), (.17 * k, .08), (.17 * k, .2), (.12 * k, .26), (.13 * k, .28)], cop, at(x, 0, z - .42 * k), q, 18), tube([(x - .14 * k, 0, z - .2 * k), (x, 0, z), (x + .14 * k, 0, z - .2 * k)], .009, fe, sides=5)]
made.append(('tea_pots', join(P), {}, dict(size=4)))
P = [bar(3.4, .08, .1, tim, 0, s * .4, 0, 90, .012, rough=.006) for s in (-1, 1)] + [bar(.07, .95, .06, tim, x, 0, .02, 92, .01) for x in (-1.5, -.5, .5, 1.5)] + [e for sx in (-1, 1) for s in (-1, 1) for e in [tube([(sx * 1.5, s * .4, .05), (sx * 1.5, 0, 1.6)], .012, straw, sides=5)]]
for q in range(22): P += bunch(-1.55 + .155 * q * 1.0, (-.4, .4, 0)[q % 3], .02, (dry, lav, leafm, rosy, dry)[q % 5], 100 + q, R.uniform(.45, .75))
made.append(('tea_herbs', join(P), {}, dict(size=4)))
# the tiled stove, 4.4 high: fire door low, a warm bench round it, a crown; the game draws the fire at (0, -.72, .55)
P = [bar(2.3, 1.5, .3, wall_, 0, -.75, 0, 110, .03), slab((2.0, 1.25, 1.75), tl, at(0, -.7, 1.17), 111, (5, 3, 4), .02, .002), bar(2.2, 1.4, .14, tlb, 0, -.72, 2.05, 112, .03), slab((1.6, 1.0, 1.6), tl, at(0, -.6, 2.99), 113, (5, 3, 4), .02, .002), bar(1.8, 1.15, .13, tlb, 0, -.62, 3.79, 114, .03)] + [lathe([(.1, 0), (.12, .1), (.06, .16), (.1, .3), (.0, .42)], br, at(s * .75, -1.05, 3.92), 5, 14) for s in (-1, 1)]
P += [slab((.03, 1.21, 1.7), tls, at(s * 1.0, -.7, 1.17), 116, (0, 3, 4), .008, .002) for s in (-1, 1)] + [slab((.03, .96, 1.55), tls, at(s * .8, -.6, 2.99), 117, (0, 3, 4), .008, .002) for s in (-1, 1)]
P += [lathe([(.75, 0), (.6, .1), (.35, .34), (.15, .44), (.12, .55), (.16, .62), (0, .72)], tl, at(0, -.62, 3.9), 6, 20)] + arch(.42, .62, .4, .14, .16, wall_, at(0, -1.33, .32), 115, 9) + [bar(.16, .14, .62, wall_, s * .5, -1.33, .32, 120 + s, .02) for s in (-1, 1)] + [slab((.84, .02, .98), pal.black, at(0, -1.325, .8), 5, edge=.001)] + [tube([(-.36 + .24 * q, -1.37, .34), (-.36 + .24 * q, -1.37, .62)], .014, fe, sides=5) for q in range(4)] + [tube([(-.42, -1.37, .6), (.42, -1.37, .6)], .016, fe, sides=5)] + [tube([(-.28, -1.45, .4), (.3, -1.4, .44)], .06, pal.bark, sides=8, rough=.01), tube([(-.2, -1.36, .5), (.24, -1.46, .5)], .05, pal.bark, sides=8, rough=.01)]
P += [bar(.55, 1.2, .4, tlb, s * 1.4, -.75, 0, 124 + s, .03) for s in (-1, 1)] + [bar(.62, 1.3, .06, oak, s * 1.4, -.75, .4, 126 + s, .02) for s in (-1, 1)] + [lathe([(0, 0), (.13, .01), (.17, .1), (.14, .2), (.08, .24), (.0, .27)], cop, at(.45, -1.05, 2.19), 8, 18), tube([(.6, -1.1, 2.27), (.72, -1.16, 2.38)], [.03, .015], cop, sides=7), tube([(.34, -1.0, 2.4), (.45, -1.05, 2.52), (.56, -1.1, 2.4)], .012, br, sides=5)]
made.append(('tea_stove', join(P), {}, dict(size=8)))
# the great teapot on its foot in a round basin of 4 m; water by the game
P = []; n = 20
for i in range(n): a = tau * (i + .5) / n; P += [slab((.55, 1.2, .62), wall_, at(cos(a) * 3.72, sin(a) * 3.72, .31, rz=math.degrees(a)), 130 + i, (0, 1, 0), .05, .008, segs=1), slab((.72, 1.27, .13), oak if 0 else wall_, at(cos(a) * 3.72, sin(a) * 3.72, .68, rz=math.degrees(a)), 160 + i, (0, 1, 0), .04, .005, segs=1), slab((.03, .9, .34), tlb, at(cos(a) * 4.0, sin(a) * 4.0, .32, rz=math.degrees(a)), 190 + i, (0, 3, 1), .006, .001, grain='z' if 0 else None)]
P += [lathe([(3.5, .06), (3.0, .05), (0, .05)], tl, None, 5, 40), lathe([(1.5, 0), (1.45, .4), (1.05, .6), (.85, .9), (1.0, 1.1), (1.5, 1.2), (1.55, 1.35), (1.4, 1.42), (0, 1.42)], wall_, at(-.3, 0, 0), 6, 30, .01)]
tp = clay('great', '#3c7a72', glaze=.85).m; tp2 = clay('great2', '#d9c49a', glaze=.8).m; q0 = at(-.3, 0, 1.4)
P += [lathe([(.95, 0), (1.05, .08), (.95, .16), (1.5, .55), (1.82, 1.15), (1.78, 1.75), (1.4, 2.25), (.95, 2.5), (.9, 2.62), (.98, 2.66)], tp, q0, 7, 40), lathe([(1.86, 1.08), (1.9, 1.15), (1.9, 1.5), (1.84, 1.58)], tp2, q0, 8, 40), lathe([(1.0, 2.62), (1.02, 2.7), (.8, 2.92), (.4, 3.08), (.16, 3.12), (.12, 3.2), (.24, 3.34), (.2, 3.5), (0, 3.58)], tp, q0, 9, 32)]
P += [tube([(1.35, 0, 2.1), (2.0, 0, 2.3), (2.35, 0, 2.95), (2.6, 0, 3.6), (2.95, 0, 3.75)], [.46, .36, .25, .2, .24], tp, sides=16), hoop_ if 0 else ring(.25, .05, tp2, at(2.93, 0, 3.74, ry=68), n=20), tube([(-1.75, 0, 3.4), (-2.6, 0, 3.75), (-3.15, 0, 3.1), (-2.8, 0, 2.3), (-1.95, 0, 2.05)], [.17, .19, .2, .18, .16], tp, sides=12)]
for i in range(12): a = tau * i / 12; P.append(ball((.05, .16, .16), tp2, at(-.3 + cos(a) * 1.9, sin(a) * 1.9, 2.73, rz=math.degrees(a)), i, 10))
made.append(('tea_fountain', join(P), {}, dict(size=10)))
P = [bar(1.6, .1, .13, grn, 0, s * .75, z, 210, .012) for s in (-1, 1) for z in (.08, .7)] + [bar(.1, 1.6, .13, grn, s * .75, 0, z, 212, .012) for s in (-1, 1) for z in (.08, .7)] + [bar(.13, .13, .95, grn, sx * .75, sy * .75, 0, 214 + sx + 3 * sy, .015) for sx in (-1, 1) for sy in (-1, 1)] + [ball((.09,) * 3, br, at(sx * .75, sy * .75, 1.0), seg=10) for sx in (-1, 1) for sy in (-1, 1)]
for q in range(6): P += [bar(.215, .04, .52, oak, -.58 + .232 * q, s * .72, .2, 220 + q, .008) for s in (-1, 1)] + [bar(.04, .215, .52, oak, s * .72, -.58 + .232 * q, .2, 230 + q, .008) for s in (-1, 1)]
P += [slab((1.42, 1.42, .08), pal.soil, at(0, 0, .78), 5, (6, 6, 0), .02, .03)]; made.append(('tea_planter', join(P), {}, dict(size=4)))
# chairs, no two alike, and round tables
def chair(i):
    m = (redp, grn, bluep, yel)[i]; P = [bar(.44, .42, .04, m, 0, 0, .44, 240 + i, .014) if i % 2 else lathe([(.0, .44), (.22, .44), (.235, .46), (.22, .485), (0, .48)], m, None, 5, 20)] + [tube([(sx * .2, sy * .19, 0), (sx * .17, sy * .16, .45)], [.018, .022], m, None, 3, 7) for sx in (-1, 1) for sy in (-1, 1)] + [tube([(sx * .185, -.175, .2), (sx * .185, .175, .2)], .012, m, sides=6) for sx in (-1, 1)] + [tube([(-.185, 0, .2), (.185, 0, .2)], .012, m, sides=6)]
    if i == 0: P += [tube([(-.18, .18, .45), (-.2, .24, .8), (0, .27, 1.02), (.2, .24, .8), (.18, .18, .45)], .018, m, sides=7)] + [tube([(x, .185, .46), (x * 1.15, .25, .95 - abs(x))], .009, m, sides=5) for x in (-.1, -.03, .04, .11)]
    elif i == 1: P += [tube([(s * .19, .19, .45), (s * .2, .26, 1.0)], .02, m, sides=7) for s in (-1, 1)] + [slab((.38, .025, .12), m, at(0, .22 + .02 * q, .62 + .17 * q, rx=-8), 5, (3, 0, 0), .012, bend=.02) for q in range(3)]
    elif i == 2: P += [tube([(s * .19, .19, .45), (s * .2, .26, .98)], .02, m, sides=7) for s in (-1, 1)] + [slab((.44, .03, .1), m, at(0, .262, .96), 5, (3, 0, 0), .016), slab((.14, .02, .46), m, at(0, .225, .7, rx=-7), 6, (0, 0, 3), .01)]
    else: P += [slab((.4, .03, .5), m, at(0, .23, .74, rx=-9), 5, (3, 0, 4), .02), cushion((.4, .38, .08), cl[2], at(0, 0, .52), 5, n=6)]
    return join(P + ([cushion((.36, .36, .07), cl[i], at(0, 0, .51), 6, n=6)] if i in (0, 2) else []))
for i in range(4): made.append(('tea_chair_' + 'abcd'[i], chair(i), {}, dict(size=2)))
for i in range(2):
    P = [lathe([(0, .7), (.56, .7), (.6, .715), (.6, .735), (.57, .75), (0, .75)], (oak, tim)[i], None, 5, 28), lathe([(.07, .02), (.09, .1), (.05, .2), (.045, .5), (.09, .62), (.12, .7)], tim, None, 6, 12)] + [tube([(0, 0, .2), (cos(a) * .2, sin(a) * .2, .1), (cos(a) * .36, sin(a) * .36, .02)], [.03, .028, .022], tim, sides=6) for a in (.3, 2.4, 4.5)]
    if i: P += [sheet(lambda u, v: (cos(u * tau) * (.02 + .6 * min(1, v * 1.5)) * (1 + .03 * sin(u * tau * 7) * max(0, v - .66) * 3), sin(u * tau) * (.02 + .6 * min(1, v * 1.5)) * (1 + .03 * sin(u * tau * 7) * max(0, v - .66) * 3), .758 - max(0, v - .667) * .75), cl[1], nu=56, nv=12, thick=.006)]
    P += [lathe([(.0, 0), (.09, .005), (.12, .06), (.1, .13), (.05, .15), (.055, .165), (.0, .19)], (pal.teal, pal.cream)[i], at(.05, .08, .76), 7, 18), tube([(.14, .08, .82), (.2, .08, .86), (.23, .08, .91)], [.022, .015, .01], (pal.teal, pal.cream)[i], sides=7), tube([(-.05, .08, .88), (-.11, .08, .86), (-.06, .08, .79)], .01, (pal.teal, pal.cream)[i], sides=6)]
    for a in (.8, 2.9, 5.0): x, y = cos(a) * .36, sin(a) * .36; P += [lathe([(0, 0), (.075, .004), (.085, .014), (0, .008)], pal.cream, at(x, y, .757), 5, 16), lathe([(.02, 0), (.03, .01), (.045, .05), (.042, .05), (.026, .012), (0, .01)], (pal.cream, pal.teal)[i], at(x, y, .768), 5, 14)]
    made.append(('tea_table' + ('', '_b')[i], join(P), {}, dict(size=2.6)))
# a glass jar with a wooden lid; its leaves are tinted by the game (white here), and the kettle on its burner
P = [lathe([(.0, .02), (.26, .02), (.29, .08), (.29, .44), (.2, .52), (.0, .55)], flat('leaves', '#e8e4da', .9).m, None, 5, 18, .015)]; made.append(('tea_leaves', join(P), {}, dict(size=2)))
P = [lathe([(.3, .68), (.34, .69), (.34, .77), (.1, .8), (.05, .84), (.07, .89), (0, .92)], oak, None, 5, 22), ring(.33, .014, br, at(0, 0, .02), n=24), ring(.31, .012, br, at(0, 0, .67), n=24)]; g = lathe([(.3, 0), (.33, .06), (.33, .6), (.29, .69)], plain(), None, 5, 22); made.append(('tea_jar', join(P), dict(glass=g), dict(size=2)))
P = [bar(.9, .8, .1, fe, 0, 0, 0, 250, .02), lathe([(.26, .1), (.28, .14), (.24, .16)], fe, None, 5, 18), lathe([(.0, .17), (.34, .18), (.42, .3), (.42, .5), (.34, .72), (.2, .8), (.2, .84), (.0, .86)], cop, None, 6, 26), lathe([(.21, .84), (.2, .88), (.06, .94), (.03, .98), (.05, 1.03), (0, 1.06)], cop, None, 7, 18), tube([(.38, 0, .42), (.6, 0, .55), (.72, 0, .8)], [.09, .06, .04], cop, sides=10), tube([(-.24, 0, .78), (-.3, 0, 1.12), (0, 0, 1.28), (.3, 0, 1.12), (.24, 0, .78)], .022, br, sides=7), tube([(-.12, 0, 1.27), (.12, 0, 1.27)], .035, oak, sides=8)]; made.append(('tea_kettle', join(P), {}, dict(size=3)))
done(made, 'hall_tea_things', gap=30)
