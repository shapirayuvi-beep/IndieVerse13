"""Rabbits of the meadows and bunnies of Bounce Town: one with standing ears, one lop-eared."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from beast import *
reset(); small()
F = Folk('folk_rabbit', 'rabbit'); K = 'rabbit'; ALL = bones(K); inn = flat('inn', '#c99a8e', .9).m
pale = [((0, -.22, .245), (.035, .04, .03), '#d9d6d0', .3), ((0, -.02, .06), (.07, .13, .05), '#dcd8d0', .35), ((0, .2, .18), .05, '#efece6', .3)]; A = coatfur('fur', '#989898', '#6c6c6c', '#c2c2c2', pale).m; B = coatfur('patched', '#a4a4a4', '#7a7a7a', '#cccccc', pale + [((.05, .05, .24), (.07, .08, .07), '#565656', .2), ((-.06, -.05, .2), (.05, .05, .06), '#565656', .2), ((.05, -.18, .32), (.05, .05, .05), '#565656', .2)]).m; tailf = coatfur('tail', '#e6e2da', '#c8c2b6', '#fbf8f2').m
trunk = [((.075, .09, .08), (0, -.05, .17)), ((.092, .105, .1), (0, .07, .165)), ((.055, .06, .065), (0, -.11, .205))] + two([((.045, .07, .06), (.062, .09, .11))]); head = [((.056, .066, .056), (0, -.165, .285)), ((.034, .038, .032), (0, -.21, .27))] + two([((.026, .03, .026), (.026, -.19, .262))])
def rab(n, mat, lop):
    o = [F.add(n, skin(K, mat, trunk, (.03, .021, .016), head, .0045, paw=(1.05, 1.5, .9), shape=furry(.0025, .009, lambda p: .8 if p[2] < .25 else .2, 30), smooth=3), ALL, 2100, 1)]
    for q, s in (('L', 1), ('R', -1)): o.append(F.add(n + 'ear' + q, ear_leaf(mat, inn, s, (.03, -.14, .325), (.025, .16), (100, 24, 60) if False else ((-10, 9, 14) if not lop else (12, 146, 8))), 'ear' + q, 130, 1))
    return o + eye2(F, n + 'eye', .045, -.193, .3, .0125, None, 62) + [F.add(n + 'nose', join([ball((.009, .006, .006), inn, at(0, -.249, .277), seg=10)] + [tube([(s * .018, -.236, .266 - i * .004), (s * .055, -.24, .27 - i * .012)], [.0008, .0004], dressed_shine(), sides=4) for s in (-1, 1) for i in range(3)]), 'head', 110, fine=True)]
tl = [F.add('scut', fuse([ball((.034, .032, .034), tailf, at(0, .175, .18), seg=20)], .004, tailf, shape=furry(.002, .012, lambda p: 1.0, 30)), 'tail', 140)]
F.figure('up', rab('up', A, 0) + tl, size=.5); F.figure('lop', rab('lop', B, 1) + tl, size=.5); F.done(1024, dist=1.2)
