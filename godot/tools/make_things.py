"""Sculpts the small things of the new game in plain numbers:  py -3.13 godot/tools/make_things.py [name ...]     writes art/models/<name>.glb

Creatures, finds, tools and what lies about. Painted corner by corner (world/shaders/painted.gdshader): colour in the corner, UV.x = how much it shines, UV.y = how much it glows.
Axes are Godot's: y up, a creature looks to +z, the head of a tool points to +z and the hand holds it at nought.
"""
import math
import sys

import numpy as np

from bring_art import HERE, Glb, lump

TAU = math.tau; rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
mix = lambda a, b, t: a + (b - a) * np.clip(np.asarray(t, float), 0, 1)[..., None]
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def noise(p, k=1.0, seed=0.0):
    p = np.asarray(p, float) * k; return .5 + .5 * (np.sin(p[..., 0] * 3.1 + seed + 1.7 * np.sin(p[..., 1] * 2.3 + seed)) * np.cos(p[..., 2] * 2.9 - seed + 1.3 * np.sin(p[..., 0] * 1.9)) * .6 + .4 * np.sin(p[..., 1] * 5.3 + p[..., 2] * 4.1 + seed * 2))


class Thing:
    """pieces of one model; a piece belongs to a node that the game may turn: body, wing_l, tail ..."""
    def __init__(self): self.parts = {}; self.pivot = {}

    def add(self, V, F, col, shine=.0, glow=.0, node='body', flat=False):
        V = np.asarray(V, float); F = np.asarray(F, int); n = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        for k in range(3): np.add.at(n, F[:, k], fn)
        n /= np.maximum(1e-12, np.linalg.norm(n, axis=1, keepdims=True)); i = F.ravel(); N = np.repeat(fn / np.maximum(1e-12, np.linalg.norm(fn, axis=1, keepdims=True)), 3, 0) if flat else n[i]
        col = np.broadcast_to(np.asarray(col, float), V.shape)[i]; uv = np.stack([np.broadcast_to(np.asarray(shine, float), len(V))[i], np.broadcast_to(np.asarray(glow, float), len(V))[i]], 1); self.parts.setdefault(node, []).append((V[i], N, uv, col))

    def save(self, name, leaf=None):
        g = Glb(); roots = g.j['scenes'][0]['nodes']; tris = 0
        for node, ps in self.parts.items():
            p, n, u, c = (np.vstack([q[k] for q in ps]) for k in range(4)); c = np.clip(c, 0, 1); lin = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); piv = np.array(self.pivot.get(node, (0, 0, 0)), float); tris += len(p) // 3
            roots.append(g.mesh(node, 'painted', p - piv, n, u, np.concatenate([lin, np.ones((len(p), 1))], 1), extra=dict(translation=piv.tolist())))
        if leaf: roots.append(g.mesh('leaf', 'leaf_leaf_sheet', *leaf))
        g.save(HERE / 'art/models' / (name + '.glb')); print(f'{name:22}{tris:6} triangles')

    # ---- shapes
    def loft(self, path, rx, ry=None, col=(.5, .5, .5), sides=14, sq=1.0, up=(0, 1, 0), caps=True, **kw):
        """a skin round a path; rx to the side, ry upwards; sq below 1 makes it squarer. col: a colour or f(u along, a round, points)"""
        P = np.array(path, float); n = len(P); ry = rx if ry is None else ry; rx, ry = np.broadcast_to(np.asarray(rx, float), n), np.broadcast_to(np.asarray(ry, float), n); up = np.array(up, float); V = []; a = np.arange(sides) / sides * TAU
        cs = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** sq; sn = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** sq; last = None
        for i in range(n):
            d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d = d / max(1e-9, np.linalg.norm(d)); s = np.cross(up if last is None else last, d)
            if np.linalg.norm(s) < 1e-3: s = np.cross((1, 0, 0) if abs(d[0]) < .9 else (0, 0, 1), d)
            s /= np.linalg.norm(s); w = np.cross(d, s); last = w; V.append(P[i] + s * cs[:, None] * rx[i] + w * sn[:, None] * ry[i])
        V = np.vstack(V); F = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(n - 1) for k in range(sides)] + [(i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(n - 1) for k in range(sides)]
        U = np.repeat(np.linspace(0, 1, n), sides); A = np.tile(a, n)
        if caps:
            V = np.vstack([V, P[0], P[-1]]); F += [(len(V) - 2, (k + 1) % sides, k) for k in range(sides)] + [(len(V) - 1, (n - 1) * sides + k, (n - 1) * sides + (k + 1) % sides) for k in range(sides)]; U = np.append(U, [0, 1]); A = np.append(A, [0, 0])
        call = lambda q: q(U, A, V) if callable(q) else q; self.add(V, F, call(col), call(kw.pop('shine', 0.)), call(kw.pop('glow', 0.)), **kw); return V

    def ball(self, c, r, col=(.5, .5, .5), n=2, seed=0, rough=.0, **kw):
        V0, D, F = lump((0, 0, 0), (1, 1, 1), seed, n); V = D * (1 + rough * (noise(D, 1.6, seed) - .5)[:, None] * 2) * np.broadcast_to(np.asarray(r, float), 3) + np.array(c, float); call = lambda q: q(D[:, 1] * .5 + .5, np.arctan2(D[:, 2], D[:, 0]), V) if callable(q) else q
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = F if (fn * (V[F[:, 0]] - np.array(c))).sum() > 0 else F[:, ::-1]; self.add(V, F, call(col), call(kw.pop('shine', 0.)), call(kw.pop('glow', 0.)), **kw)

    def sheet(self, f, col, nu=8, nv=7, **kw):
        """a thin leaf, fin or wing: f(u, v) gives the place, col(u, v) the colour; seen from both sides"""
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); V = np.array([[f(a, b) for b in np.linspace(0, 1, nv)] for a in np.linspace(0, 1, nu)], float).reshape(-1, 3); C = col(u.ravel(), v.ravel()) if callable(col) else col
        F = [q for i in range(nu - 1) for j in range(nv - 1) for a in [i * nv + j] for q in ((a, a + nv, a + 1), (a + 1, a + nv, a + nv + 1))]; F = np.array(F); self.add(V, F, C, **kw); self.add(V, F[:, ::-1], C, **kw)

    def eyes(self, x, y, z, r, node='body', white='f7f1e4', dark='1d1a22', out=.55, lid=None):
        for s in (-1, 1):
            self.ball((s * x, y, z), r, rgb(white), 2, shine=.6, node=node); d = np.array([s * out, .08, 1 - out]); d /= np.linalg.norm(d); c = np.array([s * x, y, z]); self.ball(c + d * r * .42, r * .7, rgb(dark), 2, shine=.9, node=node); self.ball(c + d * r * .95 + np.array([0, r * .36, 0]), r * .2, (1, 1, 1), 1, glow=.6, node=node)
            if lid is not None: self.loft([c + np.array([0, r * .15, 0]) + d * r * .0, c + np.array([0, r * .62, 0]) + d * r * .1, c + np.array([0, r * 1.02, 0])], [r * 1.12, r * .92, r * .1], None, lid, 12, up=(0, 0, 1), node=node)


# ------------------------------------------------------------------ water folk
def fish(t, long, wide, tall, back, belly, mark=None, eye=.03, tail=.1, fins=None, hump=.0, shine=.45, glow=None, lid=None, mouth='c98d7a'):
    n = 18; u = np.linspace(0, 1, n); z = (.5 - u) * long; w = np.sin(np.clip(u * 1.04 + .055, 0, 1) ** .72 * math.pi) ** .8 * (1 - .28 * u); w[-1] = .13; w[-2] = max(w[-2], .16); y = hump * np.sin(u * math.pi) * tall
    fins = back * .85 if fins is None else fins
    def paint(U, A, V):
        s = np.sin(A); c = mix(mix(belly, back, smooth(-.45, .35, s + .12 * np.sin(U * 40))), back * .72, smooth(.6, 1, s) * .7); sc = np.maximum(0, np.sin(U * 62 + 3 * np.cos(A * 6))) * smooth(.22, .4, U) * smooth(-.6, .2, s); c = c * (1 + .10 * sc)[:, None]
        g = smooth(.235, .25, U + .03 * np.cos(A * 2)) * smooth(.275, .26, U + .03 * np.cos(A * 2)); c = mix(c, back * .55, g * .7 * (np.abs(s) < .75)); return mark(U, A, c) if mark else c
    t.loft(np.stack([0 * u, y, z], 1), w * wide / 2, w * tall / 2, paint, 16, shine=shine, glow=(lambda U, A, V: glow(U, A)) if glow else 0.)
    ray = lambda c: lambda a, b: mix(c * .72, c * 1.12, .5 + .5 * np.sin(b * 34)) * (0.85 + .3 * a)[:, None]
    zt = -.5 * long; t.pivot['tail'] = (0, 0, zt + .02 * long)
    t.sheet(lambda a, b: (.012 * math.sin(b * 9) * a, y[-1] + (b - .5) * tail * (.35 + 1.75 * a) * (1 + .0 * a), zt + .03 * long - a * tail * (.72 + .55 * abs(b - .5) * 2)), ray(fins), 6, 11, node='tail', shine=.2)
    t.sheet(lambda a, b: (0, y[int(4 + b * 9)] + tall * .5 * w[int(4 + b * 9)] * .92 + a * tall * .30 * math.sin(math.pi * min(1, b * .8 + .2)) * (1 - .3 * b), long * (.27 - .48 * b) - a * .05 * long), ray(fins), 4, 12, shine=.2)
    t.sheet(lambda a, b: (0, y[12] - tall * .5 * w[12] * .8 - a * tall * .2 * math.sin(math.pi * (b * .8 + .15)), -long * (.12 + .16 * b) - a * .04 * long), ray(fins), 3, 7, shine=.2)
    for s in (-1, 1):
        t.sheet(lambda a, b, s=s: (s * (wide * .47 + a * wide * .42), -tall * .12 - a * tall * .12 + (b - .5) * tall * .32 * (.5 + a), long * .15 - a * .15 * long - (b - .5) * .03), ray(fins), 5, 7, shine=.2)
    k = 3; t.eyes(wide * .5 * w[k] * .80, y[k] + tall * .13, z[k], eye, out=.86, lid=lid); t.loft([(0, y[0] - tall * .02, z[0] + d) for d in (-.02 * long, .012 * long, .02 * long, .008 * long)], np.array([.11, .125, .085, .03]) * wide * 1.4, np.array([.11, .125, .085, .03]) * tall * 1.0, rgb(mouth), 12, shine=.3)


def button_minnow(t):
    def mark(U, A, c):
        for i in range(4):          # buttons down its side: round, with four holes
            for q in (0, math.pi): d = np.hypot((U - (.36 + .115 * i)) * 1.9, np.angle(np.exp(1j * (A - q))) * .33); hue = [rgb('d9563f'), rgb('f0b73c'), rgb('4f93b8'), rgb('f4ead2')][i]; c = mix(c, hue * .6, smooth(.125, .115, d)); c = mix(c, hue, smooth(.10, .09, d))
        return c
    fish(t, .36, .11, .17, rgb('6f9fb4'), rgb('eef1e6'), mark, .024, .1, rgb('8fb9c4'), shine=.6)


def lantern_carp(t):
    spot = lambda U, A, c: mix(c, rgb('fbe6b0'), smooth(.55, .8, np.sin(U * 17 + 1) * np.cos(A * 3 + U * 6)))
    fish(t, .50, .18, .24, rgb('d9702c'), rgb('ffe2a0'), spot, .03, .16, rgb('f09a3e'), hump=.12, glow=lambda U, A: .55 * smooth(.0, -.8, np.sin(A)) * smooth(.15, .4, U) * smooth(.95, .7, U))
    t.loft([(0, .10, .19), (0, .19, .24), (0, .235, .32), (0, .20, .37)], [.008, .006, .005, .004], None, rgb('7a4a26'), 6); t.ball((0, .175, .375), (.03, .036, .03), rgb('ffd978'), 2, glow=1.); t.loft([(0, .206, .375), (0, .216, .375)], [.022, .006], None, rgb('6b4425'), 10)
    for s in (-1, 1): t.loft([(s * .03, -.03, .245), (s * .055, -.07, .25), (s * .05, -.11, .225)], [.006, .005, .002], None, rgb('e9a75c'), 5)


def slow_perch(t):
    st = lambda U, A, c: mix(c, rgb('3f5a38'), smooth(.25, .7, np.sin(U * 30 + .6 * np.cos(A * 2))) * smooth(-.5, .1, np.sin(A)) * smooth(.22, .3, U))
    fish(t, .42, .20, .25, rgb('86a356'), rgb('f0e5bd'), st, .034, .12, rgb('c9793f'), hump=.10, shine=.35, lid=rgb('7d984f'))


def moustache_fish(t):
    fish(t, .72, .24, .28, rgb('56627c'), rgb('d8dce2'), None, .034, .2, rgb('46516b'), hump=.05, lid=rgb('4d5872'))
    for s in (-1, 1): t.loft([(s * -.004, .012, .372), (s * .045, .018, .385), (s * .10, -.008, .375), (s * .15, -.004, .35), (s * .178, .036, .34), (s * .168, .062, .345)], [.016, .031, .029, .02, .011, .003], None, lambda U, A, V: mix(rgb('7b4a27'), rgb('4b2a14'), .5 + .5 * np.sin(A * 5)), 9)
    t.loft([(-.095, .062, .305), (-.125, .055, .285)], .002, None, rgb('c9a24a'), 4)


def boot(t):
    lea = lambda U, A, V: mix(rgb('7b4d2c'), rgb('4e2f1b'), noise(V, 9, 2)); t.loft([(0, .30, -.05), (0, .24, -.052), (0, .15, -.05), (0, .09, -.035), (0, .058, .02), (0, .05, .09), (0, .045, .14), (0, .04, .165)], [.066, .064, .06, .062, .062, .06, .05, .018], [.066, .064, .06, .066, .055, .046, .036, .014], lea, 16, up=(0, 0, 1), shine=.15)
    t.loft([(0, .012, -.10), (0, .012, -.02), (0, .012, .06), (0, .012, .13), (0, .012, .17)], [.045, .055, .058, .056, .03], .014, rgb('2f2018'), 14, sq=.6); t.loft([(0, .29, -.05), (0, .318, -.05)], [.073, .070], None, rgb('a5713f'), 16, up=(0, 0, 1)); t.loft([(0, .30, -.05), (0, .303, -.05)], .058, None, rgb('23160e'), 14, up=(0, 0, 1))
    for i in range(4): t.loft([(-.03, .11 + .04 * i, .012 - .004 * i), (0, .118 + .04 * i, .02 - .004 * i), (.03, .11 + .04 * i, .012 - .004 * i)], .005, None, rgb('d9c69a'), 5)
    t.loft([(.05, .30, -.09), (.075, .36, -.10), (.07, .40, -.12)], [.01, .013, .003], None, rgb('5c8a4a'), 6)


# ------------------------------------------------------------------ what flies and creeps
def insect(t, body, r, col, eye=.012, feel=None, legs=None):
    P = np.array(body, float); t.loft(P, r, None, col, 14, shine=.25)
    h = P[-1]; t.eyes(r[-2] * .8, h[1] + r[-2] * .25, h[2] - .004, eye, out=.8)
    if feel is not None:
        for s in (-1, 1): t.loft([h + (s * .008, .012, 0), h + (s * .03, .05, .03), h + (s * .055, .06, .065)], [.0035, .003, .002], None, feel, 5); t.ball(h + (s * .055, .061, .067), .007, feel, 1)
    if legs is not None:
        for s in (-1, 1):
            for z in (-.02, .012, .04): t.loft([(s * .012, P[0][1] - .005, z), (s * .045, P[0][1] - .004, z + .006), (s * .062, P[0][1] - .04, z + .01)], [.005, .004, .002], None, legs, 5)


def wing(t, side, f, col, piv, nu=9, nv=9, **kw):
    n = 'wing_l' if side > 0 else 'wing_r'; t.pivot[n] = (side * piv[0], piv[1], piv[2]); t.sheet(lambda a, b: (side * f(a, b)[0], f(a, b)[1], f(a, b)[2]), col, nu, nv, node=n, **kw)


def campfire_moth(t):
    fur = lambda U, A, V: mix(rgb('8a5a35'), rgb('f0d3a0'), noise(V, 26, 1) * .5 + .5 * U); insect(t, [(0, 0, -.085), (0, 0, -.06), (0, .004, -.025), (0, .012, .02), (0, .014, .045), (0, .012, .062)], [.006, .02, .026, .032, .026, .012], fur, .013)
    for s in (-1, 1):
        for k in range(7): u = k / 6; t.loft([(s * (.008 + .045 * u), .02 + .045 * u, .055 + .035 * u), (s * (.02 + .05 * u), .02 + .035 * u, .065 + .04 * u)], [.0025, .001], None, rgb('c98f52'), 4)
        t.loft([(s * .008, .02, .055), (s * .03, .045, .075), (s * .055, .065, .092)], [.004, .003, .002], None, rgb('a56a38'), 5)
        def up(a, b): r = .19 * a * (1 + .10 * math.sin(b * 9)); g = -.45 + 1.55 * b; return (.02 + r * math.cos(g), .012 + .02 * a * a, .02 + r * math.sin(g) * .9)
        def paint(a, b): c = mix(rgb('a35a2b'), rgb('f3a64a'), smooth(.1, .75, a)); c = mix(c, rgb('6b3418'), smooth(.86, .95, a + .04 * np.sin(b * 30))); d = np.hypot((a - .62) * 2.2, (b - .52) * 1.7); c = mix(c, rgb('5d2b16'), smooth(.24, .21, d)); c = mix(c, rgb('ffdf86'), smooth(.17, .14, d)); return mix(c, rgb('b23c1e'), smooth(.07, .05, d))
        wing(t, s, up, paint, (.02, .012, .02), 11, 13, glow=np.repeat(.35 * smooth(.45, .62, np.linspace(0, 1, 11)) * smooth(.8, .7, np.linspace(0, 1, 11)), 13))


def blue_hour_butterfly(t):
    insect(t, [(0, 0, -.075), (0, 0, -.05), (0, .003, -.01), (0, .008, .025), (0, .01, .045), (0, .01, .058)], [.004, .009, .012, .014, .012, .006], rgb('27315c'), .009, rgb('27315c'))
    for s in (-1, 1):
        def f(a, b):
            g = -1.25 + 2.45 * b; two = 1 - .34 * math.exp(-((b - .47) / .07) ** 2); r = (.17 + .055 * math.sin(b * math.pi * 1.0 + .4) + .03 * smooth(.72, 1, b) + .05 * math.exp(-((b - .07) / .05) ** 2)) * a * two; return (.012 + r * math.cos(g), .008 + .03 * a * a, .008 + r * math.sin(g))
        def paint(a, b): c = mix(rgb('2a3a8c'), rgb('5f8be6'), smooth(.05, .7, a)); c = mix(c, rgb('a9d3f7'), smooth(.45, .75, a) * smooth(.4, .9, .5 + .5 * np.sin(b * 38))); c = mix(c, rgb('1a2150'), smooth(.84, .92, a)); return mix(c, rgb('f7f3ff'), smooth(.93, .97, a + .05 * np.sin(b * 60)) * (np.sin(b * 60) > .2))
        wing(t, s, f, paint, (.012, .008, .008), 11, 21, glow=.22)


def polite_wasp(t):
    band = lambda U, A, V: mix(rgb('f2b52f'), rgb('2b2119'), smooth(-.1, .15, np.sin(U * 31)) * smooth(.62, .55, U)); insect(t, [(0, -.02, -.105), (0, -.012, -.08), (0, -.004, -.05), (0, 0, -.018), (0, .005, 0), (0, .01, .028), (0, .012, .05), (0, .012, .072), (0, .01, .088)], [.002, .017, .027, .02, .009, .024, .018, .025, .012], band, .013, rgb('2b2119'), rgb('3a2c20'))
    t.loft([(0, .038, .075), (0, .043, .073)], .028, None, rgb('2a2430'), 14, up=(0, 0, 1)); t.loft([(0, .042, .073), (0, .075, .068)], [.017, .018], None, rgb('2a2430'), 14, up=(0, 0, 1)); t.loft([(0, .046, .0725), (0, .053, .0715)], .0185, None, rgb('c8483c'), 14, up=(0, 0, 1))          # it raises its hat
    for s in (-1, 1): wing(t, s, lambda a, b: (.01 + a * .13 * math.cos((b - .5) * .7), .022 + a * .03, .015 - a * .06 + (b - .5) * .075 * math.sin(math.pi * (a * .8 + .12))), lambda a, b: mix(rgb('dfeaf0'), rgb('9db7c4'), smooth(.8, 1, np.sin(b * 25) * .5 + .5)), (.01, .022, .015), 8, 7, shine=.6)


def acorn_beetle(t):
    ac = lambda U, A, V: mix(mix(rgb('a96b2f'), rgb('d99a4d'), .5 + .5 * np.sin(A * 9)), rgb('6e4420'), smooth(.06, .0, np.abs(np.sin(A / 2 - math.pi / 4)) * (U < .62)))
    t.loft([(0, .035, -.10), (0, .037, -.088), (0, .042, -.05), (0, .044, 0), (0, .042, .03)], [.004, .028, .052, .056, .05], [.004, .026, .044, .048, .043], ac, 18, shine=.55)
    t.loft([(0, .042, .022), (0, .044, .035), (0, .04, .062), (0, .036, .075)], [.058, .062, .045, .008], [.050, .053, .038, .008], lambda U, A, V: mix(rgb('7a5a38'), rgb('4e3720'), .5 + .5 * np.sin(U * 40 + A * 8)), 18); t.ball((0, .032, .085), (.028, .022, .02), rgb('3b2819'), 2, shine=.5); t.eyes(.017, .04, .098, .010, out=.6)
    for s in (-1, 1):
        t.loft([(s * .01, .045, .10), (s * .03, .062, .125), (s * .05, .058, .14)], [.004, .003, .002], None, rgb('3b2819'), 5)
        for z in (-.05, -.005, .035): t.loft([(s * .045, .03, z), (s * .078, .038, z + .008), (s * .09, .004, z + .014)], [.007, .006, .003], None, rgb('3b2819'), 6)


# ------------------------------------------------------------------ from the ground
def fire_ring_stone(t):
    def paint(U, A, V): c = mix(rgb('6c6660'), rgb('8f8880'), noise(V, 14, 3)); g = np.abs(np.sin(V[:, 0] * 21 + 3 * np.sin(V[:, 1] * 17)) + .5 * np.sin(V[:, 2] * 25)); return mix(c, rgb('ff9a3c'), smooth(.28, .08, g))
    t.ball((0, .09, 0), (.13, .09, .11), paint, 4, 4, .13, glow=lambda U, A, V: .9 * smooth(.28, .06, np.abs(np.sin(V[:, 0] * 21 + 3 * np.sin(V[:, 1] * 17)) + .5 * np.sin(V[:, 2] * 25))))


def probe_screw(t):
    met = lambda U, A, V: mix(rgb('a9b4bd'), rgb('d9e0e2'), .5 + .5 * np.sin(A * 3)); t.loft([(0, 0, 0), (0, .015, 0), (0, .20, 0), (0, .215, 0)], [.004, .03, .032, .032], None, met, 16, shine=.8)
    a = np.linspace(0, 6.2, 90) * TAU; t.loft(np.stack([np.cos(a) * .034, .02 + .165 * a / a[-1], np.sin(a) * .034], 1), .0075, None, rgb('8d9aa5'), 6, shine=.8); t.loft([(0, .212, 0), (0, .222, 0), (0, .252, 0), (0, .262, 0)], [.05, .066, .066, .05], None, met, 6, shine=.8); t.loft([(-.05, .264, 0), (.05, .264, 0)], .006, None, rgb('4b5560'), 6); t.ball((.045, .13, .02), (.02, .03, .015), rgb('b5683a'), 2, 3, .2)


def root_like_you(t):
    sk = lambda U, A, V: mix(mix(rgb('b98a57'), rgb('d9b27c'), noise(V, 11, 5)), rgb('7d5733'), smooth(.8, 1, np.sin(V[:, 1] * 120 + 2 * np.sin(A)))); t.loft([(0, .02, 0), (0, .07, 0), (.005, .12, 0), (0, .16, 0), (0, .19, 0), (0, .235, 0), (0, .27, 0), (0, .285, 0)], [.03, .055, .058, .043, .036, .058, .046, .012], None, sk, 14, up=(0, 0, 1))
    for s in (-1, 1): t.loft([(s * .04, .145, 0), (s * .085, .13, .012), (s * .11, .165 if s > 0 else .085, .02), (s * .12, .20 if s > 0 else .06, .02)], [.02, .015, .010, .003], None, sk, 8); t.loft([(s * .025, .04, 0), (s * .04, .0, .01), (s * .035, -.045, .02), (s * .055, -.06, .045)], [.027, .02, .015, .004], None, sk, 8)
    for i in range(6): a = i * 1.05; t.sheet(lambda u, v, a=a: (math.cos(a) * u * .07 - math.sin(a) * (v - .5) * .045 * math.sin(math.pi * (.15 + .8 * u)), .28 + .10 * u - .05 * u * u, math.sin(a) * u * .07 + math.cos(a) * (v - .5) * .045 * math.sin(math.pi * (.15 + .8 * u))), lambda u, v: mix(rgb('3f7a38'), rgb('8cbf55'), u), 5, 3)
    t.eyes(.021, .245, .046, .009, out=.2); t.loft([(-.018, .218, .054), (0, .211, .057), (.018, .218, .054)], .003, None, rgb('5a3a20'), 5)


def cabin_nail(t):
    ir = lambda U, A, V: mix(rgb('5c5a60'), rgb('a0623c'), smooth(.45, .8, noise(V, 17, 2))); t.loft([(.045, 0, 0), (.03, .06, 0), (.0, .13, 0), (-.012, .20, 0), (-.01, .26, 0)], [.002, .012, .017, .019, .02], None, ir, 8, sq=.6, up=(0, 0, 1), shine=.35); t.loft([(-.01, .255, 0), (-.01, .268, 0), (-.01, .285, 0), (-.01, .293, 0)], [.04, .052, .047, .02], None, ir, 9, up=(0, 0, 1), shine=.35)


# ------------------------------------------------------------------ what lies about
BARK = lambda U, A, V: mix(mix(rgb('6b4a30'), rgb('9a7350'), noise(V, 13, 4)), rgb('4a3221'), smooth(.55, .95, np.sin(A * 7 + V[:, 0] * 9)))
def branch(t):
    t.loft([(-.27, .03, -.03), (-.12, .035, .01), (.05, .03, 0), (.2, .04, .035), (.31, .045, .03)], [.026, .027, .023, .017, .009], None, BARK, 9); t.loft([(.02, .033, 0), (.09, .07, -.07), (.14, .10, -.15)], [.015, .011, .005], None, BARK, 7); t.loft([(-.1, .035, .01), (-.07, .05, .08), (-.02, .05, .13)], [.013, .009, .004], None, BARK, 7); t.loft([(-.285, .03, -.034), (-.272, .03, -.031)], .023, None, rgb('d8b684'), 9)
    for p, a in (((.14, .10, -.15), 2.2), ((.12, .09, -.12), .9), ((-.02, .05, .13), -1.2)): t.sheet(lambda u, v, p=p, a=a: (p[0] + math.cos(a) * u * .09 - math.sin(a) * (v - .5) * .06 * math.sin(math.pi * (.1 + .85 * u)), p[1] + .02 * u, p[2] + math.sin(a) * u * .09 + math.cos(a) * (v - .5) * .06 * math.sin(math.pi * (.1 + .85 * u))), lambda u, v: mix(rgb('4d8238'), rgb('9cc255'), u * .6 + .4 * np.abs(v - .5) * 2), 5, 3)


def stone(t): t.ball((0, .05, 0), (.10, .065, .085), lambda U, A, V: mix(mix(rgb('7c7a78'), rgb('b2aca3'), U), rgb('7d9a55'), smooth(.55, .75, noise(V, 12, 7)) * smooth(.6, .8, U)), 3, 6, .14)
def apple(t):
    a = np.linspace(-1, 1, 15); r = np.sqrt(np.maximum(0, 1 - a * a)) ** .85 * (1 - .10 * a * -1) + .0; r[0] = .06; r[-1] = .05; y = .085 + a * .078 - .028 * np.exp(-((1 - np.abs(a)) / .16) ** 2) * np.sign(a); t.loft(np.stack([0 * a, y, 0 * a], 1), r * .092, None, lambda U, A, V: mix(mix(rgb('c93a2b'), rgb('e8663a'), .5 + .5 * np.sin(A * 11 + 4 * U)), rgb('efc557'), smooth(.55, 1, U) * .5 + .5 * smooth(.6, 1, np.sin(A + .6))), 20, up=(0, 0, 1), shine=.5)
    t.loft([(0, .135, 0), (.006, .17, .004), (.018, .2, .008)], [.006, .005, .007], None, rgb('5d4027'), 6); t.sheet(lambda u, v: (.01 + u * .085, .175 + .025 * math.sin(u * 3), .004 + (v - .5) * .055 * math.sin(math.pi * (.08 + .88 * u))), lambda u, v: mix(rgb('4c8a37'), rgb('8fc04f'), u), 6, 3)
def mushroom(t):
    t.loft([(0, -.01, 0), (0, .03, 0), (.004, .085, 0), (.006, .12, 0)], [.03, .026, .021, .024], None, lambda U, A, V: mix(rgb('e9d9b6'), rgb('fbf3dd'), U), 12, up=(0, 0, 1)); a = np.linspace(0, 1, 9)
    t.loft(np.stack([0 * a + .006, .105 + .075 * np.sin(a * math.pi / 2), 0 * a], 1), .098 * np.cos(a * math.pi / 2) ** .7 + .001, None, lambda U, A, V: mix(mix(rgb('b9703a'), rgb('dda05a'), U), rgb('fff1d2'), smooth(.72, .8, np.sin(A * 5 + U * 9) * np.cos(U * 12 + 2)) * .9), 18, up=(0, 0, 1), shine=.3); t.loft([(.006, .108, 0), (.006, .101, 0)], [.095, .02], None, lambda U, A, V: mix(rgb('d8bd92'), rgb('f2e2c0'), .5 + .5 * np.sin(A * 26)), 26, up=(0, 0, 1), caps=False)
    t.loft([(.07, -.01, .05), (.072, .05, .05)], [.014, .011], None, rgb('f3e6c6'), 9, up=(0, 0, 1)); t.loft([(.072, .045, .05), (.072, .065, .05), (.072, .078, .05)], [.038, .032, .004], None, rgb('c98549'), 12, up=(0, 0, 1))
def shell(t):
    a = np.linspace(0, 3.1, 64); r = .10 * np.exp(-a * .72); th = a * TAU; t.loft(np.stack([np.cos(th) * r, .035 + .05 * (1 - np.exp(-a * .9)), np.sin(th) * r], 1)[::-1], (.62 * r + .002)[::-1], (.60 * r + .002)[::-1], lambda U, A, V: mix(mix(rgb('f6dcc4'), rgb('e79f86'), .5 + .5 * np.sin(U * 95)), rgb('fff6e8'), smooth(.4, 1, np.sin(A))), 12, shine=.45)
def acorn(t):
    t.loft([(0, 0, 0), (0, .012, 0), (0, .05, 0), (0, .085, 0)], [.003, .02, .038, .036], None, rgb('c98a45'), 14, up=(0, 0, 1), shine=.5); t.loft([(0, .078, 0), (0, .09, 0), (0, .112, 0), (0, .122, 0)], [.044, .046, .03, .006], None, lambda U, A, V: mix(rgb('6e4d2c'), rgb('93704a'), .5 + .5 * np.sin(A * 9 + U * 20)), 16, up=(0, 0, 1)); t.loft([(0, .118, 0), (.008, .145, 0)], [.006, .005], None, rgb('5d4027'), 6)
def feather(t):
    c = lambda u: (.02 * math.sin(u * 3), .015 + .05 * math.sin(u * 2.6), -.15 + .32 * u); t.sheet(lambda u, v: (c(u)[0] + (v - .5) * .095 * math.sin(math.pi * min(1, u * .82 + .2)) ** .6 * (u > .02), c(u)[1] - abs(v - .5) * .02, c(u)[2] - abs(v - .5) * .06), lambda u, v: mix(mix(rgb('efe6d2'), rgb('b08a5e'), .5 + .5 * np.sin(u * 26 - np.abs(v - .5) * 7)), rgb('fff8ea'), smooth(.12, 0, np.abs(v - .5))), 16, 7); t.loft([c(u) for u in np.linspace(-.18, 1, 9)], np.linspace(.006, .001, 9), None, rgb('f4ead2'), 5)


def crack(t):
    r = np.random.default_rng(3)
    for i in range(6):
        a = i / 6 * TAU + r.uniform(-.2, .2); L = r.uniform(.17, .27); b = a + r.uniform(-.35, .35); p = [np.array([0, .013, 0]), np.array([math.cos(a) * L * .5, .013, math.sin(a) * L * .5]), np.array([math.cos(b) * L, .012, math.sin(b) * L])]
        t.loft(p, [.036, .023, .002], [.004, .004, .002], rgb('2a1a10'), 6)
        for k in (.35, .7): c = np.array([math.cos(a + .5) * L * k * .75, .006, math.sin(a + .5) * L * k * .75]); t.ball(c, r.uniform(.012, .024), rgb('6d4a2e') * r.uniform(.8, 1.2), 1, i, .2)
    t.ball((0, .008, 0), (.05, .01, .05), rgb('24160d'), 2)
def mound(t):
    t.ball((0, -.01, 0), (.24, .075, .22), lambda U, A, V: mix(rgb('5a3a24'), rgb('8a6140'), noise(V, 15, 3)), 3, 8, .2)
    for i in range(9): a = i * 2.4; t.ball((math.cos(a) * .24, .02, math.sin(a) * .23), .02 + .012 * (i % 3), rgb('74503a'), 1, i, .2)


# ------------------------------------------------------------------ tools
WOOD = lambda U, A, V: mix(rgb('a9763f'), rgb('d6a866'), .5 + .5 * np.sin(A * 3 + V[:, 2] * 30))
def net(t):
    t.loft([(0, 0, z) for z in (-.30, -.29, 0, .4, .74, .75)], [.012, .021, .019, .017, .016, .006], None, WOOD, 10); t.loft([(0, 0, z) for z in (-.1, -.09, .07, .08)], [.019, .024, .024, .019], None, lambda U, A, V: mix(rgb('c8513f'), rgb('e5796040'[:6]), .5 + .5 * np.sin(V[:, 2] * 190)), 10); t.loft([(0, 0, .70), (0, 0, .78)], .022, None, rgb('c8a14c'), 10, shine=.7)
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, 33); R = .23; t.loft(np.stack([np.cos(a) * R, 0 * a, .78 + R + np.sin(a) * R], 1), .012, None, rgb('c8a14c'), 8, shine=.7)
    k = np.linspace(0, 1, 10); cloth = lambda U, A, V: mix(rgb('f5efe0'), rgb('b9c9c2'), np.maximum(smooth(.72, .95, np.sin(A * 13)), smooth(.72, .95, np.sin(U * 60)))); c = np.stack([.05 * np.sin(k * 5) * k, .44 * k, .78 + R - .20 * k * k], 1); r = R * (1 - k ** 2.2) ** .55; r[-1] = .012
    t.loft(c, r, r * .98, cloth, 26, up=(0, 0, 1), caps=False); V = t.parts['body'][-1]; t.parts['body'].append((V[0].reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3), -V[1].reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3), V[2], V[3].reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3) * .8))
def rod(t):
    z = np.linspace(-.22, 1.62, 14); y = .10 * np.clip((z - .3) / 1.3, 0, 1) ** 2; ring = lambda U, A, V: mix(WOOD(U, A, V), rgb('7c4a2a'), smooth(.93, .99, np.sin(V[:, 2] * 24))); t.loft(np.stack([0 * z, y, z], 1), np.linspace(.019, .006, 14), None, ring, 9)
    t.loft([(0, 0, a) for a in (-.24, -.23, .06, .07)], [.02, .027, .025, .019], None, lambda U, A, V: mix(rgb('3f7f86'), rgb('5ea5a6'), .5 + .5 * np.sin(V[:, 2] * 170)), 10); t.loft([(-.028, -.055, .13), (-.022, -.055, .13), (.022, -.055, .13), (.028, -.055, .13)], [.04, .046, .046, .04], None, rgb('c8a14c'), 16, shine=.7); t.loft([(0, -.02, .13), (0, 0, .13)], .012, None, rgb('8d6a2c'), 8); t.loft([(.03, -.055, .13), (.05, -.055, .13), (.05, -.09, .13), (.075, -.09, .13)], [.006, .006, .006, .010], None, rgb('6b4a24'), 6)
def spade(t):
    t.loft([(0, 0, a) for a in (-.27, -.1, .3, .62, .68)], [.017, .02, .02, .021, .018], None, WOOD, 10); a = np.linspace(0, math.pi, 9); t.loft(np.stack([.065 * np.cos(a), 0 * a, -.27 - .07 * np.sin(a)], 1), .012, None, WOOD, 7); t.loft([(-.072, 0, -.27), (.072, 0, -.27)], .016, None, rgb('c8513f'), 9)
    met = lambda u, v: mix(mix(rgb('7f8b95'), rgb('b9c4ca'), .5 + .5 * np.sin(v * 9)), rgb('f0f3f2'), smooth(.86, .98, u)); t.loft([(0, 0, .56), (0, 0, .72)], [.027, .03], None, rgb('6c7781'), 10, shine=.5)
    for o in (0, .012): t.sheet(lambda u, v, o=o: ((v - .5) * 2 * (.115 - .02 * u) * min(1, 1.5 * (1 - u) ** .5 + .06) * min(1, .72 + u * 3), .035 * (1 - (2 * v - 1) ** 2) * (1 - .5 * u) - o, .68 + .30 * u), met, 12, 9, shine=.55)
def float_(t): t.ball((0, .012, 0), (.045, .05, .045), lambda U, A, V: mix(rgb('d8452f'), rgb('fbf4e4'), smooth(.46, .5, U)), 3, shine=.5); t.loft([(0, .05, 0), (0, .115, 0)], [.007, .004], None, rgb('3a2a20'), 6)


# ------------------------------------------------------------------ comet, letters, hosts
def crate(t, w, h, d, y=0., node='body', a='8a5a33', b='c08b52'):
    t.loft([(0, y + k, 0) for k in (0, .012, h * .5, h - .012, h)], [w * .46, w * .5, w * .515, w * .5, w * .46], [d * .46, d * .5, d * .515, d * .5, d * .46], lambda U, A, V: mix(rgb(a), rgb(b), noise(V, 9, 2) * .6 + .4 * (np.sin(V[:, 1] * 60) > -.8)), 24, sq=.28, up=(0, 0, 1), node=node)
def comet_box(t):
    crate(t, .42, .24, .32); t.pivot['lid'] = (0, .24, -.15); crate(t, .44, .10, .34, .238, 'lid', '7a4c2b', 'b57f48')
    for x in (-.13, .13): t.loft([(x, k, 0) for k in (.0, .24)], [.024, .024], [.175, .175], rgb('d1a748'), 16, sq=.28, up=(0, 0, 1), shine=.8); t.loft([(x, k, 0) for k in (.238, .335, .345)], [.024, .024, .02], [.182, .182, .16], rgb('d1a748'), 16, sq=.28, up=(0, 0, 1), node='lid', shine=.8)
    a = np.linspace(0, TAU, 11); star = [(0, .235, .185)] + [(math.sin(q) * r, .235 + math.cos(q) * r, .178) for q, r in zip(a[:-1], [.075, .032] * 5)]; t.add(star, [(0, i + 1, (i + 1) % 10 + 1) for i in range(10)][::1], rgb('ffe28a'), .5, .9, 'lid'); t.add(star, [(0, (i + 1) % 10 + 1, i + 1) for i in range(10)], rgb('ffe28a'), .5, .9, 'lid')
def comet(t):
    """falls head first along +z"""
    t.ball((0, 0, 0), (.20, .20, .24), lambda U, A, V: mix(rgb('ffd27a'), rgb('fff6d8'), U), 3, glow=1.); n = 12; u = np.linspace(0, 1, n); t.loft(np.stack([.10 * np.sin(u * 7) * u, 0 * u, -.05 - 3.2 * u], 1), .19 * (1 - u) ** 1.2 + .003, None, lambda U, A, V: mix(rgb('ffd98a'), rgb('ff8a5c'), U), 10, glow=1.)
    for i in range(7): a = i * 2.4; t.ball((math.cos(a) * .25, math.sin(a) * .25, -.7 - .42 * i), .05 - .004 * i, rgb('ffe9b0'), 1, glow=1.)
def stump(t):
    t.loft([(0, -.06, 0), (0, .02, 0), (0, .12, 0), (0, .36, 0), (0, .385, 0)], [.40, .34, .285, .27, .25], None, lambda U, A, V: mix(mix(rgb('5b4028'), rgb('8b6644'), noise(V * np.array([4, .6, 4]), 5, 2)), rgb('6f8f45'), smooth(.55, .8, noise(V, 4, 9)) * (U < .7) * .7), 16, up=(0, 0, 1)); t.loft([(0, .384, 0), (0, .392, 0)], [.25, .235], None, rgb('8b6644'), 16, up=(0, 0, 1))
    for r in (.23, .165, .10, .04): t.loft([(0, .386, 0), (0, .392 + (.24 - r) * .02, 0)], [r, r - .005], None, rgb('d9b27c') if r in (.23, .10) else rgb('c1935c'), 16, up=(0, 0, 1))
def letter(t):
    pap = lambda U, A, V: mix(rgb('efe2c4'), rgb('fff8e6'), noise(V, 6, 1)); t.loft([(0, y, 0) for y in (0, .006, .014, .02)], [.165, .17, .17, .165], [.112, .117, .117, .112], pap, 24, sq=.16, up=(0, 0, 1))
    for s in (-1, 1): t.loft([(s * .165, .021, .11), (0, .023, -.012)], .003, None, rgb('c9b58c'), 4)
    t.loft([(0, .02, -.01), (0, .03, -.01), (0, .034, -.01)], [.036, .034, .02], None, rgb('c2402f'), 14, up=(0, 0, 1), shine=.5); t.ball((0, .036, -.01), (.014, .004, .014), rgb('8f2a1f'), 1)
def letter_box(t):
    t.loft([(0, -.15, 0), (0, 0, 0), (.01, .4, 0), (0, .74, 0)], [.058, .055, .046, .048], None, lambda U, A, V: mix(rgb('7b5533'), rgb('b0834f'), noise(V * np.array([3, .5, 3]), 8, 2)), 10, up=(0, 0, 1)); a = lambda V: mix(rgb('3f7f86'), rgb('63a9aa'), noise(V, 5, 3))
    z = np.array([-.24, -.23, 0, .23, .24]); t.loft(np.stack([0 * z, 0 * z + .86, z], 1), [.13, .148, .15, .148, .13], [.125, .142, .145, .142, .125], lambda U, A, V: a(V), 26, sq=.62, shine=.2); t.loft([(0, .86, .236), (0, .86, .252)], [.12, .112], [.115, .107], rgb('f0e3c2'), 24, sq=.62); t.loft([(-.05, .90, .254), (.05, .90, .254)], .008, None, rgb('3b2a1c'), 6); t.ball((0, .82, .262), .016, rgb('d1a748'), 2, shine=.8)
    t.pivot['flag'] = (.155, .87, .02); t.loft([(.155, .86, .02), (.162, 1.10, .02)], .009, None, rgb('d1a748'), 7, up=(0, 0, 1), node='flag', shine=.7); t.sheet(lambda u, v: (.163 + .008 * math.sin(u * 6), 1.0 + .10 * v - .012 * u, .02 - .15 * u * (1 - .25 * abs(v - .5) * 2)), lambda u, v: mix(rgb('d8452f'), rgb('ef7a54'), u), 6, 4, node='flag'); t.ball((0, 0, 0), (.13, .05, .12), rgb('8a8782'), 2, 4, .2); t.ball((.1, 0, .06), (.07, .05, .06), rgb('a09b92'), 2, 6, .2)
def moss_host(t):
    """Old Ember and the two little ones: a heap of moss with a seed that glows on a stalk"""
    r = np.random.default_rng(12); P, N, U, C = [], [], [], []; t.ball((0, .34, 0), (.30, .31, .29), lambda U_, A, V: mix(rgb('3f5a2b'), rgb('6d8a3c'), U_), 3, 2, .06)
    for k in range(210):
        z = 1 - 1.75 * (k + .5) / 210; a = k * 2.39996; h = math.sqrt(1 - z * z); d = np.array([math.cos(a) * h, z, math.sin(a) * h])
        if d[2] > .60 and -.45 < d[1] < .52: continue                                        # the face stays free
        p = np.array([0, .34, 0]) + d * np.array([.335, .345, .325]); lean = d + r.uniform(-.4, .4, 3); lean /= np.linalg.norm(lean); x = np.cross(lean, (0, 1., 0) if abs(lean[1]) < .95 else (1., 0, 0)); x /= np.linalg.norm(x); y = np.cross(lean, x); q = r.uniform(0, TAU); x, y = x * math.cos(q) + y * math.sin(q), y * math.cos(q) - x * math.sin(q)
        w = r.uniform(.10, .15); tile = r.integers(0, 4); e = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; cr = [p + (x * i + y * j) * w - lean * .03 * (i * i + j * j) for i, j in e]; cu = [((tile % 2) * .5 + (i * .5 + .5) * .5, (tile // 2) * .5 + (j * .5 + .5) * .5) for i, j in e]; lit = .5 + .5 * d[1]
        for o in (0, 1, 2, 0, 2, 3): P.append(cr[o]); N.append(d); U.append(cu[o]); C.append((.5 + .5 * lit, r.uniform() * 0 + k / 210, 1, 1))
    t.ball((0, .335, .20), (.17, .15, .11), lambda U_, A, V: mix(rgb('c9a878'), rgb('ecd2a2'), U_), 3, 3); t.eyes(.075, .375, .285, .036, out=.16); t.ball((0, .325, .312), (.022, .017, .014), rgb('8a5a3c'), 2, shine=.4); t.loft([(-.04, .29, .30), (0, .277, .305), (.04, .29, .30)], .006, None, rgb('6b432b'), 6)
    for s in (-1, 1): t.ball((s * .11, .02, .06), (.075, .045, .10), rgb('7a5434'), 2, 3, .05); t.loft([(s * .27, .33, .04), (s * .36, .27, .09), (s * .38, .19, .14)], [.03, .024, .03], None, rgb('7a5434'), 8); t.ball((s * .12, .315, .278), (.03, .016, .012), rgb('e59a7a'), 1); t.loft([(s * .04, .427, .30), (s * .08, .44, .295), (s * .115, .425, .275)], [.007, .012, .004], None, rgb('f1ead8'), 6)
    t.pivot['seed'] = (0, .62, 0); t.loft([(0, .60, 0), (.02, .74, .02), (.0, .86, .07), (-.02, .90, .15)], [.018, .013, .010, .008], None, rgb('6b8a3a'), 8, node='seed'); t.ball((-.02, .855, .165), (.052, .066, .052), rgb('ffcf6b'), 3, glow=1., node='seed'); t.loft([(-.02, .905, .16), (-.02, .925, .155)], [.036, .01], None, rgb('7a5434'), 10, up=(0, 0, 1), node='seed')
    for a in (.3, 2.6): t.sheet(lambda u, v, a=a: (.02 + math.cos(a) * u * .13 - math.sin(a) * (v - .5) * .08 * math.sin(math.pi * (.1 + .85 * u)), .72 + .05 * math.sin(u * 3), .02 + math.sin(a) * u * .13 + math.cos(a) * (v - .5) * .08 * math.sin(math.pi * (.1 + .85 * u))), lambda u, v: mix(rgb('5b8a3a'), rgb('a7cc5c'), u), 6, 4, node='seed')
    return [np.array(q, float) for q in (P, N, U, C)]


ALL = {f.__name__.rstrip('_'): f for f in (button_minnow, lantern_carp, slow_perch, moustache_fish, boot, campfire_moth, blue_hour_butterfly, polite_wasp, acorn_beetle, fire_ring_stone, probe_screw, root_like_you, cabin_nail, branch, stone, apple, mushroom, shell, acorn, feather, crack, mound, net, rod, spade, float_, comet_box, comet, stump, letter, letter_box, moss_host)}
if __name__ == '__main__':
    for n, f in ALL.items():
        if len(sys.argv) < 2 or n in sys.argv[1:]: t = Thing(); leaf = f(t); t.save(n, leaf)
