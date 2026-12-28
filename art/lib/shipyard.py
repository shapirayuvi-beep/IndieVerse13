"""The shipyard (stage R7): what the nine ships share. Forward is +Y, up is +Z, the feet stand at z = -1.95.

    S = Yard('ship_manta', seed, hull='#..', hull2=.., trim=.., accent=.., dark=..)       the colours the images are painted with
    S.add(piece, slot, part)      slot: '' or hull, hull2, trim, accent, dark (a paint job may change these); part: a thing that moves, declared with S.part(name, pivot)
    S.shine(piece, colour, part)  a lamp or a lit window;  S.pane(piece)  see-through glass
    S.launch()                    joins, unwraps, bakes, exports, photographs
ART_LOOK=front,side,back,top,below draws the ship without any baking."""
from studio import *
sin, cos, tau, pi = math.sin, math.cos, math.tau, math.pi
WARM, COOL = (1.0, .78, .42), (.62, .95, 1.0)
SLOT = ('hull', 'hull2', 'trim', 'accent', 'dark')


def coat(name, col, worn=.4, under='#8f8a86', rust='#7a4a2c', bump=.004, gloss=.42, grime=.6, streak=(1, .12, 1), hammer=.35, vary=.4):
    """paint on sheet metal: it has gone at the edges and in scratches, where bare metal shows (the metal channel says where, so a new colour leaves it alone)"""
    p = Paint(name); part = p.val('part'); big = p.noise(1.6, detail=5); fine = p.noise(22, detail=4, off=3); e = p.edges(.016); scr = p.noise(7, (1, .16, 1), 6, .3, off=8); run = p.noise(5, streak, 4, off=15)
    c = p.mix(p.ramp(big, .32, .68), p.scale(lin(col), .74), p.scale(lin(col), 1.12)); c = p.scale(c, p.math('MULTIPLY_ADD', part, vary, 1 - vary * .55)); c = p.mix(p.math('MULTIPLY', p.ramp(run, .52, .74), .3), c, p.scale(lin(col), .45))
    w = p.ramp(p.math('ADD', p.math('ADD', p.math('MULTIPLY', e, .85), p.math('MULTIPLY', fine, .35)), p.math('MULTIPLY', scr, .8)), 1.12 - worn * .78, 1.18 - worn * .78)
    c = p.mix(p.math('MULTIPLY', p.ramp(w, .0, .5), .8), c, p.scale(lin(rust), .7)); m = p.scale(lin(under), p.math('MULTIPLY_ADD', p.noise(12, detail=5, off=30), .9, .55)); c = p.mix(p.ramp(w, .45, .8), c, m)
    d = p.math('MULTIPLY', p.ramp(p.hollow(), .10, .6), grime); c = p.mix(d, c, p.scale(lin(col), .14))
    v = p.n('TexVoronoi', feature='SMOOTH_F1'); p.put(v.inputs['Vector'], p.pos()); v.inputs['Scale'].default_value = 9
    p.col = c; p.height = p.math('ADD', p.math('ADD', p.math('MULTIPLY', v.outputs['Distance'], hammer), p.math('MULTIPLY', fine, .12)), p.math('MULTIPLY', w, -.35)); p.depth = bump
    p.rough = p.math('ADD', p.math('MULTIPLY_ADD', big, .22, gloss - .1), p.math('MULTIPLY', d, .3)); p.metal = p.math('MULTIPLY', p.ramp(w, .45, .8), .85); return p


def sailcloth(name, col, col2=None, bump=.004, grime=.5):
    """oiled canvas: weave, folds that have faded, a darker hem"""
    p = cloth(name, col, bump=bump); big = p.noise(.9, detail=5, off=6); c = p.mix(p.math('MULTIPLY', p.ramp(big, .42, .66), .42 if col2 else 0), p.col, lin(col2 or col)); p.col = p.mix(p.math('MULTIPLY', p.ramp(p.noise(2.2, (1, .3, 1), 5, off=22), .55, .75), grime * .5), c, p.scale(lin(col), .4)); return p


def smooth_profile(pts, n=70, rounds=14):
    """(place, radius) points as one soft curve"""
    y = np.array([p[0] for p in pts], float); r = np.array([p[1] for p in pts], float); yy = np.linspace(y[0], y[-1], n); rr = np.interp(yy, y, r)
    for _ in range(rounds): rr[1:-1] = (rr[:-2] + rr[2:] + 2 * rr[1:-1]) / 4
    return lambda q: float(np.interp(q, yy, rr))


def facing(p, n, up):
    """a place on a surface: x to the right, z along `up`, -y looks out"""
    p, n, up = Vector(p), Vector(n).normalized(), Vector(up); y = -n; z = (up - n * up.dot(n)).normalized(); x = y.cross(z); return Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1)))


def along(d, up=(0, 0, 1), o=(0, 0, 0)):
    """z along d (for lathes and tubes)"""
    z = Vector(d).normalized(); up = Vector(up); up = up if abs(up.normalized().dot(z)) < .97 else Vector((1, 0, 0)); x = up.cross(z).normalized(); y = z.cross(x); return Matrix(((x.x, y.x, z.x, o[0]), (x.y, y.y, z.y, o[1]), (x.z, y.z, z.z, o[2]), (0, 0, 0, 1)))


def normal(surf, u, v, out=None, e=.004):
    a = surf(u + e, v) - surf(u - e, v); b = surf(u, v + e) - surf(u, v - e); n = a.cross(b); n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1)); return -n if out and n.dot(Vector(out(surf(u, v)))) < 0 else n


def patch(surf, u0, u1, v0, v1, mat, out, nu=4, nv=4, lift=0., thick=.03, seed=0, rough=.004, bow=.0, grain=(0, 1, 2), smooth=True):
    """one plate (or plank) lying on a surface. out(p): a direction that points away from the hull there. bow swells the middle"""
    R = random.Random(seed); bm = bmesh.new(); top, bot = [], []; off = Vector([R.uniform(-30, 30) for _ in range(3)])
    for i in range(nu + 1):
        a, b = [], []
        for j in range(nv + 1):
            u, v = u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv; p = surf(u, v); n = normal(surf, u, v, out); k = (1 - (2 * i / nu - 1) ** 2) * (1 - (2 * j / nv - 1) ** 2)
            q = p + n * (lift + bow * k) + noise.noise_vector((p + off) * 4) * rough * 1.5; a.append(bm.verts.new(q)); b.append(bm.verts.new(p + n * (lift - thick)))
        top.append(a); bot.append(b)
    for i in range(nu):
        for j in range(nv): bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1])); bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]))
    for i in range(nu):
        for j in (0, nv): bm.faces.new((top[i][j], bot[i][j], bot[i + 1][j], top[i + 1][j]))
    for j in range(nv):
        for i in (0, nu): bm.faces.new((top[i][j], top[i][j + 1], bot[i][j + 1], bot[i][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); rim = [e for e in bm.edges if e.calc_face_angle(0) > .9 and (e.verts[0] in sum(top, []) and e.verts[1] in sum(top, []))]
    if rim and thick > .012: bmesh.ops.bevel(bm, geom=rim, offset=min(.012, thick * .4), segments=1, affect='EDGES')
    o = finish(bm, mat, None, seed + 1, smooth=smooth)
    if grain != (0, 1, 2):
        n = len(o.data.vertices); co = np.empty(n * 3); o.data.attributes['gco'].data.foreach_get('vector', co); o.data.attributes['gco'].data.foreach_set('vector', co.reshape(-1, 3)[:, list(grain)].ravel())
    if smooth: hard(o)
    return o


def hard(o, deg=42):
    """soft faces, crisp folds"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for e in bm.edges: e.smooth = e.calc_face_angle(0) < math.radians(deg)
    bm.to_mesh(o.data); bm.free(); return o


def rivets(spots, mat, r=.018, high=.55, seed=0):
    """many rivet heads as one light piece; spots are (place, which way it looks out)"""
    bm = bmesh.new()
    for p, n in spots:
        M = along(n, o=p); a = [bm.verts.new(M @ Vector((cos(k / 6 * tau) * r, sin(k / 6 * tau) * r, -.004))) for k in range(6)]; b = [bm.verts.new(M @ Vector((cos(k / 6 * tau) * r * .7, sin(k / 6 * tau) * r * .7, r * high))) for k in range(6)]; t = bm.verts.new(M @ Vector((0, 0, r * high * 1.3)))
        for k in range(6): bm.faces.new((a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k])); bm.faces.new((b[k], b[(k + 1) % 6], t))
    return finish(bm, mat, None, seed)


def ring_pts(M, r, n=24, r2=None): return [M @ Vector((cos(k / n * tau) * r, sin(k / n * tau) * (r2 or r), 0)) for k in range(n + 1)]


class Yard:
    def __init__(s, name, seed=1, **cols):
        reset(); s.name, s.R, s.P, s.G, s.GL, s.tags, s.cols, s.pieces = name, random.Random(seed), [], [], [], {}, cols, {}; s.glass = bpy.data.materials.new('glass')
        s.tags['mask'] = 'hull hull2 accent'          # slots whose bare metal shows through a new colour too
        for k, v in cols.items(): s.tags['base_' + k] = v

    def add(s, o, slot='', part=None):
        for q in (o if isinstance(o, (list, tuple)) else [o]): s.P.append(setslot(q, f'part_{part}.{slot}' if part and slot else f'part_{part}' if part else slot or 'lod0'))
        return o

    def part(s, name, pivot, **more):
        s.pieces[name] = Vector(pivot)
        for k, v in more.items(): s.tags[f'{k}_{name}'] = v
        return name

    def shine(s, o, col=WARM, part=None): s.G.append((o, col, part)); return o
    def pane(s, o, part=None): s.GL.append((o, part)); return o

    # ------------------------------------------------------------ fittings
    def fit(s, brass, dark, leather, wood, rope, rubber, copper): s.m = dict(brass=brass, dark=dark, leather=leather, wood=wood, rope=rope, rubber=rubber, copper=copper)

    def usual(s, trim=None, dark=None):
        """the metals, leather, wood and rope every ship has"""
        t, d = trim or s.cols['trim'], dark or s.cols['dark']
        dim = lambda h, k: '#%02x%02x%02x' % tuple(int(int(h[i:i + 2], 16) * k) for i in (1, 3, 5)); s.fit(iron('brass', dim(t, .68), '#d6b071', '#4f4a2e', rusty=.34, metal=.85).m, iron('dark', d, '#9a9490', '#6e4128', rusty=.32).m, wood_('leather', '#6f452b', '#3c2417', '#9a6a45', bump=.003), wood_('bare', '#8d6f4d', '#50392a', '#b89a70'), wood_('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004), flat('rubber', '#2a2627', .85).m, iron('copper', '#b8683e', '#eaa878', '#4c8272', rusty=.3, metal=.8, bump=.006).m); return s.m

    def leg(s, k, hip, knee, foot, fold=(28, -118), thick=1.0, pad=.25, shoe=None):
        """a sprung landing leg in two pieces that fold: part leg<k> turns at the hip, shin<k> at the knee"""
        m = s.m; hip, knee, foot = Vector(hip), Vector(knee), Vector(foot); d = Vector((foot.x - hip.x, foot.y - hip.y, 0)); d = d.normalized() if d.length > .05 else Vector((hip.x, hip.y, 0)).normalized(); t = Vector((-d.y, d.x, 0)); q = thick
        L, N = s.part(f'leg{k}', hip, fold=fold[0], axis='%.4f %.4f 0' % (t.x, t.y)), s.part(f'shin{k}', knee, fold=fold[1], axis='%.4f %.4f 0' % (t.x, t.y))
        s.add(slab((.3 * q, .26 * q, .15 * q), m['brass'], Matrix.Translation(hip + Vector((0, 0, .03))) @ at(rz=math.degrees(math.atan2(d.y, d.x))), seed=7 + k, cuts=(1, 1, 0), edge=.03), 'trim')
        a = s.add; a(tube([hip, hip.lerp(knee, .5) + Vector((0, 0, .02)), knee], [.075 * q, .066 * q, .056 * q], m['dark'], seed=k, sides=9), 'dark', L)
        for e in (-1, 1): a(tube([hip + t * .1 * e * q + Vector((0, 0, -.03)), knee + t * .085 * e * q], .017 * q, m['brass'], sides=6), 'trim', L)
        a(tube([hip - t * .15 * q, hip + t * .15 * q], .05 * q, m['brass'], sides=10), 'trim', L); a(tube([knee - t * .11 * q, knee + t * .11 * q], .07 * q, m['brass'], sides=12), 'trim', L)
        for e in (-1, 1): a(ball((.032 * q,) * 3, m['dark'], Matrix.Translation(knee + t * .12 * e * q), seg=7), 'dark', L)
        a(tube([knee, knee.lerp(foot, .45)], .056 * q, m['dark'], sides=9), 'dark', N); a(tube([knee.lerp(foot, .4), foot], .036 * q, m['brass'], sides=8), 'trim', N)
        u = (foot - knee).normalized(); x = u.cross(t).normalized(); n = 7 * 8; a(tube([knee.lerp(foot, .42 + .42 * j / n) + (x * cos(j * tau / 8) + t * sin(j * tau / 8)) * .068 * q for j in range(n + 1)], .0115 * q, m['copper'], sides=5), '', N)
        a(tube([knee.lerp(foot, .86) + (x * cos(j / 10 * tau) + t * sin(j / 10 * tau)) * .06 * q for j in range(11)], .022 * q, m['dark'], sides=6), 'dark', N)
        a(lathe([(.075, .13), (.11, .075), (.6 * pad, .055), (pad, .02), (pad * 1.03, -.03), (pad, -.068), (pad * .8, -.075)][::-1], shoe or m['rubber'], Matrix.Translation(foot) @ at(rx=s.R.uniform(-2, 2)), sides=16, rough=.004), '', N)
        a(rivets([(foot + Vector((cos(j / 6 * tau) * pad * .72, sin(j / 6 * tau) * pad * .72, .046)), (0, 0, 1)) for j in range(6)], m['brass'], .016), 'trim', N)

    def legs(s, spots, hipz, lift=.0, **kw):
        """spots: (x, y of the hip, reach outward)"""
        for k, (x, y, r) in enumerate(spots):
            d = Vector((x, y, 0)).normalized() if not isinstance(r, tuple) else Vector((r[1], r[2], 0)).normalized(); r = r[0] if isinstance(r, tuple) else r; h = hipz[k] if isinstance(hipz, (tuple, list)) else hipz
            s.leg(k, (x, y, h), (x + d.x * r * .68, y + d.y * r * .68, h - .06 + lift), (x + d.x * r, y + d.y * r, -1.88), **kw)

    def nozzle(s, o, d=(0, -1, 0), r=.4, L=.55, name='nozzle', bell=None, inner=True, ribs=6):
        """a beaten engine bell on a ball joint; o is where the joint sits, d where it points"""
        m = s.m; M = along(d, o=o); N = s.part(name, o); a = s.add
        a(ball((r * .62,) * 3, m['brass'], M, seg=14), 'trim'); prof = [(r * .34, .0), (r * .46, L * .12), (r * .5, L * .3), (r * .78, L * .72), (r, L), (r * 1.07, L * 1.02), (r * 1.05, L * 1.09), (r * .93, L * 1.05), (r * .7, L * .74), (r * .42, L * .34), (r * .1, L * .3)]
        a(lathe(prof, bell or m['dark'], M, sides=24, rough=.005), '' if bell else 'dark', N); a(tube(ring_pts(M @ at(z=L * .3), r * .53, 20), r * .065, m['copper'], sides=6), '', N); a(tube(ring_pts(M @ at(z=L * .66), r * .78, 24), r * .045, m['brass'], sides=6), 'trim', N)
        for k in range(ribs): q = k / ribs * tau; a(tube([M @ Vector((cos(q) * w, sin(q) * w, z)) for w, z in ((r * .53, L * .16), (r * .57, L * .36), (r * .84, L * .74), (r * 1.04, L * .97))], r * .036, m['copper'], sides=5), '', N)
        for k in range(2): q = k * pi + .7; a(tube([M @ Vector((cos(q) * r * .95, sin(q) * r * .95, -L * .22)), M @ Vector((cos(q) * r * .9, sin(q) * r * .9, L * .3))], r * .06, m['brass'], sides=6), 'trim')
        if inner: s.shine(lathe([(r * .55, L * .62), (r * .4, L * .42), (r * .04, L * .38)], s.glass, M, sides=16), (1.0, .55, .25), name)

    def porthole(s, p, n, r=.17, up=(0, 0, 1), col=WARM, bolts=8, part=None):
        M = facing(p, n, up) @ at(rx=90); m = s.m; s.add(lathe([(r * 1.42, -.03), (r * 1.42, .022), (r * 1.3, .04), (r * 1.08, .045), (r, .03), (r * .98, .006)], m['brass'], M, sides=20, rough=.002), 'trim', part)
        s.add(rivets([(M @ Vector((cos(k / bolts * tau) * r * 1.25, sin(k / bolts * tau) * r * 1.25, .038)), n) for k in range(bolts)], m['dark'], r * .08), 'dark', part); s.shine(lathe([(r, .01), (r * .8, .022), (.01, .03)], s.glass, M, sides=16), col, part)

    def lamp(s, p, d, r=.12, col=WARM, part=None, stem=None):
        M = along(d, o=p); m = s.m; s.add(lathe([(r * .3, -r * 1.3), (r * .8, -r * .9), (r * 1.1, -r * .1), (r * 1.2, .0), (r * 1.2, r * .14), (r, r * .16), (r * .95, 0)], m['brass'], M, sides=16), 'trim', part); s.shine(lathe([(r * .97, .0), (r * .8, r * .22), (.01, r * .34)], s.glass, M, sides=12), col, part)
        if stem is not None: s.add(tube([Vector(stem), M @ Vector((0, 0, -r * 1.1))], r * .22, m['dark'], sides=7), 'dark', part)

    def hatch(s, p, n, r=.45, mat=None, slot='accent', up=(0, 0, 1), window=True):
        m = s.m; M = facing(p, n, up) @ at(rx=90); s.add(lathe([(r * 1.13, -.05), (r * 1.13, .03), (r * 1.0, .045), (r * .98, .02)], m['brass'], M, sides=28, rough=.003), 'trim'); s.add(lathe([(r * .96, -.02), (r * .96, .03), (r * .86, .05), (.04, .062)], mat or m['wood'], M, sides=26, rough=.004), slot)
        s.add(rivets([(M @ Vector((cos(k / 14 * tau) * r * 1.07, sin(k / 14 * tau) * r * 1.07, .036)), n) for k in range(14)], m['brass'], .016), 'trim')
        s.add(tube(ring_pts(M @ at(z=.12), r * .32, 18), .017, m['brass'], sides=6), 'trim'); s.add(tube([M @ Vector((0, 0, .03)), M @ Vector((0, 0, .13))], .03, m['brass'], sides=8), 'trim')
        for k in range(3): a = k * tau / 3 + .4; s.add(tube([M @ Vector((0, 0, .115)), M @ Vector((cos(a) * r * .32, sin(a) * r * .32, .12))], .012, m['brass'], sides=5), 'trim')
        if window: s.shine(lathe([(r * .19, .055), (r * .19, .066), (.01, .068)], s.glass, M @ at(0, r * .58, 0), sides=12)); s.add(tube(ring_pts(M @ at(0, r * .58, .06), r * .2, 14), .015, m['brass'], sides=5), 'trim')
        for e in (-1, 1): s.add(slab((.2, .1, .06), m['dark'], M @ at(-r * 1.06, e * r * .42, .035), seed=6, cuts=(1, 0, 0), edge=.012), 'dark')

    def ladder(s, top, out, length=1.3, wide=.42, rungs=5, side=None):
        """rope and rungs, hanging and a little crooked"""
        LD = s.part('ladder', top); top, out = Vector(top), Vector(out).normalized(); t = Vector(side).normalized() if side else Vector((-out.y, out.x, 0)).normalized(); m = s.m; q = lambda w, z: top + t * w * wide / 2 + out * (.03 + .02 * sin(z * 7 + w)) + Vector((0, 0, -z))
        for w in (-1, 1): s.add(tube([q(w, z) for z in np.linspace(0, length, 8)], .014, m['rope'], seed=w, sides=5), '', LD); s.add(ball((.03,) * 3, m['rope'], Matrix.Translation(q(w, length)), seg=7), '', LD)
        for k in range(rungs): z = length * (k + .6) / rungs; s.add(tube([q(-1.12, z + s.R.uniform(-.02, .02)), q(1.12, z)], .022, m['wood'], seed=k, sides=7), '', LD)

    def seat(s, p, k=1.0, wood=None):
        """a leather chair with a worn head-rest behind a board of dials with a lamp on a stalk. p: the middle of the seat, looking toward +Y"""
        m = s.m; M = Matrix.Translation(p) @ Matrix.Scale(k, 4); a = s.add; L = m['leather']; a(slab((.48, .46, .12), L, M @ at(0, 0, 0), seed=2, cuts=(3, 3, 1), edge=.045, rough=.01, segs=3)); a(slab((.46, .12, .6), L, M @ at(0, -.24, .34, rx=8), seed=3, cuts=(3, 1, 3), edge=.05, rough=.01, segs=3)); a(slab((.28, .11, .18), L, M @ at(0, -.31, .74, rx=8), seed=4, cuts=(2, 1, 1), edge=.045, rough=.008, segs=3))
        a(slab((.86, .1, .3), wood or m['wood'], M @ at(0, .62, .3, rx=-28), seed=5, cuts=(3, 0, 1), edge=.03, grain='x'))
        for x, r in ((-.26, .07), (0, .1), (.26, .07)): D = M @ at(x, .57, .32, rx=-28) @ at(0, -.03, .0, rx=90); a(lathe([(r + .016, 0), (r + .016, .025), (r, .03), (r, .012)], m['brass'], D, sides=14), 'trim'); s.shine(lathe([(r, .012), (r, .016), (.01, .017)], s.glass, D, sides=12), (1.0, .84, .55))
        a(tube([M @ Vector(v) for v in ((.14, .3, .02), (.13, .27, .3), (.13, .22, .42))], [.017, .015, .032], m['dark'], sides=7)); a(tube([M @ Vector(v) for v in ((-.38, .56, .3), (-.42, .46, .54), (-.33, .38, .62))], .01, m['brass'], sides=5), 'trim'); s.shine(ball((.042, .042, .05), s.glass, M @ at(-.32, .37, .585), seg=9))

    def bubble(s, C, rx, ry, rz, low=.3, ribs=(.55, 1.57, 2.59, 4.0, 5.42), belt=1.05, rim=.045):
        """a glass dome in brass ribs over a padded edge"""
        C = Vector(C); m = s.m; q = lambda a, b: C + Vector((cos(a) * cos(b) * rx, sin(a) * cos(b) * ry, sin(b) * rz)); a = s.add
        a(tube([q(k / 32 * tau, low + .03) for k in range(33)], rim, m['brass'], seed=1, sides=8), 'trim'); a(tube([q(k / 32 * tau, low) - Vector((0, 0, rim * 1.1)) for k in range(33)], rim * 1.35, m['leather'], seed=2, sides=8, rough=.006))
        for w in ribs: a(tube([q(w, low + (1.47 - low) * t / 8) for t in range(9)], .021, m['brass'], sides=6), 'trim')
        if belt: a(tube([q(k / 22 * tau, belt) for k in range(23)], .02, m['brass'], sides=6), 'trim')
        a(ball((.075, .085, .05), m['brass'], Matrix.Translation(q(0, 1.57)), seg=12), 'trim'); bm = bmesh.new(); n = 26; R_ = [[bm.verts.new(C + (q(k / n * tau, low + (pi / 2 - .03 - low) * j / 7) - C) * .985) for k in range(n)] for j in range(8)]
        for A, B in zip(R_, R_[1:]):
            for k in range(n): bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
        bm.faces.new(R_[-1]); s.pane(finish(bm, s.glass)); return q

    def mend(s, p, n, w=.4, h=.34, mat=None, slot='', up=(0, 1, .2), nails=3):
        """a patch somebody nailed on"""
        M = facing(p, n, up); s.add(slab((w, .022, h), mat or s.m['copper'], M, seed=9, cuts=(3, 0, 3), edge=.006, rough=.007), slot); X = [(-w / 2 + .045 + (w - .09) * i / nails, z) for i in range(nails + 1) for z in (-h / 2 + .045, h / 2 - .045)] + [(x, 0) for x in (-w / 2 + .045, w / 2 - .045)]
        s.add(rivets([(M @ Vector((x, -.011, z)), n) for x, z in X], s.m['brass'], .015), 'trim')

    def roll(s, p, d, L=1.0, r=.2, mat=None):
        """a bedroll under two leather straps"""
        p, d = Vector(p), Vector(d).normalized(); m = s.m; s.add(tube([p + d * t * L + Vector((.012 * sin(t * 9), 0, .01 * sin(t * 13))) for t in np.linspace(-.5, .5, 11)], [r * k for k in (.72, .97, 1.02, .97, 1.0, 1.03, .98, 1.02, .97, 1.0, .75)], mat, seed=3, sides=14, rough=.014)); M = along(d, o=p)
        for t in (-.27, .25): s.add(tube(ring_pts(M @ at(z=t * L), r * 1.06, 18), .019, m['leather'], sides=5, square=.4)); s.add(slab((.07, .05, .06), m['brass'], M @ at(r * 1.08, 0, t * L), cuts=(0, 0, 0), edge=.01), 'trim')

    def crate(s, M, size=(.5, .4, .34), seed=0, mat=None):
        """a small wooden box with battens and rope"""
        w, d, h = size; m = s.m; W = mat or m['wood']; s.add(slab(size, W, M, seed=seed, cuts=(1, 1, 1), edge=.012, grain='x'))
        for x in (-w * .36, w * .36): s.add([slab((.06, d + .03, .02), W, M @ at(x, 0, h / 2 + .008), seed=seed + 1, cuts=(0, 1, 0), edge=.005), slab((.06, .02, h + .02), W, M @ at(x, -d / 2 - .008, 0), seed=seed + 2, cuts=(0, 0, 1), edge=.005), slab((.06, .02, h + .02), W, M @ at(x, d / 2 + .008, 0), seed=seed + 3, cuts=(0, 0, 1), edge=.005)])
        s.add(tube([M @ Vector(v) for v in ((0, -d / 2 - .02, -h / 2), (0, -d / 2 - .025, h / 2 + .01), (0, 0, h / 2 + .025), (0, d / 2 + .025, h / 2 + .01), (0, d / 2 + .02, -h / 2))], .014, m['rope'], sides=5))

    def aerial(s, p, pts, r=.02, tip=WARM, name='aerial', coil=True):
        """a whip that wobbles; pts are steps from p"""
        p = Vector(p); N = s.part(name, p); P_ = [p + Vector(q) for q in pts]; n = len(P_); m = s.m; s.add(lathe([(r * 2.6, -.03), (r * 2.6, .02), (r * 1.6, .05), (r * 1.2, .08)], m['brass'], along(P_[1] - P_[0], o=p), sides=10), 'trim')
        s.add(tube(P_, [r * (1 - .72 * k / (n - 1)) for k in range(n)], m['dark'], sides=6), 'dark', N)
        if coil: u = (P_[1] - P_[0]).normalized(); x = u.cross(Vector((0, 1, .1))).normalized(); y = u.cross(x); s.add(tube([p + u * (.08 + .16 * j / 40) + (x * cos(j * .9) + y * sin(j * .9)) * r * 1.7 for j in range(41)], r * .35, m['copper'], sides=4), '', N)
        if tip: s.shine(ball((.032, .032, .036), s.glass, Matrix.Translation(P_[-1]), seg=8), tip, name)

    def dish(s, p, d, r=.24, stem=.3):
        p = Vector(p); q = p + Vector((0, 0, stem)); m = s.m; s.add(tube([p, q], .026, m['dark'], sides=7), 'dark'); M = along(d, o=q); s.add(lathe([(.03, -.03), (r * .6, .035), (r, .12), (r * 1.03, .13), (r * .55, .06), (.03, .0)], m['copper'], M, sides=20, rough=.006)); s.add(tube([M @ Vector((0, 0, 0)), M @ Vector((0, 0, .2))], .01, m['brass'], sides=5), 'trim'); s.add(ball((.022,) * 3, m['brass'], M @ at(z=.2), seg=7), 'trim')

    # ------------------------------------------------------------ out of the yard
    def lights(s, keys):
        """lamps as plain arrays with their own colours"""
        P_, N_, C_ = [], [], []
        for o, col, part in s.G:
            if (part or '') != keys: continue
            me = o.data; me.calc_loop_triangles(); c = np.array([v.co[:] for v in me.vertices]); t = np.array([x.vertices[:] for x in me.loop_triangles]); p = c[t.ravel()]; mid = c.mean(0); d = np.linalg.norm(p - mid, axis=1); d = d / max(1e-6, d.max()); k = (1.12 - .34 * d ** 2)[:, None]
            n = np.array([v.normal[:] for v in me.vertices])[t.ravel()]; P_.append(p - (np.array(s.pieces[part]) if part else 0)); N_.append(n); C_.append(np.concatenate([np.clip(np.array(col) * k, 0, 1), np.ones((len(p), 1))], 1))
        if not P_: return None
        p = np.concatenate(P_); return dict(pos=p, nrm=np.concatenate(N_), uv=np.zeros((len(p), 2)), col=np.concatenate(C_))

    def launch(s, size=2048, weight=None, far=3600, aodist=.4):
        o = join(s.P); print('tris', tri_count(o), 'pieces', len(s.P), flush=True); see = os.environ.get('ART_LOOK')
        if see: return s.look(o, see.split(','))
        if tri_count(o) > 39000: reduce(o, 38800)
        for k in s.pieces: s.tags['pivot_part_' + k] = tuple(round(float(v), 4) for v in s.pieces[k])
        for k in list(SLOTS):
            if k.startswith('part_') and '.' in k: s.tags['pivot_' + k] = s.tags['pivot_' + k.split('.')[0]]
        unwrap(o, 66, .0015, weight); bake(o, s.name, size, aodist=aodist); f = low_from(o, far, 'far'); f.data.attributes.remove(f.data.attributes['slot']); parts = dict(lod0=o); f.data.materials.clear()
        for key in [''] + list(s.pieces):
            g = s.lights(key)
            if g: parts['glow' + ('_' + key if key else '')] = g
        for key in sorted({q or '' for _, q in s.GL}):
            g = join([o for o, q in s.GL if (q or '') == key]); parts['glass' + ('_' + key if key else '')] = g
            if key: g.data.transform(Matrix.Translation(-s.pieces[key]))
        SL = list(SLOTS); export(s.name, parts, s.name, **s.tags); p = os.path.join(ROOT, 'art', '_out', s.name + '.npz'); d = dict(np.load(p)); SLOTS[:] = ['lod0']; export(s.name + '_far', dict(far=f), s.name); q = os.path.join(ROOT, 'art', '_out', s.name + '_far.npz'); e = np.load(q); d.update({k: e[k] for k in e.files if k.startswith('far_')}); e.close(); os.remove(q); np.savez(p, **d); SLOTS[:] = SL
        f.hide_render = True; review(o, s.name, s.name, dist=.62)

    def look(s, o, views):
        sc = bpy.context.scene; sc.world.use_nodes = True; nt = sc.world.node_tree; bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); wo = nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], wo.inputs[0]); bg.inputs[0].default_value = (.36, .45, .62, 1); bg.inputs[1].default_value = .6
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4; l.color = (1, .87, .68); l.angle = .03; lo = bpy.data.objects.new('sun', l); sc.collection.objects.link(lo); lo.rotation_euler = (.75, .25, .6)
        wet(o.data.materials)
        for g, col, _ in s.G:
            m = bpy.data.materials.new('g'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*[c ** 2.2 for c in col], 1); b.inputs['Emission Strength'].default_value = 1.2; g.data.materials.clear(); g.data.materials.append(m)
        s.glass.use_nodes = True; b = s.glass.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .16; b.inputs['Roughness'].default_value = .08; b.inputs['Base Color'].default_value = (.6, .85, .9, 1)
        bb = np.array([c[:] for c in o.bound_box]); c = Vector((bb.min(0) + bb.max(0)) / 2); r = float(np.linalg.norm(bb.max(0) - bb.min(0))) * .62; cam = bpy.data.cameras.new('c'); cam.lens = 60; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
        sc.render.resolution_x = sc.render.resolution_y = 600; sc.cycles.samples = 8; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
        for v in views:                      # front: the nose toward us, a little from the right; back: what the player sees in flight
            az, el, k = dict(front=(62, 12, 1), side=(5, 10, 1), back=(-108, 20, 1), left=(150, 14, 1), top=(-90, 78, 1), below=(60, -28, 1), near=(50, 16, .5), rear=(-125, 14, .55))[v]; a, e = math.radians(az), math.radians(el); co.location = c + Vector((cos(a) * cos(e), sin(a) * cos(e), sin(e))) * r * 1.75 * k
            co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(ROOT, 'art', '_out', f'look_{s.name}_{v}.png'); bpy.ops.render.render(write_still=True)


def wood_(name, base, dark, light, **kw): return wood(name, base, dark, light, **kw).m


def glaze(name, col, crack='#6f6a5c', worn=.0, vary=.12, rough=.2):
    """fired porcelain: pools of colour, fine crazing, brown at the edges where the glaze ran thin"""
    p = Paint(name); big = p.noise(1.4, detail=5, warp=.5); c = p.mix(p.ramp(big, .3, .7), p.scale(lin(col), .82), p.scale(lin(col), 1.12)); c = p.scale(c, p.math('MULTIPLY_ADD', p.val('part'), vary, 1 - vary * .5))
    v = p.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); p.put(v.inputs['Vector'], p.pos()); v.inputs['Scale'].default_value = 7; k = p.math('MULTIPLY', p.math('SUBTRACT', 1.0, p.ramp(v.outputs['Distance'], .0, .022)), p.ramp(p.noise(1.1, off=12), .40, .6)); c = p.mix(p.math('MULTIPLY', k, .5), c, lin(crack))
    c = p.mix(p.math('MULTIPLY', p.edges(.03), .7), c, lin('#a88a5c')); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), .12, .6), .6), c, p.scale(lin(col), .2)); p.col, p.height, p.depth, p.rough = c, p.math('ADD', p.noise(2.2, detail=2), p.math('MULTIPLY', k, -.2)), .006, rough; return p


def litpaper(name, col, warm, bump=.004, mid=0.0, half=1.4):
    """paper with a lamp behind it: warm in the middle, its own colour toward the ends, fibres, creases, old stains"""
    p = Paint(name); f = p.noise(34, (1, .2, .2), 4); big = p.noise(1.8, detail=5, off=4); z = p.math('ABSOLUTE', p.math('SUBTRACT', p.height_z(), mid)); k = p.math('SUBTRACT', 1.0, p.ramp(z, half * .1, half)); c = p.mix(p.math('MULTIPLY', p.math('MULTIPLY', k, p.ramp(big, .2, .75)), .62), p.scale(lin(col), .9), lin(warm)); c = p.scale(c, p.math('MULTIPLY_ADD', f, .5, .76)); c = p.scale(c, p.math('MULTIPLY_ADD', p.val('part'), .28, .86))
    c = p.mix(p.math('MULTIPLY', p.ramp(p.noise(2.6, detail=6, off=40), .60, .72), .35), c, p.scale(lin(col), .4)); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), .12, .6), .75), c, p.scale(lin(col), .2)); p.col, p.height, p.depth, p.rough = c, p.math('ADD', p.math('MULTIPLY', f, .4), big), bump, .9; return p


def quilt(name, col, bump=.006):
    """felt and padded wool: soft fibres, bobbles, dirt in the seams"""
    p = Paint(name); f = p.noise(48, detail=4, warp=.6); big = p.noise(2.4, detail=5); c = p.scale(p.mix(p.ramp(big, .3, .7), p.scale(lin(col), .76), p.scale(lin(col), 1.1)), p.math('MULTIPLY_ADD', f, .7, .66)); c = p.scale(c, p.math('MULTIPLY_ADD', p.val('part'), .24, .88)); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(dist=.08), .12, .6), .8), c, p.scale(lin(col), .18)); p.col, p.height, p.depth, p.rough = c, f, bump, .95; return p


def turned(f, sx=1.0, sz=1.0, mid=lambda y: (0., 0.)):
    """a hull turned round the Y axis: surf(a, y), a = 0 is up, toward +x"""
    return lambda a, y: Vector((sin(a) * f(y) * sx + mid(y)[0], y, cos(a) * f(y) * sz + mid(y)[1]))


def from_axis(mid=lambda y: (0., 0.)): return lambda p: (p[0] - mid(p[1])[0], 0, p[2] - mid(p[1])[1])


def rib(surf, us, vs, lift, r, mat, seed=0, sides=7, out=None, **kw):
    """a rod that follows a surface through the places (us[k], vs[k])"""
    return tube([surf(u, v) + (normal(surf, u, v, out) * lift if out else Vector((0, 0, 0))) for u, v in zip(us, vs)], r, mat, seed=seed, sides=sides, **kw)
