"""Three more people of the neon street. Juniper, a ram of soft wool who keeps the potion shop, from a game about a tea shop on a harbour. Clover, a rabbit with goggles who carries carrots of light over the roofs.
Crumb, a bear in the padded suit of a baker who works on a space station; the hat has a ring like the planet outside the window."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import neonwear
from dressed import *
reset(); small(); neonwear.paints(); from neonwear import *
F = Folk('folk_neon4', 'biped')
linen = cloth('linen', '#f3e6d2').m; brassm = iron('brassn', '#c9973f', '#ffdf94', '#6f5a34', rusty=.1, metal=.8).m; brown = cloth('brownn', '#5a3b4a').m; strapm = flat('strapn', '#6b3f3a', .6).m; cream = cloth('suit', '#efe9ea', bump=.003).m; leaf = flat('leafy', '#58c06a', .6).m; mitt = cloth('mitt', '#e0525a').m
def vials(pts):
    G, L = [], []
    for i, (x, y, z, r) in enumerate(pts):
        M = at(x, y, z, rx=8, ry=r); G += [lathe([(.0, -.034), (.014, -.034), (.0155, -.03), (.0155, .012), (.008, .022), (.008, .03)], [cyan, pink, lime, amber][i % 4], M, sides=12)]; L += [lathe([(.0, .028), (.0105, .028), (.0105, .042), (0, .043)], strapm, M, sides=10)]
    return G, L
# ---- Juniper
jh = ram(F, 'ram', '#9a7cc0', '#67508c', '#cbb4e6', '#e9d9f2'); paw = fur('ram_paw', '#7c61a2', '#54406f', '#b39ad0', bump=.004).m; jhd = hands(F, 'ram_h', paw)
tunic = [F.add('tunic', shell([(.2, .262, .245, 0), (.24, .256, .238, 0), (.4, .226, .21, 0), (.56, .194, .18, 0), (.655, .18, .168, -.004), (.76, .186, .17, -.008), (.88, .18, .153, -.004), (.98, .157, .126, 0), (1.05, .112, .102, .004), (1.1, .086, .086, .01)], A, .017, 9, gather=.655, seed=12, wall=.02), 'coat', 1050, 1)]
def apron():
    """from the chest to the knees, round the front only, two big pockets"""
    bm = bmesh.new(); g = []
    for i in range(30):
        u = i / 29; z = .93 - .62 * u; w = .42 + .75 * min(1, max(0, (u - .22) / .2)) ** .7; row = []
        for j in range(33): a = -math.pi / 2 + (j / 16 - 1) * w; b = np.interp(z, [.3, .4, .56, .655, .76, .88, .98], [.262, .24, .206, .192, .198, .19, .168]); c = np.interp(z, [.3, .4, .56, .655, .76, .88, .98], [.246, .225, .192, .182, .19, .168, .138]); row.append(bm.verts.new((cos(a) * b, sin(a) * c - .006 - .008 * sin(j * .9 + u * 3) * u, z)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(32): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); thicken(bm, .012); P = [finish(bm, B, None, 5)]
    P += [slab((.11, .024, .1), B, at(s * .1, -.222, .5, rz=s * 24, rx=-5), cuts=(3, 1, 3), edge=.01, segs=2, seed=3) for s in (-1, 1)] + [strap(ring(.665, .197, .186, -.002, 48, .003), .034, B, .012, 60)] + [strap([(s * .07, -.168, .93), (s * .09, -.11, 1.05), (s * .085, .02, 1.09), (s * .05, .12, 1.03)], .026, B, .01) for s in (-1, 1)]
    return join(P)
ap = [F.add('apron', apron(), 'coat', 800, 2)]
slv = arms(F, 'linensleeve', linen, 0, cuff=linen, r=(.08, .076, .066), cuffw=.02, seed=4)
G, L = vials([(-.13 + .062 * i, -.212 - .022 * (1 - ((i - 2) / 2) ** 2), .79 + .052 * i, -40) for i in range(4)])
band = [F.add('sashband', join([strap(onto([(-.19, .0, .7), (-.15, -.14, .76), (-.02, -.19, .87), (.09, -.15, .97), (.12, -.02, 1.05), (.05, .13, 1.0), (-.1, .17, .84), (-.19, .05, .71)], F.dense('tunic', 'apron'), .003), .05, strapm, .012, 60)] + L), 'torso', 620), F.add('vials', join(G), 'torso', 260, 3, share=.6)]
def blossoms():
    P, Q = [], []
    for x, y, z, s in ((-.17, -.075, 1.395, 1.2), (-.115, -.1, 1.425, .9), (.16, -.085, 1.4, 1.0)):
        for i in range(5): a = i / 5 * tau; P.append(ball((.016 * s, .008 * s, .016 * s), pink, at(x + cos(a) * .021 * s, y - .012, z + sin(a) * .021 * s, rx=10), seg=8))
        Q.append(ball((.011 * s,) * 3, amber, at(x, y - .02, z), seg=8))
    return join(P + Q)
bl = [F.add('blossom', blossoms(), 'head', 300, 3, share=.6)]
tr = legs(F, 'trousers', brown, 0, r=(.1, .09, .08)); bt = boots(F, 'boots', strapm, rubber, lace=linen)
F.figure('juniper', jh + jhd + tunic + ap + slv + band + bl + tr + bt)
# ---- Clover
ch = rabbit(F, 'rabbit', '#f0d9c8', '#c79f90', '#fff2e6', '#fffaf3'); cp = fur('rab_paw', '#f0d9c8', '#c79f90', '#fff6ee', bump=.004).m; chd = hands(F, 'rab_h', cp)
bomb = [F.add('bomber', shell([(.5, .2, .186, 0), (.52, .212, .198, 0), (.56, .222, .208, -.002), (.66, .222, .206, -.006), (.78, .216, .196, -.01), (.9, .198, .166, -.006), (.99, .16, .126, 0), (1.05, .118, .106, .004), (1.09, .1, .098, .008)], A, .009, 8, gather=.53, seed=6, wall=.02), 'torso', 800, 1), F.add('bomberhem', join([shell([(.465, .19, .176, 0), (.48, .2, .186, 0), (.52, .2, .186, 0), (.535, .194, .18, 0)], ink, .004, 30, gather=.5, seed=2, rows=18), tube(curve([(0, -.2, .52, 0), (0, -.232, .68, 0), (0, -.22, .86, 0), (0, -.15, 1.0, 0)], 24)[:, :3].tolist(), .009, brassm, sides=8)]), 'torso', 360)]
wool = [F.add('woolcollar', blob([((.046 + .008 * ((i * 5) % 4) / 4,) * 3, (cos(a) * .128, sin(a) * .12 + .006, 1.065 + .02 * sin(a))) for i, a in enumerate([k / 15 * tau for k in range(15)])], fur('woolly', '#fff0dc', '#d3b59c', '#ffffff', .004).m, .008, 2), 'chest', 460)]
csl = arms(F, 'bombsleeve', A, 1, cuff=ink, r=(.086, .08, .068), cuffw=.008, seed=3)
def goggles():
    P, Q = [strap([(sin(a) * .152, -cos(a) * .158 + .0, 1.372 - .03 * (1 - cos(a)) * .5) for a in [k / 40 * tau for k in range(41)]], .034, strapm, .012, 60)], []
    for s in (-1, 1): M = at(s * .056, -.146, 1.372, rx=72, rz=s * 16); P.append(lathe([(.036, -.006), (.05, 0), (.053, .014), (.05, .03), (.041, .034), (.041, .024)], brassm, M, sides=30)); Q.append(lathe([(.041, .024), (.03, .03), (0, .033)], cyan, M, sides=24))
    P.append(slab((.03, .014, .014), brassm, at(0, -.176, 1.374), cuts=(0, 0, 0), edge=.004)); return P, Q
gp, gq = goggles(); gg = [F.add('goggles', join(gp), 'head', 620, share=1.1), F.add('goggleglass', join(gq), 'head', 120, 3)]
def satchel():
    P = [slab((.2, .09, .17), strapm, at(.2, .1, .55, rz=-62), cuts=(3, 2, 3), edge=.022, segs=3, seed=4), slab((.205, .1, .07), brown, at(.203, .1, .615, rz=-62), cuts=(3, 2, 1), edge=.016, segs=3, seed=5), strap(onto([(.2, .06, .62), (.1, .17, .84), (-.04, .15, 1.0), (-.12, .0, 1.05), (-.07, -.16, .95), (.08, -.21, .76), (.2, -.08, .63)], F.dense('bomber'), .004), .036, strapm, .012, 60)]; C, T = [], []
    for i, (x, y, r) in enumerate(((.15, .15, -14), (.21, .11, 6), (.245, .05, 20))):
        M = at(x, y, .6, ry=r, rx=-10 + 8 * i); C.append(lathe([(.006, 0), (.022, .05), (.027, .09), (.022, .112), (0, .118)], amber, M, sides=14)); T += [tube([M @ V3((0, 0, .112)), M @ V3((.014 * cos(q), .014 * sin(q), .15)), M @ V3((.034 * cos(q), .034 * sin(q), .172))], [.005, .007, .003], leaf, sides=6) for q in (0, 2.1, 4.2)]
    return P + T, C
sp, sq = satchel(); st = [F.add('satchel', join(sp), 'hips spine', 620), F.add('carrots', join(sq), 'hips spine', 160, 3, share=.6)]
csc = scarf(F, 'longscarf', B, 2, .12, 1.055, .26); ctr = legs(F, 'breeches', brown, 0, r=(.106, .1, .08), end=.18); cb = boots(F, 'jumpboots', white, rubber, k=1.1, high=.05)
spring = [F.add('spring' + q, join([tube([(s * .112 + cos(a) * .083, .012 + sin(a) * .083, z) for a in [k / 24 * tau for k in range(25)]], .006, lime, sides=6) for z in (.2, .228)]), 'shin' + q, 150, 3, share=.4) for q, s in (('L', 1), ('R', -1))]
F.figure('clover', ch + chd + bomb + wool + csl + gg + st + csc + ctr + cb + spring + tail(F, 'rabbit_t', PAINTS['rabbit_fur'].m, [(0, .19, .55, .04), (0, .235, .56, .055), (0, .26, .57, .035)], 90))
# ---- Crumb
bh = bear(F, 'bear', '#a8704a', '#70452e', '#d9a271', '#f6dcb8')
def suit():
    b = curve([(.5, .215, .2, 0), (.6, .236, .222, -.006), (.74, .242, .226, -.014), (.88, .218, .186, -.008), (1.0, .156, .126, 0), (1.06, .118, .11, .004)], 60); P = []
    for i in range(31): z = .5 + .56 * i / 30; r = [np.interp(z, b[:, 0], b[:, c]) for c in (1, 2, 3)]; p = .016 * abs(sin(math.pi * i / 7.5)) ** .6; P.append((z, r[0] + p, r[1] + p, r[2]))
    return shell(P, cream, .003, 9, gather=.56, seed=4, rows=72, wall=.02)
su = [F.add('suit', suit(), 'torso', 1000)]; bsl = arms(F, 'suitsleeve', cream, 0, cuff=A, r=(.094, .088, .078), cuffw=.006, seed=2); btr = legs(F, 'suitlegs', cream, 0, r=(.118, .11, .1), end=.17); bb = boots(F, 'suitboots', A, rubber, k=1.16, high=.06); bhd = hands(F, 'mitts', mitt, k=1.22, fingers=2)
bring = [F.add('suitring', join([tube(ring(1.065, .135, .13, .004, 48), .02, A, sides=12), strap(ring(.6, .252, .24, -.006, 48), .05, B, .014, 64)] + [slab((.06, .03, .07), B, at(s * .15, -.19, .6, rz=s * 38), cuts=(1, 1, 1), edge=.01, segs=2) for s in (-1, 1)]), 'torso', 620, 1)]
win = [F.add('oven', join([lathe([(.066, 0), (.082, .004), (.084, .02), (.07, .026)], brassm, at(0, -.236, .79, rx=86), sides=32), slab((.02, .02, .05), mitt, at(.12, -.222, .79), cuts=(0, 0, 1), edge=.006)] + [lathe([(.012, 0), (.012, .01), (0, .012)], brassm, at(-.118 + .0, -.214, .76 + .035 * i, rx=86), sides=12) for i in range(3)]), 'chest spine', 320), F.add('ovenglow', lathe([(.069, .012), (.04, .016), (0, .017)], amber, at(0, -.236, .79, rx=86), sides=26), 'chest spine', 70, 3), F.add('bun', blob([((.036, .012, .02), (0, -.257, .782)), ((.022, .012, .016), (.012, -.258, .797)), ((.022, .012, .014), (-.014, -.258, .794))], flat('bread', '#8a4a22', .7).m, .003, 2), 'chest spine', 80)]
def toque():
    P = [lathe([(.118, 0), (.126, .01), (.126, .08), (.12, .09)], linen, at(0, .012, 1.395, rx=-5), sides=40), blob([((.07 + .008 * (i % 3), .07, .062), (cos(a) * .085, .02 + sin(a) * .085, 1.535)) for i, a in enumerate([k / 8 * tau for k in range(8)])] + [((.12, .12, .075), (0, .02, 1.55))], linen, .008, 4)]; return join(P)
hat = [F.add('toque', toque(), 'head', 700, share=1.2), F.add('hatring', join([tube([(cos(a) * .205, .016 + sin(a) * .2, 1.475 + .045 * cos(a + .5)) for a in [k / 56 * tau for k in range(57)]], .008, pink, sides=7), tube([(cos(a) * .232, .016 + sin(a) * .226, 1.475 + .051 * cos(a + .5)) for a in [k / 56 * tau for k in range(57)]], .004, cyan, sides=6)]), 'head', 420, 3, share=.5)]
F.figure('crumb', bh + bhd + su + bsl + btr + bb + bring + win + hat)
F.done(1024, dist=.95)
