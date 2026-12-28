"""The traveller's cabin: notched logs on a dry stone footing, a sagging mossy shingle roof that runs out over a porch, a fat stone chimney.
Two models with one origin: hearth_cabin (walls, porch, things) and hearth_cabin_roof. Floor plan 5.8 x 4.4 m, door on the front."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(12); A, B, G = [], [], []; W, D, r = 5.8, 4.4, .2
log = wood('log', '#75583d', '#3c2a1e', '#a08462', bump=.014, mossy=True).m; plank = wood('plank', '#80684c', '#443428', '#ab9474', mossy=True).m
end = wood('end', '#b5946a', '#7d5c3c', '#d5bb90').m; green = wood('shutter', '#80684c', '#443428', '#ab9474', paint='#4d6b58', worn=.55).m; red = wood('door', '#80684c', '#443428', '#ab9474', paint='#9a4a34', worn=.5).m
st = stone('stone', '#83858a', '#4a4d56', '#b5b5b0', settled=True); st = st.m; fe = iron('iron').m; tin = iron('tin', '#7c5a34', '#d0a566', '#4f6a58', rusty=.35).m
shp = wood('shingle', '#6f6153', '#3a322c', '#988977', bump=.008, mossy=True); shp.col = soot(shp, shp.col, (2.0, .9, 5.2), 1.5, .6); sh = shp.m
chp = stone('chimney', '#83808a', '#494853', '#b3aeab', settled=True); chp.col = soot(chp, chp.col, (2.0, .9, 7.0), 1.1, .75); ch = chp.m
rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004).m; canvas = cloth('canvas', '#a89a7a').m; leather = flat('leather', '#5b3a26', .6).m; wool = cloth('wool', '#8c3f35', '#c9a86a', stripes=28).m
clay = flat('clay', '#a5603f', .8).m
def add(o, L=A, moss=0.): L.append(setmoss(o, moss)); return o
# footing: two rough courses, none of them level
for ring, (z, h) in enumerate(((-.28, .34), (.04, .26))):
    for side in range(4):
        L = W if side % 2 == 0 else D; x = -L / 2 - .15
        while x < L / 2 + .1:
            w = R.uniform(.34, .72); c = x + w / 2; p = [(c, -D / 2), (W / 2, c), (-c, D / 2), (-W / 2, -c)][side]
            add(slab((w - .02, R.uniform(.44, .56), h * R.uniform(.9, 1.12)), st, at(p[0], p[1], z + h / 2, rz=90 * side + R.uniform(-3, 3), ry=R.uniform(-2, 2)), seed=len(A), cuts=(2, 1, 1), edge=.04, rough=.02, chips=.08), moss=.8); x += w
# logs with saddle notches, their ends run past each other at the corners
ro = 0
for row in range(8):
    z = .42 + row * .37
    for s in (-1, 1):
        e = .34 + R.uniform(-.06, .14); cuts = [(-W / 2 - e, -.8), (.8, W / 2 + e)] if s < 0 and row < 6 else [(-W / 2 - e, W / 2 + e)]
        for x0, x1 in cuts:
            n = 7; k = R.uniform(.9, 1.06); pts = [(x0 + (x1 - x0) * i / n, s * D / 2 + R.uniform(-.015, .015), z + R.uniform(-.018, .018)) for i in range(n + 1)]
            add(tube(pts, [r * k * R.uniform(.95, 1.05) for _ in pts], log, seed=ro, sides=11, rough=.012), moss=.25 if s > 0 else .1); ro += 1
            for x, q in ((x0, -90), (x1, 90)):
                if abs(x) > 1: add(lathe([(r * k * .98, -.01), (r * k * .93, .018), (.03, .026)], end, at(x, s * D / 2, z, ry=q), seed=ro, sides=11, rough=.006))
        e = .34 + R.uniform(-.06, .14); k = R.uniform(.9, 1.06); pts = [(s * W / 2 + R.uniform(-.015, .015), -D / 2 - e + (D + 2 * e) * i / 6, z + .18) for i in range(7)]
        add(tube(pts, [r * k * R.uniform(.95, 1.05) for _ in pts], log, seed=ro + 50, sides=11, rough=.012), moss=.2); ro += 1
        for y, q in ((pts[0][1], 90), (pts[-1][1], -90)): add(lathe([(r * k * .98, -.01), (r * k * .93, .018), (.03, .026)], end, at(s * W / 2, y, z + .18, rx=q), seed=ro + 9, sides=11, rough=.006))
add(slab((W - .1, D - .1, 2.9), flat('dark', '#1c1512', .9).m, at(0, 0, 1.75), cuts=(0, 0, 0), edge=0, rough=0))
RZ, EZ = 5.55, 3.3                                                                    # ridge and eaves
for s in (-1, 1):                                                                      # gables of upright boards with a small round window
    for i in range(13):
        y = -D / 2 + (i + .5) * D / 13; h = max(.04, (RZ - EZ) / (D / 2) * (D / 2 - abs(y) - D / 26) - .02)
        add(slab((.07, D / 13 - .012, h + .1), plank, at(s * (W / 2 + R.uniform(-.012, .012)), y, EZ - .08 + h / 2), seed=200 + i + s * 20, cuts=(0, 0, 3), edge=.006, rough=.006))
    add(tube([(s * (W / 2 + .06), math.cos(a) * .3, 4.15 + math.sin(a) * .3) for a in [k / 16 * math.tau for k in range(17)]], .045, plank, seed=8, sides=7))
    G.append(lathe([(.27, 0), (.27, .01), (.02, .012)], fe, at(s * (W / 2 + .045), 0, 4.15, ry=90 * s), sides=16))
    add(slab((.03, .55, .03), plank, at(s * (W / 2 + .07), 0, 4.15), cuts=(0, 0, 0), edge=.004)); add(slab((.03, .03, .55), plank, at(s * (W / 2 + .07), 0, 4.15), cuts=(0, 0, 0), edge=.004))
# door: boards, straps, a lit pane, frame of squared timber
Y = -D / 2 - .02
for s in (-1, 1): add(slab((.2, .3, 2.35), plank, at(s * .72, Y - .06, 1.32, ry=s * .6), seed=300 + s, cuts=(1, 1, 5), edge=.02, rough=.01, chips=.03))
add(slab((1.85, .34, .24), plank, at(.02, Y - .08, 2.56, ry=-1), seed=303, cuts=(5, 1, 1), edge=.025, rough=.012, chips=.04, grain='x'))
for i, w in enumerate((.3, .27, .34, .29)):
    x = (-.6, -.3, -.03, .31)[i]; add(slab((w - .01, .06, 2.15), red, at(x + w / 2, Y - .06 + R.uniform(-.005, .005), 1.32), seed=310 + i, cuts=(1, 0, 6), edge=.007, rough=.004))
for z in (.62, 2.0):
    add(slab((1.0, .014, .08), fe, at(-.08, Y - .1, z), seed=320, cuts=(6, 0, 0), edge=.004, rough=.004, grain='x'))
    for x in (-.5, -.2, .1, .36): add(ball((.02, .014, .02), fe, at(x, Y - .112, z), seg=8))
G.append(slab((.4, .02, .42), fe, at(0, Y - .098, 1.62), cuts=(0, 0, 0), edge=0, rough=0))
for q in ((.48, .03, .05, 0, .235), (.48, .03, .05, 0, -.235), (.05, .03, .5, .225, 0), (.05, .03, .5, -.225, 0), (.03, .03, .44, 0, 0)): add(slab(q[:3], plank, at(q[3], Y - .112, 1.62 + q[4]), cuts=(0, 0, 0), edge=.006))
add(tube([(.46, Y - .1, 1.32), (.46, Y - .17, 1.3), (.46, Y - .17, 1.14), (.46, Y - .1, 1.12)], .014, fe, sides=7))
for wx in (-1.95, 1.95):                                                               # windows; one pane has been replaced by a board
    zc = 1.72; w, h = 1.05, 1.05
    G.append(slab((w, .02, h), fe, at(wx, Y - .17, zc), cuts=(0, 0, 0), edge=0, rough=0))
    for dx, dz, sx, sz in ((0, h / 2, w + .2, .12), (0, -h / 2, w + .34, .11), (-w / 2, 0, .11, h), (w / 2, 0, .11, h), (0, 0, .055, h), (0, .06, w, .05)): add(slab((sx, .16 if sz != .11 else .26, sz), plank, at(wx + dx, Y - .2, zc + dz, ry=R.uniform(-.8, .8)), seed=int(400 + dx * 10 + dz * 7 + wx), cuts=(2, 0, 2), edge=.01, rough=.006))
    if wx > 0: add(slab((.5, .02, .46), plank, at(wx + .25, Y - .19, zc + .3, ry=3), seed=444, cuts=(2, 0, 1), edge=.004, rough=.004, grain='x'))
    for s in (-1, 1):
        for i in range(3): add(slab((.155, .035, h + .12), green, at(wx + s * (w / 2 + .15 + i * .16), Y - .24 - .03 * i * (1 if wx > 0 else .3), zc, ry=(2.2 if (wx > 0 and s > 0) else 0), rz=-s * 8), seed=450 + i + s * 5, cuts=(0, 0, 4), edge=.006, rough=.004))
        for z in (-.33, .33): add(slab((.46, .025, .07), green, at(wx + s * (w / 2 + .31), Y - .29, zc + z, rz=-s * 8), seed=470, cuts=(2, 0, 0), edge=.005, grain='x'))
    add(slab((1.35, .3, .24), plank, at(wx, Y - .42, 1.02), seed=480, cuts=(4, 1, 1), edge=.014, rough=.008, grain='x'))
# porch: boards on beams, posts from crooked trunks that hold the long roof
PY = -D / 2 - 1.75
for i in range(12):
    y = -D / 2 - .28 - i * .145; add(slab((W + .3 + R.uniform(-.12, .12), .135, .06), plank, at(R.uniform(-.04, .04), y, .26 + R.uniform(-.006, .006), rz=R.uniform(-.25, .25)), seed=500 + i, cuts=(9, 0, 0), edge=.008, rough=.006, bend=.01, grain='x'), moss=.15)
for x in (-2.8, 0, 2.8): add(tube([(x, -D / 2, .14), (x, PY - .22, .14)], .1, log, seed=int(x) + 520, sides=8, rough=.012))
posts = (-2.75, -1.0, 1.0, 2.75)
for i, x in enumerate(posts):
    pts = [(x + .05 * math.sin(i * 2 + t * 4), PY + .03 * math.cos(i + t * 5), .28 + t * 2.32) for t in [k / 6 for k in range(7)]]
    add(tube(pts, [.115, .1, .095, .1, .092, .09, .1], log, seed=530 + i, sides=9, rough=.012)); add(slab((.42, .42, .5), st, at(x, PY, .02, rz=R.uniform(-9, 9)), seed=540 + i, cuts=(2, 2, 1), edge=.05, rough=.025, chips=.08), moss=.7)
    for s in (-1, 1):
        if abs(x + s * .5) < 2.9: add(tube([(x, PY, 2.1), (x + s * .24, PY, 2.36), (x + s * .5, PY, 2.6)], [.05, .055, .05], log, seed=550 + i, sides=7, rough=.01))
add(tube([(-W / 2 - .45 + i * (W + .9) / 8, PY, 2.66 - .05 * math.sin(i / 8 * math.pi)) for i in range(9)], .115, log, seed=560, sides=9, rough=.012))
for a, b in ((0, 1), (2, 3)):
    for z in (.68, 1.05): add(tube([(posts[a], PY, z), ((posts[a] + posts[b]) / 2, PY + .02, z + R.uniform(-.03, .03)), (posts[b], PY, z)], .04, log, seed=int(z * 9 + a), sides=7, rough=.008))
    for i in range(5): x = posts[a] + (i + 1) * (posts[b] - posts[a]) / 6; add(tube([(x, PY, .3), (x + R.uniform(-.03, .03), PY, 1.04)], .024, log, seed=570 + i, sides=6, rough=.005))
for i, z in enumerate((-.02, .14)): add(slab((1.5 - .1 * i, .42, .17), st, at(.03, PY - .62 + i * .33, z - .05, rz=R.uniform(-3, 3)), seed=580 + i, cuts=(4, 1, 0), edge=.04, rough=.02, chips=.06), moss=.6)
# things somebody uses: a chair with a blanket, boots, crates, a barrel, an axe in a block, firewood under the eaves
cx, cy = -1.95, PY + .75; T = at(cx, cy, .29, rz=-14)
for x, y, h in ((-.24, -.2, .45), (.24, -.2, .45), (-.24, .22, 1.05), (.24, .22, 1.05)): add(tube([(x, y, 0), (x * 1.04, y * 1.05 + (.1 if h > 1 else 0), h)], .026, log, T, seed=600, sides=7))
for i in range(4): add(slab((.52, .11, .03), plank, T @ at(0, -.17 + i * .125, .45), seed=605 + i, cuts=(2, 0, 0), edge=.006, grain='x'))
for i in range(3): add(slab((.46, .025, .12), plank, T @ at(0, .29 + i * .015, .66 + i * .15, rx=-6), seed=610 + i, cuts=(2, 0, 0), edge=.008, bend=.01, grain='x'))
bm = bmesh.new(); gr = [[bm.verts.new((-.2 + i * .4 / 8 + .012 * math.sin(j), .33 - .03 * math.sin(i * 1.7) * min(1, j / 4) - (.09 if j < 6 else -.03 * 0), 1.12 - abs(j - 6) * .085)) for j in range(13)] for i in range(9)]
for i in range(8):
    for j in range(12): bm.faces.new((gr[i][j], gr[i + 1][j], gr[i + 1][j + 1], gr[i][j + 1]))
for i in range(9):
    for j in range(13): gr[i][j].co.y = (.27 if j < 6 else .36) + (.015 if j < 6 else -.0) - .02 * math.sin(i * 1.7) * (1 if j < 6 else -1)
o = finish(bm, wool, T, 620); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .018; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='s'); add(o)
for s in (-1, 1): add(tube([(.72 + s * .1, PY + 1.2, .3), (.72 + s * .1, PY + 1.2, .44), (.73 + s * .1, PY + 1.2, .66)], [.062, .055, .066], leather, seed=1, sides=9)); add(ball((.062, .14, .055), leather, at(.72 + s * .1, PY + 1.12, .33), seg=12))
def crate(x, y, z, s, rz, k):
    T = at(x, y, z, rz=rz)
    for f in range(4):
        for i in range(3): add(slab((s, .025, s / 3 - .01), plank, T @ at(rz=90 * f) @ at(0, -s / 2, (i + .5) * s / 3), seed=k * 20 + f * 3 + i, cuts=(2, 0, 0), edge=.005, rough=.004, grain='x'))
        add(slab((.05, .03, s), plank, T @ at(rz=90 * f) @ at(-s / 2 + .03, -s / 2 - .022, s / 2), seed=k + f, cuts=(0, 0, 1), edge=.005))
    add(slab((s * .96, s * .96, .03), plank, T @ at(0, 0, s * .8), seed=k, cuts=(1, 1, 0), edge=.004))
crate(2.15, PY + .5, .29, .58, 8, 31); crate(2.2, PY + .55, .87, .4, -17, 32)
add(lathe([(.23, 0), (.28, .12), (.31, .35), (.3, .58), (.25, .78), (.235, .79), (.22, .72)], plank, at(-2.55, PY + .3, .29), seed=640, sides=14))
for z in (.15, .62): add(tube([(-2.55 + math.cos(a) * .305, PY + .3 + math.sin(a) * .305, .29 + z) for a in [k / 18 * math.tau for k in range(19)]], .014, fe, sides=5))
for row in range(6):                                                                   # split firewood stacked along the side wall
    for i in range(9 - row // 2):
        a = R.uniform(0, 360); y = -1.35 + i * .27 + (row % 2) * .12; add(slab((.2, .19, .62 + R.uniform(-.07, .07)), end if R.random() < .35 else log, at(W / 2 + .62, y, .12 + row * .185, ry=90) @ at(rz=a), seed=660 + row * 10 + i, cuts=(1, 1, 1), edge=.03, rough=.014))
for y in (-1.6, 1.25): add(tube([(W / 2 + .55, y, -.1), (W / 2 + .57, y, 1.4)], .05, log, seed=701, sides=7, rough=.008))
add(tube([(4.3, -2.9, -.1), (4.3, -2.9, .5)], [.3, .26], log, seed=702, sides=14, rough=.02)); add(lathe([(.262, 0), (.25, .015), (.02, .02)], end, at(4.3, -2.9, .5), sides=14))
add(tube([(4.36, -2.9, .62), (4.66, -3.0, .98), (4.76, -3.03, 1.1)], [.018, .02, .023], plank, seed=703, sides=7)); add(slab((.06, .05, .22), fe, at(4.34, -2.9, .58, ry=-35), seed=704, cuts=(0, 0, 1), edge=.012))
hx = 1.0; add(tube([(hx, PY, 2.55), (hx, PY - .02, 2.36)], .01, fe, sides=5)); T = at(hx, PY - .02, 1.98)
add(lathe([(.12, 0), (.126, .014), (.09, .045)], tin, T, sides=12)); add(lathe([(.16, .28), (.164, .294), (.08, .36), (.055, .375), (.05, .4), (.012, .42)], tin, T, sides=12, rough=.005))
for k in range(4): a = k * math.pi / 2 + .4; add(tube([(hx + math.cos(a) * .105, PY - .02 + math.sin(a) * .105, 2.01), (hx + math.cos(a) * .108, PY - .02 + math.sin(a) * .108, 2.27)], .007, tin, sides=5))
G.append(lathe([(.085, .04), (.096, .1), (.096, .2), (.085, .28)], fe, T, sides=12))
for x, y, s in ((-.95, PY - .55, .2), (-1.35, PY - .5, .15), (3.35, PY + .1, .22)): add(lathe([(s * .6, 0), (s, s * 1.3), (s * 1.12, s * 1.35), (s * 1.1, s * 1.6), (s * .9, s * 1.58), (s * .85, s * 1.2)], clay, at(x, y, .0), seed=int(s * 99), sides=14, rough=.006))
# -------- roof: rafters, uneven shingles laid row over row, a ridge that has sunk, moss on the shady side
def sag(x): return -.16 * math.cos(x / (W / 2 + .7) * math.pi / 2) ** 2
PITCH = (RZ - EZ) / (D / 2); FRONT = -D / 2 - 2.15; kink = 2.86
def zf(y): return RZ + y * PITCH if y > -D / 2 else EZ + (y + D / 2) * (EZ - kink) / 1.75                  # the front slope turns flatter over the porch
def zb(y): return RZ - y * PITCH
for back in (0, 1):
    ys = [(-.02 - i * .27) if not back else (.02 + i * .27) for i in range(17 if not back else 11)]
    for row, y in enumerate(ys):
        x = -W / 2 - .62 + R.uniform(-.1, 0); f = zb if back else zf; y2 = y + (.42 if back else -.42); a = math.degrees(math.atan2(f(y2) - f(y), y2 - y))
        while x < W / 2 + .6:
            w = R.uniform(.17, .34); xm = x + w / 2; ln = .47 + R.uniform(-.05, .06)
            if R.random() > .012 and not (back and abs(xm - 2.0) < .5 and abs(y - .9) < .35):
                M = at(xm, (y + y2) / 2, (f(y) + f(y2)) / 2 + sag(xm) + .075 + R.uniform(0, .014), rx=a, rz=R.uniform(-2.2, 2.2)) @ at(rx=2.6 if back else -2.6) @ at(rx=90)
                add(slab((w - .012, .026, ln), sh, M, seed=row * 40 + int(x * 9) + back * 999, cuts=(0, 0, 1), edge=0, rough=.007), B, moss=(1.0 if back else .55) * R.uniform(.5, 1))
            x += w
for i in range(9):                                                                     # rafters show under the eaves
    x = -W / 2 - .45 + i * (W + .9) / 8
    add(tube([(x, 0, RZ - .1 + sag(x)), (x, -D / 2, EZ - .06 + sag(x)), (x, FRONT - .08, zf(FRONT) - .07 + sag(x))], .055, log, seed=800 + i, sides=6), B); add(tube([(x, 0, RZ - .1 + sag(x)), (x, D / 2 + .55, zb(D / 2 + .55) - .06 + sag(x))], .055, log, seed=820 + i, sides=6), B)
add(slab((W + .9, .02, 2.5), plank, at(0, -D / 4 - .05, (RZ + EZ) / 2 - .1, rx=0) @ at(rx=math.degrees(math.atan(PITCH)) - 90 + 180), seed=831, cuts=(3, 0, 1), edge=0), B); add(slab((W + .9, .02, 2.9), plank, at(0, D / 4 + .15, (RZ + EZ) / 2 - .24) @ at(rx=-math.degrees(math.atan(PITCH)) + 90), seed=832, cuts=(3, 0, 1), edge=0), B)
add(slab((W + .9, .02, 2.15), plank, at(0, -D / 2 - 1.03, (zf(-D / 2) + zf(FRONT)) / 2 + .0) @ at(rx=90 + math.degrees(math.atan((EZ - kink) / 1.75))), seed=833, cuts=(3, 0, 1), edge=0), B)
for s in (-1, 1):
    add(tube([(x, s * .1, RZ + .07 + sag(x)) for x in [-W / 2 - .7 + i * (W + 1.4) / 9 for i in range(10)]], .085, log, seed=840 + s, sides=8, rough=.012), B, moss=.9)
    for sl in (0, 1):
        pts = [(s * (W / 2 + .62), 0, RZ), (s * (W / 2 + .62), -D / 2, EZ), (s * (W / 2 + .62), FRONT - .1, zf(FRONT) - .02)] if sl == 0 else [(s * (W / 2 + .62), 0, RZ), (s * (W / 2 + .62), D / 2 + .7, zb(D / 2 + .7))]
        add(tube(pts, .07, log, seed=850 + s + sl * 3, sides=6, square=.25), B, moss=.4)
z = 2.6; i = 0                                                                         # chimney, narrower as it climbs, two clay pots
while z < 6.55:
    h = R.uniform(.2, .32); k = 1 - .1 * (z - 2.6) / 4
    for q in range(4):
        a = q * 90 + (i % 2) * 90; s = .5 * k; w1 = R.uniform(.45, .62)
        for lo, hi in ((-s, -s + w1 * 2 * s), (-s + w1 * 2 * s, s)):
            add(slab((hi - lo - .015, .34, h - .015), ch, at(2.0 + .03 * math.sin(z * 2), .9, z + h / 2) @ at(rz=a) @ at((lo + hi) / 2, -s + .1, 0, rz=R.uniform(-3, 3)), seed=900 + i * 8 + q, cuts=(1, 1, 1), edge=.035, rough=.018, chips=.05), B, moss=.35 if z < 5.4 else .1)
    z += h; i += 1
add(slab((1.18, 1.18, .13), ch, at(2.0, .9, 6.62, ry=1.5), seed=990, cuts=(3, 3, 0), edge=.03, rough=.02, chips=.06), B)
for x, h in ((1.8, .42), (2.18, .32)): add(lathe([(.14, 0), (.12, h * .6), (.15, h * .9), (.15, h), (.1, h), (.09, h * .5)], clay, at(x, .9, 6.66), seed=int(h * 50), sides=12, rough=.006), B)
walls, roof = join(A), join(B); g = join(G); print('walls', tri_count(walls), 'roof', tri_count(roof))
unwrap(walls, 66, .0015); unwrap(roof, 66, .0015); bake(walls, 'hearth_cabin', 2048, aodist=.8); bake(roof, 'hearth_cabin_roof', 2048, aodist=.8)
export('hearth_cabin', dict(lod0=walls, lod1=low_from(walls, 9500, 'l1'), lod2=low_from(walls, 2600, 'l2'), glow=g), 'hearth_cabin', size=3, near=13)
export('hearth_cabin_roof', dict(lod0=roof, lod1=low_from(roof, 6000, 'm1'), lod2=low_from(roof, 1700, 'm2')), 'hearth_cabin_roof', size=2.5, near=11)
review(walls, 'hearth_cabin', 'hearth_cabin', extra=[g], dist=.62, views=('front', 'side')); 
