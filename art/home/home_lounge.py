"""The seats by the fire: a deep sofa with a thrown blanket, a wing chair, a log-slice coffee table with mugs, books and a map, a floor lamp, a footstool, and the cat asleep.
Fronts face -Y."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from inside import *
reset(); made = []; R = random.Random(3)
sage = cloth('sage', '#66785c', bump=.0025).m; sage2 = cloth('sage2', '#58694f', bump=.0025).m; cord = cloth('cord', '#46543f').m; rust = cloth('rust', '#a2583c', bump=.0025).m; rust2 = cloth('rust2', '#8c4932', bump=.0025).m; cord2 = cloth('cord2', '#6c3626').m
must = cloth('mustard', '#c0913f', '#8c5a30', stripes=60).m; rose = cloth('rose', '#a45a56').m; cream = cloth('creamcl', '#cdbf9f').m; kn = cloth('knit', '#9c4436', '#d8c7a2', bump=.006, stripes=24).m
P = []; W = 3.2                                                                                  # sofa
P.append(cushion((W - .3, .92, .3), sage2, at(0, .04, .3), 1, puff=.04, n=9, r=.25)); P.append(slab((W - .36, .06, .1), pal.oak, at(0, -.42, .17), seed=3, cuts=(6, 0, 0), edge=.012, grain='x'))
for i in range(3):
    x = (-1 + i) * .9; P.append(cushion((.9, .86, .23), sage, at(x, -.06, .54, rz=R.uniform(-1, 1)), 4 + i, puff=.16, n=11, r=.42, sag=.02)); P.append(piping((.9, .86, .23), cord, at(x, -.06, .575), .0, .0085, r=.42))
    P.append(cushion((.88, .28, .62), sage, at(x, .32, .92, rx=-13, rz=R.uniform(-2, 2)), 8 + i, puff=.2, n=10, r=.42)); 
P.append(cushion((W - .1, .24, .84), sage2, at(0, .47, .6, rx=-8), 12, puff=.05, n=11, r=.45))
for s in (-1, 1): P.append(cushion((.34, 1.02, .5), sage2, at(s * 1.51, .02, .38), 14 + s, puff=.05, n=9, r=.3)); P.append(tube([(s * 1.51, -.5, .64), (s * 1.51, 0, .655), (s * 1.51, .46, .68)], [.165, .17, .16], sage, None, 17 + s, sides=16, rough=.006)); P.append(ring(.15, .008, cord, at(s * 1.51, -.505, .64, rx=90), n=20)); P.append(ball((.02, .012, .02), cord, at(s * 1.51, -.51, .64), seg=8))
for x in (-1.45, 1.45):
    for y in (-.4, .4): P.append(leg(x, y, .15, pal.oak, r=.035))
for x, z, m, a in ((-1.08, .84, must, 13), (1.06, .83, rose, -16), (.62, .8, cream, 8)): P.append(cushion((.48, .16, .46), m, at(x, .02, z, rx=-22, rz=a, ry=a * .4), int(z * 100) + int(x * 9), puff=.55, n=10, r=.45, wrinkle=.016))
def thr(u, v):                                                                                  # knitted blanket over the right arm and seat
    x = 1.72 - u * .98; a = u * .98; z = .835 if x > 1.36 else .835 - .16 * min(1, (1.36 - x) / .16) ** .7
    if x > 1.62: z -= ((x - 1.62) / .1) ** 2 * .06
    y = -.56 + v * .74; y2 = y; z2 = z + .008 * math.sin(v * 17 + u * 4) + .006 * math.sin(u * 21)
    if v < .28: k = (.28 - v) / .28; y2 = -.56 + .28 * .74 - .13 - .01 * math.sin(u * 12); z2 = z - .02 - k * .34 + .0; y2 = y2 - .06 * math.sin(min(1, k * 4) * 1.57)
    return (x + .02 * math.sin(v * 5), y2, z2)
P.append(sheet(thr, kn, seed=20, nu=30, nv=26, thick=.022))
made.append(('home_sofa', join(P), {}, dict(size=3)))
P = []                                                                                           # wing chair
P.append(cushion((.84, .84, .3), rust2, at(0, 0, .33), 30, puff=.05, n=8, r=.3)); P.append(cushion((.68, .74, .2), rust, at(0, -.07, .54), 31, puff=.2, n=10, r=.43, sag=.02)); P.append(piping((.68, .74, .2), cord2, at(0, -.07, .57), 0, .008, r=.43))
P.append(cushion((.74, .2, .86), rust, at(0, .32, .9, rx=-11), 32, puff=.22, n=11, r=.45)); P.append(cushion((.84, .16, .98), rust2, at(0, .42, .84, rx=-11), 33, puff=.05, n=9, r=.45))
for x in (-.18, 0, .18):
    for z in (.86, 1.06): P.append(ball((.016, .01, .016), cord2, at(x, .205 + (z - .8) * .19, z), seg=8))
for s in (-1, 1): P.append(cushion((.15, .78, .42), rust2, at(s * .41, -.01, .47), 34 + s, puff=.05, n=8, r=.4)); P.append(tube([(s * .42, -.42, .68), (s * .42, 0, .69), (s * .42, .3, .72)], [.092, .095, .08], rust, None, 37 + s, sides=14, rough=.004)); P.append(cushion((.12, .34, .52), rust2, at(s * .41, .24, 1.0, rx=-11, rz=-s * 12), 40 + s, puff=.12, n=8, r=.45)); P.append(ring(.08, .007, cord2, at(s * .42, -.425, .68, rx=90), n=16))
for x in (-.35, .35):
    for y in (-.35, .36): P.append(leg(x, y, .2, pal.oak, r=.03, lean=(x * .08, y * .08)))
P.append(cushion((.42, .13, .3), cream, at(.02, .06, .74, rx=-20, rz=-6), 45, puff=.55, n=9, r=.45)); made.append(('home_armchair', join(P), {}, dict(size=1.6)))
P = []; end = Paint('slice'); d = end.n('VectorMath', operation='LENGTH'); g = end.n('NewGeometry'); loc = end.n('VectorMath', operation='SUBTRACT'); end.put(loc.inputs[0], g.outputs['Position']); end.put(loc.inputs[1], (40, 0, 0)); sc_ = end.n('VectorMath', operation='MULTIPLY'); end.put(sc_.inputs[0], loc.outputs[0]); end.put(sc_.inputs[1], (1, .62, 0)); end.put(d.inputs[0], sc_.outputs[0])
rr = end.math('ADD', d.outputs['Value'], end.math('MULTIPLY', end.noise(2.2, detail=3), .10)); rg = end.math('PINGPONG', end.math('MULTIPLY', rr, 58), 1.0); c = end.mix(rg, lin('#7a5234'), lin('#b0835a')); c = end.mix(end.ramp(rr, .36, .5), c, end.scale(c, .72)); end.col = end.scale(c, end.math('MULTIPLY_ADD', end.noise(3), .5, .75)); end.height = rg; end.depth = .0008; end.rough = .45
pr = lambda a: 1 + .05 * math.sin(a * 3 + 1) + .03 * math.sin(a * 7)                             # table: one slice of a great log (its long side along y)
bm = bmesh.new(); n = 44; rows = []
for r, z in ((.0, .40), (.96, .40), (1.0, .415), (1.0, .475), (.985, .485), (0.0, .485)): rows.append([bm.verts.new((math.cos(a) * .47 * r * pr(a), math.sin(a) * .74 * r * pr(a), z)) for a in [k / n * math.tau for k in range(n)]])
for a, b in zip(rows, rows[1:]):
    for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(finish(bm, end.m, None, 50))
P.append(tube([(math.cos(a) * .478 * pr(a), math.sin(a) * .752 * pr(a), .443) for a in [k / n * math.tau for k in range(n + 1)]], [.036 + .004 * math.sin(k * 2.3) for k in range(n + 1)], pal.bark, sides=8, rough=.006))
for k in range(3): a = k * 2.09 + .5; P.append(tube([(math.cos(a) * .16, math.sin(a) * .3, .42), (math.cos(a) * .3, math.sin(a) * .52, .0)], [.045, .032], pal.bark, seed=k, sides=8, rough=.006))
for x, y, m, h in ((.12, -.34, pal.cream, 0), (.16, .02, pal.teal, 200)):
    M = at(x, y, .486, rz=h); P.append(lathe([(.03, 0), (.042, .004), (.046, .03), (.046, .092), (.043, .095), (.04, .09), (.039, .075), (.002, .074)], m, M, 51, sides=18)); P.append(ring(.028, .0065, m, M @ at(.05, 0, .05, rx=90), n=12, sides=6, a0=-110, a1=110)); P.append(lathe([(.039, .076), (.001, .0762)], flat('cocoa%d' % h, '#4a2c1c', .3).m, M, sides=16))
zz = .487
for k, (w, l, t, m, a) in enumerate(((.24, .32, .04, '#7a2f2a', 8), (.21, .29, .032, '#34507a', -14), (.19, .26, .045, '#b58a3a', 20))):
    M = at(-.14, .42, zz, rz=a); lm = leather('bk%d' % k, m).m
    P += [slab((w, l, .005), lm, M @ at(0, 0, .0025), seed=k, cuts=(0, 0, 0), edge=.002), slab((w, l, .005), lm, M @ at(0, 0, t), seed=k, cuts=(0, 0, 0), edge=.002), slab((.007, l, t), lm, M @ at(-w / 2, 0, t / 2), seed=k, cuts=(0, 0, 0), edge=.003), slab((w - .016, l - .014, t - .008), pal.paper, M @ at(.003, 0, t / 2), seed=k, cuts=(0, 0, 0), edge=.002)]; zz += t + .005
mp = Paint('map'); v = mp.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); mp.put(v.inputs['Vector'], mp.pos()); v.inputs['Scale'].default_value = 9; b = mp.noise(5, detail=5); c = mp.mix(mp.ramp(b, .48, .52), lin('#c9b48a'), lin('#8fa08c')); c = mp.mix(mp.ramp(v.outputs['Distance'], .0, .03), lin('#8a5a3a'), c); mp.col = mp.scale(c, mp.math('MULTIPLY_ADD', mp.noise(16), .4, .8)); mp.rough = .95; mp = mp.m
P.append(sheet(lambda u, v: (-.32 + u * .36 + .05 * v, -.5 + v * .5, .489 + .045 * max(0, abs(v - .5) * 2 - .75) ** 1.2 * 3 + .004 * math.sin(u * 7)), mp, seed=60, nu=10, nv=16, thick=.003)); made.append(('home_coffee', join(P), {}, dict(size=1.6)))
P = []                                                                                           # floor lamp: a bent iron stem, linen shade
P.append(lathe([(.17, 0), (.175, .012), (.16, .024), (.05, .04), (.022, .07), (.014, .1)], pal.iron, sides=24)); P.append(tube([(0, 0, .08), (.0, .01, .6), (.01, 0, 1.2), (0, 0, 1.66)], [.014, .012, .011, .01], pal.iron, sides=10)); P.append(lathe([(.02, 1.42), (.035, 1.44), (.03, 1.5), (.015, 1.52)], pal.brass, sides=14))
sh = cloth('linen', '#d8c49a', bump=.002).m; bm = bmesh.new(); rows = []
for r, z in ((.27, 1.5), (.235, 1.62), (.19, 1.75), (.14, 1.88)): rows.append([bm.verts.new((math.cos(a) * r * (1 + .018 * math.cos(a * 12)), math.sin(a) * r * (1 + .018 * math.cos(a * 12)), z)) for a in [k / 48 * math.tau for k in range(48)]])
for a, b in zip(rows, rows[1:]):
    for k in range(48): bm.faces.new((a[k], a[(k + 1) % 48], b[(k + 1) % 48], b[k]))
P += [ring(.271, .008, pal.brass, at(0, 0, 1.5), n=36), ring(.141, .007, pal.brass, at(0, 0, 1.88), n=28)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); shade = finish(bm, plain())
made.append(('home_lamp', join(P), dict(glow=glows([(shade, '#ffd795', '#e9ab62')])), dict(size=2)))
P = [cushion((.62, .5, .24), rust, at(0, 0, .32), 70, puff=.2, n=10, r=.42), piping((.62, .5, .24), cord2, at(0, 0, .32), 0, .008, r=.42), cushion((.56, .44, .12), rust2, at(0, 0, .2), 71, puff=.02, n=5)]; P += [leg(x * .22, y * .16, .17, pal.oak, r=.024) for x in (-1, 1) for y in (-1, 1)]; made.append(('home_footstool', join(P), {}, dict(size=1)))
def curl(t): a = math.radians(-60 + 265 * t); r = .2 - .03 * t; return V((math.cos(a) * r, math.sin(a) * r * .86, .115 + .015 * math.sin(t * 3.1)))      # cat: a warm loop, head on its own tail
S = []; ob = [tube([curl(t) for t in [i / 12 for i in range(13)]], [.075, .1, .118, .125, .128, .126, .122, .118, .112, .104, .096, .088, .075], pal.black, spine=S, sides=14)]; hd = curl(1.08) + V((.045, -.0, .02))
ob += [ball((.085, .078, .07), pal.black, at(hd.x, hd.y, hd.z, rz=-30)), ball((.045, .036, .032), pal.black, at(hd.x + .062, hd.y - .035, hd.z - .02)), ball((.12, .11, .06), pal.black, at(.02, .0, .06))]
for dx, dy in ((-.02, .055), (.045, .035)): ob.append(lathe([(.034, 0), (.024, .03), (.004, .066)], pal.black, at(hd.x + dx, hd.y + dy - .02, hd.z + .045, rx=-14, ry=8), sides=10))
tl = [(.12, -.2, .07), (.02, -.265, .055), (-.12, -.26, .05), (-.24, -.17, .05), (-.29, -.04, .05), (-.27, .07, .055)]; ob.append(tube(tl, [.05, .042, .038, .036, .034, .024], pal.black, spine=S, sides=10)); ob += [ball((.055, .035, .03), pal.black, at(hd.x + .05, hd.y - .09, .05, rz=20)), ball((.05, .032, .028), pal.black, at(hd.x + .1, hd.y - .04, .045, rz=30))]
fu = fur('ginger', '#b8713a', '#7c4322', '#dba066', bump=.004); st_ = fu.ramp(fu.math('SINE', fu.math('ADD', fu.math('MULTIPLY', fu.n('SeparateXYZ', Vector=fu.pos()).outputs['Z'], 74), fu.math('MULTIPLY', fu.noise(9), 5))), .25, .8); fu.col = fu.mix(fu.math('MULTIPLY', st_, .55), fu.col, lin('#6e3818'))
body = fuse(ob, .009, fu.m, spine=S, smooth=4); reduce(body, 7000); P = [body]; dk = flat('catdark', '#3a1f14', .6).m
for s, y in ((-1, .028), (1, -.03)): P.append(tube([(hd.x + .058 + .012 * s * -1, hd.y + y * .9 + .004 - .012, hd.z + .022), (hd.x + .074 - .006 * s, hd.y + y * .9 - .012, hd.z + .013), (hd.x + .07 - .018 * s, hd.y + y * 1.2 - .02, hd.z + .016)], .0035, dk, sides=5))
P.append(ball((.009, .008, .006), flat('nose', '#b06a62', .5).m, at(hd.x + .1, hd.y - .055, hd.z - .006), seg=8)); made.append(('home_cat', join(P), {}, dict(size=1)))
family(made, 'home_lounge', 2048, aodist=.22, lods=(.4, .12))
