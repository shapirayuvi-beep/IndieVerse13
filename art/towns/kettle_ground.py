"""The streets of Kettleton as tiles that fit together: cobbles that fall towards a gutter of flat stones, a middle strip, the slabs of the pavement with their
kerb, the fan pattern of the square, a rill with stone lips, a round drain. Tiles are 4 m long along Y."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from town import *
reset(); made = []; F = 4.0
cob = stone('cob', '#a08d76', '#6f5f50', '#c4b198', settled=True, bump=.006).m; cob2 = stone('cob2', '#8d7f72', '#5e544c', '#b0a294', settled=True, bump=.006).m; flag = stone('flag', '#b6a48a', '#857561', '#d2c3a8', settled=True, bump=.006).m; sand = stone('sand', '#6b5a47', '#463a2e', '#8b7860', mossy=False, bump=.01).m; fe = pal.iron
def base(x0, x1, z, nx=4, ny=2):
    """the light mesh: z(x) across the street"""
    bm = bmesh.new(); g = [[bm.verts.new((x, -F / 2 + F * j / ny, z(x))) for x in np.linspace(x0, x1, nx + 1)] for j in range(ny + 1)]
    for a, b in zip(g, g[1:]):
        for i in range(nx): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    return finish(bm, sand, None, 0)
def stones(P, x0, x1, z, seed, row=.17, L=(.16, .3), mats=(cob, cob, cob2), sink=0.0, lost=.01, skip=None, top=.035):
    """rows of rounded stones across the street; the pattern meets itself at both ends of the tile"""
    R = random.Random(seed); n = round(F / row); s = F / n
    for j in range(n):
        x = x0; off = 0
        while x < x1 - .02:
            w = min(R.uniform(*L), x1 - x); w = x1 - x if x1 - x - w < L[0] * .7 else w; cx, cy = x + w / 2, -F / 2 + s * (j + .5); x += w
            if R.random() < lost or (skip and skip(cx, cy)): continue
            a = math.degrees(math.atan2(z(cx + .05) - z(cx - .05), .1)); d = R.uniform(-.012, .008) - sink
            P.append(setmoss(slab((w - .018, s - .018, .11), mats[R.randrange(len(mats))], at(cx, cy, z(cx) - .055 + top * .45 + d, ry=-a + R.uniform(-2, 2), rx=R.uniform(-2, 2), rz=R.uniform(-2.5, 2.5)), len(P) + seed * 999, (0, 0, 0), min(.032, w * .2), .006, segs=2), max(0, R.uniform(-.8, .5))))
def tile_(nm, x0, x1, z, fill, nx=4, ny=2, lo=None, **tags):
    P = [base(x0, x1, lambda x: z(x) - .03, 8, 4)]; fill(P); made.append((nm, join([base(x0, x1, z, nx, ny)] + ([dup(o) for o in lo] if lo else [])), join(P + (lo or [])), {}, dict(size=6, **tags)))
# half a street, 4 m wide: the crown at x 0, the gutter before the kerb at x 3.4..3.7
cam = lambda x: .045 - .075 * min(1, abs(x) / 3.35) ** 1.7 - (.03 * max(0, 1 - ((abs(x) - 3.55) / .2) ** 2))
def f(P): stones(P, 0, 3.36, cam, 1); stones(P, 3.38, 3.72, cam, 2, .42, (.34, .34), (flag,)); stones(P, 3.74, 4.0, cam, 3, .25, (.26, .26))
tile_('ket_street', 0, 4, cam, f, 6)
def f(P): stones(P, 0, 3.36, cam, 11, lost=.05, mats=(cob, cob2)); stones(P, 3.38, 3.72, cam, 12, .42, (.34, .34), (flag,), skip=lambda x, y: abs(y) < .3); stones(P, 3.74, 4.0, cam, 13, .25, (.26, .26)); P.extend([bar(.44, .62, .06, flag, 3.55, 0, -.11, 5, .02)] + [box(.3, .035, .03, fe, 3.55, -.21 + .07 * i, -.06, i) for i in range(7)])
tile_('ket_street_b', 0, 4, cam, f, 6)
flat_ = lambda x: .045
def f(P): stones(P, -2, 2, flat_, 21, .21, (.2, .4), (flag, cob, cob))
tile_('ket_middle', -2, 2, flat_, f, 2, 2)
# pavement: 2.3 m of slabs, a kerb on the side of the street (x 0 is the kerb's face, the houses are at +x)
pz = lambda x: .125
def f(P):
    stones(P, .24, 2.32, pz, 31, .67, (.45, .85), (flag, flag, cob), top=.02, lost=0); R = random.Random(2)
    P.extend([setmoss(slab((.24, .98, .3), flag, at(.12, -1.5 + i, .0, rz=R.uniform(-.5, .5)), i, (0, 1, 0), .035, .008, chips=.05), .5) for i in range(4)])
k = [bar(.24, F, .3, flag, .12, 0, -.15, 1, .03, None, (0, 1, 0), 0, segs=1)]; tile_('ket_pave', 0, 2.32, pz, f, 2, 2, [])
made[-1] = (made[-1][0], join([base(.03, 2.32, pz, 2, 2), strip(k[0], lambda c, n: n.z > .5 or n.z < -.5 or n.x > .5 or abs(n.y) > .5)]), *made[-1][2:])
# the square: stones laid in fans, 4 m tiles; and one ring of flat slabs for the edges of its circles
def f(P):
    R = random.Random(5); q = F / 2
    for r in range(-1, 4):
        for c in range(-1, 4):
            X, Y = -2 + c * q + (q / 2 if r % 2 else 0), -2 + r * q / 2 * 1.0
            for j in range(6):
                rad = .12 + .165 * j; m = max(3, int(pi * rad / .17))
                for i in range(m):
                    a = pi * (i + .5) / m; x, y = X + cos(a) * rad, Y + sin(a) * rad
                    if any((x - (-2 + cc * q + (q / 2 if (r - 1) % 2 else 0))) ** 2 + (y - (Y - q / 2)) ** 2 < .98 ** 2 and y > Y - q / 2 for cc in range(-1, 4)): continue
                    if abs(x) < 2.0 and abs(y) < 2.0: P.append(setmoss(slab((.155, pi * rad / m * .9, .1), (cob, cob, cob2, flag)[(j * 3 + r) % 4], at(x, y, .035, rz=math.degrees(a)), len(P), (0, 0, 0), .028, .005, segs=2), max(0, R.uniform(-1, .4))))
tile_('ket_square', -2, 2, lambda x: .055, f, 2, 2)
P = [slab((tau * 1 / 24 * .97 * 0 + .98, .5, .1), flag, at(0, 0, .02), 3, (1, 0, 0), .025, .006)]; made.append(('ket_slab', strip(join([bar(.98, .5, .1, flag, 0, 0, -.025, 3, .02, None, (0, 0, 0), .0, segs=1)]), lambda c, n: n.z < -.5), join(P), {}, dict(size=3)))
# the rill: .8 m between two lips of stone; the water is laid by the game
P = [setmoss(bar(.2, .98, .24, flag, s * .5, -1.5 + i, -.14, i + 5 * s, .03, None, (0, 1, 0), .008, segs=1), .8) for s in (-1, 1) for i in range(4)] + [bar(.9, F, .04, sand, 0, 0, -.24, 3, 0, None, (0, 0, 0))]; made.append(('ket_rill', strip(join(P), lambda c, n: n.z < -.5), None, {}, dict(size=4)))
for m in made: print('tris', m[0], tri_count(m[1]), m[2] and tri_count(m[2]))
town(made, 'town_kground', 2048, reach=.12, aodist=.25)
