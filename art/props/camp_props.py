"""Small things of a lived-in camp: two crates, a barrel, grain sacks, a log pile, a bench and toadstools. They stand in groups, never alone in a row."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(6); made = []
pk = wood('pk', '#83684a', '#42322a', '#ad9169', mossy=True).m; dk = wood('dk', '#5f4a37', '#2d231c', '#836c51', mossy=True).m; fe = iron('iron', rusty=.65).m; rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004).m; sack = cloth('sack', '#a58c62', bump=.006).m
bk = bark('bk', base='#6d5b4a', scale=14, bump=.014, green=.5).m; end = wood('end', '#b99a6c', '#6d5138', '#d6bd92').m; cap = Paint('cap'); stem = flat('stem', '#d8cbb0', .8).m; app = flat('apple', '#a8432f', .45).m; app2 = flat('apple2', '#b8983f', .45).m
w = cap.ramp(cap.noise(17, detail=1), .585, .63); cap.col = cap.mix(w, cap.scale(lin('#a63a2a'), cap.math('MULTIPLY_ADD', cap.noise(4), .7, .65)), lin('#eadcc0')); cap.height = w; cap.depth = .004; cap.rough = .5
def crate(s, seed, lid=True):
    P = []; H = s * .82
    for side in range(4):
        n = 3; M = at(rz=side * 90)
        for i in range(n): hh = H / n; P.append(setmoss(slab((hh - .012, .024, s - (.05 if side % 2 else 0)), pk, M @ at(0, -s / 2 + .012, hh * (i + .5), ry=90), seed=seed + side * 7 + i, cuts=(0, 0, 3), edge=.007, rough=.004, chips=.03), .4))
        for x in (-1, 1): P.append(slab((.075, .022, H + .01), dk, M @ at(x * (s / 2 - .05), -s / 2 - .008, H / 2), seed=seed + side, cuts=(0, 0, 2), edge=.006, rough=.003)); [P.append(lathe([(.012, 0), (.008, .006)], fe, M @ at(x * (s / 2 - .05), -s / 2 - .019, H * (i + .5) / n, rx=90), sides=6)) for i in range(n)]
        if side % 2 == 0: d = math.hypot(s - .2, H - .1); P.append(slab((.07, .018, d), dk, M @ at(0, -s / 2 - .006, H / 2, ry=math.degrees(math.atan2(s - .2, H - .1))), seed=seed + 40, cuts=(0, 0, 2), edge=.005))
    if lid:
        for i in range(4): P.append(setmoss(slab((s / 4 - .01, .024, s + .03), pk, at(-s / 2 + s / 4 * (i + .5), 0, H + .012, rx=90), seed=seed + 60 + i, cuts=(0, 0, 3), edge=.007, rough=.004, chips=.03), 1))
        for y in (-s * .33, s * .33): P.append(slab((.07, .022, s), dk, at(0, y, H + .034, ry=90) @ at(rz=90), seed=seed + 70, cuts=(0, 0, 2), edge=.005))
    else:
        P.append(slab((s - .06, s - .06, .05), dk, at(0, 0, H * .55), seed=3, cuts=(1, 1, 0), edge=.01))
        for k in range(26): a = k * 2.4; r = s * .072 * math.sqrt(k); P.append(ball((.062,) * 3, (app, app, app2)[k % 3], at(math.cos(a) * r, math.sin(a) * r, H * .55 + .075 + .11 * max(0, 1 - r / (s * .36)), rx=k * 40), seed=k, seg=10, rough=.006))
    return join(P)
P = []
for k in range(14):                                                    # barrel staves
    a = k / 14 * math.tau; pts = [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((.235, 0), (.285, .2), (.305, .42), (.285, .64), (.235, .84))]; bm = bmesh.new(); rows = []
    for x, y, z in pts: c = Vector((x, y, z)); t = Vector((-math.sin(a), math.cos(a), 0)) * (Vector((x, y, 0)).length * math.pi / 14 - .003); n = Vector((math.cos(a), math.sin(a), 0)); rows.append([bm.verts.new(c + q) for q in (-t - n * .012, -t + n * .008, n * .014, t + n * .008, t - n * .012)])
    for u, v in zip(rows, rows[1:]):
        for j in range(5): bm.faces.new((u[j], u[(j + 1) % 5], v[(j + 1) % 5], v[j]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(setmoss(finish(bm, pk, None, k + 100), .5))
for r, z in ((.262, .1), (.302, .27), (.303, .57), (.262, .745)): P.append(lathe([(r, z - .022), (r + .012, z - .02), (r + .012, z + .02), (r, z + .022)], fe, sides=20))
P += [setmoss(slab((.148, .02, (.33, .43, .33)[i]), dk, at(-.15 + .15 * i, 0, .795, rx=90), seed=i + 5, cuts=(0, 0, 1), edge=.005), .8) for i in range(3)]; barrel = join(P)
def bag(M, s, seed):
    pr = [(.17, 0), (.27, .05), (.31, .2), (.29, .38), (.2, .52), (.085, .585), (.075, .61), (.13, .68), (.1, .69)]; o = lathe([(r * s, z * s) for r, z in pr], sack, None, seed=seed, sides=22, rough=.0)
    for v in o.data.vertices: a = math.atan2(v.co.y, v.co.x); k = max(0, v.co.z / s - .3); v.co += Vector((math.cos(a), math.sin(a), 0)) * .02 * s * math.sin(a * 7 + seed) * k * 3 + noise.noise_vector(v.co * 4 + Vector((seed, 0, 0))) * .05 * s; v.co.y *= .8
    o.data.transform(M); return [o, tube([M @ Vector((math.cos(a) * .088 * s, math.sin(a) * .072 * s, .597 * s + .006 * math.sin(a * 2))) for a in [j / 12 * math.tau for j in range(13)]], .016 * s, rope, sides=5)]
sacks = join(bag(at(-.2, .05, -.02, rx=-4, ry=-6), 1.1, 1) + bag(at(.36, .1, -.02, ry=9, rz=50), .95, 2) + bag(at(.08, -.42, .2, rx=78, rz=-15), .9, 3)); P = []
for r, row in enumerate((5, 4, 3)):                                    # split and round logs, stacked between stakes
    for k in range(row): x = (k - (row - 1) / 2) * .235; rr = R.uniform(.095, .118); z = .1 + r * .2; y = R.uniform(-.05, .05); L = R.uniform(.78, .92); P.append(tube([(x, y - L / 2, z), (x + .01, y, z + .008), (x, y + L / 2, z)], rr, bk, seed=r * 9 + k, sides=11, rough=.012)); [P.append(lathe([(rr * .93, 0), (rr * .9, .006)], end, at(x, y + s * (L / 2 + .001), z, rx=-90 * s), sides=11, seed=k + r * 5)) for s in (-1, 1)]
for x in (-.66, .66):
    for y in (-.25, .25): P.append(tube([(x, y, -.25), (x * 1.03, y, .72)], [.036, .028], dk, seed=int(x * 9 + y * 20), sides=7, rough=.006))
pile = join(P); B = [setmoss(slab((.36, .075, 1.75), pk, at(0, 0, .45, ry=90) @ at(rz=90), seed=9, cuts=(1, 0, 6), edge=.018, rough=.01, bend=.02, chips=.05), .7)]
for x in (-.62, .62):
    for y in (-1, 1): B.append(tube([(x * 1.12, y * .2, -.12), (x, y * .11, .43)], [.034, .042], dk, seed=int(x * 5 + y), sides=8, rough=.006))
bench = join(B); T = []
for x, y, h, r, sd in ((0, 0, .34, .2, 1), (.24, .08, .2, .13, 2), (-.17, .16, .15, .1, 3), (-.08, -.2, .1, .07, 4), (.16, -.17, .07, .05, 5)):
    M = at(x, y, 0, rx=R.uniform(-9, 9), ry=R.uniform(-9, 9)); T.append(lathe([(r * .3, -.06), (r * .27, .02), (r * .19, h * .5), (r * .2, h)], stem, M, sides=9, rough=.004, seed=sd)); T.append(lathe([(r * .15, h * .98), (r * .96, h - r * .12), (r * 1.0, h - r * .04), (r * .86, h + r * .34), (r * .5, h + r * .6), (r * .04, h + r * .68)], cap.m, M, sides=14, rough=.006, seed=sd))
for nm, o, s in (('prop_crate', crate(.72, 11), 1.5), ('prop_apples', crate(.6, 31, False), 1.5), ('prop_barrel', barrel, 1.5), ('prop_sacks', sacks, 1.5), ('prop_logs', pile, 1.5), ('prop_bench', bench, 1.5), ('prop_toadstools', join(T), 1.0)): made.append((nm, o, {}, dict(size=s)))
family(made, 'camp_props', 2048, aodist=.3, lods=(.35, .1))
