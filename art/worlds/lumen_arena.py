"""The Game Match arena on Lumen: an old instrument for measuring the sky, let into the ground: three shallow worn steps of slate with a star map in brass, a drum in the middle
with a mast that carries the picture, two thin stands for the pointers. Also the same floor on a floating rock for the game itself (match_stage), a low post with a crystal, and
the catalog machine: slate and brass, with little drawers, room for the lit wall of pictures, and a turntable in front."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from crystal import *
from inside import glows
reset(); RAD = 30.0; R = random.Random(12); made, high = [], []; plainm = bpy.data.materials.new('plain'); cm = crystalpaint().m; am = crystalpaint('amethyst', '#40255e', '#7a4aa0', '#d8a8dc').m; sl = slate().m
br = iron('brass', '#a07a38', '#f0d48c', '#4f7d70', rusty=.18, metal=.8, bump=.003).m; dk = iron('gunmetal', '#34333f', '#7c7c94', '#5b4038', rusty=.25, metal=.7, bump=.002).m; oak = wood('drawer', '#5d4a54', '#2b2230', '#8c7680', bump=.004).m; lett = flat('letters', '#f0d890', .5).m
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def add_(nm, o, h, G, **tags): made.append((nm, o, dict(glow=glows(G)) if G else {}, tags)); high.append(h)


def starmap(x, y, s):
    """brass lines of an old star map: rings with marks, a tilted ring for the planets, and figures drawn between stars"""
    r = np.hypot(x, y) / s; a = np.arctan2(y, x); ink = np.zeros(len(r)); ring = lambda q, w: np.abs(r - q) < w / s; ink = np.where(ring(1.62, .022) | ring(2.27, .035) | ring(2.50, .035) | ring(3.12, .022) | ring(3.42, .030) | ring(3.80, .022), 1, ink); k = np.abs((a / math.tau * 72 + .5) % 1 - .5) * math.tau / 72 * r * s; ink = np.where((r > 3.42) & (r < 3.56) & (k < .012), 1, ink); k = np.abs((a / math.tau * 12 + .5) % 1 - .5) * math.tau / 12 * r * s; ink = np.where((r > 3.42) & (r < 3.80) & (k < .017), 1, ink); e = np.hypot(x / s - .35, y / s) ; ink = np.where((np.abs(e - 2.05) < .012) & (r < 3.12) & (r > 1.62), 1, ink)
    rn = np.random.default_rng(3); st_ = [(rn.uniform(1.72, 3.05), rn.uniform(0, math.tau)) for _ in range(30)]; S_ = [np.array([math.cos(t) * q, math.sin(t) * q]) for q, t in st_ if abs(q - 2.38) > .15]; X, Y = x / s, y / s
    for i, p in enumerate(S_):
        q = np.hypot(X - p[0], Y - p[1]); b = np.arctan2(Y - p[1], X - p[0]); ink = np.where(q < (.075 if i % 3 == 0 else .05) * (.42 + .58 * np.abs(np.cos(b * 2)) ** 3), 1, ink); near = sorted(S_, key=lambda o: np.hypot(*(o - p)))[1:2 + (i % 3 == 0)]
        for o in near: d = o - p; L = np.hypot(*d); t = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / L ** 2, .16, .84); ink = np.where((L < 1.3) & (np.hypot(X - p[0] - t * d[0], Y - p[1] - t * d[1]) < .011), 1, ink)
    return ink


def floor_(s, curve, hs, drum, extra, lo, hi, step, seed):
    def f(P):
        x, y, z = P.T; r = np.hypot(x, y) / s; g = (SINK - (x * x + y * y) / (2 * RAD)) if curve else 0 * x; h = z - g; top = np.where(r < 2.39, hs[0], np.where(r < 3.26, hs[1], hs[2])); a = np.arctan2(y, x); d = 9.0 + 0 * x
        for r0, r1, t in ((0, 2.38, hs[0]), (2.39, 3.25, hs[1]), (3.27, 4.0, hs[2])): d = np.minimum(d, np.maximum(np.maximum((r - r1 + .012 * fb(P, 2, 2, 4)) * s, (r0 - r) * s), h - t + .022 * np.exp(-((r1 - r) * s / .05) ** 2)))
        n = np.where(r < 2.39, 12, np.where(r < 3.26, 18, 24)); k = np.abs((a / math.tau * n + .25) % 1 - .5); d = np.maximum(d, -np.maximum((.5 - k) * math.tau / n * r * s - .012, top - .035 - h)); d = np.maximum(d, -h - .55); return extra(P, d) if extra else d
    c = Clay(f, lo, hi, step * (1.7 if FAST else 1)); V = c.V.copy(); N0 = c.nrm(); flat_ = (N0[:, 2] > .93) & (np.hypot(V[:, 0], V[:, 1]) < 4.0 * s); ink = starmap(V[:, 0], V[:, 1], s) * flat_ * (fb(V, 1.2, 3, 7) < .52); c.push(-c.soften(ink * 1.0, 1) * .010 + fb(V, 1.6, 4, 5) * .010 - np.abs(fb(V, 1.1, 3, 2)) * .012); sh = c.shade(12); N = c.nrm(); return c.done(sl, seed, ink=ink, deep=np.clip(sh * 16, -1, 1), moss=np.clip((-.12 - V[:, 2] + (SINK - (V[:, 0] ** 2 + V[:, 1] ** 2) / 60 if curve else -9)) * 2, 0, .5))


def drumpieces(z0, k=1.0):
    P = [lathe([(.02, z0 - .4), (1.45 * k, z0 - .4), (1.45 * k, z0 + .14), (1.34 * k, z0 + .20), (1.20 * k, z0 + .24), (1.16 * k, z0 + .70 * k), (1.30 * k, z0 + .80 * k), (1.30 * k, z0 + .93 * k), (1.26 * k, z0 + .95 * k), (.02, z0 + .95 * k)], sl, sides=36, rough=.006)]
    P += [tube([(math.cos(a) * r * k, math.sin(a) * r * k, z) for a in np.linspace(0, math.tau, 41)], w, br, sides=6) for r, z, w in ((1.36, z0 + .19, .030), (1.315, z0 + .865 * k, .034), (1.04, z0 + .955 * k, .022), (.80, z0 + .955 * k, .016))]
    P += [slab((.30 * k, .05, .40 * k), (br, dk)[i % 2], at(math.sin(a) * 1.185 * k, -math.cos(a) * 1.185 * k, z0 + .47 * k, rz=math.degrees(a)), seed=i, cuts=(1, 0, 1), edge=.012, rough=.003) for i, a in enumerate([j / 16 * math.tau for j in range(16)])] + [slab((.02, .16, .012), br, at(math.sin(a) * .92 * k, -math.cos(a) * .92 * k, z0 + .955 * k, rz=math.degrees(a)), cuts=(0, 0, 0), edge=.003) for a in [j / 24 * math.tau for j in range(24)]]; return P


P = drumpieces(SINK); G = [(lathe([(.02, SINK + .957), (.50, SINK + .958), (.70, SINK + .957)], plainm, sides=26), '#d8a850', '#ffe9b0')]; M0 = (.72, .62)
P += [tube([(M0[0], M0[1], SINK + .9), (M0[0] + .05, M0[1] + .05, 2.1), (M0[0], M0[1], 3.05)], [.085, .07, .06], br, sides=10, rough=.002), lathe([(.02, 0), (.17, 0), (.17, .07), (.10, .12), (.09, .3)], dk, at(M0[0], M0[1], SINK + .94), sides=18), lathe([(.02, -.12), (.12, -.12), (.15, -.05), (.15, .05), (.12, .12), (.02, .12)], dk, at(M0[0], M0[1], 3.05, rx=90), sides=16), tube([(M0[0], M0[1] - .02, 3.05), (M0[0], .46, 3.05)], .055, br, sides=9)] + [tube([(M0[0] + math.cos(t) * 1.0, M0[1] + .12, 3.05 + math.sin(t) * 1.0) for t in np.linspace(-.9 + s * math.pi * .5 + .9 - .75, s * math.pi * .5 + .75, 12)], .035, br, sides=6) for s in (0, 1, 2, 3)] + [tube([(M0[0], M0[1] + .12, 3.05), (M0[0] + math.cos(t) * 1.0, M0[1] + .12, 3.05 + math.sin(t) * 1.0)], .025, br, sides=5) for t in (.3, 1.9, 3.5, 5.0)]
for x in (-2.6, 2.85): z = ground(x, .32, RAD) + .10; P += [lathe([(.02, 0), (.20, 0), (.20, .05), (.08, .12), (.05, .3)], br, at(x, .34, z), sides=16), tube([(x, .34, z), (x, .34, 1.8), (x, .28, 2.55)], [.05, .04, .035], dk, sides=8)]
h = floor_(1.0, True, (.05, .15, .26), None, None, (-4.3, -4.3, -.9), (4.3, 4.3, .8), .032, 1); add_('match_arena', join([low_from(h, 3000, 'ar')] + [dup(q) for q in P]), join([h] + P), G, size=8, near=22); tick('arena')

S = 1.75
def under(P, d):
    x, y, z = P.T; r = np.hypot(x, y); d = np.minimum(d, np.maximum(np.maximum(r - 8.9 - .10 * fb(P, .8, 2, 3), 7.02 - r), np.maximum(z - .50, -z - .6))); lay = np.sin((z + .5 * fb(P * (.3, .3, .2), 1, 2, 4)) * 6.0) * .16; q = np.clip((-z - .3) / 9.0, 0, 1); return np.minimum(d, np.maximum((r - 8.7 * (1 - q) ** .62 - lay + .9 * fb(P, .28, 3, 9)) * .75, np.maximum(z + .30, -z - 9)))
h = floor_(S, False, (.065, .195, .338), None, under, (-9.4, -9.4, -9.2), (9.4, 9.4, 1.0), .072, 2); P = drumpieces(0.0, .79); G = [(lathe([(.02, .757), (.40, .758), (.55, .757)], plainm, sides=24), '#d8a850', '#ffe9b0')]
for i in range(13):
    a = i / 13 * math.tau + .3
    if math.sin(a) > -.6: P += [spire(ht, .16 + ht * .062, (cm, am, cm)[j], Matrix.Translation((math.cos(a + (j - 1) * .12 * (j > 0)) * (8.75 if j == 0 else 8.15), math.sin(a + (j - 1) * .12 * (j > 0)) * (8.75 if j == 0 else 8.15), .25)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(R.uniform(.05, .32), 4, 'Y'), 100 + i * 3 + j, broken=j == 2 and i % 3 == 0) for j, ht in enumerate((R.uniform(4.6, 8.0), R.uniform(1.6, 3.2), R.uniform(1.2, 2.4)))]
add_('match_stage', join([low_from(h, 5000, 'stg')] + [dup(q) for q in P]), join([h] + P), G, size=18, near=40); tick('stage')

P = [slab((.52, .50, 1.55), sl, at(0, 0, .50), seed=2, cuts=(2, 2, 4), edge=.05, rough=.014, chips=.04), slab((.62, .60, .10), br, at(0, 0, 1.24), seed=3, cuts=(1, 1, 0), edge=.02), slab((.60, .58, .06), br, at(0, 0, .30), seed=3, cuts=(1, 1, 0), edge=.015)] + [tube([(math.cos(a) * .22, math.sin(a) * .22, 1.27), (math.cos(a) * .24, math.sin(a) * .24, 1.55), (math.cos(a) * .10, math.sin(a) * .10, 1.92)], .02, br, sides=5) for a in (.8, 2.4, 3.9, 5.5)] + [spire(.62, .12, cm, at(0, 0, 1.28), 7)]; add_('match_post', join(P), None, None, size=2, near=10); high[-1] = dup(made[-1][1])

# ---------------------------------------------------------------- the catalog
Z = SINK; MH, MW, MD, IN = 7.0, 3.4, 1.7, .24; tp = lambda z: 1 - IN * z / MH; fr = lambda z: -MD / 2 * tp(z); tilt = math.degrees(math.atan2(MD / 2 * IN, MH)); P, G = [], []
def slabform(P_):
    x, y, z = P_.T; z = z - Z; k = 1 - IN * np.clip(z / MH, 0, 1); d = np.maximum(np.maximum(np.abs(x) - MW / 2 * k, np.abs(y) - MD / 2 * k), np.maximum(z - MH, -z - .6)); d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - 2.1, np.abs(y) - 1.25), np.maximum(z - .35 + .015 * fb(P_, 2, 2, 1), -z - .7)))
    for s in (-1, 1): d = np.maximum(d, -np.maximum(np.maximum(np.abs(np.abs(z - 3.4) - 0) - 2.6, np.abs(y) - .45 * k), 1.62 * k - x * s))      # a niche on each side
    return d
c = Clay(slabform, (-2.3, -1.5, -.6), (2.3, 1.5, 7.6), .07 if FAST else .038); V = c.V.copy(); c.chip(.4, .35, .04, 3, smooth=4); c.push(fb(V, 1.6, 4, 5) * .012 - .02 * np.clip(1 - np.abs(fb(V * (1, 1, 4), .6, 3, 9)) / .05, 0, 1)); sh = c.shade(12); h = c.done(sl, 5, deep=np.clip(sh * 12, -1, 1), moss=np.clip((.35 - V[:, 2]) * 1.5, 0, .5)); F_ = lambda x, z, off=0.0: at(x, fr(z) - off, z + Z, rx=-tilt); hw, z0, z1 = 1.02, 2.15, 5.5
for s in (-1, 1): P += [slab((.10, .10, z1 - z0 + .32), br, F_(s * (hw + .07), (z0 + z1) / 2, .02), seed=s + 2, cuts=(0, 0, 6), edge=.02, rough=.003), slab((2 * hw + .34, .10, .11), br, F_(0, (z1 + .08) if s > 0 else (z0 - .08), .02), seed=s + 5, cuts=(4, 0, 0), edge=.02, rough=.003, grain='x')] + [tube([(s * (MW / 2 - .03) * tp(z), f_ * (MD / 2 - .03) * tp(z), z + Z) for z in (.3, 2.5, 4.7, MH - .05)], .055, br, sides=7, rough=.002) for f_ in (-1, 1)]
def drawer(M, w, hh, seed): P.extend([slab((w, .07, hh), oak, M @ at(0, -.03, 0), seed=seed, cuts=(1, 0, 1), edge=.012, rough=.003), slab((w * .42, .015, hh * .26), br, M @ at(0, -.07, hh * .16), edge=.004), ball((.024, .028, .024), br, M @ at(0, -.085, -hh * .20), seg=8)])
for s in (-1, 1):
    for i in range(7): z = 2.35 + i * .47; w_ = MW / 2 * tp(z) - hw - .20; drawer(F_(s * (hw + .15 + w_ / 2), z, 0) @ at(0, -.0 - (.10 if (i, s) in ((2, 1), (5, -1)) else 0), 0), w_, .40, i + s)
for j in range(3):
    for i in range(6): z = .68 + j * .46; w_ = (MW * tp(z) - .34) / 6; drawer(F_(-(MW * tp(z) - .34) / 2 + w_ * (i + .5), z) @ at(0, -.12 if (i, j) in ((1, 1), (4, 2)) else 0, 0), w_ - .05, .39, 30 + i + 7 * j)
P.append(slab((2.65, .12, .72), dk, F_(0, 6.02, .02), seed=60, cuts=(5, 0, 1), edge=.03, rough=.003)); wd = words('CATALOG', .50, lett, F_(0, 6.00, .10), depth=.05); P.append(wd); G.append((words('CATALOG', .50, plainm, F_(0, 6.00, .112), depth=.045), '#f0b850', '#ffeeb0')); P += [ball((.035, .025, .035), br, F_(s * 1.22, 6.02 + q * .27, .09), seg=7) for s in (-1, 1) for q in (-1, 1)]
P += [lathe([(.02, 0), (.62, 0), (.66, .06), (.50, .14), (.22, .20), (.14, .42)], br, at(0, 0, MH + Z), sides=26, rough=.003)] + [tube([(math.cos(t) * .55 * (1 if q == 0 else math.cos(q)), math.sin(t) * .55 * (0 if q == 0 else 0) + math.cos(t) * .55 * math.sin(q) * (q != 0), MH + Z + .95 + math.sin(t) * .55) for t in np.linspace(0, math.tau, 31)], .03, br, sides=6) for q in (0, 1.05, 2.1)] + [tube([(math.cos(t) * .62, math.sin(t) * .62, MH + Z + .95 + .18 * math.cos(t)) for t in np.linspace(0, math.tau, 31)], .035, br, sides=6)]; G.append((ball((.17, .17, .17), plainm, at(0, 0, MH + Z + .95), seg=14), '#58c0d0', '#c8fff4'))
for s in (-1, 1):                # tubes and wheels in the side niches
    P += [tube([(s * 1.50, y, Z + 1.0), (s * 1.42, y, Z + 3.2), (s * 1.34, y, Z + 5.7)], .06, (br, dk)[i % 2], seed=i, sides=7) for i, y in enumerate((-.28, 0, .28))] + [lathe([(.02, .05), (.24, .05), (.28, 0), (.24, -.05), (.02, -.05)], br, at(s * 1.52, .05, Z + 2.2 + i * 1.5, ry=90), sides=18) for i in range(2)]
ty = -2.75; tz = ground(0, ty, RAD); P += [lathe([(.02, tz - .4), (.98, tz - .4), (.98, tz + .10), (.80, tz + .18), (.60, tz + .26), (.50, tz + .66), (.62, tz + .80), (.98, tz + .90), (1.20, tz + .95), (1.20, tz + 1.04), (.02, tz + 1.06)], sl, Matrix.Translation((0, ty, 0)), sides=34, rough=.006)] + [tube([(math.cos(a) * r, ty + math.sin(a) * r, z) for a in np.linspace(0, math.tau, 37)], w, br, sides=6) for r, z, w in ((1.20, tz + 1.0, .035), (.90, tz + 1.065, .018), (.62, tz + .26, .03))] + [slab((.05, .05, .07), br, at(math.cos(a) * 1.23, ty + math.sin(a) * 1.23, tz + 1.0, rz=math.degrees(a)), cuts=(0, 0, 0), edge=.008) for a in [i / 40 * math.tau for i in range(40)]]; G.append((lathe([(.02, tz + 1.068), (.55, tz + 1.069), (.78, tz + 1.066)], plainm, Matrix.Translation((0, ty, 0)), sides=26), '#7a68c0', '#d8ccff'))
for s in (-1, 1): X = s * 1.62; zz = tz + 1.55; P += [tube([(X * .72, ty, tz + .95), (X, ty, tz + 1.0), (X, ty, zz - .28)], .035, dk, sides=7)] + [slab((.16, .10, .50), br, at(X - s * .02, ty, zz + q * .15, ry=-s * q * 45), seed=5, cuts=(0, 0, 1), edge=.02) for q in (-1, 1)]; G += [(slab((.07, .03, .36), plainm, at(X - s * .02, ty - .055, zz + q * .13, ry=-s * q * 45)), '#f0a838', '#ffe8a0') for q in (-1, 1)]
add_('lumen_catalog', join([low_from(h, 1500, 'cat')] + [dup(q) for q in P]), join([h] + P), G, size=8, near=22); tick('catalog')
if os.environ.get('ART_LOOK'): [h.data.transform(Matrix.Translation(p)) for h, p in zip(high, ((0, 0, 0), (17, 6, 0), (5, 0, 0), (-7.5, 0, 0)))]; look(join(high), 'lumen_arena', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'lumen_arena', 2048, aodist=.6, high=high, reach=.07, reviews=False)
