"""The other cabin furniture of the Star Shop: Brass Telescope, Cloud Beanbag, Ringed Planet Lamp, Crystal Bonsai, Model Rocket, Starfruit Tree. Life size, front to -Y, foot at z 0."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from inside import *
from crystal import crystalpaint, spire
from mathutils.bvhtree import BVHTree
reset(); made = []; R = random.Random(41); ok = pal.oak; dk = pal.dark; ho = pal.honey; br = pal.brass; fe = pal.iron; go = pal.gold; pl = plain(); lea = leather('grip', '#5b3526').m
# ---- telescope on a wooden tripod
P = []; top = V((0, 0, 1.12))
for k in range(3):
    a = math.radians(90 + 120 * k); d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); foot = d * .5
    for q in (-1, 1): P.append(tube([top + d * .07 + s * .035 * q + V((0, 0, -.03)), foot * .62 + V((0, 0, .44)) + s * .03 * q], .015, ho, seed=k * 2 + q, sides=6, square=.3))
    M = Matrix.Translation(foot * .6 + V((0, 0, .47))) @ (foot - (foot * .6 + V((0, 0, .47)))).to_track_quat('Z', 'Y').to_matrix().to_4x4(); P += [tube([(0, 0, -.2), (0, 0, .48)], .017, ok, M, sides=8, seed=k), lathe([(.03, -.02), (.032, .0), (.032, .04), (.02, .06)], br, M, sides=12), lathe([(.02, .43), (.018, .47), (.004, .54)], br, M, sides=10), ball((.02, .02, .02), br, M @ at(.035, 0, .02), seg=8)]
    P.append(tube([d * .27 + V((0, 0, .5)), V((0, 0, .47))], .007, br, sides=5))
P += [lathe([(.05, .455), (.055, .47), (.04, .485)], br, sides=16), lathe([(.05, 1.06), (.095, 1.07), (.1, 1.1), (.09, 1.13), (.04, 1.15), (.032, 1.2)], br, sides=24), ball((.05, .05, .05), br, at(0, 0, 1.22), seg=16)]
T = at(0, 0, 1.3, rx=-52)                                                                       # the tube looks up and away (+Y), its eyepiece to the player
T = at(0, 0, 1.31) @ at(rx=-58); P.append(tube([(-.055, 0, 1.24), (-.06, 0, 1.31)], .012, br, sides=8)); P.append(tube([(.055, 0, 1.24), (.06, 0, 1.31)], .012, br, sides=8)); P.append(tube([(-.09, 0, 1.31), (.09, 0, 1.31)], .012, br, sides=10)); P += [lathe([(.028, 0), (.03, .015), (.012, .02)], br, at(s * .085, 0, 1.31, ry=s * 90), sides=12) for s in (-1, 1)]
P += [lathe([(.05, -.42), (.052, -.4), (.052, -.16), (.062, -.15), (.064, -.13), (.06, -.12), (.06, .3), (.07, .31), (.072, .34), (.068, .35), (.072, .62), (.09, .64), (.094, .68), (.094, .8), (.098, .81), (.098, .83), (.085, .83), (.08, .7)], br, T, sides=32), lathe([(.0612, -.1), (.0635, -.095), (.0635, .27), (.0612, .275)], lea, T, sides=32), lathe([(.028, -.6), (.034, -.595), (.034, -.57), (.022, -.55), (.022, -.47), (.036, -.45), (.05, -.43)], br, T, sides=22), lathe([(.03, -.62), (.032, -.6), (.028, -.595)], pal.black, T, sides=20)]
P += [lathe([(.014, -.3), (.016, -.29), (.013, -.27), (.013, 0), (.018, .01), (.018, .05)], br, T @ at(0, .1, 0), sides=14), slab((.012, .05, .02), br, T @ at(0, .075, -.22), cuts=(0, 0, 0), edge=.004), slab((.012, .05, .02), br, T @ at(0, .075, -.03), cuts=(0, 0, 0), edge=.004)] + [lathe([(.02, 0), (.022, .008), (.016, .012), (.012, .03)], br, T @ at(s * .05, 0, -.36, ry=s * 90), sides=12) for s in (-1, 1)]
made.append(('decor_telescope', join(P), dict(glow=glows([(lathe([(.08, .74), (.05, .755), (.002, .762)], pl, T, sides=26), '#7fb6d0', '#d8f0f4')])), dict(size=1.6)))
# ---- cloud beanbag: puffs melted into one, with a moon pillow and stitched stars
cl = cloth('cloud', '#d5d5dc', bump=.004); cl.col = cl.mix(cl.ramp(cl.height_z(), .02, .5), cl.scale(cl.col, .74), cl.col) if False else cl.col
obs = [ball((s[0], s[1], s[2]), pal.black, at(*q), i, seg=20, rough=.02) for i, (q, s) in enumerate((((0, 0, .2), (.62, .56, .22)), ((-.4, .12, .33), (.3, .32, .28)), ((.42, .1, .34), (.3, .33, .3)), ((0, .34, .5), (.38, .25, .38)), ((-.26, .34, .55), (.26, .22, .28)), ((.3, .34, .52), (.27, .22, .3)), ((-.32, -.28, .2), (.27, .25, .2)), ((.3, -.3, .19), (.28, .24, .19)), ((0, -.4, .17), (.26, .2, .17)), ((.0, .36, .78), (.22, .17, .17))))]
def dent(co, nr, g, rr): f = co[:, 2] < .02; co = co.copy(); co[f, 2] = 0; d = np.exp(-((co[:, 0]) ** 2 / .09 + (co[:, 1] + .08) ** 2 / .07)); co[:, 2] -= d * .07 * (co[:, 2] > .2); return co + nr * (np.array([noise.noise(V(p) * 9) for p in co]) * .006)[:, None]
o = fuse(obs, .022, cl.m, smooth=5, shape=dent); reduce(o, 9000); P = [o, cushion((.36, .13, .36), cloth('moonp', '#c99b45').m, at(.12, .12, .5, rx=-24, rz=-12, ry=12), 3, puff=.55, n=9, r=.46)]
bvh = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); gold_ = cloth('goldthread', '#b98a3e', bump=.003).m; blue_ = cloth('bluethread', '#6f7ea6').m; wool = cloth('throw', '#5a6a8c', '#c3a566', stripes=60).m
def lie(p, d): h = bvh.ray_cast(V(p), V(d).normalized()); return (h[0], h[1]) if h[0] else None
def starpatch(p, d, r, mat, seed):                                                              # an appliqued star, sewn on with a thick edge
    q = [(lie(V(p) + M_ @ V((math.cos(a) * w, math.sin(a) * w, 0)), d)) for M_ in [V(d).normalized().to_track_quat('Z', 'Y').to_matrix()] for a, w in [(math.pi / 2 + k * math.pi / 5 + .1 * seed, r if k % 2 == 0 else r * .46) for k in range(10)]]; c = lie(p, d)
    if c is None or any(x is None for x in q): return
    bm = bmesh.new(); top = [bm.verts.new(x[0] + x[1] * .008) for x in q]; mid_ = bm.verts.new(c[0] + c[1] * .014); low = [bm.verts.new(x[0] - x[1] * .01) for x in q]
    for k in range(10): bm.faces.new((top[k], top[(k + 1) % 10], mid_)); bm.faces.new((low[k], low[(k + 1) % 10], top[(k + 1) % 10], top[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(finish(bm, mat, None, seed)); P.append(tube([x[0] + x[1] * .009 for x in q] + [q[0][0] + q[0][1] * .009], .0045, blue_, sides=5))
for i, (p, d, r) in enumerate((((-.42, -1.2, .30), (0, 1, 0), .075), ((.40, -1.2, .26), (0, 1, 0), .055), ((.02, -1.2, .20), (0, 1, 0), .05), ((-1.4, .1, .42), (1, 0, 0), .08), ((1.4, .12, .44), (-1, 0, 0), .07), ((.30, -1.2, .66), (0, 1, 0), .05), ((-.18, -1.2, .86), (0, 1, 0), .045), ((0, 1.4, .6), (0, -1, 0), .11))): starpatch(p, d, r, gold_, i)
th = lambda u, v: lie((.24 + .26 * u - .06 * v, .30 - .78 * v, 1.6), (0, 0, -1)); g_ = [[th(u, v) for v in np.linspace(0, 1, 15)] for u in np.linspace(0, 1, 7)]
if all(all(x for x in w) for w in g_):                                                          # a striped throw over one arm, with a fringe
    bm = bmesh.new(); w = [[bm.verts.new(x[0] + V((0, 0, .012)) + x[1] * .008) for x in y] for y in g_]; [bm.faces.new((w[i][j], w[i + 1][j], w[i + 1][j + 1], w[i][j + 1])) for i in range(6) for j in range(14)]; thicken(bm, .012); P.append(finish(bm, wool, None, 3))
    for i in range(0, 7): e = g_[i][-1]; P += [tube([e[0] + V((dx, 0, .012)), e[0] + V((dx, -.035, .0)), e[0] + V((dx * 1.3, -.05, -.05))], .0045, gold_, sides=4) for dx in (-.012, .012)]
made.append(('decor_beanbag', join(P), {}, dict(size=1.6)))
# ---- ringed planet lamp
P = [lathe([(.24, 0), (.25, .015), (.24, .035), (.1, .055), (.05, .09), (.03, .14)], br, sides=36), lathe([(.12, .05), (.115, .06), (.02, .075)], dk, sides=24), tube([(0, 0, .1), (.0, 0, .7), (.0, .0, 1.4)], [.017, .014, .013], br, sides=12)] + [lathe([(.013, z - .03), (.028, z - .012), (.03, z), (.028, z + .012), (.013, z + .03)], br, sides=16) for z in (.35, .75, 1.15)] + [lathe([(.02, 1.36), (.07, 1.4), (.12, 1.47), (.11, 1.475), (.05, 1.42)], br, sides=26)]
Q = at(0, 0, 1.72, rx=20, ry=12); P += [lathe([(.37, -.004), (.46, -.005), (.462, 0), (.46, .005), (.37, .004), (.368, 0), (.37, -.004)][:6], go, Q, sides=64), lathe([(.485, -.004), (.52, -.004), (.522, 0), (.52, .004), (.485, .004)], go, Q, sides=64)] + [tube([Q @ V((math.cos(a) * .26, math.sin(a) * .26, 0)), Q @ V((math.cos(a) * .5, math.sin(a) * .5, 0))], .006, br, sides=5) for a in (.4, 2.5, 4.6)] + [tube([(0, 0, .5), (.02, .06, .3), (.1, .2, .02), (.14, .4, .008)], .005, pal.black, sides=5)]
for rad, rx_, ry_, m_, an in ((.60, 62, 10, '#a8cfe0', .7), (.68, 80, -38, '#d8a0b8', 3.9)):                                   # two thin orbits with a small world on each
    O_ = at(0, 0, 1.72, rx=rx_, ry=ry_); P += [ring(rad, .0055, br, O_, n=64, sides=6), ball((.034,) * 3, plain('moon' + str(rx_), m_) if False else pal.teal if rx_ == 62 else pal.brass, O_ @ at(math.cos(an) * rad, math.sin(an) * rad, 0), seg=14), lathe([(.045, -.003), (.062, -.002), (.062, .002), (.045, .003)], go, O_ @ at(math.cos(an) * rad, math.sin(an) * rad, 0, rx=20), sides=22)]
P += [ball((.03, .03, .02), br, at(math.cos(a) * .22, math.sin(a) * .22, .008), seg=10) for a in (.5, 2.6, 4.7)] + [tube([(0, -.05, 1.44), (0, -.09, 1.36), (0, -.095, 1.12)], .0035, br, sides=4), lathe([(.004, 1.12), (.014, 1.09), (.016, 1.07), (.005, 1.05)], ho, at(0, -.095, 0), sides=10)]
P += [tube([(.0, .0, 1.15), (.12, -.05, 1.2), (.26, -.12, 1.28), (.31, -.15, 1.4)], .007, br, sides=6), lathe([(.012, 1.39), (.035, 1.41), (.04, 1.43)], br, at(.31, -.15, 0), sides=14)]
sph = ball((.27, .27, .27), pl, None, seg=34); me = sph.data; col = [(ball((.27, .27, .27), pl, at(0, 0, 1.72), seg=30), '#e58a3c', '#ffd58e')]; bpy.data.objects.remove(sph)
for z, w in ((.1, .018), (-.02, .03), (-.13, .016), (.18, .01)): r = math.sqrt(.2722 ** 2 - z * z); col.append((lathe([(math.sqrt(.2722 ** 2 - (z + d) ** 2), z + d) for d in (-w, -w / 2, 0, w / 2, w)] + [(r * .9, z + w)], pl, at(0, 0, 1.72, rx=20, ry=12), sides=40), '#c9682c' if w > .015 else '#ffe9b8'))
col.append((ball((.05, .05, .05), pl, at(.31, -.15, 1.47), seg=16), '#a8cfe0', '#eefaff')); made.append(('decor_planetlamp', join(P), dict(glow=glows(col)), dict(size=1.8)))
# ---- crystal bonsai in a glazed tray
P = [slab((.72, .46, .2), pal.teal, at(0, 0, .15), seed=20, cuts=(3, 2, 1), edge=.03, rough=.003), slab((.78, .52, .035), pal.teal, at(0, 0, .255), seed=21, cuts=(3, 2, 0), edge=.014, rough=.002), slab((.68, .42, .03), pal.soil, at(0, 0, .272), seed=22, cuts=(8, 6, 0), edge=.005, rough=.012)] + [slab((.1, .08, .06), pal.teal, at(x, y, .03), seed=23, cuts=(0, 0, 0), edge=.014) for x in (-.27, .27) for y in (-.16, .16)]
mo = stone('mossy', '#4e6a34', '#33481f', '#7d9450', mossy=False, bump=.02).m; P += [ball((s, s * .8, s * .35), mo, at(x, y, .28), i, seg=14, rough=.008) for i, (x, y, s) in enumerate(((-.12, .05, .16), (.2, -.08, .12), (.02, -.12, .1), (.26, .1, .08), (-.27, -.1, .08)))] + [ball((.06, .045, .05), pal.stone, at(-.22, .02, .31), 9, seg=12, rough=.012), ball((.035, .03, .03), pal.stone, at(.1, -.15, .29), 10, seg=10, rough=.008)]
S = []; tr = [(-.02, 0, .24), (-.06, 0, .36), (.03, .01, .47), (.12, 0, .56), (.08, -.01, .68), (.0, 0, .78), (.03, 0, .9)]; br_ = [tube(tr, [.075, .055, .05, .043, .036, .028, .014], pal.bark, spine=S, sides=12, rough=.006)]; G = []
tips = [((-.31, .02, .62), .56), ((.38, -.03, .7), .56), ((-.24, -.05, .9), .74), ((.27, .06, .96), .72), ((.03, 0, 1.06), .88)]
for i, (t, z0) in enumerate(tips): a = V(min(tr, key=lambda q: abs(q[2] - z0 + .04))); b = V(t); m = a.lerp(b, .5) + V((0, 0, .05)); br_.append(tube([a, m, b], [.03, .021, .012], pal.bark, seed=i, spine=S, sides=8, rough=.004))
for k in range(6): a = k * 1.05; br_.append(tube([(-.03, 0, .32), (-.03 + math.cos(a) * .09, math.sin(a) * .08, .285), (-.03 + math.cos(a) * .18, math.sin(a) * .13, .25)], [.035, .024, .01], pal.bark, seed=k, spine=S, sides=7))
P.append(fuse(br_, .011, pal.bark, spine=S, smooth=2))
CR = [crystalpaint('teal', '#1f6f80', '#4fb0be', '#c8fbff').m, crystalpaint('violet', '#4a3790', '#8668cc', '#e0ccff').m, crystalpaint('rose', '#7a2f62', '#c85f98', '#ffd6ea').m]
def gem(M, L, r, c1, c2):
    """a cut crystal with a spark of light in its root"""
    k = [c[0] for c in cols].index(c1); P.append(spire(L, r * 1.15, CR[k], M, R.randrange(9999), broken=False, bevel=True)); return (ball((r * .42, r * .42, L * .10), pl, M @ at(0, 0, L * 1.02), seg=6), c1, c2)
cols = (('#3f9fb0', '#c8fbff'), ('#7a5cc4', '#e0ccff'), ('#c4568e', '#ffd0e6'))
for i, (t, _) in enumerate(tips):
    n = 11 if i != 4 else 14
    for k in range(n):
        a = k * 2.4; e = .1 + 1.35 * (k + .5) / n; d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e) * .8, math.sin(e))); q = V(t) + V((d.x * .075, d.y * .06, d.z * .02 - .02)); G.append(gem(Matrix.Translation(q) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ at(rz=k * 40), R.uniform(.1, .19), R.uniform(.02, .034), *cols[(i + (k % 5 == 0)) % 3]))
G += [gem(at(x, y, .28, rx=a, ry=b), L, .018, *cols[c]) for x, y, a, b, L, c in ((.26, -.14, 10, 14, .1, 1), (.29, -.1, -12, 24, .07, 1), (-.28, .12, -8, -14, .09, 0))]; made.append(('decor_bonsai', join(P), dict(glow=glows(G)), dict(size=1.2)))
# ---- model rocket on its launch stand
P = []; cream = Paint('enamel'); z = cream.n('SeparateXYZ'); g = cream.n('NewGeometry'); cream.put(z.inputs[0], g.outputs['Position']); Z = z.outputs['Z']; X = cream.math('SUBTRACT', z.outputs['X'], 80); an = cream.math('ARCTAN2', z.outputs['Y'], X)
chk = cream.math('GREATER_THAN', cream.math('MULTIPLY', cream.math('SINE', cream.math('MULTIPLY', an, 4)), cream.math('SINE', cream.math('MULTIPLY', Z, 26))), 0.0); inb = cream.math('MULTIPLY', cream.math('GREATER_THAN', Z, .62), cream.math('LESS_THAN', Z, .86)); c = cream.mix(cream.math('MULTIPLY', chk, inb), lin('#d9d0ba'), lin('#33363f')); stp = cream.math('MULTIPLY', cream.math('GREATER_THAN', Z, 1.36), cream.math('LESS_THAN', Z, 1.42)); c = cream.mix(stp, c, lin('#a5402f')); c = cream.scale(c, cream.math('MULTIPLY_ADD', cream.noise(3), .4, .78)); c = cream.mix(cream.math('MULTIPLY', cream.ramp(cream.noise(8, (1, 1, .15), 5, off=4), .58, .7), .3), c, lin('#7a6a55')); cream.col = cream.mix(cream.math('MULTIPLY', cream.edges(.008), .4), c, lin('#8d8a84')); cream.rough = .32; cream = cream.m
red = Paint('redenamel'); red.col = red.mix(red.math('MULTIPLY', red.edges(.008), .55), red.scale(lin('#a5402f'), red.math('MULTIPLY_ADD', red.noise(4), .5, .75)), lin('#cfa08a')); red.rough = .3; red = red.m
P += [lathe([(.13, .3), (.165, .36), (.19, .5), (.2, .75), (.195, 1.05), (.175, 1.3), (.14, 1.5)], cream, sides=40), lathe([(.142, 1.5), (.143, 1.515), (.11, 1.64), (.065, 1.76), (.02, 1.84), (.008, 1.86)], red, sides=36), tube([(0, 0, 1.85), (0, 0, 1.98)], [.007, .003], br, sides=6), ball((.012,) * 3, br, at(0, 0, 1.985), seg=8)]
P += [ring(r + .002, .006, br, at(0, 0, z), n=44) for r, z in ((.166, .36), (.2, .62), (.199, .87), (.176, 1.29), (.143, 1.5))] + [lathe([(.075, .3), (.06, .27), (.07, .23), (.1, .17), (.093, .17), (.055, .24), (.03, .29)], pal.iron, sides=26)]
for z0, r in ((1.14, .19), (.96, .197)): P += [ring(.045, .009, br, at(0, -r - .002, z0, rx=90), n=22, sides=7)]
G = [(lathe([(.042, 0), (.03, .008), (.001, .011)], pl, at(0, -r + .0, z0, rx=90), sides=18), '#e8a24c', '#ffe6a8') for z0, r in ((1.14, .19), (.96, .197))]
for k in range(4):
    M = at(rz=45 + 90 * k); bm = bmesh.new(); pr = [(.17, .7), (.24, .6), (.33, .42), (.36, .2), (.37, .13), (.335, .12), (.3, .24), (.24, .33), (.15, .38)]; A = [bm.verts.new((x, -.012, z)) for x, z in pr]; B = [bm.verts.new((x, .012, z)) for x, z in pr]; m = len(pr)
    for j in range(m): bm.faces.new((A[j], A[(j + 1) % m], B[(j + 1) % m], B[j]))
    fa, fb = bm.faces.new(A), bm.faces.new(B[::-1]); bmesh.ops.triangulate(bm, faces=[fa, fb]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .8], offset=.005, segments=1, affect='EDGES'); P.append(finish(bm, red, M, 50 + k, smooth=False)); P.append(lathe([(.028, .1), (.03, .12), (.012, .135)], br, M @ at(.352, 0, 0), sides=12))
    for j in range(7): P.append(ball((.0045,) * 3, br, M @ at(.19, 0, .5) @ at(rz=0) @ at(.004, .014, j * .03 - .09), seg=6))
P += [lathe([(.46, 0), (.47, .02), (.46, .07), (.43, .08), (.42, .1)], dk, sides=44), lathe([(.42, .085), (.415, .102), (.001, .103)], pal.iron, sides=36), slab((.3, .02, .055), br, at(0, -.462, .042), cuts=(2, 0, 0), edge=.006, grain='x')]
gx = -.34                                                                                       # lattice tower with two arms
for sx in (-1, 1):
    for sy in (-1, 1): P.append(tube([(gx + sx * .055, .12 + sy * .055, .1), (gx + sx * .04, .12 + sy * .04, 1.62)], .008, red, sides=5))
for k in range(10):
    z = .14 + k * .15; w = .055 - .0015 * k * 1.0
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): P.append(tube([(gx + a[0] * w, .12 + a[1] * w, z), (gx + b[0] * w, .12 + b[1] * w, z + .148)], .0045, red, sides=4)); P.append(tube([(gx + a[0] * w, .12 + a[1] * w, z), (gx + b[0] * w, .12 + b[1] * w, z)], .0045, red, sides=4))
for z in (.92, 1.4): P += [slab((.2, .05, .018), br, at(gx + .13, .09, z), cuts=(1, 0, 0), edge=.004, grain='x'), tube([(gx + .02, .1, z + .14), (gx + .2, .08, z + .015)], .004, br, sides=4)]
P += [slab((.13, .13, .02), dk, at(gx, .12, 1.63), cuts=(0, 0, 0), edge=.004), tube([(.12, .1, .1), (.2, .24, .14), (.05, .3, .11), (-.2, .28, .11)], .009, pal.black, sides=6)]; G.append((ball((.014,) * 3, pl, at(gx, .12, 1.66), seg=8), '#ffb24a')); made.append(('decor_rocket', join(P), dict(glow=glows(G)), dict(size=2)))
# ---- starfruit tree in a banded tub
P = []; n = 16
for k in range(n): a = k / n * math.tau; P.append(slab((.158, .028, .46), ok, at(math.cos(a) * .37, math.sin(a) * .37, .25, rz=math.degrees(a) + 90) @ at(rx=-6), seed=60 + k, cuts=(0, 0, 2), edge=.007, rough=.003))
P += [lathe([(r, z), (r + .01, z + .003), (r + .014, z + .04), (r + .004, z + .045)], fe, sides=36) for r, z in ((.366, .1), (.4, .36))] + [lathe([(.37, .4), (.25, .43), (.001, .45)], pal.soil, None, 3, sides=22, rough=.02)]
S = []; tk = [(0, 0, .36), (.03, .01, .62), (-.03, .02, .85), (.02, -.01, 1.1), (0, 0, 1.4), (.02, .01, 1.7)]; bo = [tube(tk, [.075, .055, .05, .043, .032, .016], pal.bark, spine=S, sides=12, rough=.006)]; ends = []
for i in range(9):
    a = i * 2.4 + .3; z0 = .95 + .085 * i; L = .52 - .025 * i; p0 = V((0, 0, z0)); d = V((math.cos(a), math.sin(a), .55)).normalized(); e = p0 + d * L + V((0, 0, .06)); bo.append(tube([p0, p0 + d * L * .5, e], [.027, .019, .009], pal.bark, seed=i, spine=S, sides=7, rough=.003)); ends += [(p0 + d * L * .55, .19), (e, .24)]
ends.append((V((.02, .01, 1.78)), .24)); P.append(fuse(bo, .013, pal.bark, spine=S, smooth=2)); cards = []; mid = V((0, 0, 1.4))
for q, r in ends:
    for k in range(7):
        d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.2, .8))).normalized(); c = q + d * r * R.uniform(.2, .75); o = (c - mid); lum = .62 + .34 * min(1, max(0, (c.z - .9) / 1.0)) + R.uniform(-.06, .06); cards.append((c, d + V((R.uniform(-.4, .4), R.uniform(-.4, .4), .3)), V((R.uniform(-1, 1), R.uniform(-1, 1), 1)), R.uniform(.26, .36), R.randrange(4), o.normalized() + V((0, 0, .4)), (lum * .92, lum, lum * .8)))
G = []; peel = Paint('peel'); peel.col = peel.scale(peel.mix(peel.math('MULTIPLY', peel.edges(.02), .9), peel.mix(peel.ramp(peel.noise(9, detail=5), .35, .7), lin('#e0a234'), lin('#f0c858')), lin('#a8b04a')), peel.math('MULTIPLY_ADD', peel.noise(40), .4, .82)); peel.rough = .28; peel = peel.m
def star(q, s, tilt):
    """a starfruit: five soft ribs, hanging from its stalk"""
    n_ = 40; pr = [(0, 0), (.45, .06), (.85, .25), (1, .5), (.85, .78), (.45, .95), (0.02, 1)]; bm = bmesh.new(); rows = []
    for r, z in pr: rows.append([bm.verts.new((math.cos(a) * r * s * (.40 + .60 * abs(math.cos(a * 2.5)) ** 2.6), math.sin(a) * r * s * (.40 + .60 * abs(math.cos(a * 2.5)) ** 2.6), -z * s * 2.1)) for a in [k / n_ * math.tau for k in range(n_)]])
    for a, b in zip(rows, rows[1:]):
        for k in range(n_): bm.faces.new((a[k], a[(k + 1) % n_], b[(k + 1) % n_], b[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, peel, at(*q, rx=tilt[0], ry=tilt[1], rz=tilt[2]))
for i, (q, r) in enumerate(ends):
    if i % 2 == 0 and i < 18 or i in (3, 9, 13):
        o = V((q.x, q.y, 0)).normalized() * .17; p = q + o + V((0, 0, -.12)); P.append(star(p, .074 + .014 * (i % 3), (R.uniform(-10, 10), R.uniform(-10, 10), i * 31))); P.append(tube([q, p + V((0, 0, .06)), p], .0045, pal.bark, sides=5))
lf = leafcards(cards); made.append(('decor_startree', join(P), dict(leaf0=lf, leaf1=lf, leaf2=leafcards(cards[::2])), dict(size=2)))
if os.environ.get('ART_LOOK'):
    from shipyard import Yard
    for i, q in enumerate(made): q[1].data.transform(Matrix.Translation(((i % 3) * 1.7, 0, -(i // 3) * 2.2)))
    Y = Yard.__new__(Yard); Y.G, Y.name, Y.glass = [], 'small', bpy.data.materials.new('gl'); sc = bpy.context.scene; sc.world.use_nodes = True; Y.look(join([q[1] for q in made]), os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'shop_small', 2048, aodist=.2, lods=(.4, .12))
