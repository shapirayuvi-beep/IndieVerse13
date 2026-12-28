"""The library: a tall crooked bookcase that somebody built outdoors and never stopped filling. A swaybacked shake roof, books that lean, lie and
spill, a ladder on a rail, a reading stool, a basket of rolled maps and a lantern on a bracket. Front faces -Y, 3.9 m wide with the ladder."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(5); P = []
frame = wood('frame', '#6b533c', '#33261d', '#97805f', bump=.007, mossy=True).m; shelf = wood('shelf', '#8a6c4a', '#46342a', '#b59a72').m; shake = wood('shake', '#6f6455', '#352d27', '#a0927c', mossy=True, bump=.006).m
back = wood('back', '#75634e', '#3a2f27', '#9a876d').m; st = stone('stone', '#7c8088', '#464a55', '#b0b1ae', settled=True).m; fe = iron('iron').m; tin = iron('tin', '#7c5a34', '#d0a566', '#4f6a58', rusty=.35, metal=.65).m
rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004).m; pg = paper().m; wick = wood('wicker', '#9a7a4a', '#4c3821', '#c5a873', bump=.004).m
cov = [leather('c%d' % i, c, bands=b).m for i, (c, b) in enumerate((('#8f3129', 34), ('#2f5668', 22), ('#b58a35', 28), ('#2f6a58', 40), ('#74415f', 25), ('#c7ad7c', 0), ('#3d3a55', 30), ('#a4592f', 0)))]
Z = [.42, 1.42, 2.3, 3.05]; TOP = 3.72; W = 1.62
lean = lambda z: .05 * z                                                                       # the whole thing leans to the right
for x, k in ((-W, 1), (W, 1), (.02, .8)):                                                       # posts: hewn, on foot stones
    P.append(setmoss(tube([(x, .1, -.5), (x + lean(1) + .02, .1, 1.0), (x + lean(2.4) - .02, .08, 2.4), (x + lean(TOP), .1, TOP + (.62 if k < 1 else .06))], [.125 * k, .115 * k, .105 * k, .095 * k], frame, seed=int(x * 9) + 30, sides=9, rough=.02, square=.25), .5))
    if k == 1: P.append(setmoss(slab((.52, .56, .34), st, at(x, .1, .02, rz=12 * x), seed=int(x * 5) + 50, cuts=(2, 2, 1), edge=.06, rough=.025, chips=.12), .8))
for x in (-W, W): P.append(slab((.13, .13, TOP + .3), frame, at(x + .09, -.36, TOP / 2 - .05, ry=2.8), seed=int(x) + 60, cuts=(1, 1, 5), edge=.02, rough=.008, bend=.02, chips=.04))
x = -W
while x < W - .02:                                                                              # back boards with gaps, one short
    w = R.uniform(.2, .33); h = TOP - R.uniform(.0, .12) - (.9 if abs(x - .55) < .15 else 0); P.append(slab((w - .015, .03, h), back, at(x + w / 2 + lean(h / 2), .23, h / 2 + .1, ry=2.8), seed=len(P), cuts=(1, 0, 4), edge=.006, rough=.004, bend=.012)); x += w
for i, z in enumerate(Z + [TOP]):                                                               # shelves: thick boards that sag
    for y, d in ((-.2, .36), (.08, .26)): P.append(slab((.055, d - .01, 3.42), shelf if i < 4 else frame, at(lean(z), y, z, ry=90), seed=70 + i * 3 + int(y > 0), cuts=(0, 1, 6), edge=.012, rough=.005, bend=.018, chips=.03))
    if i < 4:
        for x in (-W + .14, W - .12): P.append(slab((.06, .4, .06), frame, at(x + lean(z), -.1, z - .055), seed=90 + i, cuts=(0, 0, 0), edge=.01))
def book(x, z, t, h, d, lean_, c, M=None, sd=0):
    """a book stands with its spine to the front: two boards, a rounded spine and the pages between"""
    T = (M or at(x, -.30, z)) @ at(ry=lean_); m = cov[c]; P.append(slab((.012, d, h), m, T @ at(-t / 2 + .006, d / 2, h / 2), seed=sd, cuts=(0, 0, 0), edge=.004, segs=1)); P.append(slab((.012, d, h), m, T @ at(t / 2 - .006, d / 2, h / 2), seed=sd + 1, cuts=(0, 0, 0), edge=.004, segs=1))
    P.append(slab((t - .02, d - .03, h - .03), pg, T @ at(0, d / 2 + .005, h / 2), seed=sd, cuts=(0, 0, 0), edge=0, rough=0)); bm = bmesh.new(); rows = []
    for zz in (0, h * .5, h): rows.append([bm.verts.new((math.cos(a) * t / 2, -math.sin(a) * t * .22, zz)) for a in [math.pi * j / 4 for j in range(5)]])
    for u, v in zip(rows, rows[1:]):
        for j in range(4): bm.faces.new((u[j], u[j + 1], v[j + 1], v[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = finish(bm, m, T, sd); P.append(o)
sd = 200
for i, z in enumerate(Z):
    H = ((Z + [TOP])[i + 1] - z) - .1; x = -W + .2 + lean(z); end = W - .15 + lean(z)
    while x < end - .1:
        if abs(x - lean(z)) < .06 and i != 3: x += .2; continue
        r = R.random(); sd += 3
        if r < .07:                                                                             # a gap with something in it
            k = R.randrange(3)
            if k == 0: P.append(lathe([(.07, 0), (.1, .03), (.11, .12), (.06, .2), (.065, .24), (.05, .24)], tin, at(x + .14, -.12, z + .03), sides=10, rough=.004, seed=sd))
            elif k == 1: P.append(slab((.2, .16, .15), st, at(x + .14, -.12, z + .1, rz=20), seed=sd, cuts=(2, 2, 2), edge=.03, rough=.012, chips=.05))
            else:
                P.append(ball((.11, .11, .11), cov[1], at(x + .15, -.12, z + .2), seg=12)); P.append(lathe([(.08, 0), (.03, .03), (.02, .09)], tin, at(x + .15, -.12, z + .03), sides=8))
            x += .32
        elif r < .17:                                                                           # a pile lying down
            zz = z + .03; w = R.uniform(.24, .3)
            for j in range(R.randrange(3, 6)):
                t = R.uniform(.04, .075)
                if zz + t > z + H: break
                sd += 3; book(0, 0, t, R.uniform(.24, .3), R.uniform(.24, .28), 0, R.randrange(8), at(x + w / 2 + R.uniform(-.02, .02) - .14, -.28 + R.uniform(-.03, .03), zz + t / 2, rz=R.uniform(-7, 7)) @ at(ry=90), sd); zz += t + .002
            x += w + .06
        else:
            t = R.uniform(.035, .095); h = min(H - .03, R.uniform(.36, .62) if i < 1 else R.uniform(.34, .6)); tilt = R.uniform(7, 15) if R.random() < .1 else R.uniform(-.8, .8)
            book(x + t / 2 + math.sin(math.radians(max(0, -tilt))) * h, z + .028, t, h, R.uniform(.22, .3), tilt, R.randrange(8), sd=sd); x += t + .004 + (math.sin(math.radians(max(0, tilt))) * h * .9 if tilt > 2 else 0)
RZ = TOP + .72                                                                                  # roof: a deep front slope, a short back one, a sagging ridge
for y0, y1, z1, L, n, turn in ((-.98, .02, TOP + .06, 1.18, 5, 0), (.78, .02, TOP + .2, .98, 4, 180)):
    pit = math.degrees(math.atan2(RZ - z1, abs(y1 - y0))); M = at(lean(TOP), y0, z1, rz=turn) @ at(rx=-(90 - pit)); P += shingles(shake, M, 4.0, L, seed=3 + turn, rows=n, wmin=.15, wmax=.27, sag=.05)
    for x in (-1.85, -.95, 0, .95, 1.85): P.append(slab((.075, .09, L + .1), frame, M @ at(x, .07, L / 2), seed=int(x * 9) + turn, cuts=(1, 1, 2), edge=.012, rough=.005))
    P.append(slab((.09, .1, 3.95), frame, M @ at(0, .12, .12, ry=90), seed=400 + turn, cuts=(1, 1, 5), edge=.014, rough=.006, bend=.03)); P.append(slab((3.9, .02, L - .05), back, M @ at(0, .025, L / 2), seed=402 + turn, cuts=(4, 0, 2), edge=.004))
P.append(setmoss(tube([(-2.12 + lean(TOP), .02, RZ + .1), (-1, .02, RZ + .045), (lean(TOP), .02, RZ + .01), (1.1, .02, RZ + .05), (2.15 + lean(TOP), .02, RZ + .09)], [.07, .085, .08, .085, .065], frame, seed=9, sides=8, rough=.02), 1))
for x in (-W, W): P.append(tube([(x + lean(3) + .09, -.34, 3.2), (x + lean(3.6) + .1, -.8, 3.86)], [.05, .045], frame, seed=int(x) + 12, sides=7, rough=.01))
lx = 1.12; rail = [(-W + .1 + lean(3), -.47, 2.98), (W + .15 + lean(3), -.47, 3.0)]; P.append(tube(rail, .022, fe, sides=6))              # ladder hooked on an iron rail
for s in (-.22, .22): P.append(tube([(lx + s * 1.15, -1.28, -.12), (lx + s * 1.05 + .03, -.92, 1.4), (lx + s + .07, -.53, 3.05), (lx + s + .08, -.45, 3.32)], [.042, .038, .034, .028], shelf, seed=int(s * 9) + 14, sides=7, rough=.008))
for k in range(8):
    t = (k + .7) / 8.4; y = -1.28 + .77 * t; z = 3.1 * t; xc = lx + .07 * t; w = .26 - .03 * t; P.append(tube([(xc - w, y, z), (xc, y - .008, z - .008), (xc + w, y, z)], [.021, .024, .021], shelf, seed=k + 20, sides=6, rough=.005))
sx, sy = -.95, -1.25                                                                            # a stool with a pile and an open book
P.append(lathe([(.23, .43), (.25, .445), (.25, .48), (.235, .495)], shelf, at(sx, sy, 0), sides=14, rough=.01, seed=5))
for k in range(3): a = k * 2.1 + .4; P.append(tube([(sx + math.cos(a) * .24, sy + math.sin(a) * .24, -.12), (sx + math.cos(a) * .14, sy + math.sin(a) * .14, .44)], [.026, .032], frame, seed=k + 30, sides=7))
zz = .5
for t, c, rz in ((.07, 0, 14), (.05, 3, -9), (.065, 6, 24)): sd += 3; book(0, 0, t, .3, .23, 0, c, at(sx - .02, sy, zz + t / 2, rz=rz) @ at(-.15, -.115, 0) @ at(ry=90), sd); zz += t + .003
for s in (-1, 1):                                                                               # open book, pages curling
    bm = bmesh.new(); T = at(sx, sy, zz + .012, rz=24); g = [[bm.verts.new((s * u * .165, v * .22 - .11, .045 * math.sin(min(1, u * 1.5) * math.pi) * (1 - .4 * u) + .004)) for v in (0, 1)] for u in [j / 7 for j in range(8)]]
    for a, b in zip(g, g[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = finish(bm, pg, T, 6 + s); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .018; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='s'); P.append(o)
P.append(slab((.36, .25, .01), cov[7], at(sx, sy, zz + .004, rz=24), seed=8, cuts=(0, 0, 0), edge=.003))
bx, by = -1.95, -.62                                                                            # basket of rolled maps
P.append(lathe([(.2, -.05), (.24, .1), (.27, .3), (.255, .46), (.275, .48), (.26, .5), (.235, .47), (.235, .12)], wick, at(bx, by, 0), sides=20, rough=.008))
for k in range(9): P.append(tube([(bx + math.cos(a) * (.232 + .042 * math.sin(k / 9 * 2.6) + (.012 if j % 2 else -.004)), by + math.sin(a) * (.232 + .042 * math.sin(k / 9 * 2.6) + (.012 if j % 2 else -.004)), .03 + k * .052) for j, a in enumerate([q / 20 * math.tau for q in range(21)])], .018, wick, seed=k, sides=5))
for k in range(6): a = k * 1.1; e = R.uniform(.12, .22); P.append(tube([(bx + math.cos(a) * .06, by + math.sin(a) * .06, .1), (bx + math.cos(a) * e, by + math.sin(a) * e, R.uniform(.72, .95))], R.uniform(.026, .036), pg, seed=k + 40, sides=9)); 
P.append(tube([(-W + .05, -.42, 3.02), (-W - .16, -.62, 3.12), (-W - .22, -.8, 3.08)], [.026, .022, .016], fe, sides=6)); LP, glass = lantern(at(-W - .22, -.8, 3.06), tin, fe, 1.0); P += LP
o = join(P); print('tris', tri_count(o)); unwrap(o, 66, .0012, weight=lambda c: .55 if c.y > .2 or c.z > TOP + .15 else 1.0); bake(o, 'library_nook', 2048, aodist=.35)
n = tri_count(o); export('library_nook', dict(lod0=o, lod1=low_from(o, 9000, 'l1'), lod2=low_from(o, 2400, 'l2'), glow=glass), 'library_nook', size=2.4, near=9, lamps=(-W - .22, -.8, 2.72)); review(o, 'library_nook', 'library_nook', extra=[glass], dist=.62)
