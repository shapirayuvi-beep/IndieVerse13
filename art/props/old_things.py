"""What other travellers left on Hearth: a patched canvas tent, its cold fire and pack, a bedroll, and the probe that came down long ago and has been leaning in the grass ever since.
Fronts face -Y, foot at z 0."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from inside import *
reset(); made = []; R = random.Random(8); lg = bark('pole', '#8a6f52', '#3d2d20', '#b59a78', scale=9, bump=.012, green=0).m; ro = pal.rope; fe = pal.iron; br = pal.brass
# ---- tent: ridge along y, canvas hanging between the poles, laced patches, one flap tied back
L, W, H = 1.75, 1.5, 2.05; ca = cloth('canvas', '#b98a5a', bump=.004).m; cb = cloth('canvas2', '#9d5c3c', bump=.004).m; cc = cloth('canvas3', '#5f7f78', bump=.004).m; P = []
def side(s, lift=0.0, grow=0.0):
    def f(u, v):
        y = (u * 2 - 1) * L * (1 + .06 * v); t = 1 - v; sag = .15 * math.sin(v * math.pi) * (.45 + .55 * math.sin(u * math.pi)); hem = .035 * math.sin(u * 19 + s) * (1 - v) ** 3; fold = .012 * math.sin(u * 37 + 4 * v) * (1 - v)
        z = H * v - .09 * math.sin(u * math.pi) * v + .01; x = s * (W * t + .02 + hem + fold) - s * sag; return V((x + s * lift * .8, y, z + lift * .6))
    return f
for s in (-1, 1): P.append(sheet(side(s), ca, None, 3 + s, 40, 24, .014))
def patch(s, u0, u1, v0, v1, m, k):
    g = side(s, .012); P.append(sheet(lambda u, v: g(u0 + (u1 - u0) * u + .008 * math.sin(v * 9 + k), v0 + (v1 - v0) * v + .008 * math.sin(u * 11 + k)), m, None, k, 8, 8, .01)); e = side(s, .024)
    for i in range(7):                                                                              # big honest stitches
        for a, b in (((u0 + (u1 - u0) * (i + .3) / 7, v0 - .008), (u0 + (u1 - u0) * (i + .45) / 7, v0 + .02)), ((u0 + (u1 - u0) * (i + .3) / 7, v1 - .02), (u0 + (u1 - u0) * (i + .45) / 7, v1 + .008))): P.append(tube([e(*a), e(*b)], .0055, ro, sides=4))
patch(1, .55, .8, .3, .62, cb, 1); patch(-1, .18, .42, .42, .75, cc, 2); patch(-1, .62, .74, .15, .32, cb, 3); patch(1, .16, .3, .1, .26, cc, 4)
P.append(sheet(lambda u, v: V(((u * 2 - 1) * W * (1 - v) * .97, L * .95 - .05 * math.sin(v * 3), H * .96 * v)), ca, None, 7, 16, 12, .012))                            # the closed back
P.append(sheet(lambda u, v: V((-W * (1 - v) * .97 + u * (W * .92 * (1 - v) + .02) - .02 * math.sin(u * 14) * (1 - v), -L * .98 - .05 * math.sin(u * 9 + v * 2) * (1 - v), H * .95 * v + .02)), ca, None, 8, 20, 16, .012))   # one flap hanging
P.append(sheet(lambda u, v: V((W * (1 - v) * .97 - u * (.2 + .22 * abs(v - .42)) * (1 - v), -L * 1.0 - .16 * math.sin(u * 3.1) * math.sin(min(1, v * 1.4) * math.pi) - .03 * math.sin(u * 16), H * .95 * v + .02)), ca, None, 9, 18, 18, .012))   # the other tied back
P.append(ring(.1, .012, ro, at(W * .5, -L * 1.06, H * .42, rx=20, ry=-36), n=16))
for y in (-L * 1.08, L * 1.02):
    for s in (-1, 1): P.append(tube([(s * W * 1.02, y, -.25), (s * W * .45, y + .01 * s, H * .55), (-s * .17, y, H + .34)], [.05, .043, .033], lg, seed=20 + s, sides=9, rough=.006))
    P += [ring(.062, .014, ro, at(0, y, H + .07 + k * .024, rx=90 + k * 9), n=14, sides=5) for k in (-1, 0, 1)]
P.append(tube([(.01, -L * 1.2, H + .02), (0, 0, H - .035), (0, L * 1.14, H + .02)], [.042, .045, .04], lg, seed=25, sides=9, rough=.005))
for s in (-1, 1):
    for y in (-1.5, -.1, 1.4):                                                                      # guy ropes to wooden pegs
        q = V((s * 2.35, y * 1.12, .03)); a = V((s * .62, y, H * .58)); P += [tube([a, (a + q) / 2 - V((0, 0, .05)), q], .009, ro, sides=5), tube([q + V((s * .05, 0, -.2)), q + V((-s * .02, 0, .1))], [.014, .024], lg, seed=30 + s, sides=6)]
P += [slab((2.3, 3.1, .02), cloth('ground', '#5a4c3c').m, at(0, 0, .015), seed=9, cuts=(8, 8, 0), edge=.004, rough=.012), cushion((.62, 1.75, .16), cloth('sleepbag', '#3f5f6e').m, at(-.45, .35, .1, rz=4), 31, puff=.05, wrinkle=.02, n=12, r=.3), cushion((.5, .3, .14), cloth('pillowt', '#cdb894').m, at(-.5, 1.18, .2, rz=8), 32, puff=.05, wrinkle=.01, n=8, r=.4)]
P += [cushion((.42, .3, .5), cloth('pack', '#6b6a3a').m, at(.62, .75, .27, rz=-20, rx=-8), 33, puff=.06, wrinkle=.015, n=9, r=.35), cushion((.3, .1, .22), cloth('pack2', '#585930').m, at(.7, .57, .2, rz=-20, rx=-8), 34, puff=.03, wrinkle=.006, n=7, r=.35)] + [slab((.035, .02, .4), leather('strap', '#5d3b25').m, at(.62 + x, .56 - x * .36, .3, rz=-20, rx=-8), cuts=(0, 0, 2), edge=.004) for x in (-.1, .1)]
made.append(('old_tent', join(P), {}, dict(size=4)))
# ---- cold fire: a ring of stones, burnt ends, ash, a pot on a hook
P = []; st = stone('ringst', '#75757a', '#45464e', '#a5a49e', mossy=False)
for i in range(10): a = i / 10 * math.tau; P.append(boulder((.3, .24, .22), st.m, seed=40 + i % 5, voxel=.022, moss=0, masses=1, cuts=8, strata=.01)); P[-1].data.transform(at(math.cos(a) * .62, math.sin(a) * .62, .05, rz=i * 50))
P = [reduce(o, 220) for o in P]
P.append(lathe([(.56, .0), (.4, .035), (.18, .05), (.001, .045)], flat('ash', '#4d4844', .98).m, sides=22, rough=.014)); ch = flat('char', '#1d1917', .85).m
for i, a in enumerate((.3, 1.7, 2.9, 4.2, 5.3)): P += [tube([(math.cos(a) * .5, math.sin(a) * .5, .07), (math.cos(a) * .06, math.sin(a) * .06, .17)], [.055, .035], ch if i % 2 else lg, seed=i, sides=8, rough=.009)]
for a in (.6, 2.7, 4.8): P.append(tube([(math.cos(a) * .8, math.sin(a) * .8, -.1), (math.cos(a) * -.05, math.sin(a) * -.05, 1.42)], [.026, .02], lg, seed=int(a * 9), sides=7, rough=.003))
P += [ring(.045, .011, ro, at(0, 0, 1.33 + k * .02), n=12, sides=5) for k in range(3)] + [tube([(0, 0, 1.32), (.004, 0, .78)], .006, fe, sides=5), ring(.13, .007, fe, at(0, 0, .62, rx=90), n=16, a0=0, a1=180), lathe([(.02, .4), (.12, .42), (.15, .5), (.14, .6), (.152, .625), (.135, .62), (.13, .5), (.02, .43)], fe, sides=20, rough=.002)]
made.append(('old_fire', join(P), {}, dict(size=1.6)))
# ---- a log to sit on
P = [tube([(-.9, 0, .19), (0, .03, .205), (.9, -.01, .19)], [.2, .19, .185], bark('seatlog', '#75614b', '#2e241b', '#9d8a70', green=.5).m, seed=41, sides=14, rough=.018)] + [lathe([(.182, 0), (.18, .012), (.001, .014)], pal.honey, at(s * .9, -.005 if s > 0 else 0, .19, ry=s * 90), sides=16) for s in (-1, 1)]; made.append(('old_log', join(P), {}, dict(size=1.8)))
# ---- bedroll
P = [tube([(-.34, 0, .13), (0, 0, .135), (.34, 0, .13)], .128, cloth('roll', '#8a4a3a', '#c7a368', stripes=0).m, sides=18, rough=.006)] + [tube([(s * .344, math.cos(a) * r, .13 + math.sin(a) * r) for a, r in [(k * .5, .12 * (1 - k / 32)) for k in range(31)]], .006, pal.cream, sides=4) for s in (-1, 1)] + [ring(.133, .012, leather('strapb', '#54351f').m, at(x, 0, .132, ry=90), n=22, sides=5) for x in (-.2, .2)]; made.append(('old_roll', join(P), {}, dict(size=.7)))
# ---- probe: ribbed drum, porthole, torn heat blanket, dented dish, two wings of blue cells, one broken
me_ = iron('probe', '#a5a49c', '#d6d2c6', '#8a5230', rusty=.35, metal=.75).m; mk = iron('probed', '#5f625f', '#94938b', '#7d4527', rusty=.5, metal=.7).m; ce = flat('cells', '#1d3154', .18, .3).m; fo = flat('foil', '#a8803a', .32, .95).m; T = at(0, 0, .12, rx=17, ry=-13); P = []
P += [lathe([(.62, -.9), (.9, -.45), (.96, -.2), (.98, .28), (.93, .31), (.93, .36), (.98, .39), (.98, .78), (.93, .81), (.93, .86), (.98, .89), (.97, 1.22), (.86, 1.42), (.5, 1.58), (.001, 1.62)], me_, T, seed=1, sides=40, rough=.008)]
P += [slab((.05, .05, 1.35), mk, T @ at(math.cos(a) * .985, math.sin(a) * .985, .45, rz=math.degrees(a)), seed=int(a * 5), cuts=(0, 0, 1), edge=.012) for a in [k / 10 * math.tau for k in range(10)]]
P += [ball((.016,) * 3, mk, T @ at(math.cos(a) * .985, math.sin(a) * .985, z), seg=6) for z in (.24, .43, .74, .93) for a in [k / 20 * math.tau + .157 for k in range(20)]]
P += [ring(.25, .035, br, T @ at(0, -.985, .6, rx=90), n=26, sides=8), lathe([(.235, 0), (.2, .03), (.001, .05)], flat('port', '#25333b', .08).m, T @ at(0, -.965, .6, rx=90), sides=24)]
P += [slab((.46, .03, .4), mk, T @ at(math.cos(a) * 1.0, math.sin(a) * 1.0, .1, rz=math.degrees(a) + 90), seed=5, cuts=(1, 0, 1), edge=.012, rough=.003) for a in (.35, 2.6)] + [sheet(lambda u, v: T @ V((math.cos(3.5 + u * 1.5) * (1.0 + .05 * math.sin(v * 9 + u * 21) + (1 - v) * .06), math.sin(3.5 + u * 1.5) * (1.0 + .05 * math.sin(v * 9 + u * 21) + (1 - v) * .06), .95 + .28 * v - .22 * (1 - v) * (.5 + .5 * math.sin(u * 13)))), fo, None, 6, 26, 8, .008)]
def wing(M, n, broken):
    Q = [slab((.07, .05, .98), mk, M @ at(0, 0, .0), cuts=(0, 0, 1), edge=.01)]
    for i in range(n):
        for j in range(2):
            if broken and (i, j) == (n - 1, 1): continue
            Q.append(slab((.56, .035, .43), ce, M @ at(.36 + i * .62, 0, -.235 + j * .47, rx=(R.uniform(-3, 3) if not broken else R.uniform(-9, 9))), seed=i + j, cuts=(0, 0, 0), edge=.006))
            Q += [slab((.006, .04, .43), br, M @ at(.36 + i * .62 + x, 0, -.235 + j * .47), cuts=(0, 0, 0), edge=0) for x in (-.14, 0, .14)]
        Q.append(slab((.035, .055, .98), mk, M @ at(.67 + i * .62, 0, 0), cuts=(0, 0, 1), edge=.008))
    return Q + [slab((.62 * n, .05, .035), mk, M @ at(.36 + .31 * (n - 1), 0, z), cuts=(3, 0, 0), edge=.008) for z in (-.48, 0, .48)]
P += [tube([T @ V((.94, 0, .66)), T @ V((1.32, 0, .72))], .05, mk, sides=8)] + wing(T @ at(1.32, 0, .72, rx=12, ry=-6), 3, False) + [tube([T @ V((-.94, 0, .66)), T @ V((-1.2, .02, .56))], .05, mk, sides=8)] + wing(T @ at(-1.2, .02, .5, rz=180, rx=-20, ry=26), 2, True)
D = T @ at(0, -.08, 1.64, rx=44, ry=11); P += [lathe([(.12, 0), (.5, .07), (1.0, .27), (1.36, .58), (1.4, .62), (1.38, .65), (1.33, .61), (.98, .31), (.5, .11), (.001, .06)], me_, D, seed=8, sides=44, rough=.02), tube([T @ V((0, 0, 1.55)), D @ V((0, 0, .02))], .09, mk, sides=10)] + [tube([D @ V((math.cos(a) * .98, math.sin(a) * .98, .33)), D @ V((math.cos(a) * .05, math.sin(a) * .05, 1.12))], .016, mk, sides=6) for a in (.4, 2.5, 4.6)] + [lathe([(.05, 1.02), (.1, 1.08), (.08, 1.2), (.001, 1.24)], mk, D, sides=16)] + [tube([D @ V((math.cos(a) * r, math.sin(a) * r, .055 + .33 * (r - .5) + .05)) for r in (.45, .7, .97, 1.32)], .012, mk, sides=5) for a in [k / 8 * math.tau for k in range(8)]]
P += [tube([T @ V((math.cos(a) * .7, math.sin(a) * .7, -.3)), V((math.cos(a) * 1.55, math.sin(a) * 1.55, -.02))], [.045, .035], mk, sides=8) for a in (1.1, 3.4, 5.4)] + [lathe([(.2, 0), (.22, .03), (.06, .08)], mk, at(math.cos(a) * 1.55, math.sin(a) * 1.55, -.03), sides=16) for a in (1.1, 3.4, 5.4)]
P += [slab((.56, .035, .43), ce, at(-2.5, -1.3, .06, rx=80, rz=30), seed=9, cuts=(0, 0, 0), edge=.006), slab((.7, .5, .03), me_, at(1.7, -1.9, .05, rx=6, rz=50), seed=10, cuts=(3, 2, 0), edge=.008, rough=.015)]
made.append(('old_probe', join(P), dict(glow=glows([(ball((.045,) * 3, plain(), D @ at(0, 0, 1.27), seg=10), '#ff9a5c')])), dict(size=4)))
family(made, 'old_things', 2048, aodist=.35, lods=(.35, .1), weight=lambda c: 1.6 if 10 < c.x < 70 else 1.0)
