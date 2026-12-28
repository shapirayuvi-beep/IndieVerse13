"""What the houses of every city share (stage R9): a set of bays with their far cards, windows, shutters, roofs of slate or tile, bent and skewed pieces."""
from town import *


class Bays:
    """collects the pieces of a city. mats: frame, shut, glass (materials the windows are made of)"""
    def __init__(self, pre, **mats): self.pre, self.made, self.far, self.holes = pre, [], [], []; self.__dict__.update(mats)

    def add(self, nm, P, parts=None, high=None, card=None, back=True, **tags):
        """card: (x0, x1, z0, z1) or a list of corners makes the far card; back: throw away what looks into the wall"""
        o = join(windows_in(P, self.holes)) if isinstance(P, list) else P; parts = parts or {}; nm = self.pre + nm
        if back: o = strip(o, lambda c, n: n.y > .85 and c.y > -.02)
        self.made.append((nm, o, high, parts, dict(dict(size=4), **tags)))
        if card: li = isinstance(card, list); x = [c[0] for c in card] if li else card[:2]; self.far.append(('f' + nm, high or o, min(x), max(x), *((0, 1) if li else card[2:]), card if li else None, {k: v for k, v in parts.items() if k == 'glow'}, dict(size=30)))

    def free(self, nm, P, parts=None, low=None, real=None, **tags):
        """a thing seen from all sides; low and real: the light and the dense form of the same part"""
        if real: b = join(P); h = join([dup(b)] + real); self.made.append((self.pre + nm, join([b] + low), h, parts or {}, dict(dict(size=4), **tags))); return
        self.made.append((self.pre + nm, join(P), None, parts or {}, dict(dict(size=4), **tags)))

    def casement(self, x, z, w, h, seed=0, m=None, bars=(1, 2), y=0.0, t=.075):
        """a window in its frame: glass 6 cm deep, small bars"""
        m = m or self.frame; self.holes.append((x, z, w, h)); b = lambda *a: beam(*a, edge=.008, cuts=(0, 0, 0))
        return [box(w, .02, h, self.glass, x, y + .06, z)] + [b(t, .1, h + .1, m, x + s * (w / 2 + .01), y, z - .05, seed + s) for s in (-1, 1)] + [b(w + .1, .1, t, m, x, y, z - .07, seed + 3), b(w + .1, .1, t, m, x, y, z + h - .01, seed + 4)] \
            + [box(.04, .05, h, m, x - w / 2 + w * n / (bars[0] + 1), y + .02, z, seed + 5) for n in range(1, bars[0] + 1)] + [box(w, .045, .035, m, x, y + .02, z + h * n / (bars[1] + 1), seed + 6) for n in range(1, bars[1] + 1)]

    def shutters(self, x, z, w, h, seed=0, m=None, open_=6, sides=(-1, 1), hang=0):
        """hang: degrees by which the last one has slipped from its hinge"""
        m = m or self.shut; P = []
        for s in sides:
            M = at(x + s * (w / 2 + .06), -.05, z) @ at(rz=-s * open_) @ at(ry=hang if s == sides[-1] else 0); sw = w * .44
            P += [beam(sw, .035, h, m, s * sw / 2, 0, 0, seed + s, M, .006, cuts=(0, 0, 0))] + [box(sw * .92, .02, .07, m, s * sw / 2, -.026, h * q, seed + 2, M) for q in (.12, .8)]
        return P

    def save(self, setname, size=2048, far_size=1024, **kw):
        for m in self.made: print('tris', m[0], tri_count(m[1]), m[2] and tri_count(m[2]))
        town(self.made, setname, size, self.far, far_size, **kw)


def turn(P, x, z, deg):
    """pieces leaning round the point (x, z) of the wall"""
    M = at(x, 0, z) @ at(ry=deg) @ at(-x, 0, -z)
    for o in P: o.data.transform(M)
    return P


def bend(o, k, z0=0.0, axis=0, p=2):
    """a thing that grew or sank crooked: it leaves the upright more and more above z0"""
    for v in o.data.vertices: v.co[axis] += k * max(0, v.co.z - z0) ** p
    o.data.update(); return o


def slates(w, L, n, mat, seed=0, sag=.03, thick=.022, tw=.3, lost=.03, moss=.4):
    """a slope of real slates for baking: square tongues with a clipped corner, slipped, cracked or gone; for tilecourse() as its light mesh"""
    R = random.Random(seed); s = L / n; m = round(w / tw); tw = w / m; P = [box(w, .02, L, mat, 0, .01, 0, 9)]
    for j in range(n):
        for i in range(m + (j % 2)):
            if R.random() < lost: continue
            x0, x1 = max(-w / 2, -w / 2 + tw * (i - .5 * (j % 2))) + .006, min(w / 2, -w / 2 + tw * (i + 1 - .5 * (j % 2))) - .006; c = R.uniform(.0, .06) if R.random() < .4 else .012; z0 = j * s + R.uniform(-.02, .012); z1 = min(L + .02, z0 + s * 1.6); sk = R.uniform(-.02, .02) if R.random() < .25 else 0
            if x1 - x0 < .05: continue
            q = [(x0 + c, z0), (x1 - c * .4, z0 + sk), (x1, z0 + c), (x1, z1), (x0, z1), (x0, z0 + c)]; bm = bmesh.new(); dy = sag * noise.noise(V((((x0 + x1) / 2 / w + .5) * 3.6 + seed, j * .35, 1))); t = R.uniform(-.008, .008)
            f = [bm.verts.new((px, dy - thick - .018 + (pz - j * s) / s * .02 + t * (px - x0) / tw, pz)) for px, pz in q]; b = [bm.verts.new((v.co.x, v.co.y + thick, v.co.z)) for v in f]; bm.faces.new(f)
            for a, k in zip(range(6), (1, 2, 3, 4, 5, 0)): bm.faces.new((f[a], b[a], b[k], f[k]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(setmoss(finish(bm, mat, None, seed * 1000 + j * 40 + i, smooth=False), moss * R.random()))
    return join(P)


def triangle(hw, ht, mat, seed=270, wob=.01):
    """the wall of a gable"""
    bm = bmesh.new(); xs = np.linspace(-hw, hw, 9); b = [bm.verts.new((x, noise.noise(V((x, 0, 3))) * wob, 0)) for x in xs]; t = [bm.verts.new((x, noise.noise(V((x, 2, 3))) * wob, max(.001, (hw - abs(x)) * ht / hw))) for x in xs]
    for i in range(8): bm.faces.new(list(dict.fromkeys((b[i], b[i + 1], t[i + 1], t[i]))))
    o = finish(bm, mat, None, seed, smooth=False); o['wall'] = 1; return o


def verge(L, mat, f, m=24, t=.05):
    """a board along the slope of a gable; f(t) = how far its lower edge hangs"""
    bm = bmesh.new(); prev = None
    for k in range(m + 1):
        z = L * k / m; low = -f(k / m); v = [bm.verts.new(p) for p in ((-t, .05, z), (-t, low, z), (.0, low, z), (.0, .05, z))]
        if prev:
            for a in range(4): bm.faces.new((prev[a], prev[(a + 1) % 4], v[(a + 1) % 4], v[a]))
        prev = v
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, mat, None, 330, smooth=False)


def hatted(hat, mat, M, seed=390, sides=16, rows=17, tw=.24, bendk=0.0):
    """a pointed round roof: (its light mesh, the same with every slate on it)"""
    hl = lathe(hat, mat, None, seed, sides, .01); R = random.Random(seed); hh = [dup(hl)]; T = np.linspace(0, 1, len(hat)); rr, zz = [h[0] for h in hat], [h[1] for h in hat]
    for j in range(rows):
        t = j / rows; s, z, s2, z2 = np.interp(t, T, rr), np.interp(t, T, zz), np.interp(min(1, t + 1.7 / rows), T, rr), np.interp(min(1, t + 1.7 / rows), T, zz); m = max(6, int(tau * s / tw)); an = math.degrees(math.atan2(s - s2, z2 - z)); L = math.hypot(s - s2, z2 - z)
        for k in range(m): hh.append(setmoss(slab((tau * s / m * .95, .03, L), mat, at(rz=(k + .5 * (j % 2)) / m * 360) @ at(0, -s - .015, z) @ at(rx=-an) @ at(0, 0, L / 2), 400 + j * 50 + k, (0, 0, 0), .006, .003, segs=1), .4 * R.random()))
    for o in [hl] + hh:
        if bendk: bend(o, bendk, 0)
        o.data.transform(M)
    return hl, hh


def wheel(x, y, z, r, m, hub, fe, seed=0, rz=0, n=8, ry=0):
    """a cart's wheel standing in the plane y"""
    M = at(x, y, z, rz=rz, ry=ry); return [ring(r, .035, m, M @ at(rx=90), seed, 18, 5), lathe([(0, -.07), (.07, -.07), (.07, .07), (0, .07)], hub, M @ at(rx=90), seed, 8)] + [tube([(0, 0, 0), (cos(tau * i / n) * r, 0, sin(tau * i / n) * r)], .02, m, M, seed + i, 4) for i in range(n)] + [ring(r + .035, .014, fe, M @ at(rx=90), seed, 18, 4)]


def shrine_steps(st, top, seed=0):
    """the three round steps under every hidden game: 3.2, 2.6 and 2.0 m, each .25 m high"""
    P = []
    for j, (r, z, h) in enumerate(((3.2, 0, .25), (2.6, .25, .25), (2.0, .5, .25))):
        n = (16, 13, 10)[j]; P += [slab((tau * (r - .3) / n * 1.06, .62, h - .012), st, at(rz=(i + .5 * (j % 2)) / n * 360) @ at(0, -(r - .31), z + h / 2), seed + j * 30 + i, (1, 0, 0), .03, .012, segs=1) for i in range(n)]
    return P + [lathe([(1.7, .5), (1.7, .742), (0, .748)], top, None, 3, 20)]


def round_tower(st, r=1.75, h=6.0, taper=.025, n=11, seed=0, course=.52, chips=.03):
    """a tower of real blocks"""
    P = []; m = round(h / course); s = h / m
    for j in range(m):
        q = r - taper * j; P += [slab((tau * q / n * .97, .4, s - .012), st, at(0, 0, s * (j + .5)) @ at(rz=(i + .5 * (j % 2)) / n * 360) @ at(0, -q + .18, 0), seed + j * 20 + i, (0, 0, 0), .03, .014, segs=1, chips=chips) for i in range(n)]
    return P


def gate_arch(st, seed=0, hw=5.1, spring=4.6, rise=2.9, ys=(-1.15, 1.15), n=17, k=.84):
    """the ring of blocks over a town gate 8 m wide, seen from both sides"""
    return [slab((.62 * 17 / n, .5, k), st, at(-cos(a) * hw, y, spring + sin(a) * rise) @ at(ry=math.degrees(math.atan2(-cos(a) * hw / 26, sin(a) * rise / 8.4))), seed + i, (0, 0, 0), .035, .014, segs=1, chips=.03) for y in ys for i in range(n) for a in (pi * (i + .5) / n,)]


def underside(mat, hw=4.7, spring=4.6, rise=2.65, d=2.4, seed=0, n=16):
    """the vault inside a gate"""
    bm = bmesh.new(); g = [[bm.verts.new((-cos(pi * i / n) * hw, y, spring + sin(pi * i / n) * rise)) for y in (-d / 2, 0, d / 2)] for i in range(n + 1)]
    for a, b in zip(g, g[1:]):
        for k in range(2): bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    o = finish(bm, mat, None, seed, smooth=False)
    if sum(p.normal.z * p.area for p in o.data.polygons) > 0: o.data.flip_normals()
    return o


def limbs(R, p, d, r, L, mat, P, tips, depth=0, most=4, twist=.35, kids=(2, 3), droop=0.0, sides=(9, 7, 5, 4, 3), shrink=.62):
    """a tree without leaves: each limb a bent tube that forks; tips collects the ends (place, direction, depth)"""
    n = 5; pts, rad = [V(p)], [r]; d = V(d).normalized()
    for i in range(n):
        d = (d + V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.55, .75) - droop * depth)) * twist).normalized(); pts.append(pts[-1] + d * L / n); rad.append(r * (1 - .42 * (i + 1) / n))
    P.append(tube([tuple(q) for q in pts], rad, mat, None, R.randrange(999), sides[min(depth, len(sides) - 1)], .012 * (depth < 2)))
    if depth >= most: tips.append((pts[-1], d, depth)); return
    for i in range(R.randint(*kids)):
        j = n if i == 0 else R.randint(2, n - 1); s = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.1, .8))).normalized(); limbs(R, pts[j], d * .55 + s * .75, rad[j] * (.8 if i == 0 else shrink), L * R.uniform(.6, .85), mat, P, tips, depth + 1, most, twist, kids, droop, sides, shrink)
    if depth > 1: tips.append((pts[3], d, depth))


def ashlar(w, h, mat, holes=(), course=.5, wide=(.55, 1.1), d=.05, y=0.0, z0=0.0, seed=0, edge=.03, chips=.03, x0=0.0, gap=.034):
    """courses of squared blocks that stop at every hole (x, z, width, height); for baking onto a flat wall"""
    R = random.Random(seed); P = []; m = max(1, round(h / course)); s = h / m
    for j in range(m):
        a, b = z0 + j * s, z0 + (j + 1) * s; free = [(-w / 2, w / 2)]
        for hx, hz, hw, hh in holes:
            if a < hz + hh - .06 and b > hz + .06: free = [q for l, r in free for q in ((l, min(r, hx - hw / 2)), (max(l, hx + hw / 2), r)) if q[1] - q[0] > .06]
        for l, r in free:
            x = l; first = True
            while r - x > .05:
                t = R.uniform(*wide) * (.6 if first and j % 2 else 1); first = False; t = r - x if r - x < t + wide[0] * .5 else t; P.append(slab((t - gap, d * 2, s - gap), mat, at(x0 + x + t / 2, y + R.uniform(-.012, .012), (a + b) / 2), seed + len(P), (0, 0, 0), edge, .012, segs=1, chips=chips)); x += t
    return P


def merlons(n, w, mat, seed=0, h=.75, d=.34, y=0.0, z=0.0, cap=None):
    """the teeth of a battlement, n of them in w metres"""
    t = w / n; P = []
    for i in range(n): x = -w / 2 + t * (i + .5); P += [bar(t * .56, d, h, mat, x, y, z, seed + i, .03, None, (0, 0, 0), .012, segs=1)] + ([bar(t * .64, d + .1, .1, cap, x, y, z + h - .02, seed + 30 + i, .025, None, (0, 0, 0), .008, segs=1)] if cap else [])
    return P


def hanging(w, h, mat, M=None, seed=0, tails=2, wave=.05):
    """a banner: cloth on a rod with a swallow tail, front to -Y, its top edge at z 0"""
    def f(u, v): x = (u - .5) * w; e = h * (1 - .22 * (1 - abs(math.cos(u * pi * tails / 1.0))) ) ; return (x, wave * sin(u * 9 + v * 4 + seed) * v, -v * e)
    o = sheet(f, mat, nu=10, nv=7, thick=.012); P = [o, tube([(-w / 2 - .1, 0, .02), (w / 2 + .1, 0, .02)], .025, pal.iron, sides=6)] + [ball((.045, .045, .045), pal.brass, at(s * (w / 2 + .12), 0, .02), 2, 7) for s in (-1, 1)]
    if M is not None: [q.data.transform(M) for q in P]
    return P
