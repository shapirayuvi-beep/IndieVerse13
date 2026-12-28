"""The four small shops on Bazaar's square: the hangar (a sliding door, a crane, engine parts), the paint workshop (splashed walls, pigment jars, a grinding stone), the furniture
maker (a half-built chair, shavings, planks) and the trail stall (three glass tubes on a wooden frame; the coloured flames inside are the glowing part).
Frame as in game/cozy/bazaar.py: the front faces -y, the way in stays open in the middle."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from inside import glows
reset(); RAD = 32.0; R = random.Random(23); made, high = [], []; plainm = bpy.data.materials.new('plain')
adobe = rock('adobe', '#d3a873', '#946a47', '#ecd0a0', moss='#d9b57c', moss2='#ecd19c', bump=.012, scale=1.2, ink='#7a4a34', lichen='#e6cda2').m; carved = stone('carved', '#b98a5e', '#7d5439', '#dcb68a', bump=.008, mossy=False).m
oak = wood('oldwood', '#7a5236', '#3a261a', '#a87c52', bump=.008).m; plank = wood('plank', '#a5794f', '#5f4028', '#cfa576', bump=.006).m; teal = wood('tealwood', '#7a5236', '#3a261a', '#a87c52', paint='#3f7d7a', worn=.5).m; fe = iron('iron', '#39322f', '#8a7c70', '#8a4d2c').m; tin = iron('sheet', '#6c6a66', '#b9b2a4', '#8a4d2c', rusty=.45, metal=.6, bump=.004).m; br = iron('brass', '#a07a38', '#f0d48c', '#6a7d60', rusty=.25, metal=.8, bump=.003).m; rope = wood('rope', '#b39a6c', '#7a633f', '#d6c193', bump=.003).m; cream = flat('letters', '#f6e3b4', .6).m; roof = stone('rooftile', '#b2553a', '#6f3224', '#d58a5e', lichen='#d9bd8c', bump=.006, mossy=False).m
CL = [cloth('brick', '#b04a38').m, cloth('linen', '#e6d2a8').m, cloth('violet', '#6a4c8c').m, cloth('ochre', '#d09a44').m]; PIG = [flat('pig%d' % i, c, .75).m for i, c in enumerate(('#c23f34', '#e0a02e', '#2f6f9e', '#5a8a48', '#8a4f98', '#e6dcc4'))]
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def add_(nm, cl, tris, P, G, **tags): lo = low_from(cl, tris, nm); made.append((nm, join([lo] + [dup(q) for q in P]), dict(glow=glows(G)), dict(size=7, near=22, **tags))); high.append(join([cl] + P))
def soft_box(P, hx, hy, r): a, b = np.abs(P[:, 0]) - hx + r, np.abs(P[:, 1]) - hy + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


def mud(f, lo, hi, seed, step=.055):
    """a building of mud brick: plaster fallen here and there, cracks, sand on what faces up"""
    c = Clay(f, lo, hi, step * (1.8 if FAST else 1)); V = c.V.copy(); N0 = c.nrm(); up = np.abs(N0[:, 2]) < .5; row = np.floor(V[:, 2] / .20); u = np.where(np.abs(N0[:, 0]) > np.abs(N0[:, 1]), V[:, 1], V[:, 0]) / .42 + .5 * (row % 2); joint = (np.abs(V[:, 2] / .20 - row - .5) < .36) & (np.abs(u - np.floor(u) - .5) < .43)
    fall = c.soften(np.clip((fb(V, .6, 3, 21 + seed) - .40) * 5, 0, 1) * up * (V[:, 2] > .5), 1); c.push(-fall * (.045 + .04 * (1 - joint)) + fb(V, 1.7, 4, 6) * .014 - .045 * np.clip(1 - np.abs(fb(V, .8, 3, 13 + seed)) / .035, 0, 1) * up); sh = c.shade(18); N = c.nrm(); return c.done(adobe, seed, moss=np.clip(N[:, 2] - .45, 0, 1) * .8 + np.clip((.25 - V[:, 2]) * 1.5, 0, .6), ink=fall * .47 * (1 - joint), deep=np.clip(sh * 9, -1, 1))
def sign(P, text, x, y, z, w, size, tilt=1.0): P.append(slab((w, .13, size * 1.45), oak, at(x, y, z, ry=tilt), seed=len(P), cuts=(8, 0, 2), edge=.02, rough=.012, chips=.06, grain='x')); P.append(words(text, size, cream, at(x, y - .09, z, ry=tilt), depth=.045))
def lamps(P, G, x, y, z, k=1.5):
    for s in (-1, 1): Q, gl = lantern(at(s * x, y, z), br, fe, k); P += Q; G.append((gl, '#f0a850', '#ffeab0')); P.append(tube([(s * x, y, z + .05), (s * x, y + .05, z + .22), (s * x, y + .5, z + .28)], .03, fe, sides=5))
def strips(P, M, w, z0, z1, reach, cols, n, seed):
    s = w / n; rq = random.Random(seed)
    for i in range(n):
        bm = bmesh.new(); g = [[bm.verts.new((-w / 2 + s * (i + q / 2), -reach * r / 5, z0 + (z1 - z0) * r / 5 - .22 * math.sin(r / 5 * math.pi) * (.5 + .5 * math.sin((i + q / 2) / n * math.pi)) - .03 * math.sin(q * math.pi / 2))) for q in range(3)] for r in range(6)] + [[bm.verts.new((-w / 2 + s * (i + q / 2), -reach - .04, z1 - (.26, .38, .26)[q] - rq.uniform(-.05, .07))) for q in range(3)]]
        for a_, b_ in zip(g, g[1:]):
            for q in (0, 1): bm.faces.new((a_[q], a_[q + 1], b_[q + 1], b_[q]))
        thicken(bm, .02); P.append(finish(bm, cols[i % len(cols)], M, seed + i))
    P.append(tube([M @ Vector((x, -reach, z1)) for x in np.linspace(-w / 2 - .12, w / 2 + .12, 5)], .055, oak, seed=seed, sides=6, rough=.01)); P.append(tube([M @ Vector((-w / 2, 0, z0)), M @ Vector((w / 2, 0, z0))], .05, oak, sides=6))
def pot(P, x, y, z, r, m, fill=None): P.append(lathe([(r * .55, 0), (r * .95, r * .6), (r, r * 1.1), (r * .66, r * 1.6), (r * .74, r * 1.74), (r * .60, r * 1.68), (r * .55, r * 1.5)], m, at(x, y, z), seed=int(x * 9), sides=13, rough=.006)); fill and P.append(ball((r * .60, r * .60, r * .18), fill, at(x, y, z + r * 1.55), seg=9))
G0 = lambda x, y: ground(x, y, RAD)

# ---------------------------------------------------------------- hangar
z = G0(0, -1.8) - .05
def f(P):
    x, y, h = P[:, 0], P[:, 1], P[:, 2] - z; w = .10 * fb(P, .5, 3, 2); d = np.maximum(np.maximum(np.sqrt((x / 3.6) ** 2 + (np.maximum(h, 0) / 5.4) ** 2) * 3.9 - 3.9, np.abs(y - 1.0) - 2.7) - w, -h - 1.0); d = np.minimum(d, np.maximum(np.maximum(np.abs(np.abs(x) - 3.2) - .42, np.abs(y + 1.35) - .55), np.maximum(h - 4.0, -h - 1)) - w); d = add(d, np.maximum(np.maximum(np.abs(x) - 3.35, np.abs(y + 1.35) - .42), np.abs(h - 4.55) - .72) - w, .2)
    d = np.maximum(d, -np.maximum(np.maximum(np.abs(x) - 2.2, h - 3.55), np.maximum(y - 3.2, -h + .06))); return d
h = mud(f, (-4.4, -2.6, z - 1), (4.4, 4.4, z + 6.0), 1); P, G = [], []
P += [slab((.62, .07, 3.45), teal, at(-3.75 + i * .60, -2.02, z + 1.78, ry=.6), seed=i, cuts=(1, 0, 6), edge=.012, rough=.008, chips=.03) for i in range(3)]; P += [slab((1.95, .05, .17), tin, at(-3.15, -2.08, z + zz, ry=.6), seed=9, cuts=(4, 0, 0), edge=.01, grain='x') for zz in (.5, 1.8, 3.1)]; P.append(slab((6.9, .12, .16), fe, at(0, -2.0, z + 3.68), seed=8, cuts=(6, 0, 0), edge=.015, grain='x')); P += [lathe([(.02, -.04), (.13, -.04), (.13, .04), (.02, .04)], fe, at(x, -2.1, z + 3.70, rx=90), sides=12) for x in (-3.7, -2.6)]
P.append(slab((4.3, 4.6, .10), carved, at(0, .7, z + .02), seed=3, cuts=(6, 6, 0), edge=.03, rough=.015)); P.append(lathe([(1.45, .06), (1.45, .22), (1.38, .27), (.02, .27)], tin, at(0, .5, z), sides=26, rough=.004)); P.append(tube([(math.cos(a) * 1.32, .5 + math.sin(a) * 1.32, z + .29) for a in np.linspace(0, math.tau, 25)], .03, br, sides=5))
P += [tube([(2.9, -.8, z + 4.7), (2.95, -.9, z + 6.6)], .13, oak, sides=8), tube([(2.95, -.9, z + 6.35), (1.7, -2.4, z + 6.75), (1.2, -3.0, z + 6.7)], .085, oak, sides=7), tube([(2.92, -.85, z + 5.4), (2.1, -1.9, z + 6.6)], .05, oak, sides=6), tube([(1.2, -3.0, z + 6.7), (1.2, -3.0, z + 5.95)], .018, rope, sides=4), tube([(1.2, -3.0, z + 5.95), (1.32, -3.0, z + 5.82), (1.2, -3.0, z + 5.70), (1.10, -3.0, z + 5.78)], .028, fe, sides=5)]
P += [lathe([(.10, -.45), (.36, -.42), (.42, -.1), (.30, .16), (.34, .42), (.44, .62), (.38, .60), (.24, .2)], tin, at(3.3, -2.9, G0(3.3, -2.9) + .42, ry=96, rz=30), sides=16, rough=.008), slab((.7, .5, .10), oak, at(3.25, -2.9, G0(3.3, -2.9) + .05, rz=30), seed=4, edge=.01), lathe([(.02, -.09), (.32, -.09), (.36, 0), (.32, .09), (.02, .09)], fe, at(-3.5, -2.75, G0(-3.5, -2.75) + .34, rx=78, rz=20), sides=14), slab((.75, .55, .5), oak, at(2.75, -2.55 + .3, G0(3, -2.3) + .20, rz=-12), seed=5, cuts=(1, 1, 1), edge=.02, rough=.01)] + [tube([(-2.0, 2.9, z + 1.0 + i * .5), (2.0, 2.9, z + 1.0 + i * .5)], .05, oak, sides=5) for i in range(3)] + [ball((.16, .16, .16), (br, tin, fe)[i % 3], at(-1.6 + i * .53, 2.8, z + 1.0 + .5 * (i % 3) + .17), seg=9) for i in range(7)]
G += [(ball((.12, .12, .12), plainm, at(x, .4, z + 3.35 - abs(x) * .15), seg=8), '#ffe0a0', '#fff6dc') for x in (-1.3, 0, 1.3)] + [(slab((4.2, .02, 3.3), plainm, at(0, 3.12, z + 1.75)), '#4a4038', '#a88a62')]; sign(P, 'HANGAR', 0, -1.90, z + 4.62, 4.3, .62); lamps(P, G, 2.85, -2.2, z + 2.55); add_('front_hangar', h, 2600, P, G); tick('hangar')

# ---------------------------------------------------------------- paints
z = G0(0, -1.2) - .05
def f(P): x, y, h = P[:, 0], P[:, 1], P[:, 2] - z; w = .07 * fb(P, .6, 3, 5); d = np.maximum(soft_box(P - (0, .9, 0), 3.35, 1.55, .5) - w, np.maximum(h - 4.15 - .35 * (np.abs(x) > 2.75) - .1 * fb(P, .7, 2, 2), -h - 1)); return np.maximum(d, -np.maximum(np.maximum(np.abs(x) - 2.85, y - 1.95), .10 - h))
h = mud(f, (-3.8, -1.2, z - 1), (3.8, 3.0, z + 5.0), 2); P, G = [], []; P += [slab((.86, 3.4, .08), plank, at(-2.6 + i * .87, -.3, z + .10), seed=i, cuts=(1, 5, 0), edge=.012, rough=.008) for i in range(7)]
rn = np.random.default_rng(4)
for i in range(46): q = rn.uniform(.05, .20); x, zz = rn.uniform(-2.7, 2.7), .5 + 3.2 * rn.random(); P.append(ball((q, .018, q * rn.uniform(.7, 1.5)), PIG[i % 6], at(x, 1.93, z + zz), seed=i, seg=7, rough=.05))
for hh in (.95, 1.85, 2.75):
    P.append(slab((5.5, .5, .08), oak, at(0, 1.62, z + hh, ry=R.uniform(-.6, .6)), seed=int(hh * 9), cuts=(9, 1, 0), edge=.015, rough=.008, grain='x')); P += [slab((.08, .4, .28), oak, at(x, 1.7, z + hh - .16), seed=3, cuts=(0, 1, 1), edge=.01) for x in (-2.3, 0, 2.3)]
    for i, x in enumerate(np.linspace(-2.45, 2.45, 8)): pot(P, x, 1.60, z + hh + .04, R.uniform(.17, .24), (roof, carved, cream)[(i + int(hh)) % 3], PIG[(i * 5 + int(hh * 3)) % 6])
for s in (-1, 1): P += [slab((1.65, .85, .09), plank, at(s * 2.2, -.9, z + 1.02), seed=30 + s, cuts=(3, 2, 0), edge=.015, rough=.008, grain='x')] + [slab((.12, .12, .95), oak, at(s * 2.2 + x, -.9 + y, z + .52), seed=33, cuts=(0, 0, 2), edge=.015) for x in (-.7, .7) for y in (-.3, .3)]; P.append(tube([(s * 3.05, -1.95, z - .5), (s * 3.08, -1.95, z + 1.7), (s * 3.05, -1.95, z + 3.55)], [.11, .09, .08], oak, seed=s + 4, sides=7, rough=.012))
for i, (x, y) in enumerate(((-2.7, -1.0), (-2.05, -.8), (1.75, -1.05), (2.75, -.85))): pot(P, x, y, z + 1.06, .26, (carved, roof)[i % 2], PIG[i])
P += [lathe([(.02, 0), (.34, 0), (.40, .10), (.33, .14), (.02, .10)], carved, at(2.25, -.95, z + 1.06), sides=16), tube([(2.25, -.95, z + 1.16), (2.38, -.90, z + 1.45)], [.07, .05], carved, sides=7)]; pot(P, -3.3, -2.4, G0(-3.3, -2.4) - .03, .42, roof, PIG[2]); pot(P, 3.45, -2.5, G0(3.45, -2.5) - .03, .36, carved, PIG[4]); strips(P, at(0, .1, z), 6.9, 4.45, 3.55, 2.05, [CL[0], CL[1], CL[3], CL[1]], 9, 40)
for i, m in enumerate((PIG[0], PIG[2], PIG[1])): P.append(slab((.72, .02, .95), CL[(0, 2, 3)[i]], at(-1.0 + i * 1.0, .05, z + 3.35), seed=70 + i, cuts=(3, 0, 3), edge=0, rough=.03))
sign(P, 'PAINTS', 0, -2.12, z + 3.62, 3.9, .60, -1); lamps(P, G, 3.05, -2.25, z + 2.55); G.append((slab((5.6, .02, .9), plainm, at(0, 1.94, z + 3.55)), '#6a4a30', '#c89a5c')); add_('front_paints', h, 1700, P, G); tick('paints')

# ---------------------------------------------------------------- furniture
z = G0(0, -1.5) - .05
def f(P): x, y, h = P[:, 0], P[:, 1], P[:, 2] - z; w = .08 * fb(P, .5, 3, 8); d = np.maximum(soft_box(P - (0, .45, 0), 3.05 + .12 * np.clip(1 - h / 2, 0, 1), 1.9, .35) - w, np.maximum(h - 3.55 - 1.95 * np.clip(1 - np.abs(x) / 3.1, 0, 1), -h - 1)); ar = np.minimum(np.maximum(np.abs(x) - 1.62, h - 1.5), np.hypot(x, (h - 1.5) * 1.18) - 1.62); d = np.maximum(d, -np.maximum(np.maximum(ar, y - 2.0), .10 - h)); return np.maximum(d, -np.maximum(np.hypot(x, h - 4.35) - .30, np.abs(y + 1.4) - .5))
h = mud(f, (-3.6, -1.9, z - 1), (3.6, 2.8, z + 5.9), 3); P, G = [], []
for s in (-1, 1):
    for r in range(8):
        u = (r + .5) / 8; x, zz = s * 3.62 * (1 - u), z + 3.38 + 2.28 * u
        for j in range(9): P.append(slab((.60, .50, .055), roof, at(x, -1.62 + j * .52, zz + .03 * (j % 2), ry=s * (32.2 + R.uniform(-2, 5)), rz=R.uniform(-3, 3)), seed=r * 9 + j, cuts=(1, 1, 0), edge=.012, rough=.01, chips=.05))
P.append(tube([(0, -1.95, z + 5.70), (0, .4, z + 5.76), (0, 2.7, z + 5.70)], [.15, .14, .15], roof, sides=8, rough=.02)); P += [slab((.62, .62, 1.7), carved, at(-1.9, 1.5, z + 5.2), seed=5, cuts=(1, 1, 3), edge=.05, rough=.02), slab((.80, .80, .16), roof, at(-1.9, 1.5, z + 6.1), seed=6, edge=.03)]
P += [slab((.42, 3.6, .07), plank, at(-1.5 + i * .43, .25, z + .10), seed=i, cuts=(0, 5, 0), edge=.01, rough=.006) for i in range(8)]; P.append(lathe([(.02, .15), (1.05, .15), (1.10, .17), (.02, .185)], CL[0], at(-.1, .2, z), sides=24, rough=.01)); P.append(tube([(math.cos(a) * .92 - .1, .2 + math.sin(a) * .92, z + .185) for a in np.linspace(0, math.tau, 25)], .018, CL[3], sides=4))
def chair(M, done):
    P.extend([slab((.075, .075, h_), plank, M @ at(x, y, h_ / 2, rx=0 if y < 0 else -5), seed=int(x * 9 + y * 5) + 30, cuts=(0, 0, 3), edge=.012) for x in (-.36, .36) for y, h_ in ((-.34, .52), (.34, 1.25))]); P.append(slab((.84, .80, .06), plank, M @ at(0, 0, .50), seed=31, cuts=(2, 2, 0), edge=.015)); P.extend([slab((.70, .035, .11), plank, M @ at(0, .37 + .03 * i, .75 + i * .20, rx=-5), seed=33 + i, cuts=(2, 0, 0), edge=.012, grain='x') for i in range(3 if done else 1)])
    if done: P.append(ball((.40, .38, .13), CL[0], M @ at(0, -.02, .60), seg=12)); P.append(ball((.34, .11, .30), CL[3], M @ at(0, .26, .90, rx=-8), seg=12))
chair(at(-.15, .25, z + .16, rz=-14), True); chair(at(2.75, -2.35, G0(2.75, -2.35) + .02, rz=30), False)
P += [slab((1.75, .50, .09), oak, at(-2.75, -2.25, G0(-2.75, -2.25) + .78, rz=12), seed=50, cuts=(4, 1, 0), edge=.02, rough=.012, grain='x')] + [slab((.10, .10, .82), oak, at(-2.75 + x * .97, -2.25 + x * .2 + y, G0(-2.75, -2.25) + .36, ry=x * 8), seed=51, cuts=(0, 0, 2), edge=.015) for x in (-.7, .7) for y in (-.18, .18)] + [slab((.36, .10, .12), plank, at(-2.55, -2.2, G0(-2.75, -2.25) + .89, rz=12), seed=55, cuts=(1, 0, 0), edge=.02), slab((.55, .09, .05), plank, at(-3.15, -2.30, G0(-2.75, -2.25) + .86, rz=40), seed=56, edge=.01)]
for i in range(26): x, y = -2.7 + R.gauss(0, .55), -2.4 + R.gauss(0, .30); P.append(tube([(x + math.cos(a) * .05 * (1 + a * .05), y, G0(x, y) + .06 + math.sin(a) * .05) for a in np.linspace(0, 5, 6)], .012, plank, sides=3))
P += [slab((.20, .06, 2.7), plank, at(3.25 + i * .02, -1.95 + i * .10, z + 1.2, rx=8, ry=-7), seed=60 + i, cuts=(0, 0, 4), edge=.01, rough=.006) for i in range(4)]; G.append((slab((3.1, .02, 2.9), plainm, at(0, 2.02, z + 1.6)), '#8a5830', '#eab870')); sign(P, 'FURNITURE', 0, -1.62, z + 3.62, 4.5, .54); lamps(P, G, 2.2, -1.95, z + 2.35); add_('front_cabin', h, 2000, P, G); tick('furniture')

# ---------------------------------------------------------------- trails
z = G0(0, -.8) - .05
c = Clay(lambda P: np.maximum(soft_box(P - (0, .2, 0), 3.35, 1.2, .3) - .05 * fb(P, .7, 3, 3), np.maximum(P[:, 2] - z - .28, z - .7 - P[:, 2])), (-3.8, -1.5, z - .8), (3.8, 1.9, z + .6), .09 if FAST else .055); V = c.V.copy(); c.push(fb(V, 1.7, 3) * .015); h = c.done(adobe, 4, deep=np.clip(c.shade(16) * 9, -1, 1)); P, G = [], []
for i, x in enumerate((-2.05, 0, 2.05)):
    H = 4.5 + .5 * (i == 1); hh = H - 1.35; P += [slab((.17, .30, H), oak, at(x + s * .86, .35, z + .2 + H / 2, ry=s * .6), seed=i * 5 + s + 1, cuts=(1, 1, 6), edge=.025, rough=.012, bend=.02) for s in (-1, 1)] + [slab((1.95, .34, .20), oak, at(x, .35, z + H + .25, ry=1 - i), seed=i + 20, cuts=(3, 1, 0), edge=.03, rough=.014, grain='x')] + [slab((.42, .06, H - .2), plank, at(x - .56 + q * .37, .85, z + .2 + H / 2), seed=i * 4 + q + 40, cuts=(0, 0, 5), edge=.01, rough=.008, chips=.03) for q in range(4)]
    for zz in (.25, .25 + hh + .30): P.append(lathe([(.02, zz), (.58, zz), (.66, zz + .06), (.63, zz + .20), (.52, zz + .30), (.02, zz + .30)], br, at(x, .1, z), sides=20, rough=.004))
    P += [tube([(x + math.cos(a) * .60, .1 + math.sin(a) * .60, z + .45), (x + math.cos(a) * .60, .1 + math.sin(a) * .60, z + .55 + hh)], .022, br, sides=5) for a in (.5, 2.64, 4.71 + 1.0, 4.71 - 1.0)] + [tube([(x + math.cos(a) * .59, .1 + math.sin(a) * .59, z + .5 + hh * .5) for a in np.linspace(0, math.tau, 19)], .02, br, sides=5)]
    col = (('#3f9fd0', '#d6f4ff'), ('#8a5ad0', '#ecd8ff'), ('#e06a90', '#ffe0ea'))[i]
    for tw, r in ((0, .085), (math.pi, .05)): t = np.linspace(0, 1, 26); G.append((tube([(x + math.cos(u * 13 + tw) * (.10 + .22 * math.sin(u * math.pi)), .1 + math.sin(u * 13 + tw) * (.10 + .22 * math.sin(u * math.pi)), z + .55 + u * (hh - .05)) for u in t], [r * (.5 + math.sin(u * math.pi)) for u in t], plainm, sides=6), *col))
P += [slab((.10, .10, .75), oak, at(s * 3.1, .4, z + 4.3, ry=s * 40), seed=60, cuts=(0, 0, 2), edge=.015) for s in (-1, 1)]; strips(P, at(0, .9, z), 7.0, 5.95, 5.35, 1.55, [CL[2], CL[1]], 9, 90); sign(P, 'TRAILS', 0, -.80, z + 5.30, 3.8, .60); P += [tube([(s * 1.7, -.75, z + 5.7), (s * 1.7, .2, z + 5.55)], .03, fe, sides=5) for s in (-1, 1)]
P += [tube([(3.0, -1.2, G0(3, -1.2)), (3.3, -1.25, G0(3, -1.2) + .02), (3.55, -1.0, G0(3, -1.2) + .03), (3.3, -.75, G0(3, -1.2) + .06), (3.05, -.95, G0(3, -1.2) + .09), (3.2, -.2, z + .30)], .045, fe, sides=6)]; pot(P, -3.55, -1.2, G0(-3.5, -1.2) - .03, .36, carved, PIG[4]); lamps(P, G, 3.25, -.45, z + 2.55); add_('front_trails', h, 500, P, G); tick('trails')
if os.environ.get('ART_LOOK'): [h.data.transform(Matrix.Translation(((i % 2) * 9, 0, -(i // 2) * 8.5))) for i, h in enumerate(high)]; look(join(high), 'bazaar_fronts', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'bazaar_fronts', 2048, aodist=1.2, high=high, reach=.10, reviews=False)
