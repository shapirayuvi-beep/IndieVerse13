"""The traveller by the fire: an old badger in a patched coat, a long scarf, goggles pushed up, a mug that has gone cold.
Sits facing -Y; z = 0 is the seat. The head and the arm with the mug are parts of their own, so the game can move them."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(5); P = []; sin, cos, tau = math.sin, math.cos, math.tau; HEAD, ARM = (0, 0, .64), (.215, -.01, .5)
coat = cloth('coat', '#4f6157').m; trousers = cloth('trousers', '#5f4a38').m; scarf = cloth('scarf', '#b5532f', '#e0b45c', stripes=30).m; patch = cloth('patch', '#8f7a52').m; leather = wood('leather', '#6f452b', '#3c2417', '#9a6a45', bump=.003).m; boot = wood('boot', '#4f3324', '#2a1a12', '#80583d', bump=.003).m
brass = iron('brass', '#b98d3c', '#f0cf80', '#5f5a34', rusty=.2, metal=.85).m; enamel = iron('enamel', '#3f6a74', '#c9d2cf', '#2a2a2c', rusty=.25, metal=.2).m; eye = flat('eye', '#120d0c', .12).m; lens = flat('lens', '#4f9a96', .12).m; nose = flat('nose', '#1d1614', .3).m; canvas = cloth('canvas', '#a59467').m; thread = flat('thread', '#d9c9a0', .9).m
fr = fur('fur', '#5b544d', '#37322e', '#8b8279'); paw = fur('paw', '#3a3430', '#1f1b19', '#6a625b').m
g = fr.n('NewGeometry'); s = fr.n('SeparateXYZ'); fr.put(s.inputs[0], g.outputs['Position']); ax = fr.math('ADD', fr.math('ABSOLUTE', s.outputs['X']), fr.math('MULTIPLY', fr.math('SUBTRACT', fr.noise(9, detail=3), .5), .035))
f_ = fr.ramp(fr.math('MULTIPLY', s.outputs['Y'], -1), -.06, .02)                      # pale face with two dark bands through the eyes
band = fr.math('MULTIPLY', fr.ramp(ax, .042, .056), fr.math('SUBTRACT', 1.0, fr.ramp(ax, .112, .128))); band = fr.math('MULTIPLY', band, fr.ramp(s.outputs['Z'], .72, .76))
hairs = fr.noise(55, (1, 1, .1), 3, warp=.4); pale = fr.scale(fr.mix(hairs, lin('#b9aa92'), lin('#f1e7d2')), 1.0); face = fr.mix(band, pale, fr.scale(lin('#3a322d'), fr.math('MULTIPLY_ADD', hairs, 1.2, .5))); fr.col = fr.mix(f_, fr.col, face); fr.col = fr.mix(fr.math('MULTIPLY', fr.ramp(fr.hollow(), .2, .8), .6), fr.col, lin('#2a221d')); FUR = fr.m
def add(o, slot='lod0'): P.append(setslot(o, slot)); return o
N = lambda p, f, o=0: noise.noise(Vector(p) * f + Vector((o, o, o)))
# coat: hangs from the shoulders, gathers at the belt, spreads over the seat, with folds that start at the belt
bm = bmesh.new(); rows = []; S = 48
for z, r, sq in ((-.03, .335, .92), (.04, .325, .9), (.12, .285, .88), (.17, .262, .86), (.195, .25, .86), (.215, .258, .86), (.30, .272, .86), (.40, .262, .86), (.48, .235, .84), (.55, .185, .84), (.60, .13, .9), (.635, .1, 1)):
    row = []
    for k in range(S):
        a = k / S * tau; d = abs(z - .2); fold = .024 * sin(a * 9 + 1.3 * sin(a * 2) + z * 4) * min(1, d * 6) * (1.2 if z < .2 else .55) * (1 - .8 * max(0, (z - .4) / .25)) + .02 * N((cos(a), sin(a), z * 3), 2.2)
        rr = r + fold; fr_ = max(0, -sin(a)) * (.05 if z < .1 else 0); row.append(bm.verts.new((cos(a) * rr, sin(a) * rr * sq - fr_ - .03 * max(0, (z - .3)), z)))
    rows.append(row)
for u, v in zip(rows, rows[1:]):
    for k in range(S): bm.faces.new((u[k], u[(k + 1) % S], v[(k + 1) % S], v[k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add(finish(bm, coat, None, 1))
add(tube([(cos(a) * .262, sin(a) * .228 - .002, .2 + .006 * sin(a * 3)) for a in [k / 32 * tau for k in range(33)]], .024, leather, sides=6, square=.5)); add(slab((.07, .02, .06), brass, at(.02, -.25, .2), edge=.008, cuts=(0, 0, 0)))
for z in (.30, .385, .47): add(lathe([(.017, 0), (.017, .008), (.006, .011)], brass, at(.045, -.262 + (z - .3) * .22, z, rx=78), sides=9))
add(tube([(.012, -.285, -.02), (.012, -.243, .2), (.014, -.255, .3), (.012, -.232, .42), (.008, -.19, .53)], .009, coat, sides=5))
for x, y, z, rz, sz, sd in ((-.165, -.2, .1, -36, .1, 3), (.24, -.05, .33, 78, .085, 4)):  # patches sewn on with big stitches
    M = at(x, y, z, rz=rz, ry=7); add(slab((sz, .012, sz * 1.1), patch, M @ at(0, -.02, 0), seed=sd, cuts=(2, 0, 2), edge=.003, rough=.003))
    for i in range(12): a = i / 12 * tau; q = max(abs(cos(a)), abs(sin(a))); add(tube([M @ Vector((cos(a) / q * sz * .44, -.03, sin(a) / q * sz * .48)), M @ Vector((cos(a) / q * sz * .58, -.022, sin(a) / q * sz * .62))], .0028, thread, sides=4))
for s_ in (-1, 1):                                                                     # legs, turned-up trousers, boots
    k, f = Vector((s_ * .17, -.45, .075)), Vector((s_ * .185, -.47, -.33)); add(tube([(s_ * .12, -.08, .06), (s_ * .15, -.28, .085), k, k + Vector((0, -.035, -.06)), k.lerp(f, .55), f], [.125, .115, .1, .096, .085, .082], trousers, seed=s_, sides=14, rough=.012)); add(tube([f + Vector((0, 0, .045)), f - Vector((0, 0, .012))], [.093, .098], trousers, seed=9, sides=14, rough=.006))
    b = [ball((.072, .078, .1), boot, at(f.x, f.y, -.36), seg=14), ball((.07, .135, .058), boot, at(f.x + s_ * .012, f.y - .075, -.415, rz=-s_ * 9), seg=16), ball((.066, .08, .05), boot, at(f.x + s_ * .02, f.y - .15, -.42), seg=14)]; o = fuse(b, .011, boot, smooth=4); reduce(o, 420); add(o)
    add(slab((.145, .31, .024), leather, at(f.x + s_ * .012, f.y - .07, -.458, rz=-s_ * 8), seed=2, cuts=(1, 3, 0), edge=.01)); 
    for i in range(3): add(tube([(f.x - .04, f.y - .075 - .035 * i, -.352 - .014 * i), (f.x + .04, f.y - .08 - .035 * i, -.352 - .014 * i)], .0045, thread, sides=4))
def arm(sh, el, ha, slot, seed):
    sh, el, ha = Vector(sh), Vector(el), Vector(ha); pts = [sh, sh.lerp(el, .5) + Vector((.012, 0, 0)), el, el.lerp(ha, .5), ha]; add(ball((.098, .095, .098), coat, Matrix.Translation(sh + Vector((-.012 if sh.x > 0 else .012, 0, -.004))), seed=seed + 5, seg=16, rough=.008), slot); add(ball((.079, .079, .079), coat, Matrix.Translation(el), seg=14), slot); add(tube(pts, [.095, .087, .078, .07, .072], coat, seed=seed, sides=14, rough=.01), slot); d = (ha - el).normalized(); add(tube([ha - d * .035, ha + d * .012], [.08, .083], coat, seed=seed + 1, sides=14, rough=.005), slot); return ha, d
ha, d = arm((-.215, -.01, .5), (-.32, -.07, .25), (-.225, -.3, .19), 'lod0', 11)
o = fuse([ball((.05, .062, .038), paw, at(-.205, -.345, .185, rz=-22), seg=14)] + [ball((.016, .034, .018), paw, at(-.205 + dx, -.4 + abs(dx) * .3, .172, rz=-22), seg=9) for dx in (-.036, -.012, .012, .036)] + [ball((.018, .032, .018), paw, at(-.16, -.345, .18, rz=30), seg=9)], .0075, paw, smooth=2); reduce(o, 520); add(o)
ha, d = arm(ARM, (.325, -.09, .27), (.16, -.29, .31), 'part_arm', 21)
o = fuse([ball((.045, .05, .05), paw, at(.125, -.325, .325), seg=14)] + [ball((.034, .017, .017), paw, at(.075, -.372 + .004 * i, .295 + i * .026, rz=-18), seg=9) for i in range(4)] + [ball((.018, .03, .018), paw, at(.1, -.285, .355), seg=9)], .0075, paw, smooth=2); reduce(o, 520); add(o, 'part_arm')
M = at(.065, -.325, .275, rx=4); add(lathe([(.04, 0), (.046, .01), (.046, .095), (.041, .096), (.039, .02), (.005, .018)], enamel, M, sides=16), 'part_arm'); add(lathe([(.04, .072), (.01, .0725)], flat('tea', '#5a3018', .15).m, M, sides=14), 'part_arm')
# scarf: two fat turns and an end that hangs down the front
for i, (z, r) in enumerate(((.575, .158), (.635, .14))): add(tube([(cos(a) * r, sin(a) * r * .95 - .012, z + .014 * sin(a * 2 + i * 2) - .018 * max(0, -sin(a))) for a in [k / 26 * tau for k in range(27)]], [.05 + .007 * sin(k * 1.9 + i) for k in range(27)], scarf, seed=31 + i, sides=11, rough=.008))
o = slab((.125, .028, .42), scarf, at(-.075, -.262, .37, rx=-7, ry=5), seed=33, cuts=(4, 0, 9), edge=.01, rough=.008, bend=.012); add(o)
for i in range(7): add(tube([(-.128 + i * .018, -.29, .17), (-.13 + i * .0185, -.296 + .004 * sin(i), .125)], [.006, .003], scarf, seed=i, sides=4))
# head
z0 = HEAD[2]; B = [ball((.172, .168, .15), FUR, at(0, .01, z0 + .175), seg=26), ball((.15, .13, .11), FUR, at(0, -.03, z0 + .115), seg=22), ball((.072, .125, .06), FUR, at(0, -.185, z0 + .108, rx=6), seg=20), ball((.046, .05, .038), FUR, at(0, -.285, z0 + .105), seg=14), ball((.05, .1, .032), FUR, at(0, -.15, z0 + .06), seg=14)] + [ball((.07, .08, .068), FUR, at(s_ * .098, -.055, z0 + .085), seg=16) for s_ in (-1, 1)] + [ball((.048, .028, .02), FUR, at(s_ * .07, -.13, z0 + .222, ry=s_ * 16), seg=12) for s_ in (-1, 1)] + [ball((.07, .07, .1), FUR, at(0, .01, z0 + .02), seg=14)]
def tuft(co, nr, g_, r): return co + nr * np.array([.0045 * noise.noise(Vector((p[0] * 60, p[1] * 60, p[2] * 22))) + (.012 * max(0, noise.noise(Vector((p[0] * 26, p[1] * 26, p[2] * 9)))) if abs(p[0]) > .09 and p[2] < z0 + .16 else 0) for p in co])[:, None]
hd = fuse(B, .0085, FUR, smooth=5, shape=tuft); hl = reduce(hd, 4200); add(hl, 'part_head')
for s_ in (-1, 1):
    e = fuse([ball((.05, .02, .052), paw, at(s_ * .148, .025, z0 + .3, ry=s_ * 28), seg=16)], .006, paw, smooth=2); reduce(e, 260); add(e, 'part_head'); add(ball((.032, .012, .034), fur('inner' + str(s_), '#e8dcc6', '#b5a68e', '#fff7e6').m, at(s_ * .15, .008, z0 + .3, ry=s_ * 28), seg=12), 'part_head')
    c = Vector((s_ * .082, -.142, z0 + .178)); add(ball((.0265, .024, .0275), eye, Matrix.Translation(c), seg=18), 'part_head'); add(ball((.006, .004, .0065), thread, Matrix.Translation(c + Vector((-.007, -.0225, .0105))), seg=8), 'part_head')
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .28], context='VERTS')      # heavy, kind eyelids
    for v in bm.verts: v.co = Vector((v.co.x * .031, v.co.y * .029, v.co.z * .031))
    add(finish(bm, paw, Matrix.Translation(c) @ at(rx=12, ry=s_ * 14), 3), 'part_head')
    for i in range(3): add(tube([(s_ * .05, -.25, z0 + .1 - i * .012), (s_ * (.12 + .01 * i), -.262 + .01 * i, z0 + .102 - i * .024), (s_ * (.17 + .008 * i), -.24, z0 + .09 - i * .035)], [.0016, .0012, .0006], thread, sides=3), 'part_head')
o = ball((.03, .021, .021), nose, at(0, -.327, z0 + .122), seg=14); add(o, 'part_head'); add(tube([(0, -.33, z0 + .104), (0, -.322, z0 + .085), (.018, -.312, z0 + .078), (.042, -.288, z0 + .084)], .0028, nose, sides=5), 'part_head'); add(tube([(0, -.322, z0 + .085), (-.018, -.312, z0 + .078), (-.042, -.288, z0 + .084)], .0028, nose, sides=5), 'part_head')
for s_ in (-1, 1):                                                                     # goggles hang on the chest by their strap
    M = at(.035 + s_ * .05, -.292, .395, rx=96, rz=s_ * 8); add(lathe([(.045, -.02), (.047, .012), (.041, .02), (.036, .017)], brass, M, sides=18)); add(lathe([(.037, .015), (.02, .02), (.003, .021)], lens, M, sides=16)); add(tube([(.035 + s_ * .09, -.285, .4), (.035 + s_ * .125, -.24, .5), (.03 + s_ * .12, -.16, .575)], .009, leather, sides=5, square=.5))
add(tube([(.024, -.3, .4), (.046, -.3, .4)], .009, brass, sides=6))
# pack leaning behind: canvas, straps, a tin cup, a rolled map
T = at(-.52, .12, -.47, rz=-24); pk = fuse([slab((.36, .22, .44), canvas, at(0, 0, .22), edge=.07, segs=3, rough=.02), ball((.17, .1, .13), canvas, at(0, -.1, .15), seg=14)], .016, canvas, smooth=6, shape=lambda co, nr, g_, r: co + nr * np.array([.012 * noise.noise(Vector(p) * 9) for p in co])[:, None]); reduce(pk, 900); pk.data.transform(T); add(pk)
add(tube([(-.21, 0, .5), (.21, .0, .5)], .068, patch, T, seed=41, sides=12, rough=.008))
for x in (-.1, .1): add(tube([(x, -.125, .05), (x, -.19, .16), (x, -.13, .33), (x, -.085, .45), (x, -.06, .55), (x, .05, .57)], .011, leather, T, sides=5, square=.5))
add(tube([(.16, .06, .3), (.19, .02, .82)], .028, flat('map', '#d8c9a4', .9).m, T, sides=10))
o = join(P); print('tris', tri_count(o)); unwrap(o, 66, .002); bake(o, 'traveller', 1024, aodist=.12)
export('traveller', dict(lod0=o), 'traveller', pivot_part_head=HEAD, pivot_part_arm=ARM); review(o, 'traveller', 'traveller', dist=.55)
