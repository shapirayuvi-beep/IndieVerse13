"""The Abandoned House, its shell: papered walls that peel, doorways, dirty windows, warped floors, a coffered ceiling, the carved staircase and the balcony.
Walls: front at y 0, 2.5 wide and 6 high; doorways are .4 thick with a finished side front and back, their middle at y 0."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from rooms import *
reset(); made = []; H = 6.0; W = 2.5
dk = wood('mdark', '#4a3224', '#1f130d', '#7a583e', bump=.004).m; pn = wood('mpanel', '#5c3f2b', '#2b1a11', '#8a6546', bump=.004).m; fl = wood('mfloor', '#6a5140', '#33241b', '#94775e', bump=.006).m
pa = wallpaper('mpaper', '#40605a', '#9fae8a', p=.5, q=.75, torn=.25).m; pb = wallpaper('mpaper2', '#3d5b56', '#96a583', p=.5, q=.75, torn=1.0, damp=1.3).m
pl = plaster('mplaster', '#8f8570').m; lath = wood('lath', '#8a7355', '#4b3a28', '#b39b78').m; br = pal.brass; red = cloth('mred', '#6e2630', bump=.004).m; frame_ = wood('mframe', '#5a4a3c', '#2a2018', '#8d7a66', paint='#8b8878', worn=.75).m
def flap(x, z, w, L, sd, up=False):
    """a strip of paper that has come loose and curls away from the wall, showing its pale back"""
    def f(u, v):
        a = v * 2.6; r = L / 2.6; return (x + (u - .5) * w * (1 - .25 * v) + .03 * sin(v * 5 + sd), -.006 - r * (1 - cos(a)) * .9, z + (1 if up else -1) * -r * sin(a) * (1.0 if v < .6 else .97))
    return sheet(f, paper('back', '#a99f84').m if 'back' not in PAINTS else PAINTS['back'].m, seed=sd, nu=5, nv=9, thick=.006)
def base(w, sd, cap=True, wains=True):
    P = panelling(w, 1.16, dk, pn, seed=sd, n=max(1, round(w / .62))) if wains else []
    if cap: P += [mould(w, CORNICE, dk, at(0, 0, H - .34), sd + 1), mould(w, ((0, 0), (.02, .01), (.03, .05), (0, .07)), dk, at(0, 0, H - .75), sd + 2)]
    return P
for i, (nm, m) in enumerate((('manor_wall', pa), ('manor_wall_b', pb))):
    P = [face(W, H, m, seed=4, wob=.014)] + base(W, 10 + i * 50)
    if i:                                                                       # the bad wall: a hole down to the laths
        cx, cz = .35, 3.1; P = [face(W, H, m, (cx, cz - .42, .46, .3, .5), seed=4, wob=.014)] + base(W, 60)
        P += [bar(1.2, .014, .042, lath, cx, .04, cz - .5 + k * .062, 70 + k, .004, cuts=(2, 0, 0), bend=.004) for k in range(20) if k not in (7, 8, 15)]; P.append(bar(W, .02, 1.6, dk, 0, .1, cz - .7, 5, 0))
        for k in range(15):                                                     # broken rim of plaster
            a = k / 15 * tau; P.append(boulder_(.09 + .05 * (k % 3), pl, (cx + cos(a) * .47, .012, cz - .02 + sin(a) * .5), k)) if False else P.append(ball((.1 + .03 * (k % 3), .018, .08 + .03 * (k % 2)), pl, at(cx + cos(a) * .5, .006, cz + .02 + sin(a) * .5, ry=k * 40), k, seg=8, rough=.03))
        P += [flap(-.75, 5.1, .5, 1.25, 1), flap(1.0, 4.7, .36, .7, 3), flap(-.35, 2.2, .3, .5, 5)]
    else: P += [flap(.8, 5.16, .3, .5, 2)]
    made.append((nm, join(P), {}, dict(size=9)))
def casing(hw, top, y, side, rise=0.0, sd=0):
    """a carved door frame on one side of a wall: plinth, fluted uprights, blocks at the corners, a cap"""
    T = at(0, y, 0) @ at(rz=0 if side < 0 else 180); P = []
    for s in (-1, 1):
        P += [bar(.26, .07, top, dk, s * (hw + .13), -.035, 0, sd + s, .01, T, (0, 0, 4)), bar(.3, .11, .34, dk, s * (hw + .13), -.05, 0, sd + s + 4, .014, T), bar(.3, .1, .28, pn, s * (hw + .13), -.05, top, sd + s + 6, .016, T)]
        P += [bar(.03, .02, top - .5, pn, s * (hw + .13) + q * .065, -.078, .4, sd + q + 9, .008, T, (0, 0, 2)) for q in (-1, 0, 1)]; P.append(lathe([(.085, 0), (.09, .012), (.05, .02), (.045, .035), (.01, .045)], br, T @ at(s * (hw + .13), -.1, top + .14, rx=90), sides=12))
    P += [bar(hw * 2, .07, .28, dk, 0, -.035, top, sd + 20, .012, T, (4, 0, 0)), mould(hw * 2 + .72, ((.0, 0), (.1, 0), (.12, .05), (.17, .08), (.19, .14), (0, .14)), dk, T @ at(0, 0, top + .28), sd + 21)]
    for k in range(9): a = (k - 4) * .17; P.append(ball((.05, .03, .11 - .008 * abs(k - 4)), pn, T @ at(sin(a) * .3, -.08, top + .1 + cos(a) * .1 - .02, ry=math.degrees(a)), k, seg=8))          # a carved fan
    return P
for nm, w, hw, top in (('manor_door', 4.0, 1.5, 3.2), ('manor_door_wide', 5.0, 2.0, 4.0)):
    P = []
    for s in (-1, 1):
        T = at(0, -.2, 0) if s < 0 else at(0, .2, 0, rz=180); P.append(face(w, H, pa, (0, 0, hw, top, 0), M=T, seed=4)); e = w / 2 - hw - .26
        for q in (-1, 1):
            if e > .1: P += panelling(e, 1.16, dk, pn, T @ at(q * (w / 2 - e / 2), 0, 0), 31, 1)
        P += [mould(w, CORNICE, dk, T @ at(0, 0, H - .34), 33)]; P += casing(hw, top, s * .2, s, sd=40 + s * 5)
    for s in (-1, 1): P.append(bar(.05, .42, top, dk, s * (hw + .02), 0, 0, 60 + s, .006, cuts=(0, 0, 3)))
    P.append(bar(hw * 2, .42, .05, dk, 0, 0, top - .02, 62, .006)); P.append(bar(hw * 2, .5, .03, fl, 0, 0, 0, 63, .008)); made.append((nm, join(P), {}, dict(size=9)))
def window(z0, z1, hw, boards, sd):
    P = [face(W, H, pa, (0, z0, hw, z1 - z0 - .3, .3), seed=4, t=.06)] + base(W, sd, wains=z0 > 1.2)
    if z0 <= 1.2: 
        for s in (-1, 1): e = W / 2 - hw - .14; P += panelling(e, 1.16, dk, pn, at(s * (W / 2 - e / 2), 0, 0), sd + 9, 1)
        P += panelling(hw * 2 + .2, z0 - .06, dk, pn, at(0, 0, 0), sd + 12, 3)
    for s in (-1, 1): P += [bar(.14, .08, z1 - z0 - .3, dk, s * (hw + .06), -.04, z0, sd + s, .012, cuts=(0, 0, 3)), bar(.06, .22, z1 - z0 - .3, frame_, s * hw, .1, z0, sd + s + 2, .006)]
    P += [bar(hw * 2 + .5, .26, .07, dk, 0, -.05, z0 - .06, sd + 5, .014), mould(hw * 2 + .3, RAIL, dk, at(0, 0, z0 - .16), sd)]; P.append(tube([(cos(a) * (hw + .06), -.05, z1 - .3 + sin(a) * .36) for a in np.linspace(0, pi, 15)], .075, dk, sides=6, square=.3))
    n = 3
    for k in range(1, n): P.append(bar(.035, .035, z1 - z0 - .02, frame_, -hw + 2 * hw * k / n, .13, z0, sd + k, .006, cuts=(0, 0, 2)))
    m = max(3, int((z1 - z0) / .62))
    for k in range(1, m): P.append(bar(hw * 2, .035, .035, frame_, 0, .13, z0 + (z1 - z0) * k / m, sd + 9 + k, .006, cuts=(2, 0, 0)))
    for k, (z, a) in enumerate(boards): P.append(bar(hw * 2 + .36, .03, .19, fl, 0, -.1, z, sd + 20 + k, .008, at(0, 0, 0) @ at(0, 0, z) @ at(ry=a) @ at(0, 0, -z), chips=.03, bend=.02))
    # torn curtains, each half its own length, holding on to the rail by some of their rings
    P.append(tube([(-W / 2 + .1, -.2, z1 + .2), (0, -.2, z1 + .185), (W / 2 - .1, -.2, z1 + .2)], .018, br, sides=7)); P += [ball((.04,) * 3, br, at(s * (W / 2 - .1), -.2, z1 + .2), seg=9) for s in (-1, 1)]
    for s in (-1, 1):
        lo = .12 if s < 0 else .5 + .2 * (sd % 3)
        def f(u, v, s=s, lo=lo):
            L = z1 + .16 - lo; rag = (.35 * max(0, noise.noise(V((u * 6, sd, s)))) + .12 * noise.noise(V((u * 17, sd, 2)))) ; z = z1 + .16 - v * (L - rag * v) - .1 * sin(u * pi * 3) ** 2 * (1 - v) * .5
            wd = .5 * (1 - .3 * math.exp(-((v - .55) / .2) ** 2)); a = u * tau * 5; return (s * (W / 2 - .12 - u * wd), -.2 + sin(a + v * 3) * .045 * (1 - .3 * v) + .03 * sin(v * 6), z)
        P.append(sheet(f, red, seed=sd + s, nu=36, nv=16, thick=.01)); P += [ring(.03, .005, br, at(s * (W / 2 - .15 - k * .09), -.2, z1 + .19, ry=90), n=8, sides=4) for k in range(5)]
    z = lambda q: tuple(np.array((.30, .42, .62)) * (.55 + .5 * (q[2] - z0) / (z1 - z0)) * (.72 + .5 * noise.fractal(V((q[0] * 2.4, 0, q[2] * 1.7 + sd)), 1, 2, 5)))
    bm = bmesh.new(); G = [[bm.verts.new((-hw + 2 * hw * i / 12, .16, z0 + (z1 - z0) * j / 24)) for j in range(25)] for i in range(13)]
    for i in range(12):
        for j in range(24):
            if math.hypot((i + .5) / 6 - 1, 0) < 2: bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
    return join(P), dict(glow=glows([(finish(bm, plain()), z)]))
o, g = window(1.4, 4.5, .95, ((2.0, 14), (2.75, -9), (3.5, 5)), 100); made.append(('manor_window', o, g, dict(size=9)))
o, g = window(.7, 5.2, 1.0, (), 130); made.append(('manor_window_tall', o, g, dict(size=9)))
P = [bar(.34, .12, H, dk, 0, -.06, 0, 200, .012, cuts=(0, 0, 6)), bar(.42, .2, 1.2, dk, 0, -.1, 0, 201, .016), bar(.46, .24, .22, dk, 0, -.12, 0, 202, .02), mould(.46, RAIL, dk, at(0, -.2, 1.14), 203), bar(.26, .05, 3.8, pn, 0, -.135, 1.4, 204, .02, cuts=(0, 0, 4))]           # pilaster hides the joints
P += [bar(.03, .02, 3.4, dk, q * .07, -.165, 1.6, 205 + q, .008) for q in (-1, 0, 1)]; P += [bar(.5, .28, .1, dk, 0, -.14, 5.56, 210, .02), bar(.44, .22, .34, dk, 0, -.11, 5.66, 211, .02)]
for s in (-1, 1):                                                              # a scroll and leaves for a capital
    P.append(tube([(s * (.07 + (.1 - .012 * k) * cos(k * .55)), -.2, 5.46 + (.085 - .0105 * k) * sin(k * .55)) for k in range(9)], [.03 - .002 * k for k in range(9)], pn, sides=6))
P += [ball((.05, .035, .13), pn, at(0, -.18, 5.38), seg=10)]; made.append(('manor_pilaster', join(P), {}, dict(size=7)))
R = random.Random(5)
for i, nm in enumerate(('manor_floor', 'manor_floor_b')):                       # 5 by 5: boards that have warped, with a broken one
    P = [bar(5, 5, .02, pal.black, 0, 0, -.12, 1, 0, cuts=(0, 0, 0))]; y = -2.5; k = 0; n = 21; bw = 5 / n
    for r in range(n):
        x = -2.5
        while x < 2.49:
            L = min(2.5 - x, R.uniform(1.4, 3.2)); L = 2.5 - x if 2.5 - x - L < .5 else L; k += 1; yy = -2.5 + bw * (r + .5); gone = i and R.random() < .05
            if gone: 
                a = L * .45; P.append(bar(a, bw - .012, .035, fl, x + a / 2, yy, -.04, 300 + k, .006, rough=.004, segs=1)); P.append(bar(L - a - .22, bw - .012, .035, fl, x + L - (L - a - .22) / 2, yy, -.075, 700 + k, .006, at(0, 0, 0, rx=0), segs=1))
            else: P.append(bar(L - .01, bw - .012, .035, fl, x + L / 2, yy, -.037 + R.uniform(-.006, .006), 300 + k, .006, at(0, yy, 0) @ at(rx=R.uniform(-1.6, 1.6)) @ at(0, -yy, 0), (max(1, int(L / .5)), 0, 0), rough=.004, bend=.006, segs=1))
            x += L
    made.append((nm, join(P), {}, dict(size=9)))
P = [face(5, 5, pl, M=at(0, 2.5, .3, rx=90), seed=9, wob=.03, step=.5)]         # ceiling 5 by 5, underside at z 0: beams with mouldings, stained plaster between, a place where the laths show
for k in range(2): P += [bar(5, .26, .3, dk, 0, -2.5 + 2.5 * k + .0, 0, 400 + k, .02, rough=.006), mould(5, ((0, 0), (.08, 0), (.03, .09), (0, .1)), dk, at(0, -2.5 + 2.5 * k - .12, .16), 5), mould(5, ((0, 0), (.08, 0), (.03, .09), (0, .1)), dk, at(0, -2.5 + 2.5 * k + .12, .16, rz=180), 6)]
for k in range(4): P.append(bar(.16, 2.24, .18, dk, -2.5 + 1.25 * k, -1.25, .1, 410 + k, .014)); P.append(bar(.16, 2.24, .18, dk, -2.5 + 1.25 * k, 1.25, .1, 420 + k, .014))
P += [ball((.16, .16, .05), pn, at(-2.5 + 2.5 * k, -2.5 + 2.5 * j, -.01), seg=12) for k in range(2) for j in range(2)]; P += [bar(.9, .042, .012, lath, .62, .75 + q * .075, .27, 430 + q, .003, bend=.01) for q in range(9)]
made.append(('manor_ceiling', join(P), {}, dict(size=9)))
# the staircase: 2.4 wide, climbs 3.4 over 7 m toward +y, first step at y 0; carved sides, balusters, a worn carpet held by brass rods
P = []; n = 11; rs, go = 3.4 / n, 7.0 / n
for i in range(n):
    z = rs * (i + 1); y = go * i; P += [bar(2.4, go + .05, .05, pn, 0, y + go / 2 - .025, z - .05, 500 + i, .014, cuts=(3, 0, 0)), bar(2.3, .03, rs - .04, dk, 0, y + .035, z - rs, 520 + i, .004)]
    def f(u, v, i=i, z=z, y=y):
        q = v * (rs + go); return ((u - .5) * 1.25 + .012 * sin(q * 9 + i), y - .035 + max(0, q - rs), z - rs + min(rs, q) + .006 + .008 * noise.noise(V((u * 5, q * 5, i))))
    P.append(sheet(f, red, seed=540 + i, nu=5, nv=8, thick=.014)); P.append(tube([(-.7, y + .008, z - rs + .03), (.7, y + .008, z - rs + .03)], .012, br, sides=6)); P += [ball((.022,) * 3, br, at(s * .7, y + .008, z - rs + .03), seg=7) for s in (-1, 1)]
    for s in (-1, 1):
        P.append(slab((.09, go + .02, z), dk, at(s * 1.2, y + go / 2, z / 2), 560 + i, (0, 0, 1), .006))
        P += [spindle(.86 + (.1 if q else 0), .042, dk, at(s * 1.2, y + .16 + q * go * .5, z - .01), 580 + i * 2 + q, 7) for q in (0, 1)]
        P.append(tube([(s * 1.255, y + go * .5 + cos(a) * r, z - .17 + sin(a) * r) for a, r in ((k * .7, .1 - .009 * k) for k in range(9))], .014, pn, sides=5))       # a scroll on every step end
for s in (-1, 1):
    a = V((s * 1.2, .05, .97)); b = V((s * 1.2, 7.0, 3.4 + .93)); P.append(tube([a, a + (b - a) * .3, a + (b - a) * .65, b], .062, pn, sides=8, square=.25))
    P += [bar(.2, .2, 1.3, dk, s * 1.2, -.1, 0, 600 + s, .02), mould(.24, RAIL, dk, at(s * 1.2, -.2, .3)), lathe([(.13, 0), (.14, .03), (.08, .05), (.07, .09), (.13, .16), (.15, .24), (.12, .32), (.05, .37), (.03, .42), (.012, .46)], pn, at(s * 1.2, -.1, 1.3), 5, 12)]
made.append(('manor_stairs', join(P), {}, dict(size=9)))
# the balcony: 16 by 2.6, its floor at z 0, the edge at y -1.3
P = [bar(16, .25, .035, fl, 0, -1.18 + k * .26, -.035, 620 + k, .006, rough=.004) for k in range(10)]; P += [bar(16, .16, .3, dk, 0, -1.22, -.34, 640, .016, rough=.006), mould(16, ((0, 0), (.02, 0), (.06, .05), (.06, .1), (.1, .14), (.1, .2), (0, .2)), pn, at(0, -1.3, -.2), 641)]
P += [bar(.14, 2.5, .2, dk, -7.6 + 1.9 * k, 0, -.25, 650 + k, .012) for k in range(9)]; P += [spindle(.94, .045, dk, at(-5.1 + k * .255, -1.24, 0), 660 + k, 7) for k in range(41)]; P += [bar(10.5, .12, .08, pn, 0, -1.24, .94, 700, .02), bar(10.5, .08, .05, dk, 0, -1.24, .03, 701, .01)]
for x in (-7.5, -3.0, 3.0, 7.5):
    P += [lathe([(.24, 0), (.24, .3), (.19, .34), (.17, .4), (.15, 1.2), (.13, 2.5), (.17, 2.62), (.15, 2.66), (.22, 2.82), (.25, 2.9), (.25, 3.06)], dk, at(x, -.2, -3.4), 5, 14), bar(.56, .56, .12, dk, x, -.2, -3.4, 702, .016)]
    P += [tube([(x + s * .16, -.2, -.95), (x + s * .3, -.2, -.6), (x + s * .75, -.2, -.36)], [.05, .06, .045], pn, sides=6) for s in (-1, 1) if abs(x + s) < 8]
P += [bar(.22, .22, 1.22, dk, s * 5.3, -1.24, -.02, 720 + s, .02) for s in (-1, 1)]; P += [ball((.13,) * 3, pn, at(s * 5.3, -1.24, 1.32), seg=12) for s in (-1, 1)]; made.append(('manor_balcony', join(P), {}, dict(size=14)))
done(made, 'hall_manor')
