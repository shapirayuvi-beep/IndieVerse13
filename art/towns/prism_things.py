"""What stands in Prism City: blades of light for lamps, the clipped maze, the stepped pyramid, the glass spire, glyph pillars and chimes, the ring wall and its folded
gate, and the Great Cube itself: a cage of stone and bronze, a cube of dark blocks inside it, a crystal at its heart. Fronts face -Y."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from houses import *
reset(); K = Bays('pri_', frame=None, shut=None, glass=None); R = random.Random(8); L = dict(mossy=False, lichen='#59637a')
st = stone('st', '#3a4152', '#242936', '#566078', bump=.007, **L).m; st2 = stone('st2', '#2b303d', '#1a1d26', '#434b5e', bump=.01, **L).m; pale = stone('pale', '#7f8799', '#555c6e', '#a7afc0', bump=.006, **L).m
mt = iron('mt', '#20242c', '#59606c', '#3a3230', rusty=.12).m; bz = iron('bz', '#6b5238', '#b08a5c', '#40584c', rusty=.35).m; br = pal.brass; glass = flat('pane', '#0f1620', .1).m; glass2 = flat('pane2', '#1c2a3a', .1).m; dark = flat('dark', '#08090c', .9).m; oak = wood('oak', '#7d5a3e', '#3c271b', '#a88462', bump=.005).m
hed = flat('hed', '#2f4a30', .9).m; hed2 = flat('hed2', '#496638', .9).m; hed3 = flat('hed3', '#24392c', .9).m; cr = [flat('c%d' % i, c, .15).m for i, c in enumerate(('#5d9fb8', '#8a78b8', '#c79a5a', '#4f8f80'))]; clo = cloth('clo', '#3b3560', '#6a5f9a', stripes=8).m
CY, VI, AM = ('#8fe6ff', '#c8f4ff'), ('#a98cff', '#d6c8ff'), ('#e8963c', '#ffdc9a'); ln = lambda w, d, h, x, y, z, c=CY, M=None: (box(w, d, h, plain(), x, y, z, 0, M), *c)
def moved(P, *a, **k):
    M = at(*a, **k); [o.data.transform(M) for o in P]; return P
def shifted(g, *a, **k): moved([q[0] for q in g], *a, **k); return g
# ------------------------------------------------------------ small things
P = [slab((.7, .5, .22), st, at(0, 0, .11), 1, (0, 0, 0), .03, segs=1), slab((.26, .12, 4.5), mt, at(0, 0, 2.4), 2, (0, 0, 2), .02, segs=1), slab((.32, .05, 4.2), bz, at(0, .07, 2.4), 3, (0, 0, 2), .01, segs=1), slab((.16, .95, .08), mt, at(0, -.4, 4.62), 4, (0, 0, 0), .015, segs=1)]; K.free('lamp', P, dict(glow=glows([ln(.05, .01, 3.4, 0, -.068, .9), ln(.1, .7, .012, 0, -.45, 4.57)])))
P = [bar(3.06, .5, .42, st, 0, 0, 0, 1, .03, None, (2, 0, 0), .008, segs=1), bar(3.1, .56, .08, pale, 0, 0, .4, 2, .02, None, (2, 0, 0), .005, segs=1), bar(.4, .56, .95, st2, -1.52, 0, 0, 3, .03, segs=1)] + [ball((.24, .2, .2), (hed, hed2, hed3)[i % 3], at(-1.1 + .3 * i, R.uniform(-.05, .05), .58 + R.uniform(0, .05)), i, 8, .06) for i in range(9)]; K.free('fence', P)
P = [slab((2.0, .55, .14), pale, at(0, 0, .45), 1, (2, 0, 0), .02, segs=1), bar(1.5, .4, .38, st2, 0, .03, 0, 2, .02, segs=1), slab((1.9, .06, .4), oak, at(0, .25, .8, rx=-10), 3, (2, 0, 0), .01, segs=1)] + [box(.05, .05, .45, bz, s * .7, .24, .5) for s in (-1, 1)]; K.free('bench', P, dict(glow=glows([ln(1.4, .01, .03, 0, -.18, .3)])))
P = [slab((.34, .3, 3.4), st, at(s * 2.2, .14, 1.7, ry=-s * 4), 2 + s, (0, 0, 2), .03, segs=1) for s in (-1, 1)] + [slab((5.2, .5, .2), mt, at(0, .1, 3.36), 4, (3, 0, 0), .02, segs=1), slab((5.0, .7, .1), pale, at(0, .1, .02), 5, (3, 0, 0), .02, segs=1), slab((4.9, .34, .05), bz, at(0, .1, 3.5), 6, (3, 0, 0), .01, segs=1)]; K.free('board', P, dict(glow=glows([ln(4.4, .03, .02, 0, -.1, 3.25)])))
# the ring wall: 6 m, large dark slabs, a folded glass band; a tower like a cut crystal
def tri(p, m, seed=0): bm = bmesh.new(); f = [bm.verts.new(q) for q in p]; bm.faces.new(f); return finish(bm, m, None, seed, smooth=False)
P = [bar(6.0, 1.7, .5, st2, 0, 0, 0, 1, .06, None, (3, 0, 0), .012, segs=1), bar(6.0, 1.5, .3, pale, 0, 0, 5.7, 2, .04, None, (3, 0, 0), .008, segs=1), bar(6.0, 1.1, 5.4, st2, 0, 0, .4, 3, 0, None, (2, 0, 2), 0)] + [q for rz in (0, 180) for q in moved(ashlar(6.0, 2.5, st, (), 1.25, (1.4, 2.4), .06, -.58, .5, 5 + rz, .02, .01, gap=.03) + ashlar(6.0, 1.2, st, (), 1.2, (1.4, 2.4), .06, -.58, 4.5, 9 + rz, .02, .01, gap=.03), 0, 0, 0, rz=rz)]
for y, s in ((-.56, 1), (.56, -1)):
    for i in range(4):
        a, b, m = -3 + 1.5 * i, -1.5 + 1.5 * i, -2.25 + 1.5 * i; e = (m, y - s * .22, 3.75); q = [(a, y, 3.05), (b, y, 3.05), (b, y, 4.45), (a, y, 4.45)]; P += [tri([q[k], q[(k + 1) % 4], e][::s], (glass, glass2)[(k + i) % 2], k) for k in range(4)]
    P += [box(6.0, .1, .06, bz, 0, y - s * .02, z) for z in (3.0, 4.44)]
K.free('wall', P, dict(glow=glows([ln(6.0, .02, .03, 0, s * .8, .54) for s in (-1, 1)])), size=8)
P = [lathe([(2.5, 0), (2.5, .5), (2.1, .6)], st2, None, 1, 6, flat=True), lathe([(2.0, .5), (2.15, 4.0), (1.7, 8.2), (1.95, 8.4), (1.95, 8.7), (1.5, 8.7)], st, None, 2, 6, flat=True), lathe([(1.45, 8.6), (1.7, 9.6), (1.0, 11.4), (0, 13.2)], glass2, None, 3, 6, flat=True)] + [tube([(cos(a) * r, sin(a) * r, z) for r, z in ((1.47, 8.6), (1.72, 9.6), (1.02, 11.4), (.02, 13.22))], .045, bz, sides=4) for a in np.linspace(0, tau, 7)[:-1]] + [tube([(cos(a) * r, sin(a) * r, z) for r, z in ((2.02, .5), (2.17, 4.0), (1.72, 8.2))], .06, bz, sides=4) for a in np.linspace(0, tau, 7)[:-1]]
K.free('tower', P, dict(glow=glows([(ring(1.97, .02, plain(), at(rz=0) @ at(0, 0, 8.55), n=6, sides=4), *CY), (lathe([(0, 9.0), (.5, 9.5), (0, 11.2)], plain(), None, 1, 6, flat=True), '#2c4a78', '#6f8fd0')])), size=8)
# the gate: three folded frames, each a little smaller, like looking into a prism
P = []; g = []
for k, (w, h, y, m) in enumerate(((7.0, 14.0, .9, st2), (6.2, 12.2, 0, st), (5.5, 10.4, -.9, pale))):
    t = 1.5 - .25 * k; pts = [(-w, 0), (-w + .5, h * .55), (0, h), (w - .5, h * .55), (w, 0)]
    for a, b in zip(pts, pts[1:]): P.append(tube([(a[0], y, a[1]), ((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2), (b[0], y, b[1])], t * .62, m, sides=4, square=1))
    if k: g += [(tube([(a[0] * .93, y - .56 + .02 * k, a[1] * .955), (b[0] * .93, y - .56 + .02 * k, b[1] * .955)], .03, plain(), sides=4), *((CY, VI)[k - 1])) for a, b in zip(pts, pts[1:])]
P += [bar(2.4, 3.8, .7, st2, s * 6.2, 0, 0, 5, .08, None, (1, 1, 0), .012, segs=1) for s in (-1, 1)] + [bar(2.0, 3.3, .16, bz, s * 6.2, 0, .7, 6, .02, segs=1) for s in (-1, 1)]; K.free('gate', P, dict(glow=glows(g)), size=14)
P = [slab((tau * (r - .3) / 6 * 1.12, .75, .24), (st2, st, pale)[j], at(rz=(i + .5) * 60) @ at(0, -(r - .55), z + .125), j * 9 + i, (0, 0, 0), .02, .005, segs=1) for j, (r, z) in enumerate(((3.2, 0), (2.6, .25), (2.0, .5))) for i in range(6)] + [lathe([(2.6, .2), (2.2, .24), (2.0, .49), (1.75, .5), (1.75, .74), (0, .748)], st, None, 3, 6, flat=True)]
P += [slab((.3, .5, 4.6), st, at(s * 1.62, -.2, 3.0, ry=-s * 3), 5 + s, (0, 0, 2), .03, segs=1) for s in (-1, 1)] + [slab((3.5, .55, .34), pale, at(0, -.2, 5.35), 7, (2, 0, 0), .03, segs=1), box(2.5, .06, 3.8, mt, 0, -.1, 1.4), lathe([(0, 0), (.3, .35), (0, 1.0)], cr[1], at(0, -.2, 5.6), 8, 5, flat=True)]; K.free('shrine', P, dict(glow=glows([ln(.03, .01, 3.9, s * 1.44, -.46, .9) for s in (-1, 1)] + [(ring(2.62, .012, plain(), at(0, 0, .245), n=6, sides=4), *CY)])))
# ------------------------------------------------------------ the maze: 2 m of clipped hedge in a stone trough, and what stands in its heart
def leaves(w, d, h, z0, n, seed):
    r = random.Random(seed); P = []
    for i in range(n):
        f = r.random(); x, z = r.uniform(-w / 2, w / 2), r.uniform(z0, z0 + h); y = d / 2
        if f < .16: P.append(ball((.11, .11, .06), (hed, hed2, hed2)[i % 3], at(x, r.uniform(-y, y), z0 + h, rz=r.uniform(0, 90)), i, 5)); continue
        s = 1 if f < .58 else -1; P.append(ball((.11, .06, .09), (hed, hed2, hed3)[i % 3], at(x, s * y, z, ry=r.uniform(0, 90)), i, 5))
    return P
core = bar(2.02, .5, 2.2, hed3, 0, 0, .38, 1, .05, None, (3, 0, 3), .03); K.free('hedge', [bar(2.02, .62, .4, st, 0, 0, 0, 2, .03, None, (1, 0, 0), .006, segs=1), bar(2.02, .68, .07, pale, 0, 0, .36, 3, .015, None, (1, 0, 0), .004, segs=1)], dict(glow=glows([ln(2.02, .01, .018, 0, s * .318, .3) for s in (-1, 1)])), [core], [dup(core)] + leaves(2.0, .5, 2.2, .4, 620, 4), size=4)
K.free('hedge_post', [bar(.7, .7, 2.75, st, 0, 0, 0, 1, .04, None, (0, 0, 1), .008, segs=1), slab((.84, .84, .12), pale, at(0, 0, 2.8), 2, (0, 0, 0), .02, segs=1), lathe([(0, 0), (.2, .22), (0, .7)], cr[0], at(0, 0, 2.86), 3, 5, flat=True)])
P = [lathe([(1.0, 0), (1.0, .3), (.7, .34), (.62, .5)], st, None, 1, 6, flat=True), lathe([(.5, .5), (.62, 1.6), (.4, 3.6), (0, 4.9)], glass2, None, 2, 5, flat=True)] + [tube([(cos(a) * r, sin(a) * r, z) for r, z in ((.51, .5), (.63, 1.6), (.41, 3.6), (.01, 4.92))], .025, bz, sides=4) for a in np.linspace(0, tau, 6)[:-1]]; K.free('heart', P, dict(glow=glows([(lathe([(0, .8), (.3, 1.6), (.16, 3.4), (0, 4.0)], plain(), None, 1, 5, flat=True), '#5a4aa8', '#a99cf0')])))
P = [lathe([(1.5, 0), (1.5, .4), (1.1, .5), (1.0, .9)], st, None, 1, 6, flat=True), lathe([(.95, .8), (1.15, 3.5), (.7, 9.5), (0, 15.0)], glass, None, 2, 6, flat=True)] + [tube([(cos(a) * r, sin(a) * r, z) for r, z in ((.96, .8), (1.16, 3.5), (.71, 9.5), (.02, 15.02))], .04, bz, sides=4) for a in np.linspace(0, tau, 7)[:-1]] + [ring(r, .035, bz, at(0, 0, z), n=6, sides=4) for r, z in ((1.16, 3.5), (.96, 6.2), (.71, 9.5), (.4, 12.0))]; K.free('spire', P, dict(glow=glows([(lathe([(0, 1.2), (.45, 3.5), (.2, 10), (0, 12.5)], plain(), None, 1, 6, flat=True), '#28527a', '#7ab0e0')])), size=10)
# ------------------------------------------------------------ the pyramid: six steps 1.5 m high, 11.2 m at its foot
P, g = [], []
for i in range(6):
    w = 11.2 - 1.8 * i; z = 1.5 * i; P += [bar(w - .4, w - .4, .4, dark, 0, 0, z, 1, 0, None, (0, 0, 0), 0), bar(w, w, .28, pale, 0, 0, z + 1.22, 2, .04, None, (3, 3, 0), .008, segs=1)]
    n = 6 - i + 1; s = (w - .1) / n
    for q in range(4):
        P += [slab((s - .04, .3, .88), (st, st2)[(k + i) % 3 == 0], at(rz=90 * q) @ at(-w / 2 + .05 + s * (k + .5), -w / 2 + .2, z + .77), 9 * i + k, (0, 0, 0), .03, .008, segs=1) for k in range(n)]; g.append(ln(w - .6, .02, .03, 0, -w / 2 + .18, z + .27, CY if i % 2 else VI, at(rz=90 * q)))
        P += [box(.5, .05, .42, glass2, -w / 2 + .05 + s * (k + .5), -w / 2 + .03, z + .56, 0, at(rz=90 * q)) for k in range(n) if (k + q + i) % 3 == 0]; g += [ln(.4, .01, .32, -w / 2 + .05 + s * (k + .5), -w / 2 - .002, z + .61, AM, at(rz=90 * q)) for k in range(n) if (k + q + i) % 3 == 0 and (k * 7 + q * 3 + i) % 2]
P += [lathe([(.5, 9.0), (.36, 9.25), (.1, 9.4), (.1, 9.9)], bz, None, 1, 6, flat=True), lathe([(0, 9.8), (.75, 10.9), (0, 12.3)], cr[2], None, 2, 6, flat=True)]; K.free('pyramid', P, dict(glow=glows(g + [(lathe([(0, 9.78), (.77, 10.9), (0, 12.33)], plain(), None, 2, 6, flat=True), '#b8762c', '#ffd890')])), size=12)
# ------------------------------------------------------------ the Great Cube: plinth, cage, blocks, heart
P = [slab((tau * 8.6 / 24 * 1.06, 1.0, .58), (st, st2)[i % 2], at(rz=i * 15) @ at(0, -8.5, .3), i, (0, 0, 0), .04, .01, segs=1) for i in range(24)] + [slab((tau * 7.9 / 24 * 1.06, 1.0, .5), (st2, st)[i % 2], at(rz=i * 15 + 7.5) @ at(0, -7.9, .85), 30 + i, (0, 0, 0), .04, .01, segs=1) for i in range(24)] + [lathe([(7.9, 1.0), (7.9, 1.16), (4.4, 1.17), (4.4, 1.3), (2.2, 1.32), (2.0, 1.6), (0, 1.62)], pale, None, 3, 24, flat=True)] + [box(.12, 3.4, .02, bz, 0, -6.1, 1.165, 0, at(rz=i * 30)) for i in range(12)]
K.free('plinth', P, dict(glow=glows([(ring(8.42, .025, plain(), at(0, 0, .62), n=48, sides=4), *CY), (ring(4.44, .02, plain(), at(0, 0, 1.2), n=36, sides=4), *CY)])), size=12)
def cube(s, t, m, trim, plate, seed):
    P, h = [], s / 2
    for ax in range(3):
        for a in (-1, 1):
            for b in (-1, 1): M = (at(), at(rz=90), at(ry=90))[ax]; P.append(slab((s - t * 2, t, t), m, M @ at(0, a * (h - t / 2), b * (h - t / 2)), seed, (1, 0, 0), .04, .008, segs=1)); P.append(slab((s - t * 2.4, t * .3, t * .3), trim, M @ at(0, a * (h + .02 - t * .1), b * (h + .02 - t * .1)), seed, (0, 0, 0), 0))
    P += [slab((t * 1.12,) * 3, trim if plate else m, at(a * (h - t / 2), b * (h - t / 2), c * (h - t / 2)), seed, (0, 0, 0), .05, segs=1) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; return P
P = cube(7.0, .55, st, bz, True, 1); g = []
for q, M in enumerate((at(), at(rz=90), at(rz=180), at(rz=270), at(rx=90), at(rx=-90))):          # on every face two corners of dark glass, folded like a crystal
    a = 2.95; f = -3.2; p = [(-a, f, -a), (a * .2, f, -a), (-a, f, a * .2), (a, f, a), (-a * .2, f, a), (a, f, -a * .2)]; tr = [((p[0], p[1], p[2]), (-1.9, f - .28, -1.9)), ((p[3], p[4], p[5]), (1.9, f - .28, 1.9))]
    for t, e in tr:
        for k in range(3): P += [q_ for q_ in [tri((t[k], t[(k + 1) % 3], e), (glass, glass2, glass)[k], k), tri((t[(k + 1) % 3], t[k], e), glass, k), tube([t[k], e], .03, bz, sides=4)] if not q_.data.transform(M)]
        o = tube([t[1], t[2]], .035, plain(), sides=4); o.data.transform(M); g.append((o, *CY))
K.free('cube_a', P, dict(glow=glows(g)), size=12)
P = []; g = [(bar(2.6, 2.6, 2.6, plain(), 0, 0, -1.3, 0, 0, None, (0, 0, 0), 0), *VI)]
for i in range(3):
    for j in range(3):
        for k in range(3):
            if (i, j, k) != (1, 1, 1): o = .22 if (i * 5 + j * 3 + k) % 4 == 0 else 0; v = V((i - 1, j - 1, k - 1)); P.append(slab((1.42, 1.42, 1.42), (st, st2, pale)[(i + 2 * j + k) % 3], at(*(v * 1.49 + v.normalized() * o)), 9 * i + 3 * j + k, (0, 0, 0), .07, .008, segs=1, chips=.02))
K.free('cube_b', P, dict(glow=glows(g)), size=12); P = [lathe([(0, -1.7), (1.0, -.5), (1.0, .5), (0, 1.7)], cr[2], None, 2, 6, flat=True)] + [tube([(cos(a) * r * 1.01, sin(a) * r * 1.01, z) for r, z in ((0, -1.72), (1.0, -.5), (1.0, .5), (0, 1.72))], .03, bz, sides=4) for a in np.linspace(0, tau, 7)[:-1]]
K.free('cube_c', P, dict(glow=glows([(lathe([(0, -1.68), (1.02, -.5), (1.02, .5), (0, 1.68)], plain(), None, 2, 6, flat=True), '#c8822e', '#ffe0a0')])), size=8)
# a lantern cube that floats over the streets, 1 m
P = cube(1.0, .1, mt, bz, False, 3) + [slab((.62, .62, .62), glass2, at(0, 0, 0), 1, (0, 0, 0), .02, segs=1)]
for i, c in enumerate((CY, VI, AM)): K.free('float_' + 'abc'[i], [dup(o) for o in P], dict(glow=glows([(box(.5, .01, .5, plain(), 0, -.318, -.25, 0, at(rz=90 * q)), *c) for q in range(4)])), size=5)
# ------------------------------------------------------------ the park of the chimes, the glyphs, the squares
P = [slab((1.4, 1.4, .5), st2, at(0, 0, .25), 1, (0, 0, 0), .04, segs=1), slab((1.12, 1.12, 2.1), st, at(0, 0, 1.5), 2, (0, 0, 2), .04, segs=1), slab((1.36, 1.36, .4), pale, at(0, 0, 2.78), 3, (0, 0, 0), .04, segs=1)] + [box(.78, .03, 1.4, dark, 0, -.56, .85, 0, at(rz=90 * q)) for q in range(4)] + [box(.86, .05, .06, bz, 0, -.57, z, 0, at(rz=90 * q)) for q in range(4) for z in (.8, 2.24)]
gl = [[(-.2, .3), (.2, .3), (0, -.05), (-.2, .3)], [(-.22, .25), (.22, .25), (.22, -.2), (-.22, -.2), (-.22, .25)], [(0, .35), (0, -.3)], [(-.2, -.25), (.2, .3)]]; K.free('glyph', P, dict(glow=glows([(tube([(u, -.585, 1.55 + v) for u, v in gl[q]], .02, plain(), at(rz=90 * q), sides=4), *(VI if q % 2 else CY)) for q in range(4)])))
P = [lathe([(0, -.9), (.5, 0), (0, 1.1)], cr[1], None, 1, 5, flat=True)]; K.free('gem', P, dict(glow=glows([(lathe([(0, -.91), (.51, 0), (0, 1.12)], plain(), None, 1, 5, flat=True), '#6a58c8', '#c8bcff')])))
P = [lathe([(1.75, 0), (1.75, .1), (1.6, .14), (1.55, .1), (1.2, .1), (1.15, .05), (0, .05)], pale, None, 1, 24)]; K.free('pad', P)
P = [lathe([(1.0, 0), (1.0, .1), (.7, .12)], pale, None, 1, 16), lathe([(.6, .1), (.52, .3), (.42, 1.0), (.6, 1.08), (.6, 1.2), (0, 1.22)], st, None, 2, 8, flat=True), ring(.61, .02, br, at(0, 0, 1.14), n=16, sides=5)]; K.free('chime', P)
P = [bar(1.2, 1.2, .95, st, 0, 0, 0, 1, .04, None, (0, 0, 0), .008, segs=1), slab((1.28, 1.28, .12), pale, at(0, 0, .98), 2, (0, 0, 0), .02, segs=1)] + [lathe([(0, 0), (r, h * .35), (0, h)], cr[i % 2], at(x, y, .9, rx=rx, ry=ry), i, 5, flat=True) for i, (x, y, r, h, rx, ry) in enumerate(((0, 0, .26, 1.3, 0, 0), (.3, -.2, .16, .8, 12, 16), (-.28, -.1, .15, .7, 8, -20), (.05, .3, .14, .65, -20, 4)))]; K.free('crystal', P)
P = [bar(5.0, 1.0, .5, st2, 0, .2, 0, 1, .05, segs=1)] + [slab((.4, .5, 4.2), st, at(s * 2.3, .2, 2.4), 3 + s, (0, 0, 2), .04, segs=1) for s in (-1, 1)] + [slab((5.2, .6, .4), pale, at(0, .2, 4.6), 5, (2, 0, 0), .04, segs=1)] + [tube([(x, -.3, z), (x, .7, z)], .14, bz, sides=8) for x, z in ((-1.0, 2.0), (1.15, 2.65), (.3, 3.95))]; K.free('gearframe', P)
P = [beam(.1, .1, 2.8, mt, x, y, 0, 420) for x in (-1.6, 1.6) for y in (-.42, 1.0)] + [slab((3.3, .9, .08), pale, at(0, 0, .98), 1, (2, 0, 0), .02, segs=1), slab((3.2, .7, .9), st2, at(0, .05, .47), 2, (2, 0, 0), .03, segs=1), sheet(lambda u, v: (-1.8 + 3.6 * u, -1.5 + 2.7 * v, 2.5 + .75 * (1 - abs(2 * u - 1)) + .12 * v), clo, nu=16, nv=5, thick=.02)] + [slab((3.0, .3, .04), oak, at(0, .95, z), 3, (0, 0, 0), .01) for z in (1.5, 2.0)]
for i in range(12): P.append(lathe([(0, 0), (.1, .06), (.11, .2 + .06 * (i % 3)), (0, .36 + .06 * (i % 3))] if i % 3 else [(.12, 0), (.12, .03), (.03, .05), (.03, .16), (.1, .26), (0, .36)], cr[i % 4], at(-1.3 + .43 * (i % 6) + .1, (-.1 if i < 6 else .92), (1.02 if i < 6 else 1.52), rz=20 * i), i, 5 if i % 3 else 8, flat=True))
K.free('stall', P, dict(glow=glows([ln(3.2, .02, .025, 0, -.41, .9, VI)])))
P = [slab((1.7, .9, .7), mt, at(0, 0, .72), 1, (0, 0, 0), .06, segs=2), slab((1.5, .8, .1), pale, at(0, 0, 1.1), 2, (0, 0, 0), .02, segs=1), box(1.72, .92, .05, bz, 0, 0, .55)] + wheel(-.5, -.48, .32, .3, bz, mt, mt, 1, n=6) + wheel(-.5, .48, .32, .3, bz, mt, mt, 2, n=6) + wheel(.5, -.48, .32, .3, bz, mt, mt, 1, n=6) + wheel(.5, .48, .32, .3, bz, mt, mt, 2, n=6) + [tube([(.85, s * .3, .8), (1.3, s * .3, 1.15)], .025, bz, sides=5) for s in (-1, 1)] + [tube([(1.3, -.3, 1.15), (1.3, .3, 1.15)], .03, oak, sides=6)] + [slab((.4, .4, .34), (oak, st, cr[2])[i], at(-.5 + .5 * i, 0, 1.32, rz=9 * i), i, (0, 0, 0), .02, segs=1) for i in range(3)]; K.free('cart', P)
K.free('dash', [box(.16, 1.6, .02, bz, 0, 0, 0)], dict(glow=glows([ln(.1, 1.5, .004, 0, 0, .02)])))
K.save('town_pthings', 2048, reach=.1, aodist=.6)
