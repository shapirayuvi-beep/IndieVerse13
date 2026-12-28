"""What stands in the Clockwork Observatory: gears that mesh, the great clock, the orrery and its planets, the great telescope on its deck, the lever, desks, globes, ladders."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from rooms import *
reset(); made = []; R = random.Random(9)
br = pal.brass; cop = pal.copper; fe = pal.iron; wal = wood('cwal', '#5d3b26', '#2b1a12', '#8a5c3a', bump=.004).m; wal2 = wood('cwal2', '#74492c', '#3a2316', '#9c6b44', bump=.004).m; en = clay('enam', '#1d4166', glaze=.75).m; en2 = clay('enam2', '#2f6f7c', glaze=.75).m; iv = clay('ivory', '#d8c9a4', glaze=.5).m; mb = stone('cdark', '#2c4652', '#182a34', '#47666f', mossy=False, bump=.002).m; ma = stone('cmarb', '#b9b0a0', '#8d8474', '#d6cfc0', mossy=False, bump=.002).m; rope = pal.rope
def wheel(N, m, t, mat, spokes=5, hub=None):
    """a gear standing in the x-z plane with its middle at the origin: N teeth, m metres of radius for two teeth; a tooth points along +x"""
    r = N * m / 2; bm = bmesh.new(); pts = []
    for i in range(N):
        a = tau * i / N; p = tau / N
        for da, rr in ((-.30, r - m * 1.15), (-.235, r - m * .3), (-.12, r + m * .9), (.12, r + m * .9), (.235, r - m * .3), (.30, r - m * 1.15)): pts.append((a + da * p, rr))
    ri = r - m * 2.6; fr, bk, fi, bi = [], [], [], []
    for a, q in pts: fr.append(bm.verts.new((cos(a) * q, -t / 2, sin(a) * q))); bk.append(bm.verts.new((cos(a) * q, t / 2, sin(a) * q))); fi.append(bm.verts.new((cos(a) * ri, -t / 2, sin(a) * ri))); bi.append(bm.verts.new((cos(a) * ri, t / 2, sin(a) * ri)))
    n = len(pts)
    for i in range(n): j = (i + 1) % n; bm.faces.new((fr[i], fr[j], bk[j], bk[i])); bm.faces.new((fi[i], fi[j], fr[j], fr[i])); bm.faces.new((bk[i], bk[j], bi[j], bi[i])); bm.faces.new((bi[i], bi[j], fi[j], fi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P = [finish(bm, mat, None, N, smooth=False)]; h = hub or r * .2
    P += [ring(ri + m * .2, t * .32, mat, at(0, -t * .4, 0, rx=90), n=44, sides=6), lathe([(h, -t * .9), (h, t * .9), (h * .7, t * 1.1), (0, t * 1.1)], mat, at(rx=90), 3, 22), lathe([(h * .45, t * .9), (h * .45, t * 1.5), (h * .3, t * 1.7), (0, t * 1.75)], cop, at(rx=90), 4, 16)]
    for i in range(spokes):
        a = tau * (i + .5) / spokes; c, s = cos(a), sin(a); e = lambda q, w: (c * q - s * w, 0, s * q + c * w); P.append(tube([e(h * .8, 0), e(ri * .5, ri * .07), e(ri * 1.03, 0)], [t * .42, t * .3, t * .42], mat, None, i, 8, square=.6)); P.append(ball((t * .22,) * 3, cop, at(*e(ri + m * .9, 0)) @ at(0, -t * .5, 0), seg=8))
    return join(P)
M = .26
for nm, N, t, mt, sp in (('a', 20, .24, br, 6), ('b', 14, .22, cop, 5), ('c', 9, .2, br, 4)): made.append(('clock_gear_' + nm, wheel(N, M, t, mt, sp), {}, dict(size=N * M)))
# the great clock, 3.5 m of radius: enamel face, ivory hours, twelve brass stars, a heavy brass rim
P = [lathe([(3.5, 0), (3.72, .06), (3.78, .2), (3.6, .34), (3.42, .3), (3.36, .16), (0, .16)], br, at(rx=90), 5, 64), lathe([(3.36, .165), (2.55, .18), (0, .185)], en, at(rx=90), 6, 56), ring(2.55, .05, br, at(0, -.19, 0, rx=90), n=60), ring(1.2, .035, br, at(0, -.19, 0, rx=90), n=40), lathe([(1.18, .186), (1.1, .2), (0, .2)], en2, at(rx=90), 7, 40)]
for i in range(60): a = tau * i / 60; P.append(slab((.05, .03, .16 if i % 5 else .3), br if i % 5 else iv, at(sin(a) * 2.75, -.2, cos(a) * 2.75, ry=math.degrees(a)), i, (0, 0, 0), .006, 0, segs=1))
for i in range(12): a = tau * i / 12; P.append(ball((.17, .05, .17), iv, at(sin(a) * 3.12, -.2, cos(a) * 3.12), seg=12)); P.append(ball((.09, .05, .09), cop if i % 3 else br, at(sin(a) * 3.12, -.24, cos(a) * 3.12), seg=8))
for i in range(8): a = tau * i / 8; P.append(tube([(sin(a) * .2, -.215, cos(a) * .2), (sin(a) * 1.05, -.21, cos(a) * 1.05)], [.05, .008], br, sides=5))
for s in (-1, 1): P += [tube([(s * 3.4, -.1, -1.4), (s * 4.0, -.1, -2.4), (s * 3.2, -.1, -3.6), (0, -.1, -4.1)], [.12, .16, .14, .1], br, sides=8), lathe([(.2, 0), (.26, .06), (.2, .12), (.12, .2), (.2, .5), (.0, .72)], br, at(s * 3.0, -.1, 2.5, ry=s * 40), 5, 14)]
P += [lathe([(.4, 0), (.5, .1), (.35, .22), (.2, .32), (.34, .7), (.18, 1.0), (.0, 1.35)], br, at(0, -.1, 3.6), 5, 18)]; made.append(('clock_face', join(P), {}, dict(size=9)))
def hand(L, w):
    P = [tube([(0, 0, -.45 * w * 4), (0, 0, L * .35), (0, 0, L * .62)], [w * .6, w * .8, w * .5], pal.black, None, 1, 6, square=1), ring(L * .1, w * .32, br, at(0, 0, L * .7, rx=90), n=18), tube([(0, 0, L * .8), (0, 0, L * .86), (0, 0, L)], [w * .3, w * 1.1, .005], br, sides=6, square=1), lathe([(w * 2, -.04), (w * 2, .04), (w, .07), (0, .08)], br, at(rx=90), 5, 18)]; return join(P)
made += [('clock_hour', hand(1.8, .12), {}, dict(size=2)), ('clock_minute', hand(2.8, .09), {}, dict(size=3))]
# the pendulum hangs from the clock: the game swings it
P = [tube([(0, 0, 0), (0, 0, -3.4)], .035, br, sides=7), lathe([(0, -.12), (.5, -.08), (.62, 0), (.5, .08), (0, .12)], cop, at(0, 0, -3.6, rx=90), 5, 30), ring(.62, .04, br, at(0, 0, -3.6, rx=90), n=32), lathe([(.2, .1), (.12, .17), (0, .18)], br, at(0, 0, -3.6, rx=90), 5, 16)]; made.append(('clock_pendulum', join(P), {}, dict(size=4)))
# the orrery: what stands still, hung from the dome; middle at the origin
P = [tube([(0, 0, .9), (0, 0, 10.6)], .09, br, sides=10)] + [lathe([(.1, 0), (.22, .05), (.24, .14), (.16, .2), (.1, .3)], br, at(0, 0, z), 5, 16) for z in (1.0, 2.2, 6.0, 10.2)] + [ring(1.25, .06, br, at(rx=q, rz=q * 2), n=48) for q in (90, 90.1)] + [ring(5.35, .1, br, at(0, 0, 0), n=80, sides=8), ring(5.12, .04, cop, at(0, 0, .02), n=72)] + [tube([(cos(a) * 5.35, sin(a) * 5.35, .05), (cos(a) * 2.9, sin(a) * 2.9, 3.6), (0, 0, 6.1)], .022, br, sides=5) for a in np.linspace(0, tau, 7)[:-1]]
for i in range(36): a = tau * i / 36; P.append(slab((.2 if i % 3 else .36, .03, .05), iv if i % 3 == 0 else br, at(cos(a) * 5.35, sin(a) * 5.35, .11, rz=math.degrees(a)), i, (0, 0, 0), .006, 0, segs=1))
g = ball((.95, .95, .95), plain(), seg=28); made.append(('clock_orrery', join(P), dict(glow=glows([(g, lambda q: np.array((1.0, .80, .46)) * (.9 + .1 * q[2]))])), dict(size=12)))
for nm, r, z, sz, m, extra in (('a', 2.0, -.35, .22, cop, 0), ('b', 3.0, .28, .34, en2, 1), ('c', 4.1, -.6, .5, en, 2), ('d', 5.0, .55, .4, iv, 3)):        # an arm with a planet, a counterweight, a bearing in the middle and a toothed ring
    P = [lathe([(.2 + .05 * extra, z - .08), (.3 + .05 * extra, z - .04), (.3 + .05 * extra, z + .04), (.2 + .05 * extra, z + .08)], br, None, 5, 24), tube([(-1.1, 0, z), (0, 0, z), (r, 0, z), (r, 0, z + .3)], [.05, .06, .04, .03], br, sides=8), ball((.2, .2, .2), br, at(-1.2, 0, z), seg=14), ball((sz,) * 3, m, at(r, 0, z + .3 + sz), seg=26), lathe([(.03, 0), (.1, .03), (.05, .1), (.03, .14)], br, at(r, 0, z + .2), 4, 10)]
    if extra == 1: P += [ring(sz * 1.02, .025, br, at(r, 0, z + .3 + sz, rx=18), n=30)]
    if extra == 2: P += [ring(sz * k, .03, (br, cop, br)[i], at(r, 0, z + .3 + sz, rx=24, ry=8), n=40, sides=5) for i, k in enumerate((1.45, 1.62, 1.8))]
    if extra == 3: P += [tube([(r, 0, z + .3 + sz), (r + .75, 0, z + .5 + sz)], .015, br, sides=5), ball((.12,) * 3, cop, at(r + .78, 0, z + .5 + sz), seg=12)]
    made.append(('clock_planet_' + nm, join(P), {}, dict(size=r + 1)))
# the telescope: a tube five metres long on a fork over a toothed drum; it looks up to +y
T = at(0, 0, 2.15) @ at(rx=38); y = lambda pts: [(r, d) for d, r in pts]; Q = T @ at(rx=-90)
P = [lathe([(1.0, 0), (1.05, .1), (.85, .2), (.85, .5), (.95, .56), (.95, .66), (.4, .75), (.3, .95), (0, 1.0)], br, None, 5, 40), lathe([(.86, .22), (.87, .48)], en, None, 6, 36)] + [slab((.06, .05, .2), br, at(cos(a) * .9, sin(a) * .9, .35, rz=math.degrees(a)), 1, (0, 0, 0), .008, 0, segs=1) for a in np.linspace(0, tau, 41)[:-1]]
P += [tube([(s * .2, 0, .8), (s * .62, 0, 1.2), (s * .62, 0, 2.15)], [.14, .13, .12], br, sides=10) for s in (-1, 1)] + [lathe([(.2, -.08), (.24, 0), (.2, .08), (0, .1)], cop, at(s * .66, 0, 2.15, ry=90), 5, 20) for s in (-1, 1)] + [ring(.62, .05, br, at(.8, 0, 2.15, ry=90), n=36)] + [tube([(.8, 0, 2.15), (.8, cos(a) * .6, 2.15 + sin(a) * .6)], .018, br, sides=5) for a in np.linspace(0, tau, 9)[:-1]]
P += [lathe([(.3, -1.9), (.36, -1.88), (.36, -1.7), (.33, -1.68), (.38, -.6), (.44, -.58), (.44, -.4), (.4, -.38), (.46, 1.5), (.54, 1.52), (.54, 1.72), (.5, 1.74), (.55, 3.1), (.64, 3.12), (.64, 3.32), (.56, 3.32), (.54, 3.0), (0, 2.98)], wal2, Q, 7, 36)] + [lathe([(r + .012, d - w), (r + .03, d - w), (r + .03, d + w), (r + .012, d + w)], br, Q, 8, 36) for d, r, w in ((-1.8, .36, .1), (-.5, .44, .1), (.5, .425, .05), (1.62, .54, .11), (2.4, .53, .05), (3.22, .64, .11))]
P += [lathe([(.0, -2.5), (.12, -2.5), (.14, -2.44), (.1, -2.36), (.13, -2.1), (.22, -2.0), (.3, -1.9)], br, Q, 9, 22), lathe([(.07, -1.5), (.07, .6), (.1, .62), (.1, .8), (0, .8)], br, Q @ at(0, .56, 0), 10, 14), tube([(.42, -.9, 0), (.5, -.9, 0)], .1, cop, T, sides=12), ball((.13, .13, .13), br, T @ at(0, -1.0, -.5), seg=14), tube([(0, -1.0, -.35), (0, -1.0, -.55)], .02, br, T, sides=5)]
made.append(('clock_scope', join(P), {}, dict(size=7)))
# its deck: 5 x 5 x 2.4 with a rail, open at the side of the steps (+x)
P = [bar(5.0, 5.0, .16, wal2, 0, 0, 2.24, 1, .02, cuts=(6, 6, 0)), bar(4.7, 4.7, .14, wal, 0, 0, 2.1, 2, .02)] + [mould(5.0, ((0, 0), (.06, 0), (.06, .06), (.1, .1), (.1, .15), (0, .16)), br, at(rz=q) @ at(0, -2.5, 2.24), 3) for q in (0, 90, 180, 270)] + [lathe([(.32, 0), (.34, .1), (.22, .2), (.17, .3), (.15, 1.0), (.17, 1.7), (.28, 1.85), (.34, 2.0), (.34, 2.1)], ma, at(sx * 2.1, sy * 2.1, 0), 4, 20) for sx in (-1, 1) for sy in (-1, 1)]
P += [x for q in (0, 90, 180, 270) for x in [arch(1.55, .7, 1.0, .12, .16, wal, at(rz=q) @ at(0, -2.2, 0), 5, 11)] for x in x] + [slab((4.0, .05, 1.0), en, at(rz=q) @ at(0, -2.12, 1.95 - .02), 5, (6, 0, 2), .01) for q in ()] + [bar(4.2, 4.2, .12, mb, 0, 0, 0, 6, .02)]
for i in range(9): P += bar_ if 0 else [bar(.5, 4.9, .02, wal2 if i % 2 else wal, -2.2 + .55 * i, 0, 2.4, 20 + i, .006, rough=.001)]
def post(x, y): return [lathe([(.07, 0), (.08, .05), (.04, .1), (.035, .45), (.06, .5), (.035, .55), (.035, .92), (.07, .96), (.08, 1.03), (.0, 1.1)], br, at(x, y, 2.4), 7, 12)]
xs = [-2.36, -1.2, 0, 1.2, 2.36]
for x in xs: P += post(x, -2.36) + post(x, 2.36)
for v in (-1.2, 0, 1.2): P += post(-2.36, v)
P += [x for v in (-1.2, 1.2) for x in post(2.36, v)] + [tube([(2.36, s * 1.2, 3.36), (2.36, s * 2.36, 3.36), (0, s * 2.36, 3.36), (-2.36, s * 2.36, 3.36), (-2.36, 0, 3.36)], .035, br, sides=8) for s in (-1, 1)] + [tube([(2.36, s * 1.2, 2.88), (2.36, s * 2.36, 2.88), (-2.36, s * 2.36, 2.88), (-2.36, 0, 2.88)], .02, br, sides=6) for s in (-1, 1)]
made.append(('clock_deck', join(P), {}, dict(size=8)))
# eight steps toward +x: the first is the highest one to reach, .42 deep and .3 high each; x 0 is the lowest step's middle
P = [bar(.46, 2.0, .06, wal2, -.42 * i, 0, .3 * (i + 1) - .06, i, .012) for i in range(8)] + [bar(.03, 1.9, .24, en, -.42 * i + .19, 0, .3 * i, 10 + i, .005) for i in range(8)]
for s in (-1, 1): P += [tube([(.22, s * .97, .06), (-.42 * 7 - .2, s * .97, 2.2)], .09, wal, sides=6, square=1)] + [lathe([(.05, 0), (.06, .04), (.03, .08), (.028, .8), (.05, .85), (0, .93)], br, at(-.42 * i, s * .94, .3 * (i + 1)), i, 10) for i in (0, 2, 4, 6)] + [tube([(.0, s * .94, 1.18), (-.42 * 7, s * .94, 3.28)], .035, br, sides=8)]
made.append(('clock_steps', join(P), {}, dict(size=5)))
# the lever on its pedestal, the brass frame round the puzzle's sixteen tiles (10.4 m), a puzzle cube
P = [bar(1.0, 1.0, .3, mb, 0, 0, 0, 1, .04), lathe([(.42, .3), (.36, .4), (.3, .5), (.28, .85), (.36, .95), (.42, 1.0), (.42, 1.06), (.3, 1.1), (0, 1.12)], en, None, 2, 28), ring(.43, .03, br, at(0, 0, 1.02), n=32), ring(.31, .03, br, at(0, 0, .5), n=32), slab((.5, .12, .02), br, at(0, 0, 1.13), 3, (0, 0, 0), .01, segs=1), tube([(0, 0, 1.1), (.1, -.06, 1.5), (.24, -.14, 1.8)], [.045, .035, .03], br, sides=8), ball((.1, .1, .1), cop, at(.25, -.145, 1.86), seg=16)] + [slab((.02, .04, .05), iv, at(cos(a) * .36, sin(a) * .36, 1.09, rz=math.degrees(a)), 5, (0, 0, 0), .003, 0, segs=1) for a in np.linspace(.3, pi - .3, 9)]
made.append(('clock_lever', join(P), {}, dict(size=2.4))); h = 5.2
P = [x for q in (0, 90, 180, 270) for x in [bar(10.6, .26, .07, br, 0, 0, -.01, 5, .02, at(rz=q) @ at(0, -h - .06, 0), rough=.001), bar(10.4, .1, .03, wal, 0, 0, .05, 6, .006, at(rz=q) @ at(0, -h - .06, 0)), bar(.42, .42, .1, cop, 0, 0, 0, 7, .03, at(rz=q) @ at(-h - .06, -h - .06, 0))]] + [bar(10.4, .14, .03, br, 0, -2.6 + 2.6 * i, 0, 8, .008, at(rz=q)) for i in range(3) for q in (0, 90)]
made.append(('clock_frame', join(P), {}, dict(size=11))); wh = flat('cubew', '#e6e2d8', .35).m
P = [slab((.4,) * 3, wh, None, 1, (1, 1, 1), .02, 0)] + [tube([(a * .24, b * .24, -.24), (a * .24, b * .24, .24)], .03, br, at(rx=q, ry=w), sides=6, square=1) for q, w in ((0, 0), (90, 0), (0, 90)) for a in (-1, 1) for b in (-1, 1)] + [ball((.05,) * 3, br, at(a * .24, b * .24, c * .24), seg=8) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)] + [lathe([(.12, .2), (.12, .215), (.05, .23), (0, .23)], br, at(rx=q, ry=w), 5, 16) for q, w in ((0, 0), (90, 0), (180, 0), (270, 0), (0, 90), (0, 270))]
made.append(('clock_cube', join(P), {}, dict(size=1.2)))
# a chart desk with papers, an armillary, a stool; a globe on its stand; a ladder of five metres
P = [bar(2.2, 1.1, .06, wal2, 0, 0, .0, 1, .015, at(0, 0, .86) @ at(rx=6)), bar(2.0, .9, .16, wal, 0, 0, .68, 2, .012)] + [lathe([(.05, 0), (.07, .06), (.04, .12), (.05, .5), (.07, .6), (.06, .7)], wal, at(sx * .9, sy * .36, 0), 3, 10) for sx in (-1, 1) for sy in (-1, 1)] + [bar(1.9, .06, .06, wal, 0, 0, .16, 4)]
P += [slab((.8, .55, .004), pal.paper, at(-.45, -.05, .925, rx=6, rz=4), 5, (4, 4, 0), .001, .004), slab((.5, .36, .004), pal.paper, at(.25, .12, .945, rx=6, rz=-14), 6, (3, 3, 0), .001, .004)] + [ring(r, .005, en2, at(-.45, -.05, .931, rx=6), n=26, sides=4) for r in (.09, .16, .22)] + [tube([(.2 + .12 * i, .4, .99 + .02 * i), (.85, .36 - .08 * i, .97)], .035, pal.paper, sides=8) for i in range(3)] + [lathe([(.1, 0), (.11, .02), (.03, .05), (.025, .16)], br, at(.75, -.2, .9), 7, 14)] + [ring(.2, .012, br, at(.75, -.2, 1.26, rx=q, ry=w), n=30, sides=5) for q, w in ((90, 0), (0, 23), (90, 60))] + [ball((.05,) * 3, cop, at(.75, -.2, 1.26), seg=10), lathe([(.0, .0), (.05, .01), (.05, .07), (.02, .1), (.02, .12)], en, at(-.95, .3, .95), 5, 12), tube([(-.95, .3, 1.05), (-.88, .34, 1.3)], [.004, .012], iv, sides=4)]
P += [lathe([(.0, .5), (.2, .5), (.22, .53), (.2, .56), (0, .57)], wal2, at(-.2, -.95, 0), 5, 20)] + [tube([(-.2 + cos(a) * .12, -.95 + sin(a) * .12, .5), (-.2 + cos(a) * .22, -.95 + sin(a) * .22, 0)], .02, wal, sides=6) for a in (.4, 2.5, 4.6)]; made.append(('clock_desk', join(P), {}, dict(size=3.4)))
P = [tube([(cos(a) * .16, sin(a) * .16, .4), (cos(a) * .5, sin(a) * .5, .3), (cos(a) * .52, sin(a) * .52, .02)], [.05, .05, .035], wal2, sides=8) for a in (.5, 2.6, 4.7)] + [lathe([(.1, .3), (.14, .4), (.08, .5), (.07, .8), (.13, .9), (.05, 1.0)], wal2, None, 5, 16), ring(.76, .035, br, at(0, 0, 1.55, rx=90, rz=20), n=48), ring(.8, .05, wal2, at(0, 0, 1.55), n=48), ball((.68,) * 3, en, at(0, 0, 1.55), seg=32), lathe([(.05, 0), (.04, .1), (0, .12)], br, at(0, 0, 2.28), 5, 10)] + [tube([(cos(a) * .8, sin(a) * .8, 1.55), (cos(a) * .4, sin(a) * .4, .85), (0, 0, .7)], .025, wal2, sides=6) for a in (.5, 2.6, 4.7)]
for i in range(26): a, b = R.uniform(0, tau), R.uniform(-1.1, 1.2); P.append(ball((.02, .02, .02), br, at(cos(a) * cos(b) * .685, sin(a) * cos(b) * .685, 1.55 + sin(b) * .685), seg=6))
P += [ring(.69, .008, br, at(0, 0, 1.55, rx=q), n=44, sides=4) for q in (23, -23)]; made.append(('clock_globe', join(P), {}, dict(size=2.6)))
P = [tube([(s * .26, -1.1, 0), (s * .22, 0, 4.75)], .035, wal2, sides=6, square=1) for s in (-1, 1)] + [tube([(-.25, -1.1 + 1.1 * t, 4.75 * t), (.25, -1.1 + 1.1 * t, 4.75 * t)], .02, br, sides=6) for t in np.linspace(.06, .96, 14)] + [tube([(s * .22, .0, 4.72), (s * .22, .12, 4.78), (s * .22, .14, 4.66)], .015, br, sides=5) for s in (-1, 1)] + [lathe([(.07, -.02), (.07, .02), (0, .03)], br, at(s * .27, -1.12, .07, ry=90), 5, 14) for s in (-1, 1)]; made.append(('clock_ladder', join(P), {}, dict(size=5)))
done(made, 'hall_clock_things', gap=40)
