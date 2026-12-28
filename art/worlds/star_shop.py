"""Bazaar's Star Shop: a market hall of adobe and carved sandstone, heavy at the foot and rounded by a century of wind, with buttresses, small deep windows, a ribbed dome in worn
violet tiles and a star of hammered gold plates on an iron stand. Sand lies against its walls; patched cloth on poles shades the goods on both sides."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from inside import glows

reset(); RAD = 32.0; R = random.Random(17); DD = 7.0; F = ground(0, -DD, RAD) + .12; plainm = bpy.data.materials.new('plain')
adobe = rock('adobe', '#d3a873', '#946a47', '#ecd0a0', moss='#d9b57c', moss2='#ecd19c', bump=.012, scale=1.2, ink='#7a4a34', lichen='#e6cda2'); carved = rock('carved', '#c08d5e', '#7d5439', '#e0b98a', moss='#d9b57c', moss2='#ecd19c', bump=.012, scale=1.6, lichen='#d8bd92')
oak = wood('oldwood', '#7a5236', '#3a261a', '#a87c52', bump=.008).m; blue = wood('door', '#7a5236', '#3a261a', '#a87c52', paint='#5b4a86', worn=.5).m; fe = iron('iron', '#39322f', '#8a7c70', '#8a4d2c').m; br = iron('brass', '#a07a38', '#f0d48c', '#6a7d60', rusty=.25, metal=.8, bump=.003).m; rope = wood('rope', '#b39a6c', '#7a633f', '#d6c193', bump=.003).m; cream = flat('letters', '#f6e3b4', .6).m
gold = iron('stargold', '#c08a2e', '#ffdf8e', '#8a5a2a', rusty=.18, metal=.75, bump=.012).m; CL = [cloth('brick', '#b04a38').m, cloth('linen', '#e6d2a8').m, cloth('violet', '#6a4c8c').m, cloth('ochre', '#d09a44').m]
tilep = Paint('domeTiles'); n1 = tilep.noise(.7, detail=5, warp=.4); n2 = tilep.noise(4.5, detail=5, off=3); n3 = tilep.noise(17, detail=4, off=8); q_ = tilep.mix(tilep.ramp(n1, .34, .66), lin('#453862'), lin('#6f5f8c')); q_ = tilep.mix(tilep.math('MULTIPLY', tilep.ramp(n2, .56, .72), .8), q_, lin('#a58ab8')); q_ = tilep.mix(tilep.math('MULTIPLY', tilep.val('part'), .9), q_, lin('#c49a78')); q_ = tilep.mix(tilep.math('MULTIPLY', tilep.ramp(tilep.val('deep'), .02, .4), .85), q_, lin('#33264a')); q_ = tilep.mix(tilep.ramp(tilep.val('moss'), .3, .7), q_, lin('#dcb880')); tilep.col = tilep.scale(q_, tilep.math('MULTIPLY_ADD', n3, .6, .7)); tilep.height, tilep.depth, tilep.rough = tilep.math('ADD', n3, n2), .006, tilep.math('MULTIPLY_ADD', n2, .35, .32)
roof = stone('rooftile', '#b2553a', '#6f3224', '#d58a5e', lichen='#d9bd8c', bump=.006, mossy=False).m; K, G = [], []; Y0 = .2


def rbox(P, hx, hy, r): a, b = np.abs(P[:, 0]) - hx + r, np.abs(P[:, 1]) - hy + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
WIN = [(s * 5.3, -5.0, F + 2.5, .62, 1.05, 0) for s in (-1, 1)] + [(s * 8.0, y, F + 3.2, .42, .72, 90 * s) for s in (-1, 1) for y in (-1.6, 2.2)] + [(x, 5.4, F + 2.8, .5, .85, 180) for x in (-4.4, 0, 4.4)]
DW = [(math.sin(a) * 6.1, Y0 - math.cos(a) * 6.1, F + 7.15, .36, .58, math.degrees(a)) for a in [(i + .5) / 14 * math.tau for i in range(14)]]


# ---------------------------------------------------------------- the hall
def hall(P):
    x, y, z = P.T; h = z - F; t = np.clip(h / 5.4, 0, 1); lean = .62 * (1 - t) ** 1.7; soft = .11 * fb(P, .45, 3, 4); d = np.maximum(rbox(P, 8.05 + lean, 5.0 + lean, 2.4) - soft, np.maximum(h - 5.75 - .10 * fb(P, .6, 2, 2), -h - 3.6)); d = np.minimum(d, np.maximum(rbox(P, 8.75, 5.7, 2.7) - .5 * soft, np.maximum(h - .55, -h - 3.6)))
    d = np.maximum(d, -np.maximum(rbox(P, 7.45, 4.4, 2.0), 5.1 - h))                            # a parapet round a flat roof
    for bx, by, wx, wy in [(s * 3.75, -5.1, .55, .85) for s in (-1, 1)] + [(s * 7.0, -4.6, .60, .9) for s in (-1, 1)] + [(s * 8.3, .35, .95, .55) for s in (-1, 1)] + [(s * 8.0, 4.3, .8, .6) for s in (-1, 1)] + [(x, 5.2, .55, .85) for x in (-2.2, 2.2)]:      # buttresses that lean on the wall
        k = 1 - .62 * np.clip(h / 5.0, 0, 1) ** .8; d = add(d, np.maximum(np.maximum(np.abs(x - bx) - wx * (k if wx > wy else 1), np.abs(y - by) - wy * (k if wy > wx else 1)) * .9 - soft, np.maximum(h - 4.7, -h - 3)), .30)
    r = np.hypot(x, y - Y0); d = np.minimum(d, np.maximum(r - 6.45 - .5 * soft, np.maximum(h - 8.25, 5 - h))); d = np.maximum(d, -np.maximum(r - 5.7, np.maximum(h - 9, 5.4 - h)))
    for hh, w in ((8.05, .30), (6.15, .20)): d = np.minimum(d, np.maximum(np.abs(r - 6.45) - w, np.abs(h - hh) - .17) - .03)
    porch = np.maximum(np.maximum(np.abs(x) - 3.05 + .25 * np.clip(h / 6, 0, 1) - soft * .6, np.abs(y + 6.0) - 1.08 - .25 * (1 - np.clip(h / 3, 0, 1)) ** 2), np.maximum(h - 5.75 - .55 * np.sqrt(np.maximum(0, 1 - (x / 3.1) ** 2)), -h - 3)); d = add(d, porch, .16); d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - 2.9, np.abs(y + 7.3) - 1.1), np.abs(h + .4) - .42))
    dr = np.minimum(np.maximum(np.abs(x) - 1.42, h - 2.45), np.hypot(x, h - 2.45) - 1.42); d = np.maximum(d, -np.maximum(np.maximum(dr, y + 5.35), -h)); d = np.maximum(d, -np.maximum(np.maximum(np.minimum(np.maximum(np.abs(x) - 1.85, h - 2.45), np.hypot(x, h - 2.45) - 1.85), y + 6.62), -h))
    for wx, wy, wz, a, b, rz in WIN + DW:
        k = np.flatnonzero((np.abs(x - wx) < 2) & (np.abs(y - wy) < 2) & (np.abs(z - wz) < 2))
        if len(k): Q = (P[k] - (wx, wy, wz)) @ np.array(Matrix.Rotation(math.radians(rz), 3, 'Z')); top = b - a; o = np.minimum(np.maximum(np.abs(Q[:, 0]) - a, np.abs(Q[:, 2] + a / 2) - top + a / 2), np.hypot(Q[:, 0], Q[:, 2] - top + a) - a); d[k] = np.maximum(d[k], -np.maximum(o, np.abs(Q[:, 1]) - .75)); d[k] = np.minimum(d[k], np.maximum(np.maximum(np.abs(o - .13) - .10, np.abs(Q[:, 1] + (.52 if abs(rz) < 1 or rz in (90, -90, 180) else .42)) - .16), -Q[:, 2] - b) if len(k) else 9)
    for sx, sy, ln, hg in ((-6.6, -6.5, 3.2, .85), (8.9, 3.6, 3.1, 1.0), (3.4, 6.4, 3.6, .8), (-9.1, -2.8, 2.0, .6)): g_ = ground(x, y, RAD); d = add(d, ell(np.column_stack([x, y, z - g_]), (sx, sy, -.25), (ln, ln * .8, hg)) , .3)      # drifts of sand
    return d
c = Clay(hall, (-11.8, -9.6, F - 3.6), (11.8, 9.6, F + 8.7), .13 if FAST else .066); tick('hall'); V = c.V.copy(); hh = V[:, 2] - F; g_ = V[:, 2] - ground(V[:, 0], V[:, 1], RAD); N0 = c.nrm(); sand = np.zeros(len(V))
for sx, sy, ln, hg in ((-6.6, -6.5, 3.2, .85), (8.9, 3.6, 3.1, 1.0), (3.4, 6.4, 3.6, .8), (-9.1, -2.8, 2.0, .6)): sand = np.maximum(sand, (ell(np.column_stack([V[:, 0], V[:, 1], g_]), (sx, sy, -.25), (ln, ln * .8, hg)) < .06))
fall = np.clip((fb(V, .55, 3, 21) - .42) * 5, 0, 1) * (hh > .7) * (hh < 5.3) * (np.abs(N0[:, 2]) < .5) * (1 - sand); row = np.floor(V[:, 2] / .20); u = np.where(np.abs(N0[:, 0]) > np.abs(N0[:, 1]), V[:, 1], V[:, 0]) / .42 + .5 * (row % 2); joint = np.minimum(np.abs(V[:, 2] / .20 - row - .5) < .36, np.abs(u - np.floor(u) - .5) < .43)      # where the plaster fell off, bricks show
fall = c.soften(fall, 1); c.push(-fall * (.05 + .045 * (1 - joint)) + (1 - sand) * (fb(V, 1.7, 4, 6) * .016 - .05 * np.clip(1 - np.abs(fb(V, .7, 3, 13)) / .035, 0, 1) * (np.abs(N0[:, 2]) < .5)) + sand * .035 * np.sin((V[:, 0] * .8 + V[:, 1] + .3 * fb(V, .8, 2)) * 15)); sh = c.shade(20); N = c.nrm()
z6 = np.abs(hh - 4.98); band = (z6 < .27) * (np.abs(N0[:, 2]) < .6) * (np.hypot(V[:, 0], V[:, 1]) > 6.6); u = (np.where(np.abs(N0[:, 0]) > np.abs(N0[:, 1]), V[:, 1], V[:, 0]) / .62) % 1 - .5; ink = band * ((np.abs(u) + np.abs(hh - 4.98) / .62 < .30) | (z6 > .21)); c.push(-c.soften(ink * 1.0, 1) * .02)
h = c.done(adobe.m, 2, moss=np.maximum(sand * 1.2, np.clip(N[:, 2] - .45, 0, 1) * .8), ink=np.maximum(ink, fall * .47 * (1 - joint) + 0), deep=np.clip(sh * 9, -1, 1)); h.data.materials.append(carved.m); me = h.data; ce = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('center', ce); ce = ce.reshape(-1, 3); hz = ce[:, 2] - F; rr = np.hypot(ce[:, 0], ce[:, 1] - Y0); me.polygons.foreach_set('material_index', (((hz < .56) & (hz > -3.6) & (ce[:, 2] - ground(ce[:, 0], ce[:, 1], RAD) > .0) & (np.abs(ce[:, 0]) + np.abs(ce[:, 1]) * .3 < 9.4) & (rbox(ce, 8.2, 5.2, 2.4) > .2)) | ((rr > 6.42) & (hz > 5.9) & ((np.abs(hz - 8.05) < .24) | (np.abs(hz - 6.15) < .24)))).astype(np.int32)); tick('painted')

# ---------------------------------------------------------------- the dome: twelve swelling ribs of small glazed tiles, some of them gone
RD, HD, Z0 = 6.35, 4.5, F + 8.2
def dome(P):
    x, y, z = P[:, 0], P[:, 1] - Y0, P[:, 2]; r = np.hypot(x, y); a = np.arctan2(y, x); zz = np.clip((z - Z0) / HD, 0, 1.2); t = np.arcsin(np.clip(zz, 0, 1)); w = RD * np.maximum(np.cos(t), 0) ** .84 * (1 + .035 * np.sin(np.clip(zz, 0, 1) * math.pi)) * (1 + .055 * np.abs(np.sin(a * 6)) - .02); d = np.maximum((r - w) * .8, Z0 - z); d = np.maximum(d, np.hypot(r / RD, np.maximum(z - Z0, 0) / HD) * 4 - 4.35); return np.maximum(d, -(np.hypot(r / (RD - .5), np.maximum(z - Z0, 0) / (HD - .4)) - 1) * 4)
c = Clay(dome, (-6.9, -6.7, Z0 - .2), (6.9, 7.1, Z0 + HD + .5), .10 if FAST else .05); V = c.V.copy(); a = np.arctan2(V[:, 1] - Y0, V[:, 0]); t = np.arcsin(np.clip((V[:, 2] - Z0) / HD, 0, 1)); row = np.floor(t / .072); k = np.maximum(np.round(np.cos(t) * 11), 2) * 12; u = a / math.tau * k + .5 * (row % 2); cu = np.floor(u); f = t / .072 - row; e = np.minimum(np.abs(u - cu - .5) * -2 + 1, 1); rnd = np.abs(np.sin(cu * 12.9 + row * 78.2) * 43758.5) % 1; miss = ((rnd < .035) | (fb(V, .5, 2, 8) * .5 + rnd * .3 > .50)) * 1.0; gap = (f < .10) | (np.abs(u - cu - .5) > .46)
c.push((1 - f) * .035 + (rnd - .5) * .012 - gap * .022 - miss * .05); sh = c.shade(5); dm = c.done(tilep.m, 3, part=miss, deep=np.clip(gap * .30 + sh * 6, 0, 1), moss=np.clip((Z0 + .5 - V[:, 2]) * 1.2 + .5 * fb(V, 1, 3, 4), 0, 1) * .8)
for i in range(12): b = i / 12 * math.tau; P_ = [(math.cos(b) * (RD * math.cos(q) ** .84 * (1 + .035 * math.sin(math.sin(q) * math.pi)) * .985), Y0 + math.sin(b) * (RD * math.cos(q) ** .84 * (1 + .035 * math.sin(math.sin(q) * math.pi)) * .985), Z0 + HD * math.sin(q)) for q in np.linspace(.02, 1.42, 11)]; K.append(tube(P_, list(np.linspace(.12, .06, 11)), br, seed=i, sides=6, rough=.006))
K.append(lathe([(1.15, Z0 + HD - .28), (1.2, Z0 + HD - .05), (.62, Z0 + HD + .10), (.30, Z0 + HD + .36), (.42, Z0 + HD + .55), (.26, Z0 + HD + .78), (.20, Z0 + HD + 1.7)], br, Matrix.Translation((0, Y0, 0)), sides=18, rough=.006)); tick('dome')

# ---------------------------------------------------------------- the star: ten hammered plates that meet on raised seams, with rivets, held by an iron frame
SC, SR = Vector((0, Y0, F + 8.2 + 4.5 + 3.65)), 2.62; pts = [(math.sin(i * math.pi / 5) * SR * (1 if i % 2 == 0 else .50), math.cos(i * math.pi / 5) * SR * (1 if i % 2 == 0 else .50)) for i in range(10)]; HG = []
for sd in (-1, 1):
    for i in range(10):
        p, q = pts[i], pts[(i + 1) % 10]; bm = bmesh.new(); n = 7; g = []
        for r in range(n + 1):
            for s in range(r + 1):
                w0 = 1 - r / n; w1 = (r - s) / n; w2 = s / n; X, Z = p[0] * w1 + q[0] * w2, p[1] * w1 + q[1] * w2; y = .74 * w0 + .10 + .035 * grad_noise(np.array([[X * 2.2 + i, Z * 2.2, sd * 3.]]))[0] * min(1, min(w1 + w0, w2 + w0, 1) * 3) * (0 < min(w0 + w1, w0 + w2) < 1); g.append(bm.verts.new((X, sd * y, Z)))
        idx = lambda r, s: r * (r + 1) // 2 + s
        for r in range(n):
            for s in range(r + 1):
                bm.faces.new([g[idx(r, s)], g[idx(r + 1, s)], g[idx(r + 1, s + 1)]])
                if s < r: bm.faces.new([g[idx(r, s)], g[idx(r + 1, s + 1)], g[idx(r, s + 1)]])
        thicken(bm, .03); K.append(finish(bm, gold, Matrix.Translation(SC), i))
        long = i % 2 == 0; K.append(tube([SC + Vector((0, sd * .86, 0)), SC + Vector((p[0] * .5, sd * .49, p[1] * .5)), SC + Vector((p[0], sd * .12, p[1]))], [.055, .05, .035], br, sides=5)); K += [ball((.05, .035, .05), br, Matrix.Translation(SC + Vector((p[0] * u + (q[0] - p[0]) * .09, sd * (.86 - .74 * u), p[1] * u + (q[1] - p[1]) * .09))), seg=6) for u in (.35, .6, .82)]
K.append(tube([SC + Vector((x, 0, z)) for x, z in pts + pts[:1]], .11, gold, sides=6)); K += [tube([SC + Vector((s * .75, 0, -3.95)), SC + Vector((s * .95, 0, -2.5)), SC + Vector((s * 1.05, 0, -1.75))], [.09, .075, .065], fe, sides=6) for s in (-1, 1)] + [tube([SC + Vector((0, 1.7, -4.15)), SC + Vector((0, 1.0, -2.2)), SC + Vector((0, .5, -.4))], .06, fe, sides=6)]

# ---------------------------------------------------------------- the way in
yp = -DD
for i in range(5):
    x = -1.12 + i * .56
    top = 2.45 + math.sqrt(max(.05, 1.96 - x * x)); K.append(slab((.54, .11, top), blue, at(x, -5.55, F + top / 2), seed=i, cuts=(1, 0, 6), edge=.014, rough=.006, chips=.03))
for z in (.55, 1.55, 2.5): K.append(slab((2.6, .05, .13), br, at(0, -5.63, F + z), seed=9, cuts=(5, 0, 0), edge=.01, grain='x')); K += [ball((.07, .05, .07), br, Matrix.Translation((x, -5.67, F + z)), seg=8) for x in np.linspace(-1.15, 1.15, 6)]
K += [tube([(s * .28 + math.cos(a) * .13, -5.72, F + 1.25 + math.sin(a) * .13) for a in np.linspace(0, math.tau, 13)], .025, br, sides=6) for s in (-1, 1)]; G.append((slab((.9, .02, .5), plainm, at(0, -5.62, F + 3.15)), '#f0a850', '#ffeab0')); K += [slab((.05, .06, .56), fe, at(x, -5.64, F + 3.15), seed=3, cuts=(0, 0, 1), edge=.01) for x in (-.45, -.15, .15, .45)]
for i, t in enumerate(np.linspace(-1.48, 1.48, 11)): K.append(slab((.56, .34, .50), carved.m, at(math.sin(t) * 2.06, yp - .06, F + 2.45 + math.cos(t) * 2.06, ry=math.degrees(t)), seed=20 + i, cuts=(1, 1, 1), edge=.045, rough=.015))
for s in (-1, 1): K += [slab((.52, .34, .58), carved.m, at(s * 2.10, yp - .06, F + .28 + j * .62, rz=R.uniform(-2, 2)), seed=40 + j + 5 * s, cuts=(1, 1, 1), edge=.045, rough=.015) for j in range(4)]
K.append(slab((4.7, .16, .92), oak, at(0, yp - .20, F + 5.10), seed=50, cuts=(9, 0, 2), edge=.025, rough=.012, chips=.05, grain='x')); K.append(words('STAR SHOP', .66, cream, at(0, yp - .31, F + 5.08), depth=.05)); K += [tube([(s * 2.0, yp - .25, F + 5.55), (s * 2.0, yp - .05, F + 6.0)], .03, fe, sides=5) for s in (-1, 1)]
for s in (-1, 1): K.append(tube([(s * 2.62, yp + .1, F + 3.15), (s * 2.70, yp - .38, F + 3.28), (s * 2.70, yp - .62, F + 3.12)], .035, fe, sides=6)); P_, gl = lantern(at(s * 2.70, yp - .62, F + 3.08), br, fe, 1.8); K += P_; G.append((gl, '#f0a850', '#ffeab0'))
for wx, wy, wz, a, b, rz in WIN + DW:
    M = at(wx, wy, wz, rz=rz); G.append((slab((a * 2, .02, b * 2), plainm, M @ at(0, .12 if (wx, wy, wz, a, b, rz) in WIN else .05, 0)), '#d98a44', '#ffd894')); y = -.12 if a > .4 else -.10; K += [slab((.045, .05, b * 2), oak if a > .4 else fe, M @ at(x, y, 0), seed=3, cuts=(0, 0, 2), edge=.008) for x in ((-a * .5, 0, a * .5) if a > .45 else (0,))]; K.append(slab((a * 2, .05, .045), oak if a > .4 else fe, M @ at(0, y, 0), seed=4, cuts=(1, 0, 0), edge=.008, grain='x'))

# ---------------------------------------------------------------- patched cloth on poles, both sides and over the front windows
def awning(M, w, z0, z1, reach, cols, seed, n=7, poles=None):
    """strips of old cloth sewn side by side, sagging between their poles, with a ragged hem"""
    s = w / n; rq = random.Random(seed)
    for i in range(n):
        bm = bmesh.new(); g = []
        for r in range(7): t = r / 6; g.append([bm.verts.new((-w / 2 + s * (i + q / 2) * 1.0, -reach * t, z0 + (z1 - z0) * t - .30 * math.sin(t * math.pi) * (.5 + .5 * math.sin((i + q / 2) / n * math.pi)) - .035 * math.sin(q * math.pi / 2))) for q in range(3)])
        g.append([bm.verts.new((-w / 2 + s * (i + q / 2), -reach - .05, z1 - (.30, .42, .30)[q] - rq.uniform(-.05, .08))) for q in range(3)])
        for a_, b_ in zip(g, g[1:]):
            for q in (0, 1): bm.faces.new((a_[q], a_[q + 1], b_[q + 1], b_[q]))
        thicken(bm, .022); K.append(finish(bm, cols[i % len(cols)], M, seed + i))
    K.append(slab((.55, .02, .5), CL[3], M @ at(w * .21, -reach * .55, z0 + (z1 - z0) * .55 - .19, rx=math.degrees(math.atan2(z0 - z1, reach)), rz=9), seed=seed, cuts=(2, 1, 0), edge=0)); K.append(tube([M @ Vector((x, -reach, z1 + .02 - .05 * math.cos(x))) for x in np.linspace(-w / 2 - .15, w / 2 + .15, 6)], .06, oak, seed=seed, sides=6, rough=.01)); K.append(tube([M @ Vector((x, .02, z0)) for x in (-w / 2, w / 2)], .05, oak, sides=6))
    for x, foot in poles or (): K.append(tube([M @ Vector((x, -reach, foot)), M @ Vector((x + .04, -reach, (foot + z1) / 2)), M @ Vector((x, -reach, z1 + .2))], [.10, .085, .07], oak, seed=seed + 9, sides=7, rough=.015)); K.append(tube([M @ Vector((x, -reach, z1 + .1)), M @ Vector((x * 1.12, -reach - 1.0, foot + .35))], .02, rope, sides=4))
for s in (-1, 1):
    awning(at(s * 5.35, -5.35, F), 2.9, 4.45, 3.80, 1.25, [CL[0], CL[1]], 100 + s, 6); K += [tube([(s * 5.35 + x, -5.35 - 1.2, F + 3.80), (s * 5.35 + x, -5.4, F + 3.0)], .04, oak, sides=5) for x in (-1.3, 1.3)]
    S_ = at(s * 8.25, .3, F, rz=s * 90); gz = ground(11.3, 2.6, RAD) - F; awning(S_, 6.8, 4.5, 3.35, 2.9, [CL[2], CL[1], CL[2]] if s > 0 else [CL[0], CL[1], CL[3]], 200 + s, 9, [(-3.2, gz - .4), (3.2, gz - .4), (0, gz - .3)])
    for j, (y, r_, hj) in enumerate(((-2.6, .42, 1.0), (-1.7, .30, .75), (1.0, .46, .85), (2.2, .34, 1.05))): X = s * (10.0 + .25 * (j % 2)); z = ground(X, y, RAD) - .05; K.append(lathe([(r_ * .55, 0), (r_ * .95, hj * .30), (r_, hj * .55), (r_ * .62, hj * .84), (r_ * .55, hj * .90), (r_ * .72, hj), (r_ * .55, hj * .96)], (roof, carved.m)[j % 2], at(X, y, z, rx=R.uniform(-3, 3)), seed=j, sides=14, rough=.008))
    X = s * 10.3; z = ground(X, -.4, RAD); K += [slab((.95, .10, .22), oak, at(X, -.4 + dy, z + .12 + j * .25), seed=60 + j, cuts=(2, 0, 0), edge=.01, rough=.006, grain='x') for dy in (-.42, .42) for j in (0, 1)] + [slab((.08, .85, .22), oak, at(X + dx, -.4, z + .12 + j * .25), seed=64 + j, cuts=(0, 2, 0), edge=.01, rough=.006) for dx in (-.44, .44) for j in (0, 1)] + [ball((.17, .17, .16), CL[(3, 0, 2)[j % 3]], Matrix.Translation((X - .25 + .25 * (j % 3), -.6 + .38 * (j // 3), z + .50)), seg=9) for j in range(6)]
# wooden beam ends, a water spout, a ladder to the roof
K += [tube([(x, -5.2, F + 5.28), (x, -5.95, F + 5.26)], .10, oak, seed=int(x * 9), sides=7, rough=.01) for x in (-6.4, -5.3, -4.2, 4.2, 5.3, 6.4)]; K += [tube([(-6.2 + s * .28, 6.6, F - .9), (-6.2 + s * .24, 5.4, F + 6.4)], .055, oak, sides=6) for s in (-1, 1)] + [tube([(-6.2 - .3, 6.6 - 1.2 * (z + .9) / 7.3, F + z), (-6.2 + .3, 6.6 - 1.2 * (z + .9) / 7.3, F + z)], .035, oak, sides=5) for z in np.arange(-.4, 6.2, .42)]
print('dense', tri_count(h) + tri_count(dm), 'kept', sum(tri_count(k) for k in K)); high = join([h, dm])
finish_landmark('star_shop', high, 42000, 28, dict(near=40), weight=lambda q: 1.5 if q.y < -4.6 and q.z < 6.5 else .75 if q.y > 3 and q.z < 7 else 1.0, parts=dict(glow=glows(G) if not os.environ.get('ART_LOOK') else None), keep=K, reach=.16)
