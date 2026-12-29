"""Wild animals that hunt or fight back: a wolf, a fox, a boar and a bear. One set of bones; the game scales them."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from beast import *
reset(); small()
F = Folk('folk_beast', 'beast'); K = 'beast'; ALL = bones(K); inn = flat('inn', '#6b524a', .9).m; amber = flat('amber', '#d0a03a', .15).m; bone_ = flat('tusk', '#e2d6bb', .4).m; claw = flat('claw', '#2a2320', .45).m
def belly(c): return [((0, 0, .47), (.1, .4, .07), c, .4), ((0, -.42, .6), (.08, .1, .12), c, .3), ((0, -.72, .8), (.045, .1, .035), c, .3)] + [((s * .06, -.67, .855), (.03, .06, .03), c, .3) for s in (-1, 1)]
wolf = coatfur('wolf', '#7d776f', '#4a453f', '#aaa499', belly('#cfc8bb') + [((0, 0, .8), (.07, .5, .09), '#45403b', .5), ((0, .7, .5), (.08, .08, .1), '#3a3531', .4)]).m
fox = coatfur('foxcoat', '#b9622c', '#83401c', '#dd9350', belly('#eadfca') + [((s * .13, y, .1), (.07, .12, .18), '#2f2420', .3) for s in (-1, 1) for y in (-.36, .36)]).m; tip = coatfur('foxtail', '#b9622c', '#83401c', '#dd9350', [((0, .92, .38), (.12, .13, .14), '#efe6d6', .25)]).m
boar = coatfur('boar', '#5b4738', '#33261d', '#7f6750', [((0, -.8, .57), (.09, .07, .09), '#46362c', .4)]).m; bear = coatfur('bearcoat', '#6b4a32', '#402a1b', '#8f6a4a', [((0, -.8, .84), (.075, .1, .075), '#a8855f', .35)]).m
def low(o, n, keys, r, mat, tris=260): return F.add(n, tube(curve([(*k, 0) for k in keys], len(r))[:, :3].tolist(), r, mat, sides=14, rough=.006), 'tail tail2', tris)
T = [((.13, .24, .175), (0, -.24, .62)), ((.115, .28, .13), (0, .06, .64)), ((.12, .2, .155), (0, .32, .63)), ((.105, .15, .13), (0, -.42, .73), -28)]
H = [((.08, .095, .075), (0, -.6, .875)), ((.045, .1, .04), (0, -.73, .842), 8), ((.032, .035, .028), (0, -.815, .835)), ((.03, .085, .02), (0, -.715, .802), 8)] + two([((.035, .05, .045), (.055, -.585, .84))])
def dog(n, mat, slim, ear, ruff, tail_r, tmat):
    t = [((b[0][0] * slim, b[0][1], b[0][2] * slim),) + b[1:] for b in T] + ([((.13, .12, .15), (0, -.42, .7), -24)] if ruff else []); o = [F.add(n, skin(K, mat, t, (.058 * slim, .036 * slim, .028), H, .0095, paw=(1.1, .9, 1.1), smooth=4, shape=furry(.004, .02 if ruff else .008, lambda p: 1.0 if p[1] < -.3 and p[2] > .55 else .35, 16)), ALL, 2800)]
    for q, s in (('L', 1), ('R', -1)): o.append(F.add(n + 'ear' + q, ear_leaf(mat, inn, s, (.05, -.57, .935), ear, (-6, 14, 14), point=2), 'ear' + q, 130))
    o.append(low(o, n + 'tail', [(0, .44, .7), (0, .56, .66), (0, .68, .54), (0, .78, .44), (0, .9, .4)], [tail_r * k for k in (.5, .7, .9, 1.05, 1.15, 1.2, 1.15, 1.0, .75, .4, .08)], tmat))
    return o + eye2(F, n + 'eye', .044, -.675, .895, .0145, amber, 26) + [F.add(n + 'nose', join([ball((.018, .014, .014), dressed_nose(), at(0, -.85, .845), seg=12)] + [line([(0, -.85, .825), (s * .02, -.83, .815), (s * .042, -.74, .813)], .0028, dressed_nose()) for s in (-1, 1)]), 'head', 130, fine=True)]
def piggy():
    t = [((.17, .28, .24), (0, -.2, .63)), ((.16, .32, .2), (0, .12, .58)), ((.14, .2, .175), (0, .36, .56)), ((.13, .16, .17), (0, -.42, .67), 10)]; h = [((.11, .16, .125), (0, -.56, .68), 14), ((.074, .14, .08), (0, -.69, .61), 20), ((.058, .06, .055), (0, -.79, .565), 10)]
    o = [F.add('boar', skin(K, boar, t, (.07, .036, .03), h, .0105, paw=(.9, .8, 1.3), smooth=4, shape=furry(.005, .014, lambda p: 1.0 if p[2] > .72 else .3, 12)), ALL, 2700)]
    o.append(F.add('bristle', join([tube([(.012 * sin(i * 2), y, z - .03), (.015 * sin(i * 3), y + .03, z + .012), (.02 * sin(i * 5), y + .07, z + .028 + .008 * sin(i))], [.013, .009, .001], claw, sides=5) for i, (y, z) in enumerate([(-.62 + .04 * k, .82 + .05 * sin(min(1, k / 9) * 1.6) - max(0, k - 10) * .012) for k in range(22)])]), 'neck chest body head', 420, share=.6))
    for q, s in (('L', 1), ('R', -1)): o.append(F.add('boarear' + q, ear_leaf(boar, inn, s, (.075, -.52, .77), (.036, .11), (-10, 30, 14), point=1.6), 'ear' + q, 120))
    o.append(low(o, 'boartail', [(0, .54, .62), (0, .6, .6), (.01, .64, .5), (0, .66, .4)], [.014, .012, .01, .01, .012, .018, .014, .003], boar, 110))
    return o + eye2(F, 'boareye', .078, -.66, .72, .013, None, 50) + [F.add('snout', join([ball((.05, .014, .04), flat('snoutm', '#3a2b26', .55).m, at(0, -.848, .56, rx=-8), seg=20)] + [ball((.01, .006, .013), claw, at(s * .019, -.861, .56), seg=8) for s in (-1, 1)] + [tube([(s * .05, -.74, .55), (s * .084, -.77, .56), (s * .094, -.77, .605), (s * .086, -.75, .645)], [.013, .012, .008, .001], bone_, sides=9) for s in (-1, 1)]), 'head', 360)]
def bruin():
    t = [((.21, .32, .25), (0, -.16, .69)), ((.215, .36, .245), (0, .16, .65)), ((.2, .22, .23), (0, .38, .62)), ((.17, .2, .18), (0, -.4, .78)), ((.14, .14, .1), (0, -.2, .88))]; h = [((.135, .14, .125), (0, -.6, .9)), ((.066, .11, .06), (0, -.76, .855), 6), ((.05, .09, .03), (0, -.74, .8), 8)] + two([((.05, .06, .06), (.08, -.6, .855))])
    o = [F.add('bear', skin(K, bear, t, (.098, .08, .066), h, .0115, paw=(1.15, 1.15, .95), smooth=5, shape=furry(.007, .016, lambda p: .6, 12)), ALL, 3000)]
    o.append(F.add('bearears', join([fuse([ball((.042, .022, .045), bear, at(s * .098, -.565, 1.0, ry=s * 18), seg=16)], .006, bear, smooth=2) for s in (-1, 1)] + [ball((.025, .01, .028), inn, at(s * .1, -.586, 1.0, ry=s * 18), seg=12) for s in (-1, 1)]), 'earL earR', 260)); o.append(F.add('beartail', ball((.05, .05, .05), bear, at(0, .58, .68), seg=14), 'tail', 60))
    o.append(F.add('claws', join([tube([(s * .13 + x, y - .135, .045), (s * .13 + x, y - .175, .035), (s * .13 + x, y - .195, .008)], [.009, .007, .001], claw, sides=6) for s in (-1, 1) for y in (-.36, .36) for x in (-.045, -.015, .015, .045)]), 'pawFL pawFR pawBL pawBR', 300, fine=True))
    return o + eye2(F, 'beareye', .056, -.71, .93, .0135, None, 26) + [F.add('bearnose', join([ball((.03, .018, .02), dressed_nose(), at(0, -.872, .872), seg=14)] + [line([(0, -.872, .85), (s * .025, -.85, .83), (s * .055, -.77, .822)], .0035, dressed_nose()) for s in (-1, 1)]), 'head', 130, fine=True)]
F.figure('wolf', dog('wolf', wolf, 1.0, (.034, .085), 1, .062, wolf), size=1.1); F.figure('fox', dog('fox', fox, .8, (.04, .105), 0, .07, tip), size=.8); F.figure('boar', piggy(), size=1.1); F.figure('bear', bruin(), size=1.7); F.done(1024, dist=1.2)
