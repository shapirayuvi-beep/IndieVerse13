"""Genre halls: one building on every genre planet. Small from outside, huge inside.
Each one is a big place to walk around in, with that planet's games on show and a mini-game to play:
  Horror      - The Abandoned House: a whole mansion (foyer with a grand staircase, library, dining room,
                portrait hall, ballroom). Mini-game: Candle Run, light six candles before the ghost catches you.
  PvP         - The Duel Hall: a colosseum under a dusk sky. Mini-game: Target Duel, hit pop-up targets in 30 seconds.
  Open world  - The Explorer's Lodge: a small lodge whose back opens onto a whole valley. Mini-game: Relic Hunt.
  Cozy        - The Kettle Tea House: a covered tea market. Mini-game: Perfect Cup, brew three orders.
  Puzzle      - The Clockwork Observatory: a domed clock hall. Mini-game: Light the Floor, a tile puzzle you walk on.
  Platformer  - The Sky Gym: a tall sky tower. Mini-game: Sky Course, jump up the platforms to the flag.
You walk at normal speed, jump with Space and press E to use things. Coordinates are local to the hall:
the door is at (0, 0) and you look toward +y when you come in. A card or poster with heading H faces
the direction (sin H, -cos H): H=0 faces -y (toward the door), H=180 faces +y, H=90 faces +x, H=-90 faces -x."""
import math
from heapq import nsmallest
import random
import time
import numpy as np
from panda3d.core import Vec3, Vec4, Point3, TransparencyAttrib, Quat
from direct.gui.DirectGui import OnscreenText, DirectFrame, DGG
from . import bigscreens, devgames, look, boards
from .geo import Builder, box, cone, cylinder, blob, octa, torus, disc, rot_x, rot_y, rot_z
from .flight import ripple
from .data import GAMES, GENRES, HALLS
from .stages import GENRE_COL
from .home import card, g_root
from . import halls_art
from .kit import Kit
from . import organic
from . import fine
from . import interiors as inn
from .fourworlds import gear
from .bazaar import arch_wall, awning, window, pool
from .fine import Fine, Glow
from .ahead import Ahead, pause, send_up
from .cities import Chunked, City, CITIES
from direct.gui.DirectGui import OnscreenImage
from panda3d.core import NodePath, TextNode

organic, fine, inn, gear, arch_wall, awning, window, pool = (halls_art.Hush(q) for q in (organic, fine, inn, gear, arch_wall, awning, window, pool))      # silent while a new-look hall is laid out
HALL_POS = Point3(9000, 0, -20000)
SPAWN = (0.0, 2.2)
GOLD = (1.0, 0.82, 0.42)
STEP = 0.5        # how high you can step up without jumping
RAD = 0.3         # your body radius


def _bulb():
    """a round lamp that glows from its middle"""
    from .geo import geodesic
    D, F = geodesic(2); t = (D[:, 2:] * 0.5 + 0.5)
    return organic.Shape(D, F, D, np.clip(np.array([1.0, 0.74, 0.42]) * (1 - t) + np.array([1.0, 0.92, 0.7]) * t, 0, 1))


BULB = _bulb()


def flame(gl, o, s=1.0, col=(1.0, 0.62, 0.22)):
    v, f = octa(0.06 * s, 0.2 * s, 0); gl.add(v, f, col, o=o)
    v, f = octa(0.03 * s, 0.12 * s, 0.04 * s); gl.add(v, f, (1.0, 0.92, 0.6), o=o)


def fmt_time(t):
    t = max(0, int(t)); return f'{t // 60}:{t % 60:02d}'


def facing(a_from, a_to):
    """heading (degrees) for a card at a_from that faces a_to"""
    fx, fy = a_to[0] - a_from[0], a_to[1] - a_from[1]
    return math.degrees(math.atan2(fx, -fy))


class Hall:
    phys = True

    def __init__(self, game, genre):
        self.g = game
        self.genre = genre
        self.name, self.sub = HALLS[genre]
        self.col = GENRE_COL[genre]
        self.root = game.render.attachNewNode('hall-' + genre)
        self.root.setPos(HALL_POS)
        self.root.hide()
        self.t = 0.0
        self.built = None
        self.mg = None
        self.hud = None
        self.city = None        # the finished city, or None
        self.town = None        # the same city, already while it is being built
        self.ahead = None       # the building work done in slices, before and after you come in (ahead.py)
        self.room_ready = False # the hall itself stands (its city may still be missing)
        self.fresh = False      # and nobody has been in it since it was built
        self.gate = None        # halls_art.gate looks for it
        self.stage = None       # halls_art.Stage while the room is being built in the new look
        self.playing = False
        self.screens, self.screens_turn = None, -1          # bigscreens.Screens
        self.outer = None       # for a room in a city: the Hall of that city (cityrooms.Room)
        self.room = self.door = None        # for a city: its cityrooms.Room, and the door to it in the street

    room = door = outer = arena = None          # arena: the round floor of the duel hall; a hall that opens straight onto its city has none
    walls = ()

    # ================================================================ building helpers
    def bx(self, b, x, y, z, sx, sy, sz, col, rz=0.0, jit=0.0):
        if self.stage is not None:                 # nothing to draw, but the dice must fall as before: trees and rocks further on come from the same row of numbers
            if jit:
                self.rng.uniform()
            return
        v, f = box(sx, sy, sz, z)
        b.add(v, f, col, M=rot_z(rz) if rz else None, o=(x, y, 0), jitter=jit, rng=self.rng if jit else None)

    def wall(self, x0, y0, x1, y1, h, col, t=0.4, solid=True, jit=0.0):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        sx, sy = max(abs(x1 - x0), t), max(abs(y1 - y0), t)
        self.bx(self.b, cx, cy, 0, sx, sy, h, col, jit=jit)
        if solid:
            self.rects.append((cx - sx / 2, cy - sy / 2, cx + sx / 2, cy + sy / 2))

    def wall_with_doors(self, axis, at, a0, a1, doors, h, col, door_h=3.2, t=0.4):
        """a straight wall along x (axis='x', y=at) or along y (axis='y', x=at) with door gaps (centre, width)"""
        cuts = sorted((c - w / 2, c + w / 2) for c, w in doors)
        s = a0
        for c0, c1 in cuts + [(a1, a1)]:
            if c0 > s + 0.05:
                if axis == 'x':
                    self.wall(s, at - t / 2, c0, at + t / 2, h, col, t)
                else:
                    self.wall(at - t / 2, s, at + t / 2, c0, h, col, t)
            if c1 > c0:
                if axis == 'x':
                    self.bx(self.b, (c0 + c1) / 2, at, door_h, c1 - c0, t, h - door_h, col)
                else:
                    self.bx(self.b, at, (c0 + c1) / 2, door_h, t, c1 - c0, h - door_h, col)
            s = max(s, c1)

    def plat(self, x, y, sx, sy, top, col, thick=0.4, side=None, b=None):
        b = b or self.b
        self.bx(b, x, y, top - thick, sx, sy, thick, col)
        if side:
            self.bx(b, x, y, top - 0.06, sx + 0.04, sy + 0.04, 0.05, side)
        self.plats.append((x - sx / 2, y - sy / 2, x + sx / 2, y + sy / 2, top, thick))

    def lamp(self, pos, col, k=0.06, flick=False):
        l = [Point3(*pos), col, k, flick]
        self.lamps.append(l)
        return l

    def part(self, name, builder, pos=(0, 0, 0), glow=False):
        if self.stage is not None and not self.playing:            # the new look has its own; the mini-game's pieces are real
            return NodePath(name)
        n = self.node.attachNewNode(builder.node(name)); n.setPos(*pos)
        if glow:
            look.unlit(n)
        return n

    def sign(self, title, sub, x, y, z, h_deg, w=3.0, hgt=0.75, px=(1024, 256), posts=False):
        tex = boards.plaque(g_root(), title, sub, px[0], px[1], False, self.col) if self.stage is None else halls_art.plaque(self, title, sub, w, hgt)
        if self.stage is not None:
            halls_art.sign(self, tex, x, y, z, h_deg, w, hgt, posts)
            if posts:
                a = math.radians(h_deg); self.circles += [(x + math.cos(a) * s * (w / 2 - 0.15) - math.sin(a) * 0.1, y + math.sin(a) * s * (w / 2 - 0.15) + math.cos(a) * 0.1, 0.12) for s in (-1, 1)]
            return
        card(self.node, tex, -w / 2, w / 2, -hgt / 2, hgt / 2, Point3(x, y, z), h_deg)
        a = math.radians(h_deg)
        bx_, by_ = math.cos(a), math.sin(a)          # local x axis of the card
        fx, fy = math.sin(a), -math.cos(a)
        v, f = box(w + 0.16, 0.08, hgt + 0.16, z - hgt / 2 - 0.08); self.b.add(v, f, (0.08, 0.06, 0.1), M=rot_z(a), o=(x - fx * 0.06, y - fy * 0.06, 0))
        if posts:
            for s in (-1, 1):
                px_, py_ = x + bx_ * s * (w / 2 - 0.15) - fx * 0.1, y + by_ * s * (w / 2 - 0.15) - fy * 0.1
                v, f = box(0.12, 0.12, z + hgt / 2); self.b.add(v, f, (0.2, 0.17, 0.2), o=(px_, py_, 0))
                self.circles.append((px_, py_, 0.12))

    def frame(self, b, M, o, w, h, z0, th=0.12, col=GOLD, depth=0.12):
        for (sx, sz, px, pz) in ((w + 2 * th, th, 0, z0 + h), (w + 2 * th, th, 0, z0 - th), (th, h, -w / 2 - th / 2, z0), (th, h, w / 2 + th / 2, z0)):
            v, f = box(sx, depth, sz, pz); b.add(v, f, col, M=M, o=np.asarray(o) + M @ np.array([px, 0, 0]))

    def poster(self, gid, x, y, hdeg, w=2.4, z0=1.0, frame_col=None, back=(0.08, 0.06, 0.1), wall=False):
        """a big framed game cover facing heading hdeg; press E in front of it to open the game"""
        gm = next(g for g in GAMES if g[0] == gid)
        h = w * 1.3
        a = math.radians(hdeg)
        M = rot_z(a)
        f = np.array([math.sin(a), -math.cos(a), 0.0])
        o = np.array([x, y, 0.0])
        fc = frame_col or GOLD
        if not wall:
            v, f2 = box(w + 0.4, 0.12, h + 0.4, z0 - 0.2); self.b.add(v, f2, back, M=M, o=o - f * 0.08)
            for sx in (-w / 2 - 0.12, w / 2 + 0.12):
                v, f2 = box(0.16, 0.16, z0 + h + 0.25); self.b.add(v, f2, fc, M=M, o=o + M @ np.array([sx, 0.12, 0]))
            v, f2 = box(w + 0.8, 0.9, 0.12); self.b.add(v, f2, tuple(c * 0.7 for c in fc), M=M, o=o + M @ np.array([0, 0.1, 0]))
            ca, sa = abs(math.cos(a)), abs(math.sin(a))
            r = (w + 0.6) / 2
            self.rects.append((x - r * ca - 0.35 * sa, y - r * sa - 0.35 * ca, x + r * ca + 0.35 * sa, y + r * sa + 0.35 * ca))
        price = 'Free' if gm[4] == 0 else '$%.2f' % gm[4]
        tex = boards.plaque(g_root(), gm[1][:24], f"{gm[2]}  ·  {price}  ·  {gm[5]} stars", 640, 150, False, self.col) if self.stage is None else halls_art.plaque(self, gm[1][:24], f"{gm[2]}  ·  {price}  ·  {gm[5]} stars", w * 0.92, 0.43)
        if self.stage is not None:
            halls_art.poster(self, gid, tex, x, y, hdeg, w, z0, wall)
        else:
            self._old_poster(gid, tex, M, o, f, w, h, z0, fc, hdeg)
        p = o + f * 1.7
        self.items.append((Point3(p[0], p[1], 1.6), f'Look at {gm[1]}', ('game', gid), 1.9))
        self.lamp((x + f[0] * 2.2, y + f[1] * 2.2, z0 + h * 0.9), (1.0, 0.9, 0.75), 0.06)

    def _old_poster(self, gid, tex, M, o, f, w, h, z0, fc, hdeg):
        self.frame(self.b, M, o + f * 0.02, w, h, z0, 0.13, fc, 0.14)
        v, f2 = box(w + 0.7, 0.03, h + 0.7, z0 - 0.35); self.gl.add(v, f2, tuple(c * 0.3 for c in self.col), M=M, o=o - f * 0.15)
        card(self.node, self.g.world.cover_tex(gid), -w / 2, w / 2, 0, h, Point3(*(o + f * 0.09)), hdeg)
        card(self.node, tex, -w * 0.5, w * 0.5, -0.27, 0.27, Point3(*(o + f * 0.1 + np.array([0, 0, z0 - 0.5]))), hdeg)

    def all_games_board(self, x, y, z, hdeg, posts=False):
        n = len([g for g in GAMES if g[3] == self.genre])
        self.sign(f'All {GENRES[self.genre][0]} games', f'{n} games  ·  press E to browse them all', x, y, z, hdeg, 3.2, 0.8, (900, 220), posts)
        a = math.radians(hdeg); f = (math.sin(a), -math.cos(a))
        self.items.append((Point3(x + f[0] * 1.7, y + f[1] * 1.7, 1.5), f'Browse all {GENRES[self.genre][0]} games', ('genre', self.genre), 2.0))

    def mg_board(self, title, rules, x, y, z, hdeg, start_pos, posts=False):
        self.sign(title.upper(), rules, x, y, z, hdeg, 4.4, 0.95, (1300, 280), posts)
        self.items.append((Point3(*start_pos), f'Play {title}', ('mg', 'start'), 1.9))

    def door_out(self, frame_col, outside):
        inn.way_out(self.k.sub(0, 0.0, 0, rot_z(math.pi)), frame_col, outside)
        self.items.append((Point3(0, 1.0, 1.4), 'Go back outside', ('leave_hall',), 1.6))

    # ================================================================ build
    @property
    def is_city(self):
        """a city under the open sky, not a room"""
        return self.outer is None and self.genre in CITIES

    def build(self):
        """a city, or one room"""
        if self.is_city:
            self._build_town()
        else:
            self._build_room(); self._send_up(self.node)
        self.room_ready = self.fresh = True
        pause()

    # where the gate of each city stands (y); the places of everything in a city count from here
    GATE_Y = {'horror': 144.0, 'pvp': 170.0, 'open': 184.0, 'cozy': 150.0, 'puzzle': 150.0, 'platformer': 140.0}

    def _build_town(self):
        if self.city is not None:                       # you were here a moment ago: it still stands
            return
        self.rects, self.plats, self.items, self.lamps, self.circles, self.springs = [], [], [], [], [], []
        self.spin, self.bob, self.steam, self.guests = [], [], [], []
        self.jump = 7.0 if self.genre == 'platformer' else 6.6
        self.floor_fn = self.mg = self.stage = None; self.playing = False
        self.town = City(self, self.GATE_Y[self.genre])
        self._build_city()
        self.bounds, self.theme = self.city.bounds, self.city.theme

    def _send_up(self, node):
        win = getattr(self.g, 'win', None); send_up(node, win.getGsg() if win is not None else None)

    def _build_city(self):
        """build the city once, then join its walls, lamps and things to do to the hall's"""
        if self.city is None:
            t0 = time.time(); c = self.town
            c.build()
            print('city built', c.name, round(time.time() - t0, 2), 's')
            self._send_up(c.node)
        c = self.town
        from .cityrooms import Door
        door = Door(self); c.items += door.items; c.lamps += door.lamps
        # from here to the end nothing hands the turn back, so the game never sees half of it
        self.walls = list(c.walls); self.rects += c.rects; self.plats += c.plats; self.circles += c.circles; self.items += c.items
        self.lamps += c.lamps; self.springs += c.springs; self.steam += [Vec3(p) for p in c.steam_pts]
        self._index()
        self.city, self.door = c, door
        if not self.g.simple:
            look.mark_unlit(c.node)
        c.node.show()

    def need_city(self):
        """finish the city now, if it is still being built"""
        if self.city is None and self.ahead is not None:
            self.ahead.finish()

    def _build_room(self):
        if self.built:
            self.built.removeNode()
        self.node = self.built = self.root.attachNewNode('room')
        self.rng = np.random.default_rng(sum(map(ord, self.genre)))
        mats = self.genre not in ('puzzle', 'platformer')
        self.b, self.gl = Chunked(lambda: Fine(mats), 16.0), Glow()     # in squares, so the rooms behind you are not drawn
        self.stage, self.playing = None, False
        self.k = Kit(self.b, self.gl, rng=self.rng); self.k.smooth = True; self.k.metal, self.k.glass = Builder(), Builder()
        art = halls_art.ready(self.genre)
        if art:
            halls_art.begin(self)
        self.rects, self.plats, self.items, self.lamps = [], [], [], []
        self.circles, self.springs = [], []
        self.spin, self.bob, self.steam, self.guests = [], [], [], []
        self.bounds = (-8, 0.4, 8, 8)
        self.arena = None
        self.jump = 6.6
        self.floor_fn = None
        self.mg = None
        getattr(self, '_build_' + self.genre)()
        if art:
            halls_art.finish(self); self._index()
            return
        print('hall', self.genre, 'triangles', self.b.tris(), 'glow', self.gl.tris())
        self.node.attachNewNode(self.b.node('hall-lit'))
        look.unlit(self.node.attachNewNode(self.gl.node('hall-glow')))
        if self.k.metal.P or self.k.metal.S:
            n = self.node.attachNewNode(self.k.metal.node('hall-metal')); n.setShaderInput('metal', 0.55); n.setShaderInput('gloss', 0.8)
        if self.k.glass.P or self.k.glass.S:
            look.additive(self.node.attachNewNode(self.k.glass.node('hall-light')))
        del self.b, self.gl, self.k
        self._index()

    # ---------------------------------------------------------------- moving about in the city
    def in_city(self, y=None):
        if self.city is None:
            return False
        if y is None:
            y = self.player().y
        return y > self.city.y0 - 8

    def travel_to(self, x, y, h=0.0):
        from .game import EYE
        g = self.g
        z = self.city.gz(x, y) if self.in_city(y) else (self.floor_fn(x, y) if self.floor_fn else 0.0)
        for (x0, y0, x1, y1, top, th) in self._plats_at(x, y):
            if x0 <= x <= x1 and y0 <= y <= y1 and top < z + 20:
                z = max(z, top)
        g.body.setQuat(g.render, Quat()); g.body.setPos(self.root, Point3(x, y, z + EYE)); g.body.setH(h)
        g.vel = Vec3(0); g.vz = 0.0
        self.apply_theme(self.city.theme if self.in_city(y) else self.theme)

    def arrive(self):
        """just inside the gate of the city, looking down its main street"""
        c = self.city; self.travel_to(0.0, c.y0 + 3.5, 0); n = len(c.found())
        self.g.ui.toast(f'Welcome to {c.name}! {len(c.shrines) - n} hidden games left to find. ' + (f'New games by developers are on the big screens in the {"valley" if self.genre == "open" else "square"}.' if devgames.of_genre(self.genre) else 'Press B for the map.'), 5)
        self.g.particles.burst(self.root, Point3(0, c.y0 + 3.5, 1.5), self.col, 40, 4, 0.8, 0.2, -1)
        if getattr(c, 'range', None) is not None:
            c.range.arrive()

    def the_room(self):
        """the house with the mini-game, from inside; made at the first call"""
        if self.room is None:
            from .cityrooms import Room
            self.room = Room(self)
        return self.room

    def _room_ahead(self, p):
        """build the room a little every frame while you are near its door, so that it opens at once"""
        from .cityrooms import NEAR
        if self.ahead is not None and not self.ahead.done or math.hypot(p.x - self.door.x, p.y - self.door.y) > NEAR:
            return
        r = self.the_room()
        if not r.fresh:
            if r.ahead is None or r.ahead.done:
                r.prebuild()
            r.ahead.step(self.g.AHEAD_SLICE)

    def the_place(self, key):
        """one of the places of a grown city from inside (townrooms.py). Only the last few stay in memory"""
        from .townrooms import Place
        ps = self.__dict__.setdefault('places', {})
        p = ps.pop(key, None) or Place(self, key); ps[key] = p          # the newest last
        for k in list(ps)[:-3]:
            if ps[k] is not self.g.inside:
                q = ps.pop(k); q.unload(); q.root.removeNode()
        return p

    def _place_ahead(self, p):
        """build the place whose door is nearest a little every frame"""
        big = self.city.big
        if big is None or self.ahead is not None and not self.ahead.done:
            return
        d = min(big.doors.values(), key=lambda q: math.hypot(q['x'] - p.x, q['y'] - p.y))
        if math.hypot(d['x'] - p.x, d['y'] - p.y) < 26 and (self.room is None or self.room.fresh or math.hypot(p.x - self.door.x, p.y - self.door.y) > 45):
            r = self.the_place(d['key'])
            if not r.fresh:
                if r.ahead is None or r.ahead.done:
                    r.prebuild()
                r.ahead.step(self.g.AHEAD_SLICE)

    def _district(self, p):
        """walking into a part of the city you were not in just now: its name, once"""
        big = self.city.big
        if big is None:
            return
        d = big.district(p.x, p.y); k = d['key'] if d else None
        if k is None or k == self.__dict__.get('part_now'):
            return
        first = 'part_now' not in self.__dict__; self.part_now = k; seen = self.g.save.d.setdefault('districts', [])
        if k not in seen:
            seen.append(k); self.g.save.write()
        if not first:
            self.g.ui.toast(f"{d['name']}  ·  {d['line']}", 2.6)

    # ---------------------------------------------------------------- a grid so the collision checks stay quick in a big city
    CELL = 8.0

    def _index(self):
        C = self.CELL
        def put(grid, box, item):
            x0, y0, x1, y1 = box
            for i in range(int(math.floor((x0 - 1) / C)), int(math.floor((x1 + 1) / C)) + 1):
                for j in range(int(math.floor((y0 - 1) / C)), int(math.floor((y1 + 1) / C)) + 1):
                    grid.setdefault((i, j), []).append(item)
        self._gr, self._gp, self._gc, self._gw = {}, {}, {}, {}
        for w in self.walls:                                  # blocks at any angle: x, y, half width, half depth, turn
            r = math.hypot(w[2], w[3]); put(self._gw, (w[0] - r, w[1] - r, w[0] + r, w[1] + r), (*w[:4], math.cos(w[4]), math.sin(w[4])))
        for r in self.rects:
            put(self._gr, r, r)
        for p in self.plats:
            put(self._gp, p[:4], p)
        for c in self.circles:
            put(self._gc, (c[0] - c[2], c[1] - c[2], c[0] + c[2], c[1] + c[2]), c)

    def _cell(self, x, y):
        return (int(math.floor(x / self.CELL)), int(math.floor(y / self.CELL)))

    def _plats_at(self, x, y):
        return self._gp.get(self._cell(x, y), ())

    def apply_theme(self, th):
        r = self.root
        r.setShaderInput('sunAmt', th.get('sun', 0.0)); r.setShaderInput('shadowOn', 0.0)
        r.setShaderInput('sunCol', Vec3(*th.get('sun_col', (1.2, 1.1, 1.0))))
        r.setShaderInput('fogDens', th['fog'][0]); r.setShaderInput('fogCol', Vec3(*th['fog'][1]))
        r.setShaderInput('skyCol', Vec3(*th['amb'][0])); r.setShaderInput('bounceCol', Vec3(*th['amb'][1]))
        r.setShaderInput('rimCol', Vec3(*th['amb'][2])); r.setShaderInput('nightAmb', 1.0)
        sd = th.get('sun_dir')
        r.setShaderInput('sunOv', Vec4(sd[0], sd[1], sd[2], 1.0) if sd else Vec4(0, 0, 1, 0))
        self.g.set_sky_color(*th['fog'][1], 1)

    # ---------------------------------------------------------------- HORROR: the mansion
    def _build_horror(self):
        b, gl, rng = self.b, self.gl, self.rng
        H = 6.0
        self.bounds = (-20, 0.4, 20, 44)
        self.theme = dict(fog=(0.013, (0.035, 0.055, 0.06)), amb=((0.4, 0.46, 0.52), (0.22, 0.17, 0.13), (0.2, 0.28, 0.27)), sun=0.0)
        planks = [(0.34, 0.25, 0.18), (0.29, 0.21, 0.15), (0.38, 0.28, 0.2)]
        for y in np.arange(0.18, 44, 0.36):
            x0 = -20.0
            while x0 < 20:
                L = min(20 - x0, rng.uniform(1.6, 3.4))
                broken = rng.random() < 0.02
                self.bx(b, x0 + L / 2, y, -0.2 if broken else -0.1, L - 0.03, 0.345, 0.1, (0.04, 0.03, 0.03) if broken else planks[int(rng.integers(3))], jit=0.12)
                x0 += L
        paper = [(0.2, 0.3, 0.28), (0.25, 0.36, 0.33)]
        wc = (0.17, 0.22, 0.19)
        # outer walls
        self.wall_with_doors('x', 0, -20, 20, [(0, 2.6)], H, wc, 3.2)
        self.wall(-20.2, 0, -19.8, 44, H, wc); self.wall(19.8, 0, 20.2, 44, H, wc); self.wall(-20, 43.8, 20, 44.2, H, wc)
        # inner walls: foyer | library (left) | dining (right) | portrait hall | side passages | ballroom
        self.wall_with_doors('y', -10, 0, 22, [(7, 3.0)], H, wc)
        self.wall_with_doors('y', 10, 0, 22, [(7, 3.0)], H, wc)
        self.wall_with_doors('x', 22, -20, -10, [], H, wc); self.wall_with_doors('x', 22, 10, 20, [], H, wc)
        self.wall_with_doors('x', 14, -10, 10, [(0, 4.0)], H, wc, 4.0)
        self.wall_with_doors('x', 26, -20, 20, [(0, 4.0), (-15, 3.0), (15, 3.0)], H, wc, 4.0)
        self.wall_with_doors('y', -10, 22, 26, [(24, 3.0)], H, wc); self.wall_with_doors('y', 10, 22, 26, [(24, 3.0)], H, wc)
        # wallpaper stripes and wainscot along the long walls
        for (y, x0, x1, s) in ((0.22, -20, 20, 1), (13.78, -10, 10, -1), (14.22, -10, 10, 1), (25.78, -20, 20, -1), (26.22, -20, 20, 1), (43.78, -20, 20, -1)):
            k = 0
            for xx in np.arange(x0, x1, 0.5):
                self.bx(b, xx + 0.25, y, 1.1, 0.5, 0.02, H - 1.1, paper[k % 2], jit=0.06); k += 1
            self.bx(b, (x0 + x1) / 2, y, 0, x1 - x0, 0.06, 1.1, (0.17, 0.11, 0.08))
            self.bx(b, (x0 + x1) / 2, y + s * 0.03, 1.06, x1 - x0, 0.1, 0.08, (0.26, 0.17, 0.1))
        for (x, y0, y1) in ((-19.78, 0, 44), (19.78, 0, 44), (-10.22, 0, 26), (-9.78, 0, 26), (9.78, 0, 26), (10.22, 0, 26)):
            k = 0
            for yy in np.arange(y0, y1, 0.5):
                self.bx(b, x, yy + 0.25, 1.1, 0.02, 0.5, H - 1.1, paper[k % 2], jit=0.06); k += 1
            self.bx(b, x, (y0 + y1) / 2, 0, 0.06, y1 - y0, 1.1, (0.17, 0.11, 0.08))
            self.bx(b, x, (y0 + y1) / 2, 1.06, 0.1, y1 - y0, 0.08, (0.26, 0.17, 0.1))
        for _ in range(50):  # peeling patches
            x = rng.uniform(-19.5, 19.5); y = float(rng.choice([0.26, 25.74, 26.26, 43.74, 13.74, 14.26])); z = rng.uniform(1.5, H - 0.8); w = rng.uniform(0.3, 0.8)
            self.bx(b, x, y, z, w, 0.03, w * 0.7, (0.34, 0.31, 0.24))
        # ceiling with beams
        self.bx(b, 0, 22, H, 40.4, 44.4, 0.3, (0.1, 0.08, 0.08))
        for x in np.arange(-18, 20, 3.0):
            self.bx(b, x, 22, H - 0.35, 0.35, 44, 0.35, (0.16, 0.11, 0.08), jit=0.05)
        # ---- foyer: a grand staircase up to a balcony
        self.door_out((0.3, 0.2, 0.12), (0.1, 0.18, 0.16))
        self.sign(self.name.upper(), f'Horror games  ·  {self.sub}', 0, 0.35, 4.6, 180, 4.6, 0.95)
        dark = (0.22, 0.15, 0.1)
        n = 11
        for side in (-1, 1):
            for i in range(n):
                top = (i + 1) * 3.4 / n
                yy = 4.0 + (i + 0.5) * 7.0 / n
                self.plat(side * 6.5, yy, 2.4, 7.0 / n + 0.02, top, dark, thick=top)
                self.bx(b, side * 7.8, yy, top, 0.07, 0.07, 1.0, (0.18, 0.12, 0.08))
            v, f = box(0.1, 7.6, 0.1, 0); b.add(v, f, (0.26, 0.17, 0.1), M=rot_x(math.atan2(3.4, 7.0)), o=(side * 7.8, 7.5, 2.65))
        self.plat(0, 12.6, 16.0, 2.6, 3.4, dark, thick=0.3)            # balcony across the back of the foyer
        for xx in np.arange(-5.2, 5.3, 0.5):
            self.bx(b, xx, 11.35, 3.4, 0.06, 0.06, 1.0, (0.18, 0.12, 0.08))
        self.bx(b, 0, 11.35, 4.38, 10.6, 0.1, 0.08, (0.26, 0.17, 0.1))
        for xx in (-7.5, 7.5, -3.0, 3.0):
            self.bx(b, xx, 12.4, 0, 0.4, 0.4, 3.1, (0.2, 0.13, 0.09))
            self.circles.append((xx, 12.4, 0.25))
        # moonlit windows on the foyer front wall
        for wx in (-6.5, 6.5):
            window(self.k, wx, 0.3, 1.4, 1.9, 3.0, (0.26, 0.18, 0.12), rot_z(math.pi), inner=(0.55, 0.7, 0.92), outer=(0.2, 0.3, 0.52))
            for k in range(3):
                v, f = box(2.5, 0.08, 0.24, 0); b.add(v, f, (0.3, 0.21, 0.15), M=rot_y(rng.uniform(-0.4, 0.4)), o=(wx, 0.62, 1.8 + k * 0.72))
            for s in (-1, 1):
                inn.curtain(self.k, wx + s * 1.25, 0.55, 0.5, 4.9, 1.3 * s, (0.42, 0.12, 0.14), rot_z(math.pi), seed=int(wx) + s)
            inn.floor_light(self.k, wx, 1.0, 1.8, 6.0, 1.4 if wx < 0 else -1.4, (0.1, 0.15, 0.24))
            self.lamp((wx, 2.5, 2.8), (0.4, 0.55, 0.95), 0.04)
        # the chandelier, fallen in the middle of the foyer
        ck = self.k.sub(1.8, 7.2, 0.3, rot_x(0.2) @ rot_y(-0.1)); mk = inn._to(ck, 'metal')
        mk.ring(0, 0, 0, 1.35, 0.06, inn.BRASS * 0.8, 40, 8); mk.ring(0, 0, 0.5, 0.7, 0.05, inn.BRASS * 0.85, 30, 8)
        ck.shape(organic.turned([(0.05, -0.1), (0.2, 0.1), (0.1, 0.4), (0.24, 0.6), (0.06, 1.0), (0, 1.02)], inn.BRASS * 0.7, 14))
        for i in range(10):
            a = i / 10 * math.tau; c, s = math.cos(a), math.sin(a)
            mk.shape(organic.tube([(c * 0.12, s * 0.12, 0.3), (c * 0.8, s * 0.8, -0.05), (c * 1.35, s * 1.35, 0.1)], 0.03, inn.BRASS * 0.75, n=6, fine=3, tip=False, mat=1.0))
            if i % 3:
                inn.candle_arm(ck, c * 1.35, s * 1.35, 0.14)
            ck.shape(organic.crystal(0.3, 0.07, (0.62, 0.7, 0.8), seed=i), c * 1.0, s * 1.0, -0.2)
        self.circles.append((1.8, 7.2, 1.4))
        # the start lectern for Candle Run, against the foyer's left wall
        self.bx(b, -8.9, 3.0, 0, 0.6, 0.9, 1.1, (0.2, 0.13, 0.09))
        self.bx(b, -8.9, 3.0, 1.1, 0.7, 1.0, 0.08, (0.3, 0.2, 0.12))
        v, f = cylinder(0.05, 0.25, 6, 1.18); b.add(v, f, (0.9, 0.86, 0.75), o=(-8.9, 3.35, 0)); flame(gl, (-8.9, 3.35, 1.43))
        self.lamp((-8.4, 3.0, 1.9), (1.2, 0.6, 0.25), 0.12, True)
        self.circles.append((-8.9, 3.0, 0.55))
        self.mg_board('Candle Run', 'Light six candles before the ghost gets you', -9.74, 3.0, 2.3, 90, (-7.9, 3.0, 1.4))
        # wall sconces so the foyer reads in the dark
        for (sx, sy) in ((-9.7, 10.5), (9.7, 10.5), (9.7, 3.0), (-4.0, 13.7), (4.0, 13.7)):
            sx2, sy2 = (sx - math.copysign(0.14, sx), sy) if abs(sy) < 13 else (sx, sy - 0.14)
            inn.candle_arm(self.k, sx2, sy2, 2.14)
            flame(gl, (sx2, sy2, 2.4), 1.3)
            self.lamp((sx * 0.9, sy if abs(sy) < 13 else sy - 0.9, 2.6), (1.5, 0.82, 0.4), 0.05, True)
        # ---- library (left wing)
        for y in np.arange(1.5, 21.5, 2.2):
            self.bx(b, -19.4, y, 0, 0.7, 2.0, 4.2, (0.22, 0.14, 0.09))
            for zz in (0.5, 1.4, 2.3, 3.2):
                for k in range(9):
                    c = [(0.45, 0.15, 0.12), (0.18, 0.28, 0.2), (0.35, 0.3, 0.18), (0.2, 0.2, 0.32)][int(rng.integers(4))]
                    self.bx(b, -19.05, y - 0.85 + k * 0.2, zz, 0.3, 0.16, rng.uniform(0.5, 0.75), c, jit=0.1)
        self.rects.append((-20, 0.4, -18.9, 21.5))
        self.bx(b, -14.5, 9.0, 0.75, 2.6, 1.3, 0.1, (0.24, 0.15, 0.1))
        for sx in (-1.2, 1.2):
            for sy in (-0.55, 0.55):
                self.bx(b, -14.5 + sx, 9 + sy, 0, 0.12, 0.12, 0.75, (0.18, 0.12, 0.08))
        self.rects.append((-15.8, 8.35, -13.2, 9.65))
        for k in range(5):
            self.bx(b, -15.4 + k * 0.35, 9.0, 0.85, 0.28, 0.4, 0.07 + k * 0.01, (0.6, 0.55, 0.45), jit=0.1)
        for (sx, sy, r) in ((-13.0, 16.0, 0.9), (-16.0, 19.0, 0.7), (-12.5, 3.0, 0.8)):
            inn.dust_sheet(self.k.sub(sx, sy, 0), r, r * 1.35, seed=int(abs(sx * 3)))
            self.circles.append((sx, sy, r))
        inn.armchair(self.k.sub(-13.2, 11.6, 0, rot_z(0.5)), (0.42, 0.16, 0.15)); self.circles.append((-13.2, 11.6, 0.6))
        inn.floor_light(self.k, -14.5, 4.0, 3.0, 9.0, 0.0, (0.09, 0.055, 0.025))
        self.lamp((-14.5, 9.0, 2.6), (1.3, 0.75, 0.38), 0.045, True)
        self.sign('LIBRARY', '', -9.75, 7.0, 3.75, 90, 2.0, 0.5, (700, 175))
        # ---- dining room (right wing)
        self.bx(b, 15.0, 11.0, 0.8, 2.0, 12.0, 0.12, (0.22, 0.14, 0.1))
        self.bx(b, 15.0, 11.0, 0.92, 2.1, 12.1, 0.02, (0.55, 0.53, 0.5), jit=0.1)
        for sy in np.arange(5.6, 16.6, 1.6):
            for sx in (-0.85, 0.85):
                self.bx(b, 15.0 + sx, sy, 0, 0.1, 0.1, 0.8, (0.18, 0.12, 0.08))
            for sx in (-1.6, 1.6):
                self.bx(b, 15 + sx, sy, 0.45, 0.5, 0.5, 0.06, (0.2, 0.13, 0.09))
                self.bx(b, 15 + sx * 1.15, sy, 0.5, 0.06, 0.5, 0.7, (0.2, 0.13, 0.09))
        self.rects.append((13.2, 4.95, 16.8, 17.05))
        for yy in (8.0, 13.0):
            v, f = cylinder(0.05, 0.6, 6, 0.95); b.add(v, f, (0.5, 0.42, 0.25), o=(15, yy, 0))
            for a in (-0.35, 0, 0.35):
                v, f = cylinder(0.035, 0.22, 6, 1.55); b.add(v, f, (0.9, 0.86, 0.75), o=(15 + a, yy, 0))
                flame(gl, (15 + a, yy, 1.79))
            self.lamp((15, yy, 2.2), (1.1, 0.55, 0.22), 0.08, True)
        inn.fireplace(self.k.sub(19.78, 11.0, 0, rot_z(-math.pi / 2)), (0.34, 0.33, 0.36)); self.rects.append((18.7, 9.2, 19.8, 12.8))
        self.lamp((18.2, 11.0, 1.4), (1.5, 0.7, 0.3), 0.05, True)
        self.sign('DINING ROOM', '', 9.75, 7.0, 3.75, -90, 2.4, 0.5, (800, 175))
        # grandfather clocks in the foyer corners
        for (cx, cy) in ((-9.4, 13.4), (9.4, 13.4)):
            self.bx(b, cx, cy, 0, 0.7, 0.45, 2.6, (0.2, 0.12, 0.08))
            v, f = disc(0.26, 16, 2.3, 0.04); gl.add(v, f, (0.75, 0.72, 0.6), M=rot_x(math.pi / 2), o=(cx, cy - 0.24, 0))
            self.circles.append((cx, cy, 0.45))
        # ---- portrait hall: the games hang here, lit by sconces
        games = [g for g in GAMES if g[3] == self.genre]
        for i, gm in enumerate(games[:4]):
            side = -1 if i % 2 == 0 else 1
            y = 16.0 if i < 2 else 20.5
            self.poster(gm[0], side * 9.72, y, 90 if side < 0 else -90, 2.0, 1.2, (0.32, 0.22, 0.12), wall=True)
        self.all_games_board(-6.0, 25.75, 2.3, 0)
        for (x, y) in ((-9.6, 18.25), (9.6, 18.25)):
            v, f = cone(0.12, 0.3, 6, 2.4); b.add(v, f, (0.4, 0.33, 0.2), o=(x, y, 0))
            flame(gl, (x, y, 2.75), 1.3)
            self.lamp((x * 0.84, y, 2.9), (1.5, 0.85, 0.42), 0.04, True)
        self.bx(b, 0, 20, 0.0, 5.0, 11.6, 0.02, (0.32, 0.08, 0.1), jit=0.12)   # runner rug
        # ---- ballroom: dust sheets, a grand piano, the ghost's home
        self.bx(b, 0, 35, 0, 22, 14, 0.02, (0.2, 0.17, 0.14), jit=0.15)
        for (sx, sy, r, sq) in ((-14, 30, 1.0, 0.7), (-12, 40, 0.8, 1.2), (13, 31, 0.9, 0.8), (16, 40, 1.1, 0.6), (-5, 41, 0.7, 1.4)):
            inn.dust_sheet(self.k.sub(sx, sy, 0), r, r * (0.8 + sq * 0.6), seed=int(abs(sx + sy)))
            self.circles.append((sx, sy, r))
        px, py = 8.0, 38.0
        inn.piano(self.k.sub(px, py, 0))
        self.bx(b, px - 1.38, py, 0.82, 0.34, 1.6, 0.1, (0.16, 0.13, 0.15))
        for k in range(14):
            self.bx(b, px - 1.38, py - 0.75 + k * 0.11, 0.92, 0.06, 0.1, 0.04, (0.95, 0.95, 0.9))
        self.circles.append((px, py, 1.45))
        # one chandelier still hangs and burns over the dance floor
        ch = self.k.sub(0, 33.0, 4.6); mc = inn._to(ch, 'metal')
        mc.ring(0, 0, 0, 1.3, 0.05, inn.BRASS * 0.85, 40, 8); mc.cyl(0, 0, 0, 0.03, 4.0, inn.BRASS * 0.6, n=6)
        for i in range(8):
            a = i / 8 * math.tau; c, s = math.cos(a), math.sin(a)
            mc.shape(organic.tube([(0, 0, 0.7), (c * 0.7, s * 0.7, -0.12), (c * 1.3, s * 1.3, 0.02)], 0.025, inn.BRASS * 0.8, n=6, fine=3, tip=False, mat=1.0))
            inn.candle_arm(ch, c * 1.3, s * 1.3, 0.05); flame(gl, (c * 1.3, 33.0 + s * 1.3, 4.95))
        self.lamp((0, 33.0, 3.9), (1.9, 1.15, 0.62), 0.022, True)
        pool(self.k, 0, 33.0, 6.5, (1.0, 0.62, 0.32), 0.12, z=0.04)
        for x in np.arange(-17, 18, 6.8):   # tall windows on the back wall, on both sides of the gate
            if abs(x) < 5:
                continue
            window(self.k, x, 43.7, 0.7, 2.1, 4.4, (0.24, 0.17, 0.12), inner=(0.6, 0.75, 0.95), outer=(0.2, 0.3, 0.52))
            self.bx(b, x, 43.6, 0.7, 0.09, 0.09, 4.3, (0.2, 0.14, 0.1)); self.bx(b, x, 43.6, 3.0, 2.1, 0.09, 0.09, (0.2, 0.14, 0.1))
            for s in (-1, 1):
                inn.curtain(self.k, x + s * 1.35, 43.45, 0.05, 5.5, 1.5 * s, (0.36, 0.12, 0.16), seed=int(x) + s)
            inn.floor_light(self.k, x, 42.8, 2.2, -9.0, 1.2, (0.11, 0.16, 0.25))
            self.lamp((x, 40.5, 3.0), (0.45, 0.6, 1.0), 0.03)
        self.sign('BALLROOM', '', 0, 25.75, 4.6, 0, 2.4, 0.5, (800, 175))
        # cobwebs high in the corners
        for (x, y) in ((-19.8, 0.2), (19.8, 0.2), (-19.8, 43.8), (19.8, 43.8), (-10.2, 0.2), (10.2, 0.2), (-10.2, 25.8), (10.2, 25.8), (-19.8, 25.8), (19.8, 25.8)):
            sx = 1 if x < 0 else -1; sy = 1 if y < 22 else -1
            for k in range(6):
                a = k / 5 * math.pi / 2
                p0 = (x, y, H - 0.05); p1 = (x + sx * math.cos(a) * 1.4, y + sy * math.sin(a) * 1.4, H - 0.08); p2 = (x, y, H - 1.2 + k * 0.18)
                gl.add([p0, p1, (p1[0], p1[1], p1[2] - 0.02)], [(0, 1, 2)], (0.3, 0.32, 0.3), fix=False)
                gl.add([p1, p2, (p2[0], p2[1], p2[2] - 0.02)], [(0, 1, 2)], (0.25, 0.27, 0.25), fix=False)
        self.mg = CandleRun(self, [(-14.5, 9.45, 0.85), (15.0, 16.8, 0.94), (0.0, 12.9, 3.4), (8.7, 36.8, 1.32), (-17.5, 42.5, 0.0), (17.8, 2.2, 0.0)])

    # ---------------------------------------------------------------- PVP: the colosseum
    def _build_pvp(self):
        b, gl, rng = self.b, self.gl, self.rng
        C = (0.0, 30.0); R = 18.0
        self.bounds = (-40, 0.4, 40, 70)
        self.theme = dict(fog=(0.010, (0.36, 0.2, 0.22)), amb=((0.3, 0.22, 0.25), (0.14, 0.09, 0.07), (0.45, 0.22, 0.15)), sun=0.85,
                          sun_col=(1.3, 0.85, 0.6))
        self.arena = (C, R - 0.6)
        stone = (0.45, 0.4, 0.37)
        # the tunnel from the door into the arena
        for y in np.arange(0.5, 13.0, 1.0):
            for x in np.arange(-3.0, 3.1, 1.0):
                self.bx(b, x, y, -0.1, 0.96, 0.96, 0.1, tuple(c * rng.uniform(0.85, 1.1) for c in stone))
        self.wall(-3.8, 0, -3.4, 12.6, 5.0, (0.38, 0.33, 0.31), jit=0.05); self.wall(3.4, 0, 3.8, 12.6, 5.0, (0.38, 0.33, 0.31), jit=0.05)
        self.wall_with_doors('x', 0, -3.8, 3.8, [(0, 2.6)], 5.0, (0.38, 0.33, 0.31), 3.2)
        self.bx(b, 0, 6.3, 5.0, 7.6, 12.6, 0.4, (0.32, 0.28, 0.26))
        for y in (3.0, 7.0, 11.0):
            for sx in (-2.9, 2.9):
                self._brazier(sx, y, small=True)
        for y in (0.9, 4.6, 8.6, 12.3):                                 # carved ribs carry the tunnel's roof
            arch_wall(self.k, 6.78, 4.98, 5.9, 4.7, 0.55, (0.5, 0.43, 0.4), y=y - 0.27, p=9, bevel=0.08, n=15)
        self.door_out((0.42, 0.38, 0.38), (0.9, 0.55, 0.35))
        self.sign(self.name.upper(), f'PvP games  ·  {self.sub}', 0, 0.45, 3.9, 180, 4.4, 0.9)
        # the arena floor: sand with painted rings
        v, f = disc(R + 0.3, 56, 0.0, 0.1); b.add(v, f, (0.74, 0.58, 0.42), o=(C[0], C[1], 0))
        for r, col, z in ((13.5, (0.62, 0.2, 0.16), 0.006), (13.2, (0.74, 0.58, 0.42), 0.008), (5.0, (0.62, 0.2, 0.16), 0.01), (4.7, (0.7, 0.55, 0.4), 0.012)):
            v, f = disc(r, 56, z, 0.004); b.add(v, f, col, o=(C[0], C[1], 0))
        v, f = torus(R, 0.12, 64, 4); gl.add(v, f, (1.0, 0.7, 0.3), o=(C[0], C[1], 0.05), fix=False)
        # the stands: rings of stone tiers rising around the arena, with a red wall in front
        def ring(r0, r1, z0, z1, col, seg=1.6, jit=0.04):
            r = (r0 + r1) / 2; n = int(r * math.tau / seg)
            for i in range(n):
                a = i / n * math.tau
                x, y = C[0] + math.cos(a) * r, C[1] + math.sin(a) * r
                if abs(x) < 4.2 and y < C[1]:
                    continue
                v, f = box(r * math.tau / n + 0.06, r1 - r0, z1 - z0, z0); b.add(v, f, col, M=rot_z(a + math.pi / 2), o=(x, y, 0), jitter=jit, rng=rng)
        ring(R, R + 0.6, 0, 1.4, (0.55, 0.2, 0.17))
        ring(R - 0.08, R + 0.66, 1.4, 1.55, (0.86, 0.66, 0.34)); ring(R - 0.06, R + 0.6, 0, 0.16, (0.4, 0.33, 0.32))
        for k in range(9):
            ring(R + 0.6 + k * 1.3, R + 0.6 + (k + 1) * 1.3, 0, 1.4 + 0.75 * (k + 1), tuple(c * (0.92 + 0.05 * (k % 2)) for c in stone))
        # crowd figures in the stands
        cols = [(0.85, 0.3, 0.25), (0.95, 0.75, 0.35), (0.35, 0.45, 0.8), (0.9, 0.9, 0.85), (0.4, 0.65, 0.4)]
        for k in range(1, 9):
            r = R + 0.6 + k * 1.3 + 0.65
            n = int(r * math.tau / 0.95)
            z = 1.4 + 0.75 * (k + 1)
            for i in range(n):
                a = i / n * math.tau + k * 0.3
                x, y = C[0] + math.cos(a) * r, C[1] + math.sin(a) * r
                if (abs(x) < 4.6 and y < C[1]) or rng.random() < 0.35:
                    continue
                inn.person(b, x, y, z, a, cols[int(rng.integers(5))], [(0.95, 0.78, 0.62), (0.72, 0.5, 0.36), (0.5, 0.34, 0.25)][i % 3], rng.uniform(0.9, 1.12))
        # the gate where the tunnel enters
        for sx in (-4.0, 4.0):
            self.bx(b, sx, 12.6, 0, 1.2, 1.2, 8.5, (0.5, 0.45, 0.42))
        self.bx(b, 0, 12.6, 7.2, 9.2, 1.4, 1.3, (0.5, 0.45, 0.42))
        self.sign('THE ARENA', 'Duels, rivals and glory', 0, 11.85, 7.85, 180, 3.6, 0.8, (900, 220))
        # banners on tall poles around the ring
        for i in range(14):
            a = i / 14 * math.tau + 0.11
            x, y = C[0] + math.cos(a) * (R + 13.5), C[1] + math.sin(a) * (R + 13.5)
            v, f = cylinder(0.15, 15.0, 6); b.add(v, f, (0.3, 0.25, 0.2), o=(x, y, 0))
            v, f = box(1.6, 0.06, 4.0, 9.5); b.add(v, f, (0.62, 0.1, 0.12) if i % 2 else (0.95, 0.75, 0.3), M=rot_z(a + math.pi / 2), o=(x, y, 0))
        # two giant duelist statues on the far side of the arena
        for side in (-1, 1):
            a = math.radians(90 + side * 32)
            sx, sy = C[0] + math.cos(a) * 15.5, C[1] + math.sin(a) * 15.5
            self.bx(b, sx, sy, 0, 2.6, 2.6, 1.6, (0.6, 0.56, 0.5))
            self.bx(b, sx, sy, 1.6, 2.2, 2.2, 0.25, (0.66, 0.6, 0.54))
            inn.duelist(self.k.sub(sx, sy, 1.85, rot_z(-side * 0.35)))
            self.circles.append((sx, sy, 1.5))
        # dusk sky: a big low sun and clouds
        fine.orb(gl, (C[0] - 12, C[1] + 75, 17), 10.0, (1.0, 0.82, 0.52), (1.0, 0.66, 0.4))
        for k in range(13):
            fine.cloud(gl, rng.uniform(-75, 75), rng.uniform(70, 120), rng.uniform(26, 40), rng.uniform(3.5, 6), (0.95, 0.66, 0.55), (0.62, 0.36, 0.42), seed=k, turn=rng.uniform(-0.3, 0.3))
        # braziers around the inside of the ring
        for i in range(8):
            a = i / 8 * math.tau
            x, y = C[0] + math.cos(a) * (R - 1.6), C[1] + math.sin(a) * (R - 1.6)
            if abs(x) < 5 and y < C[1]:
                continue
            self._brazier(x, y)
        # the games on four banners around the front half of the arena
        games = [g for g in GAMES if g[3] == self.genre]
        for i, gm in enumerate(games[:4]):
            a = math.radians((200, 235, 305, 340)[i])
            x, y = C[0] + math.cos(a) * 14.5, C[1] + math.sin(a) * 14.5
            self.poster(gm[0], x, y, facing((x, y), C), 2.6, 1.2, (0.9, 0.7, 0.3), back=(0.45, 0.08, 0.1))
        self.all_games_board(-6.5, 16.5, 2.4, facing((-6.5, 16.5), (0, 8)), posts=True)
        # the duel post in the centre
        self.bx(b, C[0], C[1], 0, 1.6, 1.6, 0.6, (0.5, 0.46, 0.44), jit=0.05)
        inn.sword(self.k.metal and inn._to(self.k, 'metal'), C[0], C[1], 0.5, 1.4)
        self.circles.append((C[0], C[1], 0.9))
        self.mg_board('Target Duel', 'Hit the most targets in 30 seconds',
                      C[0], C[1] + 1.2, 2.7, 0, (C[0], C[1] - 1.9, 1.4))
        self.lamp((C[0], C[1], 6.0), (1.0, 0.7, 0.5), 0.004)
        self.mg = TargetDuel(self, C)

    def _brazier(self, x, y, small=False):
        b, gl = self.b, self.gl
        s = 0.7 if small else 1.0
        inn.brazier(self.k.sub(x, y, 0), s)
        self.lamp((x * (0.75 if small else 1.0), y, 2.4 * s), (0.62, 0.3, 0.13) if small else (1.3, 0.6, 0.25), 0.1 if small else 0.06, True)
        self.circles.append((x, y, 0.5 * s))

    # ---------------------------------------------------------------- OPEN WORLD: the lodge and its valley
    @staticmethod
    def river_x(y):
        return 10 * math.sin(y * 0.06)

    def _hv(self, x, y):
        if y < 9.0:
            return 0.0
        t = min(1.0, (y - 9.0) / 10.0); t = t * t * (3 - 2 * t)
        h = 2.6 * math.sin(x * 0.09 + 1.0) * math.sin(y * 0.07) + 1.4 * math.sin(x * 0.21 - y * 0.13) + 0.8 * math.sin(x * 0.05 + y * 0.11 + 2)
        h += 0.0035 * x * x + max(0.0, y - 70) * 0.5
        h -= 1.8 * math.exp(-((x - self.river_x(y)) ** 2) / 10.0) * min(1.0, max(0.0, (y - 14) / 6))
        return max(h * t, -1.2)

    @staticmethod
    def _valley_paint(x, y, z, up):
        """colour of the valley floor: river bed, grass that yellows with height, rock on the steep parts"""
        g = (1.0 + 0.1 * np.sin(x * 0.45 + y * 0.2) + 0.07 * np.sin(x * 0.17 - y * 0.31))[:, None]
        t = np.clip((z - 1.5) / 4, 0, 1)[:, None]
        c = (np.array([0.3, 0.5, 0.25]) * (1 - t) + np.array([0.46, 0.55, 0.28]) * t) * g
        rock = np.clip((0.88 - up) * 9, 0, 1)[:, None]; bed = np.clip((-0.35 - z) * 3, 0, 1)[:, None]
        c = c * (1 - rock) + np.array([0.5, 0.46, 0.4]) * rock
        return c * (1 - bed) + np.array([0.55, 0.49, 0.36]) * bed

    def _build_open(self):
        b, gl, rng = self.b, self.gl, self.rng
        self.theme = dict(fog=(0.010, (0.75, 0.82, 0.92)), amb=((0.32, 0.37, 0.45), (0.17, 0.17, 0.11), (0.26, 0.28, 0.28)), sun=0.8, sun_col=(1.05, 0.92, 0.72))
        self.floor_fn = self._hv
        self.bounds = (-42, 0.4, 42, 84)
        # ---- the lodge room
        wood = (0.7, 0.55, 0.38)
        for y in np.arange(0.18, 9.0, 0.36):
            x0 = -7.0
            while x0 < 7:
                L = min(7 - x0, rng.uniform(1.4, 3.0))
                self.bx(b, x0 + L / 2, y, -0.1, L - 0.03, 0.345, 0.1, [(0.62, 0.46, 0.3), (0.58, 0.42, 0.27), (0.66, 0.5, 0.33)][int(rng.integers(3))], jit=0.05)
                x0 += L
        self.wall_with_doors('x', 0, -7, 7, [(0, 2.6)], 5.0, wood, 3.2)
        self.wall(-7.2, 0, -6.8, 9.0, 5.0, wood, jit=0.05); self.wall(6.8, 0, 7.2, 9.0, 5.0, wood, jit=0.05)
        for k in range(16):
            for x in (-6.77, 6.77):
                self.bx(b, x, 4.5, k * 0.3, 0.06, 9.0, 0.28, tuple(c * rng.uniform(0.9, 1.08) for c in wood))
        self.bx(b, 0, 4.5, 5.0, 14.4, 9.4, 0.25, (0.5, 0.37, 0.24))
        for x in np.arange(-6, 7, 2.0):
            self.bx(b, x, 4.5, 4.7, 0.3, 9.0, 0.3, (0.38, 0.26, 0.16))
        for x in (-6.8, 6.8):   # the open back: two big timber posts and a beam framing the valley
            self.bx(b, x, 9.0, 0, 0.6, 0.6, 5.2, (0.38, 0.26, 0.16))
        self.bx(b, 0, 9.0, 4.9, 14.2, 0.6, 0.5, (0.38, 0.26, 0.16))
        self.door_out((0.4, 0.28, 0.17), (0.95, 0.85, 0.75))
        self.sign(self.name.upper(), f'Open world games  ·  {self.sub}', 0, 0.35, 4.1, 180, 4.6, 0.95)
        games = [g for g in GAMES if g[3] == self.genre]
        for i, gm in enumerate(games[:4]):
            side = -1 if i % 2 == 0 else 1
            y = 3.0 if i < 2 else 6.6
            self.poster(gm[0], side * 6.68, y, 90 if side < 0 else -90, 1.8, 1.1, (0.4, 0.28, 0.17), wall=True)
        self.all_games_board(0, 8.7, 4.1, 0)
        tx, ty = 0.0, 4.6   # the map table: start of the Relic Hunt
        self.bx(b, tx, ty, 0.8, 2.6, 1.6, 0.12, (0.42, 0.28, 0.17))
        for sx in (-1.15, 1.15):
            for sy in (-0.65, 0.65):
                self.bx(b, tx + sx, ty + sy, 0, 0.12, 0.12, 0.8, (0.35, 0.22, 0.14))
        self.bx(b, tx, ty, 0.92, 2.2, 1.25, 0.02, (0.66, 0.56, 0.4))
        for k in range(7):
            v, f = blob(rng.uniform(0.1, 0.25), 1, seed=k, squash=0.05, z0=0.94); b.add(v, f, (0.5, 0.65, 0.4), o=(tx + rng.uniform(-0.9, 0.9), ty + rng.uniform(-0.45, 0.45), 0))
        v, f = octa(0.07, 0.3, 0.94); gl.add(v, f, (1.0, 0.35, 0.35), o=(tx + 0.5, ty - 0.1, 0))
        self.rects.append((tx - 1.35, ty - 0.85, tx + 1.35, ty + 0.85))
        self.mg_board('Relic Hunt', 'Find the eight relics hidden in the valley',
                      0 if self.stage is None else 4.2, 0.36, 2.6, 180, (tx, ty - 1.5, 1.4))                # beside the door in the new look: its frame is higher
        self.lamp((0, 4.0, 3.6), (0.2, 0.14, 0.08), 0.12)
        for (hx, hy) in ((-4.5, 2.0), (4.5, 2.0), (-4.5, 7.0), (4.5, 7.0)):
            inn.lampshade(self.k, hx, hy, 3.4, 0.34, (1.0, 0.78, 0.45), 1.0)
        # ---- the valley: a height field
        xs = np.arange(-46, 47, 2.0); ys = np.arange(8.0, 89, 2.0)
        Hm = np.array([[self._hv(x, y) for y in ys] for x in xs])
        fine.ground_sheet(b, xs, ys, Hm, self._valley_paint)
        # the river, its stones and two bridges
        fine.stream(gl, [(self.river_x(y), y, -0.55) for y in np.arange(12, 89, 1.5)], 2.7, (0.34, 0.58, 0.7), (0.62, 0.8, 0.86))
        for k in range(28):
            y = rng.uniform(16, 84); x = self.river_x(y) + rng.uniform(-2.8, 2.8)
            self.k.stone(x, y, self._hv(x, y) - 0.05, rng.uniform(0.35, 0.75), (0.58, 0.57, 0.53), seed=k % 6, f=2, squash=0.55)
        for by in (30.0, 62.0):
            rx = self.river_x(by)
            for k in range(9):
                self.bx(b, rx - 4 + k, by, -0.05, 0.95, 2.4, 0.12, (0.55, 0.38, 0.24), jit=0.08)
            for sx in (-4, 4):
                for sy in (-1.2, 1.2):
                    self.bx(b, rx + sx, by + sy, -0.8, 0.15, 0.15, 1.9, (0.4, 0.28, 0.18))
            self.bx(b, rx, by - 1.2, 0.9, 8.2, 0.1, 0.1, (0.4, 0.28, 0.18)); self.bx(b, rx, by + 1.2, 0.9, 8.2, 0.1, 0.1, (0.4, 0.28, 0.18))
            self.plats.append((rx - 4.5, by - 1.2, rx + 4.5, by + 1.2, 0.07, 0.3))
        relics = [(-24, 22), (32, 30), (-30, 68.5), (24, 52), (-6, 82), (14, 44), (-38, 40), (36, 74)]
        # trees, rocks and flowers
        for k in range(120):
            x = rng.uniform(-41, 41); y = rng.uniform(16, 83)
            if abs(x - self.river_x(y)) < 4.5 or any(math.hypot(x - rx, y - ry) < 3.0 for rx, ry in relics) or (abs(x - 32) < 6 and abs(y - 30) < 4) or (abs(x) < 5 and 52 < y < 70):
                continue
            z = self._hv(x, y)
            kind = rng.random()
            if kind < 0.45:
                fine.tree(b, 'fir', x, y, z - 0.15, rng.uniform(4.2, 7.6), k, (0.2, 0.42, 0.29))
                self.circles.append((x, y, 0.35))
            elif kind < 0.75:
                fine.tree(b, 'round', x, y, z - 0.15, rng.uniform(3.4, 5.6), k, [(0.36, 0.56, 0.26), (0.86, 0.52, 0.66), (0.88, 0.68, 0.3)][k % 3])
                self.circles.append((x, y, 0.35))
            elif kind < 0.9:
                r = rng.uniform(0.6, 1.6)
                self.k.stone(x, y, z, r, (0.55, 0.53, 0.5), seed=k % 7, f=3, squash=0.72, moss=(0.36, 0.48, 0.24))
                self.circles.append((x, y, r * 0.8))
            else:
                fine.flowers(b, x, y, self._hv, [(0.95, 0.5, 0.64), (0.98, 0.8, 0.36), (0.7, 0.6, 0.95)][k % 3], k)
        for k in range(260):
            x = rng.uniform(-41, 41); y = rng.uniform(12, 83)
            if abs(x - self.river_x(y)) > 3.6:
                fine.tuft(b, x, y, self._hv(x, y), (0.36, 0.55, 0.26), k)
        # ruins: arches and a broken tower on the hill
        for (ax, ay, rz) in ((-22, 40, 0.3), (-18, 47, -0.2), (24, 52, 0.6)):
            z = self._hv(ax, ay)
            arch_wall(self.k.sub(ax, ay, z - 0.4, rot_z(rz)), 4.9, 5.0, 2.7, 3.9, 1.0, (0.68, 0.63, 0.54), y=-0.5, p=7, bevel=0.14, n=13)
            for sx in (-1.9, 1.9):
                px_, py_ = ax + math.cos(rz) * sx, ay + math.sin(rz) * sx
                self.k.stone(px_ + 0.6 * sx, py_ + 0.9, z, 0.6, (0.66, 0.61, 0.53), seed=int(ax) % 5, f=3, boxy=0.5, moss=(0.36, 0.48, 0.24))
                self.circles.append((px_, py_, 0.65))
        tx2, ty2 = -30.0, 64.0
        z = self._hv(tx2, ty2); tk = self.k.sub(tx2, ty2, z - 0.5); tc = np.array([0.7, 0.64, 0.54])
        tk.shape(organic.made_of(organic.turned([(2.75, 0), (2.4, 1.2), (2.2, 7.4), (2.55, 7.7), (2.55, 8.5), (2.2, 8.5)], [tc * 0.75, tc * 0.95, tc, tc * 1.1, tc * 1.05, tc * 0.6], 26), 0.9))
        tk.shape(organic.turned([(3.1, 8.3), (3.0, 8.55), (1.7, 9.9), (0.5, 11.6), (0, 11.9)], [(0.36, 0.2, 0.17), (0.62, 0.33, 0.26), (0.55, 0.29, 0.24), (0.6, 0.33, 0.27), (0.6, 0.33, 0.27)], 26))
        for a in (3.9, 5.2):
            window(tk, math.cos(a) * 2.25, math.sin(a) * 2.25, 4.6, 0.7, 1.4, (0.6, 0.54, 0.46), rot_z(a + math.pi / 2))
        self.circles.append((tx2, ty2, 2.4))
        # a cave arch in the rocks on the right
        cx, cy = 32.0, 30.0
        z = self._hv(cx, cy)
        for k in range(9):
            a = k / 8 * math.pi
            self.k.stone(cx + math.cos(a) * 3.4, cy, z + math.sin(a) * 3.4, 1.75, (0.5, 0.48, 0.46), seed=k, f=4, squash=0.85, moss=(0.34, 0.46, 0.24))
        for sx in (-3.4, 3.4):
            self.circles.append((cx + sx, cy, 1.3))
        # the waterfall at the far end, mountains and clouds around the valley
        fine.falls(gl, 0.0, 86.6, self._hv(0, 85) - 1, 13.0, 17.0)
        for i in range(30):
            a = i / 30 * math.tau
            fine.peak(gl, math.cos(a) * 100, 42 + math.sin(a) * 92, -3, rng.uniform(19, 28), rng.uniform(20, 38), (0.42, 0.51, 0.65), (0.66, 0.75, 0.85), seed=i, line=0.84)
        for k in range(13):
            fine.cloud(gl, rng.uniform(-75, 75), rng.uniform(30, 120), rng.uniform(30, 44), rng.uniform(3, 5.5), (1.0, 0.99, 0.96), (0.74, 0.8, 0.9), seed=k)
        self.mg = RelicHunt(self, [(x, y, self._hv(x, y)) for x, y in relics])

    # ---------------------------------------------------------------- COZY: the tea market
    def _build_cozy(self):
        b, gl, rng = self.b, self.gl, self.rng
        H = 9.0
        self.bounds = (-24, 0.4, 24, 50)
        self.theme = dict(fog=(0.006, (0.42, 0.28, 0.2)), amb=((0.34, 0.27, 0.22), (0.17, 0.11, 0.08), (0.3, 0.2, 0.12)), sun=0.22, sun_col=(1.2, 0.95, 0.7))
        tiles = [(0.56, 0.36, 0.27), (0.51, 0.33, 0.25), (0.61, 0.41, 0.31)]
        for i, x in enumerate(np.arange(-24, 24, 1.0)):
            for j, y in enumerate(np.arange(0, 50, 1.0)):
                self.bx(b, x + 0.5, y + 0.5, -0.1, 0.96, 0.96, 0.1, tiles[(i * 7 + j * 3) % 3], jit=0.05)
        self.bx(b, 0, 25, -0.16, 48, 50, 0.05, (0.35, 0.25, 0.18))
        cream = (0.88, 0.74, 0.55)
        self.wall_with_doors('x', 0, -24, 24, [(0, 2.6)], H, cream, 3.2)
        self.wall(-24.2, 0, -23.8, 50, H, cream); self.wall(23.8, 0, 24.2, 50, H, cream); self.wall(-24, 49.8, 24, 50.2, H, cream)
        for x in (-23.76, 23.76):
            self.bx(b, x, 25, 0, 0.1, 50, 1.2, (0.42, 0.56, 0.44))
        self.bx(b, 0, 49.76, 0, 48, 0.1, 1.2, (0.42, 0.56, 0.44)); self.bx(b, 0, 0.24, 0, 48, 0.1, 1.2, (0.42, 0.56, 0.44))
        for x in np.arange(-24, 24.1, 4.0):   # the glass roof: green iron frames over warm sky panes
            self.bx(b, x, 25, H, 0.25, 50, 0.3, (0.3, 0.42, 0.34))
        for y in np.arange(0, 50.1, 5.0):
            self.bx(b, 0, y, H, 48, 0.25, 0.3, (0.3, 0.42, 0.34))
        self.bx(gl, 0, 25, H + 0.35, 48, 50, 0.05, (0.8, 0.56, 0.4))
        post = (0.4, 0.26, 0.17)
        for x in (-23.7, 23.7):                    # timber posts and warm round-topped windows along the walls
            for y in np.arange(1.0, 50.0, 8.0):
                self.bx(b, x, y, 0, 0.36, 0.5, H, post)
                if y < 44:
                    window(self.k, math.copysign(23.7, x), y + 4, 2.6, 2.6, 4.2, (0.5, 0.33, 0.21), rot_z(-math.pi / 2 if x > 0 else math.pi / 2), inner=(1.0, 0.8, 0.5), outer=(0.86, 0.45, 0.26))
        for x in np.arange(-24.0, 24.1, 8.0):
            if abs(x) > 3:
                self.bx(b, x, 0.3, 0, 0.5, 0.3, H, post)
            if abs(x) > 9 and abs(x - 14) > 4:
                self.bx(b, x, 49.7, 0, 0.5, 0.3, H, post)
        self.door_out((0.95, 0.75, 0.4), (1.0, 0.85, 0.6))
        self.sign(self.name.upper(), f'Cozy games  ·  {self.sub}', 0, 0.35, 4.6, 180, 4.8, 1.0)
        games = [g for g in GAMES if g[3] == self.genre]
        aw = [(0.9, 0.45, 0.4), (0.45, 0.65, 0.5), (0.95, 0.75, 0.35), (0.6, 0.55, 0.85)]
        for i, gm in enumerate(games[:4]):   # four market stalls, one per game
            side = -1 if i % 2 == 0 else 1
            self._stall(side * 13.0, 12.0 if i < 2 else 25.0, side, aw[i], gm[0])
        self.all_games_board(5.5, 7.0, 2.4, 0, posts=True)
        # the giant teapot fountain in the middle
        fx, fy = 0.0, 18.0
        inn.basin(self.k.sub(fx, fy, 0), 4.0, 0.7, (0.74, 0.62, 0.5))
        self.k.shape(organic.turned([(1.5, 0.4), (1.2, 0.8), (1.5, 1.05), (1.45, 1.12), (0, 1.12)], (0.7, 0.56, 0.44), 28), fx - 0.3, fy, 0)
        inn.teapot(self.k.sub(fx - 0.3, fy, 1.1), 1.85, (0.3, 0.56, 0.54), water=True)
        pool(self.k, fx, fy, 8.5, (1.0, 0.6, 0.3), 0.14, z=0.02)
        self.circles.append((fx, fy, 4.1))
        self.steam.append(Point3(fx + 2.9, fy, 4.0))
        # tea trees in planters
        for (x, y) in ((-6, 31), (6, 31), (-6, 6), (-18, 36), (18, 36), (-18, 4), (18, 4)):
            inn.planter(self.k.sub(x, y, 0), 0.8, 0.9)
            fine.tree(b, 'round', x, y, 0.75, 2.9, int(abs(x) + y), (0.32, 0.5, 0.27))
            self.rects.append((x - 0.8, y - 0.8, x + 0.8, y + 0.8))
        # a reading nook with armchairs by a little fire
        nx, ny = -16.0, 44.0
        for r, c in ((3.4, (0.62, 0.26, 0.24)), (3.05, (0.88, 0.72, 0.5)), (2.8, (0.66, 0.3, 0.27)), (1.5, (0.84, 0.6, 0.38))):
            v, f = disc(r, 32, 0.04 - r * 0.006, 0.02); b.add(v, f, c, o=(nx, ny, 0))
        for a in (0.6, 2.2, 3.8):
            ax, ay = nx + math.cos(a) * 1.9, ny + math.sin(a) * 1.9
            inn.armchair(self.k.sub(ax, ay, 0, rot_z(a - math.pi / 2)), [(0.3, 0.46, 0.44), (0.72, 0.4, 0.28), (0.44, 0.48, 0.28)][int(a)% 3])
            self.circles.append((ax, ay, 0.6))
        inn.fireplace(self.k.sub(nx - 3.0, 49.78, 0), (0.6, 0.5, 0.42))
        pool(self.k, nx, ny, 5.0, (1.0, 0.55, 0.25), 0.16, z=0.03)
        self.lamp((nx - 3.0, 47.5, 1.0), (1.4, 0.7, 0.3), 0.08, True)
        # string lights across the whole market
        cols = [(1.0, 0.86, 0.55), (1.0, 0.65, 0.5), (0.95, 0.95, 0.75)]
        k = 0
        for y in np.arange(3, 48, 5.0):
            for i in range(60):
                t = i / 59; x = -23.5 + 47 * t
                z = H - 1.0 - math.sin(t * math.pi * 3 % math.pi) * 0.8
                if i % 2 == 0:
                    self.k.shape(BULB, x, y, z, k=0.1, glow=True, tint=0.92 + 0.08 * (k % 3))
                k += 1
        for y in (8, 20, 32, 44):
            for x in (-12, 12):
                self.lamp((x, y, H - 3.6), (1.05, 0.68, 0.38), 0.03)
                inn.lampshade(self.k, x, y, H - 3.2, 0.9, (1.0, 0.72, 0.4), 2.6)
                pool(self.k, x, y, 5.0, (1.0, 0.6, 0.3), 0.13, z=0.02)
        # ---- the tea bar at the back: jars, kettle and customers (Perfect Cup)
        by = 41.0
        self.bx(b, 0, by, 0, 14.0, 1.2, 1.05, (0.55, 0.38, 0.25))
        self.bx(b, 0, by, 1.05, 14.3, 1.35, 0.08, (0.9, 0.86, 0.78))
        self.rects.append((-7.1, by - 0.7, 7.1, by + 0.7))
        for z in (2.2, 3.3):
            self.bx(b, 0, 49.6, z, 16.0, 0.5, 0.08, (0.55, 0.38, 0.25))
            for x in np.arange(-7.6, 7.7, 0.45):
                c = [(0.95, 0.6, 0.45), (0.7, 0.85, 0.6), (1.0, 0.85, 0.45), (0.65, 0.7, 0.95), (0.95, 0.75, 0.85)][int(rng.integers(5))]
                h = rng.uniform(0.25, 0.45)
                v, f = cylinder(0.14, h, 8, z + 0.08); b.add(v, f, c, o=(x, 49.6, 0))
        self.sign('THE TEA BAR', 'Brew a perfect cup for each guest', 0, 49.55, 5.0, 0, 4.4, 0.9, (1100, 230))
        self.jar_pos, self.jar_col = {}, {}
        jars = [('Green leaf', (0.55, 0.8, 0.45)), ('Black leaf', (0.4, 0.25, 0.18)), ('Mint', (0.5, 0.95, 0.7)),
                ('Honey', (1.0, 0.78, 0.3)), ('Lemon', (1.0, 0.95, 0.45)), ('Jasmine', (0.98, 0.95, 0.9))]
        for i, (nm, c) in enumerate(jars):
            x = -6.0 + i * 1.6
            inn._to(self.k, 'glass').shape(organic.turned([(0.3, 0), (0.33, 0.08), (0.33, 0.6), (0.28, 0.7)], (0.13, 0.15, 0.16), 18), x, by - 0.2, 1.13)
            self.k.shape(organic.turned([(0.25, 0), (0.29, 0.06), (0.29, 0.42), (0.2, 0.52), (0, 0.55)], [np.multiply(c, 0.6), np.multiply(c, 0.8), np.multiply(c, 0.95), c, c], 16), x, by - 0.2, 1.14)
            v, f = cylinder(0.34, 0.08, 10, 1.83); b.add(v, f, (0.7, 0.5, 0.3), o=(x, by - 0.2, 0))
            tex = boards.plaque(g_root(), nm, '', 420, 120, True)
            card(self.node, tex, -0.6, 0.6, -0.17, 0.17, Point3(x, by - 0.62, 0.72), 0)
            self.items.append((Point3(x, by - 1.5, 1.3), f'Add {nm} to the cup', ('mg', 'add', nm), 0.85))
            self.jar_pos[nm] = (x, by - 0.2, 1.95)
            self.jar_col[nm] = c
        kx, ky = 5.8, by
        self.kettle_pos = (kx, ky, 2.2)
        self.bx(b, kx, ky, 1.13, 0.9, 0.8, 0.12, (0.2, 0.2, 0.22))
        inn.teapot(self.k.sub(kx, ky, 1.25), 0.4, (0.82, 0.46, 0.27))
        self.steam.append(Point3(kx + 0.7, ky, 2.0))
        self.items.append((Point3(kx, ky - 1.5, 1.3), 'Steep the tea at the kettle', ('mg', 'steep'), 0.85))
        self.mg_board('Perfect Cup', 'Brew the tea each guest orders. Press E',
                      -9.4, by - 0.5, 2.5, 0, (-9.4, by - 2.3, 1.4), posts=True)
        self.items.append((Point3(3.9, by - 1.5, 1.3), 'Play Perfect Cup (tea game)', ('mg', 'start'), 0.7))
        self.lamp((0, by - 2.0, 3.5), (1.0, 0.68, 0.42), 0.05)
        for x in (-4.6, 4.6):
            inn.lampshade(self.k, x, by, 3.1, 0.42, (1.0, 0.74, 0.42), 5.2)
        if self.stage is not None:                 # only the new look has posts under its roof and tables between them
            self.cafe = [(-11.0, 35.0), (11.0, 35.0), (-20.0, 18.5), (20.0, 18.5)]; self.circles += [(x, y, 0.65) for x, y in self.cafe] + [(s * 8.5, y, 0.3) for s in (-1, 1) for y in (5.0, 15.0, 25.0, 35.0, 45.0)]
        self.mg = PerfectCup(self, by)

    def _stall(self, x, y, side, col, gid):
        b = self.b
        for (dx, dy) in ((-2.2, -1.4), (2.2, -1.4), (-2.2, 1.4), (2.2, 1.4)):
            self.bx(b, x + dx, y + dy, 0, 0.18, 0.18, 3.4, (0.55, 0.38, 0.25))
        aw = self.k.sub(x, y, 0)
        for turn in (0, math.pi):
            awning(aw.sub(0, 0, 0, rot_z(turn)), 5.0, 4.0, 3.3, 2.0, 9, col, (0.96, 0.9, 0.78), 0.28)
        aw.shape(organic.tube([(-2.6, 0, 4.0), (2.6, 0, 4.0)], 0.07, (0.5, 0.33, 0.2), n=8, tip=False, mat=1.0))
        self.bx(b, x, y, 0.08, 4.5, 0.9, 0.92, (0.5, 0.33, 0.21))
        for q in range(7):
            for s in (-1, 1):
                self.bx(b, x - 1.98 + q * 0.66, y + s * 0.47, 0.12, 0.58, 0.06, 0.8, (0.62, 0.43, 0.27) if q % 2 else (0.57, 0.38, 0.24))
        inn.lampshade(aw, 0, 0, 2.55, 0.3, (1.0, 0.75, 0.42), 1.2)
        pool(self.k, x, y - 1.4, 3.2, (1.0, 0.62, 0.32), 0.14, z=0.02)
        self.bx(b, x, y, 1.0, 4.8, 1.1, 0.08, (0.9, 0.86, 0.78))
        for k in range(8):
            v, f = blob(0.16, 1, seed=k, squash=0.8, z0=1.15); b.add(v, f, [(0.95, 0.5, 0.4), (0.5, 0.75, 0.5), (1.0, 0.8, 0.4)][k % 3], o=(x - 1.9 + k * 0.55, y, 0))
        self.rects.append((x - 2.4, y - 0.6, x + 2.4, y + 0.6))
        # the stall's game hangs on a board beside it, facing the middle aisle
        self.poster(gid, x + side * 3.8, y, 90 if side < 0 else -90, 2.0, 1.0, (0.95, 0.75, 0.4))

    # ---------------------------------------------------------------- PUZZLE: the observatory
    def _build_puzzle(self):
        b, gl, rng = self.b, self.gl, self.rng
        C = (0.0, 26.0); R = 22.0
        self.bounds = (-30, 0.4, 30, 50)
        self.theme = dict(fog=(0.008, (0.04, 0.07, 0.13)), amb=((0.4, 0.46, 0.58), (0.2, 0.17, 0.14), (0.25, 0.42, 0.46)), sun=0.0)
        self.arena = (C, R - 0.7)
        for y in np.arange(0, 5, 1.0):   # entry corridor
            for x in np.arange(-3, 3.1, 1.0):
                self.bx(b, x, y + 0.5, -0.1, 0.96, 0.96, 0.1, [(0.17, 0.34, 0.4), (0.66, 0.6, 0.48)][(int(x + 3) + int(y)) % 2])
        self.wall(-3.4, 0, -3.0, 5.0, 4.5, (0.08, 0.24, 0.27)); self.wall(3.0, 0, 3.4, 5.0, 4.5, (0.08, 0.24, 0.27))
        self.wall_with_doors('x', 0, -3.4, 3.4, [(0, 2.6)], 4.5, (0.08, 0.24, 0.27), 3.2)
        self.bx(b, 0, 2.5, 4.5, 6.8, 5.0, 0.3, (0.05, 0.12, 0.14))
        self.door_out((0.85, 0.65, 0.3), (0.5, 1.0, 0.95))
        self.sign(self.name.upper(), f'Puzzle games  ·  {self.sub}', 0, 0.35, 3.6, 180, 4.4, 0.9)
        cols = [(0.17, 0.34, 0.4), (0.66, 0.6, 0.48)]
        for i, x in enumerate(np.arange(-R, R, 2.0)):
            for j, y in enumerate(np.arange(C[1] - R, C[1] + R, 2.0)):
                if math.hypot(x + 1 - C[0], y + 1 - C[1]) < R + 0.8:
                    self.bx(b, x + 1, y + 1, -0.1, 1.96, 1.96, 0.1, cols[(i + j) % 2])
        n = 56; mk = inn._to(self.k, 'metal')
        for i in range(n):   # round wall with brass ribs, open at the corridor
            a = i / n * math.tau
            x, y = C[0] + math.cos(a) * R, C[1] + math.sin(a) * R
            if abs(x) < 3.4 and y < C[1]:
                continue
            v, f = box(R * math.tau / n + 0.05, 0.5, 9.0); b.add(v, f, (0.13, 0.27, 0.34), M=rot_z(a + math.pi / 2), o=(x, y, 0))
            v, f = box(R * math.tau / n - 0.3, 0.12, 1.0, 0.1); b.add(v, f, (0.3, 0.2, 0.15), M=rot_z(a + math.pi / 2), o=(C[0] + math.cos(a) * (R - 0.28), C[1] + math.sin(a) * (R - 0.28), 0))
            if i % 4 == 0:
                mk.shape(organic.turned([(0.24, 0), (0.24, 0.5), (0.13, 0.62), (0.12, 8.2), (0.26, 8.5), (0.26, 8.9)], inn.BRASS, 10), C[0] + math.cos(a) * (R - 0.36), C[1] + math.sin(a) * (R - 0.36), 0)
            if i % 4 == 2:                               # a small round lamp between the ribs
                self.k.shape(BULB, C[0] + math.cos(a) * (R - 0.5), C[1] + math.sin(a) * (R - 0.5), 2.7, k=0.24, glow=True)
                pool(self.k, C[0] + math.cos(a) * (R - 1.6), C[1] + math.sin(a) * (R - 1.6), 2.4, (1.0, 0.62, 0.3), 0.16, z=0.03)
        for z in (1.2, 8.9):
            mk.ring(C[0], C[1], z, R - 0.32, 0.1, inn.BRASS, 72, 6)
        for _ in range(450):   # the dome of stars
            th = rng.uniform(0, math.tau); ph = rng.uniform(0.05, 1.45)
            p = (C[0] + math.cos(th) * math.cos(ph) * R, C[1] + math.sin(th) * math.cos(ph) * R, 9 + math.sin(ph) * 14)
            v, f = octa(rng.uniform(0.05, 0.14), 0.2, 0); gl.add(v, f, (0.85, 0.95, 1.0), o=p)
        for k in range(7):
            a0 = rng.uniform(0, math.tau)
            pts = [(C[0] + math.cos(a0 + j * 0.15) * (R - 6 - j), C[1] + math.sin(a0 + j * 0.15) * (R - 6 - j), 16 + rng.uniform(-2, 2)) for j in range(4)]
            for p0, p1 in zip(pts, pts[1:]):
                gl.add([p0, p1, (p1[0], p1[1], p1[2] + 0.06)], [(0, 1, 2)], (0.5, 0.8, 0.9), fix=False)
        # a giant clock face on the far wall, with turning hands
        cx, cy, cz = C[0], C[1] + R - 0.55, 5.5
        inn.clock_face(self.k.sub(cx, cy, cz), 3.5)
        for nm, L, sp in (('hour', 1.8, 3.0), ('minute', 2.8, 36.0)):
            hb = Fine(False); v, f = box(0.14, 0.05, L, 0); hb.add(v, f, (0.1, 0.2, 0.22))
            hn = self.part(nm, hb, (cx, cy - 0.2, cz)); self.spin.append((hn, 0, 0, sp))
        self.lamp((cx, cy - 3.0, cz), (1.0, 0.9, 0.7), 0.03)
        # turning gears on the walls
        for (a_deg, gz, r, sp) in ((60, 4.5, 2.0, 18), (74, 7.0, 1.2, -30), (120, 4.5, 2.0, -18), (106, 7.0, 1.2, 30), (20, 5.0, 1.6, 22), (160, 5.0, 1.6, -22),
                                   (-25, 4.0, 1.4, 25), (205, 4.0, 1.4, -25)):
            a = math.radians(a_deg)
            gx, gy = C[0] + math.cos(a) * (R - 0.6), C[1] + math.sin(a) * (R - 0.6)
            gb = Fine(False)
            gear(Kit(gb, gb), r * 1.2, 0.26, inn.BRASS * (1.0 if r > 1.5 else 0.88), teeth=max(10, int(r * 11)), spokes=5 if r > 1.5 else 4)
            holder = self.node.attachNewNode('gear-h'); holder.setPos(gx, gy, gz); holder.setH(math.degrees(a) - 90)
            gn = holder.attachNewNode(gb.node('gear')); gn.setY(-0.25); gn.setShaderInput('metal', 0.5); gn.setShaderInput('gloss', 0.7)
            self.spin.append((gn, 0, 0, sp))
        # the orrery: brass rings and planets turning high above
        ob = Fine(False)
        for (r, tilt) in ((5.0, 0.0), (4.2, 0.5), (3.4, -0.4)):
            v, f = torus(r, 0.09, 56, 8); ob.add(v, f, inn.BRASS, M=rot_x(tilt), fix=False, smooth=True)
        self.k.shape(BULB, C[0], C[1] + 6, 11.0, k=0.95, glow=True)
        orr = self.part('orrery', ob, (C[0], C[1] + 6, 11.0)); orr.setShaderInput('metal', 0.5); orr.setShaderInput('gloss', 0.7); self.spin.append((orr, 8, 0, 0))
        for k, (r, sz, c, sp) in enumerate(((5.0, 0.5, (0.4, 0.8, 0.9), 20), (4.2, 0.4, (0.95, 0.6, 0.75), -28), (3.4, 0.35, (0.95, 0.9, 0.55), 36))):
            pb = Fine(False); v, f = blob(sz, 1, seed=k); pb.add(v, f, c, o=(r, 0, 0))
            pn = self.part('planet', pb, (C[0], C[1] + 6, 11.0)); self.spin.append((pn, sp, 0, 0))
        self.lamp((C[0], C[1] + 6, 9.5), (1.0, 0.85, 0.55), 0.01)
        cc = [(0.25, 0.72, 0.69), (0.96, 0.9, 0.64), (0.92, 0.57, 0.77), (0.36, 0.55, 0.94)]
        for k in range(14):   # floating cubes
            cb = Fine(False); v, f = box(0.5, 0.5, 0.5, -0.25); cb.add(v, f, cc[k % 4])
            a = rng.uniform(0, math.tau); r = rng.uniform(8, 18)
            z = rng.uniform(3.5, 8.0)
            nn = self.part('cube', cb, (C[0] + math.cos(a) * r, C[1] + math.sin(a) * r, z)); nn.setHpr(rng.uniform(0, 90), rng.uniform(0, 90), 0)
            self.spin.append((nn, rng.uniform(20, 50), rng.uniform(10, 30), 0)); self.bob.append((nn, z, 0.3, rng.uniform(0.5, 1.1), k))
        games = [g for g in GAMES if g[3] == self.genre]
        for i, gm in enumerate(games[:4]):
            a = math.radians((200, 235, 305, 340)[i])
            x, y = C[0] + math.cos(a) * 15.5, C[1] + math.sin(a) * 15.5
            self.poster(gm[0], x, y, facing((x, y), C), 2.4, 1.2, (0.85, 0.65, 0.3), back=(0.05, 0.15, 0.17))
        self.all_games_board(-5.0, 8.0, 2.4, facing((-5.0, 8.0), (0, 3)), posts=True)
        # a raised telescope platform with steps
        px, py = -12.0, 37.0
        self.plat(px, py, 5.0, 5.0, 2.4, (0.2, 0.36, 0.42), thick=2.4, side=(0.85, 0.65, 0.3))
        for (sx, sy) in ((-2.3, -2.3), (2.3, -2.3), (-2.3, 2.3), (2.3, 2.3)):
            mk.shape(organic.turned([(0.09, 0), (0.05, 0.12), (0.045, 0.85), (0.1, 0.95), (0.08, 1.05), (0, 1.1)], inn.BRASS, 10), px + sx, py + sy, 2.4)
        for i in range(8):
            top = (i + 1) * 0.3
            self.plat(px + 2.5 + 3.4 - i * 0.42, py, 0.44, 2.0, top, (0.2, 0.36, 0.42), thick=top)
        inn.telescope(self.k.sub(px, py, 2.4, rot_z(-0.9)))
        self.circles.append((px, py, 0.5))
        # Light the Floor: a 4 x 4 tile puzzle in the middle, with a lever to start it
        lx, ly = 6.5, 15.5
        self.bx(b, lx, ly, 0, 1.0, 1.0, 0.3, (0.24, 0.38, 0.44)); self.bx(b, lx, ly, 0.3, 0.8, 0.8, 0.7, (0.2, 0.34, 0.4))
        mk.shape(organic.turned([(0.34, 1.0), (0.34, 1.08), (0.12, 1.16), (0.0, 1.2)], inn.BRASS, 18), lx, ly, 0)
        mk.shape(organic.tube([(0, 0, 1.1), (0.1, -0.06, 1.5), (0.24, -0.14, 1.8)], 0.05, inn.BRASS, n=8, fine=3, tip=False, mat=1.0), lx, ly, 0)
        self.k.shape(organic.moved(BULB, 0.24, -0.14, 1.86, k=0.13), lx, ly, 0, tint=(0.9))
        self.circles.append((lx, ly, 0.6))
        self.mg_board('Light the Floor', 'Step on tiles to light all sixteen', lx, ly + 0.8, 2.6, 0, (lx, ly - 1.3, 1.4))
        for (x, y) in ((-10, 16), (10, 16), (-16, 26), (16, 26), (0, 42), (0, 26)):
            self.lamp((x, y, 4.2), (0.95, 0.66, 0.4) if abs(x) > 5 else (0.4, 0.62, 0.8), 0.05)
        self.extra = []
        if self.stage is not None:                 # only in the new look: desks and globes between the wall and the games
            for nm, a, r in (('clock_desk', 20, 18.6), ('clock_globe', 5, 19.0), ('clock_desk', 158, 18.8), ('clock_globe', 178, 19.0), ('clock_globe', -52, 19.2), ('clock_desk', -128, 19.0), ('clock_globe', 72, 18.4)):
                q = math.radians(a); self.extra.append((nm, C[0] + math.cos(q) * r, C[1] + math.sin(q) * r, a - 90)); self.circles.append((C[0] + math.cos(q) * r, C[1] + math.sin(q) * r, 1.0 if nm == 'clock_desk' else 0.7))
        self.mg = LightFloor(self, (C[0], C[1] - 1.0), 2.6)

    # ---------------------------------------------------------------- PLATFORMER: the sky tower
    def _build_platformer(self):
        b, gl, rng = self.b, self.gl, self.rng
        self.bounds = (-20, 0.4, 20, 40)
        self.theme = dict(fog=(0.004, (0.62, 0.8, 1.0)), amb=((0.36, 0.42, 0.54), (0.18, 0.18, 0.16), (0.28, 0.32, 0.4)), sun=0.9, sun_col=(1.05, 0.96, 0.8), sun_dir=(-0.45, -0.5, 0.74))
        self.jump = 7.0
        cols = [(0.32, 0.45, 0.57), (0.52, 0.5, 0.46)]
        for i, x in enumerate(np.arange(-20, 20, 2.0)):
            for j, y in enumerate(np.arange(0, 40, 2.0)):
                self.bx(b, x + 1, y + 1, -0.1, 1.96, 1.96, 0.1, cols[(i + j) % 2])
        sky = (0.42, 0.56, 0.68)
        self.wall_with_doors('x', 0, -20, 20, [(0, 2.6)], 6.0, sky, 3.2)
        self.wall(-20.2, 0, -19.8, 40, 6.0, sky); self.wall(19.8, 0, 20.2, 40, 6.0, sky); self.wall(-20, 39.8, 20, 40.2, 6.0, sky)
        for x in np.arange(-20, 20.1, 4.0):
            for y in (0.22, 39.78):
                self.bx(b, x, y, 5.6, 0.3, 0.3, 0.4, (1.0, 0.82, 0.3))
        for (x0, y0, x1, y1) in ((-19.7, 1, -19.7, 39), (19.7, 1, 19.7, 39), (-18, 39.7, -4, 39.7), (4, 39.7, 18, 39.7), (-18, 0.4, -4, 0.4), (4, 0.4, 18, 0.4)):   # a bank of cloud along the top of the walls
            n = int(math.hypot(x1 - x0, y1 - y0) / 3.6)
            for q in range(n + 1):
                t = q / n; fine.cloud(gl, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 5.9 + 0.2 * (q % 2), 1.0 + 0.25 * ((q * 7) % 3), (1.0, 0.99, 0.97), (0.74, 0.83, 0.93), seed=q, turn=0 if x0 != x1 else math.pi / 2)
        for k in range(80):   # the walls give way to open sky full of clouds
            a = rng.uniform(0, math.tau); r = rng.uniform(26, 44)
            x, y = math.cos(a) * r, 20 + math.sin(a) * r
            z = rng.uniform(1, 36)
            if k % 2 == 0:
                fine.cloud(gl, x, y, z, rng.uniform(1.6, 3.2), (1.0, 0.99, 0.97), (0.72, 0.82, 0.94), seed=k, turn=a + math.pi / 2)
        self.door_out((1.0, 0.82, 0.3), (1.0, 1.0, 0.9))
        self.sign(self.name.upper(), f'Platformer games  ·  {self.sub}', 0, 0.35, 4.3, 180, 4.4, 0.9)
        games = [g for g in GAMES if g[3] == self.genre]
        bc = [(1.0, 0.78, 0.3), (0.92, 0.45, 0.6), (0.45, 0.75, 0.45), (0.45, 0.6, 1.0)]
        for i, gm in enumerate(games[:4]):   # the games on four giant blocks along the sides
            side = -1 if i % 2 == 0 else 1
            y = 7.0 if i < 2 else 30.0
            x = side * 17.0
            self.bx(b, x, y, 0, 3.4, 4.4, 4.6, tuple(c * 0.86 for c in bc[i])); self.bx(b, x, y, 0, 3.7, 4.7, 0.5, tuple(c * 0.66 for c in bc[i]))
            inn.isle(b, x, y, 4.95, 4.4, seed=i, deep=0.4)
            self.rects.append((x - 1.7, y - 2.2, x + 1.7, y + 2.2))
            self.poster(gm[0], x - side * 1.75, y, 90 if side < 0 else -90, 2.4, 0.8, (1.0, 1.0, 1.0), wall=True)
        self.all_games_board(6.5, 5.0, 2.4, 0, posts=True)
        # the course: platforms spiralling up around the middle to the flag
        cxy = (0.0, 21.0); rr = 9.0
        course = []
        for k in range(19):
            th = -math.pi / 2 + k * 0.42
            course.append((cxy[0] + math.cos(th) * rr, cxy[1] + math.sin(th) * rr, 0.85 + 0.8 * k))
        self.course = course
        pc = [(0.45, 0.8, 0.35), (0.6, 0.4, 0.25)]
        for k, (x, y, top) in enumerate(course):
            s = 3.0 if k in (0, 6, 12, 18) else 2.5
            self.plats.append((x - s / 2, y - s / 2, x + s / 2, y + s / 2, top, 0.35))
            inn.isle(b, x, y, top, s, seed=k, deep=min(2.2, top + 0.1))
            if k % 3 == 1:
                fine.flowers(b, x + s * 0.3, y + s * 0.3, lambda a, c, t=top: t, [(0.95, 0.5, 0.64), (0.98, 0.8, 0.36)][k % 2], k)
            if k in (6, 12):
                v, f = cylinder(0.05, 1.2, 6, top); b.add(v, f, (0.9, 0.9, 0.9), o=(x + 1.0, y, 0))
                v, f = box(0.5, 0.04, 0.35, top + 0.85); gl.add(v, f, (0.4, 1.0, 0.6), o=(x + 1.25, y, 0))
        v, f = cylinder(0.8, 0.4, 16); b.add(v, f, (0.85, 0.85, 0.9), o=(cxy[0], cxy[1], 0))   # the tower's central pole
        for q in range(int((course[-1][2] + 4) / 1.5)):                 # painted in bands, so you can see how high you are
            v, f = cylinder(0.35, 1.5, 18, q * 1.5); b.add(v, f, (0.9, 0.87, 0.8) if q % 2 else [(0.92, 0.5, 0.45), (0.95, 0.74, 0.36), (0.42, 0.62, 0.8)][q // 2 % 3], o=(cxy[0], cxy[1], 0))
        self.circles.append((cxy[0], cxy[1], 0.9))
        fx, fy, ft = course[-1]
        v, f = cylinder(0.07, 3.0, 6, ft); b.add(v, f, (0.95, 0.95, 0.95), o=(fx, fy, 0))
        fb = Fine(False)
        pv = [(0.05, 0, 2.9), (1.4, 0, 2.5), (0.05, 0, 2.1)]
        fb.add(pv, [(0, 1, 2)], (0.93, 0.31, 0.48), fix=False); fb.add(pv, [(2, 1, 0)], (0.93, 0.31, 0.48), fix=False)
        fl = self.part('flag', fb, (fx, fy, ft)); self.spin.append((fl, 40, 0, 0))
        self.flag = (fx, fy, ft)
        # a big spring on the ground that launches you up to the third platform
        sx, sy = course[2][0] * 0.55, course[2][1] * 0.55 + cxy[1] * 0.45
        inn.spring_pad(self.k.sub(sx, sy, 0))
        self.springs.append((sx, sy, 0.8, 0.0, 10.0))
        for k, (x, y, z) in enumerate(((-6, 6, 3.5), (6, 9, 4.2), (14, 33, 6.0), (-16, 34, 8.0))):
            qb = Fine(False)
            v, f = box(1.0, 1.0, 1.0, -0.5); qb.add(v, f, (1.0, 0.78, 0.25))
            v, f = octa(0.2, 0.5, -0.25); qb.add(v, f, (0.9, 0.5, 0.15), M=rot_x(math.pi / 2), o=(0, -0.51, 0))
            n = self.part('qblock', qb, (x, y, z)); self.bob.append((n, z, 0.2, 1.3, k)); self.spin.append((n, 15, 0, 0))
        self.bx(b, -3.0, 6.0, 0, 1.0, 1.0, 1.0, (0.36, 0.55, 0.94)); self.circles.append((-3.0, 6.0, 0.6))
        self.mg_board('Sky Course', 'Jump to the flag and grab the coins',
                      -3.0, 6.8, 2.6, 0, (-3.0, 4.6, 1.4))
        self.lamp((0, 20, 12), (0.3, 0.28, 0.24), 0.004)
        self.extra = []
        if self.stage is not None:                 # only in the new look: scaffolds to stand under, out of the way of the course
            self.extra = [('sky2_scaffold', -18.2, 14.0, 0), ('sky2_scaffold', 18.2, 24.0, 180), ('sky2_scaffold', 11.0, 37.8, 0)]; self.circles += [(x, y, 0.95) for _, x, y, _ in self.extra]
        self.mg = SkyCourse(self)

    # ================================================================ physics
    def ground(self, x, y, feet):
        if self.city is not None and self.in_city(y):
            g = self.city.gz(x, y)
        else:
            g = self.floor_fn(x, y) if self.floor_fn else 0.0
        for (x0, y0, x1, y1, top, th) in self._plats_at(x, y):
            if x0 - 0.1 <= x <= x1 + 0.1 and y0 - 0.1 <= y <= y1 + 0.1 and top <= feet + STEP and top > g:
                g = top
        return g

    def collide(self, x, y, feet=0.0):
        if self.city is not None and self.in_city(y):
            bx0, by0, bx1, by1 = self.city.bounds
            x = max(bx0 + 0.5, min(bx1 - 0.5, x)); y = max(by0, min(by1 - 0.5, y))
            return self._solid(x, y, feet)
        bx0, by0, bx1, by1 = self.bounds
        x = max(bx0 + 0.5, min(bx1 - 0.5, x)); y = max(by0, min(by1 - 0.5, y))
        if self.arena:
            (cx, cy), r = self.arena
            dx, dy = x - cx, y - cy; d = math.hypot(dx, dy)
            in_gate = abs(x) < 3.0 and y < cy
            if d > r and not in_gate:
                x, y = cx + dx / d * r, cy + dy / d * r
        if self.genre == 'open' and y < 9.0:
            x = max(-6.4, min(6.4, x))
        return self._solid(x, y, feet)

    def _solid(self, x, y, feet):
        cell = self._cell(x, y)
        for (x0, y0, x1, y1) in self._gr.get(cell, ()):
            x, y = self._push_rect(x, y, x0, y0, x1, y1)
        for (x0, y0, x1, y1, top, th) in self._gp.get(cell, ()):
            if top > feet + STEP and top - th < feet + 1.75:
                x, y = self._push_rect(x, y, x0, y0, x1, y1)
        for (cx, cy, w, d, ca, sa) in self._gw.get(cell, ()):
            dx, dy = x - cx, y - cy; u, v = dx * ca + dy * sa, dy * ca - dx * sa
            if abs(u) < w + RAD and abs(v) < d + RAD:
                u, v = self._push_rect(u, v, -w, -d, w, d); x, y = cx + u * ca - v * sa, cy + u * sa + v * ca
        for (cx, cy, r) in self._gc.get(cell, ()):
            dx, dy = x - cx, y - cy; d = math.hypot(dx, dy); rr = r + RAD
            if d < rr:
                if d < 1e-4:
                    dx, dy, d = 0, -1, 1
                x, y = cx + dx / d * rr, cy + dy / d * rr
        return x, y

    @staticmethod
    def _push_rect(x, y, x0, y0, x1, y1):
        x0 -= RAD; y0 -= RAD; x1 += RAD; y1 += RAD
        if x0 < x < x1 and y0 < y < y1:
            m = min((x - x0, 0), (x1 - x, 1), (y - y0, 2), (y1 - y, 3))
            if m[1] == 0:
                x = x0
            elif m[1] == 1:
                x = x1
            elif m[1] == 2:
                y = y0
            else:
                y = y1
        return x, y

    def spring_at(self, x, y, feet):
        for (sx, sy, r, top, vz) in self.springs:
            if abs(x - sx) > 3 or abs(y - sy) > 3:
                continue
            if math.hypot(x - sx, y - sy) < r and abs(feet - top) < 0.25:
                return vz
        return None

    # ================================================================ enter / leave / per frame
    def prebuild(self):
        """start building the hall and its city ahead of time; call self.ahead.step() every frame"""
        self.ahead = Ahead(self.build)

    def come(self, seconds):
        """work on the hall for about this long; True once its door can open. The game asks again every frame behind the dark veil, so nothing stops"""
        if self.fresh:
            return True
        if self.ahead is None or self.ahead.done:
            self.prebuild()
        self.ahead.push(seconds, lambda: self.fresh)
        return self.fresh

    def _have(self):
        """make sure the hall stands: use the one built ahead, finish it, or build it now"""
        if not self.fresh:
            if self.ahead is not None and not self.ahead.done and self.room_ready:
                self.ahead.finish()                     # an earlier visit left while the city was still being built, or the next room was half built
            if not self.fresh and (self.ahead is None or self.ahead.done):      # a room that has just been finished is the one to walk into
                self.prebuild()
            t0 = time.time()
            self.ahead.finish(lambda: self.room_ready and self.fresh)
            print('hall', self.genre, 'finished at the door', round(time.time() - t0, 2), 's')
        self.fresh = False

    def enter(self):
        self._have()
        self.root.show()
        r = self.root
        r.setShaderInput('pcenter', Vec3(HALL_POS - Vec3(0, 0, 1e5)))
        self.apply_theme(self.theme)
        self._make_hud()
        self._set_lamps(Vec3(0.0, self.city.y0 + 3.5, 1.7) if self.city is not None else Vec3(SPAWN[0], SPAWN[1], 1.7), 1.0)

    def _make_hud(self):
        if self.hud is None:
            g = self.g
            self.hud_bg = DirectFrame(parent=g.a2dTopCenter, frameColor=(1, 1, 1, 1), frameTexture=g.ui.skin.pill('glass', 1200, 150),
                                      frameSize=(-0.72, 0.72, -0.08, 0.08), pos=(0, 0, -0.37), relief=DGG.FLAT)
            self.hud_bg.setTransparency(TransparencyAttrib.M_alpha)
            self.hud = OnscreenText('', parent=self.hud_bg, pos=(0, 0.012), scale=0.04, fg=(0.98, 0.82, 0.42, 1), font=g.font, mayChange=True)
            self.hud2 = OnscreenText('', parent=self.hud_bg, pos=(0, -0.045), scale=0.031, fg=(0.95, 0.93, 0.98, 1), font=g.font, mayChange=True)
            self.cross = OnscreenText('+', parent=g.aspect2d, pos=(0, -0.018), scale=0.07, fg=(1, 1, 1, 0.9), font=g.font)
            self.meter = DirectFrame(parent=g.aspect2d, frameColor=(0.10, 0.06, 0.045, 0.88), frameSize=(-0.5, 0.5, -0.035, 0.035), pos=(0, 0, -0.45))
            self.meter_ok = DirectFrame(parent=self.meter, frameColor=(0.95, 0.8, 0.3, 0.7), frameSize=(-0.2, 0.2, -0.03, 0.03))
            self.meter_zone = DirectFrame(parent=self.meter, frameColor=(0.35, 0.85, 0.45, 0.95), frameSize=(-0.08, 0.08, -0.03, 0.03))
            self.needle = DirectFrame(parent=self.meter, frameColor=(1, 1, 1, 1), frameSize=(-0.008, 0.008, -0.05, 0.05))
        self.show_hud('', '')
        self.cross.hide(); self.meter.hide()

    def show_hud(self, a, b=''):
        if self.hud is None:
            return
        self.hud.setText(a); self.hud2.setText(b)
        self.hud_bg.show() if a else self.hud_bg.hide()

    def _set_lamps(self, p, fl):
        P = self.root.getPos()
        q = self.__dict__.get('_lamps_at')                      # which six are nearest: looked up again every sixth picture, or after a jump
        if q is None or q[1] <= 0 or q[2] is not self.lamps or q[3] != len(self.lamps) or (q[0] - p).lengthSquared() > 1.0:
            q = self._lamps_at = [Point3(p), 6, self.lamps, len(self.lamps), nsmallest(6, self.lamps, key=lambda l: (l[0] - p).lengthSquared() / max(0.2, sum(l[1])))]
        q[1] -= 1; ls = q[4]
        look.set_lamps(self.root, [(P + l[0], tuple(c * (fl if l[3] else 1.0) for c in l[1]), l[2]) for l in ls])

    def leave(self):
        if self.screens is not None:
            self.screens.letgo()
        if self.mg:
            self.mg.stop(quiet=True)
        if self.city is not None:
            for cg in self.city.games.values():
                if cg.active:
                    cg.stop(quiet=True)
        if self.hud is not None:
            self.show_hud(''); self.cross.hide(); self.meter.hide()
        self.root.hide()

    def unload(self):
        """free the hall and its city from memory (they are built again, in a second or two, on the next visit)"""
        if self.ahead is not None:
            self.ahead.drop(); self.ahead = None
        self.fresh = self.room_ready = False
        if self.room is not None:
            self.room.unload(); self.room.root.removeNode()
        self.room = self.door = None; self.walls = ()
        for q in self.__dict__.pop('places', {}).values():
            q.unload(); q.root.removeNode()
        self.__dict__.pop('part_now', None)
        if self.screens is not None:
            self.screens.remove()
        self.screens, self.screens_turn = None, -1
        if self.town is not None and getattr(self.town, 'close', None) is not None:
            self.town.close.drop()
        if self.city is None and self.town is not None and self.town.node is not None:
            self.town.node.removeNode()                 # half built
        self.town = None
        if self.city is not None:
            for cg in self.city.games.values():
                fr = getattr(cg, 'frame', None)
                if fr is not None:
                    try:
                        fr.destroy()
                    except Exception:
                        pass
            if self.city.node is not None:
                self.city.node.removeNode()
            self.city = None
        if self.built:
            self.built.removeNode()
        self.built = None
        self.rects, self.plats, self.items, self.lamps = [], [], [], []
        self.spin, self.bob, self.steam, self.guests = [], [], [], []          # one node kept from here keeps the whole room in memory (stage R11)

    def player(self):
        """your feet, in hall coordinates"""
        return self.g.body.getPos(self.root) - Vec3(0, 0, 1.7)

    def update(self, dt):
        self.t += dt
        if self.ahead is not None and not self.ahead.done:
            self.ahead.step(self.g.AHEAD_SLICE)         # the city behind the gate is still being built
        p = self.player()
        fl = 1.0 + 0.09 * ripple(self.t)
        self._set_lamps(Vec3(p.x, p.y, p.z + 1.7), fl)
        for n, h, pp, r in self.spin:
            n.setHpr(n.getH() + h * dt, n.getP() + pp * dt, n.getR() + r * dt)
        for n, z, a, sp, ph in self.bob:
            n.setZ(z + a * math.sin(self.t * sp + ph))
        if self.genre == 'horror' and random.random() < dt * 2:
            q = Point3(p.x + random.uniform(-8, 8), p.y + random.uniform(-8, 8), random.uniform(0.3, 1.6))
            self.g.particles.spark(self.root, q, Vec3(random.gauss(0, .1), random.gauss(0, .1), random.uniform(0.1, 0.3)), (0.45, 0.9, 0.55), 3.0, 0.12, 0, 0.2)
        for sp in self.steam:
            if random.random() < dt * 4:
                self.g.particles.spark(self.root, sp + Vec3(random.uniform(-.05, .05), 0, 0), Vec3(random.gauss(0, .06), random.gauss(0, .06), random.uniform(0.4, 0.8)),
                                       (0.92, 0.92, 0.95), 1.8, 0.12, 0, 0.3, 0.15)
        if self.mg:
            self.mg.update(dt, p)
        if self.city is not None:
            self.city.update(dt, p); self._screens(dt, p); self._room_ahead(p); self._place_ahead(p); self._district(p)

    def _screens(self, dt, p):
        """the big screens of games that developers added: put up when you are in the city, and again after the form changed something"""
        turn = self.g.devgames_turn
        if self.screens is not None and self.screens_turn != turn:
            self.screens.remove(); self.screens = None
        if self.screens is None and (self.screens_turn != turn or self.in_city(p.y)):
            self.screens = bigscreens.Screens(self) if devgames.of_genre(self.genre) else None
            self.screens_turn = turn
        if self.screens is not None:
            self.screens.update(dt, p)

    # mini-game routing from the game
    def action(self, args):
        if args[0] == 'life':
            if self.city is not None:
                self.city.life.action(args[1:])
            return
        if args[0] == 'city':
            if self.city is not None and args[1] in self.city.games:
                self.city.games[args[1]].action(args[2:])
            return
        if args[0] == 'start' and self.city is not None:
            for cg in self.city.games.values():
                if cg.active:
                    cg.stop(quiet=True)
        if self.mg:
            self.mg.action(args)

    def _city_user(self):
        if self.city is not None and self.city.games:
            for cg in self.city.games.values():
                if cg.active and cg.captures_use:
                    return cg
        return None

    def wants_use(self):
        return (self.mg is not None and self.mg.active and self.mg.captures_use) or self._city_user() is not None

    def use(self):
        cg = self._city_user()
        if cg is not None:
            cg.click(); return
        if self.mg:
            self.mg.click()

    def reward(self, key, pts, why):
        won = self.g.save.d.setdefault('mg_won', [])
        if key not in won:
            won.append(key); self.g.save.write()
            self.g.add_points(pts, why)

    def best(self, key, val, lower_is_better=True):
        bests = self.g.save.d.setdefault('mg_best', {})
        old = bests.get(key)
        better = old is None or (val < old if lower_is_better else val > old)
        if better:
            bests[key] = val; self.g.save.write()
        return better, bests[key]


# ==================================================================== mini-games
class MiniGame:
    captures_use = False

    def __init__(self, hall):
        self.h = hall
        self.g = hall.g
        hall.playing = True
        self.active = False
        self.clock = 0.0

    def action(self, args):
        if args[0] == 'start':
            self.start()

    def start(self):
        self.active = True; self.clock = 0.0

    def stop(self, quiet=False):
        self.active = False
        if not quiet:
            self.h.show_hud('')

    def click(self):
        pass

    def update(self, dt, p):
        if self.active:
            self.clock += dt


class CandleRun(MiniGame):
    LIMIT = 150.0

    def __init__(self, hall, spots):
        super().__init__(hall)
        self.spots = spots
        self.flames, self.candle_lamps = [], []
        for (x, y, z) in spots:
            v, f = cylinder(0.06, 0.32, 8, z); hall.b.add(v, f, (0.92, 0.88, 0.78), o=(x, y, 0))
            v, f = cylinder(0.14, 0.05, 8, z); hall.b.add(v, f, (0.45, 0.38, 0.22), o=(x, y, 0))
            fb = Fine(False); flame(fb, (0, 0, 0), 1.6)
            n = hall.part('flame', fb, (x, y, z + 0.33), glow=True); n.hide()
            self.flames.append(n)
        gb = Fine(False)
        v, f = blob(0.55, 2, seed=11, squash=1.5, z0=0.2); gb.add(v, f, (0.85, 0.95, 0.9))
        v, f = cone(0.7, 0.9, 10, -0.6, r2=0.5); gb.add(v, f, (0.8, 0.92, 0.88))
        for sx in (-0.18, 0.18):
            v, f = octa(0.09, 0.22, 0.95); gb.add(v, f, (0.05, 0.08, 0.06), o=(sx, -0.48, 0))
        v, f = octa(0.12, 0.18, 0.6); gb.add(v, f, (0.05, 0.08, 0.06), o=(0, -0.5, 0))
        f = halls_art.ghost(hall)
        self.ghost = f or hall.part('ghost', gb, (0, 36, 1.2), glow=True)
        if not f:
            self.ghost.setTransparency(TransparencyAttrib.M_alpha); self.ghost.setColorScale(1, 1, 1, 0.8)
        self.gpos = Vec3(0, 36, 1.2)
        self.lit = [False] * len(spots)

    def start(self):
        super().start()
        self.lit = [False] * len(self.spots)
        for n in self.flames:
            n.hide()
        for l in self.candle_lamps:
            if l in self.h.lamps:
                self.h.lamps.remove(l)
        self.candle_lamps = []
        self.gpos = Vec3(0, 36, 1.2)
        self.g.ui.toast('Candle Run: find and light all six candles. Keep away from the ghost!', 3.5)

    def update(self, dt, p):
        super().update(dt, p)
        t = self.h.t
        if not self.active:
            self.gpos = Vec3(math.cos(t * 0.3) * 8, 35 + math.sin(t * 0.3) * 5, 1.3)
            self.ghost.setPos(self.gpos + Vec3(0, 0, 0.25 * math.sin(t * 2)))
            self.ghost.setH(math.degrees(t * 0.3) + 90)
            return
        to = Vec3(p.x, p.y, p.z + 1.2) - self.gpos
        d = to.length()
        speed = 1.55 + 0.16 * sum(self.lit)
        if d > 0.01:
            self.gpos += to / d * min(d, speed * dt)
        self.ghost.setPos(self.gpos + Vec3(0, 0, 0.2 * math.sin(t * 3)))
        self.ghost.setH(math.degrees(math.atan2(to.x, -to.y)))
        for i, (x, y, z) in enumerate(self.spots):
            if not self.lit[i] and math.hypot(p.x - x, p.y - y) < 1.5 and abs(p.z - z) < 1.7:
                self.lit[i] = True
                self.flames[i].show()
                self.candle_lamps.append(self.h.lamp((x, y, z + 0.8), (1.3, 0.7, 0.3), 0.1, True))
                self.g.particles.burst(self.h.root, Point3(x, y, z + 0.4), (1.0, 0.7, 0.3), 18, 1.5, 0.8, 0.12, 0.5)
                self.g.ui.toast(f'Candle lit  ·  {sum(self.lit)} of {len(self.spots)}', 1.6)
        n = sum(self.lit)
        left = self.LIMIT - self.clock
        if n == len(self.spots):
            self.active = False
            better, best = self.h.best('horror', round(self.clock, 1))
            self.h.show_hud(f'The house is lit!  {fmt_time(self.clock)}', f"Best {fmt_time(best)}{'  ·  new best' if better else ''}")
            self.g.ui.toast('All six candles burn. The ghost fades away... for now.', 3.5)
            self.h.reward('horror', 60, 'Candle Run cleared')
            return
        if d < 1.0 or left <= 0:
            self.active = False
            self.h.show_hud('The ghost caught you!' if d < 1.0 else 'Time is up, the candles went out...', 'Go back to the lectern in the hall to try again')
            self.g.particles.burst(self.h.root, Point3(p.x, p.y, p.z + 1.2), (0.6, 1.0, 0.7), 40, 3, 1.0, 0.2, 0.6)
            self.gpos = Vec3(0, 36, 1.2)
            return
        self.h.show_hud(f'Candle Run  ·  {n} of {len(self.spots)} candles  ·  {fmt_time(left)}', f'The ghost is {d:.0f} m away')


class TargetDuel(MiniGame):
    captures_use = True
    LIMIT = 30.0

    def __init__(self, hall, centre):
        super().__init__(hall)
        self.c = centre
        self.targets = []
        self.score = 0
        self.spawn_t = 0.0

    def _make_target(self):
        tb = Fine(False)
        for k, (r, col) in enumerate(((0.75, (0.95, 0.95, 0.92)), (0.58, (0.85, 0.15, 0.15)), (0.4, (0.95, 0.95, 0.92)), (0.22, (0.85, 0.15, 0.15)))):
            v, f = cylinder(r, 0.06, 20, -0.03 + k * 0.014); tb.add(v, f, col, M=rot_x(math.pi / 2))
        v, f = box(0.08, 0.08, 1.2, -1.95); tb.add(v, f, (0.4, 0.3, 0.2))
        n = self.h.part('target', tb, (0, 0, 0), glow=True)
        p = self.h.player()
        for _ in range(10):
            a = random.uniform(0, math.tau); r = random.uniform(7.0, 15.0)
            pos = Point3(self.c[0] + math.cos(a) * r, self.c[1] + math.sin(a) * r, random.uniform(1.4, 4.2))
            if (pos - Point3(p.x, p.y, pos.z)).length() > 4.0:
                break
        n.setPos(pos)
        n.setH(math.degrees(math.atan2(p.x - pos.x, -(p.y - pos.y))))
        n.setScale(0.01)
        self.targets.append([n, pos, 0.0])

    def start(self):
        if self.active:
            return
        super().start()
        self.score = 0; self.spawn_t = 0.0
        for t in self.targets:
            t[0].removeNode()
        self.targets = []
        self.h.cross.show()
        self.g.ui.toast('Target Duel: aim with the dot, click or press E to hit!', 3)

    def stop(self, quiet=False):
        super().stop(quiet)
        for t in self.targets:
            t[0].removeNode()
        self.targets = []
        if self.h.hud is not None:
            self.h.cross.hide()

    def click(self):
        if not self.active:
            return
        cam = self.g.camera
        o = cam.getPos(self.h.root); fwd = cam.getQuat(self.h.root).getForward()
        best = None
        for t in self.targets:
            to = t[1] - o; d = to.length()
            ang = math.acos(max(-1, min(1, fwd.dot(to / d))))
            if ang < math.atan(0.8 / d) + 0.02 and (best is None or d < best[1]):
                best = (t, d)
        if best:
            t = best[0]
            self.score += 1
            self.g.particles.burst(self.h.root, t[1], (1.0, 0.5, 0.3), 30, 4, 0.7, 0.18, -3)
            t[0].removeNode(); self.targets.remove(t)
        else:
            self.g.particles.burst(self.h.root, o + fwd * 4, (0.9, 0.9, 0.9), 6, 1, 0.3, 0.08, 0)

    def update(self, dt, p):
        super().update(dt, p)
        if not self.active:
            return
        self.spawn_t -= dt
        if self.spawn_t <= 0 and len(self.targets) < 3:
            self._make_target(); self.spawn_t = random.uniform(0.5, 1.1)
        for t in list(self.targets):
            t[2] += dt
            s = min(1.0, t[2] * 5)
            if t[2] > 3.2:
                s = max(0.0, 1 - (t[2] - 3.2) * 5)
            t[0].setScale(max(0.01, s))
            if t[2] > 3.4:
                t[0].removeNode(); self.targets.remove(t)
        left = self.LIMIT - self.clock
        if left <= 0:
            self.stop(quiet=True)
            better, best = self.h.best('pvp', self.score, lower_is_better=False)
            self.h.show_hud(f'Time! You hit {self.score} targets', f"Best {best}{'  ·  new best' if better else ''}  ·  hit 12 for a reward")
            if self.score >= 12:
                self.h.reward('pvp', 60, 'Target Duel champion')
            return
        self.h.show_hud(f'Target Duel  ·  {self.score} hits  ·  {left:.0f}s', 'Aim with the dot in the middle, click or press E')


class RelicHunt(MiniGame):
    def __init__(self, hall, spots):
        super().__init__(hall)
        self.spots = spots
        self.nodes = []
        for k, (x, y, z) in enumerate(spots):
            hall.bx(hall.b, x, y, z - 0.4, 0.9, 0.9, 0.75, (0.6, 0.58, 0.52))
            rb = Fine(False)
            v, f = octa(0.3, 0.9, -0.45); rb.add(v, f, (0.7, 1.0, 0.95) if k % 2 else (1.0, 0.85, 0.5))
            v, f = torus(0.45, 0.03, 16, 4); rb.add(v, f, (1.0, 0.85, 0.5), fix=False)
            n = hall.part('relic', rb, (x, y, z + 1.1), glow=True)
            hall.spin.append((n, 60, 0, 0)); hall.bob.append((n, z + 1.1, 0.15, 1.5, k))
            hall.circles.append((x, y, 0.5))
            self.nodes.append(n)
        self.found = [False] * len(spots)

    def start(self):
        super().start()
        self.found = [False] * len(self.spots)
        for n in self.nodes:
            n.show()
        self.g.ui.toast('Relic Hunt: eight relics are hidden in the valley. Off you go!', 3)

    def update(self, dt, p):
        super().update(dt, p)
        if not self.active:
            return
        best = None
        for i, (x, y, z) in enumerate(self.spots):
            if self.found[i]:
                continue
            d = math.hypot(p.x - x, p.y - y)
            if d < 1.9:
                self.found[i] = True; self.nodes[i].hide()
                self.g.particles.burst(self.h.root, Point3(x, y, z + 1.1), (1.0, 0.9, 0.5), 40, 3, 1.0, 0.18, -1)
                self.g.ui.toast(f'Relic found  ·  {sum(self.found)} of {len(self.spots)}', 1.8)
                continue
            if best is None or d < best[0]:
                best = (d, x, y)
        n = sum(self.found)
        if n == len(self.spots):
            self.active = False
            better, b = self.h.best('open', round(self.clock, 1))
            self.h.show_hud(f'All eight relics found in {fmt_time(self.clock)}!', f"Best {fmt_time(b)}{'  ·  new best' if better else ''}")
            self.h.reward('open', 60, 'Relic Hunt complete')
            return
        d, x, y = best
        fwd = self.g.body.getQuat(self.h.root).getForward()
        ang = math.degrees(math.atan2(x - p.x, y - p.y) - math.atan2(fwd.x, fwd.y))
        ang = (ang + 180) % 360 - 180
        where = 'straight ahead' if abs(ang) < 25 else ('behind you' if abs(ang) > 140 else ('to your right' if ang > 0 else 'to your left'))
        warm = 'Burning hot!' if d < 8 else ('Warm' if d < 20 else 'Cold')
        self.h.show_hud(f'Relic Hunt  ·  {n} of {len(self.spots)} found  ·  {fmt_time(self.clock)}', f'Nearest relic: {d:.0f} m {where}  ·  {warm}')


class PerfectCup(MiniGame):
    """Perfect Cup: three guests at the tea bar each order a tea. A recipe card on the left of the screen shows the
    order and what is in the cup, a golden arrow floats over the jar (or the kettle) you need next, each guest says
    what they want in a speech bubble, and the steeping meter says when the tea is just right."""
    RECIPES = [('Mint green tea', ('Green leaf', 'Mint')), ('Honey black tea', ('Black leaf', 'Honey')), ('Jasmine green tea', ('Green leaf', 'Jasmine')),
               ('Lemon black tea', ('Black leaf', 'Lemon')), ('Honey mint tisane', ('Mint', 'Honey')), ('Jasmine lemon tea', ('Jasmine', 'Lemon'))]
    GUESTS = ['Fern the fox', 'Bramble the bear', 'Pip the rabbit']
    SAYS = ['{t}, please!', 'Could I have a {t}?', 'One {t} for me, please!']
    CUP = (3.9, -0.35)

    def __init__(self, hall, bar_y):
        super().__init__(hall)
        self.by = bar_y
        cols = [(0.95, 0.55, 0.3), (0.55, 0.4, 0.3), (0.95, 0.95, 0.92)]
        self.guests = []
        for k in range(3):   # three little guests waiting in front of the bar
            gb = Fine(False)
            v, f = blob(0.45, 1, seed=k, squash=1.2, z0=0.5); gb.add(v, f, cols[k])
            v, f = blob(0.32, 1, seed=k + 3, z0=1.45); gb.add(v, f, cols[k])
            for sx in (-0.15, 0.15):
                v, f = cone(0.1, 0.3 if k != 2 else 0.5, 4, 1.65); gb.add(v, f, cols[k], o=(sx, 0, 0))
                v, f = octa(0.04, 0.08, 1.52); gb.add(v, f, (0.05, 0.05, 0.05), o=(sx * 0.7, -0.29, 0))
            v, f = octa(0.05, 0.06, 1.42); gb.add(v, f, (0.2, 0.1, 0.1), o=(0, -0.32, 0))
            gx = -3.5 + k * 3.5
            n = halls_art.guest(hall, k, gx, bar_y - 3.4) or hall.part('guest', gb, (gx, bar_y - 3.4, 0))
            self.guests.append(n)
            hall.circles.append((gx, bar_y - 3.4, 0.5))
        # the cup on the bar, which fills as you add things
        cx, cy = self.CUP
        cb = Fine(False)
        k = Kit(cb, cb)
        k.lathe(0, 0, 0, [(0.16, 0.0), (0.2, 0.05), (0.26, 0.3), (0.27, 0.34)], (0.97, 0.95, 0.92), n=16)
        k.ring(0.3, 0, 0.18, 0.08, 0.025, (0.97, 0.95, 0.92), R=rot_x(math.pi / 2))
        k.cyl(0, 0, -0.02, 0.34, 0.03, (0.97, 0.95, 0.92), n=16)
        self.cup_node = hall.part('cup', cb, (cx, bar_y + cy, 1.13))
        lb = Fine(False); v, f = cylinder(0.235, 1.0, 14); lb.add(v, f, (1, 1, 1))
        self.liquid = hall.part('tea', lb, (cx, bar_y + cy, 1.16), glow=True); self.liquid.setSz(0.01); self.liquid.hide()
        # the golden arrow that shows where to go next
        ab = Fine(False); k = Kit(ab, ab)
        v, f = cone(0.24, 0.5, 4, 0.0); ab.add(v, f, (1.0, 0.82, 0.3), M=rot_x(math.pi))
        v, f = box(0.12, 0.12, 0.4, 0.0); ab.add(v, f, (1.0, 0.9, 0.5))
        k.ring(0, 0, -0.9, 0.35, 0.04, (1.0, 0.9, 0.5), n=20)
        self.arrow = hall.part('arrow', ab, (0, 0, 0), glow=True); self.arrow.hide()
        self.bubble = None
        self.card = None
        self.cup = []
        self.stage = 'idle'
        self.order = 0
        self.stars = 0
        self.cup_stars = []
        self.needle = 0.0
        self.orders = []
        self.hop = [0.0, 0.0, 0.0]
        self.wait = 0.0

    @property
    def captures_use(self):
        return self.active and self.stage == 'steeping'

    # ------------------------------------------------------------ starting
    def start(self):
        if self.active:
            self.g.ui.toast('You are already brewing. Follow the golden arrow!', 2.2)
            return
        self.g._panel('Perfect Cup', 'Three guests are waiting at the tea bar. Brew each one the tea they ordered.',
                      body='1.  Read the order on your recipe card (left of the screen) or in the guest\'s speech bubble.\n\n'
                           '2.  Walk to the jars behind the bar and press E on the two right ones. The golden arrow shows you which.\n\n'
                           '3.  Go to the kettle and press E to steep the tea.\n\n'
                           '4.  Press E again when the moving needle is in the green part. Green = perfect, 3 stars.\n\n'
                           'Three cups, up to 9 stars. Get 7 or more for a bonus.',
                      buttons=[('Start brewing!', self._go, True), ('Not now', self.g.ui.close, False)], kind='home')

    def _go(self):
        self.g.ui.close()
        super().start()
        self.orders = random.sample(self.RECIPES, 3)
        self.order = 0; self.stars = 0; self.cup_stars = []; self.cup = []; self.stage = 'mixing'; self.wait = 0.0
        self._make_card()
        self.card.show(); self.arrow.show()
        self._new_order()

    def _new_order(self):
        name, need = self.orders[self.order]
        self.cup = []; self.stage = 'mixing'
        self.liquid.hide(); self.liquid.setSz(0.01)
        if self.bubble is not None:
            self.bubble.removeNode()
        say = self.SAYS[self.order].format(t=name.lower())
        tex = boards.plaque(g_root(), name.upper(), f'{self.GUESTS[self.order]}: "{say}"', 1000, 240, False, (1.0, 0.76, 0.35))
        gx = -3.5 + self.order * 3.5
        self.bubble = card(self.h.node, tex, -1.25, 1.25, -0.3, 0.3, Point3(gx, self.by - 3.4, 2.75), 0)
        self.bubble.setBillboardPointEye()
        self.hop[self.order] = 1.0
        self.g.ui.toast(f"{self.GUESTS[self.order]} would like a {name.lower()}.", 2.6)

    # ------------------------------------------------------------ the recipe card on screen
    def _make_card(self):
        if self.card is not None:
            return
        g = self.g
        acc = (1.0, 0.76, 0.35)
        c = self.card = DirectFrame(parent=g.a2dLeftCenter, frameColor=(1, 1, 1, 1), frameTexture=g.ui.skin.plate(0.74, 0.72, acc),
                                    frameSize=(0, 0.74, -0.36, 0.36), pos=(0.04, 0, 0.12), relief=DGG.FLAT)
        c.setTransparency(TransparencyAttrib.M_alpha)
        OnscreenText('PERFECT CUP  ·  RECIPE CARD', parent=c, pos=(0.37, 0.3), scale=0.03, fg=GOLD + (1,), font=g.font)
        self.t_order = OnscreenText('', parent=c, pos=(0.06, 0.23), scale=0.032, fg=(0.85, 0.8, 0.95, 1), font=g.font_r, align=TextNode.A_left, mayChange=True)
        self.t_tea = OnscreenText('', parent=c, pos=(0.06, 0.16), scale=0.045, fg=(0.98, 0.95, 0.9, 1), font=g.font, align=TextNode.A_left, mayChange=True)
        self.ing = []
        for j in range(2):
            y = 0.06 - j * 0.085
            sw = DirectFrame(parent=c, frameColor=(1, 1, 1, 1), frameSize=(0.06, 0.11, y - 0.02, y + 0.03), relief=DGG.FLAT)
            tx = OnscreenText('', parent=c, pos=(0.14, y - 0.005), scale=0.036, fg=(0.98, 0.95, 0.9, 1), font=g.font, align=TextNode.A_left, mayChange=True)
            ic = OnscreenImage(image=g.ui.skin.icon('todo', acc), parent=c, pos=(0.66, 0, y + 0.005), scale=0.03)
            ic.setTransparency(TransparencyAttrib.M_alpha)
            self.ing.append((sw, tx, ic))
        self.t_step = OnscreenText('', parent=c, pos=(0.06, -0.15), scale=0.03, fg=(0.6, 1.0, 0.7, 1), font=g.font, align=TextNode.A_left,
                                   wordwrap=21, mayChange=True)
        self.t_stars = OnscreenText('', parent=c, pos=(0.06, -0.3), scale=0.03, fg=GOLD + (1,), font=g.font, align=TextNode.A_left, mayChange=True)
        # labels under the steeping meter, on a dark backing so they read on any background
        m = self.h.meter
        self.mback = DirectFrame(parent=g.aspect2d, frameColor=(1, 1, 1, 1), frameTexture=g.ui.skin.pill('glass', 1200, 300),
                                 frameSize=(-0.62, 0.62, -0.15, 0.13), pos=(0, 0, -0.45), relief=DGG.FLAT, sortOrder=-5)
        self.mback.setTransparency(TransparencyAttrib.M_alpha); self.mback.hide()
        self.meter_labels = [OnscreenText(t, parent=m, pos=(x, -0.09), scale=0.032, fg=c2, font=g.font)
                             for t, x, c2 in (('too weak', -0.33, (0.85, 0.8, 0.95, 1)), ('PERFECT', 0.16, (0.5, 1.0, 0.6, 1)), ('too strong', 0.42, (1.0, 0.6, 0.5, 1)))]
        self.meter_title = OnscreenText('Press E when the needle is in the green!', parent=m, pos=(0, 0.07), scale=0.04, fg=(0.98, 0.95, 0.9, 1), font=g.font)
        c.hide()

    def _refresh_card(self):
        if self.card is None or not self.active:
            return
        name, need = self.orders[self.order]
        self.t_order.setText(f'Order {self.order + 1} of 3  ·  for {self.GUESTS[self.order]}')
        self.t_tea.setText(name)
        acc = (1.0, 0.76, 0.35)
        for j, (sw, tx, ic) in enumerate(self.ing):
            nm = need[j]
            col = self.h.jar_col.get(nm, (1, 1, 1))
            sw['frameColor'] = (col[0], col[1], col[2], 1)
            got = nm in self.cup
            tx.setText(nm + ('   in the cup' if got else ''))
            ic.setImage(self.g.ui.skin.icon('done' if got else 'todo', acc)); ic.setTransparency(TransparencyAttrib.M_alpha)
        missing = [n for n in need if n not in self.cup]
        if self.stage == 'steeping':
            step = 'Step 3:  press E when the needle is in the green part of the meter.'
        elif missing:
            step = f'Step 1:  walk to the {missing[0]} jar behind the bar (follow the golden arrow) and press E.'
        else:
            step = 'Step 2:  both are in! Walk to the kettle (golden arrow) and press E to steep.'
        self.t_step.setText(step)
        got = ('   ·   cups: ' + ', '.join(str(x) for x in self.cup_stars)) if self.cup_stars else ''
        self.t_stars.setText(f'Stars: {self.stars} of 9{got}')

    # ------------------------------------------------------------ actions
    def action(self, args):
        if args[0] == 'start':
            return self.start()
        if not self.active:
            self.g.ui.toast('Press E at the Perfect Cup board (or the cup on the bar) to start the tea game.', 2.6)
            return
        if self.stage == 'between':   # the player is quicker than the pause between guests
            self.wait = 0.0; self._new_order()
        name, need = self.orders[self.order]
        if args[0] == 'add' and self.stage == 'mixing':
            nm = args[1]
            if nm in self.cup:
                self.g.ui.toast(f'{nm} is already in the cup.', 1.8); return
            if nm not in need:
                self.g.ui.toast(f"{self.GUESTS[self.order].split()[0]} didn't order {nm}. Look at the recipe card on the left.", 2.6); return
            self.cup.append(nm)
            col = self.h.jar_col.get(nm, (1, 1, 1))
            x, y, z = self.h.jar_pos[nm]
            self.g.particles.burst(self.h.root, Point3(x, y, z), col, 14, 1.5, 0.6, 0.08, -2)
            self.liquid.show()
            mix = [self.h.jar_col.get(n, (1, 1, 1)) for n in self.cup]
            c = tuple(sum(m[i] for m in mix) / len(mix) * 0.9 for i in range(3))
            self.liquid.setColorScale(c[0], c[1], c[2], 1)
            self.liquid.setSz(0.14 * len(self.cup))
            if len(self.cup) == 2:
                self.stage = 'ready'
                self.g.ui.toast('Both are in the cup! Now steep it at the kettle.', 2.4)
            else:
                self.g.ui.toast(f'{nm} is in. Now the {[n for n in need if n not in self.cup][0]}.', 2.0)
        elif args[0] == 'add' and self.stage == 'ready':
            self.g.ui.toast('The cup is ready. Take it to the kettle and press E.', 2.2)
        elif args[0] == 'steep':
            if self.stage == 'mixing':
                missing = [n for n in need if n not in self.cup]
                self.g.ui.toast(f'Add {missing[0]} first. Follow the golden arrow to the jar.', 2.4); return
            if self.stage == 'ready':
                self.stage = 'steeping'; self.needle = 0.0
                self.h.meter.show(); self.mback.show()
                kx, ky, kz = self.h.kettle_pos
                self.g.particles.burst(self.h.root, Point3(kx, ky, kz), (1, 1, 1), 18, 1.6, 0.9, 0.12, 1.0)
        self._refresh_card()

    def click(self):
        if self.stage != 'steeping':
            return
        x = 0.5 + 0.5 * math.sin(self.needle * self.speed())
        off = abs(x - 0.66)
        sc = 3 if off < 0.08 else (2 if off < 0.2 else 1)
        self.stars += sc; self.cup_stars.append(sc)
        name = self.orders[self.order][0]
        guest = self.GUESTS[self.order].split()[0]
        self.g.ui.toast([f'', f'A bit {"weak" if x < 0.66 else "strong"}, but {guest} drinks it anyway.  1 star',
                         f'Lovely! {guest} smiles.  2 stars', f'PERFECT CUP! {guest} is delighted!  3 stars'][sc], 2.6)
        gx = -3.5 + self.order * 3.5
        cx, cy = self.CUP
        self.g.particles.burst(self.h.root, Point3(cx, self.by + cy, 1.6), (1.0, 0.85, 0.5), 10 + sc * 10, 2, 0.8, 0.12, -1)
        self.g.particles.burst(self.h.root, Point3(gx, self.by - 3.4, 2.2), (1.0, 0.5, 0.65) if sc == 3 else (1.0, 0.85, 0.5), 8 + sc * 8, 1.8, 1.2, 0.14, 0.5)
        self.hop[self.order] = 2.0
        self.h.meter.hide(); self.mback.hide()
        self.order += 1
        if self.order >= 3:
            self._finish()
        else:
            self.stage = 'between'; self.wait = 1.4
            self.liquid.hide()
        self._refresh_card()

    def _finish(self):
        self.active = False; self.stage = 'idle'
        self.arrow.hide()
        if self.card is not None:
            self.card.hide()
        if self.bubble is not None:
            self.bubble.removeNode(); self.bubble = None
        self.liquid.hide()
        better, b = self.h.best('cozy', self.stars, lower_is_better=False)
        self.h.show_hud(f'All three guests are happy!  {self.stars} of 9 stars', f"Best {b} stars{'  ·  new best' if better else ''}  ·  7 stars or more earns a reward")
        if self.stars >= 7:
            self.h.reward('cozy', 60, 'Perfect Cup master')
        verdict = 'Tea master! The guests will be back tomorrow.' if self.stars >= 7 else 'The guests are happy. Get 7 stars or more for the bonus.'
        self.g._panel('Perfect Cup', f'You served all three guests: {self.stars} of 9 stars.',
                      body=f"{verdict}\n\nCups:  " + '   '.join(f'{self.GUESTS[i].split()[0]} {s}*' for i, s in enumerate(self.cup_stars))
                           + f"\n\nYour best: {b} stars.",
                      buttons=[('Play again', self._again, True), ('Close', self.g.ui.close, False)], kind='home')

    def _again(self):
        self.g.ui.close()
        self._go()

    def speed(self):
        return 2.3 + 0.5 * self.order

    def stop(self, quiet=False):
        super().stop(quiet)
        self.stage = 'idle'
        if self.h.hud is not None:
            self.h.meter.hide()
        if self.card is not None:
            self.card.hide(); self.mback.hide()
        self.arrow.hide()
        if self.bubble is not None:
            self.bubble.removeNode(); self.bubble = None

    def update(self, dt, p):
        super().update(dt, p)
        t = self.h.t
        for k, n in enumerate(self.guests):
            self.hop[k] = max(0.0, self.hop[k] - dt * 1.5)
            n.setZ(0.04 * math.sin(t * (2 + k) + k) + abs(math.sin(t * 9)) * 0.25 * min(1.0, self.hop[k]))
        if not self.active:
            return
        if self.stage == 'between':
            self.wait -= dt
            if self.wait <= 0:
                self._new_order(); self._refresh_card()
            return
        name, need = self.orders[self.order]
        missing = [n for n in need if n not in self.cup]
        if self.stage == 'mixing' and missing:
            x, y, z = self.h.jar_pos[missing[0]]
        else:
            x, y, z = self.h.kettle_pos
        self.arrow.setPos(x, y, z + 0.9 + 0.15 * math.sin(t * 4)); self.arrow.setH(t * 120)
        if self.stage == 'steeping':
            self.needle += dt
            xx = 0.5 + 0.5 * math.sin(self.needle * self.speed())
            self.h.needle.setX(-0.5 + xx)
            self.h.meter_zone.setX(-0.5 + 0.66); self.h.meter_ok.setX(-0.5 + 0.66)
            self.h.show_hud(f'Steeping the {name.lower()}...', 'Press E when the needle is in the green')
            if random.random() < dt * 6:
                kx, ky, kz = self.h.kettle_pos
                self.g.particles.spark(self.h.root, Point3(kx + 0.7, ky, kz), Vec3(random.gauss(0, .1), random.gauss(0, .1), 0.9), (1, 1, 1), 1.4, 0.14, 0, 0.3, 0.2)
        else:
            self.h.show_hud(f'Perfect Cup  ·  order {self.order + 1} of 3: {name}', 'Follow the golden arrow  ·  the recipe card on the left shows each step')
        if int(t * 4) != int((t - dt) * 4):
            self._refresh_card()


class LightFloor(MiniGame):
    N = 4

    def __init__(self, hall, centre, s):
        super().__init__(hall)
        self.c = centre; self.s = s
        self.on = [[False] * self.N for _ in range(self.N)]
        self.off_n, self.on_n = [], []
        for i in range(self.N):
            row_off, row_on = [], []
            for j in range(self.N):
                x, y = self.pos(i, j)
                ob = Fine(False); v, f = box(s - 0.16, s - 0.16, 0.06, 0.0); ob.add(v, f, (0.1, 0.22, 0.26))
                v, f = box(s - 0.5, s - 0.5, 0.02, 0.06); ob.add(v, f, (0.15, 0.32, 0.36))
                nb = Fine(False); v, f = box(s - 0.16, s - 0.16, 0.07, 0.0); nb.add(v, f, (0.4, 1.0, 0.92))
                v, f = box(s - 0.6, s - 0.6, 0.02, 0.07); nb.add(v, f, (1.0, 0.95, 0.7))
                row_off.append(hall.part('tile-off', ob, (x, y, 0)))
                n2 = hall.part('tile-on', nb, (x, y, 0), glow=True); n2.hide(); row_on.append(n2)
            self.off_n.append(row_off); self.on_n.append(row_on)
        half = self.N * s / 2
        for (x0, y0, x1, y1) in ((-half, -half, half, -half), (-half, half, half, half), (-half, -half, -half, half), (half, -half, half, half)):
            hall.bx(hall.gl, centre[0] + (x0 + x1) / 2, centre[1] + (y0 + y1) / 2, 0.0, abs(x1 - x0) + 0.12, abs(y1 - y0) + 0.12, 0.08, (0.85, 0.65, 0.3))
        self.cell = None
        self.moves = 0

    def pos(self, i, j):
        half = (self.N - 1) * self.s / 2
        return self.c[0] - half + i * self.s, self.c[1] - half + j * self.s

    def cell_at(self, x, y):
        half = self.N * self.s / 2
        i = int((x - self.c[0] + half) // self.s); j = int((y - self.c[1] + half) // self.s)
        return (i, j) if 0 <= i < self.N and 0 <= j < self.N else None

    def flip(self, i, j, show=True):
        for (a, b) in ((i, j), (i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < self.N and 0 <= b < self.N:
                self.on[a][b] = not self.on[a][b]
        if show:
            self.redraw()

    def redraw(self):
        for i in range(self.N):
            for j in range(self.N):
                if self.on[i][j]:
                    self.on_n[i][j].show(); self.off_n[i][j].hide()
                else:
                    self.on_n[i][j].hide(); self.off_n[i][j].show()

    def start(self):
        super().start()
        self.on = [[True] * self.N for _ in range(self.N)]
        k = 0
        while all(all(r) for r in self.on) or k < 5:
            self.flip(random.randrange(self.N), random.randrange(self.N), False); k += 1
        self.redraw()
        self.moves = 0
        p = self.h.player()
        self.cell = self.cell_at(p.x, p.y)
        self.g.ui.toast('Light the Floor: step on tiles to flip them and their neighbours.', 3)

    def update(self, dt, p):
        super().update(dt, p)
        if not self.active:
            return
        c = self.cell_at(p.x, p.y) if p.z < 0.4 else None
        if c != self.cell:
            self.cell = c
            if c is not None:
                self.flip(*c); self.moves += 1
                x, y = self.pos(*c)
                self.g.particles.burst(self.h.root, Point3(x, y, 0.2), (0.5, 1.0, 0.95), 10, 1.5, 0.5, 0.1, 0)
        lit = sum(sum(r) for r in self.on)
        if lit == self.N * self.N:
            self.active = False
            better, b = self.h.best('puzzle', self.moves)
            self.h.show_hud(f'The floor is lit!  {self.moves} steps', f"Best {b} steps{'  ·  new best' if better else ''}")
            self.g.particles.burst(self.h.root, Point3(self.c[0], self.c[1], 1.0), (0.5, 1.0, 0.95), 80, 6, 1.4, 0.25, -2)
            self.h.reward('puzzle', 60, 'Light the Floor solved')
            return
        self.h.show_hud(f'Light the Floor  ·  {lit} of {self.N * self.N} lit  ·  {self.moves} steps', 'Each tile you step on flips itself and its neighbours')


class SkyCourse(MiniGame):
    def __init__(self, hall):
        super().__init__(hall)
        self.coins = []
        for k, (x, y, top) in enumerate(hall.course[1:-1]):
            cb = Fine(False); v, f = cylinder(0.32, 0.08, 16, -0.04); cb.add(v, f, (1.0, 0.82, 0.25), M=rot_x(math.pi / 2))
            v, f = cylinder(0.17, 0.1, 4, -0.05); cb.add(v, f, (1.0, 0.95, 0.6), M=rot_x(math.pi / 2))
            n = hall.part('coin', cb, (x, y, top + 0.9), glow=True)
            hall.spin.append((n, 150, 0, 0)); hall.bob.append((n, top + 0.9, 0.12, 2.0, k))
            self.coins.append([n, Point3(x, y, top + 0.9), False])
        self.got = 0

    def start(self):
        super().start()
        self.got = 0
        for c in self.coins:
            c[0].show(); c[2] = False
        self.g.ui.toast('Sky Course: climb to the flag! Space to jump.', 3)

    def update(self, dt, p):
        super().update(dt, p)
        if not self.active:
            return
        for c in self.coins:
            if not c[2] and (Vec3(p.x, p.y, p.z + 0.9) - Vec3(c[1])).length() < 1.2:
                c[2] = True; c[0].hide(); self.got += 1
                self.g.particles.burst(self.h.root, c[1], (1.0, 0.85, 0.3), 16, 2, 0.6, 0.12, -2)
        fx, fy, ft = self.h.flag
        if math.hypot(p.x - fx, p.y - fy) < 1.6 and p.z > ft - 0.3:
            self.active = False
            better, b = self.h.best('platformer', round(self.clock, 1))
            self.h.show_hud(f'You reached the flag in {fmt_time(self.clock)} with {self.got} coins!', f"Best {fmt_time(b)}{'  ·  new best' if better else ''}")
            self.g.particles.burst(self.h.root, Point3(fx, fy, ft + 2), (1.0, 0.5, 0.7), 80, 6, 1.4, 0.25, -3)
            self.h.reward('platformer', 60, 'Sky Course cleared')
            return
        self.h.show_hud(f'Sky Course  ·  {fmt_time(self.clock)}  ·  {self.got} of {len(self.coins)} coins', f'Height {p.z:.1f} m of {ft:.0f} m  ·  Space to jump')
