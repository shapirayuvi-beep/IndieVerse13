"""The fireplace: the heart of the room. River stones round an arched opening, a split-log mantel, a chimney that narrows up to the ridge, and what a fire needs around it.
Seen from -Y; the wall is at y 0, the opening is 1.5 wide."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from inside import *
reset(); R = random.Random(11); P = []
def paint(n, a, b, c, sooty=True):
    p = stone(n, a, b, c, mossy=False, bump=.005); p.col = soot(p, p.col, (0, -1.05, 1.1), 1.15, .75) if sooty else p.col; return p.m
st = [paint('s1', '#807d7a', '#5b5855', '#a5a19b'), paint('s2', '#8d8071', '#62574b', '#b0a392'), paint('s3', '#6a6d72', '#484b50', '#8f9296'), paint('s4', '#927a68', '#64523f', '#b49c88')]
mo = plaster('mortar', '#8a7d6c'); mo.col = soot(mo, mo.col, (0, -1.0, 1.0), 1.1, .85); mo = mo.m; back = stone('firebrick', '#3a302b', '#1c1715', '#56473e', mossy=False).m
def rock(w, h, d, M, sd):
    """one river stone, flat face to the room (-Y)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.0); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True); Q = random.Random(sd); o = V([Q.uniform(-50, 50) for _ in range(3)]); pw = Q.uniform(2.6, 4.2)
    for v in bm.verts:
        u = v.co.copy(); n = (abs(u.x) ** pw + abs(u.y) ** pw + abs(u.z) ** pw) ** (1 / pw); u = u / n; p = V((u.x * w / 2, u.y * d / 2, u.z * h / 2)); v.co = p + noise.noise_vector(p * 5 + o) * min(w, h) * .13 + noise.noise_vector(p * 14 + o) * .006
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return finish(bm, st[Q.choice((0, 0, 1, 2, 2, 3))], M, sd)
OW, OZ = .75, .72                                                                               # half width and spring of the arch
def inside_arch(x, z, g=0.0): return abs(x) < OW + g and z < OZ or (z >= OZ and math.hypot(x / (OW + g), (z - OZ) / (.42 + g)) < 1)
sd = 0
def courses(z0, z1, half, y, d, hmin, hmax, skip=lambda x, z, w, h: False, side=True):
    """rows of stones of uneven height; half(z) is the half width, y the front face"""
    global sd
    z = z0
    while z < z1 - .05:
        h = min(R.uniform(hmin, hmax), z1 - z); hw = half(z + h / 2); x = -hw
        while x < hw - .02:
            w = R.uniform(.24, .52); w = hw - x if hw - x - w < .17 else w; xm = x + w / 2; x += w; sd += 1
            if skip(xm, z + h / 2, w, h): continue
            hh = h * R.uniform(.9, 1.06); P.append(rock(w - .014, hh - .014, d * R.uniform(.85, 1.25), at(xm, y + d * .3, z + h / 2, ry=R.uniform(-3, 3), rx=R.uniform(-2, 2)), sd))
        if side:                                                                                  # and round the corner
            for s in (-1, 1):
                yy = y + .2
                while yy < -.05: w = R.uniform(.24, .4); sd += 1; P.append(rock(w - .012, h - .014, .22, at(s * (hw - .07), yy + w / 2, z + h / 2, rz=90 * s), sd)); yy += w
        z += h
FY = -.92                                                                                        # front face of the surround
P.append(slab((3.72, .8, 1.98), mo, at(0, -.42, .99), seed=1, cuts=(1, 1, 1), edge=.02))       # core, hollowed below
core = P.pop(); cut = lathe([(1, -1), (1, 1)], mo, sides=32); cut.data.transform(at(0, -.6, OZ, rx=90) @ Matrix.Diagonal((OW, .42, .7, 1))); cut2 = slab((2 * OW, 1.4, OZ + .4), mo, at(0, -.6, OZ / 2 - .2), cuts=(0, 0, 0), edge=0)
for c in (cut, cut2):
    m = core.modifiers.new('b', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; bpy.context.view_layer.objects.active = core; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)
P.append(core)
courses(.0, 1.86, lambda z: 1.9 - .03 * z, FY, .24, .2, .33, lambda x, z, w, h: inside_arch(x, z, .2) or inside_arch(x - w * .42, z - h * .3, .17) or inside_arch(x + w * .42, z - h * .3, .17))
for i in range(13):                                                                              # the arch, wedge by wedge, with a tall keystone
    a = math.pi * (i + .5) / 13; key = i == 6; x, z = math.cos(a) * (OW + .1), OZ + math.sin(a) * (.42 + .1); sd += 1; tz = math.degrees(math.atan2(math.cos(a) * .8, math.sin(a) * 1.0)); P.append(rock(.2, .27 + .1 * key, .32 + .06 * key, at(x * 1.0, FY + .06 - .02 * key, z + .03 * key, ry=tz), sd))
for s in (-1, 1):
    for k in range(3): sd += 1; P.append(rock(.24, .235, .32, at(s * (OW + .11), FY + .06, .12 + k * .24), sd))
for k in range(5):                                                                              # firebrick back and sides
    for j in range(6): P.append(slab((.245, .06, .115), back, at(-.63 + j * .252 + (.06 if k % 2 else -.05), -.16, .1 + k * .122), seed=k * 9 + j, cuts=(0, 0, 0), edge=.008, rough=.003)); 
P.append(slab((1.7, .05, 1.4), back, at(0, -.1, .7), cuts=(1, 0, 1), edge=0)); P.append(slab((1.5, .8, .06), back, at(0, -.5, .02), cuts=(2, 2, 0), edge=.01, rough=.006))
pts = []                                                                                        # hearth slab: three big flat stones
for i, (x, w) in enumerate(((-1.32, 1.2), (-.02, 1.36), (1.34, 1.22))): P.append(slab((w, .98, .13), st[(2, 0, 2)[i]], at(x, FY - .4, .055, rz=R.uniform(-1, 1)), seed=70 + i, cuts=(6, 5, 1), edge=.03, rough=.012, chips=.05))
mw = wood('mantel', '#6f4e36', '#36241a', '#9a7454', bump=.008).m; bk = pal.bark                 # half a log, bark still on its lower edge
def f(u, v):
    x = (u - .5) * 4.35; a = v * math.tau; r = .15 + .012 * noise.noise(V((x * 1.4, 0, 0))); y = math.sin(a) * .36; z = math.cos(a) * r; z = min(z, .085 + .004 * math.sin(x * 9)); return V((x, -.66 + y + .02 * noise.noise(V((x * 1.2, 5, 0))), 1.98 + z))
bm = bmesh.new(); g = [[bm.verts.new(f(i / 28, j / 20)) for j in range(20)] for i in range(29)]
for a, b in zip(g, g[1:]):
    for j in range(20): bm.faces.new((a[j], a[(j + 1) % 20], b[(j + 1) % 20], b[j]))
bm.faces.new(g[0][::-1]); bm.faces.new(g[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); P.append(finish(bm, mw, None, 5, grain='x'))
for s in (-1, 1): P.append(slab((.2, .5, .3), pal.dark, at(s * 1.5, -.78, 1.72, rx=-12), seed=80 + s, cuts=(1, 2, 1), edge=.03, rough=.012))
CH = 6.55; P.append(slab((1.95, .42, CH - 2.05), mo, at(0, -.2, (CH + 2.05) / 2), cuts=(0, 0, 0), edge=.02)); courses(2.08, CH, lambda z: 1.28 - .3 * min(1, max(0, (z - 2.1) / 1.1)) ** .8, -.6, .24, .24, .4)
fe = pal.iron                                                                                    # andirons, logs, crane and kettle
for s in (-1, 1): P.append(tube([(s * .36, -.98, .22), (s * .36, -.55, .2), (s * .36, -.25, .19)], .018, fe, sides=6)); P.append(lathe([(.03, .06), (.018, .1), (.016, .3), (.03, .33), (.036, .36), (.02, .4), (.004, .41)], fe, at(s * .36, -.98, 0), sides=10)); P.append(tube([(s * .28, -.98, .06), (s * .36, -.98, .13), (s * .44, -.98, .06)], .015, fe, sides=6))
char = bark('charred', '#3b2c24', '#120d0b', '#5a4436', scale=14, bump=.014, green=0).m
for i, (x, y, z, a, L, r) in enumerate(((0, -.42, .28, 4, 1.05, .085), (.05, -.66, .275, -6, .98, .075), (-.04, -.54, .42, 14, .9, .07), (.1, -.82, .16, -24, .62, .05))):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); P.append(tube([(x - c * L / 2, y - s_ * L / 2, z), (x, y, z + .015), (x + c * L / 2, y + s_ * L / 2, z)], [r * .92, r, r * .9], char, seed=i, sides=9, rough=.012))
P.append(tube([(-.66, -.62, .2), (-.66, -.62, .98), (-.6, -.63, 1.0), (.02, -.72, 1.0)], .014, fe, sides=6)); P.append(tube([(-.66, -.62, .66), (-.3, -.67, .99)], .011, fe, sides=6)); P.append(tube([(.0, -.72, 1.0), (.02, -.72, .93), (0, -.72, .87)], .007, fe, sides=5))
P.append(lathe([(.05, .55), (.115, .57), (.135, .65), (.115, .74), (.06, .775), (.062, .785), (.02, .8), (.015, .825), (.004, .83)], pal.copper, at(0, -.72, 0), sides=18, rough=.002)); P.append(tube([(.12, -.72, .65), (.19, -.72, .7), (.21, -.72, .77)], [.022, .016, .012], pal.copper, sides=8)); P.append(ring(.1, .007, fe, at(0, -.72, .76, rx=90), n=14, a0=0, a1=180))
hx, hy = 1.62, -1.2                                                                             # tools on a stand
P.append(lathe([(.14, .115), (.145, .13), (.03, .15), (.014, .18), (.012, .86), (.022, .88), (.004, .92)], fe, at(hx, hy, 0), sides=12))
for k in range(3):
    a = k * 2.1 + .3; x, y = hx + math.cos(a) * .09, hy + math.sin(a) * .09; P.append(tube([(hx, hy, .8), (x, y, .8)], .007, fe, sides=5)); P.append(tube([(x, y, .84), (x + .01, y, .5), (x, y, .24)], .0075, fe, sides=6)); P.append(ring(.024, .006, pal.brass, at(x, y, .865, rx=90), n=10, sides=5))
    P.append([slab((.1, .012, .13), fe, at(x, y, .2), seed=2, cuts=(1, 0, 1), edge=.004), lathe([(.018, .13), (.05, .14), (.045, .24), (.015, .27)], pal.rope, at(x, y, 0), sides=10, rough=.006), tube([(x, y, .25), (x + .02, y, .19), (x + .05, y, .2)], .008, fe, sides=5)][k])
bx, by = -1.62, -1.24                                                                            # split logs in an iron cradle
for y in (-.18, .18): P.append(tube([(bx + math.cos(math.radians(t)) * .3, by + y, .44 - math.sin(math.radians(t)) * .3) for t in range(-10, 200, 15)], .011, fe, sides=6)); P += [tube([(bx + s * .16, by + y, .17), (bx + s * .2, by + y, .115)], .011, fe, sides=6) for s in (-1, 1)]
end = wood('end', '#b99a6c', '#6d5138', '#d6bd92').m
for i, (x, z) in enumerate(((-.1, .24), (.1, .24), (0, .33), (-.17, .37), (.17, .38), (.02, .47), (-.13, .52), (.15, .53))): r = R.uniform(.07, .09); L = R.uniform(.5, .62); P.append(tube([(bx + x, by - L / 2, z), (bx + x + .01, by, z), (bx + x, by + L / 2, z)], r, bk, seed=i, sides=8, rough=.008)); P += [lathe([(r * .9, 0), (r * .86, .006)], end, at(bx + x, by - L / 2 - .001, z, rx=90), seed=i, sides=8)]
o = join([q for q in P if q]); print('tris', tri_count(o)); reduce(o, 58000); unwrap(o, 66, .0014, weight=lambda c: .5 if c.z > 3.2 or c.y > -.25 else 1.0); bake(o, 'home_hearth', 2048, aodist=.35)
coals = glows([(ball((.055 + .02 * (k % 3), .05, .03), plain(), at(R.uniform(-.42, .42), R.uniform(-.75, -.3), .075), seed=k, seg=7), ('#ff7a28', '#d9481a', '#ffae4a')[k % 3]) for k in range(16)])
n = tri_count(o); export('home_hearth', dict(lod0=o, lod1=low_from(o, 14000, 'l1'), lod2=low_from(o, 4000, 'l2'), glow=coals), 'home_hearth', size=6); review(o, 'home_hearth', 'home_hearth', dist=.6)
