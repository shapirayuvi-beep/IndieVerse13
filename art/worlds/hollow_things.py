"""What stands round Hollowmoon's skull: the wooden porch in its mouth, the sign with two bats for letters, graves with small jokes on them, a bent iron fence, crooked lamps, a bare
tree and the friend who lives here and is very glad to see you."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from inside import glows
reset(); R = random.Random(9); made, high = [], []; oldw = wood('oldwood', '#5a4f48', '#2a2322', '#8a7d6c', bump=.009, mossy=True).m; dark = wood('darkwood', '#4a3a34', '#211a1a', '#6f5b4c').m; fe = iron('iron', '#2f2f34', '#74747a', '#5e3d2a').m; tin = iron('tin', '#4a4d50', '#9a9c94', '#5e4431').m
cream = flat('cream', '#d8cfa8', .8).m; batm = cloth('bat', '#3b3246').m; bk = bark('bare', '#554c47', '#1d1818', '#877c70', scale=3.6, bump=.03, green=.6).m; st = rock('graves', '#7d8580', '#50575a', '#a9ae9f', moss='#465a3c', moss2='#6b7a40', ink='#2f3330', bump=.010, scale=2.4)
plainm = bpy.data.materials.new('plain')
def add_(nm, o, h=None, parts=None, **tags): made.append((nm, o, parts or {}, tags)); high.append(h if h is not None else dup(o))
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def hang(M, k=1.0): p, g = lantern(M, tin, fe, k); return p, g

# the porch in the mouth: posts that lean, a door of old boards a hand's breadth open, light behind it
P, G = [], []
for s in (-1, 1): P.append(slab((.30, .34, 3.75), oldw, at(s * 1.62, -.18, 1.75, ry=-s * 1.6), seed=3 + s, cuts=(1, 1, 7), edge=.03, rough=.02, bend=.05, chips=.05)); P.append(slab((.2, .24, 1.0), oldw, at(s * 1.28, -.2, 3.2, ry=-s * 45), seed=8 + s, cuts=(1, 1, 3), edge=.02, rough=.012))
P.append(slab((4.0, .42, .36), oldw, at(0, -.18, 3.72, ry=1.6), seed=5, cuts=(9, 1, 1), edge=.035, rough=.02, bend=.06, chips=.05, grain='x')); P += shingles(dark, at(0, -1.02, 3.72, rx=0) @ at(rx=-62), 4.2, .95, 7, 4, .22, .4)
for i in range(5): P.append(slab((.36, .06, 2.9), dark, at(-1.5 + .15 + i * .60 / 1.0 * .0, 0, -9), seed=1)) if False else None
P = [p for p in P if p]
for s, turn in ((-1, 0), (1, 16)):                                            # two leaves; the right one stands open a little
    H = Matrix.Translation((s * 1.42, -.06, 0)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    for i in range(4): w = .345; P.append(slab((w - .012, .06, 3.3 + R.uniform(-.05, .05) - .10 * i * (s < 0) * 0), dark if (i + s) % 3 else oldw, H @ at(-s * (w / 2 + i * w), 0, 1.72), seed=20 + i + s * 5, cuts=(1, 0, 8), edge=.01, rough=.006, bend=.01, chips=.04))
    for z in (.6, 2.8): P.append(slab((1.3, .02, .1), fe, H @ at(-s * .66, -.042, z), seed=30 + int(z), cuts=(6, 0, 1), edge=.005, rough=.006, grain='x')); P += [lathe([(.026, 0), (.02, .014), (.006, .02)], fe, H @ at(-s * (.15 + j * .26), -.052, z, rx=90), sides=6) for j in range(5)]
    P.append(tube([(-s * 1.2 + math.sin(a) * .1, -.09, 1.6 + math.cos(a) * .1) for a in [k / 12 * math.tau for k in range(13)]], .016, fe, H, sides=5))
for i in range(4): P.append(slab((3.2, .34, .10), oldw, at(R.uniform(-.05, .05), -.95 + i * .32, .07, rz=R.uniform(-1, 1)), seed=40 + i, cuts=(7, 1, 0), edge=.015, rough=.01, bend=.02, grain='x', chips=.05))
G.append((slab((2.9, .02, 3.4), plainm, at(0, .22, 1.72)), '#ff9a3e', '#ffd38a')); lamps = []
for s in (-1, 1): p, g = hang(at(s * 1.72, -.62, 3.25, ry=s * 4), 1.25); P += p; P.append(tube([(s * 1.68, -.3, 3.35), (s * 1.70, -.62, 3.40), (s * 1.72, -.62, 3.26)], .02, fe, sides=5)); G.append((g, '#ffb65c', '#ffe0a0')); lamps += [s * 1.72, -.62, 2.85]
add_('hollow_door', join(P), parts=dict(glow=glows(G)), size=4, near=14, lamps=' '.join(map(str, lamps)))

# the sign: two rough boards on crooked posts, bats for the letter O
def bat(M, k):
    out = [ball((.13 * k, .09 * k, .17 * k), batm, M, seg=10)] + [lathe([(.05 * k, 0), (.03 * k, .06 * k), (.004, .13 * k)], batm, M @ at(s * .07 * k, 0, .13 * k, ry=s * 14), sides=5) for s in (-1, 1)] + [ball((.026 * k,) * 3, cream, M @ at(s * .05 * k, -.085 * k, .05 * k), seg=6) for s in (-1, 1)]
    for s in (-1, 1):
        pts = [(.08, .06), (.22, .24), (.50, .20), (.58, -.02), (.47, .03), (.40, -.11), (.30, -.02), (.21, -.14), (.09, -.06)]; bm = bmesh.new(); f = [bm.verts.new((s * a * k, -.05 * k - .10 * abs(a) * k, b * k)) for a, b in pts]; c = [bm.verts.new((s * a * k, -.03 * k - .10 * abs(a) * k, b * k)) for a, b in pts]; n = len(pts)
        bm.faces.new(f); bm.faces.new(c[::-1]); [bm.faces.new((f[i], c[i], c[(i + 1) % n], f[(i + 1) % n])) for i in range(n)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); out.append(finish(bm, batm, M, 3))
    return out
P = [tube([(s * 1.75, .1, -.7), (s * 1.8, .1, .8), (s * 1.72, .1, 2.0), (s * 1.86, .1, 2.0 + .75 + .2 * s)], [.15, .12, .11, .08], oldw, seed=4 + s, sides=9, rough=.025) for s in (-1, 1)]
for i, (z, h, w) in enumerate(((2.06, .72, 4.5), (1.30, .72, 4.2))): P.append(slab((h, .09, w), oldw, at(0, -.06, z, ry=90 + (2.2 if i else -1.6)), seed=50 + i, cuts=(2, 0, 9), edge=.03, rough=.014, bend=.03, chips=.08))
def lettered(text, z, size, tilt, step):
    x = -(len(text) - 1) / 2 * step
    for ch in text:
        M = at(x, -.13, z - x * math.tan(math.radians(tilt)), ry=tilt); P.extend(bat(M, size * 1.05) if ch == 'O' else [words(ch, size, cream, M, depth=.02, seed=ord(ch))]); x += step
lettered('HORROR', 2.06, .62, -1.6, .66); lettered('WORLD', 1.30, .62, 2.2, .70)
for s in (-1, 1): P += [tube([(s * 1.78 + math.cos(a) * .15, .03 + math.sin(a) * .2, zz + .02 * math.sin(2 * a)) for a in [k / 10 * math.tau for k in range(11)]], .02, bk, sides=5) for zz in (1.35, 2.05)]
add_('hollow_sign', join(P), size=4, near=12)

# graves: each one cut from its own stone, with something small to read
def grave(nm, w, h, rows, seed, top):
    def f(P_):
        x, y, z = P_.T; r = w * top; a = np.where(z > h - r, np.hypot(np.maximum(np.abs(x) - (w - r), 0), z - h + r) - r, np.abs(x) - w); e = np.stack([a + .05, np.abs(y) - .13 + .03 * z + .05], 1); d = np.linalg.norm(np.maximum(e, 0), axis=1) + np.minimum(e.max(1), 0) - .05
        d = cut(d, ell(P_, (w * (1 if seed % 2 else -1), 0, h * .93), (.2, .4, .17)) + fb(P_, 5, 2, seed) * .05, .02); return add(d, box(P_, (0, 0, .0), (w + .12, .27, .16), .05), .02)
    c = Clay(f, (-w - .4, -.5, -.4), (w + .4, .5, h + .3), .03 if FAST else .018); V = c.V.copy(); N = c.nrm(); front = N[:, 1] < -.6; c.chip(.22, .5, .014, seed, smooth=3); ink = c.soften(letters(V, rows, bold=.004) * front, 1); c.push(fb(V, 4, 4, seed) * .010 - ink * .026 - .03 * np.exp(-((V[:, 0] - .5 * w + .3 * (V[:, 2] - h * .5) + .04 * np.sin(V[:, 2] * 14)) / .012) ** 2) * (V[:, 2] > h * .45)); sh = c.shade(14); N = c.nrm()
    hi = c.done(st.m, seed, moss=np.clip((N[:, 2] - .3) * 1.4, 0, 1) * .75 + .7 * np.clip((.35 - V[:, 2]) / .3, 0, 1) - ink, deep=np.clip(sh * 30, -1, 1), ink=ink); add_(nm, low_from(hi, 1100, nm), hi, size=1.4, near=7)
grave('hollow_grave_a', .52, 1.35, [('BACK IN', .24, 0, .95), ('5 MIN', .24, 0, .66)], 1, .98); grave('hollow_grave_b', .60, 1.12, [('AFK', .40, 0, .66)], 2, .35); grave('hollow_grave_c', .46, 1.5, [('LOST', .25, 0, 1.08), ('THE KEY', .19, 0, .78)], 3, .7)

# a length of iron fence, bent where something large sat on it
P = [];
for z, r in ((.25, .022), (1.05, .024)): P.append(tube([(x, .02 * math.sin(x * 3), z - .10 * math.exp(-((x - .4) / .5) ** 2) * (z > 1)) for x in np.linspace(-1.3, 1.3, 12)], r, fe, sides=5))
for i in range(9):
    x = -1.2 + i * .3; b = .22 * math.exp(-((x - .4) / .45) ** 2); h = 1.35 + .07 * math.sin(i * 2.1) - b * .4; P.append(tube([(x, 0, -.15), (x, -.02, .6), (x + b * .5, -b, h)], [.016, .016, .014], fe, seed=i, sides=5)); P.append(lathe([(.012, 0), (.036, .04), (.020, .10), (.003, .19)], fe, Matrix.Translation((x + b * .5, -b, h - .01)), sides=5))
for s in (-1, 1): P.append(tube([(s * 1.36, 0, -.25), (s * 1.36, 0, 1.5)], .045, fe, sides=7)); P.append(ball((.075,) * 3, fe, Matrix.Translation((s * 1.36, 0, 1.55)), seg=8))
add_('hollow_fence', join(P), size=2, near=8)

# a crooked lamp on a pole that has given up standing straight
P = [tube([(0, 0, -.5), (.10, 0, .7), (-.10, .03, 1.7), (.12, 0, 2.6), (.5, 0, 3.05), (.86, 0, 2.95), (.92, 0, 2.72)], [.11, .09, .08, .07, .055, .045, .03], bk, seed=6, sides=8, rough=.02)]; p, g = hang(at(.92, 0, 2.74, ry=5), 1.25); P += p
for k in range(5): a = k * 1.26; P.append(setmoss(slab((.26, .22, .18), stone('foot', '#737d78', '#464d52', '#a0a99c').m if k == 0 else P[-1].data.materials[0], at(math.cos(a) * .2, math.sin(a) * .2, .02, rz=a * 57), seed=k + 70, cuts=(1, 1, 1), edge=.04, rough=.015), .8))
add_('hollow_lamp', join(P), parts=dict(glow=glows([(g, '#ffb65c', '#ffe0a0')])), size=2.5, near=9, lamps='.92 0 2.36')

# a bare tree
T = []; rn = random.Random(12)
def limb(p, d, L, r, dep):
    n = max(4, int(L / .4)); pts, rad = [p.copy()], [r]; d = d.normalized()
    for i in range(n): d = (d + Vector((rn.gauss(0, .24), rn.gauss(0, .24), rn.gauss(.05, .16)))).normalized(); pts.append(pts[-1] + d * L / n); rad.append(max(.012, r * (1 - .82 * (i + 1) / n)))
    T.append(tube(pts, rad, bk, seed=len(T), sides=(10, 6, 4, 3)[dep], rough=r * .16))
    if dep < 3:
        for j in range((5, 4, 3)[dep]): i = max(1, int(n * (.32 + .66 * j / 4))); i = min(i, n - 1); limb(pts[i], d * .4 + Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.uniform(-.1, .7))), L * rn.uniform(.38, .6), rad[i] * .66, dep + 1)
limb(Vector((0, 0, -.5)), Vector((.12, 0, 1)), 5.6, .42, 0)
for i in range(6): a = i * 1.05 + .3; T.append(tube([(0, 0, .55), (math.cos(a) * .5, math.sin(a) * .5, .22), (math.cos(a) * 1.0, math.sin(a) * 1.0, .04), (math.cos(a + .3) * 1.5, math.sin(a + .3) * 1.5, -.2)], [.24, .17, .11, .04], bk, seed=90 + i, sides=6, rough=.02))
add_('hollow_tree', join(T), size=6, near=14)

# the friend: moss grey, round, two horns like snail shells, a grin much too wide
fur_ = rock('hide', '#6b6478', '#3f3a4c', '#948ca2', moss='#5d6a45', moss2='#7f8a55', bump=.006, scale=5, lichen='#a59db4')
def friend(P_):
    M = np.column_stack([np.abs(P_[:, 0]), P_[:, 1:]]); z = P_[:, 2]; d = ell(P_, (0, 0, .62), (.62, .52, .64)); d = add(d, ell(P_, (0, .05, .25), (.72, .6, .42)), .2); d = add(d, ell(M, (.36, -.42, .10), (.17, .22, .13)), .08); d = add(d, ell(M, (.62, -.25, .52), (.13, .17, .28)), .1)
    for i in range(7): t = i / 6 * 4.4; d = add(d, ell(M, (.40 + math.cos(t) * .17 * (1 - i * .09), .02, 1.10 + math.sin(t) * .17 * (1 - i * .09)), (.10 - i * .010,) * 3), .05)
    d = cut(d, ell(M, (.22, -.56, .80), (.155, .17, .165)), .03); x, y = P_[:, 0], P_[:, 1]; m = np.maximum(np.abs(z - .44 - .55 * x * x) - (.085 - .15 * x * x), np.abs(x) - .42); return cut(d, np.maximum(m, np.maximum(y + .30, 0) - 0), .03)
c = Clay(friend, (-1, -1, -.4), (1, 1, 1.7), .035 if FAST else .02); V = c.V.copy(); c.chip(.16, .6, .012, 5, smooth=4); c.push(fb(V, 7, 3) * .012); sh = c.shade(14); N = c.nrm(); hi = c.done(fur_.m, 7, moss=np.clip((N[:, 2] - .55) * 1.6, 0, 1) * .8, deep=np.clip(sh * 22, -1, 1)); lo = low_from(hi, 2400, 'f'); K = []; ink_ = flat('pupil', '#17141c', .25).m; toothm = flat('tooth', '#e4dcc0', .5).m
for s in (-1, 1): K.append(ball((.125, .10, .135), toothm, Matrix.Translation((s * .22, -.44, .80)), seg=12)); K.append(ball((.055, .035, .07), ink_, Matrix.Translation((s * .205, -.532, .79)), seg=10))
for i in range(7): x = -.33 + i * .11; K.append(slab((.085, .06, .085), toothm, at(x, -.47 + .55 * x * x, .455 + .5 * x * x + .02, ry=R.uniform(-6, 6)), seed=i, cuts=(1, 0, 1), edge=.014))
K = join(K); add_('hollow_friend', join([lo, dup(K)]), join([hi, K]), size=1.6, near=9)
if os.environ.get('ART_LOOK'): [h.data.transform(Matrix.Translation(((i % 5) * 5, 0, -(i // 5) * 7))) for i, h in enumerate(high)]; look(join(high), 'hollow_things', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'hollow_things', 2048, aodist=.5, high=high, reach=.05, reviews=False, weight=lambda c: 1.5 if 50 < c.x < 110 or c.x > 170 else .75 if 145 < c.x < 170 else 1.0)
