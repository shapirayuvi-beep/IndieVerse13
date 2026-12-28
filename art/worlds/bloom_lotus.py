"""Bloomfall's lotus: petals as long as a boat, pale in the middle and deep rose at the edges, some torn by weather, over wavy green leaves on the water.
Five petals and a leaf are sculpted and painted; the flower is grown from them, so they share one set of images."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from petals import petal, petalpaint, leafpaint
reset(); RAD = 36.0; pm = petalpaint('petal').m; lm = leafpaint('lotusleaf').m; look_ = bool(os.environ.get('ART_LOOK'))
KIND = [dict(L=6.6, W=4.6, e=(.10, .20, .75), seed=1, curl=.35, mat=pm), dict(L=7.9, W=5.1, e=(.35, .95, 1.30), seed=2, curl=.30, mat=pm), dict(L=9.9, W=5.7, e=(.72, 1.30, 1.80), seed=3, curl=.22, mat=pm),
        dict(L=7.7, W=5.0, e=(.30, .82, .95), seed=4, curl=.42, torn=.8, mat=pm), dict(L=9.6, W=5.4, e=(.70, 1.24, 1.42), seed=5, curl=.34, torn=.45, mat=pm), dict(L=6.4, W=5.6, e=(.10, .10, .06), seed=6, curl=-.04, wave=.26, thick=.4, mat=lm)]
SPOT = [Matrix.Translation((12 * (i % 3), 0, 14 * (i // 3))) for i in range(6)]


def sheet(rows, cols):
    out = []
    for k, M in zip(KIND, SPOT): o = petal(rows=rows, cols=cols, **k); o.data.transform(M); out.append(o)
    return out


low = sheet(15, 10); high = join(sheet(96, 56)); n = [len(o.data.polygons) for o in low]; whole = join(low); print('petals', tri_count(whole))
if not look_: unwrap(whole, 80, .004); bake(whole, 'bloom_lotus', 2048, high, aodist=2.0, reach=.40)
high.hide_render = True


def cuts(o):
    """the baked sheet taken apart again, each petal back at its own foot"""
    out = []
    for i, M in enumerate(SPOT):
        q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); c = M.translation
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (abs(f.calc_center_median().x - c.x - 4) < 6 and abs(f.calc_center_median().z - c.z - 4) < 7)], context='FACES'); bm.to_mesh(q.data); bm.free(); q.data.transform(M.inverted()); out.append(q)
    return out


def grow(P):
    front = -math.pi / 2; off = lambda a: abs((a - front + math.pi) % math.tau - math.pi); out = []
    def put(i, a, r, z, s, twist=0.0):
        x, y = math.cos(a) * r, math.sin(a) * r; o = P[i].copy(); o.data = P[i].data.copy(); bpy.context.collection.objects.link(o)
        o.data.transform(Matrix.Translation((x, y, z - (x * x + y * y) / (4 * RAD))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(twist, 4, 'X') @ Matrix.Diagonal((s[0], s[1], s[0], 1))); out.append(o)
    for i in range(10):
        a = front + (i + .5) / 10 * math.tau
        if off(a) > .55: put(5, a + .1 * math.sin(i * 3), 5.2, .22, (1 + .12 * math.sin(i * 2.3), 1.0), .03)
    for ring, (m, base, z0, gap) in enumerate(((11, 4.6, .30, .95), (10, 4.0, .32, .60), (8, 3.7, .35, .62))):
        for i in range(m):
            a = front + (i + (.5 if ring != 1 else 0)) / m * math.tau; o = off(a); q = math.sin(i * 2.4 + ring)
            if o < gap: continue                                             # the front petals part and leave the path open
            sc = ((.64 if ring == 0 else .82) if o < 1.25 else 1.0) * (1 + .06 * q); kind = {(1, 3): 3, (1, 7): 3, (2, 5): 4}.get((ring, i), ring)
            put(kind, a + .05 * q, base, z0, (sc, sc * (.86 if o < 1.25 else 1.0)), .07 * math.sin(i * 1.7))
    put(3, front + 1.02, 9.3, .10, (.42, .5), .1); put(0, front - 1.25, 10.6, .02, (.38, .42), -.08)      # two have fallen on the water
    return join(out)


flower = grow(cuts(whole)); print('flower', tri_count(flower))
if look_: look(grow(cuts(high)), 'bloom_lotus', os.environ['ART_LOOK'].split(',')); sys.exit(0)
l1 = grow([low_from(c, 170, 'x') for c in cuts(whole)]); l2 = grow([low_from(c, 46, 'x') for c in cuts(whole)]); print('far', tri_count(l1), tri_count(l2))
export('bloom_lotus', dict(lod0=flower, lod1=l1, lod2=l2), 'bloom_lotus', size=22, near=34); review(flower, 'bloom_lotus', 'bloom_lotus', dist=.62, views=('front', 'side', 'grey'))
