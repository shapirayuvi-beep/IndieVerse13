"""The districts round the old town of Kettleton (stage C2 of the living cities): quay and terrace walls, balustrade, stairs, the river bridge, boats, the
passage house, the greenhouse, the bottle kiln, the great oven, the station clock and canopy, the steam tram and its track, the library made of books.
Fronts face -Y. The hanging signs and small things are in kettle_wares.py; both take their paints from kettle_street.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
exec(compile(open(os.path.join(HERE, 'kettle_street.py'), encoding='utf-8').read().split('# -------')[0], 'kettle_street.py', 'exec'))
clayb = stone('clayb', '#a5674a', '#6b3c2b', '#cf9572', mossy=False, bump=.008).m; claym = clay('claym', '#b06a48', .15).m; cu = iron('cupatina', '#5d8f80', '#a8c9b4', '#7a5a3a', rusty=.35, metal=.35).m


def voussoirs(rx, rz, n, lo=.03):
    """stones round an arch that is half an ellipse: (across, up, turn, length of one)"""
    a = np.linspace(lo, pi - lo, 400); x, z = -np.cos(a) * rx, np.sin(a) * rz; L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))]); t = (np.arange(n) + .5) / n * L[-1]; b = np.interp(t, L, a)
    return [(-cos(q) * rx, sin(q) * rz, math.degrees(math.atan2(-cos(q) / rx, sin(q) / rz)), L[-1] / n) for q in b]


def ring_wall(r, z, h, mat, seed=0, w=.62, t=.34, edge=.0):
    """one course of a round wall of blocks"""
    n = max(6, round(tau * r / w)); return [slab((tau * r / n * .985, t, h * .97), mat, at(0, 0, z + h / 2) @ at(rz=(i + .5 * (seed % 2)) / n * 360) @ at(0, -r + t / 2, 0), seed * 40 + i, (0, 0, 0), edge, .006, segs=1) for i in range(n)]


def firemouth(y, w, h, z=0.0, x=0.0):
    """an arched opening with embers behind it"""
    o, c = litpane(x, z, w, h * .6, y, h * .4, 1.0, 6, 6, 9)
    return (o, lambda q: np.array((1.0, .42 + .4 * math.exp(-((q[2] - z) / (h * .45)) ** 2), .10 + .25 * math.exp(-((q[2] - z) / (h * .3)) ** 2))) * (.35 + .65 * math.exp(-((q[2] - z - h * .15) / (h * .5)) ** 2)))


# ---------------------------------------------------------------- walls between two levels, 2.4 m; balustrade; stairs
P = dressed_stone(3.0, 2.34, st, 3, .39, (.45, 1.0), .3, y=.2, z=-2.4, edge=.03) + [bar(1.0, .62, .13, st2, -1 + i, .2, -.06, 20 + i, .03, segs=1) for i in range(3)] + [box(3.0, .3, 2.3, st, 0, .45, -2.4, 9)]; add('ket_quay', P)
prof = [(.10, .0), (.11, .05), (.06, .12), (.05, .2), (.105, .38), (.1, .5), (.05, .6), (.075, .66)]
P = [bar(3.0, .32, .12, st2, 0, 0, 0, 1, .02, segs=1), bar(3.0, .34, .13, st2, 0, 0, .8, 2, .03, segs=1)] + [lathe(prof, st2, at(-1.02 + .34 * i, 0, .13), i, 7) for i in range(8)] + [bar(.4, .4, 1.06, st, -1.5, 0, 0, 5, .03, segs=1), lathe([(.24, 1.06), (.24, 1.12), (.1, 1.18), (.17, 1.3), (.1, 1.44), (0, 1.46)], st2, at(-1.5, 0), 6, 9)]; add('ket_rail', P)
P = [bar(1.5, .44, .17, (st, st2)[(i + j) % 5 == 0], -.75 + 1.5 * j, .19 + .375 * i, -.02 + .15 * i, i * 2 + j, .022, segs=1, rough=.008) for i in range(16) for j in range(2)]; add('ket_steps', P)
P = []
for i in range(10): P += [bar(.46, .62, .62 + .24 * 0, st, 0, .3 + .6 * i, -.28 + .24 * i + .1, i, .03, segs=1)]
P += [slab((.6, 6.6, .13), st2, at(0, 3.0, 1.62 - .0) @ at(rx=21.8), 3, (0, 6, 0), .03, .006)] + [bar(.66, .66, 1.5, st, 0, y, z, 30 + k, .035, segs=1) for k, (y, z) in enumerate(((-.1, 0), (6.2, 2.0)))] + [lathe([(.42, 0), (.42, .08), (.2, .16), (.34, .42), (.2, .68), (0, .7)], st2, at(0, y, z), 7, 10) for y, z in ((-.1, 1.5), (6.2, 3.5))]; add('ket_cheek', P)
# ---------------------------------------------------------------- the river bridge: 24 m, 8 m wide, over the quay and the water
deck = lambda y: 1.3 * sin(pi * max(0, min(24, y)) / 24)
def under(y):
    a = (y - 14.2) / 6.0; b = (y - 4.4) / 3.5
    return -2.9 + 3.1 * sqrt(1 - a * a) if abs(a) < 1 else -2.4 + 2.12 * (1 - b ** 4) ** .5 if abs(b) < 1 else -3.0
sqrt = math.sqrt; P = []
for i in range(24):
    y = i + .5; s = math.degrees(math.atan2(deck(y + .5) - deck(y - .5), 1)); P += [slab((2.55, 1.0, .2), (st, st2)[(i + j) % 4 == 0], at(-2.6 + 2.6 * j + .15 * (i % 2 * 2 - 1), y, deck(y) - .08) @ at(rx=s), i * 3 + j, (0, 0, 0), .025, .008, segs=1) for j in range(3)]
    for x in (-3.85, 3.85):
        P += [slab((.4, .985, .72), st, at(x, y, deck(y) + .3) @ at(rx=s), 90 + i, (0, 0, 0), .025, .01, segs=1), slab((.56, 1.0, .13), st2, at(x, y, deck(y) + .73) @ at(rx=s), 130 + i, (0, 1, 0), .03, .006, segs=1)]
for i in range(40):
    y = .3 + .6 * i; lo = under(y); top = deck(y) - .16
    for x in (-3.92, 3.92):
        n = max(1, round((top - lo) / .5)); h = (top - lo) / n
        P += [slab((.36, .592, h - .008), st, at(x, y + (.0 if j % 2 else .0), lo + h * (j + .5)), i * 9 + j, (0, 0, 0), .02 if j == 0 else 0, .012, segs=1) for j in range(n)]
    if lo > -2.95: P.append(slab((7.7, .66, .24), st, at(0, y, lo + .12) @ at(rx=math.degrees(math.atan2(under(y + .1) - under(y - .1), .2)) * .9 if -2.6 < under(y + .1) and -2.6 < under(y - .1) else 0), 400 + i, (0, 0, 0), 0, .0))
P += [bar(7.7, .5, 2.6, st, 0, y, -3.0, 460 + int(y), .02, segs=1) for y in (.6, 8.1, 20.4)] + [slab((.62, w * .985, .78), st2, at(s * 3.95, 14.2 + x, -2.86 + z) @ at(rx=-t), 480 + k, (0, 0, 0), .03, .01, segs=1) for s in (-1, 1) for k, (x, z, t, w) in enumerate(voussoirs(6.22, 3.32, 19))] + [slab((.62, w * .985, .6), st2, at(s * 3.95, 4.4 + x, -2.4 + z) @ at(rx=-t), 520 + k, (0, 0, 0), .03, .01, segs=1) for s in (-1, 1) for k, (x, z, t, w) in enumerate(voussoirs(3.66, 2.22, 13))]
g = []
for x in (-3.85, 3.85):
    for y in (6.0, 18.0):
        P += [bar(.72, .8, 1.35, st, x, y, deck(y) - .1, 500 + int(x + y), .04, segs=1), tube([(x, y, deck(y) + 1.2), (x, y, deck(y) + 2.5)], [.07, .045], fe, sides=7)]; L_, q = lantern(at(x, y, deck(y) + 2.45), fe, fe, 1.45); P += L_; g.append((q, '#ffb45c', '#ffe0a0'))
add('ket_river', P, dict(glow=glows(g)))
# ---------------------------------------------------------------- boats: x runs along them
def hull(L, B, H, mat, sheer=.35, full=3.0, seed=0, M=None):
    def f(u, v):
        x = (u - .5) * L; k = abs(2 * u - 1); w = B / 2 * (1 - k ** full) + .03; a = pi * v; rise = sheer * k ** 2.4; return (x * (1 + .04 * abs(cos(a))), -cos(a) * w * (1 - .12 * sin(a)), rise + H * (1 - sin(a) ** .55))
    return sheet(f, mat, M, seed, 16, 12, .05)
def gunwale(L, B, H, mat, sheer=.35, full=3.0):
    P = []
    for s in (-1, 1): P.append(tube([((u - .5) * L * 1.04, s * (B / 2 * (1 - abs(2 * u - 1) ** full) + .04), sheer * abs(2 * u - 1) ** 2.4 + H) for u in np.linspace(0, 1, 17)], .055, mat, sides=6))
    return P
P = [hull(9.4, 2.7, 1.05, blu, .45, 3.4), box(8.0, 2.1, .06, oak, 0, 0, .32)] + gunwale(9.4, 2.7, 1.05, crm, .45, 3.4) + [bar(3.7, 1.86, 1.25, grn, -1.5, 0, .4, 5, .04, segs=1)]
P += [sheet(lambda u, v: (-3.6 + 4.2 * u, -1.12 + 2.24 * v, 1.66 + .34 * sin(pi * v)), red, None, 2, 4, 8, .06)] + [beam(.1, .05, 1.2, crm, -3.32 + 1.21 * i, s * .95, .42, 9 + i, edge=.008) for i in range(4) for s in (-1, 1)]
g = [(litpane(-2.72 + 1.21 * i, .86, .72, .52, -.945, .1), 0) for i in range(3)]; g2 = [(litpane(-2.72 + 1.21 * i, .86, .72, .52, .945, .1), 0) for i in range(3)]; g = [(o, c) for (o, c), _ in g + g2]
P += [lathe([(.09, 0), (.09, .7), (.14, .72), (.14, .84), (.0, .85)], fe, at(-2.6, .4, 1.85), 3, 9), tube([(-4.4, 0, 1.1), (-4.0, 0, 1.5), (-3.45, .1, 1.62)], .04, oak, sides=6)] + [q for i in range(3) for q in [bar(.62, .62, .42, oak, 1.2 + .8 * i, (-.35, .3, -.2)[i], .36, 20 + i, .02, segs=1)] + blossoms(1.2 + .8 * i, (-.35, .3, -.2)[i], .74, .5, fl, leafm, i, 8, .02, .24)]
P += [lathe([(.3, 0), (.36, .3), (.3, .62), (0, .62)], oak, at(3.45, .1, .4), 4, 11), tube([(3.6, 0, .5), (3.6, 0, 2.5)], .035, tim, sides=6)]; L_, q = lantern(at(3.6, 0, 2.46), fe, fe, 1.1); P += L_; g.append((q, '#ffb45c', '#ffe0a0')); add('ket_boat', P, dict(glow=glows(g)))
P = [hull(4.0, 1.3, .55, red, .22, 2.6), box(3.0, .9, .03, oak, 0, 0, .12)] + gunwale(4.0, 1.3, .55, oak, .22, 2.6) + [beam(.26, 1.1, .05, oak, x, 0, .38, 4, edge=.01) for x in (-.9, .1, 1.0)] + [tube([(-.4, s * .5, .6), (1.5, s * .72, .74)], .025, oak, sides=5) for s in (-1, 1)]; add('ket_punt', P)
# ---------------------------------------------------------------- the house over the lane: 6.4 m clear, 3.5 m high, 5 m deep
P = [q for s in (-1, 1) for y, rz in ((-2.45, 0), (2.45, 180)) for q in [o for o in dressed_stone(1.5, 3.5, st, 60 + s, .42, (.45, .9), .22)] if not q.data.transform(at(s * 3.95, y, 0, rz=rz))] + [bar(1.44, 4.8, 3.5, st, s * 3.95, 0, 0, 62 + s, .02, segs=1) for s in (-1, 1)]
for y in (-2.45, 2.45): P += [slab((w * .985, .34, .62), st2, at(x, y, 1.9 + z) @ at(ry=t), 70 + i, (0, 0, 0), .025, .01, segs=1) for i, (x, z, t, w) in enumerate(voussoirs(3.42, 1.62, 15))] + [bar(1.6, .3, .7, st, s * 2.4, y * .97, 2.85, 60 + s, .02, segs=1) for s in (-1, 1)]
for i, x in enumerate(np.linspace(-3.05, 3.05, 11)): P += [bar(.6, 4.7, .1, oak, x, 0, 1.96 + 1.55 * sqrt(max(0, 1 - (x / 3.35) ** 2)) + .05, 85 + i, 0)]
P += [bar(9.5, 5.3, .28, tim, 0, 0, 3.55, 91, .03, segs=1), bar(9.3, 5.1, 2.7, pl, 0, 0, 3.8, 92, .01, None, (0, 0, 0)), bar(9.6, 5.4, .22, tim, 0, 0, 6.4, 93, .03, segs=1)]; g = []
for y, s in ((-2.58, 0), (2.58, 180)):
    N = at(rz=s); Q = [beam(.2, .12, 2.6, tim, -4.55 + 1.3 * i, -2.58, 3.8, 94 + i, cuts=(0, 0, 1)) for i in range(8)] + [strut((-4.4, 3.9, -2.6), (-3.4, 6.3), .16, tim, 1), strut((4.4, 3.9, -2.6), (3.4, 6.3), .16, tim, 2)] + [beam(1.2, .16, .12, oak, x, -2.62, 4.55, 8) for x in (-2.6, 0, 2.6)]
    Q += [q for x in (-2.6, 2.6) for q in [bar(1.15, .3, .24, oak, x, -2.78, 4.3, 5, .02, segs=1)] + blossoms(x, -2.82, 4.5, 1.05, fl, leafm, int(x * 3) + s, 9, .14, .1)]
    for o in Q: o.data.transform(N)
    P += Q
    for x in (-2.6, 0, 2.6): o, c = litpane(x, 4.72, 1.0, 1.15, -2.565, .16); g.append((o, c)); g[-1][0].data.transform(N); g[-1] = (o, (lambda c, s: (lambda q: c((q[0], q[1], q[2]) if not s else (-q[0], -q[1], q[2]))))(c, s))
    q = tilecourse(10.2, 3.6, 9, tile, 40 + s, .03, .05, 8); q.data.transform(N @ at(0, -2.95, 6.42) @ at(rx=-48)); P.append(q)
P += [setmoss(tube([(-5.1 + 1.02 * i, 0, 9.12), (-4.05 + 1.02 * i, 0, 9.14)], [.18, .15], tile, None, i, 7), .5 * (i % 3 == 0)) for i in range(10)] + [sheet(lambda u, v, s=s: (s * 4.72, (-2.6 + 5.2 * u) * (1 - v), 6.5 + 2.55 * v), pl, None, 3, 2, 3, .08) for s in (-1, 1)]
L_, q = lantern(at(0, 0, 2.95), fe, fe, 1.7); P += L_ + [tube([(0, 0, 3.6), (0, 0, 3.0)], .02, fe, sides=5)]; g.append((q, '#ffb45c', '#ffe0a0')); add('ket_passage', P, dict(glow=glows(g)))
# ---------------------------------------------------------------- the glasshouse: bays of 3.1 m along y, 11 m wide, and its gable
gx = lambda t: 5.4 * cos(t) ** .62 if cos(t) > 0 else 0.0; gz = lambda t: .8 + 5.6 * sin(t) ** .85
prof_ = [(5.4, .8)] + [(gx(t), gz(t)) for t in np.linspace(.12, pi / 2, 9)]; full_ = [(-x, z) for x, z in prof_] + [(x, z) for x, z in prof_[::-1][1:]]
mint = iron('mint', '#7fa593', '#c9dbc8', '#80604a', rusty=.25, metal=.1).m
def green(q):
    n = noise.noise(V((q[0] * .9, q[1] * .9, q[2] * 1.1))); lim = 2.3 + 1.5 * n; k = 1 / (1 + math.exp((q[2] - lim) * 3.5)); sky = np.array((1.0, .80, .48)) * (.72 + .28 * noise.noise(V((q[0] * .4, q[1] * .4, 7)))) ; leaf = np.array((.20, .36, .13)) * (.7 + .6 * noise.noise(V((q[0] * 4, q[1] * 4, q[2] * 4)))); return leaf * k + sky * (1 - k) * (.62 + .05 * q[2])
def strip_glass(y0, y1, n):
    def f(u, v): k = min(len(full_) - 2, int(v * (len(full_) - 1))); a, b = full_[k], full_[k + 1]; r = v * (len(full_) - 1) - k; return (a[0] + (b[0] - a[0]) * r, y0 + (y1 - y0) * u, a[1] + (b[1] - a[1]) * r)
    return sheet(f, plain(), None, 0, n, len(full_) - 1, .004)
P = [bar(.42, 3.1, .74, clayb, s * 5.42, 0, 0, 3 + s, .02, segs=1) for s in (-1, 1)] + [bar(.56, 3.1, .1, st2, s * 5.42, 0, .72, 5 + s, .02, segs=1) for s in (-1, 1)] + [tube([(x, -1.55, z) for x, z in full_], .085, mint, sides=6)]
P += [tube([(x, y, z) for x, z in full_], .03, mint, sides=4) for y in (-.52, .51)] + [tube([(x, -1.55, z), (x, 1.55, z)], .04, mint, sides=4) for x, z in (full_[2], full_[4], full_[6], full_[8], full_[10], full_[12], full_[14], full_[16])] + [bar(.3, 3.1, .22, mint, 0, 0, 6.38, 8, .02, segs=1)] + [lathe([(.03, 0), (.05, .12), (.0, .34)], mint, at(0, y, 6.58), 2, 6) for y in (-1.0, 0, 1.0)]
add('ket_glass', P, dict(glow=glows([(strip_glass(-1.55, 1.55, 6), green)])))
P = [tube([(x, 0, z) for x, z in full_], .13, mint, sides=7), bar(4.2, .42, .74, clayb, -3.4, 0, 0, 3, .02, segs=1), bar(4.2, .42, .74, clayb, 3.4, 0, 0, 4, .02, segs=1), bar(11.0, .3, .16, mint, 0, 0, 2.95, 5, .02, segs=1)]
for x in np.linspace(-4.6, 4.6, 11):
    if abs(x) > 1.3 or 1: z1 = np.interp(-abs(x), [-p[0] for p in prof_], [p[1] for p in prof_]); P.append(tube([(x, 0, .74 if abs(x) > 1.3 else 3.0), (x, 0, z1)], .034, mint, sides=4))
P += [tube([(cos(a) * r, -.02, 3.05 + sin(a) * r) for a in np.linspace(0, pi, 13)], .04, mint, sides=5) for r in (1.35, 2.5)] + [bar(.18, .3, 3.0, mint, s * 1.4, 0, 0, 6 + s, .02, segs=1) for s in (-1, 1)] + [bar(1.24, .1, .95, grn, s * .64, -.03, .04, 8 + s, .02, segs=1) for s in (-1, 1)] + [q for s in (-1, 1) for q in [bar(.1, .1, 2.86, grn, s * .06, -.03, .06, 9, .01, segs=1), bar(.1, .1, 2.86, grn, s * 1.24, -.03, .06, 10, .01, segs=1), bar(1.2, .09, .1, grn, s * .64, -.03, 1.9, 11, 0), bar(1.2, .09, .1, grn, s * .64, -.03, 2.82, 11, 0), ball((.05, .05, .05), br, at(s * .16, -.12, 1.1), seg=8)]]
P += [lathe([(.1, 0), (.16, .15), (.05, .35), (.12, .55), (0, 1.1)], cop, at(0, 0, 6.5), 3, 9)] + [q for s in (-1, 1) for q in tub(s * 2.2, -.75, .42, .55, oak, 5 + s, 12) + blossoms(s * 2.2, -.75, .6, .6, fl, leafm, 3 + s, 12, .04, .28)]
fillg = bmesh.new(); vs = [[fillg.verts.new((x * k, .02, .8 + (z - .8) * k)) for x, z in full_] for k in (1.0, .72, .42, .12)]
for a, b in zip(vs, vs[1:]):
    for i in range(len(full_) - 1): fillg.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
add('ket_glassend', P, dict(glow=glows([(finish(fillg, plain(), None), green)])))
# ---------------------------------------------------------------- the bottle kiln, 10 m
rk = lambda z: np.interp(z, [0, .9, 1.0, 3.0, 4.6, 6.0, 7.2, 8.6, 9.5, 10.0], [3.35, 3.35, 3.05, 2.98, 2.6, 1.95, 1.35, .95, .9, 1.05]); P = []
for j in range(28): z = j * .357; P += [q for q in ring_wall(rk(z + .18), z, .357, clayb, j, .8 if z < 6 else .55, .3) if not (z < 2.0 and abs((lambda c: math.degrees(math.atan2(c.x, -c.y)))(sum((v.co for v in q.data.vertices), V((0, 0, 0))))) < 16)]
P += [lathe([(rk(z) + .03, z), (rk(z) + .05, z + .05), (rk(z + .16) + .05, z + .13), (rk(z + .16) + .02, z + .16)], fe, None, 3, 26) for z in (2.55, 4.4, 5.9, 7.5)] + [lathe([(rk(9.8) - .3, 9.4), (.7, 9.9)], fe, None, 4, 14)] + [slab((.36, .5, .3), st2, at(-cos(a) * 1.0, -3.12, 1.35 + sin(a) * .95) @ at(ry=math.degrees(a) - 90), 70 + i, (0, 0, 0), .02, .008, segs=1) for i, a in enumerate(np.linspace(-.1, pi + .1, 11))] + [bar(.36, .5, 1.3, st2, s * 1.0, -3.12, 0, 80 + s, .02, segs=1) for s in (-1, 1)]
P += [q for i in range(5) for q in [bar(.8, .3, .1, claym, -2.3 + .1 * i, -3.6 + .02 * i, .1 * i, i, .01, segs=1)]] + [bar(.28, .9, .28, oak, 2.4 + .3 * (i % 3), -3.6, .28 * (i // 3), i, .02, segs=1) for i in range(6)]
add('ket_kiln', P, dict(glow=glows([firemouth(-2.92, 1.75, 2.1)])))
# ---------------------------------------------------------------- the great oven: a beehive of brick, its mouth, and a twisted chimney 13 m high
P = []; ro = lambda z: 3.0 * sqrt(max(0, 1 - (max(0, z - 1.0) / 3.1) ** 2)) if z > 1 else 3.0
for j in range(11):
    z = j * .36
    if ro(z + .18) > .8: P += [q for q in ring_wall(ro(z + .18), z, .37, (clayb, st)[j < 2], j, .7, .34) if not (.6 < z < 2.0 and abs((lambda c: math.degrees(math.atan2(c.x, -c.y)))(sum((v.co for v in q.data.vertices), V((0, 0, 0))))) < 17)]
P += [slab((.36, .62, .3), st2, at(-cos(a) * .98, -2.98, 1.35 + sin(a) * .85) @ at(ry=math.degrees(a) - 90), 70 + i, (0, 0, 0), .02, .008, segs=1) for i, a in enumerate(np.linspace(0, pi, 10))] + [bar(2.7, .9, .2, st2, 0, -3.2, .62, 80, .03, segs=1)]
for j in range(26): k = 1.5 - .022 * j; P.append(slab((k, k, .37), (clayb, st2)[j % 6 == 5], at(0, .5, 3.6 + .36 * j) @ at(rz=6.5 * j), 100 + j, (0, 0, 0), .03, .01, segs=1))
P += [slab((1.5, 1.5, .22), st2, at(0, .5, 12.95) @ at(rz=6.5 * 26), 140, (0, 0, 0), .04, .01, segs=1), lathe([(.62, 13.0), (.5, 13.3), (.5, 13.9), (.72, 14.0), (.1, 14.7), (0, 14.7)], cu, at(0, .5), 5, 12)]
q = [(-.30, -.5), (-.12, -.15), (.12, .1), (.45, .25), (.64, 0), (.5, -.4), (0, -.6), (-.5, -.4), (-.64, 0), (-.45, .25), (-.12, .1), (.12, -.15), (.30, -.5)]; tt = np.linspace(0, 12, 49); cr = lambda k: [sum(c * q[max(0, min(12, int(t) + i - 1))][k] for i, c in enumerate((-.5 * f ** 3 + f * f - .5 * f, 1.5 * f ** 3 - 2.5 * f * f + 1, -1.5 * f ** 3 + 2 * f * f + .5 * f, .5 * f ** 3 - .5 * f * f))) for t in np.minimum(tt, 11.999) for f in (t % 1,)]
P += [tube([(0, .5, 14.6), (0, .5, 15.0)], .05, br, sides=6), tube([(x, .5 + .08 * cos(t / 12 * tau * 1.5), 15.5 + z) for x, z, t in zip(cr(0), cr(1), tt)], [.06 + .05 * sin(pi * t / 12) for t in tt], br, sides=7)]
P += [tube([(2.4 + .15 * i, -2.4, 0), (2.0 + .2 * i, -2.1, 2.6)], .03, oak, sides=5) for i in range(2)] + [slab((.42, .04, .5), oak, at(2.0 + .2 * i, -2.08, 2.75), i, (0, 0, 0), .02, .004) for i in range(2)] + [ball((.34, .2, .13), oak, at(-.8 + .4 * i, -3.2, .92), i, 9, .02) for i in range(2)]
add('ket_oven', P, dict(glow=glows([firemouth(-2.8, 1.75, 1.75, .78)])))
# ---------------------------------------------------------------- the station: clock tower and a canopy bay of 4 m
P = [q for k in range(4) for q in dressed_stone(3.2, 3.6, clayb, 5 + k, .36, (.4, .8), .16, y=-1.6) if not q.data.transform(at(rz=90 * k))] + [bar(3.1, 3.1, 3.6, clayb, 0, 0, 0, 9, 0), bar(3.7, 3.7, .24, st2, 0, 0, 3.6, 10, .04, segs=1), bar(2.8, 2.8, 4.2, pl, 0, 0, 3.8, 11, .02, None, (0, 0, 0)), bar(3.5, 3.5, .22, st2, 0, 0, 8.0, 12, .04, segs=1)] + [bar(.3, .3, 4.2, tim, sx * 1.38, sy * 1.38, 3.8, 13, .02, segs=1) for sx in (-1, 1) for sy in (-1, 1)] + [bar(.42, .42, 3.6, st2, sx * 1.55, sy * 1.55, 0, 14, .03, segs=1) for sx in (-1, 1) for sy in (-1, 1)]
g = []
for k in range(4):
    N = at(rz=90 * k); Q = [ring(1.02, .1, br, at(0, -1.46, 6.3, rx=90), 3, 26, 6), slab((.07, .03, .72), fe, at(0, -1.56, 6.3) @ at(ry=55) @ at(0, 0, .3), 1, (0, 0, 0), .01, 0), slab((.09, .03, .5), fe, at(0, -1.56, 6.3) @ at(ry=-62) @ at(0, 0, .2), 2, (0, 0, 0), .01, 0)] + [slab((.05, .03, .16), fe, at(0, -1.54, 6.3) @ at(ry=30 * i) @ at(0, 0, .84), i, (0, 0, 0), 0, 0) for i in range(12)] + [beam(2.6, .1, .16, tim, 0, -1.42, 4.9, 6)]
    face_ = lathe([(1.0, -.02), (1.0, .02), (0, .02)], plain(), at(0, -1.46, 6.3, rx=90), 0, 24)
    for o in Q + [face_]: o.data.transform(N)
    P += Q; g.append((face_, '#f2c98a', '#ffeec8'))
P += [lathe([(2.35, 8.15), (2.2, 8.35), (1.2, 9.4), (.95, 10.0)], cu, at(rz=45), 3, 4, flat=True), lathe([(.8, 10.0), (.8, 10.9), (1.15, 11.0), (.5, 11.9), (.1, 13.0), (0, 13.1)], cu, at(rz=45), 4, 8, flat=True), lathe([(.05, 13.0), (.14, 13.2), (.03, 13.4), (.03, 14.0), (0, 14.0)], br, None, 5, 8)]
o, c = litpane(0, .9, 1.0, 1.5, -1.72, .4); g.append((o, c)); P += [bar(1.3, .2, .14, st2, 0, -1.74, .76, 20, .02, segs=1)]; add('ket_clock', P, dict(glow=glows(g)))
P = [lathe([(.22, 0), (.24, .12), (.1, .3), (.075, .5), (.07, 2.7), (.13, 2.8), (.16, 2.95), (.08, 3.05), (.07, 3.6)], fe, at(x, 1.1), 3, 9) for x in (-2.0,)] + [tube([(-2.0, 1.1 + s * .07, 2.6), (-2.0, 1.1 + s * .5, 3.2), (-2.0, 1.1 + s * 1.7, 3.55)], .04, fe, sides=5) for s in (-1, 1)] + [ring(.26, .025, fe, at(-2.0, 1.1 + s * .42, 3.32, ry=90), n=14, sides=5) for s in (-1, 1)] + [bar(4.0, .14, .18, tim, 0, y, 3.5, 5, .01, segs=1) for y in (-1.2, 1.1, 3.2)]
P += [sheet(lambda u, v, s=s: (-2.0 + 4.0 * u, 1.0 + s * 2.6 * v, 4.35 - .72 * v ** 1.3), cu, None, 4, 5, 5, .05) for s in (-1, 1)] + [slab((.22, .03, .42), crm, at(-1.89 + .222 * i, y, 3.5 - .05 * (i % 2)), i, (0, 0, 0), .0, 0) for i in range(18) for y in (-1.62, 3.62)]; L_, q = lantern(at(0, 1.1, 3.05), fe, fe, 1.25); P += L_ + [tube([(0, 1.1, 3.6), (0, 1.1, 3.1)], .015, fe, sides=5)]; add('ket_canopy', P, dict(glow=glows([(q, '#ffb45c', '#ffe0a0')])))
# ---------------------------------------------------------------- the steam tram (x runs along it) and 2 m of its track
P = [bar(6.6, 2.0, .22, tim, 0, 0, .42, 1, .03, segs=1), bar(4.2, 2.1, .95, red, .55, 0, .62, 2, .05, segs=1), bar(4.3, 2.18, .1, crm, .55, 0, 1.52, 3, .02, segs=1), bar(4.26, 2.14, .22, crm, .55, 0, 2.5, 4, .03, segs=1)] + [bar(.13, .13, 1.0, red, -1.48 + 1.0 * i + .03, s * .99, 1.58, 5 + i, .01, segs=1) for i in range(5) for s in (-1, 1)] + [bar(.1, 1.9, .95, red, x, 0, 1.55, 6, .01, segs=1) for x in (-1.5, 2.62)]
P += [sheet(lambda u, v: (-3.45 + 6.9 * u, -1.25 + 2.5 * v, 2.72 + .3 * sin(pi * v) + .0 * u), grn, None, 7, 5, 8, .08), bar(5.0, .9, .22, crm, .4, 0, 2.98, 8, .05, segs=1)] + [lathe([(.52, -1.0), (.56, -.95), (.56, .75), (.5, .82), (0, .84)], fe, at(-2.55, 0, 1.2) @ at(ry=-90), 9, 14), lathe([(.13, 0), (.13, 1.25), (.24, 1.35), (.27, 1.62), (.16, 1.64)], cop, at(-2.95, 0, 1.68), 10, 12), lathe([(.15, 0), (.15, .24), (.08, .36), (0, .36)], br, at(-2.3, 0, 1.72), 11, 10), ring(.565, .03, br, at(-2.2, 0, 1.2, ry=90), n=18, sides=5), ring(.565, .03, br, at(-3.1, 0, 1.2, ry=90), n=18, sides=5)]
P += [tube([(x, s * .98, .64), (x, s * .98, 2.75)], .03, br, sides=6) for x in (-3.3, 3.25) for s in (-1, 1)] + [tube([(3.25, -.98, 1.45), (3.25, .98, 1.45)], .025, br, sides=5), box(.05, 1.96, .7, red, 3.28, 0, .62)] + [lathe([(.36, -.05), (.4, -.05), (.4, .05), (.36, .05), (.1, .07), (0, .07)], fe, at(x, s * .8, .4) @ at(rx=90), 12, 14) for x in (-2.2, -.8, 1.4, 2.6) for s in (-1, 1)] + [tube([(-3.5, s * .5, .2), (-3.62, 0, .12), (-3.5, -s * .5, .2)], .05, fe, sides=5) for s in (1,)] + [lathe([(.0, 0), (.16, .02), (.12, .14), (.05, .2), (0, .2)], br, at(3.2, 0, 2.42), 3, 10)]
g = [(bar(.88, .02, .9, plain(), -.95 + 1.0 * i, s * 1.0, 1.6, 0, 0), '#e89038', '#ffd890') for i in range(4) for s in (-1, 1)]
for x in (-3.45, 3.4): L_, q = lantern(at(x, 0, 1.85 if x > 0 else 1.5), br, br, .9); P += L_; g.append((q, '#ffc070', '#fff0c8'))
add('ket_tram', P, dict(glow=glows(g)))
P = [bar(2.0, .09, .06, fe, 0, s * .8, -.03, 2, .012, segs=1) for s in (-1, 1)] + [bar(2.0, .05, .05, fe, 0, s * .68, -.04, 3, 0) for s in (-1, 1)]; add('ket_track', P)
# ---------------------------------------------------------------- the library: nine great books in a pile, an open one for its roof
hide = [leather('hide%d' % i, c, bands=.0).m for i, c in enumerate(('#7d3a34', '#2f5650', '#3a4a70', '#8a6230', '#5a3a58', '#446038'))]; page = paper('pages', '#d9c79c').m; P = []; g = []; z = .5; gold = br
P += [bar(10.4, 8.8, .3, st, 0, 0, 0, 1, .05, segs=1), bar(9.6, 8.0, .26, st2, 0, 0, .28, 2, .05, segs=1)]
for k, (w, d, h, turn, ox) in enumerate(((8.4, 6.8, 3.0, 0, 0), (7.6, 6.2, 2.0, -7, .1), (8.0, 6.0, 2.5, 5, -.15), (6.8, 5.6, 1.7, -12, .2), (7.2, 5.4, 2.4, 9, 0), (6.2, 5.2, 1.9, -4, -.1), (6.4, 4.8, 2.3, 13, .1), (5.4, 4.6, 1.6, -8, 0))):
    m = hide[k % 6]; M = at(ox, 0, z, rz=turn); c = .16; Q = [bar(w, d, c, m, 0, 0, 0, k, .04, None, (3, 2, 0), .01, segs=1), bar(w, d, c, m, 0, 0, h - c, k + 9, .04, None, (3, 2, 0), .01, segs=1)]
    Q += [sheet(lambda u, v: (-w / 2 + w * u, -d / 2 - .34 * sin(pi * v) ** .7 + .03, h * v), m, None, k, 6, 8, .1)]                                                                      # the round spine looks at the town
    Q += [bar(w - .5, d - .4, (h - 2 * c) / 5 - .012, page, 0, .06 + .02 * (i % 2), c + (h - 2 * c) / 5 * i, 20 + i, 0, None, (4, 3, 0), .012) for i in range(5)]
    Q += [sheet(lambda u, v, x=x: (x - .11 + .22 * u, -d / 2 - .34 * sin(pi * v) ** .7 - .035, h * v), gold, None, k, 1, 8, .05) for x in (-w / 2 + .75, w / 2 - .75)]
    n = 0 if k == 0 else 3 if w > 7 else 2
    for i in range(n):
        x = (i - (n - 1) / 2) * w / (n + .8); ww, hh = .8, min(1.25, h - .85); Q += [ring(.52, .06, gold, at(x, -d / 2 - .36, h / 2, rx=90) @ Matrix.Diagonal((1, hh / 1.0, 1, 1)), 3, 16, 5)]; o = lathe([(.5, -.02), (.5, .02), (0, .02)], plain(), at(x, -d / 2 - .33, h / 2, rx=90) @ Matrix.Diagonal((1, hh / 1.0, 1, 1)), 0, 14); o.data.transform(M); g.append((o, '#e08a38', '#ffdc98'))
    for i in range(2 if k % 2 else 1):                                                    # and small ones between the pages at the sides
        o = bar(.05, .7, .8, plain(), (w / 2 - .22) * (1 if k % 4 < 2 else -1), -1.0 + 2 * i, h / 2 - .4, 0, 0); o.data.transform(M); g.append((o, '#e08a38', '#ffdc98'))
    if k in (2, 5): Q += [sheet(lambda u, v: (w * .27 + .34 * (u - .5) + .1 * v * sin(v * 5), -d / 2 - .4 - .05 * sin(v * 7), .2 - 2.6 * v), cloths[0], None, 3, 2, 9, .03)]                    # a ribbon hangs out of it
    for o in Q: o.data.transform(M)
    P += Q; z += h
P += [slab((.42, .5, .36), st2, at(-cos(a) * 1.15, -3.82, 2.35 + sin(a) * .95) @ at(ry=math.degrees(a) - 90), 70 + i, (0, 0, 0), .02, .008, segs=1) for i, a in enumerate(np.linspace(0, pi, 11))] + [bar(.4, .5, 1.9, st2, s * 1.15, -3.82, .5, 80 + s, .02, segs=1) for s in (-1, 1)] + [bar(.95, .12, 2.3, grn, s * .48, -3.78, .5, 82 + s, .02, segs=1) for s in (-1, 1)]
o, c = litpane(0, 2.72, 1.7, .1, -3.86, .5); g.append((o, c))
for s in (-1, 1):                                                                         # the open book: its covers are the slopes, its pages hang below them
    P += [sheet(lambda u, v, s=s: (s * (.05 + 4.1 * v), -3.1 + 6.2 * u, z + 2.75 - 2.6 * v ** 1.25 + .25 * v ** 6), hide[0], None, 5, 6, 8, .14), sheet(lambda u, v, s=s: (s * (.02 + 3.8 * v), -2.9 + 5.8 * u, z + 2.55 - 2.6 * v ** 1.25 + .12 * sin(v * 3)), page, None, 6, 5, 8, .22)] + [bar(.2, 5.6, .3, tim, s * 2.0, 0, z - .1, 5, .02, segs=1)]
P += [sheet(lambda u, v, y=y: ((-2.5 + 5 * u) * (1 - v), y, z + 2.2 * v), page, None, 6, 2, 4, .06) for y in (-2.2, 2.2)] + [tube([(0, -3.2, z + 2.78), (0, 3.2, z + 2.78)], .16, gold, sides=8), lathe([(.04, 0), (.3, .25), (.34, .5), (.05, .9), (.05, 1.5), (0, 1.6)], gold, at(0, -2.6, z + 2.85), 5, 10)]
o = lathe([(.55, -.02), (.55, .02), (0, .02)], plain(), at(0, -2.26, z + .9, rx=90), 0, 16); g.append((o, '#e08a38', '#ffdc98')); P.append(ring(.57, .07, gold, at(0, -2.27, z + .9, rx=90), 3, 18, 5)); print('library', z + 4); add('ket_library', P, dict(glow=glows(g)))
town(made, 'town_kbig')
