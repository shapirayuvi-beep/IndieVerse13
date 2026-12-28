"""What stands inside the places of Kettleton (stage C2): each has things no other place has. Everything stands on z 0 with its front to -Y; what belongs on a
wall has its back at y 0."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
exec(compile(open(os.path.join(HERE, 'kettle_wares.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- the bracket')[0].replace("os.path.join(HERE, 'kettle_street.py')", "os.path.join(HERE, 'kettle_street.py')"), 'kettle_wares.py', 'exec'))
SHELF = globals().get('SHELF', False); R = random.Random(5); jamr, jama, jamp = clay('jamr', '#a3263a', .9).m, clay('jama', '#c9762a', .9).m, clay('jamp', '#5a2f58', .9).m; brk = stone('brk', '#9a5b45', '#5d3428', '#c58a6c', mossy=False, bump=.012).m; dark = flat('dark', '#17110e', .95).m; velvet = cloth('velvet', '#7c2430').m; clayw = clay('wetclay', '#9b7a63', .35).m; bisc = clay('bisc', '#c98f6d', .05).m; mint = clay('mint', '#9cc2b0', .8).m
shelf = lambda w, d, zs, h, mat=oak, seed=0, back=True: [beam(w, d, .05, mat, 0, -d / 2, z, seed + i) for i, z in enumerate(zs)] + [beam(.07, d + .02, h, tim, s * w / 2, -d / 2, 0, seed + 7) for s in (-1, 1)] + ([box(w, .03, h, tim, 0, -.02, 0, seed + 9)] if back else []) + [beam(w + .2, d + .08, .08, tim, 0, -d / 2, h, seed + 8)]
SEG = 12 if SHELF else 18
def loaf(x, y, z, k=0, s=1.0, rz=0):
    M = at(x, y, z, rz=rz)
    if k == 0: return [ball((.19 * s, .12 * s, .1 * s), crust, M @ at(0, 0, .08 * s), k, SEG, .01)] + [tube([M @ V3((-.1 * s + .1 * s * i - .03, -.07 * s, .155 * s)), M @ V3((-.1 * s + .1 * s * i + .03, .07 * s, .155 * s))], .012 * s, page, sides=4) for i in range(3)]
    if k == 1: return [ball((.13 * s, .13 * s, .09 * s), crust, M @ at(0, 0, .07 * s), k, SEG, .01)] + [tube([M @ V3((-.08 * s, 0, .15 * s)), M @ V3((.08 * s, 0, .15 * s))], .012, page, sides=4)]
    if k == 2: return [tube([M @ V3((-.3 * s, 0, .05)), M @ V3((0, .01, .06)), M @ V3((.3 * s, 0, .05))], [.03, .055, .03], crust, sides=SEG - 4)]
    return [ring(.1 * s, .038 * s, crust, M @ at(0, 0, .04), k, 18, 9)]
V3 = globals().get('V3') or (lambda p: V(p))
def basket(M, r=.24, h=.22): return [lathe([(0, 0), (r * .8, 0), (r, h), (r * .93, h), (r * .75, .03), (0, .03)], rope, M, 1, 24, .004), ring(r, .02, rope, M @ at(0, 0, h), 1, 24, 6)]
def pottery(x, y, z, k, c, s=1.0): pr = ([(.0, 0), (.09, 0), (.16, .15), (.12, .28), (.08, .32), (.11, .36), (0, .36)], [(0, 0), (.08, 0), (.17, .1), (.18, .14), (.15, .13), (0, .05)], [(0, 0), (.1, 0), (.11, .2), (.1, .21), (.09, .2), (0, .05)], [(0, 0), (.12, 0), (.15, .22), (.06, .34), (.06, .46), (.08, .5), (0, .5)])[k % 4]; return lathe([(a * s, b * s) for a, b in pr], c, at(x, y, z), k, 12)
def jar(x, y, z, c, lid, s=1.0): return [lathe([(0, 0), (.085 * s, 0), (.095 * s, .02), (.095 * s, .17 * s), (.07 * s, .2 * s), (0, .2 * s)], c, at(x, y, z), 1, 10), lathe([(.09 * s, .185 * s), (.1 * s, .2 * s), (.075 * s, .235 * s), (0, .24 * s)], lid, at(x, y, z), 2, 10)]
# ---------------------------------------------------------------- bakery
P = []
for z in range(9):
    for i in range(8):
        x = -1.75 + .5 * i + (.25 if z % 2 else 0)
        if x > 1.75 or (abs(x) < .95 and .6 < z * .32 < 2.1): continue
        P.append(slab((.48, 1.5, .3), brk, at(x, -.75, .16 + .32 * z), z * 9 + i, (0, 0, 0), .025, .01, segs=1))
P += arch(.78, .86, .72, .5, .3, brk, at(0, -1.32, .55), 3, 11) if False else [slab((.3, .36, .3), brk, at(cos(a) * .98, -1.4, 1.12 + sin(a) * .92, ry=90 - math.degrees(a)), i, (0, 0, 0), .025, .01, segs=1) for i, a in enumerate(np.linspace(0, pi, 9))]
P += [slab((3.9, 1.0, .14), st2, at(0, -1.25, .6), 2, (3, 0, 0), .03), slab((4.1, 1.7, .16), tim, at(0, -.8, 2.98), 3, (2, 0, 0), .03), box(1.7, .1, 1.5, dark, 0, -.12, .67), slab((1.6, 1.2, .06), dark, at(0, -.75, .69), 1, (0, 0, 0), .0), slab((1.5, 1.2, 2.2), brk, at(0, -.62, 4.1), 5, (0, 0, 0), .04, .02)] + [tube([(-.5 + .3 * i, -.9, .78), (-.3 + .3 * i, -.4, .84)], .07, tim, sides=6) for i in range(3)] + [tube([(1.55, -1.55, .7), (1.75, -1.45, 2.6)], .03, oak, sides=6), slab((.36, .03, .5), oak, at(1.77, -1.45, 2.75, ry=5), 3, (0, 0, 0), .01)]
add('kr_oven', P)
P = shelf(2.6, .5, (.35, .95, 1.55, 2.15), 2.6)
for j, z in enumerate((.4, 1.0, 1.6, 2.2)):
    for i in range(5): P += loaf(-1.0 + .5 * i, -.26, z, (i * 2 + j) % 4, 1.05, R.uniform(-20, 20))
add('kr_bread', P)
P = [beam(3.4, .9, .07, oak, 0, 0, .98, 1), bar(3.3, .8, .94, tim, 0, .02, .02, 2, .02, segs=1)] + [slab((.72, .03, .62), oak, at(-1.24 + .83 * i, -.41, .5), i, (0, 0, 0), .02) for i in range(4)]
add('kr_counter', P)
P = [q for i, (x, k) in enumerate(((-.62, 1), (0, 3), (.62, 2))) for q in basket(at(x, 0, 0), .28, .2) + [o for j in range(4) for o in loaf(x + .1 * cos(j * 1.7), .1 * sin(j * 1.7), .12 + .04 * j, k, .8, 50 * j)]] ; add('kr_baskets', P)
P = [beam(2.2, 1.2, .1, oak, 0, 0, .86, 1)] + [bar(.12, .12, .86, tim, x, y, 0, 2, .015, segs=1) for x in (-.95, .95) for y in (-.45, .45)] + [ball((.3, .22, .11), page, at(-.4, 0, 1.03), 1, 14, .02), ball((.13, .13, .08), page, at(.15, -.2, 1.02), 2, 10, .01), ball((.13, .13, .08), page, at(.45, -.15, 1.02), 3, 10, .01), tube([(.0, .28, 1.02), (.7, .32, 1.02)], .055, oak, sides=8), tube([(-.12, .27, 1.02), (.82, .33, 1.02)], .022, oak, sides=6), lathe([(0, 0), (.13, 0), (.2, .16), (.18, .16), (0, .05)], crm, at(.82, -.2, .96), 1, 14)] + [lathe([(.24, 0), (.27, .3), (.2, .55), (.07, .62), (.1, .7), (0, .7)], page, at(-.7, .1, 0), 1, 12, .02)]
add('kr_dough', P)
# ---------------------------------------------------------------- potter
P = [bar(1.0, .9, .1, oak, 0, 0, .62, 1, .02, segs=1)] + [bar(.1, .1, .64, tim, x, y, 0, 2, .012, segs=1) for x in (-.42, .42) for y in (-.36, .36)] + [lathe([(0, .1), (.5, .1), (.52, .13), (.5, .19), (0, .19)], tim, None, 1, 24), lathe([(.04, .19), (.04, .74), (0, .74)], fe, None, 1, 8), slab((.75, .34, .06), oak, at(0, .78, .56), 1, (0, 0, 0), .02)] + [tube([(s * .28, .8, .56), (s * .34, .9, 0)], .03, tim, sides=6) for s in (-1, 1)]; add('kr_wheel', P)
add('kr_wheelhead', [lathe([(0, 0), (.3, 0), (.31, .025), (.3, .05), (0, .05)], tim, None, 1, 22)])
add('kr_clay0', [lathe([(0, 0), (.17, 0), (.19, .06), (.15, .15), (.06, .19), (0, .19)], clayw, None, 1, 32, .003)])
add('kr_clay1', [lathe([(0, 0), (.13, 0), (.17, .08), (.19, .2), (.175, .22), (.15, .1), (0, .05)], clayw, None, 1, 32, .002)])
add('kr_clay2', [lathe([(0, 0), (.1, 0), (.18, .14), (.17, .26), (.1, .36), (.13, .43), (.115, .43), (.08, .36), (0, .3)], clayw, None, 1, 32, .002)])
P = shelf(2.6, .5, (.3, .95, 1.6), 2.3, back=False) + [strut((-1.3, .1), (1.3, 2.2), .06, tim, 1)]
for j, z in enumerate((.35, 1.0, 1.65)):
    for i in range(6): P.append(pottery(-1.05 + .42 * i, -.25, z, i * 3 + j, (bisc, clayb, teal, bisc, crm, blu)[(i * 2 + j) % 6], 1.0))
add('kr_pots', P)
P = [lathe([(0, 0), (.95, 0), (1.05, .5), (1.0, 1.3), (.7, 1.95), (.3, 2.25), (.26, 3.2), (0, 3.2)], brk, None, 1, 32, .012)] + [slab((.24, .22, .22), st2, at(cos(a) * .5, -.98, .85 + sin(a) * .5, ry=90 - math.degrees(a)), i, (0, 0, 0), .02) for i, a in enumerate(np.linspace(0, pi, 7))] + [slab((.8, .1, .82), dark, at(0, -.96, .62), 1, (0, 0, 0), 0)] + [ring(1.06 - .02 * i, .03, fe, at(0, 0, .3 + .85 * i), i, 22, 5) for i in range(2)]; add('kr_kiln', P)
# ---------------------------------------------------------------- knitting shop
P = [box(2.7, .03, 2.8, tim, 0, -.02, 0, 1)] + [beam(.05, .42, 2.8, oak, -1.32 + .66 * i, -.22, 0, i) for i in range(5)] + [beam(2.7, .42, .05, oak, 0, -.22, z, int(z * 7)) for z in (.05, .6, 1.15, 1.7, 2.25, 2.8)]
for j in range(5):
    for i in range(4):
        c = (cloths + fl)[(i * 3 + j * 2 + i * j) % len(cloths + fl)]
        for k in range(3): x, y, z = -.99 + .66 * i + (-.15, .15, 0)[k], -.25 - .03 * k, .1 + .55 * j + (.14, .14, .34)[k]; P += [ball((.145, .13, .14), c, at(x, y, z), k + i, 9, .01), ring(.142, .012, c, at(x, y, z, rx=60 * k + 20, ry=40), 1, 8, 3)]
add('kr_yarns', P)
P = [ball((1.0, 1.0, 1.0), cloths[2], at(0, 0, 1.0), 1, 36, .01)] + [ring(1.0, .05, (cloths[2], cloths[1], cloths[2], fl[0])[i % 4], at(0, 0, 1.0, rx=17 * i + 5, ry=41 * i, rz=13 * i), i, 26, 5) for i in range(16)]; add('kr_ball', P)
P = [bar(.09, .09, 1.9, tim, s * .75, 0, 0, 1, .012, segs=1) for s in (-1, 1)] + [bar(.1, .7, .08, tim, s * .75, 0, 0, 1, .012, segs=1) for s in (-1, 1)] + [tube([(-.82, 0, z), (.82, 0, z)], .05, oak, sides=8) for z in (.5, 1.75)] + [sheet(lambda u, v: (-.6 + 1.2 * u, .01 * sin(v * 30), .52 + .75 * v), cloths[0], None, 1, 6, 8, .015)] + [tube([(-.58 + .06 * i, 0, 1.25), (-.58 + .06 * i, 0, 1.75)], .007, (crm, red, blu)[i % 3], sides=3) for i in range(20)] + [slab((1.3, .05, .1), oak, at(0, -.03, 1.3), 1, (0, 0, 0), .01)]; add('kr_loom', P)
# ---------------------------------------------------------------- toys
def horse(M, k, c1, c2): q = lambda x, y, z: tuple(M @ V((x * k, y * k, z * k))); return [ball((.3 * k, .13 * k, .16 * k), c1, M @ at(0, 0, .55 * k), 1, 10), tube([q(.2, 0, .6), q(.34, 0, .85), q(.4, 0, .95)], [.12 * k, .1 * k, .08 * k], c1, sides=7), ball((.15 * k, .07 * k, .08 * k), c1, M @ at(.48 * k, 0, .93 * k, ry=28), 1, 8)] + [tube([q(x, y, .5), q(x * 1.15, y, .14)], [.05 * k, .03 * k], c1, sides=5) for x in (-.2, .2) for y in (-.08, .08)] + [tube([q(-.5, y, .16), q(-.25, y, .06), q(0, y, .03), q(.25, y, .06), q(.5, y, .16)], .03 * k, c2, sides=5) for y in (-.09, .09)] + [ball((.06 * k, .04 * k, .08 * k), c2, M @ at((.24 - .05 * i) * k, 0, (.98 - .11 * i) * k), i, 6) for i in range(4)] + [bar(.2 * k, .27 * k, .05 * k, c2, 0, 0, 0, 1, .01, M @ at(0, 0, .67 * k), (0, 0, 0), segs=1)]
P = shelf(2.6, .5, (.35, 1.0, 1.65), 2.35, red)
for i in range(3): P += horse(at(-.85 + .85 * i, -.26, .4), .5, (crm, blu, fl[1])[i], (red, crm, grn)[i])
for i in range(9): c = (red, blu, crm, grn, fl[1])[i % 5]; P.append(bar(.17, .17, .17, c, -1.0 + .2 * (i % 5) + (.1 if i > 4 else 0), -.27, 1.05 + (.17 if i > 4 else 0), i, .01, segs=1))
for i in range(3): P += [lathe([(0, 0), (.1, 0), (.09, .16), (.05, .22), (.075, .3), (.06, .37), (0, .4)], (red, blu, grn)[i], at(.35 + .3 * i, -.26, 1.05), 1, 10), ball((.055, .055, .055), crm, at(.35 + .3 * i, -.27, 1.36), 1, 8)]
for i in range(4): P += [lathe([(0, 0), (.02, .02), (.15, .14), (.14, .2), (.03, .24), (.02, .32), (0, .32)], (fl[0], fl[3], teal, fl[1])[i], at(-.95 + .6 * i, -.26, 1.7), 1, 12), ring(.15, .012, crm, at(-.95 + .6 * i, -.26, 1.86), 1, 14, 4)]
add('kr_toys', P)
wheel_ = lambda x, y, r: [lathe([(0, -.02), (r, -.02), (r, .02), (0, .02)], red, at(x, y, r, rx=90), 1, 12), ball((.02, .03, .02), br, at(x, y, r), 1, 6)]
P = [bar(.62, .26, .06, blu, 0, 0, .12, 1, .01, segs=1), lathe([(0, 0), (.1, 0), (.105, .36), (.0, .38)], grn, at(-.02, 0, .29, ry=90), 1, 14), bar(.2, .26, .3, red, -.2, 0, .18, 2, .015, segs=1), bar(.26, .32, .03, crm, -.2, 0, .48, 2, .01, segs=1), lathe([(.03, 0), (.035, .1), (.06, .16), (.05, .16), (0, .1)], fe, at(.24, 0, .37), 1, 10), ball((.04, .04, .04), br, at(.08, 0, .41), 1, 8)] + [q for x in (-.2, .05, .24) for s in (-1, 1) for q in wheel_(x, s * .13, .08)]; add('kr_loco', P)
P = [bar(.5, .26, .05, tim, 0, 0, .12, 1, .01, segs=1)] + [bar(.5, .03, .14, fl[1], 0, s * .12, .17, 1, .006, segs=1) for s in (-1, 1)] + [bar(.03, .24, .14, fl[1], s * .235, 0, .17, 1, .006, segs=1) for s in (-1, 1)] + [ball((.06, .06, .06), (red, blu, grn)[i % 3], at(-.15 + .1 * i, .03 * (-1) ** i, .24), i, 8) for i in range(4)] + [q for x in (-.15, .15) for s in (-1, 1) for q in wheel_(x, s * .13, .08)]; add('kr_wagon', P)
P = [bar(.09, 1.0, .012, tim, 0, 0, 0, 1, 0, cuts=(0, 0, 0))] if False else [bar(.5, .06, .02, oak, 0, -.4 + .2 * i, 0, i, .004, segs=1) for i in range(5)] + [box(.03, 1.0, .035, br, s * .13, 0, .02) for s in (-1, 1)]; add('kr_rail', P)
P = horse(at(0, 0, 0), 1.6, crm, red); add('kr_rocker', P)
# ---------------------------------------------------------------- post office
P = [box(3.2, .03, 2.7, tim, 0, -.02, 0, 1), beam(3.4, .75, .07, oak, 0, -.42, .95, 1), bar(3.2, .55, .93, tim, 0, -.32, 0, 2, .02, segs=1)] + [beam(.04, .36, 1.62, oak, -1.6 + .4 * i, -.2, 1.02, i) for i in range(9)] + [beam(3.24, .36, .04, oak, 0, -.2, 1.02 + .405 * j, j) for j in range(5)]
for j in range(4):
    for i in range(8):
        for k in range(R.randint(0, 3)): P.append(box(.3, .24, .018, (page, crm, page, cloths[0])[k % 4], -1.4 + .4 * i + R.uniform(-.02, .02), -.23, 1.065 + .405 * j + .024 * k, k, at(0, 0, 0)))
add('kr_sort', P)
P = [lathe([(0, 0), (.3, .0), (.36, .2), (.3, .55), (.2, .72), (.25, .8), (.2, .82), (0, .7)], cloths[0], at(x, y, 0, ry=q), i, 14, .03) for i, (x, y, q) in enumerate(((-.42, 0, 5), (.3, .1, -7), (0, -.4, 3)))] + [box(.26, .18, .012, (page, crm)[i % 2], .0, 0, 0, i, at(.2 * cos(i * 2.2), -.72 + .15 * sin(i * 1.7), .01 + .012 * i, rz=40 * i)) for i in range(7)]; add('kr_sacks', P)
P = [bar(.8, .6, 1.25, red, 0, 0, .12, 1, .05, segs=2), lathe([(0, 0), (.5, 0), (.5, .06), (.3, .2), (0, .24)], red, at(0, 0, 1.36), 1, 18), bar(.9, .7, .12, dark, 0, 0, 0, 1, .02, segs=1), bar(.46, .04, .07, dark, 0, -.3, 1.08, 1, .005, segs=1), bar(.4, .02, .26, page, 0, -.31, .7, 1, .005, segs=1), ring(.07, .015, br, at(0, -.31, .5, rx=90), 1, 12, 5)]; add('kr_mailbox', P)
# ---------------------------------------------------------------- cat cafe
P = [bar(1.3, 1.0, .1, oak, 0, 0, 0, 1, .03, segs=1), lathe([(.09, 0), (.09, 2.5), (0, 2.5)], rope, at(-.35, 0, .1), 1, 10), lathe([(.09, 0), (.09, 1.7), (0, 1.7)], rope, at(.4, .15, .1), 1, 10)] + [ring(.095, .014, rope, at(-.35, 0, .2 + .16 * i), i, 10, 4) for i in range(14)]
for x, y, z, r in ((-.35, 0, 2.55, .42), (.4, .1, 1.75, .45), (-.1, -.25, .95, .4)): P += [lathe([(0, 0), (r, 0), (r + .03, .05), (r, .1), (r * .8, .07), (0, .06)], cloths[int(z * 2) % len(cloths)], at(x, y, z), 1, 18), ring(r, .06, crm, at(x, y, z + .1), 1, 18, 6)]
P += [bar(.7, .6, .6, cloths[1], .42, .1, .1, 1, .08, segs=2), lathe([(0, 0), (.17, 0), (.17, .02), (0, .02)], dark, at(.42, -.21, .4, rx=90), 1, 14), tube([(-.35, -.35, 2.55), (-.33, -.36, 2.2)], .008, rope, sides=4), ball((.06, .06, .06), red, at(-.33, -.36, 2.16), 1, 8)]; add('kr_cattree', P)
P = [ball((.5, .5, .13), c, at(x, y, .13 + z), i, 16, .015) for i, (c, x, y, z) in enumerate(((cloths[1], 0, 0, 0), (cloths[2], .08, .04, .2), (fl[0], -.04, 0, .4)))] + [ball((.03, .03, .02), br, at(-.04, 0, .53), 1, 6)]; add('kr_cushions', P)
P = [ball((.42, .42, .12), cloths[3], at(0, 0, .12), 1, 16, .015), ring(.4, .025, crm, at(0, 0, .13), 1, 22, 5), ball((.035, .035, .02), br, at(0, 0, .23), 1, 6)]; add('kr_cushion', P)
# ---------------------------------------------------------------- jam kitchen
P = [bar(1.9, 1.1, .8, brk, 0, 0, 0, 1, .04, segs=1), slab((2.0, 1.2, .08), st2, at(0, 0, .84), 1, (2, 0, 0), .02), box(.7, .06, .4, dark, 0, -.54, .22), slab((.8, .05, .06), fe, at(0, -.58, .64), 1, (0, 0, 0), .01)] + [lathe([(0, 0), (.4, 0), (.6, .28), (.64, .42), (.68, .44), (.6, .42), (.5, .34), (0, .34)], cop, at(0, 0, .9), 1, 24), lathe([(.55, 0), (0, 0)], jamr, at(0, 0, 1.26), 1, 24)] + [tube(smooth([(s * .64, 0, 1.28), (s * .82, 0, 1.36), (s * .8, 0, 1.22), (s * .63, 0, 1.18)], 3), .03, br, sides=6) for s in (-1, 1)] + [tube([(.1, .0, 1.2), (.42, .2, 2.0)], .03, oak, sides=6)]; add('kr_cauldron', P)
P = shelf(2.6, .42, (.25, .75, 1.25, 1.75, 2.25), 2.65)
for j, z in enumerate((.3, .8, 1.3, 1.8, 2.3)):
    for i in range(9): P += jar(-1.12 + .28 * i, -.22, z, (jamr, jama, jamp, jamr)[(i + j * 2) % 4], (cloths[0], red, crm)[(i * j) % 3], 1.15)
add('kr_jam', P)
P = [q for i in range(3) for q in basket(at(-.62 + .62 * i, .1 * (i % 2), 0), .3, .26) + [ball((.075, .075, .07), (jamr, jamp, jama)[i], at(-.62 + .62 * i + .17 * cos(j * 2.4) * (j / 14) ** .5 * 1.2, .1 * (i % 2) + .17 * sin(j * 2.4) * (j / 14) ** .5 * 1.2, .24 + .05 * (1 - j / 14)), j, 7) for j in range(14)]]; add('kr_berries', P)
# ---------------------------------------------------------------- cinema
P = [beam(7.6, .3, .3, tim, 0, -.15, 4.5, 1), beam(7.6, 1.1, .5, tim, 0, -.55, 0, 2)] + [sheet(lambda u, v, s=s: (s * (2.7 + .95 * u - .0 * v), -.28 + .1 * sin(u * 26), .5 + 4.0 * v), velvet, None, 1, 22, 3, .03) for s in (-1, 1)] + [sheet(lambda u, v: (-3.6 + 7.2 * u, -.36 + .07 * sin(u * 80), 4.55 - (.45 + .28 * abs(sin(u * pi * 5))) * v), velvet, None, 2, 44, 2, .03), tube(smooth([(-3.6 + .72 * i, -.45, 3.95 if i % 2 else 4.18) for i in range(11)], 3), .03, gold, sides=5)] + [lathe([(0, 0), (.13, 0), (.15, .1), (.1, .3), (.14, .34), (0, .42)], gold, at(s * 3.65, -.2, 4.8), 1, 10) for s in (-1, 1)]; add('kr_stage', P)
P = []
for i in range(3): x = -.78 + .78 * i; P += [slab((.62, .56, .16), velvet, at(x, 0, .48), i, (2, 2, 0), .06, .01), slab((.62, .14, .72), velvet, at(x, .3, .92, rx=-10), i, (2, 0, 2), .06, .01)]
P += [bar(.1, .6, .72, tim, -1.17 + .78 * i, .05, 0, i, .03, segs=1) for i in range(4)] + [ball((.05, .02, .05), gold, at(-1.17 + .78 * i, -.26, .6), i, 7) for i in range(4)]; add('kr_seats', P)
P = [tube([(cos(a) * .1, sin(a) * .1, 1.0), (cos(a) * .55, sin(a) * .55, 0)], .035, oak, sides=6) for a in (.5, 2.6, 4.7)] + [bar(.34, .8, .5, fe, 0, .05, 1.02, 1, .03, segs=1), lathe([(0, 0), (.1, 0), (.12, .2), (.1, .26), (0, .26)], br, at(0, -.36, 1.28, rx=90), 1, 14)] + [lathe([(0, -.05), (.32, -.05), (.32, .05), (0, .05)], cop, at(0, y, z, ry=90), 1, 20) for y, z in ((-.18, 1.85), (.42, 1.6))] + [lathe([(0, 0), (.09, 0), (.1, .24), (.05, .32), (0, .32)], fe, at(0, .3, 1.5), 1, 10)]; add('kr_projector', P)
# ---------------------------------------------------------------- music
def lute(M, k, c): q = lambda x, z, y=0: tuple(M @ V((x * k, y * k, z * k))); return [ball((.2 * k, .08 * k, .26 * k), c, M @ at(0, 0, .28 * k), 1, 12), ball((.15 * k, .075 * k, .15 * k), c, M @ at(0, 0, .55 * k), 1, 10), bar(.055 * k, .04 * k, .62 * k, tim, 0, 0, 0, 1, .004, M @ at(0, -.04 * k, .62 * k), (0, 0, 0), segs=1), lathe([(0, 0), (.055 * k, 0), (.055 * k, .01), (0, .01)], dark, M @ at(0, -.075 * k, .42 * k, rx=90), 1, 12), bar(.1 * k, .05 * k, .14 * k, tim, 0, 0, 0, 1, .01, M @ at(0, -.02 * k, 1.22 * k), (0, 0, 0), segs=1)] + [tube([q(x, .2, -.088), q(x * .6, 1.28, -.068)], .003 * k, br, sides=3) for x in (-.018, 0, .018)]
P = [box(3.0, .04, 1.9, tim, 0, -.02, .0, 1), beam(3.1, .1, .1, oak, 0, -.08, 1.55, 1)] + [q for i in range(5) for q in lute(at(-1.2 + .6 * i, -.16, .22), (.95, 1.05, .8, 1.1, .9)[i], (cop, oak, red, clayb, crust)[i])]; add('kr_lutes', P)
P = [tube(smooth([(-.5, 0, .1), (-.35, 0, .9), (-.1, 0, 1.75), (.1, 0, 2.15), (.45, 0, 2.05), (.75, 0, 1.75), (.85, 0, 1.6)], 4), [.13] * 5 + [.07] * 20, gold, sides=8), tube([(.85, 0, 1.62), (.6, 0, .1)], .06, gold, sides=8), bar(1.4, .5, .14, tim, .05, 0, 0, 1, .03, segs=1)] + [tube([(-.42 + .085 * i, 0, .35 + 1.45 * (i / 13) ** .7 if i < 6 else .35 + .11 * i), (.05 + .062 * i, 0, 2.05 - .03 * i)], .005, br, sides=3) for i in range(13)]; add('kr_harp', P)
P = [lathe([(0, 0), (.62, 0), (.64, .05), (.64, .75), (.62, .8), (0, .8)], red, at(0, 0, .25), 1, 24), lathe([(.6, 0), (0, 0)], page, at(0, 0, 1.06), 1, 24)] + [ring(.65, .03, oak, at(0, 0, z), 1, 24, 6) for z in (.32, .98)] + [tube([(cos(i / 10 * tau) * .66, sin(i / 10 * tau) * .66, .34), (cos((i + .5) / 10 * tau) * .66, sin((i + .5) / 10 * tau) * .66, .96), (cos((i + 1) / 10 * tau) * .66, sin((i + 1) / 10 * tau) * .66, .34)], .01, crm, sides=4) for i in range(10)] + [tube([(cos(a) * .5, sin(a) * .5, 0), (cos(a) * .6, sin(a) * .6, .5)], .035, tim, sides=6) for a in (.5, 2.6, 4.7)]; add('kr_drum', P)
P = [bar(2.6, .1, .1, tim, 0, 0, 1.75, 1, .02, segs=1)] + [bar(.1, .1, 1.8, tim, s * 1.3, 0, 0, 1, .02, segs=1) for s in (-1, 1)] + [bar(.12, .7, .1, tim, s * 1.3, 0, 0, 1, .02, segs=1) for s in (-1, 1)]; add('kr_bellframe', P)
add('kr_bell', [lathe([(.02, 0), (.05, -.02), (.1, -.08), (.125, -.24), (.18, -.32), (.165, -.32), (.1, -.22), (0, -.08)], br, None, 1, 32), ball((.03, .03, .035), fe, at(0, 0, -.32), 1, 7)])
# ---------------------------------------------------------------- flower house
P = [tube(smooth([(0, 0, 0), (.12, .05, .9), (-.05, 0, 1.7), (0, 0, 2.3)], 5), [.2 - .008 * i for i in range(16)], leafm, sides=9), lathe([(0, 0), (1.5, 0), (1.6, .3), (1.45, .42), (1.35, .34), (0, .3)], brk, None, 1, 22, .01)] + [sheet(lambda u, v, a=a, h=h: (cos(a) * (.1 + 1.25 * v) - sin(a) * (u - .5) * .75 * sin(pi * min(1, v * .93 + .07)), sin(a) * (.1 + 1.25 * v) + cos(a) * (u - .5) * .75 * sin(pi * min(1, v * .93 + .07)), h + .85 * sin(v * 2.3) - .25 * v - .15 * abs(u - .5)), (leafm, leaf2)[int(a * 3) % 2], None, 1, 4, 7, .02) for a, h in ((.3, .4), (1.6, .8), (2.8, .5), (4.1, .9), (5.2, .45), (.9, 1.3), (3.6, 1.35))]; add('kr_stalk', P)
add('kr_petal', [sheet(lambda u, v: ((u - .5) * 1.0 * sin(pi * (v * .86 + .1)) ** .7, -.02 - .12 * (1 - (2 * u - 1) ** 2) * v + .28 * v * v, 1.35 * v), fl[0], None, 1, 6, 8, .025)])
add('kr_heart', [ball((.3, .3, .24), gold, at(0, 0, .1), 1, 14, .02)] + [tube([(cos(i * 2.4) * .12, sin(i * 2.4) * .12, .2), (cos(i * 2.4) * .3, sin(i * 2.4) * .3, .62 + .1 * (i % 3))], .015, crm, sides=4) for i in range(9)] + [ball((.045, .045, .045), gold, at(cos(i * 2.4) * .3, sin(i * 2.4) * .3, .64 + .1 * (i % 3)), i, 6) for i in range(9)])
P = [beam(2.8, .9, .07, oak, 0, 0, .74, 1), beam(2.6, .7, .05, oak, 0, 0, .2, 1)] + [bar(.09, .09, .76, tim, x, y, 0, 2, .01, segs=1) for x in (-1.25, 1.25) for y in (-.35, .35)]
for i in range(6): x = -1.12 + .45 * i; c = fl[i % len(fl)]; P += [lathe([(0, 0), (.11, 0), (.15, .2), (.12, .2), (0, .15)], (clayb, bisc)[i % 2], at(x, .05 * (-1) ** i, .81), 1, 11)] + [ball((.1, .09, .07), (leafm, leaf2)[j % 2], at(x + .1 * cos(j * 2.1), .05 * (-1) ** i + .1 * sin(j * 2.1), 1.06), j, 7) for j in range(3)] + [q for j in range(3) for q in (tube([(x, .05 * (-1) ** i, 1.0), (x + .1 * cos(j * 2.1 + 1), .08 * sin(j * 2.1 + 1), 1.32 + .08 * j)], .01, leafm, sides=4), ball((.075, .075, .05), c, at(x + .1 * cos(j * 2.1 + 1), .08 * sin(j * 2.1 + 1), 1.35 + .08 * j), j, 8), ball((.03, .03, .03), gold, at(x + .1 * cos(j * 2.1 + 1), .08 * sin(j * 2.1 + 1), 1.4 + .08 * j), j, 6))]
P += [lathe([(0, 0), (.13, 0), (.17, .24), (.14, .24), (0, .18)], bisc, at(-.9 + .45 * i, 0, .25), i, 10) for i in range(5)]; add('kr_blooms', P)
P = [tube(smooth([(0, 0, 0), (.06, 0, 1.0), (0, .05, 2.0), (.05, 0, 2.7)], 4), [.13 - .005 * i for i in range(13)], tim, sides=8), lathe([(0, 0), (.36, 0), (.45, .45), (.4, .5), (.36, .44), (0, .4)], teal, None, 1, 16)] + [sheet(lambda u, v, a=a, k=k: (.05 + cos(a) * (1.35 * v * k) - sin(a) * (u - .5) * .42 * sin(pi * min(1, .93 * v + .07)), sin(a) * (1.35 * v * k) + cos(a) * (u - .5) * .42 * sin(pi * min(1, .93 * v + .07)), 2.65 + .75 * sin(v * 2.6) - .8 * v * v - .12 * abs(u - .5)), (leafm, leaf2)[i % 2], None, i, 2, 7, .012) for i, (a, k) in enumerate((q * .7, 1 - .06 * (q % 3)) for q in range(9))]; add('kr_palm', P)
# ---------------------------------------------------------------- books
P = shelf(2.6, .4, (.1, .7, 1.3, 1.9, 2.5), 3.05)
for j, z in enumerate((.15, .75, 1.35, 1.95, 2.55)):
    x = -1.22
    while x < 1.15:
        w = R.uniform(.045, .1); h = R.uniform(.3, .47); c = (cloths[0], cloths[2], grn, blu, red, cloths[3], page, clayb)[R.randint(0, 7)]; P.append(box(w * .94, R.uniform(.22, .3), h, c, x + w / 2, -.2, z, 1)); x += w + (.3 if R.random() < .07 else 0)
add('kr_books', P)
P = [tube([(s * .28, 0, 0), (s * .22, .75, 3.0)], .035, oak, sides=6) for s in (-1, 1)] + [tube([(-.27, .75 * (.12 + .11 * i), .36 + .33 * i), (.27, .75 * (.12 + .11 * i), .36 + .33 * i)], .025, oak, sides=5) for i in range(8)] ; add('kr_ladder', P)
P = [bar(1.9, .8, .12, tim, 0, 0, .3, 1, .03, segs=1), slab((1.84, .74, .16), cloths[2], at(0, -.02, .5), 1, (4, 2, 0), .06, .012), slab((.5, .5, .16), fl[0], at(-.6, .05, .68, ry=-24, rz=12), 2, (2, 2, 0), .06, .012), slab((.46, .46, .15), crm, at(.62, .08, .67, ry=26, rz=-8), 3, (2, 2, 0), .06, .012)] + [bar(.1, .1, .3, tim, x, y, 0, 1, .01, segs=1) for x in (-.85, .85) for y in (-.32, .32)]; add('kr_daybed', P)
P = [q for i in range(6) for q in [box(.42 - .03 * (i % 3), .3, .07, (cloths[0], red, grn, blu, page, cloths[2])[i], .03 * (-1) ** i, 0, .075 * i, i, at(0, 0, 0, rz=9 * (-1) ** i * (i % 3)))]]; add('kr_pile', P)
# what fills the shelves is baked apart (kettle_shelves.py): hundreds of small things need their own image, and what you stand close to gets more of this one
SHELVES = ('kr_bread', 'kr_yarns', 'kr_jam', 'kr_toys', 'kr_books', 'kr_pots', 'kr_sort', 'kr_blooms', 'kr_lutes', 'kr_berries')
CLOSE = dict(kr_baskets=2.0, kr_bell=2.4, kr_clay0=2, kr_clay1=2, kr_clay2=2, kr_dough=1.6, kr_ball=1.5, kr_loco=2.2, kr_wagon=1.8, kr_cushion=1.3, kr_stage=.55, kr_oven=.8, kr_seats=.8, kr_petal=1.6, kr_heart=1.6)
if not SHELF: made[:] = [m for m in made if m[0] not in SHELVES]
else: made[:] = [m for m in made if m[0] in SHELVES]
town(made, 'town_kshelf' if SHELF else 'town_kroom', weight=lambda c: CLOSE.get(made[min(len(made), max(1, round(c.x / 20))) - 1][0], 1.0))
