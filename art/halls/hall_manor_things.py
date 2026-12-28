"""What was left behind in the Abandoned House: tall bookshelves and their rolling ladder, a laid table, furniture under sheets, a fallen and a hanging chandelier, a clock, a grand piano.
Fronts face -Y; things that stand on a wall have their back at y 0."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from rooms import *
reset(); made = []; R = random.Random(3)
dk = wood('mdark', '#4a3224', '#1f130d', '#7a583e', bump=.004).m; pn = wood('mpanel', '#5c3f2b', '#2b1a11', '#8a6546', bump=.004).m; br = iron('mbrass', base='#7c6236', light='#d2b06a', rust='#3e4a3a', rusty=.45, metal=.8, bump=.0012).m
dust = cloth('dust', '#b9b2a2', bump=.0015).m; linen = cloth('tablecloth', '#a89f8c', bump=.0015).m; wax = pal.wax; seat = cloth('mseat', '#5d2530', bump=.003).m; ink = flat('piano', '#17131a', .22).m; ivory = flat('ivory', '#d8d0ba', .4).m
def book_(x, z, t, h, d, m, sd, lean=0, y=-.06):
    M = at(x, y, z, ry=lean); return [slab((t, d, h), m, M @ at(0, -d / 2, h / 2), sd, (0, 0, 0), .006, .001, segs=1), slab((t - .012, .012, h - .02), pal.paper, M @ at(0, -.02, h / 2 + .012), sd, (0, 0, 0), 0)]
cols = [leather('mb%d' % i, c, bands=b).m for i, (c, b) in enumerate((('#5e2b24', 60), ('#2c4148', 45), ('#7a6230', 0), ('#33483a', 70), ('#4a3448', 50), ('#93866a', 0), ('#2e2825', 55), ('#6e4830', 40)))]
W, H = 2.2, 4.2; P = [bar(W, .02, H, dk, 0, -.01, 0, 1, 0, cuts=(0, 0, 0)), bar(W + .06, .72, .16, dk, 0, -.36, 0, 2, .014), mould(W + .1, CORNICE, dk, at(0, -.5, H - .3) , 3), bar(W + .1, .52, .3, dk, 0, -.26, H - .3, 4, .006)]
for x in (-W / 2 + .04, 0, W / 2 - .04): P += [bar(.08, .6, H - .4, dk, x, -.3, .1, 5 + int(x * 9), .012), bar(.12, .03, H - .5, pn, x, -.61, .16, 9 + int(x * 9), .008)]
zs = [.16, .72, 1.24, 1.76, 2.28, 2.8, 3.32]; sd = 100
for j, z in enumerate(zs):
    P.append(bar(W - .1, .58, .04, pn, 0, -.3, z - .04, 20 + j, .006))
    for side in (-1, 1):                                                        # every book its own size and colour, gaps where some were taken, some fallen over
        x = -1.0 if side < 0 else .06; end = x + .94
        while x < end - .03:
            sd += 1; r = R.random(); t = R.uniform(.028, .075); h = R.uniform(.26, .43); d = R.uniform(.24, .4)
            if r < .05: x += R.uniform(.08, .25); continue
            if r < .09 and x + .4 < end:
                n = R.randint(2, 4); hh = 0
                for q in range(n): tt = R.uniform(.03, .06); P.append(slab((R.uniform(.28, .36), .26, tt), cols[R.randrange(8)], at(x + .2, -.34, z + hh + tt / 2, rz=R.uniform(-9, 9)), sd * 3 + q, (0, 0, 0), .006, .001, segs=1)); hh += tt
                x += .42; continue
            if x + t > end: break
            lean = R.uniform(7, 15) if r > .93 else R.uniform(-.6, .6); P += book_(x + t / 2 + (h * .1 if lean > 5 else 0), z, t, h, d, cols[R.randrange(8)], sd, -lean if lean > 5 else lean, -.05 - R.uniform(.12, .2)); x += t + (h * .22 if lean > 5 else .003)
P += [tube([(-W / 2 - .02, -.68, 3.1), (W / 2 + .02, -.68, 3.1)], .02, br, sides=7), bar(.03, .1, .03, br, -.9, -.64, 3.085), bar(.03, .1, .03, br, .9, -.64, 3.085)]; made.append(('manor_shelf', join(P), {}, dict(size=7)))
P = []; a, b = V((0, -1.25, .12)), V((0, -.7, 3.22))                             # the ladder hooks on the rail and rolls on brass wheels
for s in (-1, 1):
    x = V((s * .27, 0, 0)); P.append(tube([a + x, (a + b) / 2 + x, b + x], .036, pn, sides=6, square=.3)); P.append(lathe([(.02, -.03), (.09, -.028), (.1, 0), (.09, .028), (.02, .03)], br, at(s * .27, -1.26, .1, ry=90), sides=16)); P.append(tube([b + x, b + x + V((0, -.02, .1)), b + x + V((0, .07, .08)), b + x + V((0, .07, -.06))], .016, br, sides=6))
P += [bar(.56, .11, .035, pn, 0, a.y + (b.y - a.y) * k / 11, a.z + (b.z - a.z) * k / 11, 30 + k, .008) for k in range(1, 11)]; made.append(('manor_ladder', join(P), {}, dict(size=4)))
def sofa_():
    return [cushion((2.0, .8, .4), dk, at(0, 0, .35), n=4, wrinkle=0), cushion((2.0, .25, .75), dk, at(0, .36, .75), n=4, wrinkle=0), cushion((.25, .8, .4), dk, at(-1.0, 0, .62), n=4, wrinkle=0), cushion((.25, .8, .4), dk, at(1.0, 0, .62), n=4, wrinkle=0)]
def chair_(): return [cushion((.72, .72, .3), dk, at(0, 0, .38), n=4, wrinkle=0), cushion((.72, .2, .95), dk, at(0, .32, .85), n=4, wrinkle=0), cushion((.18, .66, .3), dk, at(-.36, 0, .6), n=4, wrinkle=0), cushion((.18, .66, .3), dk, at(.36, 0, .6), n=4, wrinkle=0)]
feet = lambda pts, h=.16: [leg(x, y, h, dk, i, .035) for i, (x, y) in enumerate(pts)]
made.append(('manor_sheet_sofa', join([drape(sofa_(), (3.1, 2.3), dust, 1.35, 76, 55, seed=1)] + feet(((-.95, -.35), (.95, -.35)))), {}, dict(size=4)))
made.append(('manor_sheet_chair', join([drape(chair_(), (2.0, 2.1), dust, 1.6, 64, 55, seed=2, turn=8)] + feet(((-.32, -.32), (.32, -.32)))), {}, dict(size=3)))
made.append(('manor_sheet_harp', join([drape([bar(.7, .5, .3, dk, 0, 0, 0), tube([(-.42, 0, .2), (-.38, 0, 1.75)], .06, dk), tube([(-.38, 0, 1.75), (-.1, 0, 1.62), (.2, 0, 1.55), (.42, 0, 1.35)], .06, dk), tube([(.42, 0, 1.35), (.3, 0, .3)], .1, dk)], (3.0, 3.1), dust, 2.0, 76, 60, seed=3, turn=20)]), {}, dict(size=4)))
bm_ = lambda: [bar(1.5, .06, 1.15, dk, 0, 0, .95), bar(.1, .5, .95, dk, -.6, 0, 0), bar(.1, .5, .95, dk, .6, 0, 0), bar(1.35, .5, .75, dk, 0, .05, 0)]
made.append(('manor_sheet_dresser', join([drape(bm_(), (3.0, 3.0), dust, 2.3, 76, 60, seed=4), bar(1.2, .4, .7, dk, 0, .05, .08, 9, .02)] + feet(((-.5, -.12), (.5, -.12), (-.5, .2), (.5, .2)), .1)), {}, dict(size=4)))
# the dining table, twelve metres in three pieces of four: a cloth, plates, glasses, a dish cover, all long since cold
def candlestick(M, arms=3, hgt=.5):
    P = [lathe([(.11, 0), (.12, .015), (.05, .03), (.03, .06), (.045, .1), (.022, .14), (.018, hgt * .7), (.04, hgt * .75), (.018, hgt * .8), (.02, hgt)], br, M, sides=12)]; tips = []
    for s in ((-1, 0, 1) if arms == 3 else (0,)):
        if s: P.append(tube([(0, 0, hgt * .72), (s * .1, 0, hgt * .62), (s * .19, 0, hgt * .72), (s * .2, 0, hgt * .92)], .012, br, M, sides=6))
        z = hgt * (.92 if s else 1.0); P.append(lathe([(.012, 0), (.05, .01), (.052, .018), (.02, .02)], br, M @ at(s * .2, 0, z), sides=10)); P += candle(M @ at(s * .2, 0, z + .018), wax, .13 + .05 * (s == 0) - .03 * (s == 1), .021, 3 + s); tips.append((s * .2, 0, z + .018 + .13 + .05 * (s == 0) - .03 * (s == 1)))
    return P, tips
for nm, mid in (('manor_table', 0), ('manor_table_mid', 1)):
    P = [bar(4.0, 2.0, .07, dk, 0, 0, .73, 200, .014)]
    def f(u, v):
        s = (v - .5) * 2.85; e = abs(s) - 1.02; y = math.copysign(min(abs(s), 1.02 + max(0, e) * .1), s); fold = max(0, e) * .16 * sin(u * 46 + 2 * sin(u * 9)); return ((u - .5) * 4.0, y + math.copysign(fold, s), .812 + .006 * noise.noise(V((u * 9, v * 6, 0))) - max(0, e) * (.95 + .1 * noise.noise(V((u * 5, v, 3)))))
    P.append(sheet(f, linen, seed=6, nu=56, nv=18, thick=.008))
    for x in (-1.7, 1.7) if not mid else (0,):
        for s in (-1, 1): P.append(spindle(.73, .075, dk, at(x, s * .8, 0), 7, 10)); 
        P.append(bar(.09, 1.6, .08, dk, x, 0, .12, 210, .014))
    for q in range(3):
        for s in (-1, 1):
            x = -1.33 + 1.33 * q; y = s * .72; k = q + 3 * (s > 0); tilt = 0 if k != 2 else 6
            P.append(lathe([(.02, 0), (.09, .003), (.14, .018), (.142, .022), (.09, .008), (.01, .007)], pal.cream, at(x, y, .822, rx=tilt), k, sides=18))
            if k != 4: P.append(lathe([(.035, 0), (.036, .006), (.007, .012), (.006, .08), (.03, .1), (.042, .14), (.036, .18), (.032, .18), (.036, .14), (.01, .1)], br, at(x + .2, y - s * .16, .82) if k != 1 else at(x + .22, y - s * .2, .86, rx=90, rz=30), k, sides=10))
            for w_ in (-1, 1): P.append(slab((.014, .2, .006), br, at(x + w_ * .18, y, .824, rz=R.uniform(-5, 5)), k, (0, 1, 0), .002))
    if mid: P += [lathe([(.3, 0), (.31, .012), (.25, .02)], br, at(-.5, 0, .82), sides=24), lathe([(.24, .02), (.235, .1), (.18, .2), (.08, .26), (.02, .27), (.02, .3), (.035, .32), (.01, .34)], br, at(-.5, 0, .82), sides=24)]; P += [ball((.06, .06, .055), pal.pot, at(.65 + .13 * (k % 3), -.04 + .12 * (k // 3), .87 + .0 * k), k, seg=10) for k in range(5)]; P.append(lathe([(.1, 0), (.24, .05), (.27, .09), (.26, .09), (.2, .05)], pal.pot, at(.78, .02, .815), sides=20))
    else: q, tips = candlestick(at(0, 0, .82)); P += q
    made.append((nm, join(P), {} if mid else dict(glow=glows([(flamelet(at(*p[:2], p[2] + .82), 1.5), '#ff9a3c', '#fff0b0') for p in tips])), dict(size=5)))
P = [leg(x, -.42, .46, dk, 3, .03) for x in (-.2, .2)] + [cushion((.5, .5, .1), seat, at(0, -.2, .5), n=5, wrinkle=.006), bar(.5, .5, .05, dk, 0, -.2, .43, 220, .012)]                              # dining chair, its back at y 0
for s in (-1, 1): P.append(tube([(s * .2, .02, 0), (s * .21, 0, .45), (s * .215, .02, .85), (s * .2, .07, 1.22)], [.024, .028, .024, .02], dk, sides=6, square=.3)); P.append(ball((.028, .028, .04), dk, at(s * .2, .07, 1.26), seg=8))
P += [bar(.42, .03, .13, dk, 0, .06, 1.06, 221, .02), bar(.4, .025, .05, dk, 0, .015, .6, 222, .008)] + [spindle(.44, .017, dk, at(-.12 + .08 * k, .03, .64, rx=-4), k, 6) for k in range(4)]; made.append(('manor_chair', join(P), {}, dict(size=2)))
P = [bar(.62, .62, .1, dk, 0, 0, 0, 230, .02), lathe([(.2, .1), (.12, .2), (.09, .3), (.13, .5), (.1, .75), (.16, .95), (.2, 1.02)], dk, sides=10), slab((.68, .56, .05), pn, at(0, -.02, 1.12, rx=16), 231, (1, 1, 0), .014), bar(.66, .03, .06, pn, 0, -.29, 1.03, 232, .008)]              # lectern
for s in (-1, 1): P.append(sheet(lambda u, v, s=s: (s * u * .27, -.2 + v * .36, 1.105 + v * .1 + .035 * sin(u * 2.6) * (1 - .3 * u) + .02), pal.paper, seed=5 + s, nu=8, nv=4, thick=.02)); P += [bar(.2, .004, .004, pal.black, s * .14, -.12 + .045 * k, 1.157 + .0128 * k + .01, 5, 0, cuts=(0, 0, 0)) for k in range(6)]
P += candle(at(.0, .24, 1.2), wax, .2, .035, 3) + [lathe([(.07, 0), (.075, .012), (.045, .02)], br, at(0, .24, 1.19), sides=12)]; made.append(('manor_lectern', join(P), dict(glow=glows([(flamelet(at(0, .24, 1.41), 1.6), '#ff9a3c', '#fff0b0')])), dict(size=2)))
P = [bar(.74, .44, .5, dk, 0, -.22, 0, 240, .016), bar(.56, .34, 1.25, dk, 0, -.2, .5, 241, .012), bar(.72, .42, .62, dk, 0, -.21, 1.75, 242, .014), mould(.78, CORNICE, dk, at(0, -.24, 2.36), 243), bar(.76, .3, .12, dk, 0, -.2, 2.4, 244, .02), bar(.4, .02, .95, pal.black, 0, -.372, .62, 245, .004), mould(.76, RAIL, dk, at(0, -.4, .48), 246)]       # tall clock
P += [bar(.05, .03, .98, pn, s * .22, -.38, .6, 247, .006) for s in (-1, 1)] + [bar(.4, .03, .05, pn, 0, -.38, z, 248, .006) for z in (.58, 1.56)] + [spindle(.6, .035, pn, at(s * .32, -.41, 1.76), 5, 8) for s in (-1, 1)]; P += [lathe([(.085, 0), (.09, .008), (.06, .016), (.004, .02)], br, at(.05, -.385, .86, rx=90), sides=18), tube([(.05, -.39, .9), (0, -.39, 1.5)], .007, br)]
P += [lathe([(.27, 0), (.28, .02), (.24, .028)], br, at(0, -.415, 2.05, rx=90), sides=28), lathe([(.24, .0), (.24, .02), (.004, .021)], pal.cream, at(0, -.417, 2.05, rx=90), sides=28)] + [slab((.012, .008, .04), pal.black, at(sin(k / 12 * tau) * .2, -.441, 2.05 + cos(k / 12 * tau) * .2, ry=k * 30), k, (0, 0, 0), 0) for k in range(12)] + [slab((.016, .008, .17), pal.black, at(-.05, -.446, 2.11, ry=-40), 1, (0, 0, 0), .002), slab((.022, .008, .12), pal.black, at(.05, -.446, 2.07, ry=70), 1, (0, 0, 0), .002)]
P += [ball((.05, .05, .07), br, at(s * .33, -.22, 2.72), seg=10) for s in (-1, 0, 1)] + [tube([(.0, -.2, 2.52), (.0, -.2, 2.68)], .03, dk)]; made.append(('manor_clock', join(P), {}, dict(size=4)))
def chandelier(broken):
    """an iron wheel of ten arms with drops of cut glass; broken: some arms bent, candles gone"""
    P = [lathe([(.02, -.22), (.07, -.17), (.05, -.1), (.16, .0), (.12, .12), (.06, .2), (.08, .42), (.15, .52), (.07, .64), (.03, .8), (.05, .86), (.02, .92)], br, sides=16), ring(1.3, .035, br, at(0, 0, .02), n=44, sides=6), ring(.62, .026, br, at(0, 0, .5), n=30, sides=6)]; tips = []
    for i in range(10):
        a = i / 10 * tau; c, s = cos(a), sin(a); bend = (.28 if i in (2, 3) else -.2 if i == 7 else 0) if broken else 0; tip = (c * 1.3, s * 1.3, .1 + bend)
        P.append(tube([(c * .1, s * .1, .1), (c * .45, s * .45, -.12), (c * .85, s * .85, -.1 + bend * .3), (c * 1.18, s * 1.18, .0 + bend * .8), tip], [.026, .022, .02, .018, .02], br, sides=6)); P.append(tube([(c * .08, s * .08, .6), (c * .35, s * .35, .7), (c * .6, s * .6, .52)], .014, br, sides=5)); P.append(lathe([(.02, 0), (.075, .012), (.08, .03), (.03, .03)], br, at(*tip), sides=10))
        if not broken or i % 3: P += candle(at(*tip) @ at(0, 0, .025, rx=R.uniform(-14, 14) if broken else 0), wax, .14 if not broken else .06 + .02 * (i % 4), .026, i); tips.append((tip[0], tip[1], tip[2] + .165))
        for q in range(3): r = .75 + .25 * q; gl_ = -.24 + .1 * abs(q - 1) - (.0 if q != 1 else .04); P.append(lathe([(.002, -.09), (.022, -.03), (.014, .02), (.002, .04)], cut_, at(c * r, s * r, gl_ + bend * .5), i, 6, flat=True)); P.append(tube([(c * r, s * r, gl_ + .03 + bend * .5), (c * r, s * r, gl_ + .13 + bend * .5)], .004, br, sides=4))
        P.append(tube([(cos(a + j * .157) * (1.3 - .05 * sin(j * .785)), sin(a + j * .157) * (1.3 - .05 * sin(j * .785)), .0 - .11 * sin(j * .785)) for j in range(5)], .009, cut_, sides=5))
    return P, tips
cut_ = iron('cutglass', base='#8fa3ad', light='#e8f2f4', rust='#5d6a70', rusty=.2, metal=.35, bump=.0006).m
P, tips = chandelier(False); P += chain((0, 0, .9), (0, 0, 1.9), br, .12, .011); made.append(('manor_chandelier', join(P), dict(glow=glows([(flamelet(at(*p), 1.7), '#ff9a3c', '#fff0b0') for p in tips])), dict(size=5)))
P, _ = chandelier(True); o = join(P); o.data.transform(at(0, 0, .34, 9, -6, 0)); P = [o] + chain((.1, 0, 1.1), (.75, .3, .7), br, .12, .011) + chain((.75, .3, .7), (1.5, .9, .05), br, .12, .011); P += [slab((R.uniform(.1, .3), .05, R.uniform(.03, .08)), pal.cream, at(cos(k * 1.9) * R.uniform(.5, 1.6), sin(k * 1.9) * R.uniform(.5, 1.6), .03, 0, 0, k * 50), k, (0, 0, 0), .01, .01) for k in range(9)]
P += [lathe([(.002, -.05), (.022, 0), (.002, .05)], cut_, at(cos(k * 2.4) * (.6 + .09 * k), sin(k * 2.4) * (.6 + .09 * k), .02, rx=90, rz=k * 40), k, 6, flat=True) for k in range(12)]; made.append(('manor_chandelier_fallen', join(P), {}, dict(size=5)))
# grand piano, keys toward -X, 2.6 long; the lid stands open
P = []; out = [(-1.2, -.78), (.1, -.78), (.75, -.7), (1.2, -.42), (1.32, -.05), (1.1, .25), (.6, .38), (.15, .55), (-.2, .72), (-1.2, .78)]
def slabshape(pts, z0, z1, m, M=None, inset=0.0):
    bm = bmesh.new(); A, B = [[bm.verts.new((x * (1 - inset), y * (1 - inset), z)) for x, y in pts] for z in (z0, z1)]; n = len(pts); bm.faces.new(A[::-1]); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .8], offset=.012, segments=2, affect='EDGES'); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); return finish(bm, m, M, 3, smooth=False)
P += [slabshape(out, .66, .98, ink), slabshape(out, .9, .985, br, inset=.05), slabshape(out, 0, .03, ink, at(0, .78, 1.0) @ at(rx=-38) @ at(0, -.78, 0))]; P.append(tube([(.35, -.5, .98), (.35, -.32, 1.62)], .014, ink)); P += [bar(.3, 1.5, .06, ink, -1.3, 0, .68, 5, .012)] + [bar(.17, .0245, .02, ivory, -1.33, -.7 + k * .0275, .74, k, .002, cuts=(0, 0, 0)) for k in range(52) if k not in (17, 33)] + [bar(.1, .013, .022, ink, -1.29, -.686 + k * .0275, .757, k, .002, cuts=(0, 0, 0)) for k in range(51) if k % 7 in (0, 1, 3, 4, 5)]
P += [slab((.02, .85, .32), ink, at(-.98, 0, 1.16, ry=16), 6, (0, 1, 0), .008)] + [spindle(.66, .075, ink, at(*p, 0), 5, 10) for p in ((-1.0, -.6), (-1.0, .6), (.95, -.1))]; P += [cushion((.42, .85, .1), seat, at(-1.85, 0, .5), n=5)] + [leg(-1.85 + a * .15, b * .34, .46, ink, 5) for a in (-1, 1) for b in (-1, 1)]; made.append(('manor_piano', join(P), {}, dict(size=5)))
# a mantelpiece of dark marble with a mirror over it, 3 wide; the fire is drawn by the game at (0, -.35)
mb = stone('mmarble', '#3d4244', '#24282b', '#6b7274', mossy=False, bump=.002).m; P = [bar(3.0, .9, .06, mb, 0, -.45, 0, 250, .012), bar(3.0, .5, .1, mb, 0, -.25, 1.42, 251, .02), mould(2.8, CORNICE, mb, at(0, -.2, 1.14), 252), bar(1.5, .04, 1.1, pal.black, 0, -.04, .06, 253, 0)]
for s in (-1, 1): P += [bar(.44, .4, 1.36, mb, s * 1.12, -.2, .06, 254 + s, .018), bar(.5, .46, .16, mb, s * 1.12, -.23, .06, 256 + s, .02), lathe([(.12, 0), (.09, .06), (.085, .9), (.12, 1.0)], mb, at(s * 1.12, -.42, .22), 5, 12), slab((.05, .36, 1.1), pal.stone, at(s * .82, -.2, .6, rz=s * 14), 5, (0, 0, 2), .01)]
P += [bar(1.84, .36, .3, mb, 0, -.2, 1.12, 258, .016)] + [ball((.16 - .02 * abs(k), .04, .05), mb, at(k * .2, -.395, 1.25 - .012 * k * k), seg=10) for k in range(-3, 4)]; P += [tube([(-.6, -.3, .24), (.6, -.3, .24)], .018, pal.iron)] + [tube([(-.5 + .2 * k, -.32, .08), (-.5 + .2 * k, -.3, .34), (-.5 + .2 * k, -.36, .4)], .013, pal.iron, sides=5) for k in range(6)] + [tube([(-.5, -.2 - .07 * (k % 2), .22 + .08 * k), (.5, -.24 + .06 * (k % 2), .24 + .07 * k)], .06, pal.log, seed=k, sides=9, rough=.01) for k in range(3)]
P += [bar(1.7, .03, 1.9, flat('mirror', '#4b5a5c', .12, .6).m, 0, -.04, 1.9, 260, 0)]
for s in (-1, 1): P += [bar(.14, .1, 2.0, br, s * .9, -.06, 1.85, 261, .03), tube([(s * .9 + s * .02 * k, -.08, 3.85 + .1 * sin(k)) for k in range(5)], .05, br)]
P += [bar(1.9, .1, .13, br, 0, -.06, 1.78, 263, .03)] + [tube([(cos(a) * .95, -.06, 3.8 + sin(a) * .3) for a in np.linspace(0, pi, 15)], .07, br, sides=7)] + [ball((.13 - .012 * abs(k), .05, .2 - .025 * abs(k)), br, at(k * .11, -.1, 4.18 - .012 * k * k, ry=k * 16), seg=9) for k in range(-3, 4)]
q, t1 = candlestick(at(-1.05, -.3, 1.52), 1, .3); P += q; q, t2 = candlestick(at(1.0, -.3, 1.52), 1, .24); P += q; made.append(('manor_mantel', join(P), dict(glow=glows([(flamelet(at(x, -.3, 1.52 + p[2]), 1.6), '#ff9a3c', '#fff0b0') for x, tt in ((-1.05, t1), (1.0, t2)) for p in tt])), dict(size=6)))
done(made, 'hall_manor_things')
