"""The valley behind the Explorer's Lodge: cliffs that close it in, the wall the river falls from, timber bridges, broken arches and columns of an old stone town, plinths for the relics."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from rooms import *
reset(); made = []; R = random.Random(31)
cliff = rock('vcliff', '#8f8778', '#544d46', '#c2b8a2', moss='#55673a', moss2='#7f8f4a', bump=.05, scale=.45, bands=('#7a6a58', .42), lichen='#b9b48e').m; old = stone('vruin', '#aa9f8a', '#6a6154', '#d0c6b0', bump=.02).m; oak = wood('voak', '#8a6a4a', '#4a3626', '#b48f68', bump=.007).m; oak2 = wood('voak2', '#74583e', '#3c2c20', '#9c7a58', bump=.007).m; rope = pal.rope; fe = pal.iron
def crag(W, H, D, seed, nm, notch=None, tris=5200):
    """a wall of rock W wide and H high that leans back in ledges; its foot reaches down to -3; the front is about y 0"""
    q = np.random.default_rng(seed); but = [(q.uniform(-.45, .45) * W, q.uniform(1.6, 3.2), q.uniform(.55, 1.0) * H, q.uniform(-.8, 1.0)) for _ in range(5)]
    def f(P):
        x, y, z = P.T; u = np.clip(z / H, 0, 1); led = np.floor(z / 2.6 + .5 * fb(P * (.2, .2, .1), 1, 2, seed)); lean = .55 * led * .62 + .9 * u ** 2; top = H * (.82 + .16 * fb(P * (1, 1, 0), .22, 3, seed + 4) - .30 * (np.abs(x) / (W * .5)) ** 6)
        d = np.maximum(lean - y + .9 * fb(P * (1, 1, .35), .32, 4, seed + 1), np.maximum(z - top, np.maximum(np.abs(x) - W * .5 - .7 * fb(P, .3, 3, seed), np.maximum(y - D - 1.2, -3 - z))))
        for bx, r, bh, by in but: w = np.clip(1.15 - z / bh, 0, 1) ** .5; d = add(d, np.maximum(np.maximum(np.abs(x - bx + (y - by) * .4) * .95, np.abs(y - by - 1.0 - lean * .7 + (x - bx) * .3)) - r * w + .30 * fb(P * (1, 1, .3), .6, 3, seed + 2), z - bh), .15)
        if notch: d = cut(d, np.maximum(np.abs(x) - notch * (.8 + .25 * u) - .3 * fb(P * (1, 1, .3), .7, 2, 9), np.maximum(-(z - H * .02), y - 1.7 - .8 * u)), .5); d = cut(d, np.maximum(np.abs(x) - notch * .72, H * .80 - z), .4)
        return d * .8
    c = Clay(f, (-W * .5 - 2.2, -3.6, -3.2), (W * .5 + 2.2, D + 1.8, H + 1.5), .17); V = c.V.copy(); c.chip(1.9, 1.0, .6, seed, flat=(1, 1, .7), smooth=9); c.chip(.8, .8, .35, seed + 1, flat=(1, 1, 1.5), smooth=4); lay = V[:, 2] + .5 * fb(V * (.2, .2, .1), 1, 2, seed); q_ = np.abs((lay / 1.25) % 1 - .5) * 2; c.push(-.22 * np.clip((q_ - .86) / .14, 0, 1) + fb(V, 1.8, 3, 6) * .03, None); sh = c.shade(20); N = c.nrm()
    o = c.done(cliff, seed, moss=np.clip((N[:, 2] - .42) * 2.4 + .5 * fb(V, .5, 3, 3), 0, 1.1), deep=np.clip(sh * 3.0, -1, 1)); reduce(o, tris); made.append((nm, o, {}, dict(size=W)))
crag(13, 13, 5, 3, 'vale_cliff_a'); crag(12, 9, 5, 7, 'vale_cliff_b'); crag(24, 17, 5, 11, 'vale_fall', notch=4.6, tris=9000)
def brick_(w, d, h, M, sd): return slab((w, d, h), old, M @ at(0, 0, h / 2), sd, (2, 1, 1), .05, .016, chips=.05)
def arch_(i):                                                                    # opening 2.7 wide; one side has lost its top
    P = []; q = random.Random(40 + i)
    for s in (-1, 1):
        z = -.4; k = 0; tall = 3.0
        while z < tall: h = q.uniform(.42, .6); P.append(brick_(1.1 + (.24 if k == 0 else 0), 1.05 + (.2 if k == 0 else 0), h, at(s * 1.9 + q.uniform(-.03, .03), 0, z, rz=q.uniform(-2, 2)), k + i * 20 + s)); z += h - .01; k += 1
        P.append(slab((1.36, 1.26, .24), old, at(s * 1.88, 0, z + .1), 9 + s, (2, 1, 0), .05, .012, chips=.04))
    n = 9; r = 1.75
    for k in range(n if i == 0 else 6): a = pi * (k + .5) / n; P.append(slab((.66, .98, .58), old, at(cos(a) * r, 0, z + .16 + sin(a) * r, ry=90 - math.degrees(a) + 90), 60 + k, (1, 1, 1), .05, .014, chips=.05))
    if i == 0: P += [brick_(1.2, .95, .5, at(-1.1 + 1.15 * k, 0, z + 2.1 + (0, .06, -.02)[k], rz=q.uniform(-3, 3)), 80 + k) for k in range(3)]
    P += [brick_(q.uniform(.5, .9), q.uniform(.4, .7), q.uniform(.35, .5), at(q.uniform(-2.8, 2.8), q.choice((-1.3, 1.2)), -.25, rx=q.uniform(-14, 14), rz=q.uniform(0, 180)), 90 + k) for k in range(5)]
    return join(P)
for i in range(2): made.append(('vale_arch' + ('', '_b')[i], arch_(i), {}, dict(size=6)))
for i, h in enumerate((3.6, 1.7)):
    P = [slab((1.2, 1.2, .3), old, at(0, 0, 0), 1 + i, (1, 1, 0), .05, .012, chips=.05)] + [lathe([(.44, 0), (.44, .03), (.46, .06), (.42, .12), (.41, .8), (.42, .86), (.42, .9)] if k == 0 else [(.42, 0), (.41, .04), (.40, .82), (.41, .88)], old, at(.015 * k, 0, .15 + .88 * k, rx=1.2 * k), 3 + k, 18, .02) for k in range(int(h / .88))]
    P += [slab((1.05, 1.05, .28), old, at(.05, 0, .2 + .88 * int(h / .88), rx=3), 8, (1, 1, 0), .05, .012, chips=.05)] if i == 0 else [lathe([(.4, 0), (.4, .8)], old, at(1.2, .3, .28, ry=90, rz=30), 9, 18, .02), slab((.8, .8, .1), old, at(1.98, .72, .34, ry=80, rz=30), 10, (0, 0, 0), .04)]
    made.append(('vale_column' + ('', '_b')[i], join(P), {}, dict(size=3)))
P = [slab((1.05, 1.05, .2), old, at(0, 0, -.3), 1, (1, 1, 0), .04, .01, chips=.04), slab((.82, .82, .5), old, at(0, 0, -.02), 2, (1, 1, 1), .05, .01, chips=.04), slab((1.0, 1.0, .16), old, at(0, 0, .28), 3, (1, 1, 0), .04, .01, chips=.03), ring(.3, .02, pal.brass, at(0, 0, .365), n=26)]; made.append(('vale_plinth', join(P), {}, dict(size=2)))
# a bridge of 9 m by 2.4, its boards at z .07
P = [bar(.42, 2.4, .08, (oak, oak2)[k % 2], -4.4 + .44 * k, R.uniform(-.03, .03), -.01, k, .015, at(0, 0, 0), rough=.008, chips=.015) for k in range(21)] + [tube([(-4.7, s * .85, -.35), (0, s * .85, -.12), (4.7, s * .85, -.35)], .16, oak2, None, 5, 9, .015) for s in (-1, 1)]
P += [tube([(x, s * 1.22, -1.9), (x, s * 1.2, 1.15)], .085, oak2, None, int(x * 3) + 20, 8, .01) for x in (-4.2, -1.4, 1.4, 4.2) for s in (-1, 1)] + [tube([(-4.4, s * 1.22, 1.0), (0, s * 1.24, 1.04), (4.4, s * 1.22, 1.0)], .055, oak, None, 7, 8, .008) for s in (-1, 1)] + [tube([(a, s * 1.22, .55 - .0), ((a + b) / 2, s * 1.24, .42), (b, s * 1.22, .55)], .025, rope, sides=5) for s in (-1, 1) for a, b in ((-4.2, -1.4), (-1.4, 1.4), (1.4, 4.2))] + [ring(.1, .025, rope, at(x, s * 1.21, z + .045 * k), n=12, sides=5) for x in (-4.2, -1.4, 1.4, 4.2) for s in (-1, 1) for z in (.94,) for k in range(3)] + [tube([(x, -1.2, -1.0), (x, 1.2, -.3)], .05, oak2, sides=6) for x in (-1.4, 1.4)]
made.append(('vale_bridge', join(P), {}, dict(size=9)))
done(made, 'hall_vale', gap=40, lods=(.45, .16))
