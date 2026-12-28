"""The Moon Saucer: two enormous pie tins, beaten round by hand and riveted lip to lip, with sixteen lamps salvaged from a pier. The dent in the rim is a long story."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from shipyard import *
S = Yard('ship_saucer', 44, hull='#898d8b', hull2='#5d4c84', trim='#c09a4c', accent='#54907f', dark='#34383f'); m = S.usual(); R = S.R; a = S.add
hull = coat('hull', S.cols['hull'], worn=.36, under='#c8b48a', rust='#6a5a48', bump=.009, hammer=.9, gloss=.36).m; vio = coat('vio', S.cols['hull2'], worn=.62).m; acc = coat('acc', S.cols['accent'], worn=.5).m; canvas = cloth('canvas', '#b8a47a').m; check = cloth('check', '#a8483e').m
DA = 2.25                                                                           # the dent
def rimr(q): d = (q - DA + pi) % tau - pi; return 3.0 - .26 * math.exp(-(d / .16) ** 2)
def top(q, t): r = t * rimr(q); d = (q - DA + pi) % tau - pi; z = .62 * (1 - (r / 3.0) ** 2.3) + .05 + .10 * math.exp(-(d / .2) ** 2) * t ** 6; return Vector((cos(q) * r, sin(q) * r, z))
def bot(q, t): r = t * rimr(q); return Vector((cos(q) * r, sin(q) * r, -.70 * (1 - (r / 3.0) ** 2.0) - .05 + .02 * sin(q * 8) * t))
up = lambda p: (0, 0, 1); dn = lambda p: (0, 0, -1); spots = []
for ring, (t0, t1, n) in enumerate(((.36, .64, 8), (.64, .90, 16))):
    for k in range(n):
        q0, q1 = (k + ring * .5) / n * tau, (k + 1 + ring * .5) / n * tau; odd = ring == 1 and k in (3, 11)
        a(patch(top, q0 + .008 / t1, q1 - .008 / t1, t0 + .004, t1 - .004, acc if odd else hull, up, 5, 5, R.uniform(-.004, .014), .03, seed=ring * 40 + k, rough=.012, bow=.014), 'accent' if odd else 'hull')
        for z in range(6): t = t0 + (t1 - t0) * (z + .5) / 6; u = q0 + .035 / t; spots.append((top(u, t) + Vector((0, 0, .012)), normal(top, u, t, up)))
        for z in range(8 // (1 + ring) + 1): u = q0 + (q1 - q0) * (z + .5) / (8 // (1 + ring) + 1); spots.append((top(u, t0 + .013) + Vector((0, 0, .012)), normal(top, u, t0 + .013, up)))
for k in range(16):                                                                 # the lip: violet segments, a lamp in every one
    q0, q1 = k / 16 * tau, (k + 1) / 16 * tau; lip = lambda q, v: Vector((cos(q) * (rimr(q) * (.90 + .115 * max(0, sin(v * pi)) ** .7)), sin(q) * (rimr(q) * (.90 + .115 * max(0, sin(v * pi)) ** .7)), (top(q, .9).z + .03) * (1 - v) + (bot(q, .9).z - .03) * v))
    a(patch(lip, q0 + .004, q1 - .004, .0, 1, vio, lambda p: (p[0], p[1], 0), 5, 8, R.uniform(.0, .012), .03, seed=90 + k, rough=.008), 'hull2'); qm = (q0 + q1) / 2; c = lip(qm, .44); d = Vector((cos(qm), sin(qm), .12)); on_ = k != 9
    if on_: S.lamp(c + d * .06, d, .092, WARM if k % 2 else (.75, 1.0, .86))
    else: a(lathe([(.1, -.02), (.11, .03), (.03, .035)], m['wood'], along(d, o=c), sides=10)); a(tube([c + d * .02, c + d * .1 + Vector((0, 0, -.02))], [.05, .045], m['wood'], sides=8))            # one lamp is out: somebody corked it
    a(rivets([(lip(q0 + .02, v) + Vector((cos(q0), sin(q0), 0)) * .012, (cos(q0), sin(q0), .3 - .6 * v)) for v in (.12, .3, .5, .7, .88)], m['brass'], .019), 'trim')
for z, fn, t in ((.03, top, .90), (-.02, bot, .90)): a(tube([fn(k / 64 * tau, t) + Vector((0, 0, z)) for k in range(65)], .034, m['brass'], sides=7, rough=.004), 'trim')
a(tube([top(k / 44 * tau, .64) + Vector((0, 0, .012)) for k in range(45)], .02, m['brass'], sides=6), 'trim'); a(rivets(spots, m['brass'], .018), 'trim')
for ring, (t0, t1, n) in enumerate(((.24, .56, 8), (.56, .9, 12))):
    for k in range(n): a(patch(bot, k / n * tau + .01, (k + 1) / n * tau - .01, t0, t1 - .006, hull if (k + ring) % 5 else vio, dn, 4, 4, R.uniform(0, .012), .03, seed=200 + ring * 20 + k, rough=.01), 'hull' if (k + ring) % 5 else 'hull2')
# the cabin: a padded brass well, a glass dome, a chair, a rug
a(lathe([(1.16, .42), (1.22, .56), (1.14, .70), (1.02, .73), (.99, .60)], vio, sides=40, rough=.006), 'hull2'); a(tube([(cos(k / 40 * tau) * 1.13, sin(k / 40 * tau) * 1.13, .70) for k in range(41)], .035, m['brass'], sides=7), 'trim'); a(lathe([(1.02, .42), (1.0, .46), (.02, .47)], m['wood'], sides=24))
S.bubble((0, 0, .62), 1.0, 1.0, .98, low=.08, ribs=[k / 6 * tau + .26 for k in range(6)], belt=.72); S.seat((0, -.05, .66), .92); a(lathe([(.5, .47), (.5, .49), (.02, .492)], check, at(0, .1, 0), sides=22))
for p in ((.62, -.35, .62), (-.6, -.4, .62)): S.crate(at(*p, rz=20 * p[0]), (.3, .26, .26), 5)
# under the middle: the engine in a cradle, pointing back
M = along((0, -1, 0), o=(0, .32, -.92)); a(lathe([(.10, -.42), (.24, -.36), (.33, -.14), (.35, .2), (.32, .48), (.24, .6)], acc, M, sides=20, rough=.005), 'accent')
for z in (-.12, .2, .47): a(tube(ring_pts(M @ at(z=z), .345, 20), .028, m['brass'], sides=6), 'trim')
for x in (-1, 1):
    for y in (.4, -.1): a(tube([(x * .28, y, -.86), (x * .5, y, -.68)], .045, m['dark'], sides=7), 'dark')
    a(tube([(x * .3, .5, -.95), (x * .62, .7, -.8), (x * .8, .6, -.62)], .04, m['copper'], sides=7))
S.nozzle((0, -.27, -.92), r=.34, L=.5)
# on the deck: a hatch, a rudder like a boat's, a rail, a picnic, a roll, a mended patch, an aerial and a dish
c = top(-1.0, .76); S.hatch(c + Vector((0, 0, .012)), normal(top, -1.0, .76, up), .36, acc, up=(-cos(-1.0), -sin(-1.0), 0)); fr = lambda u, v: Vector((0, -2.15 - .75 * u - .28 * v, .30 - .18 * u + v * (.92 - .30 * u))); RD = S.part('rudder', (0, -2.2, .3)); a(patch(fr, 0, 1, 0, 1, vio, lambda p: (1, 0, 0), 5, 5, .015, .03, seed=70), 'hull2', RD)
a(tube([fr(0, v) for v in (-.08, .5, 1.04)], [.042, .038, .03], m['wood'], sides=7), '', RD); [a(tube([fr(-.03, v), fr(1.0, v)], .02, m['brass'], sides=6), 'trim', RD) for v in (.25, .75)]
for q0, q1 in ((.25, 1.25), (1.9, 2.9)):
    qs = np.linspace(q0, q1, 6); a(tube([top(q, .82) + Vector((0, 0, .3 + .01 * sin(q * 9))) for q in np.linspace(q0, q1, 14)], .02, m['rope'], sides=6))
    for q in qs: a(tube([top(q, .82), top(q, .82) + Vector((0, 0, .32))], [.024, .019], m['brass'], sides=6), 'trim')
b = top(3.7, .58); S.crate(Matrix.Translation(b + Vector((0, 0, .17))) @ at(rz=30, rx=5), (.52, .38, .3), 9); a(slab((.6, .44, .03), check, Matrix.Translation(b + Vector((0, 0, .35))) @ at(rz=30, rx=5), cuts=(5, 4, 0), edge=.008, rough=.02)); S.roll(top(5.75, .56) + Vector((0, 0, .15)), (sin(5.75), -cos(5.75), 0), .8, .15, canvas)
S.mend(top(DA - .28, .77) + Vector((0, 0, .02)), normal(top, DA - .28, .77, up), .5, .34, up=(cos(DA), sin(DA), 0)); S.aerial(top(5.0, .62), ((0, 0, 0), (.02, -.05, .4), (.0, -.2, .85), (-.06, -.5, 1.2)), .02); S.dish(top(4.25, .60), (-.3, .3, .9), .24, .34)
for k, (q, t) in enumerate(((1.3, .4), (1.45, .4))): a(tube([top(q, t_) + Vector((0, 0, .035)) for t_ in (.40, .5, .62, .74, .86)], .03, m['copper'], sides=7, seed=k))
S.ladder((1.9, 1.2, -.38), (.85, .5, 0), 1.45, .42, 5); S.legs([(0, 1.35, .75), (-1.15, -.75, .75), (1.15, -.75, .75)], -.56, pad=.27, fold=(34, -150)); S.launch()
