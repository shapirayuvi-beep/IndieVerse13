"""The title screen's picture: the starkeeper's table. A walnut desk, a big round brass window (left empty, the game shows space through it), a small cabinet
whose six drawers are the menu, and a brass orrery that carries one handmade thing for every drawer.

Rendered to pictures with an alpha channel in art/_out/title; game/tools/make_title_table.py packs them for the game.
The camera stands level and the picture is shifted instead of tilted, so what faces us stays straight and a place in the world is simply
    px = 1250 + F*x/(y+2.1),  py = 170 + F*(1.62-z)/(y+2.1)        (dots of a 1920x1080 picture, F = 1483)
PART=room|arms|things|bits renders only that; ONLY=ship,chart... only those things."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); OUT = os.path.join(ROOT, 'art', '_out', 'title'); os.makedirs(OUT, exist_ok=True)
F, PX, PY, CY, EYE = 1483.0, 1250.0, 170.0, -2.1, 1.62; TOP = .72; K = .5 if FAST else 1.0
PART = os.environ.get('PART', 'room,arms,things,bits').split(','); ONLY = [q for q in os.environ.get('ONLY', '').split(',') if q]
sc = bpy.context.scene; tau = math.tau


def px(x, y, z): d = y - CY; return PX + F * x / d, PY + F * (EYE - z) / d
def wx(p, y): return (p - PX) / F * (y - CY)
def wz(p, y): return EYE - (p - PY) / F * (y - CY)


# ---------------------------------------------------------------- materials that answer to light
def lit(p, coat=0.0, spec=.5):
    b = p.n('BsdfPrincipled'); p.put(b.inputs['Base Color'], p.col); p.put(b.inputs['Roughness'], p.rough); p.put(b.inputs['Metallic'], p.metal); b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .25
    if p.height is not None:
        q = p.n('Bump'); p.put(q.inputs['Height'], p.height); q.inputs['Distance'].default_value = p.depth; p.t.links.new(q.outputs[0], b.inputs['Normal'])
    p.t.links.new(b.outputs[0], p.out.inputs[0]); return p.m


def brass(name, col='#c08a3e', dark='#5a3b18', light='#f3cf86', rough=.3, dirt=.75):
    p = Paint(name); big = p.noise(7, detail=5); fine = p.noise(90, (1, 1, .08), 3); c = p.mix(p.ramp(big, .3, .7), p.scale(lin(col), .8), lin(col))
    c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(1, .02), .15, .75), dirt), c, lin(dark)); c = p.mix(p.math('MULTIPLY', p.edges(.003), .7), c, lin(light))
    p.col, p.metal, p.height, p.depth = c, 1.0, p.math('ADD', p.math('MULTIPLY', big, .6), p.math('MULTIPLY', fine, .3)), .0006; p.rough = p.math('MULTIPLY_ADD', p.math('ADD', big, fine), .22, rough - .12); return lit(p)


def glow(name, col, power, core=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = power; w = t.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .35; q = t.nodes.new('ShaderNodeMixRGB'); q.inputs[1].default_value = lin(core or col); q.inputs[2].default_value = lin(col); t.links.new(w.outputs[1], q.inputs[0]); t.links.new(q.outputs[0], e.inputs[0])
    t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return m


def glassy(name, col, rough=.05):
    p = Paint(name); b = p.n('BsdfPrincipled'); b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.4; p.t.links.new(b.outputs[0], p.out.inputs[0]); return p.m


def walnut(name, base='#5a3620', dark='#25130b', light='#8a5a35', fine=2.2, coat=.35, bump=.0012):
    """polished walnut: long grain along the piece, fine pores"""
    p = Paint(name); g = p.noise(5 * fine, (1, 1, .06), 6, warp=1.4); r = p.math('PINGPONG', p.math('MULTIPLY', g, 7.0), 1.0); pore = p.ramp(p.noise(70 * fine, (1, 1, .03), 2), .56, .7); big = p.noise(1.1 * fine, (1, 1, .3), 3)
    c = p.mix(r, lin(dark), lin(base)); c = p.mix(p.math('MULTIPLY', p.ramp(big, .4, .75), .55), c, lin(light)); c = p.scale(c, p.math('MULTIPLY_ADD', p.val('part'), .5, .75)); c = p.mix(p.math('MULTIPLY', pore, .6), c, p.scale(lin(dark), .5))
    c = p.mix(p.math('MULTIPLY', p.edges(.004), .45), c, lin(light)); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(1, .03), .2, .8), .7), c, p.scale(lin(dark), .4))
    p.col, p.height, p.depth, p.rough = c, p.math('SUBTRACT', p.math('MULTIPLY', r, .3), pore), bump, p.math('MULTIPLY_ADD', big, .25, .32); return lit(p, coat)


def coat(name, base, dark, light):
    p = Paint(name); f = p.noise(420, (1, 1, .25), 2, warp=.3); big = p.noise(30, detail=3); c = p.mix(p.ramp(big, .35, .65), lin(base), p.scale(lin(base), .8)); c = p.mix(p.math('MULTIPLY', p.ramp(f, .45, .7), .5), c, lin(light)); c = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(1, .02), .25, .85), .7), c, lin(dark))
    p.col, p.height, p.depth, p.rough = c, f, .0008, .95; return lit(p)


BR = brass('brass'); BD = brass('brass_dark', '#8a5f2b', '#3a2611', '#d9ac62', .4); BP = brass('brass_plate', '#cf9d4e', '#6d481e', '#ffe6a8', .34, .5); CU = brass('copper', '#b0623a', '#4a2213', '#f0a878', .34)
WN = walnut('walnut'); WD = walnut('walnut_dark', '#40261a', '#1a0d08', '#6a4229'); WT = walnut('walnut_top', '#5e3a22', '#2a160c', '#8d5c36', 1.3, .5); WL = walnut('pearwood', '#9a6236', '#5a3218', '#c98d55', 5)
IR = lit(iron('iron', '#2e2c2d', '#7d766f', '#5c3621')); PA = lit(paper('page', '#e6d4ad')); TEAL = lit(leather('tealbook', '#2f6a6a')); RED = lit(leather('redbook', '#8a3b30')); OCH = lit(leather('ochbook', '#a9762f')); BLU = lit(leather('blubook', '#2f4468'))
CAP = walnut('cap', '#7a5230', '#3c2413', '#b98a58', 6, .15); BLACK = lit(flat('shellac', '#141012', .22)); LINEN = lit(cloth('linen', '#c7b48d', '#a58f68', .002)); FELT = lit(flat('felt', '#1d3a3a', .95)); CER = lit(flat('ceramic', '#c9d6cf', .25), .5); INKM = lit(flat('ink', '#2b1a12', .8)); FUR = coat('fur', '#b06f3e', '#6e3c1f', '#e0a96f'); FURL = coat('furlight', '#e2c49a', '#a77f55', '#fbe9c8')
SUNG = glow('sunglass', '#e0651a', 1.5, '#ffc05a'); LAMPG = glow('lampglass', '#ff9c3c', 2.5, '#ffd890')


def loop(pts, rad, mat, M=None, sides=6, seed=0): return tube(list(pts) + [pts[0]], rad, mat, M, seed=seed, sides=sides)
def ringpts(r, n=40, z=0): return [(math.cos(i / n * tau) * r, math.sin(i / n * tau) * r, z) for i in range(n)]
def hoop(r, thick, mat, M=None, sides=64, high=None): h = thick if high is None else high; return lathe([(r - thick, -h), (r + thick, -h), (r + thick * 1.15, 0), (r + thick, h), (r - thick, h), (r - thick * 1.15, 0), (r - thick, -h)], mat, M, sides=sides)
def screw(x, y, z, r, mat=BR, rz=20): return [lathe([(r, 0), (r, r * .4), (r * .7, r * .75), (0.0002, r * .8)], mat, at(x, y, z, rx=90), sides=14), slab((r * 1.5, r * .3, r * .3), IR, at(x, y - r * .8, z, ry=rz), cuts=(0, 0, 0), edge=0, rough=0)]


def gear(r, teeth, mat, M, thick=.006, seed=0, spokes=5, turn=0.0):
    bm = bmesh.new(); O = []
    for i in range(teeth * 4): a = (i + .5) / (teeth * 4) * tau + turn; q = r * (1.0 if i % 4 in (0, 1) else .84); O.append((math.cos(a) * q, math.sin(a) * q))
    lo = [bm.verts.new((x, y, -thick)) for x, y in O]; hi = [bm.verts.new((x, y, thick)) for x, y in O]; li = [bm.verts.new((x * 0 + math.cos(math.atan2(y, x)) * r * .66, math.sin(math.atan2(y, x)) * r * .66, -thick)) for x, y in O]; ui = [bm.verts.new((v.co.x, v.co.y, thick)) for v in li]; n = len(O)
    for i in range(n):
        j = (i + 1) % n
        for q in ((lo[i], lo[j], hi[j], hi[i]), (hi[i], hi[j], ui[j], ui[i]), (ui[i], ui[j], li[j], li[i]), (li[i], li[j], lo[j], lo[i])): bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P = [finish(bm, mat, M, seed, smooth=False), lathe([(r * .2, -thick * 1.4), (r * .2, thick * 1.4), (r * .1, thick * 2)], mat, M, sides=16)]
    for k in range(spokes): a = k / spokes * tau + turn; P.append(tube([(math.cos(a) * r * .15, math.sin(a) * r * .15, 0), (math.cos(a) * r * .7, math.sin(a) * r * .7, 0)], thick * .8, mat, M, sides=6))
    return P


# ---------------------------------------------------------------- the room
def room():
    P = []; W = 1.5
    for i in range(34): x = -4.2 + i * .235; P.append(slab((.228, .04, 2.2), WD, at(x, W + .03, 1.5), seed=100 + i, cuts=(0, 0, 2), edge=.008, rough=.001, bend=.002))     # boards of the wall
    P.append(slab((8.2, .05, .07), WN, at(0, W - .02, .98, ry=0), seed=3, cuts=(6, 0, 0), edge=.012, rough=.001, grain='x'))
    # the window: a stepped brass ring with rivets, a wooden ring round it, one thin cross-bar like an instrument
    wxx, wzz = 0.0, wz(352, W); R0 = 330 / F * (W - CY); M = at(wxx, W - .04, wzz, rx=90)
    P.append(lathe([(R0, 0), (R0, .05), (R0 + .012, .062), (R0 + .03, .062), (R0 + .036, .045), (R0 + .062, .045), (R0 + .068, .056), (R0 + .09, .056), (R0 + .10, .03), (R0 + .10, 0), (R0, 0)], BR, M, sides=160))
    P.append(lathe([(R0 + .10, -.02), (R0 + .10, .03), (R0 + .16, .035), (R0 + .19, .012), (R0 + .19, -.02), (R0 + .10, -.02)], WN, M, sides=120))
    for k in range(36): a = (k + .5) / 36 * tau; P.append(ball((.0085, .0085, .006), BR, M @ at(math.cos(a) * (R0 + .049), math.sin(a) * (R0 + .049), .046), seg=10))
    for k in range(72):
        a = k / 72 * tau; L = .014 if k % 6 else .026; P.append(slab((.0022 if k % 6 else .004, L, .002), INKM, M @ at(math.cos(a) * (R0 + .079), math.sin(a) * (R0 + .079), .057, rz=math.degrees(a) - 90), cuts=(0, 0, 0), edge=0, rough=0))
    hole = bpy.data.materials.new('hole'); hole.use_nodes = True; t = hole.node_tree; t.nodes.clear(); t.links.new(t.nodes.new('ShaderNodeHoldout').outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    d = lathe([(R0 + .002, 0), (R0 + .002, .002)], hole, at(wxx, W - .045, wzz, rx=90), sides=160); d.visible_diffuse = d.visible_glossy = d.visible_shadow = False; P.append(d)
    # a shelf at the right with books, a globe and rolled charts
    y = 1.28; sx = wx(1760, y); 
    for pz in (352, 118):
        z = wz(pz, y); P.append(slab((1.5, .3, .032), WN, at(sx + .55, y, z), seed=int(pz), cuts=(4, 0, 0), edge=.006, rough=.001, grain='x'))
        for q in (-.12, .62): P.append(tube([(sx + q, y - .1, z - .02), (sx + q, y + .06, z - .06), (sx + q, y + .17, z - .19)], .011, BD, sides=8))
        x = sx - .15; Rr = random.Random(int(pz)); k = 0
        while x < sx + 1.2:
            w = Rr.uniform(.028, .06); h = Rr.uniform(.2, .29); m = Rr.choice([TEAL, RED, OCH, BLU, RED, BLU]); lean = 9 if k in (4, 9) else 0; k += 1
            if Rr.random() < .16: x += .05; continue
            P.append(slab((w, .19, h), m, at(x + w / 2, y - .03, z + .017 + h / 2, ry=lean), seed=k + int(pz), cuts=(0, 0, 2), edge=.006, rough=.0008)); 
            for q in (.2, .8): P.append(slab((w * 1.02, .004, .005), BP, at(x + w / 2, y - .125, z + .017 + h * q, ry=lean), cuts=(0, 0, 0), edge=0, rough=0))
            x += w + .004 + .03 * bool(lean)
    # the desk: three broad planks, a brass edge we do not see, a felt mat
    for i, (a, b) in enumerate(((-1.5, -.72), (-.72, .02), (.02, .76))): P.append(slab((6.0, b - a - .004, .06), WT, at(0, (a + b) / 2, TOP - .03), seed=20 + i, cuts=(8, 1, 0), edge=.006, rough=.0008, grain='x'))
    P.append(slab((6.0, .02, .09), WD, at(0, .775, TOP - .02), seed=24, cuts=(8, 0, 0), edge=.006, grain='x')); P.append(tube([(-3, .757, TOP + .004), (3, .757, TOP + .004)], .005, BR, sides=8))
    # the star chart under the orrery, with ink rings, dots and a ring of old tea
    P.append(slab((1.34, .96, .002), PA, at(.05, -.06, TOP + .003, rz=-4), seed=31, cuts=(8, 8, 0), edge=0, rough=.0006, grain='x')); Rr = random.Random(4); T = at(.05, -.06, TOP + .0052, rz=-4)
    for r in (.24, .31, .39, .455): P.append(hoop(r, .0011, INKM, T, 90, .0004))
    for i in range(70): P.append(ball((.0022 + .003 * Rr.random() ** 3,) * 2 + (.0006,), INKM, T @ at(Rr.uniform(-.64, .64), Rr.uniform(-.45, .45), 0), seg=8))
    for i in range(12):
        a = [(Rr.uniform(-.62, .62), Rr.uniform(-.45, .45), 0)]
        for q in range(3): a.append((a[-1][0] + Rr.uniform(-.09, .09), a[-1][1] + Rr.uniform(-.07, .07), 0))
        P.append(tube(a, .0007, INKM, T, sides=4))
    stain = lit(flat('tea', '#a67a48', .9)); P.append(hoop(.042, .0022, stain, T @ at(.55, -.36, 0), 50, .0004)); P.append(hoop(.041, .001, stain, T @ at(.575, -.345, 0), 50, .0004))
    # the orrery's foot: turned wood, a brass plate, a column with gears at its waist
    P += [lathe([(.17, 0), (.175, .008), (.17, .02), (.13, .03), (.12, .04), (.06, .048), (.045, .06), (.04, .06)], WN, at(0, 0, TOP + .004), sides=64), lathe([(.1, .04), (.105, .046), (.1, .052), (.05, .054)], BR, at(0, 0, TOP + .004), sides=64),
          lathe([(.04, .05), (.03, .065), (.018, .08), (.016, .13), (.026, .14), (.026, .15), (.015, .16), (.015, .2), (.03, .215), (.03, .225), (.012, .235), (.012, .25)], BR, at(0, 0, TOP + .004), sides=32)]
    P += gear(.062, 26, BD, at(0, 0, TOP + .1), .004, turn=.05) + gear(.034, 14, CU, at(.088, -.02, TOP + .1), .004) + [tube([(.088, -.02, TOP + .04), (.088, -.02, TOP + .125)], .005, BR, sides=10)]
    P += cabinet() + lamp() + small()
    return P


CYL = -.2                                                                                  # how far the cabinet's face is
DR = dict(x0=118, x1=652, y0=306, dy=86)                                                    # drawers in dots: left, right, middle of the first, step
def cabinet():
    P = []; y = CYL; s = F / (y - CY); x0, x1 = wx(96, y), wx(674, y); top, bot = wz(252, y), TOP; xm = (x0 + x1) / 2; w = x1 - x0; dep = .3
    for q in (x0 + .012, x1 - .012): P.append(slab((.024, dep, top - bot), WN, at(q, y + dep / 2, (top + bot) / 2), seed=int(q * 90) + 5, cuts=(0, 0, 4), edge=.004, rough=.0006))
    P += [slab((w + .05, dep + .05, .022), WN, at(xm, y + dep / 2, top + .008), seed=8, cuts=(4, 0, 0), edge=.007, rough=.0006, grain='x'), slab((w + .022, dep + .03, .014), WD, at(xm, y + dep / 2, top - .009), seed=9, cuts=(4, 0, 0), edge=.005, grain='x'),
          slab((w + .04, dep + .04, .04), WN, at(xm, y + dep / 2, bot + .02), seed=10, cuts=(4, 0, 0), edge=.008, grain='x'), slab((w, .02, top - bot), WD, at(xm, y + .09, (top + bot) / 2), seed=11)]
    for i in range(7): P.append(slab((w - .04, .1, .010), WN, at(xm, y + .052, wz(DR['y0'] + (i - .5) * DR['dy'], y)), seed=40 + i, cuts=(3, 0, 0), edge=.002, rough=.0004, grain='x'))
    for i in range(6): P += drawer(i, 0.0)
    zb = wz(812, y); P.append(slab((w - .05, .02, 58 / s), WN, at(xm, y + .012, zb), seed=66, cuts=(4, 0, 0), edge=.003, rough=.0004, grain='x'))           # the board under the drawers and its engraving
    P.append(slab((.45, .003, .026), BP, at(xm, y - .001, zb), cuts=(0, 0, 0), edge=.001, rough=0, grain='x')); P.append(words('EVERY WORLD BEGINS SOMEWHERE', .0165, INKM, at(xm, y - .003, zb - .001), depth=.0004))
    return P


def drawer(i, out):
    y = CYL - out; s = F / (CYL - CY); zc = wz(DR['y0'] + i * DR['dy'], CYL); x0, x1 = wx(DR['x0'], CYL), wx(DR['x1'], CYL); xm = (x0 + x1) / 2; w = x1 - x0; h = (DR['dy'] - 11) / s; P = []
    P.append(slab((w, .02, h), WL if False else WN, at(xm, y + .012, zc), seed=60 + i, cuts=(4, 0, 0), edge=.004, rough=.0004, grain='x'))
    if out: P.append(slab((w - .02, out + .02, h - .014), WD, at(xm, y + .02 + out / 2, zc), seed=70, cuts=(2, 0, 0), edge=.002, grain='x'))
    pw, ph = 420 / s, 54 / s; xp = xm - 28 / s
    P.append(slab((pw, .004, ph), BP, at(xp, y - .001, zc), seed=80 + i, cuts=(0, 0, 0), edge=.0035, rough=0, segs=3, grain='x'))
    a, b = pw / 2 - .009, ph / 2 - .008; P.append(tube([(xp + q * a, y - .0032, zc + r * b) for q, r in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .0011, BD, sides=6))
    for q in (-1, 1): P += screw(xp + q * (pw / 2 - .0175), y - .003, zc, .0055, BR, 20 + i * 37 * q)
    xk = x1 - 32 / s; P.append(lathe([(.017, 0), (.017, .003), (.007, .006), (.006, .014), (.014, .021), (.017, .028), (.012, .035), (.0005, .037)], BR, at(xk, y, zc, rx=90), sides=28)); return P


LX, LY = wx(1735, .22), .22
def lamp():
    B = at(LX, LY, TOP); P = [lathe([(.1, 0), (.104, .008), (.095, .018), (.04, .03), (.02, .05), (.013, .08), (.012, .2), (.02, .21), (.02, .22), (.011, .23), (.011, .34), (.022, .35), (.026, .37), (.02, .385)], BR, B, sides=48)]
    P.append(lathe([(.034, .53), (.055, .525), (.1, .49), (.135, .44), (.15, .4), (.147, .4), (.13, .438), (.097, .486), (.053, .52), (.034, .525), (.034, .53)], lit_shade(), B, sides=48)); P.append(hoop(.1495, .004, BR, B @ at(0, 0, .4), 64)); P.append(lathe([(.036, .525), (.036, .54), (.014, .55), (.008, .57), (.012, .58), (.001, .592)], BR, B, sides=24))
    b = ball((.03, .03, .042), LAMPG, B @ at(0, 0, .43), seg=20); P.append(b)
    for k in range(3): a = k * tau / 3; P.append(tube([(0, 0, .37), (math.cos(a) * .147, math.sin(a) * .147, .402)], .0028, BR, B, sides=6))
    return P


def lit_shade():
    """parchment shade: light comes through it"""
    p = Paint('shade'); d = p.n('BsdfDiffuse'); d.inputs[0].default_value = lin('#d9a45c'); t = p.n('BsdfTranslucent'); p.put(t.inputs[0], p.mix(p.ramp(p.noise(6, detail=4), .3, .7), lin('#c9823c'), lin('#efb765'))); m = p.n('MixShader'); m.inputs[0].default_value = .6; p.t.links.new(d.outputs[0], m.inputs[1]); p.t.links.new(t.outputs[0], m.inputs[2]); p.t.links.new(m.outputs[0], p.out.inputs[0]); return p.m


def small():
    P = []; y = -.52; x = wx(1790, y); B = at(x, y, TOP)                                   # tea
    P += [lathe([(.03, 0), (.04, .004), (.044, .03), (.045, .085), (.048, .09), (.043, .09), (.04, .083), (.038, .012), (.0005, .01)], CER, B, sides=48), tube([(.044, 0, .07), (.068, 0, .072), (.078, 0, .05), (.066, 0, .026), (.043, 0, .022)], [.006] * 5, CER, B @ at(rz=-30), sides=10), lathe([(.0405, .074), (.0005, .0745)], lit(flat('teawater', '#6b3513', .08), .6), B, sides=40), lathe([(.02, 0), (.055, .002), (.068, .009), (.066, .011), (.05, .005), (.001, .005)], CER, B @ at(0, 0, -.001), sides=48)]
    y = .5; x = wx(860, y); P.append(lathe([(.05, 0), (.062, .02), (.07, .1), (.06, .16), (.066, .175), (.06, .175), (.054, .16), (.062, .1), (.052, .02), (.001, .012)], lit(flat('jar', '#355f62', .35), .4), at(x, y, TOP), sides=40))    # charts in a jar
    for k, (ax, ay, L) in enumerate(((8, -6, .4), (-10, 4, .34), (2, 10, .45), (14, 6, .3))): P.append(lathe([(.006, 0), (.017, 0), (.017, L), (.013, L), (.013, L - .02), (.006, L - .03)], PA, at(x + ay * .0012, y + ax * .001, TOP + .02, rx=ax, ry=ay), seed=k, sides=24))
    x, y = wx(1010, -.62), -.62                                                              # a pencil, dividers, two brass weights on the chart
    P.append(tube([(x - .09, y, TOP + .0065), (x + .07, y + .035, TOP + .0065)], .0045, lit(flat('pencil', '#2f6a6a', .4)), sides=6)); P.append(tube([(x + .07, y + .035, TOP + .0065), (x + .083, y + .0378, TOP + .0065)], [.0045, .0006], WL, sides=6))
    for a, b in ((-.56, -.4), (.63, .3), (-.52, .38)): P.append(lathe([(.02, 0), (.022, .004), (.022, .016), (.018, .02), (.006, .022), (.006, .03), (.01, .036), (.001, .042)], BR, at(a, b, TOP + .004), sides=28))
    return P


# ---------------------------------------------------------------- the arms of the orrery: six the same, so a sixth of a turn is a whole loop
AR, AZ = .5, TOP + .262
def tray(a): return (math.cos(a) * AR, math.sin(a) * AR)
def arms(turn):
    P = [lathe([(.034, -.012), (.04, -.008), (.04, .008), (.034, .012), (.02, .014)], BR, at(0, 0, AZ - .01), sides=40), hoop(.3, .0022, BR, at(0, 0, AZ - .014), 96, .005)]; P += gear(.075, 30, BD, at(0, 0, AZ - .022), .003, turn=turn, spokes=6)
    for k in range(6):
        a = turn + k * tau / 6; c, s = math.cos(a), math.sin(a); n = (-s, c)
        P.append(tube([(c * .03, s * .03, AZ - .01), (c * .12, s * .12, AZ - .004), (c * .3, s * .3, AZ - .014), (c * (AR - .03), s * (AR - .03), AZ - .03)], [.0075, .006, .0052, .005], BR, sides=10)); P.append(ball((.0105,) * 3, BR, at(c * .3, s * .3, AZ - .014), seg=14))
        P.append(tube([(c * .13 + n[0] * .0, s * .13, AZ + .006), (c * .2 + n[0] * .03, s * .2 + n[1] * .03, AZ + .004), (c * .29, s * .29, AZ - .008)], .0024, CU, sides=6))
        M = at(c * AR, s * AR, AZ - .03); P.append(lathe([(.004, -.03), (.012, -.026), (.007, -.018), (.012, -.008), (.03, -.004), (.082, .004), (.092, .012), (.0935, .02), (.0885, .02), (.086, .013), (.08, .009), (.0005, .007)], BR, M, sides=56)); P.append(lathe([(.079, .0095), (.0005, .0098)], FELT, M, sides=48))
    return P
def sunball():
    M = at(0, 0, AZ); return [tube([(0, 0, 0), (0, 0, .1)], .007, BR, sides=12), lathe([(.02, .09), (.034, .1), (.03, .112), (.02, .114)], BR, M, sides=28), ball((.062,) * 3, SUNG, M @ at(0, 0, .17), seg=32)] + [hoop(.078, .0024, BR, M @ at(0, 0, .17, rx=90, rz=0), 64, .004), hoop(.086, .002, CU, M @ at(0, 0, .17, rx=18, ry=14), 64, .003), lathe([(.006, .245), (.009, .252), (.001, .268)], BR, M, sides=14)]


# ---------------------------------------------------------------- the six things. f runs 0..7: asleep .. fully awake (or once round, for what turns)
N = 8
def ship(f):
    u = f / (N - 1); M = at(0, 0, .055, rz=-28 + 36 * u); P = [lathe([(.012, 0), (.03, .006), (.056, .03), (.068, .064), (.068, .1), (.058, .128), (.05, .132)], WL, M, sides=40, seed=1), lathe([(.074, .108), (.077, .116), (.07, .138), (.05, .16), (.024, .172), (.008, .176), (.0005, .177)], WN, M, sides=40, seed=2), tube([(0, 0, .172), (.002, 0, .19), (.01, 0, .204)], [.006, .005, .004], WN, M, sides=8), hoop(.0755, .003, BR, M @ at(0, 0, .11), 48)]
    for i, (r, z, n, t) in enumerate(((.0735, .121, 22, 78), (.070, .134, 21, 62), (.0615, .147, 18, 48), (.048, .1585, 15, 36), (.032, .167, 10, 22), (.017, .1725, 6, 12))):          # the cup: rows of scales that overlap
        for k in range(n): a = (k + i % 2 * .5) / n * tau; P.append(ball((.0118, .0045, .0115), CAP, M @ at(math.cos(a) * r, math.sin(a) * r, z, rz=math.degrees(a) + 90) @ at(rx=90 - t - 12), seg=10, seed=k + n))
    P += [hoop(.024, .0045, BR, M @ at(0, -.067, .078, rx=84), 36), ball((.022, .022, .006), glow(f'port{f}', '#f08a2c', .35 + 1.5 * u, '#ffc868'), M @ at(0, -.0645, .078, rx=84), seg=20)]
    for k in range(3): a = k * tau / 3 + .5; P += [tube([(math.cos(a) * .045, math.sin(a) * .045, .03), (math.cos(a) * .078, math.sin(a) * .078, .0), (math.cos(a) * .08, math.sin(a) * .08, -.045)], [.006, .005, .004], BR, M, sides=8), ball((.0095, .0095, .005), BR, M @ at(math.cos(a) * .08, math.sin(a) * .08, -.046), seg=12)]
    P.append(lathe([(.014, .004), (.022, -.016), (.02, -.016), (.012, 0)], CU, M, sides=24))
    if f: P.append(lathe([(.015, -.012), (.018 + .004 * u, -.02), (.012, -.02 - .02 * u), (.0005, -.024 - .032 * u)], glow(f'jet{f}', '#2fa8b0', .8 + 1.6 * u, '#a8f0e0'), M, sides=20))
    return P


def chart(f):
    """a chart on two rollers in a small stand: it draws itself open"""
    u = f / (N - 1); u = u * u * (3 - 2 * u); P = []; hw = .098; z1 = .205; z0 = z1 - .06 - .1 * u
    for s in (-1, 1): P += [tube([(s * hw, .012, .004), (s * hw, .012, z1 + .012)], .0045, WN, sides=10), ball((.008,) * 3, BR, at(s * hw, .012, z1 + .018), seg=14), slab((.02, .07, .008), WN, at(s * hw, .005, .005), seed=3)]
    P.append(tube([(-hw, .012, .012), (hw, .012, .012)], .003, BR, sides=8)); P.append(tube([(-hw + .004, 0, z1), (hw - .004, 0, z1)], .011 - .004 * u, PA, sides=20)); P.append(tube([(-hw - .008, 0, z1), (hw + .008, 0, z1)], .004, BR, sides=12))
    r = .013 - .006 * u; P.append(tube([(-hw + .012, -.004, z0), (hw - .012, -.004, z0)], r, PA, sides=20)); P.append(tube([(-hw + .002, -.004, z0), (hw - .002, -.004, z0)], .004, WN, sides=12))
    for s in (-1, 1): P.append(ball((.006,) * 3, BR, at(s * (hw - .001), -.004, z0), seg=12))
    h = z1 - z0; P.append(slab((2 * hw - .026, .0012, h), PA, at(0, -.0105, (z1 + z0) / 2), seed=5, cuts=(4, 0, 4), edge=0, rough=.0004))
    zc = z1 - .082; y = -.0125; teal = lit(flat(f'teal{f}', '#2f7a78', .8)); gold = lit(flat(f'gold{f}', '#c8822c', .7)); red = lit(flat(f'red{f}', '#a5452f', .7))
    def on(x, z): return z > z0 + r and z < z1 - .012
    for rr in (.018, .034, .05, .064):
        pts = [(math.cos(i / 48 * tau) * rr * 1.15, y, zc + math.sin(i / 48 * tau) * rr * .92) for i in range(49)]; run = []
        for q in pts + [(9, 9, -9)]:
            if on(q[0], q[2]): run.append(q)
            else:
                if len(run) > 1: P.append(tube(run, .0009, INKM, sides=5))
                run = []
    for x, z, s, m in ((0, 0, .0085, gold), (.0205, .002, .004, teal), (-.03, .02, .0055, red), (.045, .026, .0065, teal), (-.05, -.018, .005, gold), (.02, -.055, .0065, red), (-.03, .052, .0045, teal)):
        if on(x, zc + z - s): P.append(ball((s, .0012, s), m, at(x, y - .0004, zc + z), seg=16))
    return P


def gears(f):
    """a box of dials, lid up: three wheels and a pointer. One tooth further in every eighth picture"""
    P = []; w, d, h = .175, .1, .07; z = .004; t = f / N
    P += [slab((w, .008, h), WN, at(0, -d / 2, z + h / 2), seed=1, grain='x', edge=.002, rough=.0003), slab((w, .008, h), WN, at(0, d / 2, z + h / 2), seed=2, grain='x', edge=.002, rough=.0003), slab((.008, d, h), WN, at(-w / 2 + .004, 0, z + h / 2), seed=3, grain='y', edge=.002, rough=.0003), slab((.008, d, h), WN, at(w / 2 - .004, 0, z + h / 2), seed=4, grain='y', edge=.002, rough=.0003), slab((w, d, .006), WD, at(0, 0, z), seed=5, grain='x')]
    P.append(slab((w, .008, .118), WN, at(0, d / 2 + .022, z + h + .05, rx=-14), seed=6, grain='x', edge=.002, rough=.0003)); P.append(slab((w - .02, .002, .1), FELT, at(0, d / 2 + .0165, z + h + .051, rx=-14), cuts=(0, 0, 0)))
    P.append(slab((w - .014, d - .014, .003), BD, at(0, 0, z + h - .016), cuts=(0, 0, 0), rough=0, edge=.001))
    B = at(0, d / 2 + .0125, z + h + .052, rx=76)
    P += gear(.04, 20, BR, B @ at(-.032, .002, .003), .003, turn=t * tau / 20 * 2) + gear(.026, 13, CU, B @ at(.0325, .018, .003), .003, turn=-t * tau / 13 * 2 + .12, spokes=4) + gear(.018, 9, BP, B @ at(.034, -.026, .003), .003, turn=t * tau / 9 * 2, spokes=3)
    F0 = at(0, -d / 2 - .0045, z + h / 2, rx=90)
    for k, x in enumerate((-.052, 0, .052)):
        P += [lathe([(.0005, 0), (.021, 0), (.022, .003), (.019, .004), (.0005, .0035)], PA if k == 1 else BP, F0 @ at(x, 0, 0), sides=36), hoop(.0215, .0022, BR, F0 @ at(x, 0, .003), 40)]; a = (.6, -.9, 2.2)[k] + math.sin((t + k * .21) * tau) * .55; P.append(tube([(x - math.cos(a) * .005, -math.sin(a) * .005, .006), (x + math.cos(a) * .015, math.sin(a) * .015, .006)], .0014, INKM if k == 1 else IR, F0, sides=6)); P.append(ball((.003,) * 3, BR, F0 @ at(x, 0, .006), seg=10))
    for x in (-.05, -.02, .02, .05): P += [tube([(x, -.018, z + h - .015), (x, -.02 + .012 * math.sin((t + x * 9) * tau), z + h + .012)], .0022, BR, sides=8), ball((.0055,) * 3, RED if x > 0 else TEAL, at(x, -.02 + .012 * math.sin((t + x * 9) * tau), z + h + .014), seg=12)]
    return P


def gramophone(f):
    t = f / N; P = [slab((.15, .13, .044), WN, at(0, 0, .03), seed=1, grain='x', edge=.004, rough=.0004), slab((.164, .144, .01), WD, at(0, 0, .008), seed=2, grain='x', edge=.003), slab((.158, .138, .006), WD, at(0, 0, .054), seed=3, grain='x', edge=.002)]
    P += [slab((.07, .002, .018), BP, at(0, -.066, .031), cuts=(0, 0, 0), rough=0, edge=.001), lathe([(.054, .058), (.056, .06), (.054, .0625), (.0005, .0625)], BR, None, sides=56)]
    D = at(0, 0, .0635, rz=-360 * t); P += [lathe([(.0525, 0), (.053, .001), (.052, .002), (.0005, .002)], BLACK, D, sides=64), lathe([(.018, .002), (.018, .0026), (.0005, .0026)], RED, D, sides=36), slab((.012, .004, .0006), BP, D @ at(.01, 0, .003), cuts=(0, 0, 0), edge=0, rough=0), tube([(0, 0, 0), (0, 0, .007)], .0016, BR, D, sides=8)]
    for r in (.026, .034, .042, .049): P.append(hoop(r, .0004, IR, D @ at(0, 0, .002), 64, .0003))
    for k in range(3): P.append(slab((.02, .0012, .0005), CER, D @ at(math.cos(k * 2.1 + .4) * .036, math.sin(k * 2.1 + .4) * .036, .0022, rz=k * 120 + 23), cuts=(0, 0, 0), edge=0, rough=0))
    sway = math.sin(t * tau) * 1.2; H = at(.05, .05, .056); P += [tube([(0, 0, 0), (0, 0, .05), (-.006, -.004, .078), (-.022, -.012, .092)], [.007, .006, .006, .0065], BR, H, sides=12), tube([(0, 0, .03), (-.02, -.03, .034), (-.034, -.052, .022), (-.036, -.056, .012)], [.004, .0035, .0035, .003], BR, H, sides=8), lathe([(.01, 0), (.01, .008), (.004, .01)], BR, H @ at(-.036, -.056, .006), sides=20)]
    prof = [(.0065, 0), (.009, .025), (.014, .05), (.024, .075), (.042, .098), (.064, .112), (.078, .117)]; J = H @ at(-.02, -.011, .09, rx=58 + sway, rz=-38); bm = bmesh.new(); n = 64; rings = []
    for r, z in prof: rings.append([bm.verts.new((math.cos(k / n * tau) * r * (1 + .05 * (r / .078) ** 2 * abs(math.cos(4 * k / n * tau))), math.sin(k / n * tau) * r * (1 + .05 * (r / .078) ** 2 * abs(math.cos(4 * k / n * tau))), z)) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    P.append(finish(bm, BP, J, 5)); P.append(loop([v for v in [tuple(q.co) for q in []]] or [(math.cos(k / n * tau) * .078 * (1 + .05 * abs(math.cos(4 * k / n * tau))), math.sin(k / n * tau) * .078 * (1 + .05 * abs(math.cos(4 * k / n * tau))), .117) for k in range(n)], .0022, BR, J, sides=8))
    K0 = at(.077, .01, .032, rx=360 * t); P += [tube([(0, 0, 0), (.014, 0, 0), (.014, 0, .024), (.026, 0, .024)], .0026, BR, K0, sides=8), tube([(.026, 0, .024), (.044, 0, .024)], .005, WL, K0, sides=10)]; return P


def book(f):
    """an open notebook on a little stand; a page goes over"""
    u = f / (N - 1); u = u * u * (3 - 2 * u); P = []; M = at(0, .02, .03, rx=-32); w, h = .092, .13
    P += [tube([(-.07, -.035, .005), (-.06, .03, .11)], .005, WN, sides=8), tube([(.07, -.035, .005), (.06, .03, .11)], .005, WN, sides=8), tube([(0, .1, .003), (0, .03, .105)], .005, WN, sides=8), tube([(-.085, -.032, .018), (.085, -.032, .018)], .006, WN, sides=8)]
    B = at(0, -.012, .09, rx=58)
    for s in (-1, 1):
        P.append(slab((w + .006, h + .012, .004), TEAL, B @ at(s * (w / 2 + .003), 0, .0, ry=s * -4), seed=2 + s, grain='x', edge=.0015, rough=.0003))
        for k in range(4): P.append(page(B, s, w - k * .0012, h, .004 + .0022 * k, .009, seed=k + 9 * s))
    a = math.pi * (.06 + .86 * u); P.append(page(B, 0, w - .004, h - .002, .012, .02 + .012 * math.sin(math.pi * u), ang=a)); ink = INKM
    def draw(s):
        L = B @ at(s * w * .53, 0, .0195 if s < 0 else .0195); 
        if s < 0:
            for k in range(8): P.append(slab((.05 - .016 * (k % 3 == 2), .0016, .0004), ink, L @ at(-.004 * (k % 3 == 2), .044 - k * .012, 0), cuts=(0, 0, 0), edge=0, rough=0))
        else:
            P.append(hoop(.02, .0009, ink, L @ at(0, .024, 0), 40, .0003)); P.append(hoop(.032, .0006, ink, L @ at(0, .024, 0), 40, .0003)); P.append(ball((.007, .007, .001), lit(flat(f'dot{f}', '#c8822c', .7)), L @ at(0, .024, 0), seg=14)); P.append(ball((.004, .004, .001), TEAL, L @ at(.02, .024, 0), seg=12))
            for k in range(3): P.append(slab((.048 - .012 * k, .0016, .0004), ink, L @ at(0, -.022 - k * .012, 0), cuts=(0, 0, 0), edge=0, rough=0))
    draw(-1); draw(1) if u > .25 or u < .01 else None
    P.append(tube([(.004, .066, .016), (.006, 0, .021), (.004, -.066, .014), (.008, -.092, .0), (.006, -.108, -.012)], [.0022] * 5, RED, B, sides=6)); return P
def page(B, s, w, h, z, swell, seed=0, ang=None):
    bm = bmesh.new(); n = 12; rows = []
    for i in range(n + 1):
        q = i / n
        if ang is None: x, zz = s * q * w, z + math.sin(min(1, q * 1.25) * math.pi) * swell * .8 * (1 - .4 * q)
        else: b = ang + (q - .5) * -.7 * math.sin(ang); x, zz = math.cos(b) * q * w, z + abs(math.sin(b)) * q * w + math.sin(q * math.pi) * .006
        rows.append([bm.verts.new((x, y, zz)) for y in (-h / 2, 0, h / 2)])
    for a, b in zip(rows, rows[1:]):
        for k in range(2): bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    return finish(bm, PA, B, seed)


def lantern_(f):
    """the lantern is lit; asked to leave, its flame draws down (never quite out)"""
    u = 1 - .86 * f / (N - 1); M = at(0, 0, .004, rz=20); P = [lathe([(.052, 0), (.056, .004), (.054, .014), (.044, .02), (.04, .03), (.034, .032)], BR, M, sides=36), lathe([(.04, .128), (.05, .13), (.052, .135), (.04, .15), (.024, .162), (.014, .166), (.014, .176), (.018, .178), (.01, .186), (.001, .19)], BR, M, sides=36), tube([(math.cos(a) * .022, 0, .2 + math.sin(a) * .024) for a in [k / 16 * tau for k in range(17)]], .0022, IR, M, sides=8)]
    for k in range(4): a = k * tau / 4 + .4; P.append(tube([(math.cos(a) * .042, math.sin(a) * .042, .024), (math.cos(a) * .049, math.sin(a) * .049, .08), (math.cos(a) * .042, math.sin(a) * .042, .134)], .0028, BR, M, sides=8))
    P.append(hoop(.0485, .0018, BR, M @ at(0, 0, .08), 40)); g = lathe([(.035, .03), (.042, .05), (.044, .08), (.041, .108), (.034, .13)], glassy('lglass', '#ffe9c4', .08), M, sides=36); g.visible_shadow = False; P.append(g); P.append(lathe([(.012, .03), (.012, .04), (.004, .044), (.003, .05)], BD, M, sides=16))
    P.append(lathe([(.001, .046), (.008 * (.5 + .5 * u), .054), (.0105 * (.45 + .55 * u), .064), (.006 * u, .064 + .018 * u), (.0005, .064 + .036 * u)], glow(f'flame{f}', '#ff8a28', .7 + 2.6 * u, '#ffd070'), M, sides=20)); return P


SIZE = dict(ship=1.0, chart=.80, gears=.84, gramophone=.86, book=.9, lantern=1.0)                       # so each stands well inside its plate
THINGS = dict(ship=ship, chart=chart, gears=gears, gramophone=gramophone, book=book, lantern=lantern_)


def sleeper():
    """something small and round, asleep with its tail over its nose"""
    P = [ball((.062, .05, .036), FUR, at(0, 0, .034), seg=32, rough=.003), ball((.03, .028, .023), FUR, at(-.05, -.026, .026), seg=24, rough=.002), ball((.016, .012, .01), FURL, at(-.066, -.042, .018), seg=16), ball((.004, .003, .003), INKM, at(-.074, -.053, .02), seg=10)]
    for s, x in ((-1, -.066), (1, -.038)): P.append(ball((.01, .005, .014), FUR, at(x, -.018, .049, ry=s * 18, rx=-10), seg=14)); P.append(ball((.006, .003, .009), FURL, at(x, -.0225, .049, ry=s * 18, rx=-10), seg=10))
    for x, y in ((-.056, -.0525), (-.042, -.0515)): P.append(tube([(x - .004, y, .0305), (x, y - .001, .0285), (x + .004, y, .0305)], .0009, INKM, sides=5))
    a = [i / 14 for i in range(15)]; P.append(tube([(math.cos(-2.3 + 2.9 * q) * (.072 - .004 * q), math.sin(-2.3 + 2.9 * q) * .062, .016 + .004 * math.sin(q * 3)) for q in a][::-1], [.008 + .012 * math.sin(math.pi * (.1 + .8 * q)) for q in a], FUR, sides=16, rough=.002)); P.append(ball((.016, .013, .012), FURL, at(math.cos(-2.3) * .072, math.sin(-2.3) * .062, .018), seg=14)); return P


# ---------------------------------------------------------------- light, camera, pictures
def area(loc, aim, size, power, col, spread=180):
    d = bpy.data.lights.new('a', 'AREA'); d.shape = 'DISK'; d.size = size; d.energy = power; d.color = lin(col)[:3]; d.spread = math.radians(spread); o = bpy.data.objects.new('a', d); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
def point(loc, r, power, col): d = bpy.data.lights.new('p', 'POINT'); d.shadow_soft_size = r; d.energy = power; d.color = lin(col)[:3]; o = bpy.data.objects.new('p', d); bpy.context.collection.objects.link(o); o.location = loc; return o
def lights():
    area((0, 1.35, 1.55), (0, 0, .75), 1.1, 34, '#8fc4e8'); point((LX, LY, TOP + .44), .035, 9, '#ffb765'); point((0, -.02, AZ + .17), .06, 2.2, '#ffb257')
    y = CYL; area((wx(385, y), y - .3, wz(252, y) + .2), (wx(385, y), y + .02, wz(520, y)), .42, 5.5, '#ffc58a'); area((.5, -2.6, 2.5), (0, 0, .9), 1.6, 19, '#e6b98e'); area((-2.2, -1.6, 2.4), (-1, 1.5, 1.6), 1.4, 26, '#8292c0')
    w = sc.world; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = lin('#2a3350'); w.node_tree.nodes['Background'].inputs[1].default_value = .35


def camera():
    c = bpy.data.cameras.new('c'); c.sensor_width = 36; c.sensor_fit = 'HORIZONTAL'; c.lens = F * 36 / 2560; c.shift_x = -(PX - 960) / 2560; c.shift_y = -(540 - PY) / 2560; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = (0, CY, EYE); o.rotation_euler = (math.radians(90), 0, 0); sc.camera = o
    r = sc.render; r.resolution_x, r.resolution_y = 2560, 1080; r.resolution_percentage = int(100 * K); r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXPO', '0.75'))
    cy = sc.cycles; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 6; cy.transparent_max_bounces = 8; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; cy.use_adaptive_sampling = True


BOX = {}
def shoot(name, box=None, samples=64):
    """box in dots of the 1920x1080 picture: x, y, w, h"""
    r = sc.render; sc.cycles.samples = max(12, samples // 4) if FAST else samples; r.use_border = r.use_crop_to_border = box is not None
    if box: x, y, w, h = box; r.border_min_x, r.border_max_x = (x + 320) / 2560, (x + w + 320) / 2560; r.border_min_y, r.border_max_y = 1 - (y + h) / 1080, 1 - y / 1080; BOX[name] = box
    r.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('SHOT', name, flush=True)
def seen(obs, on):
    for o in obs: o.visible_camera = on
def away_(obs):
    for o in obs: bpy.data.objects.remove(o, do_unlink=True)


camera(); lights(); RM = room(); FX, FY = 0.0, -AR; MT = at(FX, FY, AZ - .02)              # where a thing stands when its arm is in front
if 'room' in PART:                                                                          # with the shadows of the orrery at rest
    P = arms(-math.pi / 2) + sunball()
    for k, fn in enumerate(THINGS.values()):
        q = fn(0); x, y = tray(-math.pi / 2 + k * tau / 6); [o.data.transform(at(x, y, AZ - .02)) for o in q]; P += q
    seen(P, False); shoot('room', None, 80); away_(P)
if 'look' in PART:                                                                          # everything at once, to judge the light
    P = arms(-math.pi / 2) + sunball(); s = sleeper(); SM = at(wx(1590, -.3), -.3, TOP, rz=12)
    for o in s: o.data.transform(SM)
    for k, fn in enumerate(THINGS.values()):
        a = -math.pi / 2 + k * tau / 6; q = fn(0 if k else 7); x, y = tray(a)
        for o in q: o.data.transform(at(x, y, AZ - .02))
    shoot('look', None, 96)
if 'view' in PART:                                                                          # the things large, awake, to look at
    seen(RM, False); S0 = sunball(); P0 = arms(-math.pi / 2); seen(S0 + P0, False); r = sc.render; r.resolution_percentage = 200
    for nm, fn in THINGS.items():
        P = fn(5)
        for o in P: o.data.transform(MT)
        shoot('v_' + nm, (1106, 524, 288, 288), 90); away_(P)
    P = sleeper()
    for o in P: o.data.transform(at(wx(1590, -.3), -.3, TOP, rz=12))
    shoot('v_sleeper', (1518, 836, 168, 112), 90); away_(P + S0 + P0); r.resolution_percentage = int(100 * K); seen(RM, True)
if os.environ.get('STAY'): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'table.blend'))
seen(RM, False)
if 'arms' in PART:
    n = 12; S0 = sunball()
    for o in S0: o.visible_camera = False
    for i in range(3 if FAST else n): P = arms(-math.pi / 2 + i / (3 if FAST else n) * tau / 6); shoot(f'arms{i}', (808, 520, 884, 304), 52); away_(P)
    away_(S0)
if 'things' in PART:
    S0 = sunball(); P0 = arms(-math.pi / 2); seen(S0 + P0, False); x, y = px(FX, FY, AZ - .02)
    for nm, fn in THINGS.items():
        if ONLY and nm not in ONLY: continue
        for f in ((0, 4, 7) if FAST else range(N)):
            P = fn(f)
            for o in P: o.data.transform(MT @ Matrix.Scale(SIZE[nm], 4))
            shoot(f'{nm}{f}', (1106, 524, 288, 288), 64); away_(P)
    away_(S0 + P0)
if 'bits' in PART:
    P = arms(-math.pi / 2); seen(P, False); S0 = sunball(); shoot('sun', (1186, 368, 128, 224), 80); away_(S0 + P)
    P = sleeper()
    for o in P: o.data.transform(at(wx(1590, -.3), -.3, TOP, rz=12))
    shoot('sleeper', (1518, 836, 168, 112), 96); away_(P)
    P = drawer(2, .05); shoot('drawer', (80, 428, 620, 104), 96); away_(P)
LF = os.path.join(OUT, 'layout.json'); BOX = {**(json.load(open(LF))['boxes'] if os.path.exists(LF) else {}), **{k: v for k, v in BOX.items() if v}}
json.dump(dict(boxes=BOX, drawers=DR, orrery=dict(F=F, px=PX, py=PY, cy=CY, eye=EYE, r=AR, z=AZ), lamp=px(LX, LY, TOP + .44)), open(LF, 'w'), indent=1); print('DONE', flush=True)
