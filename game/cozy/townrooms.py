"""The insides of the places of a grown city (stage C2 of the living cities): eleven rooms in Kettleton, each with its own plan, light and one unexpected thing.

Place is a Hall like the house with the mini-game: a space of its own, built a little every frame while you walk towards its door. ROOMS holds one function for
each place that lays the room out and dresses it; `h` is the Place and `S` the Stage that melts the models. Things you can do are small games (Bake, Throw, Sort,
Bells) or single acts (Touch). The people who work here come from the city's plan (kettlefolk.py) and are brought to life by townsfolk.Company.

Room coordinates: the street door is at (0, 0), the room lies toward +y. Faces as everywhere: 0 looks to -y, 90 to +x, 180 to +y, -90 to -x."""
import math
import random
import sys

import numpy as np
from panda3d.core import CardMaker, NodePath, Point3, TransparencyAttrib, Vec3

from . import assets3d, folk, look
from .cityrooms import Room
from .halls import MiniGame
from .halls_art import Stage, _shafts, flame, moonlight, unit
from .halls_in import lights, one, pool

WARM, LAMP = (1.0, 0.62, 0.32), (1.0, 0.80, 0.55)
SUN = (0.20, 0.135, 0.075)                                     # the low sun of Kettleton through a window
# panels a wall can be made of: models, width, height
WALLS = dict(home=(('home_wall', 'home_wall_b'), 2.4, 4.08), lodge=(('lodge_wall',), 2.9, 5.0), manor=(('manor_wall', 'manor_wall_b'), 2.5, 6.0), tea=(('tea_wall', 'tea_wall_b'), 4.0, 7.5), hall=(('trade_hwall',), 4.4, 7.2), clock=(('clock_wall',), 5.3, 9.0))
WINDOWS = dict(home=('home_window', 2.6, 4.08), tea=('tea_window', 4.0, 7.5), manor=('manor_window', 2.5, 6.0))
FLOORS = dict(home=(('home_floor', 'home_floor_b'), 3.8, 3.5, -1.85), lodge=(('lodge_floor',), 2.86, 3.0, 0), tea=(('tea_floor',), 4.0, 4.0, 0), stone=(('tea_floor_b',), 4.0, 4.0, 0), manor=(('manor_floor', 'manor_floor_b'), 5.0, 5.0, 0), boards=(('trade_boards',), 4.0, 4.0, 0))
# other ways out: where you come out in the street: u, v, the way you face (as a heading: 0 is +v, 90 is -u), and the words
WAYS = {
    'bakery': dict(cellar=(-128.0, 259.6, 0, 'Down the cellar stairs to the quay')), 'books': dict(top=(-15.4, 346.6, 180, 'Up to the reading terrace')),
    'toys': dict(yard=(124.6, 78.2, -90, 'Out of the back door into the yard')), 'flowers': dict(back=(-160.0, 73.6, 0, 'Out at the back, to the beehives')),
}
COLOURS = dict(bakery=(1.0, .68, .34), books=(.86, .62, .40), flowers=(.62, .86, .52), knit=(.95, .56, .50), toys=(.98, .72, .32), post=(.92, .46, .36), cats=(.96, .74, .54), music=(.72, .60, .92), pottery=(.90, .60, .42), jam=(.84, .40, .54), cinema=(.62, .56, .92))


class Place(Room):
    """one of the places of a city, from inside. outer: the city's Hall; key: which place"""
    def __init__(self, outer, key):
        super().__init__(outer); self.key = key; self.spec = outer.city.big.doors[key]; self.name, self.sub, self.col, self.way = self.spec['name'], self.spec['kind'], COLOURS[key], None; self.PARTS = {}; self.company = None

    def outside(self):
        """where you come out: x, y, heading"""
        w = WAYS.get(self.key, {}).get(self.way)
        if w:
            return w[0], self.outer.city.y0 + w[1], w[2]
        d = self.spec; return d['x'] + d['fx'] * 2.4, d['y'] + d['fy'] * 2.4, d['deg'] + 180

    def _build_room(self):
        if self.built:
            self.built.removeNode()
        self.node = self.built = self.root.attachNewNode('room'); self.rng = np.random.default_rng(folk.seed_of(self.key) % 9999)
        self.rects, self.plats, self.items, self.lamps, self.circles, self.springs = [], [], [], [], [], []
        self.spin, self.bob, self.steam, self.guests, self.walls, self.parts = [], [], [], [], [], {}
        self.bounds, self.arena, self.jump, self.floor_fn, self.mg, self.playing, self.movers = (-8, 0.0, 8, 8), None, 6.6, None, None, True, []
        self.theme = dict(fog=(0.004, (0.30, 0.19, 0.13)), amb=((0.30, 0.23, 0.18), (0.18, 0.12, 0.08), (0.32, 0.20, 0.12)), sun=0.0)
        from .fine import Glow
        S = self.stage = Stage(getattr(self.g, 'save', {}).get('quality') == 'low' or self.g.simple); self.fires, self.shafts, self.gl, self.wires = [], [], Glow(), None
        ROOMS[self.key](self, S)
        if self.wires is not None:
            self.node.attachNewNode(self.wires.node('wires'))
        n = S.melt(self.node); look.unlit(self.node.attachNewNode(self.gl.node('hall-glow'))); _shafts(self)
        if self.fires and look.ACTIVE:
            look.flames(self.node, self.fires)
        from .townsfolk import Company
        self.company = Company(self); self.stage = None; del self.gl; self._index(); print('place', self.key, 'meshes', n)

    def action(self, args):
        if args[0] == 'folk':
            self.company.talk(args[1])
        else:
            super().action(args)

    def enter(self):
        super().enter()
        if self.company is not None:
            self.company.arrive()

    def update(self, dt):
        super().update(dt); p = self.player()
        for m in self.movers:
            m(dt, p)
        if self.company is not None:
            self.company.update(dt, p)

    def leave(self):
        q = getattr(self, 'screen', None)
        if q is not None and hasattr(q, 'close'):                      # a film must not go on playing in an empty house
            q.close(); q.wait = 2.0
        super().leave()

    def unload(self):
        self.company = None; self.movers, self.parts, self.walls = [], {}, []; super().unload()

    # ------------------------------------------------ what the rooms are made of
    def shell(self, S, pts, wall='home', H=4.0, floor='home', gaps=(), windows='home', ceiling=True, tint=None, dark=0.62, beams=0, sun=SUN, reach=4.2, pane=(1.0, 0.86, 0.62), ground=1.0):
        """walls along the corner points (counterclockwise, the street door in the first side), a floor and a ceiling. gaps: side, metres along it, 'window' or a width"""
        names, w0, h0 = WALLS[wall]; wn, ww, wh = WINDOWS[windows]; n = len(pts); xs, ys = [p[0] for p in pts], [p[1] for p in pts]; self.bounds = (min(xs) - 0.4, min(ys) - 0.2, max(xs) + 0.4, max(ys) + 0.4); k = 0; shade = []
        for i in range(n):
            a, b = np.array(pts[i], float), np.array(pts[(i + 1) % n], float); L = float(np.hypot(*(b - a))); d = (b - a) / L; deg = math.degrees(math.atan2(d[1], d[0])) + 180; m = (a + b) / 2; out = np.array([d[1], -d[0]])
            self.walls.append((m[0] + out[0] * 0.25, m[1] + out[1] * 0.25, L / 2 + 0.3, 0.25, math.atan2(d[1], d[0])))
            cuts = [(t, ww if q == 'window' else q, q) for j, t, q in gaps if j == i]
            if i == 0:
                cuts.append((float((np.array([0, 0]) - a) @ d), 3.3, 'door'))
            s = 0.0
            for t, w, q in sorted(cuts) + [(L, 0, None)]:
                e = t - w / 2; c = max(1, round((e - s) / w0)) if e - s > 0.08 else 0
                for j in range(c):
                    p = a + d * (s + (e - s) * (j + 0.5) / c); k += 1; S.put(names[(k * 7 + k // 3) % len(names)], p[0], p[1], 0, deg, sx=(e - s) / c / w0 * 1.004, sz=H / h0, tint=tint)
                p = a + d * t
                if q == 'window':
                    S.put(wn, p[0], p[1], 0, deg, sz=H / wh, glow=pane); moonlight(self, p[0], p[1], deg, ww * 0.6, 1.0, H * 0.68, reach, sun)
                elif q == 'door':
                    c = max(1, round(w / w0)); [S.put(names[0], p[0] - d[0] * w * ((j + 0.5) / c - 0.5), p[1], 0, deg, sx=w / c / w0, sz=H / h0, tint=tint) for j in range(c)]
                s = t + w / 2
            shade.append((min(a[0], b[0]) - 0.1, min(a[1], b[1]) - 0.1, max(a[0], b[0]) + 0.1, max(a[1], b[1]) + 0.1)) if min(abs(d)) < 0.01 else None
        self.pts = pts; self.tiles(S, floor, 0.0, dark=ground)
        if ceiling:
            self.tiles(S, ceiling if isinstance(ceiling, str) else 'tea', H, True, dark)
        for j in range(beams):
            y = self.bounds[1] + (self.bounds[3] - self.bounds[1]) * (j + 0.5) / beams; x0, x1 = self.span(y); S.put('tea_purlin', (x0 + x1) / 2, y, H - 0.34, 90, sx=1.2, sy=(x1 - x0) / 10, sz=1.05)
        S.put('hall_exit', 0, 0.28, 0, 180, glow=(1.0, 0.78, 0.5)); self.items.append((Point3(0, 1.0, 1.4), 'Go back outside', ('leave_hall',), 1.6)); self.lamp((0, 1.4, 2.6), LAMP, 0.09)
        b = self.bounds; self.shades = (b, shade)

    def inside(self, x, y, grow=0.0):
        """does this spot lie in the room (or nearly)?"""
        q = False; P = self.pts; near = 1e9
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                q = not q
            t = max(0, min(1, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2))); near = min(near, math.hypot(x0 + t * (x1 - x0) - x, y0 + t * (y1 - y0) - y))
        return q or near < grow

    def span(self, y):
        """from where to where the room reaches at this depth"""
        xs = [x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(self.pts, self.pts[1:] + self.pts[:1]) if (y0 > y) != (y1 > y)]; return (min(xs), max(xs)) if xs else (0, 0)

    def tiles(self, S, kind, z, over=False, dark=1.0):
        names, w, d, off = FLOORS[kind]; x0, y0, x1, y1 = self.bounds; nx, ny = math.ceil((x1 - x0) / w), math.ceil((y1 - y0) / d); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for i in range(nx):
            for j in range(ny):
                x, y = cx + (i - (nx - 1) / 2) * w, cy + (j - (ny - 1) / 2) * d
                if any(self.inside(x + a * w / 2, y + b * d / 2) for a in (-1, 0, 1) for b in (-1, 0, 1)) or self.inside(x, y, w * 0.45):
                    nm = names[(i + 2 * j) % len(names)]; S.put(nm, x + (off if not over else -off), y, z, 0, tint=(dark,) * 3 if over and not isinstance(dark, tuple) else dark if over or isinstance(dark, tuple) else None, roll=180 if over else 0)

    def shade(self, S, dark=0.75):
        (x0, y0, x1, y1), w = self.shades; S.shade(self.node, x0, y0, x1, y1, w, dark=dark)

    def set(self, S, name, x, y, deg=0.0, r=None, box=None, z=0.0, **kw):
        """a model that stands in the way: r a round one, box (width, depth) a square one whose back is at y 0 of the model unless a third number moves its middle"""
        S.put(name, x, y, z, deg, **kw); a = math.radians(deg)
        if r:
            self.circles.append((x, y, r))
        if box:
            w, d = box[:2]; o = box[2] if len(box) > 2 else -d / 2; self.walls.append((x - math.sin(a) * o, y + math.cos(a) * o, w / 2, d / 2, a))

    def pendant(self, S, x, y, z, s=0.8, r=3.0, k=0.3, light=0.06):
        S.put('hall_pendant', x, y, z, 40 * x, s); pool(self, x, y, r, WARM, k); self.lamp((x, y, z + 0.2), LAMP, light)

    def touch(self, x, y, z, words, key, r=1.8): self.items.append((Point3(x, y, z), words, ('mg', key), r))

    def way_out(self, S, name, x, y, deg, z=0.0, size=0.8):
        """another door: the back door, the stairs to the roof"""
        fx, fy = unit(deg); S.put('hall_exit', x + fx * 0.25, y + fy * 0.25, z, deg, size, glow=(1.0, 0.78, 0.5)); self.items.append((Point3(x + fx * 1.1, y + fy * 1.1, z + 1.4), WAYS[self.key][name][3], ('leave_by', name), 1.6)); self.lamp((x + fx, y + fy, z + 2.2), LAMP, 0.12); self.PARTS[name] = (x + fx * 2.0, y + fy * 2.0, deg + 180)

    def rug(self, S, name, x, y, deg=0, s=1.0): S.put(name, x, y, 0.012, deg, s)


# ==================================================================== the rooms
def bakery(h, S):
    """a small shop in front, and round the corner the long bakehouse with an oven like a hill; its cellar leads to the river"""
    P = [(-5.0, 0), (4.0, 0), (4.0, 5.6), (8.0, 5.6), (8.0, 14.0), (-1.6, 14.0), (-1.6, 7.4), (-5.0, 7.4)]
    h.theme.update(amb=((0.34, 0.24, 0.16), (0.22, 0.13, 0.07), (0.40, 0.22, 0.10)), fog=(0.004, (0.34, 0.20, 0.11)))
    h.shell(S, P, 'tea', 4.6, 'stone', gaps=((0, 1.7, 'window'), (0, 7.6, 'window'), (3, 5.9, 'window')), ceiling='boards', beams=4, dark=0.55, tint=(1.0, 0.93, 0.84))
    h.set(S, 'kr_oven', 3.0, 13.9, 0, box=(4.2, 1.8)); h.fires.append((3.0, 12.75, 0.75, 1.05, 0.75, 5)); pool(h, 3.0, 11.2, 4.4, (1.0, 0.45, 0.16), 0.55); h.lamp((3.0, 11.6, 1.5), (1.0, 0.52, 0.22), 0.05, True)
    h.set(S, 'kr_counter', -1.6, 3.9, 0, box=(3.4, 0.9, 0)); S.put('kr_baskets', -1.7, 3.85, 1.04, 0, 0.95); h.set(S, 'kr_counter', -4.3, 2.9, 90, box=(3.4, 0.9, 0), s=0.8)
    h.set(S, 'kr_bread', -3.2, 7.3, 0, box=(2.8, 0.6)); h.set(S, 'kr_bread', 3.9, 3.4, -90, box=(2.8, 0.6)); S.put('kr_baskets', -4.2, 2.9, 0.84, 90, 0.7)
    h.set(S, 'kr_dough', 4.4, 8.9, 10, box=(2.2, 1.2, 0)); h.set(S, 'kr_sacks', 7.2, 6.9, -90, r=0.8); h.set(S, 'kr_sacks', -0.7, 12.9, 60, r=0.8); h.set(S, 'prop_barrel', 7.4, 9.0, 0, r=0.4); h.set(S, 'kr_bread', 0.1, 13.9, 0, box=(2.4, 0.6), s=0.85)
    h.pendant(S, -1.4, 2.4, 2.7); h.pendant(S, 2.2, 7.0, 2.7); h.pendant(S, 5.0, 8.6, 2.5); S.put('tea_herbs', 0.6, 9.4, 3.7, 90, 0.8); S.put('hall_lantern', 7.75, 9.6, 2.5, -90, 0.8)
    h.way_out(S, 'cellar', 7.9, 11.6, -90); h.shade(S); h.steam += [Vec3(4.0, 13.2, 1.2)]; from .kettleplay import Bakery, GameBake; h.mg = Bakery(Bake(h, (4.4, 7.7), (3.0, 11.6)), GameBake(h, (4.4, 7.9), (3.0, 11.6))); h.touch(4.1, 7.9, 1.2, 'Bake your own game', 'game'); h.touch(5.6, 11.9, 1.2, 'Bake bread with Poppy', 'start', 1.3)


def books(h, S):
    """a deep room of shelves with steps up to a gallery; from there a door leads to the terrace on the top street"""
    P = [(-5.2, 0), (5.2, 0), (5.2, 8.0), (3.4, 11.6), (-3.4, 11.6), (-5.2, 8.0)]
    h.theme.update(amb=((0.27, 0.21, 0.17), (0.17, 0.11, 0.07), (0.32, 0.20, 0.12)), fog=(0.004, (0.24, 0.15, 0.10)))
    h.shell(S, P, 'tea', 6.0, 'lodge', gaps=((0, 1.7, 'window'), (0, 8.7, 'window')), windows='tea', ceiling='lodge', dark=0.6, beams=3, tint=(0.70, 0.88, 0.72))
    for s in (-1, 1):
        for y in (1.9, 4.75, 7.0 if s < 0 else 99):
            if y < 90:
                h.set(S, 'kr_books', s * 5.1, y, -90 * s, box=(2.7, 0.5))
        S.put('kr_books', s * 5.1, 1.9, 3.1, -90 * s, sz=0.85); S.put('kr_books', s * 5.1, 4.75, 3.1, -90 * s, sz=0.85)
    top = 2.6; h.plats.append((-3.6, 8.9, 5.2, 11.6, top, 0.3)); names = 0
    for i in range(3):                                               # the gallery floor, its posts and its rail
        S.put('trade_boards', -2.1 + 2.93 * i, 10.25, top, 0, sx=0.735, sy=0.68); S.put('trade_boards', -2.1 + 2.93 * i, 10.25, top - 0.24, 0, sx=0.735, sy=0.68, roll=180, tint=(0.7,) * 3)
    S.put('tea_purlin', 0.8, 8.98, top - 0.36, 90, sy=0.88); [h.set(S, 'lodge_rolls', x, 11.2, 40 * x, r=0.3) for x in (-2.6,)]; [(S.put('tea_purlin', x, 9.0, 0, 0, sx=0.8, sy=0.02, sz=7.0), h.circles.append((x, 9.0, 0.12))) for x in (-3.3, 0.4)]
    for i in range(10):
        x = 4.25; y = 4.0 + 0.49 * i; z = 0.26 * (i + 1); h.plats.append((3.2, y, 4.55, y + 0.52, z, z)); S.put('tea_purlin', x - 0.4, y + 0.25, z - 0.1, 90, sx=1.9, sy=0.135, sz=0.3)
    [S.put('kr_books', x, 11.5, top, 0, sz=0.98) for x in (-1.9, 0.85)]; h.rects += [(-3.4, 11.0, 2.3, 11.7)]; [S.put('home_lamp', *q, 0, 0.9) for q in ((-3.0, 9.6, top), (-4.3, 8.6, 0))]
    for x in np.arange(-3.4, 2.9, 0.62):
        S.put('tea_purlin', x, 8.95, top, 0, sx=0.22, sy=0.006, sz=2.8)
    S.put('tea_purlin', -0.25, 8.95, top + 0.88, 90, sx=0.4, sy=0.64, sz=0.25)
    h.set(S, 'kr_daybed', -2.4, 10.4, 0, box=(1.9, 0.8, 0)); S.put('kr_cushions', -0.2, 10.2, 0, 30); h.rug(S, 'lodge_rug', 0, 5.6, 0, 1.15); h.set(S, 'home_armchair', 1.3, 6.4, 40, r=0.5); h.set(S, 'home_armchair', -1.2, 7.0, -30, r=0.5); h.set(S, 'tea_table', 0.1, 7.3, 0, r=0.6, s=0.8)
    S.put('kr_pile', 0.2, 7.25, 0.76, 20, 0.9); S.put('kr_pile', -2.0, 6.2, 0, 50); S.put('kr_pile', 2.1, 5.0, 0, 10); h.set(S, 'kr_counter', -2.9, 3.0, 90, box=(3.0, 0.9, 0), s=0.88); S.put('kr_pile', -2.9, 3.7, 0.92, 70, 0.8); h.set(S, 'kr_ladder', -4.55, 4.0, 90, r=0.25, sz=1.1)
    h.pendant(S, 0, 5.8, 3.5, 1.0, 3.6); h.pendant(S, -2.7, 2.8, 3.0, 0.8); h.lamp((-3.0, 9.6, top + 1.5), LAMP, 0.1); lights(h, (-4.9, 8.2, 4.9), (4.9, 8.2, 4.9), 0.7, 26); pool(h, -2.2, 10.2, 2.0, WARM, 0.4)
    h.way_out(S, 'top', 4.1, 10.35, -60, top, 0.78); h.touch(0.1, 6.5, 1.2, 'Read a page', 'page'); h.shade(S); h.mg = Touch(h, page=lambda: read_page(h.g))
    h.touch(-2.0, 9.6, 1.0, 'Look behind the curtain of books', 'find', 1.6); h.mg.acts['find'] = lambda: h.g.ui.toast(('A pressed flower falls out. Somebody wrote on it: "Back in spring."', "A very small door. Behind it, a very small bookshop. The lights are on.", 'Between two atlases sleeps a mouse in a paper hat. Better not.')[h.count('find') % 3], 4.0)


def flowers(h, S):
    """a long house of glass: a winding path between beds, and at the end a flower as big as a cart"""
    n, s = 8, 3.1; L = n * s; P = [(-5.3, 0), (5.3, 0), (5.3, L), (-5.3, L)]; h.pts = P; h.bounds = (-5.3, 0, 5.3, L + 0.2); h.shades = (h.bounds, [])
    h.theme.update(fog=(0.007, (0.66, 0.62, 0.44)), amb=((0.42, 0.44, 0.36), (0.20, 0.20, 0.11), (0.36, 0.36, 0.24)), sun=0.55, sun_col=(1.25, 1.0, 0.68), sun_dir=(-0.5, -0.45, 0.72))
    h.walls += [(-5.5, L / 2, 0.25, L / 2, 0), (5.5, L / 2, 0.25, L / 2, 0), (0, -0.2, 5.6, 0.25, 0), (0, L + 0.2, 5.6, 0.25, 0)]
    for i in range(n):
        S.put('ket_glass', 0, (i + 0.5) * s, 0, 0, lv=0)
    S.put('ket_glassend', 0, 0, 0, 0, lv=0); S.put('ket_glassend', 0, L, 0, 180, lv=0); h.tiles(S, 'stone', 0.0)
    cm = CardMaker('sky'); cm.setFrame(-60, 60, -4, 40)
    for i, (x, y, d) in enumerate(((0, L + 30, 0), (0, -30, 180), (36, L / 2, -90), (-36, L / 2, 90))):          # what you see through the panes: evening haze and dark hedges
        q = h.node.attachNewNode(cm.generate()); q.setPos(x, y, 0); q.setH(d); q.setTexture(_haze()); look.unlit(q); q.setTwoSided(True); q.setColorScale(1.55, 1.55, 1.6, 1)
    for i in range(18):
        a = i / 18 * math.tau; S.put(('hearth_bush', 'hearth_bush_b', 'hearth_young')[i % 3], math.cos(a) * 13, L / 2 + math.sin(a) * 20, -0.2, 70 * i, 1.5 + 0.5 * (i % 2), lv=2)
    R = h.rng
    for i in range(11):                                             # the beds leave a path that swings from side to side
        y = 2.6 + 1.75 * i; w = 1.5 * math.sin(y * 0.42)
        for q in (-1, 1):
            x = q * 3.6 + (w * 0.5 if q * w > 0 else 0) * 0.6
            if i % 3 != 2 or q > 0:
                h.set(S, 'kr_blooms', x, y, 90 * q + R.uniform(-8, 8), box=(2.6, 0.8, 0), sx=0.62, s=1.0)
            else:
                h.set(S, ('home_plant', 'home_plant_c', 'home_plant_b')[i % 3], x, y, 50 * i, r=0.6, s=1.3)
    h.set(S, 'kr_palm', -3.4, 15.6, 30, r=0.35, s=1.45); h.set(S, 'kr_palm', 3.7, 11.0, 200, r=0.35, s=1.2); h.set(S, 'ket_bench', 3.3, 18.8, -90, box=(2.1, 0.7, 0)); [S.put('tea_herbs', x, y, 4.0, 90, 0.9) for x, y in ((-1.6, 5.0), (1.7, 12.5))]
    h.giant = giant_flower(h, S, 0.0, 21.9); h.circles.append((0, 21.9, 0.9)); h.way_out(S, 'back', -4.6, 21.2, 90, 0, 0.7)
    h.set(S, 'prop_barrel', 1.9, 20.6, 0, r=0.4); h.touch(0.9, 20.4, 1.2, 'Water the great flower', 'water', 2.0); h.shade(S, 0.5)
    for y in (5.0, 11.5, 18.0):
        lights(h, (-4.6, y, 4.2), (4.6, y, 4.2), 0.6, 20); h.lamp((0, y, 3.6), (1.0, 0.86, 0.6), 0.05)
    h.steam += [Vec3(-3.9, 8, 0.2), Vec3(3.9, 14, 0.2)]; h.mg = Touch(h, water=h.giant); h.movers.append(h.giant.update)


def knit(h, S):
    """an eight-sided room lined with wool, and in the middle a ball of yarn as tall as you"""
    r = 6.2; c = 5.75; P = [(-2.55, 0), (2.55, 0), (6.1, 3.4), (6.1, 8.3), (2.55, 11.8), (-2.55, 11.8), (-6.1, 8.3), (-6.1, 3.4)]
    h.theme.update(amb=((0.34, 0.25, 0.24), (0.20, 0.13, 0.12), (0.36, 0.22, 0.20)), fog=(0.003, (0.36, 0.22, 0.20)))
    h.shell(S, P, 'tea', 5.2, 'lodge', gaps=((1, 2.45, 'window'), (7, 2.45, 'window')), windows='tea', ceiling='boards', dark=0.7, tint=(1.0, 0.90, 0.88))
    for i, (x, y, d) in enumerate(((6.0, 4.45, -90), (6.0, 7.25, -90), (-6.0, 4.45, 90), (-6.0, 7.25, 90), (-1.42, 11.7, 0), (1.42, 11.7, 0))):
        h.set(S, 'kr_yarns', x, y, d, box=(2.7, 0.5))
    h.set(S, 'kr_loom', 4.0, 9.7, -45, box=(1.7, 0.8, 0)); h.set(S, 'kr_loom', -4.0, 9.7, 45, box=(1.7, 0.8, 0)); h.rug(S, 'home_rug_star', 0, 5.8, 0, 1.35); h.set(S, 'home_armchair', -2.6, 7.9, -140, r=0.5); h.set(S, 'home_sofa', 3.3, 3.2, 140, box=(3.2, 1.0, 0), s=0.8)
    h.set(S, 'kr_counter', 3.4, 6.4, 90, box=(2.4, 0.8, 0), s=0.72); S.put('tea_pots', 3.5, 6.4, 0.78, 90, 0.4); [S.put('kr_cushions', *q, 0, 30 * i) for i, q in enumerate(((-3.4, 5.4), (1.9, 9.6)))]
    for i in range(8):                                              # finished scarves and strings of little lamps run from the walls to the lamp over the ball
        a = math.pi / 8 + i * math.pi / 4; lights(h, (math.cos(a) * 5.6, 5.9 + math.sin(a) * 5.6, 4.3), (0, 5.9, 4.6), 0.7, 12)
    b = h.parts['ball'] = one(h, 'kr_ball', 0, 5.8, 0, 0); h.ball = Ball(h, b, (0, 5.8)); h.movers.append(h.ball.update); h.pendant(S, 0, 5.8, 3.0, 0.9, 4.0, 0.3)
    for x in (-4.6, 4.6):
        S.put('hall_lantern', x, 5.8, 3.2, 0, 0.8); h.lamp((x, 5.8, 3.2), LAMP, 0.08)
    h.touch(0, 5.8, 1.2, 'Push the great ball', 'push', 2.6); h.shade(S); h.mg = Touch(h, push=h.ball.push)


def toys(h, S):
    """a workshop crossed by a railway for a tin train called Gerald"""
    P = [(-4.4, 0), (5.6, 0), (5.6, 7.0), (2.4, 10.2), (-4.4, 10.2)]
    h.theme.update(amb=((0.33, 0.25, 0.17), (0.20, 0.14, 0.08), (0.36, 0.24, 0.12)), fog=(0.003, (0.34, 0.23, 0.13)))
    h.shell(S, P, 'lodge', 4.4, 'boards', gaps=((0, 1.6, 'window'), (0, 7.9, 'window'), (4, 6.8, 'window')), ceiling='boards', dark=0.6, beams=4)
    [h.set(S, 'kr_toys', *q, box=(2.7, 0.55)) for q in ((-4.3, 5.7, 90), (5.5, 2.4, -90), (5.5, 5.3, -90), (-0.2, 10.1, 0))]; h.set(S, 'kr_rocker', -2.9, 8.8, 30, r=0.7); h.set(S, 'trade_bench', 2.7, 7.5, 40, box=(1.2, 3.0, 0), s=0.75); h.set(S, 'kr_toys', -4.3, 1.6, 90, box=(1.6, 0.4), s=0.6)
    S.put('kr_loco', 2.5, 7.7, 0.94, 70, 0.6); S.put('kr_wagon', 2.9, 7.1, 0.94, 20, 0.6); h.pendant(S, 2.6, 7.2, 2.6); h.pendant(S, -1.0, 4.4, 2.8, 0.9, 3.6); S.put('hall_lantern', -4.15, 3.7, 2.7, 90, 0.8)
    h.train = Train(h, S, (-0.2, 5.0), 2.6, 1.9); h.movers.append(h.train.update); S.put('kr_cushions', -0.3, 5.1, 0, 0); S.put('kr_ball', 0.35, 4.6, 0, 0, 0.18)
    lights(h, (-4.2, 0.4, 3.9), (5.2, 6.8, 3.9), 0.7, 26); h.way_out(S, 'yard', 4.0, 8.6, -45); h.touch(-1.0, 2.6, 0.9, 'Blow the whistle for Gerald', 'whistle'); h.touch(-2.7, 7.9, 1.2, 'Rock the horse', 'rock', 1.6); h.shade(S)
    h.mg = Touch(h, whistle=h.train.whistle, rock=lambda: (h.g.sfx('step_hard1', 0.4, 0.7), h.g.ui.toast(('It nods. Then it nods again.', 'There is a pocket under the saddle. In it: one button, one biscuit.', 'Giddy up! You have travelled zero metres.')[h.count('rock') % 3], 3.2)))


def post(h, S):
    """a high, bright counting-house: a counter across the middle and behind it the wall of pigeonholes"""
    P = [(-5.6, 0), (5.6, 0), (5.6, 9.4), (-5.6, 9.4)]
    h.theme.update(amb=((0.33, 0.29, 0.25), (0.19, 0.14, 0.10), (0.30, 0.24, 0.18)), fog=(0.003, (0.38, 0.28, 0.20)))
    h.shell(S, P, 'hall', 5.4, 'boards', gaps=((0, 2.0, 'window'), (0, 9.2, 'window'), (3, 2.6, 'window'), (3, 6.8, 'window')), windows='tea', ceiling='boards', dark=0.7, reach=5.0, beams=3, tint=(1.0, 0.96, 0.86))
    for i, x in enumerate((-3.5, 0, 3.5)):
        h.set(S, 'kr_sort', x, 9.02, 0, box=(3.4, 0.8)); h.pendant(S, x, 7.4, 3.3, 0.7, 2.4, 0.22)
        h.items.append((Point3(x, 8.1, 1.3), ('Put it with the River Walk', 'Put it with the Craft Yards', 'Put it with the Garden Quarter')[i], ('mg', 'sort', i), 1.75)); from .halls_art import plaque, sign; sign(h, plaque(h, ('River Walk', 'Craft Yards', 'Garden Quarter')[i], None, 2.4, 0.42), x, 8.9, 3.05, 0, 2.4, 0.42, False)
    h.set(S, 'kr_counter', -3.4, 4.9, 0, box=(3.6, 0.9, 0), sx=1.05); h.set(S, 'kr_counter', 3.6, 4.9, 0, box=(3.6, 0.9, 0), sx=1.05); h.set(S, 'kr_sacks', -4.7, 6.6, 30, r=0.8); h.set(S, 'kr_sacks', 4.8, 6.4, 200, r=0.8); h.set(S, 'kr_mailbox', 4.8, 1.0, -60, r=0.55); h.set(S, 'ket_bench', 5.0, 3.0, -90, box=(2.1, 0.7, 0))
    h.set(S, 'lodge_drawers', -5.5, 8.0, 90, box=(2.0, 0.6), s=0.75); S.put('lodge_map', 5.5, 5.0, 2.4, -90, 1.2); S.put('kr_pile', -3.8, 4.9, 1.05, 10, 0.7); S.put('tea_planter', -5.0, 1.0, 0, 0, 0.7); h.circles.append((-5.0, 1.0, 0.6)); S.put('hall_lantern', 0, 0.35, 4.0, 180, 0.8)
    h.chute = Letters(h, (-1.6, 1.6), 5.2, 3.4); h.movers.append(h.chute.update); h.touch(-1.7, 4.4, 1.2, 'Sort a sack of letters', 'start', 1.3); h.touch(1.3, 6.2, 1.3, 'Ask Marjoram for a letter', 'letter', 1.9); h.shade(S); from .kettleplay import Post; h.mg = Post(h)


def cats(h, S):
    """a low round room full of cushions, and seven cats who own it"""
    P = [(-4.6, 0), (4.6, 0), (6.0, 2.6), (6.0, 7.0), (3.6, 9.8), (-3.6, 9.8), (-6.0, 7.0), (-6.0, 2.6)]
    h.theme.update(amb=((0.32, 0.23, 0.17), (0.21, 0.13, 0.08), (0.36, 0.22, 0.13)), fog=(0.004, (0.36, 0.22, 0.14)))
    h.shell(S, P, 'home', 3.5, 'lodge', gaps=((0, 1.6, 'window'), (0, 7.6, 'window'), (2, 2.2, 'window'), (6, 2.2, 'window')), ceiling='lodge', dark=0.6, beams=3, reach=3.4, tint=(1.0, 0.86, 0.76))
    h.rug(S, 'home_rug_star', 0, 5.0, 0, 1.1); h.set(S, 'home_hearth', 0, 9.75, 0, box=(3.2, 1.2), s=0.55, sx=1.2); h.fires.append((0, 9.1, 0.24, 0.62, 0.55, 5)); pool(h, 0, 7.4, 3.4, (1.0, 0.45, 0.16), 0.5); h.lamp((0, 8.4, 0.9), (1.0, 0.55, 0.26), 0.09, True)
    h.set(S, 'kr_cattree', -4.7, 7.6, 40, r=0.6); h.set(S, 'kr_cattree', 5.0, 2.7, 200, r=0.6, s=0.85); h.set(S, 'home_sofa', 4.4, 5.6, -90, box=(2.8, 1.0, 0), s=0.85); h.set(S, 'kr_counter', -4.6, 3.2, 90, box=(2.8, 0.8, 0), s=0.82); S.put('tea_pots', -4.7, 3.2, 0.88, 90, 0.42)
    nine = ((-2.0, 3.6), (0.2, 3.2), (2.2, 3.7), (-2.6, 5.6), (2.6, 6.2), (-1.4, 7.0), (1.3, 7.3), (-0.4, 5.1), (1.2, 5.3)); [S.put('kr_cushion', x, y, 0, 40 * i, 1.0) for i, (x, y) in enumerate(nine)]
    h.set(S, 'tea_table', 3.0, 3.0, 0, r=0.5, s=0.7); h.pendant(S, -1.6, 4.4, 2.3, 0.7, 2.8); h.pendant(S, 2.2, 5.0, 2.3, 0.7, 2.8); lights(h, (-5.6, 3.0, 3.1), (5.6, 3.0, 3.1), 0.4, 26)
    h.clowder = Clowder(h, nine[:7]); h.movers.append(h.clowder.update); h.shade(S); h.mg = Touch(h, stroke=h.clowder.stroke)


def music(h, S):
    """a narrow shop that opens into a round stage under a harp of lamps"""
    P = [(-3.4, 0), (3.4, 0), (3.4, 4.4), (5.2, 6.6), (5.2, 9.0), (2.6, 11.6), (-2.6, 11.6), (-5.2, 9.0), (-5.2, 6.6), (-3.4, 4.4)]
    h.theme.update(amb=((0.27, 0.21, 0.24), (0.16, 0.11, 0.12), (0.32, 0.20, 0.24)), fog=(0.004, (0.24, 0.16, 0.18)))
    h.shell(S, P, 'tea', 5.0, 'lodge', ceiling='boards', dark=0.55, tint=(0.80, 0.74, 0.96))
    [h.set(S, 'kr_lutes', s * 3.3, 2.5, -90 * s, box=(3.1, 0.3)) for s in (-1, 1)]; S.put('kr_lutes', -5.1, 7.8, 0.6, 90, 0.75); h.set(S, 'kr_harp', 3.9, 8.6, -120, r=0.6); h.set(S, 'kr_drum', -3.6, 9.4, 0, r=0.7); h.set(S, 'manor_piano', 0.4, 11.0, 0, box=(2.8, 1.0, 0), s=0.8)
    h.set(S, 'kr_counter', -2.5, 4.9, 60, box=(2.2, 0.7, 0), s=0.62); h.rug(S, 'lodge_rug', 0, 7.8, 0, 1.35); S.put('kr_cushions', 4.3, 6.6, 0, 0); S.put('kr_cushions', 2.9, 10.2, 0, 40)
    S.put('kr_bellframe', 0, 9.2, 0, 0, 1.25); h.circles += [(-1.6, 9.2, 0.25), (1.6, 9.2, 0.25)]; h.bells = []
    for i in range(5):
        x = -1.24 + 0.62 * i; b = one(h, 'kr_bell', x, 9.2, 2.12, 0, 1.45 - 0.13 * i, ((1.0, .86, .6), (1.0, .72, .5), (.8, 1.0, .72), (.7, .86, 1.0), (.92, .74, 1.0))[i]); h.bells.append(b)
    h.touch(-2.3, 8.0, 1.2, 'Listen to the five bells, and answer', 'start', 1.6); [h.items.append((Point3(-1.24 + 0.62 * i, 8.75, 1.6), f'Ring the {("first", "second", "third", "fourth", "fifth")[i]} bell', ('mg', 'bell', i), 1.5)) for i in range(5)]
    for i in range(7):                                              # strings of light from the crown of the room, like a harp
        lights(h, (-4.6 + 1.53 * i, 11.0 if 0 < i < 6 else 9.0, 3.0), (0, 6.2, 4.8), 0.05, 14)
    h.pendant(S, 0, 2.6, 3.0, 0.8, 2.6); h.pendant(S, 0, 7.4, 3.2, 0.9, 3.6); h.lamp((0, 9.4, 3.2), (1.0, 0.72, 0.62), 0.07); h.shade(S); h.mg = Bells(h)


def pottery(h, S):
    """an open shed under a sloping roof of beams: wheels in the light of the big window, a kiln in the corner"""
    P = [(-6.0, 0), (5.0, 0), (6.4, 4.0), (6.4, 10.4), (-6.0, 10.4)]
    h.theme.update(amb=((0.36, 0.28, 0.21), (0.21, 0.14, 0.09), (0.34, 0.24, 0.16)), fog=(0.004, (0.42, 0.29, 0.19)))
    h.shell(S, P, 'home', 4.7, 'stone', gaps=((0, 1.9, 'window'), (4, 2.6, 'window'), (4, 5.4, 'window'), (4, 8.2, 'window')), ceiling='boards', dark=0.55, beams=5, reach=4.6, sun=(0.11, 0.075, 0.04))
    h.set(S, 'kr_kiln', 4.7, 8.7, -35, r=1.1); h.fires.append((4.05, 7.75, 0.42, 0.42, 0.4, 5)); pool(h, 3.4, 6.8, 3.0, (1.0, 0.42, 0.14), 0.5); h.lamp((3.6, 7.0, 1.2), (1.0, 0.5, 0.22), 0.09, True)
    [h.set(S, 'kr_pots', *q, box=(2.9, 0.55)) for q in ((-3.9, 10.3, 0), (-0.9, 10.3, 0), (6.3, 5.4, -90))]; h.set(S, 'kr_wheel', -2.6, 6.2, 0, r=0.55); h.set(S, 'kr_wheel', -4.4, 7.6, 40, r=0.55); h.set(S, 'kr_dough', 2.0, 4.9, 60, box=(2.2, 1.2, 0), s=0.9); S.put('kr_clay2', 1.8, 4.6, 1.0, 0, 0.9); S.put('kr_clay1', 2.2, 5.4, 1.0, 0, 0.9)
    h.set(S, 'prop_barrel', -5.4, 1.3, 0, r=0.4); h.set(S, 'prop_crate', -5.3, 9.6, 20, r=0.5); S.put('kr_clay0', -5.3, 9.6, 0.64, 0, 1.4); h.set(S, 'tea_table', 3.6, 2.3, 0, r=0.6); S.put('kr_clay2', 3.6, 2.3, 0.95)
    hd = one(h, 'kr_wheelhead', -2.6, 6.2, 0.74); h.spin.append((hd, 260, 0, 0)); h.parts['head'] = hd; h2 = one(h, 'kr_wheelhead', -4.4, 7.6, 0.74); h.spin.append((h2, 90, 0, 0)); h.pendant(S, -2.6, 6.0, 2.9); h.pendant(S, 1.9, 4.8, 2.9); h.shade(S)
    h.touch(-2.6, 5.3, 1.1, 'Try the wheel', 'start'); h.mg = Throw(h, (-2.6, 6.2, 0.8))


def jam(h, S):
    """a kitchen that is mostly one pot; copper light, shelves of jars that glow like windows"""
    P = [(-4.6, 0), (4.0, 0), (4.0, 6.0), (1.8, 8.8), (-4.6, 8.8)]
    h.theme.update(amb=((0.32, 0.22, 0.20), (0.21, 0.11, 0.10), (0.38, 0.18, 0.18)), fog=(0.004, (0.36, 0.18, 0.16)))
    h.shell(S, P, 'tea', 3.9, 'stone', gaps=((0, 1.4, 'window'), (0, 7.2, 'window'), (4, 6.4, 'window')), ceiling='boards', dark=0.6, beams=3, tint=(1.0, 0.80, 0.78))
    h.set(S, 'kr_cauldron', -1.8, 7.5, 0, box=(2.0, 1.4, 0)); h.fires.append((-1.8, 6.95, 0.2, 0.5, 0.42, 5)); pool(h, -1.8, 6.0, 3.0, (1.0, 0.4, 0.2), 0.55); h.lamp((-1.8, 6.2, 1.2), (1.0, 0.5, 0.3), 0.09, True); h.steam += [Vec3(-1.9, 7.4, 1.7), Vec3(-1.7, 7.6, 1.7)]
    [h.set(S, 'kr_jam', *q, box=(2.8, 0.5)) for q in ((3.9, 2.0, -90), (3.9, 4.7, -90), (-4.5, 6.2, 90))]; h.set(S, 'kr_dough', 1.4, 3.6, 90, box=(2.2, 1.2, 0), s=0.85); S.put('kr_berries', 1.4, 3.6, 0.92, 90, 0.75); S.put('kr_berries', -3.6, 3.0, 0, 20); S.put('kr_berries', 0.8, 8.2, 0, 0); h.circles += [(-3.6, 3.0, 0.7), (0.8, 8.2, 0.7)]
    h.set(S, 'prop_barrel', 2.2, 7.5, 0, r=0.4); S.put('tea_herbs', 0.0, 5.4, 3.3, 90, 0.8); h.pendant(S, 1.4, 3.6, 2.5); h.pendant(S, -2.6, 2.4, 2.6); S.put('hall_lantern', 2.9, 7.2, 2.4, -50, 0.8); h.shade(S)
    words = ('Plum. Definitely plum. And something that remembers summer.', 'Bramble, with a little lightning in it.', 'Rose hip! It tastes like a letter from somebody.', 'Quince. Your ears are warm now.', 'Nobody knows what this one is. It is the best one.')
    h.touch(-1.8, 6.1, 1.2, 'Stir the great pot', 'stir'); h.touch(1.4, 2.7, 1.1, 'Taste a spoonful', 'taste', 1.5); h.touch(-3.6, 6.2, 1.4, 'Read the labels', 'labels', 1.5)
    labels = 'Plum, for Mondays\nBramble, behind the beehives\nHoney and pear, do not tell Ambrose\nSurprise\nSurprise\nSurprise\nRose, only one jar, ask first'
    h.mg = Touch(h, stir=lambda: stir(h), taste=lambda: (h.g.sfx('pickup', 0.35), h.g.ui.toast(words[h.count('taste') % len(words)], 3.6)), labels=lambda: h.g._panel('The top shelf', 'In Damson\'s handwriting', body=labels, buttons=[('Put them back', h.g.ui.close)], kind='home'))


def cinema(h, S):
    """a little picture house: seats on broad steps, a red curtain, and a beam of light that shows the games of the galaxy"""
    P = [(-5.6, 0), (5.6, 0), (5.6, 15.0), (-5.6, 15.0)]; step = lambda y: 0.0
    h.theme.update(amb=((0.17, 0.13, 0.16), (0.10, 0.06, 0.07), (0.24, 0.13, 0.15)), fog=(0.005, (0.10, 0.06, 0.08)))
    h.shell(S, P, 'clock', 6.2, 'boards', ceiling='boards', dark=0.6, tint=(0.72, 0.60, 0.74), beams=5)
    S.put('trade_carpet', 0, 7.0, 0.0, 0, 0.92); S.put('kr_stage', 0, 14.95, 0, 0, sx=1.28, sz=1.05); h.rects.append((-5.4, 13.6, 5.4, 15))
    for i, y in enumerate((4.6, 6.7, 8.8)):
        for s in (-1, 1):
            h.set(S, 'kr_seats', s * 3.0, y, 180, box=(2.5, 0.7, 0))
    h.set(S, 'kr_projector', 4.6, 1.6, 180, r=0.5); h.set(S, 'manor_piano', -4.5, 12.0, 90, box=(2.6, 1.0, 0), s=0.72); h.set(S, 'kr_counter', -4.4, 1.7, 90, box=(2.2, 0.7, 0), s=0.65); S.put('kr_baskets', -4.4, 1.7, 0.68, 90, 0.6)
    for s in (-1, 1):
        for y in (3.4, 6.7, 10.2):
            S.put('hall_sconce', s * 5.5, y, 2.4, -90 * s, 1.2); h.lamp((s * 5.0, y, 2.6), (1.0, 0.62, 0.42), 0.16); pool(h, s * 4.7, y, 1.8, WARM, 0.18)
    h.screen = Pictures(h, (4.6, 1.9, 1.95), 14.05, 6.6, 3.0, 1.25); h.movers.append(h.screen.update); h.lamp((0, 11.5, 2.8), (0.80, 0.80, 1.0), 0.06)
    h.touch(-3.0, 7.7, 1.0, 'Sit down and watch', 'sit', 2.0); h.touch(3.0, 7.7, 1.0, 'Sit down and watch', 'sit', 2.0); h.touch(4.2, 2.7, 1.3, 'Change the reel', 'reel', 1.4); h.shade(S); h.mg = Touch(h, sit=h.screen.sit, reel=h.screen.next)


ROOMS = dict(bakery=bakery, books=books, flowers=flowers, knit=knit, toys=toys, post=post, cats=cats, music=music, pottery=pottery, jam=jam, cinema=cinema)
NEEDED = ('kr_oven', 'kr_counter', 'kr_seats', 'kr_stage', 'kr_sort', 'kr_petal', 'home_wall', 'home_floor', 'manor_wall', 'lodge_wall', 'tea_wall', 'tea_floor_b', 'trade_boards', 'hall_exit')


def ready(plan=None):
    """are the models here? Without them the doors of the places stay shut"""
    m = getattr(plan, 'ROOMS', None); extra = sys.modules[f'{__package__}.{m}'].NEEDED if m else (); return assets3d.on() and all(assets3d.load(n) is not None for n in (*NEEDED, *extra))


_HAZE = None


def _haze():
    """evening light over hedges, for what lies outside the glass house"""
    global _HAZE
    if _HAZE is None:
        from panda3d.core import SamplerState, Texture
        n = 128; v = np.linspace(0, 1, n)[:, None]; u = np.linspace(0, 1, n)[None]; hill = 0.13 + 0.03 * np.sin(u * 19) + 0.02 * np.sin(u * 47 + 1); k = np.clip((v - hill) / 0.03, 0, 1)[..., None]; sky = (1 - v[..., None]) * np.array((0.98, 0.80, 0.52)) + v[..., None] * np.array((0.62, 0.66, 0.66)); img = sky * k + np.array((0.24, 0.28, 0.15)) * (1 - k)
        t = Texture('haze'); t.setup2dTexture(n, n, Texture.T_unsigned_byte, Texture.F_rgb); t.setRamImage((np.clip(img, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy().tobytes()); t.setMinfilter(SamplerState.FT_linear); t.setWrapU(SamplerState.WM_mirror); t.setWrapV(SamplerState.WM_clamp); _HAZE = t
    return _HAZE


def count(h, key):
    """how often this has been done in this room, before now"""
    c = h.__dict__.setdefault('_counts', {}); c[key] = c.get(key, -1) + 1; return c[key]


Place.count = count


# ==================================================================== single things that move
class Touch(MiniGame):
    """things that answer when you touch them, without points or an end"""
    def __init__(self, h, **acts): super().__init__(h); self.acts = acts

    def action(self, args):
        if args[0] in self.acts:
            self.acts[args[0]](*args[1:])


PAGES = ('"...and when the lamp had been lit, the dark was rather offended, and moved next door."', '"The ship had no captain, so they took turns being wrong."', '"Chapter One. Nothing happened, but it happened beautifully."', '"She put the mountain back where she had found it, and wiped her hands."',
         '"Never trust a map that is proud of itself."', '"There were nine doors. The tenth was more of a suggestion."', '"The moon was late again and blamed the traffic."')


def read_page(g): g._panel('A page from the middle', 'Page and Pillow', body=random.choice(PAGES), buttons=[('Close the book', g.ui.close)], kind='home')


def stir(h):
    c = h.count('stir'); h.g.sfx('whoosh', 0.3, 0.6)
    for _ in range(14):
        h.g.particles.spark(h.root, Vec3(-1.8 + random.uniform(-.3, .3), 7.5 + random.uniform(-.2, .2), 1.6), Vec3(random.gauss(0, .2), random.gauss(0, .2), random.uniform(0.4, 1.1)), (0.95, 0.35, 0.45), 1.6, 0.12, -0.6, 0.2)
    h.g.ui.toast(('Left for plum, right for berry. It smells of both.', 'Slowly... slower... Damson nods.', 'It hums. It is nearly ready.', 'Perfect. You may lick the spoon.')[c % 4], 2.8)
    if c == 3:
        h.reward('jam-stir', 20, 'Stirred the great pot at Bramble Kitchen')


class giant_flower:
    """opens when it is watered, and closes again after a while"""
    def __init__(self, h, S, x, y):
        self.h, self.x, self.y = h, x, y; self.open = self.want = 0.0; self.t = 0.0; self.left = 0.0; self.top = top = h.node.attachNewNode('great-flower'); top.setPos(x, y, 0); one_ = lambda nm, p: assets3d.load(nm).copyTo(p)
        S.put('kr_stalk', x, y, 0, 0, 1.0); head = self.head = top.attachNewNode('head'); head.setPos(0, 0, 2.28); head.setP(24); self.petals = []; hr = one_('kr_heart', head); hr.setScale(1.15); self._thin(hr)
        for ring_, (n, s, tilt) in enumerate(((9, 1.15, 0), (7, 0.92, 14))):
            for i in range(n):
                q = head.attachNewNode('q'); q.setH(360 / n * i + 20 * ring_); p = q.attachNewNode('p'); p.setPos(0, -0.22 + 0.06 * ring_, 0.0); m = one_('kr_petal', p); m.setScale(s); self._thin(m); m.setColorScale(*((1.0, 0.72, 0.70) if ring_ else (1.0, 0.62, 0.62)), 1); self.petals.append((p, tilt, i))
        self._pose()

    @staticmethod
    def _thin(n):
        for k in (1, 2):
            [c.removeNode() for c in n.findAllMatches(f'**/lod{k}')]

    def _pose(self):
        for p, tilt, i in self.petals:
            p.setP(-(4 + (88 - tilt * 2.4) * self.open + 2 * math.sin(self.t * 1.3 + i)))

    def __call__(self):
        g = self.h.g; g.sfx('splash', 0.35, 1.3); self.want = 1.0; self.left = 24.0; g.particles.burst(self.h.root, Point3(self.x, self.y - 0.8, 1.4), (0.6, 0.85, 1.0), 30, 2.0, 0.8, 0.09, -3)
        g.ui.toast('It takes a long breath... and opens.' if self.open < 0.5 else 'It is wide awake. It seems to like you.', 3.4); self.h.reward('great-flower', 25, 'Woke the great flower of the Glass Garden')

    def update(self, dt, p):
        self.t += dt; self.left -= dt
        if self.left < 0:
            self.want = 0.06
        if abs(self.want - self.open) > 0.002 or self.open > 0.03:
            self.open += (self.want - self.open) * min(1.0, dt * 0.8); self._pose()
        if self.open > 0.6 and random.random() < dt * 9:
            self.h.g.particles.spark(self.h.root, Vec3(self.x + random.uniform(-.6, .6), self.y - 0.5 + random.uniform(-.5, .5), 2.6), Vec3(random.gauss(0, .25), random.gauss(-.1, .2), random.uniform(.1, .4)), (1.0, 0.85, 0.45), 4.0, 0.07, 0, 0.1)


class Ball:
    """a ball of yarn taller than you: rolls away when you push it and comes back"""
    def __init__(self, h, node, home):
        self.h, self.n, self.home = h, node, home; self.x, self.y = home; self.v = [0.0, 0.0]; inner = node.getChild(0); piv = node.attachNewNode('piv'); piv.setZ(1.0); inner.reparentTo(piv); inner.setZ(-1.0); self.piv = piv; self.solid = [self.x, self.y, 1.0]; h.circles.append(self.solid)

    def push(self):
        p = self.h.player(); dx, dy = self.x - p.x, self.y - p.y; d = max(0.3, math.hypot(dx, dy)); self.v = [dx / d * 2.6, dy / d * 2.6]; self.h.g.sfx('land', 0.4, 0.6)
        if self.h.count('push') == 0:
            self.h.g.ui.toast('It rolls! Woolsey does not even look up.', 2.6)

    def update(self, dt, p):
        if abs(self.v[0]) + abs(self.v[1]) < 0.01 and math.hypot(self.x - self.home[0], self.y - self.home[1]) < 0.02:
            return
        self.v = [(v + (c - x) * 1.1 * dt) * (1 - 0.9 * dt) for v, x, c in zip(self.v, (self.x, self.y), self.home)]; dx, dy = self.v[0] * dt, self.v[1] * dt; x, y = self.x + dx, self.y + dy; off = math.hypot(x - self.home[0], y - self.home[1])
        if off > 1.25 or math.hypot(x - p.x, y - p.y) < 1.45:
            self.v = [-0.5 * v for v in self.v]; return
        self.x, self.y = x, y; self.n.setPos(x, y, 0); q = self.piv.getQuat(self.h.root)
        from panda3d.core import LRotationf
        s = math.hypot(dx, dy)
        if s > 1e-6:
            self.piv.setQuat(self.h.root, q * LRotationf(Vec3(-dy / s, dx / s, 0), math.degrees(s)))
        self.solid[0], self.solid[1] = x, y


class Train:
    """a tin train on an oval of rails"""
    def __init__(self, h, S, c, a, b):
        self.h, self.c, self.a, self.b = h, c, a, b; self.u = 0.0; self.speed = 0.55; self.fast = 0.0; self.puff = 0.0; N = 400; t = np.linspace(0, math.tau, N, endpoint=False); X, Y = c[0] + a * np.cos(t), c[1] + b * np.sin(t); d = np.hypot(np.diff(np.append(X, X[0])), np.diff(np.append(Y, Y[0]))); self.X, self.Y, self.s = X, Y, np.concatenate([[0], np.cumsum(d)]); n = int(self.s[-1] / 0.46)
        for i in range(n):
            x, y, deg = self.at(self.s[-1] * i / n); S.put('kr_rail', x, y, 0.0, deg + 90, sy=0.47, sx=1.0)
        self.cars = [one(h, nm, 0, 0, 0.03, 0, 1.0, tint) for nm, tint in (('kr_loco', None), ('kr_wagon', None), ('kr_wagon', (1.0, .8, .7)), ('kr_wagon', (.8, .95, 1.0)))]

    def at(self, s):
        s %= self.s[-1]; i = min(len(self.X) - 1, int(np.searchsorted(self.s, s, 'right')) - 1); j = (i + 1) % len(self.X); f = (s - self.s[i]) / max(1e-6, self.s[i + 1] - self.s[i]); dx, dy = self.X[j] - self.X[i], self.Y[j] - self.Y[i]; return float(self.X[i] + dx * f), float(self.Y[i] + dy * f), math.degrees(math.atan2(dy, dx))

    def whistle(self):
        self.fast = 7.0; self.h.g.sfx('tramwhistle', 0.3, 1.7); self.h.g.ui.toast(('Gerald is in a hurry now.', 'Toot! Gerald has places to be. All of them are here.', 'Gerald. GERALD.')[self.h.count('whistle') % 3], 2.6)

    def update(self, dt, p):
        self.fast = max(0.0, self.fast - dt); x, y, _ = self.at(self.u + 0.5); want = 0.0 if math.hypot(p.x - x, p.y - y) < 0.55 else 1.7 if self.fast > 0 else 0.55; self.speed += (want - self.speed) * min(1.0, dt * 3); self.u += self.speed * dt
        for i, c in enumerate(self.cars):
            x, y, deg = self.at(self.u - (0.62 * i + (0.06 if i else 0))); c.setPos(x, y, 0.045); c.setH(deg)
        if random.random() < dt * 5 * self.speed:
            x, y, _ = self.at(self.u + 0.15); self.h.g.particles.spark(self.h.root, Vec3(x, y, 0.6), Vec3(random.gauss(0, .05), random.gauss(0, .05), 0.4), (0.95, 0.93, 0.9), 1.3, 0.09, 0, 0.3, 0.12)


class Letters:
    """letters on a line that runs under the ceiling from the door to the sorting wall: the post is always moving"""
    def __init__(self, h, xs, y1, z):
        self.h, self.t = h, 0.0; self.y0, self.y1, self.z = 0.9, 8.4, z; cm = CardMaker('letter'); cm.setFrame(-0.17, 0.17, -0.11, 0.11); self.q = []
        for i in range(12):
            n = h.node.attachNewNode(cm.generate()); n.setTwoSided(True); n.setColor(*((0.93, 0.87, 0.74, 1), (0.86, 0.76, 0.60, 1), (0.95, 0.92, 0.84, 1))[i % 3]); self.q.append((n, xs[i % 2], i / 12))
        for x in xs:
            lights(h, (x, 0.5, z + 0.2), (x, 8.7, z + 0.2), 0.02, 0)

    def update(self, dt, p):
        self.t += dt * 0.05
        for n, x, o in self.q:
            u = (self.t + o) % 1; u = u if x > 0 else 1 - u; n.setPos(x, self.y0 + (self.y1 - self.y0) * u, self.z + 0.05); n.setHpr(90 + 14 * math.sin(self.t * 60 + o * 30), 0, 4 * math.sin(self.t * 47 + o * 9))


class Clowder:
    """seven cats: they sleep on cushions, wander to the next one, and come when you sit still"""
    def __init__(self, h, spots):
        self.h, self.t = h, 0.0; self.cats = []; R = random.Random(5); names = ('Biscuit', 'Admiral', 'Soot', 'Pudding', 'Left', 'Right', 'Mrs. Gray'); cols = ((.80, .56, .34), (.30, .28, .28), (.16, .15, .17), (.92, .86, .76), (.62, .46, .34), (.62, .46, .34), (.55, .56, .60))
        for i, (x, y) in enumerate(spots):
            f = folk.figure(h.node, 'cat', (cols[i], cols[i]), i * 31, None, f'cat{i}')
            if f is None:
                continue
            item = Point3(x, y, 0.5); c = dict(f=f, name=names[i], x=x, y=y, to=None, wait=R.uniform(6, 40), item=item, i=i, up=0.22, pet=0.0); f.node.setPos(x, y, 0.22); f.node.setH(R.uniform(0, 360)); f.play('sit'); h.items.append((item, f'Stroke {names[i]}', ('mg', 'stroke', i), 1.4)); self.cats.append(c)
        self.spots = list(spots) + [(1.3, 7.3), (-0.4, 5.1)]

    def stroke(self, i):
        c = next(q for q in self.cats if q['i'] == i); c['pet'] = 4.0; c['to'] = None; g = self.h.g; g.sfx('purr', 0.6); g.particles.burst(self.h.root, Point3(c['x'], c['y'], 0.8), (1.0, 0.55, 0.62), 14, 1.2, 1.1, 0.12, 0.6)
        seen = g.save.d.setdefault('clowder', [])
        if i not in seen:
            seen.append(i); g.save.write(); g.ui.toast(f'{c["name"]} purrs. {len(seen)} of {len(self.cats)} cats at Nine Cushions.', 2.6)
            if len(seen) == len(self.cats):
                self.h.reward('clowder', 40, 'Every cat at Nine Cushions has purred')
        else:
            g.ui.toast(f'{c["name"]} remembers you.', 1.8)

    def update(self, dt, p):
        self.t += dt
        for c in self.cats:
            f, n = c['f'], c['f'].node; c['pet'] = max(0.0, c['pet'] - dt)
            if c['to'] is None:
                c['wait'] -= dt
                if c['wait'] < 0 and c['pet'] <= 0:
                    free = [s for s in self.spots if all(math.hypot(s[0] - q['x'], s[1] - q['y']) > 0.6 and s != q['to'] for q in self.cats)]; c['wait'] = random.uniform(14, 45)
                    if free:
                        c['to'] = random.choice(free)
                f.play('sit')
            else:
                dx, dy = c['to'][0] - c['x'], c['to'][1] - c['y']; d = math.hypot(dx, dy)
                if d < 0.05:
                    c['to'] = None
                else:
                    s = min(d, 0.7 * dt); c['x'] += dx / d * s; c['y'] += dy / d * s; n.setH(math.degrees(math.atan2(dx, -dy))); f.walk(0.7)
                k = min(1.0, d / 0.5); c['up'] += ((0.02 if k >= 1 else 0.22) - c['up']) * min(1.0, dt * 5)
            n.setPos(c['x'], c['y'], c['up']); c['item'].set(c['x'], c['y'], 0.5); f.look_at(p.x, p.y, p.z + 0.4, dt, 5.0)


class Pictures:
    """the screen of the cinema. Sit down and a trailer begins; when it ends you are asked whether you want the game on your wishlist, and then the next one starts,
    for as long as you like to stay. While nobody sits, the picture house shows its programme to the empty seats"""
    def __init__(self, h, lens, y, w, hgt, z0):
        from .reel import Reel
        self.h, self.g, self.t, self.seat, self.wait, self.seen, self.liked = h, h.g, 0.0, None, 2.0, 0, 0; b = h.node.attachNewNode('screen'); b.setPos(0, y, z0 + hgt / 2); self.reel = Reel(h.g, b, w, hgt, hold=True)
        cm = CardMaker('linen'); cm.setFrame(-w / 2, w / 2, -hgt / 2, hgt / 2); c = b.attachNewNode(cm.generate()); c.setY(0.02); c.setColor(0.30, 0.28, 0.27, 1); look.unlit(c); self.shown = []
        L = np.array(lens); C = [np.array(q, float) for q in ((-w / 2, y, z0), (w / 2, y, z0), (w / 2, y, z0 + hgt), (-w / 2, y, z0 + hgt))]
        for q in range(4):                                          # the beam: four thin sheets that fade toward the screen
            V = np.array([L, C[q], C[(q + 1) % 4]]); h.shafts.append((V, np.array([(0, 1, 2)]), np.array([(0.07, 0.065, 0.06), (0.006, 0.006, 0.006), (0.006, 0.006, 0.006)])))

    def _start(self):
        from . import finds
        gid = finds.match(self.g.save, skip=self.shown); self.shown = (self.shown + [gid])[-12:]; self.reel.play(gid)

    def next(self):
        self.g.sfx('shutter', 0.4, 0.7); self.g.chat.close(); self._start()

    def sit(self):
        g = self.g; s = -1 if self.h.player().x < 0 else 1; from .game import EYE
        from .halls import HALL_POS
        self.seat = Vec3(s * 3.0, 7.75, 0); g.body.setPos(HALL_POS + Vec3(s * 3.0, 7.75, EYE - 0.25)); g.body.setH(s * 24); g.vel = Vec3(0); g.pitch = 5; g.head.setP(5); self.seen = self.liked = 0; self.wait = 0.0; g.sfx('shutter', 0.4, 0.7); g.ui.toast('The lights go down. Walk away whenever you like.', 3.0); self._start()

    def ask(self, gid):
        from . import finds
        m = finds.GAME[gid]; self.seen += 1; finds.heard(self.g, gid)
        if self.seen == 1:
            self.h.reward('cinema', 20, 'Saw a picture at The Little Moon')

        def yes(): finds.wish(self.g, gid); self.liked += 1; self.wait = 1.2

        def no(): finds.no(self.g, gid); self.wait = 0.4
        self.wait = None; self.g.chat.say('The Little Moon', f"That was {m['title']}. Would you like it on your wishlist?", [('Yes, add it', yes), ('No, next trailer', no), ('Open its page', lambda: (self.g.game_panel(gid), setattr(self, 'wait', 0.6))), ('That is enough', self.up)], gid=gid)

    def up(self):
        """the end of the evening"""
        if self.seat is not None:
            self.seat = None; self.g.chat.close(); self.wait = 9.0; self.g.ui.toast(f"{self.seen} trailer{'s' if self.seen != 1 else ''}, {self.liked} on your wishlist. Good night from The Little Moon." if self.seen else 'The seats stay warm for you.', 3.6)

    def update(self, dt, p):
        gid = self.reel.gid
        if self.g.ui.open:
            if self.reel.film is not None:                           # the page of a game lies over the screen: its film is quiet
                self.reel.film.volume(0.0)
            return
        if self.seat is not None and math.hypot(p.x - self.seat.x, p.y - self.seat.y) > 1.3:
            self.up()
        if self.reel.film is not None:
            v = self.g.save.get('sfx_vol'); self.reel.film.volume((1.0 if v is None else v) * (1.0 if self.seat is not None else 0.35))
        if self.reel.playing:
            if not self.reel.update(dt):
                self.ask(gid) if self.seat is not None else setattr(self, 'wait', 5.0)
        elif self.wait is not None:
            self.wait -= dt
            if self.wait <= 0:
                self._start()
        elif self.seat is not None and not self.g.chat.open:          # the question went away without an answer
            self.wait = 1.0

    def close(self): self.reel.stop(); self.seat = None


# ==================================================================== small games with a beginning and an end
class Meter(MiniGame):
    """a needle and a green part; E stops it"""
    v = zone = 0.0
    captures_use = True

    def gauge(self, zone, wide):
        h = self.h; h.meter.show(); h.meter_ok['frameSize'] = ((zone - wide * 1.9) - 0.5, (zone + wide * 1.9) - 0.5, -0.03, 0.03); h.meter_zone['frameSize'] = (zone - wide - 0.5, zone + wide - 0.5, -0.03, 0.03); self.zone, self.wide = zone, wide

    def point(self, v): self.v = v; self.h.needle.setX(max(-0.5, min(0.5, v - 0.5)))

    def grade(self):
        d = abs(self.v - self.zone); return 2 if d <= self.wide else 1 if d <= self.wide * 1.9 else 0

    def stop(self, quiet=False):
        if self.active and self.h.hud is not None:
            self.h.meter.hide()
        super().stop(quiet)


class Bake(Meter):
    """three loaves, each in a hotter oven than the last: take them out when they are golden"""
    def __init__(self, h, table, oven):
        super().__init__(h); self.oven = oven; self.loaf = one(h, 'kr_clay0', oven[0], oven[1] + 0.9, 0.98, 0, 1.9); self.loaf.hide(); self.wait = 0.0

    def start(self):
        if self.active:
            return
        super().start(); self.n = 0; self.good = 0; self.h.g.ui.toast('Three loaves. Press E when the crust is golden.', 3.2); self._load()

    def _load(self): self.t = 0.0; self.wait = 0.0; self.gauge(random.uniform(0.62, 0.80), 0.055 - 0.009 * self.n); self.loaf.show(); self.h.g.sfx('whoosh', 0.3, 0.8); self.h.show_hud(f'LOAF {self.n + 1} OF 3', 'E: take it out')

    def click(self):
        if not self.active or self.wait > 0:
            return
        s = self.grade(); self.good += s; g = self.h.g; g.sfx('chime3' if s == 2 else 'pickup' if s else 'fail', 0.45); g.ui.toast('Golden! Knock on it: it sounds perfect.' if s == 2 else 'Good bread. A little shy of golden.' if s else ('Still pale. The ducks will love it.' if self.v < self.zone else 'Rather brown. We call that rustic.'), 2.2); self.n += 1; self.wait = 1.6; self.loaf.hide()
        g.particles.burst(self.h.root, Point3(self.oven[0], self.oven[1] + 0.6, 1.3), (1.0, 0.75, 0.4), 16, 1.6, 0.7, 0.1, -1)

    def update(self, dt, p):
        super().update(dt, p)
        if not self.active:
            return
        if math.hypot(p.x - self.oven[0], p.y - self.oven[1]) > 7.0:
            self.stop(); self.loaf.hide(); self.h.g.ui.toast('Poppy looks after the oven for you.', 2.0); return
        if self.wait > 0:
            self.wait -= dt
            if self.wait <= 0:
                self._load() if self.n < 3 else self._done()
            return
        self.t += dt; v = self.t * (0.17 + 0.05 * self.n); self.point(v); k = min(1.0, v); self.loaf.setScale(1 + 0.25 * k, 1 + 0.25 * k, 1 + 0.5 * k); self.loaf.setColorScale(1.15 - 0.55 * k, 1.05 - 0.72 * k, 0.9 - 0.75 * k, 1)
        if v >= 1.0:
            self.click()

    def _done(self):
        self.stop(); n = self.good; b, best = self.h.best('bake', n, False); self.h.g.sfx('win', 0.4); self.h.g.ui.toast(f'Three loaves, {n} of 6 marks. Best: {best}.  ' + ('Poppy hangs up an apron with your name.' if n >= 5 else 'Rusk has already eaten one.'), 5.0)
        if n >= 4:
            self.h.reward('bake', 35, 'Baked with Poppy at The Golden Crust')


class Throw(Meter):
    """a lump of clay becomes a vase: press E when the needle swings through the green, three times; a miss and the clay sinks a little"""
    def __init__(self, h, at):
        super().__init__(h); self.at = at; self.stages = [one(h, f'kr_clay{i}', *at, 0, 1.25) for i in range(3)]; self.k = 0; self.wob = 0.0; self._pose(0)
        [h.spin.append((s, 260, 0, 0)) for s in self.stages]

    def _pose(self, k): self.k = k; [s.show() if i == k else s.hide() for i, s in enumerate(self.stages)]

    def start(self):
        if self.active:
            return
        super().start(); self.t = random.uniform(0, 3); self.hits = self.miss = 0; self._pose(0); self._next(); self.h.g.ui.toast('Hands wet, elbows in. Press E in the green to pull the clay up.', 3.4)

    def _next(self): self.gauge(random.uniform(0.3, 0.7), 0.085 - 0.012 * self.hits); self.h.show_hud(('CENTRE IT', 'OPEN IT', 'PULL IT UP', 'SHAPE THE NECK')[min(3, self.hits)], 'E when the needle is in the green')

    def click(self):
        if not self.active:
            return
        g = self.h.g
        if self.grade():
            self.hits += 1; g.sfx(f'chime{min(5, self.hits)}', 0.4); self._pose(min(2, self.hits * 2 // 3)); self.wob = 0.25
            if self.hits >= 4:
                self.stop(); b, best = self.h.best('throw', self.miss); g.ui.toast('A vase! ' + ('Not one wobble. Bramley is quiet for a moment.' if self.miss == 0 else f'It leans a little. Dab says that is style. ({self.miss} wobble{"s" if self.miss > 1 else ""})'), 4.6); g.sfx('win', 0.4); self.h.reward('throw', 35, 'Threw a vase at The Warm Wheel')
                return
        else:
            self.miss += 1; self.wob = 1.0; g.sfx('land', 0.4, 0.7); self.hits = max(0, self.hits - 1); self._pose(min(2, self.hits * 2 // 3)); g.ui.toast('Wobble! Slowly...', 1.4)
        self._next()

    def update(self, dt, p):
        super().update(dt, p); self.wob = max(0.0, self.wob - dt * 0.7)
        for s in self.stages:
            s.setR(9 * self.wob * math.sin(self.h.t * 13))
        if self.active:
            self.t += dt; self.point(0.5 + 0.46 * math.sin(self.t * (1.5 + 0.35 * self.hits)))
            if math.hypot(p.x - self.at[0], p.y - self.at[1]) > 4.0:
                self.stop(); self.h.g.ui.toast('The wheel slows down. It will wait.', 2.0)


ADDRESSES = ((('Captain Wade', 'the ferry'), ('Reed', 'Reed and String'), ('Velvet', 'Nine Cushions'), ('Juno', 'by the second bridge'), ('Beck', 'end of the quay')), (('Bramley', 'The Warm Wheel'), ('Woolsey', 'Loop and Purl'), ('Tock', 'The Tin Whistle'), ('Dab', 'behind the kiln'), ('Twig', 'the yard with the hoop')),
             (('Fern', 'The Glass Garden'), ('Damson', 'Bramble Kitchen'), ('Ambrose', 'the beehives'), ('Old Sprig', 'under the palm'), ('Tansy', 'among the brambles')))


class Sort(MiniGame):
    """a sack of nine letters: carry each to the pigeonholes of the right part of town before the tram leaves"""
    LONG = 60.0

    def action(self, args):
        if args[0] == 'start':
            self.start()
        elif args[0] == 'sort':
            self.put(args[1])

    def start(self):
        if self.active:
            return
        super().start(); q = [(i, *a) for i, r in enumerate(ADDRESSES) for a in r]; random.shuffle(q); self.sack = q[:9]; self.right = self.wrong = 0; self.h.g.sfx('whoosh', 0.35); self.h.g.ui.toast('Read the address, then press E at the right wall.', 3.2)

    def put(self, i):
        if not self.active:
            self.h.g.ui.toast('Everything here is in its place. Marjoram has a full sack at the counter.', 2.4); return
        a = self.sack.pop(0); ok = a[0] == i; self.right += ok; self.wrong += not ok; self.h.g.sfx('tag' if ok else 'fail', 0.4)
        if not ok:
            self.h.g.ui.toast(f'{a[1]} lives in {("the River Walk", "the Craft Yards", "the Garden Quarter")[a[0]]}. Marjoram moves it without a word.', 2.6)
        if not self.sack:
            self._done()

    def update(self, dt, p):
        super().update(dt, p)
        if self.active:
            a = self.sack[0]; self.h.show_hud(f'To {a[1]}, {a[2]}', f'{len(self.sack)} letters left  ·  {max(0, self.LONG - self.clock):.0f} s')
            if self.clock > self.LONG:
                self._done()

    def _done(self):
        n, t = self.right, self.clock; self.stop(); b, best = self.h.best('sort', n * 100 - int(t), False); self.h.g.sfx('win', 0.4); self.h.g.ui.toast(f'{n} of 9 letters in {t:.0f} seconds.  ' + ('Marjoram stamps your hand. It is an honour.' if n >= 8 else 'The tram waits. It always does.'), 5.0)
        if n >= 7:
            self.h.reward('sort', 35, 'Sorted the post at the halt')


class Bells(MiniGame):
    """five bells play a tune; ring it back. It grows by one bell each time, up to seven"""
    def __init__(self, h): super().__init__(h); self.sway = [0.0] * 5; self.show_ = []; self.tune = []; self.at = 0; self.wait = 0.0; self.playing_ = False

    def ring(self, i): self.sway[i] = 1.0; self.h.g.sfx(f'chime{i}', 0.55); self.h.g.particles.burst(self.h.root, Point3(-1.24 + 0.62 * i, 9.0, 1.9), (1.0, 0.85, 0.5), 8, 1.0, 0.6, 0.07, 0)

    def action(self, args):
        if args[0] == 'start':
            self.start()
        elif args[0] == 'bell':
            self.bell(args[1])

    def start(self):
        if self.active:
            return
        super().start(); self.tune = [random.randrange(5) for _ in range(3)]; self.h.g.ui.toast('Listen first. Then ring the same bells.', 3.0); self._play()

    def _play(self): self.show_ = list(self.tune); self.wait = 1.1; self.at = 0; self.h.show_hud('LISTEN', f'{len(self.tune)} notes')

    def bell(self, i):
        self.ring(i)
        if not self.active or self.show_:
            return
        self.idle = 0.0
        if i != self.tune[self.at]:
            n = len(self.tune) - 1; self.stop(); b, best = self.h.best('bells', n, False); self.h.g.ui.toast(f'Reed shakes his head kindly. {max(0, n) if n > 2 else 0} notes remembered. Best: {best}.', 4.0); return
        self.at += 1
        if self.at == len(self.tune):
            if len(self.tune) >= 7:
                self.stop(); self.h.best('bells', 7, False); self.h.g.sfx('win', 0.5); self.h.g.ui.toast('All seven! Reed writes it down. It is a song now.', 4.6); self.h.reward('bells', 45, 'Answered the five bells at Reed and String'); return
            self.tune.append(random.randrange(5)); self.h.g.ui.toast('Yes! One more.', 1.4); self._play()
        else:
            self.h.show_hud('YOUR TURN', f'{self.at} of {len(self.tune)}')

    def update(self, dt, p):
        super().update(dt, p)
        for i, b in enumerate(self.h.bells):
            if self.sway[i] > 0.01:
                self.sway[i] *= math.exp(-1.6 * dt); b.setP(22 * self.sway[i] * math.sin(self.h.t * 9)); b.setR(0)
        if self.active and self.show_:
            self.wait -= dt
            if self.wait <= 0:
                self.ring(self.show_.pop(0)); self.wait = 0.72
                if not self.show_:
                    self.h.show_hud('YOUR TURN', f'0 of {len(self.tune)}')
        if self.active and p.y < 5.0:
            self.stop(); self.h.g.ui.toast('The bells wait for you.', 1.8)


# ==================================================================== the places of the other cities
def _book(*mods):
    for m in mods:
        WAYS.update(m.WAYS); COLOURS.update(m.COLOURS); ROOMS.update(m.ROOMS)


from . import hollowrooms, prismrooms          # noqa: E402  (they use the tools above)
_book(hollowrooms, prismrooms)
