"""Ironpeak's giant sword: driven into a red boulder so hard that the stone split and its layers were pushed out. Nobody has pulled it out in all the years, and
everybody has tried. Horns, flames and scrolls grow along it, as in the team's sketch; the way in is the crack under the words."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from sculpt import _G
from inside import glows
reset(); RAD = 27.0; R = random.Random(8); FINE = .125 if FAST else .08; SW = Matrix.Translation((0, .6, 8.2)) @ Matrix.Rotation(math.radians(4), 4, 'Y') @ Matrix.Rotation(math.radians(-1.5), 4, 'X')
LEAN = np.array([.10, .05, .99]); LEAN /= np.linalg.norm(LEAN)


def patch(d, P, c, reach, fn, k=.06, away=False):
    """work out a small form only near its place"""
    i = np.flatnonzero(((P - c) ** 2).sum(1) < reach * reach); d[i] = cut(d[i], fn(P[i]), k) if away else add(d[i], fn(P[i]), k); return d


def plate(c, size, rot):
    M = np.array(Matrix.Rotation(math.radians(rot[2]), 3, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 3, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 3, 'X')); c = np.asarray(c, float)
    return lambda P: box((P - c) @ M, (0, 0, 0), np.asarray(size) / 2, .06)


PLATES = [((-1.9, -1.5, 8.35), (2.3, 1.7, .6), (18, -28, 20)), ((1.95, -1.4, 8.3), (2.0, 1.9, .55), (22, 30, -15)), ((2.3, 1.6, 8.3), (2.2, 1.6, .6), (-15, 27, 24)), ((-2.2, 1.9, 8.2), (2.1, 2.0, .55), (-20, -25, -18)), ((.2, 3.0, 8.2), (2.2, 1.5, .5), (-33, 3, 5)),
          ((-3.5, .1, 8.0), (1.7, 1.5, .45), (3, -16, 40)), ((3.6, .3, 7.7), (1.6, 1.7, .5), (-3, 19, 10))]
for i in range(20):                                                       # what fell off lies round the foot, never on the path
    a = R.uniform(-2.0, math.pi + 2.0 - 3.14 + 2.0); q = R.uniform(7.6, 9.2); x, y = math.sin(a + 1.4) * q, -math.cos(a + 1.4) * q
    if abs(x) < 3.4 and y < 0: x = math.copysign(3.6 + R.random(), x)
    s = R.uniform(.5, 1.7); PLATES.append(((x, y, ground(x, y, RAD) + s * .12), (s * 1.3, s, s * R.uniform(.45, .8)), (R.uniform(-22, 22), R.uniform(-22, 22), R.uniform(0, 360))))
CRACKS = [[(.5, 9.6), (1.7, 8.2), (2.7, 7.45), (4.6, 7.1), (4.95, 5.6), (4.3, 4.2), (4.9, 2.4), (4.6, .4)], [(-.5, 9.6), (-1.5, 8.1), (-2.9, 7.5), (-4.7, 7.0), (-4.9, 5.4), (-5.6, 4.2), (-5.2, 2.2)], [(4.95, 5.6), (6.4, 4.9), (6.8, 3.2)], [(0, 4.7), (.15, 4.4), (0, 4.0)]]


def rockbody(P):
    x, y, z = P.T; d = ell(P, (0, .8, 2.4), (7.6, 8.2, 6.7)); d = add(d, box(P, (-4.6, 1.5, 1.6), (3.3, 4.2, 4.6), 1.6), .8); d = add(d, box(P, (4.9, 2.0, 1.2), (3.1, 4.2, 4.5), 1.5), .7); d = add(d, ell(P, (1.6, 4.4, 2.0), (5.0, 4.6, 5.4)), .6)
    for n, h in (((-.8, -.3, .52), 7.9), ((.8, -.2, .56), 8.2), ((.2, .75, .62), 8.5), ((-.25, .1, .96), 8.5), ((-.75, -.65, .1), 8.1), ((.72, -.68, .12), 8.2)): d = cut(d, -plane(P, n, h), .25)
    return cut(d, -plane(P, (0, -.985, .17), 6.15), .12)                    # the split face that carries the words


def layers(P):
    """red sandstone in beds: each bed worn back by its own amount, the soft ones deepest"""
    lay = P @ LEAN / .82 + fb(P, .16, 2) * .7; i = np.floor(lay).astype(int); f = lay - i; w = _G[(i * 7 + 3) & 255][:, 1]; return (.20 * w - .30 * np.exp(-(np.minimum(f, 1 - f) / .09) ** 2)), i


def body(P):
    x, y, z = P.T; d = rockbody(P); near = np.abs(d) < 1.6; off = np.zeros(len(P)); calm = np.clip((np.abs(x) - 4.0) / .7 + (y + 4) / 2 + np.clip((4.3 - z) / .5, 0, 1) + np.clip((z - 7.5) / .5, 0, 1), .06, 1)
    off[near] = layers(P[near])[0]; d = d - off * calm
    for k, c in enumerate(CRACKS):                                       # cracks run out from the blade and round the words
        q = np.full(len(P), 9.0); X = np.column_stack([x + .10 * np.sin(z * 5 + k), z])
        for j, (a, b) in enumerate(zip(c, c[1:])):
            a, b = np.array(a), np.array(b); h = np.clip((X - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); q = np.minimum(q, np.linalg.norm(X - a - h[:, None] * (b - a), axis=1) - (.24 - .16 * (j + h) / len(c)))
        d = cut(d, np.maximum(q, y + 1.0 - .4 * (z > 7)), .04)
    d = cut(d, np.maximum(np.abs(x + .1 * np.sin(z * 3)) - np.clip((z - 6.6) * .42, 0, 1.35), np.abs(y - .6) - 1.0 - .5 * np.clip(z - 7, 0, 2)), .1)     # the wound the blade made
    X = x - .12 * np.sin(z * 1.9); half = np.where(z < 2.3, 1.5, 1.5 * np.clip(1 - (z - 2.3) / 2.25, 0, 1) ** .62 - np.maximum(z - 4.4, 0)); d = cut(d, np.maximum((np.abs(X) - half) * .85, y + 3.4), .12)      # the way in
    for c, size, rot in PLATES: d = patch(d, P, c, max(size) + .7, plate(c, size, rot), .05)
    side = np.where(y > -2, 1, np.clip((np.abs(x) - 2.6) / 1.5, 0, 1)); e = (z - ground(x, y, RAD) - side * (.9 + .3 * np.sin(x * .8) + .3 * np.sin(y * 1.1 + 1)) * np.exp(-np.maximum(d, 0) / 1.2) + 1.0 * np.clip(d / 2.4, 0, 1)) * .75; return add(d, e, .12)


c = Clay(body, (-11, -9.8, -3.0), (11, 11.2, 10.4), FINE); V0 = c.V.copy(); x, y, z = V0.T; soil = np.clip((.5 - (z - ground(x, y, RAD))) / .5, 0, 1); tick('clay')
panel = (y < -4) * np.clip((4.3 - np.abs(x)) / .4, 0, 1) * np.clip((z - 4.35) / .3, 0, 1) * np.clip((7.35 - z) / .3, 0, 1); calm = (1 - .93 * panel) * (1 - soil * .8)
c.chip(1.4, calm * .8, .22, 1); c.chip(.55, calm * .6, .08, 2, smooth=3); N = c.nrm(); lay = V0 @ LEAN; thin = np.sin((lay + fb(V0, .5, 3) * .10) * 21); up = 1 - np.abs(N[:, 2])
c.push(calm * (thin * .022 * up * np.clip(fb(V0, .4, 2, 9) + .6, 0, 1) + fb(V0, .8, 4, 5) * .05 - np.abs(fb(V0, 2.4, 3, 2)) * .035 + fb(V0, 6, 2) * .012) + soil * fb(V0, 1.5, 3) * .05)
rows = [('PVP WORLD', 1.42, 0, 6.42), ('ENTER', 1.08, 0, 5.12)]; ink = letters(V0, rows, bold=.05) * (y < -4.2) * (c.nrm()[:, 1] < -.5); c.push(-c.soften(ink, 1) * .10); print('ink', ink.sum())
sh = c.shade(20 if FAST else 60); N = c.nrm(); dust = np.clip((N[:, 2] - .55) * 2.2, 0, 1) * .62 + soil * .9; bed = layers(V0)[1]
red = rock('redrock', '#9a4d38', '#6b3329', '#c37a55', moss='#a9663f', moss2='#c48a57', ink='#5a2a22', bump=.03, bands=('#c08a62', .9), lichen='#c9a57e'); boulder_ = c.done(red.m, moss=dust - ink, deep=np.clip(sh * 5.5, -1, 1), ink=ink)
bm = bmesh.new(); bm.from_mesh(boulder_.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < ground(v.co.x, v.co.y, RAD) - .3], context='VERTS'); bm.to_mesh(boulder_.data); bm.free(); tick('rock')

# ---------------------------------------------------------------- the sword, in its own frame: x across, z up, the rock's top at 0
ZW = ([-2.0, .5, 2.6, 4.4, 6.2, 8.0, 9.9], [.62, 1.0, 1.32, 1.5, 1.62, 1.7, 1.6])


def curl(P, pts, r, flat=1.5, tip=.03, n=7):
    """a horn, flame or scroll: a bar with a ridge along it and sharp edges, thinning to a point, on both sides (pts: x, z); flat: how thin it is"""
    A = [Vector((a, 0, b)) for a, b in pts]; from mathutils import geometry; L = []
    for i in range(len(A) - 1):
        p0 = A[max(0, i - 1)]; p3 = A[min(len(A) - 1, i + 2)]
        for t in range(n): t /= n; L.append(.5 * ((2 * A[i]) + (A[i + 1] - p0) * t + (2 * p0 - 5 * A[i] + 4 * A[i + 1] - p3) * t * t + (3 * A[i] - p0 - 3 * A[i + 1] + p3) * t ** 3))
    L.append(A[-1]); m = len(L) - 1; Q = np.column_stack([np.abs(P[:, 0]), 0 * P[:, 0], P[:, 2]]); Y = np.abs(P[:, 1]); C = np.array([p[:] for p in L]); lo, hi = C.min(0) - r - .5, C.max(0) + r + .5; out = np.full(len(P), 3.0); i = np.flatnonzero(((Q > lo) & (Q < hi)).all(1)); q = np.full(len(i), 3.0)
    for j in range(m): f = lambda u: r * max(tip, (.72 + .28 * math.sin(min(1, u * 2.2) * math.pi / 2)) * (1 - u ** 1.9)) ; q = np.minimum(q, rod(Q[i], L[j], L[j + 1], f(j / m), f((j + 1) / m)))
    y = Y[i]; out[i] = np.maximum((q + y * flat) / math.sqrt(1 + flat * flat), y - r * .8 / flat); return out


def bladeform(P):
    x, y, z = P.T; X = np.abs(x); w = np.interp(z, *ZW); w = w + .05 * np.sin(z * 1.7) ; near = np.abs(X - w) < .3; nick = np.zeros(len(P)); nick[near] = np.clip(fb(P[near] * (1, .2, 1), 1.6, 2, 4) - .42, 0, 1) * .5; w = w - nick; u = np.clip(X / w, 0, 1)
    th = np.where(u > .62, .46 * (1 - u) / .38, .46) * np.interp(z, [-2, 1, 10], [.8, 1, 1.12]) + .02; th = th - .15 * np.clip(1 - np.abs(X - w * .30) / (w * .13), 0, 1) ** .6 * (z > .2)      # two long hollows, a ridge between them
    d = np.maximum((X - w) * .8, (np.abs(y) - th) * .72); d = np.maximum(d, z - 9.75)
    for z0, w0, k in ((3.4, 1.38, .85), (5.2, 1.52, 1.0), (7.0, 1.62, 1.15)):                  # flame barbs, growing toward the guard; each one a pair of tongues
        d = add(d, curl(P, [(w0 * .55, z0 - .75), (w0 + .25 * k, z0 - .35), (w0 + .95 * k, z0 + .05), (w0 + 1.12 * k, z0 + .85 * k), (w0 + .62 * k, z0 + 1.75 * k)], .50 * k, 1.7), .10); d = add(d, curl(P, [(w0 * .6, z0 - .1), (w0 + .3 * k, z0 + .3), (w0 + .42 * k, z0 + .95 * k), (w0 + .10 * k, z0 + 1.35 * k)], .33 * k, 1.7), .08)
    return d


GUARD = [([(0, 9.95), (1.5, 9.65), (3.1, 10.1), (4.0, 11.35), (3.75, 12.7), (3.15, 13.6)], .80), ([(1.2, 10.1), (1.75, 11.0), (1.55, 11.9), (1.95, 12.7)], .40), ([(2.2, 10.2), (2.7, 11.1), (2.45, 11.9), (2.75, 12.6)], .36), ([(.55, 10.4), (.95, 11.2), (.8, 11.8), (1.1, 12.3)], .30),
         ([(.4, 9.7), (2.2, 9.35), (3.15, 8.3), (2.75, 7.1), (1.75, 6.9), (1.35, 7.7), (1.95, 8.2)], .42), ([(2.9, 9.4), (3.75, 8.8), (3.85, 7.9), (3.35, 7.2)], .30), ([(.3, 9.2), (.8, 8.2), (.55, 7.2), (.05, 6.2)], .26)]
CREST = [([(.25, 15.2), (1.0, 15.0), (1.65, 15.6), (1.7, 16.4), (1.3, 17.1)], .36), ([(.3, 14.8), (1.1, 14.5), (1.5, 13.9), (1.2, 13.3)], .25), ([(1.0, 14.6), (1.75, 14.75), (2.0, 14.4)], .17), ([(.2, 15.9), (.55, 16.3), (.42, 16.9)], .2)]


def brassform(P):
    d = np.full(len(P), 3.0)
    for pts, r in GUARD: d = add(d, curl(P, pts, r * 1.12, 1.0), .05)
    for pts, r in CREST: d = add(d, curl(P, pts, r * 1.15, 1.0), .04)
    d = add(d, ell(P, (0, 0, 10.05), (1.05, .74, 1.2)), .15); d = cut(d, ell(np.column_stack([P[:, 0], np.abs(P[:, 1]), P[:, 2]]), (0, .95, 10.05), (.70, .45, .85)), .05)
    for z, r in ((10.95, .62), (14.05, .66), (14.3, .52)): d = add(d, np.hypot(np.hypot(P[:, 0], P[:, 1]) - r * .72, P[:, 2] - z) - .19, .04)
    d = add(d, ell(P, (0, 0, 15.25), (.82, .60, 1.0)), .1); d = add(d, rod(P, (0, 0, 15.9), (0, 0, 17.0), .34, .04), .1); return cut(d, ell(np.column_stack([P[:, 0], np.abs(P[:, 1]), P[:, 2]]), (0, .62, 15.2), (.27, .3, .5)), .04)


fs = .07 if FAST else .045; b = Clay(bladeform, (-3.9, -1.1, -2.6), (3.9, 1.1, 10.2), fs); V = b.V.copy(); N = b.nrm(); c1, c2, _ = cells(V * (1, .4, 1), 2.6, 5); b.push(-.022 * np.clip(1 - c1 / .30, 0, 1) + fb(V, 1.2, 3) * .012 - .03 * np.clip(fb(V * (1, 1, .15), 1.4, 3, 7) - .35, 0, 1))
sh = b.shade(14); w = np.interp(V[:, 2], *ZW); out_ = np.abs(V[:, 0]) / w; edge = np.clip((out_ - .80) / .18, 0, 1) * (out_ < 1.03) + np.clip(-sh * 22 - .1, 0, 1); heat = np.clip(1 - (V[:, 2] + .6 + fb(V, .7, 3) * .6) / 3.6, 0, 1)
st = Paint('steel'); n1 = st.noise(.9, detail=5, warp=.5); n2 = st.noise(7, (1, 1, .25), 5, off=4); n3 = st.noise(30, detail=2, off=8); col = st.mix(st.ramp(n1, .32, .68), lin('#45434f'), lin('#6a6771')); col = st.scale(col, st.math('MULTIPLY_ADD', n2, .8, .6)); col = st.mix(st.math('MULTIPLY', st.ramp(st.val('edge'), .1, .9), .75), col, lin('#b4adb0'))
h = st.val('moss'); col = st.mix(st.math('MULTIPLY', st.ramp(h, .05, .35), .55), col, lin('#40456e')); col = st.mix(st.math('MULTIPLY', st.ramp(h, .3, .6), .6), col, lin('#6d3a58')); col = st.mix(st.math('MULTIPLY', st.ramp(h, .55, .9), .75), col, lin('#b0713a')); d = st.val('deep'); col = st.mix(st.math('MULTIPLY', st.ramp(d, .05, .7), .8), col, lin('#1c191f'))
st.col = st.mix(st.math('MULTIPLY', st.ramp(st.noise(2.2, detail=6, off=31), .60, .72), .5), col, lin('#6e4a3a')); st.height, st.depth = st.math('ADD', st.math('MULTIPLY', n2, .6), st.math('MULTIPLY', n3, .3)), .012; st.rough = st.math('MULTIPLY_ADD', n2, .3, .34); st.metal = .55
blade = b.done(st.m, 1, moss=heat, deep=np.clip(sh * 14, -1, 1), edge=np.clip(edge, 0, 1)); blade.data.transform(SW); tick('blade')
g = Clay(brassform, (-5.2, -1.3, 5.7), (5.2, 1.3, 17.4), fs); V = g.V.copy(); c1, _, _ = cells(V, 3.4, 9); g.push(-.02 * np.clip(1 - c1 / .24, 0, 1) + fb(V, 1.5, 3) * .010)
ax = np.abs(V[:, 0]); line = np.abs(np.sin((np.hypot(ax - 1.9, V[:, 2] - 9.0)) * 9)); eng = np.exp(-(line / .22) ** 2) * (np.abs(g.nrm()[:, 1]) > .75) * (V[:, 2] < 13); g.push(-eng * .035); sh = g.shade(14); br = iron('brass', '#6f4f27', '#d9b06a', '#3f5f58', rusty=.5, metal=.75, bump=.012)
g.V = g.V; brass = g.done(br.m, 2, deep=sh * 10); a = brass.data.attributes['gco']; a.data.foreach_set('vector', (V * .55).astype(np.float32).ravel()); brass.data.transform(SW); tick('brass')
le = leather('grip', '#6e2438') if 'leather' in globals() else flat('grip', '#6e2438', .8); K = []; m = 150
K.append(lathe([(.40, 10.8), (.44, 11.6), (.47, 12.5), (.43, 13.4), (.40, 14.1)], le.m, SW, seed=3, sides=20, rough=.01)); K.append(tube([(math.cos(t) * .44, math.sin(t) * .44, 11.05 + t / 52 * 2.95) for t in np.linspace(0, 52, m)], [.10] * m, le.m, SW, seed=4, sides=5, rough=.012))
gem = flat('gem', '#8c2620', .12)
for s in (-1, 1): K.append(ball((.58, .30, .72), gem.m, SW @ Matrix.Translation((0, s * .60, 10.05)), seg=20)); K.append(ball((.22, .16, .42), gem.m, SW @ Matrix.Translation((0, s * .46, 15.2)), seg=12))
cream = flat('inlay', '#e9d6b0', .8); tilt = math.degrees(math.atan2(.17, .985))
for t, size, x, z in rows: K.append(words(t, size, cream.m, at(x, -(6.15 - .17 * z) / .985 + .035, z, rx=-tilt), depth=.05))          # pale stone set into the cut letters
plainm = bpy.data.materials.new('plain'); G = []
for s in (-1, 1):                                                         # the last of the forge's heat, low in the ridge of the blade
    pts = [(.05 * math.sin(t * 2.2), s * (.47 + .012 * t), t) for t in np.linspace(.35, 5.4, 18)]; G.append((tube(pts, [.075 * (1 - i / 18) + .012 for i in range(18)], plainm, SW, sides=5), '#ff9a3c', '#a83a18'))
high = join([boulder_, blade, brass]); print('dense', tri_count(high), 'kept', sum(tri_count(k) for k in K))
finish_landmark('iron_sword', high, 47000, 25, dict(near=40), weight=lambda q: (1.6 if q.y < -3.5 and q.z < 8 else 1.35 if q.z > 8.4 else .72 if q.y > 2 else 1.0), parts=dict(glow=glows(G) if not os.environ.get('ART_LOOK') else None), keep=K, reach=.22)
