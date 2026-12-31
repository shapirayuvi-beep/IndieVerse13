"""Two neighbours of the neon street, each made of what their game is made of. Heron, an otter of shiny vinyl with stitched pockets, from a game about sailing between islands. Oswin, an owl of felt and soft
feathers with a small lamp on a bent hat and two moths that follow it, from a game about a caravan at night. Old Ember has no bones and is made in godot/tools/neon_folk.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import dressed, neonwear
from dressed import *
reset(); small(); neonwear.paints(); from neonwear import *
F = Folk('folk_neon2', 'biped')
def vinyl(name, base, dark, light, spots=()):
    """one smooth colour, and fields of others with a sharp edge, like a toy one can blow up"""
    p = Paint(name); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), .15, .7), .6), lin(base), lin(dark))
    for q, r, col, _ in spots:
        d = p.n('VectorMath', operation='SUBTRACT'); p.put(d.inputs[0], p.pos()); p.put(d.inputs[1], q); e = p.n('VectorMath', operation='MULTIPLY'); p.put(e.inputs[0], d.outputs[0]); r3 = r if hasattr(r, '__len__') else (r, r, r); p.put(e.inputs[1], tuple(1 / v for v in r3))
        l = p.n('VectorMath', operation='LENGTH'); p.put(l.inputs[0], e.outputs[0]); c = p.mix(p.math('SUBTRACT', 1.0, p.ramp(l.outputs['Value'], .97, 1.03)), c, lin(col))
    p.col, p.rough = c, .17; return p
real = dressed.coatfur, dressed.furry; dressed.coatfur, dressed.furry = vinyl, lambda *a, **k: None
head = otter(F, 'otter', '#8a5136', '#4e2a22', '#c98a5a', '#ffe2bd'); skin = vinyl('paw', '#6d3f2e', '#3e221c', '#a06a48').m
paws = hands(F, 'otter_h', skin, furred=False); rudder = [F.add('otter_t', blob([((r, r * .62, r * 1.05), (x, y, z)) for x, y, z, r in curve([(0, .16, .5, .075), (0, .27, .4, .08), (0, .39, .27, .072), (0, .5, .16, .056), (0, .6, .12, .034)], 22)], PAINTS['otter_fur'].m, .008, 3), 'tail', 300)]
dressed.coatfur, dressed.furry = real
yellow = flat('oilyellow', '#ffb52e', .2).m; navy = flat('oilnavy', '#27345e', .3).m; thread = flat('stitch', '#ffe9c4', .8).m; brassm = iron('brassn', '#c9973f', '#ffdf94', '#6f5a34', rusty=.1, metal=.8).m; chart = flat('chart', '#efe3c8', .8).m
# ---- Heron
jacket = [F.add('oil', shell([(.45, .226, .212, 0), (.49, .222, .208, 0), (.62, .204, .19, -.002), (.76, .197, .181, -.008), (.88, .186, .156, -.004), (.98, .16, .126, 0), (1.05, .116, .104, .004), (1.1, .094, .092, .01)], A, .006, 6, gather=.95, seed=8, wall=.02), 'torso', 700, 1), F.add('oilhem', tube([(cos(a) * .228, sin(a) * .214, .462) for a in [k / 60 * tau for k in range(61)]], .009, thread, sides=6), 'torso', 260)]
def vest():
    """a life jacket: soft rolls all round the chest, a slit in front"""
    b = curve([(.56, .216, .2, -.002), (.7, .212, .197, -.006), (.84, .2, .177, -.008), (.95, .178, .146, -.004), (1.0, .156, .126, 0)], 60); P = []
    for i in range(25): z = .56 + .44 * i / 24; r = [np.interp(z, b[:, 0], b[:, c]) for c in (1, 2, 3)]; p = .02 * abs(sin(math.pi * i / 6)) ** .5; P.append((z, r[0] + p, r[1] + p, r[2]))
    return shell(P, B, .002, 9, gather=.56, seed=4, rows=60, wall=.02)
v_ = [F.add('vest', vest(), 'torso', 1000, 2)]
belt_ = [F.add('vestbelt', join([strap(ring(z, .236, .221, -.004, 48, .002), .026, navy, .01, 64) for z in (.65, .846)] + [slab((.05, .02, .04), brassm, at(0, -.238, z), cuts=(0, 0, 0), edge=.006) for z in (.65, .846)] + [tube(curve([(0, -.226, .57, 0), (0, -.226, .72, 0), (0, -.205, .85, 0), (0, -.15, .98, 0)], 24)[:, :3].tolist(), .011, navy, sides=8)]), 'torso', 420)]
def pocket(x, z, sz):
    M = at(x, -.222, z, rz=math.degrees(math.atan2(x, .3)) * 1.1, rx=6); P = [slab((sz, .022, sz), navy, M, cuts=(3, 0, 3), edge=.008, segs=2, seed=3), slab((sz * 1.06, .028, sz * .3), navy, M @ at(0, -.002, sz * .42), cuts=(3, 0, 1), edge=.007, segs=2)]
    for i in range(13): a = i / 12; t = [(-.5 + 0 * a, .5 - 3 * a), (-.5 + 3 * (a - 1 / 3), -.5), (.5, -.5 + 3 * (a - 2 / 3))][min(2, int(a * 3))]; P.append(tube([M @ V3((t[0] * sz * .86 - .004, -.014, t[1] * sz * .86 - .004)), M @ V3((t[0] * sz * .86 + .004, -.014, t[1] * sz * .86 + .004))], .0028, thread, sides=5))
    return P
pk_ = [F.add('pockets', join(pocket(-.115, .525, .1) + pocket(.115, .525, .1)), 'torso', 380)]
compass = [F.add('compass', join([lathe([(.036, 0), (.042, .004), (.042, .016), (.034, .02)], brassm, at(.075, -.262, .78, rx=84), sides=26), tube([(.075, -.262, .82), (.05, -.2, .95), (.02, -.155, 1.03)], .005, thread, sides=5)]), 'torso', 200), F.add('dial', join([lathe([(.031, 0), (.031, .003), (0, .004)], cyan, at(.075, -.281, .782, rx=84), sides=20), slab((.007, .006, .044), red, at(.075, -.287, .783, ry=32), cuts=(0, 0, 0), edge=.001)]), 'torso', 90, 3, share=.6)]
slv = arms(F, 'oilsleeve', A, 1, cuff=navy, r=(.08, .072, .064), cuffw=.008); trs = legs(F, 'oiltrousers', navy, 0, r=(.106, .096, .086)); wel = boots(F, 'wellies', yellow, rubber, k=1.1, high=.09)
def souwester():
    """a rain hat with a long brim behind"""
    bm = bmesh.new(); g = []; n = 64
    for r, z, back in ((.0, 1.47, 0), (.05, 1.468, 0), (.1, 1.45, 0), (.138, 1.41, 0), (.15, 1.37, 0), (.158, 1.352, .1), (.185, 1.342, .5), (.21, 1.328, 1), (.215, 1.318, 1)):
        g.append([bm.verts.new((cos(a) * max(.001, r) * 1.04, sin(a) * r + .012 + back * .05 * max(0, sin(a)), z - back * .05 * max(0, sin(a)) + back * .02 * max(0, -sin(a)))) for a in [i / n * tau for i in range(n)]])
    for u, v in zip(g, g[1:]):
        for j in range(n): bm.faces.new((u[j], u[(j + 1) % n], v[(j + 1) % n], v[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); thicken(bm, .012); return join([finish(bm, yellow, None, 3), tube([(cos(a) * .165, sin(a) * .16 + .014, 1.356) for a in [k / 48 * tau for k in range(49)]], .011, navy, sides=8)])
hat = [F.add('souwester', souwester(), 'head', 560, share=1.2)]
roll = [F.add('chart', join([lathe([(.0, 0), (.04, 0), (.04, .42), (0, .42)], chart, at(-.2, .245, .68, ry=43), sides=24)] + [strap([(s * .1, .2, .98), (s * .115, .06, 1.08), (s * .12, -.07, 1.06), (s * .13, -.18, .93)], .03, navy, .012) for s in (-1, 1)] + [tube([(p[0] + sin(math.radians(-47)) * 0 + cos(a) * .044 * .7, .245 + sin(a) * .044, p[1] - cos(a) * .044 * .7) for a in [k / 20 * tau for k in range(21)]], .008, red, sides=6) for p in ((-.11, .78), (.0, .88))]), 'chest', 420)]
light_line = [F.add('chartlight', join([lathe([(.0415, z), (.043, z + .006), (.0415, z + .012)], cyan, at(-.2, .245, .68, ry=43), sides=22) for z in (.02, .39)]), 'chest', 120, 3, share=.4)]
F.figure('heron', head + paws + rudder + jacket + v_ + belt_ + pk_ + compass + slv + trs + wel + hat + roll + light_line)
# ---- Oswin
oh = owl(F, 'owl', '#a58abf', '#5f4a80', '#d9c4ea', '#fff0dc'); wing = fur('owl_wing', '#8f74ac', '#58447a', '#c6b0dc', bump=.005).m; felt = cloth('felt', '#4a3f78', bump=.006).m; pillow = cloth('pillow', '#f1dfc8').m; stripe = cloth('blanket', '#d8794f', '#f0c27a', stripes=90).m
ohd = hands(F, 'owl_h', wing, fingers=3); off = feet(F, 'owl_f', fur('owl_foot', '#d99a4a', '#8f5f2c', '#ffc880', bump=.003).m, long=1.15)
robe = [F.add('robe', shell([(.12, .272, .255, 0), (.16, .266, .248, 0), (.34, .23, .214, 0), (.55, .194, .178, 0), (.7, .183, .169, -.006), (.86, .18, .154, -.006), (.98, .158, .127, 0), (1.05, .112, .102, .004), (1.1, .086, .086, .01)], A, .019, 8, gather=.95, seed=5, wall=.02), 'coat', 1050, 1)]
def feathers():
    """a short cape of soft feathers: three rows, each ends in round tips"""
    P = []
    for row, (z, r, l, n) in enumerate(((.93, .2, .17, 22), (.98, .165, .14, 19), (1.03, .125, .11, 15))):
        bm = bmesh.new(); g = []; J = n * 10
        for j in range(J):
            a = j / J * tau; q = abs(sin(a * n / 2 + row)); tip = q ** .5; col = []
            for i in range(9): u = i / 8; w = r + .062 * u + .008 * q * u + .012 * sin(u * 3); col.append(bm.verts.new((cos(a) * w * 1.03, sin(a) * w * .88 + .002, z - u * l * (.72 + .28 * tip))))
            g.append(col)
        for j in range(J):
            for i in range(8): bm.faces.new((g[j][i], g[(j + 1) % J][i], g[(j + 1) % J][i + 1], g[j][i + 1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); thicken(bm, .012); P.append(finish(bm, PAINTS['owl_fur'].m if row == 1 else wing, None, row))
    return join(P)
cape = [F.add('cape', feathers(), 'chest spine uarmL uarmR', 1700, share=1.3)]
os_ = arms(F, 'widesleeve', A, 1, r=(.084, .084, .076), cuffw=.034, cuff=B, seed=9); neck = scarf(F, 'bigscarf', B, 2, .125, 1.07, .3)
def tall_hat():
    """felt, wide, its point bent down by the weight of the lamp"""
    k = curve([(0, .012, 1.392, .15), (0, .018, 1.46, .135), (.01, .035, 1.56, .098), (.05, .06, 1.655, .062), (.125, .06, 1.695, .036), (.2, .03, 1.665, .018)], 40); bm = bmesh.new(); g = []; n = 60
    for i in range(n): a = i / n * tau; g.append([bm.verts.new((cos(a) * (.138 + .15 * u) * 1.03, sin(a) * (.135 + .145 * u) + .012, 1.4 + .006 * sin(a * 3 + 1) * u - .035 * u * u + .018 * sin(a * 2 + .8) * u)) for u in (0, .2, .45, .7, .9, 1)])
    for i in range(n):
        for j in range(5): bm.faces.new((g[i][j], g[(i + 1) % n][j], g[(i + 1) % n][j + 1], g[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); thicken(bm, .013)
    return join([tube(k[:, :3].tolist(), (k[:, 3] + .003 * np.sin(np.arange(40) * .9)).tolist(), felt, sides=30, rough=.004), finish(bm, felt, None, 6)])
th = [F.add('tallhat', tall_hat(), 'head', 800, share=1.3), F.add('hatband', strap(ring(1.425, .147, .147, .014, 44, .002), .036, B, .009, 50), 'head', 200, 2)]
L0 = (.212, .022, 1.545)
lamp = [F.add('hatlamp', join([tube([(.2, .03, 1.665), (.21, .024, 1.64)], .004, brassm, sides=5), lathe([(.006, .085), (.03, .072), (.036, .06), (.034, .056)], brassm, at(*L0), sides=18), lathe([(0, -.012), (.032, -.008), (.036, .002), (.03, .008)], brassm, at(*L0), sides=18)] + [tube([(L0[0] + cos(a) * .033, L0[1] + sin(a) * .033, L0[2] + z) for z in (.004, .06)], .003, brassm, sides=5) for a in (.4, 1.97, 3.54, 5.1)]), 'head', 260, share=.7), F.add('hatflame', lathe([(.012, .004), (.027, .016), (.03, .032), (.026, .05), (.01, .058)], flat('lampglow', '#ffd98a', .5).m, at(*L0), sides=16), 'head', 90, 3, share=.6)]
def moth(x, y, z, r, s):
    M = at(x, y, z, rz=r, rx=20); P = [ball((.006, .014, .006), white, M, seg=8)]
    for q in (-1, 1): P += [slab((.03 * s, .024 * s, .002), white, M @ at(q * .018 * s, -.004, .006, ry=-q * 34, rz=q * 18), cuts=(0, 0, 0), edge=.001, rough=0), slab((.021 * s, .02 * s, .002), amber, M @ at(q * .014 * s, .014, .004, ry=-q * 26, rz=-q * 20), cuts=(0, 0, 0), edge=.001, rough=0)]
    return P
moths = [F.add('moths', join(moth(.29, -.03, 1.6, 40, 1.5) + moth(.15, -.07, 1.53, -30, 1.2) + moth(-.16, -.02, 1.445, 12, 1.3)), 'head', 160, 3, share=.5)]
def bedroll():
    P = [lathe([(0, -.24), (.07, -.24), (.085, -.225), (.085, .225), (.07, .24), (0, .24)], stripe, at(0, .245, .74, ry=90), sides=30, rough=.004), blob([((.2, .06, .1), (0, .235, .915)), ((.06, .045, .05), (.15, .235, .97)), ((.06, .045, .05), (-.15, .235, .97)), ((.06, .045, .05), (.15, .235, .86)), ((.06, .045, .05), (-.15, .235, .86))], pillow, .008, 5)]
    return join(P + [tube([(x, .245 + cos(a) * .092, .74 + sin(a) * .092) for a in [k / 28 * tau for k in range(29)]], .011, rubber, sides=6) for x in (-.13, .13)] + [strap([(s * .1, .19, .97), (s * .115, .07, 1.06), (s * .12, -.06, 1.05), (s * .14, -.15, .93), (s * .17, -.1, .78), (s * .185, .06, .72), (s * .13, .2, .72)], .03, rubber, .02) for s in (-1, 1)])
br = [F.add('bedroll', bedroll(), 'chest', 800)]
book = [F.add('book', join([slab((.035, .12, .15), flat('cover', '#2f7f86', .5).m, at(.262, -.02, .56, ry=-7), cuts=(0, 1, 1), edge=.006, segs=2), slab((.026, .114, .142), chart, at(.264, -.027, .56, ry=-7), cuts=(0, 0, 0), edge=.002)]), 'spine hips', 140)]
F.figure('oswin', oh + ohd + off + robe + cape + os_ + neck + th + lamp + moths + br + book)
F.done(1024, dist=.95)
