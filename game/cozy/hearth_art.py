"""Hearth in the new look (stages R1 and R2 of the Blender redesign): only with COZY_ART=1, and only if the model files are there.

ground(p)         meadow, trodden earth and rock images on the planet, worn paths from the pad to the places
grass(p)          blades of grass standing on it, thickest round the village
plants(w, p)      trees, bushes and rocks in place of the old round ones
place(w, p, ...)  the cabin, the campfire with the traveller, the landing pad, the great tree, the library, the wishlist stand
gate(w, p, ...)   the travel gate, the same old device on every world
signs, dress      name boards and finger post; lamps, crates, ferns, pebbles and crags that make the village lived in
"""
import math
import numpy as np
from direct.interval.IntervalGlobal import LerpHprInterval
from panda3d.core import CardMaker, LODNode, NodePath, PTA_LVecBase4f, Vec3, Vec4
from . import assets3d, geo, look
from .geo import basis_from_up

NEEDED = ('hearth_cabin', 'hearth_cabin_roof', 'hearth_campfire', 'hearth_pad', 'traveller', 'great_tree', 'great_tree_bits', 'hearth_tree', 'hearth_young', 'hearth_bush', 'hearth_rock',
          'library_nook', 'wish_stall', 'hearth_crag', 'hearth_pebbles', 'finger_pole', 'sign_cabin', 'sign_campfire', 'sign_teleport', 'sign_library', 'sign_wishlist',
          'arrow_cabin', 'arrow_library', 'arrow_campfire', 'arrow_wishlist', 'arrow_gate', 'arrow_tree', 'hearth_lamp',
          'prop_crate', 'prop_apples', 'prop_barrel', 'prop_sacks', 'prop_logs', 'prop_bench', 'prop_toadstools',
          'old_stone', 'old_stone_b', 'old_stone_c')
PLACES = ('hearth_shelter', 'hearth_spring', 'old_tent', 'old_fire', 'old_log', 'old_roll', 'old_probe')        # stage R3: the old shapes stand in when one is missing
# every kind of plant and stone has several shapes: (names, size, metres a walker is kept away)
KINDS = {'broadleaf': (('hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d'), 0.8, 0.4), 'young': (('hearth_young', 'hearth_young_b', 'hearth_young_c'), 0.95, 0.2),
         'pine': (('hearth_pine', 'hearth_pine_b', 'hearth_pine_c'), 0.85, 0.35), 'bush': (('hearth_bush', 'hearth_bush_b', 'hearth_bush_c', 'hearth_bush_d'), 1.0, 0.0),
         'rock_group': (('hearth_rock', 'hearth_rock_b', 'hearth_rock_c', 'hearth_rock_d'), 1.05, 1.15), 'rock': (('hearth_rock_d', 'hearth_rock_b', 'hearth_rock', 'hearth_rock_c'), 0.42, 0.5),
         'fern': (('hearth_fern', 'hearth_fern_b'), 1.0, 0.0), 'reeds': (('hearth_reeds',), 1.0, 0.0), 'mushroom': (('prop_toadstools',), 1.1, 0.0)}
GRASS = 21000            # tufts on the whole planet
GRASS_FAR = 28.0         # metres at which the last of them is gone


def ready(p):
    """may this planet use the new look?"""
    return p.id == 'hearth' and assets3d.on() and all(assets3d.load(n) is not None for n in NEEDED + tuple(n for k in KINDS.values() for n in k[0]))


def _turn(M, deg):
    a = math.radians(deg)
    return np.stack([M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a), M[:, 1] * math.cos(a) - M[:, 0] * math.sin(a), M[:, 2]], axis=1)


def _put(p, name, o, M, scale=1.0, solid=0.0):
    """place a model and, with solid, keep walkers that many metres away from its middle"""
    n = assets3d.place(p.node, name, o, M, scale)
    if solid:
        block(p, o, solid)
    return n


def block(p, o, r):
    """nobody walks through a circle of r metres round o"""
    if not hasattr(p, 'solid'):
        p.solid = []
    p.solid.append((geo.to_vec3(np.asarray(o, float)), float(r)))


def push_out(p, rel, r=0.35):
    """rel: where a walker stands, from the planet's middle; returns the nearest place outside every solid circle"""
    for c, rad in getattr(p, 'solid', ()):
        d = rel - c; up = Vec3(rel); up.normalize(); h = d.dot(up); flat = d - up * h; k = flat.length()
        if k < rad + r and abs(h) < 5.0:
            if k < 1e-4:
                flat = up.cross(Vec3(0.3, 0.5, 0.8)); k = flat.length()
            rel = rel + flat * ((rad + r - k) / k)
    return rel


# ---------------------------------------------------------------- ground
def paths(p, w):
    """the lines people walk: from the pad to every place, as pairs of directions"""
    if hasattr(p, 'path_lines'):                 # the other worlds bring their own (worlds_art.py)
        return p.path_lines
    ring = 0.27 * (30.0 / p.R) ** 0.5; vd = np.asarray(p.pad_dir); out = []
    for i in range(4):
        d = w._frame_at(p, ring + (0.03 if i == 0 else 0.0), 0.6 + i / 4 * math.tau); out.append((vd, d, 0.75))
    out.append((vd, w._frame_at(p, ring * 1.4, w._gap(p)), 0.65))
    fire, cabin = w._frame_at(p, ring, 0.6 + 2 / 4 * math.tau), w._frame_at(p, ring, 0.6)
    tree = w._frame_at(p, 14.5 / p.R, math.radians(240)); out.append((fire, tree, 0.45)); out.append((cabin, w._frame_at(p, ring, 0.6 + math.tau / 4), 0.4))
    return out


def ground(p, w, first='grass', tints=None):
    """lay the images on the ground; first: the one for open land; tints: a colour for land, earth and rock (red, green, blue, how much of the image's own colour is taken out)"""
    if not look.ACTIVE:
        return
    tex = [assets3d.image('hearth_ground_' + k) for k in (first, 'soil', 'rock')]
    if not all(tex):
        return
    ls = paths(p, w); A, B = PTA_LVecBase4f.emptyArray(8), PTA_LVecBase4f.emptyArray(8)
    for i in range(8):
        a, b, wd = ls[i] if i < len(ls) else ((0, 0, 1), (0, 0, 1), -9.0)
        A.setElement(i, Vec4(*[float(x) for x in a], float(wd))); B.setElement(i, Vec4(*[float(x) for x in b], 0))
    g = p.ground; g.setShader(look.ground_shader(), 2)
    for k, t in zip(('grassTex', 'soilTex', 'rockTex'), tex):
        g.setShaderInput(k, t)
    for k, t in zip(('tintG', 'tintS', 'tintR'), tints or ((1, 1, 1, 0),) * 3):
        g.setShaderInput(k, Vec4(*t))
    look.draw_late(g, 5); g.setShaderInput('pathA', A); g.setShaderInput('pathB', B)


def _worn(p, w, D):
    """how trodden each direction in D is: 1 on a path, 0 in the meadow (the same sum the ground shader makes)"""
    out = np.zeros(len(D))
    for a, b, wd in paths(p, w):
        n = np.cross(a, b); n /= np.linalg.norm(n); t = np.cross(n, a); x, y = D @ a, D @ t; ang = np.clip(np.arctan2(y, x), 0, math.acos(np.clip(a @ b, -1, 1)))
        q = np.cos(ang)[:, None] * a + np.sin(ang)[:, None] * t; dist = np.linalg.norm(D - q, axis=1) * p.R; out = np.maximum(out, np.clip((wd + 0.7 - dist) / 0.6, 0, 1))
    return out


def grass(p, w, count=GRASS, colours=((0.30, 0.37, 0.14), (0.38, 0.45, 0.18), (0.47, 0.53, 0.24), (0.60, 0.58, 0.32))):
    """tufts of bent blades, joined into patches that vanish with distance; the feet stand still, the tips move"""
    if not look.ACTIVE:
        return
    rng = np.random.default_rng(77); T = p.terrain; vd = np.asarray(p.pad_dir)
    D = rng.normal(size=(count * 2, 3)); near = count; D[:near] = vd + rng.normal(size=(near, 3)) * 0.42          # most of them round the village
    D /= np.linalg.norm(D, axis=1)[:, None]
    drift = np.sin(D @ np.array([21., 13, 17]) + 1) * np.sin(D @ np.array([-15., 23, 9])) + 0.5 * np.sin(D @ np.array([41., -27, 33]))
    keep = (drift + rng.normal(0, 0.45, len(D)) > -0.55) & (D @ vd < math.cos(4.9 / p.R)) & (_worn(p, w, D) < 0.25)
    for c, r in getattr(p, 'solid', ()):
        q = np.array([c.x, c.y, c.z]); keep &= np.linalg.norm(D * np.linalg.norm(q) - q, axis=1) > r * 0.92
    D = D[keep][:count]; h, _ = T.height_arr(D); ok = h > (p.sea or 0) + 0.45; D, h, dr = D[ok], h[ok], drift[keep][:count][ok]
    e = 0.004; ax = np.cross(D, [0.31, 0.52, 0.79]); ax /= np.linalg.norm(ax, axis=1)[:, None]; ay = np.cross(D, ax)
    s1 = (T.height_arr((D + ax * e) / np.linalg.norm(D + ax * e, axis=1)[:, None])[0] - h) / (e * p.R); s2 = (T.height_arr((D + ay * e) / np.linalg.norm(D + ay * e, axis=1)[:, None])[0] - h) / (e * p.R)
    ok = np.hypot(s1, s2) < 0.55; D, h, ax, ay, s1, s2, dr = [v[ok] for v in (D, h, ax, ay, s1, s2, dr)]; n = len(D); B = 7
    root = np.repeat(D * (h - 0.03)[:, None], B, 0); up, x, y = np.repeat(D, B, 0), np.repeat(ax, B, 0), np.repeat(ay, B, 0); m = n * B
    r = 0.24 * np.sqrt(rng.random(m)); a = rng.random(m) * math.tau; u, v = r * np.cos(a), r * np.sin(a); foot = root + x * u[:, None] + y * v[:, None] + up * (u * np.repeat(s1, B) + v * np.repeat(s2, B))[:, None]
    big = np.repeat(rng.uniform(0.55, 1.25, n) * (1 + 0.25 * np.clip(dr, -1, 1)), B); L = big * rng.uniform(0.11, 0.33, m); out = a + rng.normal(0, 0.7, m); lean = x * np.cos(out)[:, None] + y * np.sin(out)[:, None]; side = np.cross(up, lean); wd = (rng.uniform(0.007, 0.014, m) * np.tile([1.8, 1.8, 1.25, 1.25, 1, 1, 1], n))[:, None]      # the blades seen from afar are wider, or they sparkle
   
    bend = rng.uniform(0.15, 0.75, m)[:, None] * L[:, None]; mid = foot + up * (L * 0.55)[:, None] + lean * bend * 0.3; tip = foot + up * (L * 0.95)[:, None] + lean * bend
    pal = np.array(colours); k = np.clip(np.repeat(np.clip(dr * 0.4 + 0.45, 0, 1), B) + rng.normal(0, 0.16, m), 0, 1) * 2.999; i = k.astype(int); C = pal[i] + (pal[i + 1] - pal[i]) * (k - i)[:, None]
    P = np.stack([foot - side * wd, foot + side * wd, mid + side * wd * 0.8, foot - side * wd, mid + side * wd * 0.8, mid - side * wd * 0.8, mid - side * wd * 0.8, mid + side * wd * 0.8, tip], 1)
    lv = np.array([0, 0, 1, 0, 1, 1, 1, 1, 2]); br = np.array([0.52, 0.95, 1.28])[lv]; al = np.array([0.97, 0.9, 0.7])[lv]
    col = np.concatenate([C[:, None, :] * br[None, :, None], np.broadcast_to(al[None, :, None], (m, 9, 1))], 2); nr = np.broadcast_to((up + lean * 0.35)[:, None, :], P.shape)
    # meadow flowers: a stem and five petals round a yellow heart, in drifts
    fl = np.flatnonzero((np.sin(D @ np.array([9., -31, 17]) + 2) > 0.62) & (rng.random(n) < 0.5)); f = len(fl); fu, fx, fy = D[fl], ax[fl], ay[fl]; H = rng.uniform(0.18, 0.34, f)[:, None]; base = fu * (h[fl] - 0.02)[:, None] + fx * rng.normal(0, 0.12, f)[:, None] + fy * rng.normal(0, 0.12, f)[:, None]
    top = base + fu * H + fx * 0.04; hue = np.array([(0.93, 0.90, 0.80), (0.88, 0.70, 0.30), (0.62, 0.52, 0.78)])[(np.sin(fu @ np.array([5., 7, -6]) * 3) * 1.49 + 1.5).astype(int)]
    tri = [(base - fx * 0.006, base + fx * 0.006, top, np.tile((0.30, 0.38, 0.16), (f, 1)), (0.97, 0.97, 0.7))]
    for q in range(5):
        a0 = q / 5 * math.tau; dr0 = fx * math.cos(a0) + fy * math.sin(a0); sd = np.cross(fu, dr0); r0 = 0.045; tri.append((top, top + dr0 * r0 - sd * 0.021 + fu * 0.014, top + dr0 * r0 + sd * 0.021 + fu * 0.014, hue, (0.7,) * 3))
    tri.append((top + fu * 0.012 + fx * 0.014, top + fu * 0.012 - fx * 0.009 + fy * 0.013, top + fu * 0.012 - fx * 0.009 - fy * 0.013, np.tile((0.90, 0.66, 0.18), (f, 1)), (0.7,) * 3))
    Pf = np.concatenate([np.stack(t[:3], 1) for t in tri]); cf = np.concatenate([np.concatenate([np.repeat(t[3][:, None, :], 3, 1), np.broadcast_to(np.array(t[4])[None, :, None], (f, 3, 1))], 2) for t in tri]); nf = np.repeat(np.tile(fu, (len(tri), 1))[:, None, :], 3, 1); cellf = np.tile(fl, len(tri))
    V, _ = geo.ico(1); cell = np.repeat(np.argmax(D @ V.T, axis=1), B); order = np.tile(np.repeat([0, 1, 2], [2, 2, 3]), n)           # 42 patches that thin out in three steps
    holder = p.node.attachNewNode('grass')
    for c in range(len(V)):
        for half, far in ((0, GRASS_FAR), (1, GRASS_FAR * 0.7), (2, GRASS_FAR * 0.5)):
            q = (cell == c) & (order == half)
            z = np.isin(cellf, np.flatnonzero(cell[::B] == c)) if half == 0 else np.zeros(len(cellf), bool)
            if not q.any():
                continue
            mid_ = P[q].reshape(-1, 3).mean(0); w_ = geo.weld(np.concatenate([P[q].reshape(-1, 3), Pf[z].reshape(-1, 3)]) - mid_, np.concatenate([nr[q].reshape(-1, 3), nf[z].reshape(-1, 3)]), np.concatenate([col[q].reshape(-1, 4), cf[z].reshape(-1, 4)])); node = NodePath(geo.make_geom(*w_[:3], 'blades', w_[3]))
            lod = LODNode('fine' if half == 2 else 'patch'); lod.addSwitch(far, 0.0); ln = holder.attachNewNode(lod); ln.setPos(geo.to_vec3(mid_)); node.reparentTo(ln); assets3d.leaves(node).setShader(look.blade_shader(), 3)
    holder.hide(look.SHADOW_MASK); p.grass = holder
    return m * 3


# ---------------------------------------------------------------- plants and stones
def plant(p, kind, d, M, s, rng):
    """one tree, bush or rock in place of an old one; True if this kind has a new shape"""
    if kind not in KINDS:
        return False
    names, k, r = KINDS[kind]; i = int(abs(d @ (917.0, 523.0, 311.0)) * 10)             # from its place, so the dice of the old shapes stay as they were
    sink = 0.0
    if kind in ('broadleaf', 'young', 'pine'):                # on a slope the roots go deeper on the low side
        h = p.terrain.height(d); sink = min(1.0, max(h - p.terrain.height(_local(p, d, M, x, y)) for x, y in ((1.3, 0), (-1.3, 0), (0, 1.3), (0, -1.3))) * s * 0.8)
    n = _put(p, names[i % len(names)], d * (p.terrain.height(d) - max(0.0, sink) - (0.18 * s if 'rock' in kind else 0.02 if kind in ('mushroom', 'reeds') else 0.1)), M, s * k, r * s)
    if 'rock' not in kind and kind != 'mushroom':
        t = (i * 0.37) % 1.0; n.setColorScale(0.90 + 0.18 * t, 0.94 + 0.09 * ((i * 0.61) % 1.0), 0.86 + 0.16 * (1 - t), 1)       # no two trees the same green
    return True


# ---------------------------------------------------------------- the village
def _glow(p, at, size, a=0.4, col=(1, 0.75, 0.45)):
    from .world import glow_texture
    cm = CardMaker('lampglow'); cm.setFrame(-1, 1, -1, 1); g = p.node.attachNewNode(cm.generate()); g.setPos(at); g.setScale(size)
    g.setBillboardPointEye(); g.setTexture(glow_texture(128, (1.0, 0.7, 0.35) if col[0] == 1 else (1.0, 1.0, 1.0))); look.additive(g); g.setColorScale(*col, a)


def _lamp(p, o, M, q, strength=1.0, glow=0.5):
    at = geo.to_vec3(np.asarray(o) + M @ np.array(q, float))
    if strength:
        if not hasattr(p, 'lights'):
            p.lights = []
        p.lights.append((p.center + at, (0.75 * strength, 0.45 * strength, 0.17 * strength), 0.22))
    if glow:
        _glow(p, at, glow)


def cabin(p, M, o):
    """returns the top of the chimney, like homestead.cabin"""
    _put(p, 'hearth_cabin', o, M); _put(p, 'hearth_cabin_roof', o, M); _lamp(p, o, M, (1.0, -3.97, 2.14))
    for x in (-2, 0, 2):
        for y in (-1.3, 1.0):
            block(p, o + M @ np.array([x, y, 0.0]), 1.35)
    for x in (-2.75, 2.75):
        block(p, o + M @ np.array([x, -3.95, 0.0]), 0.3)
    return (1.95, 0.9, 7.2)


def campfire(p, M, o, w):
    o = o + M[:, 2] * 0.13; _put(p, 'hearth_campfire', o, M, solid=1.25)
    for x in (-2.6, 2.6):
        for y in (-0.7, 0.0, 0.7):
            block(p, o + M @ np.array([x, y, 0.0]), 0.42)
    n = _put(p, 'traveller', o + M @ np.array([-2.62, -0.72, 0.475]), _turn(M, 78)); p.traveller = n; alive(w, p, n)


def pad(p, vd, h0):
    _put(p, 'hearth_pad', vd * h0, _turn(basis_from_up(vd), -40))          # the mast stands where nothing hides behind it


def great_tree(p, d, spin):
    """the hollow and the ladder look toward the pad, whatever way the old tree was turned"""
    o = d * (p.terrain.height(d) - 0.15); M = spin; _put(p, 'great_tree', o, M, solid=2.0); n = _put(p, 'great_tree_bits', o, M)
    lamps = [float(v) for v in assets3d.load('great_tree_bits').getTag('lamps').split()]
    for i in range(0, len(lamps), 3):
        _lamp(p, o, M, (lamps[i], lamps[i + 1], lamps[i + 2] + 0.15), 1.1 if i == 6 else 0.0, 0.6)
    return n


def library(p, M, o):
    o = o + M[:, 2] * 0.12; _put(p, 'library_nook', o, M); _lamp(p, o, M, [float(v) for v in assets3d.load('library_nook').getTag('lamps').split()], 0.8)
    _put(p, 'sign_library', o + M @ np.array([0.1, -1.06, 3.98]), M)
    for x in (-1.5, -0.5, 0.5, 1.5):
        block(p, o + M @ np.array([x, -0.05, 0.0]), 0.62)
    for x, y, r in ((-0.95, -1.25, 0.3), (-1.95, -0.62, 0.32)):
        block(p, o + M @ np.array([x, y, 0.0]), r)


def wishlist(p, M, o):
    o = o + M[:, 2] * 0.12; _put(p, 'wish_stall', o, M); _lamp(p, o, M, [float(v) for v in assets3d.load('wish_stall').getTag('lamps').split()], 0.8)
    _put(p, 'sign_wishlist', o + M @ np.array([0.0, -1.02, 2.72]), M)
    for x in (-1.3, -0.45, 0.45, 1.3):
        for y in (-0.75, 0.5):
            block(p, o + M @ np.array([x, y, 0.0]), 0.6)


def gate(w, p, d, M, on_hearth):
    """the travel gate; returns False when its model is missing. The ring turns slowly and a faint light fills it"""
    if assets3d.load('travel_gate') is None:
        return False
    h = p.terrain.height(d); low = max(h - p.terrain.height(_local(p, d, M, x, y)) for x, y in ((2.4, 0), (-2.4, 0), (0, 1.3), (0, -1.3)))          # on a slope the base sits deeper
    o = d * (h - 0.03 - min(0.3, max(0.0, low - 0.15))); n = _put(p, 'travel_gate', o, M); ring = n.find('**/part_ring')
    LerpHprInterval(ring, 48.0, (0, 0, 360), startHpr=(0, 0, 0)).loop()
    g = o + M[:, 2] * 2.2; _glow(p, geo.to_vec3(g), 2.3, 0.16, (0.36, 0.86, 0.84)); p.gate_dir = d
    for x in (-2.35, 2.35):
        block(p, o + M @ np.array([x, 0.0, 0.0]), 0.5)
    if on_hearth:
        _stand(w, p, 'sign_teleport', d, M, -3.3, -2.0, 14)
    return True


def stones(p, d, r, n=8):
    """the ring of standing stones: two whole ones with the mark, the rest broken off, one lying where it fell"""
    M = basis_from_up(d)
    for i in range(n):
        a = i / n * math.tau + 0.1 * math.sin(i * 7.0); q = _local(p, d, M, math.cos(a) * r, math.sin(a) * r); B = basis_from_up(q); y = q - d * (q @ d); y -= q * (y @ q); y /= np.linalg.norm(y)
        B = np.stack([np.cross(y, q), y, q], axis=1)                                     # faces the middle of the ring
        _put(p, ('old_stone', 'old_stone_b', 'old_stone_b', 'old_stone_c', 'old_stone', 'old_stone_b', 'old_stone', 'old_stone_b')[i], q * (p.terrain.height(q) - 0.05), _turn(B, 9.0 * math.sin(i * 3.1)),
             (0.95, 0.9, 1.1, 1.0, 0.82, 1.05, 0.9, 0.78)[i], 0.75)


def shelter(p, d, M):
    """the dry place under the great roof stone, with somebody's bedroll, a cold fire and a lamp; M looks to the village. False when the models are missing"""
    if any(assets3d.load(n) is None for n in PLACES):
        return False
    low = min(p.terrain.height(_local(p, d, M, x, y)) for x, y in ((0, -2.0), (-3.4, 0), (3.4, 0), (0, 3.4), (0, 0))); o = d * (min(p.terrain.height(d), low + 0.35) - 0.12); _put(p, 'hearth_shelter', o, M); q = lambda x, y, z=0.12: o + M @ np.array([x, y, z])
    _put(p, 'old_roll', q(-1.15, 1.35), _turn(M, 14), 1.15); _put(p, 'old_roll', q(-1.05, 0.75), _turn(M, 2), 0.95); _put(p, 'prop_crate', q(1.55, 1.35), _turn(M, -24), 0.8); _put(p, 'old_fire', q(0.25, -0.75), M, 0.9)
    n = _put(p, 'hearth_lamp', q(1.95, -0.35, 0.05), _turn(M, 150), 0.92, 0.25); c = n.getMat().xformPoint(Vec3(0.585, 0, 1.98)); _lamp(p, np.array([c.x, c.y, c.z]), np.eye(3), (0, 0, 0), 0.9, 0.5)
    for x, y, r in ((-3.3, 1.0, 1.35), (3.4, 1.2, 1.3), (-1.8, 3.3, 1.0), (0.0, 3.4, 1.0), (1.8, 3.3, 1.0), (-2.9, -1.5, 0.7), (3.5, -1.5, 0.55), (0.25, -0.75, 0.6)):
        block(p, q(x, y), r)
    return True


def camp(p, d, M):
    """the tent somebody left, its cold fire and a log to sit on"""
    if any(assets3d.load(n) is None for n in PLACES):
        return False
    for name, x, y, turn, r, s in (('old_tent', 0, 0, 0, 1.2, 1.0), ('old_fire', 2.9, -1.9, 20, 0.75, 1.0), ('old_log', 4.35, -2.2, 80, 0.5, 1.0), ('old_log', 2.6, -3.5, 8, 0.5, 0.9), ('prop_crate', -2.35, -1.5, 20, 0.45, 0.8), ('old_roll', -2.4, -0.6, 70, 0.0, 1.0)):
        _stand(None, p, name, d, M, x, y, turn, r, 0.03, s)
    return True


def probe(p, d, M):
    """the probe that has been leaning in the grass for a very long time"""
    if any(assets3d.load(n) is None for n in PLACES):
        return False
    _stand(None, p, 'old_probe', d, M, 0, 0, 0, 1.3, 0.05); _stand(None, p, 'hearth_rock_c', d, M, 1.7, 1.5, 40, 0.5, 0.1, 0.4); _stand(None, p, 'hearth_fern', d, M, -1.5, -0.9, 0, 0, 0, 0.9); return True


def spring(p, w):
    """water comes out between the stones and falls into the nearest pond"""
    if any(assets3d.load(n) is None for n in PLACES) or not p.sea:
        return None
    T = p.terrain; best = None
    for m in np.arange(15.0, 40.0, 0.7):
        for br in range(0, 360, 6):
            d = w._frame_at(p, m / p.R, math.radians(br)); h = T.height(d) - p.sea
            if not 0.05 < h < 0.4 or T.on_plot(d) or any(d @ q[1] > math.cos(7.0 / p.R) for q in getattr(p, 'landmark_dirs', ())):
                continue
            M = basis_from_up(d); g = np.array([T.height(_local(p, d, M, x, y)) - T.height(d) for x, y in ((1.2, 0), (0, 1.2))]); k = float(np.hypot(*g))
            if k > 0.12 and (best is None or k * 4 - m * 0.05 > best[0]):
                best = (k * 4 - m * 0.05, d, (M[:, 0] * g[0] + M[:, 1] * g[1]) / k)
    if best is None:
        return None
    d, y = best[1], best[2]; M = np.stack([np.cross(y, d), y, d], axis=1); o = d * (T.height(d) - 0.12); _put(p, 'hearth_spring', o, M, 1.15, 1.2); p.spring_dir = d
    if look.ACTIVE:
        f = [((-0.27, 0.3, 0.95), (0.27, 0.3, 0.95)), ((-0.29, -0.1, 0.93), (0.29, -0.1, 0.93)), ((-0.31, -0.3, 0.86), (0.31, -0.3, 0.86)), ((-0.34, -0.42, 0.62), (0.34, -0.42, 0.62)), ((-0.38, -0.5, 0.28), (0.38, -0.5, 0.28)), ((-0.42, -0.57, -0.05), (0.42, -0.57, -0.05)), ((-0.46, -0.62, -0.3), (0.46, -0.62, -0.3))]
        n = look.falling_water(f); n.reparentTo(p.node); n.setMat(geo.to_mat4(M, o)); n.setScale(1.15)
        f = []; x = 0.0                                               # then a brook, over the ground and into the pond
        for i in range(24):
            y = -0.5 - i * 0.42; x += 0.09 * math.sin(i * 0.9); wd = 0.4 + 0.035 * i; q = [_local(p, d, M, x + s * wd, y) for s in (-1, 1)]; f.append([tuple(float(v) for v in e * (max(T.height(e), p.sea - 0.1) + 0.035)) for e in q])
            if i > 3 and max(T.height(e) for e in q) < p.sea - 0.05:
                break
        n = look.falling_water(f, True); n.reparentTo(p.node)
    return d


def clouds(p, rng):
    """soft clouds that drift round the planet: a flat foot, a heaped top, each its own shape"""
    puffs = []; p.cloud_at = []
    for i in range(13):
        d = rng.normal(size=3); d /= np.linalg.norm(d); M = basis_from_up(d, rng.uniform(0, math.tau)); o = d * p.R * rng.uniform(1.24, 1.36); L = rng.uniform(3.2, 6.4); n = int(12 + L * 3.4); p.cloud_at.append(o)
        for j in range(n):
            u = rng.uniform(-1, 1); v = rng.uniform(-1, 1) * (1 - 0.5 * abs(u)); top = (1 - u * u) * (1 - 0.6 * v * v); z = rng.uniform(0, 1) ** 1.3 * top; s = L * rng.uniform(0.62, 0.86) * (0.66 + 0.5 * top) * (1.1 - 0.42 * z)
            c = o + M @ np.array([u * L, v * L * 0.5, z * L * 0.46 + s * 0.12]); puffs.append((c, M @ np.array([u, v, z * 1.6 - 0.45]), s, int(rng.integers(4)), rng.uniform(0, 1), rng.uniform(0.4, 0.62)))
    n = look.cloud_bank(puffs); n.reparentTo(p.node); return n


# ---------------------------------------------------------------- signs and the small things of the village
def _local(p, d, M, x, y):
    """the direction x metres to the right of and y metres behind the place at d"""
    q = d * p.terrain.height(d) + M[:, 0] * x + M[:, 1] * y; return q / np.linalg.norm(q)


def _stand(w, p, name, d, M, x, y, turn=0.0, solid=0.0, sink=0.0, scale=1.0):
    q = _local(p, d, M, x, y); up = basis_from_up(q); f = M[:, 1] - q * (M[:, 1] @ q); f /= np.linalg.norm(f); B = np.stack([np.cross(f, q), f, q], axis=1)
    return _put(p, name, q * (p.terrain.height(q) - sink), _turn(B, turn), scale, solid)


def places(p, w):
    """where the finger post points: direction of each place from the planet's middle"""
    ring = 0.27 * (30.0 / p.R) ** 0.5; f = lambda i, extra=0.0: w._frame_at(p, ring + extra, 0.6 + i / 4 * math.tau)
    return {'cabin': f(0, 0.03), 'library': f(1), 'campfire': f(2), 'wishlist': f(3), 'gate': w._frame_at(p, ring * 1.5, w._gap(p)), 'tree': w._frame_at(p, 18.0 / p.R, math.radians(240))}


def bearing(d, B, target):
    """degrees to turn an arrow that points along x in the basis B at d so that it points at target"""
    t = target - d * (target @ d); return math.degrees(math.atan2(t @ B[:, 1], t @ B[:, 0]))


def finger_post(p, w, d):
    B = basis_from_up(d); o = d * (p.terrain.height(d) - 0.02); _put(p, 'finger_pole', o, B, solid=0.3)
    for i, (k, t) in enumerate(places(p, w).items()):
        _put(p, 'arrow_' + k, o + d * (2.66 - i * 0.31), _turn(B, bearing(d, B, t)))


def dress(w, p):
    """lamps by the paths and the things people leave standing about, in groups with a reason"""
    at = places(p, w); F = {k: w._facing_basis(p, d) for k, d in at.items()}
    s = lambda k, name, x, y, *a, **kw: _stand(w, p, name, at[k], F[k], x, y, *a, **kw)
    s('cabin', 'sign_cabin', -3.5, -5.3, 16, 0.25); s('campfire', 'sign_campfire', 2.5, -2.9, -16, 0.25)
    s('campfire', 'prop_logs', 3.4, 2.3, 60, 0.75); s('cabin', 'prop_barrel', 3.6, -2.5, 20, 0.36); s('cabin', 'prop_crate', -3.75, -1.6, -12, 0.5); s('cabin', 'prop_sacks', -3.9, -0.5, 60, 0.45)
    s('library', 'prop_bench', 2.75, -1.2, -58, 0.45); s('library', 'prop_crate', 2.35, 0.55, 14, 0.5, scale=0.85)
    s('wishlist', 'prop_apples', 2.35, -1.0, -20, 0.45); s('wishlist', 'prop_apples', 2.55, -0.25, 35, 0.4, scale=0.86); s('wishlist', 'prop_barrel', 2.25, 0.55, 0, 0.36); s('wishlist', 'prop_sacks', -2.45, -0.6, 200, 0.45)
    pad = np.asarray(p.pad_dir); B = basis_from_up(pad)
    for name, m, br, turn, r, sc in (('prop_crate', 5.7, 98, 10, 0.5, 1.0), ('prop_crate', 5.75, 90.5, 38, 0.5, 0.8), ('prop_barrel', 5.55, 106, 0, 0.36, 1.0), ('prop_sacks', 6.5, 97, 120, 0.4, 1.0)):
        q = w._frame_at(p, m / p.R, math.radians(br)); _put(p, name, q * (p.terrain.height(q) - 0.01), _turn(w._facing_basis(p, q), turn), sc, r)
    finger_post(p, w, w._frame_at(p, 6.3 / p.R, math.radians(170)))
    for k, x, y, turn, lit in (('cabin', 2.6, -6.6, 200, 0.8), ('library', -2.6, -2.9, 10, 0.0), ('wishlist', 2.9, -2.9, 170, 0.0), ('gate', 3.2, -2.9, 180, 0.8), ('campfire', 4.7, -1.2, 200, 0.0)):
        n = s(k, 'hearth_lamp', x, y, turn, 0.25, sink=0.04); q = n.getMat().xformPoint(Vec3(0.585, 0, 1.98)); _lamp(p, np.array([q.x, q.y, q.z]), np.eye(3), (0, 0, 0), lit, 0.5)


def wilds(w, p):
    """crags on the slopes, pebbles by the water and ferns where the trees give shade"""
    rng = np.random.default_rng(41); T = p.terrain; vd = np.asarray(p.pad_dir); sea = p.sea or 0; crags, stones = [], 0
    tree = w._frame_at(p, 18.0 / p.R, math.radians(240))
    for _ in range(4000):
        if len(crags) >= 6 and stones >= 16:
            break
        d = rng.normal(size=3); d /= np.linalg.norm(d); h = T.height(d)
        if T.on_plot(d) or d @ vd > math.cos(T.flat_r * 1.1):
            continue
        M = basis_from_up(d, rng.uniform(0, math.tau)); g = np.array([T.height(_local(p, d, M, x, y)) - h for x, y in ((1.5, 0), (0, 1.5))]); slope = float(np.hypot(*g)) / 1.5
        if len(crags) < 6 and slope > 0.42 and h > sea + 0.8 and d @ tree < math.cos(13.0 / p.R) and all(d @ q[1] < math.cos(10.0 / p.R) for q in getattr(p, 'landmark_dirs', ())) and all(d @ c < math.cos(11.0 / p.R) for c in crags):
            down = -(M[:, 0] * g[0] + M[:, 1] * g[1]); y = -down / np.linalg.norm(down); s = rng.uniform(0.85, 1.35)                      # it breaks out of the hill and looks down
            crags.append(d); _put(p, 'hearth_crag', d * (h - 0.75 * s), np.stack([np.cross(y, d), y, d], axis=1), s, 2.0 * s)
        elif stones < 16 and slope < 0.3 and sea + 0.02 < h < sea + 0.45:
            stones += 1; _put(p, 'hearth_pebbles', d * (h - 0.02), M, rng.uniform(0.9, 1.5))
    solid = [c for c in getattr(p, 'solid', ())]
    for i in range(24):                                     # ferns at the feet of trees and rocks outside the village
        c, r = solid[int(rng.integers(len(solid)))]; q = np.array([c.x, c.y, c.z]); a = rng.uniform(0, math.tau); M = basis_from_up(q / np.linalg.norm(q)); q = q + (M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a)) * (r + rng.uniform(0.2, 0.7)); d = q / np.linalg.norm(q)
        if d @ vd < math.cos(8.0 / p.R) and T.height(d) > sea + 0.4:
            plant(p, 'fern', d, basis_from_up(d, a), rng.uniform(0.8, 1.3), rng)


def alive(w, p, n):
    """the traveller breathes, sips now and then, and turns to look when you come near"""
    head, arm = n.find('**/part_head'), n.find('**/part_arm'); st = [0.0, 0.0]; base = w.base

    def tick(task):
        if n.isEmpty():
            return task.done
        v = base.cam.getPos(n); far = v.length()
        if far > 60:
            return task.cont
        t = task.time; dt = min(0.1, base.clock.getDt() if hasattr(base, 'clock') else 0.02); b = math.sin(t * 1.5)
        look_ = far < 9.0 and v.y < 1.5
        hh = max(-62.0, min(62.0, math.degrees(math.atan2(v.x, -v.y)))) if look_ else 9.0 * math.sin(t * 0.23) + 5.0 * math.sin(t * 0.61)
        pp = max(-14.0, min(24.0, math.degrees(math.atan2(v.z - 0.8, max(0.5, math.hypot(v.x, v.y)))))) if look_ else -7.0 + 2.0 * math.sin(t * 0.37)
        k = 1 - math.exp(-dt * 3.2); st[0] += (hh - st[0]) * k; st[1] += (pp - st[1]) * k
        sip = max(0.0, math.sin(t * 0.33)) ** 14                      # a slow sip about every twenty seconds
        head.setHpr(st[0], -st[1] * 1.0 + b * 0.7 + sip * 5, 1.5 * math.sin(t * 0.31)); arm.setHpr(sip * -8, b * 0.8 - sip * 30, 0)
        return task.cont
    base.taskMgr.add(tick, 'traveller')
