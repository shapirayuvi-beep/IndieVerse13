"""The cabin's walls from inside: panels of peeled logs with clay between them, one with a window and curtains, one with the front door, and the boarded gable.
They stand between the posts of home_timber. Seen from -Y; x -1.2..1.2 (window and door 2.6 wide), foot at z 0."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from inside import *
reset(); made = []; ROWS = 12; ST = .34
def logs(w, seed, hole=None, rows=None):
    P = []
    for k in range(ROWS):
        z = .17 + k * ST; spans = [(-w / 2, w / 2)] if not hole or not (rows[0] <= k <= rows[1]) else [(-w / 2, -hole), (hole, w / 2)]
        for i, (a, b) in enumerate(spans):
            P.append(halflog(a, b, z, .168, pal.log, seed + k * 3 + i))
            if k: P.append(halflog(a, b, z - ST / 2, .05, pal.clay, seed + 60 + k * 3 + i, y=-.052, sides=4, step=.15, arc=80))
    P.append(slab((w, .05, .17), pal.dark, at(0, -.185, .085), seed=seed + 99, cuts=(3, 0, 0), edge=.014, rough=.003, grain='x')); return P          # skirting board
for i, nm in enumerate(('home_wall', 'home_wall_b')): made.append((nm, join(logs(2.4, 100 + i * 200)), {}, dict(size=9)))
w, z0, z1 = .9, 1.02, 2.72; P = logs(2.6, 600, w, (3, 7)); fr = pal.honey                                        # window
for s in (-1, 1):
    P.append(slab((.13, .05, z1 - z0 + .3), fr, at(s * (w + .05), -.2, (z0 + z1) / 2), seed=3 + s, cuts=(0, 0, 4), edge=.012, rough=.004, bend=.004)); P.append(slab((.04, .34, z1 - z0), fr, at(s * w, -.04, (z0 + z1) / 2), seed=8 + s, cuts=(0, 1, 3), edge=.008))
    P.append(slab((.06, .05, z1 - z0 - .08), fr, at(s * (w - .05), .06, (z0 + z1) / 2), seed=12 + s, cuts=(0, 0, 3), edge=.008))
P += [slab((2.18, .06, .16), fr, at(0, -.205, z1 + .1), seed=20, cuts=(4, 0, 0), edge=.014, rough=.004, grain='x'), slab((2.2, .4, .055), fr, at(0, -.14, z0 - .01), seed=21, cuts=(4, 1, 0), edge=.016, rough=.004, chips=.02, grain='x'), slab((1.95, .05, .12), fr, at(0, -.205, z0 - .1), seed=22, cuts=(4, 0, 0), edge=.012, grain='x')]
for z in (z0 + .06, z1 - .03): P.append(slab((1.8, .05, .06), fr, at(0, .06, z), seed=int(z * 9), cuts=(3, 0, 0), edge=.008, grain='x'))
P += [slab((.042, .04, z1 - z0 - .1), fr, at(0, .06, (z0 + z1) / 2), seed=30, cuts=(0, 0, 3), edge=.007), slab((1.72, .04, .042), fr, at(0, .06, (z0 + z1) / 2 + .1), seed=31, cuts=(3, 0, 0), edge=.007, grain='x')]
P.append(tube([(-1.27, -.33, 2.97), (0, -.33, 2.955), (1.27, -.33, 2.97)], .014, pal.iron, sides=8)); P += [ball((.03,) * 3, pal.iron, at(s * 1.27, -.33, 2.97), seg=10) for s in (-1, 1)]; P += [tube([(s * 1.12, -.2, 2.93), (s * 1.12, -.33, 2.95)], .01, pal.iron, sides=6) for s in (-1, 1)]
cu = cloth('curtain', '#8c4e40', '#c9a87c', bump=.003, stripes=0).m
for s in (-1, 1):                                                                                # curtains, tied back at two thirds
    def f(u, v, s=s):
        z = 2.95 - v * 2.25; tie = math.exp(-((z - 1.62) / .3) ** 2); below = max(0, 1.62 - z); wd = .56 * (1 - .66 * tie) * (1 - .12 * min(1, below)); x = 1.2 - (1 - u) * wd + .05 * tie
        a = u * 7 * math.tau * .72; d = .042 * (1 - .45 * tie); return (s * x, -.33 + math.sin(a + .5 * math.sin(v * 5)) * d + .02 * tie, z + .012 * math.sin(a * .5) * v)
    P.append(sheet(f, cu, seed=40 + s, nu=44, nv=22, thick=.01)); P.append(ring(.115, .014, pal.rope, at(s * 1.17, -.33, 1.62, ry=s * 8), seed=5, n=14, sy=.7))
    for k in range(6): P.append(ring(.024, .004, pal.iron, at(s * (1.17 - k * .1), -.33, 2.958, ry=90), n=10, sides=4))
bm = bmesh.new(); bm.faces.new([bm.verts.new(q) for q in ((-w, .07, z0), (w, .07, z0), (w, .07, z1), (-w, .07, z1))]); glass = finish(bm, plain())
made.append(('home_window', join(P), dict(glass=glass), dict(size=9)))
P = logs(2.6, 900, .75, (0, 7)); dz = 2.56                                                       # the front door
for s in (-1, 1): P.append(slab((.17, .2, dz + .02), pal.dark, at(s * .8, -.14, dz / 2), seed=50 + s, cuts=(1, 1, 5), edge=.016, rough=.006))
P.append(slab((2.0, .24, .22), pal.dark, at(0, -.15, dz + .11), seed=53, cuts=(4, 1, 1), edge=.022, rough=.008, bend=.01, grain='x'))
for i, x in enumerate((-.55, -.29, -.02, .27, .56)): P.append(slab(((.24, .26, .27, .28, .25)[i], .07, dz - .06), pal.red, at(x, -.03, dz / 2), seed=56 + i, cuts=(0, 0, 6), edge=.012, rough=.004, chips=.015))
for z in (.42, 2.1):
    P.append(slab((1.36, .04, .17), pal.red, at(0, -.085, z), seed=int(z * 9) + 60, cuts=(3, 0, 0), edge=.012, grain='x')); P.append(slab((1.02, .012, .062), pal.iron, at(-.18, -.112, z), seed=62, cuts=(4, 0, 0), edge=.004, grain='x')); P.append(ball((.05, .012, .05), pal.iron, at(.35, -.112, z), seg=12)); P.append(tube([(-.69, -.11, z - .07), (-.69, -.11, z + .07)], .022, pal.iron, sides=8))
    for x in (-.6, -.32, -.02, .22): P.append(ball((.014, .01, .014), pal.iron, at(x, -.12, z), seg=8))
P += [slab((.09, .014, .3), pal.iron, at(.5, -.075, 1.13), seed=70, cuts=(0, 0, 2), edge=.005), ring(.062, .011, pal.iron, at(.5, -.1, 1.1, rx=84), n=20), ball((.022, .02, .022), pal.iron, at(.5, -.09, 1.17), seg=10)]
P += [ring(.17, .028, pal.brass, at(.0, -.075, 1.66, rx=90), n=28, sides=8), slab((.32, .012, .012), pal.brass, at(0, -.075, 1.66), cuts=(0, 0, 0), edge=0), slab((.012, .012, .32), pal.brass, at(0, -.075, 1.66), cuts=(0, 0, 0), edge=0)]       # a little round window
P.append(slab((1.5, .02, dz), pal.black, at(0, .03, dz / 2), cuts=(0, 0, 0), edge=0)); P.append(slab((1.5, .3, .05), pal.dark, at(0, -.14, .02), seed=71, cuts=(3, 1, 0), edge=.014, rough=.004, grain='x'))
made.append(('home_doorway', join(P), dict(glow=glows([(lathe([(.16, 0), (.16, .004)], plain(), at(0, -.071, 1.66, rx=90), sides=24), '#5a6f9a')])), dict(size=9)))
P = []; Dh, Rg = 7.0, 2.7; hz, hr = 1.05, .52                                                    # gable: upright boards round a small round window
n = 40; bw = 2 * Dh / n
for i in range(n):
    x = -Dh + bw * (i + .5); h = Rg * (1 - abs(x) / Dh) + .04
    parts = [(0, h)] if abs(x) > hr + .02 else [(0, hz - math.sqrt(max(0, hr * hr - x * x))), (hz + math.sqrt(max(0, hr * hr - x * x)), h)]
    for a, b in parts:
        if b - a > .05: P.append(slab((bw - .012, .04, b - a), pal.oak, at(x, 0, (a + b) / 2), seed=i * 3 + int(a), cuts=(0, 0, 3), edge=.008, rough=.004))
P.append(slab((2 * Dh, .16, .2), pal.dark, at(0, -.07, 0), seed=90, cuts=(12, 0, 0), edge=.018, rough=.006, grain='x'))
P.append(ring(hr + .03, .06, pal.honey, at(0, -.04, hz, rx=90), n=36, sides=8)); P += [slab((2 * hr, .03, .035), pal.honey, at(0, 0, hz), cuts=(1, 0, 0), edge=.006, grain='x'), slab((.035, .03, 2 * hr), pal.honey, at(0, 0, hz), cuts=(0, 0, 1), edge=.006)]
o = lathe([(hr, 0), (hr, .004)], plain(), at(0, .02, hz, rx=90), sides=28); made.append(('home_gable', join(P), dict(glass=o), dict(size=14)))
family(made, 'home_walls', 2048, aodist=.25, lods=(.4, .12))
