"""The people of Kettleton: dressed animals. A bear in a baker's apron, a rabbit in a shawl, a fox in a waistcoat, a mouse in a long smock and a hedge-grey badger postman."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from dressed import *
reset(); small(); F = Folk('folk_critter', 'biped')
A = cloth('dyeA', GREY).m; B = cloth('dyeB', GREY).m; linen = cloth('linen', '#d9cbae').m; brown = cloth('brown', '#6a5139').m; strapm = leather('strap', '#6f452b').m; boot = wood('boot', '#54371f', '#2c1b10', '#8a6238', bump=.003).m; sole = wood('sole', '#33241a', '#1c130d', '#5a4230', bump=.002).m; brass = iron('brass', '#b98d3c', '#f0cf80', '#5f5a34', rusty=.2, metal=.85).m; tan = wood('tan', '#8a6238', '#4a3018', '#b98d5c', bump=.003).m; canvas = cloth('canvas', '#a08a5c').m; letter = paper('letter')
letter = getattr(letter, 'm', letter)
heads = dict(bear=bear(F, 'bear'), rabbit=rabbit(F, 'rabbit'), fox=fox(F, 'fox'), mouse=mouse(F, 'mouse'))
paws = {k: hands(F, k + '_h', fur(k + '_paw', *c, bump=.004).m) for k, c in dict(bear=('#7a5236', '#4f3422', '#a67a52'), rabbit=('#b9a88f', '#8d7a63', '#dccfb8'), fox=('#3f2c24', '#241813', '#6a4c3c'), mouse=('#c79a8c', '#9c6f62', '#e6c2b4')).items()}
trous = legs(F, 'trousers', brown, 0); trousA = legs(F, 'trousersB', B, 2); bt = boots(F, 'boots', boot, sole, lace=linen); rf = feet(F, 'rabbit_f', PAINTS['rabbit_paw'].m, long=1.25); mf = feet(F, 'mouse_f', PAINTS['mouse_paw'].m)
# a round belly under a shirt, with an apron over it
shirt = [F.add('shirt', shell([(.5, .165, .15, .0), (.56, .178, .165, -.006), (.66, .186, .178, -.016), (.76, .186, .176, -.018), (.88, .178, .152, -.008), (.98, .158, .125, 0), (1.045, .11, .1, .004), (1.1, .082, .082, .01)], A, .007, 11, gather=.6, seed=1), 'torso', 700, 1)]
sl = arms(F, 'sleeve', A, 1, cuff=A); slB = arms(F, 'sleeveB', B, 2, r=(.08, .07, .056), cuff=B, seed=7)
def apron():
    """a sheet of linen that lies on the belly, tied behind, with a pocket and flour on it"""
    bm = bmesh.new(); g = []
    for i in range(46):
        u = i / 45; z = .98 - .7 * u; half = (.4 + .5 * min(1, max(0, (u - .18) / .16)) ** .7 + .16 * max(0, u - .4)); row = []
        for j in range(41):
            v = j / 20 - 1; a = -math.pi / 2 + v * half * 1.35; t = max(0, (.6 - z) / .32); rx = .2 + .05 * t - .045 * max(0, (z - .8) / .2); ry = .193 + .045 * t - .05 * max(0, (z - .8) / .2); f = .011 * t * sin(v * 13 + .8) + .003 * sin(v * 7 + z * 20)
            row.append(bm.verts.new((cos(a) * (rx + f), sin(a) * (ry + f) - .014, z + .012 * sin(v * 2.4) * t)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(40): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    thicken(bm, .008); o = finish(bm, linen, None, 3); P = [o, strap(ring(.7, .196, .186, -.016, 48), .03, linen, .008, 60), tube([(-.075, -.142, .985), (-.1, -.06, 1.06), (-.07, .07, 1.09), (.07, .07, 1.09), (.1, -.06, 1.06), (.075, -.142, .985)], .007, linen, sides=6)]
    P += [slab((.15, .012, .1), linen, at(0, -.232, .52, rx=6), cuts=(6, 0, 4), edge=.004, rough=.003, seed=5)] + [ball((.032, .012, .05), linen, at(s * .03, .185, .67, ry=s * 50), seg=12) for s in (-1, 1)]; return join(P)
ap = [F.add('apron', apron(), 'coat', 820, share=1.2)]
bun = cap(F, 'bakerhat', linen, 0, 1.4, .1, tall=.14, tilt=(-4, 7))
# waistcoat, open at the neck, with buttons; the shirt shows at the arms
vest = [F.add('vest', shell([(.5, .178, .165, .002), (.56, .187, .175, -.006), (.66, .195, .189, -.018), (.76, .195, .187, -.02), (.88, .185, .162, -.01), (.965, .16, .13, .0), (1.02, .118, .108, .004)], B, .006, 8, gather=.6, seed=4, wall=.014), 'torso', 620, 2)] + buttons(F, 'vestb', brass, [(.008, -.203 + abs(z - .72) * .12, z) for z in (.6, .68, .76, .84)])
kerchief = scarf(F, 'neckerchief', A, 1, .1, 1.055, .12)
# long skirt and a knitted shawl
dress = [F.add('dress', shell([(.16, .27, .25, .0), (.2, .262, .245, 0), (.35, .225, .215, 0), (.5, .19, .18, 0), (.6, .165, .158, -.004), (.655, .152, .146, -.006), (.74, .164, .158, -.012), (.86, .17, .146, -.008), (.98, .152, .122, 0), (1.045, .108, .098, .004), (1.1, .08, .08, .01)], A, .02, 10, gather=.655, seed=2, wall=.018), 'coat', 1150, 1)]
def shawl():
    bm = bmesh.new(); g = []
    for i in range(30):
        u = i / 29; row = []
        for j in range(81):
            v = j / 40 - 1; a = -math.pi / 2 + (v * .96 + .04) * math.pi; back = .5 - .5 * cos((v + 1) * math.pi); z = 1.085 - u * (.17 + .15 * back + .09 * (1 - min(1, abs(abs(v) - 1) * 5))) - .02 * abs(sin(a)); r = .1 + .15 * u ** .55 + .018 * max(0, abs(cos(a))) * u + .007 * sin(v * 24 + 3 * u) * u; row.append(bm.verts.new((cos(a) * r * (1.06 if u > .3 else 1), sin(a) * r * .86 + .004 + .004 * v, z)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(80): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    thicken(bm, .013); o = finish(bm, B, None, 5); P = [o]
    e = [tuple(x) for x in curve([(cos(a) * r, sin(a) * r * .86, z) for a, r, z in [(-math.pi / 2 + (v * .96 + .04) * math.pi, .262, 1.075 - (.17 + .15 * (.5 - .5 * cos((v + 1) * math.pi)) + .09 * (1 - min(1, abs(abs(v) - 1) * 5)))) for v in [i / 23 - 1 for i in range(47)]]], 60)]
    for i, p in enumerate(e): P.append(tube([(p[0] * .97, p[1] * .97, p[2] + .01), (p[0] * 1.0, p[1] * 1.0, p[2] - .035 - .008 * (i % 3))], [.0055, .003], B, seed=i, sides=5))
    P.append(lathe([(.02, 0), (.021, .006), (.012, .012)], brass, at(.01, -.142, 1.0, rx=80), sides=18)); return join(P)
sh = [F.add('shawl', shawl(), 'chest spine uarmL uarmR', 1150, 2, share=1.0)]
# long smock with a hood on the back, a satchel of letters
smock = [F.add('smock', shell([(.3, .235, .22, 0), (.34, .228, .214, 0), (.48, .2, .186, 0), (.6, .178, .164, -.004), (.655, .17, .156, -.006), (.76, .18, .166, -.012), (.88, .176, .148, -.008), (.98, .156, .124, 0), (1.045, .11, .1, .004), (1.1, .082, .082, .01)], A, .014, 9, gather=.655, seed=6, wall=.016), 'coat', 950, 1)] + belt(F, 'beltm', strapm, brass, .655, .176, .162)
hoodback = [F.add('hoodback', blob([((.11, .06, .05), (0, .1, 1.05)), ((.07, .05, .07), (0, .13, .99)), ((.06, .06, .035), (.085, .03, 1.075)), ((.06, .06, .035), (-.085, .03, 1.075))], A, .007, 4, lambda co, nr, g, r: co + nr * np.array([.007 * sin(p[2] * 70 + 4 * noise3(p, 9)) for p in co])[:, None]), 'chest', 300, 1)]
def bag():
    P = [slab((.055, .19, .15), tan, at(.255, -.0, .56, ry=-6), cuts=(2, 5, 4), edge=.018, segs=3, rough=.005, seed=2), slab((.014, .196, .1), tan, at(.29, -.0, .598, ry=-8), cuts=(0, 5, 3), edge=.006, seed=3), strap([(.24, .0, .64), (.19, -.115, .76), (.06, -.185, .9), (-.07, -.12, 1.04), (-.1, .03, 1.085), (-.04, .14, 1.0), (.12, .175, .82), (.23, .06, .66)], .03, strapm, .009, 40), lathe([(.012, 0), (.012, .006), (.006, .009)], brass, at(.298, 0, .56, ry=82), sides=12)]
    return join(P + [slab((.012, .1, .1), letter, at(.25 + i * .012, -.02 + i * .03, .65 + .01 * i, rx=8 * i - 6), cuts=(0, 0, 0), edge=.002, rough=0, seed=i) for i in range(3)])
sat = [F.add('satchel', bag(), 'spine hips', 520)]
postcap = cap(F, 'postcap', B, 2, 1.378, .118, tall=.075)
flat_ = cap(F, 'flatcap', tan if False else brown, 0, 1.385, .128, tall=.06, tilt=(-9, -4))
tails = dict(bear=tail(F, 'bear_t', PAINTS['bear_paw'].m, [(0, .15, .58, .045), (0, .19, .59, .05), (0, .21, .6, .035)], 90), fox=tail(F, 'fox_t', coatfur('fox_tail', '#b8602c', '#7f3d1c', '#e09a55', [((0, .52, .26), (.12, .1, .12), '#f0e2c8', .15)]).m, [(0, .12, .58, .035), (0, .22, .52, .06), (0, .33, .42, .085), (0, .43, .33, .085), (0, .51, .28, .055), (0, .56, .27, .015)], 380, .02), mouse=[F.add('mouse_t', tube(curve([(0, .16, .5, 0), (.02, .3, .36, 0), (.08, .42, .2, 0), (.0, .5, .1, 0), (-.1, .53, .13, 0)], 30)[:, :3].tolist(), [.016 * (1 - i / 34) + .003 for i in range(30)], PAINTS['mouse_paw'].m, sides=10), 'tail', 130)])
F.figure('bear', heads['bear'] + paws['bear'] + shirt + sl + ap + bun + trous + bt + tails['bear'])
F.figure('rabbit', heads['rabbit'] + paws['rabbit'] + dress + slB + sh + rf)
F.figure('fox', heads['fox'] + paws['fox'] + shirt + sl + vest + kerchief + trousA + bt + tails['fox'] + flat_)
F.figure('mouse', heads['mouse'] + paws['mouse'] + smock + sl + hoodback + sat + postcap + trous + mf + tails['mouse'])
F.done(1024)
