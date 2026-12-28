"""A city grown far beyond its old walls (the living cities, from stage C2): new districts round the old town, streets that bend, a river, terraces and stairs.

The old town is laid out by cities.py as ever, so its shrines, challenges and screens keep their places. Big then reads a plan (data: kettleton.py) and adds to the
same lists: walls you bump into, things to use, houses for the new look to dress. Dress puts up what the plan says with the models of the city.
Only the new look has the big city; the old look keeps the small one."""
import math

import numpy as np
from panda3d.core import Point3, Vec3

from . import assets3d, look
from .cities_art import Look

DOWN = -0.16                # the bare ground lies this far under the paving
STAIR = 6.0                 # length of one flight, and what it climbs
RISE = 2.4


class River(Look):
    kinds = {0: ('bakery',), 1: ('row', 'bakery', 'home'), 2: ('row', 'merchant', 'row')}
    plaster = ((1.04, 0.98, 0.84), (0.86, 1.0, 1.0), (1.08, 0.88, 0.82), (0.90, 0.96, 1.08)); tile = ((0.62, 0.86, 0.88), (1.05, 0.72, 0.6), (0.6, 0.78, 0.98))


class Steps(Look):
    lean = 0.055; kinds = {1: ('merchant', 'tower', 'row'), 2: ('tower', 'merchant', 'row'), 0: ('bakery',)}
    plaster = ((0.94, 0.92, 1.06), (1.04, 0.98, 0.9), (0.98, 0.9, 1.0)); tile = ((0.55, 0.58, 0.98), (0.72, 0.56, 0.94), (0.5, 0.7, 0.92))


class Bakers(Look):
    kinds = {0: ('bakery',), 1: ('bakery', 'cross', 'bakery', 'home'), 2: ('row', 'merchant', 'tower')}
    plaster = ((1.10, 0.98, 0.80), (1.12, 0.90, 0.76), (1.05, 1.0, 0.92)); tile = ((1.18, 0.66, 0.52), (1.1, 0.78, 0.5))


class Craft(Look):
    kinds = {0: ('long', 'cottage'), 1: ('row', 'home'), 2: ('merchant',)}
    front = dict(Look.front, row=('ket_g_brick', 'ket_g_door', 'ket_g_shop'), home=('ket_g_brick', 'ket_g_door', 'ket_g_win'), long=('ket_g_win', 'ket_g_door', 'ket_g_brick'))
    plaster = ((0.86, 0.78, 0.68), (0.92, 0.86, 0.74), (0.80, 0.80, 0.78)); tile = ((0.52, 0.56, 0.62), (0.62, 0.52, 0.48))


class Garden(Look):
    kinds = {0: ('cottage', 'long', 'cottage'), 1: ('home', 'cross'), 2: ('cross',)}
    plaster = ((0.98, 1.04, 0.86), (1.05, 1.0, 0.9), (1.06, 0.92, 0.88)); tile = ((0.66, 0.92, 0.56), (0.9, 0.86, 0.5), (0.72, 0.84, 0.62))


class Halt(Look):
    kinds = {0: ('long',), 1: ('row', 'home', 'bakery'), 2: ('row', 'merchant')}
    front = dict(Look.front, row=('ket_g_shop', 'ket_g_door', 'ket_g_brick'), home=('ket_g_brick', 'ket_g_door', 'ket_g_win'))
    plaster = ((1.08, 0.84, 0.74), (1.0, 0.94, 0.84)); tile = ((0.60, 0.80, 0.78), (0.68, 0.66, 0.72))


STYLES = dict(river=River, steps=Steps, bakers=Bakers, craft=Craft, garden=Garden, halt=Halt)
FLOORS = dict(river=(1, 2, 1, 1), steps=(2, 2, 1), bakers=(1, 2, 1), craft=(0, 1, 1), garden=(0, 0, 1), halt=(1, 1, 2))
HEIGHT = {0: 5.6, 1: 6.6, 2: 8.4}          # what the lists call the height of a house with so many floors above the ground floor


def plan_of(genre):
    """the plan of a grown city, or None"""
    if genre == 'cozy':
        from . import kettleton
        return kettleton
    if genre == 'horror':
        from . import hollowtown
        return hollowtown
    if genre == 'puzzle':
        from . import prismtown
        return prismtown
    return None


def grow(city, plan):
    """lay a grown city out"""
    if hasattr(plan, 'LAND'):
        from .grown import Grown
        return Grown(city, plan).lay()
    return Big(city, plan).lay()


def dresser(big):
    """what dresses it"""
    if hasattr(big.p, 'LAND'):
        from .grown import Finery
        return Finery
    return Dress


def seg_dist(X, Y, p, q):
    """distance of points from a stretch of street"""
    dx, dy = q[0] - p[0], q[1] - p[1]; t = np.clip(((X - p[0]) * dx + (Y - p[1]) * dy) / (dx * dx + dy * dy), 0, 1); return np.hypot(X - p[0] - t * dx, Y - p[1] - t * dy)


class Big:
    """the layout of the new districts: ground levels, walls, houses, things to use"""
    def __init__(self, city, plan):
        self.legs = None; self.c, self.p, self.rng = city, plan, np.random.default_rng(2027); u0, v0, u1, v1 = plan.SIZE; self.full = (u0, city.y0 + v0, u1, city.y0 + v1); self.puts, self.trees, self.lamp_posts, self.doors, self.signs = [], [], [], {}, []; self.styles, self.floors_of = getattr(plan, 'STYLES', STYLES), getattr(plan, 'FLOORS', FLOORS); self.old = getattr(plan, 'OLD', (104, 213))

    # ------------------------------------------------ how high the ground is
    def gz(self, x, y):
        """height of the ground at one point"""
        v = y - self.c.y0; z = 0.0
        if v < 250.9:
            return 0.0
        for a, b, h in self.p.LEVELS:
            if a <= v < b:
                z = h
        for u, w, a, b in self.p.STAIRS:
            if abs(x - u) <= w / 2 and min(a, b) <= v <= max(a, b):
                return self.foot(a, b) + RISE * (v - a) / (b - a)
        return z

    def foot(self, a, b):
        """the height at the foot of a flight that runs from v a up to v b"""
        v = a - 0.5 if b > a else a + 0.5; return next(h for p, q, h in self.p.LEVELS if p <= v < q)

    def levels(self, X, V):
        """the same for many points, without the paving"""
        Z = np.zeros_like(X)
        for a, b, h in self.p.LEVELS:
            Z = np.where((V >= a) & (V < b), h, Z)
        for u, w, a, b in self.p.STAIRS:
            Z = np.where((np.abs(X - u) <= w / 2) & (V >= min(a, b)) & (V <= max(a, b)), self.foot(a, b) + RISE * (V - a) / (b - a) - 0.12, Z)
        return Z

    def lines_of_land(self):
        """where the ground has its corners: u, v"""
        return [u + q * w / 2 for u, w, _, _ in self.p.STAIRS for q in (-1, 1)], [q for q in {q for l in self.p.LEVELS for q in l[:2] if 0 < q < 360} | {v for q in self.p.STAIRS for v in q[2:]}]

    def floors(self):
        """level pieces of ground: u0, v0, u1, v1, height"""
        u0, _, u1, _ = self.p.SIZE; return [(u0, p, u1, q, h) for p, q, h in self.p.LEVELS if h > -3]

    def wet(self, X, V): return (V > 250) & (V < 280)

    def over(self, x, y):
        """the height of the bridge there, or None"""
        v = y - self.c.y0; return self.deck(v - 256) + 0.02 if 256 <= v <= 280 else None

    def paved(self, X, V, grow=0.2):
        """is there street or square here?"""
        m = (np.abs(X) < 104) & (V < 213)
        for s in self.p.STREETS:
            for p, q in zip(s['p'], s['p'][1:]):
                m |= seg_dist(X, V, p, q) < s['w'] / 2 + grow
        for (a, b, c, d), _, _ in self.p.SQUARES:
            m |= (X > a - grow) & (X < c + grow) & (V > b - grow) & (V < d + grow)
        return m

    def paved_at(self, x, v, grow=0.2):
        """paved() for one point, in plain numbers: thousands of trees and bushes ask it one at a time"""
        if abs(x) < self.old[0] and v < self.old[1]:
            return True
        if self.legs is None:
            self.legs = [(p[0], p[1], q[0] - p[0], q[1] - p[1], (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2, s['w'] / 2) for s in self.p.STREETS for p, q in zip(s['p'], s['p'][1:])]
        for px, pv, dx, dv, n, w in self.legs:
            t = min(1.0, max(0.0, ((x - px) * dx + (v - pv) * dv) / n))
            if (x - px - t * dx) ** 2 + (v - pv - t * dv) ** 2 < (w + grow) ** 2:
                return True
        return any(a - grow < x < c + grow and b - grow < v < d + grow for (a, b, c, d), *_ in self.p.SQUARES)

    # ------------------------------------------------ the layout
    def rect(self, x0, v0, x1, v1): self.c.rect(x0, self.c.y0 + v0, x1, self.c.y0 + v1)

    def box(self, x, v, w, d, deg):
        """a solid block that may stand at any angle"""
        if deg % 90 == 0:
            if deg % 180:
                w, d = d, w
            self.rect(x - w / 2, v - d / 2, x + w / 2, v + d / 2)
        else:
            self.c.walls.append((x, self.c.y0 + v, w / 2, d / 2, math.radians(deg)))

    def round(self, x, v, r): self.c.circles.append((x, self.c.y0 + v, r))

    def put(self, name, x, v, z=None, deg=0.0, s=1.0, **kw): self.puts.append((name, x, self.c.y0 + v, self.gz(x, self.c.y0 + v) + 0.02 if z is None else z, deg, s, kw))

    def lay(self):
        c, P = self.c, self.p; c.big = self; c.walls = []; y0 = c.y0; u0, _, u1, v1 = P.SIZE; W, D = c.W, c.D
        inner = ((-W / 2 - 1, y0, -W / 2 + 1, y0 + D), (W / 2 - 1, y0, W / 2 + 1, y0 + D), (-W / 2, y0 + D - 1, W / 2, y0 + D + 1)); c.rects = [r for r in c.rects if r not in inner]
        for r in ((u0 - 1, 0, u0 + 1, v1), (u1 - 1, 0, u1 + 1, v1), (u0, v1 - 1, u1, v1 + 1), (u0, -1, -W / 2, 1), (W / 2, -1, u1, 1)):
            self.rect(*r)
        c.floor = self.gz; self.houses = []
        self.rows(); self.edges(); self.bridges(); self.sights(); self.furniture()
        for s in P.STREETS:
            c.map.append(('way', [(u, y0 + v) for u, v in s['p']], s['w']))
        for (a, b, d, e), z, _ in P.SQUARES:
            c.map.append(('street', a, y0 + b, d, y0 + e))
        c.map.append(('river', u0, y0 + P.WATER[0], u1, y0 + P.WATER[1])); [c.map.append(('street', u - 4, y0 + 256, u + 4, y0 + 280)) for u in P.BRIDGES]

    def house(self, u, v, w, d, face, style, n, **kw):
        c = self.c; z = self.gz(u, c.y0 + v); R = self.rng; look_ = self.styles[style]; h = dict(x=u, y=c.y0 + v, w=w, d=d, h=HEIGHT.get(n, n), face=face, roof=int(R.integers(12)), wall=int(R.integers(12)), style=None if isinstance(look_, dict) else look_, n=n, z=z, **{**(dict(tower=look_) if isinstance(look_, dict) else {}), **kw})
        c.notes.houses.append(h); self.houses.append(h); self.box(u, v, w, d, face); tiles = look_['map'] if isinstance(look_, dict) else look_.tile; q = tiles[h['roof'] % len(tiles)]; k = getattr(self.p, 'MAPS', (0.80, 0.52, 0.42)); c.map.append(('turned', u, c.y0 + v, w, d, face, (k[0] * q[0], k[1] * q[1], k[2] * q[2]))); return h

    def rows(self):
        P, R = self.p, self.rng; k = 0; taken = [(q['at'][0], q['at'][1], (q['w'] if q['face'] % 180 == 0 else q['d']) / 2, (q['d'] if q['face'] % 180 == 0 else q['w']) / 2) for q in P.PLACES]
        for r in P.ROWS:
            along = 0 if r['a'][1] == r['b'][1] else 1; lo, hi = r['a'][along], r['b'][along]; other = r['a'][1 - along]; cuts = [(m - h, m + h) for m, h in r.get('gaps', ())]
            for u, v, hw, hd in taken:                     # a place of its own stands in this row
                if abs((v, u)[along] - other) < 5 and lo - 6 < (u, v)[along] < hi + 6:
                    e = (hw, hd)[along] + 0.35; cuts.append(((u, v)[along] - e, (u, v)[along] + e))
            spans = [(lo, hi)]
            for a, b in cuts:
                spans = [q for s in spans for q in ((s[0], min(s[1], a)), (max(s[0], b), s[1])) if q[1] - q[0] > 0.1]
            for a, b in spans:
                n = int((b - a) // 8.2)
                if n == 0:
                    continue
                n = max(1, min(n, round((b - a) / 9.6))); step = (b - a) / n
                for i in range(n):
                    m = a + step * (i + 0.5); w = min(step - (0.25 if R.random() < 0.6 else 1.1), 11.2); q = R.uniform(-0.25, 0.25); fl = self.floors_of[r['style']]; f = fl[int(R.integers(len(fl)))]; u, v = (m, other + q) if along == 0 else (other + q, m); self.house(u, v, w, r['d'], r['face'], r['style'], f); k += 1
        for u, v, w, d, face, style, n in P.HOUSES:
            self.house(u, v, w, d, face, style, n)
        for q in P.PLACES:
            u, v = q['at']; a = math.radians(q['face']); fx, fy = math.sin(a), -math.cos(a); z = self.gz(u, self.c.y0 + v); out = q['d'] / 2
            if q['style']:
                self.house(u, v, q['w'], q['d'], q['face'], q['style'], q['n'], kind=q['look'], place=q['key'])
            self.doors[q['key']] = d = dict(q, x=u + fx * out, y=self.c.y0 + v + fy * out, z=z, deg=q['face'], fx=fx, fy=fy)
            self.c.items.append((Point3(d['x'] + fx * 1.4, d['y'] + fy * 1.4, z + 1.4), f"Go into {q['name']}", ('place', q['key']), 1.9)); self.c.lamps.append([Point3(d['x'] + fx * 1.8, d['y'] + fy * 1.8, z + 2.7), (1.0, 0.82, 0.55), 0.05, False])

    def edges(self):
        """balustrades and the walls below them, where the ground changes its height"""
        P = self.p; u0, _, u1, _ = P.SIZE; self.lines = []
        for v, z, face, stairs, over in ((257, 0.0, 180, 251, P.BRIDGES), (276, 0.0, 0, None, P.BRIDGES), (300, 2.4, 0, 294, ()), (324, 4.8, 0, 318, ()), (344, 7.2, 0, 338, ())):
            gaps = sorted([(u - 4.1, u + 4.1) for u in over] + [(u - w / 2 - 0.2, u + w / 2 + 0.2) for u, w, a, b in P.STAIRS if stairs is not None and min(a, b) == stairs]); at = u0
            for a, b in gaps + [(u1, u1)]:
                if a - at > 0.2:
                    self.rect(at, v - 0.22, a, v + 0.22); self.lines.append((at, a, v, z, face))
                at = b
        for u, w, a, b in P.STAIRS:
            for s in (-1, 1):
                self.rect(u + s * (w / 2 + 0.24) - 0.24, min(a, b), u + s * (w / 2 + 0.24) + 0.24, max(a, b))

    @staticmethod
    def deck(t): return 1.3 * math.sin(math.pi * max(0.0, min(24.0, t)) / 24)

    def bridges(self):
        c = self.c; y0 = c.y0
        for u in self.p.BRIDGES:
            for i in range(24):
                top = self.deck(i + 0.5) + 0.02; a, b = y0 + 256 + i, y0 + 257 + i; c.plats.append((u - 3.7, a, u + 3.7, b, top, 0.32))
                for s in (-1, 1):
                    c.plats.append((u + s * 3.85 - 0.2, a, u + s * 3.85 + 0.2, b, top + 0.8, 1.05))
            c.plats += [(u - 4.1, y0 + 255.6, u + 4.1, y0 + 256.95, -0.35, 3.0), (u - 4.1, y0 + 264.0, u + 4.1, y0 + 264.5, -0.6, 3.0)]
            for v in (6.0, 18.0):
                for s in (-1, 1):
                    self.lamp((u + s * 3.85, y0 + 256 + v, self.deck(v) + 3.0))

    def lamp(self, p, k=0.06): self.c.lamps.append([Point3(*p), (1.0, 0.80, 0.52), k, False])

    def sights(self):
        """the great things you see from afar"""
        P = self.p; y0 = self.c.y0; k = {'ket_oven': 3.1, 'ket_kiln': 3.4}
        for name, u, v, deg, s in P.LANDMARKS:
            self.put(name, u, v, None, deg, s, big=True)
            if name in k:
                self.round(u, v, k[name] * s)
            elif name == 'ket_clock':
                self.box(u, v, 3.5 * s, 3.5 * s, deg)
            elif name == 'ket_library':
                self.box(u, v, 9.6, 8.0, deg)
            elif name == 'ket_passage':
                a = math.radians(deg)
                for q in (-1, 1):
                    self.box(u + q * 3.95 * math.cos(a), v + q * 3.95 * math.sin(a), 1.5, 5.0, deg)
                self.lamp((u, y0 + v, 3.0), 0.08)
        G = P.GLASS; n, s, u, v0 = G['n'], G['s'], G['u'], G['v0']
        for i in range(n):
            self.put('ket_glass', u, v0 + (i + 0.5) * s, 0.0, 0, 1, big=True)
        self.put('ket_glassend', u, v0, 0.0, 0, 1, big=True); self.put('ket_glassend', u, v0 + n * s, 0.0, 180, 1, big=True); self.box(u, v0 + n * s / 2, 11.2, n * s, 0)
        self.doors['flowers'].update(x=u, y=y0 + v0, z=0.0); self.c.items = [q for q in self.c.items if q[2] != ('place', 'flowers')]; self.c.items.append((Point3(u, y0 + v0 - 1.4, 1.4), 'Go into The Glass Garden', ('place', 'flowers'), 1.9))
        u, v, r = P.POND; self.round(u, v, r + 0.1)
        self.c.map.append(('turned', G['u'], y0 + v0 + n * s / 2, 11.2, n * s, 0, (0.62, 0.84, 0.72))); self.c.map.append(('water', u - r, y0 + v - r, u + r, y0 + v + r))
        for name, u, v, deg, _ in P.MOORED:
            self.put(name, u, v, -3.2 if name == 'ket_boat' else -3.02, deg, 1.0)

    def clear(self, u, v, r):
        """is there room for something round here? (away from houses, paving and stairs)"""
        y = self.c.y0 + v
        if self.paved_at(u, v, r) or any(abs(u - s[0]) < s[1] / 2 + r and min(s[2:]) - r < v < max(s[2:]) + r for s in self.p.STAIRS):
            return False
        if any(math.hypot(d['x'] + d['fx'] * 4 - u, d['y'] + d['fy'] * 4 - y) < 6.0 + r for d in self.doors.values()):          # nothing grows before a door
            return False
        for cx, cy, cr in self.c.circles:
            k = cr + r; dx = cx - u
            if -k < dx < k and dx * dx + (cy - y) ** 2 < k * k:
                return False
        for h in self.houses:
            a = math.radians(h['face']); dx, dy = u - h['x'], y - h['y']; p, q = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
            if abs(p) < h['w'] / 2 + r and abs(q) < h['d'] / 2 + r:
                return False
        g = self.p.GLASS
        return not (abs(u - g['u']) < 5.7 + r and g['v0'] - r < v < g['v0'] + g['n'] * g['s'] + r) and all(abs(v - k) > r + 0.5 for k in (257, 264.2, 276, 300, 324, 344)) and not 257 < v < 276

    def tree(self, u, v, h):
        self.trees.append((u, self.c.y0 + v, h)); self.round(u, v, 0.35)

    def post(self, u, v, deg):
        """a street lamp; deg: the way its arm looks. One that would stand before a door moves five metres on"""
        y = self.c.y0 + v; u += 5.0 if any(abs(d['x'] - u) < 4.0 and abs(d['y'] - y) < 8.0 and d['fx'] == 0 for d in self.doors.values()) else 0.0; z = self.gz(u, y); self.lamp_posts.append((u, y, z, deg)); self.round(u, v, 0.15); a = math.radians(deg); self.lamp((u + math.sin(a) * 0.6, y - math.cos(a) * 0.6, z + 4.4))

    def furniture(self):
        """lamps, benches, trees and each district's own small things"""
        R, put = self.rng, self.put; seat = lambda u, v, deg: (put('ket_bench', u, v, None, deg), self.round(u, v, 0.7))
        for s in (-1, 1):                                     # the two tram streets
            for i, v in enumerate(range(12, 212, 18)):
                if min(abs(v - k) for k in (36, 72, 90, 108, 144, 172, 180, 88, 126)) > 4.4:
                    self.post(s * 112.4, v, -90 * s) if s * 1 > 0 or v not in (20,) else None
        for u in range(-171, 178, 18):
            if abs(u) > 116:
                self.post(u, 221.4, 0)
            if min(abs(u - k) for k in self.p.BRIDGES) > 5:
                self.post(u, 249.6, 180)
                if min(abs(u - q[0]) for q in self.p.STAIRS if q[2] == 257) > 4:
                    seat(u + 5, 255.6, 180)
            self.post(u, 280.2, 180)
            if min(abs(u - k) for k in self.p.BRIDGES) > 6:
                seat(u - 5, 277.4, 0)
            for v, top in ((305.4, 178), (329.4, 178), (347.6, 178)):
                if abs(u) < top and min(abs(u - q[0]) - q[1] / 2 for q in self.p.STAIRS) > 1.5 and (v < 340 or abs(u) > 12):
                    self.post(u, v, 0)
                    if abs(u) > 12:
                        seat(u + 6, v - 4.2 if v < 340 else v - 2.6, 0)
        for u, v, deg in ((-117, 27, 0), (-131, 33, 40), (-148, 50, 90), (-133, 80, 130), (-150, 80, 0), (-147, 41, 0), (-119, 122.6, 180), (-140, 130.4, 150), (-156.4, 156, 100), (-149.4, 182, -70), (-137, 204, 40), (-124, 184.6, 0), (-124, 159.6, 180), (127, 25, 180), (151, 47, 0), (132, 71, 180), (160, 97, 0), (144, 62, -90), (143, 118, -90), (120, 137, 180), (155, 137, 180), (155, 183, 0), (133, 183, 0), (139, 200, -90)):
            self.post(u, v, deg)
        # the garden quarter: beds of vegetables, beehives, washing lines, a pond
        for i in range(4):
            for j in range(3):
                put('ket_veg', -174 + 4.4 * i, 22 + 4.2 * j, None, 0); self.rect(-174 + 4.4 * i - 1.65, 21.2 + 4.2 * j, -174 + 4.4 * i + 1.65, 22.8 + 4.2 * j)
        for u, v, deg in ((-172, 40, 90), (-172, 45, 90), (-172, 50, 90), (-146.5, 104, 20)):
            put('ket_hive', u, v, None, deg); self.round(u, v, 0.9)
        put('ket_bandstand', -168, 97.5 - 5.5, None, 0, 0.8); put('kettle_barrow', -154, 36.5, None, 40); put('ket_ladder', -120, 60.5, None, 60, 1, tilt=-11); put('ket_drink', -138, 97.5 - 9, None, 0)
        for u, v, deg in ((-133.6, 47, 90), (-125, 61.6, 0), (-116.8, 47, -90)):
            seat(u, v, deg)
        # the bakers' little square, the yards, the halt
        for u, v, deg, nm in ((-123, 166, 30, 'ket_cafe'), (-122.6, 179, 80, 'ket_cafe'), (-133.5, 180, 10, 'ket_cafe')):
            put(nm, u, v, None, deg, 1.05); self.round(u, v, 0.6); [put('tea_chair_' + 'abc'[k], u + math.cos(k * 2.1 + deg) * 0.95, v + math.sin(k * 2.1 + deg) * 0.95, None, math.degrees(k * 2.1 + deg) - 90, 1.05) for k in range(3)]
        for u, v, deg, nm, r in ((-134, 164.6, 20, 'prop_sacks', .5), (-133, 167, 70, 'prop_logs', .7), (-156.6, 178, 100, 'ket_cart', .9), (-126, 208.6, 30, 'ket_churns', .5), (-120.5, 164, 0, 'ket_drink', .5),
                                 (129, 28, 0, 'ket_yarnline', .4), (134, 28, 0, 'ket_yarnline', .4), (139, 28, 0, 'ket_yarnline', .4), (147, 40, 90, 'ket_yarnline', .4), (131.6, 44.4, 15, 'ket_cart', .9), (144.5, 32, 0, 'ket_drink', .5), (149, 27, 30, 'prop_crate', .5), (150, 28.6, 60, 'prop_barrel', .4),
                                 (146, 97.4, 0, 'ket_potrack', 1.1), (158.5, 84, -90, 'ket_potrack', 1.1), (158.5, 75.4, -90, 'ket_potrack', 1.1), (150.4, 68.2, 90, 'prop_logs', .7), (150.4, 71, 90, 'prop_logs', .7), (133, 95.6, 40, 'ket_toys', .8), (126, 75, 200, 'ket_toys', .6), (129.6, 81, 20, 'prop_crate', .5),
                                 (116, 139, 0, 'ket_luggage', .9), (116.4, 181, 90, 'ket_luggage', .9), (131, 139, 20, 'ket_luggage', .9), (152, 181.4, 160, 'ket_cart', .9), (113.4, 185, -90, 'ket_signal', .35), (113.4, 135, -90, 'ket_signal', .35), (153.5, 141, 0, 'ket_drink', .5)):
            put(nm, u, v, None, deg); self.round(u, v, r)
        for i in range(8):                                    # the platform roof along the rails, open between its posts
            put('ket_canopy', 114.6, 146 + 4 * i, None, 90, 1.0, big=True); self.round(113.5, 144 + 4 * i, 0.2); self.lamp((113.5, self.c.y0 + 146 + 4 * i, 3.0), 0.1) if i % 2 else None
        for v in (150, 158, 166, 174):
            seat(116.4, v, 90)
        put('ket_teacart', 150.4, 147.6, None, -60); self.round(150.4, 147.6, 1.1)          # the square before the station: a tea cart with tables, tubs of flowers, waiting luggage
        for u, v, deg in ((146.2, 150.4, 20), (149.6, 153.6, 70), (145.6, 155.6, 130)):
            put('ket_cafe', u, v, None, deg, 1.05); self.round(u, v, 0.6); [put('tea_chair_' + 'abc'[k], u + math.cos(k * 2.1 + deg) * 0.95, v + math.sin(k * 2.1 + deg) * 0.95, None, math.degrees(k * 2.1 + deg) - 90, 1.05) for k in range(3)]
        for u, v in ((123.4, 142.6), (127.4, 142.6), (144.6, 142.6), (149, 142.6), (123.4, 178.4), (127.4, 178.4), (145, 178.4), (152.6, 160), (152.6, 164)):
            put('ket_pots', u, v, None, 47 * u, 1.7); self.round(u, v, 0.6)
        put('ket_luggage', 123.6, 156.6, None, 70); self.round(123.6, 156.6, 0.9); seat(148.4, 169, -90); seat(148.4, 173.4, -90)
        # the quay and the bank, books on every landing
        for i, u in enumerate(range(-165, 176, 22)):
            if min(abs(u - k) for k in self.p.BRIDGES) > 6 and min(abs(u - q[0]) for q in self.p.STAIRS if q[2] == 257) > 3:
                put(('ket_mooring', 'ket_catch', 'prop_crate', 'prop_barrel')[i % 4], u, 262.6, None, 40 * i); self.round(u, 262.6, 0.5)
        for u, v, deg in ((-12, 309, 0), (12, 309, 0), (-20, 304.2, 180), (22, 304.2, 180), (-10, 333, 0), (44, 328.4, 180), (-46, 328.4, 180), (12, 347, 0), (-12, 347, 0), (-80, 304.2, 180), (84, 304.2, 180), (8.6, 291.4, 0), (-8.6, 291.4, 0)):
            put('ket_booktable', u, v, None, deg); self.round(u, v, 0.8)
        for u, v, deg in ((-34, 254.8, 30), (-29, 254.4, 80), (30, 253, 10), (35, 254.6, 200), (-88, 253, 50), (92, 253, 0), (20, 347.4, 0), (-22, 347.4, 50), (72, 328.5, 0), (-72, 328.5, 0)):
            put('ket_cafe', u, v, None, deg, 1.05); self.round(u, v, 0.6); [put('tea_chair_' + 'abc'[k], u + math.cos(k * 2.1 + deg) * 0.95, v + math.sin(k * 2.1 + deg) * 0.95, None, math.degrees(k * 2.1 + deg) - 90, 1.05) for k in range(3)]
        for u, v in ((-7.2, 296), (7.2, 296), (-7.2, 320), (7.2, 320), (-7, 340), (7, 340), (-8, 224), (8, 224), (-8, 246), (8, 246)):
            put('ket_pots', u, v, None, 40 * u, 1.3); self.round(u, v, 0.5)
        # trees wherever there is room, thick in the gardens and on the upper terraces
        u0, _, u1, v1 = self.p.SIZE; n = 0
        for k in range(1500):
            u, v = R.uniform(u0 + 4, u1 - 4), R.uniform(4, v1 - 4)
            if (abs(u) > 112 and v < 213 or v > 221) and self.clear(u, v, 1.5) and all(math.hypot(t[0] - u, t[1] - self.c.y0 - v) > (4.6 if u < -112 and v < 120 or v > 300 else 6.5) for t in self.trees):
                self.tree(u, v, R.uniform(4.2, 7.4)); n += 1
        for k in range(500):
            u, v = R.uniform(u0 + 3, u1 - 3), R.uniform(3, v1 - 3)
            if (abs(u) > 112 and v < 213 or v > 221) and self.clear(u, v, 0.5):
                put(('hearth_bush', 'hearth_bush_b', 'ket_pots', 'hearth_bush')[k % 4], u, v, None, 70 * k, (0.6, 0.55, 1.1, 0.7)[k % 4])

    def names(self):
        """everybody in the city with a name"""
        return [t['name'] for t in self.c.life.talkers] + [q['name'] for q in getattr(self.p, 'PEOPLE', ())]

    def met_at(self, met):
        """name, x, y of the people you have met, where they work"""
        out = [(t['name'], t['x'], t['y']) for t in self.c.life.talkers if t['name'] in met]
        for q in getattr(self.p, 'PEOPLE', ()):
            if q['name'] in met:
                d = self.doors.get(q.get('in')); out.append((q['name'], d['x'] - d['fx'] * 3, d['y'] - d['fy'] * 3) if d else (q['name'], q['at'][0], self.c.y0 + q['at'][1]))
        return out

    def splash(self, x, y, feet):
        """has somebody fallen into the river? Then the place on the quay where they climb out: x, y, z"""
        a, b, z = self.p.WATER; v = y - self.c.y0
        return (x, self.c.y0 + a - 1.7, -2.4) if a < v < b and feet < z - 0.35 else None

    def district(self, x, y):
        """the district someone stands in"""
        v = y - self.c.y0
        return next((d for d in self.p.DISTRICTS if d['box'][0] <= x <= d['box'][2] and d['box'][1] <= v < d['box'][3]), None)


class Dress:
    """puts the new districts up with the models of the town; T: cities_art.Town"""
    def __init__(self, T): self.T, self.b, self.c = T, T.city.big, T.city

    def pave(self):
        """streets and squares"""
        T, b, y0 = self.T, self.b, self.c.y0; f = T.floor
        for s in b.p.STREETS:
            pts = s['p']; k = s['w'] / 8
            for i, (p, q) in enumerate(zip(pts, pts[1:])):
                dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); a = math.degrees(math.atan2(-dx, dy)); n = max(1, round(L / 4)); z = -0.012 * (i % 2)
                for (x, y), dg in ((p, a), (q, a + 180)):
                    r = math.radians(dg)
                    for j in range(n):
                        t = (j + 0.5) * L / n; f.put('ket_street_b' if T.rng.random() < 0.16 else 'ket_street', x - math.sin(r) * t, y0 + y + math.cos(r) * t, z, dg, sx=k, sy=L / n / 4.0)
                if i:
                    f.put('ket_middle', p[0], y0 + p[1], -0.05, a, min(1.0, s['w'] / 4.6))
        for (x0, v0, x1, v1), z, name in b.p.SQUARES:
            nx, ny = max(1, round((x1 - x0) / 4)), max(1, round((v1 - v0) / 4)); sx, sy = (x1 - x0) / nx / 4, (v1 - v0) / ny / 4
            for i in range(nx):
                for j in range(ny):
                    f.put(name, x0 + (i + 0.5) * 4 * sx, y0 + v0 + (j + 0.5) * 4 * sy, z + 0.012, 0, sx=sx, sy=sy)

    def river(self):
        """walls, balustrades, stairs, bridges, water"""
        b, y0 = self.b, self.c.y0; T = self.T.things
        for a, e, v, z, face in b.lines:
            n = max(1, round((e - a) / 3)); w = (e - a) / n
            for i in range(n):
                x = a + (i + 0.5) * w; T.put('ket_rail', x, y0 + v, z, 0, big=True, sx=w / 3); T.put('ket_quay', x, y0 + v + (0.32 if face else -0.32), z - 0.02, face, big=True, sx=w / 3, sz=1.25 if v == 276 else 1.0)
        u0, _, u1, _ = b.p.SIZE; n = round((u1 - u0) / 3)
        for i in range(n):
            T.put('ket_quay', u0 + (i + 0.5) * 3, y0 + 264.2, -2.4, 180, big=True, sz=0.35)
        for u, w, a, e in b.p.STAIRS:
            up = e > a; z = b.foot(a, e); deg = 0 if up else 180; n = max(1, round(w / 3))
            for i in range(n):
                T.put('ket_steps', u - w / 2 + (i + 0.5) * w / n, y0 + a, z, deg, big=True, sx=w / n / 3 * 1.012)
            for s in (-1, 1):
                T.put('ket_cheek', u + s * (w / 2 + 0.24), y0 + a, z, deg, big=True, sy=0.95)
        for u in b.p.BRIDGES:
            T.put('ket_river', u, y0 + 256, 0.0, 0, big=True); self.T.lamps += [(u + s * 3.85, y0 + 256 + v, b.deck(v) + 3.0, 1.3) for s in (-1, 1) for v in (6.0, 18.0)]
        a, e, z = b.p.WATER; self.stream(u0, y0 + a, u1, y0 + e, z); u, v, r = b.p.POND; self.pond(u, y0 + v, r)

    def stream(self, x0, a, x1, b, z):
        """the river: many small panes, so its waves are even from bank to bank"""
        from .halls_out import water
        if look.ACTIVE:
            xs, ys = np.linspace(x0, x1, 91), np.linspace(a, b, 5); m = len(ys); V = [(x, y, z) for x in xs for y in ys]; F = [t for i in range(90) for j in range(m - 1) for q in (i * m + j,) for t in ((q, q + m, q + m + 1), (q, q + m + 1, q + 1))]
            n = water(self.T.site, V, F, (0.035, 0.12, 0.13)); n.setShaderInput('skyCol', Vec3(0.17, 0.15, 0.17)); n.setName('river')

    def pond(self, x, y, r):
        from .halls_out import water
        if look.ACTIVE:
            n = 28; R = [r * (1 + 0.10 * math.sin(3 * a + 1) + 0.06 * math.sin(5 * a)) for a in np.arange(n) / n * math.tau]; water(self.T.site, [(x, y, 0.09)] + [(x + math.cos(i / n * math.tau) * R[i], y + math.sin(i / n * math.tau) * R[i], 0.09) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], (0.10, 0.22, 0.16))
            for i in range(n):
                a = i / n * math.tau; self.T.things.put('hearth_bush' if i % 7 == 3 else 'ket_slab', x + math.cos(a) * (R[i] + 0.25), y + math.sin(a) * (R[i] + 0.25), 0.03, math.degrees(a) + 90 + 9 * (i % 3), 0.5 if i % 7 == 3 else 1.0, **({} if i % 7 == 3 else dict(sx=0.9, sy=1.5, sz=2.2)))

    def stand(self):
        """everything that stands about"""
        T, b = self.T, self.b
        for name, x, y, z, deg, s, kw in b.puts:
            T.things.put(name, x, y, z, deg, s, **kw)
        for x, y, h in b.trees:
            T.things.put(T.woods[int(abs(x * 3 + y)) % 4], x, y, b.gz(x, y) - 0.1, (x * 57 + y * 31) % 360, h * 0.15, big=True, leaf=T.leaf[int(abs(x * 7 + y * 5)) % 5])
        for x, y, z, deg in b.lamp_posts:
            a = math.radians(deg); fx, fy = math.sin(a), -math.cos(a); T.things.put('ket_lamp', x, y, z + 0.02, deg, 1.0, big=True); q, h = T.lamp_at; T.lamps.append((x + fx * q, y + fy * q, z + h, 1.5))
            if abs(z) < 0.1:
                T.site_pool(x + fx, y + fy, 4.0, 0.10)
        n = 0
        for (x0, y0_), (x1, y1_) in zip(b.p.RIDE['p'], b.p.RIDE['p'][1:]):          # the rails
            L = math.hypot(x1 - x0, y1_ - y0_); m = round(L / 2); a = math.degrees(math.atan2(y1_ - y0_, x1 - x0))
            for i in range(m):
                t = (i + 0.5) / m; T.things.put('ket_track', x0 + (x1 - x0) * t, self.c.y0 + y0_ + (y1_ - y0_) * t, 0.075, a, big=True, sx=L / m / 2)

    def doors(self):
        """the places you can go into: a carved name, two lanterns, a sign that swings"""
        from . import boards, halls_art
        from .home import card
        c = self.c
        for key, d in self.b.doors.items():
            n = c.node.attachNewNode('place-door'); n.setPos(d['x'], d['y'], d['z']); n.setH(d['deg']); glass = d['style'] is None; up = 3.45 if glass else 2.72
            tex = halls_art.plaque(c.h, d['name'], d['kind'], 3.0, 0.62); out = 0.5 if glass else 0.62; assets3d.place(n, 'hall_board', (0, -out, up + 0.3)).setScale(3.2, 1.6, 2.7); card(n, tex, -1.5, 1.5, -0.31, 0.31, Point3(0, -out - 0.14, up + 0.3), 0)
            two = n.attachNewNode('lamps')
            for s in (-1, 1):
                assets3d.place(two, 'hall_lantern', (s * 1.35, -0.42, 2.0))
            two.flattenStrong()
            u, z = (3.1 if glass else 2.0), (3.6 if d.get('n') or glass else 2.9); assets3d.place(n, 'ket_arm', (u, -0.1, z)); h = n.attachNewNode('swing'); h.setPos(u, -1.35, z + 0.08); assets3d.place(h, 'ket_s_' + d['sign'], (0, 0, 0), None, 1.0 if not d.get('n') and not glass else 1.25); self.b.signs.append(h)
            self.T.lamps.append((d['x'] + d['fx'] * 0.6, d['y'] + d['fy'] * 0.6, d['z'] + 2.3, 1.7))

    def strings(self):
        """lights and flags over the new streets"""
        T, b, y0 = self.T, self.b, self.c.y0
        def across(u, v, deg, half, z, n, flags=False):
            a = math.radians(deg); g = b.gz(u, y0 + v); T.wire((u - math.cos(a) * half, y0 + v - math.sin(a) * half, g + z), (u + math.cos(a) * half, y0 + v + math.sin(a) * half, g + z), 0.7, n, flags=flags)
        for i, (u, v, deg) in enumerate(((-129, 131, 17), (-139.4, 136, 35), (-152, 158, 82), (-152.8, 170, 90), (-150, 183, 113), (-143, 194, 130), (-132, 203, 150))):
            across(u, v, deg + 90 - 90 if False else deg - 90 + 0, 4.6, 4.9, 15, flags=i % 2 == 1)
        for u in range(-96, 100, 16):
            if abs(u) > 8:
                across(u, 217, 90, 4.8, 5.0, 16, flags=(u // 16) % 2 == 0)
        for (a, p), (e, q) in (((116.5, 138), (155, 182)), ((116.5, 182), (155, 138)), ((127, 25), (151, 47)), ((127, 47), (151, 25)), ((-137, 161), (-119, 183)), ((-137, 183), (-119, 161))):
            for u, v in ((a, p), (e, q)):
                T.pole(u, y0 + v, 4.8); self.c.circles.append((u, y0 + v, 0.12))
            T.wire((a, y0 + p, 4.7), (e, y0 + q, 4.7), 1.1, 34)
        for v, z in ((312, 5.2), (334, 5.2), (290.5, 5.2)):
            across(0, v, 0, 7.6, z, 22)
