"""Building people and animals: pieces that follow bones, several figures that share one set of images, and their light far meshes.

    F = Folk('folk_critter', 'biped')
    F.add('bear_head', o, 'head', 1500)             # a dense piece, the bones it may follow, triangles near the eye
    F.figure('bear', ['bear_head', 'coat', ...])    # a figure is a choice of pieces
    F.done(1024)                                    # unwraps, bakes from the dense pieces, writes one model for each figure

A dense piece is sculpted, its light copy is worn in the game. Pieces are pulled apart while colours and directions are baked, so no coat is baked onto
the trousers under it; shade in the hollows is baked with each figure put together. tint 1 or 2: the game may dye this piece (paint it in GREY).
"""
from studio import *
import moves

GREY = '#8c8c8c'
sin, cos, tau = math.sin, math.cos, math.tau
V3 = Vector
GROUPS = dict(torso='hips spine chest', coat='hips spine chest skirtF skirtB thighL thighR', skirt='hips skirtF skirtB thighL thighR', chest='chest', hips='hips', neck='chest head', head='head', jaw='head jaw', cape='chest cape cape2', tail='hips tail tail2', spine='spine chest',
              **{f'{k}{s}': v.replace('*', s) for s in 'LR' for k, v in dict(leg='hips thigh* shin*', foot='shin* foot*', toe='foot*', arm='chest uarm* farm*', upper='uarm*', fore='farm*', cuff='farm* hand*', hand='hand*', shin='shin*', thigh='thigh*', ear='head ear*', shoulder='chest uarm*').items()})
ENDS = dict(head=(0, -.02, 1.36), jaw=(0, -.22, 1.18), handL=(.33, -.06, .5), handR=(-.33, -.06, .5), footL=(.12, -.15, .03), footR=(-.12, -.15, .03), skirtF=(0, -.22, .2), skirtB=(0, .22, .2), cape2=(0, .28, .2), tail2=(0, .55, .5), earL=(.12, .02, 1.6), earR=(-.12, .02, 1.6), hips=(0, 0, .66))

MORE = dict(ghost=dict({f'hem{i}': (.27 * math.sin(i / 8 * tau), -.27 * math.cos(i / 8 * tau), .1) for i in range(8)}, head=(0, 0, 1.4), armL2=(.52, -.16, .78), armR2=(-.52, -.16, .78)),
            jelly=dict(top=(0, 0, .8), root=(0, 0, .3), stalkL=(.2, -.1, 1.1), stalkR=(-.2, -.1, 1.1)))
for _k, _s in moves.SHAPES.items():                               # animals: the snout, the tip of the tail, a trunk from shoulder to hip
    _h, _l, _w, _p, _t = _s['h'], _s['l'], _s['w'], _s['head'], _s['tail2']
    MORE[_k] = dict(body=(0, _l * .5, _h), chest=(0, -_l * .45, _h * 1.03), head=(0, _p[1] - .28 * _l, _p[2] - .03 * _l), tail2=(0, _t[1] + .3 * _l, _t[2] + (.2 * _l if _k == 'cat' else 0)), earL=(_s['ear'][0] * 1.4, _s['ear'][1], _s['ear'][2] + .2 * _l), earR=(-_s['ear'][0] * 1.4, _s['ear'][1], _s['ear'][2] + .2 * _l), **{f'paw{a}{n}': (q * _w, (-1 if a == 'F' else 1) * _l / 2 - .12 * _l, .02) for a in 'FB' for n, q in (('L', 1), ('R', -1))})
SOFT = dict(jelly=3, ghost=4)                                  # how sharply the pull of a bone falls off


def noise3(p, k, o=0.0): return noise.noise(V3((p[0] * k + o, p[1] * k - o, p[2] * k + 2 * o)))
def curve(keys, n):
    """smooth line through a few keys (any number of values each)"""
    k = np.array(keys, float); m = len(k); out = []
    for t in np.linspace(0, m - 1, n):
        i = min(int(t), m - 2); u = t - i; a, b, c, d = k[max(0, i - 1)], k[i], k[i + 1], k[min(m - 1, i + 2)]
        out.append(b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))))
    return np.array(out)


def shell(keys, mat, folds=0.0, waves=9, gather=None, sides=96, rows=54, seed=0, rough=.004, open_=False, wall=.016, swirl=1.3):
    """a garment round the body from rows of (height, half width, half depth, middle in y). Folds hang from the height `gather` and grow away from it"""
    P = curve(keys, rows); bm = bmesh.new(); rings = []; g = keys[len(keys) // 2][0] if gather is None else gather
    def row(z, rx, ry, cy, k=1.0):
        out = []; d = min(1.0, abs(z - g) * 4) * (1.25 if z < g else .45)
        for i in range(sides):
            a = i / sides * tau; f = folds * d * (sin(a * waves + swirl * sin(a * 2 + seed) + z * 5) + .5 * sin(a * (waves * 1.7) + 2 * sin(a * 3 + seed * 2) - z * 7)) + rough * 2 * noise3((cos(a) * rx * 9, sin(a) * ry * 9, z * 14), 1, seed)
            f += folds * .5 * math.exp(-((z - g) / .035) ** 2) * sin(a * 23 + seed)                    # small pleats where it is tied
            out.append(bm.verts.new(((rx + f) * k * cos(a), (ry + f) * k * sin(a) + cy, z)))
        return out
    lo_first = P[0][0] < P[-1][0]
    if not open_:                                                                              # the hem has a thickness: turned in and up again
        e = P[0]; k = 1 - wall / max(e[1], e[2]); m = P[min(len(P) - 1, int(np.argmin(abs(P[:, 0] - e[0] - np.sign(P[-1][0] - e[0]) * min(.09, .4 * abs(P[-1][0] - e[0])))))) ]; rings += [row(*m, k * .985), row(e[0] + .004, e[1], e[2], e[3], k)]
    rings += [row(*p) for p in P]
    for u, v in zip(rings, rings[1:]):
        for i in range(sides): bm.faces.new((u[i], u[(i + 1) % sides], v[(i + 1) % sides], v[i]))
    bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = finish(bm, mat, None, seed)
    if not open_:                                                                              # recalc guesses at the open foot: the outside must look outward
        me = o.data; bad = sum(1 if (f.normal.x * f.center.x + f.normal.y * (f.center.y - P[0][3])) < 0 else -1 for f in me.polygons if min(P[0][0], P[-1][0]) + .1 < f.center.z)
        if bad > 0: me.flip_normals()
    return o


def onto(pts, obs, off=.004):
    """lay a line of points on what is worn underneath: each point moves in or out from the middle of the body until it lies on the cloth"""
    from mathutils.bvhtree import BVHTree
    trees = []
    for o in obs if isinstance(obs, (list, tuple)) else [obs]:
        bm = bmesh.new(); bm.from_mesh(o.data); trees.append(BVHTree.FromBMesh(bm)); bm.free()
    out = []
    for p in curve([(*p, 0) for p in pts], max(len(pts), 40))[:, :3]:
        c = V3((0, 0, p[2])); d = V3((p[0], p[1], 0)); r = d.length; d.normalize(); best = 0
        for t in trees:
            h = t.ray_cast(c + d * .6, -d, .6)
            if h[0] is not None: best = max(best, (h[0] - c).length)
        out.append(tuple(c + d * ((best or r) + off)))
    k = np.array(out); k[1:-1] = (k[:-2] + 2 * k[1:-1] + k[2:]) / 4; return [tuple(v) for v in k]


def limb(keys, mat, seed=0, wrinkle=.006, bends=(), sides=36, rows=44, rough=.003, flatten=1.0):
    """a sleeve or trouser leg through (x, y, z, radius) keys, creased where it bends (bends: places along it from 0 to 1)"""
    P = curve(keys, rows); bm = bmesh.new(); rings = []; x = None
    for i, (px, py, pz, r) in enumerate(P):
        t = V3(P[min(i + 1, rows - 1)][:3]) - V3(P[max(0, i - 1)][:3]); t.normalize(); ref = V3((1, 0, 0)) if x is None else x; x = (ref - t * ref.dot(t)).normalized(); y = t.cross(x); u = i / (rows - 1); ring = []
        for k in range(sides):
            a = k / sides * tau; w = sum(math.exp(-((u - b) / .11) ** 2) for b in bends); c = r + wrinkle * w * sin(u * 95 + 1.7 * sin(a + seed) + 2 * sin(a * 2)) + wrinkle * .5 * sin(a * 4 + u * 9 + seed) + rough * 2 * noise3((cos(a) * 3, sin(a) * 3, u * 9), 1, seed + 3)
            ring.append(bm.verts.new(V3((px, py, pz)) + x * cos(a) * c + y * sin(a) * c * flatten))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides): bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, mat, None, seed)


def blob(balls, mat, voxel=.006, smooth=4, shape=None):
    """balls: (size, place[, rx, ry, rz]) melted into one skin"""
    return fuse([ball(b[0], mat, at(*b[1], *(b[2:] + (0, 0, 0))[:3]), seg=22) for b in balls], voxel, mat, smooth=smooth, shape=shape)
def two(balls):
    """each ball and its mirror image"""
    return [q for b in balls for q in (b, (b[0], (-b[1][0], b[1][1], b[1][2])) + ((b[2], -b[3], -b[4]) if len(b) > 4 else tuple(b[2:])))]
def furry(amount=.004, tuft=.011, where=None, long=22):
    """short fur everywhere, locks where `where(point)` says (0 to 1)"""
    def f(co, nr, g, r): return co + nr * np.array([amount * noise.noise(V3((p[0] * 60, p[1] * 60, p[2] * long))) + (tuft * where(p) * max(0, noise.noise(V3((p[0] * 28, p[1] * 28, p[2] * 9))) + .15) if where else 0) for p in co])[:, None]
    return f


def coatfur(name, base, dark, light, spots=()):
    """fur with places of other colours: spots are (centre, radius, colour, softness)"""
    p = fur(name, base, dark, light, bump=.006); hairs = p.noise(55, (1, 1, .1), 3, warp=.4, off=3); wob = p.noise(14, detail=3, off=7)
    for c, r, col, soft in spots:
        d = p.n('VectorMath', operation='SUBTRACT'); p.put(d.inputs[0], p.pos()); p.put(d.inputs[1], c); q = p.n('VectorMath', operation='MULTIPLY'); p.put(q.inputs[0], d.outputs[0]); r3 = r if hasattr(r, '__len__') else (r, r, r); p.put(q.inputs[1], tuple(1 / v for v in r3))
        l = p.n('VectorMath', operation='LENGTH'); p.put(l.inputs[0], q.outputs[0]); k = p.math('SUBTRACT', 1.0, p.ramp(p.math('ADD', l.outputs['Value'], p.math('MULTIPLY_ADD', wob, .5, -.25)), 1 - soft, 1 + soft))
        p.col = p.mix(k, p.col, p.scale(lin(col), p.math('MULTIPLY_ADD', hairs, .7, .68)))
    return p


class Folk:
    def __init__(self, name, rig):
        self.name, self.rig, self.bones = name, rig, moves.RIGS[rig][0]; self.trim = 1.0; self.pieces, self.figures, self.order = {}, [], []; self.groups = []
        kids = {}
        for n, p, j in self.bones: kids.setdefault(p, []).append(np.array(j, float))
        self.seg = {}
        for n, p, j in self.bones:
            e = (ENDS if rig == 'biped' else MORE.get(rig, {})).get(n); e = np.array(e, float) if e is not None else np.mean(kids[n], 0) if n in kids and n != 'root' else np.array(j, float); self.seg[n] = (np.array(j, float), e)

    def add(self, name, o, bones, tris, tint=0, fine=False, share=1.0, low=None, veil=False):
        """share: how much of the image it gets for its size. fine: left out of the far meshes"""
        o.name = name + '_high'; lo = low
        if lo is None:
            lo = o.copy(); lo.data = o.data.copy(); bpy.context.collection.objects.link(lo); reduce(lo, int(tris * self.trim))
        lo.name = name; self.pieces[name] = dict(high=o, low=lo, bones=bones, tint=tint, fine=fine, share=share, veil=veil); return name

    def carried(self, o, clip, t=0.0, bone='handR'):
        """a tool modelled where it is in the middle of a movement, put back to where it is at rest, so that it lies right in the hand"""
        names = [b[0] for b in self.bones]; Q, sh = moves.solve(self.bones, moves.RIGS[self.rig][1][clip][0](t))[names.index(bone)]; inv = np.array([-Q[0], -Q[1], -Q[2], Q[3]]); n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3) - sh
        co = co + 2 * np.cross(inv[:3], np.cross(inv[:3], co) + inv[3] * co); o.data.vertices.foreach_set('co', co.ravel()); o.data.update(); return o
    def palm(self, clip, t=0.0, side='R'):
        names = [b[0] for b in self.bones]; Q, sh = moves.solve(self.bones, moves.RIGS[self.rig][1][clip][0](t))[names.index('hand' + side)]; return V3(moves.qrot(Q, ((-.322 if side == 'R' else .322), -.055, .54)) + sh)
    def dense(self, *names): return [self.pieces[n]['high'] for n in names]
    def figure(self, name, pieces, **tags): self.figures.append((name, list(dict.fromkeys(pieces)), tags))

    # ---- weights
    def weights(self, co, bones):
        names = [n for n, _, _ in self.bones]; W = np.zeros((len(co), len(names)))
        use = [b for b in (GROUPS if self.rig == 'biped' else {}).get(bones, bones).split() if b in names] if isinstance(bones, str) else [b for b in bones if b in names]
        if not use: raise ValueError(bones)
        for b in use:
            a, e = self.seg[b]; d = e - a; L = max(1e-9, d @ d); t = np.clip(((co - a) @ d) / L, 0, 1); r = np.linalg.norm(co - (a + t[:, None] * d), axis=1); W[:, names.index(b)] = (.45 if b[:5] == 'thigh' and bones in ('coat', 'skirt') else 1) / (r + .012) ** SOFT.get(self.rig, 5)
        W /= W.sum(1, keepdims=True); idx = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, idx, 1); w[w < .03] = 0; w /= w.sum(1, keepdims=True); return idx, w

    def arrays(self, o, tag):
        me = o.data; me.calc_loop_triangles(); L = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('loops', L); vi = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', vi)
        n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nr = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        w = np.empty(n); me.attributes['who'].data.foreach_get('value', w); w = np.round(w).astype(int); J, W, C = np.zeros((n, 4), int), np.zeros((n, 4)), np.zeros((n, 4)); C[:, 3] = 1; names = [b[0] for b in self.bones]; hd = [i for i, b in enumerate(names) if b in ('head', 'jaw', 'earL', 'earR', 'face')]
        for i, nm in enumerate(self.order):
            k = w == i
            if k.any():
                p = self.pieces[nm]; J[k], W[k] = self.weights(co[k], p['bones']); C[k, 0] = p['tint'] == 1; C[k, 1] = p['tint'] == 2; C[k, 3] = .3 if p['tint'] == 3 else 1
        C[:, 2] = np.where(np.isin(J, hd), W, 0).sum(1); v = vi[L]
        return dict(pos=co[v], nrm=nr[L], uv=uv[L], col=C[v], joint=J[v], weight=W[v], who=w[v])

    def done(self, size=1024, lods=(.34, .1), aodist=.1, reach=.02, margin=.003, views=('front', 'side', 'grey'), dist=.85):
        self.order = [n for n in self.pieces if any(n in f[1] for f in self.figures)]; lows = []; highs = []
        for i, nm in enumerate(self.order):
            p = self.pieces[nm]; T = Matrix.Translation((i * 6, 0, 0))
            for o in (p['low'], p['high']): o.data.transform(T)
            a = p['low'].data.attributes.new('who', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(len(p['low'].data.vertices), float(i))); lows.append(p['low']); highs.append(p['high'])
        shares = [self.pieces[n]['share'] for n in self.order]; allo = join(lows); hi = join(highs); print('dense', tri_count(hi), 'light', tri_count(allo))
        unwrap(allo, 66, margin, (lambda c: shares[min(len(shares) - 1, max(0, round(c.x / 6)))])); mats = [m for m in allo.data.materials]; mi = np.empty(len(allo.data.polygons), np.int32); allo.data.polygons.foreach_get('material_index', mi); bake(allo, self.name, size, hi, aodist=aodist, reach=reach); hi.hide_render = True
        w = np.empty(len(allo.data.vertices)); allo.data.attributes['who'].data.foreach_get('value', w); w = np.round(w).astype(int); made = []
        def pick(names):
            q = allo.copy(); q.hide_render = False; q.data = allo.data.copy(); bpy.context.collection.objects.link(q); ids = [self.order.index(n) for n in names]; bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if w[v.index] not in ids], context='VERTS')
            for v in bm.verts: v.co.x -= 6 * round(v.co.x / 6)
            bm.to_mesh(q.data); bm.free(); return q
        allo.hide_render = True
        for nm, names, tags in self.figures:
            q = pick(names); made.append((nm, q, names, tags))
        self.shade(made, allo, size, aodist, mats)
        for nm, q, names, tags in made:
            far = [n for n in names if not self.pieces[n]['fine']]; n = tri_count(q); base = pick(far); parts = dict(lod0=self.arrays(q, 0), lod1=self.arrays(low_from(base, int(n * lods[0]), nm + '1'), 1), lod2=self.arrays(low_from(base, int(n * lods[1]), nm + '2'), 2)); base.hide_render = True
            thin = [i for i, m in enumerate(self.order) if self.pieces[m]['veil']]
            if any(self.pieces[m]['veil'] for m in names):                                         # what light passes through is drawn after the rest
                for k in list(parts):
                    d = parts[k]; v = np.repeat(np.isin(d['who'][::3], thin), 3); parts['veil' + k[3:]] = {q: a[v] for q, a in d.items()}; parts[k] = {q: a[~v] for q, a in d.items()}
            export(f'{self.name}_{nm}', parts, self.name, rig=self.rig, near=tags.pop('near', 7.0), **tags)
        for x in bpy.data.objects: x.hide_render = True
        if views: self.sheet(made, views, dist)

    def shade(self, made, allo, size, aodist, mats):
        """shade in the hollows with each figure put together: every piece is shaded in the first figure that wears it"""
        if FAST and not os.environ.get('ART_SHADE'): return
        path = os.path.join(ROOT, 'art', 'textures', self.name, self.name + '_orm.png'); im = bpy.data.images.load(path, check_existing=False); n = im.size[0]; old = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(old); old = old.reshape(-1, 4)
        m = bpy.data.materials.new('ao'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 16; ao.inputs['Distance'].default_value = aodist * 1.6; nt.links.new(ao.outputs['AO'], e.inputs[0]); nt.links.new(e.outputs[0], out.inputs[0]); tx = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = tx
        tot = np.ones(n * n, np.float32); seen = set(); sc = bpy.context.scene; sc.cycles.samples = 8
        for i, (nm, q, names, tags) in enumerate(made):
            q.data.transform(Matrix.Translation((0, 100 + i * 8, 0))); q.data.materials.clear(); q.data.materials.append(m); q.data.polygons.foreach_set('material_index', np.zeros(len(q.data.polygons), np.int32))
        for i, (nm, q, names, tags) in enumerate(made):
            t = bpy.data.images.new('ao' + nm, n, n, alpha=True, float_buffer=False); t.generated_color = (0, 0, 0, 0); t.colorspace_settings.name = 'Non-Color'; tx.image = t; bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active = q
            bpy.ops.object.bake(type='EMIT', margin=6, use_clear=True); a = np.empty(n * n * 4, np.float32); t.pixels.foreach_get(a); a = a.reshape(-1, 4); k = (a[:, 3] > .5) & (a[:, 0] > 0); tot[k] = np.minimum(tot[k], np.maximum(.25, a[k, 0])) if i else a[k, 0]
        for i, (nm, q, names, tags) in enumerate(made): q.data.transform(Matrix.Translation((0, -100 - i * 8, 0)))
        old[:, 0] = np.minimum(old[:, 0], .35 + .65 * tot); im.pixels.foreach_set(old.ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save()

    def sheet(self, made, views, dist):
        """all figures side by side, standing as they do in the game's first idle pose"""
        SOL = moves.solve(self.bones, moves.RIGS[self.rig][1]['idle'][0](0.0)); names = [b[0] for b in self.bones]; row = []; wide = max(np.ptp([v.co.x for v in q.data.vertices]) for _, q, _, _ in made) * 1.12
        for i, (nm, q, pcs, tags) in enumerate(made):
            n = len(q.data.vertices); co = np.empty(n * 3); q.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); w = np.empty(n); q.data.attributes['who'].data.foreach_get('value', w); w = np.round(w).astype(int); new = np.zeros_like(co)
            for j, p in enumerate(self.order):
                k = w == j
                if not k.any(): continue
                J, W = self.weights(co[k], self.pieces[p]['bones']); acc = np.zeros((k.sum(), 3))
                for c in range(4):
                    for b in np.unique(J[:, c]):
                        s = J[:, c] == b; Q, sh = SOL[b]; pts = co[k][s]; r = pts + 2 * np.cross(Q[:3], np.cross(Q[:3], pts) + Q[3] * pts) + sh; acc[s] += r * W[s, c][:, None]
                new[k] = acc
            new[:, 0] += (i - (len(made) - 1) / 2) * wide; q.data.vertices.foreach_set('co', new.ravel()); q.data.update(); row.append(q); q.hide_render = False
        o = join(row); review(o, self.name, self.name, dist=dist, views=views, wide=2)
