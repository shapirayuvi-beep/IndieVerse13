"""The cities in the new look (stage R9 of the Blender redesign): only with COZY_ART=1 and only if the model files are there. So far: Kettleton.

What a player can do in a city is decided in cities.py alone. For the new look its builder runs as ever, but with a pencil that draws nothing (halls_art.NIL),
so houses, walls you bump into, things to use and the games' places come out exactly the same; it only notes down where a house, a tree or a lamp should stand.
Then the city is dressed here with the models of art/towns. COZY_OLD_CITY=1 keeps the old look, to compare.

A house is put together from bays (town.py). Near you it shows every beam; a street further on each bay is one flat card with the picture of that same bay.
"""
import math
import os
import time
import numpy as np
from panda3d.core import LODNode, NodePath, Point3, Vec3, Vec4
from . import assets3d, geo, look, melt
from .ahead import breathe
from .nightlight import MOODS, NightLights, far_lights
from .fine import Fine, Glow
from .halls_art import NIL, Stage, unit          # noqa: F401  (NIL is used by cities.py)

WALLS = ('ket_g_wall', 'ket_g_win', 'ket_g_brick', 'ket_g_logs', 'ket_g_door', 'ket_g_bow', 'ket_g_shop', 'ket_u_cross', 'ket_u_plain', 'ket_u_win', 'ket_u_twin', 'ket_u_balcony', 'ket_gable', 'ket_gable_b', 'ket_roof', 'ket_roof_b')
KITS = ('ket_', 'hol_', 'iro_', 'pri_', 'bou_', 'wil_')          # the first letters of each city's own models; an f before them: the flat card of a wall
NEEDED = {'cozy': WALLS + tuple('f' + n for n in WALLS) + (
    'ket_post', 'ket_quoin', 'ket_ridge', 'ket_barge', 'ket_dormer', 'ket_turret', 'ket_chimney', 'ket_lamp', 'ket_bench', 'ket_fence', 'ket_border', 'ket_wall', 'ket_tower', 'ket_gate', 'ket_ladder', 'ket_churns', 'ket_cart', 'ket_pots',
    'ket_cafe', 'ket_sign_a', 'ket_sign_b', 'ket_sign_c', 'ket_sign_d', 'ket_awning', 'ket_awning_b', 'ket_bridge', 'ket_board', 'ket_shrine', 'ket_books', 'ket_roses', 'ket_millstones', 'ket_toys', 'ket_bandstand', 'ket_teacart',
    'ket_teapot', 'ket_street', 'ket_street_b', 'ket_middle', 'ket_pave', 'ket_square', 'ket_slab', 'ket_rill', 'ket_fountain', 'hall_board', 'hall_frame', 'kettle_mill', 'kettle_sails', 'kettle_barrow', 'kettle_pumpkin', 'kettle_pumpkin_b',
    'prop_barrel', 'prop_crate', 'prop_logs', 'prop_sacks', 'tea_stall', 'tea_stall_b', 'tea_awning', 'tea_chair_a', 'tea_chair_b', 'tea_chair_c', 'hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d', 'hearth_bush', 'hearth_bush_b')}
KETTLE_NEW = tuple('ket_' + n for n in 'quay rail steps cheek river boat punt passage glass glassend kiln oven clock canopy tram track library arm s_bread s_jam s_flower s_pot s_yarn s_horse s_letter s_film s_cat s_note s_book s_kettle veg hive yarnline potrack luggage signal mooring catch booktable drink'.split())          # the grown city
NEEDED['cozy'] += KETTLE_NEW + ('hall_lantern', 'kettle_barrow')
COARSE = dict(wall=2.8, tower=2.4, border=1.7, turret=1.6, roses=1.5, g_win=1.3, tree=2.0, shrine=1.3,
              rail=2.4, quay=4.6, steps=4.4, cheek=4.6, river=3.2, passage=2.0, kiln=2.6, oven=2.6, library=1.7, track=2.0, lip=1.3, lip_c=2.4, corner=1.9, deck=1.9, dome=2.4, dome_b=2.4, parapet=2.2, chimney=1.5)          # made of big round pieces: their corners may move further
TRIM = ('quoin', 'barge', 'ridge', 'chimney', 'dormer', 'sign_a', 'sign_b', 'sign_c', 'sign_d', 'awning', 'awning_b', 'post')          # lightened already in the middle distance
BAY, G, U = 3.1, 3.0, 2.6                      # a bay's width, the height of the ground floor and of a floor above
PITCH = math.atan2(4.93, 4.6); TAN = 4.93 / 4.6
PLASTER = ((1.0, 1.0, 1.0), (1.06, 0.92, 0.84), (0.92, 1.0, 0.86), (1.06, 1.0, 0.86), (0.92, 0.96, 1.04)); TILE = ((1.0, 0.74, 0.62), (0.62, 0.78, 0.98), (0.72, 0.90, 0.64), (1.12, 0.92, 0.62))
PAINT = ((1.0, 1.0, 1.0), (1.15, 0.92, 0.86), (0.95, 1.05, 0.9), (0.94, 0.98, 1.1))


def ready(genre):
    """is the new look on and are all the models of this city here?"""
    if assets3d.on() and genre in NEEDED:
        assets3d.ask(NEEDED[genre])
    return assets3d.on() and not os.environ.get('COZY_OLD_CITY') and genre in NEEDED and all(assets3d.load(n) is not None for n in NEEDED[genre])


class Notes:
    """what the old builder would have drawn: houses, trees, lamps, benches ..."""
    def __init__(self):
        self.houses, self.trees, self.lamps, self.benches, self.lawns, self.blocks, self.posters, self.boards = [], [], [], [], [], [], [], []
        self.graves, self.shrooms, self.beds, self.hedges, self.cabins = [], [], [], [], []
        self.woods, self.rocks, self.blooms, self.grass, self.fires = [], [], [], [], []          # of the open country


_thin = {}


class One(Stage):
    """a stage that melts everything into one mesh for each set of images"""
    least = 100; step = 0.0; light = False; rough = 1.0          # step: metres within which corners become one; light (Low): for everything, not only the trimmings

    def thin(self, name, node, kind, far):
        own = name[4:] if name.startswith(KITS) else None
        if kind != 'body' or name[1:].startswith(KITS) or not (far or self.step and own is not None and (self.light or own in TRIM)):
            return node
        o = own or name; q = 0.2 if o == 'rill' else 0.11 if o == 'slab' else 0.10 if o.startswith('gable') else 0.15; q = q * COARSE.get(own, 1.0) * self.rough if far else self.step * (1.6 if o in ('wall', 'tower', 'cap_a', 'cap_b', 'cap_c', 'cap_d', 'pad', 'slide', 'straw', 'parapet', 'lip') else 0.5 if o in ('border', 'pots', 'lamp', 'fence') else 0.3 if o in ('steps', 'cheek') else 1.0); k = (*melt.key(node), q)
        if k not in _thin:
            _thin[k] = (melt.thinned(node, q), node)
        return _thin[k][0]

    def __init__(self, cell=1e7): super().__init__(False, cell)


class Close:
    """The detailed steps of the town exist only round the player: each is a job that is built, a sliver every frame, when you come near and thrown away far
    behind you. Until it is there the next lighter step is shown, so nothing is ever missing."""
    AHEAD, BEHIND, SLICE, HURRY, JUMP = 11.0, 26.0, 0.002, 0.006, 0.4          # metres before a step is wanted at which its building starts; metres past it until it goes; seconds in a frame, the same for what should be there already, and after a jump across the town

    def __init__(self): self.jobs, self.now, self.work, self.clock, self.last = [], None, None, 0, None

    def add(self, x, y, lod, child, make, into=None):
        """make(node) builds the step that child number `child` of lod shows; into: places for each of the node's children, when they do not all belong to that step"""
        self.jobs.append(dict(x=x, y=y, reach=lod.getPythonTag('tops')[child], lod=lod, child=child, make=make, into=into, got=False)); lod.getPythonTag('got')[child] = False; steps(lod)

    def _hang(self, j, node):
        home = j['lod'].getChild(j['child'])
        for i, q in enumerate(list(node.getChildren())):
            q.reparentTo(home if not j['into'] else j['into'][i] if len(j['into']) > 1 else j['into'][0])          # a block with one house brings its meshes as they are
        self._mark(j, True)

    def _mark(self, j, got):
        j['got'] = got; j['lod'].getPythonTag('got')[j['child']] = got; steps(j['lod'])

    def _wanted(self, x, y):
        w = [(math.hypot(j['x'] - x, j['y'] - y) - j['reach'], i) for i, j in enumerate(self.jobs) if not j['got']]; w = [q for q in w if q[0] < self.AHEAD]; return self.jobs[min(w)[1]] if w else None

    def _let_go(self, x, y):
        for j in self.jobs:
            if j['got'] and math.hypot(j['x'] - x, j['y'] - y) > j['reach'] + self.BEHIND:
                self._mark(j, False); [c.removeNode() for h in (j['into'] or [j['lod'].getChild(j['child'])]) for c in list(h.getChildren())]

    def settle(self, x, y, seconds=1e9):
        """build what belongs to this place at once, what is most needed first, for about so many seconds"""
        t = time.perf_counter(); self._let_go(x, y); self.last = (x, y)
        while time.perf_counter() - t < seconds and (j := self._wanted(x, y)) is not None:
            n = NodePath('new'); j['make'](n); self._hang(j, n)

    def update(self, x, y):
        from .ahead import Ahead
        jump = self.last is not None and math.hypot(self.last[0] - x, self.last[1] - y) > 25; self.last = (x, y)
        if jump:
            if self.work is not None:
                self.work.drop(); self.work = self.now = None
            self.settle(x, y, self.JUMP); return
        if self.work is not None:
            j, n = self.now
            if self.work.step(self.HURRY if math.hypot(j['x'] - x, j['y'] - y) < j['reach'] else self.SLICE):
                self.work = self.now = None; self._hang(j, n); self.clock = 0          # look for the next one at once
            return
        self.clock += 1
        if self.clock % 6 != 1:
            return
        self._let_go(x, y); j = self._wanted(x, y)
        if j is not None:
            n = NodePath('new'); self.now = (j, n); self.work = Ahead(lambda: j['make'](n))

    def drop(self):
        """the town is being taken down"""
        if self.work is not None:
            self.work.drop(); self.work = None
        self.jobs = []


def ladder(parent, x, y, tops):
    """a node with one empty step for each distance in tops"""
    lod = LODNode('ladder'); n = parent.attachNewNode(lod); lod.setCenter(Point3(x, y, 2.5)); n.setPythonTag('tops', list(tops)); n.setPythonTag('got', [True] * len(tops))
    for t in tops:
        n.attachNewNode('step'); lod.addSwitch(t, 0)
    steps(n); return n


def steps(n):
    """each step that is there begins where the last one that is there ends"""
    lo = 0.0
    for i, (top, got) in enumerate(zip(n.getPythonTag('tops'), n.getPythonTag('got'))):
        n.node().setSwitch(i, top if got else lo, lo); lo = top if got else lo


def _fill(items, lv, low=False, rough=1.0):
    """a maker of one step of a square of things"""
    def make(node):
        S = One(); S.light = low; S.step = 0.065 if low else 0.0; S.rough = rough
        for name, at, kw in items:
            S.put(name, *at, lv=max(0, lv - 1) if name.endswith('_steps') else lv, **kw)          # a stair made lighter is a heap of rubble: always one step finer
        return S.melt(node)
    return make


class Things:
    """What stands about in the town. Big things (trees, lamps, the town wall) are always there, in a few large meshes; the few grand ones stand by themselves;
    the small ones are kept in squares that come near you in detail, then lighter, and are gone where they would be specks."""
    GRAND = ('shrine', 'bandstand', 'board', 'tree', 'statue'); GREAT = ('oven', 'kiln', 'library', 'clock', 'river', 'passage', 'glass', 'glassend')          # the great ones of a grown city: built of many stones, they keep their own steps on every setting
    LINE = ('rail', 'quay', 'steps', 'cheek')          # long lines of masonry: whole stones near you, their rough shape beyond

    SEEN = ('glowtree', 'glowcap')          # small things that light a garden: a rough shape of them stays when you are far away
    wide = 36.0          # the squares of the town wall (and of a forest)

    def __init__(self, low, cell=24.0):
        self.low, self.cell, self.lots, self.marks, self.grand, self.ring, self.lines, self.big = low, cell, {}, [], [], {}, {}, One(72.0); self.big.light = low; self.big.step = 0.09 if low else 0.0

    def put(self, name, x, y, z=0.0, deg=0.0, s=1.0, big=False, **kw):
        own = name[4:] if name.startswith(KITS) else ''
        if (own in self.GRAND or name == 'kettle_mill') and not self.low or own in self.GREAT:
            self.grand.append((name, x, y, z, deg, s, kw))
        elif own in self.LINE:
            self.lines.setdefault((math.floor(x / 18.0), math.floor(y / 18.0)), []).append((name, (x, y, z, deg, s), kw))
        elif own in ('wall', 'tower', 'hedge'):
            self.ring.setdefault((math.floor(x / self.wide), math.floor(y / self.wide)), []).append((name, (x, y, z, deg, s), kw))
        elif big:
            self.big.put(name, x, y, z, deg, s, lv=2 if self.low and name.startswith('hearth_') else 1, **kw)
        else:
            self.lots.setdefault((math.floor(x / self.cell), math.floor(y / self.cell)), []).append((name, (x, y, z, deg, s), kw))
        if z - self.base(x, y) < 0.3 and not name.startswith('hearth_tree') and not own.startswith('tree'):
            lo, hi = size(name); self.marks.append(((lo.x * s, lo.y * s), (hi.x * s, hi.y * s), x, y, geo.rot_z(math.radians(deg))))

    far = False          # a grown city: its walls are seen from so far away that one more step pays
    base = staticmethod(lambda x, y: 0.0)          # how high the ground is

    def melt(self, parent, close):
        near, mid = (6.0, 20.0) if self.low else (7.0, 30.0); c = self.cell; r = c * 0.71; k = self.big.melt(parent); root = parent.attachNewNode('things')
        for name, x, y, z, deg, s, kw in self.grand:
            if name[4:] in self.GREAT:             # far off, a rough shape of it
                on = LODNode('great'); top = root.attachNewNode(on); on.setCenter(Point3(x, y, z + 3)); here, off = top.attachNewNode('near'), top.attachNewNode('off'); on.addSwitch(130, 0); on.addSwitch(1500, 130)
                S = One(); S.rough = 1.7; S.put(name, x, y, z, deg, s, lv=2, **kw); S.melt(off); top.setPythonTag('box', reach([(name, (x, y, z, deg, s), kw)])); n = assets3d.place(here, name, (x, y, z), None, s); n.setH(deg)
            else:
                n = assets3d.place(root, name, (x, y, z), None, s); n.setH(deg)
            if kw.get('tint') is not None:
                n.setColorScale(*kw['tint'], 1)
        for (i, j), items in self.lots.items():
            x, y = (i + 0.5) * c, (j + 0.5) * c; some = [t for t in items if t[0].startswith(KITS)]          # odd things with images of their own only near you
            glow = [t for t in items if t[0][4:] in self.SEEN]; ln = ladder(root, x, y, (near + r, mid + r, 1500.0 if glow else mid + r + 1)); ln.setPythonTag('box', reach(items)); k += _fill(glow, 2)(ln.getChild(2)) if glow else 0; close.add(x, y, ln, 1, _fill(some, 2 if self.low else 1)); close.add(x, y, ln, 0, _fill(items, 1 if self.low else 0, self.low))
        for (i, j), items in self.ring.items():                       # the wall round the town: real stones near you, their rough shape beyond
            x, y = (i + 0.5) * self.wide, (j + 0.5) * self.wide; tops = (self.wide * 0.71 + 6.4, 1500.0) if not self.far else (self.wide * 0.71 + 6.4, 120.0, 1500.0); ln = ladder(root, x, y, tops); ln.setPythonTag('box', reach(items)); k += _fill(items, 2, rough=2.0)(ln.getChild(2)) if self.far else 0; k += _fill(items, 2)(ln.getChild(1)); close.add(x, y, ln, 0, _fill(items, 1, self.low))
        wide = {}
        for (i, j), items in self.lines.items():
            wide.setdefault((i // 3, j // 3), []).append((i, j, items))
        for (I, J), group in wide.items():          # far off, nine squares are one mesh
            on = LODNode('lines'); top = root.attachNewNode(on); on.setCenter(Point3(I * 54 + 27, J * 54 + 27, 2.5)); one, fine = top.attachNewNode('one'), top.attachNewNode('fine'); on.addSwitch(1500, 90); on.addSwitch(90, 0); every = [t for _, _, q in group for t in q]; top.setPythonTag('box', reach(every)); k += _fill(every, 2)(one)
            for i, j, items in group:
                self._line(fine, i, j, items, close)
        self.lots = {}; return k

    def _line(self, root, i, j, items, close):
        """one square of masonry: whole stones near you, lighter ones, a rough shape"""
        x, y = (i + 0.5) * 18.0, (j + 0.5) * 18.0; ln = ladder(root, x, y, (12.8 + (5.0 if self.low else 9.0), 42.0, 1500.0)); ln.setPythonTag('box', reach(items)); _fill(items, 2)(ln.getChild(2)); close.add(x, y, ln, 1, _fill(items, 1)); close.add(x, y, ln, 0, _fill(items, 1 if self.low else 0))


def reach(items):
    """the box round a square of things, and how high they stand"""
    b = []
    for name, (x, y, z, deg, s), kw in items:
        lo, hi = size(name); r = s * max(kw.get('sx', 1), kw.get('sy', 1)) * max(math.hypot(lo.x, lo.y), math.hypot(hi.x, hi.y), math.hypot(lo.x, hi.y), math.hypot(hi.x, lo.y)); b.append((x - r, y - r, x + r, y + r, z + max(hi.z, 0.2) * s * kw.get('sz', 1)))
    b = np.array(b); return (*b[:, :2].min(0), *b[:, 2:].max(0))


_size = {}


def size(name):
    """the two far corners of a model; asked for so often that it is kept"""
    if name not in _size:
        _size[name] = assets3d.load(name).getTightBounds()
    return _size[name]


class Site:
    """what the helpers of halls_in and halls_out want of a hall"""
    def __init__(self, city): self.node, self.g, self.wires, self.shafts, self.theme = city.node, city.g, None, [], city.theme


# ---------------------------------------------------------------- houses
KINDS = {0: ('cottage', 'cottage', 'long'), 1: ('bakery', 'home', 'cross', 'row', 'tower'), 2: ('merchant', 'row', 'merchant', 'tower')}
FRONT = dict(cottage=('ket_g_win', 'ket_g_door', 'ket_g_win'), long=('ket_g_win', 'ket_g_door', 'ket_g_brick'), bakery=('ket_g_bow', 'ket_g_door', 'ket_g_bow'), home=('ket_g_win', 'ket_g_door', 'ket_g_brick'), cross=('ket_g_bow', 'ket_g_door', 'ket_g_win'),
             row=('ket_g_shop', 'ket_g_door', 'ket_g_shop'), tower=('ket_g_win', 'ket_g_door', 'ket_g_shop'), merchant=('ket_g_shop', 'ket_g_door', 'ket_g_brick'))
ABOVE = dict(bakery=('ket_u_win', 'ket_u_twin', 'ket_u_win'), home=('ket_u_win', 'ket_u_cross', 'ket_u_win'), cross=('ket_u_twin', 'ket_u_win', 'ket_u_twin'), row=('ket_u_win', 'ket_u_balcony', 'ket_u_win'), tower=('ket_u_plain', 'ket_u_twin', 'ket_u_win'),
             merchant=('ket_u_twin', 'ket_u_balcony', 'ket_u_twin'), long=('ket_u_win', 'ket_u_plain', 'ket_u_win'), cottage=('ket_u_plain', 'ket_u_twin', 'ket_u_plain'))
SIGN = dict(bakery='b', row='c', merchant='a', cross='d', tower='c')


class Look:
    """how the timber houses of one city differ from those of another"""
    pre, rise, slope, lean = 'ket_', 4.93, 3.75, 0.0            # names, the height of a roof over a half width of 4.6 m, the length of its panels, how crooked (sideways per metre of height)
    kinds, front, above, sign, awnings = KINDS, FRONT, ABOVE, SIGN, ('ket_awning', 'ket_awning_b')
    plaster, tile, paint, dark, lamps = PLASTER, TILE, PAINT, 0.15, 0.7
    by_door = by_side = None


def house(T, h, far_only=False):
    """h: x, y, w, d, h, face, roof, wall, poster. Returns the pieces (name, x, y, z, direction, 'near' (none far off), 'side' (a wall that is not the front) or None, more) and the place of the house"""
    x, y, w, d, H0, face = (h[k] for k in ('x', 'y', 'w', 'd', 'h', 'face')); R = np.random.default_rng(int(abs(x) * 131 + abs(y) * 17)); a = math.radians(face); ca, sa = math.cos(a), math.sin(a)
    L_ = h.get('style') or getattr(T, 'style', Look); PRE = L_.pre; TAN = L_.rise / 4.6; PITCH = math.atan(TAN); KINDS, FRONT, ABOVE, SIGN = L_.kinds, L_.front, L_.above, L_.sign; own = lambda nm: PRE + nm[4:] if nm.startswith('ket_') else nm
    n = 0 if H0 < 6.0 and not h['poster'] and R.random() < 0.7 else 1 if H0 < 6.9 else 2; n = h.get('n', n); kind = KINDS[n][int(R.integers(len(KINDS[n])))]; kind = h.get('kind') or kind; Z = h.get('z', 0.0)
    pl = L_.plaster[h['wall'] % len(L_.plaster)]; pt = tuple(p * q for p, q in zip(pl, L_.paint[int(R.integers(4)) % len(L_.paint)])); rf = L_.tile[h['roof'] % len(L_.tile)]; roofs = 'ket_roof_b' if R.random() < 0.5 else 'ket_roof'
    jet = (0.0, 0.2, 0.34); top = G + U * n; deep = []                          # what is put: (near only, name, u, v, z, turn, extras)

    bent = []                                                     # each floor of a crooked town leans its own way, the next stands on where it ended
    if L_.lean and not h['poster']:
        Q = np.random.default_rng(int(abs(x) * 57 + abs(y) * 91)); ox = oy = 0.0
        for fl in range(n + 2):
            side, out_ = (0.0, 0.0) if fl == 0 else (Q.uniform(-1, 1) * L_.lean, -Q.uniform(-0.2, 0.7) * L_.lean); kx, ky = side * ca - out_ * sa, side * sa + out_ * ca; zb = 0.0 if fl == 0 else G + U * (fl - 1); bent.append((ox, oy, kx, ky, zb)); hi_ = G if fl == 0 else U; ox += kx * hi_; oy += ky * hi_

    def put(name, u, v, z, dg=0.0, only=None, **kw):
        """only 'near': no card of it further off"""
        if bent:
            q = bent[0 if z < G - 0.01 else min(len(bent) - 1, 1 + int((z - G + 0.01) / U))]; kw['skew'] = (*q[:4], q[4] + Z)
        name = own(name); X, Y = x + u * ca - v * sa, y + u * sa + v * ca; deep.append((name, X, Y, z + Z, face + dg, 'side' if only is None and dg != 0 and 'ket_' + name[4:] in WALLS[:14] else only, kw))
    for fl in range(n + 1):
        j = jet[fl]; z = 0.0 if fl == 0 else G + U * (fl - 1); pre = 'ket_g_' if fl == 0 else 'ket_u_'
        for dg, L, off in ((0, w, d / 2), (90, d, w / 2), (180, w, d / 2), (-90, d, w / 2)):
            m = 3 if dg == 0 else max(2, round(L / BAY)); bl = (L + 2 * j) / m; b = math.radians(dg); ux, uy, ox, oy = math.cos(b), math.sin(b), math.sin(b), -math.cos(b)
            for i in range(m):
                t = (i + 0.5) * bl - L / 2 - j
                if dg == 0:
                    nm = FRONT[kind][i] if fl == 0 else 'ket_u_twin' if fl == 1 and i == 1 and h.get('place') else ('ket_u_plain' if h['poster'] and i == 2 and fl == 1 else ABOVE[kind][i] if fl == 1 else ('ket_u_twin', 'ket_u_win', 'ket_u_twin')[i])
                else:
                    nm = pre + (('wall', 'brick', 'win', 'wall', 'logs') if fl == 0 else ('cross', 'win', 'plain', 'twin', 'cross'))[int(R.integers(5))]
                lit = R.random() < (0.85 if dg == 0 else 0.5) or dg == 0 and 'place' in h; put(nm, ox * (off + j) + ux * t, oy * (off + j) + uy * t, z, dg, sx=bl / BAY, tint=pt if fl else pl, glow=None if lit else False)
        for su in (-1, 1):                       # the corners: dressed stones below, carved posts above
            for sv in (-1, 1):
                if fl == 0:
                    put('ket_quoin', su * (w / 2 - 0.1), sv * (d / 2 - 0.1), 0, {(-1, -1): 0, (1, -1): 90, (1, 1): 180, (-1, 1): 270}[su, sv], 'near' if sv < 0 else 'close')
                else:
                    put('ket_post', su * (w / 2 + j), sv * (d / 2 + j), z, 0, 'near' if sv < 0 else 'close')
    # the roof: its ridge runs along the front, or the gable looks at the street
    j = jet[n]; front = kind in ('bakery', 'merchant', 'cottage'); S, R_ = (w + 2 * j, d + 2 * j) if front else (d + 2 * j, w + 2 * j); k = S / 9.2; apex = top + L_.rise * k; q0 = 90 if front else 0
    out = 0.45; ln = (S / 2 + out) / math.cos(PITCH); rl = R_ + 0.9; m = max(2, round(rl / BAY)); st = ln / 2 / L_.slope
    along = lambda dg, t, o: (math.sin(math.radians(dg)) * o + math.cos(math.radians(dg)) * t, -math.cos(math.radians(dg)) * o + math.sin(math.radians(dg)) * t)
    for s in (0, 180):
        gd = q0 + s + 90; put('ket_gable_b' if kind == 'merchant' and s == (180 if front else 0) else 'ket_gable', *along(gd, 0, R_ / 2), top, gd, sx=k, sz=k, tint=pt, glow=None if R.random() < L_.lamps else False)
        for row in range(2):
            o = S / 2 + out - row * ln / 2 * math.cos(PITCH); z = top - out * TAN + 0.16 + row * ln / 2 * math.sin(PITCH)
            for i in range(m):
                put(roofs, *along(q0 + s, (i + 0.5) * rl / m - rl / 2, o + 0.05), z, q0 + s, tilt=math.degrees(PITCH) - 90, sx=rl / m / BAY, sz=st, tint=rf)
            for e in (-1, 1):
                put('ket_barge', *along(q0 + s, e * rl / 2 + (0.02 if e > 0 else 0.03), o + 0.02), z, q0 + s, 'near', tilt=math.degrees(PITCH) - 90, sy=-1, sz=st)
    m = max(2, round(rl / BAY))
    for i in range(m):
        put('ket_ridge', *along(q0, (i + 0.5) * rl / m - rl / 2, 0), apex + 0.10, q0, 'near', sx=rl / m / BAY, tint=rf)
    cu, cv = along(q0, R_ * (0.27 if R.random() < 0.5 else -0.27), -S * 0.12); cz = apex - 2.6; cs = 1.15 if kind == 'bakery' else 0.95; put('ket_chimney', cu, cv, cz, R.uniform(-9, 9), None, sx=cs, sy=cs); T.city.chimneys.append((x + cu * ca - cv * sa, y + cu * sa + cv * ca, cz + 4.35 + Z))
    if not front and kind != 'cross':            # small windows in the roof
        for u in ((-w * 0.24, w * 0.24) if kind == 'row' else (0.0,) if kind != 'tower' else (w * 0.2,)):
            v = S / 2 - 0.95; put('ket_dormer', u, -v, top + 0.95 * TAN - 0.12, 0, None, tint=None)
    if kind == 'cross':
        put('ket_dormer', 0, -d / 2 - j, top - 0.1, 0, None, s=1.7)
    if kind == 'tower':
        put('ket_turret', -w / 2 - 0.15, -d / 2 - 0.15, 3.9 if n == 1 else 5.4, 0, None)
    f = -d / 2; bl = w / 3
    if kind in SIGN and not h.get('place'):
        put('ket_sign_' + SIGN[kind], bl * 0.52, f - (0.02 if n == 0 else 0.06), 2.12, 0, 'near')
    if kind in ('row', 'merchant', 'tower') and L_.awnings:
        for u in ((-bl, bl) if kind == 'row' else (-bl,) if kind == 'merchant' else (bl,)):
            put(L_.awnings[0 if R.random() < 0.5 else 1], u, f - 0.1, 2.26, 0, 'near', sx=min(1.0, bl / 3.0))
    if not far_only:                              # what leans on the walls and waits at the corners
        P = lambda u, v, z=0.12: (x + u * ca - v * sa, y + u * sa + v * ca, z + Z)
        for side in (-1, 1) if L_.by_door is None else ():
            r = R.random(); u = side * (w / 2 - 0.45); nm = 'ket_pots' if r < 0.45 else 'prop_barrel' if r < 0.62 else 'prop_sacks' if r < 0.72 and kind == 'bakery' else 'ket_churns' if r < 0.84 else 'kettle_pumpkin'
            T.things.put(nm, *P(side * bl * 0.47 + side * 0.25 if kind in ('cottage', 'long') and R.random() < 0.5 else u, f - 0.62), face + R.uniform(-25, 25), 0.9)
        r = R.random(); v = R.uniform(-0.25, 0.25) * d; side = -1 if R.random() < 0.5 else 1
        if L_.by_door is not None:
            for q in (-1, 1):
                nm, s = L_.by_door[int(R.integers(len(L_.by_door)))]
                if nm:
                    T.things.put(nm, *P(q * (w / 2 - 0.45), f - 0.62), face + R.uniform(-25, 25), s)
            nm, s, off, turn = L_.by_side[int(R.integers(len(L_.by_side)))]; T.things.put(nm, *P(side * (w / 2 + off), v), face + turn * side, s)
        elif r < 0.3:
            T.things.put('ket_ladder', *P(side * (w / 2 + 0.75), v), face + 90 * side, 1.0, tilt=-11)
        elif r < 0.6:
            T.things.put('prop_logs', *P(side * (w / 2 + 0.7), v), face + 90, 1.1)
        elif r < 0.8:
            T.things.put('prop_crate', *P(side * (w / 2 + 0.6), v), face + 12, 1.0); T.things.put('prop_barrel', *P(side * (w / 2 + 0.6), v + 0.95), 40, 1.0)
        else:
            T.things.put('hearth_bush', *P(side * (w / 2 + 0.8), v), 60 * v, 0.55)
    return deep, (x, y, top + Z)


def _bays(S, deep, how):
    """how: 'all' real beams on every side, the finest on the front, 'front' lighter ones with flat cards for the walls that are not the front, 'cards' flat cards everywhere"""
    for name, X, Y, z, dg, only, kw in deep:
        if how != 'all' and (only == 'close' or how == 'cards' and only == 'near'):
            continue
        q = dict(kw); s = q.pop('s', 1.0); flat = name in CARDS and (how == 'cards' or how == 'front' and only == 'side'); q = dict(q, glow=False) if flat else q; S.put('f' + name if flat else name, X, Y, z, dg, s, lv=2 if how == 'cards' else 0 if how == 'all' and (only != 'side' or name[4:] == 'g_logs') else 1, **q)          # the lighter firewood wall lost its bricks


def _walls(sets, how, low=False, genre=''):
    """a maker of houses; each set of houses becomes one node"""
    def make(node):
        k = 0
        for houses in sets:
            S = One(); S.light = low; S.step = 0.0 if how == 'all' else 0.075 if low else 0.04; [_bays(S, deep, how) for deep in houses]; home = node.attachNewNode(how) if len(sets) > 1 else node; k += S.melt(home)
            if how != 'all':
                far_lights(home, houses, CARDS, genre, how == 'front')
        return k
    return make


def _houses(T, parent, blocks, y0):
    """blocks: (i, j) -> its four houses. Beams near you, further off the front with cards for the other walls, then cards alone; far away four blocks are one mesh"""
    k = 0; wide = {}; r = 25.5; G_ = T.city.genre
    for (i, j), hs in blocks.items():
        wide.setdefault((i // 2, j // 2), []).append((i, j, hs))
    supers = {}
    if T.city.big is not None:                       # and from very far four of those are one: seen over the roofs there would be dozens
        for I, J in wide:
            supers.setdefault((I // 2, J // 2), []).append((I, J))
        for (A, B), some in supers.items():
            far = LODNode('super'); top = parent.attachNewNode(far); far.setCenter(Point3(A * 144 + 72, y0 + B * 144 + 72, 3)); near, off = top.attachNewNode('near'), top.attachNewNode('off'); far.addSwitch(180, 0); far.addSwitch(1500, 180); all_ = [b for q in some for b in wide[q]]; every = [deep for _, _, hs in all_ for deep, _ in hs]; top.setPythonTag('box', homes([hs for _, _, hs in all_]))
            S = One(); S.rough = 2.4; [_bays(S, deep, 'cards') for deep in every]; k += S.melt(off); far_lights(off, every, CARDS, G_, plain=True); supers[A, B] = near
    for (I, J), group in wide.items():
        out = LODNode('blocks'); on = (supers[I // 2, J // 2] if supers else parent).attachNewNode(out); out.setCenter(Point3(I * 72 + 36, y0 + J * 72 + 36, 3)); fine, one, off = NodePath('fine'), NodePath('one'), NodePath('off'); front = 34.0 if T.low else 44.0; swap = 36 * 1.42 + front - r + 2
        S = One(); [_bays(S, deep, 'cards') for _, _, hs in group for deep, _ in hs]; k += S.melt(one); every = [deep for _, _, hs in group for deep, _ in hs]
        far_lights(one, every, CARDS, G_)
        if T.city.big is not None:                   # a grown city is seen from much further away: one step more, of rough shapes and one pane for each window
            S = One(); S.rough = 2.4; [_bays(S, deep, 'cards') for deep in every]; k += S.melt(off); far_lights(off, every, CARDS, G_, plain=True)
        for i, j, hs in group:
            x, y = i * 36 + 18, y0 + j * 36 + 18; tops = ([] if T.low else [31.0]) + [front, 1500.0]; ln = ladder(fine, x, y, tops); m = len(tops) - 2; ln.setPythonTag('box', homes([hs])); every = [d for d, _ in hs]
            k += _walls([every], 'cards', False, G_)(ln.getChild(m + 1)); T.close.add(x, y, ln, m, _walls([every], 'front', T.low, G_))
            if not T.low:                # near you each house changes by itself: the one you stand before shows every beam at its finest
                own = [ladder(ln.getChild(0), hx, hy, (12.5, 1000.0)) for _, (hx, hy, _) in hs]; T.close.add(x, y, ln, 0, _walls([[d] for d in every], 'front', False, G_), [n.getChild(1) for n in own])
                for n, (deep, (hx, hy, _)) in zip(own, hs):
                    T.close.add(hx, hy, n, 0, _walls([[deep]], 'all', False, G_))
        on.setPythonTag('box', homes([hs for _, _, hs in group])); fine.reparentTo(on); one.reparentTo(on); out.addSwitch(swap, 0); out.addSwitch(1500 if T.city.big is None else 125, swap)
        if T.city.big is not None:
            off.reparentTo(on); out.addSwitch(1500, 125)
    return k


def homes(groups):
    # the box round some houses, roofs and chimneys and all
    b = np.array([h for hs in groups for _, h in hs], float); return (b[:, 0].min() - 8.5, b[:, 1].min() - 8.5, b[:, 0].max() + 8.5, b[:, 1].max() + 8.5, b[:, 2].max() + 7.5)


# ---------------------------------------------------------------- the town
class Tiles(One):
    """the ground of a town: the paving of Kettleton in the colours of this one"""
    def __init__(self, tints): super().__init__(72.0); self.tints = tints

    def put(self, name, *a, **kw):
        if name in self.tints:
            kw.setdefault('tint', self.tints[name])
        super().put(name, *a, **kw)


class Town:
    style = Look; tiles = {}; pre = 'ket_'
    grass, hay = (0.36, 0.43, 0.17), (0.60, 0.46, 0.20)          # the two colours of the ground
    ground = ('grass', ((1.0, 0.95, 0.72, 0.25), (1.12, 0.96, 0.80, 0.3), (1.3, 1.1, 0.95, 0.4)), (0.6, 0.5, 0.4)); blades = ((0.30, 0.38, 0.13), (0.42, 0.48, 0.18), (0.58, 0.55, 0.24), (0.72, 0.60, 0.30)); flowers = 0.16
    rill = (0.12, 0.27, 0.27); halo = (0.62, 0.40, 0.18); pool_col = (1.0, 0.66, 0.34); woods = ('hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d'); wood_size = 1.0
    bulb_cols = ((1.0, 0.80, 0.44), (1.0, 0.64, 0.38), (1.0, 0.90, 0.64)); flag_cols = ((0.72, 0.26, 0.22), (0.86, 0.78, 0.60), (0.28, 0.42, 0.50), (0.80, 0.58, 0.22)); lamp_at = (0.62, 4.45)
    gate_lamps = ((4.75, 1.1, 4.6, 1.2),); veil = (0.0, 1.98, 1.24)

    def __init__(self, city, low):
        self.city, self.low, self.site = city, low, Site(city); self.things = Things(low); self.things.base = city.gz; self.things.far = city.big is not None; self.close = Close(); self.floor = Tiles(self.tiles); self.leaf = LEAF; self.marks = []; self.lamps = []; self.glow = None
        self.night = city.night = NightLights(city, low) if city.genre in MOODS and look.ACTIVE and not os.environ.get('COZY_PLAIN_NIGHT') else None

    def home(self, h, far=False): return house(self, h, far)

    def houses(self, parent, blocks, y0): return _houses(self, parent, blocks, y0)

    def near36(self, v): return v - 36.0 * round(v / 36.0)

    def build(self):
        c = self.city; N = c.notes; y0 = c.y0; self.rng = np.random.default_rng(77); k = 0; blocks = {}
        for h in N.houses:
            h['poster'] = any(math.hypot(p[0] - h['x'], p[1] - h['y']) < 7.5 for p in N.posters); deep, mid = self.home(h)
            if self.night is not None and self.style is not None:
                self.night.house(h, deep, max(3.0, h['h'] - 2.0) if h['h'] < 6.0 else h['h'] - 1.0, h['h'] + 2.6)
            blocks.setdefault((math.floor(h['x'] / 36), math.floor((h['y'] - y0) / 36)), []).append((deep, mid)); breathe()
        k += self.houses(c.node, blocks, y0); S = One(); dark = Glow()
        for h in N.houses if self.style is not None else ():                         # darkness inside: no daylight shows past the edge of a shop window
            dark.add(*geo.box(h['w'] - 1.1, h['d'] - 1.1, 2.9 if h['h'] < 6.0 else 5.4), (0.045, 0.030, 0.026), geo.rot_z(math.radians(h['face'])), o=(h['x'], h['y'], 0.05 + h.get('z', 0.0)), fix=False)
        if self.style is not None:
            n = c.node.attachNewNode(dark.node('dark')); look.unlit(n); look.draw_early(n)
        for name, x, y, z, dg, kw in N.boards:
            S.put(name, x, y, z, dg, lv=1, **kw)
        k += S.melt(c.node)
        self.streets(); self.edges(); self.plaza(); self.parks(); self.market(); self.props(); self.lights()
        if c.big is not None:
            from .bigtown import dresser
            D = dresser(c.big)(self); D.pave(); breathe(); D.river(); breathe(); D.stand(); breathe(); D.doors(); D.strings(); breathe()
        k += self.floor.melt(c.node); k += self.things.melt(c.node, self.close); self.land(); self.shade(); print('city', c.genre, 'new look, houses', len(N.houses), 'meshes', k)

    # ------------------------------------------------ streets
    def strip(self, name, x, y, dg, n, L, **kw):
        """n tiles in a row along the direction dg turns +y to"""
        a = math.radians(dg); dx, dy = -math.sin(a), math.cos(a)
        for i in range(n):
            t = (i + 0.5) * L / n; nm = 'ket_street_b' if name == 'ket_street' and self.rng.random() < 0.16 else name; self.floor.put(nm, x + dx * t, y + dy * t, 0, dg, sy=L / n / 4.0, **kw)

    def streets(self):
        c = self.city; y0 = c.y0; f = self.floor; W = c.W / 2 + 4; xs, ys = c.xs, c.ys; top = y0 + (c.D if c.big is None else 212)
        inside = lambda x, y: abs(x) < 31.9 and ys[2] + 4 < y < ys[4] - 4
        for x in xs[1:-1]:
            e = 2.0 if x == 0 else 0.0
            for j in range(6):
                a, b = ys[j] + 4, min(ys[j + 1] - 4, top)
                if inside(x, (a + b) / 2):
                    continue
                n = max(1, round((b - a) / 4)); self.strip('ket_street', x + e - 0.03, a, 0, n, b - a); self.strip('ket_street', x - e + 0.03, b, 180, n, b - a)
                if e:
                    self.strip('ket_middle', x, a, 0, n, b - a)
        cols = [-W, *xs[1:-1], W]
        for j, y in enumerate(ys[:-1]):
            for a, b in zip(cols, cols[1:]):
                a = a + (0 if a == -W else 6 if a == 0 else 4); b = b - (0 if b == W else 6 if b == 0 else 4); n = max(1, round((b - a) / 4))
                if inside((a + b) / 2, y):
                    continue
                self.strip('ket_street', a, y + 0.03, -90, n, b - a); self.strip('ket_street', b, y - 0.03, 90, n, b - a)
                if 0 < j and abs((a + b) / 2) < 90:             # a rill of clear water runs along the north side, under small bridges
                    self.strip('ket_rill', a + 1.2, y + 3.35, -90, 6, b - a - 2.4, lv=2); self.water.append((a + 1.0, y + 2.95, b - 1.0, y + 3.75))
                    for x in (a + 1.0, (a + b) / 2, b - 1.0):
                        f.put('ket_bridge', x, y + 3.35, 0.0, 0, lv=1 if not self.low else 2)
            for x in xs[1:-1]:
                if not inside(x, y):
                    w = 12.0 if x == 0 else 8.0; n = int(w / 4)
                    for i in range(n):
                        for m in range(2):
                            f.put('ket_middle', x - w / 2 + 4 * i + 2, y - 2 + 4 * m, -0.035, 90 * ((i + m) % 2))
        for i in range(3):                                      # the way in, through the gate
            for m in range(3):
                f.put('ket_middle', -4 + 4 * i, y0 - 6 - 4 * m, -0.03, 90 * ((i + m) % 2))
        for x0, b0, x1, b1 in c.notes.blocks:                  # pavements with their kerbs
            n = max(1, round((b1 - b0) / 4)); self.strip('ket_pave', x0, b0, 0, n, b1 - b0); self.strip('ket_pave', x1, b1, 180, n, b1 - b0); q = x1 - x0 - 4.64; n = max(1, round(q / 4))
            self.strip('ket_pave', x1 - 2.32, b0, 90, n, q); self.strip('ket_pave', x0 + 2.32, b1, -90, n, q)
            for x in (x0 + 1.16, x1 - 1.16):
                for y in (b0 + 0.11, b1 - 0.11):
                    f.put('ket_slab', x, y, 0.045, 0, sx=2.36, sy=0.48, sz=1.65)

    water = night = None

    # ------------------------------------------------ ground, grass and the hills beyond the wall
    def land(self):
        from .halls_out import land, tufts
        c = self.city; y0 = c.y0; cy = (c.full[1] + c.full[3]) / 2; W, D = c.full[2] - c.full[0], c.full[3] - c.full[1]; B = c.big; V, F, C = [], [], []; rng = self.rng; green, straw = np.array(self.grass), np.array(self.hay)

        def grid(xs, ys, z, col):
            X, Y = np.meshgrid(xs, ys, indexing='ij'); n = len(ys); o = sum(len(v) for v in V); i, j = np.meshgrid(np.arange(len(xs) - 1), np.arange(n - 1), indexing='ij'); a = (i * n + j).ravel() + o; V.append(np.stack([X, Y, z(X, Y)], -1).reshape(-1, 3)); F.append(np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])); C.append(col(X, Y).reshape(-1, 3))
        wave = lambda X, Y: np.sin(X * 0.23 + 1) * np.sin(Y * 0.19) + 0.5 * np.sin(X * 0.51 - Y * 0.43)
        out = lambda X, Y: np.maximum(np.abs(X) - W / 2, np.abs(Y - cy) - D / 2)

        def hill(X, Y):
            d = np.clip((out(X, Y) - 4) / 95, 0, 1); a = np.arctan2(Y - cy, X); r = 0.62 + 0.38 * np.sin(a * 5 + 1) * np.sin(a * 3 + 2) + 0.22 * np.sin(a * 11); gate = 1 - np.exp(-((X / 26) ** 2)) * (Y < cy); z = -0.16 + 30 * d * d * (3 - 2 * d) * r * (0.35 + 0.65 * gate) + 0.7 * d * wave(X * 0.6, Y * 0.6)
            return z if B is None else np.where(out(X, Y) < 0, B.levels(X, Y - y0) + np.where(B.paved(X, Y - y0), -0.16, 0.035), z)
        tone = lambda X, Y: (green + (straw - green) * np.clip(0.35 + 0.3 * wave(X * 0.4, Y * 0.4), 0, 1)[..., None])
        s = 12.0 if self.low else 8.0; g = self.land_lines(s) if B is not None else (np.arange(-240, 241, s), np.arange(cy - 240, cy + 241, s)); grid(*g, hill, tone)
        lawns = [(b[0] + 2.3, b[1] + 2.3, b[2] - 2.3, b[3] - 2.3, 0.11) for b in c.notes.blocks] + [(*b, 0.05) for b in c.notes.lawns]
        for x0, a0, x1, a1, z in lawns:
            grid(np.linspace(x0, x1, 7), np.linspace(a0, a1, 7), lambda X, Y: z + 0.022 * wave(X, Y), tone)
        V, F, C = np.concatenate(V), np.concatenate(F), np.concatenate(C); land(self.site, V, F, C, self.ground[0], self.ground[1], (), 1.0, self.ground[2]); pts = []; n = 700 if self.low else 2600
        if B is not None:                      # grass on the open ground of the new districts
            m = 1600 if self.low else 6500; X, Y = rng.uniform(-179, 179, m), y0 + rng.uniform(2, 359, m); v = Y - y0; ok = ~B.paved(X, v, 0.5) & ~B.wet(X, v)
            for x, y in zip(X[ok], Y[ok]):
                if B.clear(x, y - y0, 0.25):
                    pts.append((x, y, c.gz(x, y) + 0.03, 0, 0))
        area = np.array([(l[2] - l[0]) * (l[3] - l[1]) for l in lawns]); solid = np.array([r for r in c.rects if r[2] - r[0] < 20]); rounds = np.array([q for q in c.circles if q[2] > 0.5])
        for i in rng.choice(len(lawns), n, p=area / area.sum()):
            l = lawns[i]; x, y = rng.uniform(l[0] + 0.3, l[2] - 0.3), rng.uniform(l[1] + 0.3, l[3] - 0.3)
            if not ((solid[:, 0] - 0.2 < x) & (x < solid[:, 2] + 0.2) & (solid[:, 1] - 0.2 < y) & (y < solid[:, 3] + 0.2)).any() and not (np.hypot(rounds[:, 0] - x, rounds[:, 1] - y) < rounds[:, 2] + 0.3).any() and not any(p[0] < x < p[2] and p[1] < y < p[3] for p in self.paved):
                pts.append((x, y, l[4], 0, 0))
        tufts(self.site, pts, self.blades, flowers=self.flowers, tall=1.0, cell=27.0, far=22.0)
        # woods and a few roofs on the hills
        S = One(); m = 60 if self.low else 130
        for i in range(m):
            a = rng.uniform(0, math.tau); r = rng.uniform(1.28, 1.95); x, y = math.cos(a) * W / 2 * r * 1.05, cy + math.sin(a) * D / 2 * r * 1.05
            if out(np.float64(x), np.float64(y)) > 14 and not (abs(x) < 9 and y < cy):
                S.put(self.woods[i % len(self.woods)], x, y, float(hill(np.float64(x), np.float64(y))) - 0.2, i * 77, rng.uniform(0.9, 1.6) * self.wood_size, lv=2, leaf=self.leaf[int(rng.integers(5))])
        for i in range(12):
            a = i / 12 * math.tau + 0.2; x, y = math.cos(a) * W * 0.73, cy + math.sin(a) * W * 0.73; z = float(hill(np.float64(x), np.float64(y))) - 0.5
            self.far_home(S, dict(x=x, y=y, w=9.0, d=8.5, h=5.5 + (i % 3), face=math.degrees(a) - 90, roof=i, wall=i, poster=False), z)
        S.melt(c.node)

    def land_lines(self, s):
        """where the ground of a grown city has its corners: close together in the new districts, a pair at every step in height"""
        c = self.city; B = c.big; y0 = c.y0; f = 3.0 if self.low else 2.0; e = 0.05; x0, a, x1, b = c.full; us, vs = B.lines_of_land(); ou = B.old[0]
        xs = [*np.arange(x0 - 140, x0, 14), *np.arange(x0, -ou, f), *np.arange(-ou, ou, 4.0), *np.arange(ou, x1 + 0.1, f), *np.arange(x1 + 14, x1 + 141, 14)] + [u + k for u in us for k in (-e, e)]
        ys = [*np.arange(a - 140, a, 14), *np.arange(a, b + 0.1, f), *np.arange(b + 14, b + 141, 14)] + [y0 + v + k for v in vs for k in (-e, e)]
        thin = lambda v: np.array([p for i, p in enumerate(v) if i == 0 or p - v[i - 1] > 1e-3]); return thin(sorted(map(float, xs))), thin(sorted(map(float, ys)))

    def far_home(self, S, h, z):
        n = len(self.city.chimneys); deep, _ = self.home(h, True); _bays(S, [(q[0], q[1], q[2], q[3] + z, *q[4:6], {a: b for a, b in q[6].items() if a != 'skew'}) for q in deep], 'cards'); del self.city.chimneys[n:]

    # ------------------------------------------------ the wall, its towers and the gate
    def edges(self):
        c = self.city; y0 = c.y0; W, D = c.full[2] - c.full[0], c.full[3] - c.full[1]; T = self.things; up = lambda x, y: 0.0 if c.big is None else max(0.0, c.gz(x * 0.99, min(y, y0 + D - 1))); homes = [(h['x'], h['y'], max(h['w'], h['d']) / 2) for h in c.notes.houses]; free = lambda x, y, r: all(max(abs(x - a), abs(y - b)) > q + r for a, b, q in homes)
        S = T; n = int(W / 6)
        for i in range(n + 1):
            t = -W / 2 + W * (i + 0.5) / n
            for x, y, dg in ((t, y0, 180), (t, y0 + D, 0), (-W / 2, y0 + D / 2 + t, 90), (W / 2, y0 + D / 2 + t, -90)):
                if i < n and free(x, y, 1.0) and not (y == y0 and abs(x) < 10):
                    S.put(self.pre + 'wall', x, y, up(x, y), dg, big=True, sx=W / n / 6.0)
        for s in (-1, 1):
            S.put(self.pre + 'wall', s * 9.3, y0, 0, 180, big=True, sx=0.9)
        for i in range(m := 28 if c.big is None else 48):
            p = i / m * 2 * (W + D); x, y = (-W / 2 + p, y0 + D) if p < W else (W / 2, y0 + D - (p - W)) if p < W + D else (W / 2 - (p - W - D), y0) if p < 2 * W + D else (-W / 2, y0 + (p - 2 * W - D))
            if not (abs(y - y0) < 1 and abs(x) < 14) and free(x, y, 1.2):
                S.put(self.pre + 'tower', x, y, up(x, y), self.tower_turn(i), big=True, sz=1.0 + 0.12 * (i % 3))
        for s in (-1, 1):
            self.by_gate(s, y0); self.lamps += [(s * x, y0 + y, z, r) for x, y, z, r in self.gate_lamps]
        self.gateway()

    def gateway(self):
        c = self.city; y0 = c.y0; n = assets3d.place(c.node, self.pre + 'gate', (0, y0 - 0.5, 0)); n.setH(180)
        from .halls_art import gate as veil
        class H: pass
        h = H(); h.gate = (0, 0, 0); h.col = c.h.col; h.node = NodePath('veil'); veil(h); h.node.reparentTo(c.node); h.node.setPosHprScale(0, y0 - 0.55, self.veil[0], 180, 0, 0, self.veil[1], 1, self.veil[2]); h.node.setColorScale(0.62, 0.62, 0.62, 1)

    def tower_turn(self, i): return i * 47

    def by_gate(self, s, y0): self.things.put('ket_pots', s * 5.0, y0 + 1.5, 0, 30 * s, 1.2)

    # ------------------------------------------------ the square and its fountain
    rings = (11.2, 20.0, 26.0)

    def bare(self, x, y): return max(abs(x), abs(y)) <= 6.5 and math.hypot(x, y) <= 11          # where the square is not paved

    def plaza(self):
        c = self.city; X, Y = c.plaza; f = self.floor
        for i in range(16):
            for j in range(16):
                x, y = -30 + 4 * i, -30 + 4 * j
                if not self.bare(x, y):
                    f.put('ket_square', X + x, Y + y, 0)
        for r in self.rings:
            n = int(math.tau * r / 1.0)
            for i in range(n):
                a = i / n * math.tau; f.put('ket_slab', X + math.cos(a) * r, Y + math.sin(a) * r, 0.035, math.degrees(a) + 90)
        self.centre(X, Y)

    def centre(self, X, Y):
        from .halls_out import water
        if self.night is not None:
            self.night.lump(X, Y, 10.0, 0.0, 0.8); self.night.lump(X, Y, 4.6, 0.8, 7.4, 10.0)
        c = self.city; assets3d.place(c.node, 'ket_fountain', (X, Y, 0.0)); n = 48; a = np.arange(n) / n * math.tau; V = [(X, Y, 0.72)] + [(X + math.cos(q) * r, Y + math.sin(q) * r, 0.72) for r in (5.0, 9.4) for q in a]
        F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [t for i in range(n) for p, q in [(1 + i, 1 + (i + 1) % n)] for t in ((p, p + n, q + n), (p, q + n, q))]
        if look.ACTIVE:
            water(self.site, V, F, (0.10, 0.25, 0.25))
            for z0, x0, w, L in ((7.95, 7.55, 0.34, 1.1),):          # the pot pours for ever
                rows = [((X + x0 + L * t ** 0.6, Y - w * (0.8 + 0.5 * t), z0 - (z0 - 0.75) * t ** 1.6), (X + x0 + L * t ** 0.6, Y + w * (0.8 + 0.5 * t), z0 - (z0 - 0.75) * t ** 1.6)) for t in np.linspace(0, 1, 12)]; look.falling_water(rows).reparentTo(c.node)
        for i in range(8):
            b = i / 8 * math.tau; self.things.put('ket_bench', X + math.cos(b) * 13, Y + math.sin(b) * 13, 0.05, math.degrees(b) - 90)
        for i in range(8):                       # tubs of flowers and small trees round the square, cafe tables under parasols in two corners
            b = (i + 0.5) / 8 * math.tau; self.things.put('ket_pots', X + math.cos(b) * 13.2, Y + math.sin(b) * 13.2, 0.05, 40 * i, 1.15)
        for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            for u, v in ((23.5, 24.5), (27.0, 21.5)):
                self.cafe(X + sx * u, Y + sy * v, 0.05, int(u + sx + 2 * sy))

    def cafe(self, x, y, z, i):
        self.things.put('ket_cafe', x, y, z, 33 * i, 1.05)
        for k in range(3):
            a = 0.6 + 2.1 * k + i; self.things.put('tea_chair_' + 'abc'[(i + k) % 3], x + math.cos(a) * 0.95, y + math.sin(a) * 0.95, z, math.degrees(a) - 90 + 9 * k, 1.05)

    # ------------------------------------------------ parks, shrines, boards, the tea garden
    def parks(self):
        c = self.city; T = self.things; rng = self.rng; self.paved = []; f = self.floor
        for (x, y, h) in c.notes.trees:
            self.tree(x, y, h)
        pave = lambda x0, y0, x1, y1: (self.paved.append((x0, y0, x1, y1)), [f.put('ket_square', x0 + 2 + 4 * i, y0 + 2 + 4 * j, 0.055) for i in range(int((x1 - x0) / 4)) for j in range(int((y1 - y0) / 4))])
        for role, cx, cy, x0, y0, x1, y1 in c.parks:
            for x, y, dg, L in ((cx, y0 + 0.4, 0, x1 - x0), (cx, y1 - 0.4, 180, x1 - x0), (x0 + 0.4, cy, -90, y1 - y0), (x1 - 0.4, cy, 90, y1 - y0)):          # low walls full of flowers, open in the middle
                a = math.radians(dg); n = 7
                for i in range(n):
                    if i != 3:
                        t = (i + 0.5) * L / n - L / 2; T.put(self.fences[0] if i in (2, 4) else self.fences[1], x + math.cos(a) * t, y + math.sin(a) * t, 0, dg, sx=L / n / 3.1)
            if role[0] == 'shrine':
                pave(cx - 6, cy - 6, cx + 6, cy + 6)
            if role[0] == 'arena':
                self.arena(pave, cx, cy, x0, y0, x1, y1)
            if role[0] == 'board':
                pave(cx - 4, cy - 4, cx + 4, cy + 4)
            if role[0] == 'park':
                self.place(role[1], cx, cy)
        self.beds()
        for s in c.shrines:        # each with its own set piece, kept beside and behind the cover
            x, y = s['x'], s['y']; dg = s['face']; a = math.radians(dg); P = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), 0.06); zz = s['z']; T.put(self.pre + 'shrine', x, y, zz, dg, big=True)
            fx, fy = unit(dg); self.lamps += [(*P(q * 1.72, -0.5)[:2], zz + 3.9, 0.8) for q in (-1, 1)]
            def at(name, u, v, turn, s=1.0, **kw):          # u to the side, v behind the cover; a side that lies beyond the town wall moves to the other one
                q = P(u, v)
                if abs(q[0]) > c.W / 2 - 2.2 or q[1] > c.y0 + c.D - 2.2:
                    q = P(-u, v + (3.3 if v > 0 else -3.3)); turn = -turn
                T.put(name, *q, dg + turn, s, **kw)
            self.face = dg; self.around(s['title'], at, P)
            self.beam(x - fx * 1.3, y - fy * 1.3, zz)
        for key, _, x, y in c.boards:
            T.put(self.pre + 'board', x, y, 0.02, 0, big=True); self.lamps.append((x, y - 0.6, 3.1, 0.9))

    fences = ('ket_border', 'ket_fence')

    def tree(self, x, y, h): self.things.put(self.woods[int(abs(x * 3 + y)) % 4], x, y, -0.1, (x * 57 + y * 31) % 360, h * 0.15, big=True, leaf=self.leaf[int(abs(x * 7 + y * 5)) % 5])

    def arena(self, pave, cx, cy, x0, y0, x1, y1):
        T = self.things
        pave(cx - 8, cy - 8, cx + 8, cy + 8); T.put('ket_teacart', cx, cy + 2, 0.05, 0)
        for i, (tx, ty) in enumerate(((cx - 4.5, cy - 3.5), (cx + 4.5, cy - 3.5), (cx - 4.5, cy + 5), (cx + 4.5, cy + 5))):
            self.cafe(tx, ty, 0.05, i)
        q = [(x0 + 2.6, y0 + 3.4), (x1 - 2.6, y0 + 3.4), (x1 - 2.6, y1 - 3.4), (x0 + 2.6, y1 - 3.4)]
        for i in range(4):
            self.pole(*q[i], 4.2)
        self.wire((*q[0], 4.0), (*q[2], 4.0), 1.0, 34); self.wire((*q[1], 4.0), (*q[3], 4.0), 1.0, 34)

    def place(self, n, cx, cy):
        """the thing in the middle of each of the four named squares, with benches round it"""
        T = self.things; c = self.city
        if n % 2 == 0:
            s = 1.31; T.put('kettle_mill', cx, cy, 0.05, 0, s, big=True); hub = [float(v) for v in assets3d.load('kettle_mill').getTag('hub').split()]; q = c.node.attachNewNode('windmill'); q.setPos(cx + hub[0] * s, cy + hub[1] * s, 0.05 + hub[2] * s); n = assets3d.place(q, 'kettle_sails', (0, 0, 0), None, s); c.spin.append((n, 0, 0, 25))
            for i in range(5):
                T.put('prop_sacks' if i % 2 else 'kettle_pumpkin', cx + 2.9 + 0.5 * i, cy - 2.2 + 0.9 * i, 0.06, 50 * i, 1.0)
        else:
            T.put('ket_bandstand', cx, cy, 0.0, 0, big=True); self.lamps.append((cx, cy, 3.6, 1.6)); self.ring_lights(cx, cy, 4.55, 3.5)
        for i in range(6):                # round beds where the old ones were
            a = i / 6 * math.tau; T.put('ket_pots' if i % 2 else 'hearth_bush_b', cx + math.cos(a) * 9, cy + math.sin(a) * 9, 0.05, 60 * i, 1.7 if i % 2 else 0.6)
        for i in range(4):
            a = i / 4 * math.tau + 0.5; T.put('ket_bench', cx + math.cos(a) * 7.2, cy + math.sin(a) * 7.2, 0.06, math.degrees(a) - 90)

    def beds(self): pass

    def around(self, what, at, P):
        """the set piece of a shrine"""
        if 'Book' in what:
            at('ket_books', -4.6, 2.0, 38); at('ket_books', 4.6, 2.0, -38); self.cafe(*P(-5.4, -3.4), 1); self.cafe(*P(5.4, -3.4), 2)
        elif 'Rose' in what:
            [at('ket_roses', 0, -5.0 - 2.4 * q, 0) for q in range(3)]; [at('hearth_bush_b' if q % 2 else 'ket_border', math.cos(q * 0.63) * 5.4, 1.2 + math.sin(q * 0.63) * 4.6, math.degrees(q * 0.63) + 90, 0.75) for q in range(6)]
        elif 'Mill' in what or 'mill' in what:
            at('ket_millstones', -4.8, 1.0, 30, 1.1); at('kettle_sails', 4.6, 2.6, -24, 0.72, tilt=0.0); at('prop_sacks', -4.4, -2.2, 80, 1.1); at('kettle_barrow', 4.6, -2.0, 200, 1.1)
        else:
            at('ket_toys', -4.6, -1.0, 20, 1.35); at('ket_toys', 4.8, 0.6, 160, 1.1); at('prop_crate', 4.6, -2.6, 15); at('ket_teapot', -4.2, 2.4, 40, 1.5)

    def beam(self, x, y, z0=0.0):
        """the light that shows a shrine from across town: soft at its sides, gone at its top"""
        col = np.asarray(self.city.h.col) * 0.5 + 0.12; V, F, C = [], [], []
        for a in (0.0, math.pi / 2):
            u = np.array((math.cos(a), math.sin(a))); o = len(V)
            for z, m in ((0.8, 0.30), (6, 0.34), (20, 0.24), (44, 0.0)):
                for q, w in ((-1, 0), (0, 1), (1, 0)):
                    V.append((x + u[0] * q * 0.55, y + u[1] * q * 0.55, z0 + z)); C.append(col * m * w)
            F += [t for i in range(3) for j in range(2) for t in ((o + 3 * i + j, o + 3 * i + j + 1, o + 3 * i + j + 4), (o + 3 * i + j, o + 3 * i + j + 4, o + 3 * i + j + 3))]
        self.site.shafts.append((np.array(V, float), np.array(F), np.array(C)))

    # ------------------------------------------------ the market
    def market(self):
        T = self.things; aw = ((1.0, 0.50, 0.42), (0.52, 0.80, 0.62), (1.05, 0.80, 0.42), (0.68, 0.62, 0.95))
        for i, (x, y, side, _) in enumerate(self.city.stalls):
            dg = -90 if side > 0 else 90; self.stall(i, x, y, dg, aw); self.lamps.append((x - side * 0.9, y, 2.6, 1.1)); fx, fy = unit(dg); px, py = -fy, fx
            for q, nm in ((-2.2, 'prop_crate'), (2.2, 'prop_barrel'), (2.9, 'prop_sacks')):
                if (i + int(q * 3)) % 3:
                    T.put(nm, x + px * q - fx * 0.3, y + py * q - fy * 0.3, 0.02, 40 * i + 90 * q, 0.95)

    def stall(self, i, x, y, dg, aw): self.things.put('tea_stall' if i % 2 else 'tea_stall_b', x, y, 0, dg, 0.72, big=True, sz=1.2); self.things.put('tea_awning', x, y, 0, dg, 0.72, big=True, sz=1.2, tint=aw[i % 4])

    # ------------------------------------------------ lamps, benches, carts, strings of light
    carts = ('ket_cart',)

    def props(self):
        c = self.city; T = self.things; N = c.notes; y0 = c.y0
        for x, y in N.lamps:
            dx, dy = self.near36(x), self.near36(y - y0); dg = (0 if dy > 0 else 180) if abs(abs(dy) - 5.2) < 0.02 else (-90 if dx > 0 else 90); fx, fy = unit(dg); T.put(self.pre + 'lamp', x, y, 0.1, dg, 1.0, big=True); q, z = self.lamp_at; self.lamps.append((x + fx * q, y + fy * q, z, 1.5)); self.site_pool(x + fx, y + fy, 4.0, 0.10)
        for x, y, a in N.benches:
            T.put(self.pre + 'bench', x, y, c.gz(x, y) + 0.1, math.degrees(a))
        for i, (x, y, dg) in enumerate(((8.2, 22.5, 80), (-7.6, 53.5, -100), (31.0, 44.0, 10), (-40.6, 88.0, 95), (40.6, 128.0, -85), (-66, 40.6, 5), (68, 112.8, 170))):          # carts left at the kerb
            T.put(self.carts[i % len(self.carts)], x, y0 + y, 0.12, dg, 1.0)

    sheen = None          # what the water mirrors, for a town whose sky is darker than its lights

    def wet(self, V, F, col):
        from .halls_out import water
        n = water(self.site, V, F, col)
        if self.sheen:
            n.setShaderInput('skyCol', Vec3(*self.sheen)); n.setShaderInput('sunCol', Vec3(0, 0, 0))
        return n

    def site_pool(self, x, y, r, k):
        from .halls_in import pool
        pool(self.site, x, y, r, self.pool_col, k, z=0.15)

    def pole(self, x, y, h):
        self.things.put(self.pre + 'post', x, y, 0, 0, 0.62, sz=h / 2.6 / 0.62)

    def wire(self, a, b, sag, n, flags=False):
        """bulbs on a string, or small flags"""
        a, b = np.asarray(a, float), np.asarray(b, float); m = 22; t = np.linspace(0, 1, m); P = a + (b - a) * t[:, None]; P[:, 2] -= sag * 4 * t * (1 - t); d = b - a; d /= np.linalg.norm(d); w = 0.011; up = np.array([0, 0, w]); V = np.concatenate([P + up, P - up]); F = [q for i in range(m - 1) for q in ((i, i + m, i + m + 1), (i, i + m + 1, i + 1), (i + m, i, i + m + 1), (i + m + 1, i, i + 1))]
        self.wires.add(V, np.array(F), (0.10, 0.08, 0.07), fix=False); n = int(n * (0.6 if self.low else 1)); cols = self.flag_cols; bv, bf = geo.octa(0.055, 0.075, 0)
        for i in range(n):
            s = (i + 0.5) / n; p = a + (b - a) * s; p[2] -= sag * 4 * s * (1 - s)
            if flags:
                u = d * 0.15; q = np.array([p - u, p + u, p + (0, 0, -0.42) + np.cross(d, (0, 0, 1)) * 0.05 * math.sin(i * 2.3)]); self.wires.add(np.concatenate([q, q]), np.array([(0, 2, 1), (3, 4, 5)]), cols[i % len(cols)], fix=False)
            else:
                self.bulbs.add(bv, bf, self.bulb_cols[i % len(self.bulb_cols)], o=(p[0], p[1], p[2] - 0.08), fix=False)

    def ring_lights(self, x, y, r, z):
        for i in range(8):
            a, b = i / 8 * math.tau - math.pi / 2, (i + 1) / 8 * math.tau - math.pi / 2; self.wire((x + math.cos(a) * r, y + math.sin(a) * r, z), (x + math.cos(b) * r, y + math.sin(b) * r, z), 0.3, 9)

    def hold(self, x, y, side, z):
        """what a string can be tied to on this side of a street: the wall of a house, or a pole on the pavement"""
        for h in self.city.notes.houses:
            w, d = (h['w'], h['d']) if h['face'] in (0, 180) else (h['d'], h['w'])
            if abs(h['y'] - y) < d / 2 - 0.4 and 0 < (h['x'] - x) * side - w / 2 < 11 and h['h'] > 5.0:
                return h['x'] - side * (w / 2 + 0.2)
        q = x + side * (6.6 if x == 0 else 4.6); self.pole(q, y, z + 0.25); return q

    def lights(self):
        c = self.city; y0 = c.y0
        for i, y in enumerate(np.arange(y0 + 14, y0 + 70, 9.0)):
            y = y - (3.0 if 30 < y - y0 < 40 else 1.5 if y - y0 > 66 else 0); z = 5.0;          # never a pole in a crossing
            a, b = self.hold(0, y, -1, z), self.hold(0, y, 1, z); self.wire((a, y, z), (b, y, z), 0.8, int((b - a) * 1.6))
            if i % 2:
                self.wire((a, y + 1.4, z + 0.2), (b, y + 1.4, z + 0.2), 0.7, int((b - a) * 2.0), flags=True)
        for x in (-72.0, -36.0, 36.0, 72.0):
            for j in range(5):
                for v in (12.0, 24.0):
                    y = y0 + 36 * j + v
                    if abs(x) == 36 and 72 < y - y0 < 144:
                        continue
                    a, b = self.hold(x, y, -1, 4.8), self.hold(x, y, 1, 4.8); self.wire((a, y, 4.8), (b, y, 4.8), 0.6, int((b - a) * (2.0 if (j + int(v)) % 2 else 1.5)), flags=(j + int(x / 36) + int(v / 12)) % 2 == 0)

    # ------------------------------------------------ last: glows, shade, water
    def shade(self):
        from .halls_out import water
        c = self.city; S = Stage(self.low); S.marks = self.things.marks; walls = [r for r in c.rects if r[2] - r[0] < 13 or r[3] - r[1] < 13]; x0, a, x1, b = c.full; px = 3 if self.low else 5; parts = [(x0 - 4, a - 4, x1 + 4, b + 4, 0.0)]
        if c.big is not None:                      # one picture for each level of the ground
            S.marks = S.marks + [((-w, -d), (w, d), x, y, geo.rot_z(t)) for x, y, w, d, t in c.walls]; parts = c.big.shaded(a) if hasattr(c.big, 'shaded') else [(p + 0.3 if p > x0 else p - 4, a + q + 0.3 if q > 0 else a - 4, r - 0.3 if r < x1 else r + 4, a + s - 0.3 if s < 360 else a + 364, h) for p, q, r, s, h in c.big.floors()]
        for u0, p, u1, q, h in parts:
            n = S.shade(c.node, u0, p, u1, q, walls, px=px if c.big is None else px * 0.8, z=h + 0.155, dark=0.6); n.setName('city-shade'); breathe()
        c.node.attachNewNode(self.wires.node('wires')).setTwoSided(False); look.unlit(c.node.attachNewNode(self.bulbs.node('bulbs')))
        if look.ACTIVE and self.water:
            V, F = [], []
            for x0, a, x1, b, *up in self.water:
                n = 12; wz = up[0] if up else 0.035; o = len(V); V += [(x0 + (x1 - x0) * i / n, y, wz) for i in range(n + 1) for y in (a, b)]; F += [t for i in range(n) for q in (o + 2 * i,) for t in ((q, q + 2, q + 3), (q, q + 3, q + 1))]
            self.wet(V, F, self.rill)
        from .halls_art import _shafts
        _shafts(self.site)
        if look.ACTIVE:
            t = _spot(); look.halos([((x, y, z), r, (*self.halo, 1)) for x, y, z, r in self.lamps], t).reparentTo(c.node)
            if self.night is not None:
                self.night.hang(self.lamps, t)
        if c.big is not None:                      # in squares, so that what is behind you or behind the houses is not drawn
            for n in list(c.node.getChildren()):
                if n.getName() in ('glow', 'moonlight', 'wires', 'bulbs', 'windows', 'beams'):
                    melt.split(n, 72.0); breathe()


LEAF = ((1.0, 1.0, 1.0), (1.55, 1.02, 0.55), (1.7, 0.86, 0.5), (1.3, 1.12, 0.62), (0.9, 1.0, 0.8))          # an autumn town: green, gold, rust


_SPOT = None


def _spot():
    """a round soft light"""
    global _SPOT
    if _SPOT is None:
        from panda3d.core import Texture
        n = 64; y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; r = np.hypot(x, y); v = np.clip(1 - r, 0, 1) ** 2.4; _SPOT = Texture('city-glow'); _SPOT.setup2dTexture(n, n, Texture.T_unsigned_byte, Texture.F_rgb); _SPOT.setRamImage((np.repeat(v[..., None], 3, 2) * 255).astype(np.uint8).tobytes()); _SPOT.setWrapU(Texture.WM_clamp); _SPOT.setWrapV(Texture.WM_clamp)
    return _SPOT


TOWNS = {}          # the other cities add themselves (cities_more.py)


def order(city, low=False):
    """Houses and things first and the nearest of them first, then the streets, then grass and sky: what lies behind them is never coloured in for nothing.
    Small signs and posters too far off to be read are left out."""
    for n in city.node.getChildren():
        k = n.getName()
        if k in ('blocks', 'things') or k.startswith('body-') and 'kground' not in k:
            look.draw_early(n)
        elif k == 'land':
            look.draw_late(n, 5)
    if city.sky_node is not None:
        look.draw_late(city.sky_node, 20)
    lots = {}
    for n in list(city.node.getChildren()):
        if n.getName() == 'card' and max(n.getTightBounds()[1] - n.getTightBounds()[0]) < 3.4:
            q = n.getBounds().getCenter(); lots.setdefault((math.floor(q.x / 24), math.floor(q.y / 24)), []).append(n)
    for (i, j), ns in lots.items():
        lod = LODNode('cards'); on = city.node.attachNewNode(lod); lod.setCenter(Point3(i * 24 + 12, j * 24 + 12, 3)); g = on.attachNewNode('step'); [n.reparentTo(g) for n in ns]; lod.addSwitch(80 if low else 48, 0)          # Low measures every distance 2.6 times longer (menus.apply_quality): 80 is some 30 m there


def dress(city):
    """the layout is done: build the town"""
    low = getattr(city.g, 'save', None); low = (low.get('quality') if low is not None else None) == 'low' or bool(getattr(city.g, 'simple', False)); T = TOWNS.get(city.genre, Town)(city, low); T.water = []; T.wires, T.bulbs = Fine(False), Glow(); city.chimneys.clear(); T.build(); city.close = T.close; T.close.settle(0.0, city.y0); order(city, low)


from . import cities_more  # noqa: E402,F401  (it builds on all of the above)
CARDS = {n for names in NEEDED.values() for n in names if 'f' + n in names}          # walls and roofs with a flat picture of themselves for far off
