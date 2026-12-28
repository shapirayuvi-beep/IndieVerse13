"""Hearth's great tree: ancient, leaning, hollow at the foot, on roots you can walk between; a broken limb, fungus, a lookout somebody built."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(21); SP = []; tips = []; big = []; thin = []
bark = bark('bark', low=3.0)
V = Vector
def grow(p, d, L, r, depth, seed, up=0.25):
    """one limb: it wanders, reaches for light, and splits"""
    n = max(4, int(L / 0.9)); pts, rad = [p.copy()], [r]; d = d.normalized(); rn = random.Random(seed)
    for i in range(n):
        t = (i + 1) / n; d = (d + V((rn.gauss(0, .15), rn.gauss(0, .15), rn.gauss(0, .10) + up * (0.35 - 0.25 * t) * (1 if depth < 2 else 0.6)))).normalized()
        pts.append(pts[-1] + d * L / n); rad.append(max(0.03, r * (1 - 0.72 * t) ** 0.9))
    (big if depth == 0 else thin).append((pts, rad, seed))
    if depth >= 2: tips.append((pts[-1], d.copy())); tips.append((pts[len(pts) // 2 + 1], d.copy())); return
    for j in range(4 if depth == 0 else 3):
        i = max(1, min(n - 1, int(n * (0.38 + 0.6 * j / (3 if depth == 0 else 2))))); side = d.cross(V((0, 0, 1))).normalized() * (1 if (j + seed) % 2 else -1)
        nd = (pts[i + 1] - pts[i]).normalized() * 0.55 + side * rn.uniform(.6, 1.0) + V((0, 0, rn.uniform(-.1, .5)))
        grow(pts[i], nd, L * rn.uniform(.42, .6), rad[i] * 0.62, depth + 1, seed * 5 + j + 1, up)
    tips.append((pts[-1], d.copy()))
trunk = [V((0, 0, -1.0)), V((.05, .02, .8)), V((.2, .1, 2.6)), V((.55, .1, 4.6)), V((.75, -.15, 6.6)), V((.6, -.35, 8.6)), V((.75, -.2, 10.4))]
big.append((trunk, [2.0, 1.72, 1.36, 1.22, 1.16, 1.1, .8], 1))
for i in range(9):                                                                    # roots rise off the ground, dive and come up again
    a = i / 9 * math.tau + R.uniform(-.2, .2); L = R.uniform(3.2, 6.0); c = V((math.cos(a), math.sin(a), 0)); s = V((-c.y, c.x, 0)) * R.uniform(-.9, .9)
    big.append(([c * .7 + V((0, 0, 1.9)), c * 1.5 + V((0, 0, .95)), c * L * .52 + s * .5 + V((0, 0, .38)), c * L * .78 + s + V((0, 0, .02)), c * L + s * 1.6 + V((0, 0, -.6))], [.62, .56, .42, .3, .14], 30 + i))
for i, (z, a, el, L, r) in enumerate([(5.6, 200, .30, 9.0, .66), (6.9, 20, .34, 8.6, .64), (8.0, 105, .45, 8.0, .56), (8.6, 290, .42, 8.4, .56), (9.7, 155, .8, 7.0, .5), (10.0, 340, .75, 7.0, .5), (10.2, 60, 1.3, 6.2, .46), (9.6, 245, 1.1, 6.2, .44)]):
    j = max(k for k in range(len(trunk)) if trunk[k].z <= z); q = trunk[j].lerp(trunk[min(j + 1, 6)], (z - trunk[j].z) / 1.9); a = math.radians(a)
    grow(q, V((math.cos(a), math.sin(a), el)), L, r, 0, 50 + i)
big.append(([V((.6, -.2, 4.4)), V((-.2, -1.7, 5.0)), V((-.5, -2.7, 5.2)), V((-.6, -3.1, 5.25))], [.55, .48, .43, .36], 91))       # a limb lost in a storm long ago
obs = [tube(p, r, bark.m, seed=s, sides=12, spine=SP) for p, r, s in big]
N = lambda P, f, o=0.: np.array([noise.fractal(Vector(q) * f + Vector((o, o, o)), 1.0, 2.0, 4) for q in P])
def shape(co, nr, g, r):
    a = np.stack([g[:, 0] * 1.5, g[:, 1] * 1.5, g[:, 2] * 0.2], 1); ridge = np.abs(N(a, 1.0)); k = np.clip(r, .15, 1.3)
    co = co + nr * ((0.5 - ridge * 2.0) * 0.15 * k + N(a * 3.1, 1.0, 9.) * 0.03 * k + N(co, .5, 5.) * 0.16 * k)[:, None]
    d = np.sqrt(((co[:, 0] + .35) / .62) ** 2 + ((co[:, 2] - 1.15) / 1.15) ** 2) + N(co, 1.4, 3.) * .35        # the hollow, on the side people come from
    return co + np.stack([0 * d, 1.25 * np.clip(1.15 - d, 0, 1) ** .6 * (co[:, 1] < -.3), 0 * d], 1)
high = fuse(obs, 0.075, bark.m, SP, 1, shape)
low = low_from(high, 15000, 'lod0'); lod1 = low_from(high, 11000, 'x')
twigs = [tube(p[::2] + ([p[-1]] if len(p) % 2 == 0 else []), r[::2] + ([r[-1]] if len(r) % 2 == 0 else []), bark.m, seed=s, sides=5) for p, r, s in thin]
tw = join(twigs); print('twigs', tri_count(tw)); th = tw.copy(); th.data = tw.data.copy(); bpy.context.collection.objects.link(th)
high = join([high, th]); low = join([low, tw]); bpy.data.objects.remove(lod1)
unwrap(low, 66, .002, weight=lambda c: 1.9 if c.z < 5.5 and abs(c.x) < 3 and abs(c.y) < 3 else (1.2 if c.z < 9 else .55)); bake(low, 'great_tree', 2048, high, aodist=1.2, reach=.3)
C = V((.6, 0, 11.5)); cards = []; far = []
for i, (p, d) in enumerate(tips):
    rr = R.uniform(1.25, 1.9); tint = R.uniform(.82, 1.12); warm = R.random() < .12
    for j in range(13):
        q = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.15, .8))).normalized(); c = p + V((q.x * rr, q.y * rr, q.z * rr * .62)); out = ((c - C).normalized() * .6 + q * .75 + V((0, 0, .25)))
        inside = min(1, max(0, ((c - C).length - 4) / 6)); lum = tint * (.52 + .3 * inside + .26 * max(-.6, q.z)); col = (lum * (1.16 if warm else 1.0), lum, lum * (.6 if warm else .88))
        card = (c, (q + V((R.gauss(0, .5), R.gauss(0, .5), R.gauss(0, .5)))), V((R.gauss(0, 1), R.gauss(0, 1), 1)), R.uniform(1.7, 2.5), R.randrange(4), out, col); cards.append(card)
        if j % 4 == 0: far.append(card[:3] + (card[3] * 1.75,) + card[4:])
print('tips', len(tips), 'cards', len(cards))
l1 = low_from(low, 5200, 'lod1'); l2 = low_from(low, 1500, 'lod2')
export('great_tree', dict(lod0=low, lod1=l1, lod2=l2, leaf0=leafcards(cards), leaf1=leafcards(cards[::2]), leaf2=leafcards(far)), 'great_tree', size=22, near=26)
review(low, 'great_tree', 'great_tree', dist=.62, views=('front', 'side', 'grey'))
