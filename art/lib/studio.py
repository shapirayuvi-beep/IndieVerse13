"""Shared tools for building game models inside Blender (run in the background by game/tools/build_art.py).

Units are metres, Z is up, the front of a thing faces -Y and its foot stands at z = 0.
A model is made of pieces. Every piece remembers its own coordinates ("gco", the grain runs along Z) and a random number
("part"), so no two boards or stones get the same paint. Paint and dents are node materials that are baked to three images:
_col (colour), _nrm (object-space normal) and _orm (R occlusion, G roughness, B metal).
"""
import math
import os
import random
import sys
import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector, kdtree, noise

FAST = bool(os.environ.get('ART_FAST'))          # half-size images and fewer samples, for a quick look
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = False
    sc.world = bpy.data.worlds.new('w')


def lin(hexcol):
    """'#rrggbb' as linear colour, so the baked PNG holds exactly that hex value (the game reads the PNG as it is)"""
    c = [int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)


def fbm(p, scale, oct=4):
    return noise.fractal(Vector(p) * scale, 1.0, 2.0, oct)


# ---------------------------------------------------------------- shapes
def finish(bm, mat, M=None, seed=0, name='piece', smooth=True, grain=None):
    """turn a bmesh into an object: remember the piece's own coordinates, then put it in its place"""
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    rnd = random.Random(seed * 7919 + 13)
    off = Vector((rnd.uniform(-40, 40), rnd.uniform(-40, 40), rnd.uniform(-40, 40)))
    n = len(me.vertices)
    co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    if grain == 'x':
        co = co[:, [2, 1, 0]]
    elif grain == 'y':
        co = co[:, [0, 2, 1]]
    a = me.attributes.new('gco', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (co + np.array(off)).ravel())
    a = me.attributes.new('part', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(n, rnd.random()))
    a = me.attributes.new('moss', 'FLOAT', 'POINT')
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(mat)
    if M is not None:
        me.transform(M)
    me.shade_smooth() if smooth else me.shade_flat()
    return o


def at(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    return Matrix.Translation((x, y, z)) @ Euler([math.radians(v) for v in (rx, ry, rz)]).to_matrix().to_4x4()


def slab(size, mat, M=None, seed=0, cuts=(1, 1, 4), edge=0.012, rough=0.004, bend=0.0, chips=0.0, segs=2, grain=None):
    """a sawn or cut block: uneven, slightly bent, with worn edges and a few broken corners"""
    sx, sy, sz = size; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for ax, c in enumerate(cuts):
        if c:
            es = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co)[ax]) > 0.5 / 1.01 and
                  all(abs((e.verts[0].co - e.verts[1].co)[k]) < 1e-4 for k in range(3) if k != ax)]
            bmesh.ops.subdivide_edges(bm, edges=es, cuts=c, use_grid_fill=True)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    if edge:
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.6]
        bmesh.ops.bevel(bm, geom=es, offset=edge, segments=segs, profile=0.6, affect='EDGES', clamp_overlap=True)
    rnd = random.Random(seed * 31 + 5); o = Vector([rnd.uniform(-50, 50) for _ in range(3)])
    bx, by = rnd.uniform(-1, 1) * bend, rnd.uniform(-1, 1) * bend; L = max(size)
    lx = 2 if grain != 'x' else 0
    for v in bm.verts:
        p = v.co.copy(); t = p[lx] / L * 2
        v.co += noise.noise_vector((p + o) * 3.0) * rough * 1.6 + noise.noise_vector((p + o) * 9.0) * rough
        k = 1 - t * t
        v.co[(lx + 1) % 3] += bx * k; v.co[(lx + 2) % 3] += by * k
        if chips:
            c = noise.noise((p + o) * 5.0)
            q = Vector((abs(p.x) / sx, abs(p.y) / sy, abs(p.z) / sz)) * 2
            corner = max(0, sorted(q)[1] - 0.78) / 0.22
            v.co -= p.normalized() * max(0, c) * corner * chips
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, mat, M, seed, grain=grain)


def tube(pts, rad, mat, M=None, seed=0, sides=8, rough=0.0, square=0.0, spine=None):
    """a rod along a line of points; rad is one radius or one for each point"""
    bm = bmesh.new(); pts = [Vector(p) for p in pts]; n = len(pts)
    rad = [rad] * n if not hasattr(rad, '__len__') else rad
    up = Vector((0, 0, 1)); rings = []
    t0 = (pts[1] - pts[0]).normalized(); x = t0.cross(up if abs(t0.z) < 0.9 else Vector((1, 0, 0))).normalized()
    dist = 0; meta = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        x = (x - t * x.dot(t)).normalized(); y = t.cross(x)
        if i: dist += (p - pts[i - 1]).length
        if spine is not None: spine.append((p.copy(), x.copy(), y.copy(), dist + seed * 7.3, rad[i]))
        ring = []
        for k in range(sides):
            a = k / sides * math.tau; r = rad[i]
            if square: r *= 1 + square * (abs(math.sin(2 * a)) - 0.5)
            q = p + (x * math.cos(a) + y * math.sin(a)) * r
            if rough: q += noise.noise_vector(q * 6 + Vector((seed, 0, 0))) * rough
            ring.append(bm.verts.new(q)); meta.append((math.cos(a) * r, math.sin(a) * r, dist))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = finish(bm, mat, None, seed)
    off = random.Random(seed).uniform(-40, 40)
    o.data.attributes['gco'].data.foreach_set('vector', (np.array(meta) + off).ravel())
    if M is not None: o.data.transform(M)
    return o


def lathe(profile, mat, M=None, seed=0, sides=16, rough=0.0, flat=False):
    """a turned or beaten round thing from (radius, height) points"""
    bm = bmesh.new(); rings = []
    for r, z in profile:
        rings.append([bm.verts.new((math.cos(k / sides * math.tau) * r, math.sin(k / sides * math.tau) * r, z)) for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    if tuple(profile[0]) != tuple(profile[-1]): bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    else: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)          # a closed outline is a ring with a hole
    if rough:
        for v in bm.verts: v.co += noise.noise_vector(v.co * 7 + Vector((seed, 3, 0))) * rough
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, mat, M, seed, smooth=not flat)


def boulder(size, mat, seed=0, voxel=0.03, cuts=14, strata=0.05, tilt=(14, -9), moss=0.5, masses=4, sharp=1.0):
    """a dense rock with real structure: overlapping masses, broken flat faces, tilted layers, cracks, moss that has thickness"""
    rnd = random.Random(seed); obs = []
    for i in range(masses):
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object
        k = 1.0 if i == 0 else rnd.uniform(0.45, 0.75)
        o.scale = (size[0] * k, size[1] * k, size[2] * k * rnd.uniform(0.85, 1.1))
        o.rotation_euler = (rnd.uniform(-.25, .25), rnd.uniform(-.25, .25), rnd.uniform(0, 3))
        if i: o.location = (rnd.uniform(-.35, .35) * size[0], rnd.uniform(-.35, .35) * size[1], rnd.uniform(-.35, .1) * size[2])
        obs.append(o)
    o = join(obs); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier='r')
    me = o.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    S = np.array(size); off = np.array([rnd.uniform(-30, 30) for _ in range(3)])
    axis = np.array(Euler([math.radians(tilt[0]), math.radians(tilt[1]), 0]).to_matrix() @ Vector((0, 0, 1)))
    # broken faces: whatever stands out beyond a plane is cut back onto it
    for i in range(cuts):
        d = np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0.1, 0.7))]); d /= np.linalg.norm(d)     # never cut from below: rocks sit wide
        reach = np.percentile(co @ d, rnd.uniform(80, 95))
        co -= np.maximum(0, co @ d - reach)[:, None] * d * sharp
    def again():
        # squeezed faces along the cuts are replaced by an even mesh
        nonlocal me, n, co
        me.vertices.foreach_set('co', co.ravel()); me.update()
        q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = voxel; bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier='r'); me = o.data; n = len(me.vertices)
        co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    again()
    N = lambda s, o_, k=0.: np.array([noise.fractal(Vector((p + off + k) * s), 1.0, 2.0, o_) for p in co])
    def normals():
        me.vertices.foreach_set('co', co.ravel()); me.update()
        nr = np.empty(n * 3); me.vertex_normals.foreach_get('vector', nr); return nr.reshape(-1, 3)
    nr = normals(); L = max(size)
    h = co @ axis + N(1.1 / L * 2, 3) * 0.10 * L
    lay = 0.13 * L; f = h / lay; k = np.floor(f); fr = f - k
    dep = np.array([random.Random(int(x) * 97 + seed).random() for x in k])                  # each layer is worn back by its own amount
    side = 1 - np.abs(nr @ axis)
    edge = np.minimum(fr, 1 - fr)
    worn = dep * strata * L * 0.5 + np.exp(-(edge / 0.07) ** 2) * strata * L * 0.35
    broken = np.clip(N(2.6 / L * 2, 2, 9.) * 1.3 + 0.5, 0, 1)                                   # the layers show in places, not as neat rings
    co -= nr * (worn * side * broken)[:, None]
    crack = N(1.6 / L * 2, 2, 17.); crack = np.exp(-(crack / 0.018) ** 2) * np.clip(N(1.2 / L * 2, 2, 31.) * 2, 0, 1)
    co -= nr * (crack * 0.03 * L)[:, None]
    again(); side = None
    nr = normals()
    co += nr * (N(3.5 / L * 2, 3, 5.) * 0.008 * L - np.abs(N(6.5 / L * 2, 3, 7.)) * 0.013 * L)[:, None]      # hollows chipped out, not bumps
    nr = normals()
    ms = np.clip((nr[:, 2] - 0.52 + N(2.4 / L * 2, 4, 50.) * 0.75) * 3.2, 0, 1) * (1 if moss else 0)
    ms = np.clip(ms + (moss - 0.5) * 1.2 * (ms > 0), 0, 1)
    co += nr * (ms * (0.012 + 0.010 * N(22. / L * 2, 2, 3.)) * L)[:, None]
    me.vertices.foreach_set('co', co.ravel()); me.update(); me.shade_smooth()
    a = me.attributes.new('gco', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (co + off).ravel())
    a = me.attributes.new('part', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(n, rnd.random()))
    a = me.attributes.new('moss', 'FLOAT', 'POINT'); a.data.foreach_set('value', ms)
    a = me.attributes.new('crack', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.zeros(n))
    me.materials.clear(); me.materials.append(mat)
    return o


def fuse(obs, voxel, mat, spine=None, smooth=2, shape=None):
    """melt pieces into one skin. spine: centre lines from tube(); shape(co, normals, gco, radius) may push the skin about"""
    o = join(obs); me = o.data
    for a in [a.name for a in me.attributes if a.name in ('gco', 'part', 'moss')]: me.attributes.remove(me.attributes[a])
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier='r')
    if smooth:
        m = o.modifiers.new('s', 'SMOOTH'); m.iterations = smooth; m.factor = 0.5; bpy.ops.object.modifier_apply(modifier='s')
    me = o.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); g = co.copy(); rr = np.ones(n)
    if spine:
        kd = kdtree.KDTree(len(spine))
        for i, sp in enumerate(spine): kd.insert(sp[0], i)
        kd.balance()
        for i in range(n):
            p = Vector(co[i]); best = min(kd.find_n(p, 6), key=lambda h: h[2] - spine[h[1]][4])[1]; c, x, y, s, r = spine[best]; d = p - c
            g[i] = (d.dot(x), d.dot(y), s + d.dot(x.cross(y))); rr[i] = r
    if shape:
        nr = np.empty(n * 3); me.vertex_normals.foreach_get('vector', nr); co = shape(co, nr.reshape(-1, 3), g, rr); me.vertices.foreach_set('co', co.ravel()); me.update()
    a = me.attributes.new('gco', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', g.ravel())
    a = me.attributes.new('part', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(n, 0.5)); me.attributes.new('moss', 'FLOAT', 'POINT')
    me.materials.clear(); me.materials.append(mat); me.shade_smooth()
    return o


def ball(size, mat, M=None, seed=0, seg=20, rough=0.0):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg * 2 // 3), radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if rough: v.co += noise.noise_vector(v.co * 6 + Vector((seed, 0, 0))) * rough
    return finish(bm, mat, M, seed)


def leafcards(cards, name='leaves'):
    """cards: (centre, normal of the card, up along it, size, picture 0-3, light normal, colour) as one mesh for the leaf sheet"""
    P, N, U, C = [], [], [], []
    for c, n, u, s, pic, ln, col in cards:
        n = Vector(n).normalized(); u = (Vector(u) - n * Vector(u).dot(n)).normalized(); x = u.cross(n); c = Vector(c); ln = Vector(ln).normalized()
        ox, oy = (pic % 2) * 0.5, (pic // 2) * 0.5; q = []
        for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
            q.append((c + x * a * s + u * b * s - n * (abs(a) + abs(b)) * s * 0.12, (ox + (a + .5) * 0.5, oy + (b + .5) * 0.5), (ln + x * a * 0.5 + u * b * 0.5).normalized()))
        for i in (0, 1, 2, 0, 2, 3): P.append(q[i][0][:]); U.append(q[i][1]); N.append(q[i][2][:]); C.append(tuple(col) + (0.7,))
    return dict(pos=np.array(P), nrm=np.array(N), uv=np.array(U), col=np.array(C))


def join(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    return bpy.context.view_layer.objects.active


# ---------------------------------------------------------------- paint
class Paint:
    """a node material that gives colour, roughness, metal and height; bake() wires the one that is needed"""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True
        self.t = self.m.node_tree; self.t.nodes.clear()
        self.out = self.n('OutputMaterial'); self.img = self.n('TexImage')
        self.rough = 0.8; self.metal = 0.0; self.col = (0.5, 0.5, 0.5, 1); self.height = None; self.depth = 0.01
        PAINTS[self.m.name] = self

    def n(self, kind, **kw):
        nd = self.t.nodes.new('ShaderNode' + kind)
        for k, v in kw.items():
            if hasattr(nd, k) and k not in nd.inputs: setattr(nd, k, v)
            else: self.put(nd.inputs[k], v)
        return nd

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, sock)
        else:
            try: sock.default_value = v
            except (TypeError, ValueError): sock.default_value = tuple(v)[:3] if hasattr(v, '__len__') else (v, v, v)

    def attr(self, name): return self.n('Attribute', attribute_name=name)
    def pos(self): return self.attr('gco').outputs['Vector']
    def val(self, name): return self.attr(name).outputs['Fac']

    def math(self, op, a, b=0.0, c=None, clamp=False):
        nd = self.n('Math', operation=op, use_clamp=clamp); self.put(nd.inputs[0], a); self.put(nd.inputs[1], b)
        if c is not None: self.put(nd.inputs[2], c)
        return nd.outputs[0]

    def ramp(self, x, lo, hi):
        nd = self.n('MapRange'); nd.interpolation_type = 'SMOOTHSTEP'
        self.put(nd.inputs['Value'], x); self.put(nd.inputs['From Min'], lo); self.put(nd.inputs['From Max'], hi)
        return nd.outputs[0]

    def noise(self, scale, stretch=(1, 1, 1), detail=4.0, warp=0.0, off=0.0):
        mp = self.n('Mapping'); self.put(mp.inputs['Vector'], self.pos()); mp.inputs['Scale'].default_value = stretch
        mp.inputs['Location'].default_value = (off, off, off)
        nd = self.n('TexNoise'); self.put(nd.inputs['Vector'], mp.outputs[0])
        nd.inputs['Scale'].default_value = scale; nd.inputs['Detail'].default_value = detail; nd.inputs['Distortion'].default_value = warp
        return nd.outputs[0]

    def mix(self, k, a, b, mode='MIX'):
        nd = self.n('Mix', data_type='RGBA', blend_type=mode)
        ins = [s for s in nd.inputs if s.type == 'RGBA']; self.put(nd.inputs[0], k); self.put(ins[0], a); self.put(ins[1], b)
        return [s for s in nd.outputs if s.type == 'RGBA'][0]

    def scale(self, col, k):
        """darker or lighter: multiply a colour by a number"""
        nd = self.n('VectorMath', operation='SCALE'); self.put(nd.inputs[0], col); self.put(nd.inputs['Scale'], k)
        return nd.outputs[0]

    def edges(self, r=0.012):
        """1 on worn outer edges"""
        b = self.n('Bevel', samples=4); b.inputs['Radius'].default_value = r
        g = self.n('NewGeometry')
        d = self.n('VectorMath', operation='DOT_PRODUCT'); self.put(d.inputs[0], b.outputs[0]); self.put(d.inputs[1], g.outputs['Normal'])
        e = self.math('SUBTRACT', 1.0, d.outputs['Value'])
        return self.math('MULTIPLY', self.ramp(e, 0.01, 0.16), self.hollow(-1), clamp=True)

    def hollow(self, sign=1, dist=0.05):
        """1 in recesses (sign 1), or 1 in the open (sign -1)"""
        a = self.n('AmbientOcclusion', samples=8); a.inputs['Distance'].default_value = dist
        return self.math('SUBTRACT', 1.0, a.outputs['AO']) if sign > 0 else a.outputs['AO']

    def up(self):
        g = self.n('NewGeometry'); s = self.n('SeparateXYZ'); self.put(s.inputs[0], g.outputs['Normal']); return s.outputs['Z']

    def height_z(self):
        g = self.n('NewGeometry'); s = self.n('SeparateXYZ'); self.put(s.inputs[0], g.outputs['Position']); return s.outputs['Z']

    def wire(self, what, aodist):
        t = self.t
        if what == 'nrm':
            b = self.n('BsdfDiffuse')
            if self.height is not None:
                bp = self.n('Bump'); self.put(bp.inputs['Height'], self.height); bp.inputs['Distance'].default_value = self.depth
                bp.inputs['Strength'].default_value = 1.0; t.links.new(bp.outputs[0], b.inputs['Normal'])
            t.links.new(b.outputs[0], self.out.inputs[0]); return
        e = self.n('Emission')
        if what == 'col': self.put(e.inputs['Color'], self.col)
        else:
            ao = self.n('AmbientOcclusion', samples=16); ao.inputs['Distance'].default_value = aodist
            c = self.n('CombineColor'); self.put(c.inputs[0], ao.outputs['AO']); self.put(c.inputs[1], self.rough); self.put(c.inputs[2], self.metal)
            t.links.new(c.outputs[0], e.inputs['Color'])
        t.links.new(e.outputs[0], self.out.inputs[0])


PAINTS = {}


def stone(name, base, dark, light, moss='#5d7038', moss2='#8f9a4a', lichen='#c9bf9a', bump=0.012, mossy=True, settled=False):
    mossy = mossy and not settled
    p = Paint(name); part = p.val('part')
    big = p.noise(0.9, detail=3, warp=0.6); mid = p.noise(5, detail=5); fine = p.noise(28, detail=5); speck = p.noise(70, detail=2, off=9)
    c = p.mix(p.ramp(big, 0.36, 0.64), lin(dark), lin(base))
    c = p.mix(p.math('MULTIPLY', p.ramp(mid, 0.5, 0.72), 0.65), c, lin(light))
    c = p.scale(c, p.math('MULTIPLY_ADD', part, 0.4, 0.8))
    c = p.mix(p.math('MULTIPLY', p.ramp(speck, 0.60, 0.68), 0.5), c, lin(dark))                    # grains of darker mineral
    c = p.mix(p.math('MULTIPLY', p.edges(), 0.55), c, lin(light))
    c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), 0.12, 0.6), 0.75), c, p.scale(lin(dark), 0.45))
    li = p.math('MULTIPLY', p.ramp(p.noise(3.1, detail=6, off=21), 0.62, 0.68), p.ramp(p.noise(16, off=4), 0.42, 0.56))
    c = p.mix(p.math('MULTIPLY', li, 0.6), c, lin(lichen))
    h = p.math('ADD', p.math('MULTIPLY', mid, 0.8), p.math('MULTIPLY', fine, 0.45))
    if mossy:
        m = p.val('moss')
        mc = p.mix(p.ramp(p.noise(7, off=3), 0.38, 0.62), lin(moss), lin(moss2)); mc = p.scale(mc, p.math('MULTIPLY_ADD', p.noise(60, detail=2), 1.1, 0.45))
        c = p.mix(p.ramp(m, 0.25, 0.6), c, mc)
        h = p.math('ADD', h, p.math('MULTIPLY', p.math('MULTIPLY', p.noise(55, detail=2), m), 1.6))
    if settled: c, h = settle(p, c, h)
    p.col, p.height, p.depth, p.rough = c, h, bump, p.math('MULTIPLY_ADD', fine, 0.3, 0.68)
    return p


def settle(p, c, h, moss='#5d7038', moss2='#8f9a4a'):
    """moss on the upper sides of pieces, in patches; setmoss() says how much each piece has"""
    m = p.math('MULTIPLY', p.ramp(p.math('ADD', p.math('MULTIPLY', p.up(), 0.24), p.noise(2.6, detail=6, off=17)), 0.74, 0.86), p.val('moss'))
    mc = p.scale(p.mix(p.ramp(p.noise(7, off=3), 0.38, 0.62), lin(moss), lin(moss2)), p.math('MULTIPLY_ADD', p.noise(60, detail=2), 1.1, 0.45))
    return p.mix(p.ramp(m, 0.2, 0.6), c, mc), p.math('ADD', h, p.math('MULTIPLY', p.math('MULTIPLY', p.noise(55, detail=2), m), 1.6))


def setmoss(o, v):
    o.data.attributes['moss'].data.foreach_set('value', np.full(len(o.data.vertices), float(v))); return o


def setslot(o, name):
    """pieces of one slot become their own node in the game: a part that moves, or a colour that can be repainted"""
    if name not in SLOTS: SLOTS.append(name)
    a = o.data.attributes.new('slot', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(len(o.data.vertices), float(SLOTS.index(name)))); return o


SLOTS = ['lod0']


def soot(p, c, centre, radius, k=0.8, col='#1b1716'):
    """burnt or dirty round a point"""
    g = p.n('NewGeometry'); d = p.n('VectorMath', operation='DISTANCE'); p.put(d.inputs[0], g.outputs['Position']); p.put(d.inputs[1], centre)
    m = p.math('SUBTRACT', 1.0, p.ramp(p.math('ADD', d.outputs['Value'], p.math('MULTIPLY', p.math('SUBTRACT', p.noise(2.0, detail=5, off=40), 0.5), radius)), radius * 0.45, radius))
    return p.mix(p.math('MULTIPLY', m, k), c, lin(col))


def cloth(name, base, base2=None, bump=0.004, stripes=0.0):
    """woven cloth: threads, faded folds, dirt at the seams"""
    p = Paint(name); big = p.noise(3, detail=4); th = p.noise(90, (1, 1, 0.12), 2); th2 = p.noise(90, (0.12, 1, 1), 2)
    c = p.mix(p.ramp(big, 0.35, 0.65), p.scale(lin(base), 0.78), p.scale(lin(base), 1.12))
    if base2:
        c = p.mix(p.ramp(p.math('SINE', p.math('MULTIPLY', p.n('SeparateXYZ', Vector=p.pos()).outputs['Z'], stripes)), 0.1, 0.25), c, lin(base2))
    c = p.scale(c, p.math('MULTIPLY_ADD', th, 0.5, 0.75)); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), 0.15, 0.7), 0.7), c, p.scale(lin(base), 0.3))
    p.col, p.height, p.depth, p.rough = c, p.math('ADD', p.math('MULTIPLY', th, 0.5), p.math('MULTIPLY', th2, 0.5)), bump, 0.92
    return p


def fur(name, base, dark, light, bump=0.008):
    """short brushed fur along Z"""
    p = Paint(name); f = p.noise(55, (1, 1, 0.10), 3, warp=0.4); big = p.noise(4, detail=4)
    c = p.mix(p.ramp(big, 0.35, 0.65), lin(dark), lin(base)); c = p.mix(p.math('MULTIPLY', p.ramp(f, 0.45, 0.7), 0.7), c, lin(light))
    c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), 0.15, 0.7), 0.7), c, p.scale(lin(dark), 0.5))
    p.col, p.height, p.depth, p.rough = c, f, bump, 0.9
    return p


def flat(name, col, rough=0.5, metal=0.0):
    p = Paint(name); p.col, p.rough, p.metal = lin(col), rough, metal; return p


def wood(name, base, dark, light, paint=None, worn=0.5, bump=0.006, mossy=False):
    """boards with grain along Z, knots, splits and weathered edges; paint: a hex colour that has partly worn off"""
    p = Paint(name); part = p.val('part')
    g1 = p.noise(9, (1, 1, 0.07), 5, warp=1.2); g2 = p.noise(38, (1, 1, 0.035), 3); big = p.noise(1.2, (1, 1, 0.5), 3)
    ring = p.math('PINGPONG', p.math('MULTIPLY', g1, 9.0), 1.0)
    split = p.math('MULTIPLY', p.ramp(p.noise(16, (1, 1, 0.045), 2, off=7), 0.665, 0.70), p.ramp(big, 0.42, 0.6))
    c = p.mix(p.math('MULTIPLY_ADD', ring, 0.55, 0.45), lin(dark), lin(base)); c = p.mix(p.math('MULTIPLY', p.ramp(g2, 0.45, 0.7), 0.6), c, lin(light))
    c = p.scale(c, p.math('MULTIPLY_ADD', part, 0.55, 0.72)); c = p.scale(c, p.math('MULTIPLY_ADD', big, 0.8, 0.6))
    h = p.math('ADD', p.math('MULTIPLY', ring, 0.35), p.math('MULTIPLY', g2, 0.5)); e = p.edges(0.014)
    if paint:
        wear = p.math('ADD', p.math('ADD', p.math('MULTIPLY', e, 1.1), p.math('MULTIPLY', g2, 0.7)), p.math('MULTIPLY', p.noise(4, (1, 1, 0.35), 5, off=5), 0.9))
        k = p.math('SUBTRACT', 1.0, p.ramp(wear, 1.06 - worn * 0.36, 1.12 - worn * 0.36))
        pc = p.scale(p.mix(p.ramp(p.noise(2.2, off=30), 0.35, 0.65), lin(paint), p.scale(lin(paint), 1.35)), p.math('MULTIPLY_ADD', part, 0.35, 0.8))
        c = p.mix(k, c, pc); h = p.math('ADD', h, p.math('MULTIPLY', k, 0.5))
    else:
        c = p.mix(p.math('MULTIPLY', e, 0.5), c, lin(light))
    c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), 0.1, 0.55), 0.8), c, p.scale(lin(dark), 0.35))
    c = p.mix(p.math('MULTIPLY', split, 0.9), c, p.scale(lin(dark), 0.2)); h = p.math('SUBTRACT', h, p.math('MULTIPLY', split, 1.6))
    if mossy: c, h = settle(p, c, h)
    p.col, p.height, p.depth, p.rough = c, h, bump, 0.78
    return p


def bark(name, base='#75675a', dark='#2b231d', light='#9c8f7f', scale=4.2, bump=0.05, moss='#5b6a33', moss2='#878f48', green=0.8, low=None):
    """old bark: long plates parted by dark fissures that split and meet; moss on what faces up (and near the foot, below low metres)"""
    p = Paint(name); a = p.noise(scale, (1, 1, 0.16), 5, warp=0.5); b = p.noise(scale * 2.3, (1, 1, 0.2), 4, off=11, warp=0.4); fine = p.noise(scale * 9, (1, 1, 0.3), 3); big = p.noise(0.6, detail=3)
    r1 = p.ramp(p.math('ABSOLUTE', p.math('SUBTRACT', a, 0.5)), 0.0, 0.075); r2 = p.ramp(p.math('ABSOLUTE', p.math('SUBTRACT', b, 0.5)), 0.0, 0.05); h = p.math('MULTIPLY', r1, p.math('MULTIPLY_ADD', r2, 0.35, 0.65))
    c = p.mix(p.ramp(big, 0.35, 0.65), p.scale(lin(base), 0.8), p.scale(lin(base), 1.15)); c = p.mix(p.math('MULTIPLY', p.ramp(fine, 0.45, 0.7), 0.55), c, lin(light))
    c = p.mix(p.math('MULTIPLY', p.math('SUBTRACT', 1.0, h), 0.85), c, lin(dark)); h = p.math('ADD', h, p.math('MULTIPLY', fine, 0.25))
    m = p.math('ADD', p.math('MULTIPLY', p.up(), 0.34), p.noise(1.1, detail=6, off=17))
    if low: m = p.math('ADD', m, p.math('MULTIPLY', p.math('SUBTRACT', 1.0, p.ramp(p.height_z(), 0.0, low)), 0.10))
    m = p.math('MULTIPLY', p.ramp(m, 0.64, 0.78), green); mc = p.scale(p.mix(p.ramp(p.noise(4, off=3), 0.38, 0.62), lin(moss), lin(moss2)), p.math('MULTIPLY_ADD', p.noise(45, detail=3), 1.2, 0.4))
    p.col, p.height, p.depth, p.rough = p.mix(m, c, mc), h, bump, 0.9
    return p


def iron(name, base='#3b3836', light='#8a8078', rust='#7a4326', bump=0.004, rusty=0.5, metal=0.7):
    """beaten metal: hammer marks, bright worn edges, rust and dirt in the corners"""
    p = Paint(name)
    v = p.n('TexVoronoi', feature='SMOOTH_F1'); p.put(v.inputs['Vector'], p.pos()); v.inputs['Scale'].default_value = 26
    big = p.noise(6, detail=5); e = p.edges(0.008)
    c = p.scale(p.mix(p.ramp(big, 0.35, 0.65), p.scale(lin(base), 0.7), lin(base)), p.math('MULTIPLY_ADD', v.outputs['Distance'], 1.0, 0.7))
    r = p.ramp(p.math('ADD', p.noise(9, detail=6, off=12), p.math('MULTIPLY', p.hollow(), 0.35)), 0.72 - rusty * 0.22, 0.82 - rusty * 0.2)
    c = p.mix(p.math('MULTIPLY', r, 0.85), c, p.scale(lin(rust), p.math('MULTIPLY_ADD', p.noise(40), 1.0, 0.5)))
    c = p.mix(p.math('MULTIPLY', e, 0.8), c, lin(light))
    p.col, p.height, p.depth = c, p.math('ADD', p.math('MULTIPLY', v.outputs['Distance'], 0.9), p.math('MULTIPLY', p.noise(45), 0.3)), bump
    p.rough = p.math('MULTIPLY_ADD', r, 0.4, 0.42); p.metal = p.math('MULTIPLY', p.math('SUBTRACT', 1.0, r), metal)
    return p


# ---------------------------------------------------------------- finishing
def low_from(high, tris, name):
    """a light copy of a dense mesh"""
    o = high.copy(); o.data = high.data.copy(); o.name = name; bpy.context.collection.objects.link(o)
    return reduce(o, tris)


def tri_count(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


def reduce(o, tris):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    k = tris / max(1, tri_count(o))
    if k < 1:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = k; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    return o


def unwrap(o, angle=60, margin=0.004, weight=None):
    """weight(centre of an island) gives places seen from close by a bigger share of the image"""
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=0.0, correct_aspect=True)
    if weight or 'dense' in o.data.attributes:
        from bpy_extras.bmesh_utils import bmesh_linked_uv_islands
        bm = bmesh.from_edit_mesh(o.data); uv = bm.loops.layers.uv.verify(); dn = bm.verts.layers.float.get('dense')          # letters ask for more pixels
        for isl in bmesh_linked_uv_islands(bm, uv):
            k = weight(sum((f.calc_center_median() for f in isl), Vector((0, 0, 0))) / len(isl)) if weight else 1.0; k *= max(1.0, isl[0].verts[0][dn]) if dn else 1.0; c = isl[0].loops[0][uv].uv.copy()
            for f in isl:
                for l in f.loops: l[uv].uv = c + (l[uv].uv - c) * k
        bmesh.update_edit_mesh(o.data); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=margin)
    bpy.ops.object.mode_set(mode='OBJECT')


def bake(o, setname, size, high=None, aodist=0.6, reach=0.12):
    """bake colour, normal and occlusion/roughness/metal of o (or of the dense mesh `high` onto o)"""
    folder = os.path.join(ROOT, 'art', 'textures', setname); os.makedirs(folder, exist_ok=True)
    size = size // 2 if FAST else size
    sc = bpy.context.scene; used = [m.name for m in (high or o).data.materials]
    if high:
        t = bpy.data.materials.new('target'); t.use_nodes = True; o.data.materials.clear(); o.data.materials.append(t)
        timg = t.node_tree.nodes.new('ShaderNodeTexImage'); t.node_tree.nodes.active = timg
    for what, samples in (('col', 6), ('orm', 8), ('nrm', 4)):
        im = bpy.data.images.new(f'{setname}_{what}', size, size); im.colorspace_settings.name = 'sRGB' if what == 'col' else 'Non-Color'
        for nm in used:
            p = PAINTS[nm]; p.wire(what, aodist); p.img.image = im; p.t.nodes.active = p.img
        if high: timg.image = im
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        if high: high.select_set(True)
        bpy.context.view_layer.objects.active = o; sc.cycles.samples = max(2, samples // 3) if FAST else samples
        kw = dict(use_selected_to_active=bool(high), cage_extrusion=reach, max_ray_distance=0.0, margin=12)
        if what == 'nrm': bpy.ops.object.bake(type='NORMAL', normal_space='OBJECT', **kw)
        else: bpy.ops.object.bake(type='EMIT', **kw)
        im.filepath_raw = os.path.join(folder, f'{setname}_{what}.png'); im.file_format = 'PNG'; im.save()
        print('baked', setname, what)


def export(name, parts, setname, **extra):
    """parts: {'lod0': obj, 'lod1': obj, 'glow': obj ...}. Written as plain arrays; game/tools/build_art.py makes the .bam"""
    folder = os.path.join(ROOT, 'art', '_out'); os.makedirs(folder, exist_ok=True); data = {'set': np.array(setname), 'script': np.array(os.path.splitext(os.path.basename(sys.argv[sys.argv.index('--python') + 1]))[0]), **{'x_' + k: np.array(v) for k, v in extra.items()}}
    for key, o in parts.items():
        if isinstance(o, dict):
            for k, v in o.items(): data[f'{key}_{k}'] = v
            print('part', name, key, len(o['pos']) // 3, 'triangles'); continue
        me = o.data; me.calc_loop_triangles()
        L = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('loops', L)
        vi = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', vi)
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        nr = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)
        uv = np.zeros(len(me.loops) * 2)
        if me.uv_layers.active: me.uv_layers.active.data.foreach_get('uv', uv)
        pos, nrm, uv = co[vi][L], nr[L], uv.reshape(-1, 2)[L]; sl = me.attributes.get('slot')
        if sl is not None and len(SLOTS) > 1:
            v = np.empty(len(me.vertices)); sl.data.foreach_get('value', v); which = np.round(v[vi][L][::3]).astype(int)
            for i, nm in enumerate(SLOTS):
                k = np.repeat(which == i, 3)
                if k.any():
                    piv = np.array(extra.get('pivot_' + nm, (0, 0, 0))); data[nm + '_pos'] = pos[k] - piv; data[nm + '_nrm'] = nrm[k]; data[nm + '_uv'] = uv[k]
        else:
            data[key + '_pos'] = pos; data[key + '_nrm'] = nrm; data[key + '_uv'] = uv
        print('part', name, key, len(L) // 3, 'triangles')
    np.savez(os.path.join(folder, name + '.npz'), **data)


def review(o, name, setname, extra=(), dist=1.0, views=('front', 'side', 'back', 'grey'), wide=1):
    """neutral pictures for a first look: textured, and the bare grey shape for the primitive test"""
    folder = os.path.join(ROOT, 'art', 'renders'); sc = bpy.context.scene
    tex = os.path.join(ROOT, 'art', 'textures', setname, setname)
    m = bpy.data.materials.new('review'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    def im(k, cs):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{tex}_{k}.png', check_existing=False); t.image.colorspace_settings.name = cs; return t.outputs[0]
    nt.links.new(im('col', 'sRGB'), bs.inputs['Base Color']); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im('orm', 'Non-Color'), s.inputs[0])
    nt.links.new(s.outputs[1], bs.inputs['Roughness']); nt.links.new(s.outputs[2], bs.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.space = 'OBJECT'; nt.links.new(im('nrm', 'Non-Color'), nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
    grey = bpy.data.materials.new('grey'); grey.use_nodes = True; grey.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .42, .42, 1)
    for x in bpy.data.objects: x.hide_render = x is not o and x not in extra
    sc.world.use_nodes = True; bg = sc.world.node_tree.nodes.get('Background') or sc.world.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = (.36, .45, .62, 1); bg.inputs[1].default_value = 0.55
    wo = sc.world.node_tree.nodes.get('World Output') or sc.world.node_tree.nodes.new('ShaderNodeOutputWorld'); sc.world.node_tree.links.new(bg.outputs[0], wo.inputs[0])
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4; l.color = (1, .87, .68); l.angle = 0.03; lo = bpy.data.objects.new('sun', l); sc.collection.objects.link(lo); lo.rotation_euler = (.85, .1, -.7)
    bb = np.array([c[:] for c in o.bound_box]); c = Vector((bb.min(0) + bb.max(0)) / 2); r = float(np.linalg.norm(bb.max(0) - bb.min(0))) * dist
    cam = bpy.data.cameras.new('c'); cam.lens = 60; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    sc.render.resolution_x = 640 * wide; sc.render.resolution_y = 640; sc.cycles.samples = 24; sc.view_settings.view_transform = 'Standard'
    shots = [('front', -90, 12, m), ('side', -35, 18, m), ('back', 110, 14, m), ('grey', -55, 14, grey)]
    for key, az, el, mat in shots:
        if key not in views: continue
        a, e = math.radians(az), math.radians(el); co.location = c + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * r * 1.75
        co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler(); o.data.materials.clear(); o.data.materials.append(mat)
        o.data.polygons.foreach_set('material_index', np.zeros(len(o.data.polygons), np.int32))
        sc.render.filepath = os.path.join(folder, f'{name}_{key}.png'); bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- shared village pieces (stage R2)
def leather(name, col, gold='#c9a04e', bands=0.0):
    """book covers and straps: soft grain, pale rubbed corners, dirt in the joints"""
    p = Paint(name); g = p.noise(30, detail=3); big = p.noise(3, detail=4)
    c = p.scale(p.mix(p.ramp(big, 0.35, 0.65), p.scale(lin(col), 0.72), p.scale(lin(col), 1.15)), p.math('MULTIPLY_ADD', p.val('part'), 0.5, 0.75))
    c = p.mix(p.math('MULTIPLY', p.edges(0.01), 0.55), c, lin('#c2a988'))
    if bands:                                                         # gilt lines across the spine
        z = p.n('SeparateXYZ', Vector=p.pos()).outputs['Z']; c = p.mix(p.ramp(p.math('SINE', p.math('MULTIPLY', z, bands)), 0.93, 0.97), c, lin(gold))
    c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), 0.15, 0.7), 0.7), c, p.scale(lin(col), 0.2))
    p.col, p.height, p.depth, p.rough = c, g, 0.002, 0.62; return p


def paper(name='paper', col='#e2d3ae'):
    """page blocks, tags and labels"""
    p = Paint(name); l = p.noise(60, (1, 0.05, 0.05), 2); c = p.scale(p.mix(p.ramp(p.noise(4), 0.35, 0.7), lin(col), p.scale(lin(col), 0.78)), p.math('MULTIPLY_ADD', l, 0.5, 0.72))
    p.col, p.height, p.depth, p.rough = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), 0.2, 0.8), 0.6), c, lin('#6b5738')), l, 0.001, 0.95; return p


def shingles(mat, M, width, length, seed=0, rows=6, wmin=0.16, wmax=0.3, sag=0.0, thick=0.026):
    """split shakes on one slope: X runs along the eaves, Z up the slope, -Y is outside; every one a little different"""
    R = random.Random(seed); out = []; step = length / rows
    for i in range(rows + 1):
        x = -width / 2 - R.uniform(0, 0.08)
        while x < width / 2:
            w = R.uniform(wmin, wmax); xm = x + w / 2; L = step * R.uniform(1.45, 1.75); z = i * step + L / 2 - 0.04 + R.uniform(-0.035, 0.03); L = min(L, max(0.12, (length + 0.05 - (z - L / 2)))); x += w + 0.008
            if R.random() < 0.025 or z - L / 2 > length - 0.06: continue
            dip = sag * (1 - (2 * xm / width) ** 2)
            out.append(setmoss(slab((w, thick, L), mat, M @ at(xm, dip - 0.012 - thick, z, rx=2.6 + R.uniform(-1, 1.5), ry=R.uniform(-2, 2)), seed=seed * 100 + len(out), cuts=(0, 0, 1), edge=0.006, rough=0.003, chips=0.02, segs=1), R.uniform(0.2, 1)))
    return out


def lantern(M, tin, fe, k=1.0):
    """the dented tin lantern of the path lamps, hung from the origin; returns its pieces and its glass"""
    M = M @ Matrix.Scale(k, 4) @ at(0, 0, -0.5); P = []
    P.append(lathe([(0.135, 0.0), (0.142, 0.012), (0.138, 0.03), (0.112, 0.042), (0.105, 0.05)], tin, M, sides=12, rough=0.004, seed=1))
    P.append(lathe([(0.178, 0.262), (0.182, 0.274), (0.125, 0.315), (0.08, 0.345), (0.062, 0.35), (0.06, 0.374), (0.078, 0.378), (0.05, 0.402), (0.012, 0.415)], tin, M, sides=12, rough=0.007, seed=2))
    P.append(tube([(math.cos(a) * .05, 0, 0.45 + math.sin(a) * .05) for a in [j / 12 * math.tau for j in range(13)]], 0.008, fe, M, sides=5))
    for j in range(4):
        a = j / 4 * math.tau + .785; P.append(tube([(math.cos(a) * .118, math.sin(a) * .118, .035), (math.cos(a) * .123, math.sin(a) * .123, .15), (math.cos(a) * .118, math.sin(a) * .118, .28)], 0.008, tin, M, sides=5))
    return P, lathe([(0.095, 0.045), (0.108, 0.1), (0.110, 0.18), (0.098, 0.265)], bpy.data.materials.new('glass'), M, sides=12)


def words(text, size, mat, M, depth=0.012, seed=0, font='Comfortaa-Bold.ttf'):
    """letters cut from thin wood; centred, reading from -Y"""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = size; cu.extrude = depth; cu.bevel_depth = size * 0.012; cu.bevel_resolution = 0; cu.resolution_u = 2
    cu.font = bpy.data.fonts.load(os.path.join(ROOT, 'game', 'assets', 'fonts', font), check_existing=True); cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    for v in bm.verts: v.co += noise.noise_vector(v.co * 5 + Vector((seed, 0, 0))) * size * 0.02
    bm.transform(at(rx=90)); o = finish(bm, mat, M, seed, smooth=False, grain='x'); a = o.data.attributes.new('dense', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(len(o.data.vertices), 3.2)); return o


def family(made, setname, size, aodist=0.6, lods=(0.35, 0.1), high=None, reach=0.06, weight=None, reviews=True, gap=20):
    """several models that share one set of images. made: (name, object, extra parts, tags); they are baked side by side so none shades another.
    high: matching dense meshes to bake from"""
    SLOTS[:] = ['lod0']
    for i, (nm, o, parts, tags) in enumerate(made):
        setslot(o, 'm%d' % i); o.data.transform(Matrix.Translation((i * gap, 0, 0)))
        if high: high[i].data.transform(Matrix.Translation((i * gap, 0, 0)))
    if high: high = join(high)
    allo = join([m[1] for m in made]); unwrap(allo, 66, 0.003, weight); bake(allo, setname, size, high, aodist=aodist, reach=reach)
    a = np.empty(len(allo.data.vertices)); allo.data.attributes['slot'].data.foreach_get('value', a); keep = []
    for i, (nm, _, parts, tags) in enumerate(made):
        q = allo.copy(); q.data = allo.data.copy(); bpy.context.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if round(a[v.index]) != i + 1], context='VERTS')
        bm.to_mesh(q.data); bm.free(); q.data.transform(Matrix.Translation((-i * gap, 0, 0))); q.data.attributes.remove(q.data.attributes['slot']); n = tri_count(q)
        export(nm, dict(lod0=q, lod1=low_from(q, int(n * lods[0]), nm + '1'), lod2=low_from(q, int(n * lods[1]), nm + '2'), **parts), setname, **tags); keep.append((nm, q, parts))
    allo.hide_render = True
    if reviews:
        for nm, q, parts in keep: review(q, nm, setname, extra=[v for v in parts.values() if not isinstance(v, dict)], dist=0.75, views=('front', 'side', 'grey'))


def split(o, names):
    """after a joint bake: one object for each slot name, 'lod0' first"""
    a = np.empty(len(o.data.vertices)); o.data.attributes['slot'].data.foreach_get('value', a); out = []
    for nm in names:
        q = o.copy(); q.data = o.data.copy(); q.name = nm; bpy.context.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if round(a[v.index]) != SLOTS.index(nm)], context='VERTS'); bm.to_mesh(q.data); bm.free(); q.data.attributes.remove(q.data.attributes['slot']); out.append(q)
    return out


def onring(o, r, am, C):
    """bend a piece built with x = outward, z = along the ring onto a circle of radius r in the XZ plane round C"""
    for v in o.data.vertices:
        a = am + v.co.z / r; d = r + v.co.x; v.co = (C[0] + math.cos(a) * d, C[1] + v.co.y, C[2] + math.sin(a) * d)
    o.data.update(); return o


def picture_sheet(name, size=1024):
    """photograph the flat pictures in x, y -2..2 onto a see-through sheet, and let their colour run on under the see-through part"""
    sc = bpy.context.scene; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 4; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); co.location = (0, 0, 10); sc.camera = co
    sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = size; sc.cycles.samples = 16; sc.view_settings.view_transform = 'Standard'
    f = os.path.join(ROOT, 'art', 'textures', name); os.makedirs(f, exist_ok=True); f = os.path.join(f, name + '_col.png'); sc.render.filepath = f; sc.render.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f, check_existing=False); px = np.array(im.pixels[:]).reshape(size, size, 4); rgb = px[..., :3].copy(); w = (px[..., 3:4] > 0.6).astype(float); acc = rgb * w; ww = w.copy()
    for i in range(7):
        k = 2 ** i; acc = sum(np.roll(np.roll(acc, a, 0), b, 1) for a in (-k, 0, k) for b in (-k, 0, k)) / 9; ww = sum(np.roll(np.roll(ww, a, 0), b, 1) for a in (-k, 0, k) for b in (-k, 0, k)) / 9
        rgb = np.where((w < .5) & (ww > 1e-5), acc / np.maximum(ww, 1e-6), rgb); w = np.maximum(w, (ww > 1e-5).astype(float))
    px[..., :3] = rgb; im.pixels = px.astype('f').ravel(); im.filepath_raw = f; im.file_format = 'PNG'; im.save()
    export(name, {'lod0': leafcards([((0, 0, 0), (0, -1, 0), (0, 0, 1), 1, 0, (0, -1, 0), (1, 1, 1))])}, name)


def thicken(bm, t):
    """give an open sheet of faces a thickness, with every face looking outward (guessing the outside of something this thin is not safe, so the volume decides)"""
    bm.normal_update(); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=t); bm.normal_update()
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.normal_update()


def wet(materials=None):
    """turn paints (made for baking) into ordinary materials, to look at a piece or take its picture without baking it"""
    for m in list(materials if materials is not None else bpy.data.materials):
        q = PAINTS.get(m.name) if m else None
        if not q: continue
        b = q.n('BsdfPrincipled'); q.put(b.inputs['Base Color'], q.col); q.put(b.inputs['Roughness'], q.rough); q.put(b.inputs['Metallic'], q.metal)
        if q.height is not None: bp = q.n('Bump'); q.put(bp.inputs['Height'], q.height); bp.inputs['Distance'].default_value = q.depth; q.t.links.new(bp.outputs[0], b.inputs['Normal'])
        q.t.links.new(b.outputs[0], q.out.inputs[0])
