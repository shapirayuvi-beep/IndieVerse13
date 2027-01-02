"""Astra, an otter who builds furniture, from a game in which one builds boats out of seven shapes: dungarees, a tool belt, a pencil behind the ear and the seven shapes in glass on the back."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import neonwear
from dressed import *
reset(); small(); neonwear.paints(); from neonwear import *
F = Folk('folk_neon6', 'biped')
linen = cloth('linen', '#f6ead6').m; brassm = iron('brassn', '#c9973f', '#ffdf94', '#6f5a34', rusty=.1, metal=.8).m; strapm = flat('strapn', '#7a4a36', .6).m; yellow = flat('pencil', '#f2b632', .5).m; paperW = flat('paperW', '#fff3df', .8).m
oh = otter(F, 'otter', '#8a5b46', '#55352b', '#b98466', '#f3dcc0'); paw = fur('otter_paw', '#744b3a', '#4a2f26', '#a87a60', bump=.004).m; ohd = hands(F, 'otter_h', paw)
shirt = [F.add('shirt', shell([(.56, .176, .164, 0), (.66, .182, .17, -.004), (.78, .186, .17, -.008), (.9, .176, .15, -.004), (.99, .15, .12, 0), (1.05, .11, .1, .004), (1.09, .09, .088, .01)], linen, .008, 8, gather=.6, seed=5, wall=.018), 'torso', 620)]
dung = [F.add('dungarees', shell([(.44, .205, .192, 0), (.47, .215, .2, 0), (.55, .214, .2, 0), (.64, .2, .188, -.003), (.72, .2, .186, -.007), (.75, .2, .186, -.008)], A, .008, 9, gather=.62, seed=11, wall=.018), 'torso', 620, 1)]
def bib():
    bm = bmesh.new(); g = []
    for i in range(14):
        u = i / 13; z = .97 - .25 * u; w = .5 + .35 * u; row = []
        for j in range(25): a = -math.pi / 2 + (j / 12 - 1) * w; b = np.interp(z, [.7, .78, .9, .99], [.205, .195, .186, .16]); c = np.interp(z, [.7, .78, .9, .99], [.193, .184, .165, .134]); row.append(bm.verts.new((cos(a) * b, sin(a) * c - .006, z)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(24): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); thicken(bm, .012)
    return join([finish(bm, A, None, 5), slab((.12, .02, .075), A, at(0, -.196, .8, rx=-5), cuts=(3, 1, 2), edge=.008, segs=2, seed=3)] + [strap([(s * .085, -.158, .955), (s * .1, -.1, 1.05), (s * .09, .02, 1.085), (s * .05, .12, 1.02), (s * .02, .175, .86), (s * .07, .19, .74)], .036, A, .01) for s in (-1, 1)])
bb = [F.add('bib', bib(), 'torso', 620, 1), F.add('clasps', join([lathe([(.017, 0), (.018, .005), (.012, .009), (0, .01)], brassm, at(s * .087, -.172, .945, rx=80), sides=16) for s in (-1, 1)]), 'chest spine', 90)]
slv = arms(F, 'rolled', linen, 0, cuff=linen, r=(.078, .074, .066), cuffw=.02, seed=4)
def tools():
    P = [strap(ring(.62, .218, .204, -.004, 56, .003), .046, strapm, .012, 60), slab((.055, .02, .045), brassm, at(0, -.222, .62), cuts=(1, 0, 1), edge=.008)]
    for s in (-1, 1): P.append(slab((.1, .05, .11), strapm, at(s * .165, -.15, .57, rz=s * 48), cuts=(2, 1, 2), edge=.014, segs=2, seed=4))
    P += [tube([(.175, -.17, .56), (.18, -.175, .7)], .011, yellow, sides=8), slab((.07, .026, .03), brassm, at(.18, -.176, .705, rz=48), cuts=(1, 0, 0), edge=.007), lathe([(.03, -.012), (.034, -.008), (.034, .008), (.03, .012), (0, .012)], yellow, at(-.19, -.16, .635, rx=90, rz=-48), sides=22)]
    P += [tube([(-.14, -.19, .58), (-.137, -.195, .68)], .006, brassm, sides=7)]; return join(P)
tl = [F.add('toolbelt', tools(), 'hips spine', 820)]
def shape(pts, x, z, rot, mat):
    """one flat piece of glass on the back"""
    bm = bmesh.new(); k = .118; c, s = cos(rot), sin(rot); q = [(x + (u * c - v * s) * k, z + (u * s + v * c) * k) for u, v in pts]
    f = [bm.verts.new((u, .288, v)) for u, v in q]; b = [bm.verts.new((u, .27, v)) for u, v in q]; bm.faces.new(f); bm.faces.new(b[::-1])
    for i in range(len(q)): j = (i + 1) % len(q); bm.faces.new((f[i], b[i], b[j], f[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, mat, None, 1, smooth=False)
# the seven shapes laid as a boat: a hull of three, a mast, two sails and a flag
tri = [(-.5, 0), (.5, 0), (0, .5)]; H_ = .8
boat = [shape([(-1.0, 0), (-.5, -.5), (-.5, 0)], .0, H_, 0, cyan), shape([(-.47, 0), (-.47, -.5), (.02, -.5), (.02, 0)], .0, H_, 0, pink), shape([(.05, 0), (.05, -.5), (.5, -.5), (1.0, 0)], .0, H_, 0, cyan), shape([(-.04, .05), (-.04, 1.0), (-.72, .05)], .0, H_, 0, amber), shape([(.04, .05), (.04, .78), (.6, .05)], .0, H_, 0, lime), shape([(.04, .83), (.04, 1.08), (.32, .96)], .0, H_, 0, pink), shape([(.3, .55), (.46, .7), (.62, .55), (.46, .4)], .0, H_, 0, amber)]
bk = [F.add('board', join([slab((.3, .05, .27), strapm, at(0, .235, .83), cuts=(3, 1, 3), edge=.03, segs=3, seed=2)] + [strap([(s * .1, .2, .95), (s * .13, .1, 1.06), (s * .135, -.06, 1.03), (s * .15, -.16, .88), (s * .16, -.1, .74), (s * .12, .19, .73)], .026, strapm, .01) for s in (-1, 1)]), 'chest spine', 420), F.add('sevenshapes', join(boat), 'chest spine', 200, 3, share=.9)]
pen = [F.add('pencil', join([tube([(.155, .05, 1.36), (.175, -.11, 1.345)], .0095, yellow, sides=7), tube([(.175, -.11, 1.345), (.178, -.137, 1.342)], [.0095, .002], paperW, sides=7)]), 'head', 70)]
ker = scarf(F, 'neckerchief', B, 2, .116, 1.06, .2)
tr = legs(F, 'dunglegs', A, 1, r=(.108, .1, .092), end=.17); bt = boots(F, 'workboots', strapm, rubber, k=1.08, lace=yellow)
F.figure('astra', oh + ohd + shirt + dung + bb + slv + tl + bk + pen + ker + tr + bt + tail(F, 'otter_t', PAINTS['otter_fur'].m, [(0, .17, .5, .07), (0, .27, .42, .066), (0, .38, .37, .052), (0, .48, .38, .03), (0, .54, .41, .012)], 260))
F.done(1024, dist=.95)
