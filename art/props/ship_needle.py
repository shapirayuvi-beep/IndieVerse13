"""The Comet Needle: a long lamp-post of a ship, planished sheet over hoops, swept wooden fins, a brass ring round the tail. It once met a comet nose first and wears the bandage with pride."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from shipyard import *
S = Yard('ship_needle', 33, hull='#c4bba9', hull2='#a8433a', trim='#8f7b4e', accent='#d9a441', dark='#2c2b33'); m = S.usual(trim='#b18d4a'); S.tags['base_trim'] = '#b18d4a'; R = S.R; a = S.add
hull = coat('hull', S.cols['hull'], worn=.42, under='#7d7a78').m; red = coat('red', S.cols['hull2'], worn=.5).m; acc = coat('acc', S.cols['accent'], worn=.5).m; canvas = cloth('canvas', '#a99a78').m; gauze = cloth('gauze', '#cfc5a8').m; sail = sailcloth('sail', S.cols['hull2'], '#b9574a').m
f = smooth_profile([(-2.75, .40), (-2.3, .54), (-1.4, .68), (-.2, .74), (1.0, .70), (2.0, .54), (2.9, .33), (3.5, .19), (3.75, .15)]); mid = lambda y: (.05 * max(0, y - 2.9) ** 1.5, .10 * max(0, y - 2.7) ** 1.4); hp = turned(f, mid=mid); ax = from_axis(mid)
Y = [-2.7, -2.1, -1.45, -.75, -.05, .65, 1.35, 2.0, 2.6, 3.1]; spots = []
for j in range(len(Y) - 1):
    n = 8 if j < 7 else 6
    for k in range(n):
        a0, a1 = (k - .5) / n * tau, (k + .5) / n * tau; cock = 3 <= j <= 5 and k == 0
        if cock: continue
        stripe = k == 0 and j > 5; r_ = j in (0, 1, 8); mt, sl = (acc, 'accent') if stripe or (k in (2, 6) and j in (2, 3, 4)) else (red, 'hull2') if r_ else (hull, 'hull')
        a(patch(hp, a0 + .012, a1 - .012, Y[j] + .006, Y[j + 1] - .006, mt, ax, 5, 4, R.uniform(-.004, .012), .028, seed=j * 9 + k, rough=.006, bow=.01), sl)
        for q in range(5): t = (q + .5) / 5; y = Y[j] + (Y[j + 1] - Y[j]) * t; spots.append((hp(a0 + .06, y) + normal(hp, a0 + .06, y, ax) * .012, normal(hp, a0 + .06, y, ax)))
        for q in range(4): t = (q + .5) / 4; u = a0 + (a1 - a0) * t; spots.append((hp(u, Y[j] + .04) + normal(hp, u, Y[j] + .04, ax) * .012, normal(hp, u, Y[j] + .04, ax)))
a(rivets(spots, m['brass'], .0145), 'trim'); a(lathe([(f(y) - .05, y) for y in np.linspace(-2.7, 3.0, 14)], m['dark'], at(rx=-90), sides=16))
for y, w in ((-2.1, .07), (-.75, .05), (1.35, .05), (2.6, .05)): a(tube([hp(k / 30 * tau, y) for k in range(31)], w * .8, m['brass'], sides=7, rough=.003), 'trim')
# the nose: a brass spike, bent sideways in the comet, wrapped in gauze and rope
T = lambda y: Vector((mid(y)[0], y, mid(y)[1])); a(tube([T(3.05), T(3.4), T(3.75), T(4.1), T(4.45), T(4.62)], [.30, .215, .15, .10, .05, .02], m['brass'], sides=14, rough=.007), 'trim')
for k in range(5): y = 3.30 + k * .085; a(tube(ring_pts(along((mid(y)[0] * .5 + R.uniform(-.12, .12), 1, .1 + R.uniform(-.12, .12)), o=T(y)), .245 - .022 * k, 18), .046, gauze, seed=k, sides=6, rough=.01, square=.3))
a(tube([T(3.5) + Vector((.2, 0, .1)), T(3.52) + Vector((.3, .05, .02)), T(3.5) + Vector((.33, .03, -.14))], [.04, .035, .02], gauze, sides=5))
# canopy
S.bubble((0, .32, .42), .44, 1.02, .58, low=.18, ribs=(.35, 1.0, 1.57, 2.14, 2.79, 3.9, 5.52), belt=.95); S.seat((0, .0, .38), .74)
# fins: a wooden frame with a red skin, a brass shoe on the tip
def fin(root0, root1, tip0, tip1, part, seed, dirn):
    g = lambda u, v: Vector(root0).lerp(Vector(root1), u).lerp(Vector(tip0).lerp(Vector(tip1), u), v) + Vector(dirn) * .0; n = lambda p: (Vector(root1) - Vector(root0)).cross(Vector(tip0) - Vector(root0)); P_ = S.part(part, Vector(root0).lerp(Vector(root1), .6))
    a(patch(g, .03, .97, .02, .96, sail, n, 5, 7, .016, .032, seed=seed, bow=.03), 'hull2', P_)
    for u in (0, .5, 1): a(tube([g(u, v) for v in np.linspace(-.04, 1.0, 7)], [.042 - .012 * k / 6 for k in range(7)], m['wood'], seed=seed + int(u * 2), sides=7), '', P_)
    for v in (.3, .62, .97): a(tube([g(0, v), g(1, v)], .022, m['brass'], sides=6), 'trim', P_)
    a(tube([g(-.04, 1.0), g(.5, 1.03), g(1.04, 1.0)], [.05, .055, .04], m['brass'], sides=8), 'trim', P_); return g
for s in (-1, 1):
    g = fin((s * .6, -.55, -.05), (s * .52, -1.95, -.05), (s * 2.35, -2.35, -.32), (s * 2.35, -3.05, -.32), 'flapL' if s < 0 else 'flapR', 11 + s, (0, 0, 1)); S.lamp(g(.4, 1.06), (s, -.1, -.1), .07, (1.0, .45, .35) if s < 0 else (.5, 1.0, .6), part='flapL' if s < 0 else 'flapR')
    c = [(s * .45, 2.15, .02), (s * 1.0, 1.72, .05)]; K = lambda u, v: Vector((s * (.45 + .72 * v), 2.32 - .42 * u - .5 * v + .16 * u * v, .02 + .03 * v)); a(patch(K, 0, 1, 0, 1, acc, lambda p: (0, 0, 1), 3, 4, .012, .024, seed=50 + s), 'accent'); a(tube([K(0, 0), K(0, .5), K(0, 1)], .024, m['brass'], sides=6), 'trim')
fin((0, -.9, .62), (0, -2.05, .5), (0, -2.6, 1.95), (0, -3.15, 1.95), 'rudder', 15, (1, 0, 0))
# the ring, held by struts with turnbuckles
RY, RR_ = -2.2, 1.12; a(tube([(sin(q) * RR_, RY, cos(q) * RR_) for q in [k / 44 * tau for k in range(45)]], .052, m['brass'], sides=9, rough=.004), 'trim'); a(tube([(sin(q) * (RR_ + .05), RY - .03, cos(q) * (RR_ + .05)) for q in [k / 44 * tau for k in range(45)]], .022, m['copper'], sides=5))
for k in range(8):
    q = (k + .5) / 8 * tau; a(tube([(sin(q) * .52, RY, cos(q) * .52), (sin(q) * RR_, RY, cos(q) * RR_)], .024, m['dark'], sides=6), 'dark'); a(tube([(sin(q) * r, RY, cos(q) * r) for r in (.76, .8, .88, .92)], [.024, .042, .042, .024], m['brass'], sides=7), 'trim')
# engine
S.nozzle((0, -2.72, 0), r=.44, L=.66)
for k in range(4): q = k / 4 * tau + .4; a(tube([(sin(q) * .5, -2.0, cos(q) * .5), (sin(q) * .62, -2.45, cos(q) * .62), (sin(q) * .34, -2.8, cos(q) * .34)], .04, m['copper'], seed=k, sides=7))
# things tied on: a long map tube under the belly, a roll on the back, pipes, a hatch, portholes, a ladder
a(tube([(-.42, -1.2, -.62), (-.42, .9, -.62)], .15, canvas, sides=14, rough=.008)); a(tube([(-.42, -1.27, -.62), (-.42, -1.15, -.62)], .165, m['leather'], sides=14)); a(tube([(-.42, .85, -.62), (-.42, .98, -.62)], .165, m['leather'], sides=14))
for y in (-.8, .5): a(tube(ring_pts(at(-.42, y, -.62, rx=90), .165, 16), .018, m['leather'], sides=5)); a(tube([(-.42, y, -.46), (-.32, y, -.35)], .03, m['brass'], sides=6), 'trim')
for k, q in enumerate((2.3, 2.5)): a(tube([hp(q, y) + normal(hp, q, y, ax) * .05 for y in (1.6, .7, -.2, -1.1, -1.9)], .028, m['copper'], seed=k, sides=7))
for y in (1.72,): S.porthole(hp(1.35, y) + Vector((.015, 0, 0)), normal(hp, 1.35, y, ax), .13); S.porthole(hp(-1.35, y) - Vector((.015, 0, 0)), normal(hp, -1.35, y, ax), .13)
c = hp(1.57, -.35); S.hatch(c + Vector((.02, 0, 0)), (1, 0, 0), .36, acc); S.ladder((.72, -.35, -.38), (1, 0, 0), 1.35, .36, 5)
S.mend(hp(-1.0, -1.1) + normal(hp, -1.0, -1.1, ax) * .02, normal(hp, -1.0, -1.1, ax), .4, .3); S.roll((0, -1.0, .86), (1, .0, 0), .7, .13, canvas)
S.aerial((.22, 1.55, .62), ((0, 0, 0), (.05, -.05, .3), (.1, -.22, .66), (.06, -.5, .98)), .015); S.dish((-.25, 1.75, .56), (-.2, .6, .8), .17, .2)
S.lamp((0, 2.75, -.36), (0, 1, -.12), .11, stem=(0, 2.5, -.3)); S.legs([(0, 1.7, .62), (-.5, -1.1, (.95, -1, -.35)), (.5, -1.1, (.95, 1, -.35))], (-.52, -.55, -.55), pad=.21, fold=(30, -135)); S.launch()
