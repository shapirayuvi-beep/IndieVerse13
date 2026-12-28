"""Ship designs, paint jobs and engine trails for the Points Shop and the hangar.
Every design is original and built in code. Forward is +Y, up is +Z; the feet stand at about z = -1.95.
build(design, paint) returns (lit GeomNode, glow GeomNode, engine position)."""
import math
import numpy as np
from panda3d.core import GeomNode, LODNode, NodePath, Point3, Quat, Vec3
from .geo import Builder, rot_x, rot_y, rot_z
from .kit import Kit
from .data import c as hexc


def P(**kw):
    return {k: hexc(v) if isinstance(v, str) else v for k, v in kw.items()}


# the colours each design comes with
FACTORY = {
    'acorn': P(hull='#efe3c8', hull2='#c46a3a', trim='#e2b04a', accent='#3f8f8a', glass='#9fe6ea', dark='#3b2f3a', glow='#ffd27a'),
    'manta': P(hull='#2f4d8a', hull2='#5fb0e8', trim='#f2f0e6', accent='#ff8a5c', glass='#bff3ff', dark='#1b2238', glow='#7ff0ff'),
    'needle': P(hull='#f4f1ea', hull2='#d8433f', trim='#2b2b35', accent='#ffcf4a', glass='#9fd8ff', dark='#202028', glow='#ff9a6b'),
    'lantern': P(hull='#c8323c', hull2='#f6d27a', trim='#3a2028', accent='#ffe7a8', glass='#ffd88a', dark='#2a1418', glow='#ffcf6b'),
    'whale': P(hull='#4a6fa8', hull2='#e8eef4', trim='#f0c060', accent='#7fd0d8', glass='#c8f4ff', dark='#243450', glow='#9ff0ff'),
    'saucer': P(hull='#c9ced6', hull2='#7a5ec8', trim='#f2c14e', accent='#6ff0c8', glass='#b8fff0', dark='#3a3f4a', glow='#8affd8'),
    'bumble': P(hull='#ffc93a', hull2='#2a2430', trim='#f6f0e0', accent='#ff8a3a', glass='#d8f6ff', dark='#2a2430', glow='#ffe08a'),
    'prism': P(hull='#8fe8ff', hull2='#b78cff', trim='#ffffff', accent='#ff9ad8', glass='#e8fbff', dark='#3a3060', glow='#c9a8ff'),
    'teapot': P(hull='#7fb8a8', hull2='#f4ead8', trim='#c88a3a', accent='#e86a5a', glass='#d8fff4', dark='#3a4a44', glow='#ffd9a0'),
}

DESIGNS = [
    # id, name, price, blurb
    ('acorn', 'Copper Acorn', 0, 'The round little ship you started with. Brass ring, three legs, a lot of heart.'),
    ('manta', 'Night Manta', 1400, 'A wide, gliding wing with twin engines and wingtip lights.'),
    ('needle', 'Comet Needle', 1800, 'Long, thin and very fast-looking. Swept fins and a racing stripe.'),
    ('lantern', 'Paper Lantern', 1600, 'A floating festival lantern with glowing panels and a golden tassel.'),
    ('whale', 'Star Whale', 2400, 'A chubby cruiser with porthole windows and a lazy tail.'),
    ('saucer', 'Moon Saucer', 1500, 'A classic disc with a glass dome and a ring of lights.'),
    ('bumble', 'Bumble Hopper', 1200, 'A striped, buzzing round ship with glass wings.'),
    ('prism', 'Prism Shard', 3000, 'A ship cut from crystal, with a glowing core you can see through.'),
    ('teapot', 'Tea Clipper', 2000, 'A porcelain teapot that learned to fly. The spout is the nose.'),
]
DESIGN = {d[0]: d for d in DESIGNS}

PAINTS = [
    # id, name, price, colours (None = the design's own)
    ('factory', 'Factory finish', 0, None),
    ('midnight', 'Midnight', 500, P(hull='#23263a', hull2='#3d4570', trim='#c9b26a', accent='#7f8cff', dark='#12131c')),
    ('sakura', 'Sakura', 600, P(hull='#f8dce4', hull2='#e88aa8', trim='#fff6f0', accent='#9a5a7a', dark='#5a3040')),
    ('mint', 'Mint Cream', 500, P(hull='#e8f6ee', hull2='#7fd8b0', trim='#3a8a6a', accent='#f6c86a', dark='#2a4a3e')),
    ('ember', 'Ember', 600, P(hull='#3a2420', hull2='#ff6a2a', trim='#ffb84a', accent='#ffe08a', dark='#1e1210')),
    ('royal', 'Royal Gold', 900, P(hull='#4a2a7a', hull2='#f0c04a', trim='#fff0b8', accent='#c88aff', dark='#22123a')),
    ('aurora', 'Aurora', 800, P(hull='#123a4a', hull2='#4af0c8', trim='#c88aff', accent='#ff8ad8', dark='#0a1a22')),
    ('snow', 'Snowfield', 500, P(hull='#f6f8fb', hull2='#bcd4ec', trim='#7a90b0', accent='#ff6a6a', dark='#4a5a70')),
]
PAINT = {p[0]: p for p in PAINTS}

TRAILS = [
    # id, name, price, (outer, inner) flame colours
    ('classic', 'Campfire flame', 0, ((1.0, 0.62, 0.25), (1.0, 0.92, 0.6))),
    ('ion', 'Ion blue', 400, ((0.3, 0.65, 1.0), (0.85, 0.97, 1.0))),
    ('rose', 'Rose petal', 400, ((1.0, 0.4, 0.65), (1.0, 0.85, 0.92))),
    ('emerald', 'Emerald', 400, ((0.25, 0.95, 0.5), (0.85, 1.0, 0.85))),
    ('violet', 'Nebula violet', 500, ((0.62, 0.35, 1.0), (0.95, 0.85, 1.0))),
    ('gold', 'Gold dust', 700, ((1.0, 0.8, 0.2), (1.0, 1.0, 0.8))),
]
TRAIL = {t[0]: t for t in TRAILS}


def palette(design, paint='factory'):
    pal = dict(FACTORY[design])
    over = PAINT.get(paint, PAINTS[0])[3]
    if over:
        pal.update(over)
    return pal


# the Blender ships (stage R7). mouths: the middle of each engine's mouth and how wide it is; lights: wing and tail lamps (which moving part they sit on, where);
# moves: part -> (what it does, how far in degrees). See Moving.
NEW = {
    'acorn': dict(mouths=[((0, -2.62, 0), 0.46)], lights=[('flapR', (2.62, -1.85, -0.08)), ('rudder', (0, -1.9, 2.25))], moves={'flapL': ('aileron', 11), 'flapR': ('aileron', 11), 'rudder': ('rudder', 14), 'aerial': ('whip', 7)}),
    'manta': dict(mouths=[((-0.98, -2.12, 0.22), 0.31), ((0.98, -2.12, 0.22), 0.31)], lights=[(None, (3.95, 0.25, 0.46)), ('tail', (-0.03, -4.12, 0.55))],
                  moves={'flapL': ('aileron', 15), 'flapR': ('aileron', 15), 'rudder': ('rudder', 13), 'tail': ('sway', 9), 'aerial': ('whip', 8)}),
    'needle': dict(mouths=[((0, -3.38, 0), 0.44)], lights=[('flapR', (2.42, -2.7, -0.32)), ('rudder', (0, -2.9, 1.98))], moves={'flapL': ('aileron', 9), 'flapR': ('aileron', 9), 'rudder': ('rudder', 9), 'aerial': ('whip', 8)}),
    'lantern': dict(mouths=[((0, -2.32, -0.22), 0.38)], lights=[('flapR', (2.55, -1.15, 0.0)), (None, (0, 0, 2.98))], moves={'flapL': ('paddle', 9), 'flapR': ('paddle', 9), 'tassel': ('swing', 12), 'aerial': ('whip', 8)}),
    'whale': dict(mouths=[((0, -2.88, -0.42), 0.36)], lights=[('flapR', (2.7, 0.2, -1.05)), ('tail', (0, -3.6, 0.75))], moves={'flapL': ('paddle', 12), 'flapR': ('paddle', 12), 'tail': ('beat', 11), 'aerial': ('whip', 8)}),
    'saucer': dict(mouths=[((0, -0.77, -0.92), 0.34)], lights=[(None, (3.12, 0, 0.02)), ('rudder', (0, -2.95, 1.1))], moves={'rudder': ('rudder', 16), 'aerial': ('whip', 8)}),
    'bumble': dict(mouths=[((0, -2.46, 0), 0.36)], lights=[('flapR', (2.6, -0.2, 2.5)), (None, (0, -1.6, 1.1))],
                   moves={'flapL': ('flutter', 13), 'flapR': ('flutter', 13), 'hindL': ('flutter', -10), 'hindR': ('flutter', -10), 'feelerL': ('whip', 9), 'feelerR': ('whip', 9)}),
    'prism': dict(mouths=[((0, -2.76, 0.08), 0.36)], lights=[('flapR', (2.5, -2.4, -0.15)), ('rudder', (0, -2.5, 1.76))], moves={'flapL': ('aileron', 8), 'flapR': ('aileron', 8), 'rudder': ('rudder', 7), 'aerial': ('whip', 7)}),
    'teapot': dict(mouths=[((0, -0.88, -1.46), 0.29)], lights=[('flapR', (3.05, -1.35, -0.55)), ('rudder', (0, -2.05, 2.46))], moves={'flapL': ('aileron', 14), 'flapR': ('aileron', 14), 'rudder': ('rudder', 15), 'tag': ('swing', 14), 'aerial': ('whip', 8)}),
}


def model(design):
    """the Blender model of a design, or None when the new look is off or its files are missing"""
    from . import assets3d
    return assets3d.load('ship_' + design) if assets3d.on() and design in NEW else None


def build(design='acorn', paint='factory', far=0.0):
    """far: metres from which a much lighter ship is drawn (the shop floor); 0 = never"""
    if design not in FACTORY:
        design = 'acorn'
    src = model(design)
    if src is not None:
        from . import assets3d
        n = src.copyTo(NodePath('ship')); n.setTag('design', design); own = PAINT[paint][3] if paint in PAINT else None
        for k in ('mask', *('base_' + c for c in assets3d.PAINTED)):
            if src.getTag(k): n.setTag(k, src.getTag(k))
        light = n.find('**/far;+h'); light = None if light.isEmpty() else light
        if own:
            assets3d.paint(n, {s: hexc(c) if isinstance(c, str) else c for s, c in own.items()})
        _gather(n, src, not own)
        if light is not None and far and not own:
            lod = LODNode('ship-lod'); top = NodePath(lod); inner = top.attachNewNode('near'); inner.node().stealChildren(n.node()); light.show(); light.reparentTo(top); lod.addSwitch(far, 0); lod.addSwitch(1000, far); top.reparentTo(n)
        elif light is not None:
            light.removeNode()
        m = NEW[design]['mouths']; return n.node(), GeomNode('ship-glow'), tuple(sum(p[0][i] for p in m) / len(m) for i in range(3))
    b, gl = Builder(), Builder()
    k = Kit(b, gl, rng=np.random.default_rng(sum(map(ord, design))))
    pal = palette(design, paint)
    eng = globals()['_' + design](k, pal)
    if design != 'acorn':
        _explorer_bits(k, pal, b)
    return b.node('ship-' + design), gl.node('ship-glow-' + design), eng


# ---------------------------------------------------------------- shared bits
def _legs(k, pal, pts, top=-1.0, foot=-1.95):
    for (x, y) in pts:
        k.cyl(x, y, foot, 0.08, top - foot, pal['dark'], n=6)
        k.cyl(x, y, foot - 0.05, 0.3, 0.1, pal['dark'], n=8)


def _bell(k, pal, x, y, z, r=0.45):
    k.cyl(x, y, z, r, 0.55, pal['dark'], n=12, r2=r * 0.7, R=rot_x(math.radians(90)))
    k.ring(x, y - 0.55, z, r * 1.02, 0.05, pal['trim'], R=rot_x(math.radians(90)))
    k.cyl(x, y - 0.5, z, r * 0.6, 0.05, pal['glow'], n=10, R=rot_x(math.radians(90)), glow=True)


def _xlathe(k, pal, prof, cols, n=16, sz=1.0, z=0.0):
    """revolve a profile (radius, y) around the forward axis, colouring bands"""
    from .kit import lathe_z
    v, f = lathe_z([(r, y) for (r, y) in prof], n)
    V = np.array(v); V[:, [1, 2]] = V[:, [2, 1]]; V[:, 2] *= sz; V[:, 2] += z
    for i, face in enumerate(f):
        band = min(i // n, len(prof) - 2)
        col = cols[band % len(cols)] if band < len(prof) - 1 else cols[0]
        k.mesh(V, [face], col, fix=False)


# ---------------------------------------------------------------- designs
def _acorn(k, pal):
    prof = [(0.0, -2.2), (0.9, -2.15), (1.35, -1.6), (1.55, -0.6), (1.5, 0.4), (1.25, 1.3), (0.8, 2.1), (0.0, 2.5)]
    _xlathe(k, pal, prof, [pal['hull'], pal['hull2'], pal['hull'], pal['hull'], pal['hull2'], pal['hull'], pal['hull']], 16, 0.82)
    k.dome(0, 0.6, 0.9, 0.95, pal['glass'], squash=0.7, full=True)
    k.ring(0, -0.3, 0.05, 1.95, 0.12, pal['trim'], n=32, R=rot_x(math.radians(8)))
    for s in (-1, 1):
        k.mesh([(s * 1.3, -1.4, -0.1), (s * 2.6, -2.2, -0.5), (s * 2.5, -2.6, -0.4), (s * 1.3, -2.1, 0.1)], [(0, 1, 2, 3)], pal['accent'], fix=False)
        k.mesh([(s * 1.3, -1.4, -0.1), (s * 2.6, -2.2, -0.5), (s * 2.5, -2.6, -0.4), (s * 1.3, -2.1, 0.1)], [(3, 2, 1, 0)], pal['accent'], fix=False)
    k.mesh([(0, -1.6, 0.9), (0, -2.6, 2.1), (0, -2.9, 2.0), (0, -2.4, 0.8)], [(0, 1, 2, 3)], pal['accent'], fix=False)
    k.mesh([(0, -1.6, 0.9), (0, -2.6, 2.1), (0, -2.9, 2.0), (0, -2.4, 0.8)], [(3, 2, 1, 0)], pal['accent'], fix=False)
    _legs(k, pal, [(math.cos(math.radians(a)) * 1.1, math.sin(math.radians(a)) * 1.1 - 0.2) for a in (90, 210, 330)])
    _bell(k, pal, 0, -2.1, 0)
    for a in range(0, 360, 45):
        r = math.radians(a)
        k.gem(math.cos(r) * 1.95, -0.3, math.sin(r) * 1.95 * 0.98 + 0.05, 0.07, 0.14, pal['glow'], glow=True)
    _explorer_kit(k, pal)
    return (0, -2.6, 0)


def _explorer_bits(k, pal, b):
    """the practical touches for every other design, placed from the hull's own size: a small antenna and dish on
    top toward the back, two side lamps and a landing light underneath"""
    P = np.concatenate([p.reshape(-1, 3) for p in b.P])
    lo, hi = P.min(axis=0), P.max(axis=0)
    metal = tuple(min(1.0, c * 0.9 + 0.08) for c in pal['dark'])
    # the top of the hull a third of the way back
    y = lo[1] + (hi[1] - lo[1]) * 0.35
    near = P[np.abs(P[:, 1] - y) < (hi[1] - lo[1]) * 0.12]
    top = near[:, 2].max() if len(near) else hi[2]
    k.cyl(0.25, y, top - 0.1, 0.04, 0.8, metal, n=5, R=rot_x(-0.3))
    d = k.sub(0.25, y - 0.22, top + 0.62, rot_x(-1.0))
    d.lathe(0, 0, 0, [(0.03, 0.0), (0.2, 0.06), (0.32, 0.15), (0.34, 0.17)], pal['trim'], n=12)
    d.ball(0, 0, 0.22, 0.035, (1.0, 0.45, 0.3), glow=True)
    # side lamps at the widest point, a landing light at the bottom middle
    mid = P[np.abs(P[:, 1] - (lo[1] + hi[1]) / 2) < (hi[1] - lo[1]) * 0.2]
    w = np.abs(mid[:, 0]).max() if len(mid) else hi[0]
    for sx in (-1, 1):
        k.cyl(sx * (w + 0.02), (lo[1] + hi[1]) / 2 + 0.3, 0.0, 0.09, 0.05, (1.0, 0.92, 0.7), n=8, R=rot_y(sx * math.pi / 2), glow=True)
    cy = (lo[1] + hi[1]) / 2 + 0.3
    belly = P[(np.abs(P[:, 0]) < 0.5) & (np.abs(P[:, 1] - cy) < 0.6)]
    bot = belly[:, 2].min() if len(belly) else P[:, 2].min()
    k.cyl(0, cy, bot - 0.06, 0.15, 0.05, (1.0, 0.95, 0.8), n=10, glow=True)


def _explorer_kit(k, pal):
    """the little practical things of a well-travelled exploration ship: a bent antenna with a small dish, a
    strapped cargo pack, a row of rivets, two side lamps, a landing light underneath and a boarding ladder"""
    metal = tuple(min(1.0, c * 0.9 + 0.08) for c in pal['dark'])
    k.cyl(-0.55, -0.9, 1.05, 0.05, 1.1, metal, n=5, R=rot_x(-0.35) @ rot_y(-0.2))
    d = k.sub(-0.68, -1.3, 2.05, rot_x(-1.1) @ rot_y(-0.3))
    d.lathe(0, 0, 0, [(0.03, 0.0), (0.26, 0.07), (0.42, 0.18), (0.44, 0.21)], pal['trim'], n=12)
    d.cyl(0, 0, 0, 0.02, 0.28, metal, n=4)
    d.ball(0, 0, 0.3, 0.04, (1.0, 0.45, 0.3), glow=True)
    # cargo pack on the back, held by two straps
    k.box(0.0, -1.5, 0.85, 0.9, 0.5, 0.5, (0.56, 0.42, 0.28), R=rot_x(0.5), jit=0.04)
    for x in (-0.25, 0.25):
        k.box(x, -1.5, 0.82, 0.07, 0.56, 0.58, (0.3, 0.22, 0.15), R=rot_x(0.5))
    # rivets along the brass ring
    for i in range(24):
        a = i / 24 * math.tau
        k.ball(math.cos(a) * 1.55, 0.25, math.sin(a) * 1.55 * 0.82 + 0.05, 0.045, pal['trim'], level=0)
    # side lamps and a landing light
    for sx in (-1, 1):
        k.cyl(sx * 1.42, 0.9, -0.2, 0.14, 0.12, metal, n=8, R=rot_y(sx * math.pi / 2))
        k.cyl(sx * 1.54, 0.9, -0.2, 0.1, 0.04, (1.0, 0.92, 0.7), n=8, R=rot_y(sx * math.pi / 2), glow=True)
    k.cyl(0, 0.5, -1.3, 0.22, 0.08, metal, n=10)
    k.cyl(0, 0.5, -1.36, 0.16, 0.04, (1.0, 0.95, 0.8), n=10, glow=True)
    # a little boarding ladder down the front leg
    lx, ly = math.cos(math.radians(90)) * 1.1, math.sin(math.radians(90)) * 1.1 - 0.2
    for z in (-1.75, -1.5, -1.25):
        k.box(lx + 0.18, ly, z, 0.28, 0.05, 0.04, metal)
    k.cyl(lx + 0.32, ly, -1.95, 0.025, 0.9, metal, n=4)


def _manta(k, pal):
    # a flat wing: diamond-ish outline, thick in the middle
    W = [(0, 2.6), (1.3, 1.0), (3.6, -0.6), (3.9, -1.3), (1.6, -1.2), (0.9, -2.2), (0, -1.9)]
    top, bot = 0.45, -0.25
    for s in (-1, 1):
        pts = [(s * x, y) for (x, y) in W]
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            hz0 = top * (1 - abs(x0) / 4.2) + 0.03; hz1 = top * (1 - abs(x1) / 4.2) + 0.03
            bz0 = bot * (1 - abs(x0) / 4.2) - 0.03; bz1 = bot * (1 - abs(x1) / 4.2) - 0.03
            col = pal['hull'] if abs(x0) + abs(x1) < 4.4 else pal['hull2']
            k.mesh([(0, y0 * 0 + 0.3, top + 0.05), (x0, y0, hz0), (x1, y1, hz1)], [(0, 1, 2)] if s > 0 else [(0, 2, 1)], col, fix=False)
            k.mesh([(0, 0.3, bot - 0.05), (x1, y1, bz1), (x0, y0, bz0)], [(0, 1, 2)] if s > 0 else [(0, 2, 1)], pal['dark'], fix=False)
            k.mesh([(x0, y0, hz0), (x0, y0, bz0), (x1, y1, bz1), (x1, y1, hz1)], [(0, 1, 2, 3)] if s > 0 else [(3, 2, 1, 0)], pal['hull2'], fix=False)
        # wingtip light and stripe
        k.gem(s * 3.85, -1.0, 0.0, 0.12, 0.3, pal['accent'], glow=True)
        k.box(s * 2.2, -0.45, 0.2, 2.2, 0.16, 0.05, pal['trim'], R=rot_z(s * -0.62))
        # engine pod
        k.cyl(s * 0.95, 0.7, 0.05, 0.3, 2.4, pal['hull2'], n=12, r2=0.38, R=rot_x(math.radians(90)))
        k.cyl(s * 0.95, -1.8, 0.05, 0.3, 0.12, pal['glow'], n=10, R=rot_x(math.radians(90)), glow=True)
    k.dome(0, 0.7, 0.45, 0.75, pal['glass'], squash=0.55, full=True)
    k.ring(0, 0.7, 0.42, 0.78, 0.06, pal['trim'], n=24)
    k.mesh([(0, -0.6, 0.4), (0, -2.0, 1.5), (0, -2.4, 1.45), (0, -1.9, 0.35)], [(0, 1, 2, 3)], pal['accent'], fix=False)
    k.mesh([(0, -0.6, 0.4), (0, -2.0, 1.5), (0, -2.4, 1.45), (0, -1.9, 0.35)], [(3, 2, 1, 0)], pal['accent'], fix=False)
    _legs(k, pal, [(0, 1.3), (-1.6, -0.9), (1.6, -0.9)], top=-0.2)
    return (0, -2.2, 0.05)


def _needle(k, pal):
    prof = [(0.0, -2.9), (0.5, -2.85), (0.62, -2.0), (0.66, -0.5), (0.6, 1.0), (0.42, 2.4), (0.16, 3.6), (0.0, 4.1)]
    _xlathe(k, pal, prof, [pal['hull'], pal['hull'], pal['hull2'], pal['hull'], pal['hull'], pal['hull2'], pal['hull']], 12, 1.0, 0.0)
    k.dome(0, 1.2, 0.45, 0.48, pal['glass'], squash=0.6, full=True)
    k.box(0, 1.2, 0.42, 0.2, 1.6, 0.05, pal['glass'])
    for s in (-1, 1):
        k.mesh([(s * 0.5, -0.4, 0), (s * 2.4, -2.4, -0.25), (s * 2.5, -2.95, -0.25), (s * 0.55, -2.3, 0)], [(0, 1, 2, 3)], pal['hull2'], fix=False)
        k.mesh([(s * 0.5, -0.4, 0), (s * 2.4, -2.4, -0.25), (s * 2.5, -2.95, -0.25), (s * 0.55, -2.3, 0)], [(3, 2, 1, 0)], pal['hull2'], fix=False)
        k.gem(s * 2.45, -2.7, -0.2, 0.09, 0.22, pal['accent'], glow=True)
        k.mesh([(s * 0.4, 1.4, 0), (s * 1.1, 0.5, -0.05), (s * 0.45, 0.2, 0)], [(0, 1, 2)], pal['trim'], fix=False)
        k.mesh([(s * 0.4, 1.4, 0), (s * 1.1, 0.5, -0.05), (s * 0.45, 0.2, 0)], [(2, 1, 0)], pal['trim'], fix=False)
    k.mesh([(0, -1.2, 0.5), (0, -2.6, 1.9), (0, -3.0, 1.85), (0, -2.7, 0.45)], [(0, 1, 2, 3)], pal['trim'], fix=False)
    k.mesh([(0, -1.2, 0.5), (0, -2.6, 1.9), (0, -3.0, 1.85), (0, -2.7, 0.45)], [(3, 2, 1, 0)], pal['trim'], fix=False)
    k.ring(0, -1.6, 0, 1.05, 0.06, pal['accent'], n=28, R=rot_x(math.radians(90)))
    k.box(0, 0.6, 0.6, 0.12, 3.0, 0.05, pal['hull2'])
    _legs(k, pal, [(0, 1.8), (-1.0, -1.5), (1.0, -1.5)], top=-0.4)
    _bell(k, pal, 0, -2.85, 0, 0.42)
    return (0, -3.3, 0)


def _lantern(k, pal):
    # ribbed paper body standing upright-ish, flying forward
    ribs = 12
    for i in range(ribs):
        a0 = i / ribs * math.tau; a1 = (i + 1) / ribs * math.tau
        prof = [(0.55, -1.4), (1.3, -0.9), (1.55, 0.0), (1.3, 0.9), (0.55, 1.4)]
        for j in range(len(prof) - 1):
            (r0, z0), (r1, z1) = prof[j], prof[j + 1]
            q = [(r0 * math.cos(a0), r0 * math.sin(a0) * 0.0 + r0 * math.sin(a0), z0), (r0 * math.cos(a1), r0 * math.sin(a1), z0),
                 (r1 * math.cos(a1), r1 * math.sin(a1), z1), (r1 * math.cos(a0), r1 * math.sin(a0), z1)]
            col = pal['hull'] if (i + j) % 2 else pal['glow']
            k.mesh(q, [(0, 1, 2, 3)], col, glow=(col is pal['glow']), fix=False)
        x, y = 1.56 * math.cos(a0), 1.56 * math.sin(a0)
        k.box(x, y, -0.95, 0.06, 0.06, 1.9, pal['trim'], R=rot_z(a0))
    k.cyl(0, 0, -1.55, 0.7, 0.2, pal['trim'], n=12)
    k.cyl(0, 0, 1.38, 0.62, 0.22, pal['trim'], n=12)
    k.cone(0, 0, 1.58, 1.0, 0.6, pal['hull2'], n=8)
    k.ball(0, 0, 2.25, 0.18, pal['hull2'], level=1)
    # a little glass nose window and side fins like ribbons
    k.dome(0, 1.45, 0.2, 0.45, pal['glass'], squash=0.8, full=True)
    for s in (-1, 1):
        k.mesh([(s * 1.45, -0.3, 0.3), (s * 2.4, -1.3, 0.9), (s * 2.3, -1.6, 0.2), (s * 1.45, -0.8, -0.3)], [(0, 1, 2, 3)], pal['hull2'], fix=False)
        k.mesh([(s * 1.45, -0.3, 0.3), (s * 2.4, -1.3, 0.9), (s * 2.3, -1.6, 0.2), (s * 1.45, -0.8, -0.3)], [(3, 2, 1, 0)], pal['hull2'], fix=False)
    # tassel
    k.cyl(0, 0, -1.95, 0.04, 0.4, pal['hull2'], n=5)
    k.cone(0, 0, -1.95, 0.22, 0.01, pal['hull2'], n=8)
    _legs(k, pal, [(math.cos(math.radians(a)) * 0.9, math.sin(math.radians(a)) * 0.9) for a in (90, 210, 330)], top=-1.5)
    _bell(k, pal, 0, -1.4, -0.2, 0.36)
    return (0, -1.95, -0.2)


def _whale(k, pal):
    prof = [(0.0, -2.4), (0.8, -2.2), (1.45, -1.4), (1.75, -0.2), (1.7, 0.9), (1.4, 1.9), (0.9, 2.6), (0.0, 2.9)]
    from .kit import lathe_z
    v, f = lathe_z(prof, 18)
    V = np.array(v); V[:, [1, 2]] = V[:, [2, 1]]
    V[:, 2] *= 0.9
    belly = V[:, 2] < -0.25
    for i, face in enumerate(f):
        zc = np.mean([V[j][2] for j in face])
        k.mesh(V, [face], pal['hull2'] if zc < -0.35 else pal['hull'], fix=False)
    # tail flukes
    for s in (-1, 1):
        k.mesh([(0, -2.2, 0.2), (s * 1.9, -3.4, 0.55), (s * 1.6, -3.7, 0.4), (0, -2.9, 0.25)], [(0, 1, 2, 3)], pal['hull'], fix=False)
        k.mesh([(0, -2.2, 0.2), (s * 1.9, -3.4, 0.55), (s * 1.6, -3.7, 0.4), (0, -2.9, 0.25)], [(3, 2, 1, 0)], pal['hull'], fix=False)
        # side fins
        k.mesh([(s * 1.55, 0.6, -0.5), (s * 2.6, -0.2, -1.1), (s * 2.4, -0.7, -1.0), (s * 1.6, -0.2, -0.6)], [(0, 1, 2, 3)], pal['hull'], fix=False)
        k.mesh([(s * 1.55, 0.6, -0.5), (s * 2.6, -0.2, -1.1), (s * 2.4, -0.7, -1.0), (s * 1.6, -0.2, -0.6)], [(3, 2, 1, 0)], pal['hull'], fix=False)
        # portholes
        for j, yy in enumerate((1.2, 0.2, -0.8)):
            k.cyl(s * 1.66, yy, 0.25, 0.26, 0.12, pal['trim'], n=12, R=rot_y(s * math.pi / 2) if s > 0 else rot_y(-math.pi / 2))
            k.cyl(s * 1.72, yy, 0.25, 0.19, 0.08, pal['glass'], n=12, R=rot_y(s * math.pi / 2), glow=True)
    k.dome(0, 1.7, 1.05, 0.7, pal['glass'], squash=0.6, full=True)
    # a little spout plume
    k.cyl(0, 0.4, 1.4, 0.12, 0.35, pal['trim'], n=8)
    for i in range(4):
        a = i / 4 * math.tau
        k.ball(math.cos(a) * 0.25, 0.4 + math.sin(a) * 0.25, 1.95 + i * 0.05, 0.16, pal['accent'], level=1, seed=i)
    k.ring(0, 0, -0.1, 1.8, 0.07, pal['trim'], n=32)
    _legs(k, pal, [(0, 1.4), (-1.1, -1.0), (1.1, -1.0)], top=-1.2)
    _bell(k, pal, 0, -2.3, -0.1, 0.4)
    return (0, -2.8, -0.1)


def _saucer(k, pal):
    k.lathe(0, 0, 0, [(0.0, -0.55), (1.2, -0.5), (2.6, -0.2), (3.0, 0.05), (2.6, 0.3), (1.4, 0.5), (0.0, 0.55)], pal['hull'], n=28)
    k.lathe(0, 0, 0, [(2.95, -0.04), (3.05, 0.0), (3.05, 0.1), (2.95, 0.14)], pal['hull2'], n=28)
    k.dome(0, 0, 0.45, 1.15, pal['glass'], squash=0.7, full=True)
    k.ring(0, 0, 0.5, 1.18, 0.07, pal['trim'], n=28)
    for i in range(16):
        a = i / 16 * math.tau
        k.gem(math.cos(a) * 2.85, math.sin(a) * 2.85, 0.05, 0.1, 0.2, pal['accent'] if i % 2 else pal['glow'], glow=True)
    k.lathe(0, 0, -0.55, [(0.0, -0.25), (0.8, -0.2), (1.0, 0.0)], pal['hull2'], n=20)
    k.cyl(0, 0, -0.85, 0.5, 0.1, pal['glow'], n=16, glow=True)
    k.box(0, 1.2, 0.48, 0.3, 0.8, 0.05, pal['trim'])
    k.cyl(0.0, 0.2, 1.2, 0.03, 0.5, pal['dark'], n=5)
    k.ball(0.0, 0.2, 1.75, 0.08, pal['accent'], glow=True)
    _legs(k, pal, [(math.cos(math.radians(a)) * 1.8, math.sin(math.radians(a)) * 1.8) for a in (90, 210, 330)], top=-0.4)
    return (0, -0.2, -0.95)


def _bumble(k, pal):
    prof = [(0.0, -1.9), (0.7, -1.8), (1.25, -1.2), (1.45, -0.3), (1.4, 0.6), (1.1, 1.4), (0.6, 1.9), (0.0, 2.1)]
    _xlathe(k, pal, prof, [pal['hull'], pal['hull2'], pal['hull'], pal['hull2'], pal['hull'], pal['hull'], pal['hull']], 16, 0.92)
    k.dome(0, 1.1, 0.6, 0.75, pal['glass'], squash=0.7, full=True)
    for s in (-1, 1):
        for (yy, sc) in ((0.2, 1.0), (-0.6, 0.75)):
            v = [(s * 0.6, yy, 1.0), (s * (0.6 + 2.2 * sc), yy - 0.6 * sc, 2.1 * sc + 0.6), (s * (0.6 + 2.6 * sc), yy - 1.2 * sc, 1.6 * sc + 0.5), (s * 0.7, yy - 0.5, 0.95)]
            k.mesh(v, [(0, 1, 2, 3)], pal['glass'], glow=True, fix=False)
            k.mesh(v, [(3, 2, 1, 0)], pal['glass'], glow=True, fix=False)
        k.cyl(s * 0.35, 1.9, 0.9, 0.03, 0.8, pal['dark'], n=5, R=rot_y(s * 0.4))
        k.ball(s * 0.65, 1.95, 1.62, 0.12, pal['accent'], glow=True)
    k.cone(0, -1.9, 0, 0.3, 0.7, pal['dark'], n=8, R=rot_x(math.radians(-90)))
    _legs(k, pal, [(0, 1.0), (-0.9, -0.8), (0.9, -0.8)], top=-1.1)
    return (0, -2.5, 0)


def _prism(k, pal):
    # a long faceted crystal: two pyramids joined, with side shards
    def shard(x, y, z, L, r, col, R=None, glow=False):
        n = 6
        v = [(0, L * 0.6, 0), (0, -L * 0.4, 0)]
        for i in range(n):
            a = i / n * math.tau
            v.append((r * math.cos(a), 0, r * math.sin(a)))
        f = []
        for i in range(n):
            a, b = 2 + i, 2 + (i + 1) % n
            f.append((0, b, a)); f.append((1, a, b))
        k.mesh(v, f, col, x, y, z, R, glow, fix=True)
    shard(0, 0.3, 0.1, 6.0, 1.0, pal['hull'])
    shard(0, 0.3, 0.1, 3.0, 0.45, pal['glow'], glow=True)
    for s in (-1, 1):
        shard(s * 1.2, -0.8, -0.1, 3.2, 0.45, pal['hull2'], R=rot_z(s * 0.35))
        shard(s * 0.7, -0.4, 0.8, 2.0, 0.28, pal['accent'], R=rot_z(s * 0.2) @ rot_x(0.3))
        k.gem(s * 1.9, -1.5, -0.1, 0.1, 0.3, pal['glow'], glow=True)
    k.ring(0, -0.2, 0.1, 1.5, 0.05, pal['trim'], n=24, R=rot_x(math.radians(90)))
    k.ring(0, 0.8, 0.1, 1.15, 0.04, pal['trim'], n=24, R=rot_x(math.radians(90)))
    _legs(k, pal, [(0, 1.5), (-1.0, -0.9), (1.0, -0.9)], top=-0.6)
    return (0, -2.2, 0.1)


def _teapot(k, pal):
    k.lathe(0, 0, -1.2, [(0.0, 0.0), (1.1, 0.0), (1.55, 0.35), (1.8, 1.0), (1.7, 1.7), (1.2, 2.2), (0.6, 2.35), (0.0, 2.35)], pal['hull'], n=20)
    k.ring(0, 0, -0.1, 1.82, 0.08, pal['trim'], n=28)
    k.ring(0, 0, 0.75, 1.62, 0.07, pal['trim'], n=28)
    k.dome(0, 0, 1.15, 0.85, pal['glass'], squash=0.55, full=True)
    k.cyl(0, 0, 1.0, 0.95, 0.18, pal['hull2'], n=20)
    k.ball(0, 0, 1.75, 0.16, pal['accent'], level=1)
    # spout = nose (forward), handle = tail fin (back)
    for i in range(6):
        t = i / 5
        k.cyl(0, 1.6 + t * 1.3, -0.1 + t * 0.9, 0.36 - t * 0.18, 0.32, pal['hull'], n=10, R=rot_x(math.radians(-60 + t * 20)))
    k.cyl(0, 2.95, 0.85, 0.2, 0.12, pal['trim'], n=10, R=rot_x(math.radians(-40)))
    k.ring(0, -1.9, 0.4, 0.75, 0.13, pal['hull2'], n=20, m=6, R=rot_y(math.pi / 2))
    # painted flowers on the sides
    for s in (-1, 1):
        for j in range(5):
            a = j / 5 * math.tau
            k.ball(s * 1.74, 0.2 + math.cos(a) * 0.22, 0.35 + math.sin(a) * 0.22, 0.13, pal['accent'], level=1, squash=0.5, seed=j)
        k.ball(s * 1.78, 0.2, 0.35, 0.1, pal['trim'], level=1)
        k.mesh([(s * 1.6, -0.6, -0.4), (s * 2.6, -1.4, -0.7), (s * 2.5, -1.8, -0.55), (s * 1.6, -1.2, -0.3)], [(0, 1, 2, 3)], pal['hull2'], fix=False)
        k.mesh([(s * 1.6, -0.6, -0.4), (s * 2.6, -1.4, -0.7), (s * 2.5, -1.8, -0.55), (s * 1.6, -1.2, -0.3)], [(3, 2, 1, 0)], pal['hull2'], fix=False)
    _legs(k, pal, [(math.cos(math.radians(a)) * 1.0, math.sin(math.radians(a)) * 1.0) for a in (90, 210, 330)], top=-1.2)
    k.cyl(0, 0, -1.35, 0.55, 0.15, pal['glow'], n=14, glow=True)
    return (0, -0.4, -1.5)


def _gather(n, src, plain):
    """hang everything that belongs to one moving part under one node called move_<name>, with the shin of a leg on its thigh. plain: no paint job, so pieces with the same images can be drawn in one go"""
    names = {c.getName()[5:].split('.')[0]: c.getPos(n) for c in n.findAllMatches('**/part_*')}
    for name, pos in names.items():
        g = n.attachNewNode('move_' + name); g.setPos(pos); body = g.attachNewNode('body')
        for c in [*n.findAllMatches(f'**/part_{name}'), *n.findAllMatches(f'**/part_{name}.*')]:
            c.reparentTo(body); c.setPos(0, 0, 0)
        if plain:
            body.flattenStrong()                                   # (not the node that moves: flattening would take its place away)
        for c in [*n.findAllMatches(f'**/glow_{name}'), *n.findAllMatches(f'**/glass_{name}')]:
            c.reparentTo(g); c.setPos(0, 0, 0)
        for t in ('fold_', 'axis_'):
            if src.getTag(t + name): g.setTag(t[:-1], src.getTag(t + name))
    for name in names:
        if name.startswith('shin'):
            n.find('**/move_' + name).wrtReparentTo(n.find('**/move_leg' + name[4:]))


class Moving:
    """the moving parts of a placed Blender ship: legs that fold, engines that point, flaps, rudders, tails, wings, aerials. pose() is called every frame"""

    def __init__(self, n, design):
        self.moves = NEW[design]['moves']; self.parts = {}; self.down = 1.0; self.whip = self.whip_v = self.nod = self.nod_v = 0.0; self.turn = self.climb = 0.0
        for c in n.findAllMatches('**/move_*'):
            ax = c.getTag('axis'); self.parts[c.getName()[5:]] = (c, Vec3(*[float(v) for v in ax.split()]) if ax else None, float(c.getTag('fold') or 0))

    def legs(self, k):
        """k = 1: standing, 0: folded up. The feet come in first, then the knees go up"""
        self.down = k; a = 1 - k; shin = min(1.0, a * 1.5); shin = shin * shin * (3 - 2 * shin); hip = max(0.0, a * 1.5 - 0.5); hip = hip * hip * (3 - 2 * hip); q = Quat()
        for name, (c, ax, fold) in self.parts.items():
            if ax is not None:
                q.setFromAxisAngle(-fold * (hip if name.startswith('leg') else shin), ax); c.setQuat(q)
            elif name == 'ladder':
                c.setSz(0.10 + 0.90 * k)                            # rolled up for the flight

    def pose(self, dt, t, down, turn, climb, push, power):
        """down: legs wanted; turn, climb: degrees a second; push: how hard the ship speeds up; power: size of the flame"""
        want = 1.0 if down else 0.0
        if self.down != want:
            self.legs(max(0.0, min(1.0, self.down + (dt / 1.1 if want else -dt / 1.5))))
        e = 1 - math.exp(-5 * dt); self.turn += (max(-1.0, min(1.0, turn / 55)) - self.turn) * e; self.climb += (max(-1.0, min(1.0, climb / 55)) - self.climb) * e; T, C = self.turn, self.climb
        for _ in range(3):                                          # two soft springs: whips bend back when the ship speeds up and to the side when it turns
            h = min(dt, 0.05) / 3
            self.whip_v += (-90 * (self.whip - max(-1.0, min(1.0, push * 0.03)) - 0.12 * power * math.sin(t * 7.3)) - 3.2 * self.whip_v) * h; self.whip += self.whip_v * h
            self.nod_v += (-60 * (self.nod + T) - 3.0 * self.nod_v) * h; self.nod += self.nod_v * h
        calm = 0.35 + 0.65 * min(1.0, power)
        for name, (c, ax, _) in self.parts.items():
            if name.startswith('nozzle'):
                c.setHpr(-9 * T + 0.5 * math.sin(t * 3.1) * power, 8 * C, 0)
            elif name in self.moves:
                kind, k = self.moves[name]; s = -1 if name.endswith('L') else 1
                if kind == 'aileron': c.setP(k * (C * 0.7 + T * s) + 0.8 * math.sin(t * 1.7 + s) * power)
                elif kind == 'rudder': c.setH(k * T + 0.7 * math.sin(t * 1.3) * power)
                elif kind == 'sway': c.setHpr(k * (0.6 * math.sin(t * 1.15) * calm + T), k * 0.35 * math.sin(t * 0.8), 0)
                elif kind == 'beat': c.setP(k * math.sin(t * 1.9) * calm)
                elif kind == 'paddle': c.setHpr(0, k * 0.5 * C, -s * k * (0.6 * math.sin(t * 1.6 + 0.4) * calm + 0.5 * T * s))
                elif kind == 'flutter': c.setR(-s * k * (math.sin(t * (13.0 if power > 0.12 else 1.4)) * (1.0 if power > 0.12 else 0.25)))
                elif kind == 'whip': c.setHpr(0, k * self.whip, k * self.nod)
                elif kind == 'swing': c.setHpr(0, k * (0.6 * self.whip + 0.35 * math.sin(t * 1.4)), k * (self.nod + 0.3 * math.sin(t * 1.1)))


def flame(trail='classic', design=None):
    """the engine flame: points backwards (-Y) from the engine; scale it to throttle. For a Blender ship: a soft plume of layers at every engine mouth"""
    outer, inner = TRAIL.get(trail, TRAILS[0])[3]
    if design is not None and model(design) is not None:
        return _plumes(outer, inner, NEW[design]['mouths'])
    from .geo import cone
    b = Builder()
    v, f = cone(0.55, 1.8, 10); b.add(v, f, outer, M=rot_x(math.radians(90)))
    v, f = cone(0.3, 1.1, 8); b.add(v, f, inner, M=rot_x(math.radians(90)), o=(0, -0.05, 0))
    return b.node('flame')


def _plumes(outer, inner, mouths):
    """shells from a wide faint one to a narrow bright one, and three soft knots of light along the middle; each fades out toward its end and its rim"""
    from panda3d.core import Geom, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter
    from . import look
    hot = [min(1.0, 0.45 + 0.55 * v) for v in inner]; mid = [sum(p[0][i] for p in mouths) / len(mouths) for i in range(3)]; root = NodePath('flame')

    def layer(name, prof, a, b, alpha, n=18):
        vd = GeomVertexData(name, GeomVertexFormat.getV3n3c4(), Geom.UHStatic); w = [GeomVertexWriter(vd, c) for c in ('vertex', 'normal', 'color')]; L = prof[-1][1]; tr = GeomTriangles(Geom.UHStatic)
        for r, y in prof:
            t = y / L; k = alpha * min(1.0, t / 0.05 + 0.35) * (1 - t) ** 1.3
            for i in range(n):
                q = i / n * math.tau; w[0].addData3(math.cos(q) * r, -y, math.sin(q) * r); w[1].addData3(math.cos(q), 0, math.sin(q)); w[2].addData4(*[a[c] + (b[c] - a[c]) * t for c in range(3)], k)
        for j in range(len(prof) - 1):
            for i in range(n):
                p, q = j * n + i, j * n + (i + 1) % n; tr.addVertices(p, q, p + n); tr.addVertices(q, q + n, p + n)
        g = Geom(vd); g.addPrimitive(tr); gn = GeomNode(name); gn.addGeom(g); return gn
    curve = lambda r, L, belly, n=12: [(r * ((1 + belly * math.sin(min(1.0, i / n * 2.2) * math.pi)) * (1 - (i / n) ** 1.6) + 0.02), 0.001 + L * i / n) for i in range(n + 1)]
    for (p, r) in mouths:
        m = root.attachNewNode('plume'); m.setPos(*[p[i] - mid[i] for i in range(3)])
        for w, L, mix, al in ((1.10, 7.2, 0.0, 0.30), (0.86, 5.8, 0.15, 0.38), (0.60, 4.2, 0.6, 0.50), (0.34, 2.8, 1.0, 0.70)):
            m.attachNewNode(layer('shell', curve(r * w, r * L, 0.10), [outer[i] + (inner[i] - outer[i]) * mix for i in range(3)], [v * 0.8 for v in outer], al))
        for i in range(3):
            y = r * (1.15 + 1.0 * i); w = r * (0.34 - 0.08 * i); k = m.attachNewNode(layer('knot', [(0.02 * w, 0.001), (w * 0.7, w * 0.5), (w, w), (w * 0.7, w * 1.6), (0.02 * w, w * 2.2)], hot, inner, 0.30, 12)); k.setY(-y)
        look.plume(m); m.setTwoSided(False); m.setDepthTest(True)
    return root.node()


def flicker(fl, t, turn=0.0, climb=0.0):
    """let the layers of a plume breathe out of step (slow, never a blink) and lean with the engine"""
    for i, m in enumerate(fl.findAllMatches('plume')):
        m.setHpr(-9 * turn, 8 * climb, 0); a = t * 5.1 + i * 1.7
        for c, k, w in zip(m.getChildren(), (0.12, 0.10, 0.08, 0.08, 0.10, 0.12, 0.14), (1.0, 1.5, 2.0, 2.6, 2.9, 3.5, 4.1)):
            q = math.sin(a * w) * 0.6 + math.sin(a * w * 0.61 + 1.3) * 0.4
            if c.getName() == 'knot': c.setScale(1 + k * q)
            else: c.setScale(1 - 0.3 * k * q, 1 + k * q, 1 - 0.3 * k * q)
