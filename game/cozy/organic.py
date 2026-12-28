"""Soft natural shapes: boulders, trunks, tree crowns, crystals and bevelled slabs.

Every function returns a Shape (positions, triangles, normals, colours) built around the origin with z up. Shapes are
cached by the props in models.py, so a forest is a handful of trees placed many times. Light is painted into the
vertex colours: darker inside a crown and at the foot of a rock, lighter on top and on worn edges."""
import math
from collections import namedtuple
import numpy as np
from .geo import geodesic, vertex_normals

Shape = namedtuple('Shape', 'V F N C')

# what a surface is made of, kept in the fourth colour channel; the world shader (look.py) draws the grain of each
PLAIN, STONE, WOOD, LEAF = 1.0, 0.9, 0.8, 0.7


def made_of(s, mat):
    """the same shape, marked as stone, wood or leaves"""
    return Shape(s.V, s.F, s.N, np.column_stack([s.C[:, :3], np.full(len(s.V), mat)]))


def paint(col, k):
    """colour times a brightness per vertex -> (n, 3)"""
    return np.clip(np.asarray(col, float)[None, :] * np.asarray(k, float)[:, None], 0, 1)


def mix(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a * (1 - t) + b * t


def merge(parts):
    k = np.cumsum([0] + [len(p.V) for p in parts])
    parts = [p if p.C.shape[1] == 4 else made_of(p, PLAIN) for p in parts]
    return Shape(np.concatenate([p.V for p in parts]), np.concatenate([p.F + o for p, o in zip(parts, k)]),
                 np.concatenate([p.N for p in parts]), np.concatenate([p.C for p in parts]))


def moved(s, x=0.0, y=0.0, z=0.0, R=None, k=1.0):
    """the shape scaled by k, turned by R and moved"""
    V, N = s.V * k, s.N
    if R is not None:
        V, N = V @ np.asarray(R).T, N @ np.asarray(R).T
    return Shape(V + np.array([x, y, z], float), s.F, N, s.C)


def _bulge(V, F, N):
    """per vertex: above 0 where the surface sticks out (worn edges), below 0 in cracks"""
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    cnt = np.maximum(np.bincount(E[:, 0], minlength=len(V)), 1)
    mean = np.stack([np.bincount(E[:, 0], V[E[:, 1], k], len(V)) / cnt for k in range(3)], axis=1)
    return ((V - mean) * N).sum(axis=1)


# ---------------------------------------------------------------- stone
def boulder(col, seed=0, f=4, squash=0.7, cuts=5, lump=0.13, moss=None, foot=0.62, size=None, boxy=0.0):
    """a weathered stone: a lumpy ball with a few worn planes; the edges between the planes are the creases.
    Radius about 1, sitting with its middle at z = 0. size=(x, y, z) stretches it, boxy=0..1 squares it off
    (standing stones, blocks)."""
    r = np.random.default_rng(seed)
    D, F = geodesic(f)
    rad = np.ones(len(D))
    for q in (1.7, 2.6, 4.1):
        a = r.normal(size=3); a /= np.linalg.norm(a)
        rad += lump * 1.4 / q * np.sin(D @ a * q + r.uniform(0, 6.28))
    for _ in range(cuts):
        c = r.normal(size=3); c /= np.linalg.norm(c)
        lim = r.uniform(0.66, 0.86)
        plane = lim / np.maximum(D @ c, 0.2)
        rad = np.minimum(rad, np.maximum(plane, 0.55))
    if boxy:
        rad *= 1 + boxy * (1 / (np.abs(D) ** 6).sum(axis=1) ** (1 / 6) - 1)
    V = D * rad[:, None]
    big = max(size) if size is not None else 1.0
    V *= np.asarray(size, float) if size is not None else (1, 1, squash)
    if size is not None:
        squash = size[2]
    N = vertex_normals(V, F)
    up = np.clip(V[:, 2] / squash * 0.5 + 0.5, 0, 1)
    k = foot + (1.06 - foot) * up ** 0.8 + np.clip(_bulge(V, F, N) / big * 3.0, -0.12, 0.2)
    C = paint(col, k)
    if moss is not None:
        m = np.clip((N[:, 2] - 0.55) / 0.3 + 0.25 * np.sin(V[:, 0] * 5 + seed) * np.sin(V[:, 1] * 4), 0, 1)[:, None] * 0.75
        C = C * (1 - m) + np.clip(np.asarray(moss, float), 0, 1) * m
    return made_of(Shape(V, F, N, C), STONE)


def weather(s, amount, seed=0, freq=1.0, tone=0.1):
    """push a shape in and out along its normals with soft noise, and paint worn parts lighter, hollows darker"""
    r = np.random.default_rng(seed); V = s.V; d = np.zeros(len(V))
    for q in (0.7, 1.3, 2.4):
        a = r.normal(size=3); a /= np.linalg.norm(a)
        d += np.sin(V @ a * q * freq * 2 + r.uniform(0, 6.28)) / (0.6 + q)
    V = V + s.N * (d * amount)[:, None] * (np.linalg.norm(V[:, :2], axis=1) > 1e-4)[:, None]
    C = s.C.copy(); C[:, :3] = np.clip(C[:, :3] * (1 + tone * d)[:, None], 0, 1)
    return Shape(V, s.F, s.N, C)


# ---------------------------------------------------------------- tubes and turned shapes
def tube(path, radii, col, n=8, bands=0.07, tip=True, foot=0.75, flare=0.0, squash=1.0, fine=1, mat=WOOD):
    """a round bar along a path of points: trunks, branches, stems, horns. The end tapers shut with tip=True.
    fine=k rounds the path itself: k steps between two given points, on a curve through all of them."""
    P = np.asarray(path, float); R = np.broadcast_to(np.asarray(radii, float), (len(P),)).copy()
    if fine > 1:
        Q = np.column_stack([P, R]); Q = np.vstack([2 * Q[0] - Q[1], Q, 2 * Q[-1] - Q[-2]]); out = []
        for i in range(1, len(Q) - 2):
            for u in np.arange(fine) / fine:
                a0, a1, a2, a3 = Q[i - 1:i + 3]
                out.append(0.5 * (2 * a1 + (a2 - a0) * u + (2 * a0 - 5 * a1 + 4 * a2 - a3) * u * u + (3 * a1 - a0 - 3 * a2 + a3) * u ** 3))
        Q = np.vstack(out + [Q[-2]]); P, R = Q[:, :3], np.maximum(Q[:, 3], 1e-4)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    x = np.cross(T[0], [0.0, 1.0, 0.0] if abs(T[0][1]) < 0.9 else [1.0, 0.0, 0.0]); x /= np.linalg.norm(x)
    a = np.arange(n) / n * math.tau
    V, N, K = [], [], []
    for i in range(len(P)):
        x = x - T[i] * (x @ T[i]); x /= np.linalg.norm(x)
        y = np.cross(T[i], x)
        rr = R[i] * (1 + flare * np.cos(a * 4) * (1 - i / (len(P) - 1)) ** 2)
        d = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y * squash
        V.append(P[i] + d * rr[:, None])
        # the normal leans along the bar where it gets thinner or wider
        i0, i1 = max(0, i - 1), min(len(P) - 1, i + 1)
        lean = (R[i0] - R[i1]) / max(1e-6, np.linalg.norm(P[i1] - P[i0]))
        nn = d + T[i] * lean
        N.append(nn / np.linalg.norm(nn, axis=1)[:, None])
        K.append(foot + (1 - foot) * min(1.0, i / max(1, len(P) - 1) * 2.5) + bands * np.cos(a * 3 + i * 0.9))
    V, N, K = np.concatenate(V), np.concatenate(N), np.concatenate(K)
    i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel()
    A, B = i * n + j, i * n + (j + 1) % n
    F = np.concatenate([np.stack([A, B, B + n], 1), np.stack([A, B + n, A + n], 1)])
    if tip:
        V = np.vstack([V, P[-1] + T[-1] * R[-1] * 0.6]); N = np.vstack([N, T[-1]]); K = np.append(K, 1.0)
        e = (len(P) - 1) * n
        F = np.concatenate([F, [(e + q, e + (q + 1) % n, len(V) - 1) for q in range(n)]])
    return made_of(Shape(V, F, N, paint(col, K)), mat)


def turned(profile, col, n=16, crisp=0.75, wave=None):
    """revolve a (radius, z) outline, bottom to top, around z. The skin is smooth along the outline except at corners
    sharper than `crisp` radians. col: one colour, or one per outline point. wave: (count, depth) scallops the rim."""
    pr = np.asarray(profile, float); m = len(pr)
    cols = np.broadcast_to(np.asarray(col, float), (m, 3))
    seg = np.diff(pr, axis=0); L = np.linalg.norm(seg, axis=1); L[L == 0] = 1
    sn = np.stack([seg[:, 1], -seg[:, 0]], axis=1) / L[:, None]          # outward normal of each outline piece (r, z)
    rows, nr, cr, link = [], [], [], []
    for i in range(m):
        prev, nxt = (sn[i - 1] if i else None), (sn[i] if i < m - 1 else None)
        if prev is not None and nxt is not None and math.acos(float(np.clip(prev @ nxt, -1, 1))) > crisp:
            rows += [pr[i], pr[i]]; nr += [prev, nxt]; cr += [cols[i], cols[i]]; link += [True, False]
        else:
            q = prev if nxt is None else nxt if prev is None else prev + nxt
            rows.append(pr[i]); nr.append(q / max(1e-9, np.linalg.norm(q))); cr.append(cols[i]); link.append(True)
    # link[k] says that row k is joined to the row before it (rows split at a corner start a new skin)
    a = np.arange(n) / n * math.tau; ca, sa = np.cos(a), np.sin(a)
    V, N, C = [], [], []
    for (r, z), (qr, qz), c in zip(rows, nr, cr):
        w = 1 + (wave[1] * np.cos(a * wave[0]) if wave else 0)
        V.append(np.stack([ca * r * w, sa * r * w, np.full(n, z)], 1)); N.append(np.stack([ca * qr, sa * qr, np.full(n, qz)], 1))
        C.append(np.broadcast_to(c, (n, 3)))
    F = []
    j = np.arange(n); j2 = (j + 1) % n
    for k in range(1, len(rows)):
        if not link[k]:
            continue
        A, B = (k - 1) * n + j, (k - 1) * n + j2
        if rows[k - 1][0] > 1e-6:
            F.append(np.stack([A, B, B + n], 1))
        if rows[k][0] > 1e-6:
            F.append(np.stack([A, B + n, A + n], 1))
    return Shape(np.concatenate(V), np.concatenate(F), np.concatenate(N), np.concatenate(C).astype(float))


def drum(r, h, col, n=12, r2=None, bevel=0.0):
    """a round column with smooth sides and crisp flat ends"""
    r2 = r if r2 is None else r2
    b = min(bevel, r * 0.4, max(r2, 1e-6) * 0.4, h * 0.3)
    pr = [(0, 0), (r, 0)] + ([(r2 - b, h - b * 0.2), (0, h)] if r2 <= 0 else [(r2, h - b)] + ([(r2 - b, h)] if b else []) + [(0, h)])
    if r2 <= 0:
        pr = [(0, 0), (r, 0), (0, h)]
    return turned(pr, col, n)


# ---------------------------------------------------------------- slabs with a light edge line
def _slab_plan():
    """the faces of a slab for any size: each corner is sign * (half size - bevel * mask)"""
    S, M, F, N, K = [], [], [], [], []

    def poly(pts, nn, line):
        s = np.array([p[0] for p in pts], float); m = np.array([p[1] for p in pts], float); q = s * (1 - 0.25 * m)
        nn = np.asarray(nn, float); nn /= np.linalg.norm(nn)
        if np.cross(q[1] - q[0], q[2] - q[0]) @ nn < 0:
            s, m = s[::-1], m[::-1]
        o = len(S)
        for i in range(len(s)):
            S.append(s[i]); M.append(m[i]); N.append(nn); K.append(line)
        for i in range(1, len(s) - 1):
            F.append((o, o + i, o + i + 1))
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3

        def at(a, c, e, ma, mu, mw):
            s, m = np.zeros(3), np.zeros(3); s[[ax, u, w]] = a, c, e; m[[ax, u, w]] = ma, mu, mw
            return s, m
        for s in (-1, 1):
            nn = np.zeros(3); nn[ax] = s
            poly([at(s, a, c, 0, 1, 1) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))], nn, False)
        for s in (-1, 1):
            for t in (-1, 1):       # the four edges that run along ax
                nn = np.zeros(3); nn[u] = s; nn[w] = t
                poly([at(e, s, t, 1, mu, mw) for e, mu, mw in ((-1, 0, 1), (-1, 1, 0), (1, 1, 0), (1, 0, 1))], nn, True)
    for s in np.array(np.meshgrid([-1, 1], [-1, 1], [-1, 1])).T.reshape(-1, 3):
        poly([(s, 1 - np.eye(3)[i]) for i in range(3)], s, True)
    return np.array(S), np.array(M), np.array(F), np.array(N), np.array(K)


_SLAB = _slab_plan()


def slab(sx, sy, sz, col, bevel=0.06, edge=1.35, z0=0.0, foot=1.0):
    """a box with crisp flat faces and thin bevels painted lighter, so its edges catch the light"""
    S, M, F, N, line = _SLAB
    H = np.array([sx, sy, sz], float) / 2; b = min(bevel, H.min() * 0.45)
    V = S * (H - b * M)
    k = np.where(line, edge, 1.0) * (foot + (1 - foot) * (V[:, 2] / H[2] * 0.5 + 0.5))
    V[:, 2] += H[2] + z0
    return Shape(V, F.copy(), N.copy(), paint(col, k))


def crystal(h, r, col, seed=0, sides=6, edge=0.45, glow=False):
    """a pointed crystal with flat faces: deep colour at the foot, brighter toward the tip, a thin pale line on each
    edge. With glow=True the faces are shaded in the colour itself, because glowing things get no light."""
    rng = np.random.default_rng(seed)
    col = np.asarray(col, float); pale = mix(col, (1, 1, 1), edge)
    a = np.arange(sides) / sides * math.tau + rng.uniform(-0.12, 0.12, sides)
    w = 0.07
    ang = np.stack([a - w, a + w], 1).ravel()                       # two points per corner: a thin strip between them
    rr = r * np.repeat(rng.uniform(0.88, 1.1, sides), 2)
    neck = h * rng.uniform(0.7, 0.8)
    lo = np.stack([np.cos(ang) * rr * 0.78, np.sin(ang) * rr * 0.78, np.full(2 * sides, -0.2 * r)], 1)
    hi = np.stack([np.cos(ang) * rr, np.sin(ang) * rr, np.full(2 * sides, neck)], 1)
    top = np.array([rng.uniform(-0.2, 0.2) * r, rng.uniform(-0.2, 0.2) * r, h])
    V, F, N, C = [], [], [], []

    def face(pts, tone, bright):
        pts = np.asarray(pts, float); n = np.cross(pts[1] - pts[0], pts[2] - pts[0]); n /= max(1e-9, np.linalg.norm(n))
        o = len(V)
        for q in pts:
            t = np.clip(q[2] / h, 0, 1)
            V.append(q); N.append(n); C.append(np.clip(tone * bright * (0.5 + 0.55 * t ** 1.3), 0, 0.97))
        for i in range(1, len(pts) - 1):
            F.append((o, o + i, o + i + 1))
    m = 2 * sides
    for i in range(m):
        j = (i + 1) % m
        line = i % 2 == 0
        k = (0.66 + 0.34 * math.cos(ang[i] * 1.0 + 0.8)) if glow else 1.0
        tone = pale if line else col
        face([lo[i], lo[j], hi[j], hi[i]], tone, 1.0 if line else k)
        face([hi[i], hi[j], top], tone, 1.05 if line else k * 1.12)
    return Shape(np.array(V), np.array(F), np.array(N), np.array(C))


# ---------------------------------------------------------------- plants
def crown(clumps, col, seed=0, f=3, top=None, bend=0.55, rough=0.09):
    """a mass of leaves from a few overlapping balls (x, y, z, r, squash). Hidden triangles are left out, normals bend
    outward from the middle of the whole crown so it shades as one soft mass, and the paint goes from dark inside and
    below to light on top."""
    rng = np.random.default_rng(seed)
    q = np.asarray(clumps, float)
    mid = (q[:, :3] * q[:, 3:4] ** 3).sum(axis=0) / (q[:, 3] ** 3).sum()
    zlo, zhi = (q[:, 2] - q[:, 3] * q[:, 4]).min(), (q[:, 2] + q[:, 3] * q[:, 4]).max()
    size = max(np.linalg.norm(q[:, :3] - mid, axis=1) + q[:, 3])
    D, F0 = geodesic(f)
    top = mix(col, (1.0, 0.95, 0.6), 0.22) if top is None else np.asarray(top, float)
    out = []
    for i, (x, y, z, r, sq) in enumerate(q):
        a = rng.normal(size=(3, 3)); a /= np.linalg.norm(a, axis=1)[:, None]
        rad = 1 + rough * (np.sin(D @ a[0] * 4.0 + i) + 0.8 * np.sin(D @ a[1] * 6.5 + 2 * i) + 0.6 * np.sin(D @ a[2] * 9.0))
        L = D * rad[:, None] * r; L[:, 2] *= sq
        V = L + (x, y, z)
        hid = np.zeros(len(V), bool)
        for j, (x2, y2, z2, r2, s2) in enumerate(q):
            if j != i:
                e = V - (x2, y2, z2); e[:, 2] /= s2
                hid |= (e ** 2).sum(axis=1) < (r2 * 0.86) ** 2
        F = F0[~hid[F0].all(axis=1)]
        if not len(F):
            continue
        use = np.unique(F); re = np.zeros(len(V), int); re[use] = np.arange(len(use))
        N = vertex_normals(V, F0)[use]; V = V[use]; L = L[use]
        w = V - mid; dist = np.linalg.norm(w, axis=1)
        N = N * (1 - bend) + w / np.maximum(dist, 1e-6)[:, None] * bend
        N /= np.linalg.norm(N, axis=1)[:, None]
        hgt = np.clip((V[:, 2] - zlo) / (zhi - zlo), 0, 1); deep = np.clip(dist / size, 0, 1)
        k = 0.5 + 0.34 * hgt + 0.24 * deep + 0.09 * np.clip(L[:, 2] / (r * sq), -1, 1)
        C = paint(col, k * rng.uniform(0.95, 1.06))
        t = (np.clip(hgt * 1.5 - 0.7, 0, 1) * np.clip(N[:, 2], 0, 1))[:, None] * 0.7
        out.append(Shape(V, re[F], N, np.clip(C * (1 - t) + top * t, 0, 1)))
    return made_of(merge(out), LEAF)


def _arc(h, lean, a, n=5, s=0.0):
    """a trunk line that rises to h and bends toward angle a by lean, with an s-curve of size s"""
    t = np.linspace(0, 1, n)
    d = lean * t ** 1.7 + s * np.sin(t * math.pi * 1.6)
    return np.stack([d * math.cos(a), d * math.sin(a), h * t], 1)


def broadleaf(col, bark, seed=0, blossom=None):
    """a broad round tree, about 3.7 high: a bent trunk, two limbs and a crown of five clumps"""
    r = np.random.default_rng(seed); a = r.uniform(0, 6.28)
    p = _arc(1.75, r.uniform(0.1, 0.4), a, s=r.uniform(-0.08, 0.08)); p[0, 2] = -0.3
    tr = tube(p, [0.32, 0.2, 0.17, 0.15, 0.13], bark, n=9, flare=0.18, tip=False)
    x, y = p[-1][:2]
    q = [(x, y, 2.75, 1.0, 0.85)]
    m = 4
    for i in range(m):
        b = a + i / m * math.tau + r.uniform(-0.3, 0.3); d = r.uniform(0.62, 0.92)
        q.append((x + math.cos(b) * d, y + math.sin(b) * d, r.uniform(1.95, 2.55), r.uniform(0.62, 0.86), 0.84))
    limbs = [tube([p[3], (p[3] + np.array(c[:3])) / 2 + (0, 0, -0.1), c[:3]], [0.09, 0.07, 0.05], bark, n=5, tip=False) for c in q[1:3]]
    return merge([tr] + limbs + [crown(q, col, seed, top=blossom)])


def young(col, bark, seed=0):
    """a young bent tree, about 3 high: thin curved trunk, small crown of three clumps pushed to one side by the wind"""
    r = np.random.default_rng(seed); a = r.uniform(0, 6.28)
    p = _arc(1.9, r.uniform(0.6, 0.95), a, s=-0.12); p[0, 2] = -0.3
    x, y = p[-1][:2]; c, s = math.cos(a), math.sin(a)
    q = [(x, y, 2.25, 0.72, 0.8), (x + c * 0.6, y + s * 0.6, 2.0, 0.55, 0.78), (x - c * 0.5 - s * 0.2, y - s * 0.5 + c * 0.2, 2.1, 0.5, 0.8)]
    return merge([tube(p, [0.2, 0.13, 0.11, 0.09, 0.07], bark, n=8, flare=0.15, tip=False), crown(q, col, seed)])


def lollipop(col, bark, seed=0):
    """a round, tidy tree, about 3.5 high, from three clumps nearly on top of each other"""
    r = np.random.default_rng(seed)
    p = _arc(1.9, r.uniform(0, 0.12), r.uniform(0, 6)); p[0, 2] = -0.3
    q = [(0, 0, 2.6, 1.05, 0.92), (0.28, 0.1, 2.95, 0.72, 0.9), (-0.25, -0.2, 2.3, 0.85, 0.85)]
    return merge([tube(p, [0.26, 0.17, 0.15, 0.14, 0.13], bark, n=8, flare=0.15, tip=False), crown(q, col, seed, f=4, rough=0.05)])


def willow(col, bark, seed=0):
    """a drooping tree, about 3.8 high: a flat top and long hanging clumps around it"""
    r = np.random.default_rng(seed); a = r.uniform(0, 6)
    p = _arc(2.1, 0.3, a, s=0.1); p[0, 2] = -0.3
    x, y = p[-1][:2]
    q = [(x, y, 2.9, 1.05, 0.62)]
    for i in range(6):
        b = a + i / 6 * math.tau + r.uniform(-0.2, 0.2); d = r.uniform(0.95, 1.2)
        q.append((x + math.cos(b) * d, y + math.sin(b) * d, r.uniform(2.05, 2.35), r.uniform(0.42, 0.52), r.uniform(1.7, 2.3)))
    return merge([tube(p, [0.36, 0.23, 0.2, 0.17, 0.14], bark, n=9, flare=0.2, tip=False), crown(q, col, seed, bend=0.4)])


def pine(col, bark, seed=0):
    """a tiered pine, about 4 high: drooping skirts with scalloped rims, lighter toward the top"""
    r = np.random.default_rng(seed)
    parts = [tube(_arc(1.3, 0.05, 0.0) - (0, 0, 0.2), [0.24, 0.17, 0.15, 0.14, 0.13], bark, n=7, flare=0.15, tip=False)]
    col = np.asarray(col, float)
    lean = r.uniform(-0.05, 0.05, 2)
    for i in range(4):
        rr = (1.3 - i * 0.27) * r.uniform(0.94, 1.06); z = 0.7 + i * 0.72; h = 1.3 - i * 0.12
        tone = col * (0.88 + 0.08 * i)
        t = turned([(rr * 0.25, z + 0.22), (rr * 0.9, z - 0.02), (rr, z + 0.02), (rr * 0.6, z + h * 0.33), (rr * 0.26, z + h * 0.68), (0, z + h)],
                   [tone * 0.42, tone * 0.62, tone * 1.18, tone * 0.95, tone * 0.85, tone * 1.12], n=12, crisp=1.2, wave=(5, 0.07))
        N = t.N * 0.6 + np.array([0, 0, 0.3]) * (t.N[:, 2:3] > 0); N /= np.linalg.norm(N, axis=1)[:, None]
        ro = r.uniform(0, 1.2); c, s = math.cos(ro), math.sin(ro)
        parts.append(moved(Shape(t.V, t.F, N, np.clip(t.C, 0, 1)), lean[0] * z, lean[1] * z, 0, R=[[c, -s, 0], [s, c, 0], [0, 0, 1]]))
        parts[-1] = made_of(parts[-1], LEAF)
    return merge(parts)


def bare_tree(bark, seed=0, kind=0):
    """a twisted leafless tree, about 3.4 high. kind 0: tall and forked, 1: bent low like a hook, 2: split in two"""
    r = np.random.default_rng(seed); parts = []; a = r.uniform(0, 6.28)

    def limb(p0, a, up, L, r0, depth):
        t = np.linspace(0, 1, 5)
        b = a + r.uniform(-0.5, 0.5) * t * 2
        out = np.cos(up) * L
        p = np.stack([np.cos(b) * out * t, np.sin(b) * out * t, np.sin(up) * L * t + 0.22 * L * t * t + 0.05 * L * np.sin(t * 9)], 1) + p0
        parts.append(tube(p, r0 * (1 - 0.85 * t), bark, n=8 if depth == 0 else 6 if depth == 1 else 4, foot=0.9))
        if depth < 2:
            for s in (-1, 1):
                k = int(r.integers(2, 4))
                limb(p[k], a + s * r.uniform(0.6, 1.2), up * 0.6 + r.uniform(0, 0.3), L * r.uniform(0.45, 0.62), r0 * (1 - 0.85 * t[k]) * 0.75, depth + 1)
    if kind == 1:
        t = np.linspace(0, 1, 8); ang = t * 2.2
        p = np.stack([np.sin(ang) * 0.2 + (1 - np.cos(ang)) * 1.05, 0.12 * np.sin(t * 7), np.sin(ang) * 2.3 - 0.3], 1)
        p[:, :2] = np.stack([p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)], 1)
        parts.append(tube(p, 0.27 * (1 - 0.8 * t), bark, n=9, flare=0.25))
        for k in (3, 4, 5):
            limb(p[k], a + r.uniform(-1.2, 1.2), 0.9, r.uniform(0.7, 1.2), 0.09, 1)
    else:
        for s in ((0,) if kind == 0 else (-1, 1)):
            t = np.linspace(0, 1, 7); H = 3.3 if kind == 0 else r.uniform(2.3, 3.0)
            w = 0.16 * np.sin(t * 6 + s) + s * 0.85 * t ** 1.3
            p = np.stack([w * math.cos(a), w * math.sin(a) + 0.12 * np.sin(t * 5), H * t - 0.3], 1)
            parts.append(tube(p, (0.27 if kind == 0 else 0.2) * (1 - 0.86 * t), bark, n=9, flare=0.28))
            for k in (3, 4, 5):
                limb(p[k], a + (s or 1) * k * 2.2 + r.uniform(-0.4, 0.4), 0.55, r.uniform(0.8, 1.3) * (1.15 - 0.1 * k), 0.1, 1)
    return merge(parts)


def mushroom(cap, stem=(0.93, 0.88, 0.78), seed=0, spots=(1.0, 0.95, 0.86), n=16):
    """a plump mushroom, about 1.3 high, with a round cap, pale spots and a dark hollow under the rim"""
    r = np.random.default_rng(seed); cap = np.asarray(cap, float)
    st = tube(_arc(1.0, r.uniform(0, 0.16), r.uniform(0, 6)) - (0, 0, 0.1), [0.24, 0.18, 0.15, 0.14, 0.15], stem, n=9, tip=False, bands=0.02, mat=PLAIN)
    x, y = st.V[-9:, :2].mean(axis=0)
    c = turned([(0.12, 0.86), (0.6, 0.76), (0.72, 0.84), (0.66, 1.03), (0.45, 1.21), (0.2, 1.31), (0, 1.33)],
               [np.multiply(stem, 0.45), np.multiply(stem, 0.75), cap * 0.8, cap * 0.95, cap * 1.08, cap * 1.15, cap * 1.18], n=n, crisp=1.0)
    parts = [st, moved(Shape(c.V, c.F, c.N, np.clip(c.C, 0, 1)), x, y)]
    D, F = geodesic(1)
    for i in range(6):
        a = i * 2.4 + r.uniform(0, 0.6); d = 0.16 + 0.42 * (i / 6)
        z = 1.33 - 0.62 * d ** 2.1 / 0.72
        V = D * (0.1, 0.1, 0.04) * r.uniform(0.7, 1.2) + (x + math.cos(a) * d, y + math.sin(a) * d, z)
        parts.append(Shape(V, F, D, np.broadcast_to(np.asarray(spots, float), V.shape)))
    return merge(parts)


def leaf_blade(L, w, bend, n=3):
    """a grass blade or petal strip along +x that rises and bends over: (V, F), one-sided"""
    t = np.linspace(0, 1, n)
    x = L * bend * t ** 1.6; z = L * t * (1 - 0.35 * bend * t)
    V, F = [], []
    for i in range(n - 1):
        ww = w * (1 - t[i] ** 1.5 * 0.9)
        V += [(x[i], -ww, z[i]), (x[i], ww, z[i])]
    V.append((x[-1], 0, z[-1]))
    for i in range(n - 2):
        F += [(2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2)]
    F.append((2 * n - 4, 2 * n - 3, 2 * n - 2))
    return np.array(V, float), np.array(F)


def petal(L, w, up, curl, col, tip, n=4):
    """a rounded petal along +x, cupped across and curled along its length, with a real edge: two skins 3 cm apart"""
    t = np.linspace(0, 1, n + 1)
    half = w * np.sin(np.clip(t * 0.86 + 0.1, 0, 1) * math.pi) ** 0.7
    ang = up - curl * t
    x = np.concatenate([[0], np.cumsum(np.cos(ang[1:]) * L / n)]); z = np.concatenate([[0], np.cumsum(np.sin(ang[1:]) * L / n)])
    top = []
    for i in range(n + 1):
        for s in (-1, 0, 1):
            top.append((x[i], s * half[i], z[i] + abs(s) * half[i] * 0.35))
    T = np.array(top); F = []
    for i in range(n):
        for s in range(2):
            a = i * 3 + s
            F += [(a, a + 3, a + 4), (a, a + 4, a + 1)]
    F = np.array(F); N = vertex_normals(T, F)
    if N[:, 2].mean() < 0:
        F = F[:, ::-1]; N = -N
    C = mix(np.asarray(col, float), np.asarray(tip, float), 0)[None] * (1 - t.repeat(3)[:, None]) + np.asarray(tip, float)[None] * t.repeat(3)[:, None]
    m = len(T)
    return Shape(np.concatenate([T, T - N * 0.03 * L]), np.concatenate([F, F[:, ::-1] + m]), np.concatenate([N, -N]), np.clip(np.concatenate([C, C * 0.82]), 0, 1))
