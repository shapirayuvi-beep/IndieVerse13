"""Hearth's wild plants: three firs (straight, wind-bent with a broken top, a young one), ferns and reeds. Cards from wild_sheet on real wood."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); V = Vector; bk = bark('bark', base='#6b5444', dark='#2a201a', light='#8f7863', scale=13, bump=.016, green=.4).m; made = []
def fir(seed, H, r0, bend, reach, gap, broken=False):
    R = random.Random(seed); axis = lambda z: V((bend * (z / H) ** 2 * H * .35 + .06 * math.sin(z * 1.3 + seed), .05 * math.sin(z * .9 + seed), z)); n = 11; top = H * (.9 if broken else 1)
    obs = [tube([axis(-.4 + (top + .4) * i / n) for i in range(n + 1)], [r0 * (1.35 if i == 0 else 1.12 if i == 1 else 1) * (1 - .93 * i / n) + .012 for i in range(n + 1)], bk, seed=seed, sides=9, rough=.02)]; cards, far = [], []
    for k in range(5): a = k * 1.3 + seed; c = V((math.cos(a), math.sin(a), 0)); obs.append(tube([c * r0 * .4 + V((0, 0, .4)), c * r0 * 1.7 + V((0, 0, .06)), c * r0 * 3.2 + V((0, 0, -.2))], [r0 * .55, r0 * .4, r0 * .15], bk, seed=k, sides=6, rough=.01))
    for k in range(6): a = R.uniform(0, 6.3); z = R.uniform(.12, .24) * H; q = axis(z); d = V((math.cos(a), math.sin(a), -.1)); L = R.uniform(.3, .7) * H / 8; obs.append(tube([q, q + d * L * .6, q + d * L + V((0, 0, -.06))], [.028, .018, .007], bk, seed=k + 50, sides=5))     # dead twigs low down
    z = H * .17; w = 0
    while z < H * .985:
        t = (z - H * .17) / (H * .83); L = (reach * (1 - t) ** .82 + .24) * R.uniform(.88, 1.1); m = 6 if t < .75 else 4; w += 1; q0 = axis(min(z, top)); lift = -.42 + .95 * t
        for j in range(m):
            if R.random() < (.22 if broken else .07): continue
            a = j / m * math.tau + w * 1.05 + R.uniform(-.22, .22); wind = 1 + (.45 * math.cos(a) if broken else 0); l = L * wind * R.uniform(.82, 1.12); out = V((math.cos(a), math.sin(a), 0)); el = lift + R.uniform(-.12, .12)
            u = (out * math.cos(el) + V((0, 0, math.sin(el)))).normalized(); nr = (V((0, 0, 1)) * math.cos(el) - out * math.sin(el)).normalized(); side = out.cross(V((0, 0, 1))); lum = (.66 + .42 * t + R.uniform(-.08, .08)); col = (lum * .97, lum, lum * .93); base = q0 - u * .05; pic = R.randrange(2)
            cards.append((base + u * l / 2, nr + side * R.uniform(-.3, .3), u, l * 1.06, pic, out * .8 + V((0, 0, .75)), col)); cards.append((base + u * l * .5 - V((0, 0, .05 * l)), side + nr * .35, u, l * .92, 1 - pic, out + V((0, 0, .2)), tuple(c * .8 for c in col)))
            if j % 2 == w % 2 or t > .8: far.append((base + u * l / 2, nr, u, l * 1.35, pic, out * .8 + V((0, 0, .75)), col))
        z += gap * (1 - .55 * t) * H / 8
    if not broken:
        for j in range(3): a = j * 1.05; cards.append((axis(H) + V((0, 0, .06)), V((math.cos(a), math.sin(a), 0)), V((0, 0, 1)), .62 * H / 8 + .1, 0, V((math.cos(a), math.sin(a), .6)), (1.1, 1.12, 1.0)))
    return join(obs), dict(leaf0=leafcards(cards), leaf1=leafcards(cards[::2]), leaf2=leafcards(far))
for nm, args in (('hearth_pine', (3, 8.6, .24, .05, 1.95, .50)), ('hearth_pine_b', (8, 6.6, .23, .55, 1.6, .55, True)), ('hearth_pine_c', (14, 4.2, .11, -.1, 1.25, .62))): o, lv = fir(*args); made.append((nm, o, lv, dict(size=7 if nm != 'hearth_pine_c' else 4, sheet='wild_sheet')))
for i, (n, L, sd) in enumerate(((11, .95, 1), (8, .7, 2))):                 # ferns: a ring of arching fronds in two parts, on a scaly crown
    R = random.Random(sd); cards = []
    for k in range(n):
        a = k / n * math.tau + R.uniform(-.2, .2); out = V((math.cos(a), math.sin(a), 0)); l = L * R.uniform(.75, 1.1); el = R.uniform(.62, 1.0); u = out * math.cos(el) + V((0, 0, math.sin(el))); nr = V((0, 0, 1)) * math.cos(el) - out * math.sin(el); g = R.uniform(.62, .84)
        cards.append((u * l * .5, nr, u, l, 2, nr + out * .4, (g, g, g * .85)))
        if k % 3 == 0: el = 1.25; u = out * math.cos(el) + V((0, 0, math.sin(el))); cards.append((u * l * .4, V((0, 0, 1)) * math.cos(el) - out * math.sin(el), u, l * .8, 2, V((0, 0, 1)) + out * .5, (g * 1.1, g * 1.1, g * .8)))
    o = lathe([(.05, -.12), (.075, .0), (.05, .07), (.015, .1)], bk, seed=sd, sides=8, rough=.012); c = leafcards(cards); made.append((('hearth_fern', 'hearth_fern_b')[i], o, dict(leaf0=c, leaf1=c, leaf2=leafcards(cards[::2])), dict(size=1.4, sheet='wild_sheet')))
R = random.Random(6); cards = []
for k in range(9): a = R.uniform(0, 6.3); q = V((R.gauss(0, .3), R.gauss(0, .3), 0)); l = R.uniform(1.0, 1.5); g = R.uniform(.85, 1.1); d = V((math.cos(a), math.sin(a), 0)); cards.append((q + V((0, 0, l / 2 - .08)), d, V((R.gauss(0, .1), R.gauss(0, .1), 1)), l, 3, V((d.x * .4, d.y * .4, .8)), (g, g, g * .9)))
c = leafcards(cards); made.append(('hearth_reeds', slab((.5, .4, .1), bk, at(0, 0, -.04), seed=4, cuts=(2, 2, 0), edge=.03, rough=.02), dict(leaf0=c, leaf1=c, leaf2=leafcards(cards[::2])), dict(size=1.8, sheet='wild_sheet')))
family(made, 'hearth_wild', 1024, lods=(.4, .15), reviews=False)
