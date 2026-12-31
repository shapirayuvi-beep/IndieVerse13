"""The player's own house on the square, the canal with its quay, the house boat and the night bus. Called by make_neon.py.
In the frame of the house u runs from its left corner to the right one (0 to 6.2), v is up, w points out into the square; the room lies at w below nought."""
import math

import numpy as np

import make_neon as m
from make_neon import AMBER, BLUE, CONC, CREAM, CYAN, DARK, LIME, NAVY, PINK, PLUM, RED, RUST, STEEL, TAU, TEAL, VIOLET, WHITE, awning, lantern, pipes, plantpot, rgb, tint, window

WOOD, OAK, HONEY, COPPER, PLASTER, NIGHT = (rgb(h) for h in ('5b3a34', '8a5a3c', 'b27a4c', 'c8784a', 'd8b996', '2c2540'))
W, HI, DEEP = 6.2, 2.95, 5.8
WIN, DOOR = (2.2, 1.62, 2.9, 1.8), (4.9, 1.16, .98)                 # middle and size of the big window; middle and radius of the door
HOME = (1.0, 0.0)
SOFT = [rgb(h) for h in ('c25f5a', '3f7f86', 'e0a04a', '7a5a9c', 'd98aa0', 'e6d6bc', '5f8a5a')]


def lit(k, u, v, w, su, sv, sw, how=1.4, t=0.): k.box(u, v, w, su, sv, sw, WHITE, 1, 0, 'home', (how, t))
def quad(k, P, n, col, a=.6, mat='wall', uv=None):
    P = np.array(P, float); q = [0, 1, 2, 0, 2, 3]; d = [np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[3] - P[0])]; U = np.array([(0, 0), (d[0], 0), (d[0], d[1]), (0, d[1])]) if uv is None else np.array(uv, float); k.put(mat, P[q], [n] * 6, U[q], np.append(col, a))
def boards(k, u0, u1, v0, v1, w, col, step=.22, thick=.05, a=.75, up=True):
    """planks side by side, no two of one shade"""
    n = max(1, round(((u1 - u0) if up else (v1 - v0)) / step))
    for i in range(n):
        c = tint(col, m.R.uniform(.72, 1.18)); j = m.R.uniform(-.006, .006)
        if up: s = (u1 - u0) / n; k.box(u0 + (i + .5) * s, (v0 + v1) / 2, w + j, s - .012, v1 - v0, thick, c, a, .008)
        else: s = (v1 - v0) / n; k.box((u0 + u1) / 2, v0 + (i + .5) * s, w + j, u1 - u0, s - .012, thick, c, a, .008)
def round_hole(k, u, v, r, u0, u1, v0, v1, w, col, a=.8, n=40, back=False):
    """a wall with a round opening"""
    P, N, U = [], [], []; s = -1 if back else 1
    for i in range(n):
        q = []
        for t in (i, i + 1):
            x, y = math.cos(t / n * TAU), math.sin(t / n * TAU); f = min(((u1 - u) if x > 0 else (u - u0)) / max(abs(x), 1e-6), ((v1 - v) if y > 0 else (v - v0)) / max(abs(y), 1e-6)); q += [(u + x * r, v + y * r, w), (u + x * f, v + y * f, w)]
        for j in (0, 1, 3, 0, 3, 2): P.append(q[j]); N.append((0, 0, s)); U.append(q[j][:2])
    k.put('wall', P, N, U, np.append(col, a))
def shade(k, u, v, w, r, col=None):
    """a lamp of cloth that hangs from the ceiling"""
    k.turn((u, v, w), [(r * .35, r * .75), (r, 0), (r * .97, 0), (r * .33, r * .72)], WHITE, 1, 'home', (.95, u * .3), 22); k.turn((u, v, w), [(0, r * .3), (r * .25, r * .2), (r * .2, 0), (0, -.02)], WHITE, 1, 'home', (2.2, 0), 12)
    k.tube([(u, v + r * .7, w), (u, v + r * .7 + .8, w)], .008, DARK, n=5)
def bulbs(k, pts, n, drop=.5, r=.05):
    a, b = np.array(pts[0], float), np.array(pts[1], float); P = [a * (1 - t) + b * t - np.array([0, drop * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, 18)]; k.tube(P, .008, DARK, n=4)
    for i in range(n): t = (i + .7) / (n + .4); q = a * (1 - t) + b * t - np.array([0, drop * 4 * t * (1 - t) + .07, 0]); k.ball(q, r, [AMBER, rgb('ff9a6a'), rgb('ffd9a0')][i % 3], 1, 'glow', (1.9, i * .23), 9)
def cushion(k, u, v, w, s, col, turn=0.): k.soft((u, v, w), (s, s * .8, s * .34) if turn == 0 else (s * .34, s * .8, s), col, .97, 3.2, n=22, wave=.004)


# ------------------------------------------------------------------ outside
def outside(k):
    m.R = np.random.default_rng(31); k.on('house_front', (8.8, 0, -20.6), 'X'); wu, wv, ws, wh = WIN; du, dv, dr = DOOR
    dark = rgb('4a3040')
    for (a, b, c, d) in ((0, wu - ws / 2, 0, HI), (wu + ws / 2, du - 1.02, 0, HI), (wu - ws / 2, wu + ws / 2, 0, wv - wh / 2), (wu - ws / 2, wu + ws / 2, wv + wh / 2, HI)): k.box((a + b) / 2, (c + d) / 2, -.1, b - a, d - c, .16, tint(dark, .8), .85); boards(k, a, b, c, d, .0, dark, .24)
    round_hole(k, du, dv, dr, du - 1.02, W, .02, HI, .0, tint(dark, 1.05)); k.box(W - .06, HI / 2, .03, .16, HI, .12, tint(dark, .7), .8, .02)
    # the door: round, in painted metal, a ring of light in our own colour
    k.turn((du, dv, 0), [(dr, -.2), (dr, .02), (dr + .1, .07), (dr + .2, .05), (dr + .22, 0)], tint(COPPER, .7), .35, n=48, axis=2); k.turn((du, dv, .07), [(dr + .07, 0), (dr + .1, .03), (dr + .13, 0)], WHITE, 1, 'home', (2.1, .3), 48, 2)
    # the big window and its deep frame
    for s in (-1, 1): k.box(wu + s * (ws / 2 + .05), wv, .04, .12, wh + .22, .2, OAK, .5, .02); k.box(wu, wv + s * (wh / 2 + .05), .04, ws + .22, .12, .2, OAK, .5, .02)
    for i in (1, 2): k.box(wu - ws / 2 + ws * i / 3, wv, .0, .05, wh, .06, OAK, .5, .01)
    k.box(wu, wv + .42, .0, ws, .05, .06, OAK, .5, .01); k.box(wu, wv, -.01, ws, wh, .012, CYAN * .6, .1, 0, 'glass'); k.box(wu, .56, .24, ws + .3, .22, .34, tint(COPPER, .5), .6, .03)
    for i in range(9): plantpot(k, wu - 1.35 + i * .337, .62, .25, .62 + .15 * (i % 3), leaf=[rgb('4fae7a'), rgb('d86a9a'), rgb('6ab0a0')][i % 3])
    lit(k, wu, wv + wh / 2 + .16, .16, ws + .1, .03, .03, 1.7)
    awning(k, du, 2.92, .06, 2.3, .95, rgb('b8493f'), rgb('e6d2ae')); k.box(du, .06, .5, 1.9, .12, 1.0, tint(CONC, .9), .8, .04); k.soft((du, .135, .5), (1.1, .03, .6), rgb('a8584a'), .98, 6, n=26)
    k.on('flap', (8.8, 0, -20.6), 'X'); k.box(3.79, 1.32, .15, .22, .13, .02, AMBER, 1, 0, 'glow', (2.2, .1)); k.on('house_front', (8.8, 0, -20.6), 'X')
    k.box(3.79, 1.3, .09, .3, .3, .1, tint(COPPER, .9), .35, .03); k.box(3.79, 1.42, .16, .26, .02, .05, COPPER, .3)
    for u, s in ((3.75, .9), (6.0, 1.5)): plantpot(k, u, .0, .45, s)
    lantern(k, 3.79, 2.25, .32, .15, rgb('ffb060')); lantern(k, 6.02, 2.2, .3, .13, rgb('ff8a5a'))
    # the upper floor sits a little askew, as if it had been put on by hand
    M = k.M.copy(); o = k.o.copy(); a = .018; k.M = M @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); up = rgb('365a66')
    k.box(W / 2, HI + .03, .12, W + .3, .24, .56, tint(WOOD, .8), .7, .04); k.box(W / 2, HI + .95, .06, W, 1.8, .34, tint(up, .7), .8); boards(k, .05, W - .05, HI + .15, HI + 1.75, .25, up, .32, a=.65, up=False)
    for i in range(5): k.box(.12 + i * (W - .24) / 4, HI + .95, .31, .13, 1.7, .08, tint(WOOD, .9), .7, .02)
    for i in range(9): k.box(.35 + i * .69, HI - .1, .3, .1, .12, .4, tint(WOOD, .7), .7, .02)
    for u in (1.35, 4.25):
        k.box(u, HI + .98, .33, .98, 1.1, .1, OAK, .5, .03); k.pane(u, HI + .98, .395, .82, .94, rgb('ffc27a'), .21 if u < 2 else .77); k.box(u, HI + .98, .41, .04, .94, .03, OAK, .5); k.box(u, HI + 1.05, .41, .82, .04, .03, OAK, .5); k.box(u, HI + .38, .5, 1.1, .16, .28, tint(COPPER, .6), .6, .02)
        for i in range(4): plantpot(k, u - .4 + i * .27, HI + .44, .5, .6)
        for s in (-1, 1): boards(k, u + s * .72 - .19, u + s * .72 + .19, HI + .45, HI + 1.5, .36, rgb('c05a4a'), .1)
    lit(k, W / 2, HI - .12, .42, W, .025, .03, 1.5)
    k.M = M; k.o = o
    roof(k)
    # lanterns on cables, from the roof to the lamp of the square and down to the door
    bulbs(k, [(.2, 4.5, .5), (6.1, 4.65, .55)], 11, .32); bulbs(k, [(5.9, 4.5, .6), (8.2, 3.6, 2.2)], 5, .4); pipes(k, .1, 0, 4.6, .1, 1, COPPER)
def roof(k):
    k.on('house_roof', (8.8, 0, -20.6), 'X'); A, B, C = (.62, 4.52), (-2.7, 6.3), (-6.0, 4.35); tin = rgb('3d3560')
    for (w0, v0), (w1, v1), n in ((A, B, 9), (C, B, 9)):
        d = np.array([v1 - v0, w1 - w0]); L = np.linalg.norm(d); nn = np.array([0, abs(d[1]), abs(d[0]) * (1 if w0 > w1 else -1)]) / L
        for i in range(n):
            t0, t1 = i / n, (i + 1.12) / n; P = lambda t, u, h: np.array([u, v0 + (v1 - v0) * min(t, 1), w0 + (w1 - w0) * min(t, 1)]) + nn * h
            for j in range(10):
                if n == 9 and w0 < w1 and 3 <= i <= 6 and 1 <= j <= 3: continue                 # the slanted window over the bed
                u0, u1 = -.16 + j * .652, -.16 + (j + 1) * .652; c = tint(m.pick([tin, tin, rgb('4a3a66'), rgb('34465e'), rgb('5a3a50')]), m.R.uniform(.75, 1.2)); f = [P(t0, u0, .11), P(t0, u1, .11), P(t1, u1, .03), P(t1, u0, .03)]; quad(k, f, nn, c, .45); g = [P(t0, u0, .0), P(t0, u1, .0), P(t0, u1, .11), P(t0, u0, .11)]; quad(k, g, (0, -.3, 1 if w0 > w1 else -1), tint(c, .6), .6)
    k.tube([(-.2, 6.36, -2.7), (6.4, 6.36, -2.7)], .09, COPPER, .3, n=10); k.box(3.1, 4.5, .6, 6.7, .1, .12, tint(COPPER, .8), .4, .03)
    for u in (0, W): quad(k, [(u, 4.3, .2), (u, 4.3, -6), (u, 4.36, -6), (u, 6.25, -2.7)], (1 if u else -1, 0, 0), tint(WOOD, .7), .8); quad(k, [(u, 4.3, .2), (u, 6.25, -2.7), (u, 4.5, .55), (u, 4.3, .2)], (1 if u else -1, 0, 0), tint(WOOD, .7), .8)
    k.tube([(5.2, 5.2, -1.9), (5.2, 6.9, -1.9), (5.2, 7.1, -1.9)], [.2, .2, .26], tint(COPPER, .7), .45, n=14); k.turn((5.2, 7.25, -1.9), [(.34, 0), (.05, .22), (0, .22)], tint(COPPER, .6), .4, n=16)
    # a small terrace up there
    k.box(1.5, 5.62, -1.2, 2.3, .1, 1.7, tint(OAK, .8), .7, .02)
    for u in (.4, 2.6): k.box(u, 5.0, -.45, .1, 1.3, .1, WOOD, .7, .01)
    for i in range(9): k.box(.4 + i * .275, 5.98, -.38, .035, .66, .035, COPPER, .4)
    k.box(1.5, 6.32, -.38, 2.35, .05, .07, OAK, .5, .01); lit(k, 1.5, 5.6, -.33, 2.3, .03, .02, 1.5)
    for u, s in ((.6, 1.3), (2.4, 1.1), (1.9, .8)): plantpot(k, u, 5.67, -.62, s)
    k.soft((1.3, 5.9, -1.2), (.55, .16, .5), rgb('c25f5a'), .95, 4, n=20); k.box(1.3, 5.76, -1.2, .5, .14, .46, OAK, .7, .02); bulbs(k, [(.4, 7.0, -.4), (2.6, 7.0, -.4)], 6, .22)
    for u in (.4, 2.6): k.tube([(u, 5.6, -.4), (u, 7.05, -.4)], .02, DARK, n=6)


# ------------------------------------------------------------------ the room: everything in it is for somebody
def inside(k):
    m.R = np.random.default_rng(57); k.on('home_in', (8.8, 0, -20.6), 'X'); wu, wv, ws, wh = WIN; du, dv, dr = DOOR; b = -DEEP; wall = rgb('b98a68')
    for i in range(27): w0 = -.12 - i * .211; cut = m.R.uniform(1, 5); [k.box((a + c) / 2, .13, w0 - .1, c - a - .01, .07, .2, tint(OAK, m.R.uniform(.72, 1.15)), .5, .008) for a, c in ((.2, cut), (cut, W - .2))]
    def side(u, s):                                                                              # planks below, warm plaster above, a rail with small light between
        n = (s, 0, 0); quad(k, [(u, .1, b), (u, .1, -.1), (u, 4.4, -.1), (u, 4.4, b)], n, wall, .93); quad(k, [(u, 4.4, b), (u, 4.4, -.1), (u, 6.2, -2.7), (u, 6.2, -2.8)], n, wall, .93)
        for i in range(26): z = b + .11 + i * .22; k.box(u + s * .025, .62, z, .04, 1.0, .2, tint(WOOD, m.R.uniform(.8, 1.3)), .7, .008)
        k.box(u + s * .05, 1.15, b / 2, .09, .07, DEEP, OAK, .5, .015)
        for z in (-1.9, -3.7): k.box(u + s * .05, 2.7, z, .12, 5.2, .14, WOOD, .7, .02)
    side(.2, 1); side(W - .2, -1)
    quad(k, [(.2, .1, b), (W - .2, .1, b), (W - .2, 4.45, b), (.2, 4.45, b)], (0, 0, 1), tint(wall, .95), .93)
    for i in range(27): k.box(.31 + i * .215, .62, b + .025, .195, 1.0, .04, tint(WOOD, m.R.uniform(.8, 1.3)), .7, .008)
    k.box(W / 2, 1.15, b + .05, W - .4, .07, .09, OAK, .5, .015)
    # the ceiling follows the roof
    for (w0, v0), (w1, v1) in (((.1, 4.7), (-2.7, 6.12)), ((-2.7, 6.12), (b - .1, 4.32))):
        for i in range(8):
            t0, t1 = i / 8, (i + 1) / 8; back = w1 < -3
            for c0, c1 in (((.2, .5), (2.45, W - .2)) if back and 2 <= i <= 5 else ((.2, W - .2),)): quad(k, [(c0, v0 + (v1 - v0) * t0, w0 + (w1 - w0) * t0), (c1, v0 + (v1 - v0) * t0, w0 + (w1 - w0) * t0), (c1, v0 + (v1 - v0) * t1, w0 + (w1 - w0) * t1), (c0, v0 + (v1 - v0) * t1, w0 + (w1 - w0) * t1)], (0, -.87, .49 if back else -.49), tint(HONEY, m.R.uniform(.62, .85)), .7)
    for u in (.25, W / 2, W - .25): k.tube([(u, 4.62, .0), (u, 6.0, -2.7), (u, 4.25, b)], .09, WOOD, .7, n=6)
    # behind the slanted window: glass with rain on it, a thick frame
    a0, a1 = np.array([5.72, -3.45]), np.array([4.84, -5.0])
    for u in (.5, 2.45): k.tube([(u, *a0), (u, *a1)], .05, OAK, .5, n=6)
    for q in (a0, a1, (a0 + a1) / 2): k.tube([(.5, *q), (2.45, *q)], .04, OAK, .5, n=6)
    quad(k, [(.5, *a0), (2.45, *a0), (2.45, *a1), (.5, *a1)], (0, -.87, .5), CYAN * .5, .1, 'glass')
    front_inside(k); fire(k, 1.05, -3.1); kitchen(k); desk(k); loft(k); seats(k); shelves(k)
    shade(k, 3.3, 2.35, -2.25, .3); k.tube([(3.3, 3.2, -2.25), (3.3, 5.8, -2.25)], .01, DARK, n=5); bulbs(k, [(.3, 2.62, -3.02), (W - 1.3, 2.62, -3.02)], 12, .16, .035)
    k.turn((3.1, .172, -2.9), [(1.35, 0), (1.36, .012), (1.3, .02), (0, .02)], rgb('a8484a'), .99, n=44)
    for r, c in ((1.16, CREAM), (1.05, rgb('35606a')), (.72, AMBER * .85), (.62, rgb('a8484a')), (.3, CREAM), (.22, rgb('35606a'))): k.turn((3.1, .193, -2.9), [(r, 0), (r - .04, .002 + .003 * (1.2 - r)), (0, .003 + .003 * (1.2 - r))], c, .99, n=40)
def front_inside(k):
    """the front seen from the room; hidden together with it when we look in from the street"""
    k.on('house_front', (8.8, 0, -20.6), 'X'); wu, wv, ws, wh = WIN; du, dv, dr = DOOR; wall = rgb('b98a68')
    for (a, b, c, d) in ((.2, wu - ws / 2, .1, 4.7), (wu + ws / 2, du - 1.02, .1, 4.7), (wu - ws / 2, wu + ws / 2, .1, wv - wh / 2), (wu - ws / 2, wu + ws / 2, wv + wh / 2, 4.7), (du - 1.02, W - .2, HI, 4.7)): quad(k, [(a, c, -.19), (b, c, -.19), (b, d, -.19), (a, d, -.19)], (0, 0, -1), wall, .93)
    round_hole(k, du, dv, dr, du - 1.02, W - .2, .1, HI, -.19, wall, .93, back=True); k.turn((du, dv, -.19), [(dr - .02, .1), (dr, -.03), (dr + .12, -.04), (dr + .14, 0)], OAK, .5, n=44, axis=2)
    for s in (-1, 1): k.box(wu + s * (ws / 2 + .06), wv, -.22, .12, wh + .2, .1, OAK, .5, .02); k.soft((wu + s * (ws / 2 - .02), wv + .05, -.3), (.34, wh + .25, .12), rgb('b5654a'), .98, 5, n=26, wave=.012)
    k.tube([(wu - ws / 2 - .3, wv + wh / 2 + .16, -.32), (wu + ws / 2 + .3, wv + wh / 2 + .16, -.32)], .022, COPPER, .3, n=8); bulbs(k, [(wu - 1.4, wv + wh / 2 + .05, -.26), (wu + 1.4, wv + wh / 2 + .05, -.26)], 9, .12, .03)
    k.on('door', (8.8, 0, -20.6), 'X'); k.turn((du, dv, -.08), [(0, .05), (dr - .03, .05), (dr - .01, .03), (dr - .01, -.03), (dr - .03, -.05), (0, -.05)], rgb('a8433c'), .4, n=44, axis=2)      # the leaf of the door, with a round pane
    for s in (-1, 1): k.turn((du, dv + .28, -.08 + s * .05), [(.34, 0), (.37, s * .03), (.4, 0)], COPPER, .3, n=30, axis=2); k.disc(du, dv + .28, -.08 + .062, .34, rgb('ffc27a'), .3) if s > 0 else k.turn((du, dv + .28, -.142), [(.34, 0), (0, -.001)], rgb('ffce94'), 1, 'home', (.8, 0), 24, 2); k.ball((du - .66, dv - .1, -.08 + s * .1), .055, COPPER, .25, n=12)
    for a in range(8): q = a / 8 * TAU + .2; k.ball((du + math.cos(q) * (dr - .14), dv + math.sin(q) * (dr - .14), -.03), .03, COPPER, .3, n=8)
    k.on('home_in', (8.8, 0, -20.6), 'X')
def fire(k, u, w):
    """a small core of our own behind glass, in a stove of dark metal and tiles; we look at it from the chairs (towards smaller u)"""
    k.box(.62, .72, w, .72, 1.1, 1.3, tint(DARK, 1.3), .5, .05); k.box(.62, 1.31, w, .86, .1, 1.5, OAK, .5, .02); k.box(.72, .2, w, 1.0, .1, 1.6, tint(CONC, .8), .8, .02)
    for i in range(7):
        for j in range(5):
            if 1 <= i <= 5 and 1 <= j <= 3: continue
            k.box(.985, .34 + j * .19, w - .57 + i * .19, .02, .17, .17, tint([TEAL, rgb('4a7a86'), CREAM, rgb('2f5f70')][(i * 3 + j) % 4], m.R.uniform(.8, 1.2)), .25, .006)
    quad(k, [(.99, .44, w + .48), (.99, .44, w - .48), (.99, 1.0, w - .48), (.99, 1.0, w + .48)], (1, 0, 0), WHITE, 1, 'fire', [(0, 1), (1, 1), (1, 0), (0, 0)]); k.box(1.0, .72, w, .012, .58, .96, AMBER * .12, .1, 0, 'glass')
    for s in (-1, 1): k.box(1.0, .72, w + s * .49, .05, .64, .04, COPPER, .3, .01); k.box(1.0, .72 + s * .31, w, .05, .04, 1.0, COPPER, .3, .01)
    k.tube([(.5, 1.3, w), (.5, 2.2, w), (.5, 4.4, w)], .11, tint(COPPER, .75), .4, n=14); k.tube([(.5, 2.1, w), (.5, 2.2, w)], .14, COPPER, .3, n=14)
    lit(k, .9, .16, w, .4, .02, 1.3, .8)
    for i in range(7):                                                                           # small things on the shelf over it
        z = w - .6 + i * .2; c = SOFT[i % 7]
        if i % 3 == 0: k.turn((.62, 1.36, z), [(.04, 0), (.06, .05), (.035, .14), (.045, .18), (0, .17)], c, .3, n=14)
        elif i % 3 == 1: k.box(.6, 1.45, z, .03, .19, .14, HONEY, .5, .008); k.box(.618, 1.45, z, .01, .14, .1, tint(c, 1.2), .6)
        else: plantpot(k, .62, 1.36, z, .5)
    k.box(.24, 2.02, w, .04, .8, 1.1, HONEY, .5, .015); quad(k, [(.27, 1.66, w + .5), (.27, 1.66, w - .5), (.27, 2.38, w - .5), (.27, 2.38, w + .5)], (1, 0, 0), rgb('ff9a5a'), .3, 'screen', [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(5): k.tube([(1.0 + .13 * (i % 3), .24 + .1 * (i // 3), w - 1.02), (1.0 + .13 * (i % 3), .24 + .1 * (i // 3), w - .74)], .055, tint(OAK, .7 + .1 * i), .9, n=9)
def chair(k, u, w, turn, col):
    """a fat soft chair; turn: which way one looks from it, 0 along w"""
    M, o = k.M.copy(), k.o.copy(); k.o = o + M @ np.array([u, 0, w]); k.M = M @ np.array([[math.cos(turn), 0, math.sin(turn)], [0, 1, 0], [-math.sin(turn), 0, math.cos(turn)]])
    k.soft((0, .4, .03), (.74, .26, .74), col, .96, 4.5, n=30, wave=.004); k.soft((0, .74, -.36), (.86, .82, .28), tint(col, .92), .96, 3.6, n=30, wave=.004)
    for s in (-1, 1): k.soft((s * .43, .5, .02), (.22, .38, .8), tint(col, .95), .96, 3.4, n=26, wave=.004); [k.tube([(s * .32, .17, z), (s * .3, .3, z * .95)], [.022, .035], OAK, .5, n=8) for z in (-.3, .34)]
    cushion(k, .02, .68, -.16, .4, SOFT[2] if col is not SOFT[2] else SOFT[1]); k.M, k.o = M, o
def seats(k):
    chair(k, 2.62, -2.55, -math.pi / 2 - .28, SOFT[1]); chair(k, 2.62, -3.85, -math.pi / 2 + .28, SOFT[0])
    k.turn((2.6, .17, -3.2), [(.16, 0), (.18, .02), (.03, .04), (.03, .34), (.24, .36), (.25, .39), (0, .39)], OAK, .4, n=24); k.turn((2.56, .56, -3.16), [(.035, 0), (.045, .02), (.05, .09), (.045, .09), (.04, .03), (0, .03)], CREAM, .2, n=16)
    wu, wv, ws, wh = WIN; k.box(wu, .36, -.52, ws + .5, .4, .62, tint(OAK, .85), .6, .02)          # the deep seat in the window
    for i in range(3): k.box(wu - 1.05 + i * 1.05, .36, -.838, .9, .3, .02, tint(OAK, 1.1), .5, .01); k.ball((wu - 1.05 + i * 1.05, .38, -.86), .025, COPPER, .3, n=8)
    k.soft((wu, .62, -.52), (ws + .44, .16, .62), rgb('a8584a'), .98, 8, n=44, wave=.004)
    for u, c, s in ((.88, SOFT[1], .46), (1.22, SOFT[2], .38), (3.5, SOFT[3], .46), (3.2, SOFT[4], .36)): cushion(k, u, .84, -.33, s, c)
    k.soft((2.45, .72, -.56), (.95, .07, .56), rgb('4f7a86'), .98, 5, n=40, wave=.012); k.box(1.85, .73, -.6, .2, .04, .27, RED * .8, .7, .005); k.box(1.86, .765, -.61, .19, .03, .26, NAVY * 1.6, .7, .005)
def kitchen(k):
    """along the right wall, straight ahead when we come in: kettle, noodle pot, cups"""
    r = W - .2; z0, z1 = -1.4, -2.95; c = (z0 + z1) / 2; k.box(r - .3, .56, c, .58, .82, z0 - z1, rgb('3f6a70'), .5, .02); k.box(r - .32, 1.0, c, .68, .07, z0 - z1 + .08, HONEY, .35, .02)
    for i in range(3): z = z0 - .27 - i * .505; k.box(r - .6, .56, z, .03, .7, .45, rgb('4a7d82'), .45, .012); k.ball((r - .63, .8, z + .12), .022, COPPER, .3, n=8)
    k.box(r - .33, 1.05, -1.95, .5, .03, .55, DARK, .4, .01); k.turn((r - .33, 1.065, -1.95), [(.19, 0), (.19, .008), (.15, .008), (.15, 0)], WHITE, 1, 'home', (1.6, .2), 24)
    k.turn((r - .33, 1.08, -1.95), [(.14, 0), (.2, .03), (.21, .12), (.15, .24), (.06, .28), (.06, .3), (0, .31)], COPPER, .18, n=26); k.ball((r - .33, 1.41, -1.95), .028, DARK, .4, n=9); k.tube([(r - .5, 1.17, -1.95), (r - .6, 1.24, -1.95), (r - .66, 1.35, -1.95)], [.04, .03, .02], COPPER, .2, n=9, curve=8); k.tube([(r - .2, 1.3, -1.95), (r - .16, 1.52, -1.95), (r - .4, 1.55, -1.95), (r - .5, 1.32, -1.95)], .014, DARK, .4, n=7, curve=14)
    k.turn((r - .33, 1.04, -2.6), [(.18, 0), (.21, .02), (.22, .2), (.24, .22), (.22, .23), (.19, .2), (.19, .05), (0, .05)], RED * .85, .25, n=26); k.turn((r - .33, 1.2, -2.6), [(.19, 0), (0, .015)], rgb('ffd27a'), .5, n=20)
    for i in range(3): k.turn((r - .48 + .13 * (i % 2), 1.035, -2.28 - i * .02), [(.03, 0), (.045, .03), (.05, .09), (.045, .09), (.035, .02), (0, .02)], SOFT[i + 1], .2, n=14)
    for j in range(2):
        y = 1.72 + j * .42; k.box(r - .16, y, c, .3, .04, 1.55, HONEY, .5, .01)
        for i in range(6): z = z0 - .17 - i * .24; q = (i + j) % 3; col = SOFT[(i * 2 + j) % 7]; k.turn((r - .16, y + .02, z), [[(.05, 0), (.06, .02), (.06, .15), (.045, .17), (.05, .2), (0, .2)], [(.05, 0), (.08, .04), (.09, .08), (.08, .08), (.05, .03), (0, .03)], [(.035, 0), (.05, .02), (.05, .12), (.02, .17), (.02, .24), (0, .24)]][q], col, .25, n=14)
    for i in range(4): z = z0 - .3 - i * .32; k.tube([(r - .28, 1.7, z), (r - .28, 1.62, z)], .006, COPPER, n=5); k.turn((r - .28, 1.5, z), [(.03, 0), (.045, .03), (.045, .1), (.04, .1), (.035, .02), (0, .02)], SOFT[(i + 3) % 7], .2, n=12)
    lit(k, r - .3, 1.695, c, .05, .02, 1.45, 1.5); k.box(r - .02, 1.4, c, .03, .5, 1.55, CREAM * .85, .3)
    for i in range(7): k.box(r - .042, 1.4, z0 - .17 - i * .2, .01, .48, .185, tint([CREAM, rgb('8ab0b0'), CREAM, rgb('c8906a')][i % 4], .85), .25, .004)
def desk(k):
    """against the back wall: the old round computer that letters come to"""
    b = -DEEP; u = 2.05; k.box(u, .78, b + .36, 1.7, .06, .68, HONEY, .4, .02)
    for s in (-1, 1): k.box(u + s * .72, .45, b + .34, .2 if s > 0 else .06, .62, .56, tint(OAK, .9), .6, .01)
    for i in range(3): k.box(u + .72, .28 + i * .2, b + .63, .17, .16, .02, HONEY, .5, .008); k.ball((u + .72, .28 + i * .2, b + .65), .015, COPPER, .3, n=7)
    k.soft((u - .12, 1.1, b + .33), (.72, .6, .5), CREAM * .92, .4, 3.0, n=34); k.turn((u - .12, 1.12, b + .565), [(.25, .03), (.27, .035), (.28, .0)], tint(CREAM, .7), .4, n=30, axis=2)
    k.disc(u - .12, 1.12, b + .588, .245, rgb('ffb870'), .62, mat='screen'); k.box(u - .12, .82, b + .33, .4, .06, .34, tint(CREAM, .7), .5, .02); k.box(u - .12, .83, b + .6, .56, .03, .18, CREAM * .8, .5, .01)
    for j in range(3):
        for i in range(10): k.box(u - .35 + i * .051, .853, b + .55 + j * .05, .04, .018, .038, [CREAM, RED * .8, TEAL][(i * 5 + j) % 9 // 4], .5)
    k.tube([(u + .55, .81, b + .2), (u + .55, 1.25, b + .22), (u + .38, 1.38, b + .36)], .014, COPPER, .3, n=7, curve=10); k.turn((u + .36, 1.3, b + .38), [(.11, 0), (.05, .1), (0, .12)], TEAL, .3, n=18); k.turn((u + .36, 1.3, b + .38), [(.1, 0), (0, .01)], WHITE, 1, 'home', (2., .1), 14)
    k.turn((u + .3, .81, b + .55), [(.035, 0), (.045, .02), (.05, .09), (.045, .09), (.035, .02), (0, .02)], RED * .8, .2, n=14); [k.box(u - .72, .83 + i * .028, b + .4, .22, .024, .3, SOFT[i], .8, .004) for i in range(4)]
    k.turn((u - .1, .17, b + 1.12), [(.24, 0), (.24, .02), (.04, .05), (.04, .3), (.22, .33), (.25, .38), (.22, .42), (0, .43)], SOFT[3], .9, n=22)
    for i in range(5): k.box(u - .7 + i * .3, 1.62 + .12 * (i % 2), b + .02, .2, .15, .008, [CREAM, rgb('ffd08a'), rgb('a8d8d0'), rgb('f0b0b8')][i % 4], .9, 0)
def shelves(k):
    """on the back wall, right of the desk: for what we find"""
    b = -DEEP; u0, u1 = 3.25, 4.75
    for s in (u0, u1): k.box(s, 1.25, b + .18, .05, 2.2, .34, OAK, .6, .01)
    for j in range(5):
        y = .22 + j * .5; k.box((u0 + u1) / 2, y, b + .18, u1 - u0, .04, .34, HONEY, .5, .01)
        if j == 4: break
        u = u0 + .1
        while u < u1 - .15:
            q = int(m.R.integers(5)); c = SOFT[int(m.R.integers(7))]
            if q < 3: n = int(m.R.integers(3, 6)); [k.box(u + i * .05, y + .15 + .02 * (i % 2), b + .17, .042, .26 + .04 * (i % 2), .2, tint(SOFT[(i * 3 + n) % 7], m.R.uniform(.6, 1)), .8, .005) for i in range(n)]; u += n * .05 + .06
            elif q == 3: plantpot(k, u + .08, y + .02, b + .18, .6); u += .24
            else: k.turn((u + .08, y + .02, b + .18), [(.04, 0), (.075, .05), (.06, .13), (.03, .17), (.04, .2), (0, .2)], c, .25, n=14); u += .22
    lit(k, (u0 + u1) / 2, 2.19, b + .33, u1 - u0 - .1, .015, .015, 1.2)
def loft(k):
    """the bed under the slanted window; steep stairs along the right wall"""
    y, f = 2.78, -3.05; k.box(2.55, y - .05, (f - DEEP) / 2, 4.7, .12, DEEP + f, tint(OAK, .9), .6, .01)
    for i in range(6): k.box(2.55, y + .02, f - .22 - i * .46, 4.7, .03, .44, tint(HONEY, m.R.uniform(.7, .95)), .5, .006)
    k.box(2.55, y - .12, f + .02, 4.75, .22, .12, WOOD, .6, .02); lit(k, 2.55, y - .24, f + .03, 4.6, .02, .03, 1.2); k.box(4.85, 1.4, f - .06, .13, 2.7, .13, WOOD, .7, .02)
    for i in range(16):
        if i < 16: k.box(.35 + i * .29, y + .42, f + .02, .035, .76, .035, tint(OAK, 1.1), .5, .006)
    k.box(2.5, y + .82, f + .02, 4.6, .06, .08, HONEY, .4, .015); k.box(4.85, y + .4, f, .1, .9, .1, OAK, .6, .015)
    r = W - .2                                                                                   # the stairs
    for i in range(9): t = (i + .5) / 9; k.box(r - .48, .17 + (y - .14) * (i + 1) / 9.6, -3.72 - t * 1.85, .78, .05, .27, HONEY, .5, .01)
    for s in (-.9, -.07): k.tube([(r + s, .2, -3.58), (r + s, y, -5.6)], .05, WOOD, .6, n=6)
    k.tube([(r - .92, 1.1, -3.58), (r - .92, y + .85, -5.5)], .025, COPPER, .3, n=8); [k.tube([(r - .92, .2 + t * 2.6, -3.58 - t * 2.0), (r - .92, 1.1 + t * 2.5, -3.58 - t * 1.95)], .014, COPPER, .3, n=6) for t in (.02, .5, .97)]
    # the bed lies along the back, its head to the left
    y += .04; b = -DEEP; k.box(1.5, y + .16, b + .68, 2.35, .26, 1.24, WOOD, .6, .03); k.box(.36, y + .48, b + .68, .1, .8, 1.3, OAK, .5, .04); k.soft((1.52, y + .38, b + .68), (2.24, .26, 1.18), CREAM, .97, 7, n=36)
    k.soft((1.84, y + .47, b + .70), (1.64, .3, 1.3), rgb('b5504a'), .98, 5.5, n=64, wave=.011); k.soft((1.16, y + .56, b + .70), (.36, .16, 1.32), rgb('f0dcb8'), .98, 4.5, n=36, wave=.006); k.soft((.72, y + .6, b + .68), (.44, .24, .84), CREAM, .98, 3, n=28, wave=.005); k.soft((.64, y + .72, b + .42), (.34, .3, .36), SOFT[2], .98, 3, n=22)
    for i in range(12): k.box(1.45 + .33 * (i % 4), y + .625, b + .3 + .33 * (i // 4), .12, .012, .12, [rgb('f0dcb8'), SOFT[1], SOFT[2]][i % 3], .96)
    k.box(2.95, y + .24, b + .3, .42, .44, .42, HONEY, .5, .02); k.box(2.95, y + .24, b + .52, .34, .34, .02, OAK, .5, .01); shade_lamp(k, 2.95, y + .46, b + .3); k.box(3.05, y + .48, b + .42, .15, .03, .2, SOFT[1], .7, .004)
    k.box(4.0, y + .3, b + .28, 1.2, .55, .46, tint(OAK, 1.05), .55, .03); k.soft((4.0, y + .63, b + .28), (1.16, .14, .46), SOFT[3], .97, 6, n=26); plantpot(k, 4.45, y, b + .78, 1.2)
    k.turn((3.3, y + .005, b + 1.6), [(.62, 0), (.6, .014), (0, .016)], rgb('4f7a86'), .99, n=32); k.turn((3.3, y + .02, b + 1.6), [(.45, 0), (.41, .003), (0, .004)], CREAM, .99, n=32); bulbs(k, [(.3, y + 1.55, b + .2), (4.9, y + 1.5, b + .2)], 12, .14, .032)
def shade_lamp(k, u, v, w): k.turn((u, v, w), [(.07, 0), (.08, .02), (.02, .04), (.02, .16), (0, .16)], COPPER, .3, n=16); k.turn((u, v + .15, w), [(.13, 0), (.08, .16), (.075, .16), (.12, 0)], WHITE, 1, 'home', (1.2, .4), 18)


# ------------------------------------------------------------------ steps, quay, basin, bridge
LOW, SEA = -1.2, -1.75
def canal(k):
    m.R = np.random.default_rng(71); st = rgb('6a6684')
    k.on('rail', (0, 0, -23.5))
    for s in (-1, 1):                                                                            # the railing has a gap where the steps begin
        a, b = 1.5, 9.0; c = s * (a + b) / 2; k.box(c, -.6, -.05, b - a, 1.2, .3, tint(st, .7), .9, .02); k.glow(c, -.06, -.24, b - a, .05, .03, CYAN, 1.8)
        for i in range(9): k.box(s * (a + .05 + i * .93), .5, 0, .09, 1.0, .09, STEEL, .3, .02)
        k.box(c, 1.03, 0, b - a + .1, .09, .16, STEEL, .3, .03); k.glow(c, .96, 0, b - a, .025, .03, CYAN, 1.5); [k.box(c, y, 0, b - a, .03, .03, STEEL, .3) for y in (.35, .65)]
        k.box(s * 1.5, .55, 0, .26, 1.2, .26, tint(st, .9), .7, .03); lantern(k, s * 1.5, 1.42, 0, .15, rgb('ffb060')); m.lamp(k, s * 4.5, .2, 0)
        for i in range(7): x = s * (2.2 + i * 1.0); k.box(x, -.6, -.22, .9, 1.02, .04, tint(st, m.R.uniform(.6, .9)), .9, .015)
        for i in range(3): x = s * (2.6 + i * 2.3); k.tube([(x, -.02, -.3), (x + .2, -.4, -.34), (x - .1, -.95, -.3)], [.02, .04, .01], rgb('3f8a6a'), .8, n=5, curve=10); [k.ball((x + m.R.uniform(-.25, .25), -.1 - .13 * q, -.33), .07, tint(rgb('4fae7a'), m.R.uniform(.6, 1.2)), .8, n=7) for q in range(6)]
    k.box(0, -.2, .12, 3.0, .39, .5, tint(st, .95), .75, .02)
    for i in range(6): t = (i + 1) / 6; k.box(0, LOW * t - .15, -.1 - (i + .5) * .32, 2.9, .3, .34, tint(st, .95 + .05 * (i % 2)), .75, .02); k.glow(0, LOW * t - .02, -.1 - i * .32 - .325, 2.7, .025, .015, AMBER, 1.1, i * .1)
    for s in (-1, 1): k.box(s * 1.56, -.55, -1.1, .2, 1.3, 2.0, tint(st, .8), .8, .03); k.tube([(s * 1.5, .95, -.05), (s * 1.5, .95 + LOW, -2.1)], .035, STEEL, .3, n=8); k.box(s * 1.5, LOW + .45, -2.1, .09, .95, .09, STEEL, .3, .02)
    k.on('quay', (0, LOW, -26.8))                                                                # stone slabs, a strip of light at the edge
    for i in range(15):
        for j in range(3): k.box(-8.4 + (i + .5) * 1.12 + (.5 if j % 2 else 0) * .3, -.1, 1.0 - j * .98, 1.1, .2, .96, tint(st, m.R.uniform(.62, .95)), m.R.uniform(.35, .8), .015)
    for s in (-1, 1):                                                                            # and the ground beside the steps
        for i in range(7):
            for j in range(2): k.box(s * (1.68 + (i + .5) * 1.03), -.1, 1.98 + j * .98, 1.01, .2, .96, tint(st, m.R.uniform(.62, .95)), m.R.uniform(.35, .8), .015)
        k.crate(s * 7.9, .3, 2.7, .6, RUST if s > 0 else TEAL); [plantpot(k, s * x, 0, 2.85, z) for x, z in ((2.2, 1.2), (6.9, 1.5))]
    k.box(0, -.1, -1.55, 17.4, .22, .3, tint(st, 1.15), .6, .03); k.glow(0, -.12, -1.715, 17, .035, .02, CYAN, 1.6); k.box(0, -.75, -1.6, 17.4, 1.2, .2, tint(st, .5), .8, .02)
    for x in (-1.9, 5.4): k.turn((x, 0, -1.2), [(.15, 0), (.17, .03), (.11, .08), (.1, .3), (.17, .36), (.17, .42), (0, .46)], tint(DARK, 1.6), .35, n=18)
    k.tube([(-1.9, .28, -1.2), (-2.3, .1, -1.7), (-3.0, -.3, -2.6)], .025, rgb('c8a878'), .95, n=6, curve=14)
    k.box(4.0, .44, .7, 1.9, .07, .48, HONEY * .9, .5, .02); k.box(4.0, .82, .95, 1.9, .4, .05, HONEY * .9, .5, .02); [k.box(4.0 + s * .8, .22, .72, .07, .44, .44, DARK, .5, .01) for s in (-1, 1)]
    for x in (-7.6, 1.95 + .4, 7.7): k.turn((x, 0, .95), [(.1, 0), (.1, .06), (.035, .1), (.035, 1.75), (0, 1.75)], DARK, .4, n=10); lantern(k, x, 1.55, .72, .15, rgb('ff8a5a')); k.tube([(x, 1.7, .95), (x, 1.92, .85), (x, 1.88, .72)], .02, DARK, n=6, curve=8)
    for x, s in ((-8.0, 1.6), (-6.9, 1.2), (8.0, 1.7), (6.9, 1.3), (2.5, 1.0)): plantpot(k, x, 0, .5, s)
    for x, y, s in ((-5.6, 0, .5), (-5.05, 0, .42), (-5.4, .5, .36)): k.crate(x, y + s / 2, .75, s, [RUST, TEAL, rgb('8a7a55')][int(s * 50) % 3])
    k.on('basin', (0, SEA, -32.7))
    for s in (-1, 1):                                                                            # its two sides: walls, small gardens on them, houses' backs with windows
        k.box(s * 7.35, .1, 0, .7, 1.7, 9.4, tint(st, .6), .85, .04); k.glow(s * 6.99, .62, 0, .02, .035, 9.2, PINK if s < 0 else CYAN, 1.5); [plantpot(k, s * 7.35, .95, -3.8 + i * 1.5, m.R.uniform(1.0, 1.7), leaf=m.pick([rgb('4fae7a'), rgb('3f9aa0'), rgb('b05aa8')])) for i in range(6)]
        k.on('basin', (s * 8.0, SEA, -28.2 if s > 0 else -37.4), 'x' if s < 0 else 'X'); c = rgb('3a3560') if s < 0 else rgb('52405e')
        if s > 0: k.on('basin', (8.0, SEA, -37.4), 'X')
        h = 9.0 if s < 0 else 7.0; k.box(4.6, h / 2, -1.5, 9.2, h, 3, c, .9, .05)
        for i in range(4):
            for j in range(2 if s > 0 else 3): window(k, 1.2 + i * 2.25, 3.0 + j * 2.1, .02, 1.2, 1.2); k.glow(1.2 + i * 2.25, 2.1 + j * 2.1, .06, 1.6, .03, .03, [AMBER, PINK, CYAN][(i + j) % 3], 1.4, i * .2)
        pipes(k, 4.4, .5, h, .02, 2); k.box(4.6, h + .1, -1.4, 9.4, .25, 3.3, tint(c, .7), .9, .04); k.on('basin', (0, SEA, -32.7))
    k.on('bridge2', (0, SEA, -38.3)); n = 16                                                     # a low arch at the far end
    for i in range(n):
        a0, a1 = [math.pi * (t / n) for t in (i, i + 1)]; P = lambda a, r: (-math.cos(a) * r * 1.9, math.sin(a) * r * .78); (x0, y0), (x1, y1) = P(a0, 3.3), P(a1, 3.3); (X0, Y0), (X1, Y1) = P(a0, 3.75), P(a1, 3.75); c = tint(st, m.R.uniform(.7, 1.05))
        for s in (-1, 1): quad(k, [(x0, y0, s * 1.0), (x1, y1, s * 1.0), (X1, Y1, s * 1.0), (X0, Y0, s * 1.0)], (0, 0, s), c, .8)
        quad(k, [(x0, y0, 1), (x1, y1, 1), (x1, y1, -1), (x0, y0, -1)], (0, -1, 0), tint(c, .6), .8); quad(k, [(X0, Y0, 1), (X1, Y1, 1), (X1, Y1, -1), (X0, Y0, -1)], (0, 1, 0), c, .8); k.tube([(X0, Y0 - .1, 1.04), (X1, Y1 - .1, 1.04)], .025, AMBER, 1, 'glow', (1.7, i * .1), 5)
        if i % 2 == 0: k.box(X0, Y0 + .4, .95, .07, .8, .07, STEEL, .3, .01); k.box(X0, Y0 + .4, -.95, .07, .8, .07, STEEL, .3, .01)
        for s in (-1, 1): k.tube([(X0, Y0 + .82, s * .95), (X1, Y1 + .82, s * .95)], .035, STEEL, .3, n=6)
    for x in (-3.4, 0, 3.4): y = math.sin(math.acos(min(1, abs(x) / 7.2))) * 2.9; lantern(k, x, y + 1.15, .95, .16, rgb('ffa050'))
    k.on('edge')
    for i in range(260):                                                                         # and behind it the water has not been thought of yet
        t = m.R.random() ** 1.5; s = .5 * (1 - t) * m.R.uniform(.5, 1.1) + .1; p = (m.R.uniform(-7, 7), SEA - .3 + m.R.uniform(-1.2, 3.2) * t, -40.5 - t * 13); k.box(*p, s, s, s, m.pick([rgb('1c4a66'), NAVY, rgb('24607a'), PLUM]), .3)
        if m.R.random() < .4: k.glow(p[0], p[1] + s / 2, p[2], s * .8, .012, s * .8, m.pick([CYAN, PINK, BLUE]), .9, i * .1)


# ------------------------------------------------------------------ what comes on the first evening
def boat(k):
    """Heron's house boat: a hull of dark planks, a cabin with a round roof, a small deck. Its length runs along x, nought is the water"""
    m.R = np.random.default_rng(83); k.on('boat'); hull = rgb('8a3f45'); n = 22; sec = lambda t: (.98 * (1 - abs(2 * t - 1) ** 3.2) ** .6 + .02, .16 * abs(2 * t - 1) ** 2.5)
    for i in range(n):
        for j in range(6):
            q = []
            for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): t = a / n; wd, rise = sec(t); h = b / 6; q.append(((t - .5) * 4.4, -.45 + h * 1.0 + rise * h * 1.6, wd * (.62 + .38 * h ** .6)))
            for s in (1, -1): quad(k, [(x, y, z * s) for x, y, z in q], (0, -.2, s), tint(hull if j != 4 else CREAM, .85 + .1 * (j % 2)), .5)
    for i in range(20): t = (i + .5) / 20; wd, rise = sec(t); k.box((t - .5) * 4.3, .5, 0, .2, .05, wd * 1.94, tint(OAK, m.R.uniform(.8, 1.15)), .6, .006)
    for s in (-1, 1): k.tube([((t - .5) * 4.4, .58 + sec(t)[1] * 1.6, s * sec(t)[0]) for t in np.linspace(0.01, .99, 24)], .045, HONEY, .4, n=8); k.tube([((t - .5) * 4.4, .3 + sec(t)[1] * 1.4, s * (sec(t)[0] + .02)) for t in np.linspace(.05, .95, 24)], .014, CYAN, 1, 'glow', (1.7, .3), 5)
    c = rgb('2f6f78')
    for s in (-1, 1): boards(k, -1.35, 1.05, .55, 1.6, s * .68, c, .2) if s > 0 else [k.box(-1.35 + .1 + i * .2, 1.07, -.68, .19, 1.05, .05, tint(c, m.R.uniform(.75, 1.15)), .7, .006) for i in range(12)]
    for u in (-1.35, 1.05): [k.box(u, 1.07, -.6 + i * .2, .05, 1.05, .19, tint(c, m.R.uniform(.75, 1.15)), .7, .006) for i in range(7)]
    N = 12
    for i in range(N):
        a0, a1 = -1.25 + 2.5 * i / N, -1.25 + 2.5 * (i + 1) / N; P = lambda a: (1.28 + .62 * math.cos(a), .86 * math.sin(a)); (y0, z0), (y1, z1) = P(a0), P(a1); mid = (a0 + a1) / 2; quad(k, [(-1.55, y0, z0), (1.25, y0, z0), (1.25, y1, z1), (-1.55, y1, z1)], (0, math.cos(mid), math.sin(mid)), tint(rgb('d8a24a'), .8 + .15 * (i % 2)), .5); [quad(k, [(u, 1.55, 0), (u, y0, z0), (u, y1, z1), (u, 1.55, 0)], (1 if u > 0 else -1, 0, 0), tint(c, .8), .7) for u in (-1.36, 1.06)]
    for u in (-.75, .35):
        for s, z in ((1, .71), (-1, -.71)): k.turn((u, 1.12, z), [(.2, 0), (.24, s * .03), (.27, 0)], COPPER, .3, n=26, axis=2); k.turn((u, 1.12, z), [(.2, s * .01), (0, s * .012)], rgb('ffc27a'), 1, 'glow', (1.1, u), 20, 2)
    k.box(1.09, 1.0, 0, .05, .95, .52, rgb('b8493f'), .5, .02); k.box(1.12, 1.18, 0, .02, .28, .3, rgb('ffc27a'), 1, 0, 'glow', (1.1, .2)); k.tube([(-.9, 1.8, .2), (-.9, 2.4, .2)], [.08, .1], tint(DARK, 1.5), .5, n=10)
    k.tube([(1.75, .55, 0), (1.75, 2.5, 0)], .03, OAK, .5, n=7); bulbs(k, [(1.75, 2.45, 0), (-1.4, 1.95, 0)], 7, .15, .045); lantern(k, 1.75, 2.3, .22, .12, rgb('ff9a5a'))
    for x, z, s in ((-1.75, .3, 1.0), (-1.7, -.3, .8), (1.5, -.5, .7)): plantpot(k, x, .55, z, s)
    k.turn((1.4, .55, .5), [(.13, 0), (.16, .03), (.17, .2), (.15, .2), (.14, .03), (0, .03)], rgb('7a93a8'), .3, n=16); k.tube([(-.2, 1.95, .35), (1.0, 1.95, .3)], .014, HONEY, n=5)
def bus(k):
    """the night bus: short, round, with sleepy lamps. It floats a hand above the ground; it looks along -x, its door is on the side towards -z"""
    m.R = np.random.default_rng(91); k.on('bus'); a, b = rgb('34508a'), rgb('e8c878'); L, H, D = 3.9, 1.95, 1.9; y = .36
    k.soft((0, y + H / 2, 0), (L, H, D), a, .3, 5.2, n=56); k.soft((0, y + .42, 0), (L + .04, .72, D + .04), b, .35, 5.2, n=56); k.soft((0, y + H - .02, 0), (L * .86, .3, D * .8), tint(b, .95), .4, 4, n=40)
    for s in (-1, 1):
        for i in range(4):
            x = -1.35 + i * .82
            if s < 0 and i == 2: continue
            k.soft((x, y + 1.28, s * (D / 2 - .01)), (.66, .62, .06), DARK, .2, 5, n=20); k.soft((x, y + 1.28, s * (D / 2 + .012)), (.56, .52, .04), rgb('ffc88a'), 1, 5, 'glow', (.85, i * .3), 18); k.box(x, y + 1.5, s * (D / 2 + .035), .56, .1, .012, rgb('b8493f'), .9, .004)
        k.tube([(-1.8, y + .8, s * (D / 2 + .03)), (1.8, y + .8, s * (D / 2 + .03))], .018, CYAN, 1, 'glow', (1.8, .1), 5)
    k.soft((.29, y + .88, -(D / 2 + .01)), (.72, 1.5, .07), rgb('b8493f'), .4, 5, n=24); k.soft((.29, y + 1.22, -(D / 2 + .035)), (.46, .55, .05), rgb('ffc88a'), 1, 5, 'glow', (1.0, .2), 18); k.box(.29, y - .12, -(D / 2 + .16), .8, .06, .34, STEEL, .4, .015); k.ball((.52, y + .82, -(D / 2 + .07)), .035, COPPER, .3, n=8)
    k.soft((-L / 2 + .03, y + 1.25, 0), (.12, .72, 1.5), DARK, .12, 5, n=26); k.soft((-L / 2 - .01, y + 1.25, 0), (.1, .6, 1.36), rgb('ffb870'), 1, 5, 'glow', (.5, .4), 22)
    for s in (-1, 1): k.soft((-L / 2 - .02, y + .48, s * .62), (.12, .3, .3), WHITE, 1, 2.2, 'glow', (2.0, .1), 16); k.soft((-L / 2 - .07, y + .56, s * .62), (.09, .19, .33), tint(b, .9), .4, 2.6, n=16); k.soft((L / 2 + .0, y + .5, s * .68), (.07, .16, .16), RED, 1, 2.2, 'glow', (1.7, .3), 12)      # lids: it is nearly asleep
    k.box(-L / 2 + .15, y + H + .16, 0, .14, .3, 1.1, DARK, .3, .03); k.box(-L / 2 + .07, y + H + .16, 0, .012, .2, .98, AMBER, 1, 0, 'glow', (1.3, .5))
    for x in (-1.2, 1.2): k.soft((x, y - .1, 0), (.9, .14, 1.5), tint(DARK, 1.4), .4, 4, n=22); k.soft((x, y - .18, 0), (.7, .05, 1.2), CYAN, 1, 4, 'glow', (2.2, x), 18)
    for x, z, c, s in ((.5, 0, RUST, .42), (1.0, .2, TEAL, .36), (1.05, -.3, rgb('8a7a55'), .3)): k.crate(x, y + H + .1 + s / 2, z, s, c)
    k.tube([(.1, y + H + .2, .4), (1.3, y + H + .24, .42)], .09, rgb('b8493f'), .95, n=9); bulbs(k, [(-1.6, y + H + .1, -.98), (1.7, y + H + .1, -.98)], 9, .1, .035); plantpot(k, -.3, y + H + .1, -.2, .8)
