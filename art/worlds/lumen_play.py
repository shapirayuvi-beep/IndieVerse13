"""The pieces of Game Match that are seen from near, in the frames the game already uses: the sword (blade up +z, 3 m from guard to point), the frame that holds a game's picture
(opening 2.0 by 2.67, middle at the origin, front to -y) and the two lit pointers for PASS and WISHLIST (1.4 m high, middle at the origin)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from crystal import *
from inside import glows
reset(); made, high = [], []; plainm = bpy.data.materials.new('plain'); am = crystalpaint('amethyst', '#40255e', '#7a4aa0', '#d8a8dc').m
br = iron('brass', '#a5803c', '#f2d890', '#4f7d70', rusty=.12, metal=.8, bump=.002).m; dk = iron('gunmetal', '#34333f', '#7c7c94', '#5b4038', rusty=.25, metal=.7, bump=.002).m; lea = leather('grip', '#5a3040'); lea = getattr(lea, 'm', lea)
st = Paint('steel'); a_ = st.noise(3, (1, 1, .12), 5); b_ = st.noise(30, (1, 1, .3), 4, off=3); c_ = st.mix(st.ramp(a_, .35, .65), lin('#98a4b4'), lin('#d3dbe2')); c_ = st.mix(st.math('MULTIPLY', st.ramp(b_, .60, .72), .35), c_, lin('#6c7486')); c_ = st.mix(st.val('ink'), c_, lin('#d8ae58')); c_ = st.mix(st.math('MULTIPLY', st.ramp(st.val('deep'), .02, .3), .7), c_, lin('#4a5468')); st.col = c_; st.height, st.depth, st.rough, st.metal = b_, .0008, st.math('MULTIPLY_ADD', b_, .22, .24), .75; st = st.m
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def add_(nm, o, h, G, **tags): made.append((nm, o, dict(glow=glows(G)), tags)); high.append(h)


# ---------------------------------------------------------------- the sword: a long leaf of steel, engraved with a path of stars; the guard is two worn wings
def blade(P):
    x, y, z = P.T; u = np.clip((z - .30) / 2.95, 0, 1); w = .150 + .022 * np.sin(u * math.pi * 1.15) - .030 * u; w = np.where(z > 2.62, w * np.sqrt(np.clip((3.26 - z) / .64, 0, 1)), w); t = .036 - .012 * u; nick = .010 * np.clip(fb(P * (0, 0, 1), 6, 2, 3) - .55, 0, 1); d = (np.abs(x) / np.maximum(w - nick, 1e-3) + np.abs(y) / t - 1) * t * .9; f = np.maximum(np.maximum(np.abs(x) - .034, .021 - np.abs(y) + 0), np.maximum(z - 2.35, .48 - z)); d = np.maximum(d, -np.maximum(np.maximum(np.abs(x) - .036, np.abs(z - 1.42) - .94), .012 - np.abs(y))); return np.maximum(d, .24 - z)
def skin2(f, lo, hi, s):            # skin() works on a coarse grid of half a metre: this one is made for small things
    import sculpt; keep = sculpt.skin.__defaults__; sculpt.skin.__defaults__ = (.06,); c = Clay(f, lo, hi, s); sculpt.skin.__defaults__ = keep; return c
c = skin2(blade, (-.24, -.09, .2), (.24, .09, 3.32), .010 if FAST else .006); V = c.V.copy(); ink = np.zeros(len(V)); front = np.abs(V[:, 0])
for i, (sx, sz) in enumerate(((-.085, .62), (.08, .86), (-.075, 1.12), (.085, 1.36), (-.085, 1.60), (.075, 1.85), (-.07, 2.08), (.06, 2.30))):
    a = np.arctan2(V[:, 0] - sx, V[:, 2] - sz); q = np.hypot(V[:, 0] - sx, V[:, 2] - sz); ink = np.maximum(ink, q < .021 * (.55 + .45 * np.abs(np.cos(a * 2)) ** 3))
    if i < 7: nx, nz = ((.08, .86), (-.075, 1.12), (.085, 1.36), (-.085, 1.60), (.075, 1.85), (-.07, 2.08), (.06, 2.30))[i]; e = np.array([nx - sx, nz - sz]); L = np.hypot(*e); t = np.clip(((V[:, 0] - sx) * e[0] + (V[:, 2] - sz) * e[1]) / L ** 2, .14, .86); ink = np.maximum(ink, (np.hypot(V[:, 0] - sx - t * e[0], V[:, 2] - sz - t * e[1]) < .004) * (front > .042))
c.push(-ink * .002); bl = c.done(st, 1, ink=ink, deep=np.clip(c.shade(8) * 60, -1, 1)); lob = low_from(bl, 700, 'blade')
def guard(P):
    x, y, z = P.T; X = np.abs(x); d = np.full(len(P), 9.0); pts = [(0, .16), (.16, .20), (.32, .29), (.46, .43), (.54, .60)]
    for (x0, z0), (x1, z1), r0, r1 in zip(pts, pts[1:], (.082, .070, .054, .038), (.070, .054, .038, .012)): d = add(d, rod(np.column_stack([X, y * 1.0, z]), (x0, 0, z0), (x1, 0, z1), r0, r1), .03)
    for k, (a, L) in enumerate(((1.02, .20), (.80, .18), (.60, .15))): s0 = np.array([.17 + .105 * k, 0, .19 + .045 * k * k + .02 * k]); d = add(d, rod(np.column_stack([X, y * 1.5, z]), s0, s0 + np.array([math.cos(a - 1.75), 0, math.sin(a - 1.75)]) * L, .036, .010), .02)      # three feathers below each wing
    d = add(d, ell(P, (0, 0, .20), (.135, .092, .125)), .03); d = np.maximum(d, -np.maximum(np.hypot(x, z - .20) - .070, .055 - np.abs(y))); return np.minimum(d, np.maximum(np.abs(np.hypot(x, z - .20) - .082) - .014, np.abs(y) - .098))
c = skin2(guard, (-.66, -.14, -.12), (.66, .14, .72), .012 if FAST else .0065); V = c.V.copy(); c.push(fb(V, 14, 3) * .0015 - .004 * (np.abs(np.sin(np.abs(V[:, 0]) * 60 + V[:, 2] * 30)) > .93) * (np.abs(V[:, 0]) > .13)); gd = c.done(br, 2, deep=np.clip(c.shade(8) * 40, -1, 1)); log = low_from(gd, 900, 'guard')
P = [lathe([(.05, .10), (.062, .02), (.055, -.18), (.062, -.36), (.058, -.40)], lea, sides=14, rough=.001), tube([(math.cos(t) * .063, math.sin(t) * .063, .08 - t / math.tau * .066) for t in np.linspace(0, math.tau * 6.8, 90)], .0085, br, sides=5), lathe([(.055, -.385), (.082, -.40), (.086, -.43), (.070, -.445)], br, sides=16), lathe([(.02, -.60), (.05, -.585), (.105, -.52), (.105, -.48), (.05, -.44)], br, sides=8, flat=True), spire(.18, .05, am, at(0, 0, -.57, rx=180), 5)]
G = [(slab((.052, .030, 1.84), plainm, at(0, 0, 1.42)), '#63c6dc', '#c6f4fa'), (ball((.055, .055, .055), plainm, at(0, -.058, .20), seg=12), '#a06ae0', '#e0c4ff'), (ball((.055, .055, .055), plainm, at(0, .058, .20), seg=12), '#a06ae0', '#e0c4ff')]
add_('match_sword', join([lob, log] + [dup(q) for q in P]), join([bl, gd] + P), G, size=3.4, near=14); tick('sword')

# ---------------------------------------------------------------- the frame: brass over dark metal, corner hinges, two small gears, clips that hold the picture
W, H = 1.0, 1.335; P, G = [], []
for s in (-1, 1): P += [slab((2.30, .17, .15), dk, at(0, .02, s * (H + .075)), seed=s + 1, cuts=(8, 1, 1), edge=.022, rough=.002, grain='x'), slab((.15, .17, 2.70), dk, at(s * (W + .075), .02, 0), seed=s + 4, cuts=(1, 1, 8), edge=.022, rough=.002), slab((2.06, .05, .045), br, at(0, -.085, s * (H + .022)), seed=5, cuts=(8, 0, 0), edge=.01, grain='x'), slab((.045, .05, 2.72), br, at(s * (W + .022), -.085, 0), seed=6, cuts=(0, 0, 8), edge=.01), slab((2.28, .04, .028), br, at(0, -.075, s * (H + .125)), seed=7, cuts=(8, 0, 0), edge=.008, grain='x'), slab((.028, .04, 2.9), br, at(s * (W + .125), -.075, 0), seed=8, cuts=(0, 0, 8), edge=.008)]
for sx in (-1, 1):
    for sz in (-1, 1): M = at(sx * (W + .075), -.01, sz * (H + .075)); P += [lathe([(.02, .12), (.15, .12), (.19, .08), (.19, -.10), (.02, -.10)], br, M @ at(rx=90), sides=20, rough=.001), lathe([(.02, .16), (.055, .155), (.08, .12)], dk, M @ at(rx=90), sides=12), slab((.40, .05, .10), br, M @ at(-sx * .24, -.085, 0), seed=3, cuts=(2, 0, 0), edge=.012), slab((.10, .05, .40), br, M @ at(0, -.085, -sz * .24), seed=4, cuts=(0, 0, 2), edge=.012)] + [ball((.018, .012, .018), dk, M @ at(-sx * q, -.115, 0), seg=6) for q in (.25, .38)] + [ball((.018, .012, .018), dk, M @ at(0, -.115, -sz * q), seg=6) for q in (.25, .38)]
def cog(M, r, n, m): P.append(lathe([(.02, .035), (r * .30, .035), (r * .34, .02), (r * .78, .02), (r * .80, .03), (r * .93, .03), (r * .93, -.03), (.02, -.03)], m, M @ at(rx=90), sides=28)); P.extend([slab((r * .16, .055, r * .17), m, M @ at(math.cos(a) * r, 0, math.sin(a) * r, ry=90 - math.degrees(a)), cuts=(0, 0, 0), edge=.006) for a in [i / n * math.tau for i in range(n)]])
cog(at(0, -.09, H + .24), .20, 14, br); cog(at(.29, -.075, H + .20), .12, 9, dk); cog(at(-.27, -.075, H + .19), .10, 8, dk); P += [slab((.62, .09, .13), dk, at(0, .02, H + .19), seed=9, cuts=(3, 0, 0), edge=.02), slab((2.06, .05, 2.74), dk, at(0, .08, 0), seed=10, cuts=(3, 0, 3), edge=.01), lathe([(.02, .10), (.20, .10), (.24, .04), (.24, -.04), (.02, -.04)], br, at(0, .16, 0, rx=-90), sides=22)] + [slab((.09, .03, .16), br, at(s * .97, -.075, z), seed=11, edge=.01) for s in (-1, 1) for z in (-.62, 0, .62)]; G = [(ball((.055, .03, .055), plainm, at(0, -.13, H + .24), seg=12), '#5fd0d8', '#c8fff8')]
add_('match_card', join(P), None, G, size=3, near=12); high[-1] = dup(made[-1][1]); tick('card')

# ---------------------------------------------------------------- the pointers: a brass channel with a bent glass tube in it
def pointer(side, cols, heart):
    P, G = [], []; tip, back, hh = side * .36, -side * .30, .62; path = [(back, hh), (tip, 0), (back, -hh)]
    for a, b in zip(path, path[1:]):
        a, b = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1])); d = b - a; an = math.degrees(math.atan2(d.x, d.z)); M = Matrix.Translation((a + b) / 2) @ at(ry=an); L = d.length; P += [slab((.30, .10, L + .10), dk, M @ at(0, .05, 0), seed=1, cuts=(1, 0, 4), edge=.02, rough=.002)] + [slab((.045, .19, L + .12), br, M @ at(s * .15, 0, 0), seed=3 + s, cuts=(0, 1, 4), edge=.012, rough=.002) for s in (-1, 1)] + [lathe([(.02, .09), (.10, .09), (.12, .05), (.12, -.10), (.02, -.10)], br, Matrix.Translation(q) @ at(rx=90), sides=14) for q in (a, b)]
        P += [slab((.30, .05, .035), br, M @ at(0, -.07, z), edge=.008) for z in (-L * .22, L * .22)]
    G.append((tube([(path[0][0], -.045, hh - .10), (tip * .55, -.045, .18), (tip * .86, -.045, 0), (tip * .55, -.045, -.18), (path[0][0], -.045, -hh + .10)], .075, plainm, sides=9), *cols))
    if heart:
        t = np.linspace(0, math.tau, 40, endpoint=False); X = 16 * np.sin(t) ** 3 * .016; Z = (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) * .016 + .03; cx = -side * .52; P.append(tube([(cx + x, 0, z) for x, z in zip(np.append(X, X[0]), np.append(Z, Z[0]))], .035, br, sides=7)); bm = bmesh.new(); rows = [[bm.verts.new((cx + x * k, y, z * k)) for x, z in zip(X, Z)] for k, y in ((.96, .02), (.96, -.03), (.72, -.085), (.36, -.115))]; ce = bm.verts.new((cx, -.12, .0)); bm.faces.new(rows[0]); [bm.faces.new((A[i], A[(i + 1) % 40], B[(i + 1) % 40], B[i])) for A, B in zip(rows, rows[1:]) for i in range(40)]; [bm.faces.new((rows[-1][i], rows[-1][(i + 1) % 40], ce)) for i in range(40)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); G.append((finish(bm, plainm), '#c8405a', '#ff9aa8'))
    return P, G
for nm, side, cols, he in (('match_pass', -1, ('#8a68d8', '#d8c4ff'), False), ('match_wish', 1, ('#f0a838', '#ffe8a0'), True)): P, G = pointer(side, cols, he); o = join(P); add_(nm, o, dup(o), G, size=1.6, near=11)
tick('pointers')
if os.environ.get('ART_LOOK'): [h.data.transform(Matrix.Translation((x, 0, z))) for h, x, z in zip(high, (-2.6, 0, 2.2, 3.6), (-1.3, 0, .7, .7))]; look(join(high), 'lumen_play', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'lumen_play', 2048, aodist=.15, high=high, reach=.02, reviews=False)
