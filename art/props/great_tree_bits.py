"""What people added to the great tree: a ladder, a small lookout with a rail, a rope swing, lanterns, and the shelf fungus that came by itself."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(4); P = []; G = []
plank = wood('plank', '#7b664e', '#41342a', '#a59176', mossy=True).m; rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004).m; fe = iron('iron').m; tin = iron('tin', '#7c5a34', '#d0a566', '#4f6a58', rusty=.35).m
fung = wood('fungus', '#b98a55', '#7c4f2c', '#e8d3a6', bump=.01).m
X, Y = 1.55, -1.45                                                                     # ladder leans on the trunk, two uneven poles, one rung gone
for s in (-1, 1): P.append(tube([(X + s * .27, Y - .5, -.2), (X + s * .25, Y - .15, 2.6), (X + s * .24, Y + .05, 5.4)], [.05, .045, .04], plank, seed=s + 5, sides=7, rough=.012))
for i in range(14):
    if i == 8: continue
    t = (i + .6) / 14; z = -.2 + 5.5 * t; P.append(tube([(X - .33, Y - .5 + .53 * t - .04, z + R.uniform(-.03, .03)), (X + .33, Y - .5 + .53 * t - .04, z + R.uniform(-.03, .03))], .027, plank, seed=i, sides=6))
Z = 5.1
for i in range(9):                                                                     # lookout floor
    P.append(setmoss(slab((.235, 2.3 + R.uniform(-.25, .2), .06), plank, at(.75 + i * .25, -1.55 + R.uniform(-.06, .06), Z + R.uniform(-.01, .01), rz=R.uniform(-1, 1)), seed=20 + i, cuts=(0, 4, 0), edge=.008, rough=.006), .3))
for y in (-2.35, -.75): P.append(tube([(.4, y, Z - .1), (3.05, y, Z - .1)], .075, plank, seed=int(y * 9), sides=7, rough=.02))
for y in (-2.3, -.8): P.append(tube([(1.0, -.6, Z - 1.9), (2.75, y, Z - .12)], .07, plank, seed=60 + int(y), sides=7, rough=.02))
posts = [(.75, -2.62), (1.85, -2.66), (2.95, -2.6), (2.98, -1.5), (2.95, -.5)]
for i, (x, y) in enumerate(posts): P.append(tube([(x, y, Z - .1), (x + R.uniform(-.05, .05), y, Z + 1.0)], [.045, .036], plank, seed=70 + i, sides=6, rough=.01))
for z in (.5, .92):
    for a, b in zip(posts, posts[1:]): P.append(tube([(*a, Z + z), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, Z + z - .09), (*b, Z + z)], .018, rope, sides=5))
P.append(lathe([(.17, 0), (.17, .02), (.16, .03), (.15, .4), (.165, .42), (.165, .45), (.13, .46)], plank, at(2.6, -.95, Z + .03), seed=5, sides=12))    # a bucket with a rolled map
P.append(tube([(2.6, -.95, Z + .2), (2.68, -.9, Z + .85)], .035, rope, seed=9, sides=7))
for i in range(11):                                                                    # shelf fungus climbing the shaded side
    z = .9 + i * .3; a = math.radians(140 + 26 * math.sin(i * 1.7)); r = 1.62 - .1 * z + .05; s = R.uniform(.2, .42) * (1 - .03 * i)
    P.append(lathe([(s * .3, -.06), (s, 0), (s * 1.04, .035), (s * .8, .09), (s * .2, .12)], fung, at(math.cos(a) * r + .07 * z, math.sin(a) * r, z, rx=R.uniform(-8, 8), ry=R.uniform(-8, 8)), seed=80 + i, sides=14, rough=.03))
sx, sy, top = -4.6, -2.1, 7.0                                                         # swing under the great western limb
for s in (-1, 1): P.append(tube([(sx + s * .06, sy, top), (sx + s * .27, sy + .03, 3.4), (sx + s * .28, sy, .62)], .018, rope, seed=s, sides=5)); P.append(ball((.045, .045, .05), rope, at(sx + s * .28, sy, .6), seg=8))
P.append(slab((.78, .26, .05), plank, at(sx, sy, .66, ry=2), seed=99, cuts=(5, 1, 0), edge=.012, rough=.008, bend=.02, grain='x'))
glass = bpy.data.materials.new('glass')
def lantern(x, y, z, drop):
    P.append(tube([(x, y, z + drop), (x + .02, y, z + .42)], .009, rope, sides=5)); T = at(x, y, z)
    P.append(lathe([(.10, 0), (.106, .012), (.08, .04)], tin, T, sides=10)); P.append(lathe([(.135, .25), (.138, .262), (.07, .325), (.045, .34), (.045, .37), (.01, .4)], tin, T, sides=10, rough=.004))
    for k in range(4):
        a = k * math.pi / 2; P.append(tube([(x + math.cos(a) * .088, y + math.sin(a) * .088, z + .03), (x + math.cos(a) * .09, y + math.sin(a) * .09, z + .26)], .006, tin, sides=5))
    G.append(lathe([(.072, .035), (.082, .1), (.082, .18), (.072, .25)], glass, T, sides=10))
LAMPS = [(3.1, -2.75, Z + .75), (-3.2, 1.9, 4.3), (-2.4, -3.0, 4.0), (4.4, 1.6, 5.2)]
for (x, y, z), d in zip(LAMPS, (.55, 2.4, 2.2, 2.4)): lantern(x, y, z, d)
P.append(tube([posts[2] + (Z + .9,), (3.12, -2.78, Z + 1.32)], .03, plank, sides=6))
o = join(P); print('tris', tri_count(o)); unwrap(o, 66, .003); bake(o, 'great_tree_bits', 1024, aodist=.4)
export('great_tree_bits', dict(lod0=o, lod1=low_from(o, 3200, 'lod1'), lod2=low_from(o, 700, 'lod2'), glow=join(G)), 'great_tree_bits', lamps=LAMPS, size=3, near=14)
review(o, 'great_tree_bits', 'great_tree_bits', dist=.7, views=('front',))
