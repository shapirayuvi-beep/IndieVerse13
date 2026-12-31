"""What people of the neon street wear: a quilted jacket with lines of light, wide trousers, fat shoes and a cartridge on the back. Used by folk_neon.py (the helmet, the knight) and folk_neon3.py
(fox, rabbit, mouse, bear, cube), so that all six bodies one can play wear the same. Call paints() after reset(), and only then import the names."""
from dressed import *

HEART = [(-1, 1), (1, 1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-1, -1), (0, -1), (1, -1), (0, -2)]
S = .0185
V = .0485
def paints():
    global A, B, ink, rubber, white, graph, glass, red, cyan, pink, amber, lime
    A = cloth('dyeA', GREY).m; B = cloth('dyeB', GREY).m; ink = cloth('ink', '#23232f').m; rubber = flat('rubber', '#15151d', .8).m
    white = flat('shellw', '#e6e9f0', .22).m; graph = iron('graph', '#3a3d4d', '#8b90a8', '#22232e', bump=.001, rusty=.12, metal=.6).m; glass = flat('visor', '#090b14', .06).m
    red = flat('stickred', '#ff3f57', .2).m; cyan = flat('cyan', '#3df5ff', .5).m; pink = flat('pink', '#ff4fc3', .5).m; amber = flat('amber', '#ffc35a', .5).m; lime = flat('lime', '#8dffb0', .5).m
HX, HY, HZ_, HC, HN = .172, .164, .152, 1.285, 2.7                                                # the helmet: a soft squared ball
def front(x, z, off=0.0): return -HY * max(.02, 1 - abs(x / HX) ** HN - abs((z - HC) / HZ_) ** HN) ** (1 / HN) - off
def soft_ball(mat, k=1.0, cut=None, seg=64, rows=44):
    bm = bmesh.new(); g = []
    for i in range(rows + 1):
        t = -math.pi / 2 + math.pi * i / rows; row = []
        for j in range(seg):
            a = j / seg * tau; d = np.array([cos(t) * cos(a), cos(t) * sin(a), sin(t)]); q = (abs(d) ** HN).sum() ** (-1 / HN); row.append(bm.verts.new((d[0] * q * HX * k, d[1] * q * HY * k, HC + d[2] * q * HZ_ * k)))
        g.append(row)
    for u, v in zip(g, g[1:]):
        for j in range(seg): bm.faces.new((u[j], u[(j + 1) % seg], v[(j + 1) % seg], v[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, mat, None, 1)
def rounded(u, v, w, h, zc): return u * w * (1 - .16 * v * v), zc + v * h * (1 - .14 * u * u)
def screen(w, h, zc):
    bm = bmesh.new(); g = [[None] * 25 for _ in range(17)]
    for i in range(17):
        for j in range(25): x, z = rounded(j / 12 - 1, i / 8 - 1, w, h, zc); g[i][j] = bm.verts.new((x, front(x, z, .0045), z))
    for i in range(16):
        for j in range(24): bm.faces.new((g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]))
    thicken(bm, .004); return finish(bm, glass, None, 2)
def rim(w, h, zc, r, mat):
    P = [(u, -1) for u in np.linspace(-1, 1, 20)] + [(1, v) for v in np.linspace(-1, 1, 12)[1:]] + [(u, 1) for u in np.linspace(1, -1, 20)[1:]] + [(-1, v) for v in np.linspace(1, -1, 12)[1:]]
    out = []
    for u, v in P: x, z = rounded(u, v, w, h, zc); out.append((x, front(x, z, .004), z))
    return tube(out, r, mat, sides=8)
def pixels(cells, size, x0, z0, mat, face=front, off=.0095):
    P = []
    for i, k in cells:
        x, z = x0 + i * size, z0 + k * size; turn = math.degrees(math.atan2(x, .22)); P.append(slab((size * .86, .005, size * .86), mat, at(x, face(x, z, off), z, rz=turn), cuts=(0, 0, 0), edge=.0012, rough=0, segs=1))
    return join(P)
def cubes(F, name, cells, bones, tint=0, size=V, share=1.0, mats=None, gap=.985, low_edge=0):
    """cells: (x, y, z, material). The dense ones have soft edges, the light ones are plain boxes"""
    hi, lo = [], []
    for i, (x, y, z, m) in enumerate(cells):
        k = gap * (1 - .012 * ((i * 7) % 3)); hi.append(slab((size * k,) * 3, m, at(x, y, z), seed=i, cuts=(0, 0, 0), edge=size * .09, rough=0, segs=2)); lo.append(slab((size * k,) * 3, m, at(x, y, z), seed=i, cuts=(0, 0, 0), edge=0, rough=0))
    return F.add(name, join(hi), bones, 0, tint, share=share, low=join(lo))
def hull(nx, ny, nz, c, keep, mat, size=V):
    out = []
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                if 0 < i < nx - 1 and 0 < j < ny - 1 and 0 < k < nz - 1: continue
                m = keep(i, j, k)
                if m is not False: out.append((c[0] + (i - (nx - 1) / 2) * size, c[1] + (j - (ny - 1) / 2) * size, c[2] + k * size, mat(i, j, k) if m is True else m))
    return out
def clothes(F):
    """everything below the neck, as a list of names. The jacket takes the first dye, collar and hood the second"""
    def quilt(z0, z1, n, base, mat, puff=.013):
        """a jacket filled with down: soft rolls all round"""
        b = curve(base, 60); P = []
        for i in range(n * 6 + 1):
            z = z0 + (z1 - z0) * i / (n * 6); r = [np.interp(z, b[:, 0], b[:, c]) for c in (1, 2, 3)]; p = puff * abs(sin(math.pi * i / 6)) ** .6; P.append((z, r[0] + p, r[1] + p, r[2]))
        return shell(P, mat, .0035, 13, gather=z0, seed=4, rows=len(P) * 2, wall=.02)
    jk = F.add('jacket', join([quilt(.52, 1.0, 5, [(.5, .205, .19, 0), (.6, .205, .19, -.004), (.76, .2, .18, -.01), (.9, .188, .158, -.006), (1.0, .15, .12, 0)], A), shell([(.985, .152, .124, 0), (1.03, .124, .112, .002), (1.07, .108, .106, .006)], A, .0, 9, gather=1, seed=2, rows=20, wall=.012)]), 'torso', 1300, 1)
    hem = F.add('hem', join([shell([(.485, .196, .182, 0), (.5, .204, .19, 0), (.525, .204, .19, 0), (.54, .198, .184, 0)], ink, .0, 9, gather=.5, seed=2, rows=16, wall=.012), tube(curve([(0, -.216, .52, 0), (0, -.218, .7, 0), (0, -.206, .86, 0), (0, -.15, 1.0, 0)], 24)[:, :3].tolist(), .01, ink, sides=8)]), 'torso', 420)
    collar = F.add('collar', shell([(1.02, .138, .13, .004), (1.05, .152, .146, .006), (1.085, .158, .154, .01), (1.115, .148, .146, .012), (1.13, .13, .13, .012)], B, .004, 7, gather=1.0, seed=3, open_=True, rows=30), 'chest', 420, 2)
    hood = F.add('hood', blob([((.13, .06, .06), (0, .165, 1.045)), ((.105, .07, .075), (0, .185, .985)), ((.05, .05, .05), (.115, .11, 1.055)), ((.05, .05, .05), (-.115, .11, 1.055))], B, .008, 4), 'chest', 420, 2)
    lines = F.add('lines', join([tube(onto([(s * .1, -.2, .54), (s * .105, -.2, .7), (s * .1, -.17, .86), (s * .085, -.13, .97)], F.dense('jacket'), .003), .0055, cyan, sides=6) for s in (-1, 1)] + [tube([(cos(a) * .208, sin(a) * .194, .512) for a in [k / 48 * tau for k in range(49)]], .0045, pink, sides=6)]), 'torso', 460, 3, share=.5)
    sl = arms(F, 'sleeve', A, 1, cuff=ink, r=(.082, .076, .066), cuffw=.004)
    band = [F.add('band' + q, tube([(s * .262 + cos(a) * .082, .004 + sin(a) * .082, .815 + s * cos(a) * .022) for a in [k / 24 * tau for k in range(25)]], .006, cyan, sides=6), 'upper' + q, 110, 3, share=.5) for q, s in (('L', 1), ('R', -1))]
    hd = hands(F, 'glove', ink, furred=False, k=1.05)
    tr = legs(F, 'cargo', ink, 0, r=(.108, .102, .092), end=.16); pk = [F.add('pocket' + q, slab((.03, .095, .11), ink, at(s * .2, -.004, .36, ry=s * 3), cuts=(1, 2, 2), edge=.01, segs=3, seed=3), 'thigh' + q, 90) for q, s in (('L', 1), ('R', -1))]
    def sneakers():
        out = []
        for q, s in (('L', 1), ('R', -1)):
            x = s * .114; o = blob([((.068, .074, .078), (x, .014, .125)), ((.07, .088, .056), (x, .0, .082)), ((.07, .092, .05), (x + s * .006, -.08, .07), 0, 0, -s * 7), ((.062, .055, .044), (x + s * .012, -.135, .064))], white, .007, 4)
            def sole(z, th, mat, k=1.0):
                bm = bmesh.new(); a = [bm.verts.new((x + s * .006 * (1 - sin(t)) + (.074 + .005 * (sin(t) < 0)) * k * cos(t), -.05 + .144 * k * sin(t), z)) for t in [i / 32 * tau for i in range(32)]]; bm.faces.new(a); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=th); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, mat, None, 2, smooth=False)
            out.append(F.add('shoe' + q, join([o, sole(.03, .03, rubber), sole(.052, .012, white, 1.0), slab((.07, .03, .07), A, at(x + s * .002, -.062, .135, rx=38), cuts=(2, 1, 2), edge=.01, segs=2)] + [tube([(x - .03, -.082 - .02 * i, .128 - .014 * i), (x, -.094 - .02 * i, .133 - .014 * i), (x + .03, -.082 - .02 * i, .128 - .014 * i)], .0055, B, sides=5) for i in range(3)]), 'foot' + q, 460, 0)); out.append(F.add('sole' + q, sole(.039, .009, cyan, 1.012), 'foot' + q, 90, 3, share=.4))
        return out
    sh = sneakers()
    cart = [F.add('cart', join([slab((.25, .075, .27), graph, at(0, .245, .82), cuts=(3, 1, 3), edge=.016, segs=3, rough=.0008), slab((.2, .085, .03), graph, at(0, .245, .675), cuts=(2, 1, 0), edge=.006, rough=0)] + [slab((.012, .083, .06), rubber, at(x, .247, .93), cuts=(0, 0, 0), edge=.003, rough=0) for x in (-.1, -.075, -.05, .05, .075, .1)] + [strap([(s * .09, .2, .98), (s * .115, .06, 1.075), (s * .12, -.07, 1.05), (s * .13, -.16, .93), (s * .16, -.12, .78), (s * .185, .04, .72), (s * .12, .2, .73)], .034, rubber, .012) for s in (-1, 1)]), 'chest', 800)]
    back = lambda x, z, off: .284 + off
    label = [F.add('label', join([pixels(HEART, .024, 0, .8, pink, back, .004), tube([(-.095, .287, .715), (.095, .287, .715), (.095, .287, .895), (-.095, .287, .895), (-.095, .287, .715)], .004, cyan, sides=5)]), 'chest', 230, 3, share=.6)]
    return [jk, hem, collar, hood, lines] + sl + band + hd + tr + pk + sh + cart + label
