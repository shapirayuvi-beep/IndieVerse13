"""Crystals with a real habit (stage R5): six-sided, no two sides alike, a point that sits off the middle, steps where growth stopped, some broken off. The paint is cloudy violet
at the foot and clear cyan at the tip, with veils inside and pale worn edges."""
from sculpt import *


def crystalpaint(name='crystal', foot='#3d2c74', mid='#5a54b4', tip='#7fd6dc', edge='#d8f4f4'):
    p = Paint(name); t = p.val('part'); cloud = p.noise(1.3, detail=6, warp=.8); veil = p.noise(1.5, (1, 1, .12), 4, .5, off=5); fine = p.noise(14, detail=4, off=9); u = p.math('ADD', t, p.math('MULTIPLY', p.math('SUBTRACT', cloud, .5), .55))
    c = p.mix(p.ramp(u, .02, .45), lin(foot), lin(mid)); c = p.mix(p.ramp(u, .42, .95), c, lin(tip)); v = p.math('SUBTRACT', 1.0, p.ramp(p.math('ABSOLUTE', p.math('SUBTRACT', veil, .5)), .0, .035)); c = p.mix(p.math('MULTIPLY', v, .26), c, lin('#c4e4ee'))
    c = p.mix(p.math('MULTIPLY', p.ramp(cloud, .56, .74), .38), c, lin('#a99fd6')); c = p.scale(c, p.math('MULTIPLY_ADD', fine, .35, .82)); c = p.mix(p.math('MULTIPLY', p.edges(.035), .85), c, lin(edge)); p.col = c; p.height, p.depth, p.rough = p.math('ADD', p.math('MULTIPLY', p.noise(5, (1, 1, 6), 3, off=2), .6), fine), .004, .24; return p


def _part(o, lo, h):
    n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', co); z = co.reshape(-1, 3)[:, 2]; a = o.data.attributes.get('part') or o.data.attributes.new('part', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip((z - lo) / h, 0, 1).astype(np.float32)); return o


def spire(h, r, mat, M, seed=0, broken=False, dark=0.0, bevel=True):
    """one crystal h high standing on the frame M"""
    q = random.Random(seed); an = [(i + q.uniform(-.17, .17)) / 6 * math.tau for i in range(6)]; rr = [r * q.uniform(.80, 1.14) for _ in an]; bm = bmesh.new(); neck = h * q.uniform(.70, .82); ox, oy = q.uniform(-.38, .38) * r, q.uniform(-.38, .38) * r; ring = lambda k, zz: [bm.verts.new((math.cos(a) * w * k, math.sin(a) * w * k, z)) for a, w, z in zip(an, rr, zz)]
    R0 = ring(.84, [-.25 * r] * 6); R1 = ring(1.0, [neck * .42 + q.uniform(-.05, .05) * h] * 6); R2 = ring(.95, [neck + q.uniform(-.07, .07) * h for _ in an]); S = [R0, R1, R2]
    if broken: R3 = [bm.verts.new((v.co.x * .55 + ox, v.co.y * .55 + oy, neck * q.uniform(.98, 1.10))) for v in R2]; S.append(R3); bm.faces.new(R3)
    else: a, b = bm.verts.new((ox, oy, h)), None; [bm.faces.new((R2[i], R2[(i + 1) % 6], a)) for i in range(6)]
    for A, B in zip(S, S[1:]):
        for i in range(6): bm.faces.new((A[i], A[(i + 1) % 6], B[(i + 1) % 6], B[i]))
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r * .035, segments=1, affect='EDGES')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = finish(bm, mat, None, seed); _part(o, h * (-dark), h * (1 + dark)); o.data.transform(M); return o


def cluster(n, r, hs, mat, M, seed=0, lean=(.15, .6), fat=.10):
    """n crystals from one root, the tallest in the middle"""
    q = random.Random(seed); out = []
    for i in range(n): a = i * 2.4 + q.uniform(-.3, .3); d = 0 if i == 0 else r * math.sqrt(i / n); h = hs[1] if i == 0 else q.uniform(*hs) * (1 - .45 * i / n); out.append(spire(h, h * fat * q.uniform(.8, 1.25), mat, M @ Matrix.Translation((math.cos(a) * d, math.sin(a) * d, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(q.uniform(*lean) * (0.25 if i == 0 else 1), 4, 'Y'), seed * 31 + i, broken=i > 1 and q.random() < .22, bevel=h > .5))
    return out


def slate(name='slate'): return rock(name, '#4d4666', '#292440', '#7a7296', moss='#5d6a78', moss2='#8a93a0', bump=.014, scale=1.2, ink='#cfa653', lichen='#8f8aa8')


def sheets(P, plates):
    """thin split plates: (centre, half sizes, 3x3 turn)"""
    d = np.full(len(P), 9.0)
    for c, hf, M in plates:
        q = float(np.linalg.norm(hf)) + .4; k = np.flatnonzero((np.abs(P - c) < q).all(1))
        if len(k): Q = (P[k] - c) @ M; e = np.maximum(box(Q, (0, 0, 0), hf, .02), np.abs(Q[:, 0]) / hf[0] * .7 + np.abs(Q[:, 1]) / hf[1] * .7 - 1.0 - .25 * np.sin(c[0] * 5)); d[k] = np.minimum(d[k], np.maximum(box(Q, (0, 0, 0), hf, .02), e * min(hf[0], hf[1]) * .8))
    return d
