"""Woven rugs with a real pile and fringe: the big round one by the fire, the star rug under the galaxy table, the ringed-planet rug from the shop, the gallery runner and the door mat."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from inside import *
reset(); made = []
def rug(name, ox, pat, weave=70):
    """pat(p, x, y, r, a) gives the colour from the place on the rug; ox is where family() puts it"""
    p = Paint(name); g = p.n('NewGeometry'); s = p.n('SeparateXYZ'); p.put(s.inputs[0], g.outputs['Position']); x = p.math('SUBTRACT', s.outputs['X'], ox); y = s.outputs['Y']
    wob = p.math('MULTIPLY', p.math('SUBTRACT', p.noise(3.2, detail=3), .5), .06); x = p.math('ADD', x, wob); y = p.math('ADD', y, wob); r = p.math('SQRT', p.math('ADD', p.math('MULTIPLY', x, x), p.math('MULTIPLY', y, y))); a = p.math('ARCTAN2', y, x)
    c = pat(p, x, y, r, a); th = p.noise(weave, (1, .25, 1), 2); th2 = p.noise(weave, (.25, 1, 1), 2); worn = p.ramp(p.noise(.9, detail=4), .35, .75)
    c = p.scale(c, p.math('MULTIPLY_ADD', p.math('ADD', th, th2), .55, .45)); c = p.mix(p.math('MULTIPLY', worn, .28), c, p.scale(lin('#a8987c'), .8)); p.col = p.mix(p.math('MULTIPLY', p.ramp(p.hollow(), .1, .6), .6), c, lin('#2a1c14')); p.height = p.math('ADD', th, th2); p.depth = .007; p.rough = .96; return p.m
def band(p, v, a, b, s=.012): return p.math('MULTIPLY', p.ramp(v, a - s, a + s), p.math('SUBTRACT', 1.0, p.ramp(v, b - s, b + s)))
def rings(p, r, base, bands):
    c = lin(base)
    for a, b, col in bands: c = p.mix(band(p, r, a, b), c, lin(col))
    return c
def petals(p, r, a, n, r0, dr, col, c, sharp=.5, turn=0.0):
    """n pointed leaves round the ring at r0"""
    w = p.math('ABSOLUTE', p.math('SINE', p.math('ADD', p.math('MULTIPLY', a, n / 2), turn))); k = p.math('ADD', r0, p.math('MULTIPLY', p.math('POWER', w, sharp), dr)); return p.mix(p.math('MULTIPLY', p.ramp(r, r0 - .01, r0 + .01), p.math('SUBTRACT', 1.0, p.ramp(p.math('SUBTRACT', r, k), -.012, .012))), c, lin(col))
def lounge(p, x, y, r, a):
    x2 = p.math('MULTIPLY', x, 1 / 1.13); r = p.math('SQRT', p.math('ADD', p.math('MULTIPLY', x2, x2), p.math('MULTIPLY', y, y))); a = p.math('ARCTAN2', y, x2)
    c = rings(p, r, '#7c3630', ((0, .5, '#c9a35c'), (.5, .56, '#3a2a28'), (.56, 1.15, '#8e4238'), (1.15, 1.22, '#d0b98a'), (1.22, 1.9, '#2f5555'), (1.9, 1.98, '#d0b98a'), (2.5, 2.57, '#d0b98a'), (2.57, 2.95, '#3a2a28')))
    c = petals(p, r, a, 8, .1, .36, '#8e4238', c); c = petals(p, r, a, 12, .6, .46, '#d0b98a', c); c = petals(p, r, a, 12, .62, .3, '#8e4238', c, 1.0); c = petals(p, r, a, 20, 1.27, .5, '#c08a48', c, .7); c = petals(p, r, a, 20, 1.29, .32, '#2f5555', c, .8); return petals(p, r, a, 36, 2.02, .4, '#c9a35c', c, 1.2)
def star(p, x, y, r, a):
    c = rings(p, r, '#27324f', ((1.5, 1.56, '#b99550'), (2.18, 2.24, '#b99550'), (2.24, 2.44, '#3b4a6e'), (2.44, 2.5, '#b99550'))); c = petals(p, r, a, 8, .3, 1.05, '#b99550', c, 5.0); c = petals(p, r, a, 8, .3, .8, '#d9c79c', c, 6.0, math.pi / 2)
    v = p.n('TexVoronoi'); p.put(v.inputs['Vector'], p.pos()); v.inputs['Scale'].default_value = 3.2; return p.mix(p.math('MULTIPLY', p.math('SUBTRACT', 1.0, p.ramp(v.outputs['Distance'], .045, .075)), p.ramp(r, 1.6, 1.62)), c, lin('#e0d2ae'))
def planet(p, x, y, r, a):
    v = p.n('TexVoronoi'); p.put(v.inputs['Vector'], p.pos()); v.inputs['Scale'].default_value = 4.2; c = p.mix(p.math('SUBTRACT', 1.0, p.ramp(v.outputs['Distance'], .04, .07)), rings(p, r, '#222a4a', ((1.36, 1.41, '#c9a35c'), (1.41, 1.6, '#39446c'))), lin('#e6d9b4'))
    xr = p.math('ADD', p.math('MULTIPLY', x, .94), p.math('MULTIPLY', y, .34)); yr = p.math('SUBTRACT', p.math('MULTIPLY', y, .94), p.math('MULTIPLY', x, .34)); e = p.math('SQRT', p.math('ADD', p.math('MULTIPLY', xr, xr), p.math('MULTIPLY', p.math('MULTIPLY', yr, yr), 11.0)))
    ringm = p.math('MAXIMUM', band(p, e, .82, .98), band(p, e, 1.04, 1.12)); ball_ = p.math('SUBTRACT', 1.0, p.ramp(r, .58, .605)); st = p.ramp(p.math('SINE', p.math('MULTIPLY', p.math('ADD', yr, p.math('MULTIPLY', p.noise(2.0), .1)), 17)), -.2, .2)
    c = p.mix(ringm, c, lin('#d9b56a')); c = p.mix(p.math('MULTIPLY', ball_, p.math('SUBTRACT', 1.0, p.math('MULTIPLY', ringm, p.ramp(p.math('MULTIPLY', yr, -1.0), 0.0, .02)))), c, p.mix(st, lin('#b9603c'), lin('#d98f58'))); return c
def runner(p, x, y, r, a):
    ax = p.math('ABSOLUTE', x); d = p.math('PINGPONG', p.math('ADD', y, .0), .5); k = p.math('ADD', ax, p.math('MULTIPLY', d, .55)); c = p.mix(p.ramp(ax, .25, .26), lin('#7c3630'), lin('#33403f')); c = p.mix(p.math('MULTIPLY', band(p, k, .16, .21), p.math('SUBTRACT', 1.0, p.ramp(ax, .23, .24))), c, lin('#d0b98a')); c = p.mix(p.math('SUBTRACT', 1.0, p.ramp(k, .07, .08)), c, lin('#c9a35c'))
    c = p.mix(band(p, ax, .25, .275, .005), c, lin('#d0b98a')); return p.mix(p.math('MULTIPLY', p.ramp(ax, .28, .29), p.ramp(p.math('SINE', p.math('MULTIPLY', y, 26)), .3, .5)), c, lin('#b98a48'))
def mat_(p, x, y, r, a): return p.mix(p.math('MAXIMUM', band(p, p.math('ABSOLUTE', x), .6, .64), band(p, p.math('ABSOLUTE', y), .28, .32)), lin('#8a6c44'), lin('#4c3524'))
def roundrug(m, rx, ry, seed, fr=None, t=.022):
    bm = bmesh.new(); rows = []; n = 72; w = lambda a: 1 + .008 * math.sin(a * 5 + seed) + .005 * math.sin(a * 11)
    for k, z in ((1.0, 0), (1.004, t * .6), (.994, t), (.8, t * 1.05), (.6, t), (.4, t * 1.05), (.2, t)): rows.append([bm.verts.new((math.cos(a) * rx * k * w(a), math.sin(a) * ry * k * w(a), z + (.004 * noise.noise(V((math.cos(a) * 3 * k, math.sin(a) * 3 * k, seed))) if z > .02 else 0))) for a in [q / n * math.tau for q in range(n)]])
    c = bm.verts.new((0, 0, t))
    for a, b in zip(rows, rows[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    for k in range(n): bm.faces.new((rows[-1][k], rows[-1][(k + 1) % n], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P = [finish(bm, m, None, seed)]
    if fr:
        N = int(rx * 62); P += [tube([(math.cos(a) * rx * .995, math.sin(a) * ry * .995, .012), (math.cos(a + .006) * (rx + .05), math.sin(a + .006) * (ry + .05), .009), (math.cos(a + .012 * math.sin(k * 7)) * (rx + .1), math.sin(a + .012 * math.sin(k * 7)) * (ry + .1), .005)], [.011, .008, .006], fr, seed=k, sides=4) for k, a in enumerate([q / N * math.tau for q in range(N)])]
    return join(P)
def flatrug(m, hx, hy, seed, fr=None):
    P = [sheet(lambda u, v: ((u - .5) * 2 * hx * (1 + .012 * math.sin(v * 21)), (v - .5) * 2 * hy, .012 + .004 * noise.noise(V((u * 4, v * hy * 4, seed)))), m, seed=seed, nu=10, nv=max(6, int(hy * 12)), thick=.018)]
    if fr: P += [tube([(x, s * hy * .998, .012), (x + .004, s * (hy + .05), .009), (x - .004 * math.sin(k), s * (hy + .095), .005)], [.01, .007, .005], fr, seed=k, sides=4) for s in (-1, 1) for k, x in enumerate(np.linspace(-hx + .012, hx - .012, int(hx * 60)))]
    return join(P)
fr = cloth('fringe', '#cdb98f').m
made.append(('home_rug_lounge', roundrug(rug('ra', 0, lounge), 3.3, 2.9, 1, fr), {}, dict(size=6))); made.append(('home_rug_star', roundrug(rug('rb', 20, star), 2.5, 2.5, 2, fr), {}, dict(size=5))); made.append(('home_rug_planet', roundrug(rug('rc', 40, planet), 1.6, 1.6, 3, fr), {}, dict(size=3)))
made.append(('home_runner', flatrug(rug('rd', 60, runner, 90), .36, 3.0, 4, fr), {}, dict(size=5))); made.append(('home_mat', flatrug(rug('re', 80, mat_, 40), .74, .42, 5), {}, dict(size=1.6)))
family(made, 'home_rugs', 2048, aodist=.05, lods=(.4, .15))
