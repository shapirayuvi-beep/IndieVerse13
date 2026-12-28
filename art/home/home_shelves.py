"""Cases that hold what the player collects: the library wall with bundles of books and curios to fill it, the trophy cabinet, the collection case, the quest cup, and picture frames.
Fronts face -Y; the back stands at y 0."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from inside import *
reset(); made = []; R = random.Random(8); dk = pal.dark; ok = pal.oak
def post(x, z0, z1, d=.44, sd=0): return slab((.085, d, z1 - z0), dk, at(x, -d / 2, (z0 + z1) / 2), seed=sd, cuts=(0, 1, 6), edge=.012, rough=.005, bend=.004, chips=.015)
def plank(x0, x1, z, d=.44, t=.05, sd=0, m=None): return slab((x1 - x0, d, t), m or ok, at((x0 + x1) / 2, -d / 2, z), seed=sd, cuts=(8, 1, 0), edge=.009, rough=.004, bend=.004, chips=.012, grain='x')
def back(x0, x1, z0, z1, m=None):
    n = max(2, round((x1 - x0) / .3)); w = (x1 - x0) / n; return [slab((w - .004, .02, z1 - z0), m or dk, at(x0 + w * (i + .5), -.012, (z0 + z1) / 2), seed=i + int(z0 * 7), cuts=(0, 0, 3), edge=.004, rough=.002) for i in range(n)]
def cornice(x0, x1, z, d, sd=0): return [slab((x1 - x0 + .2, d + .1, .07), dk, at((x0 + x1) / 2, -d / 2 - .03, z), seed=sd, cuts=(8, 1, 0), edge=.016, rough=.004, grain='x'), slab((x1 - x0 + .1, d + .05, .05), ok, at((x0 + x1) / 2, -d / 2 - .015, z - .058), seed=sd + 1, cuts=(8, 1, 0), edge=.012, rough=.003, grain='x')]
def carve(x, z, y, k=1.0):
    """a small carved star with leaves for the middle of a cornice"""
    P = [ball((.05 * k, .016, .05 * k), pal.brass, at(x, y, z), seg=12)]
    for i in range(8): a = i / 8 * math.tau; P.append(lathe([(.014 * k, 0), (.02 * k, .03 * k), (.001, .1 * k if i % 2 == 0 else .07 * k)], pal.brass, at(x + math.sin(a) * .04 * k, y, z + math.cos(a) * .04 * k, ry=math.degrees(a)), sides=6))
    return P
P = []; X = 2.8                                                                                  # library wall 5.6 wide, shelves at .05 .75 1.45 2.15 2.9
P += back(-X, X, .1, 2.9) + [slab((2 * X, .01, 2.8), pal.black, at(0, .004, 1.5), cuts=(0, 0, 0), edge=0)]; zs = (.055, .755, 1.455, 2.155)
for i in range(5): P.append(post(-X + 1.4 * i, 0, 2.93, sd=i)); P.append(slab((.13, .03, .2), ok, at(-X + 1.4 * i, -.45, .11), seed=i + 9, cuts=(0, 0, 0), edge=.01)); P.append(slab((.13, .03, .12), ok, at(-X + 1.4 * i, -.45, 2.82), seed=i + 19, cuts=(0, 0, 0), edge=.01))
for i in range(4):
    for j, z in enumerate(zs): P.append(plank(-X + 1.4 * i + .04, -X + 1.4 * i + 1.36, z, sd=i * 5 + j)); P.append(slab((1.32, .018, .03), pal.brass, at(-X + 1.4 * i + .7, -.442, z - .012), seed=3, cuts=(2, 0, 0), edge=.003, grain='x'))
P += cornice(-X, X, 2.97, .46, 40); P += carve(0, 3.0, -.55, 1.1)
lamps = [slab((1.2, .02, .018), plain(), at(-X + 1.4 * i + .7, -.3, z - .035), cuts=(0, 0, 0), edge=0) for i in range(4) for z in (.755, 1.455, 2.155, 2.9)]
made.append(('home_library', join(P), dict(glow=glows([(o, '#ffcf8a') for o in lamps])), dict(size=6)))
cols = [leather('cv%d' % i, c, bands=b).m for i, (c, b) in enumerate((('#7a3028', 60), ('#2f4a68', 45), ('#a07a34', 0), ('#3f5c44', 70), ('#5a3c5c', 50), ('#b8a888', 0), ('#39302c', 55), ('#8c5a38', 40)))]
def book(M, t, h, d, c, sd):
    m = cols[c]; return [slab((t, .012, h), m, M @ at(0, -d / 2, h / 2), seed=sd, cuts=(1, 0, 3), edge=.005, rough=.001), slab((.006, d, h), m, M @ at(-t / 2 + .003, 0, h / 2), seed=sd, cuts=(0, 0, 0), edge=.002), slab((.006, d, h), m, M @ at(t / 2 - .003, 0, h / 2), seed=sd, cuts=(0, 0, 0), edge=.002), slab((max(.01, t - .014), d - .02, h - .02), pal.paper, M @ at(0, .004, h / 2), seed=sd, cuts=(0, 0, 0), edge=.002)]
sd = 100
for q in range(5):                                                                               # bundles .5 wide that stand between the games; feet at z 0, backs near y -.06
    P = []; x = -.245; flatpile = q in (2, 4)
    while x < (.245 if not flatpile else -.02):
        t = R.uniform(.03, .072); h = R.uniform(.36, .57); d = R.uniform(.24, .31); sd += 1
        if x + t > .25: break
        tilt = 9 if (not flatpile and q == 1 and x > .13) else R.uniform(-.7, .7); P += book(at(x + t / 2 + (.02 if tilt > 5 else 0), -.07 - d / 2 - R.uniform(0, .03), 0, ry=-tilt if tilt > 5 else tilt), t, h, d, R.randrange(8), sd); x += t + .003 + (.03 if tilt > 5 else 0)
    if flatpile:
        z = .001
        for k in range(5 if q == 2 else 3): t = R.uniform(.035, .06); sd += 1; L = R.uniform(.24, .3); P += book(at(.125 - L / 2 * 0, -.23, z + t / 2, rz=R.uniform(-7, 7)) @ at(-L / 2, 0, 0) @ at(ry=90), t, L, .24, R.randrange(8), sd); z += t + .002
        if q == 4: P += [lathe([(.05, z), (.055, z + .01), (.02, z + .025), (.013, z + .06)], pal.brass, at(.12, -.23, 0), sides=14), ball((.075,) * 3, leather('globe', '#4a6a70').m, at(.12, -.23, z + .13, rx=20), seg=16), ring(.086, .006, pal.brass, at(.12, -.23, z + .13, rx=70, ry=18), n=24)]
    made.append(('home_books_' + 'abcde'[q], join(P), {}, dict(size=1)))
P = [lathe([(.05, 0), (.09, .03), (.115, .12), (.1, .22), (.05, .29), (.045, .32), (.062, .345), (.055, .345), (.035, .31), (.03, .2)], pal.teal, at(-.12, -.22, 0), 3, sides=22), lathe([(.06, 0), (.07, .02), (.02, .035), (.015, .07)], pal.oak, at(.12, -.2, 0), sides=14)]      # curios: a vase and an ammonite on a stand
P.append(tube([(.12 + math.cos(a) * r, -.2, .19 + math.sin(a) * r) for a, r in [(k * .42, .115 * math.exp(-k * .075)) for k in range(34)]], [.034 * math.exp(-k * .07) for k in range(34)], pal.cream, sides=9, rough=.002)); made.append(('home_curio', join(P), {}, dict(size=1)))
P = [lathe([(.075, 0), (.08, .015), (.07, .03), (.03, .04), (.02, .09), (.013, .12)], pal.oak, at(-.1, -.22, 0), sides=16)]; P += [tube([(-.1, -.22, .12), (-.1, -.22, .3)], .006, pal.brass, sides=6), ring(.09, .005, pal.brass, at(-.1, -.22, .26, rx=90), n=26), ring(.09, .005, pal.brass, at(-.1, -.22, .26, rx=60, ry=50), n=26), ball((.03,) * 3, pal.gold, at(-.1, -.22, .26), seg=12)]       # little armillary and a stone egg
P += [ball((.07, .07, .095), pal.stone, at(.13, -.2, .115), 4, rough=.004), lathe([(.06, 0), (.065, .012), (.05, .04), (.045, .04)], pal.oak, at(.13, -.2, 0), sides=14)]; made.append(('home_curio_b', join(P), {}, dict(size=1)))
velvet = cloth('velvet', '#33453f', bump=.001).m; plum = cloth('plum', '#43324a', bump=.001).m
def case(x, d, top, shelves, base, feet=True):
    """a glazed cabinet: plinth with doors, posts, shelves, cornice"""
    P = [slab((2 * x, .02, top - base), velvet if base > .6 else plum, at(0, -.02, (top + base) / 2), seed=59, cuts=(4, 0, 4), edge=0)]; n = 3 if base > .6 else 4
    P.append(slab((2 * x + .04, d, base - .1), dk, at(0, -d / 2, .1 + (base - .1) / 2), seed=60, cuts=(6, 1, 1), edge=.012, rough=.004, grain='x')); P.append(slab((2 * x + .1, d + .05, .1), ok, at(0, -d / 2 - .01, .05), seed=61, cuts=(6, 0, 0), edge=.014, grain='x')); P.append(slab((2 * x + .12, d + .06, .05), ok, at(0, -d / 2 - .02, base), seed=62, cuts=(6, 0, 0), edge=.014, rough=.003, grain='x'))
    w = 2 * x / n
    for i in range(n):
        c = -x + w * (i + .5); P.append(slab((w - .1, .024, base - .24), ok, at(c, -d - .006, .1 + (base - .1) / 2), seed=63 + i, cuts=(1, 0, 1), edge=.01, rough=.002)); P.append(slab((w - .24, .02, base - .37), dk, at(c, -d - .02, .1 + (base - .1) / 2), seed=70 + i, cuts=(0, 0, 0), edge=.012)); P.append(ball((.016, .016, .016), pal.brass, at(c + (w / 2 - .09) * (1 if i % 2 == 0 else -1), -d - .034, .1 + (base - .1) / 2), seg=10))
    for s in (-1, 1):
        for y in (-.04, -d + .04): P.append(slab((.08, .08, top - base), dk, at(s * x, y, (top + base) / 2), seed=80 + s, cuts=(0, 0, 4), edge=.012, rough=.004))
    for z in shelves: P.append(plank(-x + .03, x - .03, z, d - .06, .032, 85 + int(z * 9)))
    P += cornice(-x, x, top + .04, d, 90); P += carve(0, top + .06, -d - .1, 1.2); return P
def panes(x, d, top, base):
    bm = bmesh.new()
    for s in (-1, 1): bm.faces.new([bm.verts.new(q) for q in ((s * x, -.08, base), (s * x, -d + .08, base), (s * x, -d + .08, top), (s * x, -.08, top))])
    return finish(bm, plain())
strip = lambda x, d, zs: glows([(slab((2 * x - .2, .02, .016), plain(), at(0, -d + .1, z), cuts=(0, 0, 0), edge=0), '#ffe0a8') for z in zs])
made.append(('home_cabinet', join(case(1.8, .6, 2.9, (1.3, 2.1), .5)), dict(glass=panes(1.8, .6, 2.9, .5), glow=strip(1.75, .6, (1.27, 2.07, 2.86))), dict(size=4)))
made.append(('home_case', join(case(2.1, .6, 2.6, (1.65,), .8)), dict(glass=panes(2.1, .6, 2.6, .8), glow=strip(2.05, .6, (1.62, 2.56))), dict(size=4)))
g = pal.gold; P = [lathe([(.13, 0), (.135, .03), (.115, .045), (.11, .075), (.075, .085)], dk, sides=8), lathe([(.07, .08), (.075, .095), (.035, .115), (.022, .16), (.034, .185), (.022, .205), (.045, .235), (.105, .275), (.145, .35), (.16, .45), (.168, .53), (.176, .54), (.168, .548), (.155, .53), (.14, .42), (.09, .3), (.002, .28)], g, sides=30, seed=2)]
for s in (-1, 1): P.append(tube([(s * .155, 0, .5), (s * .21, 0, .53), (s * .255, 0, .48), (s * .235, 0, .39), (s * .17, 0, .33), (s * .12, 0, .31)], [.011, .014, .015, .014, .012, .01], g, sides=9))
P += [o for o in carve(0, .43, -.152, .55)]
P.append(ring(.155, .006, g, at(0, 0, .44), n=30)); made.append(('home_cup', join(P), {}, dict(size=1)))
def frame(w, h, t, m, inner=None, d=.06, sd=0):
    """a moulded picture frame round an opening w by h, its foot at z 0"""
    P = []; prof = [(0, 0), (0, .035), (.25, .05), (.45, .035), (.6, .055), (.85, .06), (1, .045), (1, 0)]
    for (L, M) in ((w, at(0, 0, 0, ry=180)), (w, at(0, 0, h)), (h, at(-w / 2, 0, h / 2, ry=-90)), (h, at(w / 2, 0, h / 2, ry=90))):
        bm = bmesh.new(); A, B = [[bm.verts.new((s * (L / 2 + u * t), -v * d / .06, u * t)) for u, v in prof] for s in (-1, 1)]
        for k in range(len(prof) - 1): bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .4 * L], cuts=6); bm.normal_update(); q = min(bm.faces, key=lambda f: f.calc_center_median().y)
        if q.normal.y > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        for v in bm.verts: v.co += noise.noise_vector(v.co * 6 + V((sd, L, 0))) * .0025
        P.append(finish(bm, m, M, sd + len(P), smooth=False, grain='x')); 
    for sx in (-1, 1):
        for z in (0, h): P.append(ball((t * .3, .014, t * .3), pal.brass, at(sx * (w / 2 + t / 2), -d * 1.0, z + (t / 2 if z else -t / 2)), seg=10))
    P.append(slab((w + .02, .012, h + .02), inner or pal.dark, at(0, -.004, h / 2), seed=sd + 9, cuts=(0, 0, 0), edge=0)); return P
made.append(('home_frame', join(frame(1.0, 1.32, .1, pal.honey, sd=200)), {}, dict(size=2)))                    # wishlist and mantel pictures
made.append(('home_frame_wide', join(frame(2.6, 1.85, .13, pal.oak, sd=230)), {}, dict(size=3)))
P = [slab((1, .035, .27), pal.oak, at(0, .0, 0), seed=240, cuts=(4, 0, 1), edge=.014, rough=.003, chips=.02, grain='x')]; P += [ball((.012, .008, .012), pal.brass, at(s * .46, -.02, z), seg=8) for s in (-1, 1) for z in (-.1, .1)]; made.append(('home_plaque', join(P), {}, dict(size=1)))
family(made, 'home_shelves', 2048, aodist=.2, lods=(.4, .12))
