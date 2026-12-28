"""The rock belt at the edge of the system: five broken rocks with craters and old ice in the cracks, the ribs of a lost ship, a lamp buoy somebody still lights,
and a small rock with a door in it."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from inside import glows
reset(); R = random.Random(12); made, high = [], []
st = rock('beltrock', '#6f6963', '#38343a', '#a39a8e', moss='#a9c4d0', moss2='#dcebee', bump=.03, scale=.9, lichen='#8a7f78')                      # what is moss elsewhere is ice here
def add_(nm, o, h, parts=None, **tags): made.append((nm, o, parts or {}, tags)); high.append(h)


def pits(rng, n, size, big):
    """places and sizes of craters on a rock of half size `size`: few large, many small"""
    D = rng.normal(size=(n, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; r = big * (np.arange(n) + 1.0) ** -.55; return D * size, r


def stone_(seed, size, planes, craters, big, notch=None, ice=.5, step=.03):
    rng = np.random.default_rng(seed); size = np.array(size); PN = rng.normal(size=(planes, 3)); PN /= np.linalg.norm(PN, axis=1)[:, None]; H = rng.uniform(.62, .9, planes) * np.linalg.norm(PN * size, axis=1)
    def f(P):
        d = ell(P, (0, 0, 0), size)
        for n, h in zip(PN, H): d = cut(d, -(P @ n - h), .05)                                                                             # broken faces
        d = d + fb(P, .9 / size.max(), 3, seed) * .13 * size.max()
        if notch is not None: d = cut(d, box(P @ turned(.5 * seed, .3), *notch, .08), .06)
        return d
    c = Clay(f, tuple(-size * 1.45), tuple(size * 1.45), step * (2 if FAST else 1)); V = c.V.copy(); m = float(size.max()); C, r = pits(rng, craters, size, big); bowl = np.zeros(len(V)); rim = np.zeros(len(V))
    tree = BVHTree.FromPolygons([Vector(v) for v in V], [q[:] for q in c.T.tolist()] + [q[:] for q in c.Q.tolist()])
    for q, k in zip(C, r):
        q = np.array(tree.find_nearest(Vector(q))[0]); t = np.linalg.norm(V - q, axis=1) / k * (1 + .12 * np.sin(V[:, 0] * 9 / m + V[:, 1] * 7 / m)); bowl += -.62 * k * np.clip(1 - t * t, 0, 1); rim += .13 * k * np.exp(-((t - 1.06) / .17) ** 2)
    c.chip(.42 * m, .8, .06 * m, seed, smooth=2); c.push(bowl + rim); c.push(fb(V, 2.2 / m, 4, seed + 3) * .035 * m - np.abs(fb(V, 4.2 / m, 3, seed + 5)) * .03 * m); k = np.abs(fb(V, .8 / m, 4, seed + 9)); crack = np.exp(-(k / .03) ** 2) * np.clip(fb(V, .7 / m, 2, seed + 11) * 3 + .4, 0, 1); c.push(-crack * .05 * m)
    sh = c.shade(20); frost = ice * np.clip(crack * 1.2 + np.clip(sh * 14 / m, 0, .7) + np.clip(fb(V, .7 / m, 3, seed + 21) * 1.8 - .25, 0, 1), 0, 1); return c.done(st.m, seed, moss=frost, deep=np.clip(sh * 12 / m, -1, 1) * (1 - frost))
def turned(a, b=0.0): return np.array(Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(b, 3, 'X'))


for nm, seed, size, pl, cr, big, notch, ice, tris in (('belt_a', 1, (1.15, .9, .8), 9, 16, .42, None, .45, 1700), ('belt_b', 2, (1.5, .7, .62), 11, 12, .34, None, .15, 1500), ('belt_c', 3, (.95, .95, .85), 7, 22, .5, ((.75, .3, .2), (.6, .5, .5)), .95, 1700),
        ('belt_d', 4, (1.05, .8, 1.1), 14, 9, .3, ((-.6, 0, .6), (.4, 1.2, .3)), .3, 1500), ('belt_e', 5, (1.3, 1.0, .5), 8, 14, .38, None, .7, 1400)):
    hi = stone_(seed, size, pl, cr, big, notch, ice, .03 if nm != 'belt_c' else .028); add_(nm, low_from(hi, 500 if FAST else tris, nm), hi, size=1.6); tick(nm)

# ---------------------------------------------------------------- the lost ship: a keel, ribs, torn planks and an engine bell that still looks back
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
tim = wood('wreckwood', '#6b5648', '#2b211d', '#97816a', bump=.01).m; fe = iron('wreckiron', '#3a3a40', '#8d8c8a', '#7d4a2c').m; br = iron('wreckbrass', '#7d6236', '#caa766', '#4c6a5e').m; W = []
keel = [(0, -4.6, .5), (0, -2.6, -.55), (0, 0, -.85), (0, 2.4, -.6), (.1, 4.0, .5), (.2, 4.7, 1.7)]; W.append(tube(keel, [.16, .2, .22, .2, .16, .1], tim, seed=1, sides=8, rough=.03))
for i, y in enumerate((-3.6, -2.5, -1.4, -.3, .8, 1.9, 3.0)):
    w = 1.9 * math.sqrt(max(.1, 1 - (y / 4.9) ** 2)); zk = -.85 + .055 * y * y
    for s in (-1, 1):
        top = R.uniform(.55, 1.0) if (i, s) not in ((2, 1), (3, 1), (5, -1)) else R.uniform(.25, .4); n = 7; pts = [(s * w * math.sin(a) * 1.0, y + R.uniform(-.04, .04), zk + (1 - math.cos(a)) * 1.35) for a in [top * 2.5 * k / (n - 1) for k in range(n)]]
        W.append(tube(pts, [.13 - .008 * k for k in range(n)], tim, seed=10 + i * 2 + s, sides=6, rough=.02))
for k in range(17):                                                                         # planks that are left, some hanging loose
    y = R.uniform(-3.2, 2.2); s = -1 if k % 3 else 1; a = R.uniform(.35, 1.75); w = 1.98 * math.sqrt(max(.1, 1 - (y / 4.9) ** 2)); L = R.uniform(1.2, 2.6); loose = k in (4, 9, 13)
    M = at(s * w * math.sin(a), y, -.85 + .055 * y * y + (1 - math.cos(a)) * 1.38, rx=R.uniform(-3, 3) + 25 * loose, ry=-s * math.degrees(a) + 14 * loose, rz=R.uniform(-3, 3) + 12 * loose); W.append(slab((.34, L, .06), tim, M, seed=50 + k, cuts=(1, 5, 0), edge=.02, rough=.012, bend=.04, chips=.09, grain='y'))
W.append(lathe([(.30, 0), (.42, .12), (.50, .5), (.78, 1.15), (.80, 1.2), (.72, 1.16), (.44, .5), (.34, .14)], br, at(0, -4.2, .55, rx=94), seed=3, sides=20, rough=.012)); W.append(lathe([(.30, 0), (.36, .1), (.36, .8), (.22, .95)], fe, at(0, -3.4, .5, rx=88), sides=14, rough=.01))
for k in range(3): W.append(tube([(R.uniform(-.3, .3), -3.2, .4), (R.uniform(-.8, .8), -2.2, R.uniform(0, .8)), (R.uniform(-1.2, 1.2), -1.2, R.uniform(-.2, 1.2))], [.045, .04, .03], fe, seed=90 + k, sides=6, rough=.01))
W.append(tube([(0, .6, -.7), (.15, .7, 1.4), (.55, .9, 3.1)], [.14, .12, .10], tim, seed=95, sides=8, rough=.02))
w = join(W); add_('belt_wreck', w, dup(w), size=6); tick('wreck')

# ---------------------------------------------------------------- the buoy: a brass cage round a lamp, three feet of iron, a bell
B = [lathe([(0, -.62), (.16, -.6), (.42, -.42), (.52, -.12), (.46, .04), (.2, .1), (0, .1)], br, seed=4, sides=18, rough=.008), lathe([(0, 1.12), (.05, 1.1), (.1, 1.0), (.36, .86), (.38, .82), (.1, .84), (0, .84)], br, seed=5, sides=16, rough=.006), tube([(0, 0, 1.1), (0, 0, 1.75)], [.03, .015], fe, sides=6)]
for k in range(6): a = k * math.pi / 3; B.append(tube([(math.cos(a) * .3, math.sin(a) * .3, .06), (math.cos(a) * .37, math.sin(a) * .37, .45), (math.cos(a) * .3, math.sin(a) * .3, .86)], .022, fe, seed=k, sides=5))
for k in range(3): a = k * 2.094 + .4; B.append(tube([(math.cos(a) * .4, math.sin(a) * .4, -.3), (math.cos(a) * .95, math.sin(a) * .95, -.7), (math.cos(a) * 1.05, math.sin(a) * 1.05, -1.25)], [.05, .04, .03], fe, seed=20 + k, sides=6, rough=.006)); B.append(ball((.09, .09, .09), br, at(math.cos(a) * 1.05, math.sin(a) * 1.05, -1.28), seg=10))
g = ball((.21, .21, .27), bpy.data.materials.new('plain'), at(0, 0, .45), seg=14); b = join(B); add_('belt_buoy', b, dup(b), dict(glow=glows([(g, '#ffb45a', '#ffe6ae')])), size=3.6, lamps='0 0 .45')

# ---------------------------------------------------------------- the secret: a rock somebody lives in, a round door, a window with light, a chimney
size = np.array([1.75, 1.5, 1.6])
def home(P):
    d = ell(P, (0, 0, 0), size) + fb(P, .55, 3, 40) * .2; d = add(d, ell(P, (.9, .5, -1.0), (1.0, .9, .9)), .3); d = cut(d, P[:, 1] + 1.18, .12)
    return cut(d, np.maximum(np.hypot(P[:, 0] + .25, P[:, 2] + .1) - .52, np.abs(P[:, 1] + 1.2) - .2), .05)
c = Clay(home, (-2.6, -2.2, -2.6), (2.6, 2.4, 2.4), .08 if FAST else .042); V = c.V.copy(); c.chip(.8, .9 * np.clip((V[:, 1] + 1.0) * 3, 0, 1), .15, 7, smooth=2); c.push((fb(V, 1.4, 4, 5) * .09 - np.abs(fb(V, 2.6, 3, 2)) * .04) * np.clip((V[:, 1] + 1.15) * 5, .1, 1)); sh = c.shade(20)
hi = c.done(st.m, 9, moss=.5 * np.clip(fb(V, .6, 3, 8) * 2, 0, 1) * np.clip((V[:, 1] + .9) * 2, 0, 1), deep=np.clip(sh * 9, -1, 1)); lo = low_from(hi, 700 if FAST else 2200, 'homerock'); H = []
door = wood('beltdoor', '#4f8a80', '#274a47', '#8fc0ae', bump=.006).m
for i in range(5): x = -.25 + (i - 2) * .19; h = math.sqrt(max(.01, .5 ** 2 - (x + .25) ** 2)) * 2; H.append(slab((.18, .06, h), door, at(x, -1.06, -.1), seed=60 + i, cuts=(0, 0, 3), edge=.012, rough=.004, grain='z'))
H.append(tube([(-.25 + math.cos(a) * .55, -1.17, -.1 + math.sin(a) * .55) for a in [k / 20 * math.tau for k in range(21)]], .06, tim, seed=70, sides=7, rough=.008)); H.append(ball((.05, .04, .05), br, at(.05, -1.13, -.1), seg=10))
H.append(tube([(.72 + math.cos(a) * .24, -1.19, .42 + math.sin(a) * .24) for a in [k / 14 * math.tau for k in range(15)]], .045, br, seed=71, sides=6)); H += [slab((.46, .025, .025), br, at(.72, -1.2, .42)), slab((.025, .025, .46), br, at(.72, -1.2, .42))]
H.append(tube([(.5, .5, .7), (.52, .5, 1.95), (.55, .48, 2.25)], [.14, .12, .13], fe, seed=72, sides=9, rough=.008)); H.append(lathe([(.02, .2), (.24, .02), (.26, 0), (.2, 0)], fe, at(.55, .48, 2.32), sides=10)); H.append(slab((1.2, .5, .07), tim, at(-.25, -1.4, -.72), seed=73, cuts=(3, 1, 0), edge=.02, rough=.01, chips=.06, grain='x'))
pane = slab((.44, .02, .44), bpy.data.materials['plain'], at(.72, -1.17, .42)); H = join(H); add_('belt_home', join([lo, dup(H)]), join([hi, H]), dict(glow=glows([(pane, '#ffab4a', '#ffdf9a')])), size=3.2, lamps='.72 -1.5 .42'); tick('home')
if os.environ.get('ART_LOOK'):
    [h.data.transform(Matrix.Translation(((i % 4) * 5.5 - (7 if i == 5 else 0) * 0, 0, -(i // 4) * 5.5)) ) for i, h in enumerate(high)]; look(join(high), 'belt_things', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'belt_things', 2048, aodist=.6, high=high, reach=.09, reviews=False, lods=(.3, .06), weight=lambda c: 1.0)
