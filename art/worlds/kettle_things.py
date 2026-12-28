"""Kettle's village: two crooked cottages with thick thatch, the windmill and its cloth sails, mushrooms big enough to sit under, stones that somebody balanced, pumpkins, a sheaf of
wheat, a forgotten teacup with flowers in it, straw beehives, a wheelbarrow and the washing."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from inside import glows
reset(); R = random.Random(31); made, high = [], []; plainm = bpy.data.materials.new('plain')
oak = wood('oak', '#6f4a30', '#2e1d14', '#a37a50', bump=.008).m; pale = wood('ash', '#9a7450', '#54392a', '#c4a076', bump=.006).m; shake = wood('shake', '#6a4a35', '#2d1e17', '#97714f', mossy=True).m; blue = wood('bluedoor', '#8a6a4c', '#3b2a20', '#b8946a', paint='#4c6d7e', worn=.5).m; rust = wood('reddoor', '#8a6a4c', '#3b2a20', '#b8946a', paint='#93402c', worn=.5).m
daub = stone('daub', '#d9c39b', '#a88c64', '#ece0c2', bump=.010, mossy=False).m; st = stone('wall', '#8d7a68', '#54463c', '#b5a48e', settled=True, bump=.010).m; straw = fur('thatch', '#a37c42', '#5a3f22', '#d2ab66', bump=.03).m; gold = fur('wheat', '#c0923f', '#8a5f26', '#e6c070', bump=.01).m; fe = iron('iron', '#33302f', '#857d76', '#7a4326').m; clay = stone('claypot', '#a8683f', '#7a4429', '#c68d62', bump=.006, mossy=False).m
sail = cloth('sail', '#dccba6', '#b9a076').m; red = cloth('redcloth', '#a04a34').m; teal = cloth('tealcloth', '#4f7a78').m; rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.003).m; leafm = flat('leafgreen', '#59682f', .8).m; petal_ = flat('petal', '#d98a3a', .7).m
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def add_(nm, o, h=None, parts=None, **tags): made.append((nm, o, parts or {}, tags)); high.append(h if h is not None else dup(o))


# ---------------------------------------------------------------- cottages: 3.6 by 3 m, a stone foot, daub between bent timbers, thatch like a woollen hat
def roof(P, W, D, z0, h, sag, seed):
    """thick thatch: a steep prism with round shoulders, hanging lower at its corners, eyebrows over nothing in particular"""
    x, y, z = P.T; X, Y_ = np.abs(x) , np.abs(y); ridge = h - sag * (1 - (x / (W / 2 + .3)) ** 2) + .06 * np.sin(x * 2.1 + seed); s = ridge / (D / 2 + .45); d = (z - z0 - ridge + Y_ * s) / np.sqrt(1 + s * s); d = np.maximum(d, X - W / 2 - .38 + .18 * np.clip((z - z0) / h, 0, 1)); d = np.maximum(d, Y_ - D / 2 - .5); under = (z - z0 - ridge + .42 + Y_ * s) / np.sqrt(1 + s * s); return np.maximum(d, -under) - .05


def cottage(nm, seed, door, side):
    W, D, H = 3.5, 2.9, 2.0; P = []; G = []; rr = random.Random(seed)
    P.append(slab((W, D, H + .1), daub, at(0, 0, H / 2 + .1), seed=seed, cuts=(6, 5, 5), edge=.06, rough=.03))
    for i in range(15):
        a = i / 15 * 2 * (W + D); x, y = ((-W / 2 + a, -D / 2) if a < W else (W / 2, -D / 2 + a - W) if a < W + D else (W / 2 - (a - W - D), D / 2) if a < 2 * W + D else (-W / 2, D / 2 - (a - 2 * W - D))); P.append(setmoss(slab((rr.uniform(.6, .85), rr.uniform(.4, .55), rr.uniform(.5, .75)), st, at(x, y, .1, rz=rr.uniform(-9, 9) + (90 if abs(x) > W / 2 - .01 else 0)), seed=seed + i, cuts=(1, 1, 1), edge=.08, rough=.04), rr.uniform(.3, 1)))
    for x in (-1, 1):
        for y in (-1, 1): P.append(slab((.22, .22, H + .2), oak, at(x * (W / 2 + .01), y * (D / 2 + .01), H / 2 + .15, ry=x * 1.0), seed=seed + 20 + x + 2 * y, cuts=(1, 1, 4), edge=.03, rough=.014, bend=.03))
    for y in (-1, 1):
        P.append(slab((W + .2, .17, .18), oak, at(0, y * (D / 2 + .04), H + .05), seed=seed + 30 + y, cuts=(6, 1, 1), edge=.025, rough=.012, bend=.03, grain='x'))
        for x, r in ((-1.25, 32), (1.25, -32)): P.append(slab((.14, .13, 1.35), oak, at(x, y * (D / 2 + .03), 1.32, ry=r), seed=seed + 33 + int(x * 2) + y, cuts=(1, 0, 3), edge=.02, rough=.01))
    P.append(slab((.13, D + .1, .15), oak, at(-W / 2 - .03, 0, H), seed=seed + 38, cuts=(0, 5, 0), edge=.02, rough=.01)); P.append(slab((.13, D + .1, .15), oak, at(W / 2 + .03, 0, H), seed=seed + 39, cuts=(0, 5, 0), edge=.02, rough=.01))
    dx = side * .55; yf = -D / 2 - .06
    for i in range(3): P.append(slab((.27, .07, 1.62), door, at(dx - .28 + i * .28, yf, .98), seed=seed + 40 + i, cuts=(0, 0, 4), edge=.012, rough=.006, chips=.04))
    for s in (-1, 1): P.append(slab((.14, .17, 1.85), oak, at(dx + s * .49, yf - .02, 1.0), seed=seed + 45 + s, cuts=(1, 0, 3), edge=.02, rough=.01))
    P.append(slab((1.25, .2, .16), oak, at(dx, yf - .02, 1.92, ry=2), seed=seed + 47, cuts=(3, 0, 0), edge=.02, rough=.01, grain='x')); P.append(ball((.035,) * 3, fe, Matrix.Translation((dx + .2, yf - .07, 1.0)), seg=8)); P.append(slab((1.0, .55, .16), st, at(dx, yf - .3, .06), seed=seed + 48, cuts=(2, 1, 0), edge=.05, rough=.03))
    def win(M, w, h):
        G.append((slab((w, .03, h), plainm, M), '#e88a3c', '#ffd68c')); P.extend([slab((w + .22, .13, .10), oak, M @ at(0, -.04, s * (h / 2 + .04)), seed=seed + 50 + s, cuts=(2, 0, 0), edge=.015, rough=.008, grain='x') for s in (-1, 1)] + [slab((.10, .12, h + .1), oak, M @ at(s * (w / 2 + .04), -.04, 0), seed=seed + 53 + s, cuts=(0, 0, 2), edge=.015, rough=.008) for s in (-1, 1)] + [slab((.045, .06, h), oak, M @ at(0, -.03, 0), seed=seed + 55, cuts=(0, 0, 1), edge=.008), slab((w, .06, .045), oak, M @ at(0, -.03, .02), seed=seed + 56, cuts=(1, 0, 0), edge=.008, grain='x')])
        P.append(slab((w + .3, .26, .2), oak, M @ at(0, -.18, -h / 2 - .14), seed=seed + 57, cuts=(2, 0, 0), edge=.02, rough=.01, grain='x')); P.extend([ball((.10, .09, .10), (leafm, petal_)[i % 2], M @ at(-w / 2 + (i + .3) * w / 5, -.2, -h / 2 + .02 + .05 * (i % 2)), seg=7, rough=.03) for i in range(6)])
    win(at(-side * .85, yf + .02, 1.28), .66, .62); win(at(side * (W / 2 + .04), .2, 1.28, rz=side * 90), .62, .60); win(at(0, D / 2 + .04, 1.28, rz=180), .66, .6)
    cx, cy = -side * 1.05, .55
    for i in range(9): z = 1.9 + i * .27; P.append(slab((.52 - .012 * i, .50 - .012 * i, .28), st, at(cx + .03 * math.sin(i), cy, z, rz=rr.uniform(-6, 6)), seed=seed + 60 + i, cuts=(1, 1, 0), edge=.05, rough=.03, chips=.04))
    P.append(slab((.66, .64, .12), st, at(cx, cy, 4.32), seed=seed + 70, cuts=(1, 1, 0), edge=.04, rough=.02)); P.append(lathe([(.13, 4.36), (.16, 4.5), (.12, 4.72), (.15, 4.78), (.11, 4.76)], clay, Matrix.Translation((cx, cy, 0)), sides=10, rough=.01))
    P.append(tube([(-W / 2 - .55, 0, H + 1.78), (0, 0, H + 1.62), (W / 2 + .55, 0, H + 1.80)], [.085, .09, .08], straw, seed=seed + 75, sides=7, rough=.03)); rest = join(P)
    c = Clay(lambda q: roof(q, W, D, H + .02, 1.78, .16, seed), (-2.6, -2.3, 1.0), (2.6, 2.3, 4.2), .075 if FAST else .045); V = c.V.copy(); c.push(fb(V, 1.3, 3, seed) * .05 + fb(V * (1, .25, .25), 7, 3, 4) * .035 - .05 * np.clip(np.sin((V[:, 2] + .06 * np.sin(V[:, 0] * 5)) * 11) - .75, 0, 1) * 3); sh = c.shade(16); h = c.done(straw, seed, deep=np.clip(sh * 9, -1, 1)); g = h.data.attributes['gco']; g.data.foreach_set('vector', (V * (1, .55, .55) + seed).astype(np.float32).ravel())
    add_(nm, join([low_from(h, 1300, nm), dup(rest)]), join([h, rest]), dict(glow=glows(G)), size=5, near=16)


cottage('kettle_house', 100, blue, 1); cottage('kettle_house_b', 300, rust, -1); tick('cottages')

# ---------------------------------------------------------------- the windmill, 9 m, and its sails
P, G = [], []; H = 6.6
def wall(q):
    x, y, z = q.T; r = np.hypot(x, y); a = np.arctan2(y, x); w = 1.95 - .62 * np.clip(z / H, -.1, 1) ** .9; row = np.floor(z / .42); f = z / .42 - row; u = (a + (row % 2) * .19) * w / .72; k = u - np.floor(u); j = np.minimum(np.minimum(f, 1 - f) * .42, np.minimum(k, 1 - k) * .72); d = r - w - .05 * np.sin(row * 7 + np.floor(u) * 3) + .07 * np.exp(-(j / .035) ** 2); d = np.maximum(np.maximum(d, z - H), -z - .8)
    return cut(d, np.maximum(np.maximum(np.abs(x) - .55, np.abs(z - .9) - 1.15), y + 1.0), .04)
c = Clay(wall, (-2.6, -2.6, -.9), (2.6, 2.6, H + .3), .09 if FAST else .05); V = c.V.copy(); c.chip(.4, .5, .04, 5, smooth=3); c.push(fb(V, 2, 4, 5) * .025); sh = c.shade(18); N = c.nrm(); ms = rock('millstone', '#a08a70', '#6b5644', '#c9b698', moss='#5c5f2f', moss2='#8a8440', bump=.016, scale=1.8); h = c.done(ms.m, 5, moss=np.clip((1.6 - V[:, 2]) / 2.2, 0, 1) * .7 + np.clip((N[:, 2] - .4), 0, 1) * .6, deep=np.clip(sh * 14, -1, 1)); lo = low_from(h, 2600, 'mill')
for z0, r in ((H, 1.62),): P.append(tube([(math.cos(a) * r, math.sin(a) * r, z0) for a in [k / 20 * math.tau for k in range(21)]], .15, oak, seed=2, sides=7, rough=.01))
for i in range(12):
    a = i / 12 * math.tau; M = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((0, -1.72, H + .05)) @ Matrix.Rotation(math.radians(-43), 4, 'X')
    for k in range(6): w = .95 * (1 - k / 6.2); P.append(setmoss(slab((w, .05, .58), shake, M @ at(R.uniform(-.03, .03), -.02 * k, .2 + k * .37, rx=3, ry=R.uniform(-2, 2)), seed=600 + i * 7 + k, cuts=(1, 0, 1), edge=.01, rough=.012, chips=.05), R.uniform(.1, 1)))
P.append(lathe([(.16, H + 1.55), (.20, H + 1.7), (.07, H + 1.86), (.05, H + 2.5), (.10, H + 2.55), (.01, H + 2.7)], fe, sides=9))
for i in range(4): P.append(slab((.27, .08, 1.95), blue, at(-.41 + i * .27, -1.72, .94), seed=700 + i, cuts=(0, 0, 4), edge=.012, rough=.006, chips=.04))
for s in (-1, 1): P.append(slab((.2, .26, 2.2), oak, at(s * .68, -1.78, 1.0, ry=s), seed=705 + s, cuts=(1, 1, 3), edge=.03, rough=.014))
P.append(slab((1.75, .3, .24), oak, at(0, -1.78, 2.14, ry=1.5), seed=708, cuts=(4, 1, 0), edge=.03, rough=.014, grain='x')); P.append(slab((1.7, .8, .2), st, at(0, -2.2, .0), seed=709, cuts=(3, 1, 0), edge=.06, rough=.03))
for deg, z in ((0, 3.6), (118, 2.3), (-130, 4.4)):
    M = Matrix.Rotation(math.radians(deg), 4, 'Z') @ at(0, -(1.95 - .62 * z / H) - .02, z, rx=-5); G.append((slab((.52, .03, .7), plainm, M), '#e88a3c', '#ffd68c')); P += [slab((.12, .18, .92), oak, M @ at(s * .32, -.03, 0), seed=710 + s, cuts=(0, 0, 2), edge=.02, rough=.01) for s in (-1, 1)] + [slab((.8, .2, .13), oak, M @ at(0, -.03, s * .42), seed=714 + s, cuts=(2, 0, 0), edge=.02, rough=.01, grain='x') for s in (-1, 1)] + [slab((.05, .06, .7), oak, M @ at(0, -.03, 0), seed=717, cuts=(0, 0, 1), edge=.008)]
hub = (0, -2.35, 5.35); P.append(tube([(0, -1.0, 5.45), hub], [.17, .15], oak, seed=720, sides=9, rough=.01)); P += [tube([(s * .5, -1.35, 4.5), (0, -1.95, 5.25)], .07, oak, seed=722 + s, sides=6) for s in (-1, 1)]
gear = [slab((.10, .14, .16), oak, at(math.cos(a) * .55, -1.72, 5.42 + math.sin(a) * .55, ry=-math.degrees(a)), seed=730 + k, cuts=(0, 0, 0), edge=.015) for k, a in enumerate([j / 14 * math.tau for j in range(14)])]; P += gear; P.append(tube([(math.cos(a) * .48, -1.72, 5.42 + math.sin(a) * .48) for a in [k / 18 * math.tau for k in range(19)]], .06, oak, seed=745, sides=6)); rest = join(P)
add_('kettle_mill', join([lo, dup(rest)]), join([h, rest]), dict(glow=glows(G)), size=9.5, near=26, hub='%.2f %.2f %.2f' % hub)
P = [lathe([(.22, 0), (.26, .10), (.24, .26), (.12, .36), (.02, .40)], oak, at(0, .06, 0, rx=90), sides=11, rough=.008)]
for i in range(4):
    M = at(ry=i * 90 + 23); P.append(tube([(0, 0, 0), (.02, -.03, 2.0), (0, -.10, 4.25)], [.09, .075, .05], oak, M, seed=750 + i, sides=6, rough=.008)); P += [tube([(-.10, -.03 - z * .02, z), (.98, -.06 - z * .02 - .10, z + .02)], .026, pale, M, sides=5) for z in np.linspace(1.0, 4.1, 8)]; P.append(tube([(.98, -.16, 1.0), (.96, -.24, 4.1)], .026, pale, M, sides=5))
    bm = bmesh.new(); r_, c_ = 12, 6; torn = .0 if i != 1 else .9; VV = [[bm.verts.new((.02 + u / c_ * .95, -.10 - v / r_ * .10 - .17 * math.sin(u / c_ * math.pi) * (.6 + .4 * math.sin(v * .8 + i)), 1.0 + (3.1 - torn * (u / c_) ** 2) * v / r_)) for u in range(c_ + 1)] for v in range(r_ + 1)]
    for v in range(r_):
        for u in range(c_):
            if not (i == 2 and (v, u) in ((5, 3), (6, 3), (6, 4))): bm.faces.new((VV[v][u], VV[v][u + 1], VV[v + 1][u + 1], VV[v + 1][u]))
    thicken(bm, .018); P.append(finish(bm, sail, M, 760 + i))
    if i == 3: P.append(slab((.42, .012, .4), red, M @ at(.5, -.42, 2.2, ry=9), seed=770, cuts=(3, 0, 3), edge=0, rough=.02))
add_('kettle_sails', join(P), size=8.6, near=24); tick('mill')

# ---------------------------------------------------------------- a mushroom to sit under (6 m), with real gills under a torn cap
cap = rock('cap', '#a3432c', '#6e2a1e', '#c9683c', moss='#a3432c', moss2='#6e2a1e', bump=.02, scale=.9, ink='#ead9b4', lichen='#d9a26a'); stem_ = rock('stem', '#dcc9a2', '#a88c64', '#efe2c4', moss='#5c5f2f', moss2='#8a8440', bump=.02, scale=1.1)
def shroom(q, part):
    x, y, z = q.T; bx = .55 * np.sin(np.clip(z, 0, 5) * .42); r = np.hypot(x - bx, y); a = np.arctan2(y, x - bx)
    if part: return np.maximum(np.maximum(r - (.62 + .55 * np.exp(-np.maximum(z, 0) / .7) + .10 * np.clip((z - 3.5) / 1.2, 0, 1)) - .03 * np.sin(a * 9 + z), z - 4.75), -z - .5)
    rim = 2.95 + .16 * np.sin(a * 3 + 1) + .10 * np.sin(a * 7); t = np.clip(r / rim, 0, 1.2); top = 5.95 - 1.75 * t ** 2.3 + .14 * np.sin(a * 2); bot = 4.62 - .55 * np.clip(t, 0, 1) ** 3 + .20 * t + .11 * np.abs(np.sin(a * 32)) * np.clip((t - .24) * 5, 0, 1) * np.clip((1.0 - t) * 9, 0, 1); d = np.maximum(np.maximum((z - top) * .62, (bot - z) * .8), (r - rim) * .9); gash = np.maximum(np.abs(((a - .9 + math.pi) % math.tau) - math.pi) * r - .22 * np.clip((r - 1.9) / 1.1, 0, 1), 1.9 - r); return cut(d, gash, .05)
hs = []; los = []
for part, m, tr in ((1, stem_.m, 900), (0, cap.m, 4200)):
    c = Clay(lambda q: shroom(q, part), (-3.6, -3.6, -.8), (4.2, 3.6, 6.6), .10 if FAST else .055); V = c.V.copy(); sh = c.shade(14); N = c.nrm(); ink = np.zeros(len(V)); under = N[:, 2] < -.05
    if not part:
        rn = np.random.default_rng(4)
        for i in range(26): b, q = rn.uniform(0, 6.28), 2.7 * rn.uniform(.05, 1) ** .6; s = rn.uniform(.14, .36); D_ = np.hypot(V[:, 0] - .45 - math.cos(b) * q, V[:, 1] - math.sin(b) * q) + fb(V, 2.5, 2, i) * .05; ink = np.maximum(ink, (D_ < s) * (N[:, 2] > .1))
        c.push(c.soften(ink, 1) * .07); ink = np.maximum(ink, under * 1.0)
    c.push(fb(V, 1.2, 3) * .03); hs.append(c.done(m, part, moss=(np.clip((1.4 - V[:, 2]) / 1.6, 0, .9) if part else np.zeros(len(V))), ink=ink, deep=np.clip(sh * (5 if under.any() else 9), -1, 1))); los.append(low_from(hs[-1], tr, 'shroom%d' % part))
ring = [lathe([(.72, 3.2), (1.12, 2.98), (1.20, 2.86), (1.05, 2.98), (.70, 3.12)], stem_.m, Matrix.Translation((.53, 0, 0)), sides=22, rough=.05)]
add_('kettle_shroom', join(los + [dup(ring[0])]), join(hs + ring), size=6.5, near=22); tick('mushroom')

# ---------------------------------------------------------------- balanced stones, 5 m: flat ones and one that stands on its end
def heap(q):
    d = np.full(len(q), 9.0); z = -.3
    for i, (x, y, r, k, t) in enumerate(((0, 0, 1.75, .55, .05), (.12, .05, 1.35, .48, -.10), (-.10, 0, 1.0, .55, .13), (.10, -.04, 1.05, .40, -.07), (-.04, .04, .58, 1.25, .08), (.03, 0, .62, .45, -.12), (.0, .02, .34, .7, .2))):
        h_ = r * k; M = np.array(Matrix.Rotation(t, 3, 'Y') @ Matrix.Rotation(i * 1.3, 3, 'Z')); c_ = np.array([x, y, z + h_ * .94]); z += h_ * 1.86; Q = (q - c_) @ M; d = np.minimum(d, ell(Q, (0, 0, 0), (r, r * .82, h_)) + .10 * r * fb(Q, .9 / r, 2, i))
    return d
c = Clay(heap, (-2.4, -2.2, -1), (2.4, 2.2, 6.4), .08 if FAST else .045); V = c.V.copy(); c.chip(.7, .35, .05, 6, smooth=5); c.push(fb(V, 1.8, 4, 3) * .02); sh = c.shade(16); N = c.nrm(); bal = rock('riverstone', '#8f8578', '#5b5248', '#b9ae9e', moss='#5a6236', moss2='#8a8a4a', bump=.014, scale=1.4); h = c.done(bal.m, 2, moss=np.clip((N[:, 2] - .5), 0, 1) * .75, deep=np.clip(sh * 8, -1, 1)); add_('stone_pile', low_from(h, 2400, 'pile'), h, size=6, near=16)

# ---------------------------------------------------------------- small things
skin_ = stone('pumpkin', '#b9662a', '#7f3a1a', '#dd9a4c', lichen='#8f7a3a', bump=.006, mossy=False).m
def pumpkin(nm, r, flat_, seed):
    bm = bmesh.new(); rows, cols = 13, 40; V = []
    for i in range(rows + 1):
        t = (-math.pi / 2 + math.pi * i / rows) * .9999; V.append([bm.verts.new((math.cos(a) * r * math.cos(t) ** .75 * (.90 + .10 * abs(math.sin(a * 5 + .3)) ** .55), math.sin(a) * r * math.cos(t) ** .75 * (.90 + .10 * abs(math.sin(a * 5 + .3)) ** .55), r * flat_ * (math.sin(t) - .22 * math.exp(-((math.cos(t)) / .38) ** 2) * (1 if t > 0 else -1)) + r * flat_ * .82)) for a in [k / cols * math.tau for k in range(cols)]])
    for a, b in zip(V, V[1:]):
        for k in range(cols): bm.faces.new((a[k], a[(k + 1) % cols], b[(k + 1) % cols], b[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P = [finish(bm, skin_, None, seed)]; z = r * flat_ * 1.58; P.append(tube([(0, 0, z - .10), (.03, 0, z + .10 * r), (.14 * r, .05, z + .34 * r), (.32 * r, .06, z + .40 * r)], [.17 * r, .11 * r, .08 * r, .10 * r], leafm, sides=7, rough=.015)); add_(nm, join(P), size=r * 2, near=8)
pumpkin('kettle_pumpkin', .52, .74, 1); pumpkin('kettle_pumpkin_b', .42, 1.05, 2)
P = [tube([(math.cos(i * 2.4) * .30 * (.3 + i / 34), math.sin(i * 2.4) * .30 * (.3 + i / 34), -.05), (math.cos(i * 2.4) * .10 * (i / 34), math.sin(i * 2.4) * .10 * (i / 34), .62), (math.cos(i * 2.4) * .52 * (.25 + i / 34), math.sin(i * 2.4) * .52 * (.25 + i / 34), 1.18 + .1 * math.sin(i * 5))], [.05, .035, .045], gold, seed=i, sides=3) for i in range(34)]; P += [ball((.05, .05, .13), gold, Matrix.Translation((math.cos(i * 2.4) * .55 * (.25 + i / 34), math.sin(i * 2.4) * .55 * (.25 + i / 34), 1.24 + .1 * math.sin(i * 5))), seg=5) for i in range(34)]; P.append(tube([(math.cos(a) * .16, math.sin(a) * .16, .62) for a in [k / 10 * math.tau for k in range(11)]], .045, rope, sides=5)); add_('kettle_wheat', join(P), size=1.5, near=7)
cream = stone('cup', '#dfcfae', '#b79f78', '#f2e8d2', bump=.003, mossy=False).m; band = stone('cupband', '#9a5030', '#6f3520', '#b9724a', bump=.003, mossy=False).m
P = [lathe([(.40, 0), (1.35, .10), (1.55, .24), (1.50, .28), (.62, .18), (.56, .30)], cream, sides=30, rough=.01), lathe([(.54, .24), (.62, .34), (.98, .72), (1.16, 1.18)], cream, at(ry=5), sides=30, rough=.01), lathe([(1.16, 1.17), (1.20, 1.42), (1.13, 1.43), (1.08, 1.30), (.02, 1.26)], band, at(ry=5), sides=30, rough=.01), tube([(1.05, 0, .62), (1.55, 0, .60), (1.80, 0, .92), (1.62, 0, 1.24), (1.16, 0, 1.18)], [.11, .10, .10, .10, .12], cream, sides=9)]
for i in range(30): a = i * 2.4; q = 1.0 * math.sqrt((i + .5) / 30); P.append(ball((.17, .16, .15), leafm if i % 3 else petal_, at(math.cos(a) * q, math.sin(a) * q, 1.42 + .24 * (1 - q) + .05 * (i % 2)), seg=7, rough=.07))
add_('kettle_cup', join(P), size=3, near=10)
P = [slab((1.0, .7, .10), pale, at(0, 0, .52), seed=1, cuts=(3, 2, 0), edge=.02, rough=.01, grain='x')] + [slab((.09, .09, .58), oak, at(x * .4, y * .25, .22, ry=x * 5), seed=3 + x + 2 * y, cuts=(0, 0, 1), edge=.012) for x in (-1, 1) for y in (-1, 1)]
for k in range(8): z = .60 + k * .085; r = .36 * math.cos(k / 8 * 1.32) ** .7; P.append(tube([(math.cos(a) * r, math.sin(a) * r, z) for a in [j / 16 * math.tau for j in range(17)]], .058, gold, seed=k, sides=6, rough=.008))
P.append(ball((.05, .05, .06), gold, at(0, 0, 1.27), seg=7)); P.append(ball((.06, .03, .05), fe, at(0, -.40, .70), seg=8)); add_('kettle_hive', join(P), size=1.5, near=8)
P = [slab((.95, .62, .05), pale, at(0, 0, .50, ry=-4), seed=1, cuts=(3, 1, 0), edge=.01, rough=.008, grain='x')] + [slab((1.0, .05, .30), pale, at(0, s * .33, .64, ry=-4, rx=-s * 12), seed=4 + s, cuts=(3, 0, 1), edge=.01, rough=.008, grain='x') for s in (-1, 1)] + [slab((.05, .62, .32), pale, at(.5, 0, .66, ry=14), seed=7, cuts=(0, 2, 1), edge=.01, rough=.008)] + [tube([(.95, s * .10, .26), (.2, s * .27, .44), (-1.15, s * .36, .62)], [.04, .045, .035], oak, seed=8 + s, sides=6, rough=.006) for s in (-1, 1)] + [slab((.06, .06, .5), oak, at(-.42, s * .3, .22, ry=8), seed=11 + s, cuts=(0, 0, 1), edge=.01) for s in (-1, 1)]
P += [tube([(.95 + math.cos(a) * .25, 0, .26 + math.sin(a) * .25) for a in [j / 16 * math.tau for j in range(17)]], .035, oak, sides=5)] + [tube([(.95, 0, .26), (.95 + math.cos(a) * .24, 0, .26 + math.sin(a) * .24)], .018, oak, sides=4) for a in [j / 6 * math.tau for j in range(6)]] + [ball((.16, .15, .13), (skin_, leafm, skin_)[i % 3], at(-.25 + (i % 3) * .24, -.12 + .24 * (i // 3), .70 + .03 * (i % 2)), seg=9) for i in range(6)]; add_('kettle_barrow', join(P), size=2.2, near=8)
P = [tube([(s * 2.2, 0, -.5), (s * 2.24, 0, 1.0), (s * 2.18, 0, 2.15)], [.08, .07, .06], oak, seed=2 + s, sides=7, rough=.01) for s in (-1, 1)] + [slab((.08, .7, .08), oak, at(s * 2.18, 0, 2.06), seed=5 + s, cuts=(0, 2, 0), edge=.01) for s in (-1, 1)]; ln = lambda t: 2.04 - .22 * (1 - (2 * t - 1) ** 2); P.append(tube([(-2.18 + 4.36 * t, 0, ln(t)) for t in np.linspace(0, 1, 12)], .014, rope, sides=4))
for i, (t, w, L, m) in enumerate(((.16, .62, .95, sail), (.36, .50, .62, red), (.55, .74, 1.05, teal), (.76, .46, .55, sail), (.89, .3, .5, red))):
    x = -2.18 + 4.36 * t; bm = bmesh.new(); VV = [[bm.verts.new((x + (u / 6 - .5) * w * (1 - .05 * v / 6), .05 * math.sin(u * 1.6 + i) * v / 6 + .10 * (v / 6) ** 2 * math.sin(i * 2 + 1), ln(t) + .01 - L * v / 6)) for u in range(7)] for v in range(7)]
    for v in range(6):
        for u in range(6): bm.faces.new((VV[v][u], VV[v][u + 1], VV[v + 1][u + 1], VV[v + 1][u]))
    thicken(bm, .014); P.append(finish(bm, m, None, 20 + i)); P += [slab((.03, .05, .09), pale, at(x + s * w * .42, 0, ln(t) + .02), cuts=(0, 0, 0), edge=.004) for s in (-1, 1)]
add_('kettle_line', join(P), size=4.6, near=10); tick('all shaped')
if os.environ.get('ART_LOOK'): [h.data.transform(Matrix.Translation(((i % 5) * 7 + (4 if i >= 10 else 0), 0, -(i // 5) * 8))) for i, h in enumerate(high)]; look(join(high), 'kettle_things', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'kettle_things', 2048, aodist=.7, high=high, reach=.09, reviews=False)
