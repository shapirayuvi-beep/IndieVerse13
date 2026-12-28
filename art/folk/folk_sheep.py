"""The flock of the open meadows: a ewe, one with a bell and a shaggy brow, and a dark-faced one half out of its winter wool."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from beast import *
reset(); small()
F = Folk('folk_sheep', 'sheep'); K = 'sheep'; ALL = bones(K); inn = flat('inn', '#a98276', .9).m; brass = iron('brass', '#b98d3c', '#f0cf80', '#4f6a54', rusty=.3, metal=.85).m; strapm = leather('strap', '#6f3a2a').m
wool = coatfur('wool', '#d8cdb8', '#a89a80', '#f3ebda').m; wool2 = coatfur('wool2', '#b9aa92', '#85765e', '#dccfb8').m; dark = coatfur('dark', '#4a3d35', '#2c2320', '#6e5d50').m; palef = coatfur('palef', '#cdbfa8', '#a08e76', '#e9dfcc').m
from mathutils import Vector
CE = [V3(noise3v) for noise3v in [(sin(i * 2.4) * math.sqrt(1 - (1 - 2 * (i + .5) / 260) ** 2), 1 - 2 * (i + .5) / 260, cos(i * 2.4) * math.sqrt(1 - (1 - 2 * (i + .5) / 260) ** 2)) for i in range(260)]]
def curls(k):
    def f(co, nr, g, r):
        out = []
        for p in co: d = noise.voronoi(V3(p) * 17)[0]; out.append(k * (math.sqrt(max(0, 1 - (d[0] * 1.25) ** 2)) - .55) + .004 * noise3(p, 60))
        return co + nr * np.array(out)[:, None]
    return f
def fleece(n, mat, big, k): return [F.add(n, blob([((.2 * big, .24, .19 * big), (0, -.12, .57)), ((.21 * big, .25, .2 * big), (0, .12, .57)), ((.15 * big, .13, .16 * big), (0, -.28, .62)), ((.05, .05, .06), (0, .38, .6))], mat, .009, 2, curls(k)), 'body chest neck tail', 2300)]
trunk = [((.13, .2, .12), (0, -.12, .52)), ((.13, .2, .12), (0, .12, .52)), ((.075, .09, .1), (0, -.34, .65), -20)]; head = [((.07, .085, .078), (0, -.43, .745)), ((.05, .075, .05), (0, -.52, .7), 26), ((.04, .045, .035), (0, -.565, .67), 26)]
def face(n, mat): return [F.add(n, skin(K, mat, trunk, (.036, .025, .021), head, .008, paw=(1, .8, 1.4), smooth=4), ALL, 1500)] + [F.add(n + 'ear' + q, ear_leaf(mat, inn, s, (.06, -.41, .765), (.032, .115), (6, 96, 12)), 'ear' + q, 110) for q, s in (('L', 1), ('R', -1))] + eye2(F, n + 'eye', .058, -.475, .755, .014, None, 60) + [F.add(n + 'nose', join([ball((.02, .008, .009), dressed_nose(), at(0, -.606, .67), seg=10)] + [line([(0, -.606, .662), (0, -.6, .65), (s * .02, -.585, .645)], .002, dressed_nose()) for s in (-1, 1)]), 'head', 120, fine=True)]
def cap(n, mat, big): return [F.add(n, blob([((.066 * big, .06, .045 * big), (0, -.41, .82)), ((.04 * big, .04, .03), (0, -.455, .82))], mat, .007, 2, curls(.03)), 'head', 260)]
bell = [F.add('bell', join([tube(ring(0, .098, .1, 0, 34), .011, strapm, at(0, -.4, .655, rx=52), sides=8), lathe([(.036, 0), (.034, .012), (.024, .045), (.008, .052)], brass, at(0, -.505, .535), sides=18), ball((.01,) * 3, dressed_nose(), at(0, -.505, .533), seg=8)]), 'neck chest', 240)]
a, d = face('pale', palef), face('dark', dark); F.figure('ewe', a + fleece('f1', wool, 1.0, .05) + cap('c1', wool, .9), size=.8); F.figure('bell', d + fleece('f2', wool, 1.06, .055) + cap('c2', wool, 1.25) + bell, size=.8); F.figure('brown', d + fleece('f3', wool2, .92, .045), size=.8); F.done(1024, dist=1.1)
