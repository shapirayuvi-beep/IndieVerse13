"""Sculpting big stone forms (stage R4): a form is a function that tells how far each point is from its surface (negative inside). skin() turns it into a dense
mesh, chisel() cuts letters into it, and ground() is the curve of the planet the thing stands on. The frame is the one of game/cozy/signature.py."""
from studio import *
import openvdb
from mathutils.bvhtree import BVHTree

SINK = 0.25                                       # the game puts the origin this far under the ground


def ground(x, y, R):
    return SINK - (x * x + y * y) / (2 * R)


# ---------------------------------------------------------------- noise on many points at once
_P = np.random.default_rng(5).permutation(256); _P = np.concatenate([_P, _P, _P]); _G = np.random.default_rng(6).normal(size=(256, 3)); _G /= np.linalg.norm(_G, axis=1)[:, None]


def grad_noise(P):
    i = np.floor(P).astype(np.int64); f = P - i; i &= 255; u = f * f * f * (f * (f * 6 - 15) + 10); out = np.zeros(len(P))
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                g = _G[_P[_P[_P[i[:, 0] + a] + i[:, 1] + b] + i[:, 2] + c]]; d = f - (a, b, c)
                out += (g * d).sum(1) * (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2])
    return out * 1.6


def fb(P, s, octaves=4, off=0.0, stretch=(1, 1, 1)):
    """layered noise, about -1 to 1; s is how many lumps a metre holds"""
    Q = np.asarray(P, float) * s * np.asarray(stretch, float) + off * 7.31 + 90.0; out = np.zeros(len(Q)); k = 1.0
    for o in range(octaves):
        out += grad_noise(Q) * k; Q = Q * 2.03 + 11.7; k *= 0.5
    return out


def cells(P, s, off=0.0):
    """distance to the nearest and to the second nearest of scattered points: broken plates and columns; also a number for each cell"""
    Q = P * s + off; i = np.floor(Q).astype(np.int64); d1 = np.full(len(Q), 9.0); d2 = d1.copy(); who = np.zeros(len(Q), int)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                q = i + (a, b, c); h = _P[_P[_P[q[:, 0] & 255] + (q[:, 1] & 255)] + (q[:, 2] & 255)]; d = np.linalg.norm(q + 0.5 + _G[h] * 0.45 - Q, axis=1); n = d < d1
                d2 = np.where(n, d1, np.minimum(d2, d)); d1 = np.where(n, d, d1); who = np.where(n, h, who)
    return d1 / s, d2 / s, who / 255.0


# ---------------------------------------------------------------- forms
def ell(P, c, r):
    q = (P - c) / r; k0 = np.linalg.norm(q, axis=1); k1 = np.linalg.norm(q / r, axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def box(P, c, half, rnd=0.0):
    q = np.abs(P - c) - (np.asarray(half, float) - rnd); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - rnd


def rod(P, a, b, r, r2=None):
    a, b = np.asarray(a, float), np.asarray(b, float); h = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(P - a - h[:, None] * (b - a), axis=1) - (r if r2 is None else r + (r2 - r) * h)


def add(a, b, k=0.3):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def cut(a, b, k=0.1): return -add(-a, b, k)


def plane(P, n, h):
    n = np.asarray(n, float); return P @ (n / np.linalg.norm(n)) - h


def skin(f, lo, hi, step, coarse=0.5):
    """the surface f = 0 as (points, triangles or quads); only the cells near the surface are worked out finely"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); m = int(round(coarse / step)); step = coarse / m; nc = np.ceil((hi - lo) / coarse).astype(int) + 1
    G = np.stack(np.meshgrid(*[np.arange(n) for n in nc], indexing='ij'), -1); C = f(G.reshape(-1, 3) * coarse + lo).reshape(nc); S = np.repeat(np.repeat(np.repeat(C, m, 0), m, 1), m, 2).astype(np.float32)
    near = np.argwhere(np.abs(C) < coarse * 2.2); g = np.stack(np.meshgrid(*[np.arange(m)] * 3, indexing='ij'), -1).reshape(-1, 3)
    for k in range(0, len(near), 3000):
        q = (near[k:k + 3000, None, :] * m + g[None]).reshape(-1, 3); S[tuple(q.T)] = f(q * step + lo)
    v = openvdb.FloatGrid(9.0); v.copyFromArray(S); p, t, q = v.convertToPolygons(0.0, 0.0); return p * step + lo, t, q


def smoothed(V, E, val, n=2):
    c = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)
    for _ in range(n): val = 0.5 * val + 0.5 * (np.bincount(E[:, 0], val[E[:, 1]], len(V)) + np.bincount(E[:, 1], val[E[:, 0]], len(V))) / c
    return val


class Clay:
    """a dense mesh whose points can be pushed about; attributes given to done() reach the paint through Paint.val(name)"""

    def __init__(self, f, lo, hi, step):
        self.V, self.T, self.Q = skin(f, lo, hi, step); print('clay', len(self.V), 'points'); self.a = {}; self.me = bpy.data.meshes.new('clay')
        nt, nq = len(self.T), len(self.Q); me = self.me; me.vertices.add(len(self.V)); L = np.concatenate([self.T.ravel(), self.Q.ravel()]).astype(np.int32); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L)
        me.polygons.add(nt + nq); me.polygons.foreach_set('loop_start', np.concatenate([np.arange(nt) * 3, nt * 3 + np.arange(nq) * 4]).astype(np.int32)); self.upd(); me.update(calc_edges=True); self.upd()
        E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); self.E = E.reshape(-1, 2)

    def upd(self): self.me.vertices.foreach_set('co', self.V.astype(np.float32).ravel()); self.me.update()

    def nrm(self):
        self.upd(); n = np.empty(len(self.V) * 3, np.float32); self.me.vertex_normals.foreach_get('vector', n); return n.reshape(-1, 3).astype(float)

    def push(self, amount, N=None): self.V = self.V + (self.nrm() if N is None else N) * np.asarray(amount)[:, None]

    def soften(self, val, n=2): return smoothed(self.V, self.E, val, n)

    def chip(self, size, strength=1.0, most=.2, seed=0, flat=(1, 1, 1), smooth=6):
        """break the surface into flat faces about `size` metres wide, as split stone has them; strength may differ from point to point"""
        from mathutils.kdtree import KDTree
        N = self.nrm(); M = np.stack([self.soften(N[:, k], smooth) for k in range(3)], 1); M /= np.maximum(np.linalg.norm(M, axis=1), 1e-9)[:, None]; W = self.V * flat + np.stack([fb(self.V, .7 / size, 2, seed + k) for k in range(3)], 1) * size * .22
        r = np.random.default_rng(seed); pick = []; free = KDTree(len(W)); [free.insert(w, i) for i, w in enumerate(W.tolist())]; free.balance(); used = np.zeros(len(W), bool)
        for i in r.permutation(len(W)):
            if not used[i]:
                pick.append(i); used[[q[1] for q in free.find_range(W[i].tolist(), size * r.uniform(.5, .95))]] = True
        kd = KDTree(len(pick)); [kd.insert(W[i].tolist(), j) for j, i in enumerate(pick)]; kd.balance(); near = np.array([[q[1] for q in kd.find_n(w, 4)] for w in W.tolist()]); pick = np.array(pick)
        lean = M[pick] + r.normal(size=(len(pick), 3)) * .07; lean /= np.linalg.norm(lean, axis=1)[:, None]; d = np.full(len(W), 9.0)
        for k in range(near.shape[1]):                          # the face that cuts deepest wins, so neighbours meet in one sharp edge
            j = near[:, k]; q = ((self.V[pick[j]] - self.V) * lean[j]).sum(1) / np.maximum((M * lean[j]).sum(1), .5); d = np.where((M * lean[j]).sum(1) > .55, np.minimum(d, q), d)
        d = np.where(d > 8, 0, d); self.push(self.soften(np.clip(d, -most, most * .5), 1) * strength, M); return near[:, 0]

    def shade(self, n=30):
        """how far each point lies in a hollow: negative on ridges"""
        c = np.maximum(np.bincount(self.E.ravel(), minlength=len(self.V)), 1); S = self.V.copy()
        for _ in range(n): S = 0.5 * S + 0.5 * np.stack([np.bincount(self.E[:, 0], S[self.E[:, 1], k], len(S)) + np.bincount(self.E[:, 1], S[self.E[:, 0], k], len(S)) for k in range(3)], 1) / c[:, None]
        return ((S - self.V) * self.nrm()).sum(1)

    def done(self, mat, seed=0, **attrs):
        self.upd(); me = self.me; me.shade_smooth(); o = bpy.data.objects.new('clay', me); bpy.context.collection.objects.link(o); n = len(self.V)
        a = me.attributes.new('gco', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (self.V + seed * 3.7).astype(np.float32).ravel())
        for k, v in {'part': np.full(n, 0.5), 'moss': np.zeros(n), 'ink': np.zeros(n), 'deep': np.zeros(n), **self.a, **attrs}.items():
            a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32))
        me.materials.append(mat); return o


def letters(V, rows, M=None, font='Comfortaa-Bold.ttf', bold=0.0):
    """1 where a point, seen along Y, lies inside the text. rows: (text, size, x, z); M: the frame the text stands in"""
    P = np.asarray(V) if M is None else (np.asarray(V) - np.array(M.translation)) @ np.array(M.to_3x3()); out = np.zeros(len(P))
    for text, size, x, z in rows:
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = size; cu.offset = bold; cu.font = bpy.data.fonts.load(os.path.join(ROOT, 'game', 'assets', 'fonts', font), check_existing=True); cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 6
        o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
        co = [v.co.copy() for v in me.vertices]; bv = BVHTree.FromPolygons(co, [p.vertices[:] for p in me.polygons]); w = max(abs(c.x) for c in co) + .1; h = max(abs(c.y) for c in co) + .1
        for i in np.flatnonzero((np.abs(P[:, 0] - x) < w) & (np.abs(P[:, 2] - z) < h)):
            if bv.ray_cast(Vector((P[i, 0] - x, P[i, 2] - z, 1)), Vector((0, 0, -1)))[0]: out[i] = 1.0
    return out


def rock(name, base, dark, light, moss='#55653a', moss2='#7f8a4a', ink=None, bump=0.03, scale=1.0, bands=None, lichen='#b9b79e', wet=None):
    """paint for sculpted rock: moss, ink (cut letters) and deep (hollows) come from the sculpture; bands: (colour, how many a metre) for layers in the stone"""
    p = Paint(name); big = p.noise(0.32 * scale, detail=5, warp=.5); mid = p.noise(1.9 * scale, detail=6, off=3); fine = p.noise(11 * scale, detail=5, off=5); speck = p.noise(34 * scale, detail=2, off=9)
    c = p.mix(p.ramp(big, .34, .66), lin(dark), lin(base)); c = p.mix(p.math('MULTIPLY', p.ramp(mid, .48, .74), .6), c, lin(light))
    if bands:
        col, k = bands; z = p.n('SeparateXYZ', Vector=p.pos()).outputs['Z']; w = p.math('ADD', p.math('MULTIPLY', z, k), p.math('MULTIPLY', big, 2.4)); b = p.math('PINGPONG', w, 1.0)
        c = p.mix(p.math('MULTIPLY', p.ramp(b, .35, .75), .55), c, lin(col)); b2 = p.math('PINGPONG', p.math('MULTIPLY', w, 3.7), 1.0); c = p.scale(c, p.math('MULTIPLY_ADD', p.ramp(b2, .2, .8), .22, .86))
    c = p.scale(c, p.math('MULTIPLY_ADD', fine, .7, .65)); c = p.mix(p.math('MULTIPLY', p.ramp(speck, .58, .68), .35), c, lin(dark))
    d = p.val('deep'); c = p.mix(p.math('MULTIPLY', p.ramp(d, .02, .5), .82), c, p.scale(lin(dark), .4)); c = p.mix(p.math('MULTIPLY', p.ramp(p.math('MULTIPLY', d, -1.0), .02, .35), .5), c, lin(light))
    li = p.math('MULTIPLY', p.ramp(p.noise(1.3 * scale, detail=6, off=21), .60, .68), p.ramp(p.noise(7 * scale, off=4), .44, .56)); c = p.mix(p.math('MULTIPLY', li, .5), c, lin(lichen))
    m = p.ramp(p.math('ADD', p.val('moss'), p.math('MULTIPLY', p.math('SUBTRACT', p.noise(3.2, detail=6, off=17), .5), .9)), .42, .62)
    mc = p.scale(p.mix(p.ramp(p.noise(1.6, off=3), .38, .62), lin(moss), lin(moss2)), p.math('MULTIPLY_ADD', p.noise(24, detail=3), 1.3, .35)); c = p.mix(m, c, mc)
    h = p.math('ADD', p.math('ADD', p.math('MULTIPLY', mid, .5), p.math('MULTIPLY', fine, .5)), p.math('MULTIPLY', p.math('MULTIPLY', p.noise(24, detail=2), m), .9))
    if ink: c = p.mix(p.math('MULTIPLY', p.ramp(p.val('ink'), .35, .65), .92), c, p.scale(lin(ink), p.math('MULTIPLY_ADD', fine, .8, .6)))
    p.col, p.height, p.depth, p.rough = c, h, bump, p.math('MULTIPLY_ADD', fine, .25, .7); return p


def look(o, name, views):
    """a quick picture of the dense sculpture itself, before any baking (set ART_LOOK=front,side); a view may end with + for a closer look"""
    sc = bpy.context.scene; sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.use_nodes = True; nt = sc.world.node_tree; bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); wo = nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], wo.inputs[0])
    bg.inputs[0].default_value = (.36, .45, .62, 1); bg.inputs[1].default_value = .55; l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4; l.color = (1, .87, .68); l.angle = .03; lo = bpy.data.objects.new('sun', l); sc.collection.objects.link(lo); lo.rotation_euler = (.85, .1, -.7)
    for x in bpy.data.objects: x.hide_render = x is not o and x is not lo
    bb = np.array([c[:] for c in o.bound_box]); c = Vector((bb.min(0) + bb.max(0)) / 2); r = float(np.linalg.norm(bb.max(0) - bb.min(0))) * .62; cam = bpy.data.cameras.new('c'); cam.lens = 60; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    for m in o.data.materials:
        q = PAINTS.get(m.name)
        if q: q.wire('nrm', 1.0); q.put([n for n in q.t.nodes if n.type == 'BSDF_DIFFUSE'][-1].inputs['Color'], q.col)
    sc.render.engine = 'CYCLES'; sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get('ART_RES', 800)); sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
    for v in views:
        az, el = dict(front=(-90, 8), side=(-35, 14), left=(-140, 12), back=(100, 14))[v.rstrip('+')]; a, e = math.radians(az), math.radians(el); co.location = c + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * r * 1.75; cam.lens = 105 if v.endswith('+') else 60; cam.shift_y = .22 if v.endswith('+') and 'sword' in name else 0
        co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(ROOT, 'art', '_out', f'look_{name}_{v.rstrip("+")}.png'); bpy.ops.render.render(write_still=True)
    tick('looked')


def finish_landmark(name, high, tris, size, tags, keep=(), aodist=2.0, reach=.25, weight=None, parts=None, setname=None, views=('front', 'side', 'grey'), lods=(.34, .09), image=2048):
    """a light mesh over the dense one (what is in `keep` is light already and stays as it is), its images, three distances, and the pictures for a first look"""
    tick('start')
    if os.environ.get('ART_LOOK'): look(join([high] + list(keep)), name, os.environ['ART_LOOK'].split(',')); sys.exit(0)
    low = low_from(high, tris, 'lod0'); own = [k.copy() for k in keep]
    for k in own: k.data = k.data.copy(); bpy.context.collection.objects.link(k)
    low = join([low] + own) if own else low; high = join([high] + list(keep)) if keep else high; tick(f'light mesh {tri_count(low)}'); unwrap(low, 66, .0015, weight); tick('unwrapped'); bake(low, setname or name, image, high, aodist=aodist, reach=reach); tick('baked'); high.hide_render = True
    n = tri_count(low); export(name, dict(lod0=low, lod1=low_from(low, int(n * lods[0]), 'lod1'), lod2=low_from(low, int(n * lods[1]), 'lod2'), **(parts or {})), setname or name, size=size, **tags); review(low, name, setname or name, dist=.62, views=views); tick('pictures'); return low


import time as _t
_T0 = _t.time()


def tick(what): print(f'[{_t.time() - _T0:5.1f} s] {what}', flush=True)
