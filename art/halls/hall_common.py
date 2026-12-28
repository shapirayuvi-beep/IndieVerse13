"""What every great hall has: the way out, the gate to its city, frames for the games' covers, stands, name boards, and a few lamps.
They are carved in pale wood and grey stone, and the game tints them for each hall. Fronts face -Y."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from rooms import *
reset(); made = []; R = random.Random(4)
oak = wood('coak', '#8a6442', '#4c3220', '#b48c62', bump=.004).m; dk = wood('cdark', '#5a4030', '#2c1d15', '#80604a', bump=.004).m; st = stone('cstone', '#8d8a84', '#5f5c58', '#b3aea4', mossy=False, bump=.01).m; br = pal.brass; fe = pal.iron
# the way out: a double door 2.6 wide and 3.2 high in a carved stone frame, a round-headed light over it
P = arch(1.36, 2.75, .62, .36, .3, st, seed=3, n=13, y=-.12) + [lathe([(.17, 0), (.17, .1), (.12, .16), (.105, 2.3), (.15, 2.42), (.18, 2.5), (.18, 2.62)], st, at(s * 1.55, -.24, .14), 4, 12) for s in (-1, 1)]
for s in (-1, 1):
    P += [bar(.36, .4, .38, st, s * 1.54, -.12, .38 * k, 20 + k + s, .025, rough=.006, chips=.02) for k in range(7)]; P += [bar(.5, .56, .16, st, s * 1.55, -.18, 0, 40 + s, .03), bar(.48, .5, .16, st, s * 1.55, -.18, 2.62, 42 + s, .03)]
    P += [bar(.62, .07, 2.7, oak, s * (.33 + .635 * k) + 0, .02, .02, 50 + k + s, .012, cuts=(0, 0, 4)) if k == 0 else bar(.63, .07, 2.7, oak, s * .97, .02, .02, 52 + s, .012, cuts=(0, 0, 4)) for k in range(2)]
    for z, h in ((.2, .75), (1.12, 1.4)): P += [bar(.98, .035, h, dk, s * .66, -.03, z, 60 + int(z * 9), .02), bar(.74, .03, h - .22, oak, s * .66, -.05, z + .11, 62 + int(z * 9), .028)]
    P += [slab((.9, .014, .07), fe, at(s * .82, -.075, z), 5, (4, 0, 0), .004, grain='x') for z in (.12, 1.0, 2.6)]; P += [ring(.075, .012, br, at(s * .13, -.1, 1.08, rx=82), n=18), ball((.035, .03, .035), br, at(s * .13, -.075, 1.16), seg=10)]
    P += [tube([(s * (.66 + cos(k * .6) * (.2 - .02 * k)), -.072, 1.85 + sin(k * .6) * (.2 - .02 * k)) for k in range(10)], [.026 - .0016 * k for k in range(10)], oak, sides=5)]
P += [bar(2.72, .2, .16, dk, 0, -.0, 2.7, 70, .02), bar(3.1, .8, .05, st, 0, -.25, 0, 71, .02)] + [bar(.05, .06, .62, dk, sin(a) * 0, .02, 0, 72 + i, .008, at(0, 0, 2.86) @ at(ry=math.degrees(a))) for i, a in enumerate((-1.0, -.5, 0, .5, 1.0))]
fan = pane([(cos(a) * 1.34, .05, 2.84 + sin(a) * .54) for a in np.linspace(0, pi, 19)]); made.append(('hall_exit', join(P), dict(glow=glows([(fan, '#ffffff')])), dict(size=6, x_tint=1) if 0 else dict(size=6)))
# the gate to the city: an arch 4.4 wide and 6 high, two piers with columns, a keystone with a star, light behind it
P = arch(2.2, 4.0, 2.0, .7, .62, st, seed=80, n=17, key=oak, edge=.035)
for s in (-1, 1):
    P += [bar(.86, .8, .52, st, s * 2.62, 0, .5 + .52 * k, 100 + k + 9 * s, .035, rough=.01, chips=.03) for k in range(7)] + [bar(1.15, 1.1, .5, st, s * 2.62, 0, 0, 120 + s, .05, rough=.01), bar(1.05, 1.0, .3, st, s * 2.62, 0, 4.1, 122 + s, .05, rough=.01)]
    P += [lathe([(.2, 0), (.21, .12), (.15, .2), (.13, .4), (.12, 3.0), (.16, 3.12), (.21, 3.3), (.22, 3.5)], st, at(s * (2.62 + q * .3), -.5, .5), 5 + q, 12) for q in (-1, 1)]
    P += [lathe([(.3, 0), (.32, .1), (.2, .2), (.16, .5), (.3, .8), (.34, 1.0), (.2, 1.3), (.06, 1.55), (.02, 1.9)], st, at(s * 2.85, 0, 4.4), 6, 12)]
    P += [tube([(s * (1.55 - .1 * k + .0), -.4, 6.35 - .06 * k + (.28 - .028 * k) * sin(k * .8)) for k in range(9)], [.07 - .005 * k for k in range(9)], oak, sides=6)]
sh = lambda k: [V((sin(i / 10 * tau) * (k if i % 2 == 0 else k * .45), 0, cos(i / 10 * tau) * (k if i % 2 == 0 else k * .45))) for i in range(10)]
bm = bmesh.new(); r = [bm.verts.new(v) for v in sh(.42)]; a, b = bm.verts.new((0, -.12, 0)), bm.verts.new((0, .06, 0))
for i in range(10): bm.faces.new((r[i], r[(i + 1) % 10], a)); bm.faces.new((r[(i + 1) % 10], r[i], b))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(finish(bm, br, at(0, -.46, 6.36), smooth=False)); P.append(bar(5.4, 1.4, .1, st, 0, -.1, 0, 130, .03))
lit = pane([(-2.2, .1, .1), (2.2, .1, .1), (2.2, .1, 4.0)] + [(cos(a) * 2.2, .1, 4.0 + sin(a) * 2.0) for a in np.linspace(.12, pi - .12, 17)] + [(-2.2, .1, 4.0)])
made.append(('hall_gate', join(P), dict(glow=glows([(lit, lambda q: (np.array((1, 1, 1)) * (.35 + .65 * math.exp(-(q[0] / 1.5) ** 2 - ((q[2] - 2.6) / 2.4) ** 2))))])), dict(size=9)))
# a frame for a cover 1 wide and 1.3 high, foot at z 0; and the same on a stand
def frame(w, h, t, d=.09):
    prof = [(0, 0), (0, .03), (.12, .05), (.3, .035), (.45, .06), (.7, .075), (.9, .06), (1, .0)]; P = []
    for L, M in ((w, at(0, 0, 0, ry=180)), (w, at(0, 0, h)), (h, at(-w / 2, 0, h / 2, ry=-90)), (h, at(w / 2, 0, h / 2, ry=90))):
        bm = bmesh.new(); A, B = [[bm.verts.new((s * (L / 2 + u * t), -v * d / .075, u * t)) for u, v in prof] for s in (-1, 1)]
        for k in range(len(prof) - 1): bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
        if min(bm.faces, key=lambda f: f.calc_center_median().y).normal.y > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .4 * L], cuts=5)
        for v in bm.verts: v.co += noise.noise_vector(v.co * 6 + V((L, 0, 0))) * .003
        P.append(finish(bm, oak, M, len(P), smooth=False, grain='x'))
    for sx in (-1, 1):
        for z in (-t / 2, h + t / 2): P += [ball((t * .52, .04, t * .52), dk, at(sx * (w / 2 + t / 2), -d * .7, z), seg=12), ball((t * .22, .03, t * .22), br, at(sx * (w / 2 + t / 2), -d * 1.1, z), seg=9)]
    for k in range(-2, 3): P.append(ball((.022, .025, .06 - .012 * abs(k)), br, at(k * .035, -.09, h + t * .72 - .008 * k * k, ry=k * 24), seg=8))
    return P + [bar(w + .06, .03, h + .06, dk, 0, .015, -.03, 5, 0)]
made.append(('hall_frame', join(frame(1, 1.3, .085)), {}, dict(size=4)))
P = [bar(1.16, .03, 1.46, dk, 0, .05, -.08, 6, .01)]
for s in (-1, 1): P += [bar(.075, .075, 1.86, dk, s * .6, .07, -.42, 200 + s, .012, cuts=(0, 0, 4)), bar(.085, .62, .08, dk, s * .6, .07, -.42, 202 + s, .02), tube([(s * .6, .34, -.36), (s * .6, .1, .15)], .028, dk, sides=6), lathe([(.03, 0), (.055, .02), (.05, .06), (.01, .11)], oak, at(s * .6, .07, 1.44), sides=10)]
P += [bar(1.3, .05, .09, oak, 0, .07, -.3, 204, .012), bar(1.36, .09, .05, oak, 0, .06, 1.4, 205, .014)]; made.append(('hall_stand', join(P), {}, dict(size=4)))
P = [bar(1.0, .05, .25, dk, 0, .02, -.125, 210, .012, cuts=(5, 0, 1), chips=.01)] + [mould(1.04, ((0, 0), (.04, 0), (.055, .012), (.04, .026), (.0, .03)), oak, at(0, 0, z), 211) for z in (.11, -.14)] + [bar(.035, .06, .26, oak, s * .505, -.02, -.13, 212 + s, .01) for s in (-1, 1)] + [ball((.012, .012, .012), br, at(s * .47, -.012, z), seg=8) for s in (-1, 1) for z in (-.09, .09)]
made.append(('hall_board', join(P), {}, dict(size=5)))                         # name board 1 by .25, middle at the origin
P = [lathe([(.16, 0), (.17, .05), (.1, .08), (.06, .14), (.05, .5), (.045, 1.0), (.06, 1.04), (.045, 1.08), (.045, 1.9), (.07, 1.94), (.03, 2.0)], dk, sides=10)]; made.append(('hall_boardpost', join(P), {}, dict(size=3)))
P = [slab((.16, .03, .34), br, at(0, -.02, 0), 5, (0, 0, 1), .02), lathe([(.02, 0), (.05, .01), (.055, .03), (.02, .035)], br, at(0, -.05, .06, rx=90), sides=12)]; tips = []             # wall sconce, two candles, the middle of its plate at the origin
for s in (-1, 1): P += [tube([(0, -.05, -.02), (s * .07, -.13, -.09), (s * .15, -.19, -.03), (s * .16, -.2, .06)], [.014, .012, .011, .012], br, sides=6), lathe([(.012, 0), (.055, .012), (.058, .024), (.02, .024)], br, at(s * .16, -.2, .06), sides=12)] + candle(at(s * .16, -.2, .08), pal.wax, .14 + .03 * s, .022, 3 + s); tips.append((s * .16, -.2, .225 + .03 * s))
made.append(('hall_sconce', join(P), dict(glow=glows([(flamelet(at(*p), 1.7), '#ff9a3c', '#fff0b0') for p in tips])), dict(size=2)))
P, g = lantern(at(0, 0, 0, 0, 0, 0), br, fe, 1.5); P += chain((0, 0, .0), (0, 0, 1.6), fe, .1, .009); made.append(('hall_lantern', join(P), dict(glow=glows([(g, '#ffa94a', '#fff0b8')])), dict(size=3)))
P = [lathe([(.02, .5), (.03, .46), (.06, .44), (.09, .36), (.3, .16), (.46, .0), (.47, -.02), (.44, .0), (.28, .15), (.05, .33)], pal.copper, sides=24), lathe([(.012, .44), (.02, .5), (.012, .56)], br)] + chain((0, 0, .5), (0, 0, 2.0), br, .1, .008); made.append(('hall_pendant', join(P), dict(glow=glows([(ball((.11, .11, .14), plain(), at(0, 0, .12), seg=12), '#ffb45a', '#fff4d0')])), dict(size=3)))
done(made, 'hall_common')
