"""Walkers of the Wildlands: a badger in a patched long coat, an otter in an oilskin, a ram in a poncho and an owl in a scholar's robe. All of them carry what they need."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from dressed import *
reset(); small(); F = Folk('folk_traveller', 'biped'); F.trim = 0.95
A = cloth('dyeA', GREY).m; B = cloth('dyeB', GREY).m; linen = cloth('linen', '#cfbf9f').m; brown = cloth('brown', '#5b4a38').m; strapm = leather('strap', '#6b4329').m; boot = wood('boot', '#4b3220', '#281910', '#7d5937', bump=.003).m; sole = wood('sole', '#2f2218', '#1a120c', '#54402f', bump=.002).m
brass = iron('brass', '#b98d3c', '#f0cf80', '#5f5a34', rusty=.2, metal=.85).m; canvas = cloth('canvas', '#a08a5c').m; olive = cloth('olive', '#6b6a45').m; straw = wood('straw', '#c4a45e', '#8a6c34', '#e4cb8c', bump=.004).m; mapm = flat('map', '#d8c9a4', .9).m; patch = cloth('patch', '#8f6a42').m; thread = flat('thread', '#d9c9a0', .9).m
H = dict(badger=badger(F, 'badger'), otter=otter(F, 'otter'), ram=ram(F, 'ram'), owl=owl(F, 'owl'))
P_ = {k: fur(k + '_paw', *c, bump=.004).m for k, c in dict(badger=('#403a35', '#241f1c', '#6a625b'), otter=('#5f4230', '#3a261b', '#8b674c'), ram=('#8a7763', '#5e4f40', '#b09c86'), owl=('#b08a4a', '#7c5e2e', '#d8b878')).items()}
hd = {k: hands(F, k + '_h', m) for k, m in P_.items()}
tr = legs(F, 'trousers', brown, 0); trB = legs(F, 'trousersB', B, 2, r=(.104, .09, .08), end=.2); bt = boots(F, 'boots', boot, sole, lace=linen); hb = boots(F, 'highboots', boot, sole, k=1.08, high=.07); of = feet(F, 'owl_f', P_['owl'], long=1.15)
sl = arms(F, 'sleeve', A, 1, cuff=A, r=(.078, .068, .06)); slw = arms(F, 'widesleeve', A, 1, r=(.082, .08, .07), cuffw=.028, cuff=B, seed=9); slL = arms(F, 'shirtsleeve', linen, 0, cuff=linen, r=(.07, .062, .052), seed=4)
def stitched(x, y, z, rz, sz, sd):
    M = at(x, y, z, rz=rz, ry=7); P = [slab((sz, .008, sz * 1.1), patch, M, seed=sd, cuts=(3, 0, 3), edge=.003, rough=.002)]
    for i in range(12): a = i / 12 * tau; q = max(abs(cos(a)), abs(sin(a))); P.append(tube([M @ V3((cos(a) / q * sz * .42, -.008, sin(a) / q * sz * .46)), M @ V3((cos(a) / q * sz * .57, -.003, sin(a) / q * sz * .61))], .0024, thread, sides=4))
    return P
coat = [F.add('coat', join([shell([(.33, .265, .245, .004), (.37, .258, .238, .004), (.47, .228, .212, .002), (.57, .196, .182, 0), (.655, .176, .162, -.004), (.76, .186, .172, -.01), (.88, .182, .152, -.006), (.98, .16, .126, 0), (1.05, .116, .104, .004), (1.105, .088, .086, .01)], A, .017, 9, gather=.655, seed=2, wall=.02), tube(curve([(.02, -.262, .335, 0), (.012, -.222, .5, 0), (.01, -.172, .655, 0), (.012, -.19, .77, 0), (.01, -.165, .9, 0), (.008, -.118, 1.04, 0)], 30)[:, :3].tolist(), .009, A, sides=8)] + stitched(-.12, -.196, .5, -30, .085, 3)), 'coat', 1150, 1)]
collar = [F.add('collar', shell([(1.03, .125, .115, .004), (1.06, .118, .11, .006), (1.1, .112, .108, .01), (1.125, .13, .125, .014), (1.1, .146, .14, .014), (1.06, .152, .142, .01)], A, .003, 5, gather=1.0, seed=3, open_=True, rows=26), 'chest', 220, 1)]
but = buttons(F, 'coatb', brass, [(.045, -.196, .72), (.045, -.194, .8), (.045, -.172, .885)]); blt = belt(F, 'belt', strapm, brass, .655, .18, .166)
def pouch(): return join([slab((.075, .045, .085), strapm, at(-.14, -.135, .6, rz=-42), cuts=(3, 2, 3), edge=.012, segs=3, seed=4), slab((.08, .05, .035), strapm, at(-.142, -.138, .632, rz=-42), cuts=(3, 2, 1), edge=.008, segs=2, seed=5), lathe([(.008, 0), (.008, .005), (.004, .007)], brass, at(-.163, -.16, .622, rx=90, rz=-42), sides=10)])
pc = [F.add('pouch', pouch(), 'hips', 170)]
# oilskin: a short wide jacket and braces over a linen shirt
shirt = [F.add('shirt', shell([(.52, .168, .15, .0), (.58, .178, .162, -.004), (.7, .18, .168, -.012), (.88, .174, .146, -.006), (.98, .154, .122, 0), (1.045, .108, .098, .004), (1.1, .082, .082, .01)], linen, .007, 11, gather=.58, seed=1), 'torso', 560)]
jacket = [F.add('jacket', shell([(.5, .216, .2, 0), (.53, .214, .198, 0), (.64, .202, .186, -.002), (.76, .198, .18, -.008), (.88, .188, .158, -.004), (.98, .164, .13, 0), (1.05, .118, .106, .004), (1.1, .096, .094, .01)], A, .008, 7, gather=.95, seed=8, wall=.02), 'torso', 700, 1)] + buttons(F, 'jackb', brass, [(.01, -.204 + abs(z - .72) * .06, z) for z in (.6, .7, .8, .9)], .015)
rope = [F.add('rope', join([tube(onto([(sin(a) * .2, cos(a) * .16, .82 + .19 * sin(a + .3) + .019 * i) for a in [q / 40 * tau for q in range(41)]], F.dense('jacket'), .005), .0095, straw, seed=i, sides=7) for i in range(4)]), 'chest spine', 520)]
# poncho: one woven square with a fringe
def poncho():
    bm = bmesh.new(); g = []
    for i in range(34):
        u = i / 33; row = []
        for j in range(96):
            a = j / 96 * tau; front = abs(sin(a)) ** 1.5; r = .1 + .17 * u ** .6 + .012 * sin(a * 11 + 2 * sin(a)) * u; z = 1.1 - u * (.2 + .27 * front) - .05 * u * u; row.append(bm.verts.new((cos(a) * r * 1.03, sin(a) * r * .86 + .004, z)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(96): bm.faces.new((a[j], a[(j + 1) % 96], b[(j + 1) % 96], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); thicken(bm, .012); P = [finish(bm, W, None, 5)]
    for j in range(0, 96, 3):
        a = j / 96 * tau; front = abs(sin(a)) ** 1.5; r = .27 + .012 * sin(a * 11 + 2 * sin(a)); z = 1.1 - (.2 + .27 * front) - .05; P.append(tube([(cos(a) * r * 1.02, sin(a) * r * .86, z + .01), (cos(a) * r * 1.05, sin(a) * r * .885, z - .045)], [.006, .004], W, seed=j, sides=5))
    return join(P)
wp = cloth('weave', GREY, '#5c5c5c', stripes=52); W = wp.m
pon = [F.add('poncho', poncho(), 'chest spine uarmL uarmR', 1150, 1)]; tunic = [F.add('tunic', shell([(.42, .21, .195, 0), (.46, .206, .19, 0), (.56, .184, .17, 0), (.655, .17, .158, -.004), (.76, .176, .162, -.008), (.88, .17, .146, -.004), (.98, .15, .12, 0), (1.05, .106, .096, .004), (1.1, .08, .08, .01)], linen, .012, 10, gather=.655, seed=12), 'coat', 600)]
sash = [F.add('sash', join([strap(ring(.655 + .012 * k, .18, .167, -.004, 48, .008), .034, B, .012, 60, .002) for k in (-1, 1)] + [slab((.055, .014, .2), B, at(.13, -.15, .55, ry=7, rx=5), cuts=(3, 0, 6), edge=.005, bend=.01, seed=2)]), 'spine hips', 330, 2)]
# a scholar's long robe with a star chart rolled on the back
robe = [F.add('robe', shell([(.12, .262, .245, 0), (.16, .256, .238, 0), (.34, .222, .205, 0), (.55, .188, .172, 0), (.7, .178, .164, -.006), (.86, .176, .15, -.006), (.98, .156, .125, 0), (1.05, .112, .102, .004), (1.1, .086, .086, .01)], A, .017, 8, gather=.95, seed=5, wall=.02), 'coat', 1050, 1)]
stole = [F.add('stole', join([strap(onto([(s * .1, .1, 1.04), (s * .118, -.03, 1.062), (s * .085, -.142, .95), (s * .082, -.186, .78), (s * .086, -.196, .6), (s * .09, -.225, .4)], F.dense('robe'), .001), .062, B, .012, 40, .001) for s in (-1, 1)]), 'coat', 420, 2)]
tubes = [F.add('charts', join([tube([(-.13, .2, .72), (.12, .2, 1.08)], .034, strapm, seed=1, sides=18), tube([(.105, .2, 1.06), (.16, .2, 1.138)], .026, mapm, seed=2, sides=16), tube([(-.1, .205, .69), (.16, .215, 1.0)], .024, mapm, seed=3, sides=16), strap(onto([(.1, .15, .98), (.13, -.02, 1.05), (.05, -.15, .94), (-.1, -.17, .78), (-.17, -.02, .7), (-.1, .16, .74)], F.dense('robe', 'stole'), .002), .026, strapm, .009, 44)] + [tube([(-.13 + .25 * u, .2, .72 + .36 * u), (-.12 + .25 * u, .2, .734 + .36 * u)], .038, brass, sides=18) for u in (.02, .5, .93)]), 'chest spine', 420)]
pk = pack(F, 'pack', canvas, strapm, olive); sc = scarf(F, 'scarf', B, 2, end=.26)
sou = cap(F, 'souwester', A, 1, 1.355, .148, brim=.055, tall=.1, tilt=(-7, 3)); wide = cap(F, 'strawhat', straw, 0, 1.44, .105, brim=.14, tall=.1, tilt=(-5, 5)); beret = cap(F, 'cap', B, 2, 1.395, .128, tall=.07)
F.figure('badger', H['badger'] + hd['badger'] + coat + sl + but + blt + pc + tr + bt + sc + pk + tail(F, 'badger_t', P_['badger'], [(0, .15, .55, .035), (0, .22, .5, .045), (0, .28, .44, .02)], 80))
F.figure('otter', H['otter'] + hd['otter'] + shirt + jacket + collar + sl + trB + hb + rope + sou + tail(F, 'otter_t', P_['otter'], [(0, .12, .56, .06), (0, .24, .42, .055), (0, .36, .26, .04), (0, .47, .16, .02)], 180, .006))
F.figure('ram', H['ram'] + hd['ram'] + tunic + pon + slL + sash + tr + bt)
F.figure('owl', H['owl'] + hd['owl'] + robe + slw + stole + tubes + of)
F.done(1024)
