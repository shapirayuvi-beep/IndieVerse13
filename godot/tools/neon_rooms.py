"""The house behind the house: library, workshop, gallery, the player's own room, and the garden on the roof. Called by make_neon.py.
One looks in from the low side of x, as into a doll's house. In the frame of a room u runs to the right (the world's z), v is up, w = 0 is the open side and w = -5.1 the back wall."""
import math

import numpy as np

import make_neon as m
from make_neon import AMBER, CREAM, CYAN, DARK, LIME, NAVY, PINK, PLUM, RED, RUST, STEEL, TAU, TEAL, VIOLET, WHITE, dots, plantpot, rgb, tint
from neon_home import COPPER, HONEY, OAK, SOFT, WOOD, boards, bulbs, cushion, lit, quad, round_hole, shade

X0, Z0, LONG, DEEP, HIGH = 9.75, -10.3, 5.95, 5.1, 3.5            # neon/neon_map.gd knows them too
ROOF, GARDEN = 3.9, 15.0
COLS = [rgb('a87f6a'), rgb('7f8f8c'), rgb('9a86a8'), rgb('b98a68')]                              # a wall colour for each room
b = -DEEP


def rooms(k):
    m.R = np.random.default_rng(71)
    for i, (name, fill) in enumerate((('library', library), ('workshop', workshop), ('gallery', gallery), ('own', own))):
        k.on('room_' + name, (X0, 0, Z0 + i * LONG), 'X'); shell(k, i); fill(k)
    garden(k)


def shell(k, i):
    """floor, ceiling, back wall and the wall to the right, with the way through left open"""
    wall = COLS[i]; L = LONG; a = .7
    for r in range(24):
        w0 = -r * DEEP / 24; cut = m.R.uniform(1, 5); [k.box((p + q) / 2, .13, w0 - DEEP / 48, q - p - .008, .07, DEEP / 24 - .008, tint([OAK, HONEY, rgb('7a4a3c'), OAK][i], m.R.uniform(.74, 1.14)), .5, .006) for p, q in ((0, cut), (cut, L))]
    k.box(L / 2, .05, .02, L, .2, .1, WOOD, .6, .02); k.box(L / 2, HIGH + .1, b / 2, L, .2, DEEP, tint(wall, .7), a); k.box(L / 2, HIGH + .09, .03, L, .26, .14, WOOD, .6, .02); lit(k, L / 2, HIGH - .02, .0, L - .3, .02, .02, .9)
    for q in range(5): k.box(.55 + q * 1.2, HIGH - .07, b / 2, .14, .16, DEEP, tint(WOOD, .95), .65, .02)
    if i == 0:                                                                                   # the left end of it all: a wall with a round door that leads back
        quad(k, [(.06, .1, b), (.06, .1, 0), (.06, HIGH, 0), (.06, HIGH, b)], (1, 0, 0), wall, a); rail(k, .06, 1, 0, -1.6); rail(k, .06, 1, -3.5, b)
        M, o = k.M.copy(), k.o.copy(); k.o = o + M @ np.array([.06, 0, -2.55]); k.M = M @ np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float); round_door(k, rgb('3f7a84')); k.M, k.o = M, o
    if i == 3: quad(k, [(L - .06, .1, 0), (L - .06, .1, b), (L - .06, HIGH, b), (L - .06, HIGH, 0)], (-1, 0, 0), wall, a); rail(k, L - .06, -1, 0, b)
    else:                                                                                        # between two rooms: wall at the back, a beam over the way
        nx = COLS[i + 1]; g = -2.35
        for u, c, s in ((L - .1, wall, -1), (L + .1, nx, 1)): quad(k, [(u, .1, g), (u, .1, b), (u, HIGH, b), (u, HIGH, g)], (s, 0, 0), c, a); quad(k, [(u, 2.62, 0), (u, 2.62, g), (u, HIGH, g), (u, HIGH, 0)], (s, 0, 0), c, a); rail(k, u, s, g - .1, b)
        k.box(L, 1.4, g, .26, 2.6, .14, OAK, .5, .02); k.box(L, 2.66, g / 2, .26, .14, -g + .1, OAK, .5, .02); k.box(L, 1.4, -.02, .2, 2.7, .1, OAK, .5, .02); k.box(L, 3.08, -.0, .2, .84, .06, tint(wall, .8), a); lit(k, L, 2.58, g / 2, .03, .02, -g - .2, 1.3)
    if i not in (0, 3): quad(k, [(0, .1, b), (L, .1, b), (L, HIGH, b), (0, HIGH, b)], (0, 0, 1), wall, a); panel(k, .15, L - .15, b)
def panel(k, u0, u1, w):
    n = round((u1 - u0) / .24); s = (u1 - u0) / n
    for i in range(n): k.box(u0 + (i + .5) * s, .6, w + .025, s - .015, .95, .04, tint(WOOD, m.R.uniform(.8, 1.3)), .7, .008)
    k.box((u0 + u1) / 2, 1.1, w + .05, u1 - u0, .07, .09, OAK, .5, .015)
def rail(k, u, s, w0, w1):
    n = max(1, round(abs(w1 - w0) / .24)); d = (w1 - w0) / n
    for i in range(n): k.box(u + s * .02, .6, w0 + (i + .5) * d, .04, .95, abs(d) - .015, tint(WOOD, m.R.uniform(.8, 1.3)), .7, .008)
    k.box(u + s * .045, 1.1, (w0 + w1) / 2, .09, .07, abs(w1 - w0), OAK, .5, .015)
def round_door(k, col, r=.92):
    """in the frame of its wall: u = 0 its middle, w towards us"""
    v = .14 + r; k.turn((0, v, .0), [(0, .07), (r - .03, .07), (r, .05), (r, 0)], col, .4, n=44, axis=2); k.turn((0, v, 0), [(r, .0), (r, .09), (r + .1, .12), (r + .18, .08), (r + .2, 0)], OAK, .45, n=44, axis=2); k.turn((0, v, .11), [(r + .05, 0), (r + .08, .03), (r + .11, 0)], WHITE, 1, 'home', (2.0, .2), 44, 2)
    k.turn((0, v + .26, .07), [(.28, 0), (.31, .03), (.35, 0)], COPPER, .3, n=30, axis=2); k.turn((0, v + .26, .075), [(.28, 0), (0, .001)], rgb('ffce94'), 1, 'home', (.9, 0), 24, 2); k.ball((.6, v - .1, .12), .05, COPPER, .25, n=12)
    for a_ in range(8): q = a_ / 8 * TAU + .2; k.ball((math.cos(q) * (r - .12), v + math.sin(q) * (r - .12), .075), .028, COPPER, .3, n=8)


# ------------------------------------------------------------------ library
def books(k, u0, u1, y, w, high=.34, deep=.26):
    u = u0 + .02
    while u < u1 - .05:
        q = m.R.random()
        if q < .07 and u < u1 - .3: plantpot(k, u + .13, y, w, .62); u += .28; continue
        if q < .13 and u < u1 - .3: k.turn((u + .11, y, w), [(.04, 0), (.075, .05), (.06, .13), (.03, .17), (.04, .2), (0, .2)], SOFT[int(m.R.integers(7))], .25, n=14); u += .24; continue
        if q < .2 and u < u1 - .34: [k.box(u + .14, y + .022 + j * .044, w, .26 - .02 * j, .038, .2, tint(SOFT[int(m.R.integers(7))], .8), .8, .005) for j in range(4)]; u += .31; continue
        t = m.R.uniform(.035, .062); h = high * m.R.uniform(.68, .96); c = tint([*SOFT, NAVY * 1.6, PLUM * 1.5, TEAL][int(m.R.integers(10))], m.R.uniform(.6, 1.05)); k.box(u + t / 2, y + h / 2, w, t - .004, h, deep * .8, c, .75, .006)
        if t > .045: k.box(u + t / 2, y + h * .72, w + deep * .4 + .002, t * .6, .018, .004, AMBER * .9, .4)
        u += t
def library(k):
    wu, wv, r = 3.05, 1.72, .86; L = LONG; wall = COLS[0]
    round_hole(k, wu, wv, r, 0, L, .1, HIGH, b, wall, .7); k.turn((wu, wv, b), [(r, -.25), (r, .1), (r + .1, .13), (r + .17, .1), (r + .18, 0)], OAK, .5, n=48, axis=2); k.turn((wu, wv, b + .12), [(r + .03, 0), (r + .06, .025), (r + .09, 0)], WHITE, 1, 'home', (1.7, .4), 48, 2)
    for s in (0, 1): a = s * TAU / 4; k.tube([(wu - math.cos(a) * r, wv - math.sin(a) * r, b), (wu + math.cos(a) * r, wv + math.sin(a) * r, b)], .025, OAK, .5, n=6)
    k.turn((wu, wv, b - .03), [(r, 0), (0, .001)], CYAN * .6, .1, 'glass', n=40, axis=2)
    # shelves on both sides and over the window
    f = b + .36
    for u0, u1, v0, v1 in ((.95, 1.95, .17, 3.3), (4.15, 5.75, .17, 3.3), (1.95, 4.15, 2.82, 3.3)):
        for u in (u0, u1): k.box(u, (v0 + v1) / 2, b + .18, .05, v1 - v0, .36, OAK, .55, .01)
        k.box((u0 + u1) / 2, v1, b + .18, u1 - u0 + .08, .06, .4, HONEY, .5, .015); n = 1 if v0 > 2 else 7
        for j in range(n): y = v0 + .04 + j * (v1 - v0) / n; k.box((u0 + u1) / 2, y, b + .18, u1 - u0, .035, .34, HONEY, .5, .008); books(k, u0 + .03, u1 - .03, y + .018, b + .18, (v1 - v0) / n - .06)
        lit(k, (u0 + u1) / 2, v1 - .05, f - .01, u1 - u0 - .1, .015, .015, 1.4)
    # the seat in the window
    k.box(wu, .42, b + .42, 2.1, .5, .84, tint(OAK, .85), .6, .02); [k.box(wu - .7 + i * .7, .42, b + .85, .62, .36, .02, tint(OAK, 1.1), .5, .01) or k.ball((wu - .7 + i * .7, .44, b + .875), .022, COPPER, .3, n=8) for i in range(3)]
    k.soft((wu, .72, b + .44), (2.06, .17, .84), rgb('3f7a84'), .98, 8, n=40, wave=.004); cushion(k, wu - .8, .96, b + .3, .44, SOFT[2]); cushion(k, wu + .82, .95, b + .3, .42, SOFT[4]); cushion(k, wu + .58, .9, b + .42, .32, SOFT[5])
    # a ladder that rolls along the shelf, and a globe of a place nobody has been to
    for s in (-1, 1): k.tube([(4.95 + s * .2, .17, b + 1.0), (4.95 + s * .2, 2.98, b + .44)], .024, HONEY, .5, n=8)
    for i in range(8): t = (i + .7) / 8.3; k.tube([(4.75, .17 + t * 2.81, b + 1.0 - t * .56), (5.15, .17 + t * 2.81, b + 1.0 - t * .56)], .018, OAK, .5, n=7)
    k.tube([(4.2, 2.96, b + .44), (5.72, 2.96, b + .44)], .016, COPPER, .3, n=8)
    k.turn((.52, .17, b + .5), [(.2, 0), (.2, .03), (.03, .06), (.03, .5), (.05, .52), (0, .53)], WOOD, .5, n=20); k.ball((.52, .98, b + .5), .25, rgb('2f6f86'), .35, n=26); k.tube([(.52 + math.cos(t) * .29, .98 + math.sin(t) * .29, b + .5) for t in np.linspace(-1.9, 1.5, 16)], .014, COPPER, .3, n=7)
    for i in range(9): a, e = i * 2.4, .9 * math.sin(i * 1.7); k.soft((.52 + math.cos(a) * math.cos(e) * .245, .98 + math.sin(e) * .245, b + .5 + math.sin(a) * math.cos(e) * .245), (.13, .1, .13), [rgb('7fb87a'), rgb('e0b06a')][i % 2], .8, 2.2, n=10)
    shade(k, 2.9, 2.55, -2.2, .34); bulbs(k, [(.3, 3.28, -1.2), (L - .3, 3.28, -1.2)], 12, .12, .032)


# ------------------------------------------------------------------ workshop
def workshop(k):
    L = LONG; u0, u1 = .5, 3.35; c = (u0 + u1) / 2
    k.box(c, .94, b + .4, u1 - u0, .09, .76, HONEY, .5, .02); k.box(c, .8, b + .4, u1 - u0 - .1, .18, .66, tint(OAK, .9), .6, .01)
    for u in (u0 + .09, u1 - .09): k.box(u, .46, b + .4, .12, .86, .64, WOOD, .6, .02)
    for i in range(3): k.box(u0 + .55 + i * .88, .8, b + .74, .78, .14, .02, tint(HONEY, .9), .5, .01); k.ball((u0 + .55 + i * .88, .8, b + .76), .02, COPPER, .3, n=8)
    k.box(c, .3, b + .4, u1 - u0 - .2, .05, .6, OAK, .6, .01); [k.crate(u0 + .5 + i * .56, .53, b + .4, .4, [RUST, TEAL, PLUM, NAVY][i]) for i in range(4)]
    # the board with the tools, each with its own shadow
    k.box(c, 2.02, b + .05, 2.7, 1.3, .05, rgb('2f5560'), .7, .02); k.box(c, 2.68, b + .07, 2.78, .05, .08, OAK, .5, .01); k.box(c, 1.36, b + .07, 2.78, .05, .08, OAK, .5, .01)
    T = [lambda u: (k.box(u, 2.05, b + .11, .04, .5, .04, HONEY, .5, .01), k.box(u, 2.34, b + .12, .22, .09, .08, STEEL, .3, .015)),
         lambda u: (k.box(u, 1.98, b + .11, .05, .34, .04, RED * .9, .4, .015), k.box(u, 2.3, b + .11, .018, .3, .018, STEEL, .25)),
         lambda u: (k.box(u, 2.02, b + .11, .06, .44, .03, STEEL, .3, .015), k.turn((u, 2.3, b + .1), [(.05, 0), (.05, .03), (.1, .03), (.1, 0)], STEEL, .3, n=16, axis=2)),
         lambda u: (k.box(u, 2.24, b + .11, .3, .2, .012, STEEL * 1.1, .25), k.box(u, 2.24, b + .11, .34, .03, .03, STEEL, .3), k.box(u + .22, 2.2, b + .12, .1, .2, .04, OAK, .5, .02)),
         lambda u: (k.turn((u, 2.2, b + .08), [(.09, 0), (.13, .02), (.13, .05), (.09, .07)], AMBER * .9, .5, n=22, axis=2),),
         lambda u: [k.tube([(u + s * .03, 1.85, b + .11), (u + s * .07, 2.1, b + .11), (u - s * .02, 2.35, b + .11)], .016, [TEAL * 1.4, RED][s > 0], .4, n=7, curve=8) for s in (-1, 1)]]
    for i, f in enumerate(T): f(c - 1.1 + i * .44)
    for i in range(7): k.turn((c - 1.1 + i * .17, 1.48, b + .12), [(.045, 0), (.05, .02), (.05, .1), (.04, .11), (0, .11)], SOFT[i], .4, n=12)
    lit(k, c, 2.74, b + .16, 2.6, .025, .03, 1.7)
    # on the bench: a vice, a lamp on an arm, paints, a half finished small chair
    k.box(u0 + .25, 1.06, b + .62, .14, .16, .2, TEAL, .35, .02); k.box(u0 + .25, 1.08, b + .78, .16, .14, .04, TEAL, .35, .015); k.tube([(u0 + .1, 1.06, b + .84), (u0 + .4, 1.06, b + .84)], .012, STEEL, .3, n=7)
    k.tube([(u1 - .2, .98, b + .2), (u1 - .3, 1.5, b + .25), (u1 - .62, 1.72, b + .45)], .016, COPPER, .3, n=7, curve=10); k.turn((u1 - .66, 1.6, b + .47), [(.14, 0), (.06, .12), (0, .14)], RED * .9, .3, n=20); k.turn((u1 - .66, 1.6, b + .47), [(.13, 0), (0, .01)], WHITE, 1, 'home', (2.1, .1), 16)
    for i in range(5): k.turn((c - .25 + i * .15, .985, b + .3 + .1 * (i % 2)), [(.055, 0), (.06, .01), (.06, .11), (.05, .12), (0, .115)], STEEL, .3, n=14); k.turn((c - .25 + i * .15, 1.1, b + .3 + .1 * (i % 2)), [(.05, 0), (0, .004)], [PINK, AMBER, CYAN, LIME, VIOLET][i], .3, n=12)
    for x in (-.1, .1):
        for z in (-.09, .09): k.box(u0 + .85 + x, 1.07, b + .42 + z, .022, .18, .022, HONEY, .5)
    k.box(u0 + .85, 1.17, b + .42, .26, .03, .24, HONEY, .5, .008); k.box(u0 + .85, 1.3, b + .31, .24, .22, .025, SOFT[1], .6, .01)
    # steep stairs up to the roof
    y1 = HIGH
    for i in range(10): t = (i + .5) / 10; k.box(3.72 + t * 1.75, .2 + t * (y1 - .3), b + .5, .24, .05, .78, HONEY, .5, .01)
    for w in (b + .1, b + .9): k.tube([(3.6, .17, w), (5.55, y1, w)], .05, WOOD, .6, n=6)
    k.tube([(3.55, 1.05, b + .95), (4.95, y1, b + .95)], .024, COPPER, .3, n=8); [k.tube([(3.6 + t * 1.95, .2 + t * 3.3, b + .93), (3.57 + t * 1.9, 1.1 + t * 3.1, b + .95)], .014, COPPER, .3, n=6) for t in (.02, .36, .7)]
    k.box(4.75, y1 - .02, b + .5, 1.7, .05, .95, CYAN * .25, .3); lit(k, 4.75, y1 - .05, b + .99, 1.6, .03, .03, 1.5); lit(k, 4.75, y1 - .05, b + .5, 1.3, .01, .6, .55)
    # the sign maker on the left wall: a table with trays of small lights, and a board that tries them out
    k.box(.42, .86, -3.15, .6, .06, 1.25, HONEY, .5, .02); [k.box(.42, .5, z, .5, .68, .06, OAK, .6, .01) for z in (-2.62, -3.68)]
    for i in range(5):
        for j in range(3): k.box(.28 + j * .15, .905, -2.68 - i * .235, .13, .03, .2, tint(WOOD, .8), .6, .005); [k.ball((.24 + j * .15 + .04 * (n % 3), .93, -2.74 - i * .235 + .06 * (n // 3)), .016, [PINK, CYAN, AMBER, LIME, VIOLET][i], 1, 'glow', (1.6, i * .2), 6) for n in range(6)]
    k.box(.14, 1.85, -3.15, .06, .9, 1.35, tint(DARK, .9), .5, .02); k.box(.16, 2.33, -3.15, .1, .05, 1.42, COPPER, .35, .01); k.box(.16, 1.37, -3.15, .1, .05, 1.42, COPPER, .35, .01)
    shade(k, 2.0, 2.6, -2.1, .3); shade(k, 4.4, 2.6, -2.1, .3)
    for i in range(3): k.crate(5.4 - .1 * i, .17 + .24 + .45 * i if i < 2 else .41, b + 1.35 if i < 2 else b + 1.9, .46, [NAVY, RUST, TEAL][i])


# ------------------------------------------------------------------ gallery
FRAMES = [.72 + i * 1.12 for i in range(5)]
def gallery(k):
    L = LONG; v = 2.34
    for i, u in enumerate(FRAMES):
        k.box(u, v, b + .05, 1.0, .76, .06, [OAK, COPPER, HONEY, WOOD, COPPER][i], .4, .025); k.box(u, v, b + .085, .92, .68, .012, DARK, .4)
        k.tube([(u, v + .46, b + .06), (u, v + .58, b + .2)], .012, COPPER, .3, n=6); k.tube([(u - .2, v + .57, b + .22), (u + .2, v + .57, b + .22)], .026, COPPER, .3, n=8); lit(k, u, v + .545, b + .23, .36, .012, .03, 2.0, i * .2)
        k.box(u, v - .48, b + .06, .3, .08, .02, AMBER * .8, .35, .005)
    # the long shelf for what we found: two steps of wood with cloth on them, and soft light along their edges
    k.box(2.95, .5, b + .3, 5.0, .72, .56, tint(WOOD, 1.1), .6, .02); [k.box(.78 + i * 1.085, .5, b + .59, .98, .56, .02, tint(OAK, 1.1), .5, .01) or k.ball((.78 + i * 1.085, .62, b + .61), .022, COPPER, .3, n=8) for i in range(5)]
    k.box(2.95, .89, b + .31, 5.06, .06, .6, HONEY, .45, .015); k.box(2.95, 1.16, b + .15, 5.0, .05, .28, HONEY, .45, .01); k.box(2.95, 1.02, b + .28, 5.0, .25, .03, tint(OAK, .8), .6)
    k.soft((2.95, .925, b + .45), (4.96, .02, .26), rgb('5a3f78'), .98, 9, n=40); k.soft((2.95, 1.19, b + .15), (4.96, .02, .24), rgb('5a3f78'), .98, 9, n=40); lit(k, 2.95, .87, b + .615, 5.0, .018, .018, 1.4); lit(k, 2.95, 1.14, b + .295, 5.0, .015, .015, 1.2)
    k.turn((2.95, .168, -2.3), [(1.5, 0), (1.5, .012), (1.44, .02), (0, .02)], rgb('5a3f78'), .99, n=48)
    for r, c in ((1.34, CREAM), (1.26, rgb('5a3f78')), (.8, AMBER * .8), (.7, rgb('7a5a9c'))): k.turn((2.95, .189, -2.3), [(r, 0), (r - .03, .003), (0, .003)], c, .99, n=44)
    for u in (1.3, 4.6): shade(k, u, 2.75, -2.0, .26)


# ------------------------------------------------------------------ the room that is all yours
def own(k):
    L = LONG; u0, u1, v0, v1 = 1.25, 4.7, .95, 2.95; wall = COLS[3]
    for p, q, r, s in ((0, u0, .1, HIGH), (u1, L, .1, HIGH), (u0, u1, .1, v0), (u0, u1, v1, HIGH)): quad(k, [(p, r, b), (q, r, b), (q, s, b), (p, s, b)], (0, 0, 1), wall, .7)
    panel(k, .15, u0 - .05, b); panel(k, u1 + .05, L - .15, b); panel(k, u0, u1, b) if v0 > 1.2 else [k.box(u0 + (i + .5) * .246, .5, b + .025, .23, .76, .04, tint(WOOD, m.R.uniform(.8, 1.3)), .7, .008) for i in range(14)]
    c = (u0 + u1) / 2; k.box(c, v0 - .03, b + .14, u1 - u0 + .3, .08, .34, HONEY, .45, .02)
    for u in (u0, u1): k.box(u, (v0 + v1) / 2, b + .03, .12, v1 - v0 + .1, .16, OAK, .5, .02)
    k.box(c, v1, b + .03, u1 - u0 + .2, .12, .16, OAK, .5, .02); [k.box(u0 + (u1 - u0) * i / 4, (v0 + v1) / 2, b + .0, .045, v1 - v0, .06, OAK, .5, .01) for i in (1, 2, 3)]; k.box(c, v1 - .5, b, u1 - u0, .045, .06, OAK, .5, .01)
    k.box(c, (v0 + v1) / 2, b - .02, u1 - u0, v1 - v0, .01, CYAN * .5, .1, 0, 'glass')
    for s in (-1, 1): k.soft((c + s * 1.85, 1.9, b + .2), (.42, 2.35, .16), rgb('8a4a6a'), .98, 5, n=30, wave=.016)
    k.tube([(u0 - .45, v1 + .16, b + .22), (u1 + .45, v1 + .16, b + .22)], .024, COPPER, .3, n=8); bulbs(k, [(u0 - .2, v1 + .1, b + .26), (u1 + .2, v1 + .1, b + .26)], 13, .1, .03)
    for i in range(6): plantpot(k, u0 + .3 + i * .57, v0 + .01, b + .16, .5 + .14 * (i % 3), leaf=[rgb('4fae7a'), rgb('6ab0a0'), rgb('d86a9a')][i % 3])
    shade(k, 1.6, 2.6, -2.2, .28); shade(k, 4.35, 2.6, -2.2, .28)


# ------------------------------------------------------------------ the garden on the roof. The same frame, one floor higher; v counts from the street
BEDS = [1.1 + i * 1.15 for i in range(4)]
def garden(k):
    k.on('roof_garden', (X0, 0, Z0), 'X'); G, y = GARDEN, ROOF
    n = 22
    for r in range(n):
        w0 = -r * DEEP / n; cuts = [0, *np.sort(m.R.uniform(1, G - 1, 4)), G]
        for p, q in zip(cuts, cuts[1:]): k.box((p + q) / 2, y - .04, w0 - DEEP / n / 2, q - p - .01, .08, DEEP / n - .012, tint(rgb('7a5a4e'), m.R.uniform(.72, 1.15)), .6, .006)
    k.box(G / 2, y - .22, -.02, G, .36, .1, WOOD, .6, .02); lit(k, G / 2, y - .03, .05, G - .2, .025, .03, 1.2)
    # a low wall at the back with a copper rail, the city behind it; posts with lanterns on cables
    k.box(G / 2, y + .2, b - .03, G, .44, .14, tint(rgb('4a3f66'), 1.1), .7, .02); k.tube([(0, y + 1.0, b), (G, y + 1.0, b)], .035, COPPER, .3, n=9)
    for i in range(51): k.box(i * .3, y + .7, b, .025, .6, .025, STEEL, .35)
    for e in (.02, G - .02): k.box(e, y + .2, b / 2, .14, .44, DEEP, tint(rgb('4a3f66'), 1.1), .7, .02); k.tube([(e, y + 1.0, b), (e, y + 1.0, -.4)], .035, COPPER, .3, n=9); [k.box(e, y + .7, -.4 - i * .31, .025, .6, .025, STEEL, .35) for i in range(16)]
    P = [.12, 3.1, 6.1, 9.3, 12.1, G - .12]
    for u in P: k.tube([(u, y, b + .02), (u, y + 2.55, b + .02)], .03, DARK, .5, n=8); k.ball((u, y + 2.6, b + .02), .06, COPPER, .3, n=9)
    for p, q in zip(P, P[1:]): bulbs(k, [(p, y + 2.52, b + .02), (q, y + 2.52, b + .02)], 8, .3, .045)
    # four beds of earth (what grows in them comes from the game), with a light under their edge
    for u in BEDS: k.box(u, y + .2, b + .58, .98, .4, .74, tint(OAK, .85), .65, .02); k.box(u, y + .41, b + .58, 1.04, .05, .8, HONEY, .5, .015); k.box(u, y + .405, b + .58, .86, .05, .62, rgb('3a2622'), .98); lit(k, u, y + .03, b + .965, .9, .02, .02, 1.5)
    # a pond with a rim of stones
    pu, pw = 1.75, -1.35; k.turn((pu, y, pw), [(.86, 0), (.86, .05), (.0, .05)], rgb('143a52'), .1, n=40); k.turn((pu, y + .055, pw), [(.8, 0), (.77, .012), (.74, 0)], CYAN, 1, 'glow', (.9, .3), 40)
    for i in range(20): a = i / 20 * TAU; k.soft((pu + math.cos(a) * .88, y + .07, pw + math.sin(a) * .88), (.26, .16, .22), tint(rgb('7a7a92'), m.R.uniform(.7, 1.2)), .85, 2.4, n=12)
    for i in range(4): a = i * 1.9; u, w = pu + math.cos(a) * .42, pw + math.sin(a) * .42; k.turn((u, y + .065, w), [(.13, 0), (.14, .008), (0, .012)], rgb('4f9e6a'), .6, n=16); k.soft((u, y + .11, w), (.09, .07, .09), [PINK, CREAM][i % 2], .8, 2.2, 'glow', (.9, .1 * i), 10)
    # the telescope
    tu, tw = 6.15, b + .62
    for i in range(3): a = i * TAU / 3 + .5; k.tube([(tu, y + .95, tw), (tu + math.cos(a) * .3, y, tw + math.sin(a) * .3)], .022, OAK, .5, n=7)
    d = np.array([.12, .36, -.92]); d /= np.linalg.norm(d); c = np.array([tu, y + 1.06, tw]); k.tube([c - d * .42, c - d * .1, c + d * .5], [.05, .065, .085], COPPER, .25, n=14); k.tube([c + d * .46, c + d * .54], .1, tint(COPPER, .7), .3, n=14); k.tube([c - d * .5, c - d * .4], .036, DARK, .4, n=10)
    # the little house the stairs come up in
    hu0, hu1, hw = 7.45, 9.05, b + 1.05
    boards(k, hu0, hu1, y, y + 2.05, hw, rgb('3a6672'), .2)
    for s, u in ((-1, hu0), (1, hu1)): quad(k, [(u, y, b), (u, y, hw), (u, y + 2.05, hw), (u, y + 2.35, b)], (s, 0, 0), rgb('345a66'), .7)
    for i in range(6): t = i / 6; k.box((hu0 + hu1) / 2, y + 2.42 - t * .36, b + .1 + t * 1.15, hu1 - hu0 + .3, .05, .26, tint([rgb('b5504a'), rgb('a0443f')][i % 2], 1), .55, .01)
    c = (hu0 + hu1) / 2; k.box(c, y + .93, hw + .04, .92, 1.84, .06, rgb('b06a3a'), .45, .03); k.box(c, y + 1.86, hw + .05, 1.08, .08, .1, OAK, .5, .015); [k.box(c + s * .5, y + .93, hw + .05, .08, 1.86, .1, OAK, .5, .015) for s in (-1, 1)]; k.turn((c, y + 1.35, hw + .07), [(.2, 0), (.23, .02), (.26, 0)], COPPER, .3, n=24, axis=2); k.turn((c, y + 1.35, hw + .075), [(.2, 0), (0, .001)], WHITE, 1, 'home', (1.1, .1), 20, 2); k.ball((c + .34, y + .9, hw + .1), .035, COPPER, .25, n=9)
    lit(k, c, y + 1.97, hw + .12, 1.0, .025, .03, 1.8)
    glasshouse(k, 10.3, 14.6)
def glasshouse(k, u0, u1):
    """a house of glass at the end of the garden, open on our side"""
    y = ROOF; c = (u0 + u1) / 2; f = -2.5; h, top = 2.0, 2.95; fr = rgb('e9dcc4')
    mid = (b + .1 + f) / 2
    for u in (u0, c, u1):
        for w in (b + .1, f): k.box(u, y + h / 2, w, .07, h, .07, fr, .5, .01)
        k.tube([(u, y + h, b + .1), (u, y + top, mid), (u, y + h, f)], .035, fr, .5, n=6)
    for w, v in ((b + .1, h), (f, h), (mid, top)): k.box(c, y + v, w, u1 - u0, .06, .06, fr, .5, .01)
    for i in range(1, 6): u = u0 + (u1 - u0) * i / 6; k.tube([(u, y + h, b + .1), (u, y + top, mid), (u, y + h, f)], .014, fr, .5, n=5); k.box(u, y + h / 2, b + .1, .03, h, .03, fr, .5)
    k.box(c, y + .25, b + .1, u1 - u0, .5, .09, rgb('8a4a42'), .8, .01); [k.box(u, y + .25, mid, .09, .5, f - b - .2, rgb('8a4a42'), .8, .01) for u in (u0, u1)]
    k.box(c, y + 1.25, b + .1, u1 - u0, 1.5, .01, CYAN * .4, .1, 0, 'glass'); [k.box(u, y + 1.25, mid, .01, 1.5, f - b - .2, CYAN * .4, .1, 0, 'glass') for u in (u0, u1)]
    for s in (b + .1, f): quad(k, [(u0, y + h, s), (u1, y + h, s), (u1, y + top, mid), (u0, y + top, mid)], (0, .8, .6 if s == f else -.6), CYAN * .35, .1, 'glass')
    # a long table with seedlings, hanging baskets
    k.box(c, y + .78, b + .5, u1 - u0 - .3, .06, .62, HONEY, .5, .015); [k.box(u, y + .4, b + .5, .07, .74, .5, OAK, .6, .01) for u in (u0 + .3, c, u1 - .3)]
    for i in range(11): plantpot(k, u0 + .38 + i * .355, y + .81, b + .45 + .1 * (i % 2), .7 + .25 * (i % 3), leaf=[rgb('4fae7a'), rgb('d86a9a'), rgb('7fd0a0'), rgb('e0a04a')][i % 4])
    for i in range(3):
        u = u0 + .75 + i * 1.4; k.tube([(u, y + top - .1, mid), (u, y + 2.25, mid)], .007, DARK, n=4); plantpot(k, u, y + 1.98, mid, 1.05, leaf=[rgb('7fd0a0'), rgb('b88ad8'), rgb('4fae7a')][i])
    bulbs(k, [(u0, y + h - .04, f), (u1, y + h - .04, f)], 12, .12, .035); lit(k, c, y + .73, b + .83, u1 - u0 - .4, .02, .02, 1.3)
