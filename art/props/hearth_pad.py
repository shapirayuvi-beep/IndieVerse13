"""The landing pad: thick boards inside a ring of iron on a stone footing, scorched by many landings, with a windsock, fuel cans and tie-down rings.
The deck is flat at z = 0.2, 8.4 m across."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(8); P = []; G = []; RR = 4.1
dk = wood('deck', '#7d6a54', '#40352b', '#a89a83', bump=.008, mossy=True)
def mask(p, r0, w):                                                                    # worn white ring and number, painted by hand
    g = p.n('NewGeometry'); s = p.n('SeparateXYZ'); p.put(s.inputs[0], g.outputs['Position']); q = p.math('SQRT', p.math('ADD', p.math('MULTIPLY', s.outputs['X'], s.outputs['X']), p.math('MULTIPLY', s.outputs['Y'], s.outputs['Y'])))
    d = p.math('ABSOLUTE', p.math('SUBTRACT', p.math('ADD', q, p.math('MULTIPLY', p.math('SUBTRACT', p.noise(3), .5), .06)), r0)); return p.math('SUBTRACT', 1.0, p.ramp(d, w * .8, w))
wear = dk.ramp(dk.math('ADD', dk.noise(5, (1, 1, .3), 6, off=60), dk.math('MULTIPLY', dk.noise(38, (1, 1, .04), 3), .4)), .62, .74)
ring = dk.math('MULTIPLY', dk.math('MAXIMUM', mask(dk, 2.75, .11), mask(dk, 3.15, .035)), dk.math('SUBTRACT', 1.0, wear))
dk.col = dk.mix(dk.math('MULTIPLY', ring, .85), dk.col, lin('#d9cfb8')); dk.col = soot(dk, dk.col, (.2, -.6, .2), 2.1, .82); dk.col = soot(dk, dk.col, (-1.6, 1.1, .2), .9, .55); deck = dk.m
paint = wood('paint', '#7d6a54', '#40352b', '#a89a83', paint='#d9cfb8', worn=.7).m; st = stone('stone', '#83858a', '#4a4d56', '#b5b5b0', settled=True).m; fe = iron('iron', '#4a4441').m; pole = wood('pole', '#75624d', '#3a2f26', '#a08c72', mossy=True).m
red = iron('red', '#a8452f', '#b8a79a', '#5a2e20', rusty=.35, metal=.15).m; sock = cloth('sock', '#c8553a', '#e6d9bd', stripes=9).m; tin = iron('tin', '#7c5a34', '#d0a566', '#4f6a58', rusty=.35).m; rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004).m
x = -RR
while x < RR - .05:                                                                    # boards, cut to the circle, some butt-jointed
    w = min(R.uniform(.26, .36), RR - x); xm = x + w / 2; L = 2 * math.sqrt(max(.05, RR * RR - xm * xm)) ; j = R.uniform(-.3, .3) * L if L > 3 else None
    for a, b in ([(-L / 2, j), (j, L / 2)] if j is not None else [(-L / 2, L / 2)]):
        P.append(setmoss(slab((w - .014, .1, b - a - .014), deck, at(xm, (a + b) / 2, .15 + R.uniform(-.006, .004), rx=-90), seed=len(P), cuts=(1, 0, max(2, int((b - a) / .6))), edge=.009, rough=.005), .5))
        for yy in (a + .12, b - .12):
            for dx in (-.07, .07): P.append(lathe([(.016, 0), (.012, .006), (.003, .008)], fe, at(xm + dx, yy, .197), sides=6))
    x += w
for s in range(12):                                                                    # hoop in sections with bolted joints
    a0, a1 = s / 12 * math.tau + .01, (s + 1) / 12 * math.tau - .01; bm = bmesh.new(); rows = []
    for i in range(7):
        a = a0 + (a1 - a0) * i / 6; c, d = math.cos(a), math.sin(a); rows.append([bm.verts.new((c * r, d * r, z)) for r, z in ((4.1, .06), (4.1, .235), (4.115, .25), (4.17, .25), (4.185, .235), (4.185, -.1), (4.17, -.11))])
    for u, v in zip(rows, rows[1:]):
        for k in range(6): bm.faces.new((u[k], v[k], v[k + 1], u[k + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(finish(bm, fe, None, 700 + s)); a = a0; P.append(slab((.2, .03, .22), fe, at(math.cos(a) * 4.2, math.sin(a) * 4.2, .09, rz=math.degrees(a) + 90), seed=720 + s, cuts=(1, 0, 1), edge=.006, rough=.004))
    for dx in (-.06, .06): P.append(ball((.022, .022, .022), fe, at(math.cos(a + dx / 4.2) * 4.22, math.sin(a + dx / 4.2) * 4.22, .09), seg=8))
i = 0; a = 0
while a < math.tau - .05:
    w = R.uniform(.45, .85); am = a + w / 2 / 4.3; P.append(setmoss(slab((w - .02, .6, R.uniform(.4, .5)), st, at(math.cos(am) * 4.32, math.sin(am) * 4.32, -.2, rz=math.degrees(am) + 90, ry=R.uniform(-3, 3)), seed=740 + i, cuts=(2, 2, 1), edge=.05, rough=.025, chips=.09), .8)); a += w / 4.3; i += 1
for k in range(6):                                                                     # tie-down rings on plates
    a = k / 6 * math.tau + .3; c = Vector((math.cos(a) * 3.55, math.sin(a) * 3.55, .2)); P.append(lathe([(.11, 0), (.105, .012), (.03, .02)], fe, at(*c), sides=10)); P.append(tube([(c.x + math.cos(b) * .07, c.y + math.sin(b) * .07 * .9, c.z + .03 + .025 * math.sin(b)) for b in [j / 14 * math.tau for j in range(15)]], .012, fe, sides=6))
for pts in ([(-.28, -3.1), (-.05, -2.86), (-.05, -3.62)], [(-.3, -3.62), (.2, -3.62)]):                   # a big hand-painted 1
    for a, b in zip(pts, pts[1:]): d = Vector((b[0] - a[0], b[1] - a[1])); P.append(slab((.11, d.length + .08, .004), paint, at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .206, rz=math.degrees(math.atan2(d.y, d.x)) - 90), seed=770, cuts=(0, 3, 0), edge=0, rough=.001))
wx, wy = 4.5, 1.9                                                                      # windsock on a crooked mast, wedged with stones
P.append(tube([(wx, wy, -.4), (wx + .04, wy, 1.4), (wx - .02, wy + .03, 3.0), (wx + .03, wy, 4.4)], [.075, .065, .055, .04], pole, seed=5, sides=9, rough=.01))
for k in range(5): a = k * 1.26; P.append(setmoss(slab((.3, .24, .24), st, at(wx + math.cos(a) * .2, wy + math.sin(a) * .2, .0, rx=R.uniform(-15, 15), rz=a * 57), seed=780 + k, cuts=(1, 1, 1), edge=.05, rough=.02, chips=.06), .6))
P.append(tube([(wx + .28 * 0 + math.cos(b) * .2 * 0 + .1, wy + math.cos(b) * .2, 4.12 + math.sin(b) * .2) for b in [j / 14 * math.tau for j in range(15)]], .011, fe, sides=5)); bm = bmesh.new(); rows = []
for i in range(11):
    t = i / 10; r = .2 - .11 * t; cz = 4.12 - .42 * t ** 1.8; cx = wx + .1 + 1.15 * t; rows.append([bm.verts.new((cx + .03 * math.sin(k * 2 + i), wy + math.cos(k / 12 * math.tau) * r * (1 + .1 * math.sin(i * 2 + k)), cz + math.sin(k / 12 * math.tau) * r)) for k in range(12)])
for u, v in zip(rows, rows[1:]):
    for k in range(12): bm.faces.new((u[k], u[(k + 1) % 12], v[(k + 1) % 12], v[k]))
o = finish(bm, sock, None, 0, grain='x'); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .012; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='s'); P.append(o)
for (x, y, rz) in ((4.95, 1.2, 20), (5.35, 1.45, -35)):                                 # fuel cans
    T = at(x, y, .02, rz=rz); P.append(slab((.36, .18, .46), red, T @ at(0, 0, .23), seed=int(x * 9), cuts=(2, 1, 2), edge=.03, rough=.004, segs=3)); P.append(tube([(-.1, 0, .45), (-.1, 0, .53), (.08, 0, .53), (.08, 0, .45)], .014, red, T, sides=6)); P.append(lathe([(.035, 0), (.035, .05), (.028, .055)], fe, T @ at(.13, 0, .45), sides=9))
    for s in (-1, 1): P.append(tube([(-.12, s * .094, .1), (.12, s * .094, .36)], .007, red, T, sides=4)); P.append(tube([(.12, s * .094, .1), (-.12, s * .094, .36)], .007, red, T, sides=4))
coil = [(4.75 + math.cos(k * .5) * (.24 - .0004 * k), 2.75 + math.sin(k * .5) * (.24 - .0004 * k), .03 + k * .0022) for k in range(75)]; P.append(tube(coil, .02, rope, sides=5))
glass = bpy.data.materials.new('g')
for k in range(4):                                                                     # low marker lamps round the rim
    a = k / 4 * math.tau + .8; T = at(math.cos(a) * 4.42, math.sin(a) * 4.42, .0); P.append(tube([(0, 0, -.2), (0, 0, .5)], .05, pole, T, seed=790 + k, sides=8, rough=.006)); P.append(lathe([(.095, .5), (.1, .52), (.07, .55)], tin, T, sides=10)); P.append(lathe([(.12, .7), (.12, .715), (.05, .77), (.01, .78)], tin, T, sides=10)); G.append(lathe([(.065, .55), (.075, .6), (.075, .67), (.06, .705)], glass, T, sides=10))
o = join(P); print('tris', tri_count(o)); unwrap(o, 66, .0015); bake(o, 'hearth_pad', 2048, aodist=.4)
export('hearth_pad', dict(lod0=o, lod1=low_from(o, 6500, 'l1'), lod2=low_from(o, 1500, 'l2'), glow=join(G)), 'hearth_pad', size=2.4, near=11); review(o, 'hearth_pad', 'hearth_pad', dist=.55, views=('front', 'side'))
