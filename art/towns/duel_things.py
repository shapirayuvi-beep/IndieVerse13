"""Ironhold's sports: the sword and round shield you hold, the lance of the tilt, and the catapult of the siege yard with its pumpkin.
What you hold looks toward +Y, away from the eye; the rest stands on z 0. The catapult throws toward +Y, its arm turns round the axle at 0."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
exec(compile(open(os.path.join(HERE, 'prism_district.py'), encoding='utf-8').read().split('\n# -------')[0], 'prism_district.py', 'exec'))
K = Bays('ip_', frame=None, shut=None, glass=None)
glove = clay('glove', '#5a4638', .75).m; cuff = clay('cuffl', '#8a8984', .35).m; sleeve = clay('sleeve', '#7c2f2a', .95).m; trim = clay('trim', '#c9a25a', .6).m; steel = clay('steel', '#b9bcc0', .3).m; dark = clay('darkst', '#55575c', .45).m; hide = clay('hidew', '#6a3f24', .85).m; red = clay('redp', '#a8332b', .8).m; cream = clay('creamp', '#e2d4b4', .8).m; rope = clay('ropec', '#b59a6a', .95).m; pump = clay('pump', '#d9782a', .7).m; stem = clay('stemg', '#5f6b35', .85).m
exec(compile(open(os.path.join(HERE, '..', 'lib', 'hands.py'), encoding='utf-8').read(), 'hands.py', 'exec'))
def blade(L, w, t, z0):
    """a blade with a groove, its edges along x"""
    bm = bmesh.new(); R = []; n = 14
    for i in range(n + 1):
        u = i / n; z = z0 + L * u; k = w * (1 - .22 * u) * (1 if u < .88 else max(.02, 1 - ((u - .88) / .12) ** 1.6)); q = t * (1 - .3 * u) * (1 if u < .9 else .55)
        R.append([bm.verts.new(p) for p in ((k, 0, z), (k * .55, q, z), (k * .16, q * .62, z), (-k * .16, q * .62, z), (-k * .55, q, z), (-k, 0, z), (-k * .55, -q, z), (-k * .16, -q * .62, z), (k * .16, -q * .62, z), (k * .55, -q, z))])
    for a, b in zip(R, R[1:]):
        for i in range(10): bm.faces.new((a[i], a[(i + 1) % 10], b[(i + 1) % 10], b[i]))
    bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, steel, None, 2)
P = [blade(.86, .031, .0062, .10), tube([(-.13, 0, .085), (-.09, 0, .098), (0, 0, .092), (.09, 0, .098), (.13, 0, .085)], [.013, .011, .0145, .011, .013], trim, sides=10), tube([(0, 0, -.11), (0, 0, 0), (0, 0, .09)], [.0145, .0165, .0155], hide, sides=12, rough=.0015), ball((.027, .02, .027), trim, at(0, 0, -.13), 1, 16)]
P += fist((0, 0, -.01), (0, 0, 1), (.38, -.88, -.25), .046, -1) + arm((.035, -.07, -.025), (.27, -.55, -.28), .036); K.free('sword', P)
# the shield: boards in a rim, a boss, painted quarters
P = [lathe([(0, .055), (.12, .05), (.25, .036), (.36, .012), (.365, 0), (.355, -.006), (.25, .018), (0, .036)], red, at(0, 0, 0, rx=-90), 1, 40), lathe([(.35, .018), (.372, .022), (.385, .006), (.376, -.014), (.35, -.008)], dark, at(0, 0, 0, rx=-90), 2, 40), lathe([(0, .13), (.045, .12), (.08, .085), (.092, .056), (.115, .053), (.118, .045)], steel, at(0, 0, 0, rx=-90), 3, 24)]
P += [tube([(cos(a) * .11, .058, sin(a) * .11), (cos(a) * .23, .046, sin(a) * .23), (cos(a) * .35, .022, sin(a) * .35)], [.026, .03, .034], cream, sides=6) for a in (pi / 4 + i * pi / 2 for i in range(4))] + [ball((.011, .011, .011), steel, at(cos(a) * .362, .018, sin(a) * .362), i, 8) for i, a in enumerate(i / 14 * tau for i in range(14))]
P += [tube([(-.07, -.0, .1), (-.07, -.045, .05), (-.07, -.045, -.05), (-.07, 0, -.1)], .011, hide, sides=8)] + arm((-.02, -.05, 0), (-.26, -.42, -.24), .038); K.free('shield', P)
# the lance: a painted pole with a hand guard, blunt crown
P = [tube([(0, -.55, 0), (0, -.1, 0), (0, .5, 0), (0, 1.6, 0), (0, 2.9, 0)], [.030, .024, .034, .029, .018], cream, sides=16)] + [tube([(cos(q) * .0345, .55 + 2.2 * i / 40, sin(q) * .0345) if i < 14 else (cos(q) * (.0345 - .013 * (i - 14) / 26), .55 + 2.2 * i / 40, sin(q) * (.0345 - .013 * (i - 14) / 26)) for i in range(41) for q in (i * .42 + s * pi,)], .009, red, sides=5) for s in (0, 1)]
P += [lathe([(.03, .22), (.06, .17), (.12, .06), (.15, 0), (.142, -.004), (.11, .055), (.03, .16)], steel, at(0, .1, 0, rx=-90), 4, 28), lathe([(.02, 0), (.034, .02), (.03, .05), (.0, .052)], dark, at(0, 2.88, 0, rx=-90), 5, 12)] + [ball((.011, .018, .011), dark, at(cos(a) * .024, 2.95, sin(a) * .024), i, 8) for i, a in enumerate(i / 4 * tau for i in range(4))]
P += fist((0, 0, 0), (0, 1, 0), (.3, -.35, -.9), .05, -1) + arm((.03, -.04, -.06), (.24, -.42, -.36), .038); K.free('lance', P)
# the catapult: a frame on four wheels; the arm lies along -Y when it is wound down
P = [slab((.16, 3.0, .2), oak, at(s * .75, 0, .55), i, (0, 5, 0), .02) for i, s in enumerate((-1, 1))] + [slab((1.7, .16, .18), oak, at(0, y, .56), 4 + i, (3, 0, 0), .02) for i, y in enumerate((-1.3, 0, 1.3))] + [slab((.15, .17, 1.35), oak, at(s * .75, .55, 1.15, rx=6), 8 + i, (0, 0, 3), .018) for i, s in enumerate((-1, 1))]
P += [slab((.11, .12, 1.5), oak, at(s * .75, 1.02, 1.05, rx=38), 10 + i, (0, 0, 3), .015) for i, s in enumerate((-1, 1))] + [slab((1.75, .2, .18), oak, at(0, .62, 1.84), 13, (3, 0, 0), .02), tube([(-.5, .62, 1.84), (.5, .62, 1.84)], .125, hide, sides=14, rough=.008), tube([(-.95, 0, .72), (.95, 0, .72)], .055, dark, sides=12)]
P += [tube([(x, .09 * cos(q), .72 + .09 * sin(q)) for q in (i / 10 * tau for i in range(11))], .02, rope, sides=6) for x in (-.5, -.45, -.4, .4, .45, .5)] + [lathe([(0, -.05), (.05, -.06), (.06, -.05), (.33, -.045), (.36, -.06), (.36, .06), (.33, .045), (.06, .05), (.05, .06), (0, .05)], oak, at(s * .93, y, .36, ry=90), 16, 24) for s in (-1, 1) for y in (-1.05, 1.05)]
P += [lathe([(.352, -.065), (.375, -.065), (.375, .065), (.352, .065)], dark, at(s * .93, y, .36, ry=90), 17, 24) for s in (-1, 1) for y in (-1.05, 1.05)]; K.free('cata', P)
P = [tube([(0, .1, 0), (0, -.6, .01), (0, -1.45, .02)], [.085, .075, .06], oak, sides=10, rough=.006), lathe([(0, -.06), (.16, -.04), (.25, .05), (.27, .12), (.25, .12), (.22, .06), (.14, -.01), (0, -.03)], dark, at(0, -1.62, .03), 2, 24)] + [tube([(cos(q) * .083, y, sin(q) * .083) for q in (i / 10 * tau for i in range(11))], .014, rope, sides=6) for y in (-.12, -.16, -.2, -1.1, -1.14)]; K.free('arm', P)
P = [fuse([ball((.115, .115, .165), pump, at(cos(a) * .09, sin(a) * .09, .17), i, 16) for i, a in enumerate(i / 9 * tau for i in range(9))], .012, pump, smooth=2), tube([(0, 0, .3), (.01, .01, .36), (.05, .02, .41)], [.032, .024, .028], stem, sides=7)]; K.free('pumpkin', P)
K.save('town_iplay', 1024, reach=.05, aodist=.3, keep=3000)
