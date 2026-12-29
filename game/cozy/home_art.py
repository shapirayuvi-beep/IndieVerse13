"""Your cabin inside, in the new look (stage R3 of the Blender redesign): only with COZY_ART=1 and only if the model files are there.

home.Home keeps everything the player can do; build(home) fills the same room with the models from art/home instead of the old shapes, reads the same save
and leaves the same lists behind (items, solid, lamps, orbit_nodes, cat). Models that share images and stand the same way round are melted into one mesh, so
the whole room is a few dozen draws. A model may be moved and scaled in there but not turned after melting: its directions are stored in its own space.
"""
import json
import math
import numpy as np
from panda3d.core import CardMaker, CullBinManager, LMatrix3f, LMatrix4f, NodePath, Point3, SamplerState, Texture, TransparencyAttrib, Vec3, Vec4
from . import assets3d, boards, geo, look, melt
from .ahead import away
from .data import GAME, GENRES, PLANETS, SHOP_ITEMS, c as hexc
from .decor import MOOD, MOODS
from .geo import Builder, rot_x, rot_z
from .stages import GENRE_COL, text3d

ROOM = ('home_wall', 'home_wall_b', 'home_window', 'home_doorway', 'home_gable', 'home_floor', 'home_floor_b', 'home_roof', 'home_truss', 'home_brace', 'home_beam', 'home_post', 'home_hearth',
        'home_sofa', 'home_armchair', 'home_coffee', 'home_lamp', 'home_footstool', 'home_cat', 'home_rug_lounge', 'home_rug_star', 'home_rug_planet', 'home_runner', 'home_mat',
        'home_library', 'home_books_a', 'home_books_b', 'home_books_c', 'home_books_d', 'home_books_e', 'home_curio', 'home_curio_b', 'home_cabinet', 'home_case', 'home_cup', 'home_frame', 'home_frame_wide', 'home_plaque',
        'home_corkboard', 'home_console', 'home_gramophone', 'home_desk', 'home_stool', 'home_tv', 'home_bed', 'home_nightstand', 'home_beanbag', 'home_startable', 'home_orrery', 'home_planetball', 'home_chandelier',
        'home_plant', 'home_plant_b', 'home_plant_c', 'home_hanging', 'home_plinth', 'tier_gem')
KEEP = {'cauldron': 'keep_cauldron', 'crystal': 'keep_crystal', 'ghost': 'keep_ghost', 'globe': 'keep_globe', 'cocoa': 'keep_cocoa', 'lamp': 'keep_lamp', 'fern': 'keep_fern', 'record': 'keep_record', 'rug': 'keep_rug'}
KEEP_KIND = {'wallpaper': 'keep_painting', 'codes': 'keep_code', 'books': 'keep_books'}
DECOR = ('aquarium', 'jukebox', 'arcade', 'telescope', 'beanbag', 'planetlamp', 'bonsai', 'rocket', 'piano', 'startree')
NEEDED = ROOM + tuple(KEEP.values()) + tuple(KEEP_KIND.values()) + tuple('decor_' + d for d in DECOR)
W, D, H, RIDGE = 10.0, 7.0, 3.9, 2.7            # half width, half depth, wall height and gable height, as in home.py
BACK = (-10.0, -6.6, -4.0, -2.6, 2.3, 4.3, 6.4, 8.1, 10.0)       # where the panels of the back wall meet, a post at each inner one; clear of the profile board
FRONT = (-10.0, -6.6, -4.0, -2.6, 0.5, 3.0, 5.5, 8.1, 10.0)       # the same for the wall with the door; clear of the taste board
TRUSS = (-6.6, -2.6, 2.3, 5.5, 8.1)
FLAT = ('home_rug', 'home_runner', 'home_mat', 'home_floor', 'home_wall', 'home_window', 'home_doorway')        # these throw no soft shadow on the floor
STANDING = tuple(n for n in NEEDED if not n.startswith(FLAT) and n not in ('home_gable', 'home_roof', 'home_truss', 'home_brace', 'home_beam', 'home_chandelier', 'home_hanging', 'tier_gem'))
SHELL = ('home_wall', 'home_window', 'home_doorway', 'home_gable', 'home_floor', 'home_roof', 'home_truss', 'home_brace', 'home_beam', 'home_post')
CLOSE = ('home_sofa', 'home_armchair', 'home_coffee', 'home_bed', 'home_desk', 'home_cat', 'home_startable', 'home_corkboard')         # what a player stands right next to keeps its finest mesh
LIGHT = {'low': 2, 'medium': 1}
SPLIT = 30000            # triangles above which a melted mesh is cut in three along the room
CREAM = (0.98, 0.9, 0.74, 1)


def ready():
    """are all the models of the room here, and is the new look on?"""
    return assets3d.on() and all(assets3d.load(n) is not None for n in NEEDED)


def decor(parent, iid, pos, deg=0.0, scale=1.0):
    """one piece of Star Shop furniture for the shop and its pictures, or None when the old shape must be drawn"""
    if not assets3d.on() or assets3d.load('decor_' + iid) is None:
        return None
    n = assets3d.place(parent, 'decor_' + iid, pos, rot_z(math.radians(deg)), scale); return n


# ---------------------------------------------------------------- melting copies together
class Set:
    """collects copies of models, then melts them: one mesh for each set of images (melt.py)"""

    def __init__(self, light=0):
        self.lots = {}; self.marks = []; self.light = light        # 0: High, 1: Medium, lighter meshes for everything, 2: Low, the lightest for all but what you stand next to

    def level(self, name, src):
        """which mesh of a model goes into the room. Melted pieces cannot grow lighter with distance, so it is settled here"""
        lv = 0 if name.startswith(CLOSE) else 1
        if self.light:
            lv = 2 if name.startswith(('home_books', 'home_roof', 'home_gable', 'home_hanging', 'home_plant', 'home_chandelier', 'home_hearth')) or (self.light == 2 and not name.startswith(CLOSE)) else 1
        if name.startswith('home_floor'):
            lv = 2                                                  # flat: its gaps and grain are in the images
        return str(next((k for k in range(lv, 0, -1) if src.find(f'**/lod{k}')), 0))

    def put(self, name, x, y, z=0.0, deg=0.0, s=1.0, tilt=0.0, sx=1.0, tint=None, glow=None):
        """deg turns round the upright axis, tilt lifts the far side first; sx stretches along the model's own x; glow None leaves the lit part as it is, False leaves it out, a colour tints it"""
        src = assets3d.load(name); R = rot_z(math.radians(deg)) @ rot_x(math.radians(tilt)); m = LMatrix4f.scaleMat(s * sx, s, s) * geo.to_mat4(R, np.array([x, y, z], float))
        lv = self.level(name, src); shell = 'shell-' if name.startswith(SHELL) else ''
        for c in src.findAllMatches('**/+GeomNode'):
            nm = c.getName()
            if (nm[:3] == 'lod' and nm[3:] != lv) or (nm[:4] == 'leaf' and nm[4:] != lv) or (nm == 'glow' and glow is False):
                continue
            kind = 'body' if nm[:3] == 'lod' else 'leaf' if nm.startswith('leaf') else nm
            col = glow if nm == 'glow' and glow is not None else tint if kind == 'body' and tint is not None else (1.0, 1.0, 1.0)
            part = 0 if kind == 'glow' else int(x > -3.4) + int(x > 3.4)               # a third of the room each, so what is behind you costs nothing
            self.lots.setdefault((shell + kind, c.getTexture().getName() if c.getTexture() else '', part), (c, []))[1].append((c.node(), m, tuple(col[:3])))
        if z < 0.3 and tilt == 0 and not name.startswith(FLAT):
            self.marks.append((name, x, y, z, R, s))

    def melt(self, parent):
        """hang the melted meshes under parent; returns how many there are"""
        k = 0
        few = {}
        for (kind, tex, part), (src, pieces) in self.lots.items():
            few.setdefault((kind, tex), {})[part] = (src, pieces)
        lots = []
        for key, parts in few.items():
            if sum(p[0].getGeom(0).getPrimitive(0).getNumFaces() for _, ps in parts.values() for p in ps) < SPLIT:
                parts = {0: (next(iter(parts.values()))[0], [p for _, ps in parts.values() for p in ps])}
            lots += [(key, *v) for v in parts.values()]
        for (kind, tex), src, pieces in lots:
            gn, top = melt.join(pieces, f'{kind}-{tex}'); n = melt.dressed(src, gn, parent, top); k += 1
            if kind == 'shell-body':                                # walls last: the furniture in front already hides much of them
                CullBinManager.getGlobalPtr().addBin('shell', CullBinManager.BT_state_sorted, 25); n.setBin('shell', 0)
        self.lots = {}; return k

    def shadows(self):
        """a soft dark picture of the floor: shade under everything that stands on it and along the walls (alpha says how dark)"""
        px = 32; w, h = int(2 * W * px), int(2 * D * px); m = np.zeros((h, w), np.float32)
        for name, x, y, z, R, s in self.marks:
            for lo, hi in _feet(name):
                c = np.array([[lo[0], lo[1]], [hi[0], lo[1]], [hi[0], hi[1]], [lo[0], hi[1]]]) * s; c = c @ R[:2, :2].T + (x, y); u = (c + (W, D)) * px
                x0, y0 = np.maximum(np.floor(u.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(u.max(0)).astype(int) + 1, (w, h))
                if x1 <= x0 or y1 <= y0:
                    continue
                gy, gx = np.mgrid[y0:y1, x0:x1]; ins = np.ones(gx.shape, bool)
                for i in range(4):
                    a, b = u[i], u[(i + 1) % 4]; ins &= (b[0] - a[0]) * (gy - a[1]) - (b[1] - a[1]) * (gx - a[0]) >= -0.5
                m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], ins * 1.0)
        near, wide = _blur(m, 2), _blur(m, 9); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / px; wall = np.minimum(np.minimum(xx, 2 * W - xx), np.minimum(yy, 2 * D - yy))
        a = np.clip(0.5 * near + 0.42 * wide + 0.42 * np.exp(-wall / 0.45), 0, 0.82); img = np.zeros((h, w, 4), np.uint8); img[..., :3] = (10, 16, 26); img[..., 3] = (a * 255).astype(np.uint8)       # blue, green, red
        t = Texture('floor-shade'); t.setup2dTexture(w, h, Texture.T_unsigned_byte, Texture.F_rgba); t.setRamImage(img.tobytes()); t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp); return t


_FEET = {}
LOW = 0.42        # what is under this height throws a shade on the floor


def _feet(name):
    """find_feet from the list tools/build_art.py wrote; worked out here only for a model that is not in it"""
    if not _FEET:
        f = assets3d.ROOT / 'models' / 'feet.json'
        _FEET.update({n: [(b[:2], b[2:]) for b in v] for n, v in json.loads(f.read_text(encoding='utf8')).items()} if f.exists() else {})
    if name not in _FEET:
        _FEET[name] = find_feet(name)
    return _FEET[name]


def find_feet(name):
    """where a model comes near the floor: a list of boxes ((x, y), (x, y)) in its own space, one for each quarter-metre patch with something in it"""
    from panda3d.core import GeomVertexReader
    g = assets3d.load(name).find('**/lod0/+GeomNode') or assets3d.load(name).find('**/+GeomNode'); pts = []
    for i in range(g.node().getNumGeoms()):
        geom = g.node().getGeom(i).decompose(); r = GeomVertexReader(geom.getVertexData(), 'vertex'); V = []
        while not r.isAtEnd():
            v = r.getData3(); V.append((v[0], v[1], v[2]))
        pts += [(x, y) for x, y, z in V if z < LOW]
        for k in range(geom.getNumPrimitives()):            # big flat boards have no corners in their middle: walk over them too
            q = geom.getPrimitive(k); ids = [q.getVertex(m) for m in range(q.getNumVertices())]
            for t in range(0, len(ids) - 2, 3):
                a, b, c = (V[m] for m in ids[t:t + 3]); e = max(abs(b[0] - a[0]), abs(c[0] - a[0]), abs(b[1] - a[1]), abs(c[1] - a[1]))
                if e > 0.2 and min(a[2], b[2], c[2]) < LOW:
                    n = int(e / 0.06) + 1
                    for u in range(n + 1):
                        for w in range(n + 1 - u):
                            f, h = u / n, w / n; z = a[2] + (b[2] - a[2]) * f + (c[2] - a[2]) * h
                            if z < LOW:
                                pts.append((a[0] + (b[0] - a[0]) * f + (c[0] - a[0]) * h, a[1] + (b[1] - a[1]) * f + (c[1] - a[1]) * h))
    cells = {}
    for p in pts:
        cells.setdefault((math.floor(p[0] / 0.25), math.floor(p[1] / 0.25)), []).append(p)
    return [(np.min(c, 0), np.max(c, 0)) for c in cells.values()]


def _blur(m, r):
    """a box blur, twice, with numpy alone"""
    k = 2 * r + 1
    for _ in range(2):
        for ax in (0, 1):
            c = np.cumsum(np.pad(m, [(r + 1, r) if a == ax else (0, 0) for a in (0, 1)], mode='edge'), axis=ax); n = m.shape[ax]
            m = (np.take(c, np.arange(k, n + k), ax) - np.take(c, np.arange(0, n), ax)) / k
    return m


# ---------------------------------------------------------------- the room
def flame(gl, p, k=1.0, col=(1.0, 0.78, 0.4)):
    """a candle flame: a bright drop with a warm foot"""
    v, f = geo.cone(0.012 * k, 0.05 * k, 7); gl.add(v, f, col, o=(p[0], p[1], p[2] + 0.012 * k)); v, f = geo.blob(0.0125 * k, 1); gl.add(v, f, tuple(min(1, c * 1.25 + 0.1) for c in col), o=(p[0], p[1], p[2] + 0.012 * k), fix=False)


def _root():
    from .game import ROOT
    return ROOT


def card(h, tex, x0, x1, z0, z1, pos, deg):
    from .home import card as c
    return c(h.node, tex, x0, x1, z0, z1, Point3(*pos), deg)


def sign(h, S, title, sub, x, y, z, w, deg, col=CREAM):
    """a dark wooden name board with painted letters, w metres wide, facing the way of deg"""
    S.put('home_plaque', x, y, z, deg, w, tint=(0.5, 0.46, 0.46)); n = rot_z(math.radians(deg)) @ np.array([0, -1.0, 0]); p = Point3(x + n[0] * 0.026 * w, y + n[1] * 0.026 * w, z); k = w * (0.085 if sub else 0.1); k = min(k, w * 1.5 / max(1, len(title)))
    for text, dz, size in ((title, 0.012 * w if sub else -0.03 * w, k), (sub, -0.088 * w, min(0.05 * w, w * 1.62 / max(1, len(sub))))):
        if text:
            t = text3d(h.names, text, h.g.font, p + Vec3(0, 0, dz), size, col); t.setH(deg); t.node().clearShadow()


def build(h):
    """fill h.node with the room; h is the Home"""
    h.light = LIGHT.get(h.g.save['quality'], 0); S = Set(h.light); h.names = h.node.attachNewNode('names'); h.solid, h.items = [], []; own = h.owned; g = h.g; gl = h.gl; P3 = Point3
    _shell(S); it, so = h.items.append, h.solid.append
    it((P3(6.8, -D + 0.4, 1.2), 'Go outside', ('leave_home',), 1.6)); S.put('home_mat', 6.8, -6.05)
    # the fire
    S.put('home_hearth', -9.85, 0, 0, 90); h.fire_pos = P3(-9.2, 0, 0.6); look.flames(h.node.attachNewNode('fire'), ((-9.28, 0.0, 0.3, 0.95, 0.85, 1.0), (-9.2, -0.26, 0.24, 0.6, 0.6, 5.3), (-9.2, 0.27, 0.24, 0.55, 0.52, 9.1)))
    from .world import glow_texture
    cm = CardMaker('fireglow'); cm.setFrame(-1, 1, -1, 1); fg = h.node.attachNewNode(cm.generate()); fg.setPos(-9.0, 0, 0.6); fg.setBillboardPointEye(); fg.setTexture(glow_texture(128, (1, 0.6, 0.25))); look.additive(fg); fg.setColorScale(1, 0.6, 0.3, 0.45); h.fire_glow = fg
    last = g.save['last_liked'] or (g.save['owned'][0] if g.save['owned'] else 'teacup'); S.put('home_frame', -9.02, 0, 2.2, 90, 1.18); card(h, g.world.cover_tex(last), -0.59, 0.59, 0, 1.55, (-8.995, 0, 2.2), 90)
    for y, k in ((-1.75, 1.0), (-1.45, 0.75), (1.35, 0.8), (1.7, 1.05)):
        _candle(h, S, -9.1, y, 2.07, k)
    if 'globe' in own:
        S.put('keep_globe', -9.0, 0.98, 2.07, 90, 1.25)
    so((-9.3, 0, 2.0)); it((P3(-8.2, 0, 0.8), 'Warm up by the fire (rank and quests)', ('profile',), 2.4))
    _lounge(h, S); _library(h, S); _profile(h, S); _trophies(h, S); _gallery(h, S); _collection(h, S); _desk(h, S); _stars(h, S); _bed_tv(h, S); _green(h, S); _shop(h, S); _letters(h, S)
    for t in list(h.names.findAllMatches('**/+TextNode')):           # the painted names never change: plain meshes, joined
        s = h.names.attachNewNode(t.node().generate()); s.setMat(t.getMat()); s.setState(t.getState()); t.removeNode()
    h.names.flattenStrong()
    # shade under everything, then all of it into the room
    [_feet(m[0]) for m in S.marks]; t = away(S.shadows); cm = CardMaker('floor-shade'); cm.setFrame(-W, W, -D, D); f = h.node.attachNewNode(cm.generate()); f.setP(-90); f.setZ(0.034); f.setTexture(t); f.setTransparency(TransparencyAttrib.M_alpha); f.setDepthWrite(False); f.setBin('fixed', 5); look.unlit(f)
    h.meshes = S.melt(h.node)
    _sun(h)


def _shell(S):
    for i in range(9):
        for j in range(4):
            S.put(('home_floor', 'home_floor_b')[(i * 5 + j * 3 + i * j) % 2], -11.25 + 2.5 * i, -5.25 + 3.5 * j)
    for i in range(8):
        a, b = BACK[i:i + 2]; S.put(('home_wall', 'home_wall_b')[i % 2], (a + b) / 2, D, 0, 0, sx=(b - a) / 2.4)
        a, b = FRONT[i:i + 2]; S.put('home_window' if i == 1 else 'home_doorway' if i == 6 else ('home_wall_b', 'home_wall')[i % 2], (a + b) / 2, -D, 0, 180, sx=1.0 if i in (1, 6) else (b - a) / 2.4)
    for x in BACK[1:-1]:
        if x != 4.3:                                              # the trophy cabinet and the collection case hide those two joints
            S.put('home_post', x, D, 0, 0)
    for x in FRONT[1:-1]:
        if x != 3.0:
            S.put('home_post', x, -D, 0, 180)
    for x in TRUSS:
        S.put('home_truss', x, 0, H, 90)
        if x in BACK and x != -6.6:                               # not in front of the library
            S.put('home_brace', x, D, 0, 0)
        if x in FRONT:
            S.put('home_brace', x, -D, 0, 180)
    for side, spans in ((-1, ((-7.0, -5.8, 0), (-5.8, -3.2, 1), (-3.2, 0, 0), (0, 3.2, 0), (3.2, 5.8, 1), (5.8, 7.0, 0))), (1, ((-7.0, -5.1, 0), (-5.1, -1.9, 0), (-1.9, 1.3, 0), (1.3, 3.2, 0), (3.2, 5.8, 1), (5.8, 7.0, 0)))):
        for i, (a, b, win) in enumerate(spans):
            S.put('home_window' if win else ('home_wall', 'home_wall_b')[i % 2], side * W, (a + b) / 2, 0, -90 * side, sx=(b - a) / (2.6 if win else 2.4))
            if b < 6.9 and b != 0:
                S.put('home_post', side * W, b, 0, -90 * side)
        S.put('home_gable', side * W, 0, H, -90 * side)
        for y in (-D, D):
            S.put('home_post', side * (W - 0.02), y - math.copysign(0.02, y), 0, -90 * side, 1.15)
    ang = math.degrees(math.atan2(RIDGE, D))
    for i in range(8):
        for side in (-1, 1):
            for k in (0, 1):
                S.put('home_roof', -W + 1.25 + 2.5 * i, side * D * (0.75 - 0.5 * k), H + RIDGE * (0.25 + 0.5 * k), 180 if side > 0 else 0, tilt=ang, sx=2.5 / 2.4)
    for i in range(4):
        x = -7.5 + 5 * i; S.put('home_beam', x, 0, H + RIDGE - 0.2)
        for side in (-1, 1):
            S.put('home_beam', x, side * 3.5, H + RIDGE / 2 - 0.17, s=0.8, sx=1.25)


def _letters(h, S):
    """beside the door: the rack for the letters you had sent home from the post office of Kettleton"""
    from .kettleplay import SLOTS
    x0, y0, z0 = 9.05, -D + 0.13, 1.06; q = [i for i in h.g.save.d.get('letters', []) if i in GAME][:SLOTS]
    if assets3d.load('po_rack') is None or assets3d.load('po_letter') is None:
        return
    S.put('po_rack', x0, y0, z0, 180, 0.94)
    for k, gid in enumerate(q):
        i, j = k % 4, 2 - k // 4; x, y, z = x0 + (0.6 - 0.4 * i) * 0.94, y0 + 0.17 + 0.02 * (k % 2), z0 + (0.032 + 0.405 * j) * 0.94; S.put('po_letter', x, y, z, 180, 1.0); card(h, h.g.world.cover_tex(gid), -0.045, 0.045, 0, 0.12, (x - 0.09, y + 0.016, z + 0.075), 180)
    sign(h, S, 'Letters', f"{len(h.g.save.d.get('letters', []))} from Kettleton" if q else 'The post halt in Kettleton sends them', x0, y0 + 0.02, z0 + 1.62, 1.0, 180); h.items.append((Point3(x0, y0 + 0.6, 1.6), 'Read your letters', ('letters',), 1.7))


def _candle(h, S, x, y, z, k=1.0):
    """a loose candle on a shelf (wax drawn here, there is no model of one alone)"""
    v, f = geo.cylinder(0.034, 0.17 * k, 14); h.b.add(v, f, (0.9, 0.84, 0.7), o=(x, y, z)); v, f = geo.cylinder(0.055, 0.012, 16); h.b.add(v, f, (0.62, 0.46, 0.2), o=(x, y, z)); flame(h.gl, (x, y, z + 0.17 * k + 0.008), 1.3)


def _lounge(h, S):
    own, so, it = h.owned, h.solid.append, h.items.append
    S.put('home_rug_lounge', -6.0, 0, 0.002, 90, 0.96)
    if 'rug' in own:
        S.put('home_rug_planet', 7.0, 2.0, 0.002)
    S.put('home_sofa', -3.5, 0, 0, -90); h.solid += [(-3.5, -1.0, 0.7), (-3.5, 0, 0.7), (-3.5, 1.0, 0.7), (-3.5, 1.7, 0.4), (-3.5, -1.7, 0.4)]
    for y, a in ((-3.05, 140), (3.05, 40)):
        S.put('home_armchair', -6.5, y, 0, a); so((-6.5, y, 0.65))
    S.put('home_footstool', -7.05, -1.75, 0, 20); so((-7.05, -1.75, 0.34))
    S.put('home_coffee', -5.2, 0); so((-5.2, 0, 0.75))
    if 'cocoa' in own:
        S.put('keep_cocoa', -5.32, 0.12, 0.487, -80, 1.0)
    S.put('home_lamp', -3.3, 2.6, glow=False if 'lamp' in own else None)
    if 'lamp' in own:
        S.put('keep_lamp', -3.3, 2.6, 1.36, 0, 2.0)
    h.lamp_pos = Point3(-3.3, 2.6, 1.75); so((-3.3, 2.6, 0.25))
    h.cat = assets3d.place(h.node, 'home_cat', (-6.25, 1.25, 0.03), None, 1.12); h.cat.setH(-35); S.marks.append(('home_cat', -6.25, 1.25, 0, rot_z(math.radians(-35)), 1.12))
    it((Point3(-6.25, 1.25, 0.4), 'Pet the cat', ('pet',), 1.4)); so((-6.25, 1.25, 0.4))


def _library(h, S):
    x0, y = -9.0, 6.82; S.put('home_library', -6.2, y); owned = list(h.g.save['owned']); n = len(owned)
    slots = [(x0 + 1.4 * bay + 0.7 + k * 0.435, z) for z in (1.482, 0.782, 2.182, 0.082) for bay in range(4) for k in (-1, 0, 1)]; cm = CardMaker('box'); cm.setFrame(-0.2, 0.2, 0, 0.54)
    for i, (x, z) in enumerate(slots):
        if i < n:
            v, f = geo.box(0.42, 0.07, 0.56, z); h.b.add(v, f, (0.17, 0.12, 0.1), o=(x, y - 0.33, 0)); c = h.node.attachNewNode(cm.generate()); c.setPos(x, y - 0.367, z + 0.01); c.setTexture(h.g.world.cover_tex(owned[i])); look.unlit(c)
        else:
            q = (i * 7 + i // 5) % 13; S.put('home_curio' if q == 4 else 'home_curio_b' if q == 9 else 'home_books_' + 'abcde'[(i * 3 + i // 4) % 5], x, y, z, s=0.86)
    sign(h, S, 'LIBRARY', f"{n} game{'s' if n != 1 else ''} on the shelf" if n else 'Games you get show up here', -6.2, y - 0.52, 3.36, 2.1, 0)
    h.solid += [(x, 6.58, 0.5) for x in np.arange(x0 + 0.5, -3.4, 0.9)]; h.items.append((Point3(-6.2, 5.78, 1.3), 'Open your game library', ('library',), 2.6))


def _profile(h, S):
    g, y, so, it = h.g, 6.8, h.solid.append, h.items.append; k = 0.84; z0 = 1.24
    S.put('home_corkboard', 0, y, z0, 0, k); bw, bh = 3.6 * k, 2.25 * k; zc = z0 + (2.75 * k - bh) / 2; card(h, boards.profile_board(_root(), g.profile_data()), -bw / 2, bw / 2, 0, bh, (0, y - 0.05, zc), 0)
    for sx in (-1, 1):                                            # four brass pins hold the sheet
        for z in (zc + 0.06, zc + bh - 0.06):
            v, f = geo.blob(0.022, 2); h.b.add(v, f, (0.8, 0.6, 0.3), o=(sx * (bw / 2 - 0.06), y - 0.06, z))
    S.put('home_console', 0, y - 0.02)
    for x, dz in ((-0.75, 1.043), (-0.66, 1.093), (0.78, 1.043)):
        flame(h.gl, (x, y - 0.27 - (0.1 if x == -0.66 else 0), dz + 0.155), 1.15)
    S.put('tier_gem', 0, y - 0.3, 0.925, 0, 0.95, glow=boards.TIER_COL[g.tier()]); h.solid += [(-0.8, 6.46, 0.45), (0.8, 6.46, 0.45)]
    it((Point3(0, 5.76, 1.6), 'Look at your Traveler Profile (rank and quests)', ('profile',), 2.6))
    S.put('home_gramophone', -2.45, 5.75, 0, -12); so((-2.45, 5.75, 0.4)); it((Point3(-2.45, 5.75, 1.1), 'Cabin music (gramophone)', ('music',), 1.5)); h.spot_profile = Point3(0, D - 1.6, 3.4)


def _trophies(h, S):
    g = h.g; cx, y = 4.4, 6.8; S.put('home_cabinet', cx, y); rows = g.quest_rows()
    for i, (text, prog, goal, pts, done, claimed) in enumerate(rows[:4]):
        x = cx + (-0.9, 0.9)[i % 2]; z = 1.318 if i < 2 else 0.527
        S.put('home_cup', x, y - 0.27, z, 0, 0.98 if i < 2 else 0.84, tint=None if done else (0.2, 0.19, 0.24)); sign(h, S, text.split(' in ')[0][:26], 'Done' if done else f'{min(prog, goal)} / {goal}', x, y - 0.66, z - 0.118, 0.84, 0, CREAM if not done else (0.72, 0.95, 0.62, 1))
    S.put('tier_gem', cx, y - 0.3, 2.118, 0, 1.5, glow=boards.TIER_COL[g.tier()]); sign(h, S, 'TROPHIES', f"{sum(1 for r in rows if r[4])} of {len(rows)} quests done", cx, y - 0.66, 3.32, 2.0, 0)
    h.solid += [(3.2, 6.55, 0.5), (4.4, 6.55, 0.5), (5.6, 6.55, 0.5)]; h.items.append((Point3(cx, 5.55, 1.3), 'Look at your trophies (quests to claim)', ('profile',), 2.4)); h.spot_trophy = Point3(cx, 5.15, 3.2)


def _gallery(h, S):
    g = h.g; x = W - 0.2; wish = list(g.save['wish']); ys = (-4.3, -2.7, -1.1, 0.5)
    for i in range(8):
        yy = ys[i % 4]; z0 = 2.15 if i < 4 else 0.42; S.put('home_frame', x, yy, z0, -90)
        if i < min(8, len(wish)):
            gid = wish[i]; gm = GAME[gid]; card(h, g.world.cover_tex(gid), -0.5, 0.5, 0, 1.32, (x - 0.022, yy, z0), -90)
            sign(h, S, gm['title'][:20], f"{GENRES[gm['genre']][0]}  ·  {'Free' if gm['price'] == 0 else '$%.2f' % gm['price']}", x - 0.06, yy, z0 - 0.24, 1.0, -90); h.items.append((Point3(x - 0.8, yy, z0 + 0.66), f"Look at {gm['title']}", ('game', gid), 1.1))
        else:
            sign(h, S, 'Room for a wish', '', x - 0.04, yy, z0 + 0.66, 0.72, -90)
    n = len(wish); sign(h, S, 'WISHLIST', f"{n} game{'s' if n != 1 else ''} you liked" if n else 'Swipe right in Game Match on Lumen', x - 0.12, -1.9, 3.8, 1.5, -90)
    S.put('home_runner', W - 1.25, -1.9, 0.002); h.items.append((Point3(W - 1.9, -1.9, 1.5), 'Open your wishlist', ('wishlist',), 2.6)); h.spot_wish = Point3(W - 1.8, -1.9, 3.6)


def _collection(h, S):
    from .home import ITEM_HINT
    cx, y = 3.3, -6.8; S.put('home_case', cx, y, 0, 180); owned = [it for it in SHOP_ITEMS if it[0] in h.owned]; n = len(owned)
    for i, it in enumerate(owned[:8]):
        x = cx + (-1.55, -0.52, 0.52, 1.55)[i % 4]; z = 0.827 if i < 4 else 1.667; nm = KEEP.get(it[0]) or KEEP_KIND.get(it[3], 'keep_books'); S.put(nm, x, y + 0.27, z, 180, 1.12)
        if nm == 'keep_painting':
            card(h, h.g.world.cover_tex(it[4]), -0.14, 0.14, 0.03, 0.262, (x, y + 0.27 + 0.004, z), 180)
        sign(h, S, it[1][:20], ITEM_HINT[it[3]], x, y + 0.66, z - 0.11, 0.86, 180)
    sign(h, S, 'COLLECTION', f"{n} item{'s' if n != 1 else ''} from the Points Shop" if n else 'Buy items on Bazaar and they show up here', cx, y + 0.68, 3.02, 2.1, 180)
    h.solid += [(1.8, -6.58, 0.5), (3.3, -6.58, 0.5), (4.8, -6.58, 0.5)]; h.items.append((Point3(cx, -5.58, 1.3), 'Look at your collection', ('room',), 2.4))


def _desk(h, S):
    g = h.g; y = -6.8; S.put('home_frame_wide', -1.0, y, 1.15, 180); card(h, boards.taste_board(_root(), g.save['taste'], GENRES, GENRE_COL), -1.3, 1.3, 0, 1.85, (-1.0, y + 0.024, 1.15), 180)
    h.items.append((Point3(-1.0, -5.76, 1.6), 'Look at your taste map', ('taste',), 2.2)); dx, dy = -5.3, -6.32
    S.put('home_desk', dx, dy, 0, 180); S.put('home_stool', dx + 0.12, dy + 0.78, 0, 168); cm = CardMaker('pc'); cm.setFrame(-0.31, 0.31, 0.915, 1.315); pc = h.node.attachNewNode(cm.generate()); pc.setPos(dx, dy + 0.002, 0); pc.setH(180); pc.setColor(0.1, 0.16, 0.2, 1); look.unlit(pc)
    for text, z, s, col in (('IndieVerse', 1.15, 0.1, (0.72, 0.98, 0.82, 1)), ('your wishlist is one key away', 1.03, 0.034, (0.5, 0.78, 0.66, 1))):
        t = text3d(h.node, text, g.font, Point3(dx, dy + 0.008, z), s, col); t.setH(180)
    if 'crystal' in h.owned:
        S.put('keep_crystal', dx - 0.55, dy - 0.02, 0.828, 180, 1.1)
    h.solid += [(dx - 0.45, -6.5, 0.42), (dx + 0.45, -6.5, 0.42)]; h.items.append((Point3(dx, dy + 0.7, 1.1), 'Check your wishlist on the computer', ('wishlist',), 1.5))


def _stars(h, S):
    g = h.g; cx, cy = 1.6, -0.6; S.put('home_rug_star', cx, cy, 0.002, 0, 1.02); S.put('home_startable', cx, cy); S.put('home_orrery', cx, cy, 0.952); visited = set(g.save['visited']); h.orbit_nodes = []
    orr = h.orrery = h.node.attachNewNode('orrery'); orr.setPos(cx, cy, 0.952)
    for i, p in enumerate(PLANETS):
        pn = orr.attachNewNode(f'orbit{i}'); c = hexc(p['ground'][1]) if p['id'] in visited else (0.2, 0.19, 0.2); m = assets3d.place(pn, 'home_planetball', ((0.28 + i * 0.075) * 1.4, 0, 0.364), None, (0.024 + p['radius'] * 0.0007) * 1.4); m.setColorScale(*[min(1.6, v * 1.5 + 0.08) if p['id'] in visited else v for v in c], 1)
        pn.setH(i * 47); h.orbit_nodes.append((pn, 30 / (1 + i * 0.6)))
    sign(h, S, 'GALAXY MAP', f"{len(visited)} of {len(PLANETS)} worlds visited", cx, cy - 1.51, 0.8, 0.95, 0); h.solid.append((cx, cy, 1.55)); h.items.append((Point3(cx, cy, 1.4), 'Look at your galaxy map (star map)', ('map',), 2.6))


def _bed_tv(h, S):
    g = h.g; bx, by = 8.45, 5.45; S.put('home_bed', bx, by); S.put('home_nightstand', 6.98, 6.42)
    if 'ghost' in h.owned:
        S.put('keep_ghost', bx + 0.62, by + 0.42, 0.73, 12, 1.15)
    h.solid += [(bx, 4.8, 1.0), (bx, 5.9, 1.0), (6.98, 6.42, 0.35)]; h.items.append((Point3(bx - 1.15, 4.3, 0.8), 'Take a nap', ('nap',), 1.6))
    tx, ty = -8.72, -6.42; S.put('home_tv', tx, ty, 0, 180); card(h, g.world.cover_tex((g.save['owned'] or ['pipmoon'])[0]), -0.66, 0.66, 0.735, 1.525, (tx + 0.14, ty + 0.262, 0), 180)
    S.put('home_beanbag', -9.05, -4.6, 0, 195); S.put('home_beanbag', -7.85, -4.75, 0, 150, 0.94, tint=(1.25, 0.86, 0.6))
    h.solid += [(-9.2, -6.55, 0.5), (-8.2, -6.55, 0.5), (-9.05, -4.6, 0.45), (-7.85, -4.75, 0.45)]; h.items.append((Point3(-8.6, -5.35, 1.0), 'Play a game on the TV', ('library',), 1.8))


def _green(h, S):
    own, so, gl = h.owned, h.solid.append, h.gl
    for nm, x, y, a, s in (('home_plant', -9.35, 2.72, 40, 0.95), ('home_plant_c', -2.95, 6.35, 100, 1.0), ('home_plant_b', 9.35, -6.35, 0, 1.1), ('home_plant_b', -9.42, 6.4, 70, 1.0), ('home_plant_c', 9.3, 2.35, 200, 0.95)):
        if (x, y) == (9.35, -6.35) and 'decor:arcade' in own:
            continue
        S.put(nm, x, y, 0, a, s); so((x, y, 0.38))
    for x, y, a in ((-2.6, 3.4, 0), (2.3, 3.6, 80), (-6.6, -4.9, 190)):
        S.put('home_hanging', x, y, H - 1.13, a)
    if 'cauldron' in own:
        S.put('keep_cauldron', -2.95, -6.15, 0, 20, 2.5); so((-2.95, -6.15, 0.45))
    mood = MOOD.get(h.g.save.get('mood', 'warm'), MOODS[0]); cols = mood[3]; k = 0
    for x in (-2.6, 2.3, 5.5):                                    # bulbs on a cord, looped under the roof beams
        n = 36; pts = []
        for i in range(n + 1):
            t = i / n; y = -6.4 + 12.8 * t; pts.append((x, y, H - 0.15 - math.sin((t * 6 % 1) * math.pi) * 0.24))
        for a, b in zip(pts, pts[1:]):
            _rod(h.b, a, b, 0.006, (0.12, 0.1, 0.09))
        for i, p in enumerate(pts[1:-1]):
            c = cols[k % 3]; k += 1; v, f = geo.cylinder(0.012, 0.03, 6); h.b.add(v, f, (0.2, 0.16, 0.1), o=(p[0], p[1], p[2] - 0.03)); v, f = geo.blob(0.027, 1, squash=1.35); gl.add(v, f, tuple(min(1, q * 0.86 + 0.14) for q in c), o=(p[0], p[1], p[2] - 0.06), fix=False)
    cx, cy, cz = -4.6, 0.0, H + 0.45; S.put('home_chandelier', cx, cy, cz)
    for i in range(8):
        a = i / 8 * math.tau; flame(gl, (cx + math.cos(a) * 0.9, cy + math.sin(a) * 0.9, cz + 0.085 + 0.13 + 0.03 * (i % 3) + 0.006), 1.9, cols[i % len(cols)])
    h.chandelier = Point3(cx, cy, cz); h.chandelier_col = mood[4]


def _rod(b, p, q, r, col):
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); z = d / L; x = np.cross(z, (1.0, 0, 0)); x /= np.linalg.norm(x); v, f = geo.cylinder(r, L, 4); b.add(v, f, col, M=np.stack([x, np.cross(z, x), z], 1), o=p)


def _shop(h, S):
    """what was bought in the Star Shop; the places are Home.DECOR_SPOTS"""
    for iid, (x, y, a, r) in h.DECOR_SPOTS.items():
        if 'decor:' + iid not in h.owned:
            continue
        z = 0.0
        if iid == 'bonsai':
            S.put('home_plinth', x, y, 0, a); z = 0.703
        if iid == 'telescope':
            a += 180                                              # the new one looks out of the window over its far end
        S.put('decor_' + iid, x, y, z, a); h.solid.append((x, y, r)); do = {'piano': (1.2, 'Play a little tune on the piano', 'music'), 'jukebox': (1.1, 'Pick a song on the jukebox', 'music'), 'arcade': (1.1, 'Play your games on the arcade cabinet', 'library')}.get(iid)
        if do:
            h.items.append((Point3(x - do[0], y, 1.2), do[1], (do[2],), 1.4))


# ---------------------------------------------------------------- light through the windows
def _beam_picture():
    """soft edges, brighter near the window"""
    n = 128; v, u = np.mgrid[0:n, 0:n].astype(np.float32) / (n - 1); e = np.clip(u / 0.22, 0, 1) * np.clip((1 - u) / 0.22, 0, 1); a = (e * e * (3 - 2 * e)) * v ** 0.9 * np.clip((1 - v) / 0.3, 0, 1); img = np.full((n, n, 4), 255, np.uint8); img[..., 3] = (a * 255).astype(np.uint8)
    t = Texture('beam'); t.setup2dTexture(n, n, Texture.T_unsigned_byte, Texture.F_rgba); t.setRamImage(img.tobytes()); t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp); return t


def _pool_picture():
    """the window's four panes, out of focus, for the patch of light on the floor"""
    n = 128; v, u = np.mgrid[0:n, 0:n].astype(np.float32) / (n - 1); m = ((np.abs(u - 0.5) < 0.36) & (np.abs(v - 0.5) < 0.36) & (np.abs(u - 0.5) > 0.018) & (np.abs(v - 0.5) > 0.018)).astype(np.float32); m = _blur(m, 3); img = np.full((n, n, 4), 255, np.uint8); img[..., 3] = (m * 255).astype(np.uint8)
    t = Texture('pool'); t.setup2dTexture(n, n, Texture.T_unsigned_byte, Texture.F_rgba); t.setRamImage(img.tobytes()); t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp); return t


def _sun(h):
    """dusty beams from the two windows by the sofa side and the desk: gold by day, a faint blue by night (light(h) sets which)"""
    from panda3d.core import Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter
    from .world import glow_texture
    r = h.beams = h.node.attachNewNode('beams'); tex, pool = _beam_picture(), _pool_picture(); rng = np.random.default_rng(3); motes = []
    for (wx, wy), inn, side in (((-W, 4.5), (1, 0), (0, 1)), ((-W, -4.5), (1, 0), (0, 1)), ((-5.3, -D), (0, 1), (1, 0)), ((W, 4.5), (-1, 0), (0, 1))):
        inn, side = np.array([*inn, 0.0]), np.array([*side, 0.0]); d = inn * 0.82 - np.array([0, 0, 0.72]) + side * 0.22; o = np.array([wx, wy, 0.0]) + inn * 0.12; vd = GeomVertexData('beam', GeomVertexFormat.getV3t2(), Geom.UH_static); vw, tw = GeomVertexWriter(vd, 'vertex'), GeomVertexWriter(vd, 'texcoord'); tr = GeomTriangles(Geom.UH_static); k = 0
        for j in range(6):                                        # thin sheets one above the other, seen from below or above as a volume
            z = 1.12 + j * 0.3; L = (z - 0.03) / 0.72
            for s, t in ((-0.86, 1), (0.86, 1), (0.86, 0), (-0.86, 0)):
                q = o + side * s + np.array([0, 0, z]) + d * (L if t == 0 else 0); vw.addData3(*[float(v) for v in q]); tw.addData2((s + 0.86) / 1.72, t)
            tr.addVertices(k, k + 1, k + 2); tr.addVertices(k, k + 2, k + 3); k += 4
        gm = Geom(vd); gm.addPrimitive(tr); gn = GeomNode('beam'); gn.addGeom(gm); n = r.attachNewNode(gn); n.setTwoSided(True); n.setTexture(tex); look.additive(n)
        a, b = o + np.array([0, 0, 1.05]), o + np.array([0, 0, 2.7]); p0, p1 = a + d * (a[2] - 0.04) / 0.72, b + d * (b[2] - 0.04) / 0.72; mid = (p0 + p1) / 2; ln = np.linalg.norm((p1 - p0)[:2]) * 1.35
        cm = CardMaker('pool'); cm.setFrame(-1.2, 1.2, -ln / 2, ln / 2); c = r.attachNewNode(cm.generate()); c.setTexture(pool); c.setPos(float(mid[0]), float(mid[1]), 0.05); c.setHpr(math.degrees(math.atan2(-inn[0], inn[1])), -90, 0); look.additive(c); c.setBin('fixed', 21)
        for _ in range(22):
            z = rng.uniform(1.1, 2.7); L = (z - 0.1) / 0.72; motes.append(o + side * rng.uniform(-0.8, 0.8) + np.array([0, 0, z]) + d * L * rng.uniform(0.05, 0.95))
    P = h.root.getPos(); m = h.motes = look.mote_cloud(motes, (1.0, 0.9, 0.7), glow_texture(32, (1.0, 0.95, 0.85))); m.reparentTo(r)


def light(h):
    """day or night: called when the player walks in"""
    h.beams.setColorScale(*((1.0, 0.86, 0.6, 0.17) if h.day else (0.45, 0.6, 1.0, 0.07)))
    h.motes.setColorScale(1, 1, 1, 0.45)
    if h.day:
        h.motes.show()
    else:
        h.motes.hide()
