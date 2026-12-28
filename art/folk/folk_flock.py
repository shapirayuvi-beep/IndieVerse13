"""Seven birds that circle over the roofs, one model."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from beast import *
reset(); small()
F = Folk('folk_flock', 'flock'); g = coatfur('bird', GREY, '#707070', '#a8a8a8').m; bodies, L, R = [], [], []
def wing(s):
    bm = bmesh.new(); K = [(0, .1, -.11), (.16, .09, -.13), (.36, .1, -.1), (.56, .12, -.0), (.68, .16, .12)]; a = [bm.verts.new((s * (x + .02), -c + (.0 if i < 3 else .04 * (i - 2)), .02 * sin(x * 4))) for i, (x, c, d) in enumerate(K)]; b = [bm.verts.new((s * (x + .02), c + .02, .02 * sin(x * 4))) for x, c, d in K]
    b[4].co.y = .2
    for i in range(4): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    thicken(bm, .008); return bm
P = []
for j, (x, y, z, a) in enumerate(moves.FLOCK):                                          # they fly along the ring
    M = at(x, y, z) @ at(rz=math.degrees(a) + 180); P.append(F.add(f'body{j}', join([ball((.06, .2, .055), g, M, seg=16), ball((.045, .06, .045), g, M @ at(0, -.2, .02), seg=12), lathe([(.02, 0), (.002, .06)], g, M @ at(0, -.25, .02, rx=90), sides=7), slab((.1, .16, .01), g, M @ at(0, .24, .01), cuts=(1, 1, 0), edge=.004)]), f'b{j}', 90, 1, low=None))
    for n, s in (('L', 1), ('R', -1)): bm = wing(s if True else -s); P.append(F.add(f'wing{n}{j}', finish(bm, g, M @ at(s * .04), 1), f'w{n}{j}', 30, 1))
F.figure('ring', P, size=3.0); F.done(512, views=('front',), dist=1.0)
