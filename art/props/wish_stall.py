"""The wishlist stand: a market stall of crooked poles with a faded striped awning that sags between its rafters. On the counter and the shelf
stand things people wish for (toy rocket, jars of light, boxes with ribbon, a small globe), and paper wishes hang on strings. Front -Y, 3.3 m wide."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(17); P = []; G = []
pole = wood('pole', '#75624d', '#3a2f26', '#9d8a70', bump=.007).m; plank = wood('plank', '#86694a', '#43322a', '#b1956d', mossy=True).m; blue = wood('blue', '#86694a', '#43322a', '#b1956d', paint='#4f7f83', worn=.62).m
red = cloth('red', '#b04a3c').m; cream = cloth('cream', '#e0d0a8').m; rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004).m; st = stone('stone', '#7c8088', '#464a55', '#b0b1ae', settled=True).m
fe = iron('iron').m; tin = iron('tin', '#7c5a34', '#d0a566', '#4f6a58', rusty=.35, metal=.65).m; pg = paper().m; pg2 = paper('pink', '#d9a48c').m; pg3 = paper('mint', '#a9c0a0').m; glz = [flat('glz%d' % i, c, .3).m for i, c in enumerate(('#3f6f7c', '#a8623c', '#7a8a4a', '#6a4a72'))]
toy = wood('toy', '#b79464', '#5e432c', '#d8bf92', paint='#c04a36', worn=.4).m; toyc = wood('toyc', '#b79464', '#5e432c', '#d8bf92', paint='#e6d8b4', worn=.4).m; gift = [cloth('gift%d' % i, c).m for i, c in enumerate(('#3d6675', '#c08a34', '#8a4b66', '#6d8a52'))]
HF, HB, YF, YB = 2.42, 3.12, -.95, .85; W = 1.86
prof = lambda u, x: (YB + .1 - u * (YB - YF + .62), HB + .22 - u * (HB - HF + .24) - .10 * math.sin(math.pi * u) * (1 + .5 * math.sin(x * 2.2)) - .035 * abs(math.sin(x * math.pi / 1.24)) * (1 + u))      # the awning, sagging between its rafters
for x in (-1.55, 1.55):
    for y, h, r in ((YF, HF, .068), (YB, HB, .075)):
        b = R.uniform(-.05, .05); P.append(tube([(x + b, y, -.5), (x - b * .4, y + .02, h * .4), (x + b * .7, y, h * .8), (x, y, h + .03)], [r * 1.2, r * 1.05, r, r * .85], pole, seed=int(x * 7 + y * 3) + 40, sides=8, rough=.012)); P.append(setmoss(slab((.34, .3, .22), st, at(x + .02, y - .03, .0, rz=x * 20 + y * 30), seed=int(x * 5 + y * 9) + 60, cuts=(2, 2, 1), edge=.05, rough=.02, chips=.08), .8))
    P.append(tube([(x, YF, 1.9), (x * .985, -.2, 2.62)], .035, pole, seed=int(x) + 5, sides=6, rough=.006))
def lash(c, ax='y'):                                                                 # rope lashings where poles cross
    for k in range(4): P.append(tube([(c[0] + math.cos(a) * .088 if ax != 'x' else c[0] + (k - 1.5) * .024, c[1] + math.sin(a) * .088, c[2] + ((k - 1.5) * .024 if ax != 'x' else math.cos(a) * .088)) for a in [j / 10 * math.tau for j in range(11)]], .014, rope, seed=k, sides=5))
for y, z in ((YF, HF), (YB, HB)):
    P.append(tube([(-1.85, y - .07, z + .01), (-.6, y - .07, z - .035), (.6, y - .07, z - .03), (1.85, y - .07, z + .02)], .048, pole, seed=int(z * 5), sides=8, rough=.008))
    for x in (-1.55, 1.55): lash((x, y - .02, z))
P.append(slab((.05, .62, 3.36), plank, at(0, YF + .16, 1.0, ry=90), seed=1, cuts=(0, 2, 6), edge=.014, rough=.006, bend=.02, chips=.04)); P.append(slab((.045, .09, 3.4), plank, at(0, YF - .17, .955, ry=90), seed=2, cuts=(0, 0, 5), edge=.01, rough=.004))
x = -1.6
while x < 1.58:                                                                      # counter front: painted boards, one loose
    w = R.uniform(.18, .27); w = min(w, 1.6 - x); loose = abs(x + .5) < .12; P.append(slab((w - .012, .032, .9 - R.uniform(0, .05)), blue, at(x + w / 2, YF - .1, .5, ry=5 if loose else R.uniform(-.7, .7)), seed=int(x * 50) + 200, cuts=(1, 0, 3), edge=.007, rough=.004, chips=.03))
    for zz in (.2, .8): P.append(lathe([(.013, 0), (.009, .006)], fe, at(x + w / 2, YF - .118, zz, rx=90), sides=6))
    x += w
for z in (1.05, 1.72, 2.36): P.append(slab((.04, .34, 3.05), plank, at(0, YB - .2, z, ry=90), seed=int(z * 9), cuts=(0, 1, 5), edge=.01, rough=.004, bend=.012))
x = -1.5
while x < 1.5: w = R.uniform(.2, .32); P.append(slab((w - .02, .024, 2.35 - R.uniform(0, .1)), plank, at(x + w / 2, YB + .02, 1.5), seed=int(x * 40) + 300, cuts=(1, 0, 3), edge=.005, rough=.004)); x += w
n = 11
for i in range(n):
    x0, x1 = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n; bm = bmesh.new(); rows = []
    for j in range(13):
        u = j / 12; rows.append([bm.verts.new((x, *(lambda q: (q[0], q[1]))(prof(u, x)))) for x in [x0 + (x1 - x0) * k / 3 for k in range(4)]])
    for j in range(1, 5):                                                            # the hanging front edge ends in a scallop and stirs in the wind
        rows.append([bm.verts.new((x, prof(1, x)[0] - .02 - .05 * math.sin(j * .7 + x * 4), prof(1, x)[1] - .075 * j * (.62 + .55 * math.sin(math.pi * (.12 + .76 * k / 3)))) ) for k, x in enumerate([x0 + (x1 - x0) * k / 3 for k in range(4)])])
    for a, b in zip(rows, rows[1:]):
        for k in range(3): bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = finish(bm, (red, cream)[i % 2], None, i); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .016; m.offset = 0; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='s'); P.append(o)
for x in (-1.24, 0, 1.24): P.append(tube([(x, prof(j / 8, x)[0], prof(j / 8, x)[1] - .045) for j in range(9)], .028, pole, seed=int(x) + 30, sides=6, rough=.005))
def rocket(M):
    P.append(lathe([(.03, .05), (.075, .09), (.1, .2), (.095, .32), (.055, .44), (.01, .53)], toyc, M, sides=14)); P.append(lathe([(.0945, .335), (.07, .41), (.04, .475), (.01, .545)], toy, M @ Matrix.Scale(1.03, 4), sides=14)); P.append(lathe([(.04, .02), (.05, .05), (.03, .08)], tin, M, sides=10))
    for k in range(3): P.append(slab((.1, .018, .16), toy, M @ at(rz=k * 120 + 20) @ at(.11, 0, .1, ry=-18), seed=k, cuts=(1, 0, 1), edge=.008))
    P.append(lathe([(.028, 0), (.034, .006), (.028, .014)], tin, M @ at(0, -.092, .3, rx=90), sides=10))
def jar(M, c, h=.2, r=.075, glow=False):
    (P.append(lathe([(r * .8, 0), (r, .02), (r * 1.05, h * .6), (r * .72, h * .88), (r * .76, h)], c, M, sides=14, rough=.002)) if not glow else G.append(lathe([(r * .8, 0), (r, .02), (r * 1.05, h * .6), (r * .72, h * .88)], bpy.data.materials.new('g'), M, sides=12)))
    P.append(lathe([(r * .82, h * .88), (r * .86, h * .92), (r * .84, h * 1.06), (r * .3, h * 1.12)], tin if glow else pole, M, sides=12, rough=.002))
def box_(M, c, s, rib):
    P.append(slab(s, c, M @ at(0, 0, s[2] / 2), seed=int(s[0] * 99), cuts=(1, 1, 1), edge=.012, rough=.004)); P.append(slab((s[0] + .008, .035, s[2] + .008), rib, M @ at(0, 0, s[2] / 2), cuts=(0, 0, 0), edge=.003)); P.append(slab((.035, s[1] + .008, s[2] + .008), rib, M @ at(0, 0, s[2] / 2), cuts=(0, 0, 0), edge=.003))
    for sgn in (-1, 1): P.append(tube([(sgn * math.sin(a) * .07, 0, s[2] + .012 + .035 * (1 - math.cos(a * 1.0))) for a in [j / 8 * math.pi for j in range(9)]] + [(0, .01, s[2] + .012)], .012, rib, M, sides=5))
C = 1.028; y0 = YF + .16
rocket(at(-1.2, y0, C, rz=20)); box_(at(-.72, y0 + .03, C, rz=12), gift[0], (.32, .26, .2), cream); box_(at(-.70, y0 + .04, C + .205, rz=-14), gift[2], (.2, .19, .13), pg); jar(at(-.32, y0 - .06, C), None, .24, .085, True); jar(at(-.12, y0 + .1, C), glz[1])
P.append(slab((.5, .36, .025), pg, at(.38, y0 - .02, C + .012, rz=-8), seed=3, cuts=(2, 1, 0), edge=.003, rough=.006)); P.append(tube([(.56, y0 + .06, C + .034), (.42, y0 - .1, C + .04)], .008, toy, sides=5)); P.append(lathe([(.034, 0), (.04, .03), (.022, .05)], glz[3], at(.68, y0 + .08, C), sides=10))                                  # the wish book, a pen and ink
box_(at(1.18, y0 + .02, C, rz=-20), gift[1], (.26, .24, .24), red); jar(at(.93, y0 - .08, C), None, .19, .07, True)
for z, row in ((1.075, 'JBJGRJ'), (1.745, 'GJBJJB')):
    for k, c in enumerate(row):
        M = at(-1.25 + k * .5 + R.uniform(-.06, .06), YB - .2 + R.uniform(-.04, .04), z, rz=R.uniform(-25, 25))
        if c == 'J': jar(M, glz[(k + int(z * 3)) % 4], R.uniform(.18, .3), R.uniform(.07, .1))
        elif c == 'B': box_(M, gift[(k + int(z)) % 4], (R.uniform(.2, .3), .22, R.uniform(.16, .28)), (cream, red)[k % 2])
        elif c == 'R': rocket(M)
        else: P.append(ball((.13, .13, .13), glz[0], M @ at(0, 0, .22, ry=20), seg=16)); P.append(tube([(math.cos(a) * .15, 0, .22 + math.sin(a) * .15) for a in [j / 12 * math.pi - math.pi / 2 for j in range(13)]], .01, tin, M, sides=5)); P.append(lathe([(.09, 0), (.08, .02), (.02, .035), (.018, .08)], tin, M, sides=12))
P.append(slab((.42, .3, .3), plank, at(-.9, YB - .2, 2.53, rz=6), seed=71, cuts=(1, 1, 1), edge=.015)); P.append(tube([(.2 + .5 * t, YB - .2 + .04 * math.sin(t * 5), 2.45) for t in (0, .3, .7, 1)], .07, gift[3], seed=9, sides=10, rough=.01)); P.append(tube([(.25 + .5 * t, YB - .22, 2.57) for t in (0, .5, 1)], .06, red, seed=10, sides=10, rough=.01))
for row, (y, z, dz) in enumerate(((YF - .03, 2.06, .10), (-.1, 2.5, .12))):                # wishes on strings
    line = lambda t: (-1.5 + 3 * t, y, z - dz * 4 * t * (1 - t)); P.append(tube([line(j / 14) for j in range(15)], .006, rope, sides=4))
    for k in range(9):
        if R.random() < .12: continue
        c = line((k + .7) / 9.4); L = R.uniform(.15, .23); P.append(slab((R.uniform(.09, .13), .006, L), (pg, pg, pg2, pg3)[R.randrange(4)], at(c[0], c[1], c[2] - .005, rx=R.uniform(-14, 14), rz=R.uniform(-28, 28), ry=R.uniform(-6, 6)) @ at(0, 0, -L / 2), seed=k + row * 20, cuts=(1, 0, 2), edge=.001, rough=.006))
P.append(tube([(1.55, YF - .02, 2.2), (1.72, YF - .16, 2.3), (1.8, YF - .24, 2.25)], [.022, .018, .013], fe, sides=6)); LP, glass = lantern(at(1.8, YF - .24, 2.24), tin, fe, .95); P += LP; G.append(glass)
for x, y, s in ((-1.95, .1, .5), (-1.92, .62, .42)): P.append(setmoss(slab((s, s, s * .8), plank, at(x, y, s * .36, rz=x * 9 + y * 30), seed=int(s * 99), cuts=(2, 2, 2), edge=.012, rough=.004), .4))
o = join(P); print('tris', tri_count(o)); unwrap(o, 66, .0012, weight=lambda c: .6 if c.y > .85 or c.z < 0 else 1.0); bake(o, 'wish_stall', 2048, aodist=.35); g = join(G)
export('wish_stall', dict(lod0=o, lod1=low_from(o, 9000, 'l1'), lod2=low_from(o, 2400, 'l2'), glow=g), 'wish_stall', size=2.4, near=9, lamps=(1.8, YF - .24, 1.93)); review(o, 'wish_stall', 'wish_stall', extra=[g], dist=.62)
