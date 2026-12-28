"""Astra, who keeps the star shop: a small cheerful star keeper with a cloud of rose hair, a night-violet dress sewn with stars, a shawl of dusk, and a wand made from a comet's splinter."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from dressed import *
import dressed
reset(); small(); EYE, SHINE = dressed.EYE, dressed.SHINE; F = Folk('folk_astra', 'biped'); F.trim = 0.8
sk = Paint('skin'); n = sk.noise(8, detail=3); sk.col = sk.mix(sk.ramp(n, .3, .7), lin('#c98f6a'), lin('#dba67f')); wob = sk.noise(20)
for c, r, col in (((.085, -.13, 1.215), .045, '#d97c68'), ((-.085, -.13, 1.215), .045, '#d97c68'), ((0, -.19, 1.245), .022, '#dd8a70')):
    d = sk.n('VectorMath', operation='DISTANCE'); sk.put(d.inputs[0], sk.pos()); sk.put(d.inputs[1], c); sk.col = sk.mix(sk.math('MULTIPLY', sk.math('SUBTRACT', 1.0, sk.ramp(d.outputs['Value'], r * .3, r)), .75), sk.col, lin(col))
sk.rough = .6; sk.height = n; sk.depth = .001; skin = sk.m
hr = fur('hair', '#d98a9c', '#a65a72', '#f3bcc4', bump=.012).m; violet = cloth('violet', '#4d3a78').m; dusk = cloth('dusk', '#8a5a86', bump=.005).m; cream = cloth('cream', '#e2d3b4').m; gold = iron('gold', '#d0a245', '#ffe19a', '#8a6a2c', rusty=.1, metal=.85).m; boot = wood('boot', '#5a3a4a', '#33202b', '#8a6072', bump=.002).m; sole = wood('sole', '#2f2218', '#1a120c', '#54402f', bump=.002).m; lip = flat('lip', '#8a3f3c', .6).m; brow = flat('brow', '#8c4a5e', .9).m; shine = flat('starlight', '#ffe9a0', .9).m; white = flat('white', '#efe6d8', .3).m; iris = flat('iris', '#5a4694', .2).m; lash = flat('lash', '#2a1a24', .6).m
def star(r, d, M, m): 
    bm = bmesh.new(); c = [bm.verts.new((0, s * d, 0)) for s in (-1, 1)]; o = [bm.verts.new((sin(a) * (r if i % 2 == 0 else r * .46), 0, cos(a) * (r if i % 2 == 0 else r * .46))) for i, a in enumerate([k / 10 * tau for k in range(10)])]
    for i in range(10): bm.faces.new((c[0], o[i], o[(i + 1) % 10])); bm.faces.new((c[1], o[(i + 1) % 10], o[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, m, M, 1, smooth=False)
head = blob([((.142, .138, .142), (0, .0, 1.275)), ((.118, .112, .085), (0, -.03, 1.195)), ((.05, .045, .03), (0, -.105, 1.155)), ((.058, .056, .1), (0, .015, 1.11)), ((.02, .024, .018), (0, -.148, 1.24)), ((.05, .03, .035), (0, -.112, 1.185))] + two([((.052, .05, .045), (.068, -.075, 1.212)), ((.022, .02, .034), (.146, .015, 1.25), 0, 10, 0)]), skin, .0055, 6)
hd = [F.add('head', head, 'neck', 1300, share=1.8)]
P = []
for s in (-1, 1):
    c = V3((s * .058, -.118, 1.262)); P += [ball((.029, .02, .035), white, at(*c, rz=s * 16), seg=20), ball((.02, .012, .026), iris, at(c.x - s * .002, c.y - .0125, c.z - .001, rz=s * 16), seg=16), ball((.0125, .008, .017), EYE, at(c.x - s * .002, c.y - .0185, c.z - .001, rz=s * 16), seg=12), ball((.006, .004, .007), SHINE, at(c.x - .007, c.y - .024, c.z + .012), seg=8)]
    P.append(line([(c.x - s * .03, c.y - .008, c.z + .022), (c.x, c.y - .019, c.z + .037), (c.x + s * .031, c.y + .0, c.z + .022), (c.x + s * .041, c.y + .006, c.z + .03)], .0052, lash)); P.append(line([(c.x - s * .024, c.y - .012, c.z + .062), (c.x + s * .004, c.y - .014, c.z + .07), (c.x + s * .034, c.y + .006, c.z + .06)], .0058, brow))
hd += [F.add('eyes', join(P), 'head', 700, share=2.0), F.add('mouth', line([(-.03, -.139, 1.186), (-.012, -.151, 1.176), (.012, -.151, 1.176), (.03, -.139, 1.186)], .0045, lip), 'jaw head', 60, share=1.4)]
# hair like a sunset cloud: a fringe, big soft curls to the shoulders, a bun
B = [((.158, .13, .11), (0, .04, 1.345)), ((.1, .09, .085), (.02, .05, 1.475)), ((.075, .07, .06), (-.03, .03, 1.53)), ((.13, .1, .14), (0, .075, 1.22))]
for i, a in enumerate([k / 13 * math.pi * 1.5 + math.pi * .25 + math.pi / 2 * 0 for k in range(14)]):
    x, y = -cos(a + .0) * .165, 0
    t = -math.pi * .72 + i / 13 * math.pi * 1.44; B.append(((.055 + .012 * (i % 3), .055, .058 + .01 * (i % 2)), (sin(t) * .162, cos(t) * .13 + .03, 1.29 + .05 * cos(i * 2.1)))); B.append(((.05 + .01 * (i % 2), .05, .055), (sin(t) * .165, cos(t) * .135 + .035, 1.185 + .03 * sin(i * 1.7))))
for i in range(6): t = -.75 + i * .3; B.append(((.044, .032, .03), (sin(t) * .13, -.105 - .022 * cos(t * 1.5) + .02 * abs(t), 1.372 + .012 * cos(i * 2)), 0, t * 40, 0))
def curls(co, nr, g, r): return co + nr * np.array([.009 * sin(18 * noise3(p, 5) + p[2] * 45) for p in co])[:, None]
hair = [F.add('hair', blob(B, hr, .0075, 3, curls), 'head', 1700, share=1.0), F.add('pins', join([star(.034, .012, at(-.1, -.095, 1.42, rx=-20, ry=-20, rz=-32), gold), star(.024, .01, at(.12, -.05, 1.45, rx=-20, ry=14, rz=50), gold), star(.028, .01, at(.075, -.03, 1.53, rz=30), gold)] + [lathe([(.012, 0), (.014, .01), (.004, .02)], gold, at(s * .15, .0, 1.19), sides=10) for s in (-1, 1)]), 'head', 260)]
dress = [F.add('dress', shell([(.24, .3, .29, 0), (.28, .292, .28, 0), (.42, .24, .228, 0), (.56, .185, .172, 0), (.655, .142, .132, 0), (.75, .152, .144, -.006), (.86, .158, .142, -.01), (.96, .146, .118, -.002), (1.03, .11, .092, .004), (1.07, .08, .074, .008)], violet, .024, 9, gather=.655, seed=3, wall=.018), 'coat', 1300)]
under = [F.add('petticoat', shell([(.19, .268, .258, 0), (.22, .262, .25, 0), (.3, .238, .226, 0), (.42, .18, .17, 0)], cream, .012, 13, gather=.5, seed=7, rows=28, wall=.012), 'skirt', 520)]
stars = [];
from mathutils.bvhtree import BVHTree
bm = bmesh.new(); bm.from_mesh(F.dense('dress')[0].data); tree = BVHTree.FromBMesh(bm)
for i in range(26):
    a = i * 2.4; z = .29 + .62 * ((i * .618) % 1) ** 1.3; h = tree.ray_cast(V3((cos(a) * .6, sin(a) * .6, z)), V3((-cos(a), -sin(a), 0)))
    if h[0] and h[0].z < .95: d = h[1]; stars.append(star(.016 + .012 * ((i * 7) % 3) / 2, .004, Matrix.Translation(h[0] + d * .002) @ (-d).to_track_quat('Y', 'Z').to_matrix().to_4x4() @ at(ry=i * 31), gold))
sts = [F.add('sewnstars', join(stars), 'coat', 520, fine=True)]
slv = arms(F, 'sleeve', violet, 0, r=(.07, .064, .054), end=.635, cuffw=.016, cuff=cream, seed=3); hands_ = hands(F, 'hand', skin, furred=False, k=.92)
def shawl():
    bm = bmesh.new(); g = []
    for i in range(26):
        u = i / 25; row = []
        for j in range(81):
            v = j / 40 - 1; a = math.pi / 2 + v * math.pi * .78; r = .125 + .155 * u ** .5 + .014 * sin(v * 22 + 3 * u) * u; row.append(bm.verts.new((cos(a) * r * 1.02, sin(a) * r * .88 + .004, 1.06 - u * (.1 + .13 * cos(v * 1.5)) - .02 * abs(sin(a)))))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(80): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    thicken(bm, .012); return join([finish(bm, dusk, None, 5), star(.034, .014, at(0, -.148, .99, rx=-12), gold), tube(curve([(-.09, -.1, 1.02, 0), (-.03, -.14, .995, 0), (.03, -.14, .995, 0), (.09, -.1, 1.02, 0)], 16)[:, :3].tolist(), .008, gold, sides=7)])
sh = [F.add('shawl', shawl(), 'chest spine uarmL uarmR', 760)]
sash = belt(F, 'sash', dusk, gold, .655, .15, .14, 0, .055); leg = legs(F, 'stocking', cream, 0, cuff=False, r=(.075, .058, .048), tris=180); bt = boots(F, 'boots', boot, sole, k=.92, lace=cream)
def wand():
    a, b = V3((-.312, -.03, .545)), V3((-.33, -.4, .62)); return [F.add('wand', join([tube([a, a.lerp(b, .4) + V3((0, 0, .008)), a.lerp(b, .7), b], [.012, .0105, .009, .007], boot, sides=9), tube([a.lerp(b, .08), a.lerp(b, .14)], .016, gold, sides=12), tube([b - (b - a).normalized() * .03, b], .013, gold, sides=12)]), 'handR', 150), F.add('wandstar', star(.062, .022, at(b.x, b.y - .035, b.z + .012, rx=78), shine), 'handR', 40, 3)]
wd = wand()
F.figure('astra', hd + hair + under + dress + sts + hands_ + slv + sh + sash + leg + bt + wd, near=9.0)
F.done(1024, dist=1.15)
