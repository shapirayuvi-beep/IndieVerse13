"""A path lamp: a crooked branch wedged in a ring of stones, with a dented tin lantern hung on an iron hook."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(9); P = []
bark = wood('branch', '#645345', '#352b24', '#8c7c6b', bump=0.012).m
st = stone('stone', '#7c8088', '#464a55', '#b0b1ae', mossy=False).m
fe = iron('iron').m; tin = iron('tin', '#7c5a34', '#d0a566', '#4f6a58', rusty=0.35, metal=0.65).m
rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=0.004).m
post = []; rad = []
for i in range(17):
    t = i / 16; post.append((0.10 * math.sin(t * 3.4) - 0.05 + 0.10 * t * t, 0.05 * math.sin(t * 5 + 1), -0.3 + t * 2.75)); rad.append(0.105 - 0.045 * t + 0.05 * max(0, 0.16 - t) * 6 + (0.012 if i in (6, 11) else 0))
P.append(tube(post, rad, bark, seed=3, sides=12, rough=0.022))
arm = [(0.02 + 0.10, 0.0, 2.16)]; arm = [(post[14][0], post[14][1], post[14][2]), (0.2, 0.02, 2.24), (0.36, 0.0, 2.36), (0.5, -0.01, 2.42), (0.63, 0.0, 2.41)]
P.append(tube(arm, [0.055, 0.045, 0.038, 0.031, 0.022], bark, seed=8, sides=9, rough=0.012))
P.append(tube([(post[9][0] - 0.02, 0, post[9][2]), (-0.13, 0.03, post[9][2] + 0.12), (-0.19, 0.05, post[9][2] + 0.16)], [0.035, 0.024, 0.012], bark, seed=12, sides=7, rough=0.008))   # a broken twig
wrap = []                                                                                        # rope that holds the arm
for k in range(6 * 12 + 1):
    a = k / 12 * math.tau; wrap.append((post[14][0] + 0.03 + math.cos(a) * 0.092, post[14][1] + math.sin(a) * 0.082, 2.02 + k / 72 * 0.2 + math.sin(a) * 0.012))
P.append(tube(wrap, 0.0155, rope, seed=4, sides=5)); P.append(tube([wrap[0], (wrap[0][0] + .03, -.05, 1.93), (wrap[0][0] + .02, -.055, 1.83)], [0.015, 0.013, 0.018], rope, seed=5, sides=5))
for i in range(9):                                                                               # stones that wedge the foot
    a = i / 9 * math.tau + R.uniform(-.12, .12); s = R.uniform(0.17, 0.29); r = 0.25 + s * 0.22
    P.append(slab((s, s * 0.8, s * 0.72), st, at(-0.06 + math.cos(a) * r, math.sin(a) * r, s * 0.16, rx=R.uniform(-22, 22), ry=R.uniform(-22, 22), rz=math.degrees(a)), seed=60 + i, cuts=(2, 2, 2), edge=s * 0.16, rough=s * 0.07, chips=s * 0.35))
X, Z = 0.585, 1.83                                                                                # lantern
P.append(tube([(X, 0, 2.41 + 0.03), (X + .03, 0, 2.38), (X + .025, 0, 2.32), (X, 0, 2.29), (X - .022, 0, 2.31)], 0.008, fe, sides=6))
P.append(tube([(X + math.cos(a) * .05, 0, 2.255 + math.sin(a) * .05) for a in [k / 14 * math.tau for k in range(15)]], 0.007, fe, sides=6))
T = lambda z, **k: at(X, 0, Z + z, **k)
P.append(lathe([(0.135, 0.0), (0.142, 0.012), (0.138, 0.03), (0.112, 0.042), (0.105, 0.05)], tin, T(0), sides=14, rough=0.004, seed=1))
P.append(lathe([(0.178, 0.262), (0.182, 0.274), (0.125, 0.315), (0.08, 0.345), (0.062, 0.35), (0.06, 0.374), (0.078, 0.378), (0.05, 0.402), (0.012, 0.415)], tin, T(0), sides=14, rough=0.007, seed=2))
for k in range(4):
    a = k / 4 * math.tau + .785; P.append(tube([(X + math.cos(a) * .118, math.sin(a) * .118, Z + .035), (X + math.cos(a) * .123, math.sin(a) * .123, Z + .15), (X + math.cos(a) * .118, math.sin(a) * .118, Z + .28)], 0.0075, tin, sides=6))
for z in (0.115, 0.2):
    P.append(tube([(X + math.cos(a) * .118, math.sin(a) * .118, Z + z) for a in [k / 20 * math.tau for k in range(21)]], 0.0048, tin, sides=5))
o = join(P); print('lamp triangles', tri_count(o)); unwrap(o, 66, 0.003); bake(o, 'hearth_lamp', 1024, aodist=0.35)
glass = lathe([(0.095, 0.045), (0.108, 0.1), (0.110, 0.18), (0.098, 0.265)], bpy.data.materials.new('glass'), T(0), sides=14)
l1 = low_from(o, 2200, 'lod1'); l2 = low_from(o, 420, 'lod2')
export('hearth_lamp', dict(lod0=o, lod1=l1, lod2=l2, glow=glass), 'hearth_lamp'); review(o, 'hearth_lamp', 'hearth_lamp', extra=[glass], dist=0.8)
