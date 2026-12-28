"""The Paper Lantern: oiled paper over bamboo hoops, a shingled roof with turned-up eaves, lattice windows, a stove for an engine. It flies as lanterns do, mostly upward and a little sideways."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from shipyard import *
S = Yard('ship_lantern', 66, hull='#a8322f', hull2='#c39c58', trim='#7a4a34', accent='#e0c890', dark='#33222a'); m = S.usual(trim='#b9944c'); S.tags['base_trim'] = '#b9944c'; S.tags['base_accent'] = '#7e3a2c'; R = S.R; a = S.add
red = litpaper('red', S.cols['hull'], '#ee8a3e').m; gold = litpaper('gold', S.cols['hull2'], '#f2cf80').m; fanp = litpaper('fanp', S.cols['accent'], '#f0dca8', half=9).m; bam = wood('bam', '#a98a4e', '#6a4f2a', '#d0b478').m; lac = wood('lac', '#5a3428', '#2c1814', '#8a5a40', paint='#5c2622', worn=.5).m; shing = wood('shing', '#7a4a34', '#3a2119', '#a8765a', paint='#7e3a2c', worn=.52).m; canvas = cloth('canvas', '#b8a47a').m; cord = cloth('cord', '#c79a3c').m
f = smooth_profile([(-1.36, .86), (-1.1, 1.18), (-.5, 1.50), (.1, 1.58), (.6, 1.48), (1.05, 1.18), (1.3, .92)], rounds=8); N = 12; Z = [-1.32, -.92, -.5, -.08, .34, .76, 1.14, 1.30]
def B(q, z):                                                                        # the paper hangs in between the hoops and the staves
    i = max(0, min(len(Z) - 2, int(np.searchsorted(Z, z)) - 1)); t = (z - Z[i]) / (Z[i + 1] - Z[i]); w = (q / tau * N) % 1; r = f(z) + .055 * sin(pi * min(1, max(0, t))) ; return Vector((sin(q) * r, cos(q) * r, z))
out = lambda p: (p[0], p[1], 0)
WIN = {0: (1, 5), 3: (2, 5), 9: (2, 5)}                                              # the nose bay, a lattice on each side
for k in range(N):
    q0, q1 = (k - .5) / N * tau, (k + .5) / N * tau
    for j in range(len(Z) - 1):
        if k in WIN and WIN[k][0] <= j < WIN[k][1]: continue
        lit = (k + (j // 2)) % 2; a(patch(B, q0 + .006, q1 - .006, Z[j] + .004, Z[j + 1] - .004, gold if lit else red, out, 5, 4, .0, .012, seed=k * 9 + j, rough=.012), 'hull2' if lit else 'hull')
for z in Z[1:-1]: a(tube([Vector((sin(k / 48 * tau) * (f(z) + .012), cos(k / 48 * tau) * (f(z) + .012), z + .006 * sin(k * 2.1))) for k in range(49)], .024, bam, seed=int(z * 10), sides=6))
for k in range(N):
    q = (k + .5) / N * tau; a(tube([Vector((sin(q) * (f(z) + .055), cos(q) * (f(z) + .055), z)) for z in np.linspace(-1.36, 1.3, 11)], [.034 + .006 * (i % 2) for i in range(11)], bam, seed=k, sides=7))
    for z in Z[1:-1:1]:
        if (k + int(z * 10)) % 3 == 0: a(tube(ring_pts(along((0, 0, 1), o=(sin(q) * (f(z) + .05), cos(q) * (f(z) + .05), z)), .05, 7), .012, m['rope'], sides=4))
a(lathe([(1.2, -1.0), (1.42, -.5), (1.5, .1), (1.4, .6), (1.1, 1.05), (.8, 1.3)], m['dark'], sides=20))                                            # nothing shows through a gap
# lattice windows with the lamp behind them
for k in (3, 9):
    q0, q1 = (k - .5) / N * tau + .05, (k + .5) / N * tau - .05; z0, z1 = Z[2] + .02, Z[5] - .02; g = lambda q, z: Vector((sin(q) * (f(z) - .02), cos(q) * (f(z) - .02), z)); lt = patch(g, q0, q1, z0, z1, m['wood'], out, 4, 6, -.03, .012); S.shine(lt, (1.0, .74, .40))
    for t in np.linspace(0, 1, 5): a(tube([g(q0 + (q1 - q0) * t, z) + Vector((sin(q0), cos(q0), 0)) * .015 for z in np.linspace(z0, z1, 6)], .017 if 0 < t < 1 else .035, lac, sides=5), 'trim' if False else '')
    for t in np.linspace(0, 1, 7): z = z0 + (z1 - z0) * t; a(tube([g(q0 + (q1 - q0) * u, z) + Vector((sin(q0), cos(q0), 0)) * .015 for u in np.linspace(0, 1, 4)], .015 if 0 < t < 1 else .035, lac, sides=5))
# the bay in front: a big round window in a turned ring, the pilot's seat behind it
C = Vector((0, 1.36, .06)); M = along((0, 1, .02), o=C); a(lathe([(.60, -.32), (.66, -.12), (.76, .0), (.80, .09), (.74, .17), (.62, .19), (.58, .10)], lac, M, sides=36, rough=.005)); a(tube(ring_pts(M @ at(z=.15), .69, 36), .032, m['brass'], sides=6), 'trim'); a(rivets([(M @ Vector((cos(k / 18 * tau) * .775, sin(k / 18 * tau) * .775, .10)), M.to_3x3() @ Vector((cos(k / 18 * tau), sin(k / 18 * tau), .8))) for k in range(18)], m['brass'], .02), 'trim')
S.pane(lathe([(.60, .10), (.56, .20), (.44, .31), (.26, .385), (.02, .41)], S.glass, M, sides=28)); a(lathe([(.62, -.55), (.62, -.5), (.02, -.52)], m['wood'], M, sides=22)); S.shine(lathe([(.36, -.50), (.36, -.49), (.02, -.49)], S.glass, M @ at(0, .2, 0), sides=16), (.95, .62, .32))
for q in (.5, 1.57, 2.64, 3.9, 5.5): a(tube([M @ Vector((cos(q) * w, sin(q) * w, h)) for w, h in ((.60, .13), (.54, .235), (.42, .33), (.24, .40), (.04, .425))], .018, m['brass'], sides=5), 'trim')
S.seat((0, .98, -.18), .66)
# roof: shingles in rows, ribs that curl up at the end, a collar, a ring to hang it by
rf = lambda q, t: Vector((sin(q), cos(q), 0)) * (.22 + 1.62 * t) + Vector((0, 0, 2.26 - 1.10 * max(0, t) ** .72 + .20 * max(0, t - .72) ** 1.2 * 3))
for row in range(6):
    n = 9 + row * 3; t0, t1 = row / 6, min(1.02, (row + 1.35) / 6)
    for k in range(n): q0 = (k + .5 * (row % 2)) / n * tau; a(patch(rf, q0 + .012, q0 + tau / n - .012 + R.uniform(-.01, .02), t0 + R.uniform(0, .02), t1 + R.uniform(-.03, .02), shing, lambda p: (p[0], p[1], 2), 2, 2, .035 - .018 * (0 if row else -1) + R.uniform(0, .012), .024, seed=300 + row * 40 + k, grain=(0, 2, 1), rough=.008), 'accent')
a(patch(rf, 0, tau, .02, .97, m['dark'], lambda p: (p[0], p[1], 2), 24, 5, -.02, .03, seed=4), 'dark')
for k in range(6):
    q = (k + .5) / 6 * tau; a(tube([rf(q, t) + Vector((0, 0, .07)) for t in (.02, .25, .5, .75, .95)] + [rf(q, 1.04) + Vector((0, 0, .15)), rf(q, 1.06) + Vector((0, 0, .29))], [.045, .046, .046, .046, .044, .036, .018], lac, seed=k, sides=7)); a(ball((.05,) * 3, m['brass'], Matrix.Translation(rf(q, 1.06) + Vector((0, 0, .31))), seg=8), 'trim')
    if k in (0, 5, 2, 3): p = rf(q, .99) - Vector((0, 0, .10)); a(tube([p + Vector((0, 0, .1)), p], .008, m['rope'], sides=4)); a(lathe([(.02, .0), (.05, -.02), (.058, -.10), (.075, -.13), (.05, -.13)][::-1], m['brass'], Matrix.Translation(p), sides=10), 'trim')      # small bells
a(lathe([(.30, 2.14), (.34, 2.2), (.30, 2.30), (.20, 2.36), (.16, 2.5), (.20, 2.56), (.10, 2.64)], m['brass'], sides=20, rough=.005), 'trim'); a(tube(ring_pts(at(0, 0, 2.80, rx=90), .15, 18), .03, m['brass'], sides=7), 'trim')
for z, r in ((1.32, .98), (-1.36, .92)): a(lathe([(r - .12, z - .09), (r, z - .09), (r + .05, z), (r, z + .09), (r - .12, z + .09)], lac, sides=32, rough=.006)); a(tube(ring_pts(at(z=z), r + .055, 32), .022, m['brass'], sides=5), 'trim')
# below: a wooden cup, a cord and a golden tassel
a(lathe([(.9, -1.40), (.62, -1.52), (.34, -1.56), (.1, -1.57)][::-1], lac, sides=26)); TS = S.part('tassel', (0, .0, -1.55)); a(tube([(0, 0, -1.54), (.01, 0, -1.62)], .022, cord, sides=6), 'hull2', TS); a(ball((.07, .07, .06), cord, at(.01, 0, -1.65), seg=10), 'hull2', TS)
for k in range(13): q = k / 13 * tau; a(tube([(.01 + cos(q) * .035, sin(q) * .035, -1.67), (.01 + cos(q) * .07, sin(q) * .07, -1.76), (.01 + cos(q) * .085, sin(q) * .085, -1.88 + R.uniform(-.02, .02))], [.014, .015, .008], cord, seed=k, sides=5), 'hull2', TS)
# the stove: a round iron door frame, a kettle-shaped chamber, a bell, a crooked chimney
M = along((0, -1, 0), o=(0, -1.32, -.22)); a(lathe([(.46, -.2), (.52, .10), (.50, .26), (.40, .40), (.30, .46)], m['dark'], M, sides=26, rough=.006), 'dark'); a(tube(ring_pts(M @ at(z=.12), .53, 28), .035, m['brass'], sides=6), 'trim'); a(rivets([(M @ Vector((cos(k / 12 * tau) * .50, sin(k / 12 * tau) * .50, .24)), M.to_3x3() @ Vector((cos(k / 12 * tau), sin(k / 12 * tau), .5))) for k in range(12)], m['brass'], .02), 'trim'); S.nozzle((0, -1.76, -.22), r=.38, L=.56)
a(lathe([(.50, .10), (.74, .10), (.78, .17), (.74, .24), (.50, .25)], lac, M, sides=30, rough=.006)); a(rivets([(M @ Vector((cos(k / 14 * tau) * .66, sin(k / 14 * tau) * .66, .245)), (0, -1, 0)) for k in range(14)], m['brass'], .024), 'trim')
a(tube([(.42, -1.42, .06), (.52, -1.68, .22), (.52, -1.72, .75), (.62, -1.66, 1.02)], [.075, .08, .075, .08], m['copper'], sides=10, rough=.006)); a(lathe([(.02, .20), (.15, .10), (.16, .08), (.03, .11)][::-1], m['copper'], at(.63, -1.65, 1.02, rx=-6), sides=14))
# fans for fins: ribs of bamboo, pleated paper; one has been torn and mended
for s in (-1, 1):
    FL = S.part('flapL' if s < 0 else 'flapR', (s * 1.42, -.55, -.05)); O = Vector((s * 1.42, -.55, -.05)); n = 9; tips = []
    for k in range(n + 1): q = math.radians(-40 + 96 * k / n); d = Vector((s * cos(q * .55) * .8, -.52, sin(q))).normalized(); tips.append(O + d * 1.32 + Vector((0, 0, 0)))
    for k in range(n):
        A, C_ = tips[k], tips[k + 1]; fold = Vector((0, .05, 0)) * (1 if k % 2 else -1); g = lambda u, v, A=A, C_=C_, fold=fold: O.lerp(A.lerp(C_, u), .24 + .74 * v) + fold * (1 - abs(2 * u - 1)) * v; a(patch(g, 0, 1, 0, 1, fanp if k not in (2, 6) else red, lambda p: (0, 1, .2), 2, 3, .006, .012, seed=60 + k + s), 'hull2' if k not in (2, 6) else 'hull', FL)
    for k in range(n + 1): a(tube([O, O.lerp(tips[k], .5), O.lerp(tips[k], 1.03)], [.028, .02, .012], bam, seed=k, sides=5), '', FL)
    a(tube([O.lerp(t, .62) + Vector((0, .02, 0)) for t in tips], .013, m['rope'], sides=4), '', FL); a(tube([O + Vector((0, -.09, 0)), O + Vector((0, .09, 0))], .07, m['brass'], sides=12), 'trim', FL); a(tube([O - Vector((s * .22, 0, 0)), O], .045, m['brass'], sides=8), 'trim')
# hatch, steps, a paper patch, a scroll, lamps on poles, aerial
q = .98; c = g_ = Vector((sin(q) * (f(-.45) + .05), cos(q) * (f(-.45) + .05), -.45)); S.hatch(c, (sin(q), cos(q), -.1), .40, lac, slot=''); S.ladder(c + Vector((sin(q) * .12, cos(q) * .12, -.45)), (sin(q), cos(q), 0), .95, .36, 4)
q = -.95; z = .52; S.mend(Vector((sin(q) * (f(z) + .07), cos(q) * (f(z) + .07), z)), (sin(q), cos(q), .35), .46, .36, gold, 'hull2', up=(.15, 0, 1))
for s in (-1, 1): p = Vector((s * .72, 1.02, 1.36)); e = p + Vector((s * .34, .5, .02)); a(tube([p - Vector((0, 0, .02)), p.lerp(e, .6) + Vector((0, 0, .1)), e], .02, bam, sides=6)); a(tube([e, e - Vector((0, 0, .1))], .008, m['rope'], sides=4)); a(lathe([(.05, -.10), (.10, -.12), (.05, -.11)], m['brass'], Matrix.Translation(e), sides=10), 'trim'); S.shine(lathe([(.05, -.33), (.10, -.28), (.115, -.215), (.10, -.15), (.05, -.12)], S.glass, Matrix.Translation(e), sides=12), (1.0, .66, .36)); a(lathe([(.03, -.36), (.06, -.33), (.05, -.32)], m['brass'], Matrix.Translation(e), sides=10), 'trim')
S.roll((-1.02, .92, -1.12), (.75, .8, 0), .8, .12, canvas); S.aerial((-.55, -.35, 1.78), ((0, 0, 0), (-.03, -.02, .4), (-.10, -.12, .82), (-.24, -.3, 1.1)), .017)
S.legs([(0, .72, .62), (-.66, -.48, .7), (.66, -.48, .7)], -1.38, pad=.24, fold=(26, -110), thick=1.05); S.launch()
