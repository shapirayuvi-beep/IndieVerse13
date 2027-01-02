"""Two people who are not animals. Bix, all rubber: a ball for a head with a small comet on a spring, from a game about jumping from comet to comet. Crease, a fox folded from one sheet of paper with a light inside,
from a game in which one folds the world."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import dressed, neonwear
from dressed import *
reset(); small(); neonwear.paints(); from neonwear import *
EYE, SHINE = dressed.EYE, dressed.SHINE
F = Folk('folk_neon5', 'biped')
rubA = flat('rubA', GREY, .25).m; rubB = flat('rubB', GREY, .3).m; paperA = flat('paperA', '#a8a8a8', .85).m; paperW = flat('paperW', '#fbf3e6', .85).m; paperS = flat('paperS', '#e3d3c6', .85).m; paperB = flat('paperB', GREY, .85).m; cheek = flat('cheek', '#ff8f9c', .4).m
# ---- Bix
ball_ = [F.add('ballhead', soft_ball(rubA, 1.06), 'head', 1200, 1, share=1.5)]
def on(x, z, off=0.0): return front(x / 1.06, HC + (z - HC) / 1.06) * 1.06 - off
bface = [F.add('ballface', join([ball((.03, .014, .044), EYE, at(s * .062, on(s * .062, 1.3) + .002, 1.3, rz=s * 14), seg=18) for s in (-1, 1)] + [ball((.01, .006, .013), SHINE, at(s * .062 - .009, on(s * .062, 1.3) - .012, 1.317), seg=8) for s in (-1, 1)] + [tube([(x, on(x, z, .002), z) for x, z in [(.055 * q, 1.222 - .024 * (1 - q * q)) for q in np.linspace(-1, 1, 15)]], .0075, EYE, sides=7)] + [ball((.022, .008, .015), cheek, at(s * .112, on(s * .112, 1.243) + .003, 1.243, rz=s * 32), seg=12) for s in (-1, 1)]), 'head', 620, share=1.6)]
seam = [F.add('ballseam', join([tube([(sin(a) * HX * 1.075, .012, HC + cos(a) * HZ_ * 1.075) for a in np.linspace(-2.5, 2.5, 50)], .013, rubB, sides=10), lathe([(.045, 0), (.05, .01), (.04, .025), (.016, .035)], rubB, at(0, .0, 1.437), sides=24)]), 'head', 420, 2)]
spr = [(cos(a) * .018, sin(a) * .018, 1.465 + a * .0031) for a in np.linspace(0, 30, 110)]
ant = [F.add('coil', tube(spr, .0045, graph, sides=6), 'head', 520, share=.5), F.add('comet', join([ball((.036,) * 3, amber, at(0, 0, 1.59), seg=16), tube([(.0, .0, 1.595), (.05, .03, 1.615), (.105, .05, 1.625), (.16, .055, 1.62)], [.03, .02, .012, .003], pink, sides=10)]), 'head', 260, 3, share=.6)]
def rolls():
    b = curve([(.5, .17, .16, 0), (.6, .205, .19, -.004), (.74, .212, .196, -.01), (.88, .19, .165, -.006), (1.0, .14, .12, 0), (1.07, .1, .1, .004)], 60); P = []
    for i in range(37): z = .48 + .59 * i / 36; r = [np.interp(z, b[:, 0], b[:, c]) for c in (1, 2, 3)]; p = .03 * abs(sin(math.pi * i / 7.2)) ** .7; P.append((z, r[0] + p - .01, r[1] + p - .01, r[2]))
    return shell(P, rubB, 0, 9, gather=.56, seed=4, rows=90, wall=.02, rough=0)
bod = [F.add('rolls', rolls(), 'torso', 1100, 2)]
coin = [F.add('coinbelt', join([strap(ring(.655, .232, .216, -.004, 48), .05, ink, .014, 64)] + [slab((.075, .04, .085), ink, at(s * .13, -.19, .63, rz=s * 34), cuts=(1, 1, 1), edge=.012, segs=2) for s in (-1, 1)]), 'spine hips', 420), F.add('coins', join([lathe([(0, 0), (.02, 0), (.02, .006), (0, .007)], amber, at(-.06 + .03 * i, -.236 + abs(i - 2) * .004, .655, rx=90), sides=16) for i in range(5)] + [pixels([(-1, 1), (1, 1), (-1, 0), (0, 0), (1, 0), (0, -1)], .022, 0, .82, pink, lambda x, z, off=0: -.229 - off, .004)]), 'spine', 260, 3, share=.5)]
bsl = arms(F, 'tube', rubA, 1, cuff=rubB, r=(.07, .066, .062), cuffw=.004); gl = hands(F, 'whiteglove', white, k=1.25, fingers=3, furred=False); blg = legs(F, 'tubeleg', rubA, 1, r=(.092, .084, .078), end=.15); bsh = boots(F, 'bounce', white, rubber, k=1.25, high=.0)
sole = [F.add('glowsole' + q, tube([(s * .114 + cos(a) * .088, -.05 + sin(a) * .15, .04) for a in [k / 32 * tau for k in range(33)]], .009, lime, sides=6), 'foot' + q, 120, 3, share=.4) for q, s in (('L', 1), ('R', -1))]
F.figure('bix', ball_ + bface + seam + ant + bod + coin + bsl + gl + blg + bsh + sole)
# ---- Crease
def folded(V, T, mats, name, thick=0.0):
    """flat triangles, one tone for each side of a fold. V: named corners; a name with a ' is its mirror image"""
    out = {}
    def p(n): q = V[n.rstrip("'")]; return (-q[0], q[1], q[2]) if n.endswith("'") else q
    for t, m in T:
        for mirror in (0, 1):
            k = [n if V[n][0] == 0 else n + "'" for n in t] if mirror else list(t)
            if mirror and all(V[n][0] == 0 for n in t): continue
            out.setdefault(m, []).append([p(n) for n in k])
    P = []
    for m, fs in out.items():
        bm = bmesh.new()
        for f in fs: bm.faces.new([bm.verts.new(q) for q in f])
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        c = V3((0, .02, 1.27)); flip_ = sum(1 if f.normal.dot(f.calc_center_median() - c) > 0 else -1 for f in bm.faces) < 0
        if flip_: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        P.append(finish(bm, mats[m], None, 3, smooth=False))
    return join(P)
H = dict(nose=(0, -.265, 1.2), top=(0, -.07, 1.41), brow=(0, -.15, 1.315), chin=(0, -.13, 1.12), back=(0, .15, 1.3), nape=(0, .12, 1.12), ck=(.185, -.03, 1.235), jaw=(.1, -.06, 1.12), tmp=(.13, -.03, 1.39), eye=(.08, -.135, 1.28), bk=(.13, .09, 1.24), e1=(.045, -.03, 1.415), e2=(.165, .01, 1.345), tip=(.15, .0, 1.62), eb=(.1, .06, 1.38))
T = [(('nose', 'brow', 'eye'), 0), (('nose', 'eye', 'ck'), 1), (('nose', 'ck', 'jaw'), 1), (('nose', 'jaw', 'chin'), 2), (('brow', 'top', 'tmp'), 0), (('brow', 'tmp', 'eye'), 0), (('eye', 'tmp', 'ck'), 0), (('top', 'back', 'tmp'), 2), (('tmp', 'back', 'bk'), 0), (('tmp', 'bk', 'ck'), 0), (('ck', 'bk', 'jaw'), 2), (('bk', 'nape', 'jaw'), 2), (('back', 'nape', 'bk'), 0), (('jaw', 'nape', 'chin'), 2), (('e1', 'tip', 'e2'), 0), (('e2', 'tip', 'eb'), 2), (('eb', 'tip', 'e1'), 0)]
pm = [paperA, paperW, paperS]
hd = [F.add('foldhead', folded(H, T, pm, 'head'), 'head', 400, 1, share=1.6, low=folded(H, T, pm, 'headl'))]
ln = lambda *n: [tube([tuple(V3(H[a]) * 1.004 + V3((0, 0, -.0045))) for a in n], .0036, amber, sides=5), tube([(-q[0], q[1], q[2]) for q in [tuple(V3(H[a]) * 1.004 + V3((0, 0, -.0045))) for a in n]], .0036, amber, sides=5)]
glow_ = [F.add('foldlight', join(ln('nose', 'brow', 'top') + ln('brow', 'tmp', 'ck') + ln('e1', 'tip', 'e2') + ln('nose', 'ck')), 'head', 420, 3, share=.5), F.add('foldeyes', join([slab((.034, .012, .012), EYE, at(s * .077, -.166, 1.262, rz=s * 32, ry=-s * 16), cuts=(0, 0, 0), edge=.003, rough=0) for s in (-1, 1)] + [slab((.03, .03, .024), EYE, at(0, -.262, 1.205, rx=20), cuts=(0, 0, 0), edge=.006, rough=0)]), 'head', 130, share=1.3)]
def pleats(z0, z1, r0, r1, n, deep, mat, sy=.93, seed=0, zig=.0):
    """a skirt of sharp folds"""
    bm = bmesh.new(); rows = []
    for i in range(7):
        u = i / 6; z = z1 + (z0 - z1) * u; r = r1 + (r0 - r1) * u ** .85; rows.append([bm.verts.new((cos(a) * (r + deep * (.25 + .75 * u) * (1 if j % 2 else -1)), sin(a) * (r + deep * (.25 + .75 * u) * (1 if j % 2 else -1)) * sy, z - (zig if j % 2 else 0) * (u > .99))) for j, a in enumerate([k / (2 * n) * tau for k in range(2 * n)])])
    for a, b in zip(rows, rows[1:]):
        for j in range(2 * n): bm.faces.new((a[j], b[j], b[(j + 1) % (2 * n)], a[(j + 1) % (2 * n)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); thicken(bm, .006); return finish(bm, mat, None, seed, smooth=False)
robe = [F.add('pleatrobe', pleats(.24, .7, .27, .17, 13, .016, paperA), 'coat', 700, 1), F.add('pleatchest', pleats(.66, 1.06, .2, .1, 11, .01, paperA, .88), 'torso', 520, 1), F.add('pleatcape', pleats(.84, 1.12, .255, .1, 9, .014, paperW, .86, zig=.05), 'chest spine uarmL uarmR', 520), F.add('belt', strap(ring(.69, .19, .176, -.002, 40), .05, paperB, .01, 44), 'spine hips', 260, 2)]
edge = [F.add('robeedge', tube([(cos(a) * (.27 + .016 * (1 if j % 2 else -1)), sin(a) * (.27 + .016 * (1 if j % 2 else -1)) * .93, .238) for j, a in enumerate([k / 26 * tau for k in range(27)])], .005, amber, sides=5), 'coat', 260, 3, share=.4)]
def cone(s):
    bm = bmesh.new(); K = [((s * .12, 0, 1.0), .06), ((s * .235, .0, .88), .062), ((s * .285, -.01, .73), .07), ((s * .31, -.03, .62), .088)]; rows = []
    for c, r in K: rows.append([bm.verts.new((c[0] + cos(a) * r * .9, c[1] + sin(a) * r, c[2] + s * cos(a) * r * .35)) for a in [k / 6 * tau for k in range(6)]])
    for a, b in zip(rows, rows[1:]):
        for j in range(6): bm.faces.new((a[j], a[(j + 1) % 6], b[(j + 1) % 6], b[j]))
    bm.faces.new(rows[0]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); thicken(bm, .006); return finish(bm, paperA, None, 2, smooth=False)
sl = [F.add('foldsleeve' + q, cone(s), 'arm' + q, 220, 1) for q, s in (('L', 1), ('R', -1))]; hnd = hands(F, 'paperhand', paperW, k=.95, fingers=3, furred=False); lg = legs(F, 'paperleg', paperS, 0, r=(.07, .06, .055), cuff=False)
ft = [F.add('foldfoot' + q, slab((.1, .2, .06), paperB, at(s * .115, -.045, .04, rz=-s * 6), cuts=(0, 0, 0), edge=.012, rough=0, segs=1), 'foot' + q, 60, 2) for q, s in (('L', 1), ('R', -1))]
def brush():
    K = [((0, .17, .55), .03), ((0, .33, .5), .075), ((0, .5, .5), .1), ((0, .66, .62), .07), ((0, .74, .76), .004)]; bm = bmesh.new(); rows = [[bm.verts.new((cos(a) * r, c[1] + sin(a) * r * .45, c[2] + sin(a) * r)) for a in [k / 4 * tau for k in range(4)]] for c, r in K]
    for a, b in zip(rows, rows[1:]):
        for j in range(4): bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, paperA, None, 2, smooth=False)
tl = [F.add('foldtail', brush(), 'tail', 200, 1), F.add('tailedge', tube([(.0, .36, .575), (0, .5, .605), (0, .64, .69), (0, .74, .765)], .005, amber, sides=5), 'tail', 60, 3, share=.4)]
house = [F.add('lighthouse', join([slab((.05, .05, .1), paperW, at(.21, -.13, .6, rz=20), cuts=(0, 0, 0), edge=.002, rough=0), slab((.06, .06, .012), paperB, at(.21, -.13, .655, rz=20), cuts=(0, 0, 0), edge=.002, rough=0)]), 'hips', 60), F.add('lamplet', slab((.036, .036, .034), amber, at(.21, -.13, .678, rz=20), cuts=(0, 0, 0), edge=.002, rough=0), 'hips', 40, 3)]
F.figure('crease', hd + glow_ + robe + edge + sl + hnd + lg + ft + tl + house)
F.done(1024, dist=.95)
