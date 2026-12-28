"""The Copper Acorn: a nut of steam-bent staves under a cap of hammered copper scales. Somebody built it in a barn and has mended it ever since.
Forward is +Y, the feet stand at z = -1.95. Slots (hull, hull2, trim, accent, dark) are the colours a paint job may change."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from shipyard import *
S = Yard('ship_acorn', 17, hull='#b5a88c', hull2='#ab5c36', trim='#8f6c30', accent='#285650', dark='#3d3638'); S.tags['mask'] = ''; R = S.R; P = S.P; G = []; GL = []
cream = wood('cream', '#8a6d4c', '#4c3826', '#b2946c', paint='#b5a88c', worn=.24).m; bare = wood('bare', '#8d6f4d', '#50392a', '#b89a70').m; fresh = wood('fresh', '#b48f5e', '#83623e', '#d6b98a').m
copper = iron('copper', '#ab5c36', '#eaa878', '#4c8272', rusty=.28, metal=.8, bump=.007).m; brass = iron('brass', '#8f6c30', '#d9b26c', '#5f5a34', rusty=.2, metal=.85).m
teal = wood('teal', '#8a6d4c', '#4c3826', '#b2946c', paint='#285650', worn=.5).m; dark = iron('dark', '#3d3638', '#9a8f88', '#6e4128', rusty=.35).m; canvas = cloth('canvas', '#b3a27c').m; leather = wood('leather', '#6f452b', '#3c2417', '#9a6a45', bump=.003).m; rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004).m; rubber = flat('rubber', '#2a2627', .85).m
glass = S.glass; S.fit(brass, dark, leather, bare, rope, rubber, copper)
def add(o, slot='lod0', part=None): return S.add(o, '' if slot == 'lod0' else slot, part)
def prof(pts):
    ys = [p[0] for p in pts]; rs = [p[1] for p in pts]; return lambda y: float(np.interp(y, ys, rs))
def smoothp(pts):
    y = np.array([p[0] for p in pts]); r = np.array([p[1] for p in pts]); yy = np.linspace(y[0], y[-1], 60); rr = np.interp(yy, y, r)
    for _ in range(18): rr[1:-1] = (rr[:-2] + rr[2:] + 2 * rr[1:-1]) / 4
    return prof(list(zip(yy, rr)))
nut = smoothp([(-.5, 1.52), (.25, 1.56), (.85, 1.42), (1.35, 1.14), (1.8, .78), (2.15, .44), (2.4, .2), (2.5, .12)]); cap = smoothp([(-2.2, .34), (-2.02, .72), (-1.75, 1.1), (-1.35, 1.44), (-.9, 1.67), (-.45, 1.76), (-.2, 1.74)])
def on(f, y, a, out=0.):                                                              # a place on the hull and which way it faces; a = 0 is up, toward +x
    r = f(y); d = (f(y + .02) - f(y - .02)) / .04; n = Vector((sin(a), -d, cos(a))).normalized(); p = Vector((sin(a) * r, y, cos(a) * r)) + n * out; u = Vector((cos(a), 0, -sin(a))); return p, n, u
def frame(p, n, up):                                                                   # matrix whose x runs along `up`-cross, z along `up`, -y looks out
    y = -n; z = (up - n * up.dot(n)).normalized(); x = y.cross(z); return Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1)))
N = 18
for k in range(N):                                                                     # staves
    a0, a1 = (k + .03) / N * tau, (k + .97) / N * tau; off = R.uniform(-.008, .012); bm = bmesh.new(); rows = []; ys = np.linspace(-.42, 2.42, 15)
    for y in ys:
        row = []
        for i in range(5):
            a = a0 + (a1 - a0) * i / 4; e = -.02 if i in (0, 4) else 0; row.append(bm.verts.new((sin(a) * (nut(y) + off + e), y + (R.uniform(-.004, .004)), cos(a) * (nut(y) + off + e))))
        for a in (a1, a0): row.append(bm.verts.new((sin(a) * (nut(y) - .05), y, cos(a) * (nut(y) - .05))))
        rows.append(row)
    for u, v in zip(rows, rows[1:]):
        for i in range(7): bm.faces.new((u[i], v[i], v[(i + 1) % 7], u[(i + 1) % 7]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = finish(bm, fresh if k == 5 else cream, None, 10 + k); g = o.data.attributes['gco'].data
    co = np.array([v.co[:] for v in o.data.vertices]); j = R.uniform(-30, 30); g.foreach_set('vector', np.stack([co[:, 0] + j, co[:, 2] + j, co[:, 1] + j], 1).ravel()); add(o, 'lod0' if k == 5 else 'hull')
add(lathe([(nut(y) - .06, y) for y in np.linspace(-.4, 2.4, 12)], dark, at(rx=-90) @ Matrix.Scale(1, 4), sides=18))
for y0, w in ((.42, .1), (1.48, .08)):                                                 # hoops with a buckle
    add(lathe([(nut(y0 - w / 2) - .01, y0 - w / 2), (nut(y0 - w / 2) + .022, y0 - w / 2), (nut(y0 + w / 2) + .022, y0 + w / 2), (nut(y0 + w / 2) - .01, y0 + w / 2)], brass, at(rx=-90), sides=44, rough=.004), 'trim')
    for k in range(12): p, n, u = on(nut, y0, k / 12 * tau + .13, .024); add(ball((.022, .022, .022), brass, Matrix.Translation(p), seg=8), 'trim')
y = -2.0; row = 0                                                                       # copper scales, each beaten by hand, laid like an acorn's cup
while y < -.22:
    n_ = max(8, int(cap(y) * tau / .43)); h = .46
    for k in range(n_):
        a = (k + .5 * (row % 2)) / n_ * tau + R.uniform(-.02, .02); w = cap(y) * tau / n_ * 1.12; p, nn, u = on(cap, y, a, .03); bm = bmesh.new(); g = []
        for i in range(6):                                                              # a rounded scale: wide at the back, a soft point in front
            t = i / 5; ww = w / 2 * math.sqrt(max(0, 1 - max(0, (t - .45) / .58) ** 2)); r_ = []
            for q in range(5): s = q / 4 * 2 - 1; r_.append(bm.verts.new((s * ww, -.05 * (1 - s * s) - .022 * t + R.uniform(-.004, .004), t * h - .1)))
            g.append(r_)
        for i in range(5):
            for q in range(4): bm.faces.new((g[i][q], g[i][q + 1], g[i + 1][q + 1], g[i + 1][q]))
        ex = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces)); 
        for v in [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.y += .028
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        tz = Vector((0, 1, 0)); M = frame(p, nn, tz) @ at(rx=4 + R.uniform(-2, 2), ry=R.uniform(-3, 3)); add(finish(bm, copper, M, 100 + row * 40 + k), 'hull2')
    y += .255; row += 1
add(lathe([(cap(y) - .05, y) for y in np.linspace(-2.15, -.2, 10)], dark, at(rx=-90), sides=26))
add(lathe([(1.5, -.34), (1.8, -.36), (1.86, -.3), (1.86, -.18), (1.8, -.12), (1.5, -.1)], brass, at(rx=-90), sides=52, rough=.006), 'trim')       # the great ring
for k in range(16): a = k / 16 * tau + .1; add(ball((.035, .035, .035), brass, at(sin(a) * 1.86, -.24, cos(a) * 1.86), seg=9), 'trim')
add(lathe([(.3, -2.1), (.36, -2.2), (.3, -2.28), (.27, -2.36), (.36, -2.52), (.47, -2.68), (.5, -2.72), (.46, -2.72), (.3, -2.5), (.1, -2.42)][::-1], dark, at(rx=-90), sides=22, rough=.004), 'dark', S.part('nozzle', (0, -2.15, 0))); G.append(lathe([(.30, -2.53), (.2, -2.47), (.02, -2.44)], glass, at(rx=-90), sides=16))   # the stem is the engine bell
for k in range(5): a = k / 5 * tau + .4; add(tube([(sin(a) * .62, -1.98, cos(a) * .62), (sin(a) * .55, -2.22, cos(a) * .55), (sin(a) * .33, -2.4, cos(a) * .33)], .035, copper, seed=k, sides=7), 'hull2')
# cockpit: brass ribs, glass, a seat with a worn head-rest, a board of dials, a lamp on a stalk
C = Vector((0, .72, .98)); rx, ry, rz = .74, .95, .82
def dome(a, b): return C + Vector((cos(a) * cos(b) * rx, sin(a) * cos(b) * ry, sin(b) * rz))
add(tube([dome(k / 28 * tau, .33) for k in range(29)], .045, brass, seed=1, sides=8), 'trim'); add(tube([dome(k / 28 * tau, .30) + Vector((0, 0, -.05)) for k in range(29)], .06, leather, seed=2, sides=8, rough=.006))
for a in (0.55, 1.57, 2.59, 4.0, 5.42): add(tube([dome(a, .33 + (1.45 - .33) * t / 8) for t in range(9)], .02, brass, sides=6), 'trim')
add(tube([dome(k / 20 * tau, 1.05) for k in range(21)], .02, brass, sides=6), 'trim'); add(ball((.07, .08, .05), brass, Matrix.Translation(dome(0, 1.57)), seg=12), 'trim')
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=1); [setattr(v, 'co', Vector((v.co.x * rx * .985, v.co.y * ry * .985, v.co.z * rz * .985)) + C) for v in bm.verts]; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < C.z + .22], context='VERTS'); GL.append(finish(bm, glass))
add(slab((.46, .13, .62), leather, at(0, .32, 1.36, rx=-10), seed=3, cuts=(3, 1, 3), edge=.05, rough=.01, segs=3)); add(slab((.3, .12, .2), leather, at(0, .3, 1.72, rx=-8), seed=4, cuts=(2, 1, 1), edge=.05, rough=.008, segs=3))
add(slab((.8, .1, .3), bare, at(0, 1.24, 1.3, rx=-28), seed=5, cuts=(3, 0, 1), edge=.03, grain='x'))
for x, r_ in ((-.24, .07), (0, .095), (.24, .07)): M = at(x, 1.2, 1.33, rx=-28) @ at(0, -.05, .01, rx=90); add(lathe([(r_ + .015, 0), (r_ + .015, .025), (r_, .03), (r_, .012)], brass, M, sides=14), 'trim'); G.append(lathe([(r_, .012), (r_, .016), (.01, .017)], glass, M, sides=14))
add(tube([(.13, .95, 1.12), (.12, .9, 1.4), (.12, .86, 1.5)], [.016, .014, .03], dark, sides=7)); add(tube([(-.36, 1.1, 1.3), (-.4, 1.02, 1.52), (-.32, .95, 1.6)], .009, brass, sides=5), 'trim'); G.append(ball((.04, .04, .05), glass, at(-.31, .94, 1.575), seg=9))
# round hatch on the port side, hinges, a wheel, two rungs and a rope ladder
p, n, u = on(nut, .18, -1.75, .015); M = frame(p, n, Vector((0, 0, 1))) @ at(rx=90); add(lathe([(.5, -.03), (.5, .03), (.44, .045), (.43, .02)], brass, M, sides=28, rough=.003), 'trim'); add(lathe([(.42, 0), (.42, .03), (.38, .045), (.05, .06)], teal, M, sides=26, rough=.004), 'accent')
add(tube([M @ Vector((cos(a) * .15, sin(a) * .15, .11)) for a in [j / 16 * tau for j in range(17)]], .016, brass, sides=6), 'trim')
for k in range(3): a = k * tau / 3; add(tube([M @ Vector((0, 0, .1)), M @ Vector((cos(a) * .15, sin(a) * .15, .11))], .011, brass, sides=5), 'trim')
add(tube([M @ Vector((0, 0, .03)), M @ Vector((0, 0, .12))], .03, brass, sides=8), 'trim'); G.append(lathe([(.09, .055), (.09, .062), (.01, .063)], glass, M @ at(0, .25, 0), sides=12)); add(tube([M @ Vector((cos(a) * .1, .25 + sin(a) * .1, .056)) for a in [j / 12 * tau for j in range(13)]], .015, brass, sides=5), 'trim')
for s in (-1, 1): add(slab((.2, .1, .05), dark, M @ at(-.48, s * .2, .04), seed=6, cuts=(1, 0, 0), edge=.012), 'dark'); add(tube([p + Vector((.02, s * .17 + .02, -.52)), p + Vector((.05, s * .17, -.95)), p + Vector((.03, s * .18, -1.42))], .014, rope, seed=s, sides=5))
for z in (-.66, -.92, -1.18, -1.4): q = p + Vector((.035, 0, z)); add(tube([q + Vector((0, -.21, R.uniform(-.015, .015))), q + Vector((0, .21, 0))], .022, bare, sides=7))
for k, a in enumerate((90, 212, 328)):                                                 # three sprung legs with scuffed feet
    a = math.radians(a); d = Vector((cos(a), sin(a), 0)); S.leg(k, d * .80 + Vector((0, -.1, -1.22)), d * 1.36 + Vector((0, -.1, -1.30)), d * 1.62 + Vector((0, -.1, -1.88)), fold=(26, -122))
def leaf(M, L, seed, part):                                                                  # fins cut like oak leaves: a wooden rib with canvas-thin painted board
    out = []; m = 26; S.part(part, M @ Vector((0, 0, 0)))
    for i in range(m + 1): t = i / m; out.append((t * L, (.12 + .26 * math.sin(math.pi * min(1, t * .95 + .05)) ** .8) * L * (.86 + .24 * math.sin(t * 19 + seed))))
    ring = [(x, w) for x, w in out] + [(x, -w * .92) for x, w in out[::-1]]; bm = bmesh.new(); top = [bm.verts.new((x, w, .016 - .05 * abs(w))) for x, w in ring]; bot = [bm.verts.new((x, w, -.016 - .05 * abs(w))) for x, w in ring]; nn = len(ring)
    for i in range(m): bm.faces.new((top[i], top[i + 1], top[nn - 2 - i], top[nn - 1 - i])); bm.faces.new((bot[nn - 1 - i], bot[nn - 2 - i], bot[i + 1], bot[i]))
    for i in range(nn): bm.faces.new((top[i], bot[i], bot[(i + 1) % nn], top[(i + 1) % nn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = finish(bm, teal, M, seed, smooth=False, grain='x'); add(o, 'accent', part); add(tube([M @ Vector((x, 0, .02 - .0 * x)) for x in np.linspace(-.12, L * .97, 8)], [.05, .045, .04, .035, .03, .025, .018, .01], bare, seed=seed, sides=7), '', part)
    for i in range(1, 6): x = i * L / 6.5; w = .2 * L; [add(tube([M @ Vector((x, 0, .025)), M @ Vector((x + .13 * L, s * w * .8, .005))], [.016, .007], bare, sides=5), '', part) for s in (-1, 1)]
for s in (-1, 1): d = Vector((s * .86, -.5, -.08)).normalized(); x = d; y = Vector((.5 * s, .86, 0)) * -s; y = (y - x * y.dot(x)).normalized(); z = x.cross(y); M = Matrix(((x.x, y.x, z.x, s * 1.42), (x.y, y.y, z.y, -1.15), (x.z, y.z, z.z, .02), (0, 0, 0, 1))); leaf(M, 1.42, 2 + s, 'flapL' if s < 0 else 'flapR')
x = Vector((0, -.62, .78)).normalized(); y = Vector((0, .78, .62)); z = x.cross(y); leaf(Matrix(((x.x, y.x, z.x, 0), (x.y, y.y, z.y, -1.2), (x.z, y.z, z.z, 1.38), (0, 0, 0, 1))), 1.1, 5, 'rudder')
# luggage: a bedroll in canvas under leather straps, a net of tools, a patch with nails, pipes, a bent whip aerial, a little dish
p, n, u = on(nut, .3, 1.35, .17); add(tube([p + Vector((.02 * sin(t * 3), t, .015 * sin(t * 5))) for t in np.linspace(-.52, .52, 9)], [.15, .2, .205, .195, .205, .2, .205, .2, .15], canvas, seed=3, sides=14, rough=.016))
for t in (-.3, .28): add(tube([p + Vector((cos(a) * .215, t, sin(a) * .215)) for a in [j / 18 * tau for j in range(19)]], .017, leather, sides=5, square=.4)); add(slab((.05, .06, .07), brass, Matrix.Translation(p + Vector((.21, t, .03))), cuts=(0, 0, 0), edge=.01), 'trim')
p, n, u = on(nut, .95, 1.9, .012); add(slab((.44, .022, .36), copper, frame(p, n, Vector((0, 1, .2))), seed=9, cuts=(3, 0, 3), edge=.006, rough=.008), 'hull2')
for dx in (-.18, 0, .18):
    for dz in (-.14, .14): add(ball((.013, .013, .013), brass, frame(p, n, Vector((0, 1, .2))) @ at(dx, -.018, dz), seg=6), 'trim')
for k, a in enumerate((2.55, 2.75, 2.95)): add(tube([on(nut, .85 - .1 * k, a, .05)[0], on(nut, .2, a, .06)[0], Vector((sin(a) * 1.9, -.24, cos(a) * 1.9)), on(cap, -.9, a, .1)[0], on(cap, -1.6, a, .1)[0]], .032, copper, seed=k, sides=7), 'hull2')
q = on(cap, -.75, .62, .02)[0]; S.aerial(q, ((0, 0, 0), (.12, -.05, .5), (.2, -.2, 1.0), (.12, -.42, 1.42)), .022)
q = on(cap, -.7, -.7, .02)[0]; add(tube([q, q + Vector((-.1, .03, .3))], .026, dark, sides=7), 'dark'); add(lathe([(.02, 0), (.12, .035), (.2, .1), (.205, .11), (.11, .055), (.02, .025)], copper, Matrix.Translation(q + Vector((-.11, .05, .33))) @ at(rx=-48, ry=-24), sides=18, rough=.006), 'hull2')
add(lathe([(.2, 2.3), (.26, 2.34), (.27, 2.42), (.2, 2.5), (.15, 2.52), (.14, 2.45)], brass, at(rx=-90), sides=20), 'trim'); G.append(lathe([(.145, 2.47), (.12, 2.515), (.01, 2.53)], glass, at(rx=-90), sides=16))                # nose lamp
for a in (1.05, 5.1, 2.2):                                                              # portholes
    p, n, u = on(nut, 1.0, a, .01); M = frame(p, n, Vector((0, 1, 0))) @ at(rx=90); add(lathe([(.17, -.02), (.17, .03), (.125, .04), (.12, .015)], brass, M, sides=18), 'trim'); G.append(lathe([(.122, .015), (.1, .022), (.01, .026)], glass, M, sides=14))
for g in G: S.shine(g, (1.0, .55, .25) if min(v.co.y for v in g.data.vertices) < -2.4 else WARM)
for g in GL: S.pane(g)
S.launch(aodist=.35)
