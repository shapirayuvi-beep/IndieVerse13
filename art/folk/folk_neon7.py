"""Miss Pane, an owl of frosted glass who looks after the Archive, from a game in which every street has a second one behind the mirror: a long coat with a border of coloured panes, a cape of glass
feathers, round spectacles on a chain, a ring of keys that open nothing and two books under the arm."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import dressed, neonwear
from dressed import *
reset(); small(); neonwear.paints(); from neonwear import *
F = Folk('folk_neon7', 'biped')
def frosted(name, base, dark, light, spots=()):
    """glass that was breathed on: deep colour in the hollows, pale on top"""
    p = Paint(name); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), .1, .75), .75), lin(light), lin(dark))
    for q, r, col, _ in spots:
        d = p.n('VectorMath', operation='SUBTRACT'); p.put(d.inputs[0], p.pos()); p.put(d.inputs[1], q); e = p.n('VectorMath', operation='MULTIPLY'); p.put(e.inputs[0], d.outputs[0]); r3 = r if hasattr(r, '__len__') else (r, r, r); p.put(e.inputs[1], tuple(1 / v for v in r3))
        l = p.n('VectorMath', operation='LENGTH'); p.put(l.inputs[0], e.outputs[0]); c = p.mix(p.math('SUBTRACT', 1.0, p.ramp(l.outputs['Value'], .9, 1.08)), c, lin(col))
    p.col, p.rough = c, .2; return p
real = dressed.coatfur, dressed.furry; dressed.coatfur, dressed.furry = frosted, lambda *a, **k: (lambda co, nr, g, r: co)
oh = owl(F, 'owl', '#9fd6e6', '#4f8fb0', '#d6f4fb', '#fdfbf2'); dressed.coatfur, dressed.furry = real
wing = frosted('glasswing', '#8cc8dc', '#4682a6', '#c8ecf6').m; gold = iron('goldn', '#d9a94a', '#ffe7a8', '#7d602f', rusty=.05, metal=.8).m; cream = cloth('blousen', '#fbf0dc').m
ohd = hands(F, 'owl_h', wing, fingers=3, furred=False); off = feet(F, 'owl_f', flat('glassfoot', '#e8b25c', .25).m, long=1.1)
robe = [F.add('robe', shell([(.13, .262, .246, 0), (.17, .256, .24, 0), (.34, .222, .208, 0), (.52, .19, .175, 0), (.68, .18, .166, -.006), (.84, .176, .152, -.006), (.97, .154, .125, 0), (1.05, .11, .1, .004), (1.1, .086, .086, .01)], A, .008, 9, gather=.95, seed=3, wall=.02), 'coat', 1000, 1)]
def panes():
    """a border of stained glass round the hem, held by lead"""
    P = []; n = 22; cols = [cyan, pink, amber, lime, violet] if 'violet' in globals() else [cyan, pink, amber, lime]
    for i in range(n):
        a = i / n * tau; q = a + tau / n / 2; r = .262
        P.append(slab((.058, .012, .07 + .018 * (i % 3)), cols[(i * 2) % len(cols)], at(cos(q) * r, sin(q) * r * .94, .2, rz=math.degrees(q) + 90, rx=-4), cuts=(0, 0, 0), edge=.004))
    return join(P)
hem = [F.add('panes', panes(), 'coat', 420, 3, share=.9), F.add('lead', join([tube([(cos(a) * r, sin(a) * r * .94, z) for a in [k / 60 * tau for k in range(61)]], .006, gold, sides=6) for z, r in ((.15, .268), (.252, .25))]), 'coat', 300)]
blouse = [F.add('blouse', shell([(.8, .125, .165, -.014), (.95, .11, .138, -.008), (1.05, .088, .108, -.002)], cream, .004, 10, gather=.3, seed=6, wall=.008), 'torso', 220)]
def feathers():
    """three rows of long glass feathers, each one of a single cut"""
    P = []
    for row, (z, r, l, n, mat) in enumerate(((.95, .2, .19, 15, wing), (1.0, .165, .15, 13, PAINTS['owl_fur'].m), (1.045, .125, .1, 11, wing))):
        for i in range(n):
            a = (i + .5 * (row % 2)) / n * tau
            if abs(math.atan2(sin(a + math.pi / 2), cos(a + math.pi / 2))) < .3: continue                                  # open in front
            P.append(slab((.075 - .008 * row, .012, l), mat, at(cos(a) * (r + .03), sin(a) * (r + .03) * .88, z - l / 2, rz=math.degrees(a) + 90, rx=-16), cuts=(1, 0, 2), edge=.02, segs=2, seed=i))
    return join(P)
cape = [F.add('cape', feathers(), 'chest spine uarmL uarmR', 1500, share=1.2)]
slv = arms(F, 'sleeve', A, 1, r=(.08, .074, .066), cuffw=.02, cuff=B, seed=7); neck = scarf(F, 'collar', B, 2, .112, 1.07, .12)
def spectacles():
    P = []
    for s in (-1, 1): P += [tube([(s * .066 + cos(a) * .058, -.182 + .012 * abs(cos(a)), 1.285 + sin(a) * .058) for a in [k / 32 * tau for k in range(33)]], .0065, gold, sides=7), tube([(s * .124, -.17, 1.3), (s * .158, -.06, 1.315), (s * .165, .03, 1.31)], .005, gold, sides=6), tube(curve([(s * .15, -.09, 1.308, 0), (s * .18, -.06, 1.2, 0), (s * .15, -.05, 1.08, 0), (s * .1, -.14, 1.02, 0)], 20)[:, :3].tolist(), .0035, gold, sides=5)]
    return join(P + [tube([(-.01, -.186, 1.298), (0, -.19, 1.304), (.01, -.186, 1.298)], .006, gold, sides=6)])
gl = [F.add('spectacles', spectacles(), 'head', 420, share=.8)]
crest = [F.add('crest', join([slab((.03, .01, .09 + .03 * (1 - abs(i) / 2)), [cyan, pink, amber, lime, cyan][i + 2], at(i * .034, .02, 1.45 - .012 * abs(i), ry=i * 15, rx=12), cuts=(0, 0, 0), edge=.006) for i in range(-2, 3)]), 'head', 110, 3, share=.8)]
keys = [F.add('keys', join([tube([(.18 + cos(a) * .04, -.13 + sin(a) * .01, .6 + sin(a) * .04) for a in [k / 24 * tau for k in range(25)]], .005, gold, sides=6)] + [q for i in range(4) for q in (tube([(.155 + i * .017, -.14, .565 - abs(i - 1.5) * .004), (.148 + i * .022, -.147, .49)], .0055, gold, sides=6), slab((.018, .006, .018), gold, at(.152 + i * .022, -.147, .498), cuts=(0, 0, 0), edge=.002))]), 'hips spine', 260)]
paper = flat('leavesn', '#fff3df', .8).m
book = [F.add('books', join([slab((.04, .13, .17), flat('cover1', '#c2504e', .5).m, at(-.262, -.02, .6, ry=7), cuts=(0, 1, 1), edge=.006, segs=2), slab((.03, .122, .16), paper, at(-.264, -.028, .6, ry=7), cuts=(0, 0, 0), edge=.002), slab((.034, .11, .145), flat('cover2', '#e0a63f', .5).m, at(-.298, -.02, .59, ry=7), cuts=(0, 1, 1), edge=.006, segs=2)]), 'spine hips', 200)]
F.figure('pane', oh + ohd + off + robe + hem + blouse + cape + slv + neck + gl + crest + keys + book)
F.done(1024, dist=.95)
