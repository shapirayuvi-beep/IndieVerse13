"""The other five bodies one can play: fox, rabbit, mouse, bear and a head made of cubes. Clothes as the helmet wears them (lib/neonwear.py), and on every cheek a few pixels of light."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import neonwear
from dressed import *
reset(); small(); neonwear.paints(); from neonwear import *
F = Folk('folk_neon3', 'biped'); F.trim = .95
H = dict(fox=fox(F, 'fox', '#e0632f', '#9a3a2a', '#ff9a58', '#ffe9d2', '#4a2438'), rabbit=rabbit(F, 'rabbit', '#b9a6dc', '#8872b4', '#ddd0f4', '#f6eefc'), mouse=mouse(F, 'mouse', '#5f8a9c', '#3f6276', '#94bccb', '#dcecee'), bear=bear(F, 'bear', '#7d4f6b', '#54324c', '#a87694', '#e4c2cf'))
def cheeks(n, x, y, z, mat, size=.0125):
    """three squares under each eye, a little like freckles"""
    P = []
    for s in (-1, 1):
        for i, k in ((0, 0), (1, 0), (.5, 1)): P.append(slab((size * .86, .012, size * .86), mat, at(s * (x + i * size), y + i * .012, z + k * size, rz=s * 34), cuts=(0, 0, 0), edge=.001, rough=0, segs=1))
    return [F.add(n + '_px', join(P), 'head', 80, 3, share=.5)]
H['fox'] += cheeks('fox', .092, -.112, 1.235, cyan); H['rabbit'] += cheeks('rabbit', .098, -.121, 1.222, pink); H['mouse'] += cheeks('mouse', .094, -.122, 1.222, amber); H['bear'] += cheeks('bear', .108, -.13, 1.222, lime)
tails = dict(bear=tail(F, 'bear_t', PAINTS['bear_fur'].m, [(0, .19, .55, .045), (0, .23, .56, .05), (0, .25, .57, .035)], 90), fox=tail(F, 'fox_t', coatfur('fox_tail', '#e0632f', '#9a3a2a', '#ff9a58', [((0, .52, .26), (.12, .1, .12), '#ffe9d2', .15)]).m, [(0, .15, .52, .035), (0, .24, .47, .06), (0, .34, .4, .085), (0, .43, .33, .085), (0, .51, .28, .055), (0, .56, .27, .015)], 340, .02),
             rabbit=tail(F, 'rabbit_t', PAINTS['rabbit_fur'].m, [(0, .19, .55, .04), (0, .225, .56, .05), (0, .245, .57, .03)], 90), mouse=[F.add('mouse_t', tube(curve([(0, .17, .5, 0), (.02, .3, .36, 0), (.08, .42, .2, 0), (.0, .5, .1, 0), (-.1, .53, .13, 0)], 30)[:, :3].tolist(), [.016 * (1 - i / 34) + .003 for i in range(30)], PAINTS['mouse_in'].m, sides=10), 'tail', 130)])
# a head of cubes in the second dye, its face a screen
B0, B1 = cloth('cubeB', GREY).m, flat('cubeC', '#9c9c9c', .35).m
def cut(i, j, k):
    edge = (i in (0, 6)) + (j in (0, 6)) + (k in (0, 6))
    if edge == 3: return False
    if j == 0 and 1 <= i <= 5 and 1 <= k <= 4: return glass
    return True
ch = [cubes(F, 'cubehead', hull(7, 7, 7, (0, .0, 1.135), cut, lambda i, j, k: B0 if (i + j + k) % 2 else B1), 'head', 2, share=1.3), cubes(F, 'cubeneck', hull(5, 5, 2, (0, .0, 1.055), lambda i, j, k: True, lambda *a: rubber, .044), 'neck', size=.044)]
flat_front = lambda x, z, off=0.0: -V * 3.5 - off
ch += [F.add('cubeface', join([pixels([(i, k) for i in (0, 1) for k in (0, 1)], S * 1.1, s * .058 - .0102, 1.268, amber, flat_front, .004) for s in (-1, 1)] + [pixels([(-2, 1), (-1, 0), (0, 0), (1, 0), (2, 1)], S * .8, 0, 1.214, amber, flat_front, .004)]), 'head', 200, 3, share=.6),
       cubes(F, 'cubesprout', [(0, 0, 1.5, lime), (0, 0, 1.54, lime), (-.04, 0, 1.565, lime), (.04, 0, 1.58, lime)], 'head', 3, .036, .5)]
W = clothes(F)
for k in ('fox', 'rabbit', 'mouse', 'bear'): F.figure(k, H[k] + W + tails[k])
F.figure('cube', ch + W)
F.done(1024, dist=.95)
