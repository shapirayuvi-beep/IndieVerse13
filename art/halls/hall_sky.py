"""The Sky Gym: islands with a flat turf top and roots and rock below, a great mast with spars that carry timber decks, a trampoline, net walls on scaffolds, crate towers,
the flag, a start stand, star crates, buntings. Flat tops lie exactly at z 0 of their piece, so feet stand on what the game thinks is there."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from rooms import *
reset(); made = []; R = random.Random(15)
cliff = rock('cliff', '#d9c6a4', '#94775f', '#f0e4cc', moss='#5d6f38', moss2='#97a052', bump=.020, scale=1.1, bands=('#c08a62', .42), lichen='#e2d9a8').m
oak = wood('driftwood', '#8d745a', '#4a3a2e', '#c0a585', bump=.008).m; plank = wood('plank', '#a5835c', '#5a4431', '#d0b287', bump=.006).m; rope = wood('rope', '#b39a6c', '#7a633f', '#d6c193', bump=.003).m; br = pal.brass; fe = pal.iron
CL = [cloth(n, c, bump=.003).m for n, c in (('coral', '#c9563f'), ('sun', '#e0a63c'), ('sky', '#4d86a3'), ('sail', '#ead9b2'), ('leafc', '#7f9a4a'))]; stripe = cloth('stripe', '#d9b46a', '#b65c44', bump=.003, stripes=9.0).m
PT = [wood('p' + n, '#8d745a', '#4a3a2e', '#c0a585', paint=c, worn=.45, bump=.005).m for n, c in (('red', '#b8523c'), ('blue', '#3f7391'), ('yel', '#d9a23e'), ('grn', '#6c8a48'))]
def tails(r, z, n, L, sd):
    q = random.Random(sd); P = []
    for i in range(n):
        a = q.uniform(0, tau); rr = r * q.uniform(.3, .95); x, y = cos(a) * rr, sin(a) * rr; pts = [(x, y, z * q.uniform(.3, .6))]
        for k in range(1, 6): x += q.uniform(-.1, .1); y += q.uniform(-.1, .1); pts.append((x, y, pts[0][2] - L * q.uniform(.7, 1.1) * k / 5))
        P.append(tube(pts, [.045, .036, .028, .02, .013, .005], oak, None, i, 5, .01))
    return P
def isle(half, deep, seed, nm):
    """a square of turf (half its width) on rock that narrows into teeth, with roots"""
    q = np.random.default_rng(seed); teeth = [(q.uniform(-.5, .5) * half, q.uniform(-.5, .5) * half, deep * q.uniform(.55, 1.0), q.uniform(.35, .6) * half) for _ in range(5)] + [(0, 0, deep, .5 * half)]
    def f(P):
        x, y, z = P.T; e = (np.abs(x / half) ** 5 + np.abs(y / half) ** 5 + 1e-9) ** .2 * half; w = half * (1.03 + .06 * fb(P * (1, 1, .4), 1.2, 3, seed)); d = np.maximum(e - w + .25 * np.clip(-z - .25, 0, 9) ** 1.3 * .5, np.maximum(z, -z - deep * .34)); d = np.maximum(d, z)
        for tx, ty, tl, r in teeth: t = np.clip(-z / tl, 0, 1); d = add(d, np.maximum(np.hypot(x - tx, y - ty) - r * (1.25 - 1.2 * t ** .8) + .05 * fb(P, .7, 3, 5), np.maximum(z + .1, -z - tl)), .16)
        return d
    c = Clay(f, (-half - .5, -half - .5, -deep - .4), (half + .5, half + .5, .4), .045); V = c.V.copy(); low = np.clip((-V[:, 2] - .12) / .25, 0, 1); c.chip(.42, .8 * low, .12, seed, smooth=4); c.push((fb(V, 1.0, 4, 6) * .05 + fb(V * (1, 1, 5), .6, 3, 8) * .035) * low); sh = c.shade(20); N = c.nrm()
    turf = np.clip((V[:, 2] + .16 + .16 * fb(V * (1, 1, .2), .8, 3, 9)) / .1, 0, 1); c.push(turf * (.035 + .025 * fb(V, .16, 3, 4)) * (N[:, 2] < .8)); c.V[:, 2] = np.minimum(c.V[:, 2], .012); o = c.done(cliff, seed, moss=turf, deep=np.clip(sh * 9, 0, 1)); reduce(o, 5200)
    made.append((nm, join([o] + tails(half * .8, -deep, 9, deep * .55, seed)), {}, dict(size=half * 2.4)))
isle(1.26, 2.1, 3, 'sky2_isle_a'); isle(1.26, 1.7, 4, 'sky2_isle_b'); isle(1.52, 2.3, 5, 'sky2_isle_big')
# a timber deck of 2.5 m that sits on the end of a spar: planks, rope round the edge, a corner post with a flag
def deck(i):
    P = [bar(.3, 2.5, .07, (plank, oak, plank)[k % 3], -1.09 + .312 * k, 0, -.07, k + i * 10, .012, rough=.004, chips=.01) for k in range(8)] + [bar(2.46, .14, .16, oak, 0, y, -.23, 20 + k, .012, rough=.005) for k, y in enumerate((-1.0, 0, 1.0))] + [bar(2.4, .06, .05, PT[i], 0, s * 1.27, -.1, 24 + s, .01) for s in (-1, 1)]
    P += [tube([(sx * 1.05, sy * 1.05, -.2), (0, 0, -1.15)], .055, oak, sides=6, square=1) for sx in (-1, 1) for sy in (-1, 1)] + [ring(.2, .035, rope, at(0, 0, -1.08 + .06 * k), n=14, sides=5) for k in range(3)] + [bar(.3, .3, .3, oak, 0, 0, -1.35, 30, .03)]
    P += [ball((.05,) * 3, fe, at(sx * 1.1, sy * 1.0, .0), seg=6) for sx in (-1, 1) for sy in (-1, 1)]; return join(P)
for i in range(2): made.append(('sky2_deck' + ('', '_b')[i], deck(i), {}, dict(size=3)))
# the mast: pieces 3 m high; a spar 9 m long from the mast (x 0) to the middle of a deck, its foot braced; the mast's shoe and its crow's nest
P = [lathe([(.36, 0), (.35, 1.5), (.36, 3.0)], oak, None, 5, 14, .012)] + [ring(.37, .04, rope, at(0, 0, .5 + .07 * k), n=20, sides=5) for k in range(5)] + [lathe([(.37, 1.9), (.4, 1.91), (.4, 2.09), (.37, 2.1)], fe, None, 6, 16), lathe([(.362, 2.4), (.37, 2.41), (.37, 2.79), (.362, 2.8)], PT[0], None, 7, 16)]; made.append(('sky2_mast', join(P), {}, dict(size=4)))
P = [tube([(.3, 0, 0), (4.5, 0, .05), (8.9, 0, 0)], [.13, .115, .09], oak, sides=9, rough=.006), tube([(.3, 0, -1.6), (4.2, 0, -.02)], [.09, .07], oak, sides=7, rough=.005)] + [ring(.14, .03, rope, at(4.0 + .06 * k, 0, .04, ry=90), n=14, sides=5) for k in range(5)] + [ring(.11, .028, rope, at(8.55 + .05 * k, 0, 0, ry=90), n=12, sides=5) for k in range(4)] + [tube([(.3, 0, 2.2), (4.6, 0, .75), (8.7, 0, .1)], .018, rope, sides=5)]; made.append(('sky2_spar', join(P), {}, dict(size=9)))
P = [bar(1.7, .3, .3, oak, 0, 0, 0, 1, .03, rough=.01), bar(.3, 1.7, .3, oak, 0, 0, .02, 2, .03, rough=.01)] + [tube([(cos(a) * .75, sin(a) * .75, .2), (cos(a) * .3, sin(a) * .3, 1.5)], .08, oak, sides=6, square=1) for a in np.linspace(0, tau, 5)[:-1]] + [boulder((.5, .4, .35), cliff, 4 + k, .05, 9) if 0 else ball((.24, .2, .16), cliff, at(cos(k * 1.05 + .5) * .82, sin(k * 1.05 + .5) * .82, .08), k, 10, .03) for k in range(6)]; made.append(('sky2_shoe', join(P), {}, dict(size=3)))
P = [lathe([(.36, 0), (.8, .3), (.95, .5), (.95, .58), (0, .58)], oak, None, 5, 18)] + [tube([(cos(a) * .9, sin(a) * .9, .55), (cos(a) * 1.0, sin(a) * 1.0, 1.3)], .03, oak, sides=6) for a in np.linspace(0, tau, 11)[:-1]] + [ring(1.0, .04, rope, at(0, 0, z), n=30) for z in (.95, 1.3)] + [tube([(0, 0, .5), (0, 0, 4.6)], [.14, .06], oak, sides=8), ball((.13,) * 3, br, at(0, 0, 4.65), seg=14)] + [sheet(lambda u, v: (.08 + u * 2.6, .28 * sin(u * 5) * u, 4.3 - .55 * v - .25 * u * v + (.1 - .35 * v) * 0 - .1 * u), stripe, nu=20, nv=6, thick=.01)]; made.append(('sky2_nest', join(P), {}, dict(size=5)))
# the trampoline: an iron ring on legs, canvas with a stitched hem, laced with rope
P = [ring(1.0, .055, PT[2], at(0, 0, .34), n=44, sides=8)] + [tube([(cos(a) * 1.0, sin(a) * 1.0, .33), (cos(a) * 1.12, sin(a) * 1.12, 0)], .035, fe, sides=6) for a in np.linspace(0, tau, 7)[:-1]] + [sheet(lambda u, v: (cos(u * tau) * .8 * v, sin(u * tau) * .8 * v, .34 - .06 * (1 - v * v)), CL[3], nu=44, nv=10, thick=.012), ring(.79, .022, CL[0], at(0, 0, .345), n=44), sheet(lambda u, v: (cos(u * tau) * (.2 + .14 * v), sin(u * tau) * (.2 + .14 * v), .293 + .006 * v), CL[0], nu=30, nv=2, thick=.006)]
for i in range(28): a = tau * i / 28; P += [tube([(cos(a) * .78, sin(a) * .78, .345), (cos(a + .09) * .99, sin(a + .09) * .99, .35)], .01, rope, sides=4)]
for i in range(60): a = tau * i / 60; P.append(slab((.035, .008, .006), rope, at(cos(a) * .735, sin(a) * .735, .343, rz=math.degrees(a) + 90), 1, (0, 0, 0), 0, 0))
made.append(('sky2_tramp', join(P), {}, dict(size=2.6)))
# walls of the yard, 4 m wide and 6 m high: a scaffold with a rope net, or with a painted sail. One sees the sky through them
def frame(): return [tube([(s * 1.98, 0, -.4), (s * 1.98, .02, 6.1)], .1, oak, None, 4 + s, 8, .012) for s in (-1, 1)] + [tube([(-2.1, -.08, z), (2.1, -.08, z)], .065, oak, None, int(z * 9), 7, .008) for z in (1.35, 5.75)] + [ring(.12, .028, rope, at(s * 1.98, -.02, z + .05 * k), n=12, sides=5) for s in (-1, 1) for z in (1.26, 5.66) for k in range(3)] + [bar(3.9, .06, .28, (plank, oak, plank, oak)[k], 0, .06 + .01 * (k % 2), .06 + .31 * k, 40 + k, .012, rough=.005, chips=.01) for k in range(4)]
P = frame(); n = 11
for i in range(n + 1): x = -1.9 + 3.8 * i / n; P.append(tube([(x, 0, 1.4), (x + .04 * sin(i), .05 + .05 * sin(i * 2), 3.5), (x, 0, 5.72)], .016, rope, sides=4))
for i in range(11): z = 1.75 + .37 * i; P.append(tube([(-1.95, 0, z), (0, .07, z - .06), (1.95, 0, z)], .016, rope, sides=4))
made.append(('sky2_net', join(P), {}, dict(size=7)))
for i, c in enumerate((stripe, CL[2])):
    P = frame() + [sheet(lambda u, v: ((u - .5) * 3.6 * (1 - .05 * sin(v * pi)), .16 * sin(u * pi) * sin(v * pi) + .02 * sin(u * 23) * (1 - v), 1.6 + 3.95 * v), c, nu=26, nv=22, thick=.014)] + [tube([(sx * 1.78, 0, z), (sx * 1.96, -.02, z + .08)], .014, rope, sides=4) for sx in (-1, 1) for z in (1.62, 2.6, 3.6, 4.6, 5.5)] + [tube([(x, 0, 5.52), (x, -.06, 5.75)], .014, rope, sides=4) for x in np.linspace(-1.7, 1.7, 7)]
    if i: a = [(0, 1.0), (.29, .3), (1.0, .28), (.42, -.18), (.62, -.86), (0, -.44), (-.62, -.86), (-.42, -.18), (-1.0, .28), (-.29, .3)]; bm = bmesh.new(); vs = [bm.verts.new((x * .95, -.01 + .15, 3.6 + z * .95)) for x, z in a]; c0 = bm.verts.new((0, .14, 3.6)); [bm.faces.new((c0, vs[k], vs[(k + 1) % 10])) for k in range(10)]; thicken(bm, .01); P.append(finish(bm, CL[1], at(0, -.05, 0), 5, smooth=False))
    made.append(('sky2_sail' + ('', '_b')[i], join(P), {}, dict(size=7)))
# a tower of crates and barrels under a tarpaulin with turf on top: 3.4 x 4.4 x 4.6, a flat board of planks toward -x for the poster (turned by the game)
def crate(w, d, h, m, M, sd):
    P = [slab((w - .06, d - .06, h - .06), m, M @ at(0, 0, h / 2), sd, (2, 2, 2), .01, .004)] + [bar(w, .09, .09, oak, 0, sy * (d / 2 - .045), z, sd + 1, .01, M) for sy in (-1, 1) for z in (0, h - .09)] + [bar(.09, d, .09, oak, sx * (w / 2 - .045), 0, z, sd + 2, .01, M) for sx in (-1, 1) for z in (0, h - .09)] + [bar(.09, .09, h, oak, sx * (w / 2 - .045), sy * (d / 2 - .045), 0, sd + 3, .01, M) for sx in (-1, 1) for sy in (-1, 1)]
    return P + [tube([(sx * (w / 2 + .01), -d / 2 + .1, .1), (sx * (w / 2 + .01), d / 2 - .1, h - .1)], .045, oak, M, sd, 5, square=1) for sx in (-1, 1)]
P = []; k = 0
for z, row in ((0, ((-1.45, 1.42), (0, 1.42), (1.45, 1.42))), (1.55, ((-1.1, 2.1), (1.08, 2.1))), (3.05, ((-1.45, 1.42), (0, 1.42), (1.45, 1.42)))):
    for y, d in row: P += crate(3.3, d, 1.5, PT[(k * 3 + 1) % 4] if k % 2 else plank, at((R.uniform(-.03, .03)), y, z, rz=R.uniform(-1.2, 1.2)), 50 + 7 * k); k += 1
P += [tube([(sx * 1.7, y, 0), (sx * 1.72, y, 2.4), (sx * 1.66, y, 4.58), (0, y, 4.63)], .03, rope, sides=5) for sx in (-1, 1) for y in (-1.3, 1.25)]
made.append(('sky2_stack', join(P), {}, dict(size=8)))
# the finish: a tall flag on a carved pole, the flag's cloth apart so that it turns; the start stand with an hourglass; a star crate that floats; bunting 4 m
P = [lathe([(.2, 0), (.22, .06), (.1, .14), (.07, .3), (.055, 3.1), (.1, 3.15), (.12, 3.24), (.05, 3.34), (0, 3.4)], PT[2], None, 5, 14), ball((.11,) * 3, br, at(0, 0, 3.42), seg=14)] + [ring(.075, .02, rope, at(0, 0, 1.0 + .05 * k), n=12, sides=5) for k in range(4)]; made.append(('sky2_pole', join(P), {}, dict(size=3.6)))
P = [sheet(lambda u, v: (.06 + 1.45 * u, .13 * sin(u * 6.5) * u ** .7, 2.95 - v * (.95 - .55 * u) - .22 * u), CL[0], nu=26, nv=12, thick=.012), sheet(lambda u, v: (.35 + .3 * u, .13 * sin((.24 + .2 * u) * 6.5) * .45, 2.72 - v * .38 - .05 * u), CL[1], nu=6, nv=5, thick=.03)]; made.append(('sky2_flag', join(P), {}, dict(size=2)))
P = crate(1.0, 1.0, .75, PT[1], at(), 90) + [bar(1.1, 1.1, .06, oak, 0, 0, .75, 91, .015)] + [lathe([(.22, .81), (.22, .85), (.05, .86), (0, .86)], br, None, 5, 20), lathe([(.22, 1.36), (.22, 1.4), (0, 1.41)], br, None, 5, 20), lathe([(.05, .86), (.16, .93), (.16, 1.0), (.03, 1.11), (.16, 1.22), (.16, 1.29), (.05, 1.36)], CL[3], None, 6, 20)] + [tube([(cos(a) * .19, sin(a) * .19, .84), (cos(a) * .19, sin(a) * .19, 1.37)], .016, br, sides=6) for a in (.4, 2.5, 4.6)]; made.append(('sky2_start', join(P), {}, dict(size=2)))
a = [(0, 1.0), (.29, .3), (1.0, .28), (.42, -.18), (.62, -.86), (0, -.44), (-.62, -.86), (-.42, -.18), (-1.0, .28), (-.29, .3)]; P = [slab((.9, .9, .9), PT[2], None, 1, (2, 2, 2), .03, .004)] + [tube([(x * .46, y * .46, -.47), (x * .46, y * .46, .47)], .05, oak, at(rx=q, ry=w), sides=6, square=1) for q, w in ((0, 0), (90, 0), (0, 90)) for x in (-1, 1) for y in (-1, 1)]
for q in range(4):
    bm = bmesh.new(); vs = [bm.verts.new((x * .26, -.47, z * .26)) for x, z in a]; c0 = bm.verts.new((0, -.51, 0)); [bm.faces.new((c0, vs[k], vs[(k + 1) % 10])) for k in range(10)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(finish(bm, br, at(rz=90 * q), 5, smooth=False))
made.append(('sky2_star', join(P), {}, dict(size=1.6)))
P = [tube([(x, 0, -.32 * (1 - (x / 2) ** 2)) for x in np.linspace(-2, 2, 11)], .012, rope, sides=4)]
for i in range(9): x = -1.76 + .44 * i; z = -.32 * (1 - (x / 2) ** 2); P.append(sheet(lambda u, v: (x + (u - .5) * .34 * (1 - v), .03 * sin(v * 3 + i), z - .4 * v), CL[i % 5], nu=4, nv=5, thick=.008))
made.append(('sky2_bunting', join(P), {}, dict(size=4)))
# a scaffold stair with a barrel and coiled rope, and a mat of straw for falls
P = [tube([(x, y, 0), (x, y, 2.6)], .07, oak, None, 3, 7, .008) for x in (-.9, .9) for y in (-.6, .6)] + [bar(.3, 1.4, .06, plank, -.8 + .32 * i, 0, 2.5, i, .01) for i in range(6)] + [tube([(-.95, s * .6, .3), (.95, s * .6, 2.3)], .05, oak, sides=6) for s in (-1, 1)] + [tube([(-.95, s * .6, 2.3), (.95, s * .6, .3)], .05, oak, sides=6) for s in (-1, 1)] + [ring(.24, .05, rope, at(.3, 0, 2.62 + .07 * k), n=18, sides=6) for k in range(3)] + [tube([(-1.25, x, 0), (-.95, x, 2.5)], .04, oak, sides=6) for x in (-.3, .3)] + [tube([(-1.22 + .28 * t, -.3, 2.4 * t), (-1.22 + .28 * t, .3, 2.4 * t)], .028, oak, sides=6) for t in np.linspace(.1, .95, 7)] + [lathe([(.28, 0), (.35, .3), (.35, .55), (.28, .85), (0, .84)], plank, at(.35, 0, 0), 5, 16), ring(.345, .02, fe, at(.35, 0, .25), n=24), ring(.345, .02, fe, at(.35, 0, .6), n=24)]; made.append(('sky2_scaffold', join(P), {}, dict(size=4)))
done(made, 'hall_sky', gap=24)
