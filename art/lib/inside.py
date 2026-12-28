"""More tools for things that stand inside the cabin (stage R3): soft cushions, cloth, half logs, glowing parts in many colours, and one palette of paints."""
from studio import *

V = Vector


def glows(items):
    """[(object, '#rrggbb'[, '#rrggbb' at the top])] as one unlit mesh for the part named glow; takes the objects out of the scene"""
    P, N, U, C = [], [], [], []
    for it in items:
        o, a = it[0], it[1]; b = it[2] if len(it) > 2 else a
        ca, cb = (np.zeros(3), np.zeros(3)) if callable(a) else (np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for h in (a, b))          # or a colour for every place
        me = o.data; me.calc_loop_triangles(); L = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('loops', L)
        vi = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
        nr = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get('vector', nr); p = co.reshape(-1, 3)[vi][L]; z = p[:, 2]; t = ((z - z.min()) / max(1e-6, np.ptp(z)))[:, None]
        P.append(p); N.append(nr.reshape(-1, 3)[L]); U.append(np.zeros((len(L), 2))); c = np.clip([a(q) for q in p], 0, 1) if callable(a) else ca * (1 - t) + cb * t; C.append(np.hstack([c, np.ones((len(L), 1))])); bpy.data.objects.remove(o)
    return dict(pos=np.vstack(P), nrm=np.vstack(N), uv=np.vstack(U), col=np.vstack(C))


def plain(kind=None):
    """a material for parts that end up in glows()"""
    return bpy.data.materials.get('plain') or bpy.data.materials.new('plain')


def cushion(size, mat, M=None, seed=0, puff=0.22, wrinkle=0.012, n=9, r=0.45, sag=0.0, grain=None):
    """a stuffed block: round edges, fat in the middle, with creases that run in from the corners"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.0); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n, use_grid_fill=True)
    h = V(size) / 2; k = min(size) * r; R = random.Random(seed); o = V([R.uniform(-50, 50) for _ in range(3)]); a = min(range(3), key=lambda i: size[i]); b, c = [i for i in range(3) if i != a]
    for v in bm.verts:
        u = v.co.copy(); p = V([u[i] * h[i] for i in range(3)]); q = V([max(-(h[i] - k), min(h[i] - k, p[i])) for i in range(3)]); d = p - q
        p = q + d.normalized() * k if d.length > 1e-6 else p; e = max(0, 1 - u[b] ** 2) * max(0, 1 - u[c] ** 2); p[a] *= 1 + puff * (1.6 * e - .35)
        corner = (abs(u[b]) * abs(u[c])) ** 2; ang = math.atan2(u[c], u[b]); p[a] += (wrinkle * (math.sin(ang * 9 + noise.noise(p * 3 + o) * 5) * (.25 + corner) + noise.noise(p * 5 / max(size) + o) * 1.4)) * (1 if u[a] > 0 else -1)
        if sag and u[a] > 0: p[a] -= sag * e
        v.co = p
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, mat, M, seed, grain=grain)


def piping(size, mat, M=None, at_=0.0, rad=0.009, seed=0, r=0.45):
    """the sewn cord round the middle of a cushion that lies flat (thin along z)"""
    k = min(size) * r; hx, hy = size[0] / 2 - k, size[1] / 2 - k; pts = []
    for cx, cy, a0 in ((hx, hy, 0), (-hx, hy, 90), (-hx, -hy, 180), (hx, -hy, 270)):
        for j in range(4): a = math.radians(a0 + j * 30); pts.append((cx + math.cos(a) * k * 1.01, cy + math.sin(a) * k * 1.01, at_))
    return tube(pts + pts[:1], rad, mat, M, seed, sides=5)


def sheet(f, mat, M=None, seed=0, nu=24, nv=24, thick=0.012):
    """a cloth or paper from f(u, v) with u, v 0..1, with a little thickness"""
    bm = bmesh.new(); g = [[bm.verts.new(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = finish(bm, mat, M, seed); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = thick; m.offset = 0; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='s'); return o


def halflog(x0, x1, z, r, mat, seed=0, y=0.0, sides=9, step=0.2, arc=105):
    """the side of a peeled log that is seen from the room (toward -Y)"""
    R = random.Random(seed); n = max(2, int((x1 - x0) / step)); o = V([R.uniform(-50, 50) for _ in range(3)]); bm = bmesh.new(); g = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; rr = r * (1 + .05 * noise.noise(V((x * .9, 0, 0)) + o)); row = []
        for k in range(sides + 1):
            a = math.radians(-90 - arc + 2 * arc * k / sides); q = rr * (1 - .06 * max(0, noise.noise(V((x * 1.3, k * .8, 3)) + o))); row.append(bm.verts.new((x, y + math.sin(a) * q, z + math.cos(a) * q)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for k in range(sides): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    for f in bm.faces: f.normal_update()
    bm.normal_update(); m = min(bm.faces, key=lambda f: f.calc_center_median().y)
    if m.normal.y > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return finish(bm, mat, None, seed, grain='x')


def ring(r, rad, mat, M=None, seed=0, n=32, sides=6, sy=1.0, a0=0, a1=360):
    """a hoop or part of one, lying flat"""
    return tube([(math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r, math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r * sy, 0) for i in range(n + 1)], rad, mat, M, seed, sides=sides)


def leg(x, y, h, mat, seed=0, r=0.03, foot=0.8, lean=(0, 0), z0=0.0):
    """a turned leg from the floor up to h"""
    H = h - z0; pr = [(r * foot, 0), (r * foot * 1.15, .03 * H), (r * .75, .1 * H), (r * .9, .3 * H), (r * 1.25, .62 * H), (r * .85, .7 * H), (r * 1.2, .74 * H), (r * 1.05, .78 * H), (r * 1.3, 1.0 * H)]
    return lathe(pr, mat, at(x + lean[0], y + lean[1], z0, rx=math.degrees(math.atan2(lean[1], H)), ry=-math.degrees(math.atan2(lean[0], H))), seed, sides=10)


def candle(M, wax, h=0.16, r=0.028, seed=0):
    """a candle with a molten rim and runs of wax"""
    P = [lathe([(r * 1.04, 0), (r, .02), (r * .97, h * .8), (r * 1.03, h), (r * .8, h + .003), (r * .5, h - .008), (.004, h - .009)], wax, M, seed, sides=12, rough=.0015), tube([(0, 0, h - .012), (.001, 0, h + .012)], .0022, wick_(), M, sides=4)]
    for k in range(3): a = k * 2.2 + seed; L = h * (.25 + .2 * (k % 2)); P.append(tube([(math.cos(a) * r, math.sin(a) * r, h), (math.cos(a) * r * 1.06, math.sin(a) * r * 1.06, h - L * .6), (math.cos(a) * r * 1.05, math.sin(a) * r * 1.05, h - L)], [.004, .0055, .007], wax, M, k, sides=5))
    return P


def flamelet(M, k=1.0):
    """a candle flame for glows()"""
    return lathe([(.002 * k, 0), (.0085 * k, .012 * k), (.0095 * k, .022 * k), (.006 * k, .04 * k), (.0015 * k, .058 * k)], plain(), M, sides=8)


def wick_(): return (PAINTS.get('wick') or flat('wick', '#241c18', .9)).m


class Pal:
    """the paints of the cabin inside, made when first asked for"""
    make = dict(
        log=lambda n: wood(n, '#a27c56', '#64452c', '#c9a378', bump=.008), clay=lambda n: plaster(n, '#a99a80'), dark=lambda n: wood(n, '#5a4030', '#2c1d15', '#80604a'), oak=lambda n: wood(n, '#8a6442', '#4c3220', '#b48c62'),
        honey=lambda n: wood(n, '#a87b4c', '#6a4527', '#d0a572'), floor=lambda n: wood(n, '#80604a', '#48332a', '#a88468', bump=.005), red=lambda n: wood(n, '#6e3a2a', '#3a1a14', '#955a40'),
        iron=lambda n: iron(n, base='#35312f', rusty=.15), brass=lambda n: iron(n, base='#9a7434', light='#e6c680', rust='#5c4a2c', rusty=.35, metal=.9, bump=.0012), copper=lambda n: iron(n, base='#9a5a38', light='#e2a27a', rust='#4c6656', rusty=.3, metal=.85, bump=.003),
        gold=lambda n: iron(n, base='#b8893a', light='#f2d58c', rust='#7a5a28', rusty=.12, metal=.9, bump=.001), chrome=lambda n: iron(n, base='#8d9096', light='#e2e4e8', rust='#5c5a58', rusty=.1, metal=.95, bump=.0006),
        stone=lambda n: stone(n, '#7f7d7b', '#55524f', '#a3a09a', mossy=False, bump=.006), wax=lambda n: flat(n, '#e6dabd', .5), paper=lambda n: paper(n), black=lambda n: flat(n, '#1c1918', .45), pot=lambda n: clay(n, '#a4633f'), cream=lambda n: clay(n, '#c9bca0', glaze=.6),
        teal=lambda n: clay(n, '#3f6d6c', glaze=.8), navy=lambda n: cloth(n, '#2c3450'), soil=lambda n: stone(n, '#3b2b20', '#221812', '#5a4433', mossy=False), rope=lambda n: wood(n, '#a88c5e', '#6e5636', '#cbb184', bump=.004), bark=lambda n: bark(n, '#6b5444', scale=16, bump=.012, green=.15))

    def __getattr__(self, k):
        return PAINTS[k].m if k in PAINTS else self.make[k](k).m


def plaster(name, col):
    p = Paint(name); a = p.noise(5, detail=5); b = p.noise(40, detail=3); c = p.scale(p.mix(p.ramp(a, .35, .7), p.scale(lin(col), .72), lin(col)), p.math('MULTIPLY_ADD', b, .5, .75))
    p.col, p.height, p.depth, p.rough = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), .15, .7), .7), c, p.scale(lin(col), .35)), p.math('ADD', a, p.math('MULTIPLY', b, .4)), .008, .95; return p


def clay(name, col, glaze=0.0):
    """thrown pottery: turning lines, a paler worn edge; glaze 0..1 makes it shine"""
    p = Paint(name); z = p.noise(26, (.1, .1, 1), 2); big = p.noise(4, detail=4); c = p.scale(p.mix(p.ramp(big, .35, .65), p.scale(lin(col), .78), p.scale(lin(col), 1.12)), p.math('MULTIPLY_ADD', z, .35, .82))
    c = p.mix(p.math('MULTIPLY', p.edges(.008), .5), c, p.mix(.4, lin(col), lin('#e8dcc4'))); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), .15, .7), .6), c, p.scale(lin(col), .25))
    p.col, p.height, p.depth, p.rough = c, z, .002, .85 - .55 * glaze; return p


pal = Pal()
