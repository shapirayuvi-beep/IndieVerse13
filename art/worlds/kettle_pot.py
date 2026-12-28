"""Kettle's Tea House: a colossal old teapot that sank a little into the hill. Its glaze has crackled, a corner has chipped down to the raw clay and somebody filled the great
crack with gold; since then people have built a timber porch, a balcony, round windows and a stove pipe into it."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from inside import glows
reset(); RAD = 26.0; R = random.Random(12); FINE = .13 if FAST else .075; Y = 1.15; FZ = ground(0, -5.9, RAD) + .05
TILT = Matrix.Translation((0, Y, FZ)) @ Matrix.Rotation(math.radians(-2.2), 4, 'Y') @ Matrix.Rotation(math.radians(1.2), 4, 'X'); TI = np.array(TILT.inverted())
BZ = np.array([-1.8, .0, 1.4, 2.6, 3.8, 5.0, 6.2, 7.2, 7.9, 8.25, 8.5]); BR = np.array([4.5, 4.75, 5.55, 5.98, 6.12, 5.98, 5.5, 4.75, 4.0, 3.72, 3.85])
LZ = np.array([8.45, 8.62, 8.85, 9.2, 9.7, 10.2, 10.65, 10.95, 11.15, 11.35, 11.7, 12.1, 12.5, 12.8, 13.0]); LR = np.array([4.0, 4.28, 4.22, 3.75, 3.1, 2.4, 1.65, 1.05, .66, .56, .78, 1.10, 1.08, .72, .05])


def soft(z, Z, V):
    """a curve through the points, without corners"""
    k = np.linspace(Z[0], Z[-1], 400); v = np.interp(k, Z, V); w = np.hanning(25); w /= w.sum(); v = np.convolve(np.pad(v, 12, mode='edge'), w, 'valid'); s = np.gradient(v, k); return np.interp(z, k, v), np.interp(z, k, s)


def line(P, pts, k=.3):
    d = np.full(len(P), 9.0)
    for a, b in zip(pts, pts[1:]): d = add(d, rod(P, a[:3], b[:3], a[3], b[3]), k)
    return d


SPOUT = [(4.4, 0, 2.3, 1.95), (6.3, 0, 2.75, 1.6), (7.45, 0, 3.7, 1.26), (8.05, 0, 5.1, 1.0), (8.55, 0, 6.5, .84), (9.2, 0, 7.7, .76), (10.0, 0, 8.7, .84)]
HANDLE = [(-4.9, 0, 6.9, .78), (-6.3, 0, 7.62, .62), (-8.1, 0, 7.55, .56), (-9.5, 0, 6.5, .54), (-9.85, 0, 5.0, .54), (-9.3, 0, 3.5, .54), (-8.0, 0, 2.5, .56), (-6.6, 0, 2.2, .66), (-5.4, 0, 2.5, .85)]
def eased(pts, n=5):
    A = np.array([[2 * a - b for a, b in zip(pts[0], pts[1])], *pts, [2 * a - b for a, b in zip(pts[-1], pts[-2])]]); out = []
    for i in range(1, len(A) - 2):
        for t in np.arange(n) / n: a, b, c, d = A[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(v) for v in out] + [tuple(pts[-1])]


OUT = np.array(SPOUT[-1][:3]) - np.array(SPOUT[-2][:3]); OUT /= np.linalg.norm(OUT)
CHIPS = [((2.9, 7.55, -2.75), .75), ((-3.6, 8.5, -1.8), .6), ((10.75, 0, 8.6), .5)]                 # in pot coordinates: at the rim, on the lid, at the lip


def pot(P):
    Q = P @ TI[:3, :3].T + TI[:3, 3]; x, y, z = Q.T; r = np.hypot(x, y); a, s = soft(z, BZ, BR); d = np.maximum((r - a) / np.sqrt(1 + s * s), np.maximum(z - 8.5, -1.7 - z))
    q = Q[:, :3] * 1.0; q[:, 0] += .10; ql = np.array(Matrix.Rotation(math.radians(1.6), 3, 'Y')); q = (q - (0, 0, 8.5)) @ ql + (0, 0, 8.5); rl = np.hypot(q[:, 0], q[:, 1]); a, s = soft(q[:, 2], LZ, LR); lid = np.maximum(np.maximum((rl - a) / np.sqrt(1 + s * s), 8.50 - q[:, 2]), q[:, 2] - 12.93); d = np.minimum(d, lid)
    sp = line(Q, eased(SPOUT), .05); lip = np.hypot(np.linalg.norm(np.cross(Q - SPOUT[-1][:3], OUT), axis=1) - .84, (Q - SPOUT[-1][:3]) @ OUT) - .17; sp = np.maximum(sp, (Q - SPOUT[-1][:3]) @ OUT - .05); sp = add(sp, lip, .08); d = add(d, sp, .55)
    d = cut(d, rod(Q, np.array(SPOUT[-1][:3]) - OUT * 1.4, np.array(SPOUT[-1][:3]) + OUT, .60, .74), .06); d = add(d, line(Q, eased(HANDLE), .05), .45)
    for c, w in (((.0, 7.2), .05), ((4.55, 0), .07), ((5.95, 0), .07)):                    # thrown rings left by the potter's fingers
        if w == .07: d = add(d, np.hypot(r - soft(np.array([c[0]]), BZ, BR)[0][0] - .0, z - c[0]) - w, .06)
    for c, w in CHIPS[:2]: d = cut(d, np.linalg.norm((Q - (c[0], c[2], c[1])) * (1, 1, 1.25), axis=1) - w - fb(Q, 1.6, 2) * .16, .02)
    hall = np.maximum(np.maximum(np.abs(P[:, 0]) - 1.75, P[:, 1] + 1.8), np.maximum(P[:, 2] - FZ - 4.3, -9)); d = cut(d, hall, .05)       # the hole that was cut for the porch
    e = (P[:, 2] - ground(P[:, 0], P[:, 1], RAD) - np.where(P[:, 1] > -3.0, 1, np.clip((np.abs(P[:, 0]) - 2.4) / 1.2, 0, 1)) * (.55 + .25 * np.sin(P[:, 0] * 1.1) * np.cos(P[:, 1] * .9)) * np.exp(-np.maximum(d, 0) / .9) + 1.0 * np.clip(d / 1.9, 0, 1)) * .8; return np.minimum(d, e)


c = Clay(pot, (-11.2, -7.6, -3.0), (11.6, 9.4, 13.5), FINE); V = c.V.copy(); Q = V @ TI[:3, :3].T + TI[:3, 3]; x, y, z = Q.T; r = np.hypot(x, y); ang = np.arctan2(x, -y); hgt = V[:, 2] - ground(V[:, 0], V[:, 1], RAD); tick('clay'); N = c.nrm()
onbelly = (np.abs(r - soft(z, BZ, BR)[0]) < .3) & (z < 8.3); body_ = np.clip(1 - np.abs(r - soft(z, BZ, BR)[0]) / .4, 0, 1)
soil = np.clip((.55 - hgt) / .4, 0, 1) * np.clip((N[:, 2] - .1) * 3, 0, 1); soil = c.soften(soil, 3)
raw = np.zeros(len(V))
for q, w in CHIPS[:2]: raw = np.maximum(raw, (np.linalg.norm((Q - (q[0], q[2], q[1])) * (1, 1, 1.25), axis=1) < w + .22).astype(float) * (fb(Q, 1.6, 2) * .16 + w + .035 - np.linalg.norm((Q - (q[0], q[2], q[1])) * (1, 1, 1.25), axis=1) > -.02))
flake = fb(Q, .75, 4, 7) + .25 * np.clip((1.8 - z) / 2, 0, 1); raw = np.maximum(raw, ((flake > .98) & (z < 8.6)) * 1.0)


def seamline(pts):
    """distance on the pot's wall to a zigzag of (angle in degrees, height)"""
    X = np.column_stack([ang * 5.9, z]); q = np.full(len(V), 9.0)
    for a, b in zip(pts, pts[1:]):
        a, b = np.array([math.radians(a[0]) * 5.9, a[1]]), np.array([math.radians(b[0]) * 5.9, b[1]]); h = np.clip((X - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); q = np.minimum(q, np.linalg.norm(X - a - h[:, None] * (b - a), axis=1))
    return np.where(onbelly, q, 9.0)


CR = [[(42, 8.0), (47, 7.1), (40, 6.4), (49, 5.4), (44, 4.6), (53, 3.7), (48, 2.7), (56, 1.7), (52, .4)], [(49, 5.4), (60, 5.0), (66, 5.6), (78, 5.1)], [(44, 4.6), (35, 4.1), (31, 3.3)], [(53, 3.7), (64, 3.2), (69, 2.3)],
      [(-52, 8.1), (-47, 7.2), (-55, 6.4), (-50, 5.7), (-60, 5.0), (-58, 4.1)], [(-55, 6.4), (-66, 6.6), (-75, 6.1)], [(160, 7.9), (152, 6.4), (163, 5.0), (150, 3.6), (158, 1.9)]]
g = np.min([seamline(q) for q in CR], axis=0) + fb(Q, 1.4, 3, 4) * .05; gold = np.clip((.105 - g) / .035, 0, 1); band = ((z > 4.55) & (z < 5.95) & onbelly) * 1.0 + ((z > 8.55) & (r < 4.7) & (z < 11.18) & (np.abs(x) < 4.6)) * 1.0; hand_ = (x < -5.6) & (r > soft(z, BZ, BR)[0] + .15) * 1; band = np.maximum(band, hand_ * 1.0)
drip = z < 7.25 + .55 * fb(np.column_stack([ang * 5.9, 0 * z, 0 * z]), .55, 3, 3); drip = np.where(onbelly & (z > 5.95), 1 - drip * 1.0, 0)              # a second, darker glaze that ran down from the shoulder
c.push(.035 * gold + fb(V, .35, 3) * .05 * body_ + fb(V, 1.3, 3, 5) * .010 + .022 * c.soften(drip, 2) + soil * fb(V, 1.1, 4) * .10 - raw * (.045 + .02 * fb(V, 4, 3)))
ink = np.zeros(len(V))                                                    # painted tea leaves on the band, by a quick brush
for i in range(26):
    a0 = math.radians(33 + i * (294 / 25)); u = (ang % math.tau - a0) * 5.9; w = z - 5.22
    for tw in (-.75, 0, .75):
        tw += .12 * math.sin(i * 3.1); X = u * math.cos(tw) - (w + .28) * math.sin(tw); Z = u * math.sin(tw) + (w + .28) * math.cos(tw); ink = np.maximum(ink, onbelly * (np.abs(X) < .15 * np.sin(np.clip(Z / .74, 0, 1) * math.pi) ** .8) * (Z > 0) * (Z < .74))
sh = c.shade(16)
p = Paint('glaze'); big = p.noise(.5, detail=4, warp=.4); mid = p.noise(3.2, detail=5, off=4); fine = p.noise(17, detail=4, off=2); vor = p.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); p.put(vor.inputs['Vector'], p.pos()); vor.inputs['Scale'].default_value = 3.1; vor2 = p.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); p.put(vor2.inputs['Vector'], p.pos()); vor2.inputs['Scale'].default_value = 1.15
crackle = p.math('MULTIPLY', p.math('SUBTRACT', 1.0, p.ramp(vor.outputs['Distance'], .004, .030)), p.ramp(p.noise(.8, detail=3, off=9), .42, .6)); crack2 = p.math('SUBTRACT', 1.0, p.ramp(vor2.outputs['Distance'], .003, .016))
col = p.mix(p.ramp(big, .34, .66), lin('#e6d6b6'), lin('#cdb88f')); col = p.mix(p.math('MULTIPLY', p.ramp(mid, .52, .75), .4), col, lin('#f0e6cd')); red_ = p.mix(p.ramp(mid, .36, .66), lin('#8e4a2c'), lin('#ad6640')); col = p.mix(p.val('band'), col, red_)
col = p.mix(p.math('MULTIPLY', p.ramp(p.val('drip'), .3, .6), .82), col, p.mix(p.ramp(mid, .35, .7), lin('#8f5a34'), lin('#b98452'))); col = p.mix(p.math('MULTIPLY', p.ramp(p.val('ink'), .35, .65), .85), col, lin('#ecdcb8')); col = p.mix(p.math('MULTIPLY', crackle, .32), col, lin('#6f4c31')); col = p.mix(p.math('MULTIPLY', crack2, .3), col, lin('#5d412c'))
streak = p.noise(1.7, (1, 1, .10), 5, off=14); col = p.mix(p.math('MULTIPLY', p.math('MULTIPLY', p.ramp(streak, .54, .70), .55), p.math('MULTIPLY_ADD', p.val('low'), .7, .3)), col, lin('#7d5c3c')); col = p.mix(p.math('MULTIPLY', p.val('stain'), .8), col, lin('#4c2f1e'))
col = p.mix(p.math('MULTIPLY', p.ramp(p.val('deep'), .04, .6), .7), col, lin('#4a3223')); col = p.scale(col, p.math('MULTIPLY_ADD', fine, .34, .83)); rawc = p.scale(p.mix(p.ramp(mid, .35, .65), lin('#a56a45'), lin('#c68d62')), p.math('MULTIPLY_ADD', fine, .9, .55)); col = p.mix(p.ramp(p.val('raw'), .3, .7), col, rawc)
col = p.mix(p.ramp(p.val('gold'), .3, .7), col, p.scale(p.mix(p.ramp(fine, .4, .62), lin('#b27f2c'), lin('#f0c768')), 1.0)); mo = p.ramp(p.math('ADD', p.val('moss'), p.math('MULTIPLY', p.math('SUBTRACT', p.noise(2.1, detail=6, off=17), .5), 1.0)), .42, .60); mc = p.scale(p.mix(p.ramp(p.noise(1.6, off=3), .38, .62), lin('#5c5f2f'), lin('#8a8440')), p.math('MULTIPLY_ADD', p.noise(22, detail=3), 1.3, .35)); col = p.mix(mo, col, mc)
so = p.scale(p.mix(p.ramp(p.noise(1.2, detail=5), .35, .65), lin('#6b4a2e'), lin('#94693e')), p.math('MULTIPLY_ADD', p.noise(14, detail=4), 1.1, .45)); leaf = p.ramp(p.noise(5.5, detail=2, off=30), .60, .66); so = p.mix(p.math('MULTIPLY', leaf, .8), so, lin('#a8562a')); col = p.mix(p.ramp(p.val('soil'), .35, .65), col, so)
p.col = col; p.height = p.math('ADD', p.math('MULTIPLY', fine, p.math('MULTIPLY_ADD', p.math('ADD', p.val('raw'), p.math('ADD', p.val('soil'), mo)), .8, .08)), p.math('MULTIPLY', crackle, -.35)); p.depth = .02
p.rough = p.math('ADD', p.math('MULTIPLY_ADD', mid, .25, .20), p.math('MULTIPLY', p.math('ADD', p.val('raw'), p.math('ADD', mo, p.math('ADD', p.val('soil'), p.val('low')))), .5), clamp=True); p.metal = p.math('MULTIPLY', p.val('gold'), .7)
mouth = np.linalg.norm(Q - (np.array(SPOUT[-1][:3])), axis=1); under = np.clip(1 - np.abs(y) / .5, 0, 1) * np.clip((x - 7.6) / .6, 0, 1) * (N[:, 0] > .1) * np.clip((z - 4.6) / 3, 0, 1); stain = np.clip(np.clip(1.15 - mouth, 0, 1) * 1.2 + under * (.5 + fb(Q, 1.5, 3, 2)) * .9, 0, 1)
h = c.done(p.m, moss=np.clip((1.3 - hgt) / 1.7, 0, .75) + np.clip((N[:, 2] - .8) * 1.1, 0, .3), deep=np.clip(sh * 9, -1, 1), band=np.clip(band, 0, 1), ink=ink, gold=gold, raw=raw, drip=np.clip(drip, 0, 1), low=np.clip((3.4 - z) / 3.2, 0, 1), soil=soil, stain=stain); g = h.data.attributes['gco']; g.data.foreach_set('vector', Q.astype(np.float32).ravel())
bm = bmesh.new(); bm.from_mesh(h.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < ground(v.co.x, v.co.y, RAD) - .35], context='VERTS'); bm.to_mesh(h.data); bm.free(); tick('pot')

# ---------------------------------------------------------------- what people built into it
oak = wood('oak', '#6f4a30', '#2e1d14', '#a37a50', bump=.009).m; pale = wood('ash', '#9a7450', '#54392a', '#c4a076', bump=.007).m; dark = wood('shake', '#6a4a35', '#2d1e17', '#97714f', mossy=True).m; green = wood('greendoor', '#8a6a4c', '#3b2a20', '#b8946a', paint='#4f7060', worn=.55).m
fe = iron('iron', '#33302f', '#857d76', '#7a4326').m; br = iron('brass', '#8a6a34', '#e0bd72', '#4c7264', rusty=.35, metal=.8, bump=.003).m; daub = stone('daub', '#d8c29a', '#a98d66', '#ece0c2', bump=.006, mossy=False).m; st = stone('foot', '#8d7a68', '#54463c', '#b5a48e', settled=True).m; rope = wood('cane', '#b08a54', '#6a4a2a', '#d8b67c', bump=.004).m; cream = flat('letters', '#efdfbb', .8).m
K, G = [], []; plainm = bpy.data.materials.new('plain'); F = FZ - .02
# the porch: a small timber-framed house front, 0.4 m behind the door line
yf = -5.55
for s in (-1, 1):
    K.append(slab((.34, .34, 4.25), oak, at(s * 1.98, yf, F + 1.85, ry=s * .8), seed=2 + s, cuts=(1, 1, 8), edge=.03, rough=.016, chips=.05)); K.append(slab((.30, .30, 4.2), oak, at(s * 1.98, yf + 2.0, F + 1.9), seed=5 + s, cuts=(1, 1, 5), edge=.03, rough=.014))
    K.append(slab((.14, 2.0, 3.9), daub, at(s * 1.95, yf + 1.05, F + 1.7), seed=7 + s, cuts=(0, 4, 6), edge=.01, rough=.02)); K.append(slab((.20, 2.0, .24), oak, at(s * 1.98, yf + 1.0, F + 3.86), seed=9 + s, cuts=(1, 5, 0), edge=.02, rough=.012)); K.append(slab((.18, 2.05, .18), oak, at(s * 2.02, yf + 1.0, F + 1.9, rx=38), seed=11 + s, cuts=(1, 5, 0), edge=.02, rough=.012))
    K.append(slab((.62, .16, 3.5), daub, at(s * 1.62, yf + .06, F + 1.75), seed=13 + s, cuts=(2, 0, 6), edge=.01, rough=.014)); K.append(slab((.78, .70, .46), st, at(s * 2.0, yf, F - .02), seed=15 + s, cuts=(2, 2, 1), edge=.07, rough=.03, chips=.08)); setmoss(K[-1], .8)
K.append(slab((4.5, .36, .34), oak, at(0, yf - .02, F + 4.0, ry=-.7), seed=20, cuts=(9, 1, 1), edge=.03, rough=.016, chips=.05, bend=.03, grain='x')); K.append(slab((3.3, .14, .62), daub, at(0, yf + .06, F + 3.68), seed=21, cuts=(6, 0, 2), edge=.01, rough=.012))
def arched(x0, h, half, n=15): return [(math.sin(a) * half * (1 if abs(a) < 1.571 else 1), h + math.cos(a) * half) for a in np.linspace(-math.pi / 2, math.pi / 2, n)]
A = [(-1.3, -.3), (-1.3, 1.0)] + arched(0, 2.1, 1.3) + [(1.3, 1.0), (1.3, -.3)]
for i, (a, b) in enumerate(zip(A, A[1:])):                                   # a ring of short curved timbers
    a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); K.append(slab((.30, .40, L + .06), oak if i % 2 else pale, at((a[0] + b[0]) / 2 * 1.10, yf - .06, F + (a[1] + b[1]) / 2 + (.10 if b[1] > 2.1 else 0), ry=math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))), seed=30 + i, cuts=(1, 1, 2), edge=.03, rough=.012, chips=.05))
for s, turn in ((-1, -24), (1, 12)):                                         # two leaves of a round-headed door, both a little open
    H = Matrix.Translation((s * 1.27, yf + .10, F)) @ Matrix.Rotation(math.radians(turn * (1 if s < 0 else 1)), 4, 'Z')
    for i in range(4): w = .31; xm = 1.27 - (w / 2 + i * w); top = 2.1 + math.sqrt(max(.02, 1.62 - xm * xm)); K.append(slab((w - .012, .075, top), green, H @ at(-s * (w / 2 + i * w), 0, top / 2 + .02), seed=50 + i + s * 5, cuts=(1, 0, 8), edge=.012, rough=.006, chips=.04))
    for z0 in (.6, 1.9): K.append(slab((1.12, .026, .14), fe, H @ at(-s * .58, -.052, z0), seed=58 + int(z0 * 3), cuts=(6, 0, 1), edge=.006, rough=.007, grain='x')); K += [lathe([(.034, 0), (.028, .02), (.008, .03)], br, H @ at(-s * (.14 + j * .28), -.065, z0, rx=90), sides=7) for j in range(4)]
    K.append(tube([(-s * 1.08 + math.sin(a) * .12, -.10, 1.35 + math.cos(a) * .12) for a in [k / 12 * math.tau for k in range(13)]], .02, br, H, sides=5))
G.append((slab((2.9, .02, 3.9), plainm, at(0, yf + .75, F + 1.75)), '#ffb45c', '#ffd890'))
K.append(slab((3.4, .95, .24), st, at(.05, yf - .55, F - .08), seed=71, cuts=(6, 2, 1), edge=.05, rough=.025, chips=.08, grain='x')); K.append(slab((2.7, .7, .24), st, at(-.06, yf - 1.2, F - .24), seed=72, cuts=(5, 2, 1), edge=.05, rough=.025, chips=.08, grain='x'))
for s in (-1, 1):                                                          # the gable and its roof, running back into the pot
    M = Matrix.Translation((s * 2.62, yf + .75, F + 3.72)) @ Matrix.Rotation(s * math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(-47), 4, 'X'); K += shingles(dark, M, 3.1, 3.45, 44 + s, 8, .24, .44, thick=.04)
    K.append(slab((.16, .20, 3.75), oak, at(s * 1.32, yf - .78, F + 5.02, ry=-s * 47), seed=90 + s, cuts=(1, 1, 7), edge=.025, rough=.014, bend=.04, chips=.05))
K.append(tube([(0, yf - 1.0, F + 6.28), (0, yf + .6, F + 6.24), (0, yf + 2.2, F + 6.22)], [.13, .14, .12], oak, seed=95, sides=8, rough=.015))
bm = bmesh.new(); f3 = bm.faces.new([bm.verts.new(v) for v in ((-1.95, 0, 4.14), (1.95, 0, 4.14), (0, 0, 6.02))]); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=bm.faces[:]); thicken(bm, .08); K.append(finish(bm, daub, at(0, yf - .06, F), 96)); K.append(slab((.22, .22, 2.0), oak, at(0, yf - .16, F + 5.1), seed=98, cuts=(1, 1, 4), edge=.025, rough=.01))
K.append(slab((3.9, .13, .86), pale, at(0, yf - .62, F + 4.42, ry=-1.2), seed=99, cuts=(9, 0, 2), edge=.04, rough=.014, bend=.03, chips=.09, grain='x')); K.append(words('TEA HOUSE', .66, cream, at(0, yf - .70, F + 4.42, ry=-1.2), depth=.05)); K += [tube([(s * 1.6, yf - .62, F + 4.82), (s * 1.56, yf - .66, F + 5.12)], .02, fe, sides=5) for s in (-1, 1)]
for s in (-1, 1):
    K.append(tube([(s * 2.0, yf - .1, F + 3.15), (s * 2.12, yf - .55, F + 3.34), (s * 2.14, yf - .86, F + 3.20)], [.05, .045, .035], fe, sides=6)); P_, gl = lantern(at(s * 2.14, yf - .86, F + 3.16), br, fe, 1.7); K += P_; G.append((gl, '#ffb45c', '#ffe2a0'))
# round windows with thick frames and shutters, set into the clay
def onpot(deg, z0, out=0.0):
    a = math.radians(deg); r0, s = soft(np.array([z0]), BZ, BR); return TILT @ Matrix.Translation((math.sin(a) * (r0[0] + out), -math.cos(a) * (r0[0] + out), z0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.atan(s[0]), 4, 'X')
def window(M, w, seed):
    n = 10
    for i in range(n):
        a = (i + .5) / n * math.tau; K.append(slab((.20, .34, math.tau * w / n * 1.06 + .10), oak if i % 2 else pale, M @ at(math.cos(a) * (w + .06), -.05, math.sin(a) * (w + .06), ry=-math.degrees(a)), seed=seed + i, cuts=(1, 1, 1), edge=.025, rough=.01, chips=.04))
    for rx in (0, 90): K.append(slab((.075, .08, w * 2), oak, M @ at(0, -.08, 0, ry=rx), seed=seed + 20 + rx, cuts=(0, 0, 3), edge=.01, rough=.005))
    G.append((ball((w * 1.02, .05, w * 1.02), plainm, M @ at(0, .02, 0), seg=18), '#e88a3c', '#ffd68c')); K.append(slab((w * 2.5, .42, .12), oak, M @ at(0, -.24, -w - .16), seed=seed + 31, cuts=(4, 1, 0), edge=.02, rough=.01, chips=.05, grain='x'))
window(onpot(41, 2.5, .02), .74, 200); window(onpot(-42, 2.7, .02), .74, 240); window(onpot(118, 3.0, .02), .70, 280); window(onpot(-128, 6.6, .02), .55, 320); window(onpot(180, 3.2, .02), .74, 360); window(onpot(-14, 7.25, .02), .42, 380)
# the balcony on the right, on bent struts, with its own little door
B = TILT; rad0 = 6.0; z0 = 5.0; n = 9
for i in range(n + 1):
    a = math.radians(52 + i * 46 / n); q = lambda r_, z_, a=a: (math.sin(a) * r_, -math.cos(a) * r_, z_); K.append(tube([q(7.15, z0 - .45), q(7.17, z0 + .3), q(7.12, z0 + .98)], [.05, .042, .045], pale, B, seed=400 + i, sides=6, rough=.006))
    if i % 3 == 0: K.append(tube([q(5.9, z0 - 2.1), q(6.55, z0 - 1.2), q(7.05, z0 - .18)], [.13, .11, .10], oak, B, seed=420 + i, sides=7, rough=.015)); K.append(tube([q(5.7, z0 - .16), q(7.25, z0 - .12)], [.10, .09], oak, B, seed=430 + i, sides=6, rough=.01))
for i in range(14): a = math.radians(52 + (i + .5) * 46 / 14); K.append(slab((.36, 1.55, .07), pale, B @ Matrix.Rotation(a, 4, 'Z') @ at(0, -6.42, z0 - .02, rz=R.uniform(-1, 1)), seed=440 + i, cuts=(0, 3, 0), edge=.012, rough=.008, chips=.05))
for zz, w in ((z0 + 1.0, .06), (z0 + .5, .035)): K.append(tube([(math.sin(math.radians(b)) * 7.14, -math.cos(math.radians(b)) * 7.14, zz + .02 * math.sin(b)) for b in np.linspace(51, 99, 13)], w, oak, B, seed=int(zz * 9), sides=6, rough=.006))
M = onpot(75, 5.9, .0); K += [slab((.17, .26, 1.9), oak, M @ at(s * .58, -.02, -.05), seed=460 + s, cuts=(1, 1, 3), edge=.02, rough=.01) for s in (-1, 1)] + [slab((1.45, .30, .18), oak, M @ at(0, -.04, .98), seed=463, cuts=(3, 1, 0), edge=.02, rough=.01, grain='x')] + [slab((.33, .06, 1.8), green, M @ at(-.35 + i * .35, -.02, -.05), seed=465 + i, cuts=(0, 0, 4), edge=.01, rough=.005) for i in range(3)]
# the stove pipe, a ladder for the one who cleans the lid, and the cane that wraps the handle
M = onpot(148, 6.7, 0); pipe = [M @ Vector(v) for v in ((0, .4, 0), (0, -.75, .15))]; pipe += [pipe[-1] + Vector(v) for v in ((.04, .05, .55), (.0, .0, 2.0), (.10, .02, 3.3))]; K.append(tube(pipe, [.27, .27, .26, .25, .25], fe, seed=480, sides=12, rough=.02)); K.append(lathe([(.40, 0), (.42, .06), (.10, .40), (.03, .48)], fe, Matrix.Translation(pipe[-1] + Vector((0, 0, .22))), sides=12, rough=.01)); K += [tube([pipe[-1] + Vector((math.cos(a) * .22, math.sin(a) * .22, d)) for d in (-.1, .26)], .02, fe, sides=4) for a in (0, 2.1, 4.2)]
K += [tube([pipe[2] + Vector((math.cos(a) * .285, math.sin(a) * .285, h_)) for a in [k / 12 * math.tau for k in range(13)]], .03, br, sides=5) for h_ in (.4, 1.4)]
lad = [[TILT @ Vector((math.sin(a) * r_, -math.cos(a) * r_, z_)) for r_, z_ in ((7.9, -.2), (6.42, 4.3), (5.4, 7.6))] for a in (math.radians(-66), math.radians(-60))]; K += [tube(l, [.075, .07, .06], pale, seed=490 + i, sides=6, rough=.008) for i, l in enumerate(lad)]
for i in range(17): t = .06 + i * .88 / 16; f_ = lambda l: l[0].lerp(l[1], t * 1.7) if t * 1.7 < 1 else l[1].lerp(l[2], (t * 1.7 - 1) / .7); K.append(tube([f_(lad[0]), f_(lad[1])], .04, pale, seed=500 + i, sides=5))
H_ = [Vector(q[:3]) for q in HANDLE[1:8]]; D = []
for i in range(6 * 10 + 1): t = i / 10; j = min(5, int(t)); f_ = t - j; p0, p1, p2, p3 = H_[max(0, j - 1)], H_[j], H_[j + 1], H_[min(6, j + 2)]; D.append(.5 * (2 * p1 + (p2 - p0) * f_ + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f_ ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f_ ** 3))
turns = 30; m = turns * 9; L = []
for i in range(m + 1): t = 5 + i / m * 50; j = min(59, int(t)); c0 = D[j].lerp(D[j + 1], t - j); d = (D[j + 1] - D[j]).normalized(); u = d.cross(Vector((0, 1, 0))).normalized(); a = i / 9 * math.tau; L.append(c0 + (u * math.cos(a) + Vector((0, 1, 0)) * math.sin(a)) * .64)
K.append(tube(L, .105, rope, TILT, seed=520, sides=5, rough=.012)); tick('timber')
low = [o for o in K if o is not None]; print('dense', tri_count(h), 'kept', sum(tri_count(k) for k in low))
finish_landmark('kettle_pot', h, 24000, 21, dict(near=40, spout=' '.join(f'{v:.2f}' for v in (TILT @ Vector(np.array(SPOUT[-1][:3]) + OUT * .3)))), weight=lambda q: 1.5 if q.y < -4.2 and q.z < 6 else .8 if q.y > 2 else 1.0, parts=dict(glow=glows(G) if not os.environ.get('ART_LOOK') else None), keep=low, reach=.18)
