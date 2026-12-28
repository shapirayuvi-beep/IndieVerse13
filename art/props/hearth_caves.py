"""Hearth's two built-up rock places: the shelter with a dry floor under one great roof stone (its mouth looks to -Y, about 9 m wide), and the spring where water comes out between
stones and falls over a lip into the pond."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); p = stone('granite', '#7c8088', '#464a55', '#b0b1ae'); R = random.Random(12)
def pile(rows, cuts=12, strata=.045, fine=.015):
    bits = []
    for size, pos, tilt, turn, seed, masses, moss in rows:
        b = boulder(size, p.m, seed=seed, voxel=max(.016, max(size) * fine), moss=moss, masses=masses, cuts=cuts, strata=strata, sharp=.92); b.data.transform(at(*pos, rx=tilt[0], ry=tilt[1], rz=turn)); bits.append(b)
    return join(bits)
shelter = pile([((2.5, 3.6, 3.5), (-3.3, .9, 1.0), (3, 7), 8, 201, 2, .42), ((2.4, 3.4, 3.2), (3.4, 1.1, .9), (-2, -9), -12, 203, 2, .42), ((5.4, 2.2, 3.8), (.1, 3.4, 1.0), (-6, 2), 4, 205, 2, .5),      # two shoulders and the back
                ((2.2, 1.9, 3.7), (-2.5, 2.75, 1.0), (2, 5), 24, 223, 1, .45), ((2.1, 1.9, 3.6), (2.65, 2.85, 1.0), (-3, -6), -28, 225, 1, .45),
                ((8.4, 6.0, 1.7), (.15, 1.25, 3.25), (5, -4), 6, 207, 2, .62), ((3.6, 2.8, 1.2), (-1.2, 2.0, 4.15), (-3, 6), 30, 209, 2, .7), ((1.9, 1.5, 1.0), (1.9, 1.3, 4.1), (4, -10), -20, 211, 1, .6),   # the roof stone and what lies on it
                ((1.6, 1.4, 1.5), (-2.9, -1.5, .35), (8, 12), 30, 213, 1, .5), ((1.2, 1.0, .9), (3.5, -1.5, .2), (-7, 8), -35, 215, 1, .5), ((.8, .7, .5), (4.4, -2.1, .1), (0, 10), 15, 217, 1, .4), ((.6, .5, .4), (-3.9, -2.4, .1), (9, 0), 50, 219, 1, .4),
                ((6.2, 4.6, .5), (0, .9, -.12), (0, 1), 0, 221, 1, .1)], fine=.0125)
spring = pile([((1.7, 1.3, 1.5), (-.95, .55, .35), (4, 9), 14, 231, 2, .55), ((1.6, 1.3, 1.3), (.98, .6, .3), (-5, -8), -16, 233, 2, .55), ((1.7, 1.2, 1.9), (.05, 1.15, .55), (-7, 2), 5, 235, 1, .6), ((1.15, 1.1, .42), (0, .28, .84), (9, 1), 3, 237, 1, .3),    # the lip
               ((.8, .7, .4), (-.75, -.55, .0), (5, 0), 30, 239, 1, .5), ((.6, .55, .34), (.72, -.62, .0), (0, 8), 70, 241, 1, .5), ((.45, .4, .26), (.15, -.95, -.04), (0, 0), 10, 243, 1, .3), ((.36, .3, .2), (-1.5, -.6, .0), (0, 0), 25, 245, 1, .4)])
made, high = [], []
for nm, h, n, s in (('hearth_shelter', shelter, 15000, 9), ('hearth_spring', spring, 5200, 3)): made.append((nm, low_from(h, n, nm), {}, dict(size=s))); high.append(h)
family(made, 'hearth_caves', 2048, aodist=1.6, lods=(.3, .08), high=high, weight=lambda c: 1.5 if c.x > 10 else 1.0)
