"""The houses of Kettleton: bays of half-timbered wall, bakers' bow windows, shop fronts, doors, a balcony, gables, tiled roofs, dormers, corner turrets and chimneys.
A bay is 3.1 m wide; the ground floor is 3.0 m high, a floor above it 2.6 m. The roofs lie at 47 degrees."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from town import *
reset(); made, far = [], []; W, G, U = BAY, 3.0, 2.6
tim = wood('tim', '#64442f', '#2d1d15', '#8f6a4a', bump=.010).m; oak = wood('oak', '#8f633d', '#4c3120', '#b98a58', bump=.005).m; frame = wood('frame', '#6a4c36', '#2c1d15', '#9a8060', paint='#5d7f6c', worn=.4, bump=.004).m; shut = wood('shut', '#6a4c36', '#2c1d15', '#9a8060', paint='#4f7486', worn=.45, bump=.004).m
door = wood('door', '#6a4c36', '#2c1d15', '#9a8060', paint='#a4523a', worn=.4, bump=.005).m; pl = plaster('plast', '#e2d2b0'); pl.depth = .014; pl = pl.m; st = stone('foot', '#a08a72', '#6d5a49', '#c9b698', settled=True, bump=.012).m; bk = brick('brick', '#a85f42', '#743c2b', '#c58a68', w=.25, h=.085).m
glassm = flat('pane', '#31404a', .16).m; leafm = flat('leaf', '#56703a', .8).m; fl = [flat('fl%d' % i, c, .7).m for i, c in enumerate(('#d8606a', '#e8c065', '#e9dcc8', '#b98ac0', '#d9803f'))]; bun = clay('bun', '#c08a4c', .3).m; tile = roofpaint('rtile', '#c08a70', '#8f5f4b', '#dcae8f').m; br, fe, cop = pal.brass, pal.iron, pal.copper
holes = []
back = lambda o: strip(o, lambda c, n: n.y > .85 and c.y > -.02)


def add(nm, P, parts=None, high=None, card=None, **tags):
    """card: (x0, x1, z0, z1) or a list of corners makes the far card"""
    o = back(join(windows_in(P, holes))); parts = parts or {}; made.append((nm, o, high, parts, dict(size=4, **tags)))
    if card: x = [c[0] for c in card] if isinstance(card, list) else card[:2]; far.append(('f' + nm, high or o, min(x), max(x), *( (0, 1) if isinstance(card, list) else card[2:]), card if isinstance(card, list) else None, {k: v for k, v in parts.items() if k == 'glow'}, dict(size=30)))


def casement(x, z, w, h, seed=0, m=None, bars=(1, 2), y=0.0, arch=0.0):
    """a window in its frame: glass 7 cm deep, rails and small bars"""
    holes.append((x, z, w, h)); m = m or frame; P = [box(w, .02, h, glassm, x, y + .06, z)] if not arch else []; P += [beam(.075, .1, h + .1, m, x + s * (w / 2 + .01), y, z - .05, seed + s, edge=.008, cuts=(0, 0, 0)) for s in (-1, 1)] + [beam(w + .1, .1, .08, m, x, y, z - .07, seed + 3, edge=.008, cuts=(0, 0, 0)), beam(w + .1, .1, .08, m, x, y, z + h - .01, seed + 4, edge=.008, cuts=(0, 0, 0))]
    P += [box(.045 if n * 2 != bars[0] + 1 else .06, .05, h, m, x - w / 2 + w * n / (bars[0] + 1), y + .02, z, seed + 5) for n in range(1, bars[0] + 1)] + [box(w, .045, .035, m, x, y + .02, z + h * n / (bars[1] + 1), seed + 6) for n in range(1, bars[1] + 1)]; return P


def shutters(x, z, w, h, seed=0, m=None, open_=6):
    m = m or shut; P = []
    for s in (-1, 1):
        M = at(x + s * (w / 2 + .06), -.05, z) @ at(rz=-s * open_); sw = w * .44; P += [beam(sw, .035, h, m, s * sw / 2, 0, 0, seed + s, M, .006, cuts=(0, 0, 0))] + [box(sw * .92, .02, .07, m, s * sw / 2, -.026, h * q, seed + 2, M) for q in (.12, .8)] + [box(.05, .012, h * .3, frame, s * sw / 2, -.024, h * .35, seed + 3, M)]
    return P


def flowerbox(x, z, w, seed=0): return [beam(w, .2, .17, oak, x, -.17, z, seed, edge=.008, cuts=(1, 0, 0))] + [box(.04, .16, .1, tim, x + s * w * .36, -.13, z - .1, seed) for s in (-1, 1)] + blossoms(x, -.18, z + .13, w * .95, fl, leafm, seed, 9)


def ground(brickwork=False, hole=None, full=False):
    """the foot of real stones, the wall above it, a sill and a head beam"""
    P = [] if full else dressed_stone(W, .78, st, seed=3 if not brickwork else 5, row=.26, y=-.03)
    m = bk if brickwork else pl; z0 = 0 if full else .78; hh = None if hole is None else (hole[0], hole[1] - z0, *hole[2:]); P.append(face(W, G - z0, m, hh, .04, at(0, 0, z0), 11, .8, .010 if not brickwork else .004))
    if not full: P.append(beam(W, .12, .12, tim if not brickwork else st, 0, -.05, .76, 12))
    P.append(beam(W, .2, .24, tim, 0, -.07, G - .24, 13, rough=.008)); return P


def posts(xs, z0, z1, seed=20): return [beam(.19 if abs(x) < 1.4 else .13, .14, z1 - z0, tim, x, -.045, z0, seed + i, rough=.007) for i, x in enumerate(xs)]


def upper(seed=0, xs=(-1.485, 1.485)):
    """a floor above: plaster between timbers, its foot a carved beam on brackets"""
    P = [face(W, U, pl, None, .04, None, 30 + seed, .8, .010), beam(W, .2, .2, tim, 0, -.07, 0, 31 + seed, rough=.008), beam(W, .15, .16, tim, 0, -.05, U - .16, 32 + seed)] + posts(xs, .2, U - .16, 33 + seed); return P + [mould(W, ((0, 0), (.03, .01), (.045, .05), (.0, .07)), tim, at(0, -.165, .06), 36, 1.6)]


rec = (-W / 2, W / 2, 0, G); recu = (-W / 2, W / 2, 0, U)
# ---------------------------------------------------------------- ground floor
P = ground() + posts((-1.485, 0, 1.485), .88, G - .24) + [strut((-1.4, .95, -.045), (-.1, 2.7), .13, tim, 41, .08), strut((1.4, .95, -.045), (.1, 2.7), .13, tim, 42, -.08)]; add('ket_g_wall', P, card=rec)
P = ground() + posts((-1.485, -.86, .86, 1.485), .88, G - .24, 50) + casement(0, 1.12, 1.1, 1.3, 55, bars=(3, 2)) + shutters(0, 1.1, 1.2, 1.34, 57)[:0] + flowerbox(0, .9, 1.5, 3); add('ket_g_win', P, dict(glow=glows([litpane(0, 1.12, 1.1, 1.3, .035)])), card=rec)
P = ground(True) + casement(0, 1.15, 1.0, 1.25, 65, bars=(1, 2)) + shutters(0, 1.13, 1.1, 1.3, 67) + [bar(1.5, .2, .1, st, 0, -.06, 1.0, 68, .015, None, (0, 0, 0), segs=1)] + [slab((.24, .13, .3), bk, at(-.6 + .2 * i, -.03, 2.55 + .0 * i, ry=(i - 3) * 7), 70 + i, (0, 0, 0), .01, segs=1) for i in range(7)]; add('ket_g_brick', P, dict(glow=glows([litpane(0, 1.15, 1.0, 1.25, .035)])), card=rec)
P = ground(True); P += [slab((.1, .5, .1), oak, at(-1.1 + .22 * (i % 11), -.2, .06 + .105 * (i // 11), rx=90, ry=i * 40), 80 + i, (0, 0, 0), .025, .004, segs=1) for i in range(0)] ; made_logs = []
for i in range(34): r = .055 + .012 * (i * 7 % 3); q = i % 12; P.append(lathe([(r, -.24), (r, .24), (0, .24)], (oak, tim)[i % 2], at(-1.2 + .215 * q + .1 * ((i // 12) % 2), -.26, .1 + .12 * (i // 12), rx=90), 80 + i, 6)) if q < 11 else None
P += [beam(.08, .5, .7, tim, s * 1.36, -.26, 0, 118 + s) for s in (-1, 1)] + [beam(2.9, .62, .06, oak, 0, -.3, .7, 119, edge=.008)]; add('ket_g_logs', P, card=rec)
dw, dh, dr = .56, 1.75, .42; P = ground(False, (0, 0, dw + .02, dh, dr), True) + posts((-1.485, 1.485), 0, G - .24, 90) + arch(dw, dh, dr, .2, .2, st, seed=91, n=9, y=-.05, edge=.02) + [q for s in (-1, 1) for q in [bar(.24 + .06 * (i % 2), .2, .43, st, s * (dw + .13), -.05, .01 + .435 * i, 95 + i + s, .02, None, (0, 0, 0), segs=1) for i in range(4)]]
for i in range(5): x = -.448 + .224 * i; P.append(beam(.215, .05, dh + dr * math.sqrt(max(0, 1 - (min(.5, abs(x)) / dw) ** 2)) - .02, door, x, .1, 0, 100 + i, edge=.006, cuts=(0, 0, 0)))
P += [box(.95, .03, .07, fe, 0, .06, z) for z in (.35, 1.55)] + [ball((.04, .05, .04), br, at(.36, .04, 1.0), seg=8), ring(.07, .012, br, at(0, .055, 1.38, rx=90), n=10, sides=5), beam(1.7, .75, .13, st, 0, -.42, 0, 108, edge=.03, rough=.012), beam(1.25, .4, .13, st, 0, -.22, .12, 109, edge=.025, rough=.01)]
P += [tube([(.98, -.05, 2.35), (.98, -.3, 2.42), (.98, -.36, 2.3)], .016, fe, sides=5)]; LP, lg = lantern(at(.98, -.36, 2.3), fe, fe, .75); P += LP + [box(.5, .025, .34, oak, -1.02, -.03, 1.5, 111), box(.36, .01, .05, br, -1.02, -.05, 1.68)]; add('ket_g_door', P, dict(glow=glows([(lg, '#ffb45c', '#ffd890')])), card=rec)
# a baker's bow window with loaves behind the glass
bw = 1.12; pts = [(bw * sin(a), -.44 * (cos(a) ** .8)) for a in np.linspace(-pi / 2, pi / 2, 7)]; P = ground(True, (0, .85, bw - .02, 1.45, 0)) + posts((-1.485, 1.485), .88, G - .24, 120); g = []
for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
    a = math.degrees(math.atan2(y1 - y0, x1 - x0)); L = math.hypot(x1 - x0, y1 - y0); M = at((x0 + x1) / 2, (y0 + y1) / 2, 0, rz=a); P += [box(L, .04, .62, frame, 0, 0, .2, 130 + i, M), box(L * .7, .02, .4, shut, 0, -.03, .3, 131 + i, M), beam(L + .04, .14, .08, oak, 0, -.02, .82, 132 + i, M, edge=.008, cuts=(0, 0, 0)), box(L, .05, .06, frame, 0, 0, 2.24, 133 + i, M), box(L, .04, .035, frame, 0, 0, 1.38, 134 + i, M), box(L, .04, .035, frame, 0, 0, 1.8, 135 + i, M), box(.05, .05, 1.4, frame, -L / 2, 0, .88, 136 + i, M)]
    bm = bmesh.new(); h0, h1 = 2.3, 2.72; q = [bm.verts.new(v) for v in ((x0 * 1.1, y0 * 1.18 - .02, h0), (x1 * 1.1, y1 * 1.18 - .02, h0), (x1 * .75, -.02, h1), (x0 * .75, -.02, h1))]; bm.faces.new(q); P.append(finish(bm, cop, None, 140 + i, smooth=False))
P.append(box(.05, .05, 1.4, frame, pts[-1][0], pts[-1][1], .88)); P += [slab((2 * bw, .5, .03), oak, at(0, -.15, z), 145, (0, 0, 0), 0) for z in (.9, 1.45)] + [strip(bar(2 * bw, .4, .2, st, 0, -.18, 0, 146, .02, segs=1), lambda c, n: False)]
for i in range(17):
    row, q = i // 9, i % 9; x = -.9 + .225 * q + .1 * row; yy = -.05 - .2 * math.sqrt(max(0, 1 - (x / bw) ** 2)); k = i % 4; P.append(ball(((.1, .08, .065), (.075, .075, .07), (.13, .06, .055), (.09, .09, .045))[k], bun, at(x, yy, (.97, 1.52)[row], rz=i * 40), 150 + i, 8, .006))
P += [lathe([(.05, 0), (.16, .03), (.17, .05), (.02, .05)], pal.cream, at(x, -.2, 1.47), 170, 10) for x in (-.5, .5)]; g.append(litpane(0, .92, 2 * bw - .1, 1.32, .05, warm=1.05, nu=8, curtain=2)); add('ket_g_bow', P, dict(glow=glows(g)), card=rec)
# a shop front
P = ground(False, (0, .72, 1.28, 1.42, 0), True) + posts((-1.485, 1.485), 0, G - .24, 180) + [box(2.62, .06, .62, shut, 0, -.02, .06, 181)] + [box(.7, .02, .4, frame, -.86 + .86 * i, -.06, .17, 182 + i) for i in range(3)] + [beam(2.8, .3, .07, oak, 0, -.08, .68, 185, edge=.01), beam(2.9, .16, .44, shut, 0, -.05, 2.2, 186, edge=.02), mould(2.95, CORNICE, shut, at(0, -.12, 2.42), 187, 3), box(2.3, .012, .26, br, 0, -.135, 2.29, 188), box(2.24, .012, .2, shut, 0, -.142, 2.32, 189)]
P += [beam(.09, .14, 1.46, frame, x, -.02, .74, 190 + i, edge=.01, cuts=(0, 0, 0)) for i, x in enumerate((-1.26, -.42, .42, 1.26))] + [box(2.5, .05, .04, frame, 0, .0, 1.78)] + [slab((2.5, .4, .03), oak, at(0, .2, z), 195, (0, 0, 0), 0) for z in (.78, 1.3)]
for i in range(18):
    x = -1.1 + .13 * i * 1.0; z = .8 if i % 2 else 1.32; m = (cop, pal.teal, pal.cream, fl[0], br, pal.pot)[i % 6]; k = .75 + .25 * (i * 5 % 3) / 2; P.append(lathe([(.06 * k, 0), (.095 * k, .05 * k), (.09 * k, .16 * k), (.05 * k, .2 * k), (.06 * k, .23 * k), (0, .25 * k)], m, at(x, .1, z), 200 + i, 8))
add('ket_g_shop', P, dict(glow=glows([litpane(0, .76, 2.5, 1.4, .22, warm=1.05, nu=8, curtain=2)])), card=rec)
# ---------------------------------------------------------------- the floors above
P = upper() + [strut((-1.4, .22, -.045), (1.4, 2.42), .14, tim, 210, .1, n=4), strut((1.4, .22, -.05), (-1.4, 2.42), .14, tim, 211, .1, n=4)]; add('ket_u_cross', P, card=recu)
P = upper(1, (-1.485, 0, 1.485)) + [strut((-1.4, 1.3, -.045), (-.75, .22), .12, tim, 215, -.14), strut((1.4, 1.3, -.045), (.75, .22), .12, tim, 216, .14), strut((-.1, 1.3, -.045), (-.7, 2.42), .12, tim, 217, .14), strut((.1, 1.3, -.045), (.7, 2.42), .12, tim, 218, -.14)]; add('ket_u_plain', P, card=recu)
P = upper(2, (-1.485, -.68, .68, 1.485)) + casement(0, .82, 1.0, 1.22, 220) + shutters(0, .8, 1.36, 1.28, 222) + flowerbox(0, .58, 1.3, 7) + [strut((-1.4, .24, -.045), (-.74, .76), .11, tim, 224), strut((1.4, .24, -.045), (.74, .76), .11, tim, 225)]; add('ket_u_win', P, dict(glow=glows([litpane(0, .82, 1.0, 1.22, .035)])), card=recu)
P = upper(3, (-1.485, 0, 1.485)) + [q for s in (-1, 1) for q in casement(s * .73, .85, .82, 1.15, 230 + s, shut) + [strut((s * 1.4, .24, -.045), (s * .1, .74), .11, tim, 232 + s, -.05 * s)]] + [beam(W, .12, .1, tim, 0, -.05, .68, 236)] + blossoms(0, -.12, .8, 2.7, fl, leafm, 12, 0); add('ket_u_twin', P, dict(glow=glows([litpane(s * .73, .85, .82, 1.15, .035) for s in (-1, 1)])), card=recu)
P = upper(4, (-1.485, -.62, .62, 1.485)) + casement(0, .22, 1.06, 1.95, 240, bars=(1, 3)) + [beam(2.7, .95, .1, oak, 0, -.5, .02, 243, edge=.012), beam(2.8, .08, .09, oak, 0, -.94, .92, 244, edge=.012)] + [beam(.09, .09, 1.05, oak, x, -.93, .02, 245, edge=.01, cuts=(0, 0, 0)) for x in (-1.34, 1.34)] + [beam(.08, .86, .08, oak, s * 1.34, -.5, .92, 246) for s in (-1, 1)] + [spindle(.82, .035, frame, at(-1.12 + .28 * i, -.93, .1), i, 5) for i in range(9)] + [spindle(.82, .035, frame, at(s * 1.34, -.7 + .3 * i, .1), i, 5) for i in range(2) for s in (-1, 1)] + [strut((0, -.5), (0, 0), .12, tim, 1) for _ in range(0)]
P += [tube([(s * 1.1, -.06, -.62), (s * 1.1, -.2, -.25), (s * 1.1, -.85, -.02)], .06, tim, None, 248 + s, 4, square=1) for s in (-1, 1)] + blossoms(0, -1.02, .8, 2.6, fl, leafm, 19, 17, .16, .06); add('ket_u_balcony', P, dict(glow=glows([litpane(0, .22, 1.06, 1.95, .035)])), card=recu)
P = [beam(.26, .26, U, tim, 0, 0, 0, 250, edge=.025, rough=.01), beam(.34, .34, .14, tim, 0, 0, U - .3, 251, edge=.04), tube([(0, 0, -.55), (-.02, -.02, -.3), (-.1, -.1, 0)], .11, tim, None, 252, 4, square=1)]; made.append(('ket_post', join(P), None, {}, dict(size=3)))
P = [bar(.5 if i % 2 else .34, .34 if i % 2 else .5, .485, st, .06 if i % 2 else -.02, .06 if not i % 2 else -.02, .5 * i, 260 + i, .025, None, (0, 0, 0), .008, segs=1, chips=.03) for i in range(6)]; made.append(('ket_quoin', join(P), None, {}, dict(size=3)))
# ---------------------------------------------------------------- gables 9.2 m wide, 4.93 m high
HW, HT = 4.6, 4.93; tn = HT / HW
def tri(mat, t=.04):
    bm = bmesh.new(); xs = np.linspace(-HW, HW, 13); b = [bm.verts.new((x, noise.noise(V((x, 0, 3))) * .01, 0)) for x in xs]; m_ = [bm.verts.new((x, noise.noise(V((x, 2, 3))) * .012, max(0.001, (HW - abs(x)) * tn))) for x in xs]
    for i in range(12):
        q = list(dict.fromkeys((b[i], b[i + 1], m_[i + 1], m_[i]))); bm.faces.new(q)
    o = finish(bm, mat, None, 270, smooth=False); o['wall'] = 1; return o
for i, nm in enumerate(('ket_gable', 'ket_gable_b')):
    P = [tri(pl), beam(2 * HW, .22, .22, tim, 0, -.07, 0, 280 + i, rough=.01, cuts=(4, 0, 0)), beam(2 * (HW - 2.0 / tn), .16, .18, tim, 0, -.055, 2.0, 281 + i, cuts=(2, 0, 0)), beam(2 * (HW - 3.5 / tn), .15, .15, tim, 0, -.055, 3.5, 282 + i, cuts=(0, 0, 0))]
    P += [beam(.17, .14, (min(2.0, (HW - abs(x)) * tn) if abs(x) > .9 else 2.0) - .2, tim, x, -.045, .2, 283 + k) for k, x in enumerate((-3.4, -2.3, -1.05, 1.05, 2.3, 3.4))] + [beam(.16, .14, 1.35, tim, 0, -.045, 3.6, 290, cuts=(0, 0, 0))] + [strut((s * 2.25, .25, -.05), (s * 1.12, 1.95), .12, tim, 291 + s, .1 * s) for s in (-1, 1)] + [strut((s * 1.9, 2.2, -.05), (s * .15, 3.5), .12, tim, 293 + s, .1 * s) for s in (-1, 1)]
    if i == 0: P += casement(-.0, .55, 1.3, 1.25, 295, bars=(3, 2)) + flowerbox(0, .3, 1.7, 21) + shutters(0, .5, 1.36, 1.3, 297)[:0]; g = [litpane(0, .55, 1.3, 1.25, .035)]
    else: P += [beam(.3, .05, 1.5, door, -.45 + .3 * k, -.02, .28, 300 + k, edge=.006, cuts=(0, 0, 0)) for k in range(4)] + [box(1.15, .03, .06, fe, 0, -.055, z) for z in (.6, 1.45)] + [beam(.2, 1.5, .2, tim, 0, -.75, 2.55, 304), tube([(0, -1.35, 2.6), (0, -1.35, 1.9)], .012, pal.rope, sides=5), ring(.09, .022, fe, at(0, -1.35, 1.82, rx=90), n=8, sides=5), lathe([(.0, 0), (.24, .02), (.27, .25), (.2, .5), (.06, .56), (.09, .66)], pal.rope, at(0, -1.35, 1.1), 306, 10, .012)] + [beam(.12, .12, .8, tim, 0, -.5, 0, 307, at(0, 0, 2.05) @ at(rx=-50))]; g = []
    add(nm, P, dict(glow=glows(g)) if g else {}, card=[(-HW, 0), (HW, 0), (0, HT)])
# ---------------------------------------------------------------- roofs: a panel 3.1 by 3.75 m, a ridge, a carved bargeboard
L = 3.75
for i, nm in enumerate(('ket_roof', 'ket_roof_b')):
    lo = tilecourse(W, L, 11, tile, i * 7 + 2); hi = tiles_real(W, L, 11, tile, i * 7 + 2, moss=(.35, 1.0)[i], lost=(.004, .02)[i]); made.append((nm, lo, hi, {}, dict(size=5))); far.append(('f' + nm, hi, -W / 2, W / 2, 0, L, None, {}, dict(size=30)))
P = [];  n = 9
for k in range(n): P.append(setmoss(tube([(-W / 2 + W * (k - .06) / n, 0, .0), (-W / 2 + W * (k + 1.02) / n, 0, .02)], [.165, .14], tile, None, 320 + k, 7, .006), .5 * (k % 3 == 0)))
made.append(('ket_ridge', strip(join(P), lambda c, n: c.z < -.08), None, {}, dict(size=3)))
bm = bmesh.new(); m = 30; rows = [[bm.verts.new((x, y, z)) for x, y in ((-.02, .1), (-.02, -.06), (-.02, -.06), (0, 0))][:0] for z in ()]; prev = None
for k in range(m + 1):                                                            # a board with a scalloped lower edge, along the slope
    z = L * k / m; low = -.24 - .06 * abs(sin(k / m * pi * 5)); v = [bm.verts.new(p) for p in ((-.05, .05, z), (-.05, low, z), (.0, low, z), (.0, .05, z))]
    if prev:
        for a in range(4): bm.faces.new((prev[a], prev[(a + 1) % 4], v[(a + 1) % 4], v[a]))
    prev = v
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); made.append(('ket_barge', finish(bm, frame, at(0, 0, 0, rz=0), 330, smooth=False), None, {}, dict(size=4)))
# ---------------------------------------------------------------- a dormer: front at y 0, it runs back into the roof
P = [tri2 for tri2 in ()]; dwd, dht = 1.7, 1.45; P = [face(dwd, dht, pl, None, .04, None, 340, .8, .006), beam(dwd + .1, .16, .14, tim, 0, -.05, 0, 341), beam(dwd + .1, .14, .13, tim, 0, -.05, dht - .1, 342)] + [beam(.14, .13, dht, tim, s * (dwd / 2 - .05), -.04, 0, 343 + s, cuts=(0, 0, 0)) for s in (-1, 1)] + casement(0, .3, 1.05, .95, 345) + [bar(.04, 1.7, dht, pl, s * dwd / 2, .87, 0, 347, 0, None, (0, 0, 0)) for s in (-1, 1)]
bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-dwd / 2 - .02, -.0, dht), (dwd / 2 + .02, -.0, dht), (0, -.0, dht + .95))]); P.append(finish(bm, pl, None, 348, smooth=False)); P += [ball((.16, .05, .16), glassm, at(0, 0, dht + .32), seg=10), ring(.17, .03, tim, at(0, -.02, dht + .32, rx=90), n=12, sides=5)] + blossoms(0, -.12, .22, 1.2, fl, leafm, 31, 7); sl = math.degrees(math.atan2(.95, dwd / 2)); rl = math.hypot(.95, dwd / 2) + .32; H_ = None; hi = [dup(join(P))]; P = [hi[0]]
lo_ = []; hh = []
for s in (-1, 1):
    M = at(0, 1.05, dht + .97) @ at(rz=90 * s) @ at(rx=-(90 - sl)) @ at(0, 0, -rl)
    q = tilecourse(2.6, rl, 5, tile, 350 + s, .015); q.data.transform(M); lo_.append(q); q = tiles_real(2.6, rl, 5, tile, 350 + s, .015, moss=.6); q.data.transform(M); hh.append(q)
rd = tube([(0, -.28, dht + .98), (0, 2.3, dht + .99)], .1, tile, None, 355, 6); lo_ += [rd]; hh += [dup(rd)]; bo = [q for s in (-1, 1) for q in [beam(.06, .05, rl, frame, 0, 0, 0, 356, at(0, -.27, dht + .93) @ at(ry=s * (90 - sl) + 180), cuts=(0, 0, 0))]]
base = join(windows_in(P + bo, holes)); made.append(('ket_dormer', strip(join([dup(base)] + lo_), lambda c, n: n.y > .85), join([base] + hh), dict(glow=glows([litpane(0, .3, 1.05, .95, .035)])), dict(size=3)))
# ---------------------------------------------------------------- a turret on the corner of a house: a corbel, eight sides, a pointed hat
n = 8; rr = 1.12; P = [lathe([(.1, -1.35), (.28, -1.2), (.36, -.8), (.7, -.45), (.78, -.3), (1.1, -.1), (1.2, 0), (1.2, .12), (1.1, .14)], tim, None, 360, n, flat=True)]; g = []; TH = 3.9
for i in range(n):
    a = (i + .5) / n * 360; M = at(rz=a) @ at(0, -rr * cos(pi / n) - .02, .12); w = 2 * rr * sin(pi / n); wl = face(w, TH - .12, pl, None, .03, None, 361 + i, 1.5, .004); P += [wl, box(w, .08, .12, tim, 0, -.03, 1.15, 370, M), box(w, .08, .12, tim, 0, -.03, 0, 370, M), box(w, .08, .12, tim, 0, -.03, TH - .26, 371, M), beam(.13, .13, TH - .12, tim, -w / 2, -.0, 0, 372 + i, M, cuts=(0, 0, 0))]
    if i in (0, 2, 4, 6, 7, 1): q = casement(0, 1.35, .55, 1.3, 380 + i, bars=(1, 2)); windows_in([wl], holes); [o.data.transform(M) for o in q]; P += q; o, c = litpane(0, 1.35, .55, 1.3, .035, nu=2, nv=3, curtain=2); o.data.transform(M); g.append((o, '#e89038', '#ffd080'))
    wl.data.transform(M)
    if i not in (0, 2, 4, 6, 7, 1): P.append(strut((-w / 2 + .06, 1.3, -.03), (w / 2 - .06, TH - .3), .1, tim, 385)); P[-1].data.transform(M)
hat = [(1.62, -.12), (1.5, .1), (1.08, .8), (.72, 1.7), (.4, 2.7), (.14, 3.7), (.05, 4.0)]; hl = lathe(hat, tile, at(0, 0, TH), 390, 16, .01); R = random.Random(7); hh = [dup(hl)]
for j in range(17):
    t = j / 17; s_ = np.interp(t, np.linspace(0, 1, 7), [h[0] for h in hat]); z = np.interp(t, np.linspace(0, 1, 7), [h[1] for h in hat]); s2 = np.interp(min(1, t + .1), np.linspace(0, 1, 7), [h[0] for h in hat]); z2 = np.interp(min(1, t + .1), np.linspace(0, 1, 7), [h[1] for h in hat]); m = max(6, int(tau * s_ / .21)); an = math.degrees(math.atan2(s_ - s2, z2 - z))
    for k in range(m): hh.append(setmoss(slab((tau * s_ / m * .95, .035, math.hypot(s_ - s2, z2 - z) * 1.0), tile, at(0, 0, TH) @ at(rz=(k + .5 * (j % 2)) / m * 360) @ at(0, -s_ - .015, z) @ at(rx=-an) @ at(0, 0, math.hypot(s_ - s2, z2 - z) / 2), 400 + j * 50 + k, (0, 0, 0), .008, .003, segs=1), .4 * R.random()))
tp = [lathe([(.05, 3.9), (.09, 4.0), (.05, 4.1), (.03, 4.5), (.08, 4.58), (.08, 4.66), (.0, 4.74)], cop, at(0, 0, TH), 395, 8)]; P += tp; base = join(P); made.append(('ket_turret', join([dup(base), hl]), join([base] + hh), dict(glow=glows(g)), dict(size=6)))
# ---------------------------------------------------------------- chimneys
P = []
for j in range(11): k = .74 - .012 * j; P.append(slab((k + (.1 if j in (9, 10) else 0), k + (.1 if j in (9, 10) else 0), .335), bk, at(.03 * sin(j * .8), .02 * sin(j), .165 + .33 * j, rz=1.5 * sin(j * 1.7)), 500 + 0 * j, (0, 0, 0), .015, .006, segs=1))
P += [bar(.96, .96, .1, st, 0, 0, 3.62, 511, .02, segs=1)] + [lathe([(.13, 0), (.15, .1), (.11, .5), (.15, .56), (.14, .62), (.1, .6)], pal.pot, at(x, y, 3.7), 512, 9, .006) for x, y in ((-.18, -.15), (.2, .12))] + [box(.3, .02, .3, fe, 0, -.35, 2.2)]; made.append(('ket_chimney', join(P), None, {}, dict(size=4)))
for m in made: print('tris', m[0], tri_count(m[1]), m[2] and tri_count(m[2]))
town(made, 'town_kwall', 2048, far, reach=.07)
