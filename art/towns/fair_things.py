"""Bounce Town's fair: the cannon that shoots you over the roofs, the mallet and the tubs of the jelly game, a star to collect, the cushion you land on, and a balloon
with its basket. The barrel turns round its own trunnions at 0 and looks to +Y; the mallet is held (away from the eye is +Y); the rest stands on z 0."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
exec(compile(open(os.path.join(HERE, 'prism_district.py'), encoding='utf-8').read().split('\n# -------')[0], 'prism_district.py', 'exec'))
K = Bays('bp_', frame=None, shut=None, glass=None)
glove = clay('glove', '#e8dcc4', .75).m; cuff = clay('cuffl', '#c9543f', .7).m; sleeve = clay('sleeve', '#2f7f86', .95).m; trim = clay('trim', '#e0a93c', .6).m; red = clay('redp', '#c9463a', .7).m; teal = clay('tealp', '#2f8a92', .7).m; cream = clay('creamp', '#efe2c4', .8).m; gold = clay('goldp', '#e3ab3a', .45).m; leaf = clay('leafp', '#7fa04a', .8).m; dark = clay('darkh', '#2a2024', .95).m; wick = clay('wickerc', '#b98a4e', .95).m; rope = clay('ropec', '#c7ab78', .95).m
exec(compile(open(os.path.join(HERE, '..', 'lib', 'hands.py'), encoding='utf-8').read(), 'hands.py', 'exec'))
def rings(prof, cols, M, sides=40): return [lathe(prof[i:i + 2], cols[i % len(cols)], M, i, sides) for i in range(len(prof) - 1)]
# the barrel: wide enough for you, stripes of paint, a golden lip and a star on each side
M = at(0, 0, 0, rx=-90); prof = [(.0, -1.35), (.42, -1.28), (.66, -1.0), (.74, -.6), (.76, -.1), (.74, .4), (.71, .9), (.69, 1.4), (.68, 1.8)]
P = rings(prof, (red, red, cream, red, cream, red, cream, red), M) + [lathe([(.66, 1.72), (.79, 1.78), (.83, 1.9), (.79, 2.02), (.66, 2.04), (.58, 1.98), (.57, 1.7), (.56, .2), (0, .1)], gold, M, 9, 40), lathe([(.57, 1.6), (.56, .25), (0, .22)], dark, M, 10, 32), ball((.13, .13, .13), gold, at(0, -1.45, 0), 11, 18)]
P += [lathe([(.745, y - .05), (.79, y - .035), (.79, y + .035), (.745, y + .05)], gold, M, 12, 40) for y in (-.6, .9)] + [tube([(-.98, 0, 0), (.98, 0, 0)], .12, gold, sides=18)]; K.free('barrel', P)
P = [slab((.2, 2.1, .5), oak, at(s * .95, -.2, .95, rx=-8), i, (0, 4, 1), .04) for i, s in enumerate((-1, 1))] + [slab((2.0, .22, .24), oak, at(0, y, .7), 4 + i, (3, 0, 0), .03) for i, y in enumerate((-.9, .55))]
for s in (-1, 1):
    W = at(s * 1.2, .1, .8, ry=90); P += [lathe([(.62, -.07), (.8, -.08), (.8, .08), (.62, .07)], teal, W, 7, 36), lathe([(.79, -.09), (.835, -.09), (.835, .09), (.79, .09)], gold, W, 8, 36), lathe([(0, -.12), (.14, -.12), (.17, 0), (.14, .12), (0, .12)], gold, W, 9, 20)] + [slab((.09, .09, .62), cream, at(s * 1.2, .1 + .38 * sin(a), .8 + .38 * cos(a), rx=-math.degrees(a)), 10 + i, (0, 0, 1), .02) for i, a in enumerate(i / 8 * tau for i in range(8))]
K.free('carriage', P)
# the mallet: a padded drum on a stick, and your hand
P = [tube([(0, 0, -.16), (0, 0, .2), (0, 0, .56)], [.018, .0165, .018], oak, sides=12, rough=.0015), lathe([(0, -.17), (.09, -.168), (.112, -.15), (.115, 0), (.112, .15), (.09, .168), (0, .17)], red, at(0, 0, .62, rx=90), 1, 28)] + [lathe([(.1125, y - .018), (.121, y - .012), (.121, y + .012), (.1125, y + .018)], gold, at(0, 0, .62, rx=90), 2, 28) for y in (-.11, .11)] + [lathe([(0, .182), (.05, .18), (.07, .17)], cream, at(0, 0, .62, rx=90 * s), 3, 20) for s in (-1, 1)]
P += fist((0, 0, -.02), (0, 0, 1), (.38, -.88, -.25), .048, -1) + arm((.035, -.07, -.03), (.27, -.55, -.28), .037); K.free('mallet', P)
# a tub the jellies pop out of
P = rings([(.62, 0), (.74, .1), (.8, .3), (.82, .5)], (teal, cream, teal), None) + [lathe([(.78, .47), (.87, .49), (.92, .56), (.87, .63), (.78, .62), (.72, .54), (.7, .42), (.62, .16), (0, .12)], gold, None, 5, 40), lathe([(.70, .44), (.61, .17), (0, .15)], dark, None, 6, 32)] + [ball((.05, .03, .05), red, at(cos(a) * .80, sin(a) * .80, .3, rz=math.degrees(a) + 90), i, 12) for i, a in enumerate(i / 10 * tau for i in range(10))]; K.free('tub', P)
# a star, .7 m across, thick and soft
def star(r0, r1, d, mat):
    bm = bmesh.new(); A = [((r0 if i % 2 == 0 else r1) * sin(i * pi / 5), (r0 if i % 2 == 0 else r1) * cos(i * pi / 5)) for i in range(10)]; f = bm.verts.new((0, -d, 0)); b = bm.verts.new((0, d, 0)); R = [bm.verts.new((x, 0, z)) for x, z in A]
    for i in range(10): bm.faces.new((f, R[i], R[(i + 1) % 10])); bm.faces.new((b, R[(i + 1) % 10], R[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.022, segments=2, affect='EDGES'); return finish(bm, mat, None, 2)
K.free('star', [star(.36, .17, .1, gold)])
# the cushion: rings of colour, 9 m across, a golden middle
prof = [(0, 1.0), (.9, 1.0), (1.8, .97), (2.7, .92), (3.6, .84), (4.2, .66), (4.5, .4), (4.45, .14), (4.2, 0)]; K.free('cushion', rings(prof, (gold, red, cream, red, cream, teal, teal, teal), None, 48) + [ball((.12, .12, .07), gold, at(cos(a) * r, sin(a) * r, z), i, 12) for r, z, n in ((1.8, .98, 8), (3.6, .86, 14)) for i, a in enumerate(i / n * tau for i in range(n))])
# the basket (you stand inside) and the balloon over it
P = [slab((1.5, 1.5, .08), oak, at(0, 0, .04), 1, (3, 3, 0), .02)] + [tube([(-.72, s * .74 + .012 * sin(j * 2), z), (0, s * .76, z), (.72, s * .74, z)], .042, (wick, rope)[j % 2], sides=7) for s in (-1, 1) for j, z in enumerate(.12 + .075 * j for j in range(12))] + [tube([(s * .74, -.72, z), (s * .76 + .012 * sin(j * 2), 0, z), (s * .74, .72, z)], .042, (rope, wick)[j % 2], sides=7) for s in (-1, 1) for j, z in enumerate(.12 + .075 * j for j in range(12))]
P += [tube([(x, y, .05), (x, y, 1.05)], .05, oak, sides=10) for x in (-.73, .73) for y in (-.73, .73)] + [tube([(-.78, -.78, 1.02), (.78, -.78, 1.02), (.78, .78, 1.02), (-.78, .78, 1.02), (-.78, -.78, 1.02)], .062, red, sides=12)] + [tube([(x, y, 1.05), (x * 1.15, y * 1.15, 3.4)], .014, rope, sides=5) for x in (-.73, .73) for y in (-.73, .73)]
P += [lathe([(0, 0), (.19, .02), (.21, .24), (.26, .3), (.16, .3), (0, .2)], gold, at(0, 0, 2.35), 2, 18)] + [tube([(cos(a) * .2, sin(a) * .2, 2.5), (cos(a) * .85, sin(a) * .85, 2.9)], .015, dark, sides=5) for a in (pi / 4 + i * pi / 2 for i in range(4))]; K.free('basket', P)
import numpy as np
def curve(keys, n):
    k = np.array(keys, float); m = len(k); out = []
    for t in np.linspace(0, m - 1, n):
        i = min(int(t), m - 2); u = t - i; a, b, c, d = k[max(0, i - 1)], k[i], k[i + 1], k[min(m - 1, i + 2)]; out.append(b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))))
    return np.array(out)
def envelope():
    out = []; n = 16; prof = [(.95, 3.2), (1.6, 4.2), (2.7, 5.6), (3.6, 7.2), (3.95, 8.8), (3.6, 10.4), (2.6, 11.7), (1.3, 12.4), (0, 12.6)]; c = curve([(r, 0, z, 0) for r, z in prof], 22)[:, [0, 2]]
    for g in range(n):
        bm = bmesh.new(); R = []
        for r, z in c: R.append([bm.verts.new((r * (1 + .035 * sin(pi * k / 4)) * cos((g + k / 4) / n * tau), r * (1 + .035 * sin(pi * k / 4)) * sin((g + k / 4) / n * tau), z)) for k in range(5)])
        for a, b in zip(R, R[1:]):
            for k in range(4): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); out.append(finish(bm, (red, cream, teal, cream, gold, cream, leaf, cream)[g % 8], None, 2))
    return out + [lathe([(.9, 3.15), (1.02, 3.2), (1.02, 3.32), (.9, 3.3)], gold, None, 3, 32)]
K.free('envelope', envelope(), two=True) if 'two' in Bays.free.__code__.co_varnames else K.free('envelope', envelope())
K.save('town_bplay', 1024, reach=.08, aodist=.5, keep=3000)
