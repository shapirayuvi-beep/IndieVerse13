"""Heads, hands, legs, sleeves, boots, hats and coats of the two-legged figures. Every function adds pieces to a Folk and returns their names."""
from body import *

HZ = 1.265                                                                              # middle of the head
EYE = NOSE = SHINE = None
def small():
    """materials every head needs"""
    global EYE, NOSE, SHINE
    if EYE is None or EYE.name not in PAINTS: EYE = flat('eye', '#15100e', .1).m; NOSE = flat('nose', '#241b19', .3).m; SHINE = flat('shine', '#f4ead6', .5).m


def eyes(F, n, x, y, z, lid, r=.026, droop=.42, turn=14, white=None):
    """dark wet eyes with a light in them, under a thick lid"""
    small(); P = []; r *= 1.22; y -= .006
    for s in (-1, 1):
        c = V3((s * x, y, z)); P.append(ball((r, r * .92, r * 1.06), EYE if white is None else white, at(*c), seg=18)); P.append(ball((r * .24, r * .16, r * .27), SHINE, at(c.x - r * .3, c.y - r * .86, c.z + r * .42), seg=8))
        if white: P.append(ball((r * .62, r * .4, r * .7), EYE, at(c.x * .97, c.y - r * .62, c.z), seg=14))
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < droop], context='VERTS'); thicken(bm, .12)
        for v in bm.verts: v.co *= r * 1.17
        P.append(finish(bm, lid, at(*c, rx=-14, ry=s * turn * .8), 3))
    return [F.add(n, join(P), 'head', 420, share=2.2)]


def line(pts, r, mat): return tube(curve([(*p, 0) for p in pts], 12)[:, :3].tolist(), r, mat, sides=6)
def mouth(F, n, y, z, w, drop=.012, stem=.016, mat=None):
    small(); m = mat or NOSE; P = [line([(0, y - .004, z + stem), (0, y - .002, z)], .003, m)]
    for s in (-1, 1): P.append(line([(0, y - .002, z), (s * w * .5, y + .006, z - drop), (s * w, y + .03, z - drop * .2)], [.0035] * 11 + [.002], m))
    return [F.add(n, join(P), 'head', 130, fine=True)]
def whiskers(F, n, x, y, z, long=.13):
    small(); return [F.add(n, join([tube([(s * x, y, z - i * .012), (s * (x + long * .55), y - .012, z + .004 - i * .024), (s * (x + long), y + .015, z - .008 - i * .035)], [.0018, .0014, .0007], SHINE, sides=4) for s in (-1, 1) for i in range(3)]), 'head', 220, fine=True, share=.5)]
def nose(F, n, y, z, w=.03, h=.021):
    small(); return [F.add(n, blob([((w, w * .66, h), (0, y, z)), ((w * .6, w * .6, h * .8), (0, y + .004, z - h * .6))], NOSE, .0035, 2), 'head', 150, share=1.6)]


def ear_leaf(mat, inner, s, base, size, lean=(0, 0, 0), cup=.35, point=1.0):
    """a thin cupped ear standing on `base`; size: half width, height. point 1: round tip, 2: sharp"""
    P = []
    for m, k, off in ((mat, 1.0, 0.0), (inner, .72, -min(.006, size[0] * .1))):
        bm = bmesh.new(); g = []
        for i in range(15):
            u = i / 14; w = size[0] * k * (sin(math.pi * min(1, .22 + .78 * u)) ** (.62 if point < 1.5 else 1.0) if point < 1.5 else (1 - u) ** .8 * (1 + .55 * u)); row = []
            for j in range(9):
                v = j / 4 - 1; row.append(bm.verts.new((v * w, off - size[0] * cup * (abs(v) ** 2) * (1 - .3 * u) + size[0] * .18 * sin(u * 3), u * size[1] * (.96 if k < 1 else 1) + (min(.01, size[1] * .05) if k < 1 else 0))))
            g.append(row)
        for a, b in zip(g, g[1:]):
            for j in range(8): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        thicken(bm, min(.012, size[0] * .2) if k == 1 else .0015); P.append(finish(bm, m, at(s * base[0], base[1], base[2], rx=lean[0], ry=s * lean[1], rz=-s * lean[2]), 2))
    o = join(P); return o
def ears(F, n, mat, inner, base, size, lean=(0, 0, 0), tris=150, **kw): return [F.add(n + k, ear_leaf(mat, inner, s, base, size, lean, **kw), 'ear' + k, tris) for k, s in (('L', 1), ('R', -1))]


def bear(F, n, base='#8a5f3f', dark='#5e3e28', light='#b98d62', pale='#d8b98c'):
    f = coatfur(n + '_fur', base, dark, light, [((0, -.2, 1.225), (.1, .13, .075), pale, .16)]).m; skull = blob([((.165, .15, .148), (0, .01, 1.275)), ((.07, .075, .056), (0, -.15, 1.225)), ((.045, .06, .03), (0, -.15, 1.19)), ((.05, .06, .04), (0, -.13, 1.262)), ((.085, .085, .11), (0, .02, 1.12))] + two([((.078, .08, .072), (.088, -.05, 1.212)), ((.05, .032, .02), (.066, -.112, 1.356), 0, 14, 0), ((.056, .03, .055), (.128, .02, 1.402), 0, 20, 0)]), f, .0065, 5, furry(.0035, .012, lambda p: 1.0 if abs(p[0]) > .1 and p[2] < 1.3 else .3))
    pinna = join([ball((.033, .012, .034), flat(n + '_in', '#a9775e', .9).m, at(s * .127, -.006, 1.404, ry=s * 20), seg=16) for s in (-1, 1)])
    return [F.add(n, skull, 'neck', 1500, share=1.7), F.add(n + '_ear', pinna, 'head', 70)] + eyes(F, n + '_eye', .068, -.124, 1.297, f, .023) + nose(F, n + '_nose', -.222, 1.247) + mouth(F, n + '_mouth', -.216, 1.208, .04)
def rabbit(F, n, base='#b9a88f', dark='#8d7a63', light='#dccfb8', pale='#efe6d4'):
    f = coatfur(n + '_fur', base, dark, light, [((0, -.18, 1.2), (.075, .1, .07), pale, .2), ((0, -.1, 1.12), (.07, .12, .08), pale, .2)]).m; inn = coatfur(n + '_in', '#d9a99a', '#b98476', '#f0cdbf').m
    skull = blob([((.137, .15, .143), (0, .0, 1.27)), ((.056, .07, .052), (0, -.142, 1.232)), ((.03, .04, .024), (0, -.142, 1.188)), ((.078, .08, .11), (0, .02, 1.12))] + two([((.042, .046, .038), (.03, -.166, 1.215)), ((.066, .075, .066), (.07, -.05, 1.212)), ((.045, .03, .018), (.07, -.085, 1.356), 0, 18, 0)]), f, .006, 5, furry(.003, .011, lambda p: 1.0 if abs(p[0]) > .085 and p[2] < 1.28 else .2))
    teeth = join([slab((.013, .007, .024), SHINE if SHINE else flat('tooth', '#f4ead6', .5).m, at(s * .0075, -.186, 1.176), cuts=(0, 0, 0), edge=.003, rough=0) for s in (-1, 1)])
    return [F.add(n, skull, 'neck', 1300, share=1.7), F.add(n + '_teeth', teeth, 'head', 40, fine=True)] + ears(F, n + '_e', f, inn, (.055, .02, 1.385), (.043, .31), (-8, 13, 12), 190) + eyes(F, n + '_eye', .083, -.092, 1.292, f, .025, turn=24) + nose(F, n + '_nose', -.212, 1.243, .02, .014) + mouth(F, n + '_mouth', -.21, 1.212, .03, .012) + whiskers(F, n + '_w', .05, -.18, 1.215)
def fox(F, n, base='#b8602c', dark='#7f3d1c', light='#e09a55', pale='#f0e2c8', ear='#3a2820'):
    f = coatfur(n + '_fur', base, dark, light, [((0, -.2, 1.165), (.11, .22, .07), pale, .14), ((.12, -.05, 1.19), (.075, .1, .075), pale, .2), ((-.12, -.05, 1.19), (.075, .1, .075), pale, .2), ((0, -.1, 1.08), (.1, .14, .1), pale, .2)]).m; e = coatfur(n + '_e', base, dark, light, [((0, 0, 1.54), (.4, .4, .07), ear, .3)]).m; inn = coatfur(n + '_in', '#e6cfae', '#b99b78', '#fff0d8').m
    skull = blob([((.142, .135, .125), (0, .0, 1.275)), ((.052, .1, .044), (0, -.16, 1.232)), ((.032, .06, .03), (0, -.225, 1.226)), ((.03, .08, .018), (0, -.16, 1.196)), ((.075, .08, .11), (0, .02, 1.12))] + two([((.07, .08, .055), (.075, -.02, 1.215), 0, 22, 0), ((.05, .04, .035), (.118, .0, 1.19), 0, 40, 0), ((.022, .022, .035), (.15, .005, 1.165), 0, 42, 0), ((.05, .035, .02), (.066, -.095, 1.345), 0, 20, 0)]), f, .006, 4, furry(.003, .017, lambda p: 1.0 if abs(p[0]) > .09 and p[2] < 1.25 else .15))
    return [F.add(n, skull, 'neck', 1500, share=1.7)] + ears(F, n + '_e', e, inn, (.082, .02, 1.355), (.057, .165), (-6, 17, 16), 130, point=2.0, cup=.45) + eyes(F, n + '_eye', .068, -.107, 1.29, f, .0215, turn=22, droop=.28) + nose(F, n + '_nose', -.287, 1.24, .02, .016) + mouth(F, n + '_mouth', -.27, 1.21, .036, .004)
def mouse(F, n, base='#8d8078', dark='#625750', light='#b8aaa0', pale='#e2d5c4'):
    f = coatfur(n + '_fur', base, dark, light, [((0, -.18, 1.18), (.09, .14, .07), pale, .2)]).m; inn = coatfur(n + '_in', '#d6a495', '#b58072', '#efc8ba').m
    skull = blob([((.14, .145, .132), (0, .0, 1.265)), ((.056, .085, .05), (0, -.15, 1.228)), ((.03, .04, .028), (0, -.212, 1.225)), ((.075, .08, .11), (0, .02, 1.12))] + two([((.062, .07, .058), (.08, -.05, 1.205)), ((.045, .03, .018), (.066, -.095, 1.347), 0, 18, 0)]), f, .006, 5, furry(.003, .009, lambda p: 1.0 if abs(p[0]) > .09 else .1))
    return [F.add(n, skull, 'neck', 1200, share=1.7)] + ears(F, n + '_e', f, inn, (.108, .03, 1.33), (.082, .165), (-4, 34, 14), 190, cup=.28) + eyes(F, n + '_eye', .072, -.108, 1.286, f, .0235, turn=20) + nose(F, n + '_nose', -.25, 1.236, .018, .015) + mouth(F, n + '_mouth', -.226, 1.202, .028, .008) + whiskers(F, n + '_w', .035, -.21, 1.22, .15)
def badger(F, n, base='#6a635b', dark='#37322e', light='#9a9086', pale='#e6dbc6'):
    f = coatfur(n + '_fur', base, dark, light, [((0, -.12, 1.25), (.135, .13, .16), pale, .12), ((.078, -.11, 1.31), (.034, .13, .1), '#352d29', .2), ((-.078, -.11, 1.31), (.034, .13, .1), '#352d29', .2)]).m; inn = flat(n + '_in', '#e8dcc6', .9).m
    skull = blob([((.16, .155, .138), (0, .01, 1.27)), ((.066, .115, .054), (0, -.165, 1.215), 6, 0, 0), ((.04, .05, .034), (0, -.25, 1.212)), ((.046, .09, .028), (0, -.14, 1.17)), ((.08, .08, .11), (0, .02, 1.12))] + two([((.07, .08, .062), (.09, -.045, 1.2)), ((.046, .028, .02), (.066, -.108, 1.347), 0, 16, 0), ((.045, .022, .046), (.135, .025, 1.38), 0, 28, 0)]), f, .0065, 5, furry(.004, .014, lambda p: 1.0 if abs(p[0]) > .09 and p[2] < 1.28 else .2))
    return [F.add(n, skull, 'neck', 1500, share=1.7), F.add(n + '_ear', join([ball((.027, .01, .028), inn, at(s * .135, .006, 1.38, ry=s * 28), seg=14) for s in (-1, 1)]), 'head', 60)] + eyes(F, n + '_eye', .075, -.12, 1.29, f, .0225) + nose(F, n + '_nose', -.29, 1.228, .028, .02) + mouth(F, n + '_mouth', -.283, 1.194, .038, .006) + whiskers(F, n + '_w', .045, -.23, 1.205)
def otter(F, n, base='#6f4c36', dark='#472e20', light='#9c7453', pale='#d9c1a0'):
    f = coatfur(n + '_fur', base, dark, light, [((0, -.15, 1.17), (.13, .2, .075), pale, .16), ((0, -.08, 1.08), (.1, .14, .1), pale, .2)]).m
    skull = blob([((.15, .155, .12), (0, .005, 1.27)), ((.085, .07, .05), (0, -.135, 1.222)), ((.04, .05, .026), (0, -.14, 1.186)), ((.09, .09, .11), (0, .02, 1.12))] + two([((.045, .05, .04), (.04, -.16, 1.212)), ((.07, .08, .055), (.09, -.04, 1.205)), ((.028, .018, .026), (.142, .02, 1.332), 0, 40, 0), ((.05, .03, .016), (.066, -.108, 1.335), 0, 12, 0)]), f, .006, 5, furry(.0028, .007, lambda p: 1.0 if abs(p[0]) > .1 else .2))
    return [F.add(n, skull, 'neck', 1400, share=1.7)] + eyes(F, n + '_eye', .078, -.121, 1.283, f, .02) + nose(F, n + '_nose', -.202, 1.246, .03, .019) + mouth(F, n + '_mouth', -.206, 1.202, .042, .01) + whiskers(F, n + '_w', .065, -.18, 1.215, .12)
def ram(F, n, base='#d2c4aa', dark='#a08f74', light='#f0e6d0', pale='#8a7763'):
    f = coatfur(n + '_fur', base, dark, light, [((0, -.18, 1.22), (.09, .2, .13), pale, .14)]).m; h = wood(n + '_horn', '#b59a6c', '#6e5636', '#e0c999', bump=.006).m; w = fur(n + '_wool', '#d8cbb2', '#9c8c72', '#f6eedc', .004).m
    skull = blob([((.13, .135, .13), (0, .01, 1.265)), ((.062, .1, .062), (0, -.14, 1.222), 16, 0, 0), ((.052, .05, .042), (0, -.215, 1.19)), ((.08, .08, .11), (0, .02, 1.12))] + two([((.026, .06, .024), (.175, .0, 1.255), 0, 20, -70), ((.045, .035, .022), (.066, -.1, 1.325), 0, 18, 0)]), f, .006, 5, furry(.002, .004, lambda p: 1))
    wool = blob([((.045 + .012 * ((i * 7) % 5) / 5,) * 3, (.115 * cos(a) * (1 if j < 2 else .5), .02 + .12 * sin(a) * (1 if j < 2 else .5), 1.335 + j * .032)) for j in range(3) for i, a in enumerate([k / 11 * tau + j for k in range(11)]) if not (j == 0 and sin(a) < -.3)], w, .008, 2, lambda co, nr, g, r: co + nr * np.array([.006 * sin(noise3(p, 40) * 9) for p in co])[:, None]); horns = []
    for s in (-1, 1):
        pts = []; rr = []
        for i in range(40): a = i / 39 * 5.6; q = .125 * (1 - .5 * i / 39); pts.append((s * (.115 + .13 * (i / 39) ** 1.1), .05 - q * cos(a + 1.9) * .95 - .02, 1.31 + q * sin(a + 1.9) - .03)); rr.append((.05 * (1 - i / 42) + .005) * (1 + .07 * sin(i * 1.9)))
        horns.append(tube(pts, rr, h, sides=16))
    return [F.add(n, skull, 'neck', 1100, share=1.7), F.add(n + '_wool', wool, 'head', 600), F.add(n + '_horn', join(horns), 'head', 620)] + eyes(F, n + '_eye', .083, -.097, 1.28, f, .021, turn=26) + nose(F, n + '_nose', -.258, 1.2, .026, .014) + mouth(F, n + '_mouth', -.252, 1.17, .034, .006)
def owl(F, n, base='#8c7455', dark='#4f3d2a', light='#c4a980', pale='#e8d8b8'):
    f = coatfur(n + '_fur', base, dark, light, [((.066, -.12, 1.28), (.076, .13, .088), pale, .1), ((-.066, -.12, 1.28), (.076, .13, .088), pale, .1)]).m; bk = wood(n + '_beak', '#c9973f', '#7c5522', '#f0cf80', bump=.001).m
    def disc(co, nr, g, r):
        out = furry(.003, .012, lambda p: 1.0 if p[2] < 1.2 or abs(p[0]) > .12 else .1)(co, nr, g, r)
        for s in (-1, 1): d = np.hypot(co[:, 0] - s * .066, co[:, 2] - 1.28); k = (co[:, 1] < -.04); out = out + nr * (k * (.012 * np.exp(-((d - .078) / .014) ** 2) - .012 * np.exp(-(d / .05) ** 2)))[:, None]
        return out
    skull = blob([((.168, .15, .15), (0, .01, 1.27)), ((.1, .09, .13), (0, .02, 1.12))] + two([((.022, .03, .06), (.125, -.03, 1.415), -10, 36, 0), ((.08, .06, .085), (.066, -.08, 1.28))]), f, .0065, 4, disc); beak = blob([((.02, .03, .026), (0, -.158, 1.262)), ((.012, .018, .028), (0, -.176, 1.238), -14, 0, 0)], bk, .0035, 2)
    amber = flat(n + '_amber', '#e0a03a', .15).m
    return [F.add(n, skull, 'neck', 1500, share=1.7), F.add(n + '_beak', beak, 'head', 120)] + eyes(F, n + '_eye', .066, -.14, 1.29, f, .034, droop=.5, white=amber)


def legs(F, n, mat, tint=1, r=(.1, .084, .074), top=.56, end=.13, cuff=True, tris=330, seed=0):
    out = []
    for k, s in (('L', 1), ('R', -1)):
        o = limb([(s * .085, .005, top, r[0]), (s * .1, 0, .45, r[0] * .97), (s * .11, -.012, .3, r[1]), (s * .112, .0, .2, r[2]), (s * .112, .008, end, r[2] * 1.02)], mat, seed + s, .008, (.55, .93))
        if cuff: o = join([o, limb([(s * .112, .008, end + .04, r[2] * 1.12), (s * .112, .008, end + .015, r[2] * 1.17), (s * .112, .008, end - .01, r[2] * 1.12)], mat, 5, 0, sides=30, rows=10)])
        out.append(F.add(n + k, o, 'leg' + k, tris, tint))
    return out
def boots(F, n, mat, sole, k=1.0, lace=None, tris=260, high=.0):
    out = []
    for q, s in (('L', 1), ('R', -1)):
        x = s * .112; o = blob([((.06 * k, .066 * k, .075 + high * .5), (x, .012, .115 + high * .5)), ((.06 * k, .075 * k, .05), (x, .0, .07)), ((.06 * k, .085 * k, .046), (x + s * .006, -.075, .055), 0, 0, -s * 7), ((.052 * k, .05 * k, .04), (x + s * .012, -.125, .05))], mat, .007, 4); P = [o]
        bm = bmesh.new(); a = [bm.verts.new((x + s * .006 * (1 - sin(t)) + (.063 + .006 * (sin(t) < 0)) * k * cos(t), -.045 + .125 * k * sin(t), .022)) for t in [i / 28 * tau for i in range(28)]]; bm.faces.new(a); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.022); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(finish(bm, sole, None, 2, smooth=False)); P.append(limb([(x, .012, .17 + high, .067 * k), (x, .012, .182 + high, .07 * k), (x, .012, .195 + high, .067 * k)], sole, 1, 0, sides=26, rows=8))
        if lace:
            for i in range(3): P.append(tube([(x - .032, -.055 - .022 * i, .125 - .018 * i), (x, -.07 - .022 * i, .13 - .018 * i), (x + .032, -.055 - .022 * i, .125 - .018 * i)], .0045, lace, sides=5))
        out.append(F.add(n + q, join(P), 'foot' + q, tris))
    return out
def feet(F, n, mat, tris=240, long=1.0):
    """bare paws"""
    return [F.add(n + q, blob([((.05, .058, .075), (s * .112, .012, .1)), ((.055, .1 * long, .04), (s * .117, -.055 * long, .045), 0, 0, -s * 6)] + [((.018, .03, .021), (s * .117 + dx, -.135 * long + abs(dx) * .4, .032)) for dx in (-.036, -.012, .012, .036)], mat, .006, 3, furry(.002, .005, lambda p: p[2] > .08)), 'foot' + q, tris) for q, s in (('L', 1), ('R', -1))]


def arms(F, n, mat, tint=1, r=(.074, .064, .056), end=.63, cuff=None, tris=320, seed=0, cuffw=.0):
    out = []
    for k, s in (('L', 1), ('R', -1)):
        o = limb([(s * .06, .004, .985, r[0] * .35), (s * .11, .002, .995, r[0] * .85), (s * .17, .0, .995, r[0] * 1.1), (s * .222, .0, .92, r[0]), (s * .262, .005, .8, r[1]), (s * .288, -.012, .7, (r[1] + r[2]) / 2 + cuffw * .4), (s * .306, -.028, end, r[2] + cuffw)], mat, seed + s * 3, .007, (.66,))
        if cuff: o = join([o, limb([(s * .299, -.022, end + .045, r[2] * 1.12 + cuffw), (s * .304, -.026, end + .02, r[2] * 1.2 + cuffw), (s * .309, -.031, end - .006, r[2] * 1.14 + cuffw)], cuff, 5, 0, sides=30, rows=10)])
        out.append(F.add(n + k, o, 'arm' + k, tris, tint))
    return out
def hands(F, n, mat, tris=300, k=1.0, fingers=4, furred=True):
    out = []
    for q, s in (('L', 1), ('R', -1)):
        dy = [(i - (fingers - 1) / 2) * .021 * k * (4 / fingers) for i in range(fingers)]
        B = [((.026 * k, .04 * k, .042 * k), (s * .322, -.048, .555)), ((.032 * k, .034 * k, .04 * k), (s * .315, -.036, .595)), ((.0145 * k, .016 * k, .033 * k), (s * .308, -.09, .55), -30, 0, 0)]
        for i, d in enumerate(dy): B += [((.014 * k, .0125 * k * (4 / fingers) ** .5, .028 * k), (s * .327, -.048 + d, .513 - .006 * (abs(d) < .02))), ((.013 * k, .0115 * k * (4 / fingers) ** .5, .02 * k), (s * .318, -.05 + d, .487 - .006 * (abs(d) < .02)), 0, -s * 22, 0)]
        out.append(F.add(n + q, blob(B, mat, .0048, 2, furry(.0015, .003, lambda p: p[2] > .56) if furred else None), 'hand' + q, tris + 80))
    return out


def strap(pts, w, mat, t=.012, n=26, wob=.0):
    """a flat band lying on the body along a line"""
    P = curve([(*p, 0) for p in pts], n)[:, :3]; bm = bmesh.new(); rows = []
    for i, p in enumerate(P):
        t_ = V3(P[min(i + 1, n - 1)]) - V3(P[max(0, i - 1)]); t_.normalize(); out = V3((p[0], p[1], 0)); out = (out - t_ * out.dot(t_)).normalized(); sd = t_.cross(out); rows.append([bm.verts.new(V3(p) + sd * a * w / 2 + out * (b + wob * sin(i * 1.3 + a))) for a, b in ((-1, 0), (-1, t * .7), (-.8, t), (.8, t), (1, t * .7), (1, 0))])
    for a, b in zip(rows, rows[1:]):
        for j in range(6): bm.faces.new((a[j], a[(j + 1) % 6], b[(j + 1) % 6], b[j]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, mat, None, 4)
def ring(z, rx, ry, cy=0.0, n=40, wob=0.0): return [(cos(i / n * tau) * rx, sin(i / n * tau) * ry + cy, z + wob * sin(i / n * tau * 3)) for i in range(n + 1)]
def belt(F, n, mat, metal, z=.66, rx=.178, ry=.15, cy=-.008, w=.045, tint=0):
    P = [strap(ring(z, rx, ry, cy, 48, .003), w, mat, .013, 64), join([tube([(-.026, -ry + cy - .018, z - .024), (.026, -ry + cy - .018, z - .024), (.026, -ry + cy - .018, z + .024), (-.026, -ry + cy - .018, z + .024), (-.026, -ry + cy - .018, z - .024)], .0055, metal, sides=6), tube([(0, -ry + cy - .02, z), (.03, -ry + cy - .02, z)], .004, metal, sides=5)])]
    return [F.add(n, join(P), 'spine hips', 300, tint)]
def buttons(F, n, metal, pts, r=.0125): return [F.add(n, join([lathe([(r, 0), (r * 1.05, .004), (r * .75, .008), (r * .3, .0085)], metal, at(*p, rx=90), sides=14) for p in pts]), 'torso', 34 * len(pts), fine=True)]
def scarf(F, n, mat, tint=2, r=.118, z=1.06, end=.3, seed=3):
    P = []
    for i, (h, q) in enumerate(((z, r), (z + .042, r * .88))): P.append(tube([(cos(a) * q, sin(a) * q * .95 - .004, h + .012 * sin(a * 2 + i * 2) - .02 * max(0, -sin(a))) for a in [k / 44 * tau for k in range(45)]], [.036 + .005 * sin(k * .9 + i) for k in range(45)], mat, seed=seed + i, sides=16, rough=.006))
    o = slab((.095, .024, end), mat, at(-.05, -r - .062, z - .04 - end / 2, rx=-3, ry=5), seed=seed, cuts=(6, 1, 14), edge=.008, rough=.006, bend=.012); P.append(o)
    for i in range(7): P.append(tube([(-.09 + i * .0135, -r - .055, z - .035 - end), (-.092 + i * .014, -r - .058 + .004 * sin(i), z - .075 - end)], [.005, .0025], mat, seed=i, sides=5))
    return [F.add(n, join(P), 'torso', 620, tint)]
def tail(F, n, mat, keys, tris=300, tuft=.012): return [F.add(n, blob([((r, r, r * 1.05), (x, y, z)) for x, y, z, r in curve(keys, 22)], mat, .009, 3, furry(.004, tuft, lambda p: 1, 9)), 'tail', tris)]
def cap(F, n, mat, tint=2, z=1.375, r=.135, brim=None, tall=.09, tilt=(-6, 5)):
    """a soft cap with a peak, or a hat with a brim all round"""
    M = at(0, .012, z, rx=tilt[0], ry=tilt[1]); P = [lathe([(r * k, h) for k, h in curve([(1.0, -.012), (1.04, .012), (1.1, tall * .45), (.95, tall * .85), (.6, tall * 1.08), (.12, tall * 1.12)], 22)], mat, M, sides=48, rough=.006), tube([M @ V3((cos(a) * r * 1.02, sin(a) * r * 1.02, .0)) for a in [k / 40 * tau for k in range(41)]], .009, mat, sides=8)]
    bm = bmesh.new(); a0, a1, w = (0, tau, brim) if brim else (-math.pi * .86, -math.pi * .14, .07); g = []
    for i in range(37):
        a = a0 + (a1 - a0) * i / 36; k = 1.0 if brim else sin(i / 36 * math.pi) ** .6; g.append([bm.verts.new(M @ V3((cos(a) * (r + w * k * u), sin(a) * (r + w * k * u), -.002 - .02 * u * u * (1 if not brim else .4 + .9 * sin(a * 2 + 1)) + .004 * sin(a * 5)))) for u in (0, .3, .6, .85, 1)])
    for u, v in zip(g, g[1:]):
        for j in range(4): bm.faces.new((u[j], u[j + 1], v[j + 1], v[j]))
    if brim: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    thicken(bm, .009); P.append(finish(bm, mat, None, 3)); return [F.add(n, join(P), 'head', 460, tint)]
def pack(F, n, canvas, strapm, roll, tint=0):
    pk = blob([], canvas) if False else fuse([slab((.25, .15, .3), canvas, at(0, .235, .86), edge=.05, segs=3, rough=.014, cuts=(4, 3, 5)), ball((.105, .06, .085), canvas, at(0, .31, .8), seg=20), ball((.13, .085, .05), canvas, at(0, .235, 1.01), seg=20)], .0085, canvas, smooth=4, shape=lambda co, nr, g, r: co + nr * np.array([.007 * noise3(p, 12) for p in co])[:, None])
    P = [pk, tube([(-.17, .24, 1.07), (-.05, .245, 1.075), (.17, .24, 1.07)], [.05, .053, .05], roll, seed=4, sides=20, rough=.005)] + [tube([(x, .19, 1.02), (x, .245, 1.134), (x, .3, 1.07), (x, .325, .93), (x, .32, .72), (x, .2, .69)], .0075, strapm, sides=6, square=.4) for x in (-.075, .075)]
    P += [strap([(s * .1, .16, 1.03), (s * .118, .06, 1.088), (s * .118, -.07, 1.055), (s * .125, -.155, .94), (s * .15, -.12, .8), (s * .17, .02, .74), (s * .13, .16, .74)], .032, strapm, .01) for s in (-1, 1)]
    return [F.add(n, join(P), 'chest', 900, tint)]
