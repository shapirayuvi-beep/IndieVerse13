"""What grows and lies round Bloomfall's pond: shore stones, reeds, lily pads with their own small flowers, and the sign whose letters O are flowers."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from petals import petal, petalpaint, leafpaint
reset(); R = random.Random(6); made, high = [], []; post = wood('post', '#7a6248', '#3a2d22', '#a58c68', bump=.008, mossy=True).m; board = wood('board', '#8a6a48', '#46321f', '#b3925f', bump=.007).m; let_ = flat('let', '#f3e8cc', .7).m; rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004).m
sp = rock('fieldstone', '#8f8070', '#665d54', '#b3a48f', moss='#4a6335', moss2='#83944a', bump=.018, scale=2.0, lichen='#cfc7a4').m; pink, white, pad = petalpaint('fpink').m, petalpaint('fwhite', '#e9d3c4', '#f4ecdf', '#fbf6ec', '#e5cf6a', '#d8c0a8').m, leafpaint('pad', '#3a5a3a', '#6f9048').m; reed = leafpaint('reed', '#4c6a34', '#8a9a4c', '#a8ae62', '#a08a50').m; eye = flat('eye', '#c48a2c', .8).m; tail = flat('tail', '#6b4428', .95).m
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def add_(nm, o, h=None, **tags): made.append((nm, o, {}, tags)); high.append(h if h is not None else dup(o))
def flower(M, r, mat, n=8, rings=1): return [petal(r * (1 - .25 * k), r * (.5 if n > 6 else .62), (.12 + .4 * k, .28 + .45 * k, -.1 + .7 * k), mat, seed=i + k * 9, curl=.18, rows=5, cols=4, base=.12, M=M @ Matrix.Rotation((i + .5 * k) / n * math.tau, 4, 'Z') @ Matrix.Translation((r * .07, 0, .02 * k))) for k in range(rings) for i in range(n)] + [ball((r * .22, r * .22, r * .14), eye, M @ Matrix.Translation((0, 0, r * .09)), seg=9)]
for s, nm in ((1, 'bloom_stone_a'), (2, 'bloom_stone_b'), (3, 'bloom_stone_c')):
    h = boulder(((1.3, .95, .75), (1.05, 1.0, .6), (1.6, 1.1, .95))[s - 1], sp, seed=300 + s, voxel=.036 if FAST else .024, moss=.55, masses=2, cuts=10, strata=.03, sharp=.7); n = len(h.data.vertices)
    for k in ('deep', 'ink'): h.data.attributes.new(k, 'FLOAT', 'POINT')
    add_(nm, low_from(h, 520, nm), h, size=1.6, near=9)
P = []
for i in range(17):
    a = i * 2.4; r = .06 + .36 * (i % 7) / 7; H = R.uniform(1.0, 1.9); x, y = math.cos(a) * r, math.sin(a) * r; P.append(petal(H, .085, (1.35 - .25 * r, 1.30 - .5 * r, .75 - r), reed, seed=i, curl=.1, rows=6, cols=2, base=.45, M=Matrix.Translation((x, y, -.25)) @ Matrix.Rotation(a + R.uniform(-.5, .5), 4, 'Z')))
for i in range(4): a = i * 1.7 + .4; x, y, H = math.cos(a) * .16, math.sin(a) * .16, 1.55 + .14 * i; P += [tube([(x, y, -.2), (x * 1.3, y * 1.3, H * .6), (x * 1.7, y * 1.7, H)], [.018, .016, .012], reed, sides=4), tube([(x * 1.66, y * 1.66, H - .02), (x * 1.72, y * 1.72, H + .10), (x * 1.8, y * 1.8, H + .30)], [.04, .046, .03], tail, sides=7, rough=.004)]
add_('bloom_reeds', join(P), size=2, near=9)
def lily(nm, r, seed, extra):
    bm = bmesh.new(); m, n = 5, 26; q = np.linspace(.16, math.tau - .16, n); grid = [[bm.verts.new((math.cos(a) * r * (k + .001) / m * (1 + .03 * math.sin(a * 5 + seed)), math.sin(a) * r * (k + .001) / m * (1 + .03 * math.sin(a * 5 + seed)), .03 + .015 * math.sin(a * 3 + seed) * k / m + (.09 * r * (.6 + .4 * math.sin(a * 4 + seed)) if k == m else 0))) for a in q] for k in range(m + 1)]
    for k in range(m):
        for j in range(n - 1): bm.faces.new((grid[k][j], grid[k + 1][j], grid[k + 1][j + 1], grid[k][j + 1])).smooth = True
    at_ = [(k / m, abs(((j * 1.0) % 3.25) / 3.25 * 2 - 1)) for k in range(m + 1) for j in range(n)]; bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.025); me = bpy.data.meshes.new('lily'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('lily', me); bpy.context.collection.objects.link(o); N = len(me.vertices); co = np.empty(N * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); an = np.arctan2(co[:, 1], co[:, 0]); rr = np.hypot(co[:, 0], co[:, 1]); a = me.attributes.new('gco', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.stack([np.cos(an) * 1.6, np.sin(an) * 1.6 + seed, rr * .5], 1).astype(np.float32).ravel())
    for k, v in dict(part=0 * rr + .5, moss=rr / r, ink=np.clip(rr / r, 0, 1) ** 3, deep=0 * rr + 1).items(): a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', v.astype(np.float32))
    me.materials.append(pad); add_(nm, join([o] + extra), size=2, near=9)
lily('bloom_pad_a', .95, 1, []); lily('bloom_pad_b', .75, 4, flower(at(.1, .05, .06), .42, pink, 9, 3))
P = [tube([(s * 1.95, .08, -.7), (s * 1.98, .08, .7), (s * 1.92, .08, 1.8), (s * 2.0, .08, 2.55 + .1 * s)], [.14, .12, .11, .09], post, seed=4 + s, sides=9, rough=.022) for s in (-1, 1)]; cream_ = let_
for i, (z, h, w) in enumerate(((1.98, .84, 4.7), (1.12, .82, 4.5))): P.append(slab((h, .09, w), board, at(0, -.06, z, ry=90 + (1.2 if i else -1.4)), seed=50 + i, cuts=(2, 0, 9), edge=.03, rough=.014, bend=.03, chips=.06))
for text, z, step, tilt in (('OPEN', 1.98, .88, -1.4), ('WORLD', 1.12, .84, 1.2)):
    x = -(len(text) - 1) / 2 * step
    for ch in text: M = at(x, -.13, z - x * math.tan(math.radians(tilt)), ry=tilt); P.extend(flower(M @ at(0, -.02, 0) @ at(rx=90), .37, pink if text == 'OPEN' else white, 8, 1) if ch == 'O' else [words(ch, .72, let_, M, depth=.02, seed=ord(ch))]); x += step
for s in (-1, 1): P += [tube([(s * 1.95 + math.cos(a) * .15, .02 + math.sin(a) * .19, zz + .02 * math.sin(2 * a)) for a in [k / 10 * math.tau for k in range(11)]], .02, rope, sides=5) for zz in (1.15, 2.0)]
P += flower(at(2.0, -.12, 2.72) @ at(rx=70), .30, white, 9, 1) + flower(at(-2.25, -.16, .72) @ at(rx=75), .26, pink, 6, 1); add_('bloom_sign', join(P), size=4.5, near=13)
if os.environ.get('ART_LOOK'): [h.data.transform(Matrix.Translation(((i % 4) * 4.2, 0, -(i // 4) * 4))) for i, h in enumerate(high)]; look(join(high), 'bloom_things', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'bloom_things', 2048, aodist=.5, high=high, reach=.05, reviews=False)
