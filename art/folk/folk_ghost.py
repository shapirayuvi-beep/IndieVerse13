"""Ghosts of Hollow Town: old cloth that remembers a shape. No legs, torn hems, light that comes from inside. A round one, a tall one in a bonnet, a small one under a patched sheet, and one with a long scarf."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from dressed import *
reset(); small(); F = Folk('folk_ghost', 'ghost')
p = cloth('shroud', '#c4d2c4', bump=.006); z = p.n('SeparateXYZ', Vector=p.pos()).outputs['Z']                                   # brighter where the light sits, grey and thin toward the hem
p.col = p.mix(p.ramp(z, .15, 1.0), p.scale(p.col, .62), p.col); glow = p.ramp(z, .75, 1.25); p.col = p.mix(p.math('MULTIPLY', glow, .5), p.col, lin('#f2ecc4')); W = p.m
q = cloth('shroud2', '#a9b9bd', bump=.006); z = q.n('SeparateXYZ', Vector=q.pos()).outputs['Z']; q.col = q.mix(q.ramp(z, .15, 1.0), q.scale(q.col, .6), q.col); q.col = q.mix(q.math('MULTIPLY', q.ramp(z, .75, 1.25), .5), q.col, lin('#e4eecf')); W2 = q.m
dark = flat('hollow', '#26302f', .95).m; warm = flat('warm', '#ffdf9a', .9).m; rag = cloth('rag', '#8f8a74').m; rag2 = cloth('rag2', '#7a6a72').m; thread = flat('thread', '#5f6a62', .9).m; wool = cloth('wool', '#8a5a52', '#b5a88c', stripes=34).m; bon = cloth('bonnet', '#8d97a6').m; brass = iron('brass', '#a8823c', '#e8c878', '#4f5a3c', rusty=.35, metal=.8).m
def shroud(keys, mat, seed, tear=.12, holes=3, folds=.026, waves=7, face=None):
    """a sheet hanging from the crown: long folds, a hem torn into tongues, a few holes"""
    P = curve(keys, 74); S = 150; bm = bmesh.new(); g = []; top = P[0][0]; low = P[-1][0]
    for i, (z, rx, ry, cy) in enumerate(P):
        u = (top - z) / (top - low); row = []
        for j in range(S):
            a = j / S * tau; f = folds * max(0, u - .3) * 1.5 * (sin(a * waves + 1.4 * sin(a * 2 + seed) + u * 3) + .5 * sin(a * waves * 1.9 + seed - u * 5)) + .006 * noise3((cos(a) * 3, sin(a) * 3, z * 5), 1, seed)
            x, y = (rx + f) * sin(a), -(ry + f) * cos(a) + cy
            if face:                                                                        # cheeks and hollows pressed from inside
                for (fx, fz, fr, fd) in face: d = ((x - fx) ** 2 + (z - fz) ** 2) / fr ** 2; y -= fd * math.exp(-d) if y < cy else 0
            row.append(bm.verts.new((x, y, z - (tear * (.6 * abs(noise3((a * 2.2, seed, 0), 1)) + .5 * abs(sin(a * waves * .5 + seed))) * max(0, u - .55) * 2.2)))); 
        g.append(row)
    for i in range(len(P) - 1):
        u = i / (len(P) - 1)
        for j in range(S):
            a = j / S * tau; c = noise3((cos(a) * 2.6, sin(a) * 2.6, u * 5), 1, seed + 9); edge = .93 + .16 * noise3((a * 5, seed, 2), 1) - .1 * abs(sin(a * waves * .5 + 1))
            if u > edge or (u > .62 and c > .62 - .02 * holes): continue
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][(j + 1) % S], g[i][(j + 1) % S]))
    bm.faces.new(g[0]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); thicken(bm, .007); return finish(bm, mat, None, seed)
ALL = 'head body ' + ' '.join(f'hem{i}' for i in range(8))
def arms_(n, mat, seed, long=1.0):
    out = []
    for q_, s in (('L', 1), ('R', -1)):
        bm = bmesh.new(); K = curve([(.1, 0, 1.12, .08), (.2, -.015, 1.09, .088), (.3, -.05, 1.0, .08), (.39, -.09, .93, .085), (.39 + .09 * long, -.125, .87, .1), (.39 + .15 * long, -.15, .84, .115)], 40); g = []; S = 44
        for i, (x, y, z_, r) in enumerate(K):
            u = i / 39; row = []
            for j in range(S):
                a = j / S * tau; f = .012 * sin(a * 5 + u * 6 + seed) * u; hang = max(0, -cos(a)) * u * u * (.09 + .07 * abs(sin(a * 3.5 + seed))); row.append(bm.verts.new((s * (x + .25 * r * cos(a) * u), y + sin(a) * (r + f) * .72, z_ + cos(a) * (r + f) - hang)))
            g.append(row)
        for i in range(39):
            for j in range(S):
                if i / 39 > .9 + .2 * noise3((j / S * 9, seed, 5), 1): continue
                bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][(j + 1) % S], g[i][(j + 1) % S]))
        bm.faces.new(g[0]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); thicken(bm, .007); out.append(F.add(n + q_, finish(bm, mat, None, seed), f'body arm{q_} arm{q_}2', 420, veil=True))
    return out
def face(n, x, y, z_, r=.032, mouth_=(.022, .026), tilt=10, sad=False):
    P = [ball((r, r * .5, r * 1.3), dark, at(s * x, y, z_, ry=-s * tilt, rz=s * 16), seg=18) for s in (-1, 1)] + [ball((mouth_[0], .012, mouth_[1]), dark, at(0, y - .014, z_ - .095), seg=14)]; return [F.add(n, join(P), 'head', 260, share=1.5), F.add(n + '_l', join([ball((r * .36, r * .3, r * .42), warm, at(s * x, y - r * .42, z_ - r * .15), seg=12) for s in (-1, 1)]), 'head', 90, 3, share=1.6)]
def stitched(M, sz, mat, seed):
    P = [slab((sz, .007, sz * 1.15), mat, M, seed=seed, cuts=(3, 0, 3), edge=.003, rough=.003)]
    for i in range(12): a = i / 12 * tau; k = max(abs(cos(a)), abs(sin(a))); P.append(tube([M @ V3((cos(a) / k * sz * .41, -.007, sin(a) / k * sz * .46)), M @ V3((cos(a) / k * sz * .58, -.002, sin(a) / k * sz * .64))], .0027, thread, sides=4))
    return P
g1 = [F.add('sheet1', shroud([(1.47, .03, .03, .0), (1.455, .09, .088, 0), (1.4, .158, .15, 0), (1.3, .192, .178, 0), (1.2, .19, .172, 0), (1.1, .182, .16, .004), (.95, .205, .18, .01), (.75, .235, .215, .02), (.5, .262, .245, .035), (.15, .3, .285, .06)], W, 2, face=[(-.09, 1.235, .05, .012), (.09, 1.235, .05, .012), (-.062, 1.325, .04, -.014), (.062, 1.325, .04, -.014)]), ALL, 2300, veil=True, share=1.1)]
g2 = [F.add('sheet2', shroud([(1.5, .025, .025, .02), (1.485, .075, .075, .015), (1.43, .13, .13, .008), (1.32, .152, .15, 0), (1.22, .142, .135, 0), (1.14, .118, .108, .004), (1.05, .172, .13, .006), (.9, .178, .15, .01), (.74, .165, .15, .014), (.5, .23, .22, .03), (.08, .31, .3, .07)], W2, 5, .16, 5, .034, 9, face=[(-.058, 1.33, .034, -.012), (.058, 1.33, .034, -.012)]), ALL, 2300, veil=True, share=1.1)]
g3 = [F.add('sheet3', shroud([(1.38, .03, .03, 0), (1.37, .1, .1, 0), (1.32, .172, .165, 0), (1.22, .215, .2, 0), (1.08, .218, .2, .004), (.9, .228, .21, .01), (.7, .26, .245, .02), (.36, .31, .3, .04)], W, 11, .16, 2, .036, 6, face=[(-.1, 1.12, .05, .016), (.1, 1.12, .05, .016), (-.068, 1.225, .045, -.016), (.068, 1.225, .045, -.016)]), ALL, 1900, veil=True, share=1.1)]
patch = [F.add('patches', join(stitched(at(.12, -.205, 1.02, rz=30, ry=12), .1, rag, 1) + stitched(at(-.15, -.2, .78, rz=-34, ry=-9, rx=6), .12, rag2, 2) + stitched(at(-.1, -.15, 1.31, rz=-34, rx=-28, ry=-14), .065, rag2, 3)), ALL, 330)]
def bonnet():
    bm = bmesh.new(); g = []
    for i in range(24):
        u = i / 23; row = []
        for j in range(49):
            a = -math.pi * .8 + j / 48 * math.pi * 1.6; r = (.2 - .035 * u + .03 * max(0, 1 - u * 4) + .004 * sin(a * 16) * (1 - u)) * (1 if u < .7 else math.sqrt(max(.02, 1 - ((u - .7) / .3) ** 2))); row.append(bm.verts.new((sin(a) * r * .95, -.2 + .36 * u, 1.33 + cos(a) * r + .02 * u)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(48): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    thicken(bm, .011); P = [finish(bm, bon, None, 3)]
    for s in (-1, 1): P.append(tube(curve([(s * .115, -.19, 1.21, 0), (s * .07, -.17, 1.15, 0), (s * .015, -.155, 1.13, 0), (-s * .05, -.19, 1.02, 0)], 20)[:, :3].tolist(), .009, rag2, sides=6, square=.4))
    return join(P + [ball((.034, .014, .022), rag2, at(s * .03, -.165, 1.13, ry=s * 20), seg=12) for s in (-1, 1)])
bn = [F.add('bonnet', bonnet(), 'head body', 520)]
def longscarf():
    P = [tube([(cos(a) * r, sin(a) * r * .9, h + .012 * sin(a * 2 + i * 2) - .02 * max(0, -sin(a))) for a in [k / 44 * tau for k in range(45)]], [.036 + .005 * sin(k * .9 + i) for k in range(45)], wool, seed=3 + i, sides=14, rough=.006) for i, (h, r) in enumerate(((1.115, .19), (1.155, .185)))]
    P.append(strap(curve([(-.1, .17, 1.12, 0), (-.13, .26, 1.0, 0), (-.1, .32, .8, 0), (-.13, .34, .6, 0), (-.08, .4, .42, 0)], 30)[:, :3].tolist(), .1, wool, .014, 36, .003)); return join(P)
sc = [F.add('scarf', longscarf(), 'body hem4 hem5', 560)]
lamp = [F.add('lantern', join([lathe([(.04, 0), (.044, .008), (.038, .014)], brass, at(-.5, -.17, .6), sides=14), lathe([(.044, 0), (.046, .006), (.02, .03), (.01, .042)], brass, at(-.5, -.17, .7), sides=14), tube([(-.5 + sin(a) * .022, -.17, .757 + cos(a) * .022) for a in [k / 14 * tau for k in range(15)]], .0035, brass, sides=5)] + [tube([(-.5 + .037 * cos(a), -.17 + .037 * sin(a), .61), (-.5 + .037 * cos(a), -.17 + .037 * sin(a), .705)], .003, brass, sides=5) for a in [k / 5 * tau for k in range(5)]]), 'armR2', 260), F.add('flame', lathe([(.02, .015), (.031, .04), (.031, .08), (.024, .1)], warm, at(-.5, -.17, .6), sides=12), 'armR2', 60, 3)]
aL = arms_('arm', W, 1); aM = arms_('armb', W2, 4, 1.25)
F.figure('round', g1 + aL + face('f1', .064, -.17, 1.318), veil=.66)
F.figure('bonnet', g2 + aM + bn + face('f2', .055, -.142, 1.325, .024, (.016, .02)), veil=.62)
F.figure('small', g3 + aL + patch + face('f3', .07, -.19, 1.215, .036, (.026, .022)), veil=.7)
F.figure('scarf', g1 + aM + sc + lamp + face('f4', .06, -.172, 1.31, .028, (.03, .014)), veil=.64)
F.done(1024)
