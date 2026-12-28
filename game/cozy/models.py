"""Low-poly models built in code: the ship, the sword, trees, houses, kiosks..."""
import math
import numpy as np
from . import geo, organic
from .geo import Builder, box, cone, cylinder, blob, octa, prism_roof, torus, disc, rot_x, rot_y, rot_z
from .data import c as hexc


def lathe(profile, n=14):
    """profile: list of (radius, y) from back to front; returns verts/faces revolved around Y (forward)."""
    v, f = [], []
    for (r, y) in profile:
        for i in range(n):
            a = i / n * math.tau
            v.append((r * math.cos(a), y, r * math.sin(a)))
    for k in range(len(profile) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
    return v, f


# ---------------- ship ----------------
def ship():
    """A small, round, home-made ship: copper and cream hull, glass bubble, brass ring, three legs.
    Forward is +Y, up is +Z."""
    b = Builder()
    cream, copper, teal, dark, brass = hexc('#efe3c8'), hexc('#c46a3a'), hexc('#3f8f8a'), hexc('#3b2f3a'), hexc('#e2b04a')
    prof = [(0.0, -2.2), (0.9, -2.15), (1.35, -1.6), (1.55, -0.6), (1.5, 0.4), (1.25, 1.3), (0.8, 2.1), (0.0, 2.5)]
    v, f = lathe(prof, 16)
    V = np.array(v); V[:, 2] *= 0.82
    rng = np.random.default_rng(4)
    # stripe colours: alternate copper bands
    for k, face in enumerate(f):
        band = k // 16
        col = copper if band in (1, 4) else cream
        b.add(V, [face], col, jitter=0.03, rng=rng)
    # glass bubble cockpit
    bv, bf = blob(0.95, 2, seed=2, squash=0.85)
    bv = np.array(bv); bv[:, 2] = np.abs(bv[:, 2])
    b.add(bv, bf, hexc('#9fe6ea'), o=(0, 0.6, 0.85))
    # brass ring
    tv, tf = torus(1.95, 0.12, 32, 6)
    b.add(tv, tf, brass, M=rot_x(math.radians(8)), o=(0, -0.3, 0.05), fix=False)
    # fins
    for s in (-1, 1):
        fv = [(s * 1.3, -1.4, -0.1), (s * 2.6, -2.2, -0.5), (s * 2.5, -2.6, -0.4), (s * 1.3, -2.1, 0.1), (s * 1.3, -1.4, 0.1), (s * 1.3, -2.1, -0.1)]
        b.add(fv, [(0, 1, 2, 3), (4, 3, 2, 1), (0, 4, 1)], teal)
    # tail fin
    b.add([(0, -1.6, 0.9), (0, -2.6, 2.1), (0, -2.9, 2.0), (0, -2.4, 0.8), (0.08, -2.0, 1.2), (-0.08, -2.0, 1.2)], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (0, 1, 5), (1, 2, 5), (2, 3, 5)], teal, fix=False)
    # legs
    for a in (90, 210, 330):
        ra = math.radians(a)
        lx, ly = math.cos(ra) * 1.1, math.sin(ra) * 1.1 - 0.2
        lv, lf = cylinder(0.09, 1.3, 6)
        M = rot_y(math.cos(ra) * 0.35) @ rot_x(-math.sin(ra) * 0.35)
        b.add(lv, lf, dark, M=M, o=(lx, ly, -1.9))
        pv, pf = disc(0.3, 8, 0, 0.1)
        b.add(pv, pf, dark, o=(lx * 1.25, ly * 1.25, -1.95))
    # engine bell
    ev, ef = cone(0.45, 0.5, 12, 0, r2=0.62)
    b.add(ev, ef, hexc('#8a7a72'), M=rot_x(math.radians(90)), o=(0, -2.1, 0))
    return b.node('ship')


def flame():
    b = Builder()
    v, f = cone(0.55, 1.8, 10)
    b.add(v, f, (1.0, 0.62, 0.25), M=rot_x(math.radians(-90)))
    v, f = cone(0.3, 1.1, 8)
    b.add(v, f, (1.0, 0.92, 0.6), M=rot_x(math.radians(-90)), o=(0, 0.05, 0))
    return b.node('flame')


def sword():
    """A hero sword, original design: pale blade, brass guard, wrapped grip, violet gem. Blade points +Z."""
    b = Builder()
    v, f = box(0.16, 0.05, 2.4, 0.35); b.add(v, f, hexc('#dfe6ee'))
    v, f = octa(0.09, 0.4, 2.7); b.add(v, f, hexc('#dfe6ee'))
    v, f = box(0.9, 0.16, 0.14, 0.22); b.add(v, f, hexc('#e2b04a'))
    v, f = cylinder(0.07, 0.6, 6, -0.4); b.add(v, f, hexc('#5a3a2a'))
    v, f = blob(0.12, 1, seed=9, z0=-0.45); b.add(v, f, hexc('#b9a4ff'))
    v, f = octa(0.07, 0.18, 0.2); b.add(v, f, hexc('#b9a4ff'), M=rot_x(math.radians(90)), o=(0, -0.1, 0.29))
    return b.node('sword')


def hero_sword():
    """Game Match sword, original design: steel blade with a glowing rune edge, winged brass guard, violet gem. Blade points +Z."""
    from panda3d.core import NodePath
    root = NodePath('hero-sword')
    b = Builder(); g = Builder()
    v, f = box(0.2, 0.06, 2.5, 0.35); b.add(v, f, hexc('#cfd8e3'))
    v, f = octa(0.11, 0.5, 2.75); b.add(v, f, hexc('#cfd8e3'))
    v, f = box(0.05, 0.075, 2.3, 0.45); g.add(v, f, hexc('#8ff6ff'))  # glowing fuller
    for k in range(5):
        v, f = octa(0.035, 0.08, 0.7 + k * 0.38); g.add(v, f, (1.0, 0.9, 0.6), o=(0, -0.045, 0))
    for sgn in (-1, 1):  # winged guard
        v, f = box(0.5, 0.16, 0.14, 0.2); b.add(v, f, hexc('#e2b04a'), M=rot_y(sgn * 0.35), o=(sgn * 0.24, 0, 0))
        v, f = octa(0.1, 0.32, 0.0); b.add(v, f, hexc('#e2b04a'), M=rot_y(sgn * 1.2), o=(sgn * 0.5, 0, 0.3))
    v, f = cylinder(0.075, 0.6, 7, -0.4); b.add(v, f, hexc('#4a2e22'))
    for k in range(4):
        v, f = cylinder(0.085, 0.04, 7, -0.35 + k * 0.14); b.add(v, f, hexc('#e2b04a'))
    v, f = blob(0.12, 1, seed=9, z0=-0.47); b.add(v, f, hexc('#e2b04a'))
    v, f = octa(0.09, 0.22, 0.18); g.add(v, f, hexc('#c9a8ff'), M=rot_x(math.radians(90)), o=(0, -0.11, 0.29))
    root.attachNewNode(b.node('blade'))
    gl = root.attachNewNode(g.node('glow')); gl.setLightOff(1)
    return root.node()


_SHAPES = {}


def _place(b, M, o, rng, s, key, make, variants=4, tint=0.07):
    """put one of a few ready-made variants of a shape at basis M and origin o, scaled by s and tinted a little"""
    q = key + (int(rng.integers(variants)),)
    if q not in _SHAPES:
        _SHAPES[q] = make(q[-1])
    p = _SHAPES[q]
    c = p.C.copy(); c[:, :3] *= rng.uniform(1 - tint, 1 + tint)
    b.soft(p.V * s, p.F, c, N=p.N, M=M, o=o)


def _key(name, *cols):
    return (name,) + tuple(tuple(np.round(np.asarray(c, float), 3)) if c is not None else None for c in cols)


BARK = (0.38, 0.27, 0.19)
ROOTED = 0.97             # 4th colour channel: the foot of a plant, which the wind in look.py leaves alone


# ---------------- props: each adds into a Builder at a basis M (columns x,y,up) and origin o ----------------
def pine(b, M, o, rng, s=1.0, col=(0.22, 0.42, 0.26), trunk=BARK):
    _place(b, M, o, rng, s, _key('pine', col, trunk), lambda i: organic.pine(col, trunk, i * 7 + 1))


def broadleaf(b, M, o, rng, s=1.0, col=(0.4, 0.55, 0.28), trunk=BARK, blossom=None):
    _place(b, M, o, rng, s, _key('broadleaf', col, trunk, blossom), lambda i: organic.broadleaf(col, trunk, i * 7 + 2, blossom), 5)


def young(b, M, o, rng, s=1.0, col=(0.5, 0.62, 0.3), trunk=BARK):
    _place(b, M, o, rng, s, _key('young', col, trunk), lambda i: organic.young(col, trunk, i * 7 + 3))


def willow(b, M, o, rng, s=1.0, col=(0.5, 0.64, 0.34), trunk=BARK):
    _place(b, M, o, rng, s, _key('willow', col, trunk), lambda i: organic.willow(col, trunk, i * 7 + 4), 3)


def lollipop(b, M, o, rng, s=1.0, col=(0.36, 0.66, 0.34), trunk=BARK):
    _place(b, M, o, rng, s, _key('lollipop', col, trunk), lambda i: organic.lollipop(col, trunk, i * 7 + 5))


def bush(b, M, o, rng, s=1.0, col=(0.35, 0.5, 0.3), top=None):
    def make(i):
        r = np.random.default_rng(i + 40)
        q = [(0, 0, 0.28, 0.62, 0.72)] + [(math.cos(a) * 0.55, math.sin(a) * 0.55, 0.16, r.uniform(0.36, 0.5), 0.75) for a in r.uniform(0, 1) + np.array([0, 2.3, 4.2])]
        return organic.crown(q, col, i, top=top, bend=0.45)
    _place(b, M, o, rng, s, _key('bush', col, top), make)


def mound(b, M, o, rng, s=1.0, col=(0.5, 0.42, 0.7)):
    """a low cushion of moss"""
    _place(b, M, o, rng, s, _key('mound', col), lambda i: organic.crown([(0, 0, 0, 0.9, 0.34), (0.62, 0.25, -0.04, 0.55, 0.36), (-0.3, 0.6, -0.04, 0.48, 0.38)], col, i + 9, bend=0.2, rough=0.04))


def rock_group(b, M, o, rng, s=1.0, col=(0.45, 0.42, 0.4), moss=None):
    """a big boulder leaning on a smaller one, with a few pebbles: rocks that look placed, not sprinkled"""
    def make(i):
        r = np.random.default_rng(i + 60); a = r.uniform(0, math.tau); c = np.asarray(col, float)
        parts = [organic.moved(organic.boulder(c, i * 3 + 1, 4, 0.78, moss=moss), 0, 0, 0.18, R=rot_x(r.uniform(-0.2, 0.2))),
                 organic.moved(organic.boulder(c * 1.08, i * 3 + 2, 3, 0.7, moss=moss), math.cos(a) * 1.05, math.sin(a) * 1.05, 0.02, k=0.6)]
        for j in range(4):
            a2 = a + r.uniform(-1.6, 1.6); d = r.uniform(1.3, 2.1)
            parts.append(organic.moved(organic.boulder(c * r.uniform(0.9, 1.1), i * 9 + j, 2, 0.65, cuts=2), math.cos(a2) * d, math.sin(a2) * d, 0.04, k=r.uniform(0.13, 0.26)))
        return organic.merge(parts)
    _place(b, M, o, rng, s, _key('rock_group', col, moss), make)


def rock(b, M, o, rng, s=1.0, col=(0.45, 0.42, 0.4), moss=None):
    _place(b, M, o, rng, s * 0.8, _key('rock', col, moss), lambda i: organic.moved(organic.boulder(col, i + 80, 3, 0.7, moss=moss), 0, 0, 0.12), 6)


def bulb_plant(b, M, o, rng, s=1.0, col=(0.55, 0.95, 1.0), stem=(0.25, 0.3, 0.45)):
    """an alien plant: curved stalks, each ending in a plump bulb that is brighter toward its top, in two small leaves"""
    def make(i):
        r = np.random.default_rng(i + 20); parts = []; c = np.asarray(col, float); st = np.asarray(stem, float)
        for k in range(3):
            a = k * 2.1 + r.uniform(-0.4, 0.4); h = r.uniform(1.0, 1.9) * (1.0 if k else 1.15)
            p = organic._arc(h, r.uniform(0.3, 0.7), a, n=5)
            parts.append(organic.tube(p, [0.06, 0.05, 0.04, 0.035, 0.035], st, n=6, tip=False, mat=organic.PLAIN))
            t = organic.turned([(0, -0.1), (0.15, -0.06), (0.23, 0.12), (0.2, 0.32), (0.08, 0.48), (0, 0.52)],
                               [st, st * 1.1, c * 0.55, c * 0.82, c * 0.98, mix_white(c, 0.35)], n=9, crisp=2.0)
            parts.append(organic.moved(t, *p[-1]))
        for k in range(4):
            v, f = organic.leaf_blade(0.7, 0.13, 0.8, 4)
            R = rot_z(k * 1.57 + r.uniform(-0.3, 0.3))
            n = geo.vertex_normals(v, f)
            parts.append(organic.moved(organic.Shape(v, f, n, np.broadcast_to(st * 1.5, v.shape)), 0, 0, 0, R))
            parts.append(organic.moved(organic.Shape(v, f[:, ::-1], -n, np.broadcast_to(st * 1.1, v.shape)), 0, 0, 0, R))
        return organic.merge(parts)
    _place(b, M, o, rng, s, _key('bulb', col, stem), make)


def mix_white(c, t):
    return np.asarray(c, float) * (1 - t) + t


def reeds(b, M, o, rng, s=1.0, col=(0.55, 0.6, 0.35)):
    def make(i):
        r = np.random.default_rng(i + 30); parts = []
        for k in range(8):
            a = r.uniform(0, math.tau); h = r.uniform(0.9, 1.7); x, y = r.uniform(-0.4, 0.4, 2)
            p = organic._arc(h, r.uniform(0.05, 0.45), a, n=4) + (x, y, 0)
            parts.append(organic.tube(p, [0.04, 0.035, 0.025, 0.01], np.asarray(col) * r.uniform(0.85, 1.15), n=4, foot=0.55))
            if k % 3 == 0:
                q = p[2] + (p[3] - p[2]) * np.array([[0.2], [0.35], [0.8], [0.95]])
                parts.append(organic.tube(q, [0.02, 0.075, 0.075, 0.02], (0.42, 0.27, 0.17), n=6))
        return organic.made_of(organic.merge(parts), organic.PLAIN)
    _place(b, M, o, rng, s, _key('reeds', col), make)


def dead_tree(b, M, o, rng, s=1.0, col=(0.2, 0.18, 0.18)):
    _place(b, M, o, rng, s, _key('dead_tree', col), lambda i: organic.bare_tree(col, i + 5, i % 3), 6)


def crystal(b, M, o, rng, s=1.0, col=(0.5, 0.95, 1.0), glow=False):
    """three crystals growing from one foot, the middle one tallest"""
    for i in range(3):
        a = rng.uniform(0, 1.2) + i * 2.1
        R = np.asarray(M) @ rot_z(a) @ rot_y(0.08 if i == 0 else rng.uniform(0.3, 0.55))
        h = rng.uniform(2.0, 2.6) if i == 0 else rng.uniform(1.0, 1.7)
        p = organic.crystal(h, 0.32 if i == 0 else 0.23, col, seed=int(rng.integers(6)), glow=glow)
        b.soft(p.V * s, p.F, p.C, N=p.N, M=R, o=o)


def lotus(b, M, o, rng, s=1.0, col=(0.93, 0.57, 0.77)):
    def make(i):
        parts = [organic.tube([(0, 0, -0.1), (0, 0, 0.3), (0, 0, 0.62)], 0.1, (0.3, 0.5, 0.25), n=7, tip=False, mat=organic.PLAIN)]
        c = np.asarray(col, float)
        for ring, (n, up, ln) in enumerate([(8, 0.75, 1.15), (6, 1.2, 0.95)]):
            for k in range(n):
                pt = organic.petal(ln, 0.36 - ring * 0.06, up, 0.5 - ring * 0.9, c * (0.72 + ring * 0.05), mix_white(c, 0.3), n=3)
                parts.append(organic.moved(pt, 0, 0, 0.6, R=rot_z(k / n * math.tau + ring * 0.35)))
        parts.append(organic.moved(organic.turned([(0.1, 0), (0.24, 0.16), (0.2, 0.28), (0, 0.32)], (1.0, 0.82, 0.32), n=10, crisp=2), 0, 0, 0.6))
        return organic.merge(parts)
    _place(b, M, o, rng, s, _key('lotus', col), make, 1)


def mushroom(b, M, o, rng, s=1.0, col=(0.85, 0.25, 0.25)):
    _place(b, M, o, rng, s, _key('mushroom', col), lambda i: organic.mushroom(col, seed=i, n=12), 3)


def grave(b, M, o, rng, s=1.0, col=(0.5, 0.52, 0.49)):
    """a worn headstone with a rounded top, a little crooked"""
    def make(i):
        r = np.random.default_rng(i); w = r.uniform(0.38, 0.5); h = r.uniform(1.0, 1.4)
        a = np.linspace(0, math.pi, 9)
        edge = [(w, -0.2)] + [(w * math.cos(q), h - w + w * math.sin(q) * (0.7 + 0.15 * (i % 3))) for q in a] + [(-w, -0.2)]
        V, F, N, C = [], [], [], []
        for y, ny in ((-0.12, -1), (0.12, 1)):
            k = len(V); V += [(x * 0.94, y, z - 0.03) for x, z in edge]; N += [(0, ny, 0)] * len(edge)
            C += [np.asarray(col) * (0.7 + 0.35 * max(0, z) / h) for _, z in edge]
            F += [(k, k + j, k + j + 1) if ny > 0 else (k, k + j + 1, k + j) for j in range(1, len(edge) - 1)]
        F = [f if np.cross(np.subtract(V[f[1]], V[f[0]]), np.subtract(V[f[2]], V[f[0]])) @ np.array(N[f[0]]) > 0 else f[::-1] for f in F]
        k = len(V)
        for j, (x, z) in enumerate(edge):
            q = np.array([x, 0, z - (h - w)]) if z > h - w else np.array([x, 0, 0.0]); q /= np.linalg.norm(q)
            for y, sc in ((-0.12, 0.94), (-0.09, 1.0), (0.09, 1.0), (0.12, 0.94)):
                V.append((x * sc, y, z - (0.03 if sc < 1 else 0))); N.append(q); C.append(np.asarray(col) * (1.12 if z > 0.2 else 0.8))
        for j in range(len(edge) - 1):
            for q in range(3):
                A = k + j * 4 + q; F += [(A, A + 1, A + 5), (A, A + 5, A + 4)]
        V, F, N, C = np.array(V, float), np.array(F), np.array(N, float), np.array(C, float)
        bad = (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * N[F[:, 0]]).sum(axis=1) < 0
        F[bad] = F[bad][:, ::-1]
        m = np.clip(N[:, 2:3], 0, 1) * 0.5
        return organic.made_of(organic.Shape(V, F, N, C * (1 - m) + np.array([0.3, 0.42, 0.28]) * m), organic.STONE)
    _place(b, np.asarray(M) @ rot_z(rng.uniform(-0.3, 0.3)) @ rot_y(rng.uniform(-0.15, 0.15)), o, rng, s, _key('grave', col), make, 5)


def house(b, M, o, rng, s=1.0, wall=(0.95, 0.85, 0.65), roof=(0.65, 0.3, 0.2)):
    v, f = box(3 * s, 2.6 * s, 2.0 * s); b.add(v, f, wall, M=M, o=o, jitter=0.03, rng=rng)
    v, f = prism_roof(3.4 * s, 3.0 * s, 1.5 * s, 2.0 * s); b.add(v, f, roof, M=M, o=o)
    v, f = box(0.7 * s, 0.1 * s, 1.2 * s); b.add(v, f, (0.35, 0.2, 0.15), M=M, o=np.asarray(o) - M[:, 1] * 1.31 * s)
    v, f = box(0.5 * s, 0.4 * s, 1.2 * s, 2.6 * s); b.add(v, f, (0.5, 0.4, 0.4), M=M, o=np.asarray(o) + M[:, 0] * 0.8 * s)


def tent(b, M, o, rng, s=1.0, col=(0.78, 0.2, 0.24), col2=(0.95, 0.88, 0.74)):
    for i in range(6):
        a0, a1 = i / 6 * math.tau, (i + 1) / 6 * math.tau
        pv = [(math.cos(a0) * 2.2 * s, math.sin(a0) * 2.2 * s, 0), (math.cos(a1) * 2.2 * s, math.sin(a1) * 2.2 * s, 0), (0, 0, 3.0 * s)]
        b.add(pv, [(0, 1, 2)], col if i % 2 else col2, M=M, o=o, fix=False)
    v, f = cylinder(0.06 * s, 3.6 * s, 5); b.add(v, f, (0.4, 0.3, 0.2), M=M, o=o)


def cube(b, M, o, rng, s=1.0, col=(0.25, 0.72, 0.69)):
    """a cut stone cube with crisp faces and a pale edge line"""
    R = M @ rot_z(rng.uniform(0, 1.5)) @ rot_x(rng.uniform(-0.3, 0.3))
    p = organic.slab(1.0 * s, 1.0 * s, 1.0 * s, np.asarray(col) * rng.uniform(0.9, 1.05), bevel=0.05 * s, edge=1.4, z0=-0.2)
    b.soft(p.V, p.F, p.C, N=p.N, M=R, o=o)


def monolith(b, M, o, rng, s=1.0, col=(0.14, 0.37, 0.42)):
    p = organic.slab(1.0 * s, 0.6 * s, rng.uniform(3, 4.5) * s, np.asarray(col) * rng.uniform(0.9, 1.08), bevel=0.06 * s, edge=1.7, foot=0.6, z0=-0.3)
    b.soft(p.V, p.F, p.C, N=p.N, M=np.asarray(M) @ rot_z(rng.uniform(0, 3)) @ rot_x(rng.uniform(-0.06, 0.06)), o=o)


def banner(b, M, o, rng, s=1.0, col=(0.78, 0.2, 0.24)):
    v, f = cylinder(0.08 * s, 4.0 * s, 6); b.add(v, f, (0.3, 0.25, 0.22), M=M, o=o)
    pv = [(0.05, 0, 3.9 * s), (1.6 * s, 0, 3.5 * s), (0.05, 0, 2.6 * s)]
    b.add(pv, [(0, 1, 2)], col, M=M, o=o, fix=False); b.add(pv, [(2, 1, 0)], col, M=M, o=o, fix=False)


def sword_ground(b, M, o, rng, s=1.0):
    R = M @ rot_x(rng.uniform(-0.25, 0.25)) @ rot_y(rng.uniform(-0.25, 0.25))
    v, f = box(0.16 * s, 0.05 * s, 2.0 * s, -0.4 * s); b.add(v, f, (0.85, 0.88, 0.92), M=R, o=o)
    v, f = box(0.8 * s, 0.14 * s, 0.12 * s, 1.6 * s); b.add(v, f, (0.89, 0.69, 0.29), M=R, o=o)
    v, f = cylinder(0.06 * s, 0.5 * s, 6, 1.72 * s); b.add(v, f, (0.35, 0.22, 0.16), M=R, o=o)


def platform(b, M, o, rng, s=1.0, col=(0.72, 0.68, 0.62)):
    """a floating block of layered stone, narrower below, with a thick lip of grass over its edge"""
    def make(i):
        c = np.asarray(col, float)
        return organic.merge([
            organic.moved(organic.boulder(c * 0.86, i + 3, 4, cuts=4, lump=0.09, size=(1.05, 1.0, 0.7), boxy=0.4), 0, 0, -0.45),
            organic.moved(organic.boulder(c, i, 5, cuts=3, lump=0.04, size=(1.5, 1.45, 0.42), boxy=0.7, foot=0.7), 0, 0, 0.25),
            organic.moved(organic.made_of(organic.boulder((0.42, 0.66, 0.34), i + 9, 5, cuts=0, lump=0.07, size=(1.66, 1.6, 0.26), boxy=0.65, foot=0.6), organic.LEAF), 0, 0, 0.66)])
    _place(b, M, o, rng, s, _key('platform', col), make, 3)


def cactus(b, M, o, rng, s=1.0, col=(0.42, 0.55, 0.3)):
    """three kinds: a tall column with bent arms, a round barrel and a paddle cactus. Ribs run along the body and a few
    carry a flower on top."""
    def body(pr, c, x=0.0, y=0.0, z=0.0, R=None, ribs=8, k=1.0):
        t = organic.turned(pr, c, n=ribs * 2, crisp=2.2)
        d = np.arange(len(t.V)) % 2 == 0                # every second line of points is a groove
        V = t.V.copy(); V[d, :2] *= 0.86
        return organic.moved(organic.Shape(V, t.F, t.N, np.clip(t.C * np.where(d, 0.68, 1.1)[:, None], 0, 1)), x, y, z, R, k)

    def make(i):
        c = np.asarray(col, float); r = np.random.default_rng(i); kind = i % 3; g = [c * 0.7, c * 0.95, c * 1.0, c * 1.08, c * 1.15]
        bloom = organic.turned([(0.05, 0), (0.16, 0.1), (0.1, 0.12), (0, 0.06)], [(0.9, 0.45, 0.4), (0.96, 0.62, 0.5), (1, 0.85, 0.5), (1, 0.85, 0.5)], n=7, crisp=3)
        if kind == 0:
            H = r.uniform(2.3, 2.9)
            parts = [body([(0.26, -0.2), (0.31, H * 0.4), (0.29, H - 0.3), (0.17, H - 0.07), (0, H)], g)]
            for sd, z in ((-1, 0.8), (1, 1.15)):
                a = 0.4 * i; e = np.array([math.cos(a), math.sin(a), 0]) * sd
                p = [e * 0.2 + (0, 0, z), e * 0.55 + (0, 0, z + 0.05), e * 0.72 + (0, 0, z + 0.3), e * 0.74 + (0, 0, z + 0.9)]
                parts.append(organic.tube(p, [0.15, 0.17, 0.18, 0.13], c * 1.03, n=9, bands=0.12, mat=organic.PLAIN))
            parts.append(organic.moved(bloom, 0, 0, H - 0.02))
        elif kind == 1:
            parts = [body([(0.35, -0.15), (0.62, 0.2), (0.62, 0.55), (0.35, 0.86), (0, 0.9)], g, ribs=11), organic.moved(bloom, 0.12, 0, 0.86),
                     body([(0.35, -0.15), (0.62, 0.2), (0.62, 0.55), (0.35, 0.86), (0, 0.9)], g, 0.85, 0.35, 0, ribs=9, k=0.55)]
        else:
            parts = []
            for (x, z, w, t) in ((0, 0.45, 0.42, 0.1), (-0.32, 1.05, 0.34, 0.5), (0.34, 1.0, 0.36, -0.45), (0.1, 1.5, 0.28, -0.1)):
                pd = organic.boulder(c, 3, 3, cuts=0, lump=0.03, size=(w, 0.12, w * 1.25), foot=0.75)
                parts.append(organic.moved(organic.made_of(pd, organic.PLAIN), x, 0.03 * w, z, R=rot_y(-t)))
            parts.append(organic.moved(bloom, 0.1, 0, 1.8))
        return organic.merge(parts)
    _place(b, M, o, rng, s, _key('cactus', col), make, 6)


def antenna(b, M, o, rng, s=1.0):
    v, f = cone(0.6 * s, 5 * s, 4, 0, r2=0.08 * s); b.add(v, f, (0.6, 0.65, 0.7), M=M, o=o)
    v, f = blob(0.25 * s, 1, seed=2, z0=5.2 * s); b.add(v, f, (0.93, 0.31, 0.48), M=M, o=o)


PROPS = dict(bush=bush, mound=mound, rock_group=rock_group, bulb_plant=bulb_plant, reeds=reeds, pine=pine, broadleaf=broadleaf, young=young,
             willow=willow, lollipop=lollipop, dead_tree=dead_tree, rock=rock, crystal=crystal, lotus=lotus, mushroom=mushroom,
             grave=grave, house=house, tent=tent, cube=cube, monolith=monolith, banner=banner, sword_ground=sword_ground,
             platform=platform, cactus=cactus, antenna=antenna)


# ---------------- village pieces ----------------
def kiosk_frame(b, M, o, col=(0.5, 0.32, 0.2), roof=(0.85, 0.55, 0.3)):
    for sx in (-1.15, 1.15):
        v, f = cylinder(0.1, 3.4, 6); b.add(v, f, col, M=M, o=np.asarray(o) + M[:, 0] * sx)
    v, f = box(2.6, 0.18, 3.0, 0.6); b.add(v, f, col, M=M, o=np.asarray(o) + M[:, 1] * 0.12)
    v, f = prism_roof(2.9, 1.0, 0.6, 3.4); b.add(v, f, roof, M=M, o=o)


def pad(b, M, o, col=(0.62, 0.45, 0.3)):
    b.soft(*_soft(organic.drum(4.2, 0.75, np.array(col) * 0.92, 40, bevel=0.12)), M=M, o=np.asarray(o) - M[:, 2] * 0.6)
    b.soft(*_soft(organic.drum(3.4, 0.1, np.array(col) * 1.15, 40, bevel=0.04)), M=M, o=np.asarray(o) + M[:, 2] * 0.12)
    for i in range(8):
        a = i / 8 * math.tau
        b.soft(*_soft(organic.drum(0.12, 0.8, (0.3, 0.24, 0.2), 10, r2=0.1, bevel=0.04)), M=M, o=np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * 4.0)


def _soft(p):
    """a Shape in the order Builder.soft takes it"""
    return p.V, p.F, p.C, p.N


def arch(b, M, o, col=(0.62, 0.6, 0.56), accent=(0.95, 0.75, 0.3), s=1.0):
    """a gate of worn stone blocks with a crystal on top"""
    for sx in (-2.4, 2.4):
        for k in range(5):
            p = organic.boulder(np.array(col) * (0.92 + 0.04 * (k % 3)), seed=k + (7 if sx > 0 else 0), f=4, cuts=3, lump=0.03, size=(0.62 * s, 0.6 * s, 0.5 * s), boxy=0.85, foot=0.75)
            b.soft(*_soft(p), M=M @ rot_z(0.08 * k), o=np.asarray(o) + M[:, 0] * sx * s + M[:, 2] * (k * 0.9 + 0.43) * s)
    p = organic.boulder(col, seed=31, f=6, cuts=2, lump=0.03, size=(3.2 * s, 0.68 * s, 0.52 * s), boxy=0.85, foot=0.75)
    b.soft(*_soft(p), M=M, o=np.asarray(o) + M[:, 2] * 4.95 * s)
    v, f = octa(0.45 * s, 1.1 * s, 5.4 * s); b.add(v, f, accent, M=M, o=o)


def campfire(b, M, o):
    for i in range(7):
        a = i / 7 * math.tau
        p = organic.moved(organic.boulder((0.47, 0.44, 0.42), i, 3, 0.7), k=0.36); b.soft(*_soft(p), M=M, o=np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * 1.0)
    for a in (0, 1.2, 2.4):
        v, f = cylinder(0.1, 1.4, 5, -0.7); b.add(v, f, (0.4, 0.25, 0.15), M=M @ rot_z(a) @ rot_x(math.radians(80)), o=np.asarray(o) + M[:, 2] * 0.15)
    for sx in (-2.6, 2.6):
        v, f = cylinder(0.3, 2.0, 7, -1.0); b.add(v, f, (0.5, 0.33, 0.2), M=M @ rot_x(math.radians(90)), o=np.asarray(o) + M[:, 0] * sx + M[:, 2] * 0.3)


def cabin(b, M, o):
    v, f = box(6.0, 4.6, 3.2); b.add(v, f, (0.55, 0.36, 0.22), M=M, o=o)
    for k in range(6):
        v, f = box(6.1, 4.7, 0.08, 0.3 + k * 0.5); b.add(v, f, (0.42, 0.27, 0.17), M=M, o=o)
    v, f = prism_roof(6.8, 5.6, 2.4, 3.2); b.add(v, f, (0.27, 0.42, 0.36), M=M, o=o)
    v, f = box(1.3, 0.12, 2.2); b.add(v, f, (0.3, 0.18, 0.12), M=M, o=np.asarray(o) - M[:, 1] * 2.33)
    v, f = box(0.8, 0.8, 2.0, 4.2); b.add(v, f, (0.5, 0.45, 0.45), M=M, o=np.asarray(o) + M[:, 0] * 1.8)


def stall(b, M, o, col):
    v, f = box(3.6, 2.0, 1.0); b.add(v, f, (0.55, 0.38, 0.24), M=M, o=o)
    for sx in (-1.7, 1.7):
        v, f = cylinder(0.08, 2.9, 5); b.add(v, f, (0.4, 0.3, 0.2), M=M, o=np.asarray(o) + M[:, 0] * sx - M[:, 1] * 0.9)
    for i in range(6):
        cc = col if i % 2 == 0 else (0.96, 0.9, 0.78)
        x0 = -1.9 + i * 0.633
        pv = [(x0, -1.3, 2.9), (x0 + 0.633, -1.3, 2.9), (x0 + 0.633, 1.0, 3.5), (x0, 1.0, 3.5)]
        b.add(pv, [(0, 1, 2, 3)], cc, M=M, o=o, fix=False); b.add(pv, [(3, 2, 1, 0)], cc, M=M, o=o, fix=False)
    for k in range(4):
        v, f = blob(0.25, 1, seed=k, z0=1.2); b.add(v, f, [(0.95, 0.75, 0.3), (0.6, 0.4, 0.9), (0.3, 0.75, 0.7), (0.9, 0.4, 0.4)][k], M=M, o=np.asarray(o) + M[:, 0] * (-1.2 + k * 0.8))


def stone_sword_shrine(b, M, o):
    b.soft(*_soft(organic.moved(organic.boulder((0.42, 0.4, 0.5), 12, 5, 0.6), k=1.6)), M=M, o=o)
    v, f = disc(3.2, 16, 0.1, 0.3); b.add(v, f, (0.3, 0.28, 0.45), M=M, o=o)
    v, f = box(0.2, 0.06, 2.2, 0.6); b.add(v, f, (0.88, 0.92, 0.96), M=M, o=o)
    v, f = box(1.0, 0.18, 0.16, 2.7); b.add(v, f, (0.89, 0.69, 0.29), M=M, o=o)
    v, f = cylinder(0.08, 0.6, 6, 2.86); b.add(v, f, (0.35, 0.22, 0.16), M=M, o=o)


def telescope(b, M, o):
    for a in (0, 2.1, 4.2):
        v, f = cylinder(0.08, 2.4, 5); b.add(v, f, (0.35, 0.3, 0.3), M=M @ rot_z(a) @ rot_x(0.3), o=o)
    v, f = cylinder(0.45, 3.2, 10, -1.2); b.add(v, f, (0.42, 0.36, 0.84), M=M @ rot_x(math.radians(55)), o=np.asarray(o) + M[:, 2] * 2.3)
    v, f = cylinder(0.55, 0.3, 10, 1.9); b.add(v, f, (0.89, 0.69, 0.29), M=M @ rot_x(math.radians(55)), o=np.asarray(o) + M[:, 2] * 2.3)


def beacon(b, M, o):
    v, f = cone(1.2, 1.0, 6, 0, r2=0.8); b.add(v, f, (0.35, 0.33, 0.5), M=M, o=o)
    v, f = cylinder(0.2, 3.0, 6, 1.0); b.add(v, f, (0.6, 0.6, 0.7), M=M, o=o)


def cave(b, M, o):
    for i in range(9):
        a = math.pi * (0.1 + 0.8 * i / 8)
        b.soft(*_soft(organic.moved(organic.boulder((0.35, 0.33, 0.42), 20 + i, 4, 0.9), k=1.3)), M=M, o=np.asarray(o) + M[:, 0] * math.cos(a) * 3.0 + M[:, 2] * math.sin(a) * 3.0)


def shelf(b, M, o):
    v, f = box(3.0, 0.8, 3.4); b.add(v, f, (0.5, 0.32, 0.2), M=M, o=o)
    cols = [(0.8, 0.2, 0.24), (0.36, 0.55, 0.94), (0.95, 0.76, 0.3), (0.25, 0.72, 0.69), (0.92, 0.57, 0.77)]
    for row in range(3):
        for k in range(6):
            v, f = box(0.36, 0.5, 0.8, 0.25 + row * 1.05); b.add(v, f, cols[(k + row) % 5], M=M, o=np.asarray(o) + M[:, 0] * (-1.1 + k * 0.44) - M[:, 1] * 0.2)


def tuft(b, M, o, rng, s=1.0, col=(0.45, 0.65, 0.35)):
    """a tuft of grass: a few bent blades, dark at the foot and light at the tip. Their normals point up like the
    ground's, so the grass takes the same light as the meadow it stands in."""
    def make(i):
        r = np.random.default_rng(i + 70); parts = []; c = np.asarray(col, float)
        for k in range(5):
            v, f = organic.leaf_blade(r.uniform(0.38, 0.7), 0.045, r.uniform(0.35, 0.8), 3)
            t = np.clip(v[:, 2:3] / 0.5, 0, 1)
            C = np.column_stack([np.clip(c * (0.62 + 0.6 * t), 0, 1), np.where(v[:, 2] < 0.05, ROOTED, organic.PLAIN)])
            parts.append(organic.moved(organic.Shape(v, f if k % 2 else f[:, ::-1], np.tile([0, 0, 1.0], (len(v), 1)), C),
                                       r.uniform(-0.08, 0.08), r.uniform(-0.08, 0.08), 0, R=rot_z(k * 1.26 + r.uniform(-0.3, 0.3))))
        return organic.merge(parts)
    _place(b, M, o, rng, s, _key('tuft', col), make, 6, tint=0.12)


def flower(b, M, o, rng, s=1.0, col=(0.95, 0.6, 0.8)):
    """a meadow flower: a stem, one leaf and a round open head with a gold middle"""
    def make(i):
        r = np.random.default_rng(i + 90); h = r.uniform(0.32, 0.52); c = np.asarray(col, float); g = np.array([0.32, 0.5, 0.24])
        V = [(-0.015, 0, 0), (0.015, 0, 0), (0, 0, h), (0, -0.015, 0), (0, 0.015, 0)]; F = [(0, 1, 2), (1, 0, 2), (3, 4, 2), (4, 3, 2)]
        C = [g * 0.6] * 2 + [g] + [g * 0.6] * 2; n = 10; k = len(V)
        V.append((0, 0, h + 0.005)); C.append((0.98, 0.8, 0.32))
        tilt = r.uniform(-0.25, 0.25)
        for j in range(n):
            a = j / n * math.tau; q = 0.135 if j % 2 else 0.095
            V.append((math.cos(a) * q, math.sin(a) * q, h + 0.045 + math.cos(a) * q * tilt)); C.append(c * (1.0 if j % 2 else 0.8))
        for j in range(n):
            x, y = k + 1 + j, k + 1 + (j + 1) % n; F += [(k, x, y), (k, y, x)]
        V = np.array(V, float)
        C = np.column_stack([np.clip(np.array(C, float), 0, 1), np.where(V[:, 2] < 0.05, ROOTED, organic.LEAF)])     # stem and flower move together
        return organic.Shape(V, np.array(F), np.tile([0, 0, 1.0], (len(V), 1)), C)
    _place(b, M, o, rng, s, _key('flower', col), make, 4, tint=0.05)


def portal_frame(b, M, o):
    """stone base and steps for the teleport gate; the glowing ring is added unlit by the world"""
    v, f = disc(3.0, 18, 0.1, 0.5); b.add(v, f, (0.32, 0.3, 0.42), M=M, o=o)
    v, f = disc(2.4, 18, 0.35, 0.25); b.add(v, f, (0.45, 0.42, 0.58), M=M, o=o)
    for sx in (-2.3, 2.3):
        v, f = box(0.6, 0.6, 4.6, 0.2); b.add(v, f, (0.42, 0.4, 0.55), M=M, o=np.asarray(o) + M[:, 0] * sx)
        v, f = octa(0.4, 0.8, 4.8); b.add(v, f, (0.95, 0.76, 0.31), M=M, o=np.asarray(o) + M[:, 0] * sx)


def portal_glow(b, M, o):
    v, f = torus(2.0, 0.16, 40, 6)
    b.add(v, f, (0.55, 0.95, 1.0), M=M @ rot_x(math.radians(90)), o=np.asarray(o) + M[:, 2] * 2.6, fix=False)


def arena(b, M, o, rng):
    v, f = disc(8.5, 28, 0.2, 0.6); b.add(v, f, (0.55, 0.42, 0.36), M=M, o=o)
    v, f = disc(6.8, 28, 0.3, 0.15); b.add(v, f, (0.72, 0.55, 0.4), M=M, o=o)
    for i in range(14):
        a = i / 14 * math.tau
        p = np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * 8.0
        h = 5.5 if i % 3 else 3.0  # some pillars broken
        v, f = cylinder(0.55, h, 8); b.add(v, f, (0.78, 0.7, 0.62), M=M, o=p, jitter=0.05, rng=rng)
        if h > 4:
            v, f = box(1.4, 1.4, 0.4, h); b.add(v, f, (0.7, 0.62, 0.55), M=M, o=p)
    for s in (-1, 1):  # giant crossed swords in the middle
        R = M @ rot_y(s * math.radians(28))
        v, f = box(0.5, 0.18, 7.5, 1.0); b.add(v, f, (0.86, 0.9, 0.95), M=R, o=o)
        v, f = box(2.4, 0.4, 0.4, 7.0); b.add(v, f, (0.89, 0.69, 0.29), M=R, o=o)
        v, f = cylinder(0.22, 1.6, 6, 7.4); b.add(v, f, (0.4, 0.2, 0.18), M=R, o=o)
    for a in (0.5, 2.6, 4.7):
        banner(b, M, np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * 9.5, rng, 1.6)


def haunted_house(b, M, o, rng):
    wood, roof = (0.24, 0.2, 0.22), (0.14, 0.12, 0.16)
    v, f = box(7, 5.5, 5); b.add(v, f, wood, M=M @ rot_z(0.04), o=o, jitter=0.05, rng=rng)
    v, f = prism_roof(7.6, 6.2, 3.4, 5); b.add(v, f, roof, M=M @ rot_z(0.04) @ rot_x(0.05), o=o)
    t = np.asarray(o) + M[:, 0] * 3.6 + M[:, 1] * 1.0
    v, f = box(2.4, 2.4, 9.5); b.add(v, f, wood, M=M, o=t)
    v, f = cone(1.9, 3.6, 4, 9.5); b.add(v, f, roof, M=M @ rot_z(math.radians(45)), o=t)
    v, f = box(1.4, 0.15, 2.4); b.add(v, f, (0.1, 0.08, 0.08), M=M, o=np.asarray(o) - M[:, 1] * 2.8)
    for i in range(9):  # iron fence
        a = -1.2 + i * 0.3
        p = np.asarray(o) + (M[:, 0] * math.sin(a) - M[:, 1] * math.cos(a)) * 7.5
        v, f = cone(0.07, 1.8, 4, 0, r2=0.02); b.add(v, f, (0.1, 0.1, 0.12), M=M, o=p)
    for i in range(6):
        grave(b, M, np.asarray(o) + M[:, 0] * rng.uniform(-6, 6) - M[:, 1] * rng.uniform(4.5, 7), rng, 1.1)


def haunted_windows(b, M, o):
    for x, z in ((-2, 1.2), (1.5, 1.2), (-2, 3.3), (1.5, 3.3)):
        v, f = box(0.8, 0.1, 0.9, z); b.add(v, f, (1.0, 0.85, 0.35), M=M @ rot_z(0.04), o=np.asarray(o) + M[:, 0] * x - M[:, 1] * 2.78)
    t = np.asarray(o) + M[:, 0] * 3.6 + M[:, 1] * 1.0
    v, f = box(0.6, 0.1, 0.9, 7.2); b.add(v, f, (0.75, 1.0, 0.5), M=M, o=t - M[:, 1] * 1.23)


def ruins_garden(b, M, o, rng):
    lotus(b, M, o, rng, 4.0)
    for k in range(3):
        a = k * 2.1 + 0.4
        arch(b, M @ rot_z(a + math.pi / 2), np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * 9.0, s=0.9)
    big = np.asarray(o) + M[:, 0] * -6 + M[:, 1] * 7
    round_tree(b, M, big, rng, 3.2, col=(0.55, 0.78, 0.35))


def cozy_village(b, M, o, rng):
    walls = [(0.98, 0.88, 0.7), (0.95, 0.8, 0.75), (0.88, 0.9, 0.78), (0.96, 0.86, 0.6)]
    roofs = [(0.75, 0.32, 0.22), (0.35, 0.5, 0.4), (0.55, 0.3, 0.45), (0.8, 0.5, 0.2)]
    for i in range(5):
        a = i / 5 * math.tau
        p = np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * 7.0
        house(b, M @ rot_z(a + math.pi / 2), p, rng, 1.2, wall=walls[i % 4], roof=roofs[i % 4])
    v, f = cylinder(1.1, 1.0, 10); b.add(v, f, (0.6, 0.58, 0.55), M=M, o=o)  # well
    v, f = prism_roof(2.4, 2.4, 1.0, 2.6); b.add(v, f, (0.75, 0.32, 0.22), M=M, o=o)
    for sx in (-1.0, 1.0):
        v, f = cylinder(0.08, 2.6, 5); b.add(v, f, (0.4, 0.28, 0.2), M=M, o=np.asarray(o) + M[:, 0] * sx)
    # windmill
    w = np.asarray(o) + M[:, 1] * 12
    v, f = cone(1.6, 7, 8, 0, r2=1.0); b.add(v, f, (0.95, 0.9, 0.8), M=M, o=w)
    v, f = cone(1.2, 1.6, 8, 7); b.add(v, f, (0.75, 0.32, 0.22), M=M, o=w)
    for k in range(4):
        R = M @ rot_y(k * math.pi / 2 + 0.3)
        v, f = box(0.5, 0.1, 4.2, 0.3); b.add(v, f, (0.85, 0.75, 0.6), M=R, o=w + M[:, 2] * 6.4 - M[:, 1] * 1.7)


def cozy_windows(b, M, o):
    for i in range(5):
        a = i / 5 * math.tau
        p = np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * 7.0
        Mi = M @ rot_z(a + math.pi / 2)
        v, f = box(0.6, 0.1, 0.55, 1.1); b.add(v, f, (1.0, 0.85, 0.45), M=Mi, o=p - Mi[:, 1] * 1.6 + Mi[:, 0] * 0.8)


def puzzle_tower(b, M, o, rng):
    cols = [(0.25, 0.72, 0.69), (0.96, 0.9, 0.64), (0.11, 0.37, 0.42), (0.92, 0.57, 0.77)]
    for i in range(16):
        a = i * 0.7; r = 3.0
        p = np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * r + M[:, 2] * (i * 1.1)
        v, f = box(2.0, 2.0, 1.0); b.add(v, f, cols[i % 4], M=M @ rot_z(a), o=p)
    v, f = cylinder(0.6, 18, 8); b.add(v, f, (0.2, 0.45, 0.5), M=M, o=o)


def puzzle_cube(b, M, o):
    """a giant floating cube made of 27 coloured cubelets"""
    cols = [(0.25, 0.72, 0.69), (0.96, 0.9, 0.64), (0.92, 0.57, 0.77), (0.36, 0.55, 0.94)]
    k = 0
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                v, f = box(1.9, 1.9, 1.9, -0.95)
                b.add(v, f, cols[k % 4], M=M @ rot_z(0.6) @ rot_x(0.5), o=np.asarray(o) + (M @ rot_z(0.6) @ rot_x(0.5)) @ np.array([x * 2.0, y * 2.0, z * 2.0]))
                k += 1


def platform_stairs(b, M, o, rng):
    for i in range(12):
        a = i * 0.55; r = 4.5 + (i % 2) * 0.8
        p = np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * r + M[:, 2] * (1.0 + i * 1.6)
        platform(b, M, p, rng, 0.8, col=[(1.0, 0.83, 0.42), (0.92, 0.57, 0.77), (0.36, 0.55, 0.94)][i % 3])
    top = np.asarray(o) + M[:, 2] * (1.0 + 12 * 1.6)
    v, f = cylinder(0.12, 6, 6); b.add(v, f, (0.9, 0.9, 0.9), M=M, o=top)
    pv = [(0.1, 0, 5.8), (2.6, 0, 5.0), (0.1, 0, 4.2)]
    b.add(pv, [(0, 1, 2)], (0.93, 0.31, 0.48), M=M, o=top, fix=False); b.add(pv, [(2, 1, 0)], (0.93, 0.31, 0.48), M=M, o=top, fix=False)
    for k in range(10):  # coins hanging along the climb
        a = k * 0.62 + 0.3
        p = np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * 4.8 + M[:, 2] * (3.0 + k * 1.7)
        v, f = cylinder(0.45, 0.12, 10, -0.06); b.add(v, f, (1.0, 0.8, 0.3), M=M @ rot_x(math.radians(90)), o=p)


def crystal_spire(b, M, o, rng):
    for k in range(7):
        R = M @ rot_z(k * 0.9) @ rot_y(0.15 * (k % 3))
        p = organic.crystal(rng.uniform(6, 14), 1.15, (0.3, 0.78, 0.84) if k % 2 else (0.52, 0.4, 0.84), seed=k, glow=True)
        b.soft(*_soft(p), M=R, o=np.asarray(o) + (M[:, 0] * math.cos(k) + M[:, 1] * math.sin(k)) * (0 if k == 0 else 1.6))


def grand_tent(b, M, o, rng):
    tent(b, M, o, rng, 3.2, col=(0.78, 0.2, 0.24), col2=(0.98, 0.85, 0.45))
    for i in range(10):
        a = i / 10 * math.tau
        v, f = cylinder(0.06, 3.2, 5); b.add(v, f, (0.35, 0.25, 0.2), M=M, o=np.asarray(o) + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * 9.5)


def dish(b, M, o, rng):
    v, f = cylinder(0.5, 6, 8); b.add(v, f, (0.6, 0.65, 0.72), M=M, o=o)
    v, f = cone(4.5, 1.6, 16, 0, r2=0.6); b.add(v, f, (0.85, 0.88, 0.92), M=M @ rot_x(math.radians(150)), o=np.asarray(o) + M[:, 2] * 7.0)
    v, f = cylinder(0.12, 3, 5); b.add(v, f, (0.4, 0.4, 0.45), M=M @ rot_x(math.radians(-30)), o=np.asarray(o) + M[:, 2] * 6.5)
