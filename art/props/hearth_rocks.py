"""More of Hearth's granite, so no rock is seen twice in a row: a split boulder, a pair of standing plates, low ledges, river pebbles and a cliff outcrop."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); p = stone('granite', '#7c8088', '#464a55', '#b0b1ae'); R = random.Random(2)
def pile(rows, cuts=12, strata=.035):
    bits = []
    for size, pos, tilt, turn, seed, masses, moss in rows:
        b = boulder(size, p.m, seed=seed, voxel=max(.013, max(size) * .0155), moss=moss, masses=masses, cuts=cuts, strata=strata, sharp=.92); b.data.transform(at(*pos, rx=tilt[0], ry=tilt[1], rz=turn)); bits.append(b)
    return join(bits)
split_ = pile([((1.5, 1.7, 1.55), (-.62, 0, .42), (3, -13), 10, 61, 2, .45), ((1.25, 1.6, 1.4), (.74, .1, .34), (-4, 17), -8, 64, 2, .4), ((.5, .4, .34), (.1, -1.15, .08), (10, 0), 30, 66, 1, .5), ((.3, .3, .2), (-.6, -1.25, .04), (0, 9), 70, 67, 1, .3)])
plates = pile([((1.5, .5, 2.6), (-.3, .1, .75), (7, 15), 20, 71, 1, .42), ((1.1, .42, 1.7), (.62, -.25, .45), (-10, 24), 5, 73, 1, .45), ((1.7, 1.2, .5), (0, 0, .05), (0, 4), 0, 75, 1, .55), ((.4, .34, .26), (-1.05, -.7, .06), (8, 8), 40, 77, 1, .4)])
ledge = pile([((2.9, 1.7, .5), (0, .1, .1), (3, 5), 12, 81, 2, .5), ((1.9, 1.15, .4), (.35, .28, .46), (-3, 7), -20, 83, 1, .55), ((.8, .6, .34), (-1.25, -.75, .06), (6, 0), 40, 85, 1, .5)])
def pebble(k):                                                                   # rolled by the stream: smooth, flat, no two alike
    r = R.uniform(.07, .2) * (1.5 if k < 3 else 1); d = (.16 * k ** .62 + .02); a = k * 2.4; o = ball((r, r * R.uniform(.7, .95), r * R.uniform(.45, .62)), p.m, at(math.cos(a) * d, math.sin(a) * d, r * .22, rx=R.uniform(-9, 9), ry=R.uniform(-9, 9), rz=k * 50), seed=k, seg=32, rough=r * .16)
    return setmoss(o, 0)
peb = join([pebble(k) for k in range(17)])
crag = pile([((3.6, 2.6, 2.2), (0, .5, .5), (2, -7), 6, 101, 3, .42), ((2.6, 2.0, 1.9), (-.5, .75, 2.0), (-4, 9), -14, 103, 2, .45), ((2.0, 1.7, 1.3), (1.9, .1, .4), (6, 16), 25, 105, 2, .5), ((1.5, 1.2, .9), (-2.0, -.1, .3), (4, -12), 50, 107, 1, .5), ((1.0, .8, .6), (.5, -1.3, .15), (9, 6), 15, 109, 1, .5), ((.6, .5, .4), (-1.0, -1.45, .1), (0, 12), 70, 111, 1, .4)])
made, high = [], []
for nm, h, n, s in (('hearth_rock_b', split_, 3400, 2), ('hearth_rock_c', plates, 3000, 2), ('hearth_rock_d', ledge, 2600, 2), ('hearth_pebbles', peb, 1500, 1.4), ('hearth_crag', crag, 6500, 5)): made.append((nm, low_from(h, n, nm), {}, dict(size=s))); high.append(h)
family(made, 'hearth_rocks', 2048, aodist=.7, lods=(.3, .08), high=high)
