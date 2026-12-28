"""The Tea Clipper: a glazed pot with gold bands and brushed flowers, a wicker handle, silver spoons for wings, and a small brown sail. The crack was mended with gold, so everybody can see it was loved."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from shipyard import *
S = Yard('ship_teapot', 88, hull='#6f9f90', hull2='#c2b7a0', trim='#b9853f', accent='#c05a4c', dark='#33403b'); m = S.usual(); R = S.R; a = S.add
pot = glaze('pot', S.cols['hull']).m; cream = glaze('cream', S.cols['hull2']).m; ink = glaze('ink', S.cols['accent'], vary=.5).m; leafp = glaze('leafp', '#3f6b56', vary=.5).m; gold = iron('gold', S.cols['trim'], '#f6dc98', '#7a5a2c', rusty=.12, metal=.9, bump=.003).m; silver = iron('silver', '#a9a8a2', '#e8e6dc', '#5c5a52', rusty=.25, metal=.9, bump=.003).m; canvas = cloth('canvas', '#a4703e').m; wick = wood('wick', '#a8804c', '#5f4426', '#cfae74', bump=.004).m; paperm = paper('tag', '#e2d3ae').m
f = smooth_profile([(-1.28, .92), (-1.05, 1.24), (-.6, 1.62), (-.1, 1.80), (.4, 1.76), (.8, 1.50), (1.05, 1.18), (1.16, .98)], rounds=8); B = lambda q, z: Vector((sin(q) * f(z), cos(q) * f(z), z)); out = lambda p: (p[0], p[1], 0)
bands = [(-1.27, -.98, cream, 'hull2'), (-.94, .56, pot, 'hull'), (.60, 1.14, cream, 'hull2')]
for i, (z0, z1, mt, sl) in enumerate(bands): a(patch(B, 0, tau, z0, z1, mt, out, 56, 5 if i != 1 else 12, .0, .05, seed=i, rough=.010), sl)
for z, r in ((-.96, .042), (.58, .045), (1.12, .04), (-1.27, .045)): a(tube([B(k / 60 * tau, z) + Vector((sin(k / 60 * tau), cos(k / 60 * tau), 0)) * .012 for k in range(61)], r, gold, sides=7, rough=.004), 'trim')
for k in range(28): q = k / 28 * tau; a(ball((.05, .05, .05), gold, Matrix.Translation(B(q, .74) + Vector((sin(q), cos(q), .4)) * .0) @ Matrix.Diagonal((1, 1, 1, 1)), seg=7), 'trim'); a(tube([B(q, .84) + Vector((sin(q), cos(q), .5)) * .012, B(q + .11, .97) + Vector((sin(q), cos(q), .5)) * .012, B(q + .224, .84) + Vector((sin(q), cos(q), .5)) * .012], .012, ink, sides=4), 'accent')
# flowers painted with a loaded brush: every stroke is thick in the middle
def stroke(c, up_, L, w, mt, sl, n0):
    M = facing(c, n0, up_); g = lambda u, v: B(math.atan2((M @ Vector(((u - .5) * w * max(.05, sin(pi * min(1, v * .92 + .06))) ** .7, 0, v * L))).x, (M @ Vector(((u - .5) * w * max(.05, sin(pi * min(1, v * .92 + .06))) ** .7, 0, v * L))).y), (M @ Vector((0, 0, v * L))).z + (M.to_3x3() @ Vector(((u - .5) * w * sin(pi * min(1, v * .92 + .06)), 0, 0))).z)
    a(patch(g, 0, 1, 0, 1, mt, out, 3, 4, .012, .016, seed=R.randrange(999), rough=.003), sl)
def flower(q, z, s, n=5, tilt=0.):
    c = B(q, z); n0 = normal(B, q, z, out)
    for k in range(n):
        t = k / n * tau + tilt; M = facing(c, n0, (0, 0, 1)); d = M.to_3x3() @ Vector((sin(t), 0, cos(t))); stroke(c + d * .035 * s, d, .20 * s, .17 * s, ink, 'accent', n0)
    a(ball((.05 * s, .02, .05 * s), gold, facing(c + n0 * .018, n0, (0, 0, 1)), seg=9), 'trim')
def spray(q, z, side):
    flower(q, z, 1.55, 6, .2); flower(q + .30 * side, z + .28, 1.0, 5, .5); flower(q - .34 * side, z - .22, .85, 5); pts = [B(q + side * u, z + v) + out(B(q + side * u, z + v)) * Vector((.006, .006, 0)) if False else B(q + side * u, z + v) * 1.004 for u, v in ((-.62, -.46), (-.42, -.34), (-.2, -.12), (.1, .10), (.34, .30), (.56, .33))]; a(tube(pts, .013, leafp, sides=5))
    for u, v, t in ((-.52, -.34, 1.2), (-.42, -.42, 3.6), (-.12, -.30, 3.3), (.16, .30, .3), (.46, .16, 2.4), (.52, .40, 1.0), (.0, .32, -.7)): c = B(q + side * u, z + v); n0 = normal(B, q + side * u, z + v, out); d = facing(c, n0, (0, 0, 1)).to_3x3() @ Vector((sin(t * side), 0, cos(t * side))); stroke(c, d, .21, .085, leafp, '', n0)
spray(pi / 2, -.12, 1); spray(-pi / 2, -.12, -1); flower(.62, -.55, .7); flower(-.62, -.50, .75); flower(2.5, .1, .8); flower(-2.5, -.45, .8)
# the crack, mended with gold
pt = [(-1.02, .54), (-1.08, .36), (-.98, .22), (-1.06, .02), (-.94, -.16), (-.99, -.34)]; a(tube([B(q, z) * 1.003 for q, z in pt], [.02, .017, .019, .016, .015, .008], gold, sides=5), 'trim'); a(tube([B(q, z) * 1.003 for q, z in ((-1.06, .02), (-1.2, -.08), (-1.26, -.22))], [.016, .013, .006], gold, sides=5), 'trim'); a(tube([B(q, z) * 1.003 for q, z in ((-.98, .22), (-.86, .28), (-.80, .42))], [.015, .012, .006], gold, sides=5), 'trim')
# the spout is the nose: a swan's neck with a gold lip and the lamp in its mouth
sp = [Vector((0, 1.36, -.52)), Vector((0, 1.80, -.42)), Vector((0, 2.12, -.10)), Vector((0, 2.34, .32)), Vector((0, 2.62, .68)), Vector((0, 2.92, .88))]; sr = [.52, .43, .33, .265, .225, .215]
def curve(P_, R_, n): t = np.linspace(0, len(P_) - 1, n); k = np.arange(len(P_)); q = [np.interp(t, k, [p[i] for p in P_]) for i in range(3)] + [np.interp(t, k, R_)]; q = [np.convolve(np.pad(v, 2, 'reflect', reflect_type='odd'), np.ones(5) / 5, 'valid') for v in q]; return [Vector((x, y, z)) for x, y, z in zip(*q[:3])], list(q[3])
c_, r_ = curve(sp, sr, 18); a(tube(c_, r_, pot, seed=2, sides=20, rough=.008), 'hull'); d = (c_[-1] - c_[-3]).normalized(); M = along(d, o=c_[-1]); a(tube(ring_pts(M, .215, 22), .042, gold, sides=8), 'trim'); S.shine(lathe([(.19, -.01), (.12, .03), (.01, .045)], S.glass, M, sides=16))
for k in (4, 9): a(tube(ring_pts(along(c_[k + 1] - c_[k - 1], o=c_[k]), r_[k] + .004, 24), .026, gold, sides=6), 'trim')
for k, s in ((6, 1), (6, -1), (11, 1), (11, -1)): p = c_[k] + Vector((s * (r_[k] + .004), 0, 0)); a(tube([p + Vector((0, -.12, -.10)), p + Vector((s * .008, 0, .05)), p + Vector((0, .12, .10))], [.01, .024, .008], ink, sides=5), 'accent')
# the lid: a wooden seat ring, the glass dome, the knob on top
a(lathe([(.86, 1.10), (1.0, 1.15), (1.02, 1.25), (.94, 1.32), (.82, 1.31), (.80, 1.15)], cream, sides=40, rough=.006), 'hull2'); a(tube([(cos(q) * .93, sin(q) * .93, 1.325) for q in np.linspace(0, tau, 40)], .028, gold, sides=6), 'trim'); S.bubble((0, 0, 1.22), .84, .84, .86, low=.12, ribs=[k / 6 * tau + .26 for k in range(6)], belt=.95); S.seat((0, -.08, 1.10), .90)
a(lathe([(.16, 2.05), (.24, 2.08), (.12, 2.14), (.10, 2.19), (.17, 2.27), (.16, 2.36), (.08, 2.42), (.02, 2.43)], cream, sides=18, rough=.004), 'hull2'); a(tube(ring_pts(at(z=2.15), .115, 14), .02, gold, sides=6), 'trim'); a(lathe([(.79, 1.08), (.79, 1.10), (.02, 1.10)], m['wood'], sides=24))
# the handle: bent cane wound with split wicker
hd = [Vector((0, -1.42, .84)), Vector((0, -1.92, 1.02)), Vector((0, -2.42, .86)), Vector((0, -2.62, .38)), Vector((0, -2.42, -.12)), Vector((0, -2.02, -.46)), Vector((0, -1.60, -.56))]; h_, _ = curve(hd, [1] * 7, 30); a(tube(h_, .105, wick, sides=10), '')
for k in range(5, 25):
    u = (h_[k + 1] - h_[k - 1]); [a(tube(ring_pts(along(u + Vector((.02 * R.uniform(-1, 1), 0, 0)), o=h_[k].lerp(h_[k + 1], w)), .122, 10), .030, wick, seed=k * 2 + int(w * 2), sides=5)) for w in (0, .5)]
for k in (2, 27): a(tube(ring_pts(along(h_[k + 1] - h_[k - 1], o=h_[k]), .13, 14), .034, gold, sides=6), 'trim')
# the sail on the handle: a small brown lug sail that serves as the rudder
RD = S.part('rudder', (0, -2.0, .98)); a(tube([(0, -2.0, .92), (0, -2.02, 1.7), (0, -2.05, 2.42)], [.045, .036, .024], m['wood'], sides=8), '', RD); g = lambda u, v: Vector((.10 * sin(pi * u) * sin(pi * v) , -2.04 - (.98 - .28 * v) * u, 1.12 + 1.12 * v + .16 * u * v - .05 * sin(pi * u))); a(patch(g, 0, 1, 0, 1, canvas, lambda p: (1, 0, 0), 7, 7, .006, .012, seed=3, rough=.01), '', RD)
for v in (0, .5, 1): a(tube([g(-.04, v), g(.5, v) + Vector((.01, 0, 0)), g(1.06, v)], .02 if v != .5 else .013, m['wood'], sides=6), '', RD)
for v in (.12, .37, .62, .87): a(tube(ring_pts(at(0, -2.03, 1.12 + 1.12 * v), .055, 8), .011, m['rope'], sides=4), '', RD)
# spoons for wings
for s in (-1, 1):
    O = Vector((s * 1.58, -.62, -.42)); FL = S.part('flapL' if s < 0 else 'flapR', O); D = Vector((s * .88, -.42, -.10)).normalized(); X = Vector((0, 0, 1)).cross(D).normalized() * s; Z_ = D.cross(X) * s
    def spoon(u, v): w = .30 * max(0, 1 - ((v - .60) / .42) ** 2) ** .5 if v > .19 else 0; w = max(w, .045); y = (u - .5) * 2 * w; dip = -.13 * max(0, 1 - ((v - .60) / .40) ** 2 - ((u - .5) * 2) ** 2 * .8) ; return O + D * (v * 1.72) + X * y + Vector((0, 0, dip + .05 * v))
    a(patch(spoon, 0, 1, .16, 1.0, silver, lambda p: (0, 0, 1), 8, 14, .014, .026, seed=12 + s, rough=.003), '', FL); a(tube([O - D * .15, O + D * .12, O + D * .34], [.075, .06, .045], silver, sides=9), '', FL); a(ball((.13, .13, .13), gold, Matrix.Translation(O), seg=12), 'trim', FL); a(lathe([(.21, -.05), (.22, .02), (.12, .07)], gold, along(Vector((s, -.3, -.2)), o=O - D * .07), sides=16), 'trim')
# a burner under the pot, pointing back; pipes; a tag on a string; a cup for a dish
a(lathe([(.72, -1.52), (.80, -1.44), (.78, -1.32), (.62, -1.26)], m['dark'], sides=26, rough=.006), 'dark'); M = along((0, -1, 0), o=(0, -.05, -1.44)); a(lathe([(.2, -.35), (.30, -.24), (.33, .05), (.28, .28)], m['copper'], M, sides=18, rough=.005)); S.nozzle((0, -.42, -1.46), r=.29, L=.46)
for s in (-1, 1): a(tube([(s * .30, -.05, -1.44), (s * .62, -.35, -1.40), (s * .98, -.72, -1.18), (s * 1.12, -.98, -.90)], .045, m['copper'], sides=7))
c = B(-.36, 1.06); TG = S.part('tag', c + Vector((-.03, .05, .05))); p0 = c + Vector((-.03, .05, .05)); a(tube([p0, p0 + Vector((-.12, .30, -.12)), p0 + Vector((-.22, .52, -.50)), p0 + Vector((-.25, .56, -.80))], .010, m['rope'], sides=4), '', TG); a(slab((.26, .02, .32), paperm, Matrix.Translation(p0 + Vector((-.25, .56, -.95))) @ at(rz=25, rx=4), seed=2, cuts=(2, 0, 2), edge=.004, rough=.006), '', TG); a(slab((.15, .026, .15), ink, Matrix.Translation(p0 + Vector((-.25, .56, -.96))) @ at(rz=25, rx=4), cuts=(0, 0, 0), edge=.01), 'accent', TG)
p = Vector((.86, -.62, 1.12)); a(tube([B(2.2, .98), p, p + Vector((.04, -.02, .30))], .026, m['brass'], sides=7), 'trim'); M = Matrix.Translation(p + Vector((.04, -.02, .33))) @ at(rx=22, ry=18); a(lathe([(.02, .0), (.20, .015), (.31, .06), (.32, .075), (.19, .035), (.02, .02)], cream, M, sides=24), 'hull2'); a(lathe([(.08, .03), (.13, .08), (.165, .20), (.17, .22), (.15, .20), (.10, .07)], pot, M, sides=20), 'hull'); a(tube(ring_pts(M @ at(z=.22), .165, 18), .010, gold, sides=5), 'trim')
S.hatch(B(1.0, -.42) + normal(B, 1.0, -.42, out) * .015, normal(B, 1.0, -.42, out), .40, m['wood'], slot=''); S.ladder(B(1.0, -.42) + Vector((sin(1.0) * .06, cos(1.0) * .06, -.46)), (sin(1.0), cos(1.0), 0), 1.0, .36, 4)
for s in (-1, 1): S.porthole(B(s * .42, .24) + normal(B, s * .42, .24, out) * .02, normal(B, s * .42, .24, out), .15)
S.crate(at(-.62, -1.12, 1.15, rz=28, rx=8), (.5, .4, .34), 6); a(tube([B(pi + .8, .9), Vector((-.62, -1.12, 1.36)), B(pi + .1, .9)], .016, m['rope'], sides=5)); S.aerial((-.80, .35, 1.28), ((0, 0, 0), (-.05, .0, .35), (-.12, -.12, .74), (-.16, -.36, 1.02)), .016)
S.legs([(0, .72, .55), (-.68, -.44, .62), (.68, -.44, .62)], -1.36, pad=.25, fold=(26, -110), thick=1.05); S.launch()
