"""Skyhop's tower: a cluster of pale sea stacks, hollowed by the wind and climbed for generations. Steps are cut round the great stack, rope bridges and ladders lead from one
turf top to the next, the last two pieces of rock hang free in the air on a few old ropes, and the way in is a round-headed door at the foot with the name on a weathered board."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from inside import glows
reset(); RAD = 27.0; R = random.Random(21); DD = 6.1; F = ground(0, -DD, RAD) + .05; plainm = bpy.data.materials.new('plain')
cliff = rock('cliff', '#d9c6a4', '#94775f', '#f0e4cc', moss='#5d6f38', moss2='#97a052', bump=.020, scale=1.1, bands=('#c08a62', .42), lichen='#e2d9a8')
oak = wood('driftwood', '#8d745a', '#4a3a2e', '#c0a585', bump=.008).m; plank = wood('plank', '#a5835c', '#5a4431', '#d0b287', bump=.006).m; blue = wood('bluedoor', '#8a6a4c', '#3b2a20', '#b8946a', paint='#3f7f92', worn=.45).m
rope = wood('rope', '#b39a6c', '#7a633f', '#d6c193', bump=.003).m; fe = iron('iron', '#3b3836', '#8a8078', '#7a4326').m; br = iron('bellbrass', '#a07a38', '#f0d48c', '#4f7d70', rusty=.25, metal=.8, bump=.003).m; cream = flat('letters', '#f3e6c6', .7).m
CL = [cloth('coral', '#c9563f').m, cloth('sun', '#e0a63c').m, cloth('sky', '#4d86a3').m, cloth('sail', '#ead9b2').m]; K, G = [], []

# ---------------------------------------------------------------- the stacks: (x, y, radius at the top, radius at the waist, foot, top)
ST = [(0.0, 1.9, 5.6, 5.3, -3.2, 5.0), (2.0, 2.4, 3.7, 3.1, 2.0, 9.4), (-2.3, 2.6, 2.8, 2.2, 2.0, 13.0), (1.2, 1.2, 2.0, 1.55, 6.0, 16.4),
      (-8.3, -1.6, 1.55, 1.15, -3.4, 5.6), (8.5, .6, 1.7, 1.2, -3.6, 7.4), (-6.4, 7.6, 1.7, 1.3, -4.0, 9.8), (5.6, 8.4, 1.9, 1.4, -4.2, 6.6)]
FL = [(-2.2, .6, 1.75, 14.9 + .9, 18.0), (.3, .3, 1.45, 19.0, 20.7)]          # two that hang in the air: x, y, radius, underside, top


def stacks(P):
    x, y, z = P.T; lay = z * 1.0 + .35 * fb(P * (.25, .25, .12), 1, 2, 3); shelf = np.floor(lay / .62); f = lay / .62 - shelf; sh = np.sin(shelf * 12.9898) * 43.758; sh = sh - np.floor(sh); ledge = (sh - .5) * .46 - .17 * np.exp(-(np.minimum(f, 1 - f) / .10) ** 2) + .10 * f; wob = .32 * fb(P, .34, 3, 5); d = np.full(len(P), 9.0)
    for i, (cx, cy, rt, rw, z0, z1) in enumerate(ST):
        u = np.clip((z - z0) / (z1 - z0), 0, 1); r = rw + (rt - rw) * np.clip((u - .55) / .45, 0, 1) ** 1.6 + (rt * .30) * np.clip((.35 - u) / .35, 0, 1) ** 1.8; k = min(1, rt / 3.2); q = np.hypot(x - cx, y - cy) - r - (ledge + wob) * k; e = np.maximum(q, z - z1 - .7 * wob * math.cos(i)); e = np.maximum(e, z0 - z); d = add(d, e, .35)
    for cx, cy, r, z0, z1 in FL: u = np.clip((z - z0) / (z1 - z0), 0, 1); q = np.hypot(x - cx, y - cy) - r * (.25 + .75 * u ** .55) - (ledge + wob) * .45; d = np.minimum(d, np.maximum(np.maximum(q, z - z1), z0 - z) * .85)
    return d


HOLES = [(3.9, 6.6, -1.0, .55), (-4.6, 9.8, 1.9, .42), (5.0, 7.7, .6, .33), (.7, 12.8, -.6, .40), (-4.9, 2.9, -1.6, .50), (4.9, 3.0, -1.6, .42), (2.6, 14.4, -.2, .28)]
STEPS = []
def rad_at(cx, cy, r, a): return cx + math.cos(a) * r, cy + math.sin(a) * r
for i in range(20): a = math.radians(-128 - i * 11.0); STEPS.append((*rad_at(0, 1.9, 5.75, a), .35 + i * .245, a))                      # round the west and the back of the great stack
for i in range(15): a = math.radians(62 - i * 13.0); STEPS.append((*rad_at(2.0, 2.4, 3.75, a), 5.25 + i * .285, a))                        # then round the second
def form(P):
    d = stacks(P); x, y, z = P.T
    for hx, hz, hy, r in HOLES: d = cut(d, ell(P, (hx, hy, hz), (r, r * 1.5, r * .8)), .12)
    for i, (sx, sy, sz, a) in enumerate(STEPS):
        k = np.flatnonzero((np.abs(x - sx) < 1.9) & (np.abs(y - sy) < 1.9) & (np.abs(z - sz) < 2.4))
        if len(k): M = np.array(Matrix.Rotation(a, 3, 'Z')); c = (sx, sy, sz); Q = (P[k] - c) @ M; d[k] = np.maximum(d[k], -box(Q, (.35, 0, 1.12), (.95, .62, 1.12), .06)); d[k] = np.minimum(d[k], box(Q, (-.25, 0, -.32), (.80, .60, .32), .05))
    door = np.maximum(np.maximum(np.abs(x) - 1.36, y - 1.0), z - F - 2.1); arch = np.maximum(np.hypot(x, z - F - 2.1) - 1.36, y - 1.0); d = np.maximum(d, -np.minimum(door, arch)); d = np.maximum(d, -np.maximum(np.maximum(np.abs(x) - 3.4, z - F - 5.2), y + 4.35)) ; return np.minimum(d, np.maximum(np.maximum(np.abs(x) - 2.9 + .18 * fb(P, .9, 3, 7), z - F + .03), np.maximum(np.abs(y + 5.6) - 2.2, -z - 3)))
c = Clay(form, (-10.6, -8.2, -4.4), (10.8, 11.0, 21.4), .17 if FAST else .075); tick('stacks'); V = c.V.copy(); hgt = V[:, 2] - ground(V[:, 0], V[:, 1], RAD); c.chip(.62, .75, .13, 4, smooth=4); c.push(fb(V, 1.3, 4, 6) * .045 + fb(V * (1, 1, 5), .8, 3, 8) * .035); sh = c.shade(26); N = c.nrm()
stepped = np.zeros(len(V))
for sx, sy, sz, a in STEPS: stepped = np.maximum(stepped, (np.hypot(V[:, 0] - sx, V[:, 1] - sy) < .95) * (np.abs(V[:, 2] - sz) < .5))
turf = np.zeros(len(V)); tops = [(s[0], s[1], s[5]) for s in ST] + [(f[0], f[1], f[4]) for f in FL]; rr = [s[2] for s in ST] + [f[2] for f in FL]
for (tx, ty, tz), r in zip(tops, rr): turf = np.maximum(turf, np.clip((V[:, 2] - tz + .75 + .45 * fb(V * (1, 1, .2), 1.1, 3, 9)) / .35, 0, 1) * (np.hypot(V[:, 0] - tx, V[:, 1] - ty) < r + 1.0) * (V[:, 2] < tz + .6))
c.push(turf * (.10 + .10 * np.clip(fb(V, 1.7, 3, 2), -.5, 1))); mossy = np.clip(turf * 1.2 + np.clip((.35 - hgt) / 1.0, 0, .8) + np.clip(N[:, 2] - .55, 0, 1) * .8, 0, 1.2) * (1 - .85 * stepped); h = c.done(cliff.m, 2, moss=mossy, deep=np.clip(sh * 7, -1, 1)); tick('chipped')

# ---------------------------------------------------------------- the door
yd = -4.95
for i in range(5): x = -1.08 + i * .54; top = 2.1 + math.sqrt(max(.05, 1.80 - x * x)); K.append(slab((.52, .10, top), blue, at(x, yd + .35, F + top / 2), seed=i, cuts=(1, 0, 6), edge=.014, rough=.006, chips=.03))
for z in (.6, 2.0): K.append(slab((2.5, .04, .15), fe, at(0, yd + .28, F + z), seed=9, cuts=(5, 0, 0), edge=.01, grain='x'))
K.append(tube([(math.cos(a) * .15 + .75, yd + .22, F + 1.35 + math.sin(a) * .15) for a in np.linspace(0, math.tau, 13)], .028, br, sides=6)); G.append((slab((.55, .02, .55), plainm, at(0, yd + .285, F + 2.62)), '#e8a04a', '#ffe6a8')); K += [slab((.70, .07, .09), oak, at(0, yd + .27, F + 2.62 + s * .32), seed=11 + s, cuts=(1, 0, 0), edge=.01, grain='x') for s in (-1, 1)] + [slab((.09, .07, .62), oak, at(s * .32, yd + .27, F + 2.62), seed=14 + s, cuts=(0, 0, 1), edge=.01) for s in (-1, 1)]
for i, t in enumerate(np.linspace(-1.42, 1.42, 9)): K.append(setmoss(slab((.60, .62, .60), plank, at(math.sin(t) * 1.68, yd, F + 2.1 + math.cos(t) * 1.68, ry=math.degrees(t)), seed=20 + i, cuts=(1, 1, 1), edge=.05, rough=.02), 0))
for s in (-1, 1): K.append(slab((.42, .55, 2.25), plank, at(s * 1.70, yd, F + 1.0), seed=30 + s, cuts=(1, 1, 5), edge=.04, rough=.02, bend=.03)); K.append(slab((.22, .22, 4.6), oak, at(s * 2.45, yd - .75, F + 2.1, ry=-s * 2), seed=33 + s, cuts=(1, 1, 6), edge=.03, rough=.015, bend=.05))
K.append(slab((5.5, .20, .20), oak, at(0, yd - .75, F + 4.32, ry=1), seed=36, cuts=(8, 1, 0), edge=.03, rough=.012, grain='x')); K.append(slab((4.5, .13, .98), plank, at(0, yd - .93, F + 3.72, ry=1), seed=37, cuts=(8, 0, 2), edge=.02, rough=.012, chips=.06, grain='x')); K.append(words('SKY GYM', .74, cream, at(0, yd - 1.02, F + 3.70, ry=1), depth=.05)); K += [tube([(s * 1.9, yd - .82, F + 4.45), (s * 1.9, yd - .95, F + 4.12)], .035, rope, sides=5) for s in (-1, 1)]
for s in (-1, 1): P_, gl = lantern(at(s * 2.45, yd - 1.12, F + 2.95), br, fe, 1.7); K += P_; G.append((gl, '#e8a04a', '#ffe6a8')); K.append(tube([(s * 2.45, yd - .8, F + 3.15), (s * 2.45, yd - 1.12, F + 3.10)], .035, fe, sides=5))


# ---------------------------------------------------------------- bridges, ladders, ropes, flags, kites, bells
def bridge(a, b, sag, seed, w=.85):
    a, b = Vector(a), Vector(b); L = (b - a).length; n = int(L / .36); d = (b - a); d.z = 0; d.normalize(); sd = Vector((-d.y, d.x, 0)); P = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); rz = math.degrees(math.atan2(d.y, d.x)); rq = random.Random(seed)
    for i in range(1, n):
        if rq.random() > .06: p = P(i / n); K.append(slab((.25, w, .05), plank, at(*p, rz=rz + rq.uniform(-4, 4), rx=rq.uniform(-4, 4)), seed=seed + i, cuts=(0, 1, 0), edge=.008, rough=.006))
    for s in (-1, 1):
        K.append(tube([P(t) + sd * s * w * .46 for t in np.linspace(0, 1, 9)], .03, rope, sides=5)); K.append(tube([P(t) + sd * s * w * .56 + Vector((0, 0, .85 - .15 * 4 * t * (1 - t))) for t in np.linspace(0, 1, 9)], .035, rope, sides=5)); K.extend([tube([P(t) + sd * s * w * .46, P(t) + sd * s * w * .56 + Vector((0, 0, .85 - .15 * 4 * t * (1 - t)))], .016, rope, sides=4) for t in np.linspace(.14, .86, 6)])
        for q in (a, b): K.append(slab((.15, .15, 1.5), oak, Matrix.Translation(q + sd * s * w * .56 + Vector((0, 0, .35))), seed=seed + 60 + s, cuts=(0, 0, 2), edge=.02, rough=.01))
bridge((-6.95, -1.1, 5.5), (-4.7, .2, 5.05), .25, 100); bridge((6.9, .9, 7.3), (4.9, 1.7, 9.25), .30, 200); bridge((-5.2, 6.4, 9.75), (-3.9, 4.9, 12.6), .4, 300); bridge((4.6, 7.0, 6.5), (3.2, 5.6, 9.2), .3, 400)
def ladder(a, b, w=.5):
    a, b = Vector(a), Vector(b); d = b - a; sd = Vector((-d.y, d.x, 0)); sd = sd.normalized() if sd.length > .01 else Vector((1, 0, 0)); n = int(d.length / .34); K.extend([tube([a + sd * s * w / 2, a.lerp(b, .5) + sd * s * w * .48, b + sd * s * w / 2], .05, oak, sides=6) for s in (-1, 1)]); K.extend([tube([a.lerp(b, i / n) - sd * w * .6, a.lerp(b, i / n) + sd * w * .6], .032, plank, sides=5) for i in range(1, n)])
ladder((-2.1, -1.05, 5.0 + 4.35), (-2.25, -.55, 13.35)); ladder((2.0, -1.15, 9.35), (1.6, -1.05, 16.8)); ladder((-8.0, -3.35, .6), (-8.05, -3.0, 5.9))
for (fx, fy, fr, z0, z1), pts in zip(FL, (((-3.3, 1.8, 13.0), (-.3, 1.0, 16.4), (-2.9, -.2, 13.0)), ((-1.2, .6, 18.0), (1.9, 1.6, 16.4), (.9, -.4, 16.4)))): K += [tube([p, ((p[0] + fx) / 2, (p[1] + fy) / 2, (p[2] + z0) / 2 + .2), (fx + (p[0] - fx) * .45, fy + (p[1] - fy) * .45, (z0 + z1) / 2)], .045, rope, sides=5) for p in pts]
ladder((-1.35, -.95, 18.05), (-.55, -1.05, 20.9), .42); K.append(tube([(1.1, -.5, 16.2), (.2, -.9, 17.6), (-.75, -.9, 18.1)], .05, rope, sides=5))
def pennants(a, b, n, sag):
    a, b = Vector(a), Vector(b); P = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); K.append(tube([P(t) for t in np.linspace(0, 1, 11)], .02, rope, sides=4)); d = (b - a).normalized()
    for i in range(n):
        p = P((i + .5) / n); bm = bmesh.new(); w = .36; v = [bm.verts.new(q) for q in (p - d * w / 2, p + d * w / 2, p + Vector((.05, .08 * math.sin(i * 2), -.55)))]; bm.faces.new(v); thicken(bm, .012); K.append(finish(bm, CL[i % 4], None, i))
pennants((-8.3, -2.6, 7.4), (-2.45, -5.7, F + 4.5), 9, .5); pennants((2.45, -5.7, F + 4.5), (8.4, -.4, 9.2), 10, .6); pennants((-4.4, 1.2, 14.4), (.9, -.6, 17.9), 7, .35)
for x, y, z, h_ in ((-8.3, -2.6, 5.4, 2.1), (8.4, -.4, 7.2, 2.1), (-4.4, 1.2, 12.8, 1.7), (.9, -.6, 16.2, 1.8), (-7.0, 7.4, 9.6, 2.6)): K.append(tube([(x, y, z - .3), (x + .03, y, z + h_ / 2), (x, y, z + h_)], [.075, .06, .045], oak, sides=6))
def banner(x, y, z, w, L, m, turn):
    M = at(x, y, z, rz=turn); bm = bmesh.new(); g = [[bm.verts.new(((u / 5 - .5) * w * (1 - .12 * v / 8), -.10 - .10 * math.sin(v * .9 + u * .6) * v / 8, -L * v / 8 - (.22 * (1 - abs(u / 2.5 - 1)) if v == 8 else 0))) for u in range(6)] for v in range(9)]
    for v in range(8):
        for u in range(5): bm.faces.new((g[v][u], g[v][u + 1], g[v + 1][u + 1], g[v + 1][u]))
    thicken(bm, .018); K.append(finish(bm, m, M, 3)); K.append(tube([M @ Vector((-w * .62, -.1, 0)), M @ Vector((w * .62, -.1, 0))], .045, oak, sides=6)); K.extend([tube([M @ Vector((s * w * .5, -.1, 0)), M @ Vector((0, .35, .55))], .018, rope, sides=4) for s in (-1, 1)])
banner(3.55, -1.65, 8.5, 1.1, 2.7, CL[0], 24); banner(-3.35, -.45, 12.1, .95, 2.4, CL[2], -20)
def kite(a, b, m, m2, s):
    a, b = Vector(a), Vector(b); K.append(tube([a.lerp(b, t) - Vector((0, 0, .5 * math.sin(t * math.pi))) for t in np.linspace(0, 1, 8)], .016, rope, sides=4)); M = Matrix.Translation(b) @ at(rx=22, ry=14, rz=math.degrees(math.atan2(b.x, -b.y)) * .6); q = [(0, 0, s), (-.62 * s, .06, .25 * s), (0, .12 * s, -.78 * s), (.62 * s, .06, .25 * s), (0, -.10 * s, .25 * s)]
    for i, (u, v) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))): bm = bmesh.new(); bm.faces.new([bm.verts.new(q[k]) for k in (u, v, 4)]); thicken(bm, .014); K.append(finish(bm, m if i % 2 else m2, M, i))
    K.append(tube([M @ Vector((0, .13 * s, -.76 * s)), M @ Vector((0, .02, s))], .02, oak, sides=4)); K.append(tube([M @ Vector((-.62 * s, .07, .25 * s)), M @ Vector((.62 * s, .07, .25 * s))], .02, oak, sides=4)); T = [M @ Vector((.18 * math.sin(i * 1.3), .12 + .05 * i, -.78 * s - i * .26)) for i in range(8)]; K.append(tube(T, .014, rope, sides=4)); K.extend([slab((.30, .02, .12), (m, m2)[i % 2], Matrix.Translation(T[i]) @ at(ry=30 * math.sin(i * 3)), seed=i, cuts=(1, 0, 0), edge=0) for i in (2, 4, 6)])
kite((-8.3, -2.6, 7.4), (-9.6, -4.4, 11.6), CL[0], CL[3], .95); kite((8.4, -.4, 9.2), (10.0, -2.6, 13.6), CL[1], CL[2], .95); kite((-7.0, 7.4, 12.0), (-9.0, 7.6, 16.4), CL[2], CL[3], .9)
for x, y, z, tz in ((-1.35, -4.05, 5.0, 0), (4.3, -1.0, 9.4, 25), (-4.6, 1.6, 13.0, -40)):
    M = at(x, y, z, rz=tz); K.append(tube([M @ Vector(q) for q in ((0, .7, -.2), (0, .5, .9), (0, .1, 1.35), (0, -.35, 1.25))], [.08, .07, .055, .045], oak, sides=6)); K.append(tube([M @ Vector((0, -.35, 1.25)), M @ Vector((0, -.35, .98))], .015, rope, sides=4)); K.append(lathe([(.30, .48), (.27, .52), (.20, .70), (.15, .90), (.05, .98), (.01, .99)], br, M @ at(0, -.35, 0), sides=14)); K.append(ball((.05,) * 3, fe, M @ at(0, -.35, .46), seg=8))
# a pulley and its basket, for whoever does not like stairs
K.append(tube([(3.6, -.35, 9.2), (4.3, -1.5, 10.6), (4.9, -2.4, 10.7)], [.10, .085, .07], oak, sides=6)); K.append(lathe([(.02, -.05), (.20, -.05), (.15, 0), (.20, .05), (.02, .05)], oak, at(4.9, -2.4, 10.45, rx=90, rz=60), sides=12)); K.append(tube([(4.9, -2.4, 10.6), (4.92, -2.42, 6.3)], .02, rope, sides=4)); K.append(lathe([(.02, 5.60), (.32, 5.62), (.42, 6.05), (.38, 6.05), (.30, 5.70)], rope, Matrix.Translation((4.92, -2.42, 0)), sides=12)); K += [tube([(4.92, -2.42, 6.4), (4.92 + math.cos(a) * .4, -2.42 + math.sin(a) * .4, 6.03)], .015, rope, sides=4) for a in (0, 2.1, 4.2)]
# roots that hang from the free pieces
for fx, fy, fr, z0, z1 in FL:
    for i in range(9): a, q = i * 2.4, fr * .45 * math.sqrt((i + .5) / 9); L = R.uniform(.5, 1.5); K.append(tube([(fx + math.cos(a) * q, fy + math.sin(a) * q, z0 + .35 + q * .5), (fx + math.cos(a) * q * 1.1, fy + math.sin(a) * q, z0 - L * .4), (fx + math.cos(a) * q * .8 + .1, fy + math.sin(a) * q, z0 - L)], [.055, .035, .01], oak, seed=i, sides=5, rough=.01))
print('dense', tri_count(h), 'kept', sum(tri_count(k) for k in K))
finish_landmark('sky_tower', h, 40000, 27, dict(near=40, vane='%.2f %.2f %.2f' % (FL[1][0], FL[1][1], 20.65)), weight=lambda q: 1.5 if q.y < -3.8 and q.z < 6 else .8 if q.y > 3 or q.z > 12 else 1.0, parts=dict(glow=glows(G) if not os.environ.get('ART_LOOK') else None), keep=K, reach=.18)
