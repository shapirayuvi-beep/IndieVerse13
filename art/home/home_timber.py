"""The cabin's frame: floor boards that lock into each other (two mixes), roof boards, one roof truss with iron straps, a long beam, a wall post, a beam's bracket."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from inside import *
reset(); made = []; R = random.Random(4); LX, LY, N = 2.5, 3.5, 10; bw = LY / N
off = [R.uniform(.05, 1.2) for _ in range(N)]                                                    # each row starts this far in and ends as far out: any two panels fit
for q, nm in enumerate(('home_floor', 'home_floor_b')):
    P = []
    for i in range(N):
        a = off[i]; b = LX + off[i]; m = a + R.uniform(.9, 1.6); y = -LY / 2 + bw * (i + .5)
        for j, (u, v) in enumerate(((a, m), (m, b))):
            P.append(slab((v - u - .006, bw - .008, .05), pal.floor, at((u + v) / 2, y, -.025 + R.uniform(-.003, .003), rx=R.uniform(-.35, .35)), seed=q * 500 + i * 7 + j, cuts=(4, 1, 0), edge=.006, rough=.0022, chips=.006, grain='x'))
            for x in (u + .05, v - .05): P += [lathe([(.008, 0), (.007, .0025), (.002, .003)], pal.iron, at(x, y + s * bw * .3, .0), sides=6) for s in (-1, 1)]
    P.append(slab((LX + 1.3, LY, .02), pal.black, at(LX / 2 + .6, 0, -.075), cuts=(0, 0, 0), edge=0)); made.append((nm, join(P), {}, dict(size=9)))
P = []; SL = math.hypot(7, 2.7) / 2                                                               # roof boards: x along the ridge, y up the slope, seen from below
for i in range(11): h = SL / 11; P.append(slab((2.4, h - .01, .035), pal.oak, at(0, -SL / 2 + h * (i + .5), .02), seed=300 + i, cuts=(3, 0, 0), edge=.008, rough=.004, grain='x'))
P.append(slab((2.4, SL, .01), pal.black, at(0, 0, .05), cuts=(0, 0, 0), edge=0)); made.append(('home_roof', join(P), {}, dict(size=9)))
P = []; W, RG = 7.0, 2.7; bm_ = pal.dark; ang = math.degrees(math.atan2(RG, W))                    # truss across the room: x is across, z 0 is the wall top
P.append(slab((2 * W, .27, .3), bm_, at(0, 0, .02), seed=1, cuts=(16, 1, 1), edge=.028, rough=.012, bend=.03, chips=.03, grain='x'))
for s in (-1, 1):
    L = math.hypot(W, RG); P.append(slab((L, .2, .22), bm_, at(s * W / 2, 0, RG / 2 - .13, ry=s * ang), seed=3 + s, cuts=(9, 1, 1), edge=.022, rough=.009, chips=.02, grain='x'))
    P.append(slab((2.2, .13, .15), bm_, at(s * 1.06, 0, .82, ry=-s * 47), seed=6 + s, cuts=(3, 0, 0), edge=.018, rough=.007, grain='x'))
    for x, z, h in ((s * 5.62, .0, .36), (s * 3.52, .0, .0)):
        if h: P.append(slab((.07, .3, h), pal.iron, at(x, 0, z), seed=11, cuts=(0, 0, 0), edge=.006)); P += [ball((.02, .014, .02), pal.iron, at(x, y, z + k), seg=8) for y in (-.155, .155) for k in (-.09, .09)]
P.append(slab((.2, .2, RG - .3), bm_, at(0, 0, RG / 2), seed=12, cuts=(1, 1, 3), edge=.022, rough=.009))
P.append(slab((.075, .31, .5), pal.iron, at(0, 0, .16), seed=13, cuts=(0, 0, 0), edge=.006)); P += [ball((.022, .016, .022), pal.iron, at(0, y, z), seg=8) for y in (-.16, .16) for z in (-.02, .16, .34)]
made.append(('home_truss', join(P), {}, dict(size=14)))
made.append(('home_beam', slab((5.0, .27, .27), bm_, seed=20, cuts=(8, 1, 1), edge=.026, rough=.011, bend=.02, chips=.03, grain='x'), {}, dict(size=5)))
made.append(('home_brace', slab((1.5, .15, .17), bm_, at(0, -.65, 3.28, rz=90) @ at(ry=47), seed=10, cuts=(3, 0, 0), edge=.02, rough=.01, bend=.05, grain='x'), {}, dict(size=3)))       # knee brace from a post up to the truss
P = [slab((.27, .24, 3.95), bm_, at(0, -.11, 1.96), seed=21, cuts=(1, 1, 8), edge=.026, rough=.01, chips=.03), slab((.34, .3, .16), pal.stone, at(0, -.12, .08), seed=22, cuts=(2, 2, 1), edge=.02, rough=.008, chips=.02)]
made.append(('home_post', join(P), {}, dict(size=4)))
family(made, 'home_timber', 2048, aodist=.3, lods=(.4, .15), weight=lambda c: .62 if c.x > 30 and c.x < 70 else 1.0)
