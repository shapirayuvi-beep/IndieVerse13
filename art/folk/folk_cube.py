"""The puzzle creature of Prism City: eight small cubes round a glowing heart. They turn like a puzzle, and one of them has a face."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from beast import *
reset(); small()
F = Folk('folk_cube', 'cube'); edge = iron('frame', '#5c5670', '#a8a0c0', '#4a3f5a', bump=.002, rusty=.1, metal=.7).m; heart = flat('heart', '#a4f0ea', .9).m; lit = flat('lit', '#8fe8e4', .9).m
faces = [wood('p%d' % i, c, d, e, bump=.001).m for i, (c, d, e) in enumerate((('#4a7f8c', '#2f5a66', '#76aab4'), ('#b8743c', '#82502a', '#dc9c60'), ('#7a5a94', '#523c68', '#a284bc'), ('#b59a4a', '#82702e', '#d8c274'), ('#a24a4e', '#722f36', '#c8767a'), ('#5c8a58', '#3c603a', '#88b47e')))]
P = []
for i, (x, y, z) in enumerate(moves.CUBE):
    c = V3((x * .15, y * .15, .55 + z * .15)); O = [slab((.262, .262, .262), edge, at(*c), cuts=(2, 2, 2), edge=.034, segs=4, rough=.0015, seed=i)]
    for ax, s, m in ((0, x, 0 if x > 0 else 1), (1, y, 2 if y > 0 else 3), (2, z, 4 if z > 0 else 5)):
        d = V3([s if k == ax else 0 for k in range(3)]); sz = [.012 if k == ax else .196 for k in range(3)]; O.append(slab(tuple(sz), faces[m], at(*(c + d * .133)), cuts=tuple(0 if k == ax else 2 for k in range(3)), edge=.0055, segs=2, rough=.0008, seed=i * 3 + ax))
        g = V3([-s if k == ax else 0 for k in range(3)]); O.append(ball(tuple(.03 if k == ax else .055 for k in range(3)), edge, at(*(c + g * .12)), seg=12))
    P.append(F.add(f'c{i}', join(O), f'c{i}', 560))
core = [F.add('heart', ball((.1, .1, .1), heart, at(0, 0, .55), seg=26), 'core', 180, 3)]
def face_(k):
    x, y, z = moves.CUBE[k]; q = V3((x * .15, -.298, .55 + z * .15)); return [F.add('eyes', join([ball((.021, .008, .029), lit, at(q.x + s * .042, q.y, q.z + .012), seg=14) for s in (-1, 1)] + [line([(q.x - .024, q.y, q.z - .034), (q.x, q.y - .001, q.z - .044), (q.x + .024, q.y, q.z - .034)], .0045, lit)]), f'c{k}', 170, 3, share=1.6)]
leg = [F.add('feet', join([o for s in (-1, 1) for o in (tube([(s * .1, 0, .3), (s * .105, .0, .16), (s * .1, 0, .06)], .017, edge, sides=9), ball((.026,) * 3, edge, at(s * .105, 0, .16), seg=12), slab((.09, .15, .05), faces[1 if s > 0 else 0], at(s * .1, -.025, .026), cuts=(2, 2, 1), edge=.018, segs=3))]), 'legL legR', 460)]
F.figure('puzzle', P + core + leg + face_(5), size=.8); F.done(1024, dist=.7)
