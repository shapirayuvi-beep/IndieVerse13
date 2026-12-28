"""The pictures in the Star Shop's lists, made in Blender from the finished models (stage R3): each piece on a round turned-wood stand under a warm lamp, against the evening sky.

    blender -b --factory-startup --python art/lib/shop_pictures.py -- <model=file> ...        run by game/tools/render_shop_art.py
Reads art/_out/<model>.npz and art/textures/<set>/, writes game/assets/shop/art/<file>.jpg (540 x 720, as the old ones)."""
import math, os, sys
import numpy as np
import bpy
from mathutils import Vector
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); OUT = os.path.join(ROOT, 'game', 'assets', 'shop', 'art'); os.makedirs(OUT, exist_ok=True)


def image(t, path, cs):
    im = bpy.data.images.load(path, check_existing=True); im.colorspace_settings.name = cs; t.image = im; return t.outputs


def baked(setname):
    m = bpy.data.materials.new(setname); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; f = os.path.join(ROOT, 'art', 'textures', setname, setname); new = nt.nodes.new
    nt.links.new(image(new('ShaderNodeTexImage'), f + '_col.png', 'sRGB')[0], bs.inputs['Base Color']); s = new('ShaderNodeSeparateColor'); nt.links.new(image(new('ShaderNodeTexImage'), f + '_orm.png', 'Non-Color')[0], s.inputs[0])
    nt.links.new(s.outputs[1], bs.inputs['Roughness']); nt.links.new(s.outputs[2], bs.inputs['Metallic']); n = new('ShaderNodeNormalMap'); n.space = 'OBJECT'; nt.links.new(image(new('ShaderNodeTexImage'), f + '_nrm.png', 'Non-Color')[0], n.inputs['Color']); nt.links.new(n.outputs[0], bs.inputs['Normal']); return m


def repainted(setname, new, base, masked):
    """the same images in the colour of a paint job, as the game mixes them (cozy/look.py): scratches stay metal"""
    m = baked(setname); nt = m.node_tree; bs = nt.nodes['Principled BSDF']; f = os.path.join(ROOT, 'art', 'textures', setname, setname); N, L = nt.nodes.new, nt.links.new; rgb = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; b = rgb(base)
    raw = N('ShaderNodeTexImage'); raw.image = bpy.data.images.load(f + '_col.png', check_existing=False); raw.image.colorspace_settings.name = 'Non-Color'; d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(raw.outputs[0], d.inputs[0]); d.inputs[1].default_value = (.3, .5, .2)
    k = N('ShaderNodeVectorMath'); k.operation = 'SCALE'; k.inputs[0].default_value = [v / (.3 * b[0] + .5 * b[1] + .2 * b[2]) for v in rgb(new)]; L(d.outputs['Value'], k.inputs['Scale']); s = N('ShaderNodeSeparateColor'); L(image(N('ShaderNodeTexImage'), f + '_orm.png', 'Non-Color')[0], s.inputs[0])
    r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; L(s.outputs[2], r.inputs['Value']); r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = .3, .6; r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .06, 1.0 if masked else .06
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; c = [q for q in x.inputs if q.type == 'RGBA']; L(r.outputs[0], x.inputs[0]); L(k.outputs[0], c[0]); L(raw.outputs[0], c[1]); g = N('ShaderNodeGamma'); g.inputs[1].default_value = 2.2; L([q for q in x.outputs if q.type == 'RGBA'][0], g.inputs[0]); L(g.outputs[0], bs.inputs['Base Color']); return m


def plume(o, r, outer, inner):
    """the engine flame at o, blowing toward -Y: three soft shells"""
    for w, L, col, k in ((1.1, 7.5, outer, .5), (.8, 5.5, [(a + b) / 2 for a, b in zip(outer, inner)], 1.1), (.45, 3.6, inner, 2.6)):
        n, S_ = 40, 28; P = [(math.cos(i / S_ * math.tau) * w * r * (1 - (j / n) ** 1.6), -L * r * j / n, math.sin(i / S_ * math.tau) * w * r * (1 - (j / n) ** 1.6)) for j in range(n + 1) for i in range(S_)]; F = [(j * S_ + i, j * S_ + (i + 1) % S_, (j + 1) * S_ + (i + 1) % S_, (j + 1) * S_ + i) for j in range(n) for i in range(S_)]
        me = bpy.data.meshes.new('f'); me.from_pydata(P, [], F); me.shade_smooth(); ob = bpy.data.objects.new('f', me); ob.location = o; bpy.context.collection.objects.link(ob); m = bpy.data.materials.new('f'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
        e, t, a, ou, lw, tc, sx, mr, mu = (N('ShaderNode' + q) for q in ('Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial', 'LayerWeight', 'TexCoord', 'SeparateXYZ', 'MapRange', 'Math')); e.inputs[0].default_value = (*[v ** 2.2 for v in col], 1); K(tc.outputs['Object'], sx.inputs[0]); K(sx.outputs[1], mr.inputs['Value']); mr.inputs['From Min'].default_value = -L * r; mr.inputs['From Max'].default_value = 0; mr.inputs['To Max'].default_value = k
        iv = N('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; K(lw.outputs['Facing'], iv.inputs[1]); mu.operation = 'MULTIPLY'; K(iv.outputs[0], mu.inputs[0]); K(mr.outputs[0], mu.inputs[1]); K(mu.outputs[0], e.inputs[1]); K(e.outputs[0], a.inputs[0]); K(t.outputs[0], a.inputs[1]); K(a.outputs[0], ou.inputs[0]); me.materials.append(m)


def leafy(sheet):
    m = bpy.data.materials.new(sheet); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; o = image(nt.nodes.new('ShaderNodeTexImage'), os.path.join(ROOT, 'art', 'textures', sheet, sheet + '_col.png'), 'sRGB'); nt.links.new(o[0], bs.inputs['Base Color']); nt.links.new(o[1], bs.inputs['Alpha']); bs.inputs['Roughness'].default_value = .95; bs.inputs['Specular IOR Level'].default_value = .1; return m


def shining():
    m = bpy.data.materials.new('glow'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'c'; g = nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 2.2; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = 1.15; o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(a.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); return m


def pane():
    m = bpy.data.materials.new('pane'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t, g, f, x, o = (nt.nodes.new('ShaderNode' + k) for k in ('BsdfTransparent', 'BsdfGlossy', 'Fresnel', 'MixShader', 'OutputMaterial')); g.inputs['Roughness'].default_value = .03
    nt.links.new(f.outputs[0], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(g.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m


def mesh(d, key, mat):
    p = d[key + '_pos']; n = len(p); me = bpy.data.meshes.new(key); me.vertices.add(n); me.vertices.foreach_set('co', p.ravel()); me.loops.add(n); me.loops.foreach_set('vertex_index', np.arange(n)); me.polygons.add(n // 3); me.polygons.foreach_set('loop_start', np.arange(0, n, 3)); me.update(calc_edges=True)
    me.uv_layers.new(name='uv').data.foreach_set('uv', d[key + '_uv'].ravel())
    if key + '_col' in d.files or key == 'glow':
        c = d[key + '_col'] if key + '_col' in d.files else np.tile((1, .8, .45, 1.0), (n, 1)); a = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', c.ravel())
    me.polygons.foreach_set('use_smooth', np.ones(n // 3, bool)); me.normals_split_custom_set(d[key + '_nrm'].reshape(-1, 3).tolist()); me.materials.append(mat); o = bpy.data.objects.new(key, me); bpy.context.collection.objects.link(o); return o


def simple(col, rough, metal=0.0, emit=0.0):
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m


def light(kind, loc, energy, col, size, aim):
    l = bpy.data.lights.new('l', kind); l.energy = energy; l.color = col; l.size = size; o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (aim - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)


class Files(dict):
    """the arrays of a model, which may be changed"""
    files = property(lambda s: list(s))


def shoot(model, name, how=''):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; d = Files(np.load(os.path.join(ROOT, 'art', '_out', model + '.npz'))); coat = {} if how.startswith('!') else dict(q.split(':') for q in how.split(',') if q); st = str(d['set']); mat = baked(st); lo = np.full(3, 1e9); hi = -lo
    for key in [k[:-4] for k in d.files if k.endswith('_pos')]:
        if key[:3] in ('lod', 'lea') and not key.endswith('0') or key == 'far': continue
        part = key.split('_', 1)[1].split('.')[0] if key.startswith(('part_', 'glow_', 'glass_')) else None; slot = key.split('.')[-1]; use = mat
        if part and 'x_pivot_part_' + part in d.files: d[key + '_pos'] = d[key + '_pos'] + d['x_pivot_part_' + part]
        if slot in coat: use = coat[slot] = coat[slot] if not isinstance(coat[slot], str) else repainted(st, coat[slot], str(d['x_base_' + slot]), slot in str(d['x_mask']).split())
        mesh(d, key, shining() if key.startswith('glow') else pane() if key.startswith('glass') else leafy(str(d['x_sheet']) if 'x_sheet' in d.files else 'leaf_sheet') if key.startswith('leaf') else use); lo = np.minimum(lo, d[key + '_pos'].min(0)); hi = np.maximum(hi, d[key + '_pos'].max(0))
    if how.startswith('!'):                                                       # !x,y,z,radius,outer rgb,inner rgb
        v = [float(q) for q in how[1:].split(',')]; plume(Vector(v[:3]), v[3], v[4:7], v[7:10]); lo[1] = min(lo[1], v[1] - v[3] * 5)
    c = Vector((lo + hi) / 2); s = max(hi[0] - lo[0], hi[1] - lo[1]) * (.52 if model.startswith('ship') else .66); k = s / 1.0; size = float(np.linalg.norm(hi - lo)); z = float(lo[2])
    for r, h, m in ((1.0, .09, simple((.16, .075, .035), .42)), (1.06, .06, simple((.075, .035, .02), .5)), (1.012, .02, simple((.62, .38, .12), .28, 1.0))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=r * k, depth=h * k, location=(c.x, c.y, z - h * k / 2 - (.0 if r == 1.0 else .09 * k if r > 1.05 else .078 * k))); o = bpy.context.object; o.data.materials.append(m); b = o.modifiers.new('b', 'BEVEL'); b.width = .012 * k; b.segments = 3; b.limit_method = 'ANGLE'
    a, e = math.radians(-28 if how.startswith('!') else 52 if model.startswith('ship') else -58), math.radians(17); view = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); cam = bpy.data.cameras.new('c'); cam.lens = 62; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 32; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    aim = c - Vector((0, 0, size * .03)); wide = max(hi[0] - lo[0], hi[1] - lo[1]) * (1.16 if model.startswith('ship') else 1.42); tall = (hi[2] - lo[2]) * 1.34 + s * .5; dist = max(wide / .75, tall) / (32 / 62) + size * .35; co.location = aim + view * dist; co.rotation_euler = (aim - co.location).to_track_quat('-Z', 'Y').to_euler()
    side = Vector((-view.y, view.x, 0)).normalized(); q = size * size
    light('AREA', c + view * size * .9 - side * size * 1.1 + Vector((0, 0, size * 1.25)), 62 * q, (1, .82, .6), size * .8, c); light('AREA', c + side * size * 1.5 + view * size * .5 + Vector((0, 0, size * .3)), 16 * q, (.5, .62, 1), size * 1.4, c); light('AREA', c - view * size * 1.3 + side * size * .5 + Vector((0, 0, size * 1.1)), 40 * q, (.75, .6, 1), size * .7, c)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; lk = nt.links.new                              # evening sky: a warm halo behind the piece, stars above
    tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); lk(tc.outputs['Window'], sx.inputs[0]); cv = N('ShaderNodeCombineXYZ'); mx = N('ShaderNodeMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = .75; lk(sx.outputs[0], mx.inputs[0]); lk(mx.outputs[0], cv.inputs[0]); lk(sx.outputs[1], cv.inputs[1])
    ds = N('ShaderNodeVectorMath'); ds.operation = 'DISTANCE'; ds.inputs[1].default_value = (.375, .5, 0); lk(cv.outputs[0], ds.inputs[0]); rp = N('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'EASE'; el = rp.color_ramp.elements; el[0].position = .0; el[0].color = (.16, .085, .10, 1); el[1].position = .62; el[1].color = (.010, .009, .028, 1); el.new(.3).color = (.055, .035, .075, 1); lk(ds.outputs['Value'], rp.inputs[0])
    vo = N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 17; lk(cv.outputs[0], vo.inputs['Vector']); sr = N('ShaderNodeValToRGB'); sr.color_ramp.elements[0].color = (.75, .7, .6, 1); sr.color_ramp.elements[0].position = .018; sr.color_ramp.elements[1].color = (0, 0, 0, 1); sr.color_ramp.elements[1].position = .045; lk(vo.outputs['Distance'], sr.inputs[0]); ad = N('ShaderNodeMixRGB'); ad.blend_type = 'ADD'; ad.inputs[0].default_value = .8; lk(rp.outputs[0], ad.inputs[1]); lk(sr.outputs[0], ad.inputs[2])
    bg, amb, lp, mi, wo = N('ShaderNodeBackground'), N('ShaderNodeBackground'), N('ShaderNodeLightPath'), N('ShaderNodeMixShader'), N('ShaderNodeOutputWorld'); lk(ad.outputs[0], bg.inputs[0]); amb.inputs[0].default_value = (.35, .3, .42, 1); amb.inputs[1].default_value = .38; lk(lp.outputs['Is Camera Ray'], mi.inputs[0]); lk(amb.outputs[0], mi.inputs[1]); lk(bg.outputs[0], mi.inputs[2]); lk(mi.outputs[0], wo.inputs[0])
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 540, 720; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = os.path.join(OUT, name + '.jpg'); bpy.ops.render.render(write_still=True)


for job in sys.argv[sys.argv.index('--') + 1:]:
    model, name = job.split('='); name, _, how = name.partition('@'); shoot(model, name, how); print('picture', name)
