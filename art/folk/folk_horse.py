"""The horses of the Wildlands: a chestnut with saddle and bridle for you, and two that run free (a grey and a bay with a star)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from beast import *
reset(); small()
F = Folk('folk_horse', 'horse'); K = 'horse'; ALL = bones(K); inn = flat('inn', '#7a5a4c', .9).m; hoof = flat('hoof', '#2e2620', .5).m
socks = lambda c: [((s * .17, y, .16), (.12, .14, .17), c, .3) for s, y in ((1, -.54), (-1, .54), (1, .54))]; blaze = lambda c: [((0, -1.27, 1.98), (.035, .24, .16), c, .25)]; dark = [((0, -1.42, 1.72), (.1, .1, .09), '#4a3027', .35)]
COAT = dict(chestnut=coatfur('chestnut', '#8a4a26', '#5c2d16', '#b8703c', dark + socks('#e6dccb') + blaze('#efe6d6')).m, grey=coatfur('grey', '#a29b92', '#77716a', '#c9c3b9', [((0, -1.42, 1.72), (.1, .1, .09), '#5b5450', .4)] + [((s * .17, y, .3), (.1, .12, .3), '#625c57', .4) for s in (-1, 1) for y in (-.54, .54)]).m, bay=coatfur('bay', '#5d3a25', '#372116', '#805338', [((0, -1.16, 2.1), (.03, .05, .05), '#efe6d6', .2)] + [((s * .17, y, .3), (.1, .12, .3), '#211915', .4) for s in (-1, 1) for y in (-.54, .54)]).m)
MANE = dict(chestnut=fur('mane1', '#d9a866', '#a5703a', '#f0cd94').m, grey=fur('mane2', '#dcd6cb', '#a59f95', '#f4f0e8').m, bay=fur('mane3', '#2b211c', '#17110e', '#4a3a31').m)
trunk = [((.235, .37, .3), (0, -.34, 1.2)), ((.235, .42, .275), (0, .04, 1.18)), ((.25, .33, .285), (0, .42, 1.24)), ((.19, .2, .26), (0, -.56, 1.25), -22)]
head = [((.098, .15, .125), (0, -1.08, 2.0), 34), ((.072, .2, .085), (0, -1.23, 1.88), 42), ((.062, .09, .066), (0, -1.385, 1.735), 34), ((.05, .15, .05), (0, -1.16, 1.86), 46), ((.045, .05, .035), (0, -1.39, 1.68), 20)] + two([((.03, .05, .04), (.066, -1.13, 2.02), 30), ((.03, .1, .06), (.062, -1.1, 1.92), 40)])
NECK = [(0, -.36, 1.24, .22), (0, -.54, 1.4, .2), (0, -.7, 1.57, .165), (0, -.84, 1.74, .135), (0, -.95, 1.9, .115), (0, -1.03, 2.0, .1)]
def horse(n, slim=1.0):
    mat = COAT[n]; T = [((b[0][0] * slim, b[0][1], b[0][2] * slim),) + b[1:] for b in trunk]; a = skin(K, mat, T, (.105 * slim, .058, .04), head, .017, paw=(1.0, .8, 1.2), smooth=6, shape=furry(.002, 0, None, 30))
    o = [F.add(n, fuse([a, limb(NECK, mat, 1, 0, sides=30, rows=26, rough=0, flatten=1.32)], .017, mat, smooth=6, shape=furry(.003, .004, lambda p: .4, 20)), ALL, 3600)]
    for q, s in (('L', 1), ('R', -1)): o.append(F.add(n + 'ear' + q, ear_leaf(mat, inn, s, (.052, -1.0, 2.1), (.038, .15), (-8, 14, 16)), 'ear' + q, 150))
    crest = curve([(0, -1.05, 2.13, 0), (0, -.95, 2.06, 0), (0, -.82, 1.93, 0), (0, -.68, 1.79, 0), (0, -.53, 1.64, 0), (0, -.38, 1.51, 0)], 30)[:, :3]; L = []            # locks that fall to the right, a few to the left
    for i, c in enumerate(crest):
        for j in range(2):
            s = -1 if (i * 2 + j) % 7 else 1; w = .1 + .03 * sin(i * 1.7 + j); d = .2 + .07 * sin(i * 2.3 + j * 2); L.append(tube([(c[0], c[1], c[2] - .02), (c[0] + s * w * .7, c[1] - .01, c[2] + .012), (c[0] + s * w * 1.25, c[1] + .02 + .015 * sin(i), c[2] - d * .5), (c[0] + s * w * 1.3, c[1] + .05 + .03 * sin(i * 3 + j), c[2] - d - .04 * (i % 3))], [.024, .03, .022, .004], MANE[n], sides=7, rough=.004))
    L += [tube([(x, -1.02, 2.14), (x * 1.3, -1.14, 2.13), (x * 1.5, -1.22, 2.02), (x * 1.1, -1.27, 1.95)], [.02, .024, .016, .003], MANE[n], sides=7, rough=.003) for x in (-.04, -.012, .015, .042)]
    o.append(F.add(n + 'mane', join(L), 'neck head chest', 1500, share=.8))
    T = [tube(curve([(0, .7, 1.42, 0), (x * .4, .82 + abs(x) * .2, 1.36, 0), (x, .9, 1.12, 0), (x * 1.2, .9 + .04 * sin(i), .85, 0), (x * .8, .88 + .05 * cos(i * 2), .55 + .05 * sin(i * 3), 0)], 9)[:, :3].tolist(), [.03, .042, .046, .046, .044, .038, .03, .018, .004], MANE[n], sides=8, rough=.005) for i, x in enumerate((-.1, -.06, -.02, .02, .06, .1, 0, .04))]
    o.append(F.add(n + 'tail', join(T), 'tail tail2', 700, share=.7))
    return o + eye2(F, n + 'eye', .088, -1.15, 2.03, .027, None, 62) + [F.add(n + 'nose', join([ball((.012, .02, .015), dressed_nose(), at(s * .036, -1.463, 1.735, rx=30), seg=10) for s in (-1, 1)] + [line([(s * .058, -1.36, 1.69), (s * .03, -1.43, 1.672), (0, -1.45, 1.668)], .003, dressed_nose()) for s in (-1, 1)]), 'head', 110, fine=True)]
hv = [F.add('hooves', join([lathe([(.066, 0), (.068, .008), (.052, .1), (.03, .108)], hoof, at(s * .17, y - .03, 0), sides=18) for s in (-1, 1) for y in (-.54, .54)]), 'pawFL pawFR pawBL pawBR', 260)]
# saddle and bridle
hide = leather('hide', '#6a3f24').m; soft = leather('soft', '#8a5a34').m; brass = iron('brass', '#b98d3c', '#f0cf80', '#6a5a34', rusty=.1, metal=.85).m; rug = cloth('rug', '#8c3b2e', '#c9a25a', stripes=14).m
def sheet(mat, y0, y1, a, off, t):
    """a cloth laid over the back, hanging down a degrees on each side"""
    bm = bmesh.new(); G = []; m, n = 26, 14
    for lay, h in ((0, off + t), (1, off)):
        for j in range(n + 1):
            y = y0 + (y1 - y0) * j / n; row = []
            for i in range(m + 1):
                q = math.radians(-a + 2 * a * i / m); rx, rz = .245 + h, .285 + h; row.append(bm.verts.new((rx * sin(q), y, 1.19 + rz * cos(q) + .004 * sin(j * 1.9 + i))))
            G.append(row)
    U, D = G[:n + 1], G[n + 1:]
    for j in range(n):
        for i in range(m): bm.faces.new((U[j][i], U[j][i + 1], U[j + 1][i + 1], U[j + 1][i])); bm.faces.new((D[j][i], D[j + 1][i], D[j + 1][i + 1], D[j][i + 1]))
    for j in range(n):
        for i in (0, m): bm.faces.new((U[j][i], U[j + 1][i], D[j + 1][i], D[j][i]))
    for i in range(m):
        for j in (0, n): bm.faces.new((U[j][i], D[j][i], D[j][i + 1], U[j][i + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, mat, None, 2)
def hoop(c, rx, rz, tilt, r, mat, n=30): return tube([tuple(at(*c, rx=tilt) @ V3((rx * cos(i / n * tau), 0, rz * sin(i / n * tau)))) for i in range(n + 1)], r, mat, sides=8)
tack = [F.add('rug', sheet(rug, -.2, .4, 74, .016, .014), 'body chest', 420), F.add('flaps', sheet(hide, -.1, .22, 60, .034, .018), 'body chest', 300),
        F.add('saddle', join([fuse([ball((.15, .2, .05), soft, at(0, .06, 1.53)), ball((.05, .05, .085), soft, at(0, -.13, 1.575, rx=-18)), ball((.15, .055, .09), soft, at(0, .24, 1.575, rx=20))], .01, soft, smooth=5), ball((.036, .036, .02), brass, at(0, -.145, 1.665), seg=14), hoop((0, -.02, 1.19), .262, .3, 0, .016, hide)] + [tube([(s * .25, .02, 1.36), (s * .3, .02, 1.1), (s * .3, .02, .98)], .012, hide, sides=6) for s in (-1, 1)] + [tube([(s * .3 + .055 * cos(a), .02, .91 + .07 * sin(a)) for a in [i / 14 * tau for i in range(15)]], .009, brass, sides=6) for s in (-1, 1)] + [tube([(s * .19, .32, 1.44), (s * .25, .33, 1.42), (s * .29, .34, 1.3)], .012, hide, sides=6) for s in (-1, 1)] + [ball((.07, .12, .1), hide, at(s * .29, .36, 1.22), seg=16) for s in (-1, 1)] + [ball((.012,) * 3, brass, at(s * .362, .36, 1.24), seg=8) for s in (-1, 1)]), 'body chest', 1300),
        F.add('bridle', join([hoop((0, -1.3, 1.81), .078, .098, 42, .011, hide), hoop((0, -1.06, 2.02), .112, .15, 16, .011, hide)] + [tube([(s * .08, -1.3, 1.82), (s * .098, -1.17, 1.93), (s * .108, -1.07, 2.03)], .01, hide, sides=6) for s in (-1, 1)] + [hoop((s * .078, -1.35, 1.72), .001, .03, 0, .007, brass, 14) for s in (-1, 1)]), 'head', 420, fine=True),
        F.add('reins', join([tube(curve([(s * .08, -1.35, 1.71, 0), (s * .17, -1.05, 1.6, 0), (s * .2, -.72, 1.6, 0), (s * .13, -.38, 1.66, 0), (0, -.17, 1.665, 0)], 16)[:, :3].tolist(), .009, hide, sides=6) for s in (-1, 1)]), 'head neck chest', 260, fine=True)]
F.figure('saddled', horse('chestnut') + hv + tack, size=1.6); F.figure('grey', horse('grey', .97) + hv, size=1.6); F.figure('bay', horse('bay', 1.02) + hv, size=1.6); F.done(1024, dist=1.9)
