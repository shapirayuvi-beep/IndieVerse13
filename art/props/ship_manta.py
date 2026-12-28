"""The Night Manta: oiled canvas stretched over steam-bent ribs, a riveted back, two brass engines and a long tail. Somebody watched rays glide over a reef and wanted that for the sky."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from shipyard import *
S = Yard('ship_manta', 21, hull='#2e4670', hull2='#6d9ab8', trim='#b8975a', accent='#a9573a', dark='#262c40'); m = S.usual(); R = S.R; a = S.add
hull = coat('hull', S.cols['hull'], worn=.42).m; belly = sailcloth('belly', S.cols['hull2'], '#9dbccb').m; skin = sailcloth('skin', S.cols['hull'], '#456394').m; acc = coat('acc', S.cols['accent'], worn=.5).m; canvas = cloth('canvas', '#b3a27c').m; patchy = cloth('patchy', '#a5533c').m
T = lambda x: min(1., abs(x) / 3.95)
def edges(x):                                                                       # where the wing begins and ends at a distance x from the middle
    t = T(x); f = 2.55 - 1.0 * t ** 1.4 - 2.15 * t ** 3.2 - .55 * max(0, .30 - t) * 2; b = -1.75 + .55 * sin(t * pi) - .62 * t ** 2.2; return f, b
def wing(x, v, top=1):                                                              # v: 0 at the back edge, 1 in front
    t = T(x); f, b = edges(x); y = b + (f - b) * v; body = math.exp(-(x / .92) ** 2); th = (.60 * body + .20 * (1 - t) ** .8 + .035) * (max(0, 4 * v * (1 - v)) ** .55) * (1.0 if top > 0 else .72); z = .42 * t ** 2.1 - .10 * t + .28 * max(0, t - .72) * (1 - v)
    return Vector((x, y, z + top * th))
up = lambda p: (0, 0, 1); down = lambda p: (0, 0, -1)
XS = [0, .5, .98, 1.5, 2.05, 2.6, 3.12, 3.58, 3.93]
for s in (-1, 1):
    for i in range(2, len(XS) - 1):                                                 # canvas between the ribs, a little slack
        x0, x1 = XS[i] * s, XS[i + 1] * s
        a(patch(lambda u, v: wing(u, v), x0, x1, .13, .97, skin, up, 4, 10, .0, .012, seed=i + 20 * s, bow=-.035, rough=.006), 'hull'); a(patch(lambda u, v: wing(u, v, -1), x0, x1, .13, .97, belly, down, 3, 7, .0, .012, seed=i + 60 + s, bow=-.03, rough=.006), 'hull2')
    for i in range(2, len(XS)):                                                     # ribs that stand proud, lashed at the front
        x = min(XS[i], 3.92) * s; w = .034 - .002 * i; a(tube([wing(x, v) + Vector((0, 0, .012)) for v in np.linspace(.03, .985, 13)], [w * (.7 + .5 * sin(pi * k / 12)) for k in range(13)], m['wood'], seed=i, sides=7))
        for v in (.955, .9): c = wing(x, v); a(tube(ring_pts(facing(c, (0, 1, -.2), (0, 0, 1)) @ at(rx=90), .05, 8), .013, m['rope'], sides=4))
    a(tube([wing(x * s, .992) - Vector((0, 0, 0)) for x in np.linspace(.42, 3.93, 24)], [.062 - .034 * k / 23 for k in range(24)], m['brass'], seed=3, sides=9, rough=.004), 'trim')       # the leading edge: a beaten tube
    a(tube([wing(x * s, .125) for x in np.linspace(.9, 3.93, 18)], .024, m['wood'], seed=4, sides=6))
    # flaps along the back edge
    L = S.part('flapL' if s < 0 else 'flapR', wing(2.0 * s, .12))
    for i in range(3, 7): x0, x1 = XS[i] * s + .03 * s, XS[i + 1] * s - .03 * s; a(patch(lambda u, v: wing(u, v), x0, x1, -.08 - .03 * sin(i * 2), .105, acc, up, 3, 3, .01, .024, seed=i + 80 * s), 'accent', L); a(tube([wing((x0 + x1) / 2, .11) + Vector((0, 0, .03)), wing((x0 + x1) / 2, .0) + Vector((0, 0, .03))], .014, m['brass'], sides=5), 'trim', L)
    for i in range(3, 7): a(tube([wing((XS[i] + .1) * s, .115), wing((XS[i + 1] - .1) * s, .115)], .026, m['brass'], sides=7), 'trim')
    # horns: rolled copper scoops that feed the engines
    h = [Vector((s * .52, 2.05, .03)), Vector((s * .60, 2.5, .02)), Vector((s * .64, 2.95, -.02)), Vector((s * .52, 3.32, -.06)), Vector((s * .34, 3.5, -.07))]; a(tube(h, [.2, .19, .15, .1, .05], acc, seed=5, sides=12, rough=.006), 'accent')
    for k, w in ((1, .2), (2, .16)): a(tube(ring_pts(along(h[k + 1] - h[k - 1], o=h[k]), w, 16), .017, m['brass'], sides=5), 'trim')
    S.lamp(wing(3.86 * s, .55) + Vector((.05 * s, 0, .02)), (s, .35, .1), .085, (1.0, .45, .35) if s < 0 else (.5, 1.0, .6))
    # engines: brass barrels let into the wing beside the body
    M = along((0, -1, 0), o=(s * .98, -.1, .22)); a(lathe([(.12, -.62), (.25, -.56), (.33, -.34), (.36, .1), (.36, .9), (.33, 1.3), (.27, 1.5)], hull, M, sides=22, rough=.004), 'hull')
    for z in (-.36, .28, .92, 1.36): a(lathe([(.345, z - .035), (.385, z - .03), (.385, z + .03), (.345, z + .035)], m['brass'], M, sides=24), 'trim'); a(rivets([(M @ Vector((cos(k / 12 * tau) * .386, sin(k / 12 * tau) * .386, z)), M.to_3x3() @ Vector((cos(k / 12 * tau), sin(k / 12 * tau), 0))) for k in range(12)], m['brass'], .014), 'trim')
    a(tube(ring_pts(M @ at(z=-.58), .2, 16), .05, m['copper'], sides=7)); [a(slab((.36, .014, .07), m['dark'], M @ at(0, 0, -.6, rz=k * 45), cuts=(0, 0, 0), edge=0), 'dark') for k in range(4)]
    S.nozzle((s * .98, -1.62, .22), r=.31, L=.5, name='nozzleL' if s < 0 else 'nozzleR')
    a(tube([(s * .5, .5, .66), (s * .62, .1, .68), (s * .78, -.25, .60), (s * .85, -.6, .55)], .035, m['copper'], sides=7)); a(tube([(s * .42, .3, .7), (s * .56, -.1, .72), (s * .72, -.62, .62)], .025, m['copper'], sides=7))
# the back: riveted plates over the middle
sk = lambda u, v: wing(u, v) + Vector((0, 0, .015)); V_ = [.004, .2, .41, .62, .83, .998]; spots = []
for i, (x0, x1) in enumerate(((-.98, -.34), (-.34, .34), (.34, .98))):
    for j in range(5):
        if i == 1 and j in (3,): continue
        a(patch(sk, x0 + .008, x1 - .008, V_[j] + .004, V_[j + 1] - .004, hull, up, 4, 4, R.uniform(-.004, .012), .03, seed=i * 9 + j, rough=.006, bow=.012), 'hull')
        for q in range(7): t = (q + .5) / 7; spots += [(sk(x0 + .05, V_[j] + (V_[j + 1] - V_[j]) * t) + Vector((0, 0, .015)), normal(sk, x0 + .05, V_[j] + (V_[j + 1] - V_[j]) * t, up))] if i else []
        for q in range(6): t = (q + .5) / 6; u = x0 + (x1 - x0) * t; spots.append((sk(u, V_[j] + .012) + Vector((0, 0, .015)), normal(sk, u, V_[j] + .012, up)))
        a(patch(lambda u, v: wing(u, v, -1), x0 + .008, x1 - .008, V_[j] + .004, V_[j + 1] - .004, belly if i != 1 else hull, down, 3, 3, .0, .025, seed=i * 9 + j + 50), 'hull2' if i != 1 else 'hull')
a(rivets(spots, m['brass'], .0155), 'trim')
a(tube([(0, -.2, .77), (0, -.7, .76), (0, -1.25, .56), (0, -1.75, .22)], [.05, .06, .05, .04], m['wood'], sides=8)); a(tube([(0, 2.5, .10), (0, 2.62, .06), (0, 2.6, -.04)], [.07, .06, .03], m['brass'], sides=8), 'trim')
# cockpit
S.bubble((0, .92, .52), .47, .86, .58, low=.18, ribs=(.6, 1.57, 2.54, 3.75, 5.67)); S.seat((0, .72, .48), .74)
S.lamp((0, 2.5, .2), (0, 1, -.1), .13, stem=(0, 2.3, .12))
# tail: a long whip of jointed wood with a lamp at its end, and a fin
tp = [Vector((0, -1.72, .2)), Vector((0, -2.3, .16)), Vector((.03, -2.9, .2)), Vector((.02, -3.5, .32)), Vector((-.03, -4.05, .52))]; TL = S.part('tail', tp[0]); a(tube(tp, [.085, .066, .05, .036, .022], m['wood'], seed=9, sides=8), '', TL)
for k in range(1, 4): a(tube(ring_pts(along(tp[k + 1] - tp[k - 1], o=tp[k]), .066 - .013 * k + .012, 10), .017, m['brass'], sides=5), 'trim', TL)
S.lamp(tp[-1], (-.05, -1, .4), .07, COOL, part=TL); a(ball((.12, .12, .12), m['brass'], Matrix.Translation(tp[0]), seg=12), 'trim')
fin = lambda u, v: Vector((.0, -.55 - 1.15 * u - .62 * v, .70 - .42 * u + v * (.95 - .55 * u))); FN = S.part('rudder', (0, -.6, .7)); a(patch(fin, .02, 1, .0, 1, acc, lambda p: (1, 0, 0), 5, 5, .014, .028, seed=77), 'accent', FN); a(tube([fin(0, v) for v in np.linspace(-.05, 1.03, 7)], [.034, .036, .034, .03, .027, .024, .02], m['wood'], sides=7), '', FN)
for v in (.35, .7): a(tube([fin(0, v), fin(1.0, v)], .013, m['brass'], sides=5), 'trim', FN)
# luggage, mending, small life
S.roll((-.62, .75, .70), (.25, 1, -.04), .85, .125, canvas); c = wing(-2.32, .45); M = facing(c + Vector((0, 0, .012)), normal(lambda u, v: wing(u, v), -2.32, .45, up), (.3, 1, 0)); a(slab((.46, .012, .5), patchy, M, seed=5, cuts=(4, 0, 4), edge=.004, rough=.008))
for k in range(22):                                                                 # big careful stitches round the patch
    t = k / 22 * 4; side_ = int(t); f = t - side_ - .5; x, z = ((f * .46, .25), (.23, -f * .5), (-f * .46, -.25), (-.23, f * .5))[side_]; d = Vector((0, 0, 1)) if side_ in (0, 2) else Vector((1, 0, 0)); q = Vector((x, -.012, z)); a(tube([M @ (q - d * .035), M @ (q + Vector((0, -.012, 0))), M @ (q + d * .035)], .007, m['rope'], sides=4))
S.aerial((.42, .1, .62), ((0, 0, 0), (.05, -.05, .3), (.1, -.2, .62), (.08, -.42, .9)), .016)
S.hatch((.0, .2, -.44), (0, 0, -1), .34, acc, up=(0, 1, 0), window=False); S.ladder((.62, .95, -.28), (1, .2, 0), 1.45, .36, 5)
S.legs([(0, 1.35, .72), (-.95, -.75, (.85, -.8, -.5)), (.95, -.75, (.85, .8, -.5))], (-.18, -.14, -.14), pad=.22, fold=(38, -150)); S.launch()
