"""The big pieces of cabin furniture sold in the Star Shop: Star Aquarium, Neon Jukebox, Arcade Cabinet, Little Piano. Life size, front to -Y, foot at z 0."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from inside import *
reset(); made = []; R = random.Random(31); ok = pal.oak; dk = pal.dark; ho = pal.honey; br = pal.brass; fe = pal.iron; go = pal.gold; pl = plain()
def lac(n, c, rough=.22):
    """lacquer: deep colour, soft clouding, rubbed edges"""
    p = Paint(n); k = p.scale(p.mix(p.ramp(p.noise(3), .35, .65), p.scale(lin(c), .82), p.scale(lin(c), 1.12)), 1.0); p.col = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), .15, .7), .7), p.mix(p.math('MULTIPLY', p.edges(.008), .35), k, p.mix(.5, lin(c), lin('#e9d9bd'))), p.scale(lin(c), .2)); p.rough = p.math('MULTIPLY_ADD', p.noise(20), .2, rough - .08); return p.m
# ---- aquarium: a brass-bound tank on a carved cupboard, with an ocean floor and small planets for fish
P = [slab((1.62, .72, .62), ok, at(0, 0, .43), seed=1, cuts=(4, 2, 2), edge=.02, rough=.004), slab((1.74, .82, .07), dk, at(0, 0, .775), seed=2, cuts=(5, 1, 0), edge=.02, rough=.004, grain='x'), slab((1.72, .8, .1), dk, at(0, 0, .09), seed=3, cuts=(5, 1, 0), edge=.02, rough=.004, grain='x')] + [ball((.07, .07, .05), dk, at(x, y, .04), seg=14) for x in (-.76, .76) for y in (-.3, .3)]
for i in (-1, 0, 1):
    P += [slab((.48, .03, .5), ho, at(i * .52, -.365, .43), seed=5 + i, cuts=(1, 0, 1), edge=.014, rough=.002), slab((.36, .024, .38), ok, at(i * .52, -.378, .43), seed=9 + i, cuts=(1, 0, 1), edge=.016, rough=.002)]
    for k in range(4): z = .3 + k * .085; P.append(tube([(i * .52 + x, -.394, z + .018 * math.sin(x * 40 + k * 1.5)) for x in np.linspace(-.13, .13, 14)], .0065, ho, sides=6))
P += [ball((.02,) * 3, br, at(x, -.4, .43), seg=10) for x in (-.3, .3)]
T0, T1 = .81, 1.78
P += [slab((1.6, .68, .07), br, at(0, 0, T0 + .03), seed=12, cuts=(3, 1, 0), edge=.018, grain='x'), slab((1.6, .68, .09), br, at(0, 0, T1 + .03), seed=13, cuts=(3, 1, 0), edge=.02, grain='x'), slab((1.66, .74, .05), dk, at(0, 0, T1 + .1), seed=14, cuts=(4, 1, 0), edge=.02, rough=.003, grain='x')]
P += [slab((.045, .045, T1 - T0), br, at(sx * .775, sy * .315, (T0 + T1) / 2), seed=15, cuts=(0, 0, 2), edge=.012) for sx in (-1, 1) for sy in (-1, 1)] + [ball((.034, .034, .034), br, at(sx * .8, sy * .34, T1 + .15), seg=12) for sx in (-1, 1) for sy in (-1, 1)] + [slab((1.5, .02, .92), flat('deep', '#1c4a63', .6).m, at(0, .3, (T0 + T1) / 2), cuts=(0, 0, 0), edge=0)]
sand = Paint('sand'); n = sand.noise(8, detail=5); sand.col = sand.mix(n, lin('#8f7a58'), lin('#cbb487')); sand.height = n; sand.depth = .006; P.append(sheet(lambda u, v: ((u - .5) * 1.5, (v - .5) * .6, T0 + .1 + .05 * noise.noise(V((u * 5, v * 3, 2))) + .05 * v), sand.m, seed=16, nu=30, nv=10, thick=.05))
rk = stone('reef', '#6a6470', '#413c4a', '#948c92', mossy=False).m
for x, y, s in ((-.5, .12, .17), (-.36, .02, .09), (.62, .1, .13), (.12, .2, .1)): P.append(ball((s, s * .8, s * 1.1), rk, at(x, y, T0 + .13), int(x * 20), seg=14, rough=.03))
cor = [clay('cor%d' % i, c).m for i, c in enumerate(('#c25a4c', '#d08a4a', '#a4517a'))]
def coral(q, d, L, r, m, dep):
    e = q + d * L; o = [tube([q, q + d * L * .5 + V((R.uniform(-.01, .01), 0, 0)), e], [r, r * .85, r * .8], m, sides=7, rough=.002)]
    if dep:
        for k in range(R.choice((2, 3))): o += coral(e, (d + V((R.uniform(-.8, .8), R.uniform(-.3, .3), R.uniform(.1, .5)))).normalized(), L * .72, r * .72, m, dep - 1)
    else: o.append(ball((r * .95,) * 3, m, at(*e), seg=7))
    return o
for x, y, z, i, k in ((-.55, .1, 1.05, 0, 1.0), (-.3, .14, .95, 2, .8), (.6, .1, 1.02, 1, 1.0), (.36, .18, .92, 0, .7)): P += coral(V((x, y, z)), V((0, 0, 1)), .13 * k, .022 * k, cor[i], 3)
kelp = clay('kelp', '#4d7a4a').m
for x, h in ((-.68, .62), (-.63, .46), (.7, .55), (.02, .5), (.07, .66)): P.append(sheet(lambda u, v, x=x, h=h: (x + .05 * math.sin(v * 7 + x * 9) + (u - .5) * .035 * (1 - v * .7), .2 + .02 * math.sin(v * 5), T0 + .1 + h * v), kelp, seed=int(x * 30), nu=1, nv=12, thick=.006))
rw = lac('hullw', '#ddd4c0', .4); rr = lac('hullr', '#a5402f', .4); M = at(.26, .02, T0 + .16, rx=10, ry=-54)                       # the little sunken rocket, half in the sand
P += [lathe([(.045, 0), (.07, .05), (.085, .14), (.078, .25), (.05, .33)], rw, M, sides=18), lathe([(.051, .33), (.03, .39), (.004, .43)], rr, M, sides=18), ring(.0835, .007, br, M @ at(0, 0, .17), n=20), lathe([(.026, 0), (.026, .008), (.002, .01)], br, M @ at(0, -.083, .2, rx=90), sides=12)]
for k in range(3): P.append(slab((.09, .012, .11), rr, M @ at(rz=120 * k) @ at(.1, 0, .03, ry=18), seed=k, cuts=(0, 0, 0), edge=.006))
def fish(x, y, z, r, c1, c2, ringed, h):
    s = 1 if h else -1; o = [(ball((r, r, r), pl, at(x, y, z), seg=16), c1, c2), (lathe([(r * .15, 0), (r * .5, r * .5), (r * .85, r * 1.0), (r * .05, r * .75)], pl, at(x - s * r * .85, y, z, ry=-90 * s) @ Matrix.Diagonal((1, .25, 1, 1)), sides=10), c2), (ball((r * .15,) * 3, pl, at(x + s * r * .55, y - r * .8, z + r * .2), seg=8), '#1c1a28'), (slab((r * .7, .004, r * .35), pl, at(x - s * r * .05, y, z + r * 1.05, ry=-14 * s), cuts=(0, 0, 0), edge=0), c2)]
    if ringed: o.append((ring(r * 1.6, r * .09, pl, at(x, y, z, rx=22, ry=14), n=28, sides=5), '#ffe7b0'))
    return o
G = [(slab((1.42, .012, .035), pl, at(0, -.1, T1 - .02), cuts=(0, 0, 0), edge=0), '#e8fbff')]
for a in ((-.4, -.1, 1.36, .075, '#d9702c', '#ffbf6b', True, 1), (.12, -.14, 1.52, .055, '#c79a2f', '#ffe48a', False, 0), (.48, -.08, 1.28, .062, '#b84a7c', '#ff9ec4', True, 0), (-.08, -.02, 1.2, .045, '#3f8fa8', '#a8f0f0', False, 1), (-.6, 0, 1.58, .04, '#6a5cc0', '#c0b4ff', False, 1)): G += fish(*a)
G += [(ball((s,) * 3, pl, at(x, .1, z), seg=8), '#cdeeff') for x, z, s in ((.44, 1.2, .012), (.45, 1.3, .016), (.43, 1.42, .012), (.46, 1.55, .018), (-.2, 1.3, .01), (-.21, 1.45, .014), (-.19, 1.62, .012))]
bm = bmesh.new(); [bm.faces.new([bm.verts.new(q) for q in f]) for f in (((-.76, -.3, T0 + .06), (.76, -.3, T0 + .06), (.76, -.3, T1), (-.76, -.3, T1)), ((-.76, .3, T0 + .06), (-.76, -.3, T0 + .06), (-.76, -.3, T1), (-.76, .3, T1)), ((.76, -.3, T0 + .06), (.76, .3, T0 + .06), (.76, .3, T1), (.76, -.3, T1)))]
made.append(('decor_aquarium', join(P), dict(glass=finish(bm, pl), glow=glows(G)), dict(size=2.4)))
# ---- jukebox: an arched wooden cabinet, bubble tubes, chrome grille
P = []; ma = wood('mahog', '#6b3426', '#371812', '#94563c').m; cr = pal.chrome; jw, jd, zs, rr_ = .52, .34, 1.0, .52
def arch(r, z0, zc, y, n=28): return [(-r, y, z0)] + [(-math.cos(a) * r, y, zc + math.sin(a) * r) for a in np.linspace(0, math.pi, n)] + [(r, y, z0)]
bm = bmesh.new(); A = [bm.verts.new(q) for q in arch(jw + .04, .1, zs, -jd + .06)]; B = [bm.verts.new((v.co.x, jd, v.co.z)) for v in A]; m = len(A)
for k in range(m): bm.faces.new((A[k], A[(k + 1) % m], B[(k + 1) % m], B[k]))
bm.faces.new(A[::-1]); bm.faces.new(B); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(finish(bm, ma, None, 30, smooth=False))
P += [slab((1.26, .8, .12), dk, at(0, 0, .06), seed=31, cuts=(3, 2, 0), edge=.03, rough=.004), slab((1.2, .74, .05), cr, at(0, 0, .145), seed=32, cuts=(2, 1, 0), edge=.018)]
for r, w, m_ in ((.565, .028, cr), (.42, .02, cr), (.30, .016, go)): P.append(tube(arch(r, .2 if r > .5 else .92, zs, -jd + .02), w, m_, sides=8))
P += [slab((.72, .04, .03), cr, at(0, -jd, .9), cuts=(1, 0, 0), edge=.008, grain='x'), slab((.76, .06, .55), dk, at(0, -jd + .03, .46), seed=35, cuts=(1, 0, 1), edge=.03)]
for k in range(9): x = -.32 + k * .08; hh = .5 - .2 * abs(k - 4) / 4 * .6; P.append(lathe([(.012, .22), (.018, .24), (.018, .2 + hh), (.012, .22 + hh)], cr, at(x, -jd - .012, 0), sides=10))
P += [ring(.16, .022, go, at(0, -jd - .01, .46, rx=90), n=30), lathe([(.14, 0), (.12, .02), (.05, .035), (.002, .038)], ma, at(0, -jd, .46, rx=90), sides=26)] + [lathe([(.012, 0), (.018, .05), (.002, .13)], go, at(math.sin(a) * .035, -jd - .04, .46 + math.cos(a) * .035, ry=math.degrees(a)), sides=7) for a in [k / 8 * math.tau for k in range(8)]]
P += [slab((.66, .1, .05), cr, at(0, -jd - .03, .8, rx=24), seed=36, cuts=(2, 0, 0), edge=.012, grain='x')]
P += [slab((.56, .02, .012), ma, at(0, -jd + .04, z), cuts=(0, 0, 0), edge=.003) for z in (1.0,)]
vin = flat('vinyl', '#141216', .3).m; P += [slab((.66, .03, .5), flat('jback', '#3a2230', .8).m, at(0, -jd + .05, 1.12), cuts=(0, 0, 0), edge=0)]       # inside the window: a row of records and one playing
for k in range(7): P.append(lathe([(.11, 0), (.11, .006), (.002, .006)], (vin, pal.teal, vin, pal.pot, vin, go, vin)[k], at(-.2 + k * .035, -jd + .02, 1.15, ry=78), sides=22))
P += [lathe([(.13, 0), (.13, .008), (.045, .01)], vin, at(.12, -jd + .0, 1.05, rx=22), sides=28), lathe([(.044, .009), (.002, .011)], go, at(.12, -jd + .0, 1.05, rx=22), sides=18), tube([(.25, -jd + .02, 1.0), (.25, -jd + .02, 1.14), (.16, -jd - .02, 1.1)], .007, cr, sides=6), ball((.09, .05, .05), go, at(0, -jd + .02, zs + .57), seg=16)]
P += [lathe([(.015, 0), (.03, .03), (.01, .09), (.002, .1)], go, at(x, -jd + .02, zs + .57, ry=a), sides=8) for x, a in ((-.09, -70), (.09, 70), (0, 0))]
G = []; tubec = [('#ff5f9e', '#ff9a5a'), ('#58d6d6', '#6f9cff')]
for i, r in enumerate((.495, .36)):
    p = arch(r, .24 if i == 0 else .94, zs, -jd + .0); G.append((tube(p, .03 if i == 0 else .024, pl, sides=9), *tubec[i]))
G += [(slab((.62, .01, .34), pl, at(0, -jd + .033, 1.12), cuts=(0, 0, 0), edge=0), '#8a4a34', '#ffc97e')]
G += [(slab((.075, .025, .035), pl, at(-.26 + k * .104, -jd - .085, .815, rx=24), cuts=(0, 0, 0), edge=.006), ('#ff7fb0', '#ffd27a', '#7fe6e0')[k % 3]) for k in range(6)] + [(slab((.06, .008, .02), pl, at(-.22 + k * .11, -jd + .02, 1.33), cuts=(0, 0, 0), edge=0), '#fff0c8') for k in range(5)]
G += [(ball((.007 + .003 * (k % 2),) * 3, pl, at(s * .495, -jd - .03, .3 + k * .1), seg=6), '#ffffff') for k in range(8) for s in (-1, 1)]
made.append(('decor_jukebox', join(P), dict(glow=glows(G)), dict(size=2)))
# ---- arcade cabinet: painted plywood with a night-sky side print
P = []; art = Paint('sideart'); g = art.n('NewGeometry'); s = art.n('SeparateXYZ'); art.put(s.inputs[0], g.outputs['Position']); Y, Z = s.outputs['Y'], s.outputs['Z']; d1 = art.math('SQRT', art.math('ADD', art.math('POWER', art.math('SUBTRACT', Y, .1), 2), art.math('POWER', art.math('SUBTRACT', Z, 1.35), 2))); wv = art.math('ADD', Z, art.math('MULTIPLY', art.math('SINE', art.math('MULTIPLY', Y, 9)), .05))
c = art.mix(art.ramp(Z, .1, 1.9), lin('#8c3b46'), lin('#23305a')); c = art.mix(art.math('SUBTRACT', 1.0, art.ramp(d1, .2, .205)), c, lin('#e0a850')); c = art.mix(art.math('SUBTRACT', 1.0, art.ramp(wv, .72, .725)), c, lin('#c2603e')); c = art.mix(art.math('SUBTRACT', 1.0, art.ramp(wv, .5, .505)), c, lin('#7a2f48')); c = art.mix(art.math('SUBTRACT', 1.0, art.ramp(wv, .28, .285)), c, lin('#33264a')); v = art.n('TexVoronoi'); art.put(v.inputs['Vector'], art.pos()); v.inputs['Scale'].default_value = 7
c = art.mix(art.math('MULTIPLY', art.math('SUBTRACT', 1.0, art.ramp(v.outputs['Distance'], .05, .09)), art.ramp(Z, 1.0, 1.3)), c, lin('#efe3c0')); art.col = art.mix(art.math('MULTIPLY', art.edges(.01), .6), art.scale(c, art.math('MULTIPLY_ADD', art.noise(5), .4, .8)), lin('#c9b08a')); art.rough = .4
pr = [(.45, .0), (.45, 1.96), (.36, 2.06), (-.3, 2.06), (-.38, 1.98), (-.34, 1.78), (-.16, 1.72), (-.05, 1.3), (-.2, 1.12), (-.47, 1.02), (-.47, .9), (-.34, .82), (-.34, .12), (-.38, 0)]
for sx in (-1, 1):
    bm = bmesh.new(); A = [bm.verts.new((sx * .4, y, z)) for y, z in pr]; B = [bm.verts.new((sx * .436, y, z)) for y, z in pr]; m = len(pr)
    for k in range(m): bm.faces.new((A[k], A[(k + 1) % m], B[(k + 1) % m], B[k]))
    fa, fb = bm.faces.new(A), bm.faces.new(B); bm.normal_update(); bmesh.ops.triangulate(bm, faces=[fa, fb]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(finish(bm, art.m, None, 40, smooth=False)); P.append(tube([(sx * .418, y, z) for y, z in pr] + [(sx * .418, *pr[0])], .021, br, sides=6))
nb = lac('arcbody', '#2c3352', .35); P += [slab((.8, .74, .86), nb, at(0, .06, .45), seed=41, cuts=(1, 1, 1), edge=.01), slab((.8, .5, 1.1), nb, at(0, .2, 1.42), seed=42, cuts=(1, 1, 1), edge=.01), slab((.8, .3, .1), nb, at(0, -.36, .93), seed=43, cuts=(1, 0, 0), edge=.012)]
P += [slab((.8, .34, .03), pal.black, at(0, -.33, 1.06, rx=20), cuts=(1, 1, 0), edge=.006), slab((.8, .03, .58), pal.black, at(0, -.1, 1.49, rx=-14), cuts=(0, 0, 0), edge=.006), slab((.8, .3, .03), pal.black, at(0, -.18, 1.755, rx=10), cuts=(0, 0, 0), edge=.004)]
P += [slab((.72, .02, .03), br, at(0, -.17 + (z - 1.24) * .25, z), cuts=(0, 0, 0), edge=.006, grain='x') for z in (1.24, 1.72)]
P += [lathe([(.05, 0), (.05, .008), (.018, .014), (.012, .02)], pal.black, at(-.2, -.36, 1.065, rx=20), sides=18), tube([(-.2, -.365, 1.07), (-.2, -.4, 1.17)], .01, cr, sides=8), ball((.036,) * 3, lac('ballr', '#b5382e', .2), at(-.2, -.41, 1.19), seg=16)]
for x, y, c in ((.02, -.31, '#c99a3a'), (.13, -.335, '#b5382e'), (.24, -.33, '#3f7f86'), (.07, -.41, '#d8d0bc'), (.18, -.43, '#6d8a4a')): z = 1.06 + (y + .33) * .364; P += [lathe([(.036, 0), (.037, .008), (.029, .012)], pal.black, at(x, y, z + .012, rx=20), sides=16), lathe([(.026, .008), (.026, .022), (.018, .027), (.001, .028)], lac('b' + c, c, .25), at(x, y, z + .012, rx=20), sides=16)]
P += [slab((.36, .02, .34), pal.black, at(0, -.32, .5), seed=44, cuts=(1, 0, 1), edge=.012), slab((.09, .012, .14), br, at(-.08, -.335, .54), cuts=(0, 0, 0), edge=.006), slab((.09, .012, .14), br, at(.08, -.335, .54), cuts=(0, 0, 0), edge=.006), slab((.012, .006, .05), pal.black, at(-.08, -.343, .56), cuts=(0, 0, 0), edge=0), slab((.012, .006, .05), pal.black, at(.08, -.343, .56), cuts=(0, 0, 0), edge=0)] + [ball((.03, .03, .03), pal.black, at(x, y, .01), seg=8) for x in (-.36, .36) for y in (-.3, .38)]
def scr(x, z, w, h, c, e=0): return (slab((w, .004, h), pl, at(x, -.121 - e - (1.49 - z) * .25 * 1.0, z, rx=-14), cuts=(0, 0, 0), edge=0), c)
G = [(slab((.68, .01, .46), pl, at(0, -.118, 1.49, rx=-14), cuts=(0, 0, 0), edge=0), '#2a5a5e', '#1d2348')]
G += [scr(-.33 + .066 * (k + .5), 1.3 + .03 * ((k * 7) % 3), .066, .07 + .06 * ((k * 7) % 3) * .6, '#4f8f5a', .003) for k in range(10)] + [scr(.17, 1.63, .09, .09, '#ffd98a', .003)] + [scr(x, z, .1, .022, '#e08a4a', .004) for x, z in ((-.2, 1.47), (0, 1.53), (.2, 1.44))] + [scr(-.02, 1.575, .035, .055, '#ff7f6a', .005), scr(-.02, 1.615, .045, .02, '#fff0c8', .005)] + [scr(x, z, .012, .012, '#e8f4ff', .004) for x, z in ((-.28, 1.66), (-.15, 1.6), (-.05, 1.68), (.05, 1.65), (.28, 1.56), (-.24, 1.56))]
G += [(slab((.78, .02, .2), pl, at(0, -.37, 1.9, rx=-10), cuts=(0, 0, 0), edge=.004), '#e39a3e', '#ffdf8f')]
wd = words('STAR HOP', .13, pal.navy, at(0, -.392, 1.9, rx=-10), .006); P.append(wd); made.append(('decor_arcade', join(P), dict(glow=glows(G)), dict(size=2)))
# ---- upright piano with candle arms, music, stool
P = []; wn = wood('walnut', '#5b3b2a', '#2b1a13', '#83593f').m; iv = flat('ivory', '#e4dac2', .35).m; eb = flat('ebony', '#17130f', .3).m
P += [slab((1.56, .4, 1.22), wn, at(0, .14, .63), seed=50, cuts=(4, 1, 4), edge=.012, rough=.002), slab((1.68, .52, .05), wn, at(0, .12, 1.27), seed=51, cuts=(4, 1, 0), edge=.018, rough=.003, grain='x'), slab((1.62, .5, .1), wn, at(0, .1, .06), seed=52, cuts=(4, 1, 0), edge=.016, rough=.003, grain='x')]
for s_ in (-1, 1):
    P += [slab((.07, .56, .62), wn, at(s_ * .79, .02, .34), seed=53, cuts=(0, 1, 2), edge=.014), slab((.075, .48, .2), wn, at(s_ * .79, -.2, .74), seed=54, cuts=(0, 2, 1), edge=.03), lathe([(.035, .1), (.05, .13), (.03, .18), (.045, .35), (.055, .48), (.03, .54), (.05, .58), (.05, .64)], wn, at(s_ * .78, -.38, 0), sides=16), slab((.12, .14, .06), wn, at(s_ * .78, -.38, .075), cuts=(0, 0, 0), edge=.016), slab((.07, .4, .44), wn, at(s_ * .79, .12, 1.02), seed=55, cuts=(0, 1, 1), edge=.014)]
P += [slab((1.5, .42, .06), wn, at(0, -.2, .65), seed=56, cuts=(3, 1, 0), edge=.012, grain='x'), slab((1.5, .05, .05), wn, at(0, -.4, .69), seed=57, cuts=(3, 0, 0), edge=.016, grain='x'), slab((1.5, .03, .014), flat('felt', '#7a2f2a', .9).m, at(0, -.075, .735), cuts=(0, 0, 0), edge=0)]
nk = 36; w = 1.46 / nk
for i in range(nk):
    P.append(slab((w - .0015, .27, .022), iv, at(-.73 + w * (i + .5), -.225, .722 - (.006 if i in (12, 16, 19) else 0)), cuts=(0, 0, 0), edge=.0025, seed=i, segs=1))
    if i % 7 not in (2, 6) and i < nk - 1: P.append(slab((w * .56, .17, .022), eb, at(-.73 + w * (i + 1), -.175, .742), cuts=(0, 0, 0), edge=.004, seed=i, segs=1))
for x, wd_ in ((-.5, .4), (0, .5), (.5, .4)): P += [slab((wd_, .018, .3), ho, at(x, -.068, 1.02), seed=58, cuts=(1, 0, 1), edge=.01, rough=.002), slab((wd_ - .07, .016, .23), wn, at(x, -.076, 1.02), seed=59, cuts=(1, 0, 1), edge=.01, rough=.002)]
P += [slab((1.4, .02, .4), ho, at(0, -.07, .36), seed=60, cuts=(3, 0, 1), edge=.012, rough=.002), slab((1.28, .02, .29), wn, at(0, -.08, .36), seed=61, cuts=(3, 0, 1), edge=.012, rough=.002)]
P += [slab((.62, .02, .03), br, at(0, -.17, .885), cuts=(0, 0, 0), edge=.006, grain='x'), slab((.6, .012, .26), wn, at(0, -.12, 1.0, rx=-16), cuts=(1, 0, 0), edge=.006)]
mus = Paint('music'); g = mus.n('NewGeometry'); s = mus.n('SeparateXYZ'); mus.put(s.inputs[0], g.outputs['Position']); zz = mus.math('MULTIPLY', s.outputs['Z'], 24); ln = mus.math('MULTIPLY', mus.math('GREATER_THAN', mus.math('SINE', mus.math('MULTIPLY', zz, 25)), .8), mus.math('LESS_THAN', mus.math('FRACT', zz), .62)); v = mus.n('TexVoronoi'); mus.put(v.inputs['Vector'], mus.pos()); v.inputs['Scale'].default_value = 40; nt = mus.math('MULTIPLY', mus.math('SUBTRACT', 1.0, mus.ramp(v.outputs['Distance'], .2, .25)), mus.math('LESS_THAN', mus.math('FRACT', zz), .62)); mus.col = mus.mix(mus.math('MAXIMUM', mus.math('MULTIPLY', ln, .55), nt), lin('#e6dabd'), lin('#3a3028')); mus.rough = .95
P += [sheet(lambda u, v, k=k: (k * u * .2, -.15 - .012 * math.sin(u * 3.1) + v * .075, .9 + v * .27), mus.m, seed=62, nu=6, nv=4, thick=.003) for k in (-1, 1)]
G = []
for s_ in (-1, 1): P += [lathe([(.04, 0), (.035, .012), (.01, .02)], br, at(s_ * .5, -.09, 1.1, rx=90), sides=14), tube([(s_ * .5, -.1, 1.1), (s_ * .5, -.19, 1.07), (s_ * .55, -.26, 1.1), (s_ * .55, -.26, 1.14)], .009, br, sides=7), lathe([(.012, 1.13), (.04, 1.14), (.044, 1.155), (.018, 1.155)], br, at(s_ * .55, -.26, 0), sides=14)] + candle(at(s_ * .55, -.26, 1.15), pal.wax, .13, .018, s_ + 2); G.append((flamelet(at(s_ * .55, -.26, 1.29), 1.25), '#ff9a3c', '#fff0b8'))
P += [lathe([(.05, 1.295), (.07, 1.31), (.085, 1.38), (.05, 1.45), (.045, 1.47), (.06, 1.49)], pal.teal, at(.55, .14, 0), sides=18), slab((.22, .16, .03), leather('songs', '#7a3028').m, at(-.5, .12, 1.31, rz=14), cuts=(0, 0, 0), edge=.005), slab((.2, .15, .025), leather('songs2', '#34507a').m, at(-.49, .12, 1.34, rz=-8), cuts=(0, 0, 0), edge=.005)] + [tube([(.55, .14, 1.45), (.55 + .06 * math.cos(k * 2.3), .14 + .05 * math.sin(k * 2.3), 1.62 + .03 * k)], .004, pal.rope, sides=4) for k in range(5)] + [ball((.022, .022, .014), cor[k % 3], at(.55 + .06 * math.cos(k * 2.3), .14 + .05 * math.sin(k * 2.3), 1.63 + .03 * k), seg=9) for k in range(5)]
P += [lathe([(.02, .05), (.03, .07), (.02, .12)], br, at(x, -.12, 0), sides=10) for x in ()] + [slab((.05, .16, .014), br, at(x, -.2, .08), cuts=(0, 1, 0), edge=.006) for x in (-.08, .08)]
P += [cushion((.56, .34, .1), leather('pseat', '#7a3028').m, at(0, -.78, .5), 63, puff=.3, n=8, r=.45, wrinkle=.003), slab((.54, .32, .06), wn, at(0, -.78, .43), seed=64, cuts=(1, 1, 0), edge=.012)] + [leg(x, -.78 + y, .42, wn, r=.026) for x in (-.23, .23) for y in (-.12, .12)]
made.append(('decor_piano', join(P), dict(glow=glows(G)), dict(size=2)))
family(made, 'shop_big', 2048, aodist=.2, lods=(.4, .12), weight=None)
