"""The people of Hollow Town: nobody has seen what is under the hood, only two warm lights. A lantern keeper, a hunched one in patches, a broad one under a wide hat, and a small one in a long shawl."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from dressed import *
reset(); small(); F = Folk('folk_cloak', 'biped')
A = cloth('dyeA', GREY, bump=.005).m; B = cloth('dyeB', GREY).m; glove = leather('glove', '#4a3527').m; strapm = leather('strap', '#5b3c28').m; boot = wood('boot', '#3a2a20', '#1d1410', '#6a4c36', bump=.003).m; sole = wood('sole', '#251b14', '#130d0a', '#46362a', bump=.002).m; fe = iron('fe').m; brass = iron('brass', '#a8823c', '#e8c878', '#4f5a3c', rusty=.35, metal=.8).m; dark = flat('dark', '#0d0c10', .95).m; eyem = flat('eyeglow', '#ffd98a', .9).m; pane = flat('pane', '#ffc569', .9).m; rag = cloth('rag', '#7d7466').m; thread = flat('thread', '#b9ac8c', .9).m; wax = flat('wax', '#d8c9a4', .7).m
def folds(k=70, d=.006): return lambda co, nr, g, r: co + nr * np.array([d * sin(math.atan2(p[0], -p[1] + .02) * 8 + p[2] * k * .3 + 3 * noise3(p, 7)) * min(1, abs(p[0]) * 9 + max(0, p[1]) * 6) for p in co])[:, None]
def hood(n, mat, tint, point, droop, k=1.0, seed=0):
    """a deep hood: an outer cloth with a rolled edge round a dark hollow"""
    bm = bmesh.new(); g = []; S, T = 34, 30                                              # rings from the rim back over the head to the point
    for i in range(S):
        u = i / (S - 1); q = sin(min(1, .30 + u * .95) * math.pi * .5) if u < .5 else 1 - ((u - .5) / .5) ** 1.7 * .93; cy = -.155 + .33 * u + point[0] * max(0, u - .45) ** 2 * 3; cz = 1.27 + .035 * u + point[1] * max(0, u - .4) ** 1.6 * 2; row = []
        for j in range(T + 1):
            a = -math.pi * .86 + j / T * math.pi * 1.72; w = max(.03, .165 * k * q * (1.06 if u > .1 else 1)); x = sin(a) * w; z = cz + cos(a) * w * 1.12 + (.018 if u < .04 else 0) - droop * (1 - u) * max(0, cos(a)) ** 4 + .008 * sin(a * 6 + u * 13 + seed) * min(1, u * 5)
            if cos(a) < -.3: z -= .05 * (1 - u) * (-cos(a) - .3)
            row.append(bm.verts.new((x, cy - .035 * max(0, cos(a)) * (1 - u), z)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(T): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bm.faces.new([v for v in g[-1]]); thicken(bm, .013); P = [finish(bm, mat, None, seed + 3)]
    inside = ball((.128 * k, .11, .15 * k), dark, at(0, -.005, 1.265), seg=24); cape = shell([(.99, .188, .168, .01), (1.02, .176, .155, .012), (1.07, .142, .13, .016), (1.12, .122, .118, .022), (1.165, .125, .12, .03)], mat, .008, 7, gather=1.1, seed=seed, rows=26, sides=72, wall=.014)
    return [F.add(n, join(P), 'neck', 620, tint, share=1.3), F.add(n + '_in', inside, 'head', 130, share=.4), F.add(n + '_cape', cape, 'chest', 330, tint)]
def lights(n, x=.052, z=1.285, r=.019, y=-.118, sq=1.0): return [F.add(n, join([ball((r, r * .5, r * sq), eyem, at(s * x, y, z, ry=s * 12), seg=14) for s in (-1, 1)]), 'head', 80, 3, share=1.5)]
def robe(n, mat, tint, keys, fold, waves, seed, tris=1000): return [F.add(n, shell(keys, mat, fold, waves, gather=.98, seed=seed, wall=.02), 'coat', tris, tint)]
long_ = [(.05, .29, .275, .004), (.09, .282, .266, .004), (.28, .245, .23, .004), (.5, .208, .194, 0), (.7, .186, .17, -.004), (.88, .176, .15, -.002), (.99, .154, .124, 0), (1.06, .11, .1, .008), (1.1, .09, .09, .012)]
r1 = robe('robe', A, 1, long_, .022, 8, 1); r2 = robe('robe2', A, 1, [(.2, .285, .26, .01), (.24, .278, .252, .01), (.4, .242, .222, .008), (.6, .208, .192, .004), (.76, .194, .178, -.004), (.9, .182, .156, .004), (1.0, .156, .13, .01), (1.06, .115, .106, .016), (1.1, .095, .095, .02)], .02, 7, 4)
sl = arms(F, 'sleeve', A, 1, r=(.084, .086, .078), cuffw=.034, seed=2, tris=360); sl2 = arms(F, 'sleeveB', B, 2, r=(.078, .072, .062), cuff=B, seed=5); hd = hands(F, 'glove', glove, furred=False); bt = boots(F, 'boots', boot, sole)
# capes and rags
def mantle(n, mat, tint, length, seed, torn=.05, front=.55):
    bm = bmesh.new(); g = []; J = 88
    for i in range(38):
        u = i / 37; row = []
        for j in range(J + 1):
            v = j / J * 2 - 1; a = math.pi / 2 + v * math.pi * (1 - front * .5); L = length + torn * noise3((v * 7, 0, seed), 1) + torn * .6 * noise3((v * 19, 3, seed), 1); r = .135 + .115 * min(1, u * 2.4) ** .6 + .05 * u + .017 * sin(v * 26 + seed + 2 * sin(v * 5)) * u; row.append(bm.verts.new((cos(a) * r * 1.02, sin(a) * r * .9 + .012, 1.075 - .06 * min(1, u * 4) - u * L)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(J): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    thicken(bm, .012); return F.add(n, finish(bm, mat, None, seed), 'cape' if length > .5 else 'chest spine uarmL uarmR', 760, tint)
m1 = [mantle('mantle', B, 2, .78, 3)]; m2 = [mantle('shoulders', B, 2, .3, 9, .09)]
clasp = [F.add('clasp', join([lathe([(.024, 0), (.026, .006), (.019, .013), (.006, .015)], brass, at(s * .06, -.142, 1.0, rx=80), sides=18) for s in (-1, 1)] + [tube([(-.06, -.152, 1.0), (-.03, -.166, .982), (.03, -.166, .982), (.06, -.152, 1.0)], .005, brass, sides=6)]), 'chest', 170)]
def patches():
    P = []
    for x, y, z, rz, sz, sd in ((.1, -.212, .47, 22, .1, 1), (-.13, -.175, .62, -34, .08, 2), (-.05, -.232, .33, -10, .09, 3)):
        M = at(x, y, z, rz=rz, ry=9 * sd, rx=8); P.append(slab((sz, .009, sz), rag, M, seed=sd, cuts=(3, 0, 3), edge=.003, rough=.003))
        for i in range(10): a = i / 10 * tau; q = max(abs(cos(a)), abs(sin(a))); P.append(tube([M @ V3((cos(a) / q * sz * .42, -.009, sin(a) / q * sz * .42)), M @ V3((cos(a) / q * sz * .58, -.004, sin(a) / q * sz * .58))], .0026, thread, sides=4))
    return join(P)
pt = [F.add('patches', patches(), 'coat', 260)]
ropeb = [F.add('ropebelt', join([tube(onto(ring(.7 + .016 * i, .2, .186, -.002, 44, .004), F.dense('robe2'), .005), .01, rag, seed=i, sides=8) for i in (0, 1)] + [tube(onto([(.07, -.185, .7), (.085, -.21, .6), (.08, -.225, .5 - .04 * i)], F.dense('robe2'), .008), .0095, rag, seed=5 + i, sides=7) for i in (0, 1)]), 'spine hips', 420)]
keys = [F.add('keys', join([tube([(cos(a) * .03 - .13, -.165, .64 + sin(a) * .03) for a in [k / 16 * tau for k in range(17)]], .003, fe, sides=5)] + [tube([(-.13 + dx, -.168, .61), (-.13 + dx * 2.2, -.178, .52)], .0045, fe, sides=6) for dx in (-.014, 0, .014)] + [slab((.02, .005, .02), fe, at(-.13 + dx * 2.3, -.18, .52), cuts=(0, 0, 0), edge=.002) for dx in (-.014, 0, .014)]), 'hips', 150, fine=True)]
candles = [F.add('candles', join([lathe([(.012, 0), (.0125, .05), (.009, .054)], wax, at(.12 + i * .03, -.165 + i * .022, .585, ry=4 - i * 5), sides=10) for i in range(3)] + [strap([(.09, -.19, .61), (.13, -.182, .612), (.2, -.12, .612)], .02, strapm, .012, 12)]), 'hips', 130, fine=True)]
h1 = hood('hood', A, 1, (.12, .16), .02, 1.0, 1); h2 = hood('hood2', B, 2, (.16, -.1), .05, 1.04, 4); h3 = hood('hood3', B, 2, (.05, .02), .0, .97, 7); h4 = hood('hood4', A, 1, (.1, .3), .035, 1.0, 9)
def hat():
    P = []; M = at(0, .02, 1.4, rx=-7, ry=5); P.append(lathe([(r, h) for r, h in curve([(.138, -.01), (.134, .03), (.118, .11), (.09, .18), (.03, .2)], 20)], A, M, sides=48, rough=.01)); bm = bmesh.new(); g = []
    for i in range(61): a = i / 60 * tau; g.append([bm.verts.new(M @ V3((cos(a) * (.13 + .17 * u), sin(a) * (.13 + .17 * u), -.004 - .05 * u * u * (.5 + .5 * sin(a * 2 + .6)) + .008 * sin(a * 5) * u))) for u in (0, .25, .5, .75, 1)])
    for u, v in zip(g, g[1:]):
        for j in range(4): bm.faces.new((u[j], u[j + 1], v[j + 1], v[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); thicken(bm, .011); P.append(finish(bm, A, None, 3)); P.append(strap([tuple(M @ V3(p)) for p in ring(.02, .137, .137, 0, 40)], .032, strapm, .008, 44)); P.append(slab((.03, .008, .034), brass, M @ at(.03, -.146, .022, rz=12), cuts=(0, 0, 0), edge=.003)); return join(P)
ht = [F.add('widehat', hat(), 'head', 620, 1)]
def staff():
    """a crook of black wood with an old lantern, held in the right hand"""
    x, y = -.33, -.1; P = [tube(curve([(x - .01, y + .01, .02, .016), (x, y, .4, .014), (x + .012, y - .004, .9, .0135), (x, y, 1.42, .012), (x + .01, y - .03, 1.62, .011), (x + .02, y - .12, 1.68, .01), (x + .02, y - .2, 1.62, .008), (x + .02, y - .19, 1.57, .006)], 60)[:, :3].tolist(), [.0155 - .008 * i / 60 + .0015 * sin(i * 1.3) for i in range(60)], sole, sides=10, rough=.003)]
    c = (x + .02, y - .19, 1.36); P += [lathe([(.05, 0), (.056, .008), (.05, .018), (.044, .02)], fe, at(*c), sides=16), lathe([(.056, 0), (.06, .008), (.04, .035), (.014, .055), (.012, .07)], fe, at(c[0], c[1], c[2] + .125), sides=16), tube([(c[0], c[1], c[2] + .19), (c[0], c[1], c[2] + .215)], .012, fe, sides=8)] + [tube([(c[0] + .046 * cos(a), c[1] + .046 * sin(a), c[2] + .016), (c[0] + .046 * cos(a), c[1] + .046 * sin(a), c[2] + .13)], .0045, fe, sides=5) for a in [k / 6 * tau for k in range(6)]]
    return [F.add('staff', join(P), 'handR', 620), F.add('flame', lathe([(.034, .02), (.039, .05), (.039, .1), (.032, .124)], pane, at(*c), sides=14), 'handR', 90, 3)]
st = staff()
F.figure('keeper', h1 + lights('eyes') + r1 + sl + hd + m1 + clasp + candles + bt + st)
F.figure('patches', h2 + lights('eyes2', .055, 1.265, .021, sq=.8) + r2 + sl2 + hd + m2 + pt + ropeb + bt)
F.figure('hat', h3 + lights('eyes3', .05, 1.27, .017) + ht + r2 + sl + hd + m1 + keys + ropeb + bt)
F.figure('shawl', h4 + lights('eyes4', .046, 1.275, .022, sq=1.2) + r1 + sl2 + hd + m2 + clasp + keys + bt)
F.done(1024)
