"""Four painted pictures for wild plants on one see-through sheet: two fir boughs, a fern frond and a stand of reeds. Each grows from the middle of its lower edge."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); sc = bpy.context.scene; R = random.Random(12); mats = {}
def mat(col, k):
    key = (col, round(k, 1))
    if key not in mats:
        m = bpy.data.materials.new('l'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = tuple(min(1, q * key[1]) for q in lin(col)[:3]) + (1,)
        t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); mats[key] = m
    return mats[key]
vs, fs, ms, names = [], [], [], []
def poly(pts, z, col, k):
    m = mat(col, k)
    if m not in names: names.append(m)
    fs.append(tuple(range(len(vs), len(vs) + len(pts)))); vs.extend((x, y, z) for x, y in pts); ms.append(names.index(m))
def needle(x, y, a, L, w, z, col, k):
    c, s = math.cos(a), math.sin(a); poly([(x - s * w, y + c * w), (x + c * L * .5 - s * w * 1.1, y + s * L * .5 + c * w * 1.1), (x + c * L, y + s * L), (x + c * L * .5 + s * w * 1.1, y + s * L * .5 - c * w * 1.1), (x + s * w, y - c * w)], z, col, k)
def line(pts, w0, w1, z, col, k):
    n = len(pts) - 1
    for i in range(n):
        (x, y), (u, v) = pts[i], pts[i + 1]; L = math.hypot(u - x, v - y) + 1e-6; nx, ny = -(v - y) / L, (u - x) / L; a, b = w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n
        poly([(x + nx * a, y + ny * a), (u + nx * b, v + ny * b), (u - nx * b, v - ny * b), (x - nx * a, y - ny * a)], z, col, k)
fir = ['#2c4534', '#365540', '#45664a', '#587a52', '#7a9460']
for q in (0, 1):                                                       # fir boughs
    cx, cy = q * 2 - 1, -2.0; bend = (.10, -.13)[q]; sp = lambda t: (cx + bend * math.sin(t * 2.4), cy + .04 + 1.86 * t); line([sp(i / 12) for i in range(13)], .022, .006, .9, '#5a4634', 1)
    for i in range(30):
        t = .06 + .92 * i / 29; side = 1 if i % 2 else -1; L = (.92 - .72 * t) * R.uniform(.82, 1.08) * min(1, .55 + t * 3); x, y = sp(t); a0 = math.pi / 2 - side * R.uniform(.85, 1.08); pts = [(x, y)]
        for j in range(8): a = a0 + side * .05 * j; pts.append((pts[-1][0] + math.cos(a) * L / 8, pts[-1][1] + math.sin(a) * L / 8))
        z = .1 + R.random() * .6; line(pts, .010, .004, z + .02, '#6a5238', .9); m = int(L / .021)
        for j in range(m):
            u = j / m * 7.99; e = int(u); f = u - e; px, py = pts[e][0] + (pts[e + 1][0] - pts[e][0]) * f, pts[e][1] + (pts[e + 1][1] - pts[e][1]) * f; a = math.atan2(pts[e + 1][1] - pts[e][1], pts[e + 1][0] - pts[e][0]); tip = u / 8
            for s in (-1, 1): needle(px, py, a + s * R.uniform(.5, .95), R.uniform(.085, .125) * (1 - .3 * tip), .0075, z + R.random() * .05, fir[min(4, int(tip * 2.4 + R.random() * 2.1))], .62 + .6 * tip + R.uniform(-.1, .1))
    for i in range(40): t = i / 39; x, y = sp(t); needle(x, y, math.pi / 2 + R.choice((-1, 1)) * R.uniform(.35, .8), .11, .0075, .92 + R.random() * .05, fir[min(4, 1 + int(t * 3.4))], .75 + .5 * t)
fern = ['#4a6630', '#5d7c38', '#739044', '#8fa856']; cx, cy = -1, 0; sp = lambda t: (cx + .10 * t * t, cy + .03 + 1.9 * t); line([sp(i / 12) for i in range(13)], .016, .004, .9, '#7c8a48', 1)
for i in range(46):                                                    # fern: leaflets that are cut again
    t = .10 + .89 * i / 45; side = 1 if i % 2 else -1; L = .80 * math.sin(math.pi * min(1, (t * .88 + .12)) ** .8) ** .8 * R.uniform(.92, 1.05) + .03; x, y = sp(t); a = math.pi / 2 - side * (1.32 - .35 * t); z = .1 + R.random() * .5; c, s = math.cos(a), math.sin(a); line([(x, y), (x + c * L, y + s * L)], .005, .002, z + .1, '#a3b567', .9); m = max(3, int(L / .034))
    for j in range(m):
        u = (j + .3) / m; l = .085 * (1 - u) ** .6 + .015
        for s2 in (-1, 1): needle(x + c * L * u, y + s * L * u, a + s2 * 1.05, l, .0145 * (1.1 - .6 * u), z + R.random() * .05, fern[min(3, int(R.random() * 2.4 + u * 1.4))], .62 + .5 * t + .25 * u)
cx, cy = 1, 0; reed = ['#5f6f34', '#788542', '#949a55', '#b0a868']
for i in range(34):                                                    # reeds and their dark heads
    x0 = cx + R.gauss(0, .16); H = R.uniform(.9, 1.85); lean = R.gauss(0, .22) + (x0 - cx) * .9; z = .1 + R.random() * .7; f = lambda t: (x0 + lean * t ** 1.8, cy + .01 + H * t); head = i % 5 == 0
    line([f(j / 9) for j in range(10)], .019 if not head else .008, .002 if not head else .006, z, reed[R.randrange(4)], R.uniform(.7, 1.1))
    if head: line([f(.86 + .13 * j / 4) for j in range(5)], .026, .024, z + .05, '#5c3d26', R.uniform(.9, 1.2))
me = bpy.data.meshes.new('s'); me.from_pydata(vs, [], fs)
for m in names: me.materials.append(m)
me.polygons.foreach_set('material_index', ms); sc.collection.objects.link(bpy.data.objects.new('s', me))
picture_sheet('wild_sheet')
