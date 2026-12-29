"""The great things of Prism City's new districts: galleria, dome, observatory, clock core, boiler, glass library, shell of music, armillary, bridge and tram.
Paints and tools are those of prism_district.py. Fronts face -Y."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
exec(compile(open(os.path.join(HERE, 'prism_district.py'), encoding='utf-8').read().split('\n# -------')[0], 'prism_district.py', 'exec'))
# ------------------------------------------------------------ the galleria: 5 m of glass roof over a lane 10 m wide, on slim columns
r_, z_ = 4.7, 7.6; P, g = [], []
for y in (0.0, 2.5):
    big = y == 0; P.append(tube(arc(r_, 0, pi, 19, y, z_, sq=.82), .16 if big else .07, (bz if big else mt), sides=6)); g += [gt(arc(r_ - .2, .12, pi - .12, 21, y, z_, sq=.82), .035, VI)] if big else []
    for s in (-1, 1):
        if big: P += [lathe([(.34, 0), (.34, .5), (.24, .6), (.17, .8), (.13, z_ - .7), (.2, z_ - .5), (.34, z_ - .1), (.34, z_ + .05), (0, z_ + .05)], st, at(s * r_, y, 0), 3 + s, 8, flat=True), ring(.2, .035, bz, at(s * r_, y, .95), n=12, sides=5), ring(.16, .03, bz, at(s * r_, y, z_ - .8), n=12, sides=5)]; g += [gt([(s * (r_ - .17), y, 1.3), (s * (r_ - .17), y, z_ - 1.1)], .022, CY)]
for a in np.linspace(0, pi, 9): P.append(tube([(cos(a) * r_, -2.5, z_ + sin(a) * r_ * .82), (cos(a) * r_, 2.5, z_ + sin(a) * r_ * .82)], .05 if 0 < a < pi else .13, mt if 0 < a < pi else bz, sides=6))
for k, (y0, y1) in enumerate(((-2.5, 0), (0, 2.5))): P.append(panes([[(cos(a) * r_ * f, y, z_ + sin(a) * r_ * .82 * f) for a in np.linspace(0, pi, 9)] for y, f in ((y0, 1.0), ((y0 + y1) / 2, 1.018), (y1, 1.0))], glass2, k, True))
P += [slab((.12, .12, .5), bz, at(0, 0, z_ + r_ * .82 + .3), 5, (0, 0, 0), .02, segs=1), lathe([(0, 0), (.14, .2), (0, .5)], cr[1], at(0, 0, z_ + r_ * .82 + .5), 1, 5, flat=True)]; K.free('vault', P, dict(glow=glows(g)), size=11)
# the dome where two arcades cross: eight ribs, coloured panes, a lamp like a star under it
P, g = [], []; r_ = 6.6
rib = lambda a: [(cos(a) * r_ * cos(b), sin(a) * r_ * cos(b), 8.3 + 5.2 * sin(b)) for b in np.linspace(0, pi / 2 * .93, 9)]
for i in range(8):
    a = i * tau / 8 + tau / 16; P.append(tube(rib(a), .14, bz, sides=6)); g.append(gt([tuple(V(p) * .985) for p in rib(a)], .03, (CY, VI, PK, AM)[i % 4])); mids = [rib(a + k * tau / 24) for k in range(4)]; P += [panes([[m[j] for m in mids] for j in q], (glass2, cr[(i + j_) % 4], glass)[j_ % 3], i, True) for j_, q in enumerate(((0, 1, 2, 3), (3, 4, 5), (5, 6, 7, 8)))]
    P += [lathe([(.44, 0), (.44, .6), (.3, .72), (.22, 1.0), (.17, 7.0), (.28, 7.3), (.42, 7.9), (.42, 8.3), (0, 8.3)], st, at(cos(a) * r_, sin(a) * r_, 0), i, 8, flat=True), ring(.25, .04, bz, at(cos(a) * r_, sin(a) * r_, 1.15), n=12, sides=5)]
P += [ring(r_, .2, st2, at(0, 0, 8.3), 1, 32, 6), ring(r_ * .39 * .93, .1, bz, at(0, 0, 13.05), 2, 20, 6), lathe([(.95, 13.3), (1.0, 13.7), (.6, 14.6), (.12, 15.0), (.08, 16.4), (0, 16.6)], bz, None, 3, 12)] + [tube([(0, 0, 13.2), (0, 0, 9.4)], .03, mt, sides=4)]
star = [lathe([(0, 0), (.24, .5), (0, 1.35)], plain(), at(0, 0, 8.9, rx=rx, rz=rz), 1, 4, flat=True) for rx, rz in [(0, 0), (180, 0)] + [(90, 45 * i) for i in range(8)] + [(45, 90 * i) for i in range(4)] + [(135, 90 * i) for i in range(4)]]; g += [(o, *AM) for o in star] + [(ring(r_ - .2, .03, plain(), at(0, 0, 8.3), n=40, sides=4), *CY)]; K.free('dome', P, dict(glow=glows(g)), size=15)
# ------------------------------------------------------------ the observatory: a drum of stone on three steps, a dome that opens, and the eye of the city looking out. 18 m across
P, g = [], []; Rr = 7.6
for i in range(3): P.append(lathe([(Rr + 2.0 - .6 * i, .2 * i), (Rr + 2.0 - .6 * i, .2 * i + .2), (0, .2 * i + .2)], (st2, st, pale)[i], None, i, 36))
for j in range(7):
    z = .6 + 1.15 * j; n = 26
    for i in range(n):
        a = (i + .5 * (j % 2)) * tau / n - pi / 2
        if abs(((a + pi / 2 + pi) % tau) - pi) < .24 and z < 4.0: continue
        P.append(slab((tau * Rr / n * .985, .5, 1.12), (st, st2, st)[(i * 3 + j) % 3], at(cos(a) * Rr, sin(a) * Rr, z + .57, rz=math.degrees(a) + 90), j * 40 + i, (0, 0, 0), .04, .01, segs=1))
P += [lathe([(Rr - .3, .5), (Rr - .3, 8.7)], dark, None, 9, 32), lathe([(Rr + .55, 8.6), (Rr + .6, 8.9), (Rr + .2, 9.2), (Rr, 9.3)], pale, None, 9, 36), ring(Rr + .35, .1, bz, at(0, 0, 9.0), 9, 40, 6)]
for i in range(12):
    a = i * tau / 12 + tau / 24 - pi / 2; M = at(cos(a) * (Rr + .3), sin(a) * (Rr + .3), 5.4, rz=math.degrees(a) + 90); P += [slab((1.0, .18, 2.0), glass, M, i, (0, 0, 0), .03, segs=1), tube([(-.55, -.1, -1.0), (-.55, -.1, .7), (0, -.1, 1.3), (.55, -.1, .7), (.55, -.1, -1.0), (-.55, -.1, -1.0)], .06, bz, M, sides=5)]; g.append((box(.9, .02, 1.7, plain(), 0, -.12, -.9, 0, M), *AM))
P += [bar(3.4, 1.6, 4.4, st2, 0, -Rr - .1, .6, 30, .06, None, (2, 0, 2), .012, segs=1), bar(3.8, 1.9, .35, pale, 0, -Rr - .15, 5.0, 31, .04, segs=1), box(2.2, .12, 3.2, dark, 0, -Rr - .92, .62)] + [slab((1.02, .12, 3.1), oak, at(s * .53, -Rr - .97, 2.2), 32 + s, (0, 0, 0), .02, segs=1) for s in (-1, 1)] + [lathe([(.05, 0), (.09, .04), (0, .1)], br, at(s * .12, -Rr - 1.04, 2.1, rx=90), 1, 8) for s in (-1, 1)]; g.append(gt([(-1.25, -Rr - .95, .7), (-1.25, -Rr - .95, 4.0), (1.25, -Rr - .95, 4.0), (1.25, -Rr - .95, .7)], .035, CY))
sl = .30          # the dome, open like a coat
for k in range(16):
    a0, a1 = -pi / 2 + sl + (tau - 2 * sl) * k / 16, -pi / 2 + sl + (tau - 2 * sl) * (k + 1) / 16
    P.append(panes([[(cos(a) * 7.5 * cos(b), sin(a) * 7.5 * cos(b), 9.2 + 7.2 * sin(b)) for a in np.linspace(a0, a1, 3)] for b in np.linspace(0, pi / 2 * .985, 9)], (teal, dusk)[k % 2], k)); P.append(tube([(cos(a0) * 7.54 * cos(b), sin(a0) * 7.54 * cos(b), 9.2 + 7.24 * sin(b)) for b in np.linspace(0, pi / 2 * .98, 10)], .06, bz, sides=5))
for s in (-1, 1): a = -pi / 2 + s * sl; P.append(tube([(cos(a) * 7.55 * cos(b), sin(a) * 7.55 * cos(b), 9.2 + 7.3 * sin(b)) for b in np.linspace(0, pi / 2 * .97, 11)], .16, pale, sides=6)); g.append(gt([(cos(a) * 7.72 * cos(b), sin(a) * 7.72 * cos(b), 9.2 + 7.46 * sin(b)) for b in np.linspace(.03, pi / 2 * .95, 11)], .03, VI))
P.append(panes([[(cos(a) * 6.9 * cos(b), sin(a) * 6.9 * cos(b), 9.2 + 6.7 * sin(b)) for a in np.linspace(-pi / 2 - .5, -pi / 2 + .5, 5)] for b in np.linspace(0, pi / 2, 6)], dark, 1)); T_ = at(0, 0, 11.0, rx=48)
P += [lathe([(0, 0), (1.0, 0), (1.05, 3.6), (1.18, 3.7), (1.18, 4.0), (1.3, 4.1), (1.42, 8.4), (1.62, 8.5), (1.62, 9.0), (1.42, 9.0), (1.36, 8.6), (0, 8.5)], cream, T_, 2, 20)] + [ring(r, .08, bz, T_ @ at(0, 0, z), 2, 24, 6) for r, z in ((1.05, 2.0), (1.22, 4.0), (1.38, 6.6), (1.62, 8.9))]; g.append((lathe([(1.34, 8.62), (0, 8.75)], plain(), T_, 1, 20), '#3a78c8', '#bfe4ff')); K.free('observe', P, dict(glow=glows(g)), size=18)
# ------------------------------------------------------------ the clock core: a tower without walls, only wheels, 21 m high, with a room at its foot
P, g = [], []
P += [bar(8.6, 8.6, .5, st2, 0, 0, 0, 1, .06, None, (3, 3, 0), .012), bar(7.4, 7.4, 4.0, st, 0, 0, .5, 2, .06, None, (3, 3, 2), .014), bar(8.0, 8.0, .35, pale, 0, 0, 4.5, 3, .05, None, (3, 3, 0), .01, segs=1), box(2.2, .1, 3.0, dark, 0, -3.74, .5)] + [slab((1.02, .12, 2.9), oak, at(s * .53, -3.8, 1.98), 5 + s, (0, 0, 0), .02, segs=1) for s in (-1, 1)] + [slab((.5, .5, 4.3), st2, at(a * 3.6, b * 3.6, 2.6), 7, (0, 0, 2), .05, .01, segs=1) for a in (-1, 1) for b in (-1, 1)]; g.append(gt([(-1.25, -3.78, .55), (-1.25, -3.78, 3.7), (1.25, -3.78, 3.7), (1.25, -3.78, .55)], .035, AM))
for a in (-1, 1):
    for b in (-1, 1): P += [tube([(a * 3.4, b * 3.4, 4.8), (a * 2.9, b * 2.9, 12), (a * 2.3, b * 2.3, 19.6)], .24, cop, sides=6), ring(.3, .06, br, at(a * 2.93, b * 2.93, 11.6), n=12, sides=5)]
for z, w in ((8.4, 3.15), (12.0, 2.9), (15.8, 2.62), (19.6, 2.3)): P += [beam(w * 2, .2, .26, mt, 0, s * w, z, int(z)) for s in (-1, 1)] + [bar(.2, w * 2, .26, mt, s * w, 0, z - .13, int(z), .02, segs=1) for s in (-1, 1)]
F = lambda x, z, y=-2.7: at(x, y, z, rx=90)
P += gear(2.5, .4, bz, F(-.2, 7.6, -3.0), 18, 1, br) + gear(1.7, .4, cop, F(1.0, 11.4, -2.7), 14, 2, br) + gear(2.0, .4, br, F(-.6, 14.8, -2.4), 16, 3, bz) + gear(1.1, .35, bz, F(1.2, 17.6, -2.2), 10, 4, br) + gear(2.3, .4, cop, F(.2, 8.6, 3.0), 18, 5, br) + gear(1.9, .4, bz, F(-.4, 13.6, 2.6), 14, 6, br)
P += gear(2.1, .4, br, at(3.0, 0, 9.6, ry=90), 16, 7, bz) + gear(1.6, .4, cop, at(2.6, .3, 14.2, ry=90), 12, 8, br) + gear(2.2, .4, bz, at(-3.0, 0, 10.4, ry=90), 16, 9, br) + [tube([(0, 0, 4.8), (0, 0, 20)], .3, mt, sides=10)] + [lathe([(.3, 0), (1.5, .5), (1.6, 1.0), (.3, 1.5)], cr[2], at(0, 0, z), int(z), 8, flat=True) for z in (6.4, 10.4, 14.4)]; g += [(lathe([(1.52, .48), (1.62, .98)], plain(), at(0, 0, z), 1, 24), *AM) for z in (6.4, 10.4, 14.4)]
P += [bar(5.6, 5.6, .4, pale, 0, 0, 19.6, 20, .05, None, (2, 2, 0), .01, segs=1), lathe([(2.5, 20), (2.3, 20.6), (1.0, 22.2), (.16, 23.0), (.1, 24.6), (0, 24.8)], teal, None, 21, 8, flat=True), ring(1.0, .06, br, at(0, 0, 23.6), n=24, sides=5), ring(1.0, .06, br, at(0, 0, 23.6, rx=90), n=24, sides=5)]; g += [(ring(2.42, .03, plain(), at(0, 0, 20.3), n=8, sides=4), *CY)]; K.free('core', P, dict(glow=glows(g)), size=20)
# ------------------------------------------------------------ the great boiler of the Undercity: a round belly with small warm windows and pipes like branches. 9 m across, 12 m high
P, g = [], []
P += [lathe([(4.4, 0), (4.4, .5), (3.9, .7), (3.9, .9)], st2, None, 1, 28), lathe([(3.6, .8), (3.95, 1.4), (4.15, 3.2), (3.9, 5.4), (3.1, 6.9), (1.6, 7.7), (1.3, 7.8), (1.25, 9.6), (1.6, 9.8), (1.6, 10.1), (0, 10.2)], belly, None, 2, 32)] + [ring(r, .11, cop, at(0, 0, z), 3, 40, 6) for r, z in ((3.98, 1.5), (4.18, 3.3), (3.9, 5.4), (1.32, 7.9), (1.62, 9.95))]
for i in range(48): a = i * tau / 48; P += [ball((.07, .07, .05), br, at(cos(a) * r, sin(a) * r, z), i, 6) for r, z in ((4.06, 1.75), (4.2, 3.05))]
for i, (a, z) in enumerate(((-90, 3.7), (-50, 2.4), (-130, 2.4), (-20, 4.3), (-160, 4.3), (30, 2.6), (75, 4.0), (120, 2.6), (165, 3.0))):
    t = math.radians(a); r = 4.06 if z < 4 else 4.0; k = .62 if i else .95; M = at(cos(t) * r, sin(t) * r, z, rz=a + 90) @ at(rx=90 + (0 if z < 4 else -10)); P += [ring(k, .13, br, M, i, 24, 7), lathe([(k, 0), (k, .08), (0, .1)], glass2, M, i, 20), tube([(-k, 0, .14), (k, 0, .14)], .035, bz, M, sides=4), tube([(0, -k, .14), (0, k, .14)], .035, bz, M, sides=4)]; g.append((lathe([(k * .96, .1), (0, .13)], plain(), M, 1, 20), '#e07a2a', '#ffd890'))
for i in range(7):
    a = i * tau / 7 + .3; ca, sa = cos(a), sin(a); hh = 9.0 + 1.6 * (i % 3); P += [tube([(ca * 3.4, sa * 3.4, 6.2), (ca * 4.4, sa * 4.4, 6.9), (ca * 4.9, sa * 4.9, 8.0), (ca * 4.9, sa * 4.9, hh)], .26 + .05 * (i % 2), (cop, bz, mt)[i % 3], sides=10)] + [ring(.33, .07, br, at(ca * 4.9, sa * 4.9, z), i, 14, 5) for z in (8.0, hh)] + [lathe([(.3, 0), (.52, .5), (.42, .55), (0, .3)], (cop, bz, mt)[i % 3], at(ca * 4.9, sa * 4.9, hh), i, 10)]
P += gear(.8, .16, br, at(2.9, -3.1, 1.9, rz=43) @ at(rx=90), 8, 1) + [slab((1.5, .5, .12), pale, at(0, -4.4, .75), 5, (0, 0, 0), .02, segs=1)]; K.free('boiler', P, dict(glow=glows(g)), size=12)
# ------------------------------------------------------------ the glass library: a hall like a cut stone, its shelves seen from outside. 15 m wide, 10 m deep, 9 m high, front at y -5
P, g = [], []
P += [bar(15.6, 10.8, .4, st2, 0, 0, 0, 1, .05, None, (4, 3, 0), .01), bar(14.8, 10.0, .2, pale, 0, 0, .4, 2, .03, None, (3, 2, 0), .006), bar(14.4, .4, 7.4, st, 0, 4.7, .6, 3, .04, None, (3, 0, 2), .01)] + [bar(.4, 9.6, 6.4, st, s * 7.1, 0, .6, 4, .04, None, (0, 3, 2), .01) for s in (-1, 1)]
for i in range(9):
    x = -7.0 + 1.75 * i
    if abs(x) < 1.2: continue
    P += [slab((.2, .3, 6.6), bz, at(x, -4.8, 3.9), i, (0, 0, 0), .02, segs=1)]
    if i < 8 and not (i in (3, 4)): P += [panes([[(x + .1, -4.82, .6), (x + .87, -5.1, .6), (x + 1.65, -4.82, .6)], [(x + .1, -4.82, 3.9), (x + .87, -5.1, 3.9), (x + 1.65, -4.82, 3.9)], [(x + .1, -4.82, 7.1), (x + .87, -5.1, 7.1), (x + 1.65, -4.82, 7.1)]], glass2, i)]; g += [(box(1.4, .02, 6.2, plain(), x + .87, -4.6, .75), '#7a6a48', '#c8b484')]
rb = random.Random(5)
for i in (0, 1, 2, 5, 6, 7):
    for j in range(5):
        x = -7.0 + 1.75 * i; P.append(box(1.6, .3, .07, oak, x + .87, -4.95 + .1, .9 + 1.22 * j)); u = x + .18
        while u < x + 1.5: w = rb.uniform(.09, .17); P.append(box(w * .92, .2, rb.uniform(.6, .95), rb.choice((dusk, teal, rose, cream, oak)), u + w / 2, -5.0 + .1, .97 + 1.22 * j)); u += w
pk = [(-7.4, 7.0), (-4.4, 9.6), (-1.6, 8.2), (0, 11.2), (1.6, 8.2), (4.4, 9.6), (7.4, 7.0)]
for k, (a, b) in enumerate(zip(pk, pk[1:])): P += [panes([[(a[0], -5.0, a[1]), (b[0], -5.0, b[1])], [(a[0], 4.9, a[1] - .4), (b[0], 4.9, b[1] - .4)]], (glass2, cr[1], glass)[k % 3], k), tube([(a[0], -5.05, a[1]), (b[0], -5.05, b[1])], .15, pale, sides=6), tube([(a[0], -5.05, a[1]), (a[0], 4.9, a[1] - .4)], .08, bz, sides=5), tri([(a[0], -4.9, a[1]), (b[0], -4.9, b[1]), ((a[0] + b[0]) / 2, -4.9, 6.9)], glass, k), tri([(a[0], -4.9, 6.9), (b[0], -4.9, 6.9), ((a[0] + b[0]) / 2, -4.9, max(a[1], b[1]) - .9)], glass2, k)]; g.append(gt([(a[0], -5.2, a[1] - .1), (b[0], -5.2, b[1] - .1)], .03, CY))
P += [slab((.4, .7, 4.4), st, at(s * 1.7, -5.0, 2.7), 60 + s, (0, 0, 2), .04, .01, segs=1) for s in (-1, 1)] + [slab((4.2, .9, .4), pale, at(0, -5.05, 5.0), 62, (2, 0, 0), .04, segs=1), bar(3.0, .3, 2.0, st2, 0, -4.8, 5.1, 63, .03, segs=1), box(3.0, .1, 4.2, dark, 0, -4.7, .6)] + [slab((1.2, .1, 3.9), oak, at(s * .62, -4.82, 2.56), 64 + s, (0, 0, 0), .02, segs=1) for s in (-1, 1)]; g.append(gt([(-1.4, -5.36, .65), (-1.4, -5.36, 4.7), (1.4, -5.36, 4.7), (1.4, -5.36, .65)], .03, VI)); K.free('library', P, dict(glow=glows(g)), size=16)
# ------------------------------------------------------------ the shell of music: ribs of crystal, one behind the other, and a door in the middle. 12 m wide
P, g = [], []
for k in range(5):
    r = 5.6 - .75 * k; y = -1.6 + 1.5 * k; m = (pale, st, dusk, st2, st2)[k]; P.append(tube([(cos(a) * r, y + .5 * sin(a), .3 + sin(a) * r * 1.18) for a in np.linspace(0, pi, 15)], .34 - .03 * k, m, sides=6)); g.append(gt([(cos(a) * (r - .3), y - .28 + .5 * sin(a), .3 + sin(a) * (r - .3) * 1.18) for a in np.linspace(.04, pi - .04, 25)], .035, (CY, VI, PK, AM, GN)[k]))
    if k < 4: P.append(panes([[(cos(a) * r, y + .5 * sin(a), .3 + sin(a) * r * 1.18) for a in np.linspace(0, pi, 13)], [(cos(a) * (r - .75), y + 1.5 + .5 * sin(a), .3 + sin(a) * (r - .75) * 1.18) for a in np.linspace(0, pi, 13)]], (dusk, teal)[k % 2], k))
P += [bar(12.4, 9.0, .3, st2, 0, 1.4, 0, 1, .05, None, (3, 2, 0), .01), panes([[(cos(a) * 2.62, 4.4 + .5 * sin(a), .3 + sin(a) * 2.62 * 1.18) for a in np.linspace(0, pi, 13)], [(cos(a) * .02, 4.4, .3) for a in np.linspace(0, pi, 13)]], st, 1), bar(2.6, .3, 2.9, st2, 0, 4.2, .3, 2, .03, segs=1)] + [slab((1.0, .12, 2.6), oak, at(s * .52, 4.0, 1.62), 3 + s, (0, 0, 0), .02, segs=1) for s in (-1, 1)]; K.free('shell', P, dict(glow=glows(g)), size=13)
# ------------------------------------------------------------ the armillary: rings of bronze round a small lit city of stars, 6 m high
P, g = [], []; C = at(0, 0, 3.9)
P += [lathe([(1.7, 0), (1.7, .3), (1.2, .4), (.5, .7), (.32, 1.2), (.32, 1.5)], st, None, 1, 8, flat=True)] + [ring(2.4, .09, bz, C @ M, 2, 44, 6) for M in (at(rx=90), at(rx=90, rz=60), at(rx=90, rz=120), at(rx=23), at())] + [ring(2.75, .13, br, C @ at(rx=90, rz=20), 3, 48, 6), tube([(0, -1.0, -2.6), (0, 1.0, 2.6)], .05, br, C, sides=6)]
g += [(ball((.5, .5, .5), plain(), C, 1, 14), *AM)] + [(ball((.1, .1, .1), plain(), C @ at(*(V((cos(a), sin(a), cos(3.1 * a) * .8)).normalized() * 2.4)), 1, 8), *(CY, VI, WH)[i % 3]) for i, a in enumerate(np.linspace(0, tau, 14, endpoint=False))]; K.free('armil', P, dict(glow=glows(g)), size=7)
# a bridge of glass and stone: 14 m along Y from 0, 6 m wide, its back .7 m high
Ln, H = 14.0, .7; dk = lambda y: H * sin(pi * max(0, min(Ln, y)) / Ln); P, g = [], []
for i in range(14):
    y = i + .5; a = math.degrees(math.atan(H * pi / Ln * cos(pi * y / Ln))); P += [slab((1.72, .97, .16), (st, st2, pale)[(i + 2 * j) % 3], at(-1.75 + 1.75 * j, y, dk(y) - .07, rx=a), 9 * i + j, (0, 0, 0), .02, .006, segs=1) for j in range(3)]
for s in (-1, 1):
    ps = [(s * 2.86, y, dk(y)) for y in np.linspace(0, Ln, 15)]; P += [tube([(x, y, z - .15) for x, y, z in ps], .22, st2, sides=4, square=1), tube([(x + .12 * s, y, z + 1.02) for x, y, z in ps], .05, bz, sides=6)] + [slab((.06, .1, 1.05), mt, at(x + .06 * s, y, z + .5, ry=6 * s), int(y), (0, 0, 0), .01, segs=1) for x, y, z in ps[::2]] + [panes([[(x + .08 * s, y, z + .15) for x, y, z in ps], [(x + .1 * s, y, z + .9) for x, y, z in ps]], glass2, 1, True)]; g.append(gt([(x - .02 * s, y, z + .05) for x, y, z in ps], .025, CY)); P.append(tube([(s * 2.6, y, -2.6 + 2.35 * sin(pi * y / Ln)) for y in np.linspace(0, Ln, 13)], .2, bz, sides=6))
K.free('span', P, dict(glow=glows(g)), size=14)
# ------------------------------------------------------------ the light tram: 7 m along X, open at the sides, it hums along two lines of light
P, g = [], []
P += [bar(6.6, 2.2, .34, st2, 0, 0, .34, 1, .08, None, (3, 0, 0), .006), bar(6.3, 2.0, .06, pale, 0, 0, .68, 2, .02, segs=1), bar(6.2, 2.3, .1, dusk, 0, 0, 3.0, 3, .05, None, (3, 0, 0), .006), bar(5.6, 1.9, .16, teal, 0, 0, 3.08, 4, .07, None, (3, 0, 0), .006), bar(4.8, 1.3, .1, pale, 0, 0, 3.22, 5, .04, segs=1)]
for s in (-1, 1):
    nose = lambda u, v: (s * (3.25 + .62 * sin(pi * min(1, u * 1.05)) ** .8 * (1 - .25 * abs(2 * v - 1) ** 2)), (v - .5) * 2.16, .4 + 2.62 * u); P += [sheet(lambda u, v: nose(u * .34, v), dusk, None, 1, 6, 8, .06), sheet(lambda u, v: nose(.36 + u * .5, v), glass2, None, 2, 6, 8, .04), sheet(lambda u, v: nose(.87 + u * .13, v), teal, None, 3, 3, 8, .06), tube([nose(.35, v) for v in np.linspace(0, 1, 9)], .04, bz, sides=5), tube([nose(.86, v) for v in np.linspace(0, 1, 9)], .04, bz, sides=5)]
    P += [tube([(x, s * 1.02, .7), (x, s * 1.02, 3.0)], .04, br, sides=7) for x in (-3.1, -1.05, 1.05, 3.1)]
    g += [gt([(-3.2, s * 1.12, .5), (3.2, s * 1.12, .5)], .03, CY), gt([(-3.1, s * 1.17, 3.05), (3.1, s * 1.17, 3.05)], .025, VI), (lathe([(.2, 0), (.16, .06), (0, .08)], plain(), at(s * 3.6, .55, .95, ry=90 * s), 1, 12), *AM), (lathe([(.2, 0), (.16, .06), (0, .08)], plain(), at(s * 3.6, -.55, .95, ry=90 * s), 1, 12), *AM)]
for x in (-2.0, 0, 2.0): P += [box(.34, 1.5, .4, st2, x, 0, .72), slab((.46, 1.7, .1), rose, at(x, 0, 1.16), 12, (0, 2, 0), .04), slab((.08, 1.7, .55), rose, at(x + (.24 if x == 0 else -.24), 0, 1.5, ry=6 if x == 0 else -6), 13, (0, 2, 0), .03)]          # the middle bench looks back: two and two sit face to face
g += [(box(5.4, .12, .03, plain(), 0, 0, 2.95), *AM)]; P += [box(5.0, 1.2, .3, mt, 0, 0, .06)]; K.free('tram', P, dict(glow=glows(g)), size=7)
K.save('town_pbig', 2048, reach=.1, aodist=.6, keep=2600)
