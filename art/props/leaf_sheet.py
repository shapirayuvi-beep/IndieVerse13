"""Four painted leaf sprays on one see-through sheet, shared by every broad-leaved tree and bush."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); sc = bpy.context.scene; R = random.Random(3)
def glow(col):
    m = bpy.data.materials.new('l'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col
    t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return m
greens = ['#4f6a2c', '#5f7a33', '#6f8a3a', '#83994a', '#96a656', '#3f5726']; mats = {}
def leaf(x, y, z, ang, L, col, k):
    """a pointed leaf with a pale rib, one half lit"""
    c, s = math.cos(ang), math.sin(ang); W = L * R.uniform(0.2, 0.27); n = 9; bend = R.uniform(-.12, .12) * L
    def pt(t, w): u = t * L; v = w * W * math.sin(math.pi * min(1, t * 0.96 + 0.03)) ** 0.75 * (1.12 - 0.35 * t) + bend * t * t; return (x + u * c - v * s, y + u * s + v * c, z)
    for side, kk in ((1, k * 1.12), (-1, k * 0.86)):
        key = (col, round(kk, 1)); mats.setdefault(key, glow(tuple(min(1, q * key[1]) for q in lin(col)[:3]) + (1,)))
        vs = [pt(i / n, 0) for i in range(n + 1)] + [pt(i / n, side) for i in range(n, -1, -1)]
        me = bpy.data.meshes.new('l'); me.from_pydata(vs, [], [tuple(range(len(vs)))]); me.materials.append(mats[key]); bpy.context.collection.objects.link(bpy.data.objects.new('l', me))
    me = bpy.data.meshes.new('r'); w = L * 0.012; vs = [(pt(i / n, 0)[0] + s * w, pt(i / n, 0)[1] - c * w, z + .001) for i in range(n)] + [(pt(i / n, 0)[0] - s * w, pt(i / n, 0)[1] + c * w, z + .001) for i in range(n - 1, -1, -1)]
    key = ('rib', col); mats.setdefault(key, glow(tuple(min(1, q * 1.7 + 0.02) for q in lin(col)[:3]) + (1,))); me.from_pydata(vs, [], [tuple(range(len(vs)))]); me.materials.append(mats[key]); bpy.context.collection.objects.link(bpy.data.objects.new('r', me))
for q in range(4):
    cx, cy = (q % 2) * 2 - 1, (q // 2) * 2 - 1; N = 150
    for i in range(N):                       # darker leaves below, brighter small ones on top
        t = i / N; a = R.uniform(0, math.tau); r = 0.62 * math.sqrt(R.random()) * (1 - 0.25 * t); L = R.uniform(0.2, 0.33) * (1 - 0.2 * t)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.95
        leaf(x, y, i * 0.004, a + R.uniform(-.8, .8), L, greens[min(5, int(R.random() ** (1.4 - t) * 5))], 0.42 + 0.68 * t + R.uniform(-.08, .08))
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 4; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); co.location = (0, 0, 10); sc.camera = co
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 1024; sc.cycles.samples = 16; sc.view_settings.view_transform = 'Standard'
f = os.path.join(ROOT, 'art', 'textures', 'leaf_sheet'); os.makedirs(f, exist_ok=True); f = os.path.join(f, 'leaf_sheet_col.png'); sc.render.filepath = f; sc.render.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(f, check_existing=False); px = np.array(im.pixels[:]).reshape(1024, 1024, 4)       # let the leaf colour run on under the see-through part
rgb, a = px[..., :3].copy(), px[..., 3:4].copy(); w = (a > 0.6).astype(float); acc = rgb * w; ww = w.copy()
for _ in range(7):
    k = 2 ** _; acc = sum(np.roll(np.roll(acc, i, 0), j, 1) for i in (-k, 0, k) for j in (-k, 0, k)) / 9; ww = sum(np.roll(np.roll(ww, i, 0), j, 1) for i in (-k, 0, k) for j in (-k, 0, k)) / 9
    fill = acc / np.maximum(ww, 1e-6); rgb = np.where((w < .5) & (ww > 1e-5), fill, rgb); w = np.maximum(w, (ww > 1e-5).astype(float))
px[..., :3] = rgb; im.pixels = px.astype('f').ravel(); im.filepath_raw = f; im.file_format = 'PNG'; im.save()
export('leaf_sheet', {'lod0': leafcards([((0, 0, 0), (0, -1, 0), (0, 0, 1), 1, 0, (0, -1, 0), (1, 1, 1))])}, 'leaf_sheet')
