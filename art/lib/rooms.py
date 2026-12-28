"""Tools for the great halls (stage R8): walls with openings, mouldings, panelling, arches of cut blocks, printed wallpaper, sheets that really fall over furniture."""
from inside import *

sin, cos, tau, pi = math.sin, math.cos, math.tau, math.pi


def bar(w, d, h, mat, x=0, y=0, z=0, seed=0, edge=.01, M=None, cuts=None, rough=.003, **kw):
    """a board or beam by its size with its foot at z; the grain runs along its longest side"""
    n = [min(8, int(v / .7)) for v in (w, d, h)]; T = (M or Matrix.Identity(4)) @ at(x, y, z + h / 2)
    if d > w and d > h: return slab((w, h, d), mat, T @ at(rx=90), seed, cuts or (n[0], n[2], n[1]), edge, rough, **kw)
    return slab((w, d, h), mat, T, seed, cuts or tuple(n), edge, rough, grain='x' if w > h else None, **kw)


def mould(L, prof, mat, M=None, seed=0, step=.6, wob=.002, ends=True):
    """a run of moulding along x from (out toward -y, z) points, foot to top"""
    bm = bmesh.new(); n = max(1, int(L / step)); rows = []
    for i in range(n + 1):
        x = -L / 2 + L * i / n; rows.append([bm.verts.new((x, -o + noise.noise(V((x * 2, o * 9, z * 5 + seed))) * wob, z + noise.noise(V((x * 2 + 9, o, seed))) * wob)) for o, z in prof])
    for a, b in zip(rows, rows[1:]):
        for k in range(len(prof) - 1): bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    if ends: bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1])
    return finish(bm, mat, M, seed, smooth=False, grain='x')


CORNICE = ((0, 0), (.03, 0), (.04, .05), (.09, .08), (.1, .13), (.17, .17), (.2, .24), (.22, .3), (0, .3))
SKIRT = ((.06, 0), (.06, .2), (.045, .23), (.03, .25), (.02, .28), (0, .28))
RAIL = ((0, 0), (.025, 0), (.05, .025), (.065, .05), (.05, .075), (.03, .09), (0, .09))


def face(w, h, mat, hole=None, t=.05, M=None, seed=0, step=.35, wob=.006, z0=0.0, wave=None):
    """a sheet of wall, front at y 0; hole = (middle x, foot, half width, height to the spring of the arch, arch rise or 0)"""
    bm = bmesh.new(); xs = list(np.linspace(-w / 2, w / 2, max(2, int(w / step)) + 1))
    if hole:
        cx, hz, hw, hh, rise = hole; m = 14 if rise else 2; xs = [x for x in xs if abs(x - cx) > hw + .04] + [cx - hw * cos(i / m * pi) for i in range(m + 1)]; xs = sorted(xs)
    P = {}
    def v(x, z):
        k = (round(x, 4), round(z, 4))
        if k not in P: P[k] = bm.verts.new((x, noise.noise(V((x * 1.1 + seed, 3, z * 1.1))) * wob + (wave(x, z) if wave else 0), z))
        return P[k]
    def col(a, b, za, zb, ta, tb, n):
        for j in range(n):
            q = [v(a, za + (ta - za) * j / n), v(b, zb + (tb - zb) * j / n), v(b, zb + (tb - zb) * (j + 1) / n), v(a, za + (ta - za) * (j + 1) / n)]; q = list(dict.fromkeys(q))
            if len(q) > 2: bm.faces.new(q)
    rows = lambda a, b: max(1, int(round((b - a) / (step * 1.6))))
    if hole: n1, n2, n3 = rows(z0, hz), rows(hz, hz + hh), rows(hz + hh + rise * .5, h)              # the same rows everywhere, so that no edge is left open inside the wall
    for a, b in zip(xs, xs[1:]):
        if hole and a > cx - hw - 1e-4 and b < cx + hw + 1e-4:
            tp = lambda x: hz + hh + rise * math.sqrt(max(0, 1 - ((x - cx) / hw) ** 2))
            if hz > z0 + .01: col(a, b, z0, z0, hz, hz, n1)
            col(a, b, tp(a), tp(b), h, h, n3)
        elif hole:
            if hz > z0 + .01: col(a, b, z0, z0, hz, hz, n1)
            col(a, b, hz, hz, hz + hh, hz + hh, n2); col(a, b, hz + hh, hz + hh, h, h, n3)
        else: col(a, b, z0, z0, h, h, rows(z0, h))
    thicken(bm, t); o = finish(bm, mat, None, seed, smooth=False)
    if max(c.co.y for c in o.data.vertices) < t * .5: o.data.transform(at(0, t, 0))          # the front stays at y 0 whichever way it grew
    o['wall'] = 1
    if M is not None: o.data.transform(M)
    return o


def arch(hw, spring, rise, d, tall, mat, M=None, seed=0, n=11, y=0.0, key=None, edge=.02):
    """cut blocks round the head of an opening"""
    P = []; M = M or Matrix.Identity(4); ra, rb = hw + tall / 2, rise + tall / 2; T = np.linspace(0, pi, 400); q = np.column_stack([np.cos(T) * ra, np.sin(T) * rb]); d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); L = d_[-1] / n
    for i in range(n):
        a = float(np.interp(L * (i + .5), d_, T)); k = 1.16 if i == n // 2 else 1.0; t = math.atan2(sin(a) * ra, cos(a) * rb); R = (ra * ra * sin(a) ** 2 + rb * rb * cos(a) ** 2) ** 1.5 / (ra * rb)
        o = slab((tall * k, d * (1.12 if k > 1 else 1), L * .985), key if key and k > 1 else mat, None, seed + i, (0, 0, 1), edge, .005, chips=.015)
        for v in o.data.vertices: v.co.z *= 1 + v.co.x / max(R, tall)                               # a wedge: wider outside
        o.data.transform(M @ at(cos(a) * ra, y, spring + sin(a) * rb) @ at(ry=-math.degrees(t))); P.append(o)
    return P


def panelling(w, h, mat, inner, M=None, seed=0, n=None, y=0.0, top=True):
    """wooden panelling: stiles, rails, sunk panels with a raised field, skirting and a chair rail"""
    n = n or max(1, round(w / .62)); M = M or Matrix.Identity(4); P = [bar(w, .02, h, mat, 0, y + .01, 0, seed, 0, M, (0, 0, 0))]; s = w / n
    for i in range(n + 1): P.append(bar(.1 if 0 < i < n else .06, .035, h - .3, mat, min(w / 2 - .03, max(-w / 2 + .03, -w / 2 + s * i)), y - .015, .24, seed + i, .006, M, (0, 0, 1), segs=1))
    P.append(bar(w, .035, .09, mat, 0, y - .015, h - .12, seed + 30, .006, M, (2, 0, 0), segs=1))
    for i in range(n): P.append(bar(s - .19, .03, h - .5, inner, -w / 2 + s * (i + .5), y - .005, .33, seed + 40 + i, .022, M, (0, 0, 1), segs=1))
    P.append(mould(w, SKIRT, mat, M @ at(0, y - .015, 0), seed + 60))
    if top: P.append(mould(w, RAIL, mat, M @ at(0, y - .01, h - .05), seed + 61))
    return P


def wallpaper(name, ground, figure, bare='#9c8d72', p=.5, q=.72, torn=.0, damp=.6, stripe=0.0):
    """printed paper: a lattice of pointed ovals with a flower in each, faded, damp from below, torn off in places down to the plaster"""
    w = Paint(name); s = w.n('SeparateXYZ', Vector=w.pos()); x, z = s.outputs['X'], s.outputs['Z']; c_ = lambda v, k: w.math('COSINE', w.math('MULTIPLY', v, tau * k))
    f = w.math('ADD', c_(x, 1 / p), c_(z, 1 / q)); leaf = w.math('MULTIPLY', c_(x, 3 / p), c_(z, 2 / q)); line = w.math('SUBTRACT', 1, w.ramp(w.math('ABSOLUTE', f), .10, .2))
    fig = w.math('MAXIMUM', line, w.ramp(w.math('ADD', w.math('ABSOLUTE', f), w.math('MULTIPLY', leaf, .55)), 1.2, 1.32)); big = w.noise(.55, detail=5, warp=.6, off=3); fine_ = w.noise(35, detail=3)
    g = w.scale(w.mix(w.ramp(big, .35, .7), lin(ground), w.scale(lin(ground), 1.35)), w.math('MULTIPLY_ADD', fine_, .4, .8)); c = w.mix(w.math('MULTIPLY', fig, .75), g, w.scale(lin(figure), w.math('MULTIPLY_ADD', big, .8, .55)))
    st = w.ramp(w.math('ADD', w.noise(.8, (1, 1, .28), 6, off=20), w.math('MULTIPLY', w.math('SUBTRACT', 1, w.ramp(w.height_z(), .8, 4.0)), .13)), .60 - .1 * damp, .72 - .1 * damp)                  # damp runs down and climbs from the floor
    c = w.mix(w.math('MULTIPLY', st, .75), c, w.mix(w.noise(6, detail=4), lin('#2c2a1c'), lin('#5b5134'))); h = w.math('MULTIPLY', fig, .25)
    if torn:
        t = w.ramp(w.math('ADD', w.noise(.75, (1, 1, .6), 7, warp=.5, off=50), w.math('MULTIPLY', w.noise(9, detail=3), .05)), .70 - .16 * torn, .708 - .16 * torn); rim = w.math('MULTIPLY', t, w.math('SUBTRACT', 1, w.ramp(w.noise(.75, (1, 1, .6), 7, warp=.5, off=50), .69 - .16 * torn, .74 - .16 * torn)))
        pl = w.scale(w.mix(w.ramp(w.noise(3, detail=6), .35, .7), lin(bare), w.scale(lin(bare), .6)), w.math('MULTIPLY_ADD', fine_, .6, .7)); c = w.mix(t, c, pl); c = w.mix(w.math('MULTIPLY', rim, .6), c, lin('#d8ceb4')); h = w.math('SUBTRACT', h, w.math('MULTIPLY', t, 1.4))
    c = w.mix(w.math('MULTIPLY', w.ramp(w.hollow(1, .2), .2, .8), .6), c, w.scale(lin(ground), .2)); w.col, w.height, w.depth, w.rough = c, h, .004, .88; return w


def drape(under, size, mat, z, n=70, frames=60, M=None, seed=0, thick=.012, at_=(0, 0), keep=False, stiff=8, floor=True, turn=0.0, tris=4200):
    """let a sheet fall over the things in `under` and take the shape it lands in. The things are thrown away unless keep"""
    sc = bpy.context.scene; bm = bmesh.new(); R = random.Random(seed); g = [[bm.verts.new(((i / n - .5) * size[0], (j / n - .5) * size[1], 0)) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    bm.transform(at(at_[0], at_[1], z, R.uniform(-2, 2), R.uniform(-2, 2), turn)); me = bpy.data.meshes.new('cloth'); bm.to_mesh(me); bm.free(); c = bpy.data.objects.new('cloth', me); sc.collection.objects.link(c)
    obs = list(under)
    if floor: obs.append(slab((size[0] * 2, size[1] * 2, .2), mat, at(0, 0, -.1), edge=0))
    for o in obs: q = o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .015; o.collision.cloth_friction = 12
    m = c.modifiers.new('k', 'CLOTH'); s = m.settings; s.quality = 6; s.mass = .35; s.tension_stiffness = s.compression_stiffness = 12; s.shear_stiffness = 4; s.bending_stiffness = .4 * stiff / 8; s.air_damping = 2.0
    m.collision_settings.collision_quality = 3; m.collision_settings.distance_min = .012; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames; sc.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = c.evaluated_get(bpy.context.evaluated_depsgraph_get()); bm = bmesh.new(); bm.from_mesh(e.to_mesh()); bm.transform(c.matrix_world); bpy.data.objects.remove(c)
    for o in ([] if keep else under) + obs[len(under):]: bpy.data.objects.remove(o)
    if keep:
        for o in under: o.modifiers.clear()
    bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.3, use_axis_x=True, use_axis_y=True, use_axis_z=True); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = finish(bm, mat, M, seed); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = thick; q.offset = 1; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='s'); return reduce(o, tris)


def spindle(h, r, mat, M=None, seed=0, sides=8, square=0.0):
    """a turned baluster or small column"""
    pr = [(r, 0), (r, .1 * h), (r * .7, .12 * h), (r * .55, .16 * h), (r * .95, .3 * h), (r * 1.05, .38 * h), (r * .8, .5 * h), (r * .5, .72 * h), (r * .45, .8 * h), (r * .75, .84 * h), (r * .55, .87 * h), (r, .9 * h), (r, h)]
    return lathe(pr, mat, M, seed, sides=sides)


def pane(pts, M=None):
    """flat glass or light through these corners, for a part named glass or for glows()"""
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in pts]); return finish(bm, plain(), M)


def chain(p0, p1, mat, link=.09, r=.008, seed=0):
    """a hanging chain of real links, light enough for a room"""
    a, b = V(p0), V(p1); L = (b - a).length; n = max(2, int(L / (link * .8))); q = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); P = []
    for i in range(n):
        T = Matrix.Translation(a + (b - a) * (i + .5) / n) @ q @ at(rz=90 * (i % 2)); P.append(tube([(cos(k / 6 * tau) * link * .3, 0, sin(k / 6 * tau) * link * .55) for k in range(7)], r, mat, T, seed, sides=4))
    return P


def show(made, name, views=('front', 'side'), dist=.75, gap=1.0, cols=5):
    """ART_LOOK=1: all pieces of a set side by side, painted but not baked, in one picture"""
    x = y = 0; row = 0; allo = []; k = 0
    for nm, o, parts, tags in made:
        bb = np.array([c[:] for c in o.bound_box]); w = bb[:, 0].max() - bb[:, 0].min()
        if k and k % cols == 0: x = 0; y -= row + gap + 1.5; row = 0
        q = [o]
        for key, v in parts.items():
            if not isinstance(v, dict): q.append(v)
        T = Matrix.Translation((x - bb[:, 0].min(), 0, y))
        for v in q: v.data.transform(T)
        x += w + gap; row = max(row, bb[:, 2].max() - min(0, bb[:, 2].min())); allo.append(o); k += 1; print('shape', nm, tri_count(o))
    wet(); o = join(allo); o.data.update(); sc = bpy.context.scene; sc.world.use_nodes = True
    from sculpt import look
    look(o, name, views)


def done(made, setname, size=2048, **kw):
    """bake the set, or only look at it"""
    if os.environ.get('ART_ONLY'): made = [m for m in made if m[0] in os.environ['ART_ONLY'].split(',')]
    if os.environ.get('ART_LOOK'): show(made, setname, os.environ['ART_LOOK'].split(','), cols=int(os.environ.get('ART_COLS', 5))); sys.exit(0)
    kw.setdefault('aodist', .3); kw.setdefault('lods', (.45, .14)); family(made, setname, size, **kw)


def brick(name, col, dark, light, mortar='#a89a86', w=.24, h=.078, axes='XZ', bump=.014):
    """courses of brick or small tiles in the plane given by two axes, each a little different, with sunk joints"""
    p = Paint(name); s = p.n('SeparateXYZ', Vector=p.pos()); c = p.n('CombineXYZ'); p.put(c.inputs[0], s.outputs[axes[0]]); p.put(c.inputs[1], s.outputs[axes[1]])
    b = p.n('TexBrick', offset=.5); p.put(b.inputs['Vector'], c.outputs[0]); wob = p.noise(9, detail=3)
    for k, v in (('Scale', 1.0), ('Brick Width', w), ('Row Height', h), ('Mortar Size', .0075), ('Mortar Smooth', .35), ('Color1', (0, 0, 0, 1)), ('Color2', (1, 1, 1, 1)), ('Mortar', (0, 0, 0, 1))): p.put(b.inputs[k], v)
    k = b.outputs['Color']; m = b.outputs['Fac']; f = p.noise(38, detail=4); big = p.noise(.7, detail=4, off=8)
    q = p.mix(p.ramp(k, .0, .55), lin(dark), lin(col)); q = p.mix(p.math('MULTIPLY', p.ramp(k, .6, 1.0), .8), q, lin(light)); q = p.scale(q, p.math('MULTIPLY_ADD', f, .6, .7)); q = p.scale(q, p.math('MULTIPLY_ADD', big, .7, .65))
    q = p.mix(m, q, p.scale(lin(mortar), p.math('MULTIPLY_ADD', f, .6, .6))); q = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(1, .15), .15, .7), .7), q, p.scale(lin(dark), .4))
    p.col, p.depth, p.rough = q, bump, .86; p.height = p.math('ADD', p.math('MULTIPLY', p.math('SUBTRACT', 1, m), 1.0), p.math('ADD', p.math('MULTIPLY', f, .3), p.math('MULTIPLY', wob, .25))); return p


def tiles(name, a, b, line, size=.25, axes='XY', shine=.45, seed=0):
    """glazed tiles with a painted flower and corner leaves on every second one"""
    p = Paint(name); s = p.n('SeparateXYZ', Vector=p.pos()); u, v = [p.math('DIVIDE', s.outputs[x], size) for x in axes]; fu, fv = [p.math('SUBTRACT', p.math('FRACT', q), .5) for q in (u, v)]; iu, iv = [p.math('FLOOR', q) for q in (u, v)]
    r = p.math('SQRT', p.math('ADD', p.math('MULTIPLY', fu, fu), p.math('MULTIPLY', fv, fv))); an = p.math('ARCTAN2', fv, fu); pet = p.math('MULTIPLY_ADD', p.math('ABSOLUTE', p.math('COSINE', p.math('MULTIPLY', an, 4))), .16, .12)
    flower = p.math('SUBTRACT', 1, p.ramp(p.math('SUBTRACT', r, pet), -.015, .015)); core = p.math('SUBTRACT', 1, p.ramp(r, .06, .075)); cor = p.ramp(r, .56, .585)
    odd = p.math('PINGPONG', p.math('ADD', iu, iv), 1.0); wn = p.n('TexWhiteNoise', noise_dimensions='2D'); c_ = p.n('CombineXYZ'); p.put(c_.inputs[0], iu); p.put(c_.inputs[1], iv); p.put(wn.inputs['Vector'], c_.outputs[0]); rnd = wn.outputs['Value']
    e = p.math('MAXIMUM', p.math('ABSOLUTE', fu), p.math('ABSOLUTE', fv)); joint = p.ramp(e, .475, .49); f = p.noise(30, detail=4); big = p.noise(.8, detail=4, off=seed)
    c = p.mix(odd, lin(a), lin(b)); c = p.mix(p.math('MULTIPLY', p.math('MAXIMUM', flower, cor), .85), c, p.mix(odd, lin(b), lin(a))); c = p.mix(core, c, lin(line)); c = p.scale(c, p.math('MULTIPLY_ADD', rnd, .32, .78)); c = p.scale(c, p.math('MULTIPLY_ADD', big, .5, .72))
    c = p.mix(p.ramp(p.noise(7, detail=6, off=3), .66, .7), c, p.scale(lin(b), .6)); c = p.mix(joint, c, lin('#5b5046')); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(1, .15), .15, .7), .7), c, lin('#2a221c'))
    p.col, p.rough, p.depth = c, p.math('MULTIPLY_ADD', f, .3, 1 - shine - .1), .006; p.height = p.math('ADD', p.math('SUBTRACT', 1, joint), p.math('MULTIPLY', p.noise(3, detail=2), .5)); return p
