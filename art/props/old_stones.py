"""Standing stones of the old builders: two that still stand (one whole, one broken off), and one that fell. Dressed by hand once, long weathered since;
the fern's spiral with its three seeds is set into the whole one in brass."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); p = stone('stone', '#858992', '#666a75', '#a3a5a4', bump=.006); br = iron('brass', '#8a6a34', '#e0bd72', '#4c7264', rusty=.5, metal=.8, bump=.003).m
def menhir(w, d, h, seed, top=0.0, moss=.45):
    o = boulder((w, d, h), p.m, seed=seed, voxel=.034, cuts=9, strata=.018, tilt=(4, -6), moss=moss, masses=1, sharp=.9)
    for v in o.data.vertices:                                                   # broad foot, narrower head, a hand-dressed front
        t = (v.co.z + h / 2) / h; k = 1.12 - .34 * t - top * max(0, t - .8); v.co.x = v.co.x * k + .10 * h * .2 * math.sin(t * 2.2 + seed); v.co.y *= 1.08 - .22 * t; v.co.z += h / 2 - .55
    o.data.update(); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 14; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='s'); return o        # weather took the small lumps; they looked like stains in low sun
A = menhir(1.75, .95, 5.0, 5); B = menhir(1.5, .9, 3.3, 12, 1.2, .55); C = menhir(1.45, .85, 3.7, 23, .5, .6); C.data.transform(at(1.6, 0, .28, rx=0, ry=-86, rz=0))
made, high = [], []
for nm, h, n in (('old_stone', A, 3000), ('old_stone_b', B, 2400), ('old_stone_c', C, 2400)): made.append((nm, low_from(h, n, nm), {}, dict(size=5))); high.append(h)
def mark(o, z, k):                                                               # lies on the face, wherever the stone put it
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([v.co for v in o.data.vertices], [q.vertices for q in o.data.polygons]); cx = sum(v.co.x for v in o.data.vertices if abs(v.co.z - z) < .3) / max(1, sum(abs(v.co.z - z) < .3 for v in o.data.vertices))
    def place(x, zz): c = bv.ray_cast(Vector((cx + x, -5, z + zz)), Vector((0, 1, 0)))[0]; return (c or Vector((cx + x, 0, z + zz))) + Vector((0, -.004, 0))
    out = [tube([place(math.cos(t) * (.035 + .0225 * t) * k, math.sin(t) * (.035 + .0225 * t) * k) for t in [j / 40 * 3.55 * math.pi for j in range(41)]], [(.011 + .010 * j / 40) * k for j in range(41)], br, sides=6)]
    for t in (3.75, 4.02, 4.29): a = t * math.pi; out.append(ball((.03 * k,) * 3, br, Matrix.Translation(place(math.cos(a) * (.04 + .0225 * a) * k, math.sin(a) * (.04 + .0225 * a) * k)), seg=8))
    return out
m = mark(high[0], 2.75, 1.65); hi = join([high[0]] + [x.copy() if False else x for x in m]); high[0] = hi
family(made, 'old_stones', 2048, aodist=.7, lods=(.3, .08), high=high, reach=.08)
