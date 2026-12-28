"""The Kettle Tea House, its shell and big things: brick below, plaster and dark timber above, a timber roof on posts, a floor of painted tiles, market stalls,
the tea bar, the tiled stove and the great teapot. Panels are 4 m wide and 7.5 m high, the roof is made in bays of 10 m. Fronts face -Y."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from rooms import *
reset(); made = []; R = random.Random(12)
tim = wood('ttim', '#6b4730', '#33211a', '#94694a', bump=.006).m; oak = wood('toak', '#96683f', '#543521', '#c0905c', bump=.004).m; bd = wood('tboard', '#7d5a3e', '#432d20', '#a57e58', bump=.005).m; grn = wood('tgreen', '#5a4030', '#2c1d15', '#8f7a5a', paint='#4c6b52', worn=.35, bump=.004).m
bk = brick('tbrick', '#9a5238', '#6a3426', '#b9785a').m; pl = plaster('tplast', '#cdb189').m; gl_ = tiles('tdado', '#d9ccb0', '#4d7a74', '#c98f3c', .25, 'XZ', .6).m; fl = tiles('tfloor', '#a8603f', '#cfae82', '#3d5f5c', .5, 'XZ', .3).m; flp = brick('tpave', '#a4644a', '#7d4634', '#bd8464', '#6b5a4c', .5, .5, 'XZ', .006).m
cop, br, fe = pal.copper, pal.brass, pal.iron; H = 7.5; wh = flat('white', '#e8dfca', .5).m
def base(w=4.0, hole=None):
    P = [face(w, 1.35, gl_, None, .05, at(0, -.03, 0), 3, .5, .002), face(w, H - 3.0, pl, hole, .05, at(0, 0, 3.0), 4, .5, .012, z0=0), mould(w, ((0, 0), (.05, 0), (.08, .05), (.1, .1), (0, .12)), oak, at(0, -.03, 1.33), 5), mould(w, ((0, 0), (.05, 0), (.03, .14), (0, .16)), tim, at(0, -.03, 0), 6)]
    P += [bar(w, .22, .24, tim, 0, -.05, 2.95, 8, .02, rough=.008, chips=.01), bar(w, .24, .26, tim, 0, -.05, H - .26, 9, .02, rough=.008)]; return P
def braces(w=4.0): return [bar(.2, .16, H - 3.3, tim, s * (w / 2 - .1), -.05, 3.12, 20 + s, .015, rough=.006) for s in (-1, 1)] + [bar(.17, .13, 2.5, tim, 0, -.03, -1.25, 22 + s, .015, at(s * (w / 2 - .85), 0, 4.3) @ at(ry=s * 38), rough=.006) for s in (-1, 1)]
P = base() + braces() + [face(4, 1.62, bk, None, .05, at(0, -.01, 1.4), 7, .5, .006)]; made.append(('tea_wall', join(P), {}, dict(size=9)))
P = base() + [face(4, 1.62, bk, None, .05, at(0, -.01, 1.4), 7, .5, .006)] + [bar(.2, .16, H - 3.3, tim, x, -.05, 3.12, 30 + i, .015, rough=.006) for i, x in enumerate((-1.9, -.65, .65, 1.9))] + [bar(3.8, .15, .16, tim, 0, -.04, 5.2, 36, .015)]
P += [bar(3.2, .34, .05, oak, 0, -.2, 2.1, 40, .01, chips=.006)] + [tube([(x, -.02, 1.8), (x, -.2, 1.86), (x, -.3, 2.08)], .018, fe, sides=6) for x in (-1.3, 0, 1.3)]
for i in range(9):                                                              # a shelf of crocks
    x = -1.42 + .355 * i; k = R.uniform(.8, 1.15); m = (clay('crock_a', '#5f7f86', .7), clay('crock_b', '#c48b4a', .7), clay('crock_c', '#8a4632', .5), clay('crock_d', '#d8cbb0', .7))[(i * 3) % 4].m; hh = R.uniform(.22, .42)
    P.append(lathe([(.07 * k, 0), (.12 * k, .04), (.13 * k, hh * .5), (.1 * k, hh * .8), (.085 * k, hh * .86), (.1 * k, hh * .92), (.0, hh * .95)] if i % 2 else [(.1 * k, 0), (.115 * k, .02), (.11 * k, hh * .7), (.12 * k, hh * .72), (.12 * k, hh * .8), (.03, hh * .86), (.035, hh * .95), (0, hh)], m, at(x, -.2, 2.15), 50 + i, 14))
made.append(('tea_wall_b', join(P), {}, dict(size=9)))
hw, hz, hh, rs = 1.15, 2.3, 2.1, 1.1                                             # a great round-headed window with small panes
P = [face(4, 1.35, gl_, None, .05, at(0, -.03, 0), 3, .5, .002), face(4, H - 1.4, bk, (0, hz - 1.4, hw, hh, rs), .3, at(0, -.01, 1.4), 60, .4, .006), mould(4, ((0, 0), (.05, 0), (.03, .14), (0, .16)), tim, at(0, -.03, 0), 6), mould(4, ((0, 0), (.05, 0), (.08, .05), (.1, .1), (0, .12)), oak, at(0, -.03, 1.33), 5), bar(4, .24, .26, tim, 0, -.05, H - .26, 9, .02, rough=.008)]
P += arch(hw, hz + hh, rs, .14, .28, bk, seed=70, n=17, y=-.05, key=pl, edge=.02) + [bar(2.7, .42, .12, oak, 0, -.12, hz - .14, 71, .02), bar(2.5, .06, .16, tim, 0, -.02, hz - .3, 72, .01)] + [bar(.09, .12, hh + .05, grn, s * (hw - .05), .14, hz, 73 + s, .008) for s in (-1, 1)] + [bar(.06, .09, hh + (rs - .05 if not x else rs * (1 - (x / hw) ** 2) ** .5 - .05), grn, x, .14, hz, 76 + i, .006) for i, x in enumerate((-.4, .4))] + [bar(2 * hw, .08, .06, grn, 0, .14, hz + z, 80 + i, .006) for i, z in enumerate((0, .7, 1.4, 2.1))] + [tube([(cos(a) * (hw - .04), .14, hz + hh + sin(a) * (rs - .04)) for a in np.linspace(0, pi, 15)], .05, grn, sides=6, square=1)]
for i, x in enumerate((-.8, -.15, .62)): k = (.9, 1.1, .8)[i]; P.append(lathe([(.09 * k, 0), (.13 * k, .2 * k), (.15 * k, .21 * k), (.15 * k, .25 * k), (.12 * k, .25 * k)], pal.pot, at(x, -.16, hz - .02), 90 + i, 14)); P += [tube([(x, -.16, hz + .2), (x + cos(a) * .12 * k, -.16 + sin(a) * .1, hz + .42 * k), (x + cos(a) * .24 * k, -.16 + sin(a) * .16, hz + .36 * k)], [.012, .03, .006], flat('leaf', '#5b7a3c', .7).m, sides=4) for a in np.linspace(0, tau, 8)[:-1]]
g = [(pane([(cos(a) * hw, .2, hz + hh + sin(a) * rs) for a in np.linspace(0, pi, 15)] + [(-hw, .2, hz), (hw, .2, hz)]), lambda q: np.array((1.0, .74, .44)) * (.62 + .1 * (q[2] - hz)))]
made.append(('tea_window', join(P), dict(glow=glows(g)), dict(size=9)))
# half of an end gable: boards between posts, from the wall's top at 23.9 m out to the ridge in the middle; mirrored by the game
sl = 6.4 / 23.8; P = []
for i in range(24): x0 = i * 1.0; h0 = 6.4 - sl * (x0 + .5); P.append(bar(.98, .06, max(.25, h0 + .1), bd, -x0 - .5, .02 + .01 * (i % 2), 0, 100 + i, .01))
P += [bar(.3, .24, 6.4 - sl * x, tim, -x - .15, -.06, 0, 130 + i, .02, rough=.008) for i, x in enumerate((0, 4, 8.35, 12, 16, 20))] + [bar(24.0, .22, .26, tim, -11.95, -.06, .0, 140, .02, rough=.008), bar(14, .18, .22, tim, -7.0, -.05, 2.3, 141, .02, rough=.008)] + [bar(24.8, .24, .3, tim, 0, 0, -.15, 142, .02, at(-11.9, -.06, 3.2) @ at(ry=-math.degrees(math.atan(sl))), rough=.008)]
made.append(('tea_gable', join(P), {}, dict(size=16)))
# one frame of the roof, half (x from 0 to -23.8), its feet on the ground: a post at 8.5, a braced arch over the nave, a beam to the wall
def curve(p0, p1, p2, w, sd): return tube([V(p0) * (1 - t) ** 2 + V(p1) * 2 * t * (1 - t) + V(p2) * t * t for t in np.linspace(0, 1, 8)], w, tim, None, sd, 6, .006, square=1)
top = lambda x: H + 6.4 - sl * x
P = [bar(.46, .46, 6.9, tim, -8.5, 0, .5, 150, .035, rough=.01, chips=.02), bar(.7, .7, .3, pal.stone, -8.5, 0, 0, 151, .04, rough=.008, chips=.02), bar(.58, .58, .22, pal.stone, -8.5, 0, .3, 152, .04), bar(.62, .62, .2, tim, -8.5, 0, 7.2, 153, .03), bar(.66, .4, .34, tim, -8.5, 0, 7.4, 154, .03)]
P += [bar(24.6, .3, .42, tim, 0, 0, -.42, 160, .03, at(-11.9, 0, top(11.9) - .1) @ at(ry=-math.degrees(math.atan(sl))), rough=.012), bar(8.6, .3, .4, tim, -4.3, 0, 7.7, 161, .03, rough=.01), bar(15.2, .28, .36, tim, -16.2, 0, 6.9, 162, .03, rough=.01), bar(.3, .28, top(0) - 8.3, tim, -.15, 0, 8.05, 163, .02), bar(.26, .26, top(8.5) - 7.9, tim, -8.5, 0, 7.7, 164, .02), bar(.24, .24, top(16) - 7.4, tim, -16, 0, 7.2, 165, .02)]
P += [curve((-8.35, 0, 5.0), (-7.9, 0, 7.5), (-5.0, 0, 7.75), .13, 170), curve((-8.65, 0, 4.6), (-9.1, 0, 6.8), (-12.0, 0, 6.95), .13, 171), curve((-23.7, 0, 4.4), (-23.2, 0, 6.6), (-20.6, 0, 6.95), .13, 172), curve((-7.4, 0, 8.1), (-4.4, 0, 9.0), (-1.0, 0, 12.6), .12, 173), curve((-.2, 0, 9.6), (-1.8, 0, 11.4), (-3.4, 0, 12.55), .1, 174), curve((-9.0, 0, 7.4), (-11.5, 0, 9.4), (-14, 0, 9.7), .1, 175)]
P += [curve((-8.5, s * .15, 5.2), (-8.5, s * .5, 7.3), (-8.5, s * 2.4, 7.55), .11, 176 + s) for s in (-1, 1)]
made.append(('tea_frame', join(P), {}, dict(size=16)))
P = [bar(.26, 10, .32, tim, 0, 0, 0, 180, .02, rough=.01)]; made.append(('tea_purlin', join(P), {}, dict(size=8)))
def roof(light):                                                                # a third of a slope, 10 m along the house and 8.25 up; its underside is the plane z 0, x along the slope
    P = []; L = 8.25; n = 24
    for i in range(n):
        x = -L / 2 + L * (i + .5) / n
        if light and 5 <= i <= 18: P += [bar(L / n - .012, 2.5, .04, bd, x, s * 3.75, 0, 190 + i, .006) for s in (-1, 1)]
        else: P += [bar(L / n - .012, 5.0, .04, bd, x, s * 2.5, .003 * (i % 3), 190 + i + (40 if s > 0 else 0), .006) for s in (-1, 1)]
    P += [bar(L, .13, .2, tim, 0, y, -.18, 240 + i, .012, rough=.006) for i, y in enumerate((-4.2, -2.55, -.85, .85, 2.55, 4.2)) if not light or abs(y) > 1]; g = []
    if light: P += [bar(4.9, .1, .22, grn, 0, y, -.1, 250 + i, .01) for i, y in enumerate((-2.45, -1.23, 0, 1.23, 2.45))] + [bar(.1, 5.0, .22, grn, x, 0, -.1, 256 + i, .01) for i, x in enumerate((-2.42, -.8, .8, 2.42))]; g = [(pane([(-2.42, -2.45, .06), (-2.42, 2.45, .06), (2.42, 2.45, .06), (2.42, -2.45, .06)]), lambda q: np.array((1.0, .78, .55)) * (.72 + .05 * math.sin(q[0] * 1.7 + q[1])))]
    return join(P), dict(glow=glows(g)) if g else {}
for nm, l in (('tea_roof', 0), ('tea_roof_light', 1)): o, g = roof(l); made.append((nm, o, g, dict(size=12)))
P = [face(4, 4, fl, None, .06, at(0, 0, 0, rx=-90) @ at(0, 0, -2), 260, .5, .003)] + []; made.append(('tea_floor', join(P), {}, dict(size=6)))
P = [face(4, 4, flp, None, .06, at(0, 0, 0, rx=-90) @ at(0, 0, -2), 261, .5, .005)]; made.append(('tea_floor_b', join(P), {}, dict(size=6)))
done(made, 'hall_tea')
