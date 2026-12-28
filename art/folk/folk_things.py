"""What people hold. Every tool is modelled in the hand in the middle of its own job and then follows the hand's bone in every other movement."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from dressed import *
reset(); small(); F = Folk('folk_things', 'biped')
ash = wood('ash', '#8a6540', '#50371f', '#b98f60', bump=.003).m; darkw = wood('darkwood', '#4e3423', '#281910', '#7d5a3e', bump=.003).m; fe = iron('fe').m; brass = iron('brass', '#b98d3c', '#f0cf80', '#5f5a34', rusty=.2, metal=.85).m; steel = iron('steel', '#7d8086', '#d3d6da', '#6b4a34', bump=.002, rusty=.2, metal=.85).m; strapm = leather('strap', '#6f3a2a').m; page = flat('page', '#e4d8b8', .9).m; ink = flat('ink', '#6a5a4a', .9).m; straw = wood('straw', '#c4a45e', '#7f6230', '#e4cb8c', bump=.006).m; clay = wood('clay', '#a8674a', '#6f3f2c', '#cc8d6a', bump=.002).m; linen = cloth('linen', '#cfc3a4').m; warm = flat('warm', '#ffe4a0', .9).m; ball_ = flat('crystal', '#9fd8d0', .1).m; dough = flat('dough', '#d9b678', .6).m; leafm = flat('leaf', '#5f7f45', .8).m; pet = [flat('petal%d' % i, c, .8).m for i, c in enumerate(('#d98a9a', '#e6b85a', '#e8e0cc', '#8a7ab8'))]; red = cloth('red', '#8f3b30').m; bubm = flat('bubble', '#f3ead6', .9).m; dot = flat('dot', '#5a4a66', .9).m; wool = cloth('wool', '#a85a4a').m
def thing(n, clip, parts, bone='handR', t=0.0, tris=500, glow=None):
    out = [F.add(n, F.carried(join(parts), clip, t, bone), bone, tris)]
    if glow: out.append(F.add(n + '_g', F.carried(join(glow), clip, t, bone), bone, 140, 3))
    F.figure(n, out, size=.6)
V = V3
p = F.palm('hammer'); thing('hammer', 'hammer', [tube([p + V((.0, .1, .02)), p + V((0, -.02, .0)), p + V((0, -.25, -.02))], [.013, .0145, .012], ash, sides=10), slab((.055, .07, .13), fe, at(p.x, p.y - .27, p.z - .022), cuts=(1, 1, 3), edge=.012, rough=.003), slab((.062, .076, .02), steel, at(p.x, p.y - .27, p.z - .092), cuts=(1, 1, 0), edge=.006)])
p = F.palm('stir'); d = V((.02, -.05, -.24)); thing('spoon', 'stir', [tube([p - d * .6, p, p + d * .9], [.009, .011, .009], ash, sides=9), ball((.03, .016, .042), ash, at(*(p + d * 1.05), rx=12), seg=14)])
pl = F.palm('stir', 0, 'L'); c = pl + V((-.1, -.05, -.02)); thing('bowl', 'stir', [lathe([(.05, 0), (.06, .006), (.115, .07), (.132, .11), (.13, .118), (.12, .112), (.1, .065), (.01, .05)], clay, at(*c), sides=32), ball((.108, .108, .03), dough, at(c.x, c.y, c.z + .078), seg=20)], 'handL', tris=420)
def book(n, clip, cover):
    a, b = F.palm(clip, 0, 'L'), F.palm(clip); c = (a + b) / 2 + V((0, -.02, .075)); P = []; M = at(*c, rx=48)
    for s in (-1, 1):
        T = M @ at(ry=-s * 13); P += [slab((.125, .19, .008), cover, T @ at(s * .066, 0, -.014), cuts=(2, 2, 0), edge=.003), slab((.118, .176, .02), page, T @ at(s * .062, 0, 0), cuts=(4, 2, 0), edge=.004, rough=.001)] + [slab((.08 - .02 * (i % 3), .005, .002), ink, T @ at(s * .06, .06 - i * .018, .0108), cuts=(0, 0, 0), edge=.0005, rough=0) for i in range(7)]
    P.append(slab((.014, .11, .003), red, M @ at(.004, -.09, .012, rx=-14), cuts=(0, 3, 0), edge=.001)); thing(n, clip, P, 'handL', tris=560)
book('book', 'read', strapm)
p, q = F.palm('sweep'), F.palm('sweep', 0, 'L'); u = (q - p).normalized() if False else V((.32, -.28, -1.0)).normalized(); top = p - u * .42; low = p + u * ((p.z - .16) / -u.z); B = [tube([top, p, low], [.012, .0135, .013], ash, sides=10)]
for i in range(34): a = i * 2.4; r = .035 * (i / 34) ** .5; B.append(tube([low + V((cos(a) * r, sin(a) * r, .03)), low + u * .08 + V((cos(a) * r * 1.7, sin(a) * r * 1.7, 0)), low + u * .17 + V((cos(a) * r * 2.7, sin(a) * r * 2.7, .012 * sin(i)))], [.008, .008, .004], straw, seed=i, sides=5))
B += [tube([low + V((cos(a) * .046, sin(a) * .046, h)) for a in [k / 16 * tau for k in range(17)]], .006, red, sides=6) for h in (0, -.02)]; thing('broom', 'sweep', B, tris=720)
p, q = F.palm('play'), F.palm('play', 0, 'L')                                               # a round-bellied lute lies between the two hands
c = V((p.x + .06, min(p.y, q.y) + .02, p.z - .0)); ax = (q - c).normalized(); Mx = Matrix.Translation(c) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4(); L = [ball((.115, .06, .15), darkw, Mx @ at(0, .035, 0), seg=26), slab((.21, .012, .26), ash, Mx @ at(0, -.016, 0), cuts=(5, 0, 5), edge=.005), lathe([(.036, 0), (.038, .004), (.03, .006), (.002, .003)], darkw, Mx @ at(0, -.022, .02, rx=90), sides=24), slab((.042, .024, .4), darkw, Mx @ at(0, -.01, .3), cuts=(1, 0, 4), edge=.006), slab((.055, .024, .11), darkw, Mx @ at(0, .012, .53, rx=-24), cuts=(1, 0, 1), edge=.008), slab((.08, .012, .014), darkw, Mx @ at(0, -.026, -.075), cuts=(1, 0, 0), edge=.003)] + [tube([Mx @ V((x, -.034, -.075)), Mx @ V((x * .7, -.027, .49))], .0014, brass, sides=4) for x in (-.021, -.007, .007, .021)] + [ball((.009, .009, .009), brass, Mx @ at(s * .036, .015, .505 + .025 * i), seg=8) for s in (-1, 1) for i in range(3)]
L = [o for o in L if o]; thing('lute', 'play', L, 'handL', tris=900)
def basket():
    p = F.palm('polish', 0, 'L'); c = p + V((-.07, -.05, -.05)); P = []
    for i in range(6): r = .085 + .012 * i; P.append(tube([(c.x + cos(a) * r * 1.2, c.y + sin(a) * r, c.z + .022 * i + .004 * sin(a * 12 + i * math.pi)) for a in [k / 40 * tau for k in range(41)]], .0125, straw, seed=i, sides=7))
    P.append(ball((.1, .085, .012), straw, at(c.x, c.y, c.z), seg=16)); P.append(tube(curve([(c.x - .17, c.y, c.z + .11, 0), (c.x - .13, c.y, c.z + .24, 0), (c.x, c.y, c.z + .3, 0), (c.x + .13, c.y, c.z + .24, 0), (c.x + .17, c.y, c.z + .11, 0)], 20)[:, :3].tolist(), .01, straw, sides=7))
    for i in range(12):
        a = i * 2.4; r = .1 * (i / 12) ** .5; f = V((c.x + cos(a) * r * 1.2, c.y + sin(a) * r, c.z + .17 + .03 * sin(i * 1.7))); P.append(tube([f - V((0, 0, .08)), f], .004, leafm, sides=4)); P.append(ball((.016, .016, .012), pet[1], at(*f), seg=8)); P += [ball((.02, .02, .007), pet[(i * 5) % 4], at(f.x + cos(b) * .023, f.y + sin(b) * .023, f.z - .001, rz=math.degrees(b), ry=-18), seg=8) for b in [k / 5 * tau for k in range(5)]]
    return P
thing('basket', 'polish', basket(), 'handL', tris=1300)
p = F.palm('polish', 0, 'L'); c = p + V((-.045, -.04, -.03)); thing('cup', 'polish', [lathe([(.035, 0), (.04, .006), (.047, .09), (.045, .094), (.041, .09), (.036, .012), (.004, .01)], clay, at(*c), sides=24), tube([(c.x + .046 + .03 * sin(a), c.y, c.z + .05 + .028 * cos(a)) for a in [k / 14 * math.pi for k in range(15)]], .007, clay, sides=8)], 'handL', tris=260)
thing('crystal', 'polish', [lathe([(.05, 0), (.055, .01), (.034, .03), (.045, .045)], brass, at(c.x, c.y, c.z), sides=24)], 'handL', tris=160, glow=[ball((.068, .068, .068), ball_, at(c.x, c.y, c.z + .1), seg=22)])
def needles():
    p = F.palm('polish', 0, 'L'); q = F.palm('polish'); m = (p + q) / 2 + V((0, -.05, .02)); P = [tube([m + V((s * .1, .02, -.05)), m + V((-s * .09, -.02, .09))], .0045, ash, sides=7) for s in (-1, 1)] + [ball((.009,) * 3, ash, at(*(m + V((-s * .09, -.02, .09)))), seg=8) for s in (-1, 1)]
    bm = bmesh.new(); g = [[bm.verts.new((m.x + (v / 6 - .5) * .14, m.y + .008 * sin(v * 2 + u) - .01 * u / 12, m.z + .02 - u * .02)) for v in range(7)] for u in range(13)]
    for a, b in zip(g, g[1:]):
        for j in range(6): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    thicken(bm, .012); return P + [finish(bm, wool, None, 1)]
thing('knitting', 'polish', needles(), 'handL', tris=420)
def blade():
    p = F.palm('salute', .45); d = V((0, -.1, 1)).normalized(); P = [tube([p - d * .07, p + d * .07], .014, strapm, sides=10), ball((.022, .022, .022), brass, at(*(p - d * .085)), seg=12)]; M = Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    P += [slab((.17, .024, .02), brass, M @ at(0, 0, .085), cuts=(4, 0, 0), edge=.006), slab((.04, .012, .52), steel, M @ at(0, 0, .35), cuts=(1, 0, 5), edge=.0045, rough=.001), lathe([(.02, 0), (.014, .012), (.002, .018)], steel, M @ at(0, 0, .61), sides=12)]; return P
thing('sword', 'salute', blade(), t=.45, tris=420)
def bow():
    p = F.palm('hold'); k = curve([(0, .07, -.46, .006), (0, .03, -.42, .008), (0, -.05, -.24, .012), (0, 0, 0, .015), (0, -.05, .24, .012), (0, .03, .42, .008), (0, .07, .46, .006)], 40); return [tube([p + V(q[:3]) for q in k], [q[3] for q in k], ash, sides=9), tube([p + V((0, .066, -.455)), p + V((0, .066, .455))], .0022, linen, sides=4), tube([p + V((0, 0, -.045)), p + V((0, 0, .045))], .018, strapm, sides=10)]
thing('bow', 'hold', bow(), tris=420)
def rod():
    p = F.palm('hold'); d = V((0, -.75, .7)).normalized(); tip = p + d * 1.15; return [tube(curve([(*(p - d * .3), .013), (*p, .012), (*(p + d * .6), .008), (*tip, .004)], 24)[:, :3].tolist(), [.013 - .0095 * i / 23 for i in range(24)], ash, sides=8), lathe([(.03, -.012), (.032, -.01), (.032, .01), (.03, .012)], brass, at(p.x, p.y + .08, p.z - .1, ry=90), sides=16), tube([tip, tip + V((0, -.05, -.45)), tip + V((0, -.05, -.95))], .0016, linen, sides=4), ball((.016, .016, .024), red, at(tip.x, tip.y - .05, tip.z - .92), seg=10)]
thing('rod', 'hold', rod(), tris=360)
def crook():
    p = F.palm('hold'); x, y = p.x, p.y; return [tube(curve([(x, y, .02, 0), (x + .008, y, .5, 0), (x - .004, y, 1.1, 0), (x, y, 1.45, 0), (x + .02, y - .02, 1.6, 0), (x + .08, y - .06, 1.66, 0), (x + .13, y - .1, 1.6, 0), (x + .12, y - .1, 1.52, 0)], 56)[:, :3].tolist(), [.017 - .006 * i / 55 + .0015 * sin(i * 1.1) for i in range(56)], darkw, sides=9, rough=.003), strap([(x + sin(a) * .02, y + cos(a) * .02, p.z + .16) for a in [k / 12 * tau for k in range(13)]], .06, red, .004, 14)]
thing('crook', 'hold', crook(), tris=420)
p = F.palm('stir'); d = V((-.03, -.2, .14)); thing('brush', 'stir', [tube([p - d * .5, p, p + d * .85], [.004, .008, .006], ash, sides=8), tube([p + d * .82, p + d * .92], .009, brass, sides=10), tube([p + d * .9, p + d * 1.02, p + d * 1.16], [.009, .012, .002], pet[0], sides=9)], tris=180)
def palette():
    p = F.palm('stir', 0, 'L'); c = p + V((-.08, -.07, .04)); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((cos(a) * (.13 + .02 * sin(a * 2)), sin(a) * .095, 0)) for a in [k / 30 * tau for k in range(30)]]); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.01); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); M = at(*c, rx=22); return [finish(bm, ash, M, 1, smooth=False)] + [ball((.018, .016, .008), m, M @ at(cos(.6 + i * .7) * .09, sin(.6 + i * .7) * .062, .006), seg=10) for i, m in enumerate(pet + [leafm, red])]
thing('palette', 'stir', palette(), 'handL', tris=360)
def horn():
    p = F.palm('hold'); d = V((0, -1, .22)).normalized(); M = Matrix.Translation(p - d * .16) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); k = curve([(.012, 0), (.008, .02), (.011, .05), (.012, .5), (.022, .62), (.06, .7), (.075, .715), (.072, .72), (.05, .69), (.01, .6)], 40); return [lathe([tuple(v) for v in k], brass, M, sides=24), strap([tuple(M @ V((s * .11, .03, z))) for s, z in ((0, .2), (0, .3), (0, .45), (0, .55))], .01, red, .004, 8), slab((.006, .26, .24), red, M @ at(0, .14 if (M @ V((0, .14, .3))).z < p.z else -.14, .33), cuts=(0, 6, 4), edge=.002, rough=.008)]
thing('horn', 'hold', horn(), tris=520)
def shield():
    p = F.palm('stir', 0, 'L'); M = at(p.x - .05, p.y - .07, p.z + .03, rx=24); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((cos(a) * .19, sin(a) * .19, .0)) for a in [k / 36 * tau for k in range(36)]]); bm.free(); return [lathe([(.2, -.02), (.2, -.008), (.14, .012), (.06, .024), (.004, .026)], ash, M, sides=36), tube([M @ V((cos(a) * .2, sin(a) * .2, -.012)) for a in [k / 36 * tau for k in range(37)]], .012, fe, sides=8), lathe([(.05, .02), (.045, .036), (.02, .05), (.003, .052)], steel, M, sides=20)] + [slab((.05, .16, .006), red, M @ at(cos(a) * .115, sin(a) * .115, .017, rz=math.degrees(a) - 90, rx=-7), cuts=(0, 2, 0), edge=.002) for a in [k / 5 * tau + .3 for k in range(5)]]
thing('shield', 'stir', shield(), 'handL', tris=460)
# the little cloud over the head of someone who has something to say
F.figure('bubble', [F.add('bubble', join([blob([((.17, .07, .115), (0, 0, 2.06)), ((.1, .06, .08), (.12, .0, 2.03)), ((.1, .06, .085), (-.12, 0, 2.05)), ((.035, .03, .04), (-.07, 0, 1.945), 0, 24, 0), ((.02, .02, .03), (-.1, 0, 1.905), 0, 34, 0)], bubm, .009, 4)] + [ball((.02, .014, .02), dot, at(.075 * i, -.066, 2.055), seg=10) for i in (-1, 0, 1)]), 'root', 620, 3)])
F.done(1024, views=(), aodist=.05)
