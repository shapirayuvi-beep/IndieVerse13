"""Bounce Town: soft clear bells with something afloat inside. A star, a little fish, a leaf and a spoon of sweets; feelers with lights, a frill that ripples."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from dressed import *
reset(); small(); import dressed; EYE, SHINE = dressed.EYE, dressed.SHINE; F = Folk('folk_jelly', 'jelly')
def gel(name, spots=0.0):
    p = Paint(name); n = p.noise(3, detail=3); z = p.n('SeparateXYZ', Vector=p.pos()).outputs['Z']; c = p.mix(p.ramp(n, .35, .65), lin('#7e7e7e'), lin('#9c9c9c')); c = p.mix(p.ramp(z, .25, .85), p.scale(c, .8), p.scale(c, 1.12))
    if spots: v = p.n('TexVoronoi'); p.put(v.inputs['Vector'], p.pos()); v.inputs['Scale'].default_value = spots; c = p.mix(p.math('SUBTRACT', 1.0, p.ramp(v.outputs['Distance'], .22, .3)), c, lin('#d8d8d8'))
    p.col, p.rough, p.height, p.depth = c, .12, n, .002; return p.m
G1, G2 = gel('gel'), gel('gelspots', 7.0); rim = gel('frillm'); tipm = flat('tip', '#ffe9a8', .9).m; cheek = flat('cheek', '#d98a86', .8).m; gold = flat('gold', '#ffd66a', .6).m; leafm = flat('leafm', '#7fae5a', .6).m; fishm = flat('fishm', '#f08a4a', .4).m; fin = flat('fin', '#f6c08a', .5).m; candy = [flat('candy%d' % i, c, .25).m for i, c in enumerate(('#e8607a', '#f2c14e', '#6fb7d6', '#8fcf7a'))]; vein = flat('vein', '#4d9a4a', .7).m
SIDES = 'root top ' + ' '.join(f'side{i}' for i in range(6)); FR = 'root ' + ' '.join(f'frill{i}' for i in range(6))
def bell(keys, mat, seed, lobes=0, amp=.0):
    P = curve(keys, 56); S = 96; bm = bmesh.new(); g = []
    for z, r in P: u = (z - P[0][0]) / (P[-1][0] - P[0][0]); g.append([bm.verts.new((sin(a) * (r + amp * cos(a * lobes) * (1 - u) + .008 * sin(a * 3 + z * 6 + seed)), -cos(a) * (r + amp * cos(a * lobes) * (1 - u)) * .96, z)) for a in [k / S * tau for k in range(S)]])
    for a, b in zip(g, g[1:]):
        for j in range(S): bm.faces.new((a[j], a[(j + 1) % S], b[(j + 1) % S], b[j]))
    bm.faces.new(g[0][::-1]); bm.faces.new(g[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, mat, None, seed)
def frill(n, r, z, drop, waves, seed):
    bm = bmesh.new(); g = []; S = 180
    for i in range(12):
        u = i / 11; g.append([bm.verts.new((sin(a) * (r + .07 * u + .03 * u * sin(a * waves + seed)), -cos(a) * (r + .07 * u + .03 * u * sin(a * waves + seed)) * .96, z - drop * u + .03 * u * cos(a * waves + seed))) for a in [k / S * tau for k in range(S)]])
    for a, b in zip(g, g[1:]):
        for j in range(S): bm.faces.new((a[j], b[j], b[(j + 1) % S], a[(j + 1) % S]))
    thicken(bm, .012); return F.add(n, finish(bm, rim, None, seed), FR, 620, 1, veil=True)
def stalks(n, h=.16, r=.012):
    P, T = [], []
    for s in (-1, 1): k = curve([(s * .14, -.05, .82, 0), (s * .18, -.07, .82 + h * .5, 0), (s * .24, -.1, .82 + h, 0)], 14)[:, :3].tolist(); P.append(tube(k, [r * (1.5 - .7 * i / 13) for i in range(14)], G1, sides=10)); T.append(ball((.03, .03, .03), tipm, at(*k[-1]), seg=14))
    return [F.add(n, join(P), 'top stalkL stalkR', 150, 1), F.add(n + 't', join(T), 'top stalkL stalkR', 110, 3)]
def face(n, x, z, y, r=.04, happy=True):
    E = []
    for s in (-1, 1): c = (s * x, y + x * .16, z); E += [ball((r, r * .45, r * 1.2), EYE, at(*c, rz=s * 14), seg=18), ball((r * .3, r * .14, r * .34), SHINE, at(c[0] - r * .25, c[1] - r * .42, c[2] + r * .5), seg=9), ball((r * .14, r * .1, r * .16), SHINE, at(c[0] + r * .3, c[1] - r * .42, c[2] - r * .45), seg=7), ball((r * .8, r * .2, r * .45), cheek, at(s * (x + r * 1.7), y + .06 + x * .25, z - r * 1.25, rz=s * 30), seg=12)]
    m = curve([(-.04, y - .012, z - .035, 0), (-.018, y - .02, z - .06, 0), (.018, y - .02, z - .06, 0), (.04, y - .012, z - .035, 0)], 14)[:, :3].tolist() if happy else [(sin(a) * .018, y - .012, z - .055 + cos(a) * .022) for a in [k / 16 * tau for k in range(17)]]
    return [F.add(n, join(E + [tube(m, .0065, EYE, sides=7)]), 'face', 560, share=1.4)]
def star(r=.13, d=.05):
    bm = bmesh.new(); c = [bm.verts.new((0, s * d, 0)) for s in (-1, 1)]; o = [bm.verts.new((sin(a) * (r if i % 2 == 0 else r * .48), 0, cos(a) * (r if i % 2 == 0 else r * .48))) for i, a in enumerate([k / 10 * tau for k in range(10)])]
    for i in range(10): bm.faces.new((c[0], o[i], o[(i + 1) % 10])); bm.faces.new((c[1], o[(i + 1) % 10], o[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True); bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.6, use_axis_x=True, use_axis_y=True, use_axis_z=True); return finish(bm, gold, at(0, .02, .52, ry=12, rz=20), 1)
inn = dict(star=[F.add('star', star(), 'float', 220, 3)], fish=[F.add('fish', join([ball((.045, .1, .062), fishm, at(0, 0, .5), seg=20), slab((.01, .07, .1), fin, at(0, .13, .5, rx=20), cuts=(0, 2, 2), edge=.004), slab((.008, .06, .05), fin, at(0, .0, .565, rx=-14), cuts=(0, 1, 1), edge=.003)] + [ball((.01, .012, .012), EYE, at(s * .036, -.062, .512), seg=10) for s in (-1, 1)] + [slab((.05, .035, .006), fin, at(s * .055, -.01, .47, ry=s * 24), cuts=(1, 1, 0), edge=.002) for s in (-1, 1)] + [ball((r,) * 3, SHINE, at(x, y, z), seg=8) for x, y, z, r in ((.09, -.06, .6, .012), (-.1, .03, .64, .016), (.05, .08, .68, .009))]), 'float', 420)])
def leaf():
    bm = bmesh.new(); g = []
    for i in range(20): u = i / 19; w = .075 * sin(math.pi * u ** .75) + .001; g.append([bm.verts.new((v * w, .035 * v * v - .03 * u * u, .38 + u * .26)) for v in (-1, -.6, -.2, .2, .6, 1)])
    for a, b in zip(g, g[1:]):
        for j in range(5): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    thicken(bm, .006); return join([finish(bm, leafm, at(0, .0, 0, rz=30), 1), tube([(0, 0, .33), (0, .002, .45), (0, -.024, .62)], [.007, .005, .002], vein, at(rz=30), sides=6)] + [ball((.016, .013, .016), candy[0], at(-.06 + .03 * i, .05, .4 + .035 * i), seg=10) for i in range(3)])
inn['leaf'] = [F.add('leaf', leaf(), 'float', 260)]; inn['sweets'] = [F.add('sweets', join([ball((.034 + .008 * (i % 3), .034 + .006 * (i % 2), .034), candy[i % 4], at(.1 * cos(i * 2.4) * (i / 8) ** .5, .08 * sin(i * 2.4) * (i / 8) ** .5 + .01, .33 + .04 * i), seg=12) for i in range(9)]), 'float', 520)]
b1 = [F.add('bell1', bell([(.1, .2), (.12, .29), (.2, .37), (.36, .41), (.55, .39), (.72, .31), (.83, .19), (.875, .07), (.88, .02)], G1, 1), SIDES, 760, 1, veil=True, share=.8)]; b2 = [F.add('bell2', bell([(.1, .16), (.13, .25), (.25, .33), (.5, .345), (.75, .3), (.93, .2), (1.0, .08), (1.005, .02)], G2, 4), SIDES, 760, 1, veil=True, share=.8)]
b3 = [F.add('bell3', bell([(.1, .26), (.13, .36), (.22, .44), (.36, .46), (.5, .42), (.6, .33), (.67, .2), (.7, .08), (.705, .02)], G2, 7), SIDES, 760, 1, veil=True, share=.8)]; b4 = [F.add('bell4', bell([(.1, .2), (.14, .3), (.24, .38), (.4, .4), (.6, .36), (.76, .24), (.86, .12), (.95, .05), (.99, .02)], G1, 9, 6, .03), SIDES, 800, 1, veil=True, share=.8)]
def curl(): return [F.add('curl', tube([(.03 * sin(i * .5) * (1 - i / 30), .0 + .03 * cos(i * .5) * (1 - i / 30) - .02, .97 + i * .006) for i in range(28)], [.022 * (1 - i / 30) + .003 for i in range(28)], G1, sides=10), 'top', 170, 1)]
F.figure('star', b1 + [frill('fr1', .3, .2, .15, 13, 1)] + stalks('st1') + inn['star'] + face('f1', .1, .5, -.4), veil=.5)
F.figure('fish', b2 + [frill('fr2', .26, .19, .16, 11, 4)] + inn['fish'] + stalks('st2', .2) + face('f2', .085, .6, -.345, .036, False), veil=.45)
F.figure('sweets', b3 + [frill('fr3', .37, .2, .13, 17, 2)] + inn['sweets'] + face('f3', .13, .4, -.455, .046), veil=.5)
F.figure('leaf', b4 + [frill('fr4', .3, .2, .15, 12, 6)] + inn['leaf'] + curl() + face('f4', .1, .47, -.405, .038), veil=.48)
F.done(1024)
