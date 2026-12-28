"""The Teapot Fountain, the middle of Kettleton: a mended teapot, bigger than a cottage, on two saucers and a ring of cups that spill into a carved basin 20 m
across. The spout ends at x 7.4, z 8; the foot of the basin is at z 0. Front to -Y."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from town import *
reset(); P = []; H = []; R = random.Random(8)
st = stone('rim', '#b39c80', '#77654f', '#d6c4a4', settled=True, bump=.014).m; st2 = stone('blk', '#9a8570', '#66543f', '#bfab8d', settled=True, bump=.014).m; br = iron('band', base='#9a7434', light='#e6c680', rust='#4c6656', rusty=.4, metal=.9, bump=.002).m; cop = iron('cop', base='#9a5a38', light='#e2a27a', rust='#4c7a66', rusty=.5, metal=.85, bump=.002).m
def glaze(name, a, b, band=None, z=(0, 0, 0)):
    """old glaze: pooled colour, fine cracks, chips down to the clay, a pale band, moss where rain stays"""
    p = Paint(name); big = p.noise(.5, detail=4); v = p.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); p.put(v.inputs['Vector'], p.pos()); v.inputs['Scale'].default_value = 2.2; w = p.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); p.put(w.inputs['Vector'], p.pos()); w.inputs['Scale'].default_value = .42
    c = p.mix(p.ramp(big, .32, .68), lin(a), lin(b)); hz = p.height_z()
    if band: k = p.math('MULTIPLY', p.ramp(hz, z[0] - .03, z[0] + .03), p.math('SUBTRACT', 1.0, p.ramp(hz, z[1] - .03, z[1] + .03))); c = p.mix(k, c, p.scale(lin(band), p.math('MULTIPLY_ADD', big, .5, .75)))
    c = p.scale(c, p.math('MULTIPLY_ADD', p.noise(3, (.2, .2, 1), 4), .5, .75)); fine = p.math('SUBTRACT', 1.0, p.ramp(v.outputs['Distance'], .0, .014)); c = p.mix(p.math('MULTIPLY', fine, .45), c, lin('#3a2e25'))
    mend = p.math('MULTIPLY', p.math('SUBTRACT', 1.0, p.ramp(w.outputs['Distance'], .004, .018)), p.ramp(p.noise(.33, off=9, detail=2), .5, .56)); c = p.mix(mend, c, lin('#d9b05a'))          # broken once, mended with gold
    chip = p.ramp(p.math('ADD', p.noise(5, detail=5, off=30), p.math('MULTIPLY', p.edges(.05), .25)), .72, .75); c = p.mix(chip, c, lin('#a8734e')); c, h = settle(p, c, p.math('MULTIPLY', chip, -.6)); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(1, .6), .2, .8), .6), c, p.scale(lin(a), .25))
    p.col, p.height, p.depth, p.rough = c, h, .012, p.math('MULTIPLY_ADD', chip, .5, p.math('MULTIPLY_ADD', big, .2, .16)); return p.m
Z = 2.9; tea = glaze('tea', '#35706a', '#4f938a', '#e2d3ae', (Z + 2.05, Z + 3.15)); tea2 = glaze('tea2', '#35706a', '#4f938a'); crm = glaze('crm', '#d8c8a2', '#ebdfc0'); rose = glaze('rose', '#b0524a', '#c9705c'); pet = [flat('p%d' % i, c, .3).m for i, c in enumerate(('#b9483f', '#d99a3c', '#5b7f9a', '#4f7a48', '#8a5a86'))]
# the basin: carved blocks, a rolled rim, a foot
n = 28
for i in range(n):
    M = at(rz=360 / n * i); L = tau * 9.75 / n; P += [slab((L * .985, .62, .62), (st2, st)[i % 2], M @ at(0, -9.62, .3), i, (2, 0, 1), .05, .02, segs=1, chips=.05), setmoss(slab((L * .995, .86, .2), st, M @ at(0, -9.58, .74), i + 40, (2, 0, 0), .07, .02, segs=2, chips=.04), R.random())]
    if i % 2 == 0: P += [slab((1.25, .09, .36), st, M @ at(0, -9.95, .32), i, (1, 0, 0), .04, .01, segs=1), ball((.17, .06, .13), st, M @ at(0, -10.0, .32), i, 10), *[ball((.12, .05, .06), st, M @ at(s * .3, -9.99, .32, ry=s * 20), i, 8) for s in (-1, 1)]]
P += [setmoss(lathe([(9.45, .82), (9.32, .7), (9.3, .1), (0, .1)], st2, None, 3, 40, .02), .3), lathe([(10.35, 0), (10.35, .12), (9.9, .14)], st, None, 4, 40, .02)]
# pedestal, two saucers, cups that spill
P += [lathe([(3.2, .1), (3.1, .5), (2.3, .9), (2.0, 1.5), (2.4, 1.9), (2.4, 2.1)], st, None, 5, 30, .03)] + [setmoss(bar(.55, .5, 1.1, st2, 0, -2.55, .15, i, .06, at(rz=i * 45), segs=1), .8) for i in range(8)]
P += [setmoss(lathe([(2.0, .98), (4.4, 1.14), (5.7, 1.42), (5.95, 1.6), (5.9, 1.68), (5.6, 1.6), (4.2, 1.34), (2.0, 1.22)], crm, None, 6, 56, .01), .5), ring(5.93, .07, br, at(0, 0, 1.62), 6, 56, 6), setmoss(lathe([(1.8, 2.05), (3.0, 2.12), (3.9, 2.35), (4.12, 2.52), (4.06, 2.6), (3.8, 2.52), (2.6, 2.34), (0, 2.3)], rose, None, 7, 48, .01), .4)]
for i in range(6):
    a = i * 60 + 30; M = at(rz=a) @ at(0, -4.75, 1.42, rx=(9 if i % 2 else 5)); m = (rose, crm, tea)[i % 3]; P += [setmoss(lathe([(.35, 0), (.42, .06), (.3, .12), (.62, .35), (.8, .75), (.86, 1.02), (.8, 1.02), (.72, .72), (.4, .3), (0, .26)], crm if i % 2 else rose, M, i, 22, .005), .4), ring(.84, .035, br, M @ at(0, 0, 1.02), i, 22, 5), tube([(.78, 0, .82), (1.15, 0, .85), (1.2, 0, .45), (.7, 0, .36)], .065, crm if i % 2 else rose, M, i, 8)]
# the pot: 4.2 m round the belly, a foot, a lid, a spout that is a swan's neck, a handle bound in cane
body = [(1.9, Z - .55), (2.15, Z - .5), (2.0, Z - .2), (2.6, Z + .15), (3.5, Z + .8), (4.05, Z + 1.7), (4.2, Z + 2.6), (4.02, Z + 3.5), (3.45, Z + 4.35), (2.6, Z + 4.95), (2.05, Z + 5.15), (2.0, Z + 5.35)]
pr = np.array(body); t = np.linspace(0, len(pr) - 1, 40); q = [(float(np.interp(x, range(len(pr)), pr[:, 0])), float(np.interp(x, range(len(pr)), pr[:, 1]))) for x in t]
for _ in range(3): q = [q[0]] + [tuple((np.array(q[i - 1]) + 2 * np.array(q[i]) + np.array(q[i + 1])) / 4) for i in range(1, len(q) - 1)] + [q[-1]]
rad = lambda z: float(np.interp(z, [b[1] for b in q[4:]], [b[0] for b in q[4:]])); P.append(setmoss(lathe(q, tea, None, 9, 72, .015), .9)); P += [lathe([(rad(z) - .02, z - w), (rad(z) + .06, z - w * .6), (rad(z) + .06, z + w * .6), (rad(z) - .02, z + w)], br, None, 10, 72) for z, w in ((Z + 2.05, .09), (Z + 3.15, .09), (Z + 5.12, .13))]
P += [setmoss(lathe([(2.12, Z + 5.3), (2.15, Z + 5.42), (1.7, Z + 5.85), (.9, Z + 6.2), (.42, Z + 6.32), (.3, Z + 6.5)], tea, None, 11, 48, .01), 1.0), lathe([(.3, Z + 6.42), (.42, Z + 6.5), (.26, Z + 6.6), (.55, Z + 6.85), (.62, Z + 7.15), (.4, Z + 7.45), (.0, Z + 7.55)], br, None, 12, 24)]
def smooth(p, r, n=26):
    p = np.array(p, float); t = np.linspace(0, len(p) - 1, n); q = np.stack([np.interp(t, range(len(p)), p[:, k]) for k in range(3)], 1); w = np.interp(t, range(len(p)), r)
    for _ in range(9): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4; w[1:-1] = (w[:-2] + 2 * w[1:-1] + w[2:]) / 4
    return [tuple(v) for v in q], list(w)
P += [tube(*smooth([(3.3, 0, Z + 1.2), (4.9, 0, Z + 1.5), (5.8, 0, Z + 2.6), (5.95, 0, Z + 3.9), (6.4, 0, Z + 4.9), (7.35, 0, Z + 5.15)], [1.15, .9, .62, .46, .4, .44]), tea2, None, 13, 20), ring(.47, .09, br, at(7.3, 0, Z + 5.13, ry=68), 14, 22, 8), ring(1.0, .1, br, at(4.2, 0, Z + 1.42, ry=80), 14, 26, 8)]
hp = [(-3.4, 0, Z + 4.2), (-4.6, 0, Z + 5.0), (-6.0, 0, Z + 4.6), (-6.5, 0, Z + 3.2), (-5.9, 0, Z + 1.9), (-4.7, 0, Z + 1.3), (-3.8, 0, Z + 1.35)]; hp, hr = smooth([(-3.3, 0, Z + 4.1), (-4.6, 0, Z + 5.2), (-6.2, 0, Z + 4.9), (-6.8, 0, Z + 3.2), (-6.1, 0, Z + 1.6), (-4.7, 0, Z + 1.1), (-3.6, 0, Z + 1.35)], [.42, .36, .33, .33, .33, .34, .42]); P += [tube(hp, hr, tea2, None, 15, 16)]
for i in range(15): t = .24 + .5 * i / 14; k = t * (len(hp) - 1); a = int(k); f = k - a; c = V(hp[a]).lerp(V(hp[a + 1]), f); d = V(hp[a + 1]) - V(hp[a]); P.append(ring(.375, .055, pal.rope, Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), i, 16, 6))
# painted flowers, raised a little, all the way round the pale band
def onpot(az, z, ro=0): r = rad(z) + .015; dr = (rad(z + .1) - rad(z - .1)) / .2; return at(rz=az) @ at(0, -r, z) @ at(rx=-math.degrees(math.atan(dr)) * 1.0) @ at(ry=ro)
for i in range(16):
    az = i * 22.5; z = Z + 2.6 + .16 * (-1) ** i; m = pet[(0, 1, 2, 4)[i % 4]]; H += [ball((.17, .03, .1), m, onpot(az, z) @ at(ry=k * 72) @ at(.2, 0, 0), k, 10) for k in range(5)] + [ball((.1, .05, .1), pet[1 if i % 4 != 1 else 0], onpot(az, z), 3, 10)] + [ball((.2, .02, .07), pet[3], onpot(az + s * 6.2, z - .14 * (-1) ** i, s * 30), 4, 10) for s in (-1, 1)]
for i in range(48): H.append(ball((.05, .025, .05), pet[1], onpot(i * 7.5, Z + 3.32), 1, 8)); H.append(ball((.05, .025, .05), pet[1], onpot(i * 7.5, Z + 1.88), 1, 8))
base = join(P); hi = join([dup(base)] + H)
if os.environ.get('ART_LOOK'): show([('ket_fountain', hi, {}, {})], 'town_kpot', os.environ['ART_LOOK'].split(','), cols=1); sys.exit(0)
print('tris', tri_count(base), tri_count(hi)); family([('ket_fountain', base, {}, dict(size=20, near=38))], 'town_kpot', 2048, aodist=1.6, lods=(.34, .09), high=[hi], reach=.12, reviews=False)
