"""The sleeping corner and the green things: bed with a patchwork quilt, night stand, bean bag, the star table with its orrery, the candle wheel, and potted plants with real leaves.
Fronts face -Y; the bed's head is at +Y."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from inside import *
reset(); made = []; R = random.Random(21); ok = pal.oak; dk = pal.dark; ho = pal.honey; br = pal.brass; fe = pal.iron; lin_ = cloth('sheetcl', '#d6cbb2', bump=.0015).m
q = Paint('quilt'); s_ = q.n('SeparateXYZ', Vector=q.pos()); K = .36; gx = q.math('MULTIPLY', s_.outputs['X'], 1 / K); gy = q.math('MULTIPLY', s_.outputs['Y'], 1 / K); fx, fy = q.math('FLOOR', gx), q.math('FLOOR', gy); cm = q.n('CombineXYZ'); q.put(cm.inputs[0], fx); q.put(cm.inputs[1], fy); wn = q.n('TexWhiteNoise', noise_dimensions='3D'); q.put(wn.inputs['Vector'], cm.outputs[0]); r = wn.outputs['Value']
c = lin('#a4523e')
for i, h in enumerate(('#d0a552', '#4f6c78', '#6e8055', '#d9c8a0', '#9a5a62', '#b9743e')): c = q.mix(q.math('GREATER_THAN', r, (i + 1) / 7), c, lin(h))
ux, uy = q.math('SUBTRACT', gx, fx), q.math('SUBTRACT', gy, fy); dx, dy = q.math('ABSOLUTE', q.math('SUBTRACT', ux, .5)), q.math('ABSOLUTE', q.math('SUBTRACT', uy, .5)); pat = q.math('GREATER_THAN', q.math('SINE', q.math('MULTIPLY', q.math('ADD', q.math('MULTIPLY', ux, q.math('GREATER_THAN', r, .5)), uy), 38)), .55); c = q.mix(q.math('MULTIPLY', pat, q.math('MULTIPLY', q.math('GREATER_THAN', q.math('FRACT', q.math('MULTIPLY', r, 13)), .55), .5)), c, lin('#e6d9b8'))
dia = q.math('LESS_THAN', q.math('ADD', dx, dy), .26); c = q.mix(q.math('MULTIPLY', dia, q.math('LESS_THAN', q.math('FRACT', q.math('MULTIPLY', r, 7)), .4)), c, lin('#e0cfa6')); seam = q.ramp(q.math('MAXIMUM', dx, dy), .455, .5); st = q.math('GREATER_THAN', q.math('SINE', q.math('MULTIPLY', q.math('ADD', ux, uy), 90)), .1); th = q.noise(90, (1, .12, 1), 2)
c = q.mix(q.math('MULTIPLY', q.math('MULTIPLY', q.math('SUBTRACT', 1.0, q.math('ABSOLUTE', q.math('SUBTRACT', q.math('MULTIPLY', seam, 2), 1.0))), st), .35), c, lin('#efe4c8')); c = q.scale(c, q.math('MULTIPLY_ADD', th, .4, .78)); q.col = q.scale(q.mix(q.math('MULTIPLY', seam, .5), c, lin('#3a2a22')), q.math('MULTIPLY_ADD', q.noise(2), .6, .68)); q.height = q.math('SUBTRACT', q.math('MULTIPLY', th, .25), q.math('MULTIPLY', seam, 1.0)); q.depth = .012; q.rough = .93; q = q.m
P = []; BW, BL = 1.0, 1.28                                                                       # bed 2.0 x 2.56, foot at -Y
for s in (-1, 1):
    P.append(slab((.09, 2 * BL, .26), ok, at(s * .98, 0, .3), seed=1 + s, cuts=(0, 6, 1), edge=.018, rough=.006, chips=.02)); P.append(leg(s * .98, -BL, .82, ho, r=.055)); P.append(ball((.058, .058, .058), ho, at(s * .98, -BL, .86), seg=14)); P.append(leg(s * .98, BL, 1.36, ho, r=.06)); P.append(ball((.062, .062, .062), ho, at(s * .98, BL, 1.41), seg=14))
for z, h in ((.3, .3), (.62, .1)): P.append(slab((1.9, .06, h), ok, at(0, -BL, z), seed=4 + int(z * 9), cuts=(5, 0, 0), edge=.016, rough=.005, grain='x'))
P += [tube([(x, -BL, .44), (x, -BL, .58)], [.016, .022], ho, sides=8) for x in np.linspace(-.8, .8, 9)]
for i in range(8): x = -.84 + i * .24; h = .86 + .3 * math.cos((x) * 1.35); P.append(slab((.232, .05, h), ok, at(x, BL, .3 + h / 2), seed=10 + i, cuts=(0, 0, 4), edge=.012, rough=.004, chips=.02))
P.append(tube([(x, BL, 1.17 + .3 * math.cos(x * 1.35)) for x in np.linspace(-.95, .95, 13)], .042, ho, seed=20, sides=9, rough=.004)); P += [ball((.07, .02, .07), br, at(0, BL - .035, 1.2), seg=14)]
P += [ball((.02, .012, .05), br, at(math.sin(a) * .1, BL - .032, 1.2 + math.cos(a) * .1, ry=math.degrees(a)), seg=8) for a in [k / 8 * math.tau for k in range(8)]]
P.append(cushion((1.88, 2.44, .3), lin_, at(0, 0, .5), 22, puff=.03, n=10, r=.4))
def quilt(u, v):
    x = (u - .5) * 2.62; y = -1.33 + v * 1.86; e = max(0, abs(x) - .93); top = .69 + .028 * math.sin(x * math.pi / K) * math.sin(y * math.pi / K) ** 1 + .02 * noise.noise(V((x * 2, y * 2, 1))); s = 1 if x > 0 else -1; ry = max(0, -1.2 - y)
    if e > 0: a = min(1, e / .1); xx = s * (.93 + .1 * math.sin(a * 1.57) + .014 * math.sin(y * 11) * min(1, e * 6)); z = top - .05 * (1 - math.cos(a * 1.57)) - max(0, e - .08) * 1.0 + .0
    else: xx, z = x, top
    if v > .9: z += .05 * math.sin((v - .9) / .1 * math.pi)
    return (xx, max(y, -1.22) - .02 * min(1, ry * 8), z - ry * 1.1)
P.append(sheet(quilt, q, seed=0, nu=54, nv=44, thick=.03)); P.append(sheet(lambda u, v: ((u - .5) * 1.98, .5 + v * .17, .73 + .03 * math.sin(v * math.pi) + .006 * math.sin(u * 23)), lin_, seed=24, nu=24, nv=5, thick=.02))
for x, y, z, a in ((-.46, .9, .8, 3), (.46, .92, .8, -4)): P.append(cushion((.82, .5, .22), lin_, at(x, y, z, rx=14, rz=a), 25 + int(x * 9), puff=.42, n=11, r=.46, wrinkle=.014))
P.append(cushion((.5, .42, .16), cloth('mustq', '#b8883c').m, at(.05, .66, .9, rx=42, rz=6), 28, puff=.5, n=9, r=.46)); made.append(('home_bed', join(P), {}, dict(size=3)))
P = [slab((.56, .48, .045), ho, at(0, 0, .56), seed=30, cuts=(1, 1, 0), edge=.014, grain='x'), slab((.48, .4, .36), ok, at(0, .01, .35), seed=31, cuts=(1, 1, 1), edge=.012), slab((.4, .02, .13), ho, at(0, -.2, .44), seed=32, cuts=(1, 0, 0), edge=.01, grain='x'), slab((.4, .02, .15), ho, at(0, -.2, .27), seed=33, cuts=(1, 0, 0), edge=.01, grain='x')] + [ball((.014,) * 3, br, at(0, -.222, z), seg=8) for z in (.27, .44)] + [leg(x, y, .18, dk, r=.028) for x in (-.2, .2) for y in (-.16, .18)]
P += [lathe([(.075, .583), (.08, .595), (.05, .61), (.075, .67), (.08, .73), (.05, .8), (.018, .82), (.014, .88)], pal.teal, at(-.05, .05, 0), sides=20), ring(.172, .005, br, at(-.05, .05, .87), n=30), ring(.102, .004, br, at(-.05, .05, 1.09), n=24)]; shade = lathe([(.17, .87), (.1, 1.09)], plain(), at(-.05, .05, 0), sides=30); shade.data.materials.clear(); shade.data.materials.append(plain())
bl = leather('nb', '#34507a').m; P += [slab((.15, .2, .03), bl, at(.16, -.1, .6, rz=20), seed=35, cuts=(0, 0, 0), edge=.005), lathe([(.03, .583), (.035, .59), (.035, .66), (.032, .66), (.031, .6), (.001, .595)], pal.cream, at(.17, .1, 0), sides=14)]
made.append(('home_nightstand', join(P), dict(glow=glows([(shade, '#ffd795', '#f0b56c')])), dict(size=1)))
bb = cloth('bean', '#6a5a78', bump=.004).m; bs = cloth('beanseam', '#43384e').m; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=30, v_segments=18, radius=1.0)          # bean bag: heavy foot, sat-in top, six seams
for v in bm.verts:
    p = v.co.copy(); a = math.atan2(p.y, p.x); t = (p.z + 1) / 2; r = .56 * min(1, t / .1) ** .45 * (1 - .62 * max(0, (t - .15) / .85) ** 1.7) * (1 + .035 * abs(math.cos(a * 3))) * (1 if t < .97 else .4); z = .0 if t < .04 else .8 * ((t - .04) / .96) ** .8
    q = V((math.cos(a) * r, math.sin(a) * r, z)) if t < .999 else V((0, 0, .74)); d = math.exp(-((q.x) ** 2 / .07 + (q.y + .16) ** 2 / .06)); q.z -= .2 * d * (z > .3); v.co = q + noise.noise_vector(q * 4.0) * .035 * min(1, z * 6)
P = [finish(bm, bb, None, 40)]
P += [tube([(math.cos(a) * .53 * math.cos(t) ** .8 * (1 if t < .5 else 1 - .16 * (t - .5)), math.sin(a) * .53 * math.cos(t) ** .8 * (1 if t < .5 else 1 - .16 * (t - .5)), .04 + .36 * math.sin(t) * 2 * .62) for t in np.linspace(0, .7, 6)], .006, bs, sides=4) for a in [k / 6 * math.tau for k in range(6)]][:0]
made.append(('home_beanbag', join(P), {}, dict(size=1.2)))
P = []; tp = Paint('startable'); g = tp.n('NewGeometry'); sp = tp.n('SeparateXYZ'); tp.put(sp.inputs[0], g.outputs['Position']); X = tp.math('SUBTRACT', sp.outputs['X'], 60); Y = sp.outputs['Y']; rr = tp.math('SQRT', tp.math('ADD', tp.math('MULTIPLY', X, X), tp.math('MULTIPLY', Y, Y))); an = tp.math('ARCTAN2', Y, X); w1 = tp.noise(9, (1, .07, 1), 5, warp=1.0); w2 = tp.noise(36, (1, .04, 1), 3); c = tp.mix(w1, lin('#4a3020'), lin('#8a5f3e')); c = tp.mix(tp.math('MULTIPLY', w2, .5), c, lin('#a47a52'))
def gilt(k, c, col='#c79a4a'): return tp.mix(k, c, lin(col))
b_ = lambda v, a, b: tp.math('MULTIPLY', tp.ramp(v, a - .004, a + .004), tp.math('SUBTRACT', 1.0, tp.ramp(v, b - .004, b + .004)))
c = tp.mix(b_(rr, 1.13, 1.4), c, tp.scale(lin('#27324f'), tp.math('MULTIPLY_ADD', tp.noise(7), .8, .6))); c = gilt(b_(rr, 1.115, 1.13), c); c = gilt(b_(rr, 1.4, 1.415), c); tick = tp.math('GREATER_THAN', tp.math('COSINE', tp.math('MULTIPLY', an, 72)), .93); c = gilt(tp.math('MULTIPLY', tick, b_(rr, 1.35, 1.4)), c); tk2 = tp.math('GREATER_THAN', tp.math('COSINE', tp.math('MULTIPLY', an, 12)), .996); c = gilt(tp.math('MULTIPLY', tk2, b_(rr, 1.13, 1.4)), c)
vo = tp.n('TexVoronoi'); tp.put(vo.inputs['Vector'], tp.pos()); vo.inputs['Scale'].default_value = 9; c = tp.mix(tp.math('MULTIPLY', tp.math('SUBTRACT', 1.0, tp.ramp(vo.outputs['Distance'], .06, .11)), b_(rr, 1.15, 1.34)), c, lin('#e6d8b2')); tp.col = c; tp.height = w2; tp.depth = .002; tp.rough = .45
P.append(lathe([(.0, .86), (1.42, .86), (1.49, .875), (1.5, .9), (1.49, .935), (1.46, .95), (1.44, .952), (.001, .952)], tp.m, sides=72, seed=0)); P.append(lathe([(1.36, .78), (1.38, .79), (1.38, .86), (1.3, .86)], ok, sides=48)); P.append(lathe([(.2, .1), (.24, .16), (.15, .24), (.12, .36), (.19, .52), (.2, .6), (.11, .7), (.16, .78), (.4, .86)], ok, sides=24, seed=3))
for k in range(4):
    a = math.radians(45 + 90 * k); d = V((math.cos(a), math.sin(a), 0)); P.append(tube([d * .12 + V((0, 0, .3)), d * .42 + V((0, 0, .3)), d * .66 + V((0, 0, .15)), d * .84 + V((0, 0, .05))], [.07, .06, .055, .06], ok, seed=k + 4, sides=10, rough=.004)); P.append(ball((.075, .075, .05), dk, at(d.x * .88, d.y * .88, .05), seg=14)); P.append(tube([d * .14 + V((0, 0, .5)), d * .6 + V((0, 0, .74)), d * 1.2 + V((0, 0, .82))], [.05, .04, .036], ok, seed=k + 9, sides=8))
made.append(('home_startable', join(P), {}, dict(size=3)))
P = [lathe([(.2, 0), (.21, .012), (.19, .03), (.08, .045), (.05, .07), (.03, .09), (.026, .2), (.045, .215), (.045, .235), (.02, .25), (.018, .31)], br, sides=26)]        # orrery at the size it has on the table; the sun sits at z .365, the hoops round it
for i in range(9): r = (.28 + i * .075) * 1.4; P.append(ring(r, .0065 if i % 2 else .0085, br, at(0, 0, .364), n=64, sides=6))
for k in range(3): a = k * 2.094 + .3; P.append(tube([(math.cos(a) * .03, math.sin(a) * .03, .18), (math.cos(a) * .6, math.sin(a) * .6, .2), (math.cos(a) * 1.14, math.sin(a) * 1.14, .3), (math.cos(a) * 1.235, math.sin(a) * 1.235, .364)], [.014, .012, .01, .008], br, sides=7)); P += [tube([(math.cos(a) * r, math.sin(a) * r, .2 + .1 * max(0, (r - .6) / .54)), (math.cos(a) * r, math.sin(a) * r, .364)], .005, br, sides=5) for r in (.392, .602, .812, 1.022)]
for r, z in ((.1, .1), (.07, .13), (.12, .155)): P.append(lathe([(r, z), (r, z + .012)], pal.copper, sides=40, flat=True))
made.append(('home_orrery', join(P), dict(glow=glows([(ball((.19, .19, .19), plain(), at(0, 0, .42), seg=26, rough=.0), '#f7a648', '#ffe6a6')])), dict(size=2)))
pb = Paint('planetball'); a = pb.noise(9, (1, 1, 2.4), 5, warp=.8, off=3); pb.col = pb.mix(pb.ramp(a, .38, .62), lin('#a8a29a'), lin('#efeae0')); pb.height = a; pb.depth = .002; pb.rough = .45; made.append(('home_planetball', join([ball((1, 1, 1), pb.m, seg=20)]), {}, dict(size=1)))
P = [ring(.9, .045, dk, at(0, 0, 0), n=48, sides=8), ring(.9, .012, fe, at(0, 0, .046), n=48), lathe([(.13, -.09), (.15, -.06), (.15, .06), (.13, .09)], dk, sides=16), ring(.152, .012, fe, n=24)]         # candle wheel on chains, hung from z 2.05
P += [tube([(math.cos(a) * .13, math.sin(a) * .13, 0), (math.cos(a) * .5, math.sin(a) * .5, 0), (math.cos(a) * .88, math.sin(a) * .88, 0)], [.03, .024, .03], ok, seed=k, sides=8) for k, a in enumerate([k / 8 * math.tau + .39 for k in range(8)])]
for i in range(8): a = i / 8 * math.tau; x, y = math.cos(a) * .9, math.sin(a) * .9; P.append(lathe([(.02, .04), (.024, .06), (.052, .075), (.054, .09), (.03, .088)], fe, at(x, y, 0), sides=14)); P += candle(at(x, y, .085), pal.wax, .13 + .03 * (i % 3), .026, i)
for k in range(4):
    a = k / 4 * math.tau + .39; A = V((math.cos(a) * .9, math.sin(a) * .9, .05)); B = V((0, 0, 1.1)); L = (B - A).length; n = int(L / .06)
    for j in range(n): c = A.lerp(B, (j + .5) / n); M = Matrix.Translation(c) @ (B - A).to_track_quat('X', 'Z').to_matrix().to_4x4() @ at(rx=90 * (j % 2)); o = ring(.02, .0045, fe, None, n=8, sides=4, sy=.6); o.data.transform(M @ Matrix.Diagonal((1.75, 1, 1, 1))); P.append(o)
P += [ring(.05, .009, fe, at(0, 0, 1.12, rx=90), n=14), tube([(0, 0, 1.16), (0, 0, 2.05)], .012, fe, sides=6)]; made.append(('home_chandelier', join(P), {}, dict(size=2)))
def leafpaint(name, a, b, rib):
    p = Paint(name); x = p.math('ABSOLUTE', p.n('SeparateXYZ', Vector=p.attr('leafco').outputs['Vector']).outputs['X']); y = p.n('SeparateXYZ', Vector=p.attr('leafco').outputs['Vector']).outputs['Y']; v = p.math('PINGPONG', p.math('SUBTRACT', p.math('MULTIPLY', y, 9), p.math('MULTIPLY', x, 5)), .5)
    c = p.scale(p.mix(p.ramp(p.noise(6), .35, .65), lin(a), lin(b)), p.math('MULTIPLY_ADD', p.val('part'), .6, .7)); c = p.mix(p.math('MULTIPLY', p.math('SUBTRACT', 1.0, p.ramp(v, .02, .09)), .35), c, lin(rib)); c = p.mix(p.math('MULTIPLY', p.math('SUBTRACT', 1.0, p.ramp(x, .025, .06)), .8), c, lin(rib)); p.col = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), .2, .8), .4), c, p.scale(lin(a), .35)); p.height = v; p.depth = .003; p.rough = .42; return p.m
def leaf(M, L, W, mat, seed, droop=.5, fold=.25, tip=1.0, notch=False):
    """one leaf from its stalk along +Y, drooping toward -Z"""
    nu, nv = 6, 8; pts = []; lc = []
    def f(u, v):
        s = (u - .5) * 2; w = W / 2 * (math.sin(math.pi * min(1, v * .92 + .06)) ** .75) * (1 - .35 * v ** 3 * tip); cut = 1 - (.34 * max(0, math.sin(v * 17 + (s > 0))) * abs(s) if notch else 0); x = s * w * cut; y = L * (v - .16 * droop * v * v); z = -droop * L * v * v * .55 + abs(s) * fold * w - .02 * L * math.sin(v * 8 + seed) * abs(s); return (x, y, z)
    o = sheet(f, mat, None, seed, nu, nv, .004); n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); a = o.data.attributes.new('leafco', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (co / np.array([W / 2, L, 1])).ravel()); o.data.transform(M); return o
def toward(p, az, el): return Matrix.Translation(p) @ at(rz=math.degrees(az) - 90) @ at(rx=math.degrees(el))
g1 = leafpaint('lf1', '#36572f', '#4f7a3c', '#a9bd72'); g2 = leafpaint('lf2', '#3b5f3c', '#5b8748', '#b9c98a'); g3 = leafpaint('lf3', '#57803a', '#7a9f48', '#cfd896')
def pot(m, r, h, sd): return [lathe([(r * .7, 0), (r * .74, .02), (r * .95, h * .72), (r * .98, h * .8), (r * 1.08, h * .81), (r * 1.1, h), (r * .98, h), (r * .95, h * .88), (.001, h * .88)], m, None, sd, sides=28, rough=.003), lathe([(r * .94, h * .86), (r * .5, h * .9), (.001, h * .92)], pal.soil, None, sd, sides=16, rough=.02), lathe([(r * .85, 0), (r * .95, .025), (r * .9, .03), (r * .6, .015)], m, None, sd + 1, sides=24)]
P = pot(pal.pot, .27, .46, 60); RR = random.Random(5)                                            # split-leaf plant, 1.7 m
for i in range(17):
    az = i * 2.4 + RR.uniform(-.2, .2); el = 1.25 - .055 * i; L = RR.uniform(.7, 1.05) * (1.15 - .02 * i); q0 = V((math.cos(az) * .06, math.sin(az) * .06, .4)); d = V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); q2 = q0 + d * L + V((0, 0, -.05 * L)); P.append(tube([q0, q0 + d * L * .55 + V((0, 0, .05)), q2], [.012, .009, .006], g2, seed=i, sides=6)); P.append(leaf(toward(q2, az, -.15 - .3 * RR.random()), RR.uniform(.36, .5), RR.uniform(.32, .42), g1 if i % 3 else g2, 100 + i, droop=.8, fold=.12, notch=True))
made.append(('home_plant', join(P), {}, dict(size=2)))
P = pot(pal.teal, .22, .4, 62)                                                                   # sword plant, 1.2 m
sw = leafpaint('lf4', '#33543c', '#6f8f5a', '#c9c58a')
for i in range(15): az = i * 2.4; r = .03 + .009 * i; q0 = V((math.cos(az) * r, math.sin(az) * r, .33)); P.append(leaf(toward(q0, az, 1.5 - .03 * i), RR.uniform(.55, .95), .1, sw, 130 + i, droop=.06, fold=.5, tip=1.4))
made.append(('home_plant_b', join(P), {}, dict(size=1.6)))
P = pot(pal.cream, .26, .44, 64); tr = [(0, 0, .35), (.03, .01, .8), (-.02, .03, 1.2), (.02, 0, 1.55)]; P.append(tube(tr, [.035, .028, .022, .014], pal.bark, sides=9, rough=.003))          # little fig tree, 2 m
for b in range(9):
    z = .85 + b * .085; az = b * 2.4; q0 = V((.0, .01, z)); d = V((math.cos(az), math.sin(az), .75)).normalized(); L = .5 - .025 * b; P.append(tube([q0, q0 + d * L * .6, q0 + d * L + V((0, 0, .04))], [.012, .008, .004], pal.bark, seed=b, sides=6))
    for k in range(6): t = .35 + .13 * k; P.append(leaf(toward(q0 + d * L * t, az + (1 if k % 2 else -1) * RR.uniform(.5, 1.3), RR.uniform(-.1, .5)), RR.uniform(.2, .28), RR.uniform(.12, .16), (g1, g2, g3)[(b + k) % 3], 160 + b * 7 + k, droop=.6, fold=.2))
made.append(('home_plant_c', join(P), {}, dict(size=2)))
P = [lathe([(.05, -.02), (.12, .0), (.17, .08), (.18, .17), (.17, .175), (.15, .1), (.001, .1)], pal.cream, None, 66, sides=24)]; P += [tube([(math.cos(a) * .175, math.sin(a) * .175, .16), (math.cos(a) * .1, math.sin(a) * .1, .5), (0, 0, .85)], .005, pal.rope, sides=5) for a in (0.3, 2.4, 4.5)] + [tube([(0, 0, .85), (0, 0, 1.0)], .007, pal.rope, sides=5), ring(.17, .008, pal.rope, at(0, 0, .16), n=24)]      # trailing plant in a rope sling, hung from z 1.0
for i in range(11):
    az = i * .571 + .1 * math.sin(i * 5); L = .35 + .75 * RR.random(); q0 = V((math.cos(az) * .13, math.sin(az) * .13, .17)); pts = [q0, q0 + V((math.cos(az) * .12, math.sin(az) * .12, .06)), q0 + V((math.cos(az) * .17, math.sin(az) * .17, -.12)), q0 + V((math.cos(az) * .16 + .03, math.sin(az) * .16, -.12 - L * .5)), q0 + V((math.cos(az) * .15, math.sin(az) * .15 + .03, -.12 - L))]; P.append(tube(pts, [.005, .005, .004, .0035, .002], g2, seed=i, sides=4)); m = 3 + int(L * 9)
    for k in range(m): t = (k + .6) / m * 3.95; j = int(t); q1 = pts[j].lerp(pts[j + 1], t - j); P.append(leaf(toward(q1, az + (1 if k % 2 else -1) * .9 + RR.uniform(-.3, .3), RR.uniform(-.6, .2)), RR.uniform(.085, .125), RR.uniform(.07, .095), (g3, g2)[k % 2], 230 + i * 13 + k, droop=.7, fold=.2))
made.append(('home_hanging', join(P), {}, dict(size=1.6)))
family(made, 'home_nook', 2048, aodist=.2, lods=(.4, .12), weight=lambda c: .7 if c.x < 1.5 else 1.0)
