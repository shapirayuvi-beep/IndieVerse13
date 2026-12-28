"""The Clockwork Observatory, its shell: 26 wall panels 5.07 m wide and 9 m high round a hall of 22 m radius, a dome of enamel and brass ribs with a slit open to the night,
a floor inlaid with moons, the corridor. Panels face -Y; wedges are modelled round the middle of the hall, which is the origin, toward +X."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from rooms import *
reset(); made = []; R = random.Random(8); RAD = 22.0; WED = 341.5 / 26; W = 5.07; H = 9.0
br = pal.brass; wal = wood('cwal', '#5d3b26', '#2b1a12', '#8a5c3a', bump=.004).m; wal2 = wood('cwal2', '#74492c', '#3a2316', '#9c6b44', bump=.004).m; en = clay('enam', '#1d4166', glaze=.75).m; en2 = clay('enam2', '#2f6f7c', glaze=.75).m; iv = clay('ivory', '#d8c9a4', glaze=.5).m; ma = stone('cmarb', '#b9b0a0', '#8d8474', '#d6cfc0', mossy=False, bump=.002).m; mb = stone('cdark', '#2c4652', '#182a34', '#47666f', mossy=False, bump=.002).m; bookc = [leather('cb%d' % i, c).m for i, c in enumerate(('#6e2f2a', '#2f4a45', '#7a5a2c', '#303c5c', '#54365a', '#8a7a58'))]
def star(x, z, r, y, m=br, n=4, M=None):
    """a flat star of brass with long and short points"""
    bm = bmesh.new(); vs = [bm.verts.new((x + sin(i * pi / n) * r * (1 if i % 2 == 0 else .36), y, z + cos(i * pi / n) * r * (1 if i % 2 == 0 else .36))) for i in range(n * 2)]; c = bm.verts.new((x, y - r * .16, z))
    for i in range(n * 2): bm.faces.new((c, vs[i], vs[(i + 1) % (n * 2)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, m, M, int(x * 9), smooth=False)
def frame():
    """what every panel has: a plinth, a dado of walnut, brass rails, a rib of brass at each side and the cornice"""
    P = [mould(W, ((0, 0), (.1, 0), (.1, .16), (.07, .22), (0, .24)), mb, None, 1)] + panelling(W, 1.05, wal, wal2, at(0, 0, .2), 2, 5) + [mould(W, ((0, 0), (.05, .0), (.09, .04), (.09, .09), (.05, .13), (0, .13)), br, at(0, 0, 1.2), 3), mould(W, CORNICE, wal, at(0, 0, 8.45), 4), mould(W, ((0, 0), (.06, .02), (.06, .08), (0, .1)), br, at(0, -.2, 8.75), 5), bar(W, .3, .14, wal, 0, -.1, 8.86, 6)]
    for s in (-1, 1): P += [tube([(s * (W / 2 - .02), -.08, .3), (s * (W / 2 - .02), -.08, 8.5)], .085, br, sides=8)] + [lathe([(.1, 0), (.15, .03), (.15, .09), (.11, .12), (.14, .16), (.09, .2)], br, at(s * (W / 2 - .02), -.08, z), 7, 12) for z in (.26, 1.24, 4.75, 8.2)]
    return P
def enamel(x, z, w, h, sd, m=en):
    """a panel of enamel in a brass frame"""
    P = [slab((w, .03, h), m, at(x, -.02, z + h / 2), sd, (5, 0, 6), .02, .003)] + [tube([(x - w / 2, -.045, z), (x + w / 2, -.045, z), (x + w / 2, -.045, z + h), (x - w / 2, -.045, z + h), (x - w / 2, -.045, z)], .02, br, sides=6, square=1)]
    return P + [ball((.03, .02, .03), br, at(x + a * (w / 2 - .06), -.05, z + h / 2 + b * (h / 2 - .06)), seg=8) for a in (-1, 1) for b in (-1, 1)]
back = lambda: [face(W, H, wal, None, .05, at(0, .06, 0), 9, .6, .003)]
P = frame() + back()                                                             # A: enamel, a sunburst, pipes
for i in range(3): P += enamel(-1.55 + 1.55 * i, 1.6, 1.38, 2.9, 20 + i, en if i != 1 else en2) + enamel(-1.55 + 1.55 * i, 5.1, 1.38, 3.0, 24 + i, en2 if i != 1 else en)
P += [star(0, 3.05, .5, -.06, br, 8), ring(.62, .018, br, at(0, -.05, 3.05, rx=90), n=30), star(-1.55, 6.6, .34, -.06), star(1.55, 6.6, .34, -.06), ring(.44, .014, br, at(0, -.05, 6.6, rx=90), n=26), ball((.3, .05, .3), iv, at(0, -.04, 6.6), seg=20)] + [star(x, z, .1, -.05) for x, z in ((-1.9, 3.9), (-1.3, 2.4), (-1.6, 3.1), (1.2, 3.7), (1.8, 2.6), (1.6, 2.0))]
P += [tube([(-2.2, -.12, 4.78), (2.2, -.12, 4.78)], .045, br, sides=8), tube([(-2.2, -.12, 4.92), (2.2, -.12, 4.92)], .03, pal.copper, sides=8)]; made.append(('clock_wall', join(P), {}, dict(size=9)))
P = frame() + back()                                                             # B: a wall of books and instruments, five metres high, enamel over it
for q in range(9): P.append(bar(4.7, .4, .045, wal2, 0, -.2, 1.34 + .44 * q, 40 + q, .008))
P += [bar(.06, .42, 3.6, wal2, x, -.2, 1.34, 50 + i, .008) for i, x in enumerate((-2.36, -.8, .8, 2.36))] + [mould(4.8, CORNICE, wal2, at(0, -.3, 4.86), 54), bar(4.8, .4, .06, wal2, 0, -.2, 5.1, 55)]
for q in range(8):
    for c in (-1.58, 0, 1.58):
        x = c - .7; gap = R.random() < .3
        while x < c + .68:
            if gap and abs(x - c) < .28: x = c + .3; continue
            w = R.uniform(.035, .075); hh = R.uniform(.24, .37); d = R.uniform(.2, .28); P.append(slab((w, d, hh), bookc[R.randrange(6)], at(x + w / 2, -.36 + d / 2, 1.385 + .44 * q + hh / 2, ry=R.choice((0, 0, 0, 0, 6))), R.randrange(99), (0, 0, 0), .006, 0, segs=1)); x += w + .003
        if gap:
            k = R.randrange(3); z = 1.385 + .44 * q
            P += [ball((.12, .12, .12), (iv, en2, br)[k], at(c, -.24, z + .2), seg=14), ring(.15, .01, br, at(c, -.24, z + .2, rx=70), n=20), lathe([(.09, 0), (.07, .03), (.02, .06), (.02, .1)], br, at(c, -.24, z), 5, 12)] if k < 2 else [lathe([(.09, 0), (.09, .02), (.03, .03), (.09, .14), (.09, .15), (.03, .16), (.03, .17), (.09, .28), (.09, .3)], br, at(c, -.24, z), 5, 12)]
P += [tube([(-2.35, -.5, 4.72), (2.35, -.5, 4.72)], .025, br, sides=7)] + [x for i in range(3) for x in enamel(-1.55 + 1.55 * i, 5.55, 1.38, 2.6, 60 + i, (en, en2, en)[i])] + [star(0, 6.85, .42, -.06, br, 6), star(-1.55, 6.85, .24, -.06), star(1.55, 6.85, .24, -.06)]
made.append(('clock_wall_b', join(P), {}, dict(size=10)))
P = frame() + back() + enamel(0, 1.5, 4.5, 6.75, 70, en)                          # C: a great star chart, rings and paths of planets in brass and ivory
for i, r in enumerate((.5, .85, 1.25, 1.7, 2.1)): P += [ring(r, .014, br, at(0, -.05, 4.9, rx=90), n=44), ball((.07 + .02 * (i % 3),) * 3, (iv, pal.copper, en2, iv, br)[i], at(cos(i * 2.1 + .4) * r, -.06, 4.9 + sin(i * 2.1 + .4) * r), seg=12)]
P += [star(0, 4.9, .3, -.08, br, 8)] + [tube([(cos(a) * .4, -.05, 4.9 + sin(a) * .4), (cos(a) * 2.14, -.05, 4.9 + sin(a) * 2.14)], .006, br, sides=4) for a in np.linspace(0, tau, 13)[:-1]] + [star(x, z, .09, -.05) for x, z in ((-1.9, 7.6), (-1.5, 7.2), (-1.1, 7.7), (1.3, 7.5), (1.8, 7.1), (1.9, 7.8), (-1.8, 2.3), (-1.2, 1.9), (1.4, 2.2), (1.9, 1.9), (1.0, 1.8))]
P += [tube([(-1.9, -.05, 7.6), (-1.5, -.05, 7.2), (-1.1, -.05, 7.7)], .005, br, sides=4), tube([(1.3, -.05, 7.5), (1.8, -.05, 7.1), (1.9, -.05, 7.8)], .005, br, sides=4), tube([(-1.8, -.05, 2.3), (-1.2, -.05, 1.9)], .005, br, sides=4), tube([(1.0, -.05, 1.8), (1.4, -.05, 2.2), (1.9, -.05, 1.9)], .005, br, sides=4)]
made.append(('clock_wall_c', join(P), {}, dict(size=9)))
# the dome: one wedge, closed and open. up: 0 at the wall's top, 1 at the ring in the middle
hw = math.radians(WED / 2); D = lambda a, t, k=0.0: ((RAD + .1 - k) * cos(t * 1.4) * cos(a), (RAD + .1 - k) * cos(t * 1.4) * sin(a), H - .05 + (13.4 - k) * sin(t * 1.4))
def ribs():
    P = [tube([D(s * hw, t, .08) for t in np.linspace(0, 1, 15)], [.17] * 8 + [.14, .12, .11, .1, .09, .08, .07], wal, sides=6, square=1) for s in (-1, 1)] + [tube([D(s * hw * .99, t, .24) for t in np.linspace(0, 1, 15)], .035, br, sides=6) for s in (-1, 1)]
    return P + [tube([D(a * hw, t, .1) for a in (-1, 0, 1)], .06, br, sides=6) for t in (.02, .3, .56, .8, .985)]
def dots(n, sd):
    r = random.Random(sd); g = []; P = []
    pts = [(r.uniform(-.8, .8) * hw, r.uniform(.05, .95)) for _ in range(n)]
    for a, t in pts: s = r.uniform(.035, .1); g.append((ball((s, s, s), plain(), at(*D(a, t, .09)), seg=6), '#f2ebb8'))
    q = sorted(pts, key=lambda p: p[1])[2:7]; P += [tube([D(a, t, .07) for a, t in (p, k)], .012, br, sides=4) for p, k in zip(q, q[1:])]; return P, g
for i, m in enumerate((en, en2)):
    P, g = dots(16, i + 3); P += ribs() + [sheet(lambda u, v: D((u * 2 - 1) * hw, v), en, nu=4, nv=18, thick=.05)]
    if i: P += [sheet(lambda u, v: D((u * 2 - 1) * hw * .62, .34 + v * .18, .15), en2, nu=4, nv=8, thick=.03), tube([D(a * hw * .62, t, .17) for a, t in ((-1, .34), (1, .34), (1, .52), (-1, .52), (-1, .34))], .03, br, sides=6)]
    made.append(('clock_dome' + ('', '_b')[i], join(P), dict(glow=glows(g)), dict(size=22)))
P = ribs() + [tube([D(0, t, .1) for t in np.linspace(0, .985, 13)], .05, br, sides=6)] + [tube([D(a * hw, t, .1) for a in (-1, 0, 1)], .03, br, sides=5) for t in (.1, .2, .4, .48, .64, .72, .9)]; made.append(('clock_dome_open', join(P), {}, dict(size=22)))
z = D(0, 1)[2]; P = [lathe([(4.1, -.12), (4.15, .1), (3.7, .2), (3.5, .05), (3.4, -.1), (2.4, .35), (1.2, .7), (0, .8)], en2, at(0, 0, z), 5, 36), ring(3.95, .12, br, at(0, 0, z - .12), n=52, sides=8), ring(2.4, .07, br, at(0, 0, z + .28), n=40), lathe([(.5, .7), (.55, .55), (.3, .3), (.12, .1), (.16, 0), (.1, -.1), (0, -.14)], br, at(0, 0, z), 6, 18)] + [tube([(cos(a) * .4, sin(a) * .4, z + .62), (cos(a) * 3.6, sin(a) * 3.6, z)], .05, br, sides=6) for a in np.linspace(0, tau, 13)[:-1]]; made.append(('clock_cap', join(P), {}, dict(size=8)))
# the floor: 24 wedges of pale and dark marble with brass between, a moon in each at another phase of the round
P = []; fw = math.radians(7.5); rows = (0.02, 2.2, 5.0, 7.8, 9.6, 12.4, 15.2, 18.0, 20.2, 22.4)
def tile(r0, r1, a0, a1, m, sd, e=.012):
    bm = bmesh.new(); n = 1 if r1 < 6 else 2; L = [bm.verts.new((r * cos(a), r * sin(a), .0)) for r, aa in ((r0, np.linspace(a0, a1, n + 1)), (r1, np.linspace(a1, a0, n + 1))) for a in aa]; f = bm.faces.new(L)
    f.normal_update()
    if f.normal.z < 0: f.normal_flip()
    thicken(bm, .05); o = finish(bm, m, None, sd, smooth=False); o.data.transform(at(0, 0, -max(v.co.z for v in o.data.vertices))); return o
for i, (a, b) in enumerate(zip(rows, rows[1:])):
    k = 1 if b < 6 else 2
    for j in range(k): P.append(tile(a, b, -fw + 2 * fw * j / k, -fw + 2 * fw * (j + 1) / k, (ma, mb)[(i + j) % 2], i * 3 + j))
    P.append(tube([(b * cos(t), b * sin(t), -.012) for t in np.linspace(-fw, fw, 4)], .03, br, sides=6))
P += [tube([(.3, 0, -.02) if 0 else (2.2 * cos(fw), 2.2 * sin(fw), -.012), (22.4 * cos(fw), 22.4 * sin(fw), -.012)], .025, br, sides=6)] + [lathe([(.62, -.02), (.62, .004), (.5, .006), (.5, .003), (0, .004)], br, at(11.0, 0, 0), 5, 28), ball((.47, .47, .012), iv, at(11.0, 0, .0), seg=26), lathe([(.4, -.02), (.4, .005), (0, .006)], mb, at(11.18, 0, .006), 6, 24)]
made.append(('clock_floor', join(P), {}, dict(size=14)))
# the corridor: 2.5 m of a vault 6 m wide, ribs of brass
P = []
for s in (-1, 1): q = at(s * 3.0, 1.25, 0, rz=-90 * s); P += [mould(2.5, ((0, 0), (.1, 0), (.1, .16), (.07, .22), (0, .24)), mb, q, 1)] + panelling(2.5, 1.05, wal, wal2, q @ at(0, 0, .2), 2, 3) + [mould(2.5, ((0, 0), (.05, .0), (.09, .04), (.09, .09), (.05, .13), (0, .13)), br, q @ at(0, 0, 1.2), 3), bar(2.5, .05, 1.8, en, 0, .02, 1.3, 90 + s, M=q)] + [star(-.6 + .6 * k, 2.2, (.12, .24, .12)[k], -.03, M=q) for k in range(3)]
V_ = lambda t, y, k=0.0: ((3.02 - k) * cos(t), y, 3.05 + (1.5 - k) * sin(t)); P += [sheet(lambda u, v: V_(pi * u, 2.5 * v), en, nu=20, nv=3, thick=.05)] + [tube([(3.0, y, .2)] + [V_(t, y, .06) for t in np.linspace(0, pi, 15)] + [(-3.0, y, .2)], .1, br, sides=8) for y in (.06, 2.44)] + [tube([V_(t, .06, .05) if 0 else (V_(t, 0, .05)[0], y, V_(t, 0, .05)[2]) for y in (0, 2.5)], .03, br, sides=6) for t in np.linspace(0, pi, 7)]
P += [tile_ for j in range(3) for i in range(6) for tile_ in [bar(.985, .82, .06, (ma, mb)[(i + j) % 2], -2.5 + i, .42 + .834 * j, -.06, i + 9 * j, .006, rough=.001)]]
made.append(('clock_corridor', join(P), {}, dict(size=8)))
# the ring where the corridor meets the hall
P = arch(3.05, 3.0, 1.5, .5, .55, ma, None, 5, 15, 0.0, br, .03) + [bar(.62, .6, 3.0, ma, s * 3.36, .0, 0, 7 + s, .03) for s in (-1, 1)] + [face(7.4, 9.0, wal, (0, 0, 3.1, 3.0, 1.55), .06, at(0, .1, 0), 8, .5, .003), mould(7.4, CORNICE, wal, at(0, .1, 8.45), 9), mould(7.4, ((0, 0), (.06, .02), (.06, .08), (0, .1)), br, at(0, -.1, 8.75), 5), bar(7.4, .3, .14, wal, 0, 0, 8.86, 6)] + enamel(0, 5.6, 3.4, 2.6, 80, en2) + [star(0, 6.9, .8, .0, br, 8)] + enamel(-2.65, 5.3, 1.3, 2.9, 81) + enamel(2.65, 5.3, 1.3, 2.9, 82)
made.append(('clock_mouth', join(P), {}, dict(size=9)))
done(made, 'hall_clock', gap=60)
