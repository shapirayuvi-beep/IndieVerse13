"""Hollowmoon's sleeping head: one hill of slate that weather and somebody's patience turned into a skull, long ago. Earth has climbed up its cheeks, a crooked tree
grows from the place where a piece of the crown broke off, small lights live in its eyes, and the gravestone with the year stands on top. The way in is the mouth."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from sculpt import _G
from inside import glows
reset(); RAD = 28.0; R = random.Random(3); FINE = .125 if FAST else .08
TILT = np.array(Matrix.Rotation(math.radians(8.0), 3, 'X')); TEETH = [(.43, 3.5, .40), (1.27, 3.44, .41), (2.08, 2.95, .39), (2.76, 2.75, .33)]


def head(P):
    Q = (P - (0, 1, 0)) @ TILT + (0, 1, 0); X = np.abs(Q[:, 0]); M = np.column_stack([X, Q[:, 1:]]); y, z = Q[:, 1], Q[:, 2]
    d = ell(Q, (0, 2.3, 8.55), (7.35, 7.4, 5.0)); d = add(d, ell(Q, (0, 2.9, 2.0), (5.9, 5.2, 6.6)), 1.8); d = add(d, ell(Q, (0, -1.3, 9.9), (5.3, 4.1, 3.1)), 1.6)
    d = add(d, box(M, (0, -1.9, 4.9), (3.55, 3.25, 2.5), 1.7), .9)                                                                            # the middle of the face
    d = cut(d, ell(M, (7.5, -1.6, 8.0), (1.8, 3.4, 2.1)), .7)                                                                                  # temples
    d = add(d, rod(M, (.75, -5.05, 9.15), (3.0, -5.05, 9.8), .5, .6), .55); d = add(d, rod(M, (3.0, -5.05, 9.8), (5.1, -3.6, 8.7), .6, .5), .6); d = add(d, rod(M, (5.1, -3.6, 8.7), (5.35, -3.35, 6.0), .5), .5)     # brow, outer rim
    d = add(d, rod(M, (2.5, -4.75, 4.95), (5.4, -3.3, 5.3), .55, .78), .6)                                                                    # cheekbone
    d = cut(d, ell(M, (4.9, -4.5, 3.1), (1.35, 2.6, 1.75)), .5)                                                                               # hollow under it
    d = add(d, rod(M, (5.5, -3.1, 5.4), (7.3, -.2, 5.8), .66, .5), .35); d = add(d, rod(M, (7.3, -.2, 5.8), (6.7, 2.6, 6.4), .5, .6), .5)       # the arch that stands off the head
    d = cut(d, ell(M, (6.15, -.6, 6.6), (.62, 1.9, 1.7)), .2)                                                                                 # and the gap behind it
    d = add(d, rod(M, (6.1, .2, 5.4), (5.35, -2.5, 1.7), .95, .85), .45); d = add(d, rod(M, (5.35, -2.5, 1.7), (4.7, -3.9, -1.5), .85, 1.15), .4)      # jaw, running into the ground
    a = math.radians(-14); ex, ez = X - 2.55, z - 7.45; ex, ez = ex * math.cos(a) - ez * math.sin(a), ex * math.sin(a) + ez * math.cos(a)       # eyes: heavy, a little angular, hanging outward
    e = ((np.abs(ex) / 1.74) ** 2.4 + (np.abs(ez) / 1.80) ** 2.4) ** (1 / 2.4); dep = np.clip((y + 1.9) / 3.4, -1, 1); d = cut(d, np.maximum((e - 1 + .28 * np.clip(dep + 1, 0, 1)) * 1.35, y + 2.0), .22)
    t = np.clip((7.15 - z) / 1.9, 0, 1); hw = .12 + .86 * t ** .8; d = add(d, rod(M, (0, -4.9, 8.9), (0, -5.75, 7.3), .5, .36), .4)              # nose: two hollows with a thin wall
    n = np.maximum(np.maximum(np.abs(X - .08 - hw * .5) - hw * .5, np.maximum(z - 7.15, 5.2 - .14 * np.cos(X * 5) - z)), y + 3.5); d = cut(d, n, .12)
    hw = np.sqrt((np.abs(P[:, 0]) / 3.6) ** 2 + (np.maximum(P[:, 2] - 1.0, 0) / 3.35) ** 2); d = cut(d, np.maximum((hw - 1) * 3, P[:, 1] + 3.0), .14)       # the mouth: a level way in, under the teeth
    for i, (x, low, w) in enumerate(TEETH):                                                                                                  # worn teeth, cut from the same stone; roots show above them
        yy = -4.98 + .085 * x * x; top = 5.0 - .10 * x * x; lowL, lowR = low, low
        if i == 1: lowR = 3.95                                                                                                              # one broken
        for s, l in ((-1, lowL), (1, lowR)):
            if i == 2 and s < 0: continue                                                                                                   # one lost
            T = Q - (s * x, yy, 0); T = np.column_stack([T[:, 0], T[:, 1], z]); q = box(T, (0, 0, (top + l) / 2), (w, .5, (top - l) / 2 + .2), .17); d = add(d, q, .07)
            d = add(d, rod(Q, (s * x, yy + .12, top), (s * x * .95, yy + .1, top + .95), .34, .16), .28)
    b = ell(P, (6.1, -.6, 12.6), (2.7, 2.9, 2.5)); i = np.flatnonzero(b < 1.5); d[i] = cut(d[i], b[i] + (cells(P[i], .9, 3)[0] - .45) * .8, .08)                            # the piece that broke off
    return d


def earth(P, d):
    """soil that has climbed up the stone at the sides and the back, never across the path"""
    x, y, z = P.T; side = np.clip((np.abs(x) - 3.9) / 1.6, 0, 1); side = np.where(y > -1, 1, side); h = side * (1.7 + .5 * np.sin(x * .9 + 1) + .5 * np.sin(y * .8)) * np.exp(-np.maximum(d, 0) / 1.7) - 1.1 * np.clip(d / 3.2, 0, 1)
    return (z - ground(x, y, RAD) - h) * .72


def body(P):
    d = head(P); return add(d, earth(P, d) + .10 * np.sin(P[:, 0] * 1.9) * np.sin(P[:, 1] * 2.1 + 1), .3)


c = Clay(body, (-11, -8.2, -3.2), (11, 11.5, 14.2), FINE); V0 = c.V.copy(); N = c.nrm(); soil = np.clip((head(V0) - earth(V0, head(V0))) / .5 + .5, 0, 1); stony = 1 - soil
tick('clay'); whole = stony * np.clip((np.abs(V0[:, 0]) + np.maximum(0, V0[:, 2] - 5.4) * 2 - 1.5) / 2, .25, 1)
teeth = np.clip((2.9 - np.abs(V0[:, 0])) / .4, 0, 1) * np.clip((6.2 - V0[:, 2]) / .6, 0, 1) * (V0[:, 1] < -3); calm = 1 - .85 * teeth; c.chip(1.7, whole * calm, .34, 1); c.chip(.7, stony * calm * .7, .10, 2, smooth=3); tick('chipped'); N = c.nrm()
ax = np.array([.16, .10, .98]); lay = V0 @ ax / .62 + fb(V0, .22, 3) * .9; f = lay - np.floor(lay); worn = _G[np.floor(lay).astype(int) & 255][:, 0]; side = 1 - np.abs(N @ ax)                         # slate: leaves of stone, each worn by its own amount
c.push(stony * side * calm * np.clip(fb(V0, .35, 3, 4) * 1.4 + .55, 0, 1) * (-.15 * np.exp(-(np.minimum(f, 1 - f) / .08) ** 2) + .09 * worn))
c.push(stony * calm * (fb(V0, .55, 3, 8) * .05 - np.abs(fb(V0, 1.7, 3, 2)) * .03 + fb(V0, 5.0, 3, 6) * .015) + soil * (fb(V0, 1.2, 4, 3) * .16 + fb(V0, 5, 3) * .04))
k = np.abs(fb(V0, .33, 4, 12)); crack = np.exp(-(k / .016) ** 2) * np.clip(fb(V0, .28, 2, 31) * 3 + .1, 0, 1) * stony; c.push(-crack * .26)                                                                    # a few long cracks
wear = np.maximum(0, fb(V0 * (1, 1, .12), 1.3, 3, 15)) * np.clip((V0[:, 2] - 3) / 3, 0, 1) * np.clip(1 - np.abs(N[:, 2]), 0, 1); c.push(-wear * .10 * stony)                                                       # where rain runs down
from mathutils.bvhtree import BVHTree
hit = BVHTree.FromPolygons([Vector(v) for v in c.V], [q[:] for q in c.T.tolist()] + [q[:] for q in c.Q.tolist()])
s0 = hit.ray_cast(Vector((0, -20, 11.0)), Vector((0, 1, 0))); q, nq = np.array(s0[0]), np.array(s0[1]); xx, zz = V0[:, 0], V0[:, 2] - 11.0; r = np.hypot(xx, zz); fr = V0[:, 1] < 0
tip = np.abs((np.arctan2(xx, zz) / math.tau * 5) % 1 - .5) * 2; star = np.clip((.40 + .60 * tip ** 1.3 - r) / .05, 0, 1) * fr      # a worn solid star in a ring, over the brow
ring = np.clip((.10 - np.abs(r - 1.28)) / .04, 0, 1) * fr; c.push(-(star * .13 + ring * .11) * (1 - .3 * np.clip(fb(V0, 1.5, 2), 0, 1)))
sh = c.shade(60 if not FAST else 20); N = c.nrm(); deep = np.clip(sh * 5.5, -1, 1) + .8 * crack + .5 * star + .4 * ring
moss = np.clip((N[:, 2] - .35) * 1.5, 0, 1) * np.clip((c.V[:, 2] - 4) / 5, .25, 1) * .75 + soil * .9 + .35 * np.clip((3.2 - c.V[:, 2]) / 3, 0, 1) * stony; moss = moss * np.clip((np.abs(V0[:, 0]) + np.clip(V0[:, 1] + 2, 0, 9) + np.clip(V0[:, 2] - 11.5, 0, 9) * 2 - 1.6) / 2.4, 0, 1)
slate = rock('slate', '#737d78', '#59625f', '#8d978c', moss='#465a3c', moss2='#6b7a40', bump=.035, bands=('#5a6469', .8))
skull = c.done(slate.m, moss=moss, deep=deep); bv = BVHTree.FromObject(skull, bpy.context.evaluated_depsgraph_get())

bm = bmesh.new(); bm.from_mesh(skull.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < ground(v.co.x, v.co.y, RAD) - .3], context='VERTS'); bm.to_mesh(skull.data); bm.free()

# ---------------------------------------------------------------- the gravestone on the crown
top = bv.ray_cast(Vector((0, -.8, 30)), Vector((0, 0, -1)))[0].z; TM = at(0, -.9, top - .35, rx=-5, ry=-5)


def grave(P):
    x, y, z = P.T; w = 2.72 + .10 * np.clip(1.4 - z, 0, 1); d2 = np.where(z > 2.55, np.hypot(np.maximum(np.abs(x) - .95, 0), np.maximum(z - 2.55, 0)) - 1.8, np.abs(x) - w); e = np.stack([d2 + .12, np.abs(y) - .5 + .02 * z], 1)
    d = np.linalg.norm(np.maximum(e, 0), axis=1) + np.minimum(e.max(1), 0) - .12; c1, _, _ = cells(P, 1.5, 7); d = cut(d, ell(P, (2.75, -.2, 3.9), (.95, 1.2, .8)) + (c1 - .3) * .4, .03); d = cut(d, ell(P, (-2.9, -.5, 1.5), (.45, .8, .6)) + (c1 - .3) * .3, .03)
    return add(d, box(P, (0, .05, .12), (3.3, .95, .42), .14) + (c1 - .3) * .12, .05)


g = Clay(grave, (-4.2, -1.8, -1.0), (4.2, 1.8, 5.2), .075 if FAST else .036); V0 = g.V.copy(); N = g.nrm(); front = (N[:, 1] < -.6) & (np.abs(V0[:, 0]) < 2.7)
line = V0[:, 0] - (1.55 - (V0[:, 2] - 1.3) * .42 + .16 * np.sin(V0[:, 2] * 4.1) + .08 * np.sin(V0[:, 2] * 11)); crack = np.exp(-(line / .035) ** 2) * (V0[:, 2] > 1.05); off = np.where((line > 0) & (V0[:, 2] > 1.0), 1.0, 0.0)     # it has cracked, and the corner slid a little
g.V = g.V + off[:, None] * np.array([.05, -.03, -.06]) * np.clip((V0[:, 2] - 1.0) / .4, 0, 1)[:, None]
g.chip(.9, .5, .03, 4, smooth=4); g.push(fb(V0, 1.1, 4) * .02 - np.abs(fb(V0, 3.2, 3)) * .03 + fb(V0, 9, 2) * .008 - crack * .11)
rows = [('1865', 1.5, -.12, 3.02), ('ENTER', 1.16, -.1, 1.72)]; ink = letters(V0, rows, bold=.012) * front; print('ink', ink.sum(), front.sum(), V0[ink > .5].min(0), V0[ink > .5].max(0), N[ink > .5].mean(0)); ink = g.soften(ink, 1); g.push(-ink * .085); sh = g.shade(25); N = g.nrm()
moss = np.clip((N[:, 2] - .3) * 1.5, 0, 1) * .8 + .8 * np.clip((.75 - V0[:, 2]) / .7, 0, 1) - ink
pale = rock('gravestone', '#8b9089', '#5b6263', '#b3b7a8', moss='#465a3c', moss2='#71803f', ink='#4c5f45', bump=.012, scale=2.0); stone_ = g.done(pale.m, seed=2, moss=moss, deep=np.clip(sh * 14, -1, 1) + crack, ink=ink); stone_.data.transform(TM)

# ---------------------------------------------------------------- the crooked tree and the roots that hold on to the head
bk = bark('deadbark', '#5a5048', '#1f1a18', '#8c8173', scale=3.4, bump=.03, green=.7); SP = []; tubes = []


def on(x, y, z, out=0.0):
    h = bv.find_nearest(Vector((x, y, z))); return h[0] + h[1] * out


def limb(pts, r0, r1, seed, wob=.0, hug=False):
    P = [Vector(pts[0])]
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); m = max(2, int((b - a).length / .28))
        for i in range(1, m + 1): P.append(a.lerp(b, i / m) + noise.noise_vector((a.lerp(b, i / m) + Vector((seed, 0, 0))) * 1.3) * wob)
    if hug: P = P[:3] + [on(*p, out=r0 * (.8 - .3 * j / len(P))) if p.z > ground(p.x, p.y, RAD) - .1 else p for j, p in enumerate(P[3:])]
    if hug:
        for _ in range(3): P = [P[0]] + [(P[i - 1] + P[i] * 2 + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
    n = len(P); tubes.append(tube(P, [r0 + (r1 - r0) * (i / (n - 1)) ** .8 for i in range(n)], bk.m, seed=seed, sides=9 if r0 > .1 else 5, rough=r0 * .14)); return P


base = on(5.0, -.4, 10.6); tr = limb([base + Vector((-.1, 0, -.5)), base + Vector((.35, -.1, .9)), base + Vector((1.15, -.25, 1.9)), base + Vector((1.2, -.1, 3.0)), base + Vector((2.1, .1, 3.9))], .46, .15, 5, .16)
for i, (k, d, L) in enumerate(((9, (1, -.5, .35), 1.9), (12, (-.7, -.2, .9), 1.7), (15, (.9, .5, .6), 1.6), (18, (-.4, .3, 1), 1.2), (20, (1, -.3, .1), 1.3))):
    a = tr[min(k, len(tr) - 2)]; d = Vector(d).normalized(); e = limb([a, a + d * L * .45 + Vector((0, 0, .12)), a + d * L + Vector((0, 0, -.12 + .2 * (i % 2)))], .15, .04, 20 + i, .12)
    for j in (len(e) // 3, len(e) * 2 // 3): q = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.0, 1))).normalized(); limb([e[j], e[j] + (d * .5 + q) * L * .3, e[j] + (d * .5 + q) * L * .5 + Vector((0, 0, -.1))], .05, .018, 40 + i * 3 + j, .05)
for i, way in enumerate(([(5.0, -1.6, 10.2), (5.6, -3.2, 9.0), (6.0, -2.9, 7.4), (6.6, -1.6, 5.6), (6.4, -2.2, 3.4), (6.6, -3.0, 1.2), (7.4, -3.4, -.4)], [(6.0, .4, 10.0), (7.0, .8, 8.6), (7.2, .7, 6.8), (7.4, 1.2, 4.4), (7.3, 1.4, 2.0), (8.0, 1.2, .2)],
                         [(4.6, -1.6, 11.0), (3.6, -3.0, 11.2), (2.4, -4.2, 10.6), (1.7, -5.2, 9.7)], [(4.8, 1.2, 11.4), (4.6, 3.4, 11.2), (5.4, 5.6, 9.6), (5.8, 7.2, 7.0), (5.2, 8.0, 4.0), (5.4, 8.6, .6)], [(5.8, -3.1, 8.2), (4.9, -4.4, 8.7), (3.9, -5.1, 9.0)])):
    r0 = (.30, .30, .20, .28, .14)[i]; limb([base] * (i < 4) + [on(*q, out=r0 * .35) for q in way], r0, r0 * .34, 60 + i, .16, True)
for i, way in enumerate(([(-6.9, -3.0, .3), (-6.4, -2.5, 2.2), (-6.7, -1.8, 4.2), (-7.3, -.6, 5.7)], [(-7.4, 1.0, .3), (-7.0, 1.2, 3.0), (-7.2, 1.6, 6.0), (-7.0, 1.2, 8.4)], [(-5.6, -4.4, .0), (-5.0, -4.2, 1.6), (-4.7, -3.6, 3.0)])):          # old ivy stems on the other side
    limb([on(*q, out=.05) for q in way], .13, .045, 80 + i, .14, True)
wood_ = join(tubes)

# ---------------------------------------------------------------- small lights live in the eyes: a clump of pale mushrooms in each
G = []; plainm = bpy.data.materials.new('plain'); stems = []; cream = flat('stem', '#8f9c86', .8)
for s in (-1, 1):
    for i in range(11):
        x = s * 2.62 + R.uniform(-1.0, 1.0); y = -3.5 + R.uniform(-.8, .55); h = bv.ray_cast(Vector((x, y, 7.3)), Vector((0, 0, -1)))
        if h[0] is None or h[3] > 2: continue
        z = h[0].z; H = R.uniform(.28, .75) * (1.1 - .25 * abs(y + 3.3)); w = H * R.uniform(.34, .5); lean = R.uniform(-.1, .1); stems.append(tube([(x, y, z - .08), (x + lean * .5, y, z + H * .6), (x + lean, y, z + H)], [.05, .035, .03], cream.m, seed=i, sides=6))
        G.append((lathe([(w * .35, -.02), (w, .02), (w * .93, w * .28), (w * .62, w * .58), (w * .2, w * .74)], plainm, at(x + lean, y, z + H - .02, rx=R.uniform(-9, 9), ry=R.uniform(-9, 9)), sides=10), '#8fc46a', '#e2ffc0'))
for t, size, x, z in rows: G.append((words(t, size, plainm, TM @ at(x, -.435, z), depth=.004), '#5f8a4c', '#93c070'))
tick('modelled'); glow = glows(G); high = join([skull, stone_]); print('dense', tri_count(high), 'wood', tri_count(wood_))
hx = lambda s: tuple(round(v, 2) for v in (s * 2.62, -3.6, 7.05))
finish_landmark('hollow_skull', high, 42000, 17, dict(near=34, lamps=' '.join(f'{v}' for s in (-1, 1) for v in hx(s))), weight=lambda c: (1.55 if c.y < -2.5 and c.z < 9 else 1.7 if c.z > top - .4 and abs(c.x) < 3.4 and abs(c.y) < 1.8 else .8 if c.y > 3 else 1.0), parts=dict(glow=glow), keep=[wood_] + stems, views=('front', 'side', 'grey'))
