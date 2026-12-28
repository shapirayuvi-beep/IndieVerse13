"""Tools for the cities (stage R9). A house is put together in the game from bays 3.1 m wide: walls stand with their front to -Y and their foot at z 0, roofs are
made standing up as well and are laid back by the game. A piece may come with a dense twin to bake from, and every wall and roof gets a flat card with its own
picture, for houses more than a street away."""
from rooms import *

BAY = 3.1


def dup(o):
    q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q


def strip(o, test):
    """throw away faces nobody can see: test(middle, direction)"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(f.calc_center_median(), f.normal)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o


def pierce(o, x, z, w, h):
    """open a wall that stands at y 0 where a window sits in it"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for co, no in (((x - w / 2, 0, 0), (1, 0, 0)), ((x + w / 2, 0, 0), (1, 0, 0)), ((0, 0, z), (0, 0, 1)), ((0, 0, z + h), (0, 0, 1))): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-5)
    c = lambda f: f.calc_center_median(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(c(f).x - x) < w / 2 - 1e-4 and abs(c(f).z - z - h / 2) < h / 2 - 1e-4], context='FACES')
    bmesh.ops.dissolve_limit(bm, angle_limit=.004, verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free(); return o


def windows_in(P, holes):
    """open every wall among these pieces for its windows; forgets the holes"""
    for o in P:
        if o.get('wall'):
            for q in holes: pierce(o, *q)
    holes.clear(); return P


def box(w, d, h, mat, x=0, y=0, z=0, seed=0, M=None, **kw):
    """twelve triangles: for small bars that are only seen from the front"""
    return bar(w, d, h, mat, x, y, z, seed, 0, M, (0, 0, 0), 0, **kw)


def beam(w, d, h, mat, x=0, y=0, z=0, seed=0, M=None, edge=.014, rough=.006, cuts=None, **kw):
    """a timber with one worn bevel, light enough to repeat a thousand times"""
    n = [min(2, int(v / 1.2)) for v in (w, d, h)]; c = cuts or ((n[0], n[2], n[1]) if d > w and d > h else tuple(n)); return bar(w, d, h, mat, x, y, z, seed, edge, M, c, rough, segs=1, **kw)


def strut(p0, p1, w, mat, seed=0, sag=0.0, d=None, n=3):
    """a flat brace from p0 to p1 (x, z), bent by sag"""
    a, b = V((p0[0], 0, p0[1])), V((p1[0], 0, p1[1])); q = (b - a).normalized(); s = V((-q.z, 0, q.x)); return tube([a.lerp(b, t) + s * sag * 4 * t * (1 - t) for t in np.linspace(0, 1, n + 1)], w / 2 * 1.75, mat, at(0, p0[2] if len(p0) > 2 else 0, 0), seed, 4, .004, square=1)


def litpane(x, z, w, h, y=0.0, arch=0.0, warm=1.0, nu=4, nv=5, curtain=.55):
    """a lit window: the lamp stands somewhere behind the curtains"""
    bm = bmesh.new(); g = []
    for j in range(nv + 1):
        t = j / nv; row = []
        for i in range(nu + 1):
            u = i / nu * 2 - 1; top = h + arch * math.sqrt(max(0, 1 - u * u)); row.append(bm.verts.new((x + u * w / 2, y, z + top * t)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for i in range(nu): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    o = finish(bm, plain(), None)
    def col(q):
        u = abs(q[0] - x) / (w / 2); t = (q[2] - z) / (h + arch); k = math.exp(-((u / .75) ** 2)) * math.exp(-((t - .55) / .5) ** 2); c = np.array((1.0, .60 + .20 * k, .26 + .24 * k)) * (.55 + .45 * k) * warm
        return c * (1 if u < curtain else (.72, .52, .5))
    return o, col


def dressed_stone(w, h, mat, seed=0, row=.3, lw=(.32, .62), t=.09, y=0.0, z=0.0, edge=.02, gap=.012):
    """a rough wall face of real blocks in courses, w wide"""
    R = random.Random(seed); P = []; n = max(1, round(h / row)); s = h / n
    for j in range(n):
        x = -w / 2
        while x < w / 2 - .02:
            L = min(R.uniform(*lw), w / 2 - x); L = w / 2 - x if w / 2 - x - L < lw[0] * .6 else L; P.append(slab((L - gap, t, s - gap), mat, at(x + L / 2, y + R.uniform(-.012, .012), z + s * (j + .5)), seed * 31 + len(P), (0, 0, 0), edge, .008, chips=.03, segs=1)); x += L
    return P


def tilecourse(w, L, n, mat, seed=0, sag=.03, thick=.045, nu=4):
    """the light mesh of a tiled slope: each course a plank whose lower edge stands out. X along the eaves, Z up the slope, -Y outside"""
    bm = bmesh.new(); s = L / n
    for j in range(n):
        V_ = [[bm.verts.new((-w / 2 + w * i / nu, y + sag * noise.noise(V((i * .9 + seed, j * .35, 1))), z)) for i in range(nu + 1)] for y, z in ((0, j * s), (-thick, j * s), (-.008, (j + 1) * s))]
        for i in range(nu):
            for a, b in zip(V_, V_[1:]): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    return finish(bm, mat, None, seed, smooth=False)


def tiles_real(w, L, n, mat, seed=0, sag=.03, thick=.03, tw=.2, wave=0, lost=.012, moss=.4):
    """the same slope with every tile there: tongues with round ends, some slipped, some gone, for baking"""
    R = random.Random(seed); s = L / n; m = round(w / tw); tw = w / m; P = []; sc = [(-.5, 1.75), (-.5, .22)] + [(-.5 * cos(a), .22 - .22 * sin(a)) for a in np.linspace(.35, pi - .35, 6)] + [(.5, .22), (.5, 1.75)]
    for j in range(n):
        for i in range(m + (j % 2)):
            if R.random() < lost: continue
            x = -w / 2 + tw * (i + (0 if j % 2 else .5)); bm = bmesh.new(); q = [(max(-w / 2, min(w / 2, x + u * tw * .965)), v * s + R.uniform(-.012, .012)) for u, v in sc]; q = [p for k, p in enumerate(q) if k == 0 or p != q[k - 1]]
            if max(p[0] for p in q) - min(p[0] for p in q) < .03: continue
            dy = sag * noise.noise(V(((x / w + .5) * nu_(w) * .9 + seed, j * .35, 1))); tilt = R.uniform(-.006, .006)
            f = [bm.verts.new((px, dy - thick - .018 + (pz / s) * .02 + tilt * (px - x) / tw, min(L + .02, j * s + pz))) for px, pz in q]; b = [bm.verts.new((c.co.x, c.co.y + thick, c.co.z)) for c in f]; bm.faces.new(f)
            for a, c in zip(range(len(f)), [*range(1, len(f)), 0]): bm.faces.new((f[a], b[a], b[c], f[c]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(setmoss(finish(bm, mat, None, seed * 1000 + j * 40 + i, smooth=False), moss * R.random()))
    P.append(box(w, .02, L, mat, 0, .01, 0, 9)); return join(P)


def nu_(w): return 4


def roofpaint(name, base, dark, light, moss='#66703a', moss2='#8f9450'):
    """fired clay: each tile its own colour, soot, lichen spots, moss under the courses"""
    p = Paint(name); part = p.val('part'); f = p.noise(30, detail=4); big = p.noise(.8, detail=4, off=5); c = p.mix(p.ramp(part, .1, .6), lin(dark), lin(base)); c = p.mix(p.math('MULTIPLY', p.ramp(part, .62, .95), .85), c, lin(light)); c = p.scale(c, p.math('MULTIPLY_ADD', f, .55, .72)); c = p.scale(c, p.math('MULTIPLY_ADD', big, .5, .75))
    li = p.math('MULTIPLY', p.ramp(p.noise(8, detail=5, off=21), .62, .68), .55); c = p.mix(li, c, lin('#b9b28f')); c, h = settle(p, c, p.math('MULTIPLY', f, .6), moss, moss2); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(1, .1), .2, .8), .75), c, p.scale(lin(dark), .3))
    p.col, p.height, p.depth, p.rough = c, h, .006, .85; return p


def blossoms(x, y, z, w, cols, leaf, seed=0, n=11, hang=.12, d=.12):
    """a box or tub full of flowers: leaves and heads as small round tufts"""
    R = random.Random(seed); P = []
    for i in range(n):
        u = (i + .5) / n - .5; r = R.uniform(.055, .09); lf = i % 3 == 0; P.append(ball((r * 1.25, r * 1.1, r * (.8 if lf else .95)), leaf if lf else cols[(i * 7 + seed) % len(cols)], at(x + u * w, y + R.uniform(-d, d) * .7, z + R.uniform(.03, .13) - (hang if lf and i % 2 else 0)), seed + i, 6, .02))
    return P


def cards(pieces, setname, size, gap=20):
    """pieces: (name, object, x0, x1, z0, z1, outline or None, parts, tags): a flat card for each, its picture baked from the finished piece in front of it.
    outline: corners (x, z) for a card that is no rectangle"""
    lows, highs = [], []; SLOTS[:] = ['lod0']
    for i, (nm, o, x0, x1, z0, z1, line, parts, tags) in enumerate(pieces):
        bm = bmesh.new(); bm.faces.new([bm.verts.new((x, 0, z)) for x, z in (line or ((x0, z0), (x1, z0), (x1, z1), (x0, z1)))]); q = finish(bm, plain(), None, i, smooth=False); setslot(q, 'm%d' % i); q.data.transform(at((i + 1) * gap)); lows.append(q); h = dup(o); h.data.transform(at((i + 1) * gap)); highs.append(h)
    lo = join(lows); hi = join(highs); unwrap(lo, 66, .006); bake(lo, setname, size, hi, aodist=.5, reach=.9); a = np.empty(len(lo.data.vertices)); lo.data.attributes['slot'].data.foreach_get('value', a)
    for i, (nm, _, _, _, _, _, _, parts, tags) in enumerate(pieces):
        q = dup(lo); bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if round(a[v.index]) != i + 1], context='VERTS'); bm.to_mesh(q.data); bm.free(); q.data.transform(at(-(i + 1) * gap)); q.data.attributes.remove(q.data.attributes['slot']); export(nm, dict(lod0=q, **parts), setname, **tags); bpy.data.objects.remove(q)
    for o in (lo, hi): bpy.data.objects.remove(o)


def town(made, setname, size=2048, far=None, far_size=1024, keep=1500, **kw):
    """made: (name, light mesh, dense twin or None, parts, tags). Bakes the set; pieces over `keep` triangles get a lighter step as well"""
    if os.environ.get('ART_ONLY'): w = os.environ['ART_ONLY'].split(','); made = [m for m in made if m[0].startswith(tuple(w))]
    if os.environ.get('ART_LOOK'): show([(n, h or o, p, t) for n, o, h, p, t in made], setname, os.environ['ART_LOOK'].split(','), cols=int(os.environ.get('ART_COLS', 6))); sys.exit(0)
    dense = any(m[2] for m in made); gap = 20; SLOTS[:] = ['lod0']; lows, highs = [], []
    if far: cards(far, setname + '_far', far_size)
    # the first piece stands one gap away from the origin: the objects it was made from still lie there and would shade it
    for i, (nm, o, h, parts, tags) in enumerate(made):
        if dense: h = h or dup(o); h.data.transform(at((i + 1) * gap)); highs.append(h)
        setslot(o, 'm%d' % i); o.data.transform(at((i + 1) * gap)); lows.append(o)
    lo = join(lows); hi = join(highs) if dense else None; unwrap(lo, 66, .0025, kw.pop('weight', None)); bake(lo, setname, size, hi, aodist=kw.get('aodist', .45), reach=kw.get('reach', .05)); a = np.empty(len(lo.data.vertices)); lo.data.attributes['slot'].data.foreach_get('value', a)
    if hi: bpy.data.objects.remove(hi)
    for i, (nm, _, _, parts, tags) in enumerate(made):
        q = dup(lo); bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if round(a[v.index]) != i + 1], context='VERTS'); bm.to_mesh(q.data); bm.free(); q.data.transform(at(-(i + 1) * gap)); q.data.attributes.remove(q.data.attributes['slot']); n = tri_count(q)
        export(nm, {'lod0': q, **({'lod1': low_from(q, int(n * .38), nm + '1')} if n > keep else {}), **parts}, setname, **tags)
