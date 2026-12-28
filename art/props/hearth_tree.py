"""Hearth's ordinary trees and bushes: a crooked broad-leaved tree about 7 m tall, a slim young one, and bushes, several of each. One bark image serves them all."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); V = Vector
bark = bark('bark', scale=11, bump=.02, green=.6)
def tree(seed, H, r0, lean, crown, limbs, card, name):
    R = random.Random(seed); tips = []; obs = []
    p = V((0, 0, -.4)); d = V((lean, .1, 1)).normalized(); pts, rad = [p.copy()], [r0 * 1.5]; n = 7
    for i in range(n): d = (d + V((R.gauss(0, .12), R.gauss(0, .12), .12))).normalized(); p = p + d * (H * .72 + .4) / n; pts.append(p.copy()); rad.append(r0 * (1.12 if i == 0 else 1 - .1 * i))
    obs.append(tube(pts, rad, bark.m, seed=seed, sides=9, rough=.03)); tips.append((pts[-1], crown * .9))
    for k in range(4 if r0 > .15 else 0): a = k * 1.6 + seed; c = V((math.cos(a), math.sin(a), 0)); obs.append(tube([c * r0 * .5 + V((0, 0, .5)), c * r0 * 2 + V((0, 0, .1)), c * r0 * 4 + V((0, 0, -.25))], [r0 * .7, r0 * .5, r0 * .2], bark.m, seed=k, sides=6, rough=.02))
    for k in range(limbs):
        i = 3 + k * 4 // max(1, limbs - 1) if limbs > 1 else 5; i = min(i, 7); a = k * 2.4 + seed; L = H * R.uniform(.26, .4); d = V((math.cos(a), math.sin(a), R.uniform(.35, .9))).normalized(); q = pts[i]; b = [q]
        for j in range(4): d = (d + V((R.gauss(0, .16), R.gauss(0, .16), .1))).normalized(); b.append(b[-1] + d * L / 4)
        obs.append(tube(b, [r0 * .5, r0 * .4, r0 * .3, r0 * .2, r0 * .1], bark.m, seed=k + 9, sides=6)); tips += [(b[-1], crown), (b[2] + V((0, 0, .3)), crown * .8)]
    C = sum((t[0] for t in tips), V((0, 0, 0))) / len(tips); ext = max((t[0] - C).length for t in tips) + crown; cards, far = [], []
    for t, cr in tips:
        tint = R.uniform(.86, 1.1); warm = R.random() < .15
        for j in range(17):
            q = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.15, .8))).normalized(); c = t + V((q.x, q.y, q.z * .7)) * cr; out = (c - C).normalized() * .7 + q * .6 + V((0, 0, .25)); k = min(1, (c - C).length / ext)
            lum = tint * (.5 + .38 * k + .22 * max(-.6, q.z)); cd = (c, q + V((R.gauss(0, .5), R.gauss(0, .5), R.gauss(0, .5))), V((R.gauss(0, 1), R.gauss(0, 1), 1)), card * R.uniform(.85, 1.2), R.randrange(4), out, (lum * (1.18 if warm else 1), lum, lum * (.6 if warm else .86))); cards.append(cd)
            if j % 4 == 0: far.append(cd[:3] + (cd[3] * 1.7,) + cd[4:])
    o = join(obs); return o, dict(leaf0=leafcards(cards), leaf1=leafcards(cards[::2]), leaf2=leafcards(far))
made = [('hearth_tree', *tree(4, 7.0, .3, .16, 1.35, 9, 1.45, 'a')), ('hearth_young', *tree(11, 4.2, .1, -.1, .72, 6, .85, 'b')), ('hearth_bush', *tree(23, 1.1, .05, .1, .5, 5, .62, 'c')),
        ('hearth_tree_b', *tree(31, 5.9, .34, -.3, 1.25, 11, 1.4, 'a')), ('hearth_tree_c', *tree(46, 8.3, .27, .06, 1.15, 10, 1.3, 'a')), ('hearth_tree_d', *tree(58, 6.6, .31, .42, 1.3, 8, 1.4, 'a')),
        ('hearth_young_b', *tree(67, 3.5, .09, .22, .66, 7, .8, 'b')), ('hearth_young_c', *tree(71, 5.0, .11, .02, .7, 7, .82, 'b')),
        ('hearth_bush_b', *tree(83, .8, .05, -.2, .46, 7, .6, 'c')), ('hearth_bush_c', *tree(97, 1.5, .05, .25, .48, 5, .6, 'c')), ('hearth_bush_d', *tree(105, .95, .06, .5, .56, 6, .66, 'c'))]
SLOTS[:] = ['lod0']; parts = []
for i, (nm, o, lv) in enumerate(made): setslot(o, 'tree%d' % i); o.data.transform(Matrix.Translation((i * 20, 0, 0)))
allo = join([m_[1] for m_ in made]); unwrap(allo, 66, .003); bake(allo, 'hearth_tree', 2048, aodist=.6)
bpy.ops.object.select_all(action='DESELECT'); a = np.empty(len(allo.data.vertices)); allo.data.attributes['slot'].data.foreach_get('value', a)
for i, (nm, _, lv) in enumerate(made):
    q = allo.copy(); q.data = allo.data.copy(); bpy.context.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if round(a[v.index]) != i + 1], context='VERTS'); bm.to_mesh(q.data); bm.free(); q.data.transform(Matrix.Translation((-i * 20, 0, 0)))
    q.data.attributes.remove(q.data.attributes['slot']); export(nm, dict(lod0=q, lod1=low_from(q, 500, nm + '1'), lod2=low_from(q, 160, nm + '2'), **lv), 'hearth_tree', size=7 if '_tree' in nm else 4 if 'young' in nm else 2)
