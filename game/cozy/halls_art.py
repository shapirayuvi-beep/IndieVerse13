"""The six halls in the new look (stage R8 of the Blender redesign): only with COZY_ART=1 and only if the model files are there.

What a player can do in a hall is decided in halls.py alone. For the new look its builder runs as ever, but with a pencil that draws nothing (Nil), so walls,
steps, lamps, things to use and the mini-game come out exactly the same; then the room is dressed here with the models of art/halls. Models that share
images are melted into one mesh for each square of the floor.
"""
import math
import threading
import numpy as np
from panda3d.core import CardMaker, LMatrix4f, NodePath, Point3, SamplerState, Texture, TransparencyAttrib, Vec3, Vec4
from . import assets3d, boards, geo, look, melt
from .ahead import away, breathe
from .geo import rot_x, rot_z
from .home_art import _blur

CELL = 16.0; WIDE = {'open': 34.0}          # the valley is seen all at once, so bigger squares
_quiet = threading.local()


class Nil:
    """takes every drawing order and does nothing"""
    __array_ufunc__ = None                     # numpy leaves sums with it to us
    def __getattr__(self, k):
        if k.startswith('__array'):
            raise AttributeError(k)
        return self
    def __call__(self, *a, **k):
        breathe(); return self                 # the shape was worked out all the same: that is where the time goes
    def __mul__(self, o): return self
    __rmul__ = __add__ = __radd__ = __sub__ = __rsub__ = __truediv__ = __matmul__ = __rmatmul__ = __neg__ = __mul__
    def __getitem__(self, k): return self
    def __setitem__(self, k, v): pass
    def __iter__(self): return iter(())
    def __bool__(self): return False


NIL = Nil()


class Hush:
    """a drawing module, or one function of it, that falls silent while a new-look hall is being laid out on this thread"""
    def __init__(self, what): self.__dict__['_w'] = what
    def __getattr__(self, k): return NIL if quiet() else getattr(self._w, k)
    def __call__(self, *a, **k):
        breathe(); return NIL if quiet() else self._w(*a, **k)


def quiet():
    return getattr(_quiet, 'on', False)


def hush(on):
    _quiet.on = on


COMMON = ('hall_exit', 'hall_gate', 'hall_frame', 'hall_stand', 'hall_board', 'hall_boardpost', 'hall_sconce', 'hall_lantern', 'hall_pendant')
NEEDED = {
    'horror': ('manor_wall', 'manor_wall_b', 'manor_door', 'manor_door_wide', 'manor_window', 'manor_window_tall', 'manor_pilaster', 'manor_floor', 'manor_floor_b', 'manor_ceiling', 'manor_stairs', 'manor_balcony',
               'manor_shelf', 'manor_ladder', 'manor_sheet_sofa', 'manor_sheet_chair', 'manor_sheet_harp', 'manor_sheet_dresser', 'manor_table', 'manor_table_mid', 'manor_chair', 'manor_lectern', 'manor_clock',
               'manor_chandelier', 'manor_chandelier_fallen', 'manor_piano', 'manor_mantel'),
    'pvp': ('arena_stand', 'arena_cheek', 'arena_tunnel', 'arena_gate', 'arena_canopy', 'arena_banner', 'arena_sword', 'arena_inlay', 'arena_statue_a', 'arena_statue_b', 'iron_brazier') + tuple(f'crowd_{k}_{p}' for k in ('bear', 'rabbit', 'fox', 'mouse') for p in ('sit', 'up')),
    'puzzle': ('clock_wall', 'clock_wall_b', 'clock_wall_c', 'clock_dome', 'clock_dome_b', 'clock_dome_open', 'clock_cap', 'clock_floor', 'clock_corridor', 'clock_mouth', 'clock_gear_a', 'clock_gear_b', 'clock_gear_c', 'clock_face', 'clock_hour',
               'clock_minute', 'clock_pendulum', 'clock_orrery', 'clock_planet_a', 'clock_planet_b', 'clock_planet_c', 'clock_planet_d', 'clock_scope', 'clock_deck', 'clock_steps', 'clock_lever', 'clock_frame', 'clock_cube', 'clock_desk', 'clock_globe', 'clock_ladder'),
    'platformer': ('sky2_isle_a', 'sky2_isle_b', 'sky2_isle_big', 'sky2_deck', 'sky2_deck_b', 'sky2_mast', 'sky2_spar', 'sky2_shoe', 'sky2_nest', 'sky2_tramp', 'sky2_net', 'sky2_sail', 'sky2_sail_b', 'sky2_stack', 'sky2_pole', 'sky2_flag', 'sky2_start',
                   'sky2_star', 'sky2_bunting', 'sky2_scaffold', 'sky_isle_a', 'sky_isle_b', 'sky_isle_c', 'sky_sock', 'sky_kite', 'hearth_young', 'hearth_bush'),
    'open': ('lodge_wall', 'lodge_roof', 'lodge_gable', 'lodge_post', 'lodge_floor', 'lodge_table', 'lodge_drawers', 'lodge_gear', 'lodge_map', 'lodge_rolls', 'lodge_rug', 'lodge_globe', 'vale_cliff_a', 'vale_cliff_b', 'vale_fall', 'vale_arch', 'vale_arch_b',
             'vale_column', 'vale_column_b', 'vale_plinth', 'vale_bridge', 'ruin_tower', 'rock_arch', 'hearth_pine', 'hearth_pine_b', 'hearth_pine_c', 'hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d', 'hearth_bush', 'hearth_bush_b',
             'hearth_rock', 'hearth_rock_b', 'hearth_rock_c', 'hearth_rock_d', 'hearth_reeds', 'hearth_fern', 'hearth_pebbles', 'hearth_campfire'),
    'shop': ('trade_wall', 'trade_wall_b', 'trade_window', 'trade_arcade', 'trade_front', 'trade_screen', 'trade_beams', 'trade_coffer', 'trade_domering', 'trade_dome', 'trade_floor', 'trade_slate', 'trade_boards',
             'trade_carpet', 'trade_round', 'trade_hwall', 'trade_rib', 'trade_vault', 'trade_plates', 'trade_launch', 'trade_door', 'trade_stand', 'trade_dais', 'trade_counter', 'trade_starlamp', 'trade_seat', 'trade_paints',
             'trade_bench', 'trade_splash', 'trade_tube', 'trade_moodlamp', 'trade_case', 'trade_turntable', 'trade_arm', 'trade_tank', 'trade_console', 'trade_hanglamp', 'trade_tools', 'prop_crate', 'prop_barrel',
             'home_plant', 'home_plant_b', 'home_plant_c', 'keep_books', 'keep_cauldron', 'keep_crystal', 'keep_fern', 'keep_ghost', 'keep_globe', 'keep_lamp', 'keep_record'),
    'cozy': ('tea_wall', 'tea_wall_b', 'tea_window', 'tea_gable', 'tea_frame', 'tea_purlin', 'tea_roof', 'tea_roof_light', 'tea_floor', 'tea_floor_b', 'tea_stall', 'tea_stall_b', 'tea_awning', 'tea_bar', 'tea_dresser', 'tea_dresser_b', 'tea_pots',
             'tea_herbs', 'tea_stove', 'tea_fountain', 'tea_planter', 'tea_chair_a', 'tea_chair_b', 'tea_chair_c', 'tea_chair_d', 'tea_table', 'tea_table_b', 'tea_leaves', 'tea_jar', 'tea_kettle', 'hearth_tree', 'home_armchair', 'home_rug_star', 'home_rug_planet'),
}
FLAT = ('trade_wall', 'trade_window', 'trade_arcade', 'trade_front', 'trade_screen', 'trade_beams', 'trade_coffer', 'trade_dome', 'trade_floor', 'trade_slate', 'trade_boards', 'trade_carpet', 'trade_round', 'trade_hwall', 'trade_rib', 'trade_vault', 'trade_plates', 'trade_launch', 'trade_door', 'trade_splash', 'lodge_wall', 'lodge_roof', 'lodge_gable', 'lodge_floor', 'lodge_rug', 'clock_wall', 'clock_dome', 'clock_cap', 'clock_floor', 'clock_corridor', 'clock_mouth', 'clock_frame', 'sky2_net', 'sky2_sail', 'sky2_isle', 'sky2_deck', 'sky2_spar', 'arena_stand', 'arena_canopy', 'arena_cheek', 'arena_tunnel', 'arena_gate', 'arena_inlay', 'crowd_', 'tea_wall', 'tea_window', 'tea_gable', 'tea_frame', 'tea_roof', 'tea_purlin', 'tea_floor', 'tea_awning', 'home_rug',
        'manor_wall', 'manor_door', 'manor_window', 'manor_floor', 'manor_ceiling', 'manor_pilaster')          # no shade of their own on the floor, and light meshes are enough
SPARSE = 400          # triangles: a lighter mesh with fewer than this looks crumpled from close by
WHOLE = ('trade_paints', 'trade_bench', 'trade_counter', 'trade_arm', 'trade_tools', 'trade_tank', 'trade_console', 'trade_case', 'trade_tube', 'tea_dresser', 'clock_floor', 'trade_floor', 'trade_slate', 'trade_dome', 'arena_tunnel', 'manor_chandelier')          # a lighter mesh would spoil their pattern or outline
PLAIN = ('tea_roof', 'tea_gable', 'tea_frame', 'tea_floor', 'tea_purlin', 'manor_wall', 'manor_floor', 'manor_ceiling', 'manor_pilaster')


def ready(genre):
    """is the new look on and are all the models of this hall here?"""
    if assets3d.on() and genre in NEEDED:
        assets3d.ask(COMMON + NEEDED[genre])
    return assets3d.on() and genre in NEEDED and all(assets3d.load(n) is not None for n in COMMON + NEEDED[genre])


_faces, _levels = {}, {}


def level(src, lv, least=SPARSE):
    """the lighter mesh lv of a model, or a fuller one where that mesh is missing or too poor to keep its shape (jars, the console)"""
    want = (src.getName(), str(src.getTag('set')), lv, least, id(src))
    if want in _levels:
        return _levels[want]
    while lv:
        n = src.find(f'**/lod{lv}'); k = (src.getName(), str(src.getTag('set')), lv, id(src))
        if not n.isEmpty() and k not in _faces:
            _faces[k] = sum(g.getPrimitive(0).getNumFaces() for p in [n, *n.findAllMatches('**/+GeomNode')] if p.node().isGeomNode() for g in p.node().getGeoms())
        if not n.isEmpty() and _faces[k] >= least:
            break
        lv -= 1
    _levels[want] = lv; return lv


def unit(deg):
    a = math.radians(deg); return math.sin(a), -math.cos(a)


_parts = {}


def _pieces(name, src, lv):
    """the meshes of one step of a model: (kind, image, the node with its looks, the mesh itself); asked for with every copy, so it is kept"""
    got = _parts.get((name, lv))
    if got is None or got[0] is not src:
        out = []
        for c in src.findAllMatches('**/+GeomNode'):
            nm = c.getName()
            if not ((nm[:3] == 'lod' and nm[3:] != str(lv)) or (nm[:4] == 'leaf' and nm[4:] != str(lv)) or nm == 'far'):
                out.append(('body' if nm[:3] == 'lod' else 'leaf' if nm[:4] == 'leaf' else nm, c.getTexture().getName() if c.getTexture() else '', c, c.node()))
        got = _parts[(name, lv)] = (src, out)
    return got[1]


_bounds = {}          # the models' far corners, asked for with every copy


class Stage:
    """collects copies of models and melts them: one mesh for each set of images in each square of the hall"""
    least, thin = SPARSE, None          # thin(name, node, kind, far): a mesh lighter still, for things seen from afar

    def __init__(self, low=False, cell=CELL):
        self.lots, self.marks, self.low, self.glows, self.cell = {}, [], low, [], cell

    def put(self, name, x, y, z=0.0, deg=0.0, s=1.0, tilt=0.0, sx=1.0, sy=1.0, sz=1.0, tint=None, glow=None, lv=None, roll=0.0, leaf=None, skew=None):
        """deg turns round the upright axis, tilt lifts the far side; sx, sy, sz stretch along the model's own axes; glow False leaves the lit part out, a colour tints it"""
        src = assets3d.load(name)
        if tilt or roll:
            R = rot_z(math.radians(deg)) @ rot_x(math.radians(tilt)) @ (geo.rot_y(math.radians(roll)) if roll else np.eye(3)); m = LMatrix4f.scaleMat(s * sx, s * sy, s * sz) * geo.to_mat4(R, np.array([x, y, z], float))
        else:                                                         # nearly all of them stand upright: the same, written out
            a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); R = None; m = LMatrix4f(ca * s * sx, sa * s * sx, 0, 0, -sa * s * sy, ca * s * sy, 0, 0, 0, 0, s * sz, 0, x, y, z, 1)
        if skew is not None:                                          # a crooked house: what is higher stands further to the side (offset x, y; per metre x, y; from height)
            m = m * LMatrix4f(1, 0, 0, 0, 0, 1, 0, 0, skew[2], skew[3], 1, 0, skew[0] - skew[2] * skew[4], skew[1] - skew[3] * skew[4], 0, 1)
        lv = (1 if (self.low or name.startswith(PLAIN)) and not name.startswith(WHOLE) else 0) if lv is None else lv
        far = lv == 2; lv = level(src, lv, 0 if name.startswith('crowd_') else self.least)
        for kind, tex, c, node in _pieces(name, src, lv):
            if kind == 'glow' and glow is False:
                continue
            col = glow if kind == 'glow' and glow is not None else tint if kind == 'body' and tint is not None else leaf if kind == 'leaf' and leaf is not None else (1.0, 1.0, 1.0)
            key = (kind, tex + ('~' if name == 'vale_bridge' else '!' if name.startswith('iron_banner') else ''), math.floor(x / self.cell + 0.5), math.floor(y / self.cell)); self.lots.setdefault(key, (c, []))[1].append((self.thin(name, node, kind, far) if self.thin else node, m, tuple(col[:3])))
        if z < 0.3 and not tilt and not name.startswith(FLAT):
            lo, hi = _bounds.get(name) or _bounds.setdefault(name, src.getTightBounds()); self.marks.append(((lo.x * s * sx, lo.y * s * sy), (hi.x * s * sx, hi.y * s * sy), x, y, rot_z(math.radians(deg)) if R is None else R))
        breathe()

    def melt(self, parent):
        k = 0
        for (kind, tex, i, j), (src, pieces) in self.lots.items():
            gn, top = melt.join(pieces, f'{kind}-{tex}-{i}-{j}'); n = melt.dressed(src, gn, parent, top); k += 1; breathe()
            if tex[-1:] == '!':                       # cloth as thin as paper: its painted bumps took some from the back of the cloth, so it is lit by its plain shape, and it throws no shadow on itself
                n.clearShader(); n.hide(look.SHADOW_MASK)
            if tex.startswith('hall_vale') and tex[-1] != '~' and look.ACTIVE and not self.low:              # cliffs seen from close by: the grain of real stone joins their own image
                n.setShader(look.stony_shader(), 3); n.setShaderInput('grainTex', assets3d.image('hearth_ground_rock'))
        self.lots = {}; return k

    def shade(self, parent, x0, y0, x1, y1, walls=(), px=12, z=0.025, dark=0.8):
        """a soft dark picture on the floor: shade under what stands there and along the walls (x0, y0, x1, y1)"""
        t = away(self._shade_picture, x0, y0, x1, y1, walls, px, dark)
        cm = CardMaker('hall-shade'); cm.setFrame(x0, x1, y0, y1); f = parent.attachNewNode(cm.generate()); f.setP(-90); f.setZ(z); f.setTexture(t); f.setTransparency(TransparencyAttrib.M_alpha); f.setDepthWrite(False); f.setBin('fixed', 5); look.unlit(f); return f

    def _shade_picture(self, x0, y0, x1, y1, walls, px, dark):
        w, h = int((x1 - x0) * px), int((y1 - y0) * px); m = np.zeros((h, w), np.float32); o = np.zeros((h, w), np.float32)
        for lo, hi, x, y, R in self.marks:
            u = (np.array([[lo[0], lo[1]], [hi[0], lo[1]], [hi[0], hi[1]], [lo[0], hi[1]]]) @ R[:2, :2].T + (x - x0, y - y0)) * px; a = np.maximum(np.floor(u.min(0)).astype(int) - 1, 0); b = np.minimum(np.ceil(u.max(0)).astype(int) + 1, (w, h))
            if (b <= a).any():
                continue
            gy, gx = np.mgrid[a[1]:b[1], a[0]:b[0]]; ins = np.ones(gx.shape, bool)
            for i in range(4):
                p, q = u[i], u[(i + 1) % 4]; ins &= (q[0] - p[0]) * (gy - p[1]) - (q[1] - p[1]) * (gx - p[0]) >= -0.5
            m[a[1]:b[1], a[0]:b[0]] = np.maximum(m[a[1]:b[1], a[0]:b[0]], ins)
        for r in walls:
            a = np.clip([(r[0] - x0) * px, (r[2] - x0) * px], 0, w).astype(int); b = np.clip([(r[1] - y0) * px, (r[3] - y0) * px], 0, h).astype(int); o[b[0]:b[1] + 1, a[0]:a[1] + 1] = 1
        a = np.clip(0.5 * _blur(m, 1) + 0.45 * _blur(m, 5) + 0.9 * _blur(o, 7), 0, dark); img = np.zeros((h, w, 4), np.uint8); img[..., :3] = (8, 10, 16); img[..., 3] = (a * 255).astype(np.uint8)
        t = Texture('hall-shade'); t.setup2dTexture(w, h, Texture.T_unsigned_byte, Texture.F_rgba); t.setRamImage(img.tobytes()); t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp); return t


# ---------------------------------------------------------------- what halls.py asks for while it lays a hall out
def begin(h):
    h.stage = Stage(getattr(h.g, 'save', {}).get('quality') == 'low' or h.g.simple, WIDE.get(h.genre, CELL)); h.fires, h.shafts = [], []; h.b = h.gl = h.k = NIL; hush(True)


def finish(h):
    """the layout is done: dress the room"""
    from .fine import Glow
    hush(False)                                            # below: the mini-game's own moving things stay
    h.spin, h.bob = [e for e in h.spin if e[0].hasParent()], [e for e in h.bob if e[0].hasParent()]; h.gl = Glow(); BUILD[h.genre](h, h.stage)
    gate(h); n = h.stage.melt(h.node); look.unlit(h.node.attachNewNode(h.gl.node('hall-glow')))
    _shafts(h)
    if h.fires and look.ACTIVE:
        look.flames(h.node, h.fires)
    print('hall', h.genre, 'new look, meshes', n); h.stage = None; del h.gl, h.b, h.k


def plaque(h, title, sub, w, hgt):
    """painted words on dark stained wood, small enough to fit whole on a board w by hgt"""
    from .home import g_root
    H = 256 if hgt > 0.6 else 192; W = int(H * w / hgt); root = g_root()

    def wood():
        c = boards.Canvas(root, W, H, (0.21, 0.135, 0.095), (0.13, 0.08, 0.06)); yy, xx = c.yy, c.xx
        grain = np.sin(yy * 0.55 + 2.2 * np.sin(xx * 0.006 + yy * 0.03)) * 0.012 + np.sin(yy * 1.9 + np.sin(xx * 0.011) * 3) * 0.008; c.a[..., :3] += grain[..., None]; c.rframe(9, 9, W - 18, H - 18, 14, 3, (0.72, 0.55, 0.3)); return c
    c = away(wood)
    tc = tuple(0.45 * v + 0.55 * o for v, o in zip(h.col, (1.0, 0.92, 0.74))); fit = lambda t, k: max(12, int(min(k * H, W * 0.88 / max(1, len(t)) / 0.6)))
    if sub:
        a = fit(title, 0.36); b = fit(sub, 0.19); c.text(title, W / 2, H * 0.36 + a * 0.36, a, tc, align='center'); c.text(sub, W / 2, H * 0.74 + b * 0.36, b, (0.95, 0.88, 0.74), False, align='center')
    else:
        a = fit(title, 0.5); c.text(title, W / 2, H * 0.5 + a * 0.36, a, tc, align='center')
    return c.texture('plaque')


def sign(h, tex, x, y, z, deg, w, hgt, posts):
    """a carved name board: the painted words lie on the wood of hall_board"""
    from .home import card
    fx, fy = unit(deg); h.stage.put('hall_board', x - fx * 0.05, y - fy * 0.05, z, deg, sx=w * 1.05, sy=1.0, sz=hgt / 0.25 * 1.05)
    card(h.node, tex, -w / 2, w / 2, -hgt / 2, hgt / 2, Point3(x + fx * 0.035, y + fy * 0.035, z), deg)
    if posts:
        a = math.radians(deg)
        for s in (-1, 1):
            h.stage.put('hall_boardpost', x + math.cos(a) * s * (w / 2 - 0.15) - fx * 0.12, y + math.sin(a) * s * (w / 2 - 0.15) - fy * 0.12, 0, deg, sz=(z + hgt / 2) / 2.4)


def poster(h, gid, tex, x, y, deg, w, z0, wall):
    """a game cover w wide in a carved frame, on a wall or on its own stand"""
    from .home import card
    fx, fy = unit(deg); hh = w * 1.3; h.stage.put('hall_frame', x, y, z0, deg, w)
    if not wall:
        h.stage.put('hall_stand', x - fx * 0.03, y - fy * 0.03, 0, deg, w, sz=(z0 + hh) / (w * 1.3) if w else 1)
    card(h.node, h.g.world.cover_tex(gid), -w / 2, w / 2, 0, hh, Point3(x + fx * 0.05, y + fy * 0.05, z0), deg)
    q = 0.42 if wall else 0.3; sx = w * 1.05; h.stage.put('hall_board', x + fx * 0.02, y + fy * 0.02, z0 - q, deg, sx=sx, sz=0.44 / 0.25)
    card(h.node, tex, -w * 0.46, w * 0.46, -0.215, 0.215, Point3(x + fx * 0.09, y + fy * 0.09, z0 - q), deg)


_VEIL = None


def _gate_picture(col_):
    global _VEIL
    if _VEIL is None:
        n = 256; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n; rng = np.random.default_rng(5); f = np.zeros((n, n), np.float32)
        for k in range(26):                                        # threads of mist
            a, b, c, d = rng.uniform(1.5, 6), rng.uniform(0.6, 2.6), rng.uniform(0, 6.3), rng.uniform(0.01, 0.05); u = xx - 0.5 - 0.42 * np.sin(yy * b * 3 + c) * (0.4 + 0.6 * rng.random()); f += np.exp(-(u / d) ** 2) * (0.5 + 0.5 * np.sin(yy * a * 4 + c)) * 0.16
        g = np.exp(-((xx - 0.5) / 0.3) ** 2 - ((yy - 0.42) / 0.42) ** 2); v = np.clip(0.16 + 0.75 * g + f * (0.35 + 0.65 * g), 0, 1); w = np.clip((v - 0.55) / 0.45, 0, 1) ** 1.5
        img = np.stack([v, w], -1); _VEIL = img
    n = _VEIL.shape[0]; col = np.asarray(col_) * 0.85 + 0.05; rgb = _VEIL[..., :1] * col + _VEIL[..., 1:] * (np.array((1.0, 0.98, 0.9)) - col) * 0.9; img = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy()
    t = Texture('gate-light'); t.setup2dTexture(n, n, Texture.T_unsigned_byte, Texture.F_rgb); t.setRamImage(img.tobytes()); t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp)
    return t


def gate(h):
    """the light that stands in the gate to the city: bright in the middle, with slow threads of mist, dark toward the stone"""
    if h.gate is None:
        return
    t = away(_gate_picture, h.col)
    from panda3d.core import Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter
    pts = [(-2.2, 0.1), (2.2, 0.1)] + [(math.cos(a) * 2.2, 4.0 + math.sin(a) * 2.0) for a in np.linspace(0, math.pi, 22)]; vd = GeomVertexData('g', GeomVertexFormat.getV3t2(), Geom.UH_static); vw, tw = GeomVertexWriter(vd, 'vertex'), GeomVertexWriter(vd, 'texcoord'); tr = GeomTriangles(Geom.UH_static)
    for x, z in pts:
        vw.addData3(x, 0.1, z); tw.addData2(x / 4.4 + 0.5, z / 6.0)
    for i in range(1, len(pts) - 1):
        tr.addVertices(0, i, i + 1)
    ge = Geom(vd); ge.addPrimitive(tr); gn = GeomNode('gate-light'); gn.addGeom(ge); q = h.node.attachNewNode(gn); q.setPos(*h.gate); q.setTexture(t); look.unlit(q); q.setTwoSided(True)


def moonlight(h, x, y, deg, w, z0, z1, reach, col=(0.10, 0.14, 0.2)):
    """a shaft of light from a window w wide between z0 and z1, falling to the floor `reach` metres into the room, with its patch on the floor"""
    f = np.array([*unit(deg)]); s = np.array([-f[1], f[0]]); V, C, F = [], [], []; col = np.asarray(col)
    for a, b in ((-0.5, 0.5), (-0.5, -0.5), (0.5, 0.5), (-0.17, -0.17), (0.17, 0.17)):          # two sides, two panes and a slanting sheet
        k = len(V)
        for u, m in ((0, 1.0), (0.5, 0.45), (1, 0.0)):
            for q, z in ((a, z0), (b, z1)):
                p = np.array([x, y]) + s * q * w * (1 + 0.25 * u) + f * (0.1 + u * reach * (0.55 if z == z0 else 1)); V.append((p[0], p[1], z + (0.03 - z) * u)); C.append(col * 0.5 * m)
        F += [(k, k + 2, k + 3), (k, k + 3, k + 1), (k + 2, k + 4, k + 5), (k + 2, k + 5, k + 3)]
    k = len(V)                                                    # the patch on the floor, soft at its rim
    for u, m in ((0.35, 0), (0.5, 0.8), (0.75, 1.0), (1.0, 0.7), (1.15, 0)):
        for q, n in ((-0.62, 0), (-0.45, 1), (0, 1), (0.45, 1), (0.62, 0)):
            p = np.array([x, y]) + s * q * w * 1.25 + f * u * reach; V.append((p[0], p[1], 0.035)); C.append(col * m * n * 1.3)
    F += [t for i in range(4) for j in range(4) for t in ((k + 5 * i + j, k + 5 * i + j + 1, k + 5 * i + j + 6), (k + 5 * i + j, k + 5 * i + j + 6, k + 5 * i + j + 5))]
    h.shafts.append((np.array(V), np.array(F), np.array(C)))


def _shafts(h):
    if not h.shafts or not look.ACTIVE:
        return
    from .geo import Builder
    b = Builder()
    for V, F, C in h.shafts:
        b.soft(V, F, C, N=np.tile([0, 0, 1.0], (len(V), 1)))
    n = h.node.attachNewNode(b.node('moonlight')); look.additive(n); n.setTwoSided(True)


def flame(h, x, y, z, k=1.0):
    from .home_art import flame as f
    f(h.gl, (x, y, z), k * 2.0); h.stage.glows.append((x, y, z + 0.05, 0.5 * k))


def _run(S, a, b, at, deg, names, seed=0, size=2.5, along='x', gaps=(), **kw):
    """panels side by side from a to b on the line `at`, stretched a little to fit; gaps are pieces (middle, width) left open"""
    cuts = sorted((c - w / 2, c + w / 2) for c, w in gaps) + [(b, b)]; s = a; k = seed
    for c0, c1 in cuts:
        n = max(1, round((c0 - s) / size)) if c0 - s > 0.1 else 0
        for i in range(n):
            q = s + (c0 - s) * (i + 0.5) / n; k += 1; nm = names[(k * 7 + k // 3) % len(names)]
            S.put(nm, *((q, at) if along == 'x' else (at, q)), 0, deg, sx=(c0 - s) / n / size, **kw)
        s = max(s, c1)


# ---------------------------------------------------------------- the Abandoned House
def horror(h, S):
    h.theme['amb'] = tuple(tuple(v * 0.72 for v in c) for c in h.theme['amb'])           # painted wood is lighter than the old colours were: back to a dark house
    W = ('manor_wall', 'manor_wall', 'manor_wall_b', 'manor_wall', 'manor_wall_b')
    for i in range(8):
        for j in range(9):
            S.put(('manor_floor', 'manor_floor_b')[(i * 3 + j * 5 + i * j) % 2], -17.5 + 5 * i, 2.0 + 5 * j, 0, 180 * ((i * 5 + j * 3) // 2 % 2)); S.put('manor_ceiling', -17.5 + 5 * i, 2.0 + 5 * j, 6.0, 0)
    _run(S, -19.8, 19.8, 0.2, 180, W, 1, gaps=((-6.5, 2.5), (6.5, 2.5))); _run(S, -19.8, 19.8, 43.8, 0, W, 4, gaps=[(x, 2.5) for x in (-17.0, -10.2, 10.2, 17.0)])
    for x in (-6.5, 6.5):
        S.put('manor_window', x, 0.2, 0, 180); moonlight(h, x, 0.3, 180, 1.5, 1.2, 4.2, 6.5)
    for x in (-17.0, -10.2, 10.2, 17.0):
        S.put('manor_window_tall', x, 43.8); moonlight(h, x, 43.7, 0, 1.6, 0.9, 5.0, 8.0, (0.11, 0.15, 0.22))
    _run(S, 0.2, 43.8, -19.8, 90, W, 2, along='y'); _run(S, 0.2, 43.8, 19.8, -90, W, 5, along='y', gaps=())
    for s in (-1, 1):
        for q, d in ((-0.2, -90), (0.2, 90)):
            _run(S, 0.0, 22.0, s * 10 + q, d, W, 3 + s, along='y', gaps=((7.0, 4.0),))
        S.put('manor_door', s * 10, 7.0, 0, 90); S.put('manor_door', s * 10, 24.0, 0, 90); S.put('manor_door', s * 15, 26.0)
        for y, d in ((21.8, 0), (22.2, 180)):
            _run(S, *sorted((s * 10.2, s * 19.8)), y, d, W, 6)
        for y, d in ((13.8, 0), (14.2, 180)):
            _run(S, *sorted((s * 2.5, s * 9.8)), y, d, W, 7 + s)
        for y, d in ((25.8, 0), (26.2, 180)):
            _run(S, *sorted((s * 2.5, s * 19.8)), y, d, W, 8 + s, gaps=((s * 15, 4.0),))
    S.put('manor_door_wide', 0, 14.0); S.put('manor_door_wide', 0, 26.0)
    for x, y, d in [(s * 9.8, y, -90 * s) for s in (-1, 1) for y in (14.6, 18.25, 21.9)] + [(s * 19.8, y, -90 * s) for s in (-1, 1) for y in (30.5, 35.0, 39.5)] + [(x, 43.8, 0) for x in (-13.6, -7.4, -4.2, 4.2, 7.4, 13.6)] + [(s * x, 26.2, 180) for s in (-1, 1) for x in (3.4, 8.0, 12.4)] + [(-9.8, y, 90) for y in (1.0, 13.0)]:
        S.put('manor_pilaster', x, y, 0, d)
    S.put('hall_exit', 0, 0.28, 0, 180, glow=(0.12, 0.2, 0.18))
    for s in (-1, 1):
        S.put('manor_stairs', s * 6.5, 4.0); S.put('manor_clock', s * 9.4, 13.62)
    S.put('manor_balcony', 0, 12.6, 3.4); S.put('manor_chandelier_fallen', 1.8, 7.2, 0.3, 25); S.put('manor_lectern', -8.9, 3.0, 0, 90)
    for x, y, d in ((-9.8, 10.5, 90), (9.8, 10.5, -90), (9.8, 3.0, -90), (-4.0, 13.8, 0), (4.0, 13.8, 0), (-9.8, 17.0, 90), (9.8, 17.0, -90), (-9.8, 19.6, 90), (9.8, 19.6, -90), (-19.8, 33, 90), (19.8, 33, -90)):
        S.put('hall_sconce', x, y, 2.1, d)
    # library
    for k in range(10):
        S.put('manor_shelf', -19.78, 1.6 + 2.12 * k, 0, 90)
    S.put('manor_ladder', -19.0, 12.0, 0, 90); S.put('manor_table_mid', -14.5, 9.0, 0, 0, sx=0.65, sy=0.62, sz=0.95); S.put('manor_chair', -14.9, 10.0, 0, 190); S.put('manor_sheet_chair', -13.2, 11.6, 0, 30)
    S.put('manor_sheet_sofa', -13.0, 16.0, 0, -70, 0.9); S.put('manor_sheet_harp', -16.0, 19.0, 0, 20); S.put('manor_sheet_dresser', -12.5, 3.0, 0, 60, 0.95)
    # dining room
    for k in range(3):
        S.put('manor_table', 15.0, 7.0 + 4.0 * k, 0, 90) if k != 1 else S.put('manor_table_mid', 15.0, 11.0, 0, 90)
    for i, y in enumerate(np.arange(5.6, 16.6, 1.6)):
        for s in (-1, 1):
            if (i, s) != (3, 1):                                   # one has been pulled out and stands by the wall
                S.put('manor_chair', 15 + s * 1.42, y, 0, 90 * s + (0, 9, -7, 4)[(i * 3 + s) % 4])
    S.put('manor_mantel', 19.8, 11.0, 0, -90); h.fires.append((19.42, 11.0, 0.22, 0.9, 0.8, 3))
    # ballroom
    for nm, x, y, d, s in (('manor_sheet_sofa', -14, 30, 90, 1.0), ('manor_sheet_harp', -12, 40, 30, 1.0), ('manor_sheet_chair', 13, 31, 200, 1.2), ('manor_sheet_dresser', 16, 40, -60, 1.1), ('manor_sheet_chair', -5, 41, 20, 0.95)):
        S.put(nm, x, y, 0, d, s)
    S.put('manor_piano', 8.0, 38.0); S.put('manor_chandelier', 0, 33.0, 4.1)
    for x, y, z in ((-14.5, 9.45, 0.85), (15.0, 16.8, 0.94), (0.0, 12.9, 3.4), (8.7, 36.8, 1.32), (-17.5, 42.5, 0.0), (17.8, 2.2, 0.0)):
        candle(h, x, y, z)
    walls = [r for r in h.rects if (r[2] - r[0] < 0.6) != (r[3] - r[1] < 0.6)]; S.shade(h.node, -20, 0, 20, 44, walls)


def candle(h, x, y, z):
    """an unlit candle in a dish, for the mini-game to light"""
    from .fine import Fine
    b = Fine(True); v, f = geo.cylinder(0.05, 0.3, 14, z + 0.02); b.add(v, f, (0.9, 0.86, 0.74), o=(x, y, 0)); v, f = geo.cylinder(0.14, 0.025, 20, z); b.add(v, f, (0.55, 0.42, 0.2), o=(x, y, 0)); v, f = geo.cylinder(0.075, 0.05, 16, z + 0.02); b.add(v, f, (0.55, 0.42, 0.2), o=(x, y, 0))
    h.node.attachNewNode(b.node('candle'))


def ghost(h):
    """the ghost of Candle Run as one of the people of Hollow Town, or None in the old look"""
    from . import folk
    f = folk.figure(h.node, 'ghost', None, 3, 'round', 'manor-ghost') if h.stage is not None else None
    if f is None:
        return None
    h.keep = f; n = h.node.attachNewNode('ghost'); f.node.reparentTo(n); f.node.setZ(-1.1); f.node.setScale(1.35); f.play('walk'); return n


def guest(h, k, x, y):
    """a fox, a bear and a rabbit wait at the tea bar; None in the old look"""
    from . import folk
    f = folk.figure(h.node, 'critter', None, k, ('fox', 'bear', 'rabbit')[k], f'tea-guest-{k}') if h.stage is not None else None
    if f is None:
        return None
    h.guests.append(f); n = h.node.attachNewNode('guest'); n.setPos(x, y, 0); f.node.reparentTo(n); f.node.setPos(0, 0, 0); f.play('idle'); return n


from . import halls_in, halls_out, halls_shop          # noqa: E402  (they use the tools above)
BUILD = {'horror': horror, 'pvp': halls_out.pvp, 'cozy': halls_in.cozy, 'puzzle': halls_in.puzzle, 'platformer': halls_out.platformer, 'open': halls_out.valley, 'shop': halls_shop.shop}
