"""Hearth's granite tor: old rock split by frost into thick slabs that slid on each other, with fallen pieces and moss on the ledges."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset()
p = stone('granite', '#7c8088', '#464a55', '#b0b1ae')
SLABS = [  # size, place, tilt, turn, seed, masses, moss
    ((2.7, 2.0, 0.95), (0.0, 0.05, 0.18), (3, -4), 8, 11, 2, .42), ((2.15, 1.7, 0.62), (0.22, 0.12, 0.88), (-5, 5), -14, 24, 1, .45),
    ((1.75, 1.35, 0.5), (-0.12, 0.2, 1.38), (4, 8), 22, 37, 2, .42), ((1.05, 0.9, 0.42), (0.18, 0.22, 1.80), (-7, 13), -30, 41, 1, .6),
    ((1.25, 0.5, 1.15), (-1.22, -0.35, 0.36), (12, 27), 35, 52, 1, .45),                                    # a plate leaning on the pile
    ((0.72, 0.6, 0.42), (1.5, -0.75, 0.14), (9, 5), 30, 4, 1, .5), ((0.42, 0.36, 0.3), (0.72, -1.3, 0.1), (0, 12), 70, 8, 1, .4),
    ((0.3, 0.22, 0.18), (1.12, -1.42, 0.05), (10, 0), 10, 21, 1, .3), ((0.24, 0.2, 0.14), (-0.55, -1.38, 0.04), (0, 8), 50, 33, 1, .4)]
bits = []
for size, pos, tilt, turn, seed, masses, moss in SLABS:
    b = boulder(size, p.m, seed=seed, voxel=max(0.011, max(size) * 0.0135), moss=moss, masses=masses, cuts=12, strata=0.035, sharp=0.92)
    b.data.transform(at(*pos, rx=tilt[0], ry=tilt[1], rz=turn)); bits.append(b)
high = join(bits)
low = low_from(high, 4200, 'lod0'); unwrap(low); bake(low, 'hearth_rock', 1024, high, aodist=0.7, reach=0.06)
l1 = low_from(low, 1300, 'lod1'); l2 = low_from(low, 300, 'lod2')
export('hearth_rock', dict(lod0=low, lod1=l1, lod2=l2), 'hearth_rock'); review(low, 'hearth_rock', 'hearth_rock')
