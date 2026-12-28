"""What else stands and floats on Skyhop: two tall sea stacks with turf hats, three pieces of land that hang in the air with roots and rock below, the wind vane of the tower
(it swings), a wind sock on a pole, a kite tied to a stone, a rope fence, and a small ladder tower that children use for jumping."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
reset(); R = random.Random(5); made, high = [], []
cliff = rock('cliff', '#d9c6a4', '#94775f', '#f0e4cc', moss='#5d6f38', moss2='#97a052', bump=.020, scale=1.1, bands=('#c08a62', .42), lichen='#e2d9a8').m
oak = wood('driftwood', '#8d745a', '#4a3a2e', '#c0a585', bump=.008).m; plank = wood('plank', '#a5835c', '#5a4431', '#d0b287', bump=.006).m; rope = wood('rope', '#b39a6c', '#7a633f', '#d6c193', bump=.003).m; br = iron('bellbrass', '#a07a38', '#f0d48c', '#4f7d70', rusty=.25, metal=.8, bump=.003).m
CL = [cloth('coral', '#c9563f').m, cloth('sun', '#e0a63c').m, cloth('sky', '#4d86a3').m, cloth('sail', '#ead9b2').m]
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def add_(nm, o, h=None, **tags): made.append((nm, o, {}, tags)); high.append(h if h is not None else dup(o))


def stackform(f, tops, lo, hi, seed, step, tris, nm, rest=(), foot=True, **tags):
    c = Clay(f, lo, hi, step * (1.9 if FAST else 1)); V = c.V.copy(); c.chip(.55, .75, .12, seed, smooth=4); c.push(fb(V, 1.3, 4, 6) * .04 + fb(V * (1, 1, 5), .8, 3, 8) * .03); sh = c.shade(22); N = c.nrm(); turf = np.zeros(len(V))
    for tx, ty, tz, r in tops: turf = np.maximum(turf, np.clip((V[:, 2] - tz + .55 + .4 * fb(V * (1, 1, .2), 1.1, 3, 9)) / .3, 0, 1) * (np.hypot(V[:, 0] - tx, V[:, 1] - ty) < r + 1))
    c.push(turf * (.08 + .09 * np.clip(fb(V, 1.7, 3, 2), -.5, 1))); h = c.done(cliff, seed, moss=np.clip(turf * 1.2 + (np.clip((.8 - V[:, 2]) / 1.4, 0, .8) if foot else 0) + np.clip(N[:, 2] - .55, 0, 1) * .8, 0, 1.2), deep=np.clip(sh * 7, -1, 1)); lo_ = low_from(h, tris, nm); rest = list(rest); add_(nm, join([lo_] + [dup(q) for q in rest]) if rest else lo_, join([h] + rest) if rest else h, **tags)


def layers(P, seed):
    z = P[:, 2]; wob = fb(P, .34, 3, 5 + seed); lay = z + .35 * fb(P * (.25, .25, .12), 1, 2, 3 + seed); s = np.floor(lay / .62); f = lay / .62 - s; sh = np.sin(s * 12.9898 + seed) * 43.758; sh = sh - np.floor(sh); return (sh - .5) * .42 - .16 * np.exp(-(np.minimum(f, 1 - f) / .10) ** 2) + .10 * f + .30 * wob, wob


def pillar(H, r0, r1, bend, seed, hole):
    def f(P):
        L, wob = layers(P, seed); z = P[:, 2]; u = np.clip(z / H, 0, 1); cx = bend * np.sin(u * 2.4); r = r1 + (r0 - r1) * np.clip((u - .6) / .4, 0, 1) ** 1.5 + r0 * .55 * np.clip((.3 - u) / .3, 0, 1) ** 1.8; q = np.hypot(P[:, 0] - cx, P[:, 1]) - r - L * .8; d = np.maximum(np.maximum(q, z - H - .2 * wob), -1.2 - z)
        return cut(d, ell(P, (hole[0], 0, hole[1]), (hole[2] * .62, 4, hole[2])), .2) if hole else d
    return f
tail = lambda x, y, z, n, k: [tube([(x + math.cos(i * 2.4) * .5 * k * math.sqrt((i + .5) / n), y + math.sin(i * 2.4) * .5 * k * math.sqrt((i + .5) / n), z + .3), (x + math.cos(i * 2.4) * .55 * k * math.sqrt((i + .5) / n) + .05, y + math.sin(i * 2.4) * .5 * k * math.sqrt((i + .5) / n), z - .3), (x + math.cos(i * 2.4) * .4 * k * math.sqrt((i + .5) / n), y + math.sin(i * 2.4) * .4 * k * math.sqrt((i + .5) / n) + .08, z - .5 - .5 * abs(math.sin(i * 3)))], [.05, .03, .01], oak, seed=i, sides=4, rough=.01) for i in range(n)]
fl = [tube([(.6, .2, 11.6), (.63, .2, 13), (.6, .2, 14.4)], [.08, .065, .05], oak, sides=6)]; bm = bmesh.new(); g = [[bm.verts.new((.65 + u / 6 * 1.5, .2 + .10 * math.sin(u * 1.2) * u / 4, 14.25 - v / 3 * .85 * (1 - .35 * u / 6) - .10 * (u / 6) ** 2)) for u in range(7)] for v in range(4)]
for v in range(3):
    for u in range(6): bm.faces.new((g[v][u], g[v][u + 1], g[v + 1][u + 1], g[v + 1][u]))
thicken(bm, .015); fl.append(finish(bm, CL[0], None, 1))
stackform(pillar(12.0, 1.9, 1.25, .7, 1, None), [(.45, 0, 12.0, 1.9)], (-3.4, -3.4, -1.3), (4.4, 3.4, 13), 1, .07, 2400, 'sky_pillar_a', fl, size=13, near=22); stackform(pillar(8.6, 1.7, 1.45, -.4, 2, (-.3, 5.2, 1.15)), [(-.3, 0, 8.6, 1.7)], (-3.6, -3.2, -1.3), (3.2, 3.2, 9.6), 2, .065, 2000, 'sky_pillar_b', size=10, near=20); tick('pillars')


def isle(r, h_, seed, two=None):
    def f(P):
        L, wob = layers(P, seed); d = np.full(len(P), 9.0)
        for x, y, z, q_, hh in [(0, 0, 0, r, h_)] + ([two] if two else []): u = np.clip((P[:, 2] - z + hh) / hh, 0, 1); q = np.hypot(P[:, 0] - x, P[:, 1] - y) - q_ * (.12 + .88 * u ** .6) - L * .5; d = add(d, np.maximum(np.maximum(q, P[:, 2] - z - .22 * wob), z - hh - P[:, 2]) * .85, .2)
        return d
    return f
stackform(isle(1.6, 1.9, 3), [(0, 0, 0, 1.6)], (-2.6, -2.6, -2.4), (2.6, 2.6, .8), 3, .05, 800, 'sky_isle_a', tail(0, 0, -1.4, 7, 1.2), foot=False, size=3.4, near=16)
stackform(isle(1.35, 2.6, 4, (1.35, .5, -.75, .95, 1.4)), [(0, 0, 0, 1.5), (1.35, .5, -.75, 1.0)], (-2.4, -2.4, -3.1), (3.2, 2.6, .8), 4, .05, 850, 'sky_isle_b', tail(0, 0, -2.0, 6, 1.0), foot=False, size=3.8, near=16)
bits = [slab((.85, .22, .05), plank, at(0, -.35 + i * .24, .17, rz=2 * (-1) ** i), seed=i, cuts=(3, 0, 0), edge=.008, rough=.006, grain='x') for i in range(4)] + [slab((.10, .10, .85), oak, at(s * .75, .75, .3), seed=7 + s, cuts=(0, 0, 1), edge=.015) for s in (-1, 1)] + [tube([(-.75, .75, .62), (0, .75, .48), (.75, .75, .62)], .03, rope, sides=5)]
stackform(isle(1.45, 1.4, 5), [(0, 0, 0, 1.6)], (-2.4, -2.4, -1.9), (2.4, 2.4, .8), 5, .05, 750, 'sky_isle_c', bits + tail(0, 0, -1.0, 6, 1.1), foot=False, size=3.2, near=16); tick('isles')

# ---------------------------------------------------------------- the vane: a brass bird of no known kind, with three long streamers
P = [lathe([(.34, -.1), (.38, .12), (.12, .25), (.08, 1.4), (.20, 1.55), (.08, 1.7), (.06, 2.9), (.17, 3.0), (.17, 3.16), (.01, 3.3)], br, sides=12), tube([(-1.5, 0, 2.3), (1.45, 0, 2.3)], .055, br, sides=7), lathe([(.01, .55), (.24, .0), (.10, .02), (.02, .04)], br, at(1.35, 0, 2.3, ry=90), sides=8), slab((.75, .035, .75), br, at(-1.45, 0, 2.3, ry=0), seed=1, cuts=(2, 0, 2), edge=.008), slab((.42, .045, .20), br, at(-1.78, 0, 2.62, ry=-28), seed=2, cuts=(1, 0, 0), edge=.008), slab((.42, .045, .20), br, at(-1.78, 0, 1.98, ry=28), seed=3, cuts=(1, 0, 0), edge=.008)]
def streamer(L, w, z, m, seed, n=12):
    bm = bmesh.new(); g = []
    for i in range(n + 1): t = i / n; x, y, zz = -.05 - t * L, .30 * math.sin(t * 6 + seed * 2) * t, z - .5 * t * t + .20 * math.sin(t * 7 + seed); k = w * (1 - .55 * t); tw = .6 * math.sin(t * 5 + seed); g.append([bm.verts.new((x, y + s * k * math.sin(tw), zz + s * k * math.cos(tw))) for s in (-1, 0, 1)])
    for a, b in zip(g, g[1:]):
        for j in (0, 1): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    thicken(bm, .014); return finish(bm, m, None, seed)
P += [streamer(3.4, .17, 1.6, CL[0], 0), streamer(2.8, .15, 1.25, CL[3], 1), streamer(2.3, .15, .9, CL[1], 2)]; add_('sky_vane', join(P), size=4, near=26)
# ---------------------------------------------------------------- wind sock, kite, rope fence, jumping frame
P = [tube([(0, 0, -.5), (.03, 0, 2), (0, 0, 4.1)], [.09, .075, .055], oak, sides=7, rough=.01), tube([(.12 + math.cos(a) * 0, math.cos(a) * .30, 3.85 + math.sin(a) * .30) for a in np.linspace(0, math.tau, 13)], .02, br, sides=5)] + [tube([(0, 0, 3.85), (.14, q, 3.85 + e)], .015, rope, sides=4) for q, e in ((.3, 0), (-.3, 0), (0, .3), (0, -.3))]
for i in range(5): t0, t1 = i / 5, (i + 1) / 5; c0, c1 = [Vector((.14 + 1.9 * t, .10 * math.sin(t * 4), 3.85 - .55 * t * t)) for t in (t0, t1)]; P.append(tube([c0, c0.lerp(c1, .5), c1], [.30 - .17 * t0 + .01, .30 - .17 * (t0 + .1), .30 - .17 * t1], CL[0] if i % 2 == 0 else CL[3], seed=i, sides=10, rough=.012))
add_('sky_sock', join(P), size=4.4, near=11)
P = [slab((.7, .55, .42), cliff, at(0, 0, .12, rz=20), seed=3, cuts=(2, 2, 1), edge=.10, rough=.05), tube([(math.cos(a) * .36, math.sin(a) * .30, .17 + .05 * math.sin(a * 2)) for a in np.linspace(0, math.tau, 14)], .025, rope, sides=5)]; b = Vector((1.7, .5, 5.2)); P.append(tube([Vector((.2, 0, .3)).lerp(b, t) - Vector((0, 0, .6 * math.sin(t * math.pi))) for t in np.linspace(0, 1, 9)], .014, rope, sides=4)); M = Matrix.Translation(b) @ at(rx=26, ry=12, rz=25); q = [(0, 0, .9), (-.56, .06, .22), (0, .1, -.72), (.56, .06, .22), (0, -.10, .22)]
for i, (u, v) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))): bm = bmesh.new(); bm.faces.new([bm.verts.new(q[k]) for k in (u, v, 4)]); thicken(bm, .014); P.append(finish(bm, CL[1] if i % 2 else CL[2], M, i))
P += [tube([M @ Vector((0, .12, -.72)), M @ Vector((0, .02, .9))], .018, oak, sides=4), tube([M @ Vector((-.56, .07, .22)), M @ Vector((.56, .07, .22))], .018, oak, sides=4)]; T = [M @ Vector((.16 * math.sin(i * 1.3), .1 + .05 * i, -.7 - i * .24)) for i in range(8)]; P.append(tube(T, .013, rope, sides=4)); P += [slab((.28, .02, .11), CL[i % 4], Matrix.Translation(T[i]) @ at(ry=30 * math.sin(i * 3)), seed=i, cuts=(1, 0, 0), edge=0) for i in (2, 4, 6)]; add_('sky_kite', join(P), size=5.5, near=11)
P = [slab((.13, .13, 1.25), oak, at(x, 0, .42, ry=R.uniform(-5, 5), rx=R.uniform(-4, 4)), seed=int(x * 3) + 9, cuts=(1, 1, 3), edge=.02, rough=.012) for x in (-1.35, 0, 1.35)] + [tube([(x0 + 1.35 * t, -.06, z - .10 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 7)], .03, rope, seed=i, sides=5) for i, (x0, z) in enumerate(((-1.35, .92), (0, .90), (-1.35, .52), (0, .50)))]; add_('sky_fence', join(P), size=2.8, near=8)
P = [slab((.16, .16, h_ + .5), oak, at(x, y, h_ / 2 - .25), seed=int(x * 7 + y * 3) + 20, cuts=(1, 1, 5), edge=.025, rough=.012) for x, y, h_ in ((-1.9, -.5, 1.2), (-1.9, .5, 1.2), (-.6, -.5, 1.2), (-.6, .5, 1.2), (.6, -.5, 2.1), (.6, .5, 2.1), (1.9, -.5, 2.1), (1.9, .5, 2.1))]; P += [slab((.24, 1.25, .06), plank, at(x0 + i * .26, 0, z, rz=R.uniform(-2, 2)), seed=40 + i, cuts=(0, 3, 0), edge=.008, rough=.006) for x0, z in ((-1.90, 1.22), (.60, 2.12)) for i in range(6)]; P += [tube([(s * .0 + 1.95, s * .28, -.2), (2.0, s * .28, 2.3)], .05, oak, sides=6) for s in (-1, 1)] + [tube([(1.97, -.3, .3 + i * .36), (1.97, .3, .3 + i * .36)], .032, plank, sides=5) for i in range(6)] + [slab((.13, .13, 2.0), oak, at(2.0 - 0.1, .5, 3.0), seed=60, cuts=(0, 0, 2), edge=.02)]; add_('sky_frame', join(P), size=4, near=12); tick('small things')
if os.environ.get('ART_LOOK'):
    for i, (h, p) in enumerate(zip(high, ((-9, -4), (-3, -4), (4, 6), (9.5, 6), (15, 6), (5, 1), (-14, -2), (11, -2), (3, -4), (15, -1)))): h.data.transform(Matrix.Translation((p[0], 0, p[1])))
    look(join(high), 'sky_things', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'sky_things', 2048, aodist=.8, high=high, reach=.10, reviews=False)
