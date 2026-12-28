"""The travel gate, one ancient device found on every world: a broken circle of weathered stone, half sunk, that still holds a brass ring and
a second, turning one inside it. The old builders' mark (a young fern's spiral and three seeds) is set into the stones in brass.
Centre of the ring (0, 0, 2.2), free opening 1.7 m; the ground is z = 0."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(21); P = []; C = (0, 0, 2.2)
st = stone('stone', '#7d818c', '#474b58', '#b4b5b3', settled=True, bump=.016).m; st2 = stone('step', '#8b8a88', '#504f54', '#b9b6ae', settled=True).m
br = iron('brass', '#8a6a34', '#e0bd72', '#4c7264', rusty=.5, metal=.8, bump=.003).m; br2 = iron('brass2', '#a07c3c', '#f0d08a', '#4c7264', rusty=.25, metal=.85, bump=.002).m
def mark(place, k=1.0):
    """the old builders' mark on a face: place(x, z) gives a point on it"""
    P.append(tube([place(math.cos(t) * (.035 + .0225 * t) * k, math.sin(t) * (.035 + .0225 * t) * k) for t in [j / 30 * 3.55 * math.pi for j in range(31)]], [(.011 + .010 * j / 30) * k for j in range(31)], br, sides=6))
    for t in (3.75, 4.02, 4.29):                                       # three seeds follow the end of the spiral
        a = t * math.pi; P.append(ball((.026 * k, .016 * k, .026 * k), br, Matrix.Translation(Vector(place(math.cos(a) * (.04 + .0225 * a) * k, math.sin(a) * (.04 + .0225 * a) * k))), seg=8))
N = 15; r0, r1 = 2.0, 2.74
for i in range(N):
    a0 = math.radians(-90 + 360 / N * (i + .5)); am = a0; arc = math.tau / N; deg = math.degrees(am) % 360
    if i in (0, 1, N - 2, N - 1) and -100 < deg - 270 < 25 and i in (0, N - 1): continue              # the lowest stones are under the ground
    if i == 9: continue                                                                              # one is gone: it lies in the grass
    out = R.uniform(-.05, .13) + (.16 if i % 4 == 2 else 0); dep = R.uniform(.74, .86); rm = (r0 + r1 + out) / 2; w = r1 + out - r0
    slip = (.07, -.10) if i == 10 else (R.uniform(-.012, .03), R.uniform(-.03, .03))
    s = slab((w, dep, arc * rm - .022), st, seed=40 + i, cuts=(3, 3, 3), edge=.045, rough=.02, chips=.16, segs=2); setmoss(s, R.uniform(.5, 1)); onring(s, rm + slip[0], am + (.03 if i == 10 else 0), (0, slip[1], C[2])); P.append(s)
    if i % 2 == 0:
        y = -dep / 2 + slip[1] - .002
        def place(x, z, rr=rm + slip[0], am=am, y=y): a = am - x / rr; return (math.cos(a) * (rr + z), y, C[2] + math.sin(a) * (rr + z))
        mark(place, .84)
F = at(3.5, -1.0, .2, rx=14, ry=24, rz=-28); s = slab((.95, .8, .74), st, F, seed=49, cuts=(3, 3, 3), edge=.05, rough=.02, chips=.17); P.append(setmoss(s, 1))   # the fallen one, mark up
mark(lambda x, z: F @ Vector((x, z, .372)), 1.0)
for x, y, s, sd in ((-2.75, -.1, .72, 3), (2.8, .1, .66, 5), (-3.15, -.55, .42, 7), (2.35, -.75, .36, 9), (-2.4, .65, .5, 11), (3.2, .6, .44, 14)):       # wedging stones at the foot
    P.append(setmoss(slab((s * 1.2, s, s * .95), st, at(x, y, s * .22, rx=R.uniform(-14, 14), ry=R.uniform(-12, 12), rz=R.uniform(-40, 40)), seed=sd, cuts=(3, 3, 2), edge=s * .12, rough=s * .05, chips=s * .3), .9))
def step(rx, ry, z, h, n, seed, y0=0):                                                                # worn half-round steps in uneven flagstones
    for i in range(n):
        a0, a1 = math.pi + i / n * math.pi + .012, math.pi + (i + 1) / n * math.pi - .012; bm = bmesh.new(); m = 5; top = [(math.cos(a0 + (a1 - a0) * j / m) * rx, math.sin(a0 + (a1 - a0) * j / m) * ry + y0) for j in range(m + 1)]
        inner = [(x * .3, (y - y0) * .22 + y0) for x, y in (top[-1], top[0])]; ring = top + inner; dz = R.uniform(-.02, .015)
        lo = [bm.verts.new((x, y, z - .3)) for x, y in ring]; up = [bm.verts.new((x, y, z + h + dz)) for x, y in ring]; k = len(ring)
        for j in range(k): bm.faces.new((lo[j], lo[(j + 1) % k], up[(j + 1) % k], up[j]))
        bm.faces.new(up); bm.faces.new(lo[::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .7], offset=.035, segments=2, profile=.6, affect='EDGES', clamp_overlap=True)
        for v in bm.verts: v.co += noise.noise_vector(v.co * 2.6 + Vector((seed + i, 0, 0))) * .02
        P.append(setmoss(finish(bm, st2, None, seed + i), R.uniform(.35, .9)))
step(2.9, 2.0, -.02, .13, 7, 70); step(2.1, 1.25, .1, .15, 5, 80); P.append(setmoss(slab((3.7, 1.2, .3), st2, at(0, .35, .1), seed=90, cuts=(6, 3, 1), edge=.05, rough=.025, chips=.1), .8))
def hoop(r, w, d, mat, n=72, slot=None):                                                              # a flat band standing in the ring
    bm = bmesh.new(); rows = [[bm.verts.new((C[0] + math.cos(a) * rr, y, C[2] + math.sin(a) * rr)) for rr, y in ((r, -d), (r + w * .15, -d * 1.12), (r + w * .85, -d * 1.12), (r + w, -d), (r + w, d), (r + w * .85, d * 1.12), (r + w * .15, d * 1.12), (r, d))] for a in [j / n * math.tau for j in range(n)]]
    for j in range(n):
        u, v = rows[j], rows[(j + 1) % n]
        for k in range(8): bm.faces.new((u[k], v[k], v[(k + 1) % 8], u[(k + 1) % 8]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, mat, None, int(r * 100), smooth=False)
P.append(hoop(1.9, .13, .30, br))
for j in range(30):                                                                                  # studs and measuring notches on the fixed ring
    a = j / 30 * math.tau; big = j % 5 == 0
    P.append(onring(slab((.05 if not big else .1, .045, .035 if not big else .09), br2 if big else br, seed=100 + j, cuts=(0, 0, 0), edge=.008, rough=.001), 1.955, a, (0, -.345, C[2])))
Q = [hoop(1.74, .05, .055, br2)]
for j in range(9):                                                                                   # the turning ring carries nine beads and a pointer
    a = j / 9 * math.tau; c = (math.cos(a) * 1.765, 0, C[2] + math.sin(a) * 1.765); Q.append(ball((.075 if j % 3 else .115,) * 3, br2, at(*c), seg=10)); Q.append(tube([(c[0], -.085, c[2]), (c[0], .085, c[2])], .035, br, sides=7))
SLOTS[:] = ['lod0']
for o in P: setslot(o, 'lod0')
for o in Q: setslot(o, 'part_ring')
al = join(P + Q); print('tris', tri_count(al)); unwrap(al, 66, .002); bake(al, 'travel_gate', 2048, aodist=.5); body, ring = split(al, ['lod0', 'part_ring']); SLOTS[:] = ['lod0']
review(al, 'travel_gate', 'travel_gate', dist=.62); al.hide_render = True
ring.data.transform(Matrix.Translation((0, 0, -2.2)))
glow = tube([(math.cos(a) * 1.872, 0, 2.2 + math.sin(a) * 1.872) for a in [j / 64 * math.tau for j in range(65)]], .028, bpy.data.materials.new('g'), sides=6)
export('travel_gate', dict(lod0=body, lod1=low_from(body, 7000, 'l1'), lod2=low_from(body, 1800, 'l2'), part_ring=ring, glow=glow), 'travel_gate', size=2.4, near=12, pivot_part_ring=(0, 0, 2.2), tint=(.42, .86, .84))
