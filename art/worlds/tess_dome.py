"""Tessera's Clockwork Observatory: a drum of cut stone whose joints still let light through, a copper dome gone green with an open slit, a geared brass ring 16 m across with its
scale and drive, and the door in the middle of a gear. Everything here is straight, exact and very old. Beside it: the seven stones of the puzzle cube, as parts that can move."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from inside import glows
reset(); RAD = 25.0; R = random.Random(14); DD = 5.6; FZ = ground(0, -DD, RAD) + .05; F = FZ; plainm = bpy.data.materials.new('plain')
teal = rock('tealstone', '#4a7f80', '#2b5358', '#7fb0a8', moss='#4b6a44', moss2='#7f8f56', bump=.012, scale=1.5, ink='#c9a85a', lichen='#b9c4a8'); pale = rock('palestone', '#a8b3a2', '#6f8078', '#d2d4bd', moss='#4b6a44', moss2='#7f8f56', bump=.012, scale=1.5, ink='#2f565a', lichen='#d8cfa4')
br = iron('brass', '#a07a38', '#f0d48c', '#4f7d70', rusty=.22, metal=.8, bump=.004).m; brd = iron('brassdark', '#75592c', '#cfae6c', '#47706a', rusty=.35, metal=.75, bump=.005).m; fe = iron('iron', '#2c3438', '#7c898c', '#5b4030').m; cream = flat('letters', '#ecdfb4', .7).m; oak = wood('oak', '#54504a', '#262726', '#8a8474', paint='#2d6670', worn=.45).m
cop = Paint('copper'); n1 = cop.noise(.8, detail=5, warp=.5); n2 = cop.noise(5, detail=5, off=4); n3 = cop.noise(19, detail=4, off=8); run = cop.noise(2.6, (1, 1, .12), 5, off=11); c_ = cop.mix(cop.ramp(n1, .34, .66), lin('#5fa48f'), lin('#8cc4ab')); c_ = cop.mix(cop.math('MULTIPLY', cop.ramp(run, .50, .66), .7), c_, lin('#b7d9c2')); c_ = cop.mix(cop.math('MULTIPLY', cop.ramp(cop.math('ADD', n2, cop.math('MULTIPLY', cop.edges(.03), .30)), .60, .74), .85), c_, lin('#8a5334')); c_ = cop.mix(cop.math('MULTIPLY', cop.ramp(cop.hollow(dist=.08), .1, .6), .75), c_, lin('#24453f')); cop.col = cop.scale(c_, cop.math('MULTIPLY_ADD', n3, .5, .75)); cop.height, cop.depth, cop.rough, cop.metal = cop.math('ADD', n3, cop.math('MULTIPLY', n2, .5)), .006, cop.math('MULTIPLY_ADD', n2, .3, .42), .35
K, G, ST = [], [], []


def turned(a, b=0.0, c=0.0): return np.array((Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(b, 3, 'X') @ Matrix.Rotation(c, 3, 'Y')))
def blocks(ST, base):
    def f(P):
        d = base(P)
        for i, (c, half, M, rnd) in enumerate(ST):
            q = float(np.linalg.norm(half)) + .35; k = np.flatnonzero((np.abs(P - c) < q).all(1))
            if len(k): d[k] = np.minimum(d[k], box((P[k] - c) @ M, (0, 0, 0), half, rnd))
        return d
    return f


# ---------------------------------------------------------------- the drum: six courses, each stone a hand's width out of line, some lost
rn = np.random.default_rng(3); z = F - .55; HS = [.75, 1.55, 1.15, 1.45, .95, 1.55, .75]; tone = []
for row, h in enumerate(HS):
    n = 16 if row else 20; r0 = 4.92 + (.42 if row == 0 else .0) + (.16 if row in (2, 4) else 0) + (.22 if row == 6 else 0)
    for i in range(n):
        a = (i + .5 * (row % 2)) / n * math.tau; w = 2 * r0 * math.sin(math.pi / n)
        if abs(math.atan2(math.sin(a), math.cos(a))) < .335 and row < 4: continue
        if (row, i) in ((3, 5), (5, 11), (1, 9)): continue                    # fallen out: the works show through
        out = r0 + rn.uniform(-.035, .05) + (.14 if (row, i) in ((3, 6), (5, 10), (4, 3)) else 0); ST.append(((math.sin(a) * out, -math.cos(a) * out, z + h / 2), (w / 2 - .035, .34, h / 2 - .035), turned(a), .035)); tone.append(row)
    z += h
ZT = z
for i, (x, y, s, t) in enumerate(((7.9, -2.6, .62, .4), (8.5, -1.2, .36, 1.2), (-7.6, 1.8, .55, 2.0), (-8.2, 3.2, .4, .2), (4.0, 7.6, .6, .8), (-4.6, 7.3, .5, .1))): ST.append(((x, y, ground(x, y, RAD) + s * .35), (s, s * .55, s * .7), turned(t, .22, .15 * (-1) ** i), .04))
for i in range(30):                                                         # a ring of laid slabs round the foot, opening to the way in
    a = (i + .5) / 30 * math.tau; q = 6.35 + .10 * (i % 2)
    if abs(math.atan2(math.sin(a), math.cos(a))) > .3: x, y = math.sin(a) * q, -math.cos(a) * q; ST.append(((x, y, ground(x, y, RAD) + .02), (.62, .72, .16), turned(a, .05), .04))
def core(P): r = np.hypot(P[:, 0], P[:, 1]); d = np.maximum(np.abs(r - 4.45) - .16, np.maximum(P[:, 2] - ZT + .05, F - .5 - P[:, 2])); return np.maximum(d, -np.maximum(np.abs(P[:, 0]) - 1.6, np.maximum(P[:, 1], P[:, 2] - F - 4.2)))
def drum(P): d = blocks(ST, core)(P); return d
c = Clay(drum, (-9.4, -7.8, -2.6), (9.4, 8.8, ZT + .3), .10 if FAST else .055); V = c.V.copy(); r = np.hypot(V[:, 0], V[:, 1]); a = np.arctan2(V[:, 0], -V[:, 1]); N0 = c.nrm(); hgt = V[:, 2] - ground(V[:, 0], V[:, 1], RAD)
wear = np.clip(fb(V, .5, 3, 7) * .8 + .5, .15, 1); c.push((fb(V, 1.6, 4, 5) * .012 - np.abs(fb(V, 3.2, 3, 2)) * .022 * wear) - .07 * np.clip(fb(V, .9, 3, 11) - .62, 0, 1)); sh = c.shade(12); N = c.nrm()
z3 = F - .55 + sum(HS[:4]); z4 = z3 + HS[4]; u = a * 5.05; w = V[:, 2] - (z3 + z4) / 2; ink = np.zeros(len(V)); face = (r > 5.05) & (np.abs(N0[:, 0] * np.sin(a) - N0[:, 1] * np.cos(a)) > .8)      # an engraved band: circles, rays and small squares, inlaid with brass
k = (u / 1.98 + .25) % 1 * 1.98 - .99; ink = np.where(np.abs(np.hypot(k, w) - .27) < .030, 1, ink); ink = np.where((np.hypot(k, w) < .09), 1, ink); ink = np.where((np.abs(w) < .025) & (np.abs(k) > .38) & (np.abs(k) < .86), 1, ink); ink = np.where(np.abs(np.abs(np.abs(k) - .62) + np.abs(w) - .16) < .025, 1, ink); ink = np.where(np.abs(np.abs(w) - .40) < .020, 1, ink) * face * (V[:, 2] > z3 + .03) * (V[:, 2] < z4 - .03); c.push(-c.soften(ink * 1.0, 1) * .025)
h = c.done(teal.m, 3, moss=np.clip((1.3 - hgt) / 1.8, 0, .75) + np.clip((N[:, 2] - .4), 0, 1) * .7, deep=np.clip(sh * 16, -1, 1), ink=ink); h.data.materials.append(pale.m); me = h.data; ce = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('center', ce); ce = ce.reshape(-1, 3); pr, pz = np.hypot(ce[:, 0], ce[:, 1]), ce[:, 2]; pa = np.arctan2(ce[:, 0], -ce[:, 1])
z2 = z3 - HS[3]; n = 16; which = np.floor(pa / math.tau * n - .5 * (np.digitize(pz, np.cumsum([F - .55] + HS)) - 1) % 2 + .5).astype(int); me.polygons.foreach_set('material_index', (((pz > z2) & (pz < z3) & (which % 5 == 1) & (pr < 5.6)) | ((pz > ZT - HS[6]) & (pr < 5.8)) | ((pr > 5.9) & (which % 3 == 0))).astype(np.int32)); tick('drum')
G.append((lathe([(4.64, F), (4.64, ZT - .1)], plainm, sides=48), '#8a6a34', '#d8b264'))

# ---------------------------------------------------------------- the dome: copper sheets with standing seams, a slit with its shutters pushed open
RD, HD, Z0 = 4.98, 5.55, ZT; at_ = lambda t, l=0.0: ((RD + l) * max(0.0, math.cos(t)) ** .92, Z0 + (HD + l) * math.sin(t))
def dome(P):
    x, y, z = P.T; r = np.hypot(x, y); zz = (z - Z0) / HD; t = np.arcsin(np.clip(zz, 0, 1)); q = np.hypot(r / RD, np.maximum(zz, 0)) - 1; d = q * RD * .95; d = np.maximum(d, Z0 - z); a = np.arctan2(x, -y); g = np.abs(((a / math.tau * 26 + .5) % 1) - .5) * math.tau / 26 * r; d = d - .06 * np.clip(1 - g / .055, 0, 1) * (zz < .97); lay = np.floor(t / .34); f = t / .34 - lay; d = d - .035 * (1 - f) * (zz < .97)
    d = d - .05 * np.clip(fb(P, .55, 3, 5) - .2, 0, 1) * -1; slit = np.maximum(np.maximum(np.abs(x) - .74, y - .7), -(z - Z0 - 1.55)); d = cut(d, slit, .02); return np.maximum(d, -(np.hypot(r / (RD - .3), np.maximum(zz, 0) * 1.05) - 1) * RD)
c = Clay(dome, (-5.4, -5.4, Z0 - .2), (5.4, 5.4, Z0 + HD + .5), .09 if FAST else .05); V = c.V.copy(); c.push(fb(V, .9, 3, 5) * .03 + fb(V, 2.5, 3, 7) * .012); dm = c.done(cop.m, 4); tick('dome')
K.append(lathe([(4.9, Z0 - .12), (5.36, Z0 - .06), (5.46, Z0 + .10), (5.36, Z0 + .26), (5.04, Z0 + .32)], br, sides=56, rough=.012))
for s in (-1, 1):
    K.append(tube([(s * .80, -math.sqrt(max(0, at_(t, .10)[0] ** 2 - .64)), at_(t, .10)[1]) for t in np.linspace(.27, 1.40, 14)], .125, br, seed=5 + s, sides=7, rough=.008))
    P = []; bm = bmesh.new(); T = np.linspace(.30, 1.36, 13); VV = [[bm.verts.new((s * (1.0 + u * .92), -math.sqrt(max(0, at_(t, .16)[0] ** 2 - (1.0 + u * .92) ** 2)), at_(t, .16)[1])) for u in (0, .5, 1)] for t in T]      # the shutter, slid to its side
    for i in range(12):
        for j in range(2): bm.faces.new((VV[i][j], VV[i][j + 1], VV[i + 1][j + 1], VV[i + 1][j]))
    thicken(bm, .09); K.append(finish(bm, cop.m, None, 8 + s))
bm = bmesh.new(); T = np.linspace(.30, 1.42, 14); VV = [[bm.verts.new((x, -math.sqrt(max(0, at_(t, -.42)[0] ** 2 - x * x)), at_(t, -.42)[1])) for x in (-.8, 0, .8)] for t in T]
for i in range(13):
    for j in range(2): bm.faces.new((VV[i][j], VV[i][j + 1], VV[i + 1][j + 1], VV[i + 1][j]))
G.append((finish(bm, plainm, None), '#7a5a28', '#f2d288')); K.append(lathe([(.55, Z0 + HD - .06), (.62, Z0 + HD + .1), (.42, Z0 + HD + .24), (.30, Z0 + HD + .5), (.40, Z0 + HD + .56), (.05, Z0 + HD + .62)], br, sides=20))
TE = Matrix.Translation((0, -3.4, Z0 + 2.7)) @ Matrix.Rotation(math.radians(38), 4, 'X'); K.append(lathe([(.30, -.8), (.33, -.6), (.31, .9), (.40, .95), (.42, 1.7), (.46, 1.74), (.46, 1.86), (.36, 1.88), (.34, 1.5)], br, TE, sides=18, rough=.004))      # the great telescope looks out

# ---------------------------------------------------------------- the ring: a toothed wheel with an engraved scale, on two bearings, driven by a pinion
RG = Matrix.Translation((0, 0, F + 8.75)) @ Matrix.Rotation(math.radians(24), 4, 'Y') @ Matrix.Rotation(math.radians(-7), 4, 'X')
def ringform(P):
    x, y, z = P.T; r = np.hypot(x, y); a = np.arctan2(y, x); th = a * 7.7; d = np.maximum(np.abs(r - 7.62) - .20, np.abs(z) - .46); d = np.maximum(d, -np.maximum(np.maximum(np.abs(r - 7.95) - .20, np.abs(z) - .30), 0 * r - 1)); d = np.minimum(d, np.maximum(np.abs(r - 7.60) - .32, np.abs(np.abs(z) - .42) - .055))
    k = np.abs(((th / (math.tau * 7.7 / 120)) % 1) - .5) * (math.tau * 7.7 / 120); tooth = np.maximum(np.maximum(np.abs(r - 7.36) - .15, np.abs(z) - .22), k - .10); d = np.minimum(d, tooth); k2 = np.abs(((th / (math.tau * 7.7 / 24)) % 1) - .5) * (math.tau * 7.7 / 24); d = np.minimum(d, np.maximum(np.maximum(np.abs(r - 7.86) - .06, np.abs(z) - .24), k2 - .035)); k3 = np.abs(((th / (math.tau * 7.7 / 120) + .5) % 1) - .5) * (math.tau * 7.7 / 120); return np.minimum(d, np.maximum(np.maximum(np.abs(r - 7.84) - .035, np.abs(z + .12) - .10), k3 - .022))
c = Clay(ringform, (-8.3, -8.3, -.7), (8.3, 8.3, .7), .06 if FAST else .038); V = c.V.copy(); c.push(fb(V, 1.5, 3) * .012); sh = c.shade(8); rg = c.done(br, 6, deep=sh * 0); rg.data.transform(RG); tick('ring')
for s in (-1, 1):
    K.append(lathe([(.62, 4.75), (.66, 4.95), (.46, 5.1), (.30, 5.3), (.26, 6.9), (.38, 7.0), (.42, 7.34)], brd, RG @ at(ry=s * 90), sides=16, rough=.008)); K += [tube([(s * 5.05, y, -.0), (s * 6.95, y * .45, .0)], .065, br, RG, sides=6) for y in (-.55, .55)]
def gearform(r, th, teeth, spokes, hub):
    def f(P):
        x, y, z = P.T; q = np.hypot(x, z); a = np.arctan2(z, x); t = np.clip(np.cos(a * teeth) * 2.2, -1, 1) * .5 + .5; d = np.maximum(q - r * (.87 + .13 * t), np.abs(y) - th / 2)
        if spokes: d = np.maximum(d, -np.maximum(np.maximum(q - r * .68, r * .26 - q), -(np.abs(((a / math.tau * spokes) % 1) - .5) * math.tau / spokes * q - r * .075))); d = np.maximum(d, -np.maximum(np.abs(q - r * .76) - r * .02, th * .42 - np.abs(y)))
        d = np.minimum(d, np.maximum(q - r * hub, np.abs(y) - th * .85)); return d
    return f
def gear(M, r, th, teeth, spokes=5, hub=.15, m=None, hole=0):
    f = gearform(r, th, teeth, spokes, hub); e = f if not hole else (lambda P: np.maximum(f(P), hole - np.hypot(P[:, 0], P[:, 2]))); c = Clay(e, (-r - .1, -th - .05, -r - .1), (r + .1, th + .05, r + .1), .055 if FAST else .034); V = c.V.copy(); c.push(fb(V, 2, 3, r) * .008); o = c.done(m or br, r); o.data.transform(M); HG.append(o)
HG = []
gear(at(0, -DD - .10, F + 1.80), 2.42, .40, 20, 0, 0, hole=1.86); tick('gears')
for a, zz, r_, t in ((1.18, 2.5, 1.5, 15), (1.63, 4.25, .98, 10), (-1.14, 3.0, 1.32, 13), (-1.60, 1.55, 1.02, 10), (2.35, 3.4, 1.7, 17), (-2.5, 3.9, 1.4, 14)): gear(Matrix.Rotation(a, 4, 'Z') @ at(0, -5.50, F + zz), r_, .24, t, 5, .16, br if t % 2 else brd); K.append(tube([Matrix.Rotation(a, 4, 'Z') @ Vector((0, y, F + zz)) for y in (-5.9, -5.0)], .13, fe, sides=8))
# the drive: a shaft from the drum up to the ring's teeth
K.append(tube([(-5.35, -.6, F + 1.4), (-6.1, -.4, F + 4.4), (-6.65, -.25, F + 10.9)], [.13, .12, .11], brd, seed=30, sides=9)); K += [slab((1.5, .34, .24), brd, at(-5.6, -.45, F + z_), seed=31 + i, cuts=(2, 0, 0), edge=.04, rough=.01, grain='x') for i, z_ in enumerate((2.0, 5.2))]; gear(Matrix.Translation((-6.62, -.25, F + 11.0)) @ Matrix.Rotation(math.radians(24), 4, 'Y') @ at(rx=90), .55, .5, 9, 0, .3, br)

# ---------------------------------------------------------------- the way in: a round-headed frame of nine cut stones inside the gear, a door that slides apart
pts = [(-1.4, -.4), (-1.4, .9), (-1.4, 2.0)] + [(math.sin(t) * 1.4, 2.0 + math.cos(t) * 1.4) for t in np.linspace(-math.pi / 2, math.pi / 2, 8)[1:-1]] + [(1.4, 2.0), (1.4, .9), (1.4, -.4)]
FR = []
for p0, p1 in zip(pts, pts[1:]): m_ = ((p0[0] + p1[0]) / 2 * 1.10, (p0[1] + p1[1]) / 2 + (.12 if p1[1] > 2 and p0[1] >= 2 else 0)); FR.append(((m_[0], -DD + .28, F + m_[1]), (.26, .78, math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 2 + .005), np.array(Matrix.Rotation(math.atan2(p1[0] - p0[0], p1[1] - p0[1]), 3, 'Y')), .03))
FR += [((s * 2.0, -DD + .55, F + 1.6), (.42, .55, 1.9), np.eye(3), .04) for s in (-1, 1)] + [((0, -DD + .5, F + 3.95), (2.4, .5, .42), np.eye(3), .04)] + [((0, -DD - .35, F - .12), (1.5, .6, .14), np.eye(3), .03), ((0, -DD - 1.1, F - .22), (1.75, .55, .16), np.eye(3), .03)]
for x in (-1, 1):
    for y, h_ in ((-6.7, .9), (-5.75, 1.6)): X = x * (3.6 + (y + 6.7) * .7); FR.append(((X, y, ground(X, y, RAD) + h_ / 2 - .1), (.42, .42, h_ / 2 + .2), turned(x * .5), .035)); FR.append(((X, y, ground(X, y, RAD) + h_ + .12), (.34, .34, .09), turned(x * .5), .03))
c = Clay(blocks(FR, lambda P: np.full(len(P), 9.0)), (-4.9, -7.6, -2.4), (4.9, -4.0, F + 4.7), .07 if FAST else .04); V = c.V.copy(); c.push(fb(V, 1.6, 4, 5) * .012 - np.abs(fb(V, 3.2, 3, 2)) * .016); sh = c.shade(12); N = c.nrm(); hgt = V[:, 2] - ground(V[:, 0], V[:, 1], RAD); fr = c.done(pale.m, 9, moss=np.clip((.6 - hgt), 0, .7) + np.clip(N[:, 2] - .5, 0, 1) * .4, deep=np.clip(sh * 16, -1, 1))
for s in (-1, 1):
    for i in range(3): w_ = .40; xm = s * (.62 + i * .27) ; K.append(slab((.27, .09, 2.0 + math.sqrt(max(.02, 1.9 - xm * xm)) + .1), oak, at(s * (.52 + i * .275), -DD + .55, F + (2.0 + math.sqrt(max(.02, 1.9 - xm * xm))) / 2), seed=60 + i + s * 4, cuts=(0, 0, 6), edge=.012, rough=.004))
    K += [slab((.86, .03, .12), br, at(s * .80, -DD + .49, F + z_), seed=70 + int(z_ * 3), cuts=(4, 0, 0), edge=.008, grain='x') for z_ in (.5, 1.5, 2.5)]; K.append(ball((.14, .14, .14), br, Matrix.Translation((s * 3.6 * 1.0, -6.7, ground(3.6, -6.7, RAD) + 1.35)), seg=12))
G.append((slab((2.8, .02, 3.5), plainm, at(0, -DD + .95, F + 1.7)), '#d9b46a', '#fff0c0'))
for t, ch in zip(np.linspace(-.50, .50, 11), 'OBSERVATORY'): K.append(words(ch, .74, cream, Matrix.Rotation(t, 4, 'Z') @ at(0, -5.62, F + 5.42), depth=.05))
sg = [slab((.60, .12, .92), oak, Matrix.Rotation(t, 4, 'Z') @ at(0, -5.52, F + 5.42), seed=80 + i, cuts=(1, 0, 1), edge=.012, rough=.004) for i, t in enumerate(np.linspace(-.52, .52, 11))]; K += sg; K += [tube([Matrix.Rotation(t, 4, 'Z') @ Vector((0, -5.60, F + 5.42 + s * .47)) for t in np.linspace(-.6, .6, 15)], .045, br, sides=6) for s in (-1, 1)]
for s in (-1, 1): K.append(tube([(s * 2.35, -DD + .1, F + 3.05), (s * 2.6, -DD - .35, F + 3.2), (s * 2.62, -DD - .62, F + 3.08)], [.05, .045, .035], br, sides=6)); P_, gl = lantern(at(s * 2.62, -DD - .62, F + 3.04), br, fe, 1.7); K += P_; G.append((gl, '#e8c06a', '#fff0c0'))
high = join([h, dm, rg, fr] + HG); print('dense', tri_count(high), 'kept', sum(tri_count(k) for k in K))
finish_landmark('tess_dome', high, 52000, 25, dict(near=40), weight=lambda q: 1.5 if q.y < -4.6 and q.z < 6 else .8 if q.y > 2 else 1.0, parts=dict(glow=glows(G) if not os.environ.get('ART_LOOK') else None), keep=K, reach=.14)
