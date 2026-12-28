"""The Prism Shard: one great crystal held in a brass and iron cradle, hollowed for a seat, with a light inside that nobody put there. The builders only added the legs and the manners."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from shipyard import *
from crystal import crystalpaint, spire
S = Yard('ship_prism', 99, hull='#5794a6', hull2='#7557a6', trim='#c3b283', accent='#a05c88', dark='#322b4e'); m = S.usual(); R = S.R; a = S.add
ice = crystalpaint('ice', '#2f6f96', '#5794a6', '#94bcc4', edge='#a9c6c8').m; vio = crystalpaint('vio', '#4a3280', '#7557a6', '#9f88c4', edge='#b3a6c8').m; rose = crystalpaint('rose', '#6e3468', '#a05c88', '#c08aac', edge='#c8a9b8').m; canvas = cloth('canvas', '#9a8f86').m; gold = iron('gold', '#c79a3c', '#f6dc98', '#7a5a2c', rusty=.1, metal=.9, bump=.003).m; CORE = (.86, .74, 1.0)
E6 = [(0 + .5) / 6 * tau + k / 6 * tau for k in range(6)]; rr = [1.06, .98, 1.04, 1.0, .95, 1.08]                                              # corners seen from the front, 0 = up; a flat face on top
PR = [(-2.05, .34), (-1.7, .62), (-.7, .96), (.6, 1.0), (1.7, .86), (2.5, .60), (4.05, .03)]; skew = lambda y: (.10 * max(0, y - 1.5) ** 1.2 * .5, .06 * max(0, y - 1.5))
prof_ = lambda y: float(np.interp(y, [p[0] for p in PR], [p[1] for p in PR]))
def corner(k, y, s=1.0): r = prof_(y) * rr[k % 6] * s; sx, sz = skew(y); return Vector((sin(E6[k % 6]) * r * 1.04 + sx, y, cos(E6[k % 6]) * r * .92 + sz + .08))
def facet(k, y0, y1, mt, sl, seed, lift=0., inset=.0, thick=.14, j=0):
    """one cut face, a slab of crystal with bevelled edges; k is the side (0 on top)"""
    A, B_, C, D = corner(k - 1, y0), corner(k, y0), corner(k, y1), corner(k - 1, y1); c = (A + B_ + C + D) / 4; n = (B_ - A).cross(D - A).normalized(); n = n if n.dot(c - Vector((0, c.y, .08))) > 0 else -n; bm = bmesh.new(); top = [bm.verts.new(p + (c - p).normalized() * inset + n * lift) for p in (A, B_, C, D)]; low = [bm.verts.new(p + (c - p) * .10 - n * thick) for p in (A, B_, C, D)]
    bm.faces.new(top); bm.faces.new(low[::-1]); [bm.faces.new((top[i], low[i], low[(i + 1) % 4], top[(i + 1) % 4])) for i in range(4)]; bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); es = [e for e in bm.edges if e.calc_face_angle(0) > .5]; bmesh.ops.bevel(bm, geom=es, offset=.03, segments=2, affect='EDGES')
    q = random.Random(seed)
    for v in bm.verts: v.co += noise.noise_vector(v.co * 1.7 + Vector((seed, 0, 0))) * .018
    o = finish(bm, mt, None, seed, smooth=False); n_ = len(o.data.vertices); u = np.array([v.co.y for v in o.data.vertices]); o.data.attributes['part'].data.foreach_set('value', np.clip((u + 2.4) / 6.4 + q.uniform(-.12, .12), 0, 1).astype(np.float32)); a(o, sl); return c, n
YY = [-2.05, -1.15, -.2, .75, 1.7, 2.5]
for j in range(5):
    for k in range(6):
        if k == 0 and j in (2, 3): continue                                         # the seat
        if (k, j) in ((1, 1), (5, 1), (2, 3), (4, 3), (1, 2), (5, 2)): continue                       # openings on the light
        facet(k, YY[j], YY[j + 1], vio if (k * 2 + j) % 7 == 0 else ice, 'hull2' if (k * 2 + j) % 7 == 0 else 'hull', j * 7 + k, R.uniform(-.02, .035))
# the point: solid, six faces to a tip that sits off the middle
bm = bmesh.new(); tip = bm.verts.new(Vector((.17, 4.12, .30))); base = [bm.verts.new(corner(k, 2.5) + Vector((0, R.uniform(-.12, .16), 0))) for k in range(6)]; back = [bm.verts.new(corner(k, 2.3, .8)) for k in range(6)]; [bm.faces.new((base[k], base[(k + 1) % 6], tip)) for k in range(6)]; [bm.faces.new((back[k], back[(k + 1) % 6], base[(k + 1) % 6], base[k])) for k in range(6)]; bm.faces.new(back[::-1])
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.028, segments=2, affect='EDGES'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = finish(bm, ice, None, 5, smooth=False); u = np.array([v.co.y for v in o.data.vertices]); o.data.attributes['part'].data.foreach_set('value', np.clip((u + 2.4) / 6.4, 0, 1).astype(np.float32)); a(o, 'hull')
# the light inside, behind glass in brass frames
core = [Vector((sin(k / 6 * tau) * r, y, cos(k / 6 * tau) * r + .0)) for y, r in ((-1.5, .0), (-.4, .40), (1.3, .36), (2.3, .0)) for k in range(6)]; bm = bmesh.new(); vs = [bm.verts.new(p) for p in core]
for j in range(3):
    for k in range(6): bm.faces.new((vs[j * 6 + k], vs[j * 6 + (k + 1) % 6], vs[j * 6 + 6 + (k + 1) % 6], vs[j * 6 + 6 + k]))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); S.shine(finish(bm, S.glass, smooth=False), CORE)
for k, j in ((1, 1), (5, 1), (2, 3), (4, 3), (1, 2), (5, 2)):
    A, B_, C, D = corner(k - 1, YY[j]), corner(k, YY[j]), corner(k, YY[j + 1]), corner(k - 1, YY[j + 1]); bm = bmesh.new(); q = [bm.verts.new(p * .985) for p in (A, B_, C, D)]; bm.faces.new(q); o = finish(bm, S.glass); S.pane(o); bm = bmesh.new(); q = [bm.verts.new(p * .975) for p in (D, C, B_, A)]; bm.faces.new(q); S.pane(finish(bm, S.glass))
    for p, w in ((A, B_), (B_, C), (C, D), (D, A)): a(tube([p, w], .034, m['brass'], sides=6), 'trim')
    a(tube([(A + B_) / 2, (C + D) / 2], .02, m['brass'], sides=6), 'trim'); a(tube([(A + D) / 2, (B_ + C) / 2], .02, m['brass'], sides=6), 'trim')
# the cradle: iron keels, brass collars, claws that hold the crystal
for y, w in ((-1.15, .06), (.75, .05), (2.5, .045)):
    P_ = [corner(k, y, 1.045) for k in range(6)]; 
    for k in range(6):
        if y == .75 and k == 5: continue
        a(tube([P_[k], P_[(k + 1) % 6]], w, m['brass'], sides=8, rough=.003), 'trim'); a(ball((w * 1.7,) * 3, m['brass'], Matrix.Translation(P_[k]), seg=9), 'trim')
    a(ball((w * 1.7,) * 3, m['brass'], Matrix.Translation(P_[5]), seg=9), 'trim')
for k in (1, 2, 3, 4): a(tube([corner(k, y, 1.05) for y in (-1.9, -1.15, -.2, .75, 1.7, 2.5)], [.05, .06, .06, .055, .05, .04], m['dark'], sides=7), 'dark')
RI = 1.52
for y, r in ((-.2, RI),):
    a(tube([(sin(q) * r, y, cos(q) * r + .08) for q in np.linspace(0, tau, 49)], .05, m['brass'], sides=9, rough=.004), 'trim'); a(tube([(sin(q) * (r + .055), y, cos(q) * (r + .055) + .08) for q in np.linspace(0, tau, 49)], .02, m['copper'], sides=5))
    for k in (0, 1, 2, 3, 4, 5): c = corner(k, y, 1.03); d = Vector((c.x, 0, c.z - .08)).normalized(); e = Vector((0, y, .08)) + d * r; a(tube([c, c.lerp(e, .4), e], [.045, .03, .04], m['dark'], sides=7), 'dark'); a(ball((.07,) * 3, m['brass'], Matrix.Translation(c.lerp(e, .45)), seg=9), 'trim')
for k in range(12): q = (k + .5) / 12 * tau; (S.lamp((sin(q) * (RI + .03), -.2, cos(q) * (RI + .03) + .08), (sin(q) * .25, 1, cos(q) * .25), .06, CORE) if k % 3 == 0 else None)
# side shards in brass sockets: they are the wings
for s in (-1, 1):
    O = Vector((s * 1.12, -.55, -.02)); FL = S.part('flapL' if s < 0 else 'flapR', O); d = Vector((s * .60, -.80, -.06)).normalized(); a(spire(2.35, .36, vio, along(d, (0, 0, 1), O + d * .05), 5 + s), 'hull2', FL); a(spire(1.25, .20, rose, along(Vector((s * .82, -.52, .16)).normalized(), (0, 0, 1), O + Vector((s * .05, .20, .04))), 9 + s), 'accent', FL)
    a(lathe([(.42, .02), (.46, .16), (.40, .34), (.36, .36), (.36, .1)], m['brass'], along(d, o=O), sides=6, flat=True), 'trim', FL); a(tube([O - d * .2, O + d * .1], .10, m['dark'], sides=9), 'dark', FL)
    U = along(Vector((s * .22, -.62, .75)).normalized(), (0, 1, 0), corner(0 if s > 0 else 5, -.95) - Vector((0, 0, .06))); a(spire(1.35, .20, rose, U, 21 + s), 'accent'); a(lathe([(.22, -.02), (.25, .10), (.20, .2)], m['brass'], U, sides=6, flat=True), 'trim'); S.lamp(corner(1 if s > 0 else 4, 1.9) + Vector((s * .06, 0, 0)), (s * .5, 1, 0), .08)
U = along((0, -.70, .72), (0, 1, 0), (0, -1.45, .66)); RD = S.part('rudder', (0, -1.45, .66)); a(spire(1.55, .23, vio, U, 31), 'hull2', RD); a(lathe([(.25, -.02), (.29, .12), (.23, .24)], m['brass'], U, sides=6, flat=True), 'trim', RD)
# the seat, a bubble over it
a(lathe([(.62, -.02), (.70, .07), (.66, .16), (.56, .16)], m['dark'], at(0, .75, .88) @ Matrix.Diagonal((.86, 1.42, 1, 1)), sides=6 * 6, rough=.004), 'dark'); a(lathe([(.60, -.32), (.60, -.30), (.02, -.3)], m['wood'], at(0, .75, .92) @ Matrix.Diagonal((.86, 1.42, 1, 1)), sides=24)); S.bubble((0, .75, .94), .54, .92, .66, low=.14); S.seat((0, .55, .74), .78)
# a crack somebody filled with gold; a claw plate with too many bolts
c0 = [corner(2, 1.75, 1.0).lerp(corner(1, 1.75, 1.0), .5), corner(2, 2.0).lerp(corner(1, 2.0), .35), corner(2, 2.2).lerp(corner(1, 2.2), .55), corner(2, 2.44).lerp(corner(1, 2.44), .42)]; a(tube([p * 1.0 + Vector((.03, 0, 0)) for p in c0], [.012, .026, .022, .03], gold, sides=5)); c, w = corner(2, 1.98).lerp(corner(1, 1.98), .5), 0; S.mend((corner(4, -.75) + corner(3, -.75)) / 2 + Vector((-.06, 0, -.06)), Vector((-1, 0, -.9)), .5, .4)
# engine in a collar of claws
a(lathe([(.42, .0), (.52, .12), (.50, .3), (.36, .42), (.26, .5)], m['dark'], along((0, -1, 0), o=(0, -1.78, .08)), sides=6, flat=True), 'dark'); S.nozzle((0, -2.22, .08), r=.36, L=.54)
for k in range(6): p = corner(k, -1.75, 1.06); a(tube([p, p + Vector((0, -.25, 0)), Vector((p.x * .62, -2.15, (p.z - .08) * .62 + .08))], [.05, .045, .035], m['copper'], sides=7))
S.roll((-.42, -.72, 1.0), (.35, 1, 0), .72, .13, canvas); c = corner(1, .1).lerp(corner(2, .1), .5); S.hatch(c + Vector((.05, 0, -.03)), (1, 0, -.12), .33, m['wood'], slot=''); S.ladder(c + Vector((.10, 0, -.42)), (1, 0, 0), 1.2, .36, 5); S.aerial(corner(5, 1.95) - Vector((0, 0, .03)), ((0, 0, 0), (-.04, -.04, .36), (-.08, -.2, .74), (-.10, -.44, 1.02)), .016, CORE)
S.legs([(0, 1.45, .72), (-.62, -.85, (.98, -1, -.35)), (.62, -.85, (.98, 1, -.35))], (-.72, -.72, -.72), pad=.23, fold=(32, -138)); S.launch()
