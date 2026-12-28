"""Ironhold: four kinds of armour that were hammered and mended by hand, and four squires, young animals in padded coats and kettle hats."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from dressed import *
reset(); small(); F = Folk('folk_knight', 'biped'); F.trim = 0.92
A = cloth('dyeA', GREY).m; B = cloth('dyeB', GREY).m; brown = cloth('brown', '#54422f').m; linen = cloth('linen', '#cbb995').m; steel = iron('steel', '#7d8086', '#d3d6da', '#6b4a34', bump=.003, rusty=.28, metal=.85).m; dim = iron('dim', '#55575c', '#a9adb3', '#5e4030', bump=.003, rusty=.35, metal=.8).m; mail_ = iron('mail', '#5a5c60', '#9a9da2', '#4c3a2e', rusty=.2, metal=.6); brass = iron('brass', '#b98d3c', '#f0cf80', '#5f5a34', rusty=.2, metal=.85).m
strapm = leather('strap', '#5f3d27').m; glove = leather('glove', '#6b4a30').m; boot = wood('boot', '#46301f', '#24170e', '#775435', bump=.003).m; sole = wood('sole', '#2b2018', '#17100b', '#4d3b2c', bump=.002).m; dark = flat('dark', '#0b0a0c', .95).m; plume = cloth('plume', GREY, bump=.008).m
v = mail_.n('TexVoronoi'); mail_.put(v.inputs['Vector'], mail_.pos()); v.inputs['Scale'].default_value = 85; mail_.col = mail_.scale(mail_.col, mail_.math('MULTIPLY_ADD', v.outputs['Distance'], 1.5, .5)); mail_.height = v.outputs['Distance']; mail_.depth = .006; mail = mail_.m
def rivets(pts, r=.0075): return [lathe([(r, 0), (r * .9, .004), (r * .4, .0065)], brass, at(*p), sides=9) for p in pts]
def riv(pts, r=.0075):
    """round heads that stand on a round body: turned outward from its middle"""
    return [ball((r, r * .7, r), brass, at(p[0], p[1], p[2], rz=math.degrees(math.atan2(p[0], -p[1]))), seg=9) for p in pts]
# the body: padded coat, mail skirt, breastplate with a keel, shoulder caps, plates on the legs
def plate(keys, mat, seed, keel=.02, sides=80):
    o = shell(keys, mat, .0, 9, gather=.7, seed=seed, rough=.0025, open_=False, wall=.014, sides=sides, rows=46)
    for q in o.data.vertices:
        if q.co.y < 0: q.co.y -= keel * max(0, 1 - abs(q.co.x) / .1) * max(0, min(1, (1.03 - q.co.z) / .15))
    return o
gamb = [F.add('gambeson', shell([(.36, .232, .214, 0), (.4, .226, .208, 0), (.52, .2, .184, 0), (.63, .176, .162, 0), (.76, .178, .162, -.004), (.9, .172, .146, -.002), (1.0, .15, .122, 0), (1.06, .108, .1, .004), (1.11, .088, .088, .01)], A, .011, 12, gather=.64, seed=3, wall=.02), 'coat', 800, 1)]
skirt = [F.add('mailskirt', shell([(.4, .222, .205, 0), (.43, .218, .2, 0), (.54, .198, .182, 0), (.66, .182, .168, 0), (.74, .178, .164, 0)], mail, .007, 10, gather=.7, seed=6, rows=36, wall=.012), 'skirt', 480)]
breast = [F.add('breast', join([plate([(.655, .19, .176, -.002), (.7, .186, .176, -.006), (.78, .2, .194, -.012), (.88, .2, .182, -.01), (.97, .178, .146, -.004), (1.035, .134, .118, .002)], steel, 2), tube(ring(.66, .196, .184, -.004, 40), .011, steel, sides=8), tube(ring(1.035, .136, .12, .002, 40), .01, steel, sides=8)] + riv([(sin(a) * .2, -.2 * cos(a) - .006, .69) for a in (-1.2, -.7, .7, 1.2)])), 'spine chest', 620)]
tabard = [F.add('tabard', None or join([strap(onto([(0, .13, 1.0), (0, .19, .85), (0, .2, .66), (0, .24, .42)], F.dense('breast', 'mailskirt'), .008), .2, A, .012, 30, .001), strap(onto([(0, -.13, 1.0), (0, -.2, .85), (0, -.21, .66), (0, -.25, .42)], F.dense('breast', 'mailskirt'), .012), .21, A, .012, 30, .001)]), 'coat', 420, 1)]
crest = [F.add('crest', join([lathe([(.05, 0), (.052, .004), (.04, .009), (.004, .012)], brass, at(0, -.238, .86, rx=84), sides=24)] + [slab((.012, .01, .075), brass, at(0, -.246, .86, rx=-6, ry=k * 60), cuts=(0, 0, 1), edge=.003) for k in range(3)]), 'chest', 200)]
blt = belt(F, 'belt', strapm, brass, .665, .199, .188, -.004, .04)
def shoulders(n, mat, big=1.0, spikes=False):
    out = []
    for q, s in (('L', 1), ('R', -1)):
        P = []
        for i, (x, z, r, t) in enumerate(((.17, 1.012, .1, 0), (.215, .955, .088, 24), (.24, .895, .08, 34))):
            r *= big; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=26, v_segments=16, radius=1); bmesh.ops.delete(bm, geom=[w for w in bm.verts if w.co.z < (.05 if i == 0 else .22)], context='VERTS')
            for w in bm.verts: w.co = V3((w.co.x * r, w.co.y * r * 1.05, w.co.z * r * .8))
            thicken(bm, .007); M = at(s * x, 0, z, ry=s * (22 + t)); P.append(finish(bm, mat, M, i)); P += [ball((.0075,) * 3, brass, M @ at(cos(a) * r * .93, sin(a) * r * .98, r * .3), seg=8) for a in (-1.1, 0, 1.1)]
        out.append(F.add(n + q, join(P), 'upper' + q, 330))
    return out
pau = shoulders('pauldron', steel); pau2 = shoulders('pauldron2', dim, 1.12)
sl = arms(F, 'sleeve', A, 1, cuff=A, r=(.072, .062, .056)); slm = arms(F, 'mailsleeve', mail, 0, r=(.074, .064, .058), seed=6)
def bracers(n, mat):
    return [F.add(n + q, join([limb([(s * .272, -.0, .765, .064), (s * .286, -.012, .705, .068), (s * .303, -.026, .64, .062), (s * .31, -.032, .612, .07)], mat, 2, 0, sides=30, rows=16)] + [tube([(s * .286 + cos(a) * .069, -.012 + sin(a) * .069, .705) for a in [k / 20 * tau for k in range(21)]], .006, strapm, sides=6)]), 'fore' + q, 200) for q, s in (('L', 1), ('R', -1))]
br = bracers('bracer', steel); br2 = bracers('bracer2', strapm); hd = hands(F, 'gaunt', dim, furred=False, k=1.08); hg = hands(F, 'glove', glove, furred=False)
tr = legs(F, 'trousers', brown, 0, cuff=False, r=(.096, .08, .07)); trB = legs(F, 'hose', B, 2, cuff=False, r=(.09, .072, .06)); bt = boots(F, 'boots', boot, sole)
gr = [F.add('greave' + q, join([limb([(s * .112, -.004, .27, .085), (s * .112, -.004, .2, .088), (s * .112, .004, .12, .078)], steel, 3, 0, sides=30, rows=14), ball((.058, .034, .062), steel, at(s * .11, -.072, .315, rx=8), seg=18), ball((.02, .02, .03), brass, at(s * .11, -.104, .315), seg=10)]), 'shin' + q, 260) for q, s in (('L', 1), ('R', -1))]
sab = [F.add('sabaton' + q, blob([((.066, .074, .08), (s * .112, .012, .11)), ((.064, .09, .05), (s * .118, -.075, .05), 0, 0, -s * 7), ((.046, .06, .036), (s * .124, -.14, .042))], dim, .007, 3, lambda co, nr, g, r: co + nr * np.array([.004 * (1 if sin(p[1] * 130) > 0 else 0) * (p[1] < -.02) for p in co])[:, None]), 'foot' + q, 260) for q, s in (('L', 1), ('R', -1))]
# helmets
skin_ = [F.add('inside', ball((.118, .12, .15), dark, at(0, .0, 1.26), seg=20), 'neck', 120, share=.3)]; aven = [F.add('aventail', shell([(1.0, .172, .15, .004), (1.03, .16, .142, .006), (1.09, .135, .13, .008), (1.18, .13, .132, .006)], mail, .006, 9, gather=1.2, seed=2, rows=26, sides=72, wall=.01), 'neck', 380)]
def dome(rx, ry, z0, z1, mat, sharp=1.0, seed=0, cut=None, seg=48, rows=30):
    """a beaten bowl from its rim z0 to the top z1; cut(angle from the front, height) opens it"""
    bm = bmesh.new(); g = []
    for i in range(rows):
        u = i / (rows - 1); k = (1 - u ** (2.2 * sharp)) ** .5; row = []
        for j in range(seg):
            a = j / seg * tau; row.append(bm.verts.new((sin(a) * rx * max(k, .03), -cos(a) * ry * max(k, .03), z0 + (z1 - z0) * u)))
        g.append(row)
    for i in range(rows - 1):
        for j in range(seg):
            a = ((j + .5) / seg * tau + math.pi) % tau - math.pi; z = z0 + (z1 - z0) * (i + .5) / (rows - 1)
            if cut and cut(a, z): continue
            bm.faces.new((g[i][j], g[i][(j + 1) % seg], g[i + 1][(j + 1) % seg], g[i + 1][j]))
    bm.faces.new(g[-1]); loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS'); thicken(bm, .011); return finish(bm, mat, None, seed)
def slit(z, h, w, holes=True): return lambda a, y: (abs(y - z) < h and .06 < abs(a) < w) or (holes and .18 < abs(a) < .75 and 1.13 < y < 1.2 and (int(abs(a) * 11) % 2 == 0) and (int((y - 1.13) * 60) % 2 == 0))
def helm(n, parts, tris=700, share=1.4): return [F.add(n, join(parts), 'head', tris, share=share)]
great = helm('great', [dome(.158, .172, 1.09, 1.45, steel, 1.9, 1, slit(1.3, .014, .95), 72, 44), tube([(sin(a) * .16, -cos(a) * .174, 1.352) for a in [k / 48 * tau for k in range(49)]], .008, brass, sides=7), slab((.29, .012, .018), brass, at(0, -.166, 1.325), cuts=(7, 0, 0), edge=.003)] + riv([(sin(a) * .164, -.178 * cos(a), 1.115) for a in [k / 12 * tau for k in range(12)]]))
sallet = helm('sallet', [dome(.162, .18, 1.215, 1.45, steel, 1.0, 2, slit(1.285, .013, 1.0, False), 72, 34), tube([(sin(a) * .165, -cos(a) * .184 + (.07 * max(0, -cos(a)) ** 2), 1.217 - .035 * max(0, -cos(a)) ** 2) for a in [k / 48 * tau for k in range(49)]], .009, steel, sides=8), tube(curve([(0, -.172, 1.31, 0), (0, -.13, 1.41, 0), (0, 0, 1.462, 0), (0, .12, 1.42, 0), (0, .176, 1.3, 0)], 30)[:, :3].tolist(), .008, brass, sides=7), dome(.138, .15, 1.09, 1.36, dim, 3.0, 5, lambda a, z: abs(a) > 1.5 or z > 1.235, 56, 24)] + riv([(sin(a) * .166, -.186 * cos(a), 1.235) for a in (-1.25, 1.25, -2.2, 2.2)]))
def beak():
    o = dome(.156, .168, 1.1, 1.45, dim, 1.3, 3, slit(1.315, .012, .85), 72, 44)
    for w in o.data.vertices:
        if w.co.y < -.04: w.co.y -= .11 * max(0, 1 - abs(w.co.x) / .12) * max(0, 1 - abs(w.co.z - 1.22) / .11)
    return o
pig = helm('beaked', [beak(), tube([(sin(a) * .158, -cos(a) * .17, 1.105) for a in [k / 40 * tau for k in range(41)]], .009, steel, sides=7)] + [lathe([(.022, 0), (.024, .006), (.012, .012)], brass, at(s * .158, -.0, 1.3, ry=s * 90), sides=14) for s in (-1, 1)])
wing = helm('winged', [dome(.156, .17, 1.18, 1.46, steel, .85, 4, lambda a, z: abs(a) < .62 and z < 1.335 and abs(a) > .09, 72, 34), tube([(sin(a) * .16, -cos(a) * .174, 1.345) for a in [k / 48 * tau for k in range(49)]], .01, brass, sides=7)] + [slab((.085, .012, .125), steel, at(s * .118, -.108, 1.15, rz=s * 52, rx=4), cuts=(2, 0, 3), edge=.012) for s in (-1, 1)])
feathers = [F.add('wings' + q, join([slab((.011, .052, .15 + .014 * i), brass, at(s * (.166 + .003 * i), .02 + .015 * i, 1.325 + .021 * i, rx=-92 + 3.5 * i, ry=s * 4) @ at(0, 0, .08 + .007 * i), cuts=(0, 1, 4), edge=.012, seed=i) for i in range(5)] + [ball((.014, .034, .034), brass, at(s * .164, .02, 1.345), seg=14)]), 'head', 190) for q, s in (('L', 1), ('R', -1))]
def mane(n, tint, length, mat=plume):
    keys = curve([(0, -.05, 1.47, .02), (0, .0, 1.53, .034), (0, .1, 1.53, .042), (0, .2, 1.43, .044), (0, .25, 1.43 - length * .5, .036), (0, .27, 1.43 - length, .012)], 34); return [F.add(n, blob([((r * .55, r, r), (x + .008 * sin(i * .8), y, z)) for i, (x, y, z, r) in enumerate(keys)], mat, .0075, 2, furry(.002, .02, lambda p: 1, 9)), 'head', 330, tint)]
mn = mane('plume', 2, .3); mn2 = mane('crestplume', 1, .12)
kettle = [F.add('kettlehat', join([dome(.15, .162, 1.36, 1.5, steel, 1.0, 6, None, 60, 22), lathe([(.15, .0), (.2, -.018), (.235, -.03), (.238, -.036), (.2, -.028), (.148, -.012)], steel, at(0, 0, 1.365, rx=-4), sides=60)] + riv([(sin(a) * .157, -.168 * cos(a), 1.38) for a in [k / 8 * tau + .3 for k in range(8)]])), 'head', 420)]
coif = [F.add('coif', shell([(.99, .176, .155, .006), (1.02, .164, .146, .008), (1.08, .134, .13, .014), (1.15, .118, .116, .024)], B, .008, 8, gather=1.12, seed=4, rows=24, sides=72, wall=.014), 'chest', 360, 2)]
qb = [F.add('quilt', shell([(.42, .216, .2, 0), (.46, .212, .195, 0), (.56, .192, .177, 0), (.655, .176, .163, -.002), (.76, .184, .17, -.008), (.88, .178, .15, -.004), (.98, .155, .124, 0), (1.05, .11, .1, .004), (1.1, .086, .086, .01)], A, .009, 16, gather=.655, seed=8, wall=.022, swirl=.0), 'coat', 850, 1)]; jerkin = [F.add('jerkin', shell([(.5, .222, .206, 0), (.53, .22, .204, 0), (.655, .198, .184, -.002), (.76, .204, .19, -.008), (.88, .196, .168, -.004), (.965, .174, .144, 0), (1.02, .138, .124, .002)], strapm, .004, 7, gather=.655, seed=9, wall=.014), 'torso', 520)] + buttons(F, 'jb', brass, [(s * .035, -.203 + abs(z - .76) * .1, z) for z in (.7, .78, .86) for s in (-1, 1)])
H = dict(fox=fox(F, 'fox', '#a8703c', '#6f4524', '#d3a068'), bear=bear(F, 'bear', '#6b5a48', '#44372b', '#93806a', '#c9b79a'), otter=otter(F, 'otter'), mouse=mouse(F, 'mouse', '#a08a70', '#6f5c48', '#c9b498'))
cp = cap(F, 'cap', B, 2, 1.375, .125, tall=.07)
base = gamb + skirt + breast + blt + tr + gr
F.figure('great', skin_ + aven + great + mn2 + base + tabard + crest + sl + pau + br + hd + sab, kind='knight')
F.figure('sallet', skin_ + aven + sallet + mn + base + slm + pau2 + br + hd + sab, kind='knight')
F.figure('beaked', skin_ + aven + pig + mn + base + tabard + slm + pau + br + hg + bt, kind='knight')
F.figure('winged', skin_ + aven + wing + feathers + base + crest + sl + pau2 + br + hd + sab, kind='knight')
F.figure('sfox', H['fox'] + qb + coif + sl + br2 + hg + trB + bt + kettle + tail(F, 'fox_t', coatfur('fox_tail', '#a8703c', '#6f4524', '#d3a068', [((0, .52, .26), (.12, .1, .12), '#f0e2c8', .15)]).m, [(0, .12, .58, .035), (0, .22, .52, .06), (0, .33, .42, .08), (0, .43, .33, .08), (0, .51, .28, .05), (0, .56, .27, .015)], 300, .02), kind='squire')
F.figure('sbear', H['bear'] + qb + jerkin + sl + br2 + hg + trB + bt, kind='squire')
F.figure('sotter', H['otter'] + qb + tabard[:0] + coif + sl + hg + trB + bt + blt[:0] + cp, kind='squire')
F.figure('smouse', H['mouse'] + qb + jerkin + coif + sl + hg + trB + bt, kind='squire')
F.done(1024, dist=.95)
