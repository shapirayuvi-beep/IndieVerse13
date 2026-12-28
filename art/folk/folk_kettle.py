"""The makers of Kettleton (stage C2), eight kinds of townsfolk that live only here: a hedgehog in a potter's leather apron, a cat in evening dress, a goose in a
bonnet and cape, a squirrel in dungarees, a mole in a tram driver's coat, a pig in a cook's pinafore, a tortoise with books and a frog in a striped jersey."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from dressed import *
pi = math.pi; reset(); small(); NOSE = flat('frognose', '#241b19', .3).m; SHINE = flat('tooth', '#f4ead6', .4).m; F = Folk('folk_kettle', 'biped'); F.trim = .88
A = cloth('dyeA', GREY).m; B = cloth('dyeB', GREY).m; linen = cloth('linen', '#d9cbae').m; brown = cloth('brown', '#6a5139').m; strapm = leather('strap', '#6f452b').m; hide = wood('hide', '#7d5334', '#4a2e1c', '#a97a50', bump=.003).m; boot = wood('boot', '#54371f', '#2c1b10', '#8a6238', bump=.003).m; sole = wood('sole', '#33241a', '#1c130d', '#5a4230', bump=.002).m; brass = iron('brass', '#b98d3c', '#f0cf80', '#5f5a34', rusty=.2, metal=.85).m
rub = flat('rubber', '#3d5a4a', .35).m; straw = wood('straw', '#c4a45e', '#8a6c34', '#e4cb8c', bump=.004).m; petal = flat('petal', '#d86a72', .8).m; stripes = cloth('jersey', '#e2d6bd', '#3f5a72', stripes=46).m
# ---------------------------------------------------------------- heads
def hedgehog(n='hog'):
    f = coatfur(n + '_fur', '#b48f6a', '#836245', '#d9bb94', [((0, -.18, 1.2), (.1, .15, .08), '#ecd9b8', .2)]).m; sp = wood(n + '_spine', '#7a6450', '#3a2a20', '#d8c4a0', bump=.003).m
    skull = blob([((.145, .14, .13), (0, .0, 1.262)), ((.055, .11, .046), (0, -.16, 1.222), 5, 0, 0), ((.026, .05, .024), (0, -.25, 1.222)), ((.08, .08, .11), (0, .02, 1.12))] + two([((.06, .07, .055), (.085, -.045, 1.205)), ((.045, .03, .018), (.064, -.1, 1.34), 0, 18, 0), ((.034, .016, .038), (.135, -.02, 1.35), 0, 34, 0)]), f, .006, 5, furry(.003, .008, lambda p: 1.0 if abs(p[0]) > .09 else .1)); Q = []
    for i in range(150):                                                    # a crown of quills, longest at the back
        z = 1 - (i + .5) / 150 * 1.55; a = i * 2.39996; r = math.sqrt(max(0, 1 - z * z)); d = V3((cos(a) * r, sin(a) * r, z))
        if d.y < -.28 - .25 * d.z or (d.y < .1 and d.z < .1): continue
        b = V3((0, .02, 1.275)) + V3((d.x * .14, d.y * .138, d.z * .128)); L = .085 + .035 * max(0, d.y) + .012 * sin(i * 2.7); e = b + (d + V3((0, .55, -.08))).normalized() * L; Q.append(tube([b, b.lerp(e, .6), e], [.0105, .008, .0012], sp, seed=i, sides=4))
    return [F.add(n, skull, 'neck', 1000, share=1.6), F.add(n + '_q', join(Q), 'head', 1050)] + eyes(F, n + '_eye', .066, -.112, 1.285, f, .0215, turn=20) + nose(F, n + '_nose', -.296, 1.23, .023, .019) + mouth(F, n + '_mouth', -.262, 1.196, .032, .007)
def quills():
    sp = PAINTS['hog_spine'].m; P = []
    for i in range(110):
        u = (i * .618) % 1; z = .5 + .56 * (i / 110); a = (.12 + .76 * u) * pi; r = .165 + .02 * sin(z * 7); b = V3((cos(a) * r, sin(a) * (r + .015), z)); e = b + V3((cos(a) * .055, sin(a) * .085, .05)); P.append(tube([b, e], [.011, .0012], sp, seed=i, sides=4))
    return [F.add('hog_back', join(P), 'torso', 700)]
def cat(n='cat'):
    f = coatfur(n + '_fur', '#7d7a80', '#4a484e', '#aaa6aa', [((0, -.17, 1.2), (.075, .13, .065), '#ece6da', .2), ((0, -.06, 1.08), (.08, .14, .09), '#ece6da', .2)]).m; inn = coatfur(n + '_in', '#d8a89c', '#b48378', '#f0cbc0').m
    skull = blob([((.152, .138, .128), (0, .0, 1.275)), ((.034, .045, .028), (0, -.142, 1.236)), ((.022, .03, .016), (0, -.15, 1.192)), ((.072, .078, .11), (0, .02, 1.12))] + two([((.042, .042, .034), (.03, -.148, 1.216)), ((.068, .07, .056), (.085, -.045, 1.215)), ((.048, .03, .017), (.07, -.1, 1.35), 0, 20, 0)]), f, .0058, 5, furry(.0028, .01, lambda p: 1.0 if abs(p[0]) > .1 and p[2] < 1.26 else .15)); gr = flat(n + '_iris', '#9fb35a', .15).m
    return [F.add(n, skull, 'neck', 1300, share=1.7)] + ears(F, n + '_e', f, inn, (.092, .02, 1.36), (.06, .135), (-6, 20, 14), 130, point=2.0, cup=.4) + eyes(F, n + '_eye', .068, -.118, 1.29, f, .027, droop=.34, turn=26, white=gr) + nose(F, n + '_nose', -.186, 1.244, .014, .01) + mouth(F, n + '_mouth', -.184, 1.216, .03, .01) + whiskers(F, n + '_w', .045, -.165, 1.215, .16)
def goose(n='goose'):
    f = coatfur(n + '_fur', '#e9e2d2', '#bdb29c', '#fbf6ea').m; bk = wood(n + '_bill', '#dd8a35', '#9a5418', '#f5b868', bump=.001).m
    skull = blob([((.105, .118, .105), (0, -.01, 1.335)), ((.062, .066, .17), (0, .022, 1.17)), ((.085, .085, .06), (0, .02, 1.05))] + two([((.045, .05, .045), (.052, -.055, 1.31))]), f, .006, 6, furry(.002, .006, lambda p: .5))
    bill = blob([((.05, .055, .034), (0, -.13, 1.325)), ((.042, .06, .018), (0, -.19, 1.312), 6, 0, 0), ((.036, .035, .013), (0, -.24, 1.304), 4, 0, 0), ((.03, .07, .012), (0, -.17, 1.288), 5, 0, 0)], bk, .0042, 4)
    return [F.add(n, skull, 'neck', 1000, share=1.7), F.add(n + '_bill', bill, 'head', 320, share=1.5)] + eyes(F, n + '_eye', .066, -.072, 1.362, f, .019, turn=34, droop=.4)
def squirrel(n='sq'):
    f = coatfur(n + '_fur', '#a2532c', '#6b321a', '#cf8250', [((0, -.17, 1.19), (.085, .14, .07), '#f0dfc4', .18), ((0, -.08, 1.08), (.08, .13, .1), '#f0dfc4', .2)]).m; inn = coatfur(n + '_in', '#d9b090', '#a97b5a', '#f0d3b8').m
    skull = blob([((.135, .138, .128), (0, .0, 1.27)), ((.046, .07, .046), (0, -.142, 1.232)), ((.024, .034, .022), (0, -.17, 1.188)), ((.072, .078, .11), (0, .02, 1.12))] + two([((.066, .066, .062), (.078, -.055, 1.205)), ((.044, .03, .018), (.066, -.092, 1.346), 0, 18, 0)]), f, .006, 5, furry(.003, .012, lambda p: 1.0 if abs(p[0]) > .085 and p[2] < 1.28 else .15))
    tufts = join([tube([(s * .104 + q * .008, .016, 1.47), (s * .118 + q * .02, .024, 1.53), (s * .124 + q * .034, .035, 1.585)], [.012, .008, .001], PAINTS[n + '_fur'].m, seed=q, sides=5) for s in (-1, 1) for q in (-1, 0, 1)]); teeth = join([slab((.012, .007, .022), SHINE, at(s * .007, -.196, 1.18), cuts=(0, 0, 0), edge=.003, rough=0) for s in (-1, 1)])
    return [F.add(n, skull, 'neck', 1250, share=1.7), F.add(n + '_tuft', tufts, 'head', 110), F.add(n + '_teeth', teeth, 'head', 36, fine=True)] + ears(F, n + '_e', f, inn, (.09, .01, 1.36), (.038, .115), (-4, 14, 14), 120, point=2.0) + eyes(F, n + '_eye', .08, -.1, 1.288, f, .0255, turn=24) + nose(F, n + '_nose', -.214, 1.246, .017, .013) + mouth(F, n + '_mouth', -.205, 1.21, .026, .009) + whiskers(F, n + '_w', .045, -.17, 1.212, .1)
def mole(n='mole'):
    f = coatfur(n + '_fur', '#4b4650', '#29262d', '#77707c').m; pk = coatfur(n + '_snout', '#d99a90', '#b06f68', '#f3c4ba').m
    skull = blob([((.155, .155, .135), (0, .015, 1.255)), ((.075, .09, .06), (0, -.13, 1.225)), ((.095, .09, .11), (0, .02, 1.11))] + two([((.07, .07, .055), (.08, -.04, 1.2))]), f, .0065, 6, furry(.0022, .005, lambda p: .6)); sn = blob([((.034, .07, .03), (0, -.22, 1.23)), ((.034, .02, .028), (0, -.285, 1.236)), ((.014, .014, .012), (.017, -.302, 1.236)), ((.014, .014, .012), (-.017, -.302, 1.236))], pk, .0042, 3)
    glasses = join([tube([(s * .066 + cos(a) * .044, -.168 - .01 * abs(cos(a)), 1.292 + sin(a) * .042) for a in [k / 20 * tau for k in range(21)]], .0052, brass, sides=6) for s in (-1, 1)] + [tube([(-.024, -.172, 1.3), (0, -.182, 1.306), (.024, -.172, 1.3)], .005, brass, sides=6)] + [tube([(s * .11, -.16, 1.297), (s * .15, -.06, 1.3), (s * .155, .03, 1.29)], .0045, brass, sides=5) for s in (-1, 1)])
    return [F.add(n, skull, 'neck', 1000, share=1.6), F.add(n + '_sn', sn, 'head', 300, share=1.5), F.add(n + '_gl', glasses, 'head', 420, fine=False)] + eyes(F, n + '_eye', .064, -.148, 1.286, f, .0145, turn=16) + mouth(F, n + '_mouth', -.21, 1.188, .036, .006, mat=SHINE) + whiskers(F, n + '_w', .04, -.24, 1.22, .1)
def pig(n='pig'):
    f = coatfur(n + '_fur', '#e0a898', '#bd7e70', '#f5cdbf').m; inn = coatfur(n + '_in', '#cf8478', '#a65e54', '#eaa89c').m
    skull = blob([((.165, .15, .145), (0, .005, 1.262)), ((.062, .06, .054), (0, -.15, 1.228)), ((.05, .028, .044), (0, -.2, 1.23)), ((.05, .05, .03), (0, -.12, 1.17)), ((.1, .09, .11), (0, .02, 1.11))] + two([((.082, .075, .07), (.09, -.045, 1.198)), ((.05, .03, .018), (.068, -.116, 1.35), 0, 16, 0)]), f, .0065, 6, furry(.0014, .002, lambda p: .5)); nos = join([ball((.011, .008, .016), inn, at(s * .019, -.226, 1.232, rx=8), seg=10) for s in (-1, 1)])
    return [F.add(n, skull, 'neck', 1300, share=1.6), F.add(n + '_nos', nos, 'head', 50, fine=True)] + ears(F, n + '_e', f, inn, (.105, -.005, 1.365), (.064, .13), (58, 16, 18), 130, point=2.0, cup=.3) + eyes(F, n + '_eye', .07, -.132, 1.297, f, .019) + mouth(F, n + '_mouth', -.19, 1.166, .045, .012)
def tortoise(n='tor'):
    f = coatfur(n + '_skin', '#8d9464', '#5c6340', '#b9be8c', [((0, -.14, 1.18), (.09, .12, .06), '#c8c79a', .25)]).m; sh = wood(n + '_shell', '#7a5a36', '#3f2c1a', '#b08a56', bump=.01).m; rim = wood(n + '_rim', '#a88654', '#6a5030', '#d0b07c', bump=.006).m
    skull = blob([((.112, .125, .1), (0, -.01, 1.285)), ((.07, .06, .052), (0, -.12, 1.262)), ((.058, .05, .026), (0, -.11, 1.212)), ((.068, .072, .15), (0, .025, 1.14))] + two([((.04, .035, .03), (.058, -.09, 1.33))]), f, .006, 5, lambda co, nr, g, r: co + nr * np.array([.0035 * abs(noise3(p, 26)) + .004 * max(0, sin(p[2] * 90)) * (p[2] < 1.18) for p in co])[:, None])
    dome = [ball((.25, .15, .33), sh, at(0, .15, .78, rx=-4), 1, 26, .006), tube([(cos(a) * .255, .125 + .012 * sin(a * 9), .78 + sin(a) * .335) for a in [k / 40 * tau for k in range(41)]], .024, rim, sides=8)] + [tube([(x + cos(a) * r, .15 + .15 * math.sqrt(max(0, 1 - ((x + cos(a) * r) / .25) ** 2 - ((z - .78 + sin(a) * r) / .33) ** 2)) + .004, z + sin(a) * r) for a in [k / 6 * tau for k in range(7)]], .009, rim, sides=5) for x, z, r in ((0, .78, .1), (0, .97, .085), (0, .59, .085), (.14, .88, .075), (-.14, .88, .075), (.14, .68, .075), (-.14, .68, .075))]
    gl = join([tube([(s * .056 + cos(a) * .036, -.158, 1.292 + sin(a) * .03) for a in [k / 18 * tau for k in range(19)]], .0045, brass, sides=6) for s in (-1, 1)] + [tube([(-.02, -.16, 1.296), (.02, -.16, 1.296)], .0045, brass, sides=5)] + [tube([(s * .092, -.15, 1.296), (s * .118, -.03, 1.31)], .004, brass, sides=5) for s in (-1, 1)])
    return [F.add(n, skull, 'neck', 900, share=1.6), F.add(n + '_sh', join(dome), 'torso', 900), F.add(n + '_gl', gl, 'head', 330)] + eyes(F, n + '_eye', .062, -.098, 1.312, f, .02, turn=26, droop=.2) + mouth(F, n + '_mouth', -.172, 1.236, .045, -.004)
def frog(n='frog'):
    f = coatfur(n + '_skin', '#6f8f4a', '#45602c', '#a3bf74', [((0, -.12, 1.17), (.17, .16, .075), '#d9dcae', .2)]).m; am = flat(n + '_iris', '#d9a33a', .12).m
    skull = blob([((.175, .15, .095), (0, .0, 1.24)), ((.13, .08, .05), (0, -.11, 1.222)), ((.12, .1, .045), (0, -.08, 1.18)), ((.09, .085, .09), (0, .02, 1.11))] + two([((.055, .055, .055), (.09, -.045, 1.33))]), f, .0065, 6, lambda co, nr, g, r: co + nr * np.array([.003 * max(0, noise3(p, 34)) for p in co])[:, None])
    lips = line([(-.155, -.07, 1.216), (-.09, -.158, 1.202), (0, -.184, 1.206), (.09, -.158, 1.202), (.155, -.07, 1.216)], .0045, NOSE); nos = join([ball((.006, .004, .004), NOSE, at(s * .022, -.18, 1.25), seg=8) for s in (-1, 1)])
    return [F.add(n, skull, 'neck', 1000, share=1.6), F.add(n + '_lip', lips, 'head', 120), F.add(n + '_nos', nos, 'head', 24, fine=True)] + eyes(F, n + '_eye', .092, -.082, 1.352, f, .031, turn=30, droop=.45, white=am)
H = dict(hog=hedgehog(), cat=cat(), goose=goose(), sq=squirrel(), mole=mole(), pig=pig(), tor=tortoise(), frog=frog())
paw = lambda who, *c, **kw: hands(F, who + '_h', fur(who + '_paw', *c, bump=.003).m, tris=260, **kw)
P_ = dict(hog=paw('hog', '#b48f6a', '#836245', '#d9bb94', k=.95), cat=paw('cat', '#ece6da', '#bfb7a8', '#fffaf0', k=.88), goose=paw('goose', '#e9e2d2', '#bdb29c', '#fbf6ea', fingers=3), sq=paw('sq', '#8a4526', '#5a2a16', '#b56d42', k=.9), mole=paw('mole', '#d99a90', '#b06f68', '#f3c4ba', k=1.28, furred=False), pig=paw('pig', '#e0a898', '#bd7e70', '#f5cdbf', k=1.05, fingers=3, furred=False), tor=paw('tor', '#8d9464', '#5c6340', '#b9be8c', k=1.05, fingers=3, furred=False), frog=paw('frog', '#6f8f4a', '#45602c', '#a3bf74', k=1.12, fingers=3, furred=False))
# ---------------------------------------------------------------- clothes: every build its own
def body(n, keys, m, tint, tris=620, folds=.007, waves=11, gather=.6, seed=1, bones='torso', wall=.016): return [F.add(n, shell(keys, m, folds, waves, gather=gather, seed=seed, wall=wall), bones, tris, tint)]
sl = arms(F, 'sleeve', A, 1, cuff=A); slB = arms(F, 'sleeveB', B, 2, r=(.086, .076, .06), cuff=B, seed=7); roll_ = arms(F, 'rolled', linen, 0, r=(.08, .07, .062), end=.76, cuff=linen, seed=5); puff = arms(F, 'puff', A, 1, r=(.105, .08, .054), cuff=linen, seed=8); jer = arms(F, 'jersleeve', stripes, 0, r=(.074, .066, .058), cuff=stripes, seed=9)
tr = legs(F, 'trousers', brown, 0); trB = legs(F, 'trousersB', B, 2, r=(.112, .098, .09)); bt = boots(F, 'boots', boot, sole, lace=linen); well = boots(F, 'wellies', rub, sole, k=1.12, high=.1); of = feet(F, 'goose_f', PAINTS['goose_bill'].m, long=1.35); cf = feet(F, 'cat_f', PAINTS['cat_paw'].m)
stout = [(.46, .2, .185, .0), (.53, .222, .21, -.012), (.64, .232, .226, -.026), (.76, .222, .208, -.024), (.88, .198, .168, -.01), (.98, .165, .13, 0), (1.045, .114, .102, .004), (1.1, .084, .084, .01)]; slim = [(.5, .15, .135, 0), (.56, .158, .145, 0), (.66, .158, .148, -.004), (.76, .164, .152, -.008), (.88, .166, .14, -.004), (.98, .15, .12, 0), (1.045, .106, .096, .004), (1.1, .08, .08, .01)]
wide = lambda keys, k, a=0.0, b=9.0: [(z, rx + k, ry + k, cy) for z, rx, ry, cy in keys if a <= z <= b]
hogshirt = body('hogshirt', stout, linen, 0)
def leatherapron():
    bm = bmesh.new(); g = []
    for i in range(36):
        u = i / 35; z = .97 - .62 * u; half = .34 + .62 * min(1, max(0, (u - .16) / .12)) ** .8; row = []
        for j in range(31):
            v = j / 15 - 1; a = -pi / 2 + v * half * 1.2; t = min(1, max(0, (.98 - z) / .3)); rx = .172 + .068 * t; ry = .152 + .098 * t; row.append(bm.verts.new((cos(a) * rx, sin(a) * ry - .024 * t, z)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(30): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    thicken(bm, .011); return join([finish(bm, hide, None, 3), strap(ring(.69, .238, .234, -.026, 48), .032, strapm, .009, 56), slab((.2, .014, .11), hide, at(0, -.262, .52, rx=4), cuts=(4, 0, 2), edge=.005, seed=5), tube([(-.08, -.16, .97), (-.1, -.05, 1.06), (-.06, .08, 1.085), (.06, .08, 1.085), (.1, -.05, 1.06), (.08, -.16, .97)], .009, strapm, sides=6)] + [tube([(x, -.275, .5), (x + .01, -.285, .64)], .008, straw, sides=6) for x in (-.05, .0, .045)])
lap = [F.add('leatherapron', leatherapron(), 'coat', 620, share=1.1)]; neck = scarf(F, 'neckerchief', B, 2, .112, 1.05, .12)
gown = body('gown', [(.1, .3, .285, .02), (.14, .29, .275, .018), (.3, .222, .212, .006), (.46, .172, .166, 0), (.58, .148, .142, 0), (.655, .134, .128, -.002), (.75, .148, .142, -.008), (.86, .156, .134, -.006), (.95, .144, .112, 0), (.99, .13, .1, .002)], A, 1, 1050, .02, 9, .655, 2, 'coat', .018)
glim = [F.add('sash', join([strap(ring(.66 + .013 * k, .147, .141, -.002, 48), .036, B, .012, 56, .002) for k in (-1, 1)] + [ball((.05, .026, .04), B, at(s * .05, .16, .67, ry=s * 24), seg=14) for s in (-1, 1)] + [slab((.055, .012, .36), B, at(s * .035, .19, .48, rx=-9, ry=s * 5), cuts=(3, 0, 7), edge=.004, bend=.01, seed=2) for s in (-1, 1)]), 'coat', 420, 2), F.add('pearls', join([ball((.0115,) * 3, linen, at(cos(a) * .098, sin(a) * .09 - .004, 1.035 - .025 * max(0, -sin(a))), seg=8) for a in [k / 24 * tau for k in range(24)]]), 'chest', 380, fine=True)]
plume = [F.add('toque', join([lathe([(.0, .13), (.07, .125), (.085, .06), (.078, .0), (.0, .0)], B, at(.045, .0, 1.375, ry=16, rx=-6), sides=28), tube([(.1, .01, 1.42), (.16, .03, 1.52), (.15, .07, 1.62), (.08, .1, 1.66)], [.012, .026, .022, .003], A, sides=8)]), 'head', 300, 2)]
gdress = body('gdress', [(.14, .29, .27, .015), (.18, .283, .264, .014), (.36, .25, .24, .008), (.52, .222, .215, 0), (.62, .198, .19, -.006), (.68, .19, .182, -.008), (.78, .194, .184, -.012), (.9, .176, .15, -.004), (.98, .15, .12, 0), (1.05, .1, .09, .004)], A, 1, 950, .018, 10, .68, 4, 'coat', .018)
cape = body('cape', [(.68, .345, .235, .01), (.72, .34, .232, .01), (.82, .31, .212, .008), (.93, .25, .172, .004), (1.0, .185, .132, .004), (1.05, .116, .1, .006), (1.09, .098, .092, .01)], B, 2, 700, .012, 13, .99, 6, 'chest spine uarmL uarmR', .014)
def bonnet():
    bm = bmesh.new(); g = []
    for i in range(18):
        u = i / 17; row = []
        for j in range(33): a = (-.08 + 1.16 * j / 32) * pi; r = .118 + .055 * (1 - u) ** 2; row.append(bm.verts.new((cos(a) * r, -.09 + .215 * u, 1.335 + sin(a) * r * (1 - .25 * u * u))))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(32): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    thicken(bm, .009); return join([finish(bm, straw, None, 2), ball((.1, .045, .088), straw, at(0, .122, 1.36), seg=16), ball((.042, .018, .03), B, at(.03, -.1, 1.205, ry=24), seg=12), ball((.042, .018, .03), B, at(-.035, -.1, 1.205, ry=-24), seg=12)] + [ball((.026, .02, .024), petal, at(.1 + .02 * sin(k * 3), -.03 + .045 * k, 1.445 - .012 * k), seg=10) for k in range(3)] + [tube([(s * .118, -.06, 1.33), (s * .085, -.08, 1.24), (0, -.095, 1.2)], .0085, B, sides=5) for s in (-1, 1)])
bon = [F.add('bonnet', bonnet(), 'head', 620)]
sqshirt = body('sqshirt', slim, linen, 0)
def dungarees():
    top = shell([(.46, .176, .166, 0), (.53, .182, .172, 0), (.64, .174, .166, -.004), (.7, .172, .164, -.006)], B, .006, 8, gather=.6, seed=6, wall=.014); bib = slab((.2, .016, .2), B, at(0, -.176, .8, rx=-5), cuts=(4, 0, 4), edge=.006, rough=.003, seed=2)
    return join([top, bib, slab((.1, .012, .075), B, at(0, -.19, .8, rx=-5), cuts=(2, 0, 2), edge=.004, seed=3)] + [strap([(s * .085, -.172, .88), (s * .11, -.1, 1.0), (s * .1, .02, 1.055), (s * .06, .13, .95), (s * .03, .165, .72)], .032, B, .009, 30) for s in (-1, 1)] + [lathe([(.013, 0), (.013, .006), (.004, .009)], brass, at(s * .083, -.186, .876, rx=86), sides=12) for s in (-1, 1)])
dun = [F.add('dungarees', dungarees(), 'torso', 760, 2)]; tools = belt(F, 'toolbelt', strapm, brass, .6, .186, .176) + [F.add('pouches', join([slab((.085, .05, .1), hide, at(s * .165, -.09, .56, rz=s * 52), cuts=(2, 1, 2), edge=.012, segs=2, seed=2) for s in (-1, 1)] + [tube([(.18, -.1, .58), (.19, -.105, .7)], .011, straw, sides=6), tube([(-.175, -.1, .58), (-.185, -.11, .68)], .008, brass, sides=6)]), 'hips', 260)]
gog = [F.add('goggles', join([tube([(s * .058 + cos(a) * .036, -.098 - .02, 1.372 + sin(a) * .03) for a in [k / 18 * tau for k in range(19)]], .011, brass, sides=7) for s in (-1, 1)] + [strap(ring(1.37, .148, .15, .012, 44), .026, strapm, .008, 44)]), 'head', 380)]
bush = tail(F, 'sq_t', coatfur('sq_tail', '#a2532c', '#6b321a', '#d99060', [((0, .42, 1.12), (.2, .16, .13), '#e8c49a', .3)]).m, [(0, .12, .58, .04), (0, .25, .56, .08), (0, .34, .7, .115), (0, .35, .88, .125), (0, .33, 1.04, .115), (0, .4, 1.15, .085), (0, .47, 1.12, .04)], 460, .024)
coat = body('drivercoat', [(.3, .262, .25, 0), (.34, .256, .244, 0), (.5, .234, .224, -.004), (.62, .218, .21, -.012), (.7, .216, .206, -.016), (.8, .212, .194, -.014), (.9, .194, .16, -.006), (.98, .166, .13, 0), (1.05, .12, .108, .004), (1.1, .1, .1, .01)], A, 1, 1000, .012, 8, .66, 3, 'coat', .018); cbut = buttons(F, 'coatb', brass, [(s * .06, y, z) for s in (-1, 1) for y, z in ((-.226, .62), (-.224, .71), (-.212, .8), (-.182, .89))], .0155); cbelt = belt(F, 'coatbelt', strapm, brass, .645, .224, .216, -.014)
drivercap = cap(F, 'drivercap', A, 1, 1.355, .138, tall=.075, tilt=(-8, 0)) + [F.add('badge', join([lathe([(.024, 0), (.026, .005), (.01, .01), (0, .01)], brass, at(0, -.145, 1.405, rx=80), sides=16), tube([(.066, -.14, .8), (.03, -.225, .7), (-.02, -.23, .69)], .005, brass, sides=5)]), 'head', 90, fine=True)]
pdress = body('pdress', [(.15, .305, .29, 0), (.19, .298, .284, 0), (.36, .262, .252, 0), (.5, .24, .232, -.006), (.6, .226, .222, -.014), (.68, .222, .218, -.018), (.78, .226, .214, -.02), (.88, .204, .172, -.008), (.98, .166, .13, 0), (1.045, .118, .104, .004), (1.1, .09, .09, .01)], A, 1, 950, .018, 11, .67, 5, 'coat', .018)
def pinafore():
    bm = bmesh.new(); g = []
    for i in range(40):
        u = i / 39; z = .96 - .72 * u; half = .36 + .7 * min(1, max(0, (u - .2) / .12)) ** .7; row = []
        for j in range(41):
            v = j / 20 - 1; a = -pi / 2 + v * half * 1.25; t = min(1, max(0, (.98 - z) / .2)); lo = max(0, (.6 - z) / .36); rx = .176 + .058 * t + .05 * lo; ry = .15 + .082 * t + .05 * lo; f = .012 * lo * sin(v * 15); row.append(bm.verts.new((cos(a) * (rx + f), sin(a) * (ry + f) - .018 * t, z)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(40): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    thicken(bm, .008); return join([finish(bm, linen, None, 3), strap(ring(.69, .232, .228, -.018, 48), .036, linen, .009, 56)] + [strap([(s * .075, -.158, .95), (s * .13, -.08, 1.02), (s * .12, .06, 1.03), (s * .05, .17, .86), (s * .02, .2, .7)], .045, linen, .008, 30, .004) for s in (-1, 1)] + [ball((.055, .02, .038), linen, at(s * .05, .225, .69, ry=s * 26), seg=12) for s in (-1, 1)] + [ball((.02, .006, .016), petal, at(x, -.262, z), seg=8) for x, z in ((.06, .42), (-.09, .5), (-.02, .36))])
pin = [F.add('pinafore', pinafore(), 'coat', 900, share=1.1)]
ksc = [F.add('headscarf', join([lathe([(.168, -.02), (.172, .02), (.15, .085), (.09, .13), (0, .142)], B, at(0, .025, 1.33, rx=-14), sides=36, rough=.006), ball((.05, .02, .028), B, at(.055, -.115, 1.415, ry=-32), seg=12), ball((.05, .02, .028), B, at(-.055, -.115, 1.415, ry=32), seg=12), ball((.022, .02, .022), B, at(0, -.125, 1.4), seg=10)]), 'head', 420, 2)]
tshirt = body('tshirt', slim, linen, 0); tvest = [F.add('tvest', shell([(.34, .206, .19, 0), (.38, .2, .186, 0), (.52, .186, .172, 0), (.66, .178, .166, -.006), (.78, .184, .172, -.01), (.9, .174, .148, -.004), (.97, .15, .118, 0), (1.01, .124, .104, .004)], A, .007, 8, gather=.6, seed=4, wall=.014), 'coat', 640, 1)] + buttons(F, 'tvestb', brass, [(.006, y, z) for y, z in ((-.182, .56), (-.184, .66), (-.19, .76), (-.176, .86))]); bow = [F.add('bowtie', join([ball((.042, .016, .026), B, at(s * .042, -.118, 1.035, ry=s * 12), seg=14) for s in (-1, 1)] + [ball((.015, .015, .016), B, at(0, -.124, 1.035), seg=10)]), 'chest', 150, 2)]
bookstrap = [F.add('books', join([slab((.17, .1, .035), m, at(-.27, -.02, .47 + .037 * i, rz=6 * (-1) ** i), cuts=(0, 0, 0), edge=.005, seed=i) for i, m in enumerate((brown, B, linen))] + [tube([(-.27, -.075, .45), (-.27, -.075, .57), (-.262, -.02, .7), (-.27, .035, .57), (-.27, .035, .45)], .006, strapm, sides=5)]), 'hips', 200)]
jersey = body('jersey', wide(stout, -.008), stripes, 0, 620, .005); braces = [F.add('braces', join([strap([(s * .1, -.225, .66), (s * .11, -.18, .86), (s * .115, -.05, 1.02), (s * .09, .1, 1.0), (s * .05, .19, .8), (s * .04, .205, .64)], .03, strapm, .009, 34) for s in (-1, 1)]), 'torso', 260)]; sou = cap(F, 'boatcap', B, 2, 1.36, .118, tall=.07, tilt=(-4, 12)); fsc = scarf(F, 'frogscarf', A, 1, .13, 1.045, .2, 5)
F.figure('hog', H['hog'] + P_['hog'] + hogshirt + roll_ + quills() + lap + neck + tr + bt)
F.figure('cat', H['cat'] + P_['cat'] + gown + slB + glim + plume + cf + tail(F, 'cat_t', PAINTS['cat_fur'].m, [(0, .16, .5, .032), (.02, .3, .4, .034), (.08, .42, .46, .034), (.1, .46, .62, .032), (.05, .46, .76, .026)], 200, .004))
F.figure('goose', H['goose'] + P_['goose'] + gdress + sl + cape + bon + of)
F.figure('squirrel', H['sq'] + P_['sq'] + sqshirt + roll_ + dun + tools + gog + trB + bt + bush)
F.figure('mole', H['mole'] + P_['mole'] + coat + sl + cbut + cbelt + drivercap + tr + bt)
F.figure('pig', H['pig'] + P_['pig'] + pdress + puff + pin + ksc + bt)
F.figure('tortoise', H['tor'] + P_['tor'] + tshirt + slB + tvest + bow + bookstrap + tr + bt)
F.figure('frog', H['frog'] + P_['frog'] + jersey + jer + braces + fsc + sou + trB + well)
F.done(2048)
