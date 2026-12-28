"""What the worlds of the games share, painted in quiet colours so that each world can tint it: a watch tower that has been leaning for centuries, a great arch the wind has cut,
the stand that shows one game's picture, and the gate to all the games of a world."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from inside import glows
reset(); R = random.Random(21); made, high = [], []; tim = wood('stand', '#7a5c42', '#33241c', '#a58864', bump=.009, mossy=True).m; dark = wood('standdark', '#5d4636', '#291d18', '#846a52').m; fe = iron('iron', '#33333a', '#7c7c82', '#6a452c').m; tin = iron('tin', '#4a4d50', '#9a9c94', '#5e4431').m
st = rock('ruin', '#8b867c', '#5a5753', '#b4aea0', moss='#4f6138', moss2='#7d8a4a', bump=.016, scale=1.6); wind = rock('windrock', '#93887c', '#5f564e', '#b9ae9e', moss='#566540', moss2='#838c50', bump=.03, scale=.8)
star = flat('brass', '#c89a4c', .4).m
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def add_(nm, o, h=None, parts=None, **tags): made.append((nm, o, parts or {}, tags)); high.append(h if h is not None else dup(o))


def blocks(ST, base=None):
    """the distance to a heap of cut stones: (middle, half size, turn, how round), melted a little into what lies behind them"""
    def f(P):
        d = np.full(len(P), 9.0) if base is None else base(P)
        for i, (c, half, M, rnd) in enumerate(ST):
            q = max(half) + .4; k = np.flatnonzero((np.abs(P - c) < q).all(1))
            if len(k): Q = (P[k] - c) @ M; Q = Q * (1 + .05 * np.sin(Q[:, [1, 2, 0]] * 3 + i)); d[k] = add(d[k], box(Q, (0, 0, 0), half, rnd), .03)
        return d
    return f
def turned(a, b=0.0, c=0.0): return np.array((Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(b, 3, 'X') @ Matrix.Rotation(c, 3, 'Y')))


# ---------------------------------------------------------------- the tower: 15 m, its crown fallen in on one side
H, RT = 12.6, 2.35; ST = []; z = -.6; row = 0
while z < H + 1.6:
    h = R.uniform(.62, .84); n = 11; r = RT * (1.10 - .16 * np.clip(z / H, 0, 1)) + (.22 if row < 2 else 0) + (.20 if H - .6 < z < H + .3 else 0)
    for i in range(n):
        a = (i + .5 * (row % 2)) / n * math.tau + R.uniform(-.03, .03); torn = H + 1.4 - 4.2 * max(0, math.cos(a - .5)) ** 1.5 + R.uniform(-.5, .5)
        if z + h > torn or (z > H and (i + row // 1) % 2): continue                         # broken on one side, battlements left on the other
        if abs((a + math.pi / 2 + math.pi) % math.tau - math.pi) < .30 and (.2 < z < 2.3 or 6.2 < z < 8.0): continue                                          # the door and a window
        w = math.pi * r / n - .03; ST.append(((math.cos(a) * r, math.sin(a) * r, z + h / 2), (.42 * R.uniform(.9, 1.15), w, h / 2 - .02), turned(a + R.uniform(-.04, .04), R.uniform(-.03, .03)), R.uniform(.07, .14)))
    z += h; row += 1
for i in range(13): a = R.uniform(-.9, 1.9) if i < 9 else R.uniform(0, 6.28); d = R.uniform(3.0, 5.0); s = R.uniform(.25, .55); ST.append(((math.cos(a) * d, math.sin(a) * d, s * .25 - .1), (s * 1.2, s * .8, s * .7), turned(R.uniform(0, 6), R.uniform(-.4, .4), R.uniform(-.4, .4)), .1))
def core(P): x, y, z = P.T; r = np.hypot(x, y); top = H - .7 - 4.2 * np.maximum(0, (x * .88 + y * .48) / np.maximum(r, .1)) ** 1.5; d = np.maximum(np.maximum(np.abs(r - RT * (1.08 - .16 * np.clip(z / H, 0, 1))) - .24, z - top), -z - .9); hole = np.minimum(np.maximum(np.abs(x) - .62, np.abs(z - 1.1) - 1.25), np.maximum(np.abs(x) - .5, np.abs(z - 7.1) - .85)); return np.maximum(d, -np.maximum(hole, y))
c = Clay(blocks(ST, core), (-6, -6, -1), (6, 6, H + 2), .13 if FAST else .07); V = c.V.copy(); c.chip(.55, .7, .06, 3, smooth=3); c.push(fb(V, 1.2, 4, 5) * .03 - np.abs(fb(V, 3, 3, 2)) * .03); sh = c.shade(24); N = c.nrm(); z_ = V[:, 2]
hi = c.done(st.m, 3, moss=np.clip((N[:, 2] - .3) * 1.5, 0, 1) * .8 + .5 * np.clip((1.6 - z_) / 2, 0, 1) + np.clip(sh * 5, 0, .3), deep=np.clip(sh * 9, -1, 1)); tick('tower')
Lean = Matrix.Rotation(math.radians(5), 4, 'Y') @ Matrix.Rotation(math.radians(-3), 4, 'X'); lo = low_from(hi, 1500 if FAST else 7500, 'ruin_tower')
g = slab((.9, .02, 1.5), bpy.data.materials.new('plain'), at(0, -RT * .72, 7.1)); [o.data.transform(Lean) for o in (hi, lo, g)]; w = Lean @ Vector((0, -RT * .95, 7.1)); add_('ruin_tower', lo, hi, dict(glow=glows([(g, '#c8a04a', '#ffe2a0')])), size=15, near=30, lamps=f'{w.x:.2f} {w.y:.2f} {w.z:.2f}')

# ---------------------------------------------------------------- the arch: layers of harder and softer stone, one leg thick, one thin
def arc(P):
    x, y, z = P.T; d = np.full(len(P), 9.0); pts = [(-7.4, .3, -1.2, 2.5), (-6.6, 0, 3.0, 1.75), (-5.0, -.2, 6.6, 1.55), (-1.8, 0, 9.0, 1.40), (1.8, .2, 9.2, 1.15), (4.8, .1, 7.2, 1.05), (6.3, -.1, 3.6, .95), (7.0, .2, -1.2, 1.7)]
    for a, b in zip(pts, pts[1:]): d = add(d, rod(P * (1, .85, 1), np.array(a[:3]) * (1, .85, 1), np.array(b[:3]) * (1, .85, 1), a[3], b[3]), .5)
    for p, q in (((-9.6, 1.4, -.2), (1.5, 1.2, 1.0)), ((-5.2, -2.6, -.3), (1.2, 1.0, .8)), ((8.9, -1.0, -.3), (1.1, 1.3, .8)), ((5.0, 1.8, -.3), (.8, .7, .6)), ((-1.5, -1.6, -.4), (.9, .7, .6))): d = np.minimum(d, ell(P, p, q))
    lay = z + .25 * np.sin(x * .5) + .18 * fb(P, .5, 2, 4); return d + .16 * np.abs(np.sin(lay * 2.4)) ** .6 * np.sign(np.sin(lay * 1.1 + .6)) + fb(P, .45, 3, 9) * .30
c = Clay(arc, (-11.5, -5, -1.2), (10.5, 5, 11.5), .18 if FAST else .09); V = c.V.copy(); c.chip(.9, .75, .16, 6, flat=(1, 1, 1.7), smooth=3); c.push(fb(V, 1.4, 4, 5, (1, 1, 2.2)) * .07 - np.abs(fb(V, 2.4, 3, 2, (1, 1, 3))) * .07); sh = c.shade(24); N = c.nrm()
hi = c.done(wind.m, 8, moss=np.clip((N[:, 2] - .5) * 1.5, 0, 1) * .6, deep=np.clip(sh * 7, -1, 1)); tick('arch'); add_('rock_arch', low_from(hi, 1400 if FAST else 6000, 'rock_arch'), hi, size=16, near=32)

# ---------------------------------------------------------------- the stand of one game: its picture hangs at y 0, 2.1 by 2.7 m, from 0.85 m up
P = []
for s in (-1, 1):
    P.append(tube([(s * 1.36, .05, -.5), (s * 1.34, .04, 1.4), (s * 1.37, .06, 3.66)], [.15, .125, .115], tim, seed=5 + s, sides=9, rough=.018)); P.append(tube([(s * 1.36, 0, 3.05), (s * 1.34, -.46, 3.60)], [.06, .05], tim, seed=9 + s, sides=6, rough=.01))
    for k in range(3): a = k * 2.1 + s; P.append(setmoss(slab((.30, .26, .22), P[-1].data.materials[0] if k else stone('foot', '#837d72', '#524e4a', '#aaa394').m, at(s * 1.36 + math.cos(a) * .2, .05 + math.sin(a) * .2, .04, rz=a * 57), seed=k + 60 + s, cuts=(1, 1, 1), edge=.05, rough=.018), .7))
footm = bpy.data.materials['foot']
for o in P:
    if o.dimensions.z < .4: o.data.materials.clear(); o.data.materials.append(footm)
for i in range(6): P.append(slab((.50, .06, 2.62) if False else (2.60, .06, .485), dark, at(0, .10, .80 + .24 + i * .49), seed=20 + i, cuts=(7, 0, 1), edge=.012, rough=.006, grain='x', chips=.05))
for z, h, w in ((.72, .16, 2.95), (3.62, .13, 2.95)): P.append(slab((w, .22, h), tim, at(0, .01, z, ry=R.uniform(-.7, .7)), seed=30 + int(z), cuts=(8, 1, 0), edge=.025, rough=.012, bend=.02, chips=.06, grain='x'))
for s in (-1, 1): P.append(slab((.11, .13, 2.76), tim, at(s * 1.10, -.01, 2.2, ry=s * .4), seed=33 + s, cuts=(0, 0, 7), edge=.018, rough=.009, chips=.05))
P.append(tube([(-1.75, .06, 4.18), (0, .06, 4.14), (1.75, .06, 4.20)], [.075, .08, .07], tim, seed=40, sides=7, rough=.012))
for s, rx in ((-1, -61), (1, 61)): P += shingles(dark, at(0, .06 + s * .80, 3.70) @ at(rx=rx), 3.5, 1.0, 9 + s, 4, .20, .38)
for i in range(5): P.append(lathe([(.03, 0), (.022, .016), (.004, .022)], fe, at(-1.0 + i * .5, -.105, .72, rx=90), sides=6))
add_('game_stand', join(P), size=4, near=15)

# ---------------------------------------------------------------- the gate to all the games: two stone feet, whole trunks, a carved star
ST = []
for s in (-1, 1):
    for k, (w, h) in enumerate(((.78, .34), (.70, .30), (.62, .28), (.54, .24))): z0 = [.10, .72, 1.28, 1.78][k]; ST.append(((s * 2.4 + R.uniform(-.05, .05), R.uniform(-.04, .04), z0), (w, w * .92, h), turned(R.uniform(-.12, .12), R.uniform(-.03, .03)), .09))
c = Clay(blocks(ST), (-3.6, -1.2, -.5), (3.6, 1.2, 2.4), .07 if FAST else .035); V = c.V.copy(); c.chip(.4, .7, .04, 5, smooth=3); c.push(fb(V, 2, 4, 5) * .02 - np.abs(fb(V, 4, 3, 2)) * .015); sh = c.shade(20); N = c.nrm(); hi = c.done(st.m, 5, moss=np.clip((N[:, 2] - .3) * 1.5, 0, 1) * .7, deep=np.clip(sh * 14, -1, 1)); lo = low_from(hi, 1300, 'feet'); K = []
for s in (-1, 1): K.append(tube([(s * 2.4, 0, 1.8), (s * 2.44, .04, 3.4), (s * 2.36, 0, 5.12)], [.26, .22, .21], tim, seed=70 + s, sides=10, rough=.03)); K.append(tube([(s * 2.36, 0, 3.7), (s * 1.45, 0, 4.72)], [.10, .09], tim, seed=74 + s, sides=7, rough=.015)); K += [tube([(s * 2.40 + math.cos(a) * .25, math.sin(a) * .25, z) for a in [k / 10 * math.tau for k in range(11)]], .03, fe, sides=5) for z in (2.02, 4.72)]
K.append(tube([(-2.75, 0, 5.02), (0, .03, 5.16), (2.75, 0, 5.04)], [.23, .25, .22], tim, seed=80, sides=10, rough=.03)); K += [slab((4.3, .10, .62), dark, at(0, -.20, 4.28, ry=.8), seed=81, cuts=(9, 0, 2), edge=.03, rough=.012, bend=.03, chips=.08, grain='x')]
def starry(r, M):
    bm = bmesh.new(); p = [bm.verts.new((math.sin(k * math.pi / 5) * r * (1 if k % 2 == 0 else .45), 0, math.cos(k * math.pi / 5) * r * (1 if k % 2 == 0 else .45))) for k in range(10)]; a, b = bm.verts.new((0, -r * .28, 0)), bm.verts.new((0, r * .28, 0))
    for k in range(10): bm.faces.new((p[k], p[(k + 1) % 10], a)); bm.faces.new((p[(k + 1) % 10], p[k], b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, star, M, 1)
K.append(starry(.62, at(0, 0, 5.86))); K += [starry(.17, at(-1.4 + i * .7, -.27, 4.28)) for i in range(5)]
K = join(K); add_('games_gate', join([lo, dup(K)]), join([hi, K]), size=6, near=18); tick('all shaped')
if os.environ.get('ART_LOOK'): [h.data.transform(Matrix.Translation((dx, 0, dz))) for h, (dx, dz) in zip(high, ((-9, 0), (8, 0), (-3, -7), (6, -7)))]; look(join(high), 'world_things', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'world_things', 2048, aodist=.8, high=high, reach=.10, reviews=False, weight=lambda c: 1.0)
