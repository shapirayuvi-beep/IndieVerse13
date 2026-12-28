"""The houses of Hollow Town: black crooked timbers over rough blue stone, stained plaster, weathered boards, a window of leaded panes, boarded windows, steep roofs of
slate with moss. A bay is 3.1 m wide; the ground floor is 3.0 m high, a floor above it 2.6 m; the roofs stand at 56 degrees. The game leans each floor its own way."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from houses import *
reset(); W, G, U = BAY, 3.0, 2.6; PITCH = 56.0; HW = 4.6; HT = HW * math.tan(math.radians(PITCH)); L = 4.6
tim = wood('tim', '#4d4038', '#1d1815', '#7d6c5e', bump=.012).m; oak = wood('oak', '#6b5747', '#30261f', '#98826c', bump=.007).m; grey = wood('grey', '#77716a', '#3a3632', '#a39c90', bump=.008).m; frame = wood('frame', '#5a4c42', '#241d19', '#8d7d6c', paint='#3e5a50', worn=.75, bump=.005).m; shut = wood('shut', '#5a4c42', '#241d19', '#8d7d6c', paint='#5b4660', worn=.8, bump=.005).m; door = wood('door', '#54443a', '#221a16', '#8a7662', paint='#6d3f36', worn=.8, bump=.006).m
def stained(name, col, run, bare):
    """old plaster: rain has drawn long dark runs down it, it has let go of the wall in places"""
    p = plaster(name, col); r = p.ramp(p.noise(1.5, (1, 1, .16), 6, off=20), .48, .72); c = p.mix(p.math('MULTIPLY', r, .75), p.col, lin(run)); t = p.ramp(p.noise(.95, detail=6, warp=.4, off=50), .635, .65); c = p.mix(t, c, p.scale(lin(bare), p.math('MULTIPLY_ADD', p.noise(9, detail=4), .9, .5)))
    p.col, p.height, p.depth = c, p.math('SUBTRACT', p.height, p.math('MULTIPLY', t, 1.6)), .013; return p.m
pl = stained('plast', '#a5a18a', '#4c4d42', '#6a5d4f'); st = stone('foot', '#71757a', '#474a4f', '#9ea1a1', settled=True, bump=.016).m; bk = brick('brick', '#6d5350', '#443534', '#8f7670', mortar='#77736a', w=.25, h=.085).m; slate = roofpaint('slate', '#626d78', '#3f4852', '#8b959c', '#56653a', '#7f8b4c').m
glass = flat('pane', '#1d2624', .16).m; moss = flat('leaf', '#46552f', .85).m; moss2 = flat('leaf2', '#5a6338', .85).m; br, fe, cop = pal.brass, pal.iron, pal.copper; K = Bays('hol_', frame=frame, shut=shut, glass=glass); rec = (-W / 2, W / 2, 0, G); recu = (-W / 2, W / 2, 0, U); R = random.Random(5)
lit = lambda x, z, w, h, d=0, y=.035, **kw: tilted(litpane(x, z, w, h, y, **kw), x, z + h / 2, d)
def tilted(g, x, z, d): turn([g[0]], x, z, d); return g
def win(x, z, w, h, seed, d=0, **kw): return turn(K.casement(x, z, w, h, seed, **kw), x, z + h / 2, d)
def leads(x, z, w, h, d=0, y=.03, n=3):
    """a net of lead over the glass"""
    P = [];  k = h / w; q = lambda u, v: (x + u * w / 2, y, z + (v + 1) * h / 2)
    for i in range(1, n * 2):
        a = -1 + i / n
        for s in (-1, 1):
            pts = [(u, s * (u - a) * 1.0 + (0)) for u in (-1, 1)]; u0, u1 = max(-1, a - 1), min(1, a + 1); P.append(tube([q(u0, s * (u0 - a)), q(u1, s * (u1 - a))], .012, fe, sides=3))
    return turn(P, x, z + h / 2, d)
def ground(m=pl, foot=1.05, hole=None, seed=0):
    """big rough stones to the hip, then the wall; a sagging beam above"""
    P = dressed_stone(W, foot, st, seed + 3, .35, (.36, .8), .12, -.04, edge=.035, gap=.016) if foot else []; hh = None if hole is None else (hole[0], hole[1] - foot, *hole[2:]); P.append(face(W, G - foot, m, hh, .04, at(0, 0, foot), 11 + seed, .6, .02)); b = beam(W, .24, .27, tim, 0, -.08, G - .28, 13 + seed, rough=.014, cuts=(3, 0, 0))
    for v in b.data.vertices: v.co.z -= .035 * cos(v.co.x / W * pi)
    return P + [b]
def posts(xs, z0, z1, seed=20, w=.2): return [turn([beam(w if abs(x) < 1.4 else .15, .15, z1 - z0, tim, x, -.045, z0, seed + i, rough=.012, cuts=(0, 0, 2))], x, z0, 0 if abs(x) > 1.4 else 2.5 * (-1) ** i)[0] for i, x in enumerate(xs)]
def upper(m=pl, seed=0, xs=(-1.475, 1.475)): return [face(W, U, m, None, .04, None, 30 + seed, .6, .02), beam(W, .24, .23, tim, 0, -.08, 0, 31 + seed, rough=.012, cuts=(2, 0, 0)), beam(W, .16, .17, tim, 0, -.05, U - .17, 32 + seed, rough=.01)] + posts(xs, .2, U - .16, 33 + seed)
def planks(z0, z1, seed, lap=.19):
    """weather boards, some split, some gone grey"""
    n = max(1, round((z1 - z0) / lap)); s = (z1 - z0) / n; return [slab((W, .035, s + .035), (grey, oak, grey)[(i + seed) % 3], at(R.uniform(-.004, .004), -.045, z0 + s * (i + .5), rx=7, ry=R.uniform(-.35, .35)), seed + i, (2, 0, 0), .006, .006, segs=1, grain='x') for i in range(n)]
def boarded(x, z, w, h, seed): return [slab((w * R.uniform(1.15, 1.4), .035, .17), (grey, oak)[i % 2], at(x + R.uniform(-.05, .05), -.075 - .012 * i, z + h * (.2 + .3 * i), ry=R.uniform(-13, 13)), seed + i, (1, 0, 0), .006, .006, segs=1, grain='x') for i in range(3)]
def sill(x, z, w, seed=0): return [beam(w, .2, .09, oak, x, -.09, z, seed, edge=.012, cuts=(0, 0, 0))]
# ------------------------------------------------------------ ground floor
P = ground() + posts((-1.475, .1, 1.475), 1.05, G - .24) + [strut((-1.4, 1.15, -.045), (0, 2.6), .15, tim, 41, .1), strut((1.4, 1.2, -.045), (.75, 2.6), .12, tim, 42, -.08)] + [ball((R.uniform(.1, .2), .07, R.uniform(.1, .2)), (moss, moss2)[i % 2], at(-1.2 + .13 * i, -.08, .1 + .75 * (i % 5) / 5 * R.random()), i, 7, .05) for i in range(9)]; K.add('g_wall', P, card=rec)
P = ground(seed=5) + posts((-1.475, -.82, .84, 1.475), 1.05, G - .24, 50, .16) + win(0, 1.2, 1.1, 1.25, 55, -3, bars=(0, 0)) + leads(0, 1.2, 1.1, 1.25, -3) + K.shutters(0, 1.18, 1.2, 1.3, 57, hang=9, open_=14) + sill(0, 1.08, 1.5); K.add('g_win', P, dict(glow=glows([lit(0, 1.2, 1.1, 1.25, -3, .045)])), card=rec)
P = ground(bk, seed=9) + win(-.1, 1.2, 1.0, 1.2, 65, 2, bars=(1, 2)) + boarded(-.1, 1.2, 1.0, 1.2, 70) + sill(-.1, 1.08, 1.3) + [tube([(1.2, -.12, 0), (1.22, -.12, 1.5), (1.15, -.11, G)], .05, fe, sides=6), box(.18, .14, .12, fe, 1.15, -.1, 2.85)]; K.add('g_brick', P, card=rec)
P = ground(foot=.7, seed=12) + planks(.7, G - .26, 80) + posts((-1.475, 1.475), .7, G - .24, 90) + [slab((1.3, .06, .85), grey, at(-.15, -.33, .42, rx=-32), 100, (0, 0, 0), .01), box(1.24, .07, .06, fe, -.15, -.31, .3), box(1.24, .07, .06, fe, -.15, -.47, .1)] + [bar(.12, .75, .75 * .9, st, -.15 + s * .72, -.36, 0, 101 + s, .03, None, (0, 1, 0), .02, segs=1) for s in (-1, 1)][:0]; K.add('g_logs', P, card=rec)
dw, dh, dr = .56, 1.65, .62; P = ground(foot=0, hole=(0, 0, dw + .02, dh, dr), seed=14) + posts((-1.475, 1.475), 0, G - .24, 90) + arch(dw, dh, dr, .22, .22, st, seed=91, n=9, y=-.06, edge=.03) + [bar(.3 - .08 * (i % 2), .24, .41, st, s * (dw + .14), -.06, .01 + .415 * i, 95 + i + s, .03, None, (0, 0, 0), .012, segs=1) for s in (-1, 1) for i in range(4)] + dressed_stone(.42, .9, st, 17, .3, (.36, .5), .1, -.03)[:0]
for i in range(5): x = -.448 + .224 * i; P.append(beam(.215, .05, dh + dr * math.sqrt(max(0, 1 - (min(.5, abs(x)) / dw) ** 2)) - .02, door, x, .1, 0, 100 + i, edge=.006, cuts=(0, 0, 0)))
P += [tube([(-.5, .06, z), (.1, .05, z + .02), (.34, .05, z + .12)], .022, fe, sides=5) for z in (.42, 1.5)] + [tube([(-.5, .06, z), (.1, .05, z - .02), (.34, .05, z - .12)], .018, fe, sides=5) for z in (.42, 1.5)] + [ring(.08, .016, fe, at(.3, .045, 1.02, rx=90), n=10, sides=5), beam(1.7, .8, .15, st, 0, -.44, 0, 108, edge=.04, rough=.02), beam(1.2, .42, .14, st, .03, -.24, .13, 109, edge=.03, rough=.015)]
P += [tube([(1.04, -.05, 2.3), (1.03, -.25, 2.46), (1.03, -.42, 2.38), (1.03, -.42, 2.26)], .017, fe, sides=5)]; LP, lg = lantern(at(1.03, -.42, 2.28), fe, fe, .85); P += LP + [slab((.36, .02, .1), oak, at(-1.02, -.04, 1.72, ry=-8), 111, (0, 0, 0), .004), ball((.09, .05, .1), pal.pot, at(-1.02, -.07, 1.98), seg=8)]; K.add('g_door', P, dict(glow=glows([(lg, '#58d08a', '#c8ffd0')])), card=rec)
# a bay window that sags, full of bottles
bw = 1.1; pts = [(-bw, 0), (-.68, -.5), (0, -.56), (.68, -.5), (bw, 0)]; P = ground(bk, foot=0, hole=(0, .8, bw - .02, 1.5, 0), seed=18) + posts((-1.475, 1.475), 0, G - .24, 120); g = []
for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
    a = math.degrees(math.atan2(y1 - y0, x1 - x0)); l = math.hypot(x1 - x0, y1 - y0); M = at((x0 + x1) / 2, (y0 + y1) / 2, 0, rz=a); P += [box(l, .05, .5, oak, 0, 0, .3, 130 + i, M), beam(l + .06, .16, .09, tim, 0, -.02, .8, 132 + i, M, edge=.01, cuts=(0, 0, 0)), box(l, .06, .07, frame, 0, 0, 2.24, 133 + i, M), beam(.08, .1, 1.42, frame, -l / 2, 0, .86, 134 + i, M, edge=.01, cuts=(0, 0, 0))]
    q = leads(0, .88, l - .06, 1.36, 0, 0, 2 if l < .7 else 3); [o.data.transform(M) for o in q]; P += q; bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((x0 * 1.14, y0 * 1.2 - .02, 2.28), (x1 * 1.14, y1 * 1.2 - .02, 2.28), (x1 * .6, -.02, 2.86), (x0 * .6, -.02, 2.86))]); P.append(finish(bm, slate, None, 140 + i, smooth=False))
P += [tube([(s * .8, -.02, -.0), (s * .78, -.12, .2), (s * .7, -.44, .32)], .07, tim, sides=4, square=1) for s in (-1, 1)] + [slab((2 * bw - .1, .5, .03), oak, at(0, -.2, z), 145, (0, 0, 0), 0) for z in (.9, 1.5)]
for i in range(13): x = -.84 + .24 * (i % 8) + .06 * (i // 8); k = .8 + .3 * (i * 5 % 3) / 2; P.append(lathe([(.05 * k, 0), (.075 * k, .05 * k), (.07 * k, .15 * k), (.025 * k, .2 * k), (.025 * k, .28 * k), (.04 * k, .3 * k)], (pal.teal, cop, glass, pal.cream, moss2)[i % 5], at(x, -.3, (.92, 1.52)[i // 8]), 150 + i, 7))
g.append(litpane(0, .86, 2 * bw - .1, 1.4, .06, nu=8, curtain=2)); K.add('g_bow', P, dict(glow=glows(g)), card=rec)
# the shop: its shutters stay down, light in the slits
P = ground(foot=0, hole=(0, .7, 1.2, 1.45, 0), seed=22) + posts((-1.475, 1.475), 0, G - .24, 180) + [box(2.5, .07, .62, shut, 0, -.03, .06, 181)] + [box(.68, .02, .4, frame, -.82 + .82 * i, -.07, .17, 182 + i) for i in range(3)] + [beam(2.7, .32, .08, oak, 0, -.1, .66, 185, edge=.012), turn([beam(2.75, .1, .42, shut, 0, -.09, 2.22, 186, edge=.02)], 0, 2.4, -1.4)[0]] + [slab((.39, .04, 1.42 if i != 4 else 1.0), (grey, shut, oak)[i % 3], at(-1.0 + .4 * i, -.03, 1.45 if i != 4 else 1.66, ry=R.uniform(-2, 2)), 190 + i, (0, 0, 1), .008, segs=1) for i in range(6)] + [box(2.3, .012, .22, br, 0, -.15, 2.32, 199)]; K.add('g_shop', P, dict(glow=glows([litpane(0, .76, 2.36, 1.38, .06, nu=8, curtain=2)])), card=rec)
# ------------------------------------------------------------ the floors above
P = upper() + [strut((-1.4, .22, -.045), (1.4, 2.42), .16, tim, 210, .16, n=4), strut((1.4, .22, -.05), (-1.4, 2.42), .14, tim, 211, -.08, n=4)]; K.add('u_cross', P, card=recu)
P = upper(seed=1) + planks(.24, U - .16, 215); K.add('u_plain', P, card=recu)
P = upper(seed=2, xs=(-1.475, -.7, .66, 1.475)) + win(0, .8, .95, 1.2, 220, 3, bars=(1, 2)) + K.shutters(0, .78, 1.05, 1.25, 222, hang=-7, open_=20, sides=(1, -1)) + sill(0, .68, 1.35) + [strut((-1.4, .24, -.045), (-.74, .72), .12, tim, 224), strut((1.4, .24, -.045), (.72, .72), .12, tim, 225)]; K.add('u_win', P, dict(glow=glows([lit(0, .8, .95, 1.2, 3)])), card=recu)
P = upper(seed=3, xs=(-1.475, .03, 1.475)) + [q for s in (-1, 1) for q in win(s * .74, .85 + .05 * s, .72, 1.1, 230 + s, -3 * s, bars=(0, 0)) + leads(s * .74, .85 + .05 * s, .72, 1.1, -3 * s, n=2) + [strut((s * 1.4, .24, -.045), (s * .1, .76), .12, tim, 232 + s, -.06 * s)]] + [beam(W, .14, .11, tim, 0, -.05, .7, 236)]; K.add('u_twin', P, dict(glow=glows([lit(s * .74, .85 + .05 * s, .72, 1.1, -3 * s, .045) for s in (-1, 1)])), card=recu)
P = upper(seed=4, xs=(-1.475, -.62, .62, 1.475)) + win(0, .22, 1.0, 1.9, 240, 0, bars=(1, 3)) + [beam(2.7, .95, .1, grey, 0, -.5, .02, 243, edge=.012)] + turn([beam(2.8, .08, .09, tim, 0, -.94, .92, 244, edge=.012, cuts=(2, 0, 0))], 0, .92, 1.6) + [beam(.1, .1, 1.05, tim, x, -.93, .02, 245, edge=.01, cuts=(0, 0, 0)) for x in (-1.34, 1.34)] + [beam(.08, .86, .08, tim, s * 1.34, -.5, .92, 246) for s in (-1, 1)] + turn([box(.05, .05, .84, grey, -1.1 + .22 * i, -.94, .1, 247 + i) for i in range(11) if i != 7], 0, .5, 1.4)
P += [tube([(s * 1.1, -.06, -.62), (s * 1.1, -.2, -.25), (s * 1.1, -.85, -.02)], .065, tim, None, 248 + s, 4, square=1) for s in (-1, 1)] + [tube([(.9, -.94, .9), (.9, -.95, .62)], .008, fe, sides=3)]; LP, lg = lantern(at(.9, -.95, .64), fe, fe, .9); K.add('u_balcony', P + LP, dict(glow=glows([lit(0, .22, 1.0, 1.9), (lg, '#58d08a', '#c8ffd0')])), card=recu)
K.free('post', [beam(.28, .28, U, tim, 0, 0, 0, 250, edge=.03, rough=.018, cuts=(0, 0, 2)), beam(.36, .36, .14, tim, 0, 0, U - .3, 251, edge=.04), tube([(0, 0, -.6), (-.02, -.02, -.3), (-.12, -.12, 0)], .12, tim, None, 252, 4, square=1)], size=3)
K.free('quoin', [bar(.54 if i % 2 else .36, .36 if i % 2 else .54, .485, st, .07 if i % 2 else -.02, .07 if not i % 2 else -.02, .5 * i, 260 + i, .04, None, (0, 0, 0), .014, segs=1, chips=.05) for i in range(6)], size=3)
# ------------------------------------------------------------ gables, roofs
tn = HT / HW
for i, nm in enumerate(('gable', 'gable_b')):
    P = [triangle(HW, HT, pl)] + [beam(2 * (HW - z / tn), .2, .22, tim, 0, -.07, z, 280 + i, rough=.014, cuts=(3, 0, 0)) for z in (0, 2.3, 4.5)] + [beam(.18, .14, min(2.3, (HW - abs(x)) * tn) - .2, tim, x, -.045, .2, 283 + k) for k, x in enumerate((-3.2, -2.1, -.95, .95, 2.1, 3.2))] + [beam(.17, .14, HT - 4.9, tim, 0, -.045, 4.6, 290, cuts=(0, 0, 0))] + [strut((s * 1.9, 2.5, -.05), (s * .2, 4.45), .13, tim, 293 + s, .12 * s) for s in (-1, 1)]
    if i == 0: P += planks(4.7, 5.0, 294)[:0] + win(0, .5, 1.15, 1.45, 295, 2, bars=(0, 0)) + leads(0, .5, 1.15, 1.45, 2) + sill(0, .36, 1.5) + win(0, 2.75, .7, .95, 297, -4, bars=(1, 1)); g = [lit(0, .5, 1.15, 1.45, 2, .045), lit(0, 2.75, .7, .95, -4)]
    else: P += [ball((.62, .05, .62), glass, at(0, .02, 1.3), seg=14), ring(.64, .07, tim, at(0, -.03, 1.3, rx=90), n=16, sides=6), box(.05, .05, 1.24, frame, 0, -.02, .68), box(1.24, .05, .05, frame, 0, -.02, 1.28)] + [strut((s * 1.75, .25, -.05), (s * .75, .95), .12, tim, 291 + s) for s in (-1, 1)] + boarded(0, 2.75, .8, 1.0, 298); o = litpane(0, .74, 1.12, 1.12, -.035, nu=6, nv=6, curtain=2)
    if i == 1:
        for v in o[0].data.vertices: r = max(abs(v.co.x), abs(v.co.z - 1.3)); q = math.hypot(v.co.x, v.co.z - 1.3) or 1; v.co.x *= r / q; v.co.z = 1.3 + (v.co.z - 1.3) * r / q
        g = [o]
    K.add(nm, P, dict(glow=glows(g)), card=[(-HW, 0), (HW, 0), (0, HT)])
for i, nm in enumerate(('roof', 'roof_b')):
    lo = tilecourse(W, L, 13, slate, i * 7 + 2, .05, .035); hi = slates(W, L, 13, slate, i * 7 + 2, .05, moss=(.35, 1.0)[i], lost=(.01, .04)[i]); K.made.append(('hol_' + nm, lo, hi, {}, dict(size=5))); K.far.append(('fhol_' + nm, hi, -W / 2, W / 2, 0, L, None, {}, dict(size=30)))
P = [setmoss(slab((W / 6 + .04, .04, .3), slate, at(-W / 2 + W * (k + .5) / 6, s * .1, -.02 + .012 * (k % 2), rx=-s * 38, ry=R.uniform(-1.5, 1.5)), 320 + k, (0, 0, 0), .008, .006, segs=1), .8 * (k % 2)) for k in range(6) for s in (-1, 1)] + [tube([(-W / 2, 0, .12), (W / 2, 0, .12)], .035, fe, sides=5)]; K.free('ridge', P, size=3)
K.made.append(('hol_barge', verge(L, tim, lambda t: .26 + .09 * abs(sin(t * pi * 3.5)) ** .5), None, {}, dict(size=4)))
# ------------------------------------------------------------ a dormer with a pointed cap: front at y 0
dwd, dht = 1.35, 1.35; P = [face(dwd, dht, pl, None, .04, None, 340, .8, .01), beam(dwd + .1, .16, .14, tim, 0, -.05, 0, 341), beam(dwd + .1, .14, .13, tim, 0, -.05, dht - .1, 342)] + [beam(.13, .13, dht, tim, s * (dwd / 2 - .05), -.04, 0, 343 + s, cuts=(0, 0, 0)) for s in (-1, 1)] + K.casement(0, .28, .85, .9, 345, bars=(0, 0)) + leads(0, .28, .85, .9, n=2) + [bar(.04, 1.4, dht, grey, s * dwd / 2, .72, 0, 347, 0, None, (0, 0, 0)) for s in (-1, 1)]; rise = 1.5
bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-dwd / 2 - .02, 0, dht), (dwd / 2 + .02, 0, dht), (0, 0, dht + rise - .08))]); P.append(finish(bm, tim, None, 348, smooth=False)); sl = math.degrees(math.atan2(rise, dwd / 2 + .12)); rl = math.hypot(rise, dwd / 2 + .12) + .12; lo_, hh = [], []
for s in (-1, 1):
    M = at(0, .85, dht + rise) @ at(rz=90 * s) @ at(rx=-(90 - sl)) @ at(0, 0, -rl); q = tilecourse(2.2, rl, 6, slate, 350 + s, .015, .03, 2); q.data.transform(M); lo_.append(q); q = slates(2.2, rl, 6, slate, 350 + s, .015, moss=.7); q.data.transform(M); hh.append(q)
top = lathe([(.07, 0), (.1, .08), (.03, .16), (.025, .5), (.06, .56), (0, .64)], fe, at(0, -.2, dht + rise - .05), 351, 7); base = join(windows_in(P, K.holes) + [top, tube([(0, -.27, dht + rise + .01), (0, 1.95, dht + rise + .01)], .07, fe, None, 355, 5)]); K.made.append(('hol_dormer', strip(join([dup(base)] + lo_), lambda c, n: n.y > .85), join([base] + hh), dict(glow=glows([litpane(0, .28, .85, .9, .045)])), dict(size=3)))
# ------------------------------------------------------------ a turret under a long bent hat
n = 6; rr = 1.05; TH = 3.6; P = [lathe([(.08, -1.6), (.24, -1.4), (.34, -.9), (.66, -.45), (.74, -.3), (1.04, -.1), (1.16, 0), (1.16, .12), (1.05, .14)], tim, None, 360, n, flat=True)]; g = []
for i in range(n):
    M = at(rz=(i + .5) / n * 360) @ at(0, -rr * cos(pi / n) - .02, .12); w = 2 * rr * sin(pi / n); wl = face(w, TH - .12, pl, None, .03, None, 361 + i, 1.5, .01); P += [wl, box(w, .1, .13, tim, 0, -.03, 1.0, 370, M), box(w, .08, .12, tim, 0, -.03, TH - .26, 371, M), beam(.14, .14, TH - .12, tim, -w / 2, 0, 0, 372 + i, M, cuts=(0, 0, 0))]
    if i != 3: q = K.casement(0, 1.25, .6, 1.4, 380 + i, bars=(0, 0)) + leads(0, 1.25, .6, 1.4, n=2); windows_in([wl], K.holes); [o.data.transform(M) for o in q]; P += q; o, c = litpane(0, 1.25, .6, 1.4, .045, nu=2, nv=3, curtain=2); o.data.transform(M); g.append((o, '#d87a2c', '#ffcf78'))
    wl.data.transform(M)
hl, hh = hatted([(1.62, -.2), (1.4, .1), (1.02, .9), (.72, 2.0), (.42, 3.4), (.18, 4.9), (.04, 6.0)], slate, at(0, 0, TH), 390, 12, 19, bendk=.028); P += [bend(lathe([(.05, 5.9), (.1, 6.0), (.04, 6.12), (.025, 6.8), (0, 6.9)], fe, None, 395, 6), .028)]; P[-1].data.transform(at(0, 0, TH)); base = join(P); K.made.append(('hol_turret', join([dup(base), hl]), join([base] + hh), dict(glow=glows(g)), dict(size=6)))
# ------------------------------------------------------------ chimneys that lean two ways
P = [slab((.72 - .012 * j + (.12 if j in (4, 11) else 0), .66 - .012 * j + (.12 if j in (4, 11) else 0), .335), bk if j % 5 else st, at(.09 * sin(j * .55), .05 * sin(j * .8), .165 + .33 * j, rz=3 * sin(j * 1.7), ry=2.5 * sin(j * .9)), 500, (0, 0, 0), .02, .01, segs=1) for j in range(12)] + [lathe([(.12, 0), (.14, .1), (.1, .55), (.16, .62), (.12, .7)], pal.pot, at(.09 * sin(6) + x, y, 4.0, ry=d), 512, 8, .006) for x, y, d in ((-.16, -.1, 5), (.18, .1, -8))]; K.free('chimney', P)
K.save('town_hwall', 2048, reach=.08)
