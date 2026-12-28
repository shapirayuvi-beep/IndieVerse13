"""The Star Shop's pictures of the five cabin lights (stage R7): a corner of the log wall with two strings of glass bulbs and a paper lantern on a shelf, lit only by them.
    blender -b --factory-startup --python art/lib/shop_moods.py -- '<id>;<bulb>,<bulb>,<bulb>;<lantern>' ...        colours as rrggbb; run by game/tools/render_shop_art.py; writes game/assets/shop/art/mood_<id>.jpg"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from inside import *
reset(); pl = plain(); R = random.Random(4); jobs = [q.split(';') for q in sys.argv[sys.argv.index('--') + 1:]]
for k in range(11): halflog(-1.5, 1.5, k * .27, .15, pal.honey if k % 3 else pal.oak, seed=k, y=.1)
slab((1.5, .3, .05), pal.oak, at(0, -.14, .42), seed=20, cuts=(4, 1, 0), edge=.012, rough=.003, grain='x')
for s in (-1, 1): slab((.05, .24, .2), pal.dark, at(s * .55, -.1, .31), seed=21, cuts=(0, 1, 1), edge=.012); tube([(s * .55, -.02, .22), (s * .55, -.22, .4)], .016, pal.brass, sides=8)
lathe([(.13, .445), (.135, .465), (.11, .48), (.05, .49)], pal.dark, at(0, -.15, 0), sides=30); lathe([(.05, .98), (.09, .985), (.085, 1.0), (.02, 1.02)], pal.dark, at(0, -.15, 0), sides=26); ring(.03, .006, pal.brass, at(0, -.15, 1.045, rx=90), n=16)
ribs = [math.sin(math.pi * (.13 + .74 * i / 10)) * .235 for i in range(11)]
for i, r in enumerate(ribs): ring(r + .002, .0035, pal.honey, at(0, -.15, .49 + .049 * i), n=36, sides=5)
lamp = [lathe([(ribs[min(10, int(t))] * (1 - t % 1) + ribs[min(10, int(t) + 1)] * (t % 1) - .012 * math.sin(math.pi * (t % 1)), .49 + .049 * t) for t in [j / 4 for j in range(41)]], pl, at(0, -.15, 0), sides=36)]
for k, (w, c) in enumerate(((.05, pal.red), (.045, pal.teal), (.055, pal.black))): slab((w, .15, .24 - .02 * k), c, at(.36 + .055 * k, -.14, .57 - .01 * k, ry=3 * k), seed=k, cuts=(0, 0, 0), edge=.006)
lathe([(.05, .445), (.075, .47), (.085, .56), (.08, .58), (.07, .575), (.06, .56), (.001, .56)], pal.pot, at(-.42, -.14, 0), sides=24)
for k in range(16): a = k * 2.4; L = R.uniform(.16, .3); tube([(-.42, -.14, .56), (-.42 + math.cos(a) * L * .4, -.14 + math.sin(a) * L * .25, .56 + L * .75), (-.42 + math.cos(a) * L * .8, -.14 + math.sin(a) * L * .4, .56 + L * .7)], [.007, .012, .002], clay('green', '#4c7a3a').m, seed=k, sides=5)
bulbs = []
for z, sag, n, ph in ((2.12, .36, 9, .4), (1.68, .30, 8, .9)):
    f = lambda t: V((-1.2 + 2.4 * t, -.09 - .05 * math.sin(t * math.pi), z - sag * 4 * t * (1 - t) + .1 * (t - .5))); tube([f(i / 40) for i in range(41)], .008, pal.black, sides=6)
    for i in range(n):
        p = f((i + ph) / n); lathe([(.012, .0), (.022, -.008), (.022, -.045), (.016, -.05)], pal.brass, Matrix.Translation(p), sides=14); bulbs.append(lathe([(.014, -.045), (.034, -.075), (.045, -.11), (.036, -.15), (.001, -.17)], pl, Matrix.Translation(p), sides=18)); bulbs[-1]['k'] = i
for s, z in ((-1, 2.07), (1, 2.17), (-1, 1.63), (1, 1.73)): tube([(s * 1.2, .0, z + .01), (s * 1.2, -.11, z)], .014, pal.iron, sides=8)

wet()


def bright(o, col, power):
    m = bpy.data.materials.new('b'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e, w, u = (nt.nodes.new('ShaderNode' + q) for q in ('Emission', 'LayerWeight', 'OutputMaterial')); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; c = [q for q in mx.inputs if q.type == 'RGBA']; L = nt.links.new
    c[0].default_value = (*[min(1, .12 + .9 * v) for v in col], 1); c[1].default_value = (*[v * .75 for v in col], 1); L(w.outputs['Facing'], mx.inputs[0]); L([q for q in mx.outputs if q.type == 'RGBA'][0], e.inputs[0]); e.inputs[1].default_value = power; L(e.outputs[0], u.inputs[0]); o.data.materials.clear(); o.data.materials.append(m)


sc = bpy.context.scene; cam = bpy.data.cameras.new('c'); cam.lens = 62; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 32; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; co.location = (.55, -4.6, 1.45); aim = V((0, 0, 1.24)); co.rotation_euler = (aim - co.location).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .27, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .16
BL = []
for b in bulbs + lamp:                                                                         # a bright spot of light in each, since the glass itself must not burn out in the picture
    c = sum((V(v.co) for v in b.data.vertices), V()) / len(b.data.vertices); l = bpy.data.lights.new('l', 'POINT'); l.shadow_soft_size = .05; o = bpy.data.objects.new('l', l); o.location = c + V((0, -.09 if b is not lamp[0] else -.28, 0)); sc.collection.objects.link(o); BL.append((b, l))
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get("SAMPLES", 64)); sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 540, 720; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; sc.render.image_settings.color_mode = 'RGB'
rgb = lambda h: [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
for name, three, lantern in jobs:
    three = [rgb(q) for q in three.split(',')]
    for b in bulbs: bright(b, three[b['k'] % 3], 1.3)
    bright(lamp[0], rgb(lantern), 1.0)
    for b, l in BL: l.color = rgb(lantern) if b is lamp[0] else three[b['k'] % 3]; l.energy = 9 if b is lamp[0] else 2.6
    sc.render.filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'assets', 'shop', 'art', f'mood_{name}.jpg'); bpy.ops.render.render(write_still=True); print('picture mood_' + name)
