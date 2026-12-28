"""The deer of the meadows: a stag, a doe and a yearling with its first spikes."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from beast import *
reset(); small()
F = Folk('folk_deer', 'deer'); K = 'deer'; ALL = bones(K); inn = coatfur('inn', '#c9b49a', '#a58c72', '#e2d2ba').m; horn = wood('horn', '#a08560', '#5e4a32', '#d4bd94', bump=.004).m; hoof = flat('hoof', '#2b231d', .5).m; whitef = coatfur('white', '#ddd3c2', '#b8ab96', '#f2ebdd').m
pale = [((0, -.05, .6), (.1, .3, .07), '#d2bfa2', .35), ((0, .48, .82), (.1, .08, .13), '#e6dccb', .2), ((0, -.48, .96), (.045, .08, .1), '#d9c8ae', .3), ((0, -.79, 1.215), (.05, .06, .03), '#d9c8ae', .3)]
coat = coatfur('coat', '#8f6440', '#5f4029', '#b88a5c', pale + [((s * .12, y, .1), (.06, .12, .3), '#6a4a32', .4) for s in (-1, 1) for y in (-.36, .36)]).m; dots = [((s * (.13 + .02 * (i % 2)), -.25 + .09 * i, .9 + .05 * ((i * 3) % 4 - 1.5)), .02, '#e6d4b4', .25) for i in range(8) for s in (-1, 1)]; young = coatfur('young', '#a0693e', '#70472a', '#c99460', pale + dots).m
trunk = [((.15, .26, .175), (0, -.2, .83)), ((.145, .26, .16), (0, .06, .825)), ((.15, .2, .175), (0, .29, .84)), ((.11, .14, .16), (0, -.38, .88))]
head = [((.074, .1, .078), (0, -.61, 1.31)), ((.05, .1, .05), (0, -.71, 1.27), 14), ((.038, .06, .034), (0, -.79, 1.245), 14), ((.026, .05, .02), (0, -.77, 1.215))] + two([((.02, .036, .016), (.05, -.655, 1.35))])
from beast import skin as skin0
def skin(kind, mat, trunk, legs, head, voxel, **kw):                                      # the neck is one long tapering sweep
    shape, sm = kw.pop('shape'), kw.pop('smooth'); a = skin0(kind, mat, trunk, legs, head, voxel, smooth=sm, **kw); return fuse([a, limb([(0, -.3, .82, .12), (0, -.42, .95, .108), (0, -.5, 1.09, .078), (0, -.555, 1.21, .06), (0, -.59, 1.3, .055)], mat, 1, 0, sides=26, rows=24, rough=0, flatten=1.15)], voxel, mat, smooth=sm, shape=shape)
def deer(n, mat, ant=0, slim=1.0, sh=None, ruff=0):
    T = [((b[0][0] * slim, b[0][1], b[0][2] * slim),) + b[1:] for b in trunk] + ([((.1, .1, .15), (0, -.47, .95), -24)] if ruff else [])
    o = [F.add(n, skin(K, mat, T, (.056 * slim, .031, .021), head, .01, paw=(.95, .75, 1.3), shape=sh or furry(.004, .008, lambda p: .5 if p[2] > .6 else 0, 20), smooth=5), ALL, 2900)]
    for q, s in (('L', 1), ('R', -1)): o.append(F.add(n + 'ear' + q, ear_leaf(mat, inn, s, (.062, -.58, 1.37), (.045, .15), (4, 58, 14)), 'ear' + q, 150))
    return o + eye2(F, n + 'eye', .06, -.67, 1.325, .019, None, 58) + [F.add(n + 'nose', ball((.022, .018, .017), dressed_nose(), at(0, -.846, 1.243), seg=14), 'head', 70, share=1.5)] + ([ANT[ant]] if ant else [])
hv = [F.add('hooves', join([lathe([(.031, 0), (.032, .004), (.024, .055), (.01, .058)], hoof, at(s * .12, y - .012 + e * .0, 0), sides=14) for s in (-1, 1) for y in (-.36, .36) for e in (0,)]), 'pawFL pawFR pawBL pawBR', 200), F.add('dtail', ball((.035, .035, .08), whitef, at(0, .475, .89, rx=18), seg=16), 'tail tail2', 90)]
def antler(big):
    P = []
    for s in (-1, 1):
        r = V3((s * .036, -.585, 1.375)); m = [r, r + V3((s * .07, .06, .12)), r + V3((s * .17, .07, .26)), r + V3((s * .19, .0, .4)), r + V3((s * .13, -.06, .5))] if big else [r, r + V3((s * .02, .02, .08)), r + V3((s * .05, .03, .17))]; k = curve([(*v, 0) for v in m], 24)[:, :3].tolist(); P.append(tube(k, [(.017 if big else .011) * (1 - .8 * i / 23) + .002 for i in range(24)], horn, sides=9, rough=.003)); P.append(ball((.024, .022, .014), horn, at(*r), seg=12))
        if big: P += [tube([V3(k[i]), V3(k[i]) + V3(d) * .5 + V3((0, 0, .01)), V3(k[i]) + V3(d) + V3((0, 0, .05))], [.011, .008, .002], horn, sides=7) for i, d in ((3, (s * .01, -.12, .05)), (10, (s * .03, -.13, .07)), (16, (s * .09, .02, .1)), (19, (s * .05, .06, .12)))]
    return join(P)
ANT = {1: F.add('antlers', antler(True), 'head', 620), 2: F.add('spikes', antler(False), 'head', 180)}
F.figure('stag', deer('stag', coat, 1, 1.08, furry(.005, .022, lambda p: 1.0 if p[1] < -.36 and .75 < p[2] < 1.15 else .2, 14), 1) + hv); F.figure('doe', deer('doe', coat, 0, .96) + hv); F.figure('young', deer('young', young, 2, .88) + hv); F.done(1024, dist=1.0)
