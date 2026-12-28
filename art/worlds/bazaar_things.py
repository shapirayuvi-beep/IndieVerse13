"""Life round Bazaar: three kinds of cactus with real ribs and spines, a patched tent, a mesa undercut by the wind, a well under a little roof, a shade sail on three poles, rugs and
jars for sale, and dry thorn bushes."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
reset(); R = random.Random(29); made, high = [], []
sandst = rock('sandstone', '#cf9560', '#8f5a3a', '#eec48e', moss='#dcb47a', moss2='#eed09a', bump=.018, scale=1.0, bands=('#a65f3c', .8), lichen='#e6cda2').m; carved = stone('carved', '#b98a5e', '#7d5439', '#dcb68a', bump=.008, mossy=False).m; roof = stone('rooftile', '#b2553a', '#6f3224', '#d58a5e', lichen='#d9bd8c', bump=.006, mossy=False).m
oak = wood('oldwood', '#7a5236', '#3a261a', '#a87c52', bump=.008).m; rope = wood('rope', '#b39a6c', '#7a633f', '#d6c193', bump=.003).m; dry = wood('thorn', '#8f7a58', '#54452f', '#b7a27a', bump=.003).m; fe = iron('iron', '#39322f', '#8a7c70', '#8a4d2c').m; bloom_ = flat('bloom', '#d2607a', .7).m; spine = flat('spine', '#e2d4a6', .7).m
CL = [cloth('brick', '#b04a38').m, cloth('linen', '#e6d2a8').m, cloth('violet', '#6a4c8c').m, cloth('ochre', '#d09a44').m]
cac = Paint('cactus'); a_ = cac.noise(2.2, detail=5); b_ = cac.noise(26, detail=3, off=4); q_ = cac.mix(cac.ramp(a_, .35, .65), lin('#4f6f45'), lin('#7f9a58')); q_ = cac.mix(cac.math('MULTIPLY', cac.val('part'), .8), q_, lin('#a9b878')); q_ = cac.mix(cac.math('MULTIPLY', cac.val('moss'), .8), q_, lin('#a08a5c')); cac.col = cac.scale(q_, cac.math('MULTIPLY_ADD', b_, .6, .7)); cac.height, cac.depth, cac.rough = b_, .004, .6; cac = cac.m
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def add_(nm, o, h=None, **tags): made.append((nm, o, {}, tags)); high.append(h if h is not None else dup(o))


def limb(P, pts, rad, ribs):
    """a ribbed stem along a line of points: (distance, how far up the rib, along)"""
    best = np.full(len(P), 9.0); rib = np.zeros(len(P)); al = np.zeros(len(P)); s0 = 0.0
    for (a, b), (r0, r1) in zip(zip(pts, pts[1:]), zip(rad, rad[1:])):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); t = (b - a) / L; u = np.clip((P - a) @ t / L, 0, 1); q = P - a - u[:, None] * (b - a); r = np.linalg.norm(q, axis=1); ax = np.cross(t, (0.31, .95, .12)); ax /= np.linalg.norm(ax); ay = np.cross(t, ax); an = np.arctan2(q @ ay, q @ ax); k = np.abs(np.cos(an * ribs / 2)); d = r - (r0 + (r1 - r0) * u) * (.84 + .16 * k ** .7); n = d < best; best = np.where(n, d, best); rib = np.where(n, k, rib); al = np.where(n, s0 + u * L, al); s0 += L
    return best, rib, al


def cactus(nm, limbs, lo, hi, tris, flowers, seed):
    def f(P):
        d = np.full(len(P), 9.0)
        for pts, rad, ribs in limbs: d = add(d, limb(P, pts, rad, ribs)[0], .05)
        return d
    c = Clay(f, lo, hi, .045 if FAST else .024); V = c.V.copy(); D = [limb(V, *l) for l in limbs]; w = np.argmin([d[0] for d in D], axis=0); rib = np.choose(w, [d[1] for d in D]); c.push(fb(V, 3, 3, seed) * .008); h = c.done(cac, seed, part=np.clip((rib - .86) * 7, 0, 1), moss=np.clip((.35 - V[:, 2]) * 2 + .5 * fb(V, 2, 2), 0, 1), deep=np.zeros(len(V))); P = []; N = c.nrm(); rn = np.random.default_rng(seed); idx = np.flatnonzero((rib > .985) & (V[:, 2] > .15)); pick = []
    for i in rn.permutation(idx):
        if len(pick) >= 46: break
        if all(np.linalg.norm(V[i] - V[j]) > .17 for j in pick): pick.append(i)
    for i in pick:
        for k in range(2): n = N[i] + rn.normal(0, .35, 3); P.append(tube([V[i] - N[i] * .01, V[i] + n * .055, V[i] + n * .115], [.007, .005, .001], spine, sides=3))
    for x, y, z in flowers: P += [slab((.07, .014, .14), bloom_, at(x, y, z, rz=k * 72) @ at(0, -.05, .05, rx=38), cuts=(1, 0, 1), edge=0) for k in range(5)] + [ball((.04, .04, .04), spine, at(x, y, z + .03), seg=6)]
    add_(nm, join([low_from(h, tris, nm)] + [dup(q) for q in P]), join([h] + P), size=2.6, near=10)
cactus('cactus_a', [([(0, 0, -.2), (.03, 0, 1.2), (0, .02, 2.6)], [.30, .32, .24], 11), ([(.1, 0, 1.0), (.55, .03, 1.05), (.72, .04, 1.35), (.72, .02, 2.0)], [.14, .18, .19, .15], 8), ([(-.1, 0, 1.35), (-.45, -.05, 1.42), (-.58, -.06, 1.7), (-.58, -.04, 2.15)], [.12, .15, .16, .13], 8)], (-1, -.6, -.3), (1.2, .7, 3), 1150, [(0, .02, 2.83), (.72, .02, 2.14)], 1)
cactus('cactus_b', [([(0, 0, .05), (0, 0, .45)], [.46, .44], 16), ([(.62, .2, 0), (.64, .2, .22)], [.24, .23], 12), ([(-.45, .42, 0), (-.46, .43, .14)], [.18, .17], 11)], (-1, -.8, -.4), (1.2, 1, 1.2), 850, [(.05, 0, .88), (-.12, .05, .86), (.64, .2, .44)], 2)
def pads(P):
    d = np.full(len(P), 9.0)
    for c_, r, h_, rx, rz in PAD: Q = (P - c_) @ np.array(at(ry=rx, rz=rz).to_3x3()); d = add(d, ell(Q, (0, 0, 0), (r, .085, h_)), .03)
    return d
PAD = [((0, 0, .45), .38, .55, 0, 0), ((-.34, .02, 1.18), .30, .42, -24, 15), ((.36, -.02, 1.12), .28, .38, 28, -20), ((-.62, .06, 1.80), .22, .31, -18, 25), ((.10, .03, 1.42), .22, .34, 6, 60), ((.72, -.06, 1.58), .19, .27, 34, -10)]; c = Clay(pads, (-1.2, -.6, -.2), (1.2, .6, 2.4), .04 if FAST else .022); V = c.V.copy(); c.push(fb(V, 4, 3) * .008); h = c.done(cac, 5, moss=np.clip((.4 - V[:, 2]) * 2, 0, 1)); P = []; N = c.nrm(); rn = np.random.default_rng(3)
for i in rn.choice(np.flatnonzero(np.abs(N[:, 1]) > .8), 60): n = N[i] + rn.normal(0, .3, 3); P.append(tube([V[i], V[i] + n * .05, V[i] + n * .09], [.007, .005, .001], spine, sides=3))
P += [ball((.05, .05, .08), bloom_, Matrix.Translation(p), seg=7) for p in ((-.70, .06, 2.12), (-.52, .1, 2.12), (.12, .03, 1.78), (.86, -.08, 1.82), (-.52, .0, 1.56))]; add_('cactus_c', join([low_from(h, 800, 'cp')] + [dup(q) for q in P]), join([h] + P), size=2.2, near=9); tick('cactus')

# ---------------------------------------------------------------- the mesa, 11 m high at scale 1
def mesa(P):
    x, y, z = P.T; a = np.arctan2(y, x); r = np.hypot(x, y); lay = z + .5 * fb(P * (.12, .12, .06), 1, 2, 3); s = np.floor(lay / .95); f = lay / .95 - s; sh = np.sin(s * 12.9898) * 43.758; sh = sh - np.floor(sh); w = 4.6 + .5 * np.sin(a * 2 + 1) + .35 * np.sin(a * 5) - 1.0 * np.exp(-((z - 2.6) / 1.5) ** 2) + 3.2 * np.clip((1.6 - z) / 2.4, 0, 1) ** 1.7 - .5 * np.clip((z - 8.6) / 2, 0, 1); d = r - w - (sh - .5) * .75 + .24 * np.exp(-(np.minimum(f, 1 - f) / .09) ** 2) - .7 * fb(P * (1, 1, .22), .30, 3, 6); d = np.maximum(d * .8, z - 11 - .5 * fb(P, .25, 2, 4)); t = np.hypot(x - 6.6, y + 1.6); return np.minimum(d, np.maximum((t - 1.15 - .5 * np.clip((1.5 - z) / 2, 0, 1) - .5 * np.clip((z - 5.2) / 1.2, 0, 1) - (sh - .5) * .4 - .3 * fb(P, .5, 2, 8)) * .8, np.maximum(z - 6.9, -z - 1)))
c = Clay(mesa, (-9.5, -9.5, -1), (9.8, 9.5, 12), .22 if FAST else .12); V = c.V.copy(); c.chip(.9, .7, .18, 3, smooth=4); c.push(fb(V, 1.0, 4, 2) * .06 + fb(V * (1, 1, 6), .6, 3, 5) * .05); sh = c.shade(22); N = c.nrm(); h = c.done(sandst, 1, moss=np.clip(N[:, 2] - .45, 0, 1) * 1.1 + np.clip((.9 - V[:, 2]) / 1.5, 0, .8), deep=np.clip(sh * 4, -1, 1)); add_('bazaar_mesa', low_from(h, 3600, 'mesa'), h, size=14, near=30); tick('mesa')
for i, (nm, sz) in enumerate((('sand_rock', (1.5, 1.1, .85)), ('sand_rock_b', (1.0, .9, 1.35)))):
    def f(P): lay = P[:, 2] + .2 * fb(P, .5, 2, i); s = np.floor(lay / .26); q = lay / .26 - s; sh = np.sin(s * 12.9 + i) * 43.7; sh = sh - np.floor(sh); d = ell(P, (0, 0, sz[2] * .35), sz) - (sh - .5) * .17 + .06 * np.exp(-(np.minimum(q, 1 - q) / .12) ** 2) - .22 * fb(P, .9, 3, 4 + i); return np.minimum(d, ell(P, (sz[0] * 1.05, -.3, .1), (.5, .42, .42)) - .1 * fb(P, 2, 2, 5))
    c = Clay(f, (-2.4, -2, -.5), (2.8, 2, 2.4), .06 if FAST else .034); V = c.V.copy(); c.chip(.30, .7, .05, 3 + i, smooth=3); c.push(fb(V, 2.5, 4) * .015); sh = c.shade(14); N = c.nrm(); h = c.done(sandst, i + 3, moss=np.clip(N[:, 2] - .5, 0, 1) * .8 + np.clip((.25 - V[:, 2]) * 2, 0, .8), deep=np.clip(sh * 9, -1, 1)); add_(nm, low_from(h, 700, nm), h, size=2.6, near=10)

# ---------------------------------------------------------------- cloth and wood
def drape(fn, m, nu, nv, seed, thick=.02):
    bm = bmesh.new(); g = [[bm.verts.new(fn(u / nu, v / nv)) for u in range(nu + 1)] for v in range(nv + 1)]
    for v in range(nv):
        for u in range(nu): bm.faces.new((g[v][u], g[v][u + 1], g[v + 1][u + 1], g[v + 1][u]))
    thicken(bm, thick); return finish(bm, m, None, seed)
P = [tube([(0, 0, -.2), (.02, 0, 1.6), (0, 0, 3.75)], [.10, .085, .06], oak, sides=7, rough=.012), ball((.12, .12, .14), fe, at(0, 0, 3.78), seg=9)]
for i in range(8):
    a0, a1 = [(i + e) / 8 * math.tau - math.pi / 2 + math.pi / 8 for e in (0, 1)]
    if i == 7:            # the opening: two flaps tied back
        for q0, q1, k in ((a0, a0 + .20, 1), (a1 - .20, a1, -1)): P.append(drape(lambda u, v: ((.14 + 2.35 * v ** .85) * math.cos(q0 + (q1 - q0) * u), (.14 + 2.35 * v ** .85) * math.sin(q0 + (q1 - q0) * u), 3.4 - 3.4 * v ** 1.12 + .02), CL[1], 2, 8, i + k))
        continue
    P.append(drape(lambda u, v: ((.12 + 2.35 * v ** .85 - .16 * math.sin(u * math.pi) * v) * math.cos(a0 + (a1 - a0) * u), (.12 + 2.35 * v ** .85 - .16 * math.sin(u * math.pi) * v) * math.sin(a0 + (a1 - a0) * u), 3.45 - 3.45 * v ** 1.12), CL[(0, 1)[i % 2]], 4, 8, i)); P.append(tube([(2.40 * math.cos(a0), 2.40 * math.sin(a0), .25), (3.0 * math.cos(a0), 3.0 * math.sin(a0), -.15)], .018, rope, sides=4)); P.append(slab((.07, .07, .45), oak, at(3.0 * math.cos(a0), 3.0 * math.sin(a0), -.02), cuts=(0, 0, 1), edge=.01))
P += [slab((.5, .015, .45), CL[3], at(1.02, -1.02, 1.55, rz=45, rx=-32), seed=3, cuts=(2, 0, 2), edge=0), drape(lambda u, v: ((u - .5) * 1.2, -2.0 - v * 1.5, .05 + .02 * math.sin(u * 9)), CL[2], 6, 6, 4), ball((.34, .24, .14), CL[0], at(.5, -.9, .16), seg=10), ball((.30, .24, .13), CL[3], at(-.55, -.8, .15), seg=10)]; add_('market_tent', join(P), size=5, near=16)
P = [slab((.52, .34, .36), carved, at(math.cos(a) * .92, math.sin(a) * .92, zz, rz=math.degrees(a) + 90), seed=int(a * 9 + zz * 9), cuts=(1, 1, 1), edge=.05, rough=.02) for j, zz in enumerate((.05, .40, .72)) for a in [(i + .5 * (j % 2)) / 11 * math.tau for i in range(11)]] + [slab((.13, .13, 2.5), oak, at(s * 1.05, 0, 1.45, ry=s), seed=s + 3, cuts=(1, 1, 4), edge=.02, rough=.012) for s in (-1, 1)] + [tube([(-1.15, 0, 1.95), (1.35, 0, 1.95)], .06, oak, sides=7), tube([(1.35, 0, 1.95), (1.35, .25, 1.75), (1.55, .25, 1.75)], .03, fe, sides=5), lathe([(.02, 0), (.13, 0), (.13, .5), (.02, .5)], rope, at(-.25, 0, 1.95, ry=90), sides=9, rough=.012), tube([(0, -.12, 1.9), (0, -.12, 1.25)], .018, rope, sides=4), lathe([(.02, .82), (.16, .83), (.20, 1.15), (.17, 1.15), (.14, .86)], oak, at(0, -.12, 0), sides=11)]
for s in (-1, 1): P += shingles(oak, at(0, 0, 2.12) @ at(rz=0 if s < 0 else 180) @ at(0, -.83, 0) @ at(rx=-52), 2.9, 1.05, seed=70 + s, rows=4, wmin=.22, wmax=.36, thick=.035)
add_('market_well', join(P), size=3.2, near=12)
C3 = [Vector(p) for p in ((-3.4, -.6, 3.9), (3.3, -1.5, 3.4), (.4, 3.2, 4.4))]; sail = lambda u, v: tuple((C3[0] * (1 - u) + C3[1] * u) * (1 - v) + C3[2] * v - Vector((0, 0, 1.0 * 4 * v * (1 - v) * .5 + .9 * u * (1 - u) * (1 - v) * 1.4)) + Vector((0, .35 * math.sin(u * math.pi) * (1 - v), 0))); P = [drape(sail, CL[3], 10, 8, 1)] + [tube([(p.x * 1.10, p.y * 1.10, -.5), (p.x * 1.10, p.y * 1.10, 2), (p.x * 1.06, p.y * 1.06, p.z + .2)], [.11, .09, .07], oak, seed=i, sides=7, rough=.012) for i, p in enumerate(C3)] + [slab((.7, .015, .6), CL[0], Matrix.Translation(Vector(sail(.55, .35)) + Vector((0, 0, .03))) @ at(rx=90 + 14, rz=20), seed=5, cuts=(2, 0, 2), edge=0)]; add_('market_sail', join(P), size=7, near=18)
P = [drape(lambda u, v: ((u - .5) * 2.6, (v - .5) * 1.7, .07 + .015 * math.sin(u * 14) + .012 * math.sin(v * 11)), CL[0], 8, 6, 1), drape(lambda u, v: ((u - .5) * 2.1, (v - .5) * 1.2, .098 + .015 * math.sin(u * 14 * .8 + .7)), CL[2], 8, 5, 2), tube([(-1.45, .72, .22), (-.2, .95, .24), (1.2, .75, .22)], .15, CL[3], sides=9, rough=.01), tube([(-1.1, .85, .47), (.9, .9, .47)], .12, CL[1], sides=9, rough=.01)]
for x, y, r_, hj, m in ((-.8, -.25, .22, .5, roof), (-.25, .05, .30, .72, carved), (.4, -.2, .20, .62, roof), (.85, .15, .26, .45, carved), (.15, -.5, .13, .28, roof)): P.append(lathe([(r_ * .55, .1), (r_ * .95, .1 + hj * .30), (r_, .1 + hj * .55), (r_ * .58, .1 + hj * .84), (r_ * .50, .1 + hj * .92), (r_ * .72, .1 + hj), (r_ * .5, .1 + hj * .96)], m, at(x, y, 0), sides=13, rough=.006))
add_('market_rug', join(P), size=2.8, near=9)
P = []
for i in range(15):
    a, e = i * 2.4, .4 + .9 * ((i * .37) % 1); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); L = .7 + .35 * ((i * .61) % 1); p1, p2 = d * L * .5 + Vector((0, 0, .06)), d * L + Vector((.06 * math.sin(i), .06 * math.cos(i), .02)); P.append(tube([(0, 0, -.05), p1, p2], [.026, .017, .006], dry, seed=i, sides=4)); P += [tube([p1.lerp(p2, t), p1.lerp(p2, t) + Vector((math.cos(a + s * 1.3), math.sin(a + s * 1.3), .7)) * .22], [.011, .003], dry, sides=3) for t, s in ((.1, 1), (.4, -1), (.7, 1))]
add_('thorn_bush', join(P), size=1.4, near=7); tick('all')
if os.environ.get('ART_LOOK'):
    for i, (h, p) in enumerate(zip(high, ((-12, 0), (-9, 0), (-6, 0), (6, 4), (-12, -4), (-8, -4), (-2, -4), (3.5, -4), (11, -5), (-12, 4), (-6.5, 4)))): h.data.transform(Matrix.Translation((p[0], 0, p[1])))
    look(join(high), 'bazaar_things', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'bazaar_things', 2048, aodist=.7, high=high, reach=.09, reviews=False)
