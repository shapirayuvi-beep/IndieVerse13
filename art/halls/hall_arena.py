"""The Duel Hall: a sunken arena of old stone. One wedge of the stands (22 of them make the ring), its end wall, the tunnel, the carved gate, canopies of cloth, banners,
two statues of duellists and the stone in the middle with a sword in it. The stands are modelled round the arena's middle at the origin, the wedge toward +X."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from rooms import *
from posed import *
from rooms import ring as hoop
reset(); made = []; Rn = random.Random(7); A0 = 18.0; WED = 333 / 22; half = math.radians(WED / 2)
st = stone('ast', '#a08f7c', '#6b5c4e', '#c9b79e', mossy=False, bump=.012).m; st2 = stone('ast2', '#8a7868', '#54483e', '#b5a28c', mossy=False, bump=.012).m; dark = stone('astd', '#6a5a50', '#3b312c', '#95836f', mossy=False).m
paint_ = plaster('fresco', '#8a3328').m; band = plaster('ochre', '#c29a55').m; gold = pal.brass; red = cloth('ared', '#9a2f2a', '#d8c39a', bump=.003, stripes=9.0).m; plainred = cloth('ared2', '#8c2824', bump=.003).m; yel = cloth('ayel', '#c8963c', bump=.003).m; rope = pal.rope; dk = pal.dark; steel = iron('asteel', '#8d9096', '#e2e4e8', '#6b4a34', rusty=.25, metal=.9, bump=.0012).m
def pol(r, a, z): return V((r * cos(a), r * sin(a), z))
def block(r0, r1, a0, a1, z0, z1, m, sd, e=.03, ch=.03):
    """a stone cut for the ring"""
    r = (r0 + r1) / 2; a = (a0 + a1) / 2; L = (a1 - a0) * r; return slab((r1 - r0, L - .012, z1 - z0), m, at(cos(a) * r, sin(a) * r, (z0 + z1) / 2, rz=math.degrees(a)), sd, (0, 1, 0), e, .008, chips=ch, segs=1)
P = []; k = 0
P.append(block(A0, A0 + .3, -half, half, 0, 1.4, dark, 1, .0, 0)); P += [block(A0 - .06, A0 + .1, -half + half * 2 * i / 4, -half + half * 2 * (i + 1) / 4, 0, .24, st2, 5 + i) for i in range(4)]
for i in range(4):                                                              # podium: painted panels between carved posts, a broad rail
    a = -half + half * (i + .5) / 2; P.append(slab((.05, A0 * half / 2 - .32, .8), paint_, at(cos(a) * (A0 - .01), sin(a) * (A0 - .01), .7, rz=math.degrees(a)), 10 + i, (0, 2, 1), .02, .003))
    P.append(slab((.02, .16, .16), band, at(cos(a) * (A0 - .045), sin(a) * (A0 - .045), .72, rz=math.degrees(a)) @ at(rx=45), 14, (0, 0, 0), .01)); a = -half + half * i / 2; P.append(slab((.16, .26, 1.2), st, at(cos(a) * (A0 - .02), sin(a) * (A0 - .02), .68, rz=math.degrees(a)), 20 + i, (0, 0, 1), .025, .005))
P += [block(A0 - .16, A0 + .42, -half + half * 2 * i / 3, -half + half * 2 * (i + 1) / 3, 1.32, 1.52, band, 25 + i, .04) for i in range(3)]
for t in range(9):                                                              # nine rows of seats, worn in the middle; a stair climbs along one side
    r0 = A0 + .6 + 1.3 * t; z = 1.4 + .75 * (t + 1); n = 3; e = half - 1.0 / r0
    for i in range(n): k += 1; P.append(block(r0, r0 + .62, -half + (e + half) * i / n, -half + (e + half) * (i + 1) / n, z - .2, z + Rn.uniform(-.012, .012), st, 30 + k, .035)); P.append(block(r0 + .07, r0 + .4, -half + (e + half) * (i + .5) / n - .004, -half + (e + half) * (i + 1.5) / n if i < 2 else e, z - .72, z - .19, st2, 80 + k, .02, 0))
    P.append(block(r0 + .55, r0 + 1.36, -half, e, z - .28, z - .06, st2, 120 + t, .02)); P += [block(r0 + .02 + .43 * j, r0 + .47 + .43 * j, e + .005, half, z - .75 + .25 * j, z - .5 + .25 * j, st, 140 + t * 3 + j, .02) for j in range(3)]
rt = A0 + .6 + 11.7; zt = 8.15; P.append(block(rt - .1, rt + 1.1, -half, half, zt - .6, zt + .02, st, 170, .04))
for i in range(2):                                                              # an arcade round the top
    a = -half + half * (i + .5); T = at(cos(a) * (rt + .55), sin(a) * (rt + .55), zt, rz=math.degrees(a) - 90 + 180); w = 2 * rt * math.sin(half / 2); P += arch(w / 2 - .42, 2.4, w / 2 - .5, .5, .34, st, T, 180 + i * 15, 9)
    P.append(face(w + .02, 4.4, st2, (0, 0, w / 2 - .4, 2.4, w / 2 - .48), .34, T @ at(0, -.17, 0), 5, .5)); P.append(mould(w + .06, ((0, 0), (.06, .02), (.09, .1), (.16, .14), (.2, .26), (0, .26)), st, T @ at(0, -.16, 4.2), 7))
    a = -half + half * i; T = at(cos(a) * (rt + .4), sin(a) * (rt + .4), zt); P.append(lathe([(.36, 0), (.36, .12), (.27, .2), (.235, .3), (.21, 2.0), (.25, 2.1), (.24, 2.14), (.33, 2.32), (.37, 2.4), (.37, 2.5)], st, T, 6, 12, .006))
made.append(('arena_stand', join(P), {}, dict(size=16)))
P = []                                                                          # the end wall of the stands beside the gate, stepped with them; its face is the plane y 0
for t in range(-1, 10): r0 = A0 + .6 + 1.3 * t; z = 1.55 + .75 * (t + 1); P += [slab((1.29, .5, min(z, .93)), st2 if (t + j) % 3 else st, at(r0 + .65 + (.0 if j % 2 else .0), .25, z - .465 - .93 * j if z - .93 * (j + 1) > 0 else (z - .93 * j) / 2), 200 + t * 9 + j, (0, 0, 0), .03, .01, chips=.03, segs=1) for j in range(int(math.ceil(z / .93)))]; P.append(slab((1.34, .62, .14), st, at(r0 + .65, .25, z + .06), 300 + t, (1, 0, 0), .03, .006))
made.append(('arena_cheek', join(P), {}, dict(size=12)))
# the tunnel, 3.15 long, 6.8 wide inside, 4.7 high; flagstones, courses of stone, a rib, a niche on each side
P = [bar(1.1, 1.02, .12, st if (i + j) % 3 else st2, -2.8 + 1.12 * i, .52 + 1.05 * j, -.12 + Rn.uniform(-.006, .008), 320 + i * 3 + j, .025, rough=.008, chips=.03, segs=1) for i in range(6) for j in range(3)]
for s in (-1, 1):
    for q in range(5):
        y = 0.0
        while y < 3.1: L = min(3.15 - y, Rn.uniform(.6, 1.2)); L = 3.15 - y if 3.15 - y - L < .3 else L; k += 1; P.append(slab((.5, L - .015, .545), st2 if k % 4 else dark, at(s * 3.63, y + L / 2, .28 + .55 * q), 400 + k, (0, 0, 0), .035, .012, chips=.03, segs=1)); y += L
    P += [slab((.62, .62, .5), st, at(s * 3.42, .0, .25 + .52 * q), 500 + q, (0, 0, 0), .04, .01, chips=.03, segs=1) for q in range(5)]; P.append(slab((.78, .8, .24), st, at(s * 3.4, .0, 2.72), 505, (0, 0, 0), .05)); P.append(slab((.6, 3.1, .12), st, at(s * 3.5, 1.57, 2.78), 506, (0, 2, 0), .03))
n = 13
for i in range(n):
    a = pi * (i + .5) / n; c, s = cos(a), sin(a); L = pi * 3.0 / n * .98; rz_ = lambda r, y0, w, m, sd: slab((.34, w, L * r / 3.05), m, at(c * r * 1.115, y0, 2.84 + s * r * .66) @ at(ry=-math.degrees(math.atan2(s / .66, c / 1.115))), sd, (0, 1, 0), .03, .01, chips=.03, segs=1)
    P += [rz_(3.2, 1.6, 3.1, st2 if i % 2 else dark, 520 + i), rz_(3.0, 0, .5, st, 540 + i)]
made.append(('arena_tunnel', join(P), {}, dict(size=9)))
# the gate toward the sand: two towers of cut stone, a carved arch 6 wide, masks and a cornice, a terrace with a parapet over it
P = arch(3.0, 3.0, 2.6, 1.3, .7, st, seed=600, n=15, key=band, edge=.05)
P.append(face(9.0, 7.6, st2, (0, 0, 3.0, 3.0, 2.6), .9, at(0, -.4, 0), 5, .6, .02))
for s in (-1, 1):
    P += [bar(1.5 - .02 * q, 1.7 - .02 * q, .82, st if q % 2 else st2, s * 4.0, 0, .3 + .83 * q, 620 + q, .06, rough=.014, chips=.04, segs=1) for q in range(9)] + [bar(1.8, 2.0, .34, st, s * 4.0, 0, 0, 640, .06, rough=.01), bar(1.8, 2.0, .3, st, s * 4.0, 0, 7.75, 641, .06, rough=.01), bar(1.5, 1.6, .5, st2, s * 4.0, 0, 8.05, 642, .06)]
    P += [lathe([(.3, 0), (.32, .14), (.22, .24), (.19, .4), (.165, 3.6), (.22, 3.75), (.3, 3.95), (.32, 4.15)], st, at(s * 4.0 + q * .42, y, 1.1), 5, 12) for q in (-1, 1) for y in (.95, -.95)] + [bar(1.6, .5, .3, st, s * 4.0, y, .82, 645, .04) for y in (.95, -.95)] + [bar(1.6, .5, .36, st, s * 4.0, y, 5.24, 646, .04) for y in (.95, -.95)]
for y, f in ((-.5, 0), (.5, 180)):
    P += [mould(7.0, ((0, 0), (.1, .03), (.14, .16), (.26, .22), (.32, .4), (0, .4)), st, at(0, y, 6.9, rz=f), 9)]; P += [bar(.5, .1, .5, paint_ if q % 2 else band, -2.6 + .65 * q, y * 1.08, 6.2, 650 + q, .03) for q in range(9) if abs(q - 4) > 1]
    for s in (-1, 0, 1):                                                        # a crest over the arch and a shield on each side
        x = s * 2.45; z = 5.35 if s else 6.05; k_ = .3 if s else .46; P.append(lathe([(k_, 0), (k_ * 1.04, .05), (k_ * .84, .07), (k_ * .8, .05), (k_ * .3, .14), (.02, .2)], gold if not s else st, at(x, y * 1.12 - (0 if f else 0), z, rx=90, rz=f), sides=22))
P += [bar(9.6, 1.9, .22, st, 0, 0, 7.6, 660, .05, rough=.01)] + [bar(.34, .3, .5, st, -3.0 + .75 * q, .7, 7.82, 661 + q, .04) for q in range(9)] + [bar(6.6, .3, .14, st, 0, .7, 8.3, 670, .04)]
made.append(('arena_gate', join(P), {}, dict(size=14)))
# a canopy of striped cloth that hangs from the arcade toward the sand on ropes; the same wedge as the stands
def f(u, v):
    a = -half * .96 + 2 * half * .96 * u; r = 30.6 - 8.4 * v; sag = sin(v * pi) * .75 + sin(u * pi) * .55 * (.4 + v); fl = .05 * sin(u * tau * 5 + v * 3) * v; q = pol(r + .5 * sin(u * pi) * v, a, 12.35 - .8 * v - sag + fl); return tuple(q)
P = [sheet(f, red, seed=5, nu=26, nv=20, thick=.03)]
for u in (.0, 1.0): P.append(tube([V(f(u, v)) + V((0, 0, .02)) for v in np.linspace(0, 1, 8)], .035, rope, sides=6)); q = V(f(u, 1.0)); P.append(tube([q, q + V((-.3, 0, -.15))], .05, rope, sides=6))
P.append(tube([V(f(u, 1.0)) for u in np.linspace(0, 1, 15)], .035, rope, sides=6))
for i in range(12): u = (i + .5) / 12; q = V(f(u, 1)); q2 = V(f(u + .035, 1)); q1 = V(f(u - .035, 1)); bm = bmesh.new(); w = [bm.verts.new(v) for v in (q1, q2, q + V((0, 0, -.55)))]; bm.faces.new(w); thicken(bm, .02); P.append(finish(bm, plainred if i % 2 else yel, None, i, smooth=False))
made.append(('arena_canopy', join(P), {}, dict(size=14)))
P = [lathe([(.2, 0), (.22, .3), (.13, .5), (.11, 9.0), (.09, 13.6), (.14, 13.7), (.1, 13.85), (.2, 14.1), (.02, 14.5)], dk, sides=10), tube([(-1.0, -.16, 13.2), (1.0, -.16, 13.2)], .055, dk, sides=7)] + [ball((.1,) * 3, gold, at(s * 1.02, -.16, 13.2), seg=10) for s in (-1, 1)]          # banner on a pole
P.append(sheet(lambda u, v: ((u - .5) * 1.75, -.2 + .12 * sin(v * 6 + u * 3) * v + .05 * sin(u * 16 + v * 2) * (.3 + v), 13.15 - v * (4.6 + (.7 * (1 - abs(u - .5) * 2) if v > .9 else 0) * 1.0)), plainred, seed=6, nu=22, nv=26, thick=.02)); P.append(sheet(lambda u, v: ((u - .5) * .9 * (1 - abs(v - .5) * 1.6 if abs(v - .5) < .5 else .2), -.235 + .12 * sin((.3 + .4 * v) * 6 + (.25 + u * .5) * 3) * (.3 + .4 * v) + .05 * sin((.25 + u * .5) * 16 + (.3 + .4 * v) * 2) * (.6 + .4 * v), 11.9 - v * 1.7), yel, seed=7, nu=10, nv=14, thick=.012))
made.append(('arena_banner', join(P), {}, dict(size=12)))
# the stone in the middle and the sword
P = [bar(1.7, 1.7, .24, st, 0, 0, 0, 700, .06, rough=.012), bar(1.36, 1.36, .22, st2, 0, 0, .24, 701, .05, rough=.012), boulder((.5, .46, .34), st, 5, .035, 12, moss=0)]; P[2].data.transform(at(0, 0, .6))
P += [slab((.13, .026, 1.25), steel, at(0, 0, 1.32, ry=2), 5, (0, 0, 3), .012), slab((.03, .034, 1.0), steel, at(0, 0, 1.4, ry=2), 6, (0, 0, 1), .004), tube([(-.32, 0, 1.98), (-.16, 0, 1.93), (.06, 0, 1.93), (.36, 0, 1.96)], [.03, .036, .036, .03], gold, sides=8), tube([(.024, 0, 1.95), (.036, 0, 2.3)], .032, leather('grip', '#4a2a1c').m, sides=8), ball((.065, .045, .065), gold, at(.04, 0, 2.36), seg=12)]
P += [ball((.05,) * 3, gold, at(-.33, 0, 1.985), seg=8), ball((.05,) * 3, gold, at(.375, 0, 1.965), seg=8)]; made.append(('arena_sword', join(P), {}, dict(size=3)))
P = [block(4.55, 5.0, -pi / 12 + pi / 6 * i / 2 / 1, -pi / 12 + pi / 6 * (i + 1) / 2, -.12, .03 + .006 * i, st, 720 + i, .03) for i in range(2)] + [block(5.02, 5.2, -pi / 12, pi / 12, -.12, .022, band, 724, .02)]; made.append(('arena_inlay', join(P), {}, dict(size=3)))       # a twelfth of the ring in the sand
# the duellists: figures of dressed.py in fencers' poses, turned to stone, 4.4 m high on a carved base
F = Folk('x', 'biped'); g = st; body_ = [F.add('coat', shell([(.3, .25, .235, 0), (.36, .24, .22, 0), (.5, .2, .18, 0), (.63, .168, .15, 0), (.72, .16, .145, -.002), (.86, .178, .15, -.004), (.98, .158, .125, 0), (1.05, .1, .092, .004), (1.1, .08, .078, .01)], g, .02, 9, gather=.66, seed=3), 'coat', 900)]
body_ += legs(F, 'legs', g, 0, cuff=False, r=(.1, .08, .062)) + boots(F, 'boots', g, g, lace=None) + arms(F, 'arms', g, 0, cuff=g, r=(.07, .062, .052)) + hands(F, 'hands', g, furred=False)
cape = [F.add('cape', sheet(lambda u, v: ((u - .5) * (.3 + .46 * v) + .015 * sin(v * 9), .1 + .1 * v + .045 * v * sin(u * tau * 3.5 + v) + .06 * (1 - (2 * u - 1) ** 2), 1.05 - v * .82), g, nu=40, nv=30, thick=.02), 'cape' if 'cape' in GROUPS else 'chest', 600)]
def headA(hood):
    H = [((.095, .105, .125), (0, -.005, 1.245)), ((.05, .05, .09), (0, .0, 1.11)), ((.022, .03, .035), (0, -.105, 1.235)), ((.07, .06, .05), (0, -.03, 1.165))]; o = [blob(H, g, .008, 3)]
    if hood: o += [lathe([(.3, .0), (.31, .012), (.2, .03), (.125, .05), (.12, .14), (.09, .19), (.03, .2)], g, at(0, .01, 1.3, rx=-8, ry=6), 4, 26, .006), tube([(.1, .06, 1.36), (.2, .16, 1.46), (.27, .28, 1.45), (.29, .38, 1.36)], [.02, .04, .035, .01], g, sides=8)]
    else: o += [ball((.115, .125, .1), g, at(0, .025, 1.3), seg=18, rough=.02)] + [tube([(s * .08, .06, 1.3), (s * .12, .1, 1.18), (s * .1, .13, 1.05)], [.04, .035, .012], g, sides=8, rough=.01) for s in (-1, 1)] + [ball((.055, .05, .05), g, at(0, .15, 1.34), seg=12)]
    return join(o)
F.add('hat', headA(True), 'head', 500); F.add('hair', headA(False), 'head', 500); PP = moves.P; LG = dict(thighL=(-52, 6, 0), shinL=(50, 0, 0), footL=(2, 0, 0), thighR=(34, -8, 0), shinR=(8, 0, 0), footR=(-22, 0, 0), _shift=(0, 0, -.085), hips=(4, 0, 0), skirtF=(-30, 0, 0), skirtB=(22, 0, 0))
poseA = PP(**LG, spine=(6, 0, -16), chest=(4, 0, -20), head=(-4, 0, 28), uarmR=(-86, 8, 0), farmR=(-8, 0, 0), handR=(80, 0, 0), uarmL=(38, -48, 0), farmL=(-52, 0, 0), cape=(24, 0, 12), cape2=(16, 0, 0))
poseB = PP(thighL=(-14, 12, 0), shinL=(16, 0, 0), footL=(-2, 0, 0), thighR=(10, -14, 0), shinR=(12, 0, 0), footR=(-16, 0, 0), _shift=(0, 0, -.02), hips=(0, 0, 10), spine=(-4, 0, 6), chest=(-6, 0, 10), head=(6, 0, -18), uarmR=(-150, 22, 0), farmR=(-34, 0, 0), handR=(20, 0, 0), uarmL=(-40, -30, 0), farmL=(-74, 0, 20), cape=(16, 0, -6), cape2=(8, 0, 0))
def rapier(M): return [tube([(0, 0, -.1), (0, 0, .06)], .016, g, M, sides=8), ball((.026,) * 3, g, M @ at(0, 0, -.115), seg=10), lathe([(.018, .05), (.075, .07), (.08, .085), (.02, .075)], g, M, sides=16), tube([(0, 0, .07), (0, 0, .5), (0, 0, 1.0)], [.017, .014, .005], g, M, sides=6), hoop(.06, .008, g, M @ at(0, -.05, 0, ry=90), n=14, sides=5)]
highs = []
for nm, head_, ps in (('arena_statue_a', 'hat', poseA), ('arena_statue_b', 'hair', poseB)):
    o = join(bend(F, body_ + cape + [head_], ps) + rapier(hand(F, ps))); lo_ = min(v.co.z for v in o.data.vertices); o.data.transform(at(0, 0, -lo_)); o.data.transform(Matrix.Diagonal((2.85, 2.85, 3.05, 1)))
    o.data.transform(at(0, 0, 1.9)); reduce(o, 7500)      # the pieces stay pieces: a mason's joints show between them
    B = [bar(2.6, 2.6, .3, st, 0, 0, 0, 750, .06, rough=.014, chips=.05), bar(2.2, 2.2, 1.15, st2, 0, 0, .3, 751, .05, rough=.014, chips=.05), bar(2.5, 2.5, .22, st, 0, 0, 1.45, 752, .06, rough=.012), bar(2.0, 2.0, .24, st, 0, 0, 1.67, 753, .05, rough=.012)] + [bar(1.5, .06, .62, band, 0, -1.12, .55, 754, .03)] + [bar(.08, .08, .9, st, s * .95, -1.12, .42, 755, .02) for s in (-1, 1)]
    made.append((nm, join([o] + B), {}, dict(size=7)))
for x in list(bpy.data.objects):
    if x not in [m[1] for m in made]: bpy.data.objects.remove(x)
done(made, 'hall_arena', lods=(.4, .12), gap=70)
