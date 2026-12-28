"""The log houses of the frontier village: round logs on a footing of river stones, doors of split planks, small windows, porches, roofs of shakes or of turf, stone chimneys,
a loft window, a lean-to. A front bay is 2.67 m wide (three to a house), a side bay 3.25 m; walls are 3.4 m high; the roof rises 2.6 m over a depth of 6.5 m."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from houses import *
reset(); R = random.Random(21); W, WS, H, D, RISE = 2.667, 3.25, 3.4, 6.5, 2.6; N = 10; s0 = H / N
log = bark('log', '#8a6a4a', '#4a3424', '#b8926a', scale=2.2, bump=.018, green=.06).m; end = wood('end', '#c79c66', '#8a6238', '#e6c48c', bump=.004).m; plank = wood('plank', '#8f6d4a', '#4d3524', '#bb946a', bump=.010).m; grey = wood('grey', '#8d8272', '#4c443a', '#b8ab98', bump=.010).m; red = wood('red', '#7a4a38', '#3f241a', '#a86a50', paint='#9a4a34', worn=.5, bump=.006).m; blue = wood('blue', '#5a5a50', '#2f2f2a', '#8a8a7a', paint='#4a6a72', worn=.5, bump=.006).m
st = stone('river', '#8a867c', '#56534c', '#b8b2a4', bump=.018).m; clay = stone('chink', '#b5a68a', '#857860', '#d2c4a8', bump=.012, mossy=False, lichen='#a89a80').m; glass = flat('pane', '#5f7f86', .12).m; dark = flat('dark', '#1c1712', .9).m; fe, br, rope = pal.iron, pal.brass, pal.rope; shake = roofpaint('shake', '#8a7560', '#4f4032', '#b8a184', '#5e6e3a', '#87954e').m
turf, turf2 = stone('turf', '#6a7a3c', '#465028', '#98994f', bump=.03, mossy=False, lichen='#a0a858').m, flat('turf2', '#8fa04a', .9).m; WARM = ('#d98a3c', '#ffe2a8')
K = Bays('wil_', frame=plank, shut=red, glass=glass)
def lg(x0, x1, z, r, seed, y=0.0): return tube([(x0, y, z), ((x0 + x1) / 2, y + R.uniform(-.012, .012), z + R.uniform(-.008, .008)), (x1, y, z)], [r, r * R.uniform(.94, 1.03), r], log, None, seed, 7, .008)
def logs(w, holes=(), seed=0, h=H, z0=0.0):
    """round logs laid on each other with clay between them; a log that meets a hole is sawn off there"""
    P = [box(w, .16, .02, clay, 0, .06, 0)]; P = []
    n = round(h / s0); free = lambda z: [q for q in [(-w / 2, w / 2)]]
    for j in range(n):
        z = z0 + s0 * (j + .5); seg = [(-w / 2, w / 2)]
        for x, a, hw, hh in holes:
            if a - .1 < z < a + hh + .1: seg = [q for l, r in seg for q in ((l, x - hw / 2), (x + hw / 2, r)) if q[1] - q[0] > .05]
        P += [lg(l, r, z, s0 * .53, seed + j * 5 + i) for i, (l, r) in enumerate(seg)]
    return P
def chink(w, holes=(), h=H):
    if not holes: return [box(w, .04, h, clay, 0, .02, 0)]
    x, a, hw, hh = holes[0]; return [box(x - hw / 2 + w / 2, .04, h, clay, (x - hw / 2 - w / 2) / 2, .02, 0), box(w / 2 - x - hw / 2, .04, h, clay, (x + hw / 2 + w / 2) / 2, .02, 0), box(hw, .04, h - a - hh, clay, x, .02, a + hh)] + ([box(hw, .04, a, clay, x, .02, 0)] if a > .05 else [])
def foot(w, seed): n = round(w / .55); return [setmoss(ball((w / n * .56, .2 + R.uniform(-.03, .03), .3 + R.uniform(-.05, .05)), st, at(-w / 2 + w * (i + .5) / n, -.06, -.16), seed + i, 8, .05), .06) for i in range(n)] + [box(w, .2, 1.1, st, 0, .0, -1.2)]
def frame(x, z, w, h, m=None, seed=0): return [beam(.14, .3, h + .14, m or plank, x + s * (w / 2 + .05), -.03, z - .04, seed + s, cuts=(0, 0, 1)) for s in (-1, 1)] + [beam(w + .5, .32, .15, m or plank, x, -.04, z + h, seed + 3, cuts=(1, 0, 0))]
def bay(nm, P, w=W, g=()): K.add(nm, P, dict(glow=glows(list(g))) if g else {}, None, (-w / 2, w / 2, 0, H), back=False)
def window(x, z, w, h, seed, m=None, bars=(1, 1)): K.holes.clear(); return K.casement(x, z, w, h, seed, m or plank, bars, .02) + frame(x, z, w, h, m, seed + 7) + [beam(w + .5, .42, .1, plank, x, -.1, z - .12, seed + 9, cuts=(1, 0, 0))]
lit = lambda x, z, w, h: (box(w * .96, .004, h * .96, plain(), x, .072, z + .02), *WARM)
bay('g_wall', logs(W, (), 1) + chink(W) + foot(W, 10)); bay('s_wall', logs(WS, (), 40) + chink(WS) + foot(WS, 50), WS)
h_ = ((0, 1.25, 1.15, 1.05),); bay('g_win', logs(W, h_, 100) + chink(W, h_) + foot(W, 110) + window(0, 1.25, 1.15, 1.05, 120) + K.shutters(0, 1.25, 1.35, 1.05, 130, red), W, [lit(0, 1.25, 1.15, 1.05)])
bay('g_box', logs(W, h_, 150) + chink(W, h_) + foot(W, 160) + window(0, 1.25, 1.15, 1.05, 170, blue) + [bar(1.4, .3, .22, plank, 0, -.3, .95, 180, .02, None, (0, 0, 0), .008, segs=1)] + blossoms(0, -.3, 1.18, 1.3, (flat('f1', '#d9a13c', .8).m, flat('f2', '#c4583f', .8).m), turf2, 5, 10), W, [lit(0, 1.25, 1.15, 1.05)])
h_ = ((0, 1.3, .9, .8),); bay('s_win', logs(WS, h_, 200) + chink(WS, h_) + foot(WS, 210) + window(0, 1.3, .9, .8, 220), WS, [lit(0, 1.3, .9, .8)])
h_ = ((0, 0, 1.24, 2.2),); D0 = [beam(.25, .06, 2.18, red if i % 2 else plank, -.5 + .25 * i, .06, .02, 250 + i, edge=.01, cuts=(0, 0, 0)) for i in range(5)] + [beam(1.15, .05, .16, plank, 0, .01, z, 260, cuts=(0, 0, 0)) for z in (.35, 1.65)] + [strut((-.45, 1.65, .0), (.45, .5), .1, plank, 262)] if False else [beam(.25, .06, 2.18, red, -.5 + .25 * i, .06, .02, 250 + i, edge=.01, cuts=(0, 0, 0)) for i in range(5)] + [beam(1.15, .05, .16, plank, 0, .01, z, 260, cuts=(0, 0, 0)) for z in (.35, 1.65)]
bay('g_door', logs(W, h_, 240) + chink(W, h_) + [q for q in foot(W, 270)] + D0 + frame(0, 0, 1.24, 2.2, plank, 280) + [ring(.09, .016, fe, at(.42, -.02, 1.05, rx=90), n=10, sides=5), box(.36, .03, .05, fe, -.4, -.03, .42), box(.36, .03, .05, fe, -.4, -.03, 1.72), slab((1.5, .6, .2), st, at(0, -.42, .02), 290, (2, 0, 0), .05, .02, segs=1)] + [lathe([(0, 0), (.12, .05), (.2, .02), (.24, .06), (.2, .1), (0, .07)], br, at(.95, -.24, 1.72, rx=90), 1, 12), tube([(.95, -.18, 1.95), (.95, -.18, 2.1)], .012, rope, sides=4)])
h_ = ((0, .95, 1.9, 1.3),); bay('g_shop', logs(W, h_, 300) + chink(W, h_) + foot(W, 310) + frame(0, .95, 1.9, 1.3, blue, 320) + [box(1.9, .03, 1.3, dark, 0, .5, .95), box(1.9, .5, .03, plank, 0, .26, 2.24), beam(2.3, .6, .09, plank, 0, -.2, .88, 330, cuts=(1, 0, 0)), box(1.85, .2, .04, plank, 0, .35, 1.55)] + [lathe([(.09, 0), (.12, .05), (.12, .22), (.07, .27), (.08, .32), (0, .32)], (pal.pot, br, pal.teal, pal.copper)[i % 4], at(-.72 + .29 * i, .35, 1.59), i, 8) for i in range(6)] + [ball((.13, .12, .11), (pal.pot, turf2)[i % 2], at(-.75 + .3 * i, -.2, 1.05), i, 7, .03) for i in range(6)] + [slab((2.3, 1.0, .05), plank, at(0, -.5, 2.42, rx=24), 340, (3, 0, 0), .01, segs=1)] + [tube([(s * 1.0, -.95, 2.22), (s * 1.0, 0, 1.75)], .03, plank, sides=5) for s in (-1, 1)], W, [(box(1.75, .01, 1.0, plain(), 0, .48, 1.1), '#c8772c', '#ffd998')])
# logs that cross at the corners, their sawn ends showing
P = []
for j in range(N):
    z = s0 * (j + .5); r = s0 * .53
    for ax, y0 in ((0, 0), (1, s0 * .5)):
        e = -.36 - R.uniform(0, .12); zz = z + y0 - (s0 * .25); p = [(e, 0, zz), (.25, 0, zz)] if ax == 0 else [(0, e, zz), (0, .25, zz)]; P += [tube(p, r, log, None, 400 + j * 2 + ax, 7, .006), lathe([(0, 0), (r * .97, .004)], end, at(*p[0]) @ (at(ry=-90) if ax == 0 else at(rx=90)), 420 + j, 7)]
K.free('corner', P + [setmoss(ball((.42, .42, .5), st, at(-.02, -.02, -.3), 440, 9, .05), .06)], size=4)
def gable(nm, extra=(), g=(), holes=()):
    P = []; n = round(RISE / s0)
    for j in range(n):
        z = s0 * (j + .5); hw = (D / 2) * (1 - z / RISE) + .1; seg = [(-hw, hw)]
        for x, a, w, h in holes:
            if a - .1 < z < a + h + .1: seg = [q for l, r in seg for q in ((l, x - w / 2), (x + w / 2, r)) if q[1] - q[0] > .05]
        P += [lg(l, r, z, s0 * .53, 460 + 7 * j) for l, r in seg if hw > .1]
    t = triangle(D / 2, RISE, clay, 480) if not holes else None; K.add(nm, P + ([t] if t else [box(holes[0][2] + 1.6, .03, holes[0][3] + .3, clay, 0, .09, holes[0][1] - .15)]) + list(extra), dict(glow=glows(list(g))) if g else {}, None, [(-D / 2, 0), (D / 2, 0), (0, RISE)], back=False)
gable('gable'); gable('gable_b', window(0, .62, .8, .8, 500), [lit(0, .62, .8, .8)], ((0, .62, .8, .8),))
# roof panels lie in the wall's plane, X along the ridge, Z up the slope: shakes, or turf held by a log
SL = math.hypot(D / 2 + .55, RISE * (1 + .55 / (D / 2))); RW = 3.1
hi = join(slates(RW, SL, 11, shake, 5, .05, .035, .3, .02, .7).data and [slates(RW, SL, 11, shake, 5, .05, .035, .3, .02, .7), box(RW, .05, SL, plank, 0, .06, 0)]); lo = join([tilecourse(RW, SL, 8, shake, 6, .04, .05, 5), box(RW, .05, SL, plank, 0, .08, 0)]); K.add('roof', lo, {}, hi, (-RW / 2, RW / 2, 0, SL), back=False)
def hump(u, v): x = (u - .5) * RW; return (x, -.16 - .05 * noise.noise(V((x * 1.3, v * 5, 2))) - .10 * sin(pi * min(1, v * 6) / 2), v * SL)
P = [sheet(hump, turf, nu=8, nv=10, thick=.1), box(RW, .06, SL, plank, 0, .06, 0), tube([(-RW / 2, -.2, .06), (0, -.21, .05), (RW / 2, -.2, .06)], .13, log, None, 5, 7)] + [ball((.10, .05, .16), (turf, turf2)[i % 2], at(R.uniform(-1.4, 1.4), -.26, R.uniform(.3, SL - .2)), i, 5, .06) for i in range(26)] + [ball((.05, .04, .05), flat('fl%d' % (i % 3), ('#e6c04a', '#efe6d0', '#c98ab0')[i % 3], .8).m, at(R.uniform(-1.4, 1.4), -.3, R.uniform(.3, SL - .2)), i, 5) for i in range(16)]; K.add('roof_b', P, {}, None, (-RW / 2, RW / 2, 0, SL), back=False)
K.free('ridge', [tube([(-RW / 2, 0, .02), (0, 0, .04), (RW / 2, 0, .02)], .15, log, None, 1, 8, .01)] + [slab((.3, .5, .04), shake, at(-RW / 2 + .31 * (i + .5), s * .2, .04, rx=-s * 38), i, (0, 0, 0), .01, segs=1) for i in range(10) for s in (-1, 1)], size=3)
K.free('barge', [slab((.05, .24, SL + .1), plank, at(0, .02, SL / 2), 1, (0, 0, 5), .015, .008, segs=1)], size=3)
# the chimney stands against the end wall: river stones, wide below
P = []; lv = [(0, .82), (1.2, .8), (2.0, .66), (3.0, .52), (6.7, .48)]
for j in range(16):
    z = -.5 + .46 * j; r = np.interp(z, [q[0] for q in lv], [q[1] for q in lv]); n = 7; P += [ball((r * .5, r * .4, .27), st, at(cos(a) * r * .78, sin(a) * r * .62, z + .2) @ at(rz=math.degrees(a) + 90), 600 + j * 9 + i, 6, .05) for i in range(n) for a in (tau * (i + .5 * (j % 2)) / n,)]
lo = lathe([(.86, -.6), (.84, 1.2), (.7, 2.1), (.56, 3.0), (.52, 6.8), (.62, 6.85), (.62, 7.0), (.4, 7.0)], st, at(sy=.82) if False else None, 1, 10, .04); hi = join([dup(lo)] + P); K.made.append(('wil_chimney', lo, hi, {}, dict(size=6)))
# a porch over one bay: deck, posts of peeled logs, roof of shakes; 1.7 m deep
P = [beam(2.62, .26, .1, plank, 0, -.17 - .28 * i, .06, 700 + i, edge=.012, cuts=(1, 0, 0)) for i in range(6)] + [tube([(s * 1.2, -1.6, -.5), (s * 1.2, -1.6, 2.5)], .09, end, None, 710 + s, 8, .008) for s in (-1, 1)] + [tube([(-1.34, -1.6, 2.55), (1.34, -1.6, 2.55)], .1, log, None, 712, 7)] + [tube([(s * 1.2, -1.6, 2.1), (s * .8, -1.6, 2.5)], .05, end, None, 714, 6) for s in (-1, 1)]
q = tilecourse(2.7, 2.1, 5, shake, 716, .02, .04, 5); q.data.transform(at(0, -1.95, 2.5) @ at(rx=-64)); q2 = box(2.7, .04, 2.1, plank, 0, .06, 0, 717, at(0, -1.95, 2.5) @ at(rx=-64)); P += [q, q2]; K.free('porch', P, size=4)
K.free('rail', [tube([(-1.2, -1.6, z), (1.2, -1.6, z)], .045, end, None, 1, 6) for z in (.35, .95)] + [tube([(-.95 + .38 * i, -1.6, .35), (-.95 + .38 * i, -1.6, .95)], .03, end, None, i, 5) for i in range(6)], size=3)
# a small loft window in the roof, and a lean-to for wood at the side
P = [box(1.1, 1.2, .9, plank, 0, .65, 0)] + window(0, .15, .7, .62, 750) + [slab((.85, 1.7, .06), shake, at(s * .35, .55, 1.02, ry=s * 34), 760 + s, (0, 3, 0), .02, .015, segs=1) for s in (-1, 1)]; K.free('dormer', P, dict(glow=glows([lit(0, .15, .7, .62)])), size=4)
P = [tube([(s * 1.5, -1.5, -.5), (s * 1.5, -1.5, 1.75)], .08, log, None, 770 + s, 7) for s in (-1, 1)] + [tube([(-1.7, -1.5, 1.8), (1.7, -1.5, 1.8)], .08, log, None, 773, 7)]; q = tilecourse(3.6, 2.0, 5, shake, 775, .02, .04, 5); q.data.transform(at(0, -1.75, 1.72) @ at(rx=-62)); P += [q] + [tube([(-1.35 + .2 * i + .1 * (j % 2), -1.1, .1 + .175 * j), (-1.35 + .2 * i + .1 * (j % 2), -.12, .1 + .175 * j)], .095, log, None, i + j, 6) for j in range(7) for i in range(14)] + [lathe([(0, 0), (.09, .003)], end, at(-1.35 + .2 * i + .1 * (j % 2), -1.1, .1 + .175 * j, rx=90), i + j, 6) for j in range(7) for i in range(14)]; K.free('leanto', P, size=5)
K.save('town_wwall', 2048, reach=.12)
