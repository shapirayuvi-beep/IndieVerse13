"""The Bumble Hopper: a padded barrel in wool stripes, a ruff of yarn, window-glass wings with brass veins. Warm, round and never in a hurry."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from shipyard import *
S = Yard('ship_bumble', 55, hull='#a67c30', hull2='#3a3038', trim='#b99152', accent='#a65c32', dark='#2e2830'); m = S.usual(); R = S.R; a = S.add
yel = quilt('yel', S.cols['hull']).m; blk = quilt('blk', S.cols['hull2']).m; acc = coat('acc', S.cols['accent'], worn=.5).m; canvas = cloth('canvas', '#b8a47a').m; cream = quilt('cream', '#d9cbb0', .01).m; honey = flat('honey', '#c07a1e', .2).m
f = smooth_profile([(-1.75, .42), (-1.5, .86), (-1.0, 1.26), (-.3, 1.46), (.4, 1.44), (1.0, 1.20), (1.35, .92), (1.55, .74)]); B = turned(f, sz=.97); ax = from_axis()
Y = [-1.72, -1.25, -.75, -.25, .25, .75, 1.2]; N = 14
for j in range(6):                                                                  # padded rolls, buttoned to the hoops
    for k in range(N):
        a0, a1 = (k + .5 * (j % 2)) / N * tau, (k + 1 + .5 * (j % 2)) / N * tau; am = ((a0 + a1) / 2 + pi) % tau - pi
        if j >= 4 and abs(am) < .52: continue
        dark = j % 2 == 0; a(patch(B, a0 + .004, a1 - .004, Y[j] + .006, Y[j + 1] - .006, blk if dark else yel, ax, 5, 5, -.01, .05, seed=j * 20 + k, bow=.062, rough=.012), 'hull2' if dark else 'hull')
        p = B(a0, (Y[j] + Y[j + 1]) / 2); a(ball((.03, .03, .03), m['brass'], Matrix.Translation(p + normal(B, a0, (Y[j] + Y[j + 1]) / 2, ax) * .012), seg=7), 'trim')
for y in Y[1:]: a(tube([B(k / 40 * tau, y) for k in range(41)], .018, m['rope'], sides=5))
a(lathe([(f(y) - .06, y) for y in np.linspace(-1.7, 1.5, 12)], m['dark'], at(rx=-90), sides=20))
for k in range(34):                                                                 # the ruff: fat loops of yarn
    q = k / 34 * tau; p = B(q, 1.22 + .05 * (k % 2)); n = normal(B, q, 1.22, ax); a(ball((.15, .13, .16), cream, along(n + Vector((0, .5, 0)), o=p + n * .02) @ at(rz=R.uniform(0, 90)), seed=k, seg=9, rough=.035))
# the face: a copper snout with a big round lamp, two window eyes
a(lathe([(.86, 1.2), (.84, 1.42), (.68, 1.62), (.46, 1.76), (.3, 1.82)], acc, at(rx=-90), sides=26, rough=.006), 'accent'); a(tube(ring_pts(at(0, 1.44, 0, rx=90), .84, 30), .03, m['brass'], sides=6), 'trim'); S.lamp((0, 1.86, -.02), (0, 1, 0), .24)
a(rivets([(Vector((sin(k / 20 * tau) * .80, 1.50, cos(k / 20 * tau) * .80)), (sin(k / 20 * tau), .6, cos(k / 20 * tau))) for k in range(20)], m['brass'], .02), 'trim')
for s in (-1, 1): d = Vector((s * .52, .80, .30)); S.porthole(Vector((s * .50, 1.71, .27)), d, .15); a(tube([Vector((s * .32, 1.80, .47)), Vector((s * .50, 1.74, .53)), Vector((s * .68, 1.62, .46))], [.03, .045, .03], m['leather'], sides=7))
# cockpit
S.bubble((0, .62, 1.0), .66, .82, .72, low=.2); S.seat((0, .42, 1.02), .86); a(lathe([(.84, .88), (.88, 1.0), (.8, 1.12), (.7, 1.13)], m['dark'], at(0, .62, 0) @ Matrix.Diagonal((.84, 1.04, 1, 1)), sides=30), 'dark')
# feelers: springs of copper with felt bobbles
for s in (-1, 1):
    p0 = Vector((s * .34, 1.42, .72)); F = S.part('feelerL' if s < 0 else 'feelerR', p0); q = [p0, p0 + Vector((s * .10, .10, .36)), p0 + Vector((s * .22, .34, .62)), p0 + Vector((s * .30, .66, .70))]; a(tube(q, [.03, .024, .02, .018], m['dark'], sides=7), 'dark', F); u = q[1] - q[0]; x = u.cross(Vector((0, 1, 0))).normalized(); y = u.normalized().cross(x)
    a(tube([q[0] + u * (j / 36) + (x * cos(j * .9) + y * sin(j * .9)) * .05 for j in range(37)], .011, m['copper'], sides=4), '', F); a(ball((.12, .12, .12), acc, Matrix.Translation(q[-1]), seg=12, rough=.01), 'accent', F); a(tube(ring_pts(along(q[3] - q[2], o=q[-1]), .122, 14), .016, m['brass'], sides=5), 'trim', F)
# wings: panes of old window glass between brass veins; one pane is a copper sheet
def outline(L, W, n=22): return [Vector((L * (.5 - .5 * cos(pi * t)) , W * (sin(pi * t) ** .75) * (1 if side > 0 else -.55) * (.72 + .5 * t), 0)) for side in (1, -1) for t in (np.linspace(0, 1, n) if side > 0 else np.linspace(1, 0, n)[1:-1])]
def wing_(M, L, W, part, seed, metal=None):
    PT = S.part(part, M @ Vector((0, 0, 0))); o = outline(L, W); q = [M @ v for v in o] + [M @ o[0]]; a(tube(q, .03, m['brass'], sides=7, seed=seed), 'trim', PT); a(tube([M @ Vector((-.22, 0, 0)), M @ Vector((L * .5, W * .06, .015)), M @ Vector((L, 0, 0))], [.055, .034, .018], m['brass'], sides=7), 'trim', PT)
    n = 22
    def at_(t, side): return Vector((L * (.5 - .5 * cos(pi * t)), W * (sin(pi * t) ** .75) * (1 if side > 0 else -.55) * (.72 + .5 * t), 0))
    for t in (.26, .42, .58, .74): a(tube([M @ Vector((at_(t, 1).x - .12, 0, .01)), M @ at_(t, 1)], .016, m['brass'], sides=5), 'trim', PT); a(tube([M @ Vector((at_(t, 1).x - .12, 0, .01)), M @ at_(t, -1)], .014, m['brass'], sides=5), 'trim', PT)
    bm = bmesh.new(); vs = [bm.verts.new(M @ (v * .985)) for v in o]; bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=bm.faces); S.pane(finish(bm, S.glass), PT)
    bm = bmesh.new(); vs = [bm.verts.new(M @ (v * .97) - (M.to_3x3() @ Vector((0, 0, .012)))) for v in o]; bm.faces.new(vs[::-1]); bmesh.ops.triangulate(bm, faces=bm.faces); S.pane(finish(bm, S.glass), PT)
    if metal: t0, t1 = metal; c = [Vector((at_(t0, 1).x - .10, .02, .012)), Vector((at_(t1, 1).x - .10, .02, .012)), at_(t1, 1) * .985, at_(t0, 1) * .985]; g = lambda u, v: M @ (c[0].lerp(c[1], u).lerp(c[3].lerp(c[2], u), v)); a(patch(g, .02, .98, .02, .98, m['copper'], lambda p: M.to_3x3() @ Vector((0, 0, 1)), 3, 3, .01, .02, seed=3, rough=.01), '', PT); a(rivets([(g(u, v), M.to_3x3() @ Vector((0, 0, 1))) for u in (.1, .5, .9) for v in (.08, .92)], m['brass'], .018), 'trim', PT)
for s in (-1, 1):
    def base(y, z, dx, dy, dz): x = Vector((s * dx, dy, dz)).normalized(); yy = Vector((0, 1, .12)); yy = (yy - x * yy.dot(x)).normalized(); zz = x.cross(yy); return Matrix(((x.x, yy.x, zz.x, s * .78), (x.y, yy.y, zz.y, y), (x.z, yy.z, zz.z, z), (0, 0, 0, 1)))
    wing_(base(.02, 1.22, .80, -.10, .58), 2.45, .52, 'flapL' if s < 0 else 'flapR', 5 + s, (.42, .58) if s > 0 else None); wing_(base(-.62, 1.14, .82, -.55, .34), 1.7, .40, 'hindL' if s < 0 else 'hindR', 9 + s)
    a(slab((.34, 1.1, .16), acc, at(s * .74, -.3, 1.20, ry=s * 34), seed=4, cuts=(1, 4, 1), edge=.04, rough=.006, segs=3), 'accent'); a(rivets([(Vector((s * .80, y, 1.265)), (s * .5, 0, .8)) for y in (-.75, -.5, .2)], m['brass'], .02), 'trim')
# the sting is the engine
a(lathe([(.62, -1.52), (.56, -1.72), (.42, -1.86), (.3, -1.92)][::-1], acc, at(rx=-90), sides=24, rough=.005), 'accent'); a(tube(ring_pts(at(0, -1.6, 0, rx=90), .62, 26), .03, m['brass'], sides=6), 'trim'); S.nozzle((0, -1.9, 0), r=.36, L=.56)
for k in range(5): q = k / 5 * tau + .3; a(tube([B(q, -1.35) + normal(B, q, -1.35, ax) * .06, B(q, -1.62) + normal(B, q, -1.62, ax) * .1, (sin(q) * .36, -1.86, cos(q) * .36)], .036, m['copper'], sides=7))
# hatch, ladder, honey pots in a net, a roll, a darned patch
S.hatch(B(1.72, .0) + Vector((.05, 0, 0)), (1, 0, -.1), .44, m['wood'], slot=''); S.ladder((1.42, 0, -.55), (1, 0, -.1), 1.2, .42, 5)
for k, y in enumerate((-.52, -.12, .28)): p = Vector((-1.36, y, .42 - .02 * k)); a(lathe([(.10, -.14), (.155, -.10), (.165, .03), (.12, .10), (.11, .13)], glaze('jar%d' % k, '#c9a25a').m, Matrix.Translation(p) @ at(ry=-16), sides=14)); a(lathe([(.13, .12), (.135, .17), (.04, .20)], cream, Matrix.Translation(p) @ at(ry=-16), sides=12)); a(tube(ring_pts(Matrix.Translation(p) @ at(ry=-16) @ at(z=.12), .128, 12), .012, m['rope'], sides=4))
a(slab((.34, 1.25, .05), m['wood'], at(-1.38, -.12, .26, ry=-10), seed=8, cuts=(0, 4, 0), edge=.012)); a(tube([(-1.56, y, .44 + .02 * sin(y * 9)) for y in np.linspace(-.74, .5, 9)], .016, m['rope'], sides=5)); [a(tube([(-1.52, y, .26), (-1.57, y, .56)], .02, m['brass'], sides=6), 'trim') for y in (-.74, .5)]
S.roll((0, -.95, 1.42), (1, 0, 0), .95, .18, canvas); q = -1.0; p = B(q, -.5) + normal(B, q, -.5, ax) * .055; M = facing(p, normal(B, q, -.5, ax), (0, 1, 0)); a(slab((.36, .03, .4), quilt('patch', '#7d8a5c').m, M, seed=3, cuts=(4, 0, 4), edge=.01, rough=.012)); [a(tube([M @ Vector((x, -.01, z - .05)), M @ Vector((x, -.03, z)), M @ Vector((x, -.01, z + .05))], .009, m['rope'], sides=4)) for x in (-.13, -.04, .05, .14) for z in (-.2, .2)]
S.legs([(0, .75, .6), (-.8, -.55, .55), (.8, -.55, .55)], -1.02, pad=.27, fold=(30, -120), thick=1.1); S.launch()
