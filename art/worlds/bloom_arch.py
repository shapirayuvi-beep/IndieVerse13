"""The stone arch in the lotus: laid dry by somebody patient, course on course, then left to the garden. Roots hold it now, moss sits on every ledge, and flowers
came up in the gaps. It stands on the flower's golden heart; stepping stones lead to the small door in the great opening."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from petals import petal, petalpaint
from inside import glows
reset(); RAD = 36.0; R = random.Random(11); FINE = .10 if FAST else .062; YA, DEP, H, RR, TOP = -1.7, 2.3, 13.4, 2.3, 8.0; look_ = bool(os.environ.get('ART_LOOK'))
ST = []                                                                      # stones: middle, half size, turn, roundness
def stone_(c, half, rot=(0, 0, 0), rnd=.14):
    M = np.array(Matrix.Rotation(rot[2], 3, 'Z') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[0], 3, 'X')); ST.append((np.array(c, float), np.array(half, float), M, rnd, R.uniform(-9, 9)))
z, row = -.7, 0
while z < H - .25:
    h = R.uniform(.72, 1.22); zc = z + h / 2; out = 4.75 - .05 * max(0, zc) - 2.0 * max(0, (zc - 8.2) / 5.2) ** 2
    hole = RR if zc < TOP - RR else math.sqrt(max(0, (RR + .12) ** 2 - (zc - TOP + RR) ** 2)) if zc < TOP + .1 else 0
    for x0, x1 in ([(-out, -hole), (hole, out)] if hole > .3 else [(-out, out)]):
        n = max(1, int(round((x1 - x0) / 1.4 + (.35 if row % 2 else -.25)))); e = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; e = [v + (R.uniform(-.24, .24) if 0 < i < n else R.uniform(-.13, .13)) for i, v in enumerate(e)]
        for i in range(n):
            w = e[i + 1] - e[i]; stone_(((e[i] + e[i + 1]) / 2, YA + R.uniform(-.12, .12), zc), (w / 2 - .035, DEP / 2 * R.uniform(.9, 1.1), h / 2 - .02), (R.uniform(-.03, .03), R.uniform(-.045, .045), R.uniform(-.06, .06)), R.uniform(.10, .2))
    z += h; row += 1
for x, zz, s in ((-1.5, 13.7, .62), (-.2, 13.85, .8), (1.25, 13.6, .55), (-3.75, 10.2, .4), (3.7, 10.3, .42), (4.65, 5.3, .35)): stone_((x, YA + R.uniform(-.2, .2), zz), (s, .75, s * .55), (0, R.uniform(-.15, .15), R.uniform(-.4, .4)), .14)
for i in range(11):                                                          # the ring of the small door
    a = math.pi * (i + .5) / 11; stone_((math.cos(a) * 1.66, YA - .25, 2.5 + math.sin(a) * 1.62), (.27 + R.uniform(-.03, .05), .5 + R.uniform(-.05, .05), .205), (0, -a, 0), .06)
for s in (-1, 1):
    for k in range(4): stone_((s * 1.68, YA - .25, .32 + k * .62), (.29 + R.uniform(-.04, .05), .5 + R.uniform(-.04, .06), .275), (0, R.uniform(-.04, .04), R.uniform(-.06, .06)), .07)
for i in range(6):                                                           # stepping stones, flush with the water
    y = -8.6 + i * 1.02
    for s, w in (((-1, .98), (1, .98)) if i % 2 else ((0, 1.15), (-1.72, .55), (1.72, .55))): x = s * (1.0 if i % 2 else 1.0); stone_((x + R.uniform(-.05, .05), y, ground(x, y, RAD) - .16), (w * .93, .47, .30), (0, 0, R.uniform(-.1, .1)), .13)
for i, (x, y, s) in enumerate(((-2.7, -3.3, .5), (2.8, -3.2, .55), (-3.4, -3.0, .35), (5.4, -1.2, .5), (-5.3, -1.6, .55), (4.9, -2.6, .3))): stone_((x, y, .25 + s * .3), (s, s * .8, s * .55), (R.uniform(-.2, .2), R.uniform(-.2, .2), i), .12)


def body(P):
    x, y, z = P.T; e = np.maximum((np.hypot(x / 5.9, (y - .7) / 4.7) - 1) * 4.7, z - .28 - .12 * np.sin(x * 1.3) * np.sin(y * 1.6)); e = np.maximum(e, -(z + 1.3))      # the soft ground they stand on
    e = np.maximum(e, -(np.maximum(np.abs(x) - 1.5, y + 1.5))) if True else e; d = e; lump = np.zeros(len(P))
    core = box(P, (0, YA + .1, 5.6), (4.0, .55, 6.4), .2); hole = np.where(z < TOP - RR, np.abs(x) - RR - .1, np.hypot(x, z - TOP + RR) - RR - .1); d = np.minimum(d, np.maximum(core, -hole))                              # packing between the stones
    back = np.maximum(np.maximum(np.abs(y - YA - .75) - .2, hole - .3), -z - 1); d = np.minimum(d, back)
    for c, half, M, rnd, off in ST:
        q = half.max() + .5; i = np.flatnonzero((np.abs(P - c) < q).all(1))
        if len(i): Q = (P[i] - c) @ M; Q = Q * (1 + .05 * np.sin(Q[:, [1, 2, 0]] * 3 + off)); d[i] = add(d[i], box(Q, (0, 0, 0), half, rnd) + .03 * np.sin(Q[:, 0] * 4 + off) * np.sin(Q[:, 2] * 5 + off), .035)
    return d


c = Clay(body, (-6.6, -9.9, -1.6), (6.6, 6.2, 15.2), FINE); V0 = c.V.copy(); x, y, z = V0.T; soil = np.clip((.55 - z) / .3, 0, 1) * (y > -3.6) * np.clip((np.abs(x) - 1.3) / .3 + (y + 2.2) * 2, 0, 1); tick('clay')
c.chip(.62, .75 * (1 - soil), .07, 1, smooth=3); tone = np.full(len(V0), .5); far = np.full(len(V0), 9.0)
for cc, half, M, rnd, off in ST:
    i = np.flatnonzero((np.abs(V0 - cc) < half.max() + .3).all(1)); q = box((V0[i] - cc) @ M, (0, 0, 0), half, rnd); k = q < far[i]; far[i[k]] = q[k]; tone[i[k]] = (off + 9) / 18
c.push((1 - soil) * (fb(V0, 1.1, 4, 5) * .035 - np.abs(fb(V0, 3.0, 3, 2)) * .035 + fb(V0, 9, 2) * .008) + soil * fb(V0, 2.5, 4) * .06); sh = c.shade(20 if FAST else 45); N = c.nrm()
moss = np.clip((N[:, 2] - .25) * 1.6, 0, 1) * (.45 + .4 * np.clip(fb(V0, .35, 2, 7) + .4, 0, 1)) + soil + .35 * np.clip((2.2 - z) / 2, 0, 1) + np.clip(sh * 5, 0, .35); path = (y < -2.6) & (np.abs(x) < 2.6) & (z < 1); moss = np.where(path, moss * .45, moss)
sp = rock('fieldstone', '#8f8070', '#665d54', '#b3a48f', moss='#4a6335', moss2='#83944a', bump=.022, scale=1.7, lichen='#cfc7a4'); sp.col = sp.scale(sp.col, sp.math('MULTIPLY_ADD', sp.val('part'), .55, .72)); arch = c.done(sp.m, moss=moss, deep=np.clip(sh * 9, -1, 1), part=tone); tick('stones')
bv = BVHTree.FromObject(arch, bpy.context.evaluated_depsgraph_get())

# ---------------------------------------------------------------- roots and stems that hold it, flowers in the gaps
bk = bark('root', '#6b5a45', '#2c241c', '#9a8768', scale=3.0, bump=.02, green=.8); T = []; green = flat('stem', '#5a7038', .7); K = []; cards = []
def face(x, z, back=False):
    h = bv.ray_cast(Vector((x, 9 if back else -9, z)), Vector((0, -1 if back else 1, 0))); return (h[0], h[1]) if h[0] else (Vector((x, YA + (1.2 if back else -1.2), z)), Vector((0, 1 if back else -1, 0)))
def run(way, r0, r1, seed, back=False, leaves=0):
    P = []
    for (a, b), (a2, b2) in zip(way, way[1:]):
        n = max(3, int(math.hypot(a2 - a, b2 - b) / .22))
        for i in range(n): t = i / n; q = noise.noise(Vector((a + seed, b, 0)) * 1.1 + Vector((t, t, 0))) * .3; p, nn = face(a + (a2 - a) * t + q, b + (b2 - b) * t, back); P.append(p + nn * r0 * .5)
    for _ in range(3): P = [P[0]] + [(P[i - 1] + P[i] * 2 + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
    n = len(P); T.append(tube(P, [r0 + (r1 - r0) * i / (n - 1) for i in range(n)], bk.m, seed=seed, sides=6, rough=r0 * .15))
    for i in range(0, n, 2):
        for _ in range(leaves):
            if R.random() < .7: s = -1 if not back else 1; q = P[i] + Vector((R.gauss(0, .28), s * R.uniform(.05, .35), R.gauss(0, .28))); g = R.uniform(.62, 1.0); cards.append((q, Vector((R.gauss(0, .5), s, R.gauss(.4, .4))), Vector((R.gauss(0, 1), 0, R.gauss(-.4, .6))), R.uniform(.45, .85), R.randrange(4), Vector((R.gauss(0, .3), s * .8, .6)), (g * .82, g, g * .62)))
for i, (w, a, b, lv) in enumerate((([(-4.7, .3), (-4.3, 2.4), (-4.5, 4.4), (-3.9, 6.6), (-4.0, 8.6), (-3.1, 10.6), (-2.4, 12.4)], .17, .05, 1), ([(-4.4, 1.6), (-3.3, 3.0), (-3.0, 5.0), (-2.7, 6.6)], .09, .03, 1), ([(4.8, .3), (4.2, 1.8), (4.4, 3.8), (3.6, 5.6), (3.9, 7.4)], .15, .04, 1), ([(3.6, 5.6), (2.9, 7.0), (2.4, 8.4), (1.0, 9.0), (-.6, 9.2)], .08, .025, 1),
                                 ([(1.6, 13.6), (2.3, 12.2), (2.9, 10.6), (3.7, 9.2)], .12, .04, 2), ([(-.3, 13.6), (-.6, 12.2), (-1.4, 11.0), (-1.0, 9.8)], .10, .03, 1))): run(w, a, b, 10 + i, leaves=lv)
for i, w in enumerate(([(-4.6, .4), (-3.6, 3.0), (-3.8, 6.0), (-2.6, 9.0), (-1.4, 12.5)], [(4.6, .4), (3.4, 3.4), (3.7, 7.0), (2.2, 10.4), (.6, 13)])): run(w, .13, .04, 40 + i, True, 1)
white, gold_, rose = petalpaint('fwhite', '#e9d3c4', '#f4ecdf', '#fbf6ec', '#e5cf6a', '#d8c0a8').m, petalpaint('fgold', '#d08a2c', '#e8b94c', '#f2d37a', '#a8602a', '#c07a2c').m, petalpaint('frose').m; eye = flat('eye', '#b8782a', .8)
def bloom(x, z, r, mat, n=8, back=False, up=.0, two=False):
    p, nn = face(x, min(z, 13.2), back); s = 1 if back else -1; tip_ = Vector((x + (.35 if x > 0 else -.35) * r, p.y + s * (.35 + .3 * r), z + .25 * r)); K.append(tube([p - nn * .2, p.lerp(tip_, .5) + Vector((0, 0, -.12)), tip_], [.05, .042, .035], green.m, sides=5))
    F = Matrix.Translation(tip_) @ Matrix.Rotation(R.uniform(-.3, .3) + (.4 if x > 0 else -.4) * .5, 4, 'Z') @ Matrix.Rotation(math.pi if back else 0, 4, 'Z') @ Matrix.Rotation(math.radians(90 - 18), 4, 'X')
    for ring in range(2 if two else 1):
        for i in range(n): K.append(petal(r * (1 - .3 * ring), r * (.62 if n < 7 else .46), (.15 + .35 * ring, .30 + .4 * ring, -.1 + .5 * ring), mat, seed=i + int(z * 7), curl=.2, rows=5, cols=4, wave=.12, base=.12, M=F @ Matrix.Rotation((i + .5 * ring) / n * math.tau, 4, 'Z') @ Matrix.Translation((r * .08, 0, .03 * ring))))
    K.append(ball((r * .24, r * .24, r * .15), eye.m, F @ Matrix.Translation((0, 0, r * .08)), seg=8))
for x, z, r, m, n, two in ((-1.7, 14.1, .85, gold_, 9, False), (1.5, 14.3, .95, white, 6, True), (-3.4, 11.4, .74, white, 9, False), (3.3, 11.2, .80, gold_, 6, False), (-4.5, 8.6, .78, rose, 6, True), (4.4, 8.1, .70, white, 9, False), (2.0, 9.7, .44, rose, 6, False), (-2.2, 9.5, .46, gold_, 9, False), (3.7, 5.3, .46, gold_, 9, False), (-3.7, 4.7, .5, white, 6, False), (-3.0, 7.0, .4, gold_, 6, False), (3.2, 2.7, .44, rose, 6, False)): bloom(x, z, r, m, n, two=two)
for x, z, r, m in ((-2.6, 11.8, .7, gold_), (2.6, 10.6, .7, white), (-3.2, 7.0, .6, rose), (3.3, 5.4, .55, gold_)): bloom(x, z, r, m, 7, True)

# ---------------------------------------------------------------- the golden heart behind the arch
hp = Paint('heart'); v = hp.n('TexVoronoi', feature='F1'); hp.put(v.inputs['Vector'], hp.pos()); v.inputs['Scale'].default_value = 1.9; dd = v.outputs['Distance']; big = hp.noise(.8, detail=4); cc = hp.mix(hp.ramp(big, .35, .65), lin('#c08a34'), lin('#e0b252')); cc = hp.mix(hp.ramp(dd, .16, .24), lin('#6e4a22'), cc); hp.col = hp.scale(cc, hp.math('MULTIPLY_ADD', hp.noise(14), .5, .75)); hp.height, hp.depth, hp.rough = hp.ramp(dd, .10, .26), .09, .6
K.append(lathe([(2.5, 0), (2.9, .8), (3.15, 1.6), (3.45, 2.5), (3.55, 3.0), (3.4, 3.32), (3.0, 3.42), (1.6, 3.55), (.02, 3.6)], hp.m, Matrix.Translation((0, 3.1, -.1)), seed=5, sides=34, rough=.03)); sm = flat('stamen', '#d9a640', .7)
for i in range(54):
    a = i * 2.39996; r = 3.6 + .5 * ((i * 7) % 5) / 5; x, y = math.cos(a) * r, math.sin(a) * r + 1.4
    if y < .2: continue
    h = 2.7 + .9 * math.sin(i * 1.7); K.append(tube([(x, y, .1), (x * 1.05, y * 1.05, h * .6), (x * 1.2, y * 1.2, h)], [.055, .045, .04], sm.m, sides=4)); K.append(ball((.11, .11, .27), sm.m, Matrix.Translation((x * 1.22, y * 1.22, h + .15)) @ Matrix.Rotation(.4 * math.sin(i), 4, 'X'), seg=6))

# ---------------------------------------------------------------- what shines in it: a golden morning over hills, seen through the great opening and the small door
plainm = bpy.data.materials.new('plain'); G = []
def pane(pts, y): me = bpy.data.meshes.new('pane'); me.from_pydata([(a, y, b) for a, b in pts], [], [tuple(range(len(pts)))]); o = bpy.data.objects.new('pane', me); bpy.context.collection.objects.link(o); me.materials.append(plainm); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o
def arched(w, h, y, n=18): r = w / 2; return pane([(-r, 0), (r, 0)] + [(math.cos(math.pi * i / n) * r, h - r + math.sin(math.pi * i / n) * r) for i in range(n + 1)], y)
wy = YA + .52; G.append((arched(4.75, 8.2, wy), '#ffcf78', '#ffe9b4')); G.append((pane([(1.05 + math.cos(a / 14 * math.tau) * .5, 6.55 + math.sin(a / 14 * math.tau) * .5) for a in range(14)], wy - .02), '#fff6d2', '#fffbe6'))
for k, (z0, amp, lo, hi) in enumerate(((5.75, .42, '#d8a75a', '#e6b867'), (5.05, .36, '#9a9a50', '#b8a95a'), (4.35, .28, '#5f7c42', '#7d9048'))):
    xs = np.linspace(-2.36, 2.36, 25); f = lambda q: z0 + amp * math.sin(q * 1.3 + k * 2.2) + .12 * math.sin(q * 3.1 + k); G.append((pane([(-2.36, 0), (2.36, 0)] + [(q, f(q)) for q in xs[::-1]], wy - .05 * (k + 1)), lo, hi))
    for q, s in (((-1.6, .5), (-1.2, .36), (1.9, .42)) if k == 1 else ((-1.95, .7), (1.45, .6), (1.8, .8)) if k == 2 else ((.2, .3), (.42, .22))):          # firs on the ridges
        b = f(q) - .05; G.append((pane([(q - s * .3, b), (q + s * .3, b), (q + s * .14, b + s * .55), (q + s * .2, b + s * .55), (q, b + s * 1.35), (q - s * .2, b + s * .55), (q - s * .14, b + s * .55)], wy - .05 * (k + 1) - .02), lo, hi))
G.append((arched(2.85, 3.95, YA - .02), '#ffb44e', '#ffe6a6'))
wood_ = join(T); print('dense', tri_count(arch), 'kept', tri_count(wood_) + sum(tri_count(k) for k in K), 'cards', len(cards))
finish_landmark('bloom_arch', arch, 26000, 15, dict(near=34), weight=lambda q: (1.5 if q.y < -1.5 and q.z < 7 else .6 if q.y > .3 else 1.0), parts=dict(glow=glows(G), leaf0=leafcards(cards), leaf1=leafcards(cards[::2]), leaf2=leafcards(cards[::4])) if not look_ else None, keep=[wood_] + K, reach=.16, aodist=1.2)
