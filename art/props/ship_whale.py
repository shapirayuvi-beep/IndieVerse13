"""The Star Whale: a clinker-built boat hull closed over the top, pale planks below, canvas flukes that beat slowly. Shipwrights built it, and they had only ever built boats."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from shipyard import *
S = Yard('ship_whale', 77, hull='#3d5a82', hull2='#d5d3c6', trim='#b8954c', accent='#4f7f80', dark='#26324a'); m = S.usual(); R = S.R; a = S.add
blue = wood('blue', '#7a6248', '#43331f', '#a98a62', paint=S.cols['hull'], worn=.46).m; pale = wood('pale', '#8a7458', '#4c3b28', '#b2966c', paint=S.cols['hull2'], worn=.44).m; teal = coat('teal', S.cols['accent'], worn=.5).m; fluke = sailcloth('fluke', S.cols['hull'], '#5a7aa0').m; canvas = cloth('canvas', '#b8a47a').m; barn = stone('barn', '#b7ad98', '#6f6552', '#ddd3bd', mossy=False).m
f = smooth_profile([(-3.0, .22), (-2.5, .44), (-1.8, .88), (-.8, 1.40), (.4, 1.66), (1.5, 1.58), (2.2, 1.26), (2.65, .82), (2.88, .36)], rounds=10); md = lambda y: (0., .62 * max(0, -(y + .9)) ** 1.35 * .52 - .10 * max(0, y - 1.2)); W = turned(f, sz=.90, mid=md); ax = from_axis(md)
N = 22; YS = [-2.95, -1.7, -.45, .8, 1.9, 2.84]
for k in range(N):                                                                  # strakes, each lapped over the one below it
    q0, q1 = k / N * tau, (k + 1) / N * tau; am = abs(((q0 + q1) / 2 + pi) % tau - pi); low = am > 1.88; right = q0 < pi
    for j in range(5):
        if am < .42 and j == 3: continue
        o = (R.uniform(-.06, .06) if 0 < j else 0); y0, y1 = YS[j] + (o if j else 0), YS[j + 1]; lap = lambda u, v, q0=q0, q1=q1, right=right: W(u, v) + normal(W, u, v, ax) * (.034 * ((u - q0) / (q1 - q0) if right else (q1 - u) / (q1 - q0)))
        odd = (k, j) == (4, 2); a(patch(lap, q0 + .003, q1 - .003, y0 + .004, y1 - .004, m['wood'] if odd else pale if low else blue, ax, 3, 6, .0, .04, seed=k * 7 + j, grain=(0, 2, 1), rough=.007), '' if odd else 'hull2' if low else 'hull')
    if k % 2 == 0: a(rivets([(W(q0 + .04, y) + normal(W, q0 + .04, y, ax) * (.008 if right else .036), normal(W, q0 + .04, y, ax)) for y in np.linspace(-2.2, 2.4, 13)], m['brass'], .019), 'trim')
a(tube([(0, y, md(y)[1]) for y in np.linspace(-2.7, 2.7, 14)], [f(y) * .70 for y in np.linspace(-2.7, 2.7, 14)], m["dark"], sides=18))
for s in (-1, 1): a(rib(W, [s * 1.86] * 26, np.linspace(-2.75, 2.80, 26), .05, [.03 + .035 * sin(pi * min(1, k / 20)) for k in range(26)], m['brass'], seed=2, out=ax, rough=.004), 'trim')           # the rubbing strake
for y in (-1.7, -.45, .8, 1.9): a(tube([W(q, y) + normal(W, q, y, ax) * .045 for q in np.linspace(0, tau, 45)], .026, m['wood'], sides=6))
a(rib(W, [pi] * 16, np.linspace(-2.6, 2.7, 16), .06, .06, m['wood'], out=ax))                                                                                                 # keel
# the face: a long mouth with a smile, brow lamps, barnacles on the chin
for s in (-1, 1):
    ys = np.linspace(2.86, 1.05, 14); a(rib(W, [s * (2.02 - .36 * ((2.86 - y) / 1.8) ** 2.2) for y in ys], ys, .055, .03, m['dark'], out=ax), 'dark'); q = s * (2.02 - .36); p = W(q, 1.02) + normal(W, q, 1.02, ax) * .05; a(ball((.055,) * 3, m['brass'], Matrix.Translation(p), seg=9), 'trim')
    big = s > 0
    for i, y in enumerate((1.62, .42, -.55)):
        q = s * (1.36 if i == 0 else 1.45); r = (.25 if big else .21) if i == 0 else .165; n = normal(W, q, y, ax); S.porthole(W(q, y) + n * .045, n, r, up=(0, 0, 1))
        if i == 0: M = facing(W(q, y) + n * .06, n, (0, 0, 1)); a(tube([M @ Vector((cos(t) * r * 1.62, -.02 - .05 * sin(t), sin(t) * r * 1.62)) for t in np.linspace(.35, 2.8, 10)], [.02, .03, .04, .045, .05, .05, .045, .04, .03, .02], teal, sides=7), 'accent')          # an eyebrow
for k in range(15): q = pi + R.uniform(-.75, .75); y = R.uniform(1.5, 2.55); n = normal(W, q, y, ax); r = R.uniform(.035, .085); a(lathe([(r, -.02), (r * .85, r * .6), (r * .5, r * 1.05), (r * .34, r * 1.0), (r * .2, r * .6)], barn, along(n, o=W(q, y) + n * .03), seed=k, sides=8, rough=.008))
a(lathe([(.56, -.12), (.60, -.03), (.52, .07), (.34, .14), (.16, .17)], teal, along((0, 1, 0), o=(0, 2.80, md(2.8)[1])), sides=26, rough=.006), 'accent'); a(rivets([(Vector((sin(k / 14 * tau) * .50, 2.88, cos(k / 14 * tau) * .50 + md(2.8)[1])), (sin(k / 14 * tau) * .5, 1, cos(k / 14 * tau) * .5)) for k in range(14)], m['brass'], .022), 'trim'); S.lamp((0, 3.04, md(2.8)[1]), (0, 1, .05), .15)
# wheelhouse: a coaming of bent oak, a glass dome
a(lathe([(.80, .0), (.86, .10), (.84, .24), (.72, .26), (.70, .1)], m['wood'], at(0, 1.18, 1.27) @ Matrix.Diagonal((.90, 1.02, 1, 1)), sides=34, rough=.006)); a(tube([(cos(q) * .77, 1.18 + sin(q) * .87, 1.46) for q in np.linspace(0, tau, 36)], .028, m['brass'], sides=6), 'trim'); S.bubble((0, 1.18, 1.36), .66, .76, .74, low=.14); S.seat((0, 1.02, 1.26), .86)
# the blowhole: a copper funnel with a cowl, and a spray of small brass whistles
p = Vector((0, .02, 1.50)); a(lathe([(.30, -.10), (.28, .04), (.19, .12), (.17, .40), (.20, .46), (.30, .56), (.31, .60), (.24, .58), (.12, .46)], m['copper'], Matrix.Translation(p), sides=22, rough=.006)); a(tube(ring_pts(at(p.x, p.y, p.z + .13), .195, 18), .024, m['brass'], sides=6), 'trim'); S.shine(lathe([(.21, .53), (.12, .50), (.01, .49)], S.glass, Matrix.Translation(p), sides=14), COOL)
for k in range(5): q = k / 5 * tau + .3; d = Vector((cos(q) * .30, sin(q) * .30, 0)); a(tube([p + d * .35 + Vector((0, 0, .5)), p + d * .8 + Vector((0, 0, .86)), p + d * 1.6 + Vector((0, 0, 1.0)), p + d * 2.1 + Vector((0, 0, .86))], [.022, .02, .018, .012], m['brass'], sides=6), 'trim'); S.shine(ball((.04, .04, .055), S.glass, Matrix.Translation(p + d * 2.12 + Vector((0, 0, .82))), seg=8), COOL)
# flukes: two canvas leaves on a jointed tail that beats
tp = [Vector((0, y, md(y)[1])) for y in (-2.75, -3.1, -3.45)]; TL = S.part('tail', tp[0]); a(tube([tp[0] + Vector((0, .15, 0)), tp[0], tp[1], tp[2]], [.27, .245, .17, .12], blue, seed=5, sides=12, rough=.006), 'hull', TL); [a(tube(ring_pts(along(tp[2] - tp[0], o=tp[k]), w, 16), .028, m['brass'], sides=6), 'trim', TL) for k, w in ((0, .255), (1, .18))]
for s in (-1, 1):
    g = lambda u, v, s=s: tp[2] + Vector((s * (.05 + 1.62 * v), .30 - .75 * v ** 1.5 - (.60 * (1 - v) ** .8 + .06) * u * (1.15 - .2 * sin(v * 9)), .05 + .55 * v ** 1.7 + .02 * sin(v * 7))); a(patch(g, 0, 1, .02, .98, fluke, lambda p: (0, 0, 1), 4, 9, .014, .028, seed=8 + s, bow=.03), 'hull', TL)
    a(tube([g(0, v) for v in np.linspace(0, 1, 9)], [.062 - .036 * k / 8 for k in range(9)], m['wood'], seed=s, sides=8), '', TL); [a(tube([g(0, v), g(1.02, v)], [.026, .014], m['wood'], sides=6), '', TL) for v in (.2, .42, .64, .84)]
# side fins like paddles
for s in (-1, 1):
    O = W(s * 1.98, .55); FL = S.part('flapL' if s < 0 else 'flapR', O); g = lambda u, v, s=s, O=O: O + Vector((s * (1.35 * v), -.62 * v - (.72 * (1 - v ** 2) ** .5 + .08) * (u - .22) * 1.0, -.46 * v + .10 * v * v)); a(patch(g, 0, 1, .03, .97, teal, lambda p: (0, 0, 1), 4, 7, .015, .03, seed=30 + s, bow=.03), 'accent', FL); a(tube([O - Vector((s * .15, 0, -.04))] + [g(.22, v) + Vector((0, 0, .02)) for v in (0, .35, .7, 1.0)], [.085, .075, .055, .04, .022], m['wood'], sides=8), '', FL)
    a(rivets([(g(u, v) + Vector((0, 0, .015)), (0, 0, 1)) for u in (.08, .4, .7, .93) for v in (.15, .4, .65)], m['brass'], .02), 'trim', FL); a(lathe([(.20, -.03), (.20, .04), (.13, .07)], m['brass'], along(normal(W, s * 1.98, .55, ax), o=O), sides=16), 'trim')
# the engine hangs under the tail
M = along((0, -1, 0), o=(0, -1.72, -.42)); a(lathe([(.14, -.55), (.32, -.42), (.42, -.12), (.43, .22), (.36, .5), (.26, .62)], teal, M, sides=22, rough=.005), 'accent'); [a(tube(ring_pts(M @ at(z=z), .435, 22), .03, m['brass'], sides=6), 'trim') for z in (-.1, .2)]; S.nozzle((0, -2.36, -.42), r=.36, L=.52)
for s in (-1, 1): a(tube([(s * .36, -1.6, -.30), (s * .5, -1.35, -.02), (s * .62, -1.1, .1)], .05, m['copper'], sides=7)); a(tube([(s * .2, -1.9, -.1), (s * .3, -1.95, .28)], .05, m['dark'], sides=7), 'dark')
# rigging, cargo, an anchor of stone, a hatch
S.crate(at(.36, -.95, 1.32, rx=9, rz=8), (.52, .44, .38), 4); S.crate(at(-.32, -1.05, 1.25, rx=10, rz=-12), (.42, .4, .3), 6); S.roll((0, -.62, 1.50), (1, 0, 0), 1.0, .17, canvas)
for x in (-.5, 0, .5): a(tube([W(x / 1.5 - .3 * (1 if x > 0 else -1), -.35), (x * .9, -.6, 1.70), (x * .8, -1.0, 1.56), W(x / 1.5, -1.55) + Vector((0, 0, .06))], .014, m['rope'], sides=5))
q = 1.62; c = W(q, -.05) + normal(W, q, -.05, ax) * .06; S.hatch(W(1.98, -1.05) + normal(W, 1.98, -1.05, ax) * .05, normal(W, 1.98, -1.05, ax), .40, m['wood'], slot=''); S.ladder(W(1.98, -1.05) + Vector((.12, 0, -.46)), (1, 0, 0), .98, .38, 4)
c = W(-2.0, 2.05) + normal(W, -2.0, 2.05, ax) * .08; a(tube([c + Vector((.12, 0, .45)), c + Vector((-.01, 0, .2)), c + Vector((-.06, 0, -.12))], .018, m['rope'], sides=5)); a(ball((.15, .13, .18), barn, Matrix.Translation(c + Vector((-.07, 0, -.26))), seed=4, seg=12, rough=.03)); a(tube(ring_pts(Matrix.Translation(c + Vector((-.07, 0, -.25))), .15, 14), .018, m['rope'], sides=5))
S.mend(W(-.95, -1.1) + normal(W, -.95, -1.1, ax) * .05, normal(W, -.95, -1.1, ax), .5, .36); S.aerial((-.52, .25, 1.47), ((0, 0, 0), (-.04, -.04, .42), (-.10, -.22, .86), (-.12, -.55, 1.16)), .018); S.dish((.55, .22, 1.42), (.3, .3, .9), .19, .26)
S.legs([(0, 1.45, .62), (-.85, -.75, .62), (.85, -.75, .62)], (-1.36, -1.02, -1.02), pad=.28, fold=(28, -118), thick=1.12); S.launch()
