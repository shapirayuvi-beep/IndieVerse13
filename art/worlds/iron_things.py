"""Ironpeak's games ground: the door in the cleft, ember braziers, torn banners, a rack of blunt sport blades, a practice post that has taken many knocks, old stone seats,
six-sided columns and broken red rock."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from sculpt import _G
from inside import glows
reset(); R = random.Random(5); made, high = [], []; oak = wood('oak', '#6a4532', '#2f1f19', '#9a7450', bump=.008).m; pale = wood('ash', '#a8845c', '#5f4632', '#cdb088', bump=.006).m; fe = iron('iron', '#38343a', '#8b8488', '#7a4326').m; br = iron('brass', '#8a6a34', '#e0bd72', '#4c7264', rusty=.4, metal=.8, bump=.003).m
red = rock('redrock', '#9a4d38', '#6b3329', '#c37a55', moss='#a9663f', moss2='#c48a57', bump=.022, scale=1.5, bands=('#c08a62', 1.3), lichen='#c9a57e').m; cream = cloth('cream', '#e3d3b2', '#c2ab84').m; wine = cloth('wine', '#6e2438', '#521a2a').m; gold = cloth('goldcloth', '#c0913f').m; le = leather('strap', '#5a3626').m; rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004).m
plainm = bpy.data.materials.new('plain')
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def add_(nm, o, h=None, parts=None, **tags): made.append((nm, o, parts or {}, tags)); high.append(h if h is not None else dup(o))

# the door in the cleft
P, G = [], []
for s in (-1, 1): P.append(slab((.28, .32, 3.5), oak, at(s * 1.36, -.1, 1.6, ry=s * 1.4), seed=3 + s, cuts=(1, 1, 6), edge=.03, rough=.018, chips=.05))
P.append(slab((3.1, .36, .32), oak, at(0, -.1, 3.42, ry=-1), seed=5, cuts=(7, 1, 1), edge=.03, rough=.018, chips=.05, grain='x'))
for s, turn in ((-1, -14), (1, 0)):
    H = Matrix.Translation((s * 1.2, -.02, 0)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    for i in range(4): w = .295; P.append(slab((w - .01, .07, 3.12), oak, H @ at(-s * (w / 2 + i * w), 0, 1.62), seed=20 + i + s * 5, cuts=(1, 0, 8), edge=.01, rough=.006, chips=.04))
    for z in (.55, 1.65, 2.7): P.append(slab((1.12, .024, .13), fe, H @ at(-s * .57, -.048, z), seed=30 + int(z * 3), cuts=(6, 0, 1), edge=.006, rough=.007, grain='x')); P += [lathe([(.032, 0), (.026, .018), (.008, .028)], br, H @ at(-s * (.14 + j * .28), -.06, z, rx=90), sides=7) for j in range(4)]
    P.append(tube([(-s * 1.02 + math.sin(a) * .11, -.10, 1.38 + math.cos(a) * .11) for a in [k / 12 * math.tau for k in range(13)]], .018, br, H, sides=5))
G.append((slab((2.5, .02, 3.2), plainm, at(0, .2, 1.6)), '#ff7a2a', '#ffc26a')); add_('iron_door', join(P), parts=dict(glow=glows(G)), size=3.6, near=14, lamps='0 -.6 2.4')

# an ember brazier: a beaten bowl on three legs
P = [lathe([(.06, .78), (.20, .80), (.38, .92), (.47, 1.12), (.49, 1.16), (.45, 1.16), (.36, .98), (.05, .92)], fe, sides=18, rough=.012, seed=3)]; G = []
for i in range(3): a = i * 2.094 + .4; P.append(tube([(math.cos(a) * .42, math.sin(a) * .42, 1.10), (math.cos(a) * .30, math.sin(a) * .30, .70), (math.cos(a) * .22, math.sin(a) * .22, .45), (math.cos(a) * .42, math.sin(a) * .42, -.06)], [.03, .034, .034, .04], fe, seed=i, sides=6))
P.append(tube([(math.cos(a) * .235, math.sin(a) * .235, .47) for a in [k / 14 * math.tau for k in range(15)]], .02, fe, sides=5)); coal = flat('coal', '#241b1a', .9).m
for i in range(16): a = i * 2.4; r = .08 + .30 * (i % 5) / 5; o = slab((.15, .13, .12), coal if i % 3 else plainm, at(math.cos(a) * r, math.sin(a) * r, 1.10 + .05 * (i % 2), rx=i * 40, ry=i * 23), seed=i, cuts=(1, 1, 1), edge=.03, rough=.02); (P if i % 3 else G).append(o if i % 3 else (o, '#ff5a1c', '#ffb04a'))
for i, (x, y, h) in enumerate(((0, 0, .62), (.13, .08, .42), (-.14, .05, .46), (.03, -.14, .36), (-.08, .16, .3))): G.append((tube([(x, y, 1.08), (x * 1.2 + .03, y, 1.08 + h * .4), (x * .7 - .03, y, 1.08 + h * .75), (x * .5 + .02, y, 1.08 + h)], [.10, .085, .045, .004], plainm, sides=6), '#ffb03a', '#ff5a1e'))
add_('iron_brazier', join(P), parts=dict(glow=glows(G)), size=1.5, near=9, lamps='0 0 1.4')

# banners: heavy cloth, sun-bleached and torn along the foot, with a small sword that is never a cross
def banner(nm, col, trim, seed):
    P = [tube([(0, 0, -.8), (.03, 0, 1.6), (-.03, 0, 3.6), (.02, 0, 5.5)], [.10, .085, .075, .06], oak, seed=seed, sides=8, rough=.014), tube([(-.72, 0, 5.12), (0, 0, 5.2), (.72, 0, 5.1)], .042, oak, sides=6, rough=.006), lathe([(.07, 5.45), (.10, 5.52), (.05, 5.62), (.075, 5.68), (.005, 5.95)], br, sides=9)]; rn = np.random.default_rng(seed); r, c = 26, 14; bm = bmesh.new(); V = {}
    foot = .0 + .32 * rn.random(c + 1) + .22 * np.abs(np.linspace(-1, 1, c + 1))
    for i in range(r + 1):
        for j in range(c + 1): t, u = i / r, j / c * 2 - 1; L = 3.3 - foot[j]; V[i, j] = bm.verts.new((u * (.60 - .05 * t) + .02 * math.sin(t * 9 + seed), -.24 - (.11 * math.sin(t * 5.2 + u * 1.6 + seed) + .05 * math.sin(u * 7 + t * 3)) * t ** .8, 5.12 - t * L))
    fs = [[], []]
    for i in range(r):
        for j in range(c):
            if (i, j) in {(15 + seed, 4), (16 + seed, 4), (16 + seed, 5), (21, 9 + seed), (22, 9 + seed)}: continue
            q = bm.faces.new((V[i, j], V[i, j + 1], V[i + 1, j + 1], V[i + 1, j])); q.material_index = int(j in (0, c - 1) or i < 1); q.smooth = True
    ex = bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.02); me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('b', me); bpy.context.collection.objects.link(o); n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); a = me.attributes.new('gco', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', co)
    for k, v in (('part', .4), ('moss', 0.)): a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(n, v, np.float32))
    me.materials.append(col); me.materials.append(trim); P.append(o); D = [(0, -.55), (.15, -.12), (.09, .22), (.32, .5), (.08, .36), (.055, .62), (0, .7), (-.055, .62), (-.08, .36), (-.32, .5), (-.09, .22), (-.15, -.12)]; bm = bmesh.new(); f = [bm.verts.new((x, 0, z)) for x, z in D]; bm.faces.new(f); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.03); P.append(finish(bm, gold, at(0, -.36, 3.75), seed)); P += [tube([(s * .5, .045, 5.2), (s * .5, -.16, 5.18), (s * .5, -.24, 5.08), (s * .5, .05, 5.06), (s * .5, .045, 5.2)], .016, rope, sides=4) for s in (-1, 0, 1)]; add_(nm, join(P), size=5, near=13)
banner('iron_banner_a', wine, cream, 1); banner('iron_banner_b', cream, wine, 2)

# the rack: wooden and blunt metal practice blades with round tips
P = [slab((.12, .14, 1.35), oak, at(s * .95, 0, .5, ry=-s * 3), seed=6 + s, cuts=(1, 1, 3), edge=.012, rough=.008, chips=.03) for s in (-1, 1)] + [slab((2.2, .10, .10), oak, at(0, y, z), seed=9 + i, cuts=(5, 1, 1), edge=.012, rough=.008, grain='x') for i, (y, z) in enumerate(((0, .98), (-.10, .30)))]
for i in range(5):
    M = at(-.72 + i * .36, -.15, .12, rx=-9, ry=R.uniform(-4, 4)); m = (pale, fe)[i % 2]; P += [slab((.095, .035, .95), m, M @ at(0, 0, .52), seed=i, cuts=(1, 0, 4), edge=.014, rough=.003), ball((.05, .024, .05), m, M @ at(0, 0, .04), seg=8), tube([(0, 0, 1.0), (0, 0, 1.28)], .03, le, M, sides=7, rough=.003), ball((.045,) * 3, br if i % 2 else pale, M @ at(0, 0, 1.31), seg=8)]; P.append(tube([(-.17, 0, 1.08), (-.08, 0, 1.0), (.08, 0, 1.0), (.17, 0, 1.08)], .024, br if i % 2 else pale, M, sides=6))
add_('iron_rack', join(P), size=2, near=8)

# the practice post: rope, straw and a very patient painted face
P = [tube([(0, 0, -.5), (.02, 0, .8), (-.02, 0, 1.9)], [.15, .14, .12], oak, seed=8, sides=10, rough=.02), tube([(-.62, 0, 1.32), (0, 0, 1.38), (.62, 0, 1.30)], .06, oak, seed=9, sides=7, rough=.01), tube([(math.cos(t) * .165, math.sin(t) * .165, .72 + t * .0125) for t in np.linspace(0, 44, 110)], .028, rope, sides=4), ball((.21, .20, .23), cream, Matrix.Translation((0, 0, 2.02)), seg=14, rough=.01)]
P += [tube([(-.10, -.19, 2.08), (-.05, -.205, 2.05)], .012, le, sides=4), tube([(.05, -.205, 2.05), (.10, -.19, 2.08)], .012, le, sides=4), tube([(-.08, -.19, 1.95), (0, -.208, 1.92), (.09, -.19, 1.96)], .010, le, sides=4), tube([(math.cos(a) * .17, math.sin(a) * .17, 1.84) for a in [k / 12 * math.tau for k in range(13)]], .022, rope, sides=5)]; add_('iron_post', join(P), size=2, near=8)

# stone: a curved seat, a stand of six-sided columns, two broken rocks
def carved(nm, f, lo, hi, tris, step, seed, big=.3, soft=1.0, **tags):
    c = Clay(f, lo, hi, step * (1.7 if FAST else 1)); V = c.V.copy(); c.chip(big, .7 * soft, big * .13, seed, smooth=3); N = c.nrm(); c.push(np.sin((V[:, 2] + fb(V, .8, 3) * .12) * 24) * .008 * (1 - np.abs(N[:, 2])) + (fb(V, 3, 4, seed) * .018 - np.abs(fb(V, 5, 3, 2)) * .016) * soft); sh = c.shade(20); N = c.nrm(); low_ = np.clip((.25 - V[:, 2]) / .3, 0, 1) * .8
    h = c.done(red, seed, moss=np.clip((N[:, 2] - .55) * 2, 0, 1) * .55 + low_, deep=np.clip(sh * 14, -1, 1)); add_(nm, low_from(h, tris, nm), h, **tags)
def seat(P_):
    r = np.hypot(P_[:, 0], P_[:, 1] + 10.0); a = np.arctan2(P_[:, 0], P_[:, 1] + 10.0) * 10; Q = np.column_stack([a, r - 10, P_[:, 2]]); d = box(Q, (0, 0, .05), (1.9, .42, .42), .07); d = np.minimum(d, box(Q, (0, .85, .25), (1.8, .40, .72), .07)); d = cut(d, np.abs(a - .62) - .02, .03); return cut(d, ell(Q, (-1.9, -.3, .5), (.5, .4, .3)) + fb(P_, 3, 2) * .1, .03)
carved('iron_seat', seat, (-2.3, -1.0, -.5), (2.3, 1.6, 1.3), 1500, .04, 3, size=4, near=11)
HEX = [(q * .62 + (r % 2) * .31, r * .54, .9 + 2.4 * math.exp(-((q * .62) ** 2 + (r * .54 - .3) ** 2) / 1.3) * (.65 + .5 * ((q * 7 + r * 5) % 4) / 4)) for r in range(-2, 4) for q in range(-2, 3) if (q * .62) ** 2 + (r * .54) ** 2 < 2.4]
def columns(P_):
    d = np.full(len(P_), 9.0)
    for i, (x, y, h) in enumerate(HEX): X, Y = np.abs(P_[:, 0] - x - .02 * (i % 3) - .05 * P_[:, 2]), np.abs(P_[:, 1] - y); k = np.maximum(np.maximum(X * .866 + Y * .5, Y) - .272, P_[:, 2] - h - .10 * ((i * 3) % 5 - 2) * (P_[:, 0] - x)); k = k + .02 * np.exp(-((P_[:, 2] * 1.4 + i * .37) % 1 - .5) ** 2 / .004); d = np.minimum(d, k)
    return d
carved('iron_columns', columns, (-2.1, -1.8, -.5), (2.4, 2.4, 4.2), 3400, .04, 4, .25, .3, size=4, near=12)
def lump(s):
    off = _G[s * 9 & 255]
    def f(P_):
        d = box(P_ @ np.array(Matrix.Rotation(.3 * s, 3, 'Z') @ Matrix.Rotation(.2, 3, 'X')), (0, 0, .3), (1.0, .72, .62), .16)
        for k in range(7): n = _G[(s * 31 + k * 17) & 255] * (1, 1, .7); d = cut(d, -plane(P_ - (0, 0, .3), n, .72 + .10 * (k % 3)), .03)
        L = P_[:, 2] / .24 + fb(P_, .6, 2, s) * .8; i = np.floor(L).astype(int); g = L - i; return d - (.07 * _G[(i * 7 + s) & 255][:, 1] - .07 * np.exp(-(np.minimum(g, 1 - g) / .10) ** 2))
    return f
for s, nm in ((1, 'iron_rock_a'), (2, 'iron_rock_b')): carved(nm, lump(s), (-1.6, -1.5, -.6), (1.6, 1.5, 1.4), 1100, .035, s + 5, .3, size=2, near=9)
if os.environ.get('ART_LOOK'): [h.data.transform(Matrix.Translation(((i % 5) * 5, 0, -(i // 5) * 7))) for i, h in enumerate(high)]; look(join(high), 'iron_things', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'iron_things', 2048, aodist=.6, high=high, reach=.06, reviews=False)
