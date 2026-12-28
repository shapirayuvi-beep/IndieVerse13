"""What stands about on Tessera: the seven stones of the puzzle cube (each its own model, so that they can slide), tall marking stones with an inlaid line, a small cut cube, a slab
of the floating ring, a plant with brass-yellow bulbs, a fallen gear and broken blocks."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from sculpt import *
from sculpt import _G
from inside import glows
reset(); R = random.Random(9); made, high = [], []; plainm = bpy.data.materials.new('plain'); IN = '#d2ae5c'
teal = rock('tealstone', '#4a8283', '#2b5358', '#82b4ab', moss='#4b6a44', moss2='#7f8f56', bump=.012, scale=1.5, ink=IN, lichen='#b9c4a8').m; dark = rock('darkstone', '#33636a', '#1c3d45', '#5c9190', moss='#4b6a44', moss2='#7f8f56', bump=.012, scale=1.5, ink=IN, lichen='#8fa89a').m; pale = rock('palestone', '#b9bfa8', '#7d8a7e', '#dfdfc6', moss='#4b6a44', moss2='#7f8f56', bump=.012, scale=1.5, ink='#2f565a', lichen='#d8cfa4').m
br = iron('brass', '#a07a38', '#f0d48c', '#4f7d70', rusty=.3, metal=.8, bump=.004).m; stem = flat('stalk', '#4d6a58', .7).m
bulb = Paint('bulb'); b1 = bulb.noise(9, (1, 1, .15), 4); bulb.col = bulb.mix(bulb.ramp(b1, .4, .65), lin('#c79b4c'), lin('#ecd492')); bulb.rough = .45; bulb = bulb.m
def dup(o): q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); return q
def add_(nm, o, h=None, parts=None, **tags): made.append((nm, o, parts or {}, tags)); high.append(h if h is not None else dup(o))


def lines(q, w=.075):
    """a pattern of right angles: on a grid of squares each one carries a bar, a corner or a ring"""
    out = np.zeros(len(q[0])); u, v = q; s = .62; i, j = np.floor(u / s).astype(int), np.floor(v / s).astype(int); a, b = u / s - i - .5, v / s - j - .5; k = ((i * 7 + j * 13 + i * j * 3) % 7 + 7) % 7; W = w / s
    out = np.where((k == 0) & (np.abs(np.hypot(a, b) - .28) < W / 2), 1, out); out = np.where((k == 1) & (np.abs(a) < W / 2), 1, out); out = np.where((k == 2) & (np.abs(b) < W / 2), 1, out); out = np.where((k == 3) & (((np.abs(a) < W / 2) & (b > -W / 2)) | ((np.abs(b) < W / 2) & (a > -W / 2))), 1, out); out = np.where((k == 4) & (((np.abs(a) < W / 2) & (b < W / 2)) | ((np.abs(b) < W / 2) & (a < W / 2))), 1, out); return np.where((k == 5) & (np.maximum(np.abs(a), np.abs(b)) < .10), 1, out)


def cutstone(nm, half, mat, tris, f=None, seed=0, marks=1.0, rnd=.05, step=.035, mossy=0.0, base=0.0, parts=None, tags=None):
    """an exact block with a groove round each face, inlaid lines and the damage of a few thousand years"""
    half = np.array(half, float); H = lambda q: box(q - (0, 0, base), (0, 0, 0), half, rnd)
    def form(q):
        d = H(q) if f is None else f(q, H); p = q - (0, 0, base)
        for k in range(3):
            o_ = [i for i in range(3) if i != k]; e = np.minimum(half[o_[0]] - np.abs(p[:, o_[0]]), half[o_[1]] - np.abs(p[:, o_[1]])); d = np.maximum(d, -np.maximum(np.abs(e - .17) - .022, half[k] - .035 - np.abs(p[:, k])))
        for n in range(3): c_ = half * np.sign(_G[(seed * 11 + n * 5) & 255]); d = cut(d, np.linalg.norm(p - c_ * 1.04, axis=1) - (.14 + .07 * n) + fb(q, 3, 2, n) * .06, .02)
        return d
    c = Clay(form, -half - .15 + (0, 0, base), half + .15 + (0, 0, base), step * (1.7 if FAST else 1)); V = c.V.copy(); N = c.nrm(); p = V - (0, 0, base); ax = np.argmax(np.abs(N), axis=1); uv = [np.where(ax == 0, p[:, 1], p[:, 0]), np.where(ax == 2, p[:, 1], p[:, 2])]; edge = np.min(np.where(np.arange(3)[None] == ax[:, None], 9, half - np.abs(p)), axis=1)
    ink = lines((uv[0] + seed * .31, uv[1] + ax * .31)) * (edge > .26) * marks * (np.abs(N).max(1) > .97); c.push(-c.soften(ink, 1) * .022 + fb(V, 1.8, 4, seed) * .010 - np.abs(fb(V, 3.5, 3, 2)) * .014); sh = c.shade(12); N = c.nrm(); z = V[:, 2] - V[:, 2].min()
    h = c.done(mat, seed, moss=mossy * (np.clip(N[:, 2] - .4, 0, 1) + np.clip((.9 - z) / 1.2, 0, .8)), deep=np.clip(sh * 18, -1, 1), ink=np.maximum(ink, 0)); add_(nm, low_from(h, tris, nm), h, parts, **(tags or {}))


e, a, b, c, d = 2.25, -.4, .3, .9, -.7                                          # the cube, as in fourworlds.cube_parts
PARTS = [((-e, -e, -e), (a, e, d), teal), ((a, -e, -e), (e, b, 1.0), pale), ((a, b, -e), (e, e, d), dark), ((-e, -e, d), (a, c, e), dark), ((-e, c, d), (a, e, e), pale), ((a, b, d), (e, e, 1.0), teal), ((a, -e, 1.0), (e, e, e), teal)]
for i, (lo, hi, m) in enumerate(PARTS): lo, hi = np.array(lo) + .04, np.array(hi) - .04; cutstone(f'tess_cube_{i}', (hi - lo) / 2, m, 420, seed=i + 1, step=.045, tags=dict(size=5, near=40, mid=' '.join(f'{v:.3f}' for v in (lo + hi) / 2)))
tick('cube')
def leaning(q, H): x, y, z = q.T; w = .50 - .05 * z / 4; d = np.maximum(np.maximum(np.abs(x) - w, np.abs(y) - .30 + .02 * z), np.maximum(z - 3.75 - .35 * x, -z - .5)) * .96; return np.maximum(d, -np.maximum(np.hypot(x, z - 3.0) - .20, np.abs(y) - 9)) - .0
cutstone('tess_stele', (.5, .30, 2.1), teal, 620, leaning, 11, 1.0, step=.032, mossy=.9, base=1.65, tags=dict(size=4, near=12))
cutstone('tess_stele_b', (.45, .32, 1.25), dark, 520, None, 12, 1.0, step=.032, mossy=.9, base=.8, tags=dict(size=3, near=12)); cutstone('tess_block', (.55, .55, .55), pale, 420, None, 13, 1.0, step=.03, mossy=.8, base=.42, tags=dict(size=1.6, near=9))
g = [(slab((.10, .02, 3.6), plainm, at(0, s * .44, 0)), '#b08a42', '#f6dc9a') for s in (-1, 1)]; cutstone('tess_slab', (1.32, .46, 3.4), teal, 900, None, 15, 1.0, step=.05, parts=dict(glow=glows(g)), tags=dict(size=7, near=24)); tick('stones')
# a big gear that fell off something and has been here ever since
def fallen(P):
    Q = P @ np.array(Matrix.Rotation(math.radians(66), 3, 'X')) ; x, y, z = Q.T; q = np.hypot(x, y); an = np.arctan2(y, x); t = np.clip(np.cos(an * 16) * 2.2, -1, 1) * .5 + .5; d_ = np.maximum(q - 1.75 * (.87 + .13 * t), np.abs(z) - .16); d_ = np.maximum(d_, -np.maximum(np.maximum(q - 1.2, .45 - q), -(np.abs(((an / math.tau * 5) % 1) - .5) * math.tau / 5 * q - .13))); return np.minimum(d_, np.maximum(np.abs(q - .32) - .12, np.abs(z) - .26))
cl = Clay(fallen, (-2, -1.4, -.75), (2, 1.4, 2.0), .06 if FAST else .035); V = cl.V.copy(); cl.push(fb(V, 2, 3) * .012); h = cl.done(br, 4); add_('tess_gear', low_from(h, 1500, 'gear'), h, size=3.6, near=12)
P = []
for i in range(5):
    an = i * 2.4; k = .5 + .12 * i; pts = [(0, 0, -.05), (math.cos(an) * .08 * k, math.sin(an) * .08 * k, .5 * k), (math.cos(an) * .30 * k, math.sin(an) * .30 * k, 1.1 * k + .2), (math.cos(an) * .52 * k, math.sin(an) * .52 * k, 1.5 * k + .3)]; P.append(tube(pts, [.045, .035, .03, .03], stem, seed=i, sides=6)); x, y, z = pts[-1]; P.append(lathe([(.03, -.02), (.12, .04), (.185, .17), (.17, .30), (.09, .42), (.015, .50)], bulb, Matrix.Translation((x, y, z)) @ at(rx=-math.sin(an) * 14, ry=math.cos(an) * 14), seed=i, sides=12, rough=.008)); P.append(lathe([(.05, -.04), (.13, .03), (.15, .10), (.14, .09)], stem, Matrix.Translation((x, y, z)) @ at(rx=-math.sin(an) * 14, ry=math.cos(an) * 14), sides=10))
for i in range(6): an = i * 1.05; P.append(slab((.13, .02, .8), stem, at(rz=an * 57.3) @ at(0, -.24, .26, rx=40), seed=i, cuts=(1, 0, 3), edge=.004, rough=.02, bend=.08))
add_('tess_bulbs', join(P), size=1.6, near=8)
if os.environ.get('ART_LOOK'):
    for i, (h, (nm, *_)) in enumerate(zip(high, made)): h.data.transform(Matrix.Translation(np.array([float(v) for v in made[i][3]['mid'].split()]) * 1.12 + (0, 0, 4))) if i < 7 else h.data.transform(Matrix.Translation((6 + ((i - 7) % 4) * 4, 0, 4 if i < 11 else -2)))
    look(join(high), 'tess_things', os.environ['ART_LOOK'].split(',')); sys.exit(0)
family(made, 'tess_things', 2048, aodist=.5, high=high, reach=.07, reviews=False)
