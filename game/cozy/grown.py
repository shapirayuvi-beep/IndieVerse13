"""The layout of the cities that grew after Kettleton (from stage C3 of the living cities), read from data: Hollow Town (hollowtown.py) and Prism City (prismtown.py).

Grown   does for them what bigtown.Big does for Kettleton, but nothing about a place is written here. The ground is a list of rectangles, each with its height, painted
        one over the other; walls and railings appear by themselves wherever two heights meet, with openings for stairs and bridges. Decks are floors above the ground.
Finery  puts the new districts up with the models of the city.

A plan is a module with these names (u to the right, v from the gate, metres; a face is the way a front looks: 0 to -v, 90 to +u, 180 to +v, -90 to -u):
SIZE, DISTRICTS, PEOPLE ... as in kettleton.py, and
LAND     (u0, v0, u1, v1, height)            STAIRS  (u, v, width, way up as a face, climb): the middle of the foot; a flight is 2.5 times as long as it climbs
WATER    (u0, v0, u1, v1, height)            QUAY    (u0, v0, u1, v1): where somebody who fell in climbs out
SPANS    dict(at, way, model, long, wide, hump): bridges
DECKS    (u0, v0, u1, v1, top)               FLIGHTS (u, v, width, way up, z at the foot, climb): stairs up to a deck
STREETS, SQUARES, ROWS, HOUSES, PLACES       as in kettleton.py
GREAT    (model, u, v, face, size, solids, lamps): great things; a solid is (across, back, radius) or (across, back, width, depth), a lamp (across, back, up, halo)
MOORED   (model, u, v, face, height): what lies on the water (optional)
THINGS   (model, u, v, face, size, solid): small things; solid None, a radius, or (width, depth)
LAMPS, SEATS (u, v, face)                    GROVES  dict(box, n, gap, h(, model)): trees; SHRUBS: (box, n, models with sizes)
ROPES    ((u, v, z), (u, v, z), sag, how many, flags, poles)"""
import math

import numpy as np
from panda3d.core import Point3, Vec3

from . import assets3d, look
from .ahead import breathe
from .bigtown import Big, Dress, seg_dist
from .halls_art import unit

RAIL = 2.4                   # nobody jumps over a railing
SLOPE = 2.5                  # metres along for every metre up


def cells(rects, ground=None):
    """rectangles painted one over the other: (the lines across, the lines along, the height of every cell between them)"""
    us, vs = sorted({r[i] for r in rects for i in (0, 2)}), sorted({r[i] for r in rects for i in (1, 3)}); H = np.full((len(us) - 1, len(vs) - 1), np.nan if ground is None else ground, float)
    for u0, v0, u1, v1, h in rects:
        H[us.index(u0):us.index(u1), vs.index(v0):vs.index(v1)] = h
    return us, vs, H


def borders(us, vs, H):
    """where two heights meet: (along: 0 a line in u, 1 a line in v; its place; from, to; high, low; face toward the low side). Pieces of one line are joined"""
    out = []; n, m = H.shape; same = lambda a, b: a == b or a != a and b != b; up = lambda a: -1e9 if a != a else a

    def run(k, at, i0, i1, lines, a, b, low_after):
        hi, lo = max(up(a), up(b)), min(up(a), up(b)); f = (180 if low_after else 0) if k == 0 else (90 if low_after else -90)
        if out and out[-1][0] == k and out[-1][1] == at and out[-1][3] == lines[i0] and out[-1][4:] == [hi, lo, f]:
            out[-1][3] = lines[i1]
        else:
            out.append([k, at, lines[i0], lines[i1], hi, lo, f])
    for j in range(m - 1):
        for i in range(n):
            if not same(H[i, j], H[i, j + 1]):
                run(0, vs[j + 1], i, i + 1, us, H[i, j], H[i, j + 1], up(H[i, j]) > up(H[i, j + 1]))
    for i in range(n - 1):
        for j in range(m):
            if not same(H[i, j], H[i + 1, j]):
                run(1, us[i + 1], j, j + 1, vs, H[i, j], H[i + 1, j], up(H[i, j]) > up(H[i + 1, j]))
    return [tuple(q) for q in out]


def tiled(us, vs, H):
    """the cells joined into as few level rectangles as it easily goes: (u0, v0, u1, v1, height)"""
    free = np.ones(H.shape, bool) & (H == H); out = []
    for i in range(H.shape[0]):
        for j in range(H.shape[1]):
            if free[i, j]:
                h = H[i, j]; e = j
                while e + 1 < H.shape[1] and free[i, e + 1] and H[i, e + 1] == h:
                    e += 1
                k = i
                while k + 1 < H.shape[0] and (free[k + 1, j:e + 1] & (H[k + 1, j:e + 1] == h)).all():
                    k += 1
                free[i:k + 1, j:e + 1] = False; out.append((us[i], vs[j], us[k + 1], vs[e + 1], float(h)))
    return out


def cut(a, b, holes):
    """what is left of a..b between the holes"""
    out = []
    for p, q in sorted(holes) + [(b, b)]:
        if p - a > 0.15:
            out.append((a, min(p, b)))
        a = max(a, q)
    return [s for s in out if s[1] - s[0] > 0.15]


class Flight:
    """a straight stair: where it starts, which way it climbs, how far"""
    def __init__(self, u, v, w, way, climb, z=0.0):
        self.u, self.v, self.w, self.way, self.climb, self.z = u, v, w, way, climb, z; self.long = climb * SLOPE; self.fx, self.fy = (round(q) for q in unit(way)); L = self.long
        self.box = (u - w / 2, min(v, v + self.fy * L), u + w / 2, max(v, v + self.fy * L)) if self.fy else (min(u, u + self.fx * L), v - w / 2, max(u, u + self.fx * L), v + w / 2)

    def on(self, x, v): return self.box[0] <= x <= self.box[2] and self.box[1] <= v <= self.box[3]

    def up(self, x, v): return self.z + self.climb * min(1.0, max(0.0, ((x - self.u) * self.fx + (v - self.v) * self.fy) / self.long))


class Grown(Big):
    """the layout of a grown city, from its plan"""
    def __init__(self, city, plan):
        super().__init__(city, plan); u0, v0, u1, v1 = plan.SIZE; self.lines_, self.rows_, self.H = cells(((u0, v0, u1, v1, 0.0),) + tuple(plan.LAND)); self.flights = [Flight(*s) for s in plan.STAIRS]; self.climbs = [Flight(*s[:4], s[5], s[4]) for s in plan.FLIGHTS]
        self.spots = {}                          # the ground in squares of 12 m, for the many who ask every frame
        for f in self.flights:
            f.z = self.flat(f.u - f.fx * 0.5, f.v - f.fy * 0.5)
        self.level = tiled(self.lines_, self.rows_, self.H)
        for r in self.level:
            self._note(r[:4], r)
        for f in self.flights:
            self._note(f.box, f)
        self.spans = [self._span(s) for s in plan.SPANS]; self.extra_lamps = []

    def _note(self, box, what):
        for i in range(math.floor(box[0] / 12), math.floor(box[2] / 12) + 1):
            for j in range(math.floor(box[1] / 12), math.floor(box[3] / 12) + 1):
                q = self.spots.setdefault((i, j), ([], [])); q[1 if isinstance(what, Flight) else 0].append(what)

    def flat(self, u, v):
        """the height of the ground there without its stairs"""
        z = 0.0
        for a, b, c, d, h in self.p.LAND:
            if a <= u < c and b <= v < d:
                z = h
        return z

    # ------------------------------------------------ how high the ground is
    def gz(self, x, y):
        v = y - self.c.y0; q = self.spots.get((int(x // 12), int(v // 12)))
        if q is None:
            return 0.0
        for f in q[1]:
            if f.on(x, v):
                return f.up(x, v)
        for a, b, c, d, h in q[0]:
            if a <= x < c and b <= v < d:
                return h
        return 0.0

    def levels(self, X, V):
        Z = np.zeros_like(X)
        for a, b, c, d, h in self.p.LAND:
            Z = np.where((X >= a) & (X < c) & (V >= b) & (V < d), h, Z)
        for f in self.flights:
            a, b, c, d = f.box; Z = np.where((X >= a) & (X <= c) & (V >= b) & (V <= d), f.z + f.climb * np.clip(((X - f.u) * f.fx + (V - f.v) * f.fy) / f.long, 0, 1) - 0.12, Z)
        return Z

    def lines_of_land(self):
        """where the ground has its corners: u, v"""
        return list(self.lines_[1:-1]) + [q for f in self.flights for q in (f.box[0], f.box[2])], list(self.rows_[1:-1]) + [q for f in self.flights for q in (f.box[1], f.box[3])]

    def floors(self):
        """level pieces of ground: u0, v0, u1, v1, height"""
        wet = [w[:4] for w in self.p.WATER]; return [r for r in self.level if not any(a <= r[0] and b <= r[1] and r[2] <= c and r[3] <= d for a, b, c, d in wet)]

    def wet(self, X, V):
        m = np.zeros(np.shape(X), bool)
        for a, b, c, d, *_ in self.p.WATER:
            m |= (X > a) & (X < c) & (V > b) & (V < d)
        return m

    def _old(self, X, V, grow=0.0): u, v = self.p.OLD; return (np.abs(X) < u + grow) & (V < v + grow)

    def paved(self, X, V, grow=0.2):
        m = self._old(X, V)
        for s in self.p.STREETS:
            for p, q in zip(s['p'], s['p'][1:]):
                m |= seg_dist(X, V, p, q) < s['w'] / 2 + grow
        for (a, b, c, d), *_ in self.p.SQUARES:
            m |= (X > a - grow) & (X < c + grow) & (V > b - grow) & (V < d + grow)
        return m

    # ------------------------------------------------ the layout
    def lay(self):
        c, P = self.c, self.p; c.big = self; c.walls = []; y0 = c.y0; u0, _, u1, v1 = P.SIZE; W, D = c.W, c.D
        inner = ((-W / 2 - 1, y0, -W / 2 + 1, y0 + D), (W / 2 - 1, y0, W / 2 + 1, y0 + D), (-W / 2, y0 + D - 1, W / 2, y0 + D + 1)); c.rects = [r for r in c.rects if r not in inner]
        for r in ((u0 - 1, 0, u0 + 1, v1), (u1 - 1, 0, u1 + 1, v1), (u0, v1 - 1, u1, v1 + 1), (u0, -1, -W / 2, 1), (W / 2, -1, u1, 1)):
            self.rect(*r)
        c.floor = self.gz; self.houses = []; self.rows(); self.edges(); self.bridges(); self.decks(); self.sights(); self.moored(); self.furniture()
        for s in P.STREETS:
            c.map.append(('way', [(u, y0 + v) for u, v in s['p']], s['w']))
        for (a, b, d, e), *_ in P.SQUARES:
            c.map.append(('street', a, y0 + b, d, y0 + e))
        for a, b, d, e, _ in P.WATER:
            c.map.append(('water', a, y0 + b, d, y0 + e))
        for s in self.spans:
            a, b, d, e = s['box']; c.map.append(('street', a, y0 + b, d, y0 + e))
        for a, b, d, e, _ in P.DECKS:
            c.map.append(('street', a, y0 + b, d, y0 + e))

    def barrier(self, k, at, a, b, hi, lo, half=0.22):
        """a wall between two heights, no higher than it is, so that a bridge can pass over it"""
        y = self.c.y0; q = (a, y + at - half, b, y + at + half) if k == 0 else (at - half, y + a, at + half, y + b); self.c.plats.append((*q, hi + RAIL, min(60.0, hi - lo) + RAIL))

    def edges(self):
        """railings and the walls below them wherever the ground changes its height"""
        self.lines = []; wet = self.p.WATER
        for k, at, a, b, hi, lo, face in borders(self.lines_, self.rows_, self.H):
            holes = []
            for f in self.flights:                     # a stair ends in this line, or starts from it
                x0, y0, x1, y1 = f.box; along, end = ((x0, x1), f.v + f.fy * f.long) if k == 0 else ((y0, y1), f.u + f.fx * f.long)
                if (f.fy if k == 0 else f.fx) and abs(end - at) < 0.3 and abs(f.z + f.climb - hi) < 0.1:
                    holes.append((along[0] - 0.2, along[1] + 0.2))
            for s in self.spans:
                x0, y0, x1, y1 = s['box']; lo_, hi_, p, q = (y0, y1, x0, x1) if k == 0 else (x0, x1, y0, y1)
                if lo_ < at < hi_ and s['along'] != k and hi > -0.6:
                    holes.append((p, q))
            pool = any(abs(lo - w[4]) < 2.4 and lo < w[4] and (w[1] <= at <= w[3] and w[0] < b and a < w[2] if k == 0 else w[0] <= at <= w[2] and w[1] < b and a < w[3]) for w in wet); low_quay = pool and hi < 0
            for p, q in cut(a, b, holes):
                if not low_quay:
                    self.barrier(k, at, p, q, hi, lo)
                self.lines.append((k, at, p, q, hi, lo, face, not low_quay))
        for f in self.flights:                         # the cheeks of the stairs
            self._cheeks(f)

    def _cheeks(self, f):
        x0, y0, x1, y1 = f.box
        for s in (0, 1):
            if f.fy:
                self.barrier(1, (x0 - 0.24, x1 + 0.24)[s], y0, y1, f.z + f.climb, f.z - 0.2, 0.24)
            else:
                self.barrier(0, (y0 - 0.24, y1 + 0.24)[s], x0, x1, f.z + f.climb, f.z - 0.2, 0.24)

    @staticmethod
    def hump(s, t): return s['z'] + s['hump'] * math.sin(math.pi * max(0.0, min(s['long'], t)) / s['long'])

    def _span(self, s):
        s = dict(dict(hump=1.3, z=0.0, wide=5.4, long=14.0), **s); u, v = s['at']; fx, fy = (round(q) for q in unit(s['way'])); L, w = s['long'], s['wide'] / 2; s.update(fx=fx, fy=fy, along=1 if fy else 0); s['box'] = (u - w, min(v, v + fy * L), u + w, max(v, v + fy * L)) if fy else (min(u, u + fx * L), v - w, max(u, u + fx * L), v + w); return s

    def over(self, x, y):
        """the height of the bridge there, or None"""
        v = y - self.c.y0
        for s in self.spans:
            a, b, c, d = s['box']
            if a <= x <= c and b <= v <= d:
                return self.hump(s, (x - s['at'][0]) * s['fx'] + (v - s['at'][1]) * s['fy']) + 0.02
        return None

    def bridges(self):
        """a bridge is a row of narrow steps you do not notice, with a wall on either side"""
        c = self.c; y0 = c.y0
        for s in self.spans:
            u, v = s['at']; fx, fy, w = s['fx'], s['fy'], s['wide'] / 2; n = int(s['long']); d = s['long'] / n
            for i in range(n):
                top = self.hump(s, (i + 0.5) * d) + 0.02; p = [(u + fx * i * d, v + fy * i * d), (u + fx * (i + 1) * d, v + fy * (i + 1) * d)]; a, b = sorted(q[1 if fy else 0] for q in p)
                box = lambda lo, hi: (u + lo, y0 + a, u + hi, y0 + b) if fy else (a, y0 + v + lo, b, y0 + v + hi)
                c.plats.append((*box(-w, w), top, 0.32)); [c.plats.append((*box(*sorted((q * w, q * (w + 0.4)))), top + RAIL, RAIL + 0.3)) for q in (-1, 1)]
            for t in s.get('lamps', ()):
                for q in (-1, 1):
                    x, yy = u + fx * t + fy * q * (w + 0.35), v + fy * t + fx * q * (w + 0.35); self.lamp((x, y0 + yy, self.hump(s, t) + 2.6), 0.06); self.extra_lamps.append((x, y0 + yy, self.hump(s, t) + 2.6, 1.3))

    def decks(self):
        """floors above the ground, their railings and the stairs that lead up"""
        P, c = self.p, self.c; self.deck_lines = []
        for a, b, d, e, top in P.DECKS:
            c.plats.append((a, c.y0 + b, d, c.y0 + e, top, 0.4))
        if P.DECKS:
            pad = (min(r[0] for r in P.DECKS) - 1, min(r[1] for r in P.DECKS) - 1, max(r[2] for r in P.DECKS) + 1, max(r[3] for r in P.DECKS) + 1, float('nan'))
            for k, at, a, b, hi, lo, face in borders(*cells((pad,) + tuple(P.DECKS))):
                holes = []
                for f in self.climbs:
                    x0, y0, x1, y1 = f.box; along, end = ((x0, x1), f.v + f.fy * f.long) if k == 0 else ((y0, y1), f.u + f.fx * f.long)
                    if (f.fy if k == 0 else f.fx) and abs(end - at) < 0.3 and abs(f.z + f.climb - hi) < 0.1:
                        holes.append((along[0] - 0.05, along[1] + 0.05))
                for p, q in cut(a, b, holes):
                    self.barrier(k, at, p, q, hi, hi - 0.3, 0.12); self.deck_lines.append((k, at, p, q, hi, face))
        self.deck_posts = []
        for a, b, d, e, top in P.DECKS:                 # what they stand on, out of the way of every street
            for i in range(round((d - a) / 6) + 1):
                for j in range(round((e - b) / 6) + 1):
                    x, v = a + 0.25 + (d - a - 0.5) * i / max(1, round((d - a) / 6)), b + 0.25 + (e - b - 0.5) * j / max(1, round((e - b) / 6))
                    if not any(seg_dist(np.float64(x), np.float64(v), p, q) < s['w'] / 2 + 0.3 for s in P.STREETS for p, q in zip(s['p'], s['p'][1:])):
                        self.deck_posts.append((x, v, top)); self.round(x, v, 0.16)
        for f in self.climbs:
            n = round(f.climb / 0.2); d = f.long / n
            for i in range(n):
                p, q = sorted(((f.v if f.fy else f.u) + (f.fy or f.fx) * d * i, (f.v if f.fy else f.u) + (f.fy or f.fx) * d * (i + 1))); z = f.z + f.climb * (i + 1) / n; box = (f.box[0], c.y0 + p, f.box[2], c.y0 + q) if f.fy else (p, c.y0 + f.box[1], q, c.y0 + f.box[3])
                c.plats.append((*box, z, z - f.z + 0.1)); s = 0.12
                for lo, hi in (((box[0] - s, box[0]), (box[2], box[2] + s)) if f.fy else ((box[1] - s, box[1]), (box[3], box[3] + s))):
                    c.plats.append((lo, box[1], hi, box[3], z + 1.1, z - f.z + 1.1) if f.fy else (box[0], lo, box[2], hi, z + 1.1, z - f.z + 1.1))

    def shaded(self, y0):
        """the pictures of shade on the ground, one for each level piece: x0, y0, x1, y1, height"""
        e = 0.3; u0, v0, u1, v1 = self.p.SIZE; return [(a - 4 if a <= u0 else a + e, y0 + (b - 4 if b <= v0 else b + e), c + 4 if c >= u1 else c - e, y0 + (d + 4 if d >= v1 else d - e), h) for a, b, c, d, h in self.floors()]

    def _solid(self, u, v, deg, s, q):
        a = math.radians(deg); x, y = u + (math.cos(a) * q[0] - math.sin(a) * q[1]) * s, v + (math.sin(a) * q[0] + math.cos(a) * q[1]) * s; self.round(x, y, q[2] * s) if len(q) == 3 else self.box(x, y, q[2] * s, q[3] * s, deg)

    def sights(self):
        for name, u, v, deg, s, solids, lamps in self.p.GREAT:
            z = self.gz(u, self.c.y0 + v); self.put(name, u, v, None, deg, s, big=True); [self._solid(u, v, deg, s, q) for q in solids]; a = math.radians(deg)
            for p, q, up, halo in lamps:
                x, y = u + (math.cos(a) * p - math.sin(a) * q) * s, self.c.y0 + v + (math.sin(a) * p + math.cos(a) * q) * s; self.extra_lamps.append((x, y, z + up * s, halo)); self.lamp((x, y, z + up * s), 0.07)

    def moored(self):
        for name, u, v, deg, z in getattr(self.p, 'MOORED', ()):          # what lies on the water
            self.put(name, u, v, z, deg)

    def clear(self, u, v, r):
        if self.paved_at(u, v, r):
            return False
        y = self.c.y0 + v; P = self.p
        for q in (*self.flights, *self.climbs):
            a, b, c, d = q.box
            if a - r < u < c + r and b - r < v < d + r:
                return False
        if any(a - r < u < c + r and b - r < v < d + r for a, b, c, d, *_ in (*P.WATER, *P.DECKS)) or any(math.hypot(d['x'] + d['fx'] * 4 - u, d['y'] + d['fy'] * 4 - y) < 6.0 + r for d in self.doors.values()):
            return False
        for cx, cy, cr in self.c.circles:
            if (cx - u) ** 2 + (cy - y) ** 2 < (cr + r) ** 2:
                return False
        for x, w_y, w, d, t in self.c.walls:
            dx, dy = u - x, y - w_y; p, q = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
            if abs(p) < w + r and abs(q) < d + r:
                return False
        for h in self.houses:
            a = math.radians(h['face']); dx, dy = u - h['x'], y - h['y']; p, q = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
            if abs(p) < h['w'] / 2 + r and abs(q) < h['d'] / 2 + r:
                return False
        for k, at, a, b, *_ in self.lines:
            if (abs(v - at) < r + 0.6 and a - r < u < b + r) if k == 0 else (abs(u - at) < r + 0.6 and a - r < v < b + r):
                return False
        return True

    def furniture(self):
        """lamps, benches, trees and the small things of each district"""
        P, R = self.p, self.rng; pre = P.PRE; ou, ov = P.OLD
        for name, u, v, deg, s, solid in P.THINGS:
            self.put(name, u, v, None, deg, s)
            if solid:
                self._solid(u, v, deg, 1.0, (0, 0, solid) if not isinstance(solid, tuple) else (0, 0, *solid))
        for q in P.LAMPS:
            self.post(*q)
        for u, v, deg in P.SEATS:
            self.put(pre + 'bench', u, v, None, deg); self.round(u, v, 0.7)
        for a, b, *_, poles in P.ROPES:
            [self.round(q[0], q[1], 0.12) for q in (a, b)] if poles else None
        own = []
        for g in P.GROVES:
            a, b, c, d = g['box']; k = 0
            for _ in range(g['n'] * 9):
                u, v = R.uniform(a, c), R.uniform(b, d)
                if k < g['n'] and not (abs(u) < ou + 6 and v < ov + 6) and self.clear(u, v, g.get('room', 1.4)) and all(math.hypot(t[0] - u, t[1] - self.c.y0 - v) > g['gap'] for t in (*self.trees, *own)):
                    if g.get('model') and k % 4:          # three out of four are this city's own
                        own.append((u, self.c.y0 + v)); self.put(g['model'], u, v, None, R.uniform(0, 360), R.uniform(0.85, 1.15)); self.round(u, v, 0.45)
                    else:
                        self.tree(u, v, R.uniform(*g['h']))
                    k += 1
        for (a, b, c, d), n, kinds in P.SHRUBS:
            for k in range(n):
                u, v = R.uniform(a, c), R.uniform(b, d); nm, s, *solid = kinds[k % len(kinds)]
                if not (abs(u) < ou + 4 and v < ov + 4) and self.clear(u, v, 0.55):
                    self.put(nm, u, v, None, 70 * k, s * R.uniform(0.85, 1.15)); self.round(u, v, solid[0]) if solid else None

    def splash(self, x, y, feet):
        v = y - self.c.y0
        for a, b, c, d, z in self.p.WATER:
            if a < x < c and b < v < d and feet < z - 0.35:
                q = min(self.p.QUAY, key=lambda q: math.hypot(x - min(q[2], max(q[0], x)), v - min(q[3], max(q[1], v)))); u, w = min(q[2] - 0.8, max(q[0] + 0.8, x)), min(q[3] - 0.8, max(q[1] + 0.8, v)); return u, self.c.y0 + w, self.gz(u, self.c.y0 + w)
        return None


class Finery(Dress):
    """puts the new districts up with the models of the city"""
    def pave(self):
        T, b, y0 = self.T, self.b, self.c.y0; f = T.floor
        for s in b.p.STREETS:
            pts = s['p']; k = s['w'] / 8
            for i, (p, q) in enumerate(zip(pts, pts[1:])):
                dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); a = math.degrees(math.atan2(-dx, dy)); n = max(1, round(L / 4)); lift = -0.012 * (i % 2); h = b.gz((p[0] + q[0]) / 2, y0 + (p[1] + q[1]) / 2)
                for (x, y), dg in ((p, a), (q, a + 180)):
                    r = math.radians(dg)
                    for j in range(n):
                        t = (j + 0.5) * L / n; f.put('ket_street_b' if T.rng.random() < 0.16 else 'ket_street', x - math.sin(r) * t, y0 + y + math.cos(r) * t, h + lift, dg, sx=k, sy=L / n / 4.0)
                if i:
                    f.put('ket_middle', p[0], y0 + p[1], h - 0.05, a, min(1.0, s['w'] / 4.6))
        for (x0, v0, x1, v1), name, *more in b.p.SQUARES:
            z = b.gz((x0 + x1) / 2, y0 + (v0 + v1) / 2) if not more else more[0]; nx, ny = max(1, round((x1 - x0) / 4)), max(1, round((v1 - v0) / 4)); sx, sy = (x1 - x0) / nx / 4, (v1 - v0) / ny / 4
            for i in range(nx):
                for j in range(ny):
                    f.put(name, x0 + (i + 0.5) * 4 * sx, y0 + v0 + (j + 0.5) * 4 * sy, z + 0.012, 0, sx=sx, sy=sy)

    def river(self):
        """railings, the walls under them, stairs, bridges, decks and water"""
        b, y0, P = self.b, self.c.y0, self.b.p; T = self.T.things; M = P.PARTS; wall = dict(tint=M['stone'])

        def along(name, k, at, a, e, z, deg, off=0.0, L=3.0, **kw):
            n = max(1, round((e - a) / L)); w = (e - a) / n
            for i in range(n):
                m = a + (i + 0.5) * w; T.put(name, *((m, y0 + at + off) if k == 0 else (at + off, y0 + m)), z, deg, big=True, sx=w / L, **kw)
        for k, at, a, e, hi, lo, face, rail in b.lines:
            side = 1 if face in (180, 90) else -1; drop = hi - lo; z = hi - 0.02
            if rail:
                along(M['rail'], k, at, a, e, hi, 0 if k == 0 else 90)
            while drop > 0.05:                                            # one course of wall under the other
                h = min(drop, 2.7) if drop < 4 else 2.4; along('ket_quay', k, at, a, e, z, face, 0.32 * side, sz=max(0.35, h / 2.36), **wall); z -= h; drop -= h
        for f in (*b.flights, *b.climbs):
            m = max(1, round(f.w / 3)); r = round(f.climb / 2.4); q = f.climb / r / 2.4; sx, sy = -f.fy, f.fx; name, cheek = (M['steps'], M['cheek']) if f in b.climbs else ('ket_steps', 'ket_cheek'); kw = {} if f in b.climbs else wall
            for j in range(r):
                x, y, z = f.u + f.fx * f.long * j / r, f.v + f.fy * f.long * j / r, f.z + f.climb * j / r
                for i in range(m):
                    t = (i + 0.5) * f.w / m - f.w / 2; T.put(name, x + sx * t, y0 + y + sy * t, z, f.way + 180, big=True, sx=f.w / m / 3 * 1.012, sy=q, sz=q, **kw)
                for s in (-1, 1):
                    t = s * (f.w / 2 + 0.24); T.put(cheek, x + sx * t, y0 + y + sy * t, z, f.way + 180, big=True, sy=0.95 * q, sz=q, **kw) if cheek else None
        for s in b.spans:
            T.put(s['model'], s['at'][0], y0 + s['at'][1], s['z'], s['way'] + 180, big=True, **s.get('more', {}))
        for a, c_, d, e, top in P.DECKS:
            nx, ny = max(1, round((d - a) / 3)), max(1, round((e - c_) / 3))
            for i in range(nx):
                for j in range(ny):
                    T.put(M['deck'], a + (i + 0.5) * (d - a) / nx, y0 + c_ + (j + 0.5) * (e - c_) / ny, top, 0, big=True, sx=(d - a) / nx / 3, sy=(e - c_) / ny / 3)
        for k, at, a, e, z, face in b.deck_lines:
            along(M['deckrail'], k, at, a, e, z, 0 if k == 0 else 90)
        for x, v, z in b.deck_posts:
            T.put(M['post'], x, y0 + v, b.gz(x, y0 + v), 0, big=True, sz=z - b.gz(x, y0 + v) - 0.3)
        self.T.lamps += b.extra_lamps
        for a, c_, d, e, z in P.WATER:
            self.stream(a, y0 + c_, d, y0 + e, z)

    def stream(self, x0, a, x1, b, z):
        from .halls_out import water
        if look.ACTIVE:
            n, m = max(2, round((x1 - x0) / 4)) + 1, max(2, round((b - a) / 4)) + 1; xs, ys = np.linspace(x0, x1, n), np.linspace(a, b, m); V = [(x, y, z) for x in xs for y in ys]; F = [t for i in range(n - 1) for j in range(m - 1) for q in (i * m + j,) for t in ((q, q + m, q + m + 1), (q, q + m + 1, q + 1))]
            w = water(self.T.site, V, F, self.b.p.PARTS['water']); w.setShaderInput('skyCol', Vec3(*self.b.p.PARTS['sky'])); w.setShaderInput('sunCol', Vec3(0, 0, 0)); w.setName('river')

    def stand(self):
        T, b = self.T, self.b; pre = b.p.PRE
        for name, x, y, z, deg, s, kw in b.puts:
            T.things.put(name, x, y, z, deg, s, **kw)
        keep = T.things.put                       # the city's own trees know nothing of terraces: they are lifted here
        for x, y, h in b.trees:
            z = b.gz(x, y); T.things.put = (lambda nm, px, py, pz=0.0, *a, **kw: keep(nm, px, py, pz + z, *a, **kw)); T.tree(x, y, h)
        T.things.put = keep; breathe()
        for x, y, z, deg in b.lamp_posts:
            fx, fy = unit(deg); T.things.put(pre + 'lamp', x, y, z + 0.02, deg, 1.0, big=True); q, h = T.lamp_at; T.lamps.append((x + fx * q, y + fy * q, z + h, 1.5))
            if abs(z) < 0.1:
                T.site_pool(x + fx, y + fy, 4.0, 0.10)
        t = getattr(b.p, 'RIDE', {}); rail = t.get('rail')
        for (x0, y0_), (x1, y1_) in zip(t['p'], t['p'][1:]) if rail else ():
            L = math.hypot(x1 - x0, y1_ - y0_); m = max(1, round(L / 2)); a = math.degrees(math.atan2(y1_ - y0_, x1 - x0))
            for i in range(m):
                q = (i + 0.5) / m; T.things.put(rail, x0 + (x1 - x0) * q, self.c.y0 + y0_ + (y1_ - y0_) * q, t.get('lift', 0.075), a, big=True, sx=L / m / 2)

    def doors(self):
        """the places you can go into: a carved name, two lanterns, a sign that swings"""
        from . import halls_art
        from .home import card
        c = self.c; M = self.b.p.PARTS
        for key, d in self.b.doors.items():
            n = c.node.attachNewNode('place-door'); n.setPos(d['x'], d['y'], d['z']); n.setH(d['deg']); up, out, arm = d.get('board', M['board']); tex = halls_art.plaque(c.h, d['name'], d['kind'], 3.0, 0.62)
            assets3d.place(n, 'hall_board', (0, -out, up + 0.3)).setScale(3.2, 1.6, 2.7); card(n, tex, -1.5, 1.5, -0.31, 0.31, Point3(0, -out - 0.14, up + 0.3), 0)
            two = n.attachNewNode('lamps')
            for s in (-1, 1):
                assets3d.place(two, 'hall_lantern', (s * 1.35, -out + 0.2, 2.0))
            two.flattenStrong()
            u, z = arm; assets3d.place(n, 'ket_arm', (u, -out + 0.52, z)); h = n.attachNewNode('swing'); h.setPos(u, -out - 0.73, z + 0.08); assets3d.place(h, b_ if assets3d.load(b_ := self.b.p.PRE + 's_' + d['sign']) is not None else 'ket_s_' + d['sign'], (0, 0, 0), None, 1.25); self.b.signs.append(h)
            self.T.lamps.append((d['x'] + d['fx'] * 0.6, d['y'] + d['fy'] * 0.6, d['z'] + 2.3, 1.7))

    def strings(self):
        T, y0 = self.T, self.c.y0
        for a, b, sag, n, flags, poles in self.b.p.ROPES:
            za, zb = (self.b.gz(q[0], y0 + q[1]) for q in (a, b))
            if poles:
                for q, z in ((a, za), (b, zb)):
                    keep = T.things.put; T.things.put = (lambda nm, px, py, pz=0.0, *r, z=z, **kw: keep(nm, px, py, pz + z, *r, **kw)); T.pole(q[0], y0 + q[1], q[2] + 0.1); T.things.put = keep
            T.wire((a[0], y0 + a[1], za + a[2]), (b[0], y0 + b[1], zb + b[2]), sag, n, flags=flags)
