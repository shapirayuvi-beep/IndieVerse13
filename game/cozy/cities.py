"""City-sized worlds inside every genre building.

Each genre hall has a big gate at its back. Through it lies a whole city (for the open-world lodge: wild lands)
that you explore on foot at the usual speed. Hidden around each city are that planet's games, each on a
glowing shrine you discover by walking up to it, plus two city challenges (a ring run and a hide-and-seek),
landmarks, parks and plazas. The minimap and the big map (B) show the city, and the big map can carry you to
its plazas.

Coordinates are hall coordinates: the city starts at y = y0 (its gate) and runs toward +y."""
import math
import os
import random
import numpy as np
from panda3d.core import PandaNode, Point3, Vec3, TransparencyAttrib
from .geo import Builder, box, cone, cylinder, blob, octa, torus, rot_x, rot_y, rot_z
from .kit import Kit
from . import fine
from . import interiors as inn, organic, homestead
from .bazaar import arch_wall, awning, window, windmill, lit_arch as bazaar_lit
from .fine import Fine, Glow
from .data import GAMES, GENRES, HALLS
from . import look, boards
from .home import card, g_root

CHUNK = 48.0


class Chunked:
    """A Builder that splits the triangles into square chunks, so the parts behind you are not drawn."""

    def __init__(self, make=Builder, size=CHUNK):
        self.parts = {}
        self.size = size
        self.make = make            # what kind of Builder each square gets (fine.py)
        self.fine = make is not Builder

    def tris(self):
        return sum(b.tris() for b in self.parts.values())

    def _get(self, x, y):
        k = (int(math.floor(x / self.size)), int(math.floor(y / self.size)))
        b = self.parts.get(k)
        if b is None:
            b = self.parts[k] = self.make()
        return b

    def add(self, verts, faces, col, M=None, o=(0, 0, 0), jitter=0.0, rng=None, fix=True, smooth=False):
        c = np.asarray(verts, float).mean(axis=0)
        if M is not None:
            c = np.asarray(M) @ c
        c = c + np.asarray(o, float)
        self._get(c[0], c[1]).add(verts, faces, col, M=M, o=o, jitter=jitter, rng=rng, fix=fix, smooth=smooth)

    def soft(self, V, F, col, N=None, M=None, o=(0, 0, 0)):
        c = np.asarray(V, float).mean(axis=0)
        if M is not None:
            c = np.asarray(M) @ c
        c = c + np.asarray(o, float)
        self._get(c[0], c[1]).soft(V, F, col, N=N, M=M, o=o)

    def add_tris(self, P, C):
        P = np.asarray(P, float); C = np.asarray(C, float)
        cen = P.mean(axis=1)
        keys = np.floor(cen[:, :2] / self.size).astype(int)
        for k in set(map(tuple, keys)):
            m = (keys[:, 0] == k[0]) & (keys[:, 1] == k[1])
            b = self._get((k[0] + 0.5) * self.size, (k[1] + 0.5) * self.size)
            b.P.append(P[m]); b.C.append(C[m]); b.N.append(None)

    def tri(self, a, b, cc, col):
        self._get((a[0] + b[0] + cc[0]) / 3, (a[1] + b[1] + cc[1]) / 3).tri(a, b, cc, col)

    def node(self, name):
        pn = PandaNode(name)
        for k, b in sorted(self.parts.items()):
            if b.P or b.S:
                pn.addChild(b.node(f'{name}-{k[0]}-{k[1]}'))
        return pn


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def shade(c, k):
    return tuple(min(1.0, x * k) for x in c)


# ---------------------------------------------------------------------------------------------- the six cities
ROOM_AT = (42.0, 97.0)          # the house on the right side of the square (from the gate) that holds the mini-game; every town has one there

CITIES = {
    'horror': dict(
        name='Hollow Town', sub='A foggy old town of crooked houses, lanterns and quiet graves',
        theme=dict(fog=(0.011, (0.09, 0.13, 0.14)), amb=((0.6, 0.7, 0.78), (0.26, 0.22, 0.18), (0.28, 0.38, 0.36)), sun=0.34, sun_col=(0.62, 0.76, 0.92)),
        ground=(0.17, 0.19, 0.15), street=(0.3, 0.29, 0.3), block=(0.2, 0.22, 0.17), edge=(0.12, 0.12, 0.13),
        walls=[(0.44, 0.36, 0.34), (0.36, 0.35, 0.4), (0.5, 0.42, 0.35), (0.34, 0.39, 0.36)],
        roofs=[(0.16, 0.13, 0.15), (0.2, 0.15, 0.14), (0.14, 0.15, 0.17)],
        glass=[(1.0, 0.62, 0.28), (0.55, 1.0, 0.65), (1.0, 0.78, 0.45)], lit=0.35, lamp=(0.6, 1.0, 0.65), hmin=5, hmax=10,
        ring='Lantern Dash', ring_sub='Run through the ten ghost lights before the clock runs out',
        seek='The Lost Black Cat', seek_sub='Shadow, the inn cat, ran off into town. Find her',
        central='The Old Chapel', places=['Raven Square', 'The Graveyard', 'Lantern Lane', 'Mill Pond'],
        shrine_names=['The Crooked Well', 'The Bell Tower', 'The Willow Graves', 'The Shuttered Shop']),
    'pvp': dict(
        name='Ironhold', sub='A fortress town of stone towers, banners and training yards',
        theme=dict(fog=(0.008, (0.42, 0.24, 0.24)), amb=((0.33, 0.26, 0.28), (0.15, 0.1, 0.08), (0.5, 0.26, 0.18)), sun=0.85,
                   sun_col=(1.3, 0.95, 0.8)),
        ground=(0.45, 0.38, 0.3), street=(0.52, 0.5, 0.48), block=(0.5, 0.42, 0.33), edge=(0.46, 0.43, 0.42),
        walls=[(0.62, 0.58, 0.54), (0.55, 0.53, 0.52), (0.66, 0.6, 0.53), (0.5, 0.48, 0.47)],
        roofs=[(0.62, 0.22, 0.2), (0.22, 0.3, 0.55), (0.45, 0.42, 0.4)],
        glass=[(1.0, 0.7, 0.35), (1.0, 0.85, 0.5)], lit=0.45, lamp=(1.0, 0.6, 0.3), hmin=6, hmax=13,
        ring='Banner Run', ring_sub='Sprint through the ten banner gates around the fortress',
        seek="The Champion's Helmet", seek_sub='Someone hid the champion\'s golden helmet. Find it',
        central="Champions' Ring", places=['Smithy Square', 'Archers\' Yard', 'The Keep', 'Shield Gate'],
        shrine_names=['The Anvil Tower', 'The Banner Hall', 'The Lion Fountain', 'The Old Barracks']),
    'open': dict(
        name='The Wildlands', sub='Hills, forests, a lake and a frontier village, far bigger than the valley',
        theme=dict(fog=(0.0055, (0.75, 0.83, 0.93)), amb=((0.32, 0.37, 0.45), (0.17, 0.17, 0.11), (0.26, 0.28, 0.28)), sun=0.8,
                   sun_col=(1.05, 0.92, 0.72)),
        ground=(0.4, 0.62, 0.33), street=(0.62, 0.52, 0.38), block=(0.42, 0.6, 0.33), edge=(0.5, 0.48, 0.45),
        walls=[(0.62, 0.46, 0.3), (0.55, 0.4, 0.27), (0.68, 0.52, 0.34)], roofs=[(0.5, 0.3, 0.22), (0.35, 0.4, 0.3)],
        glass=[(1.0, 0.82, 0.5)], lit=0.6, lamp=(1.0, 0.8, 0.5), hmin=4, hmax=7,
        ring='Trail Run', ring_sub='Run the ten trail markers across the wild lands',
        seek='The Lost Explorer', seek_sub='Old Juniper went looking for herbs and did not come back. Find her',
        central='Frontier Village', places=['Mirror Lake', 'The Stone Circle', 'The Great Tree', 'Windmill Hill'],
        shrine_names=['The Lake Pier', 'The Stone Circle', 'The Great Tree', 'The Lookout']),
    'cozy': dict(
        name='Kettleton', sub='A warm little town of cottages, cafes, gardens and string lights',
        theme=dict(fog=(0.006, (0.62, 0.45, 0.36)), amb=((0.38, 0.33, 0.31), (0.19, 0.13, 0.09), (0.33, 0.23, 0.15)), sun=0.6,
                   sun_col=(1.15, 0.9, 0.66)),
        ground=(0.45, 0.6, 0.35), street=(0.72, 0.62, 0.5), block=(0.5, 0.64, 0.38), edge=(0.6, 0.5, 0.4),
        walls=[(0.97, 0.88, 0.72), (0.93, 0.76, 0.7), (0.82, 0.9, 0.76), (0.96, 0.93, 0.84), (0.8, 0.82, 0.93)],
        roofs=[(0.78, 0.36, 0.3), (0.42, 0.56, 0.72), (0.52, 0.66, 0.42), (0.85, 0.6, 0.35)],
        glass=[(1.0, 0.84, 0.52), (1.0, 0.75, 0.55)], lit=0.7, lamp=(1.0, 0.8, 0.5), hmin=5, hmax=8,
        ring='Delivery Dash', ring_sub='Deliver warm buns through the ten bakery hoops',
        seek='The Runaway Teapot', seek_sub='A little teapot hopped off the cafe counter. Find it',
        central='Teapot Fountain', places=['Bakery Corner', 'Flower Gardens', 'Windmill Green', 'Cafe Row'],
        shrine_names=['The Book Cafe', 'The Rose Garden', 'The Old Windmill', 'The Toy Shop']),
    'puzzle': dict(
        name='Prism City', sub='A night city of glass towers, glowing lines and a hedge maze',
        theme=dict(fog=(0.009, (0.03, 0.05, 0.11)), amb=((0.34, 0.4, 0.54), (0.15, 0.14, 0.17), (0.25, 0.4, 0.5)), sun=0.0),
        ground=(0.08, 0.09, 0.14), street=(0.12, 0.13, 0.2), block=(0.1, 0.11, 0.17), edge=(0.1, 0.12, 0.2),
        walls=[(0.14, 0.16, 0.26), (0.12, 0.14, 0.2), (0.18, 0.16, 0.28), (0.1, 0.18, 0.24)],
        roofs=[(0.2, 0.2, 0.3)], glass=[(0.45, 0.95, 1.0), (0.8, 0.55, 1.0), (1.0, 0.85, 0.5)], lit=0.5,
        lamp=(0.5, 0.9, 1.0), hmin=10, hmax=34,
        ring='Rune Run', ring_sub='Pass through the ten glowing runes in order',
        seek='The Missing Gear', seek_sub='The city clock lost its golden gear. Find it',
        central='The Great Cube', places=['The Hedge Maze', 'Pyramid Park', 'Neon Square', 'The Gearworks'],
        shrine_names=['The Maze Heart', 'The Glass Spire', 'The Pyramid', 'The Gearworks']),
    'platformer': dict(
        name='Bounce Town', sub='A bright town of candy towers, bounce pads and rooftop paths',
        theme=dict(fog=(0.0045, (0.45, 0.66, 0.95)), amb=((0.36, 0.4, 0.5), (0.18, 0.2, 0.16), (0.28, 0.3, 0.4)), sun=0.7,
                   sun_col=(1.05, 1.0, 0.92)),
        ground=(0.38, 0.62, 0.33), street=(0.46, 0.42, 0.56), block=(0.48, 0.74, 0.4), edge=(0.9, 0.62, 0.75),
        walls=[(1.0, 0.55, 0.55), (0.55, 0.75, 1.0), (1.0, 0.85, 0.4), (0.6, 0.9, 0.6), (0.85, 0.6, 1.0), (1.0, 0.7, 0.4)],
        roofs=[(1.0, 1.0, 1.0)], glass=[(0.7, 0.95, 1.0)], lit=0.0, lamp=(1.0, 0.95, 0.8), hmin=4, hmax=11,
        ring='Coin Rush', ring_sub='Grab the ten giant coins, some are up on the roofs',
        seek='The Lost Bunny', seek_sub='Hoppy jumped off somewhere in town. Find the bunny',
        central='The Flag Tower', places=['Spring Square', 'Mushroom Park', 'Cloud Steps', 'Bubble Plaza'],
        shrine_names=['The Spring Park', 'The Candy Tower', 'The Mushroom Grove', 'The Cloud Steps']),
}



SKY = {   # zenith, horizon, sun or moon colour, sun height (0 = on the horizon), stars, clouds, extra
    'horror': ((0.025, 0.035, 0.065), (0.09, 0.13, 0.14), (0.85, 0.92, 0.86), 0.42, True, False, 'moon'),
    'pvp': ((0.16, 0.1, 0.24), (0.55, 0.28, 0.24), (1.0, 0.55, 0.3), 0.08, False, True, 'sun'),
    'open': ((0.3, 0.5, 0.88), (0.75, 0.83, 0.93), (1.0, 0.95, 0.8), 0.6, False, True, 'sun'),
    'cozy': ((0.3, 0.32, 0.55), (0.7, 0.48, 0.38), (1.0, 0.75, 0.45), 0.12, False, True, 'sun'),
    'puzzle': ((0.008, 0.01, 0.04), (0.03, 0.05, 0.11), (0.7, 0.6, 1.0), 0.45, True, False, 'planet'),
    'platformer': ((0.25, 0.5, 0.95), (0.45, 0.66, 0.95), (1.0, 1.0, 0.85), 0.7, False, True, 'sun'),
}

_SHAPES = fine, organic, homestead, inn


class City:
    W = 216.0
    D = 216.0

    def __init__(self, hall, y0):
        self.h = hall
        self.g = hall.g
        self.genre = hall.genre
        self.info = CITIES[self.genre]
        self.name = self.info['name']
        self.y0 = y0
        self.theme = self.info['theme']
        self.games = {}
        self.node = None
        self.W = self.D = 200.0
        self.map, self.shrines = [], []

    # ================================================================ build once
    def build(self):
        self.node = self.h.root.attachNewNode('city'); self.node.hide()      # shown when it is finished
        mats = self.genre not in ('puzzle', 'platformer')
        from . import cities_art
        self.art = cities_art.ready(self.genre)                      # the new look: lay the city out with a pencil that draws nothing, then dress it
        self.notes = cities_art.Notes() if self.art else None; self.close = self.night = self.hidden = self.folk = None
        self.b, self.gl = Chunked(lambda: Fine(mats)), Chunked(Glow)
        self.k = Kit(self.b, self.gl); self.k.metal = Chunked(Builder)
        if self.art:
            self.b = self.gl = self.k = cities_art.NIL
        self.rng = np.random.default_rng(sum(map(ord, self.genre)) * 7 + 3)
        self.rects, self.plats, self.circles, self.items, self.lamps, self.springs = [], [], [], [], [], []
        self.spin, self.bob = [], []
        self.shrines, self.places, self.map = [], [], []
        self.ring_route, self.seek_spots = [], []
        self.shrine_beams, self.boards, self.steam_pts = [], [], []
        self.tower_top = None
        self._last_col = (0.5, 0.5, 0.5)
        self.xs, self.ys, self.fronts, self.roofs, self.parks, self.chimneys = [], [], [], [], [], []
        self.plaza = None
        self.cabins = []
        self.arena = None
        self.floor = None
        if self.genre == 'open':
            self.W, self.D = 300.0, 300.0
            self._wild()
        else:
            self._town()
        self.full = (-self.W / 2, self.y0, self.W / 2, self.y0 + self.D); self.big, self.walls = None, []
        if self.art and not os.environ.get('COZY_SMALL_CITY'):
            from .bigtown import grow, plan_of
            plan = plan_of(self.genre)
            if plan is not None:                                      # the city has grown far beyond its old walls
                grow(self, plan); self.full = self.big.full
        self.bounds = (self.full[0] + 1.0, self.y0 - 2.0, self.full[2] - 1.0, self.full[3] - 1.0)
        self._sky()
        from .citylife import Life
        from .citygames import GENRE_GAME
        self.life = Life(self)
        play = self.play = GENRE_GAME[self.genre](self.h, self)
        self.life.build_static()
        if self.art:
            cities_art.dress(self)
        else:
            self._join()
        self.life.build_moving()
        play.build_moving()
        if self.art and not os.environ.get('COZY_DRAW_ALL'):
            from .hidden import Hidden
            self.hidden = Hidden(self)
            for w in self.life.strollers + getattr(self.life, 'idlers', []):
                self.hidden.follow(w['node'])
        if self.big is not None and self.big.doors:
            from .townsfolk import Streets
            self.folk = Streets(self)
            if self.hidden is not None:
                [self.hidden.follow(*q) for q in self.folk.followed()]
        self.games['ring'] = RingRun(self.h, self, self.info['ring'], self.ring_route)
        self.games['seek'] = SeekFind(self.h, self, self.info['seek'], self.seek_spots)
        self.games['play'] = play
        if self.art and self.genre in ('pvp', 'platformer') and not os.environ.get('COZY_SMALL_CITY'):
            if self.genre == 'pvp':
                from .duels import add
            else:
                from .fair import add
            add(self)
        del self.b, self.gl, self.k

    def _join(self):
        """the old look: all that was drawn, as a few nodes"""
        print('city', self.genre, 'triangles', self.b.tris(), 'glow', self.gl.tris())
        self.node.attachNewNode(self.b.node('city-lit')).setShaderInput('swayAmt', 0.7)       # the trees move in the wind
        look.unlit(self.node.attachNewNode(self.gl.node('city-glow')))
        if self.k.metal.parts:
            n = self.node.attachNewNode(self.k.metal.node('city-metal')); n.setShaderInput('metal', 0.55); n.setShaderInput('gloss', 0.8)

    def part(self, name, builder, pos=(0, 0, 0), glow=False):
        n = self.node.attachNewNode(builder.node(name)); n.setPos(*pos)
        if glow:
            look.unlit(n)
        return n

    def shape(self, name, pos=(0, 0, 0), s=1.0):
        """a model of the new look as a node of its own, for things that move; None in the old look"""
        if not self.art:
            return None
        from . import assets3d
        n = self.node.attachNewNode(name); n.setPos(*pos); assets3d.place(n, name, (0, 0, 0), None, s); return n

    def lamp(self, pos, col, k=0.05):
        self.lamps.append([Point3(*pos), col, k, False])

    def gz(self, x, y):
        return self.floor(x, y) if self.floor else 0.0

    def rect(self, x0, y0, x1, y1):
        self.rects.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def sign(self, title, sub, x, y, z, hdeg, w=4.0, hgt=1.0, posts=True):
        tex = boards.plaque(g_root(), title, sub, 1100, 270, False, self.h.col)
        card(self.node, tex, -w / 2, w / 2, -hgt / 2, hgt / 2, Point3(x, y, z), hdeg)
        a = math.radians(hdeg)
        fx, fy = math.sin(a), -math.cos(a)
        if self.art:
            card_board(self, x, y, z, hdeg, w, hgt)
        self.k.box(x - fx * 0.07, y - fy * 0.07, z - hgt / 2 - 0.08, w + 0.16, 0.08, hgt + 0.16, (0.08, 0.06, 0.1), R=rot_z(a))
        if posts:
            bx_, by_ = math.cos(a), math.sin(a)
            for s in (-1, 1):
                px_, py_ = x + bx_ * s * (w / 2 - 0.2) - fx * 0.12, y + by_ * s * (w / 2 - 0.2) - fy * 0.12
                self.k.box(px_, py_, self.gz(px_, py_) - 0.5, 0.14, 0.14, z + hgt / 2 + 0.5 - self.gz(px_, py_), (0.2, 0.17, 0.2))
                self.circles.append((px_, py_, 0.14))

    # ---------------------------------------------------------------- a game shrine: a cover on a glowing pedestal
    def shrine(self, gm, x, y, hdeg, title):
        k = self.k
        z = self.gz(x, y)
        col = self.h.col
        a = math.radians(hdeg)
        fx, fy = math.sin(a), -math.cos(a)
        R = rot_z(a)
        # round stone base with three steps and a glowing ring
        for i, (r, hh) in enumerate(((3.2, 0.25), (2.6, 0.5), (2.0, 0.75))):
            k.cyl(x, y, z - 0.3, r, hh + 0.3, shade(self.info['edge'], 1.25 - i * 0.12), n=20)
        k.ring(x, y, z + 0.77, 2.05, 0.06, col, n=28, glow=True)
        self.plats.append((x - 1.6, y - 1.6, x + 1.6, y + 1.6, z + 0.75, 1.0))
        # the cover in a frame, on two posts
        w, hgt = 2.3, 3.0
        z0 = z + 1.45
        cx, cy = x + fx * 0.3, y + fy * 0.3
        for s in (-1, 1):
            k.box(cx + math.cos(a) * s * (w / 2 + 0.16), cy + math.sin(a) * s * (w / 2 + 0.16), z + 0.75, 0.2, 0.2, hgt + 1.1, (0.95, 0.8, 0.45))
        k.box(cx - fx * 0.06, cy - fy * 0.06, z0 - 0.15, w + 0.5, 0.1, hgt + 0.3, (0.08, 0.06, 0.1), R=R)
        k.box(cx - fx * 0.12, cy - fy * 0.12, z0 - 0.3, w + 0.9, 0.04, hgt + 0.6, shade(col, 0.45), R=R, glow=True)
        k.star(cx, cy, z0 + hgt + 0.75, 0.45, (1.0, 0.85, 0.45), R=R, glow=True)
        card(self.node, self.g.world.cover_tex(gm[0]), -w / 2, w / 2, 0, hgt, Point3(cx + fx * 0.02, cy + fy * 0.02, z0), hdeg)
        price = 'Free' if gm[4] == 0 else '$%.2f' % gm[4]
        tex = boards.plaque(g_root(), gm[1][:24], f"{title}  ·  {price}  ·  {gm[5]} stars", 700, 150, False, col)
        card(self.node, tex, -w * 0.62, w * 0.62, -0.3, 0.3, Point3(cx + fx * (0.16 if self.art else 0.04), cy + fy * (0.16 if self.art else 0.04), z0 - 0.5), hdeg)
        # a pillar of light you can see across town
        bx_, by_ = x - fx * 1.3, y - fy * 1.3
        self.shrine_beams.append((bx_, by_, z))
        k.cyl(bx_, by_, z + 0.8, 0.22, 70, shade(col, 0.9), n=8, glow=True)
        k.cyl(bx_, by_, z + 0.8, 0.55, 3.0, shade(col, 0.6), n=10, r2=0.1, glow=True)
        self.circles.append((x, y, 1.2))
        p = (cx + fx * 2.2, cy + fy * 2.2)
        self.items.append((Point3(p[0], p[1], z + 1.6), f'Look at {gm[1]}', ('game', gm[0]), 2.2))
        self.lamp((cx + fx * 2.5, cy + fy * 2.5, z + 4.0), (1.0, 0.92, 0.8), 0.04)
        self.shrines.append(dict(gid=gm[0], name=gm[1], x=x, y=y, z=z, title=title, face=hdeg))

    def board(self, key, title, sub, x, y, hdeg):
        z = self.gz(x, y)
        a = math.radians(hdeg); fx, fy = math.sin(a), -math.cos(a)
        self.sign(title.upper(), sub + '. Press E to start', x, y, z + 2.4, hdeg, 4.6, 1.0, posts=True)
        self.k.box(x, y, z - 0.3, 5.4, 1.6, 0.42, shade(self.info['edge'], 1.1))
        self.items.append((Point3(x + fx * 1.8, y + fy * 1.8, z + 1.4), f'Play {title}', ('mg', 'city', key, 'start'), 2.2))
        self.lamp((x + fx * 2, y + fy * 2, z + 4), (1.0, 0.9, 0.7), 0.05)
        self.boards.append((key, title, x, y))

    # ================================================================ the sky: a dome of colour, a sun or moon, stars and clouds
    def _sky(self):
        zen, hor, sc, sh, stars, clouds, extra = SKY[self.genre]
        cx, cy = 0.0, self.y0 + self.D / 2
        R = 420.0
        b = Builder(); k = Kit(b, b)
        az = math.radians(25); e = sh * math.pi / 2 * 0.8 + 0.05
        fine.dome(b, R, -40, hor, zen, sun=((math.sin(az) * math.cos(e), math.cos(az) * math.cos(e), math.sin(e)), sc, {'moon': 60, 'planet': 40}.get(extra, 26), {'moon': 0.4, 'planet': 0.3}.get(extra, 0.75)))
        rng = np.random.default_rng(5)
        if stars:
            for i in range(260):
                a = rng.uniform(0, math.tau); e = rng.uniform(0.12, 1.45)
                r = R * 0.97
                k.gem(math.cos(a) * math.cos(e) * r, math.sin(a) * math.cos(e) * r, math.sin(e) * r - 40, rng.uniform(0.6, 1.6), rng.uniform(1.2, 3.0),
                      (1.0, 1.0, 1.0) if i % 5 else (0.8, 0.85, 1.0))
        # the sun / moon
        az = math.radians(25)
        e = sh * math.pi / 2 * 0.8 + 0.05
        sx, sy, sz = math.sin(az) * math.cos(e) * R * 0.9, math.cos(az) * math.cos(e) * R * 0.9, math.sin(e) * R * 0.9 - 40
        self.sun_at = (sx, sy, sz)
        # the light comes from where the sun is drawn (never lower than 24 degrees so streets aren't all shade)
        el = max(e, math.radians(24))
        self.theme['sun_dir'] = (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))
        if extra == 'planet':
            k.ball(sx, sy, sz + 40, 38, (0.45, 0.35, 0.75), level=2)
            k.ring(sx, sy, sz + 40, 62, 3.0, (0.75, 0.65, 1.0), n=48, R=rot_x(0.35))
            k.ball(-sx * 0.8, sy * 0.6, sz + 90, 10, (0.9, 0.85, 1.0), level=2)
        else:
            fine.orb(b, (sx, sy, sz), 22 if extra == 'moon' else 26, mix(sc, (1, 1, 1), 0.35), sc)
            if extra == 'moon':                  # a few grey seas on the moon
                d = np.array((sx, sy, sz)) / math.sqrt(sx * sx + sy * sy + sz * sz); u = np.cross((0, 0, 1.0), d); u /= np.linalg.norm(u); w = np.cross(d, u)
                for (p, q, r) in ((-7, 5, 5.5), (6, 9, 3.4), (3, -7, 6.0), (-10, -7, 2.8), (12, 0, 2.4)):
                    fine.orb(b, (np.array((sx, sy, sz)) + u * p + w * q) * 0.995, r, shade(mix(sc, (1, 1, 1), 0.35), 0.86))
        if clouds:
            for i in range(26):
                a = rng.uniform(0, math.tau); e = rng.uniform(0.12, 0.5)
                r = R * 0.8
                x, y, z = math.cos(a) * math.cos(e) * r, math.sin(a) * math.cos(e) * r, math.sin(e) * r - 40
                ccol = mix((1.0, 1.0, 1.0), hor, 0.25) if self.genre != 'pvp' else mix((1.0, 0.7, 0.55), hor, 0.3)
                fine.cloud(b, x, y, z, rng.uniform(11, 21), ccol, mix(ccol, zen, 0.38), seed=i, turn=a + math.pi / 2)
        if self.genre == 'puzzle':   # soft aurora ribbons
            for i in range(40):
                a = math.radians(-60 + i * 3)
                for band, col in ((0, (0.25, 0.9, 0.8)), (1, (0.55, 0.4, 1.0))):
                    r = R * 0.85
                    k.box(math.cos(a) * r, math.sin(a) * r, 90 + band * 30 + 12 * math.sin(i * 0.4), 14, 2, 24, col, R=rot_z(a + math.pi / 2))
        node = self.part('sky', b, (cx, cy, 0), glow=True)
        node.setTwoSided(True)
        node.setBin('background', 5); node.setDepthWrite(False)
        node.hide(look.SHADOW_MASK)
        self.sky_node = node

    # ---------------------------------------------------------------- a market street just inside the gate
    def _market(self):
        k, I, rng, y0 = self.k, self.info, self.rng, self.y0
        g = self.genre
        stripes = {'horror': ((0.35, 0.15, 0.35), (0.12, 0.1, 0.12)), 'pvp': ((0.7, 0.18, 0.18), (0.2, 0.3, 0.6)),
                   'cozy': ((0.9, 0.4, 0.45), (0.98, 0.95, 0.9)), 'puzzle': ((0.2, 0.25, 0.45), (0.1, 0.12, 0.2)),
                   'platformer': ((1.0, 0.5, 0.6), (1.0, 1.0, 1.0))}[g]
        goods = {'horror': [(1.0, 0.55, 0.2), (0.4, 0.9, 0.5), (0.5, 0.35, 0.6)], 'pvp': [(0.8, 0.82, 0.86), (0.75, 0.55, 0.3), (0.85, 0.25, 0.25)],
                 'cozy': [(0.95, 0.75, 0.45), (1.0, 0.55, 0.65), (0.6, 0.85, 0.5)], 'puzzle': [(0.45, 0.95, 1.0), (0.8, 0.55, 1.0), (1.0, 0.85, 0.5)],
                 'platformer': [(1.0, 0.45, 0.5), (0.5, 0.75, 1.0), (1.0, 0.9, 0.4)]}[g]
        names = {'horror': ['Candles', 'Old Maps', 'Lanterns', 'Charms', 'Night Bread', 'Curios', 'Bells', 'Herbs'],
                 'pvp': ['Blades', 'Shields', 'Arrows', 'Banners', 'Pies', 'Armour', 'Helmets', 'Boots'],
                 'cozy': ['Buns', 'Flowers', 'Tea Leaves', 'Honey', 'Jam', 'Yarn', 'Cakes', 'Books'],
                 'puzzle': ['Gears', 'Prisms', 'Maps', 'Glyphs', 'Lenses', 'Cubes', 'Circuits', 'Ink'],
                 'platformer': ['Candy', 'Balloons', 'Springs', 'Ice Cream', 'Kites', 'Coins', 'Stars', 'Jelly']}[g]
        self.stalls = []
        n = 0
        for side in (-1, 1):
            for yy in (y0 + 16, y0 + 27, y0 + 48, y0 + 60):
                x = side * 4.8
                kk = k.sub(x, yy, 0, R=rot_z(-math.pi / 2 if side < 0 else math.pi / 2))   # counters face the avenue
                kk.box(0, 0, 0, 3.2, 1.4, 1.0, (0.45, 0.32, 0.22))
                kk.box(0, -0.05, 1.0, 3.4, 1.6, 0.08, (0.6, 0.45, 0.3))
                for sx in (-1.6, 1.6):
                    for sy in (-0.7, 0.9):
                        kk.box(sx, sy, 0, 0.1, 0.1, 2.6, (0.35, 0.25, 0.18))
                awning(kk.sub(0, 1.25, 0), 3.9, 3.15, 2.62, 2.5, 7, stripes[0], stripes[1], 0.24)
                for i in range(6):
                    kk.box(-1.4 + i * 0.56, -0.72, 0.1, 0.5, 0.06, 0.82, (0.52, 0.37, 0.24) if i % 2 else (0.46, 0.32, 0.21))
                for i in range(7):
                    kk.ball(-1.3 + i * 0.43, -0.2, 1.18, 0.17, goods[i % 3], squash=0.8)
                kk.lantern(1.4, -0.75, 2.1, col=I['lamp'], s=0.8)
                self.rect(x - 0.8, yy - 1.7, x + 0.8, yy + 1.7)
                self.lamp((x - side * 1.0, yy, 2.4), I['lamp'], 0.12)
                self.stalls.append((x, yy, side, names[n % len(names)]))
                n += 1
        self.map.append(('plaza', -6, y0 + 10, 6, y0 + 66))

    # ---------------------------------------------------------------- pavements, crossings and flower beds
    def _pavements(self, x0, y0, x1, y1):
        I, k = self.info, self.k
        if self.art:
            self.notes.blocks.append((x0, y0, x1, y1))
        pave = mix(I['street'], (0.85, 0.82, 0.78), 0.35) if self.genre not in ('horror', 'puzzle') else shade(I['street'], 1.25)
        k.box((x0 + x1) / 2, (y0 + y1) / 2, -0.4, x1 - x0, y1 - y0, 0.52, pave)
        k.box((x0 + x1) / 2, (y0 + y1) / 2, -0.4, x1 - x0 - 4.6, y1 - y0 - 4.6, 0.55, I['block'])
        curb = shade(pave, 0.8)
        for (cx, cy, sx, sy) in (((x0 + x1) / 2, y0 + 0.12, x1 - x0, 0.24), ((x0 + x1) / 2, y1 - 0.12, x1 - x0, 0.24),
                                 (x0 + 0.12, (y0 + y1) / 2, 0.24, y1 - y0), (x1 - 0.12, (y0 + y1) / 2, 0.24, y1 - y0)):
            k.box(cx, cy, -0.3, sx, sy, 0.48, curb)

    def _crossings(self, xs, ys):
        k = self.k
        col = (0.92, 0.9, 0.85) if self.genre != 'puzzle' else (0.4, 0.9, 1.0)
        for x in xs[1:-1]:
            for y in ys[1:-1]:
                for s in (-1, 1):
                    for i in range(5):
                        k.box(x - 2.4 + i * 1.2, y + s * 5.6, 0.015, 0.6, 1.8, 0.02, col, glow=self.genre == 'puzzle')
                        k.box(x + s * 5.6, y - 2.4 + i * 1.2, 0.015, 1.8, 0.6, 0.02, col, glow=self.genre == 'puzzle')

    # ================================================================ the town layout (five of the six cities)
    def _town(self):
        I, k, rng, y0 = self.info, self.k, self.rng, self.y0
        W, D = self.W, self.D
        self.shrine_beams, self.boards = [], []
        xs = [-108.0, -72.0, -36.0, 0.0, 36.0, 72.0, 108.0]
        ys = [y0 + j * 36.0 for j in range(7)]
        self.xs, self.ys = xs, ys
        sw = 8.0
        # ground under everything, wider than the city so the edges fade into the fog
        k.box(0, y0 + D / 2, -0.6, W + 160, D + 160, 0.6, I['ground'])
        for x in xs[1:-1]:
            wd = 12.0 if x == 0 else sw
            k.box(x, y0 + D / 2, -0.55, wd, D, 0.57, I['street'])
            self.map.append(('street', x - wd / 2, y0, x + wd / 2, y0 + D))
        for y in ys[:-1]:
            k.box(0, y, -0.55, W, sw if y > y0 else 10, 0.57, I['street'])
            self.map.append(('street', -W / 2, y - sw / 2, W / 2, y + sw / 2))
        self._street_marks(xs, ys)
        roles = {}
        for c in ((2, 2), (3, 2), (2, 3), (3, 3)):
            roles[c] = 'plaza'
        shrine_blocks = [(0, 2), (5, 3), (1, 5), (4, 5)]
        for n, c in enumerate(shrine_blocks):
            roles[c] = ('shrine', n)
        roles[(1, 0)] = ('board', 'ring'); roles[(4, 0)] = ('board', 'seek')
        roles[(5, 1)] = ('arena',)
        roles[(5, 0)] = ('park', 0); roles[(0, 4)] = ('park', 1); roles[(2, 5)] = ('park', 2); roles[(5, 5)] = ('park', 3)
        games = [g for g in GAMES if g[3] == self.genre][:4]
        place_names = list(I['places'])
        for i in range(6):
            for j in range(6):
                x0 = xs[i] + (6 if xs[i] == 0 else sw / 2); x1 = xs[i + 1] - (6 if xs[i + 1] == 0 else sw / 2)
                b0 = ys[j] + (5 if j == 0 else sw / 2); b1 = ys[j + 1] - sw / 2 if j < 5 else ys[j + 1] - 3
                role = roles.get((i, j), 'build')
                if role == 'plaza':
                    continue
                if role == 'build':
                    self._pavements(x0, b0, x1, b1)
                else:
                    if self.art:
                        self.notes.lawns.append((x0, b0, x1, b1))
                    k.box((x0 + x1) / 2, (b0 + b1) / 2, -0.5, x1 - x0, b1 - b0, 0.54, I['block'])
                if role == 'build':
                    self.map.append(('block', x0, b0, x1, b1))
                    self._block(x0, b0, x1, b1)
                else:
                    self.map.append(('park', x0, b0, x1, b1))
                    cx, cy = (x0 + x1) / 2, (b0 + b1) / 2
                    self.parks.append((role, cx, cy, x0, b0, x1, b1))
                    if role[0] == 'shrine':
                        n = role[1]
                        self._park(x0, b0, x1, b1, plain=True)
                        if n < len(games):
                            face = 0 if j < 3 else (90 if i < 3 else -90)
                            if self.genre == 'puzzle' and n == 0:
                                self._maze(x0, b0, x1, b1)
                                self.shrine(games[n], cx, cy, 0, I['shrine_names'][n])
                            elif self.genre == 'platformer' and n == 1:
                                self._sky_stack(cx, cy, games[n], I['shrine_names'][n])
                            else:
                                self.shrine(games[n], cx, cy, face, I['shrine_names'][n])
                            self.places.append((I['shrine_names'][n], cx, cy - 6))
                    elif role[0] == 'arena':     # the genre game's own square
                        self.arena = (x0, b0, x1, b1)
                        for (ax, ay) in ((x0 + 2, b0 + 2), (x1 - 2, b0 + 2), (x0 + 2, b1 - 2), (x1 - 2, b1 - 2)):
                            self.tree(ax, ay)
                    elif role[0] == 'board':
                        self._park(x0, b0, x1, b1, plain=True)
                        key = role[1]
                        self.board(key, I[key], I[key + '_sub'], cx, cy + 2, 0)
                    else:
                        self._park(x0, b0, x1, b1)
                        self._landmark_small(role[1], cx, cy)
                        self.places.append((place_names[role[1]], cx, cy - 8))
        # the central plaza with its big landmark
        px0, px1, py0, py1 = xs[2] + sw / 2, xs[4] - sw / 2, ys[2] + sw / 2, ys[4] - sw / 2
        pcx, pcy = 0.0, (py0 + py1) / 2
        self.plaza = (pcx, pcy)
        k.box(pcx, pcy, -0.5, px1 - px0 + 8, py1 - py0 + 8, 0.55, shade(I['street'], 1.08))
        for r in (26, 20):
            k.ring(pcx, pcy, 0.06, r, 0.18, shade(I['street'], 0.8), n=48)
        self.map.append(('plaza', px0, py0, px1, py1))
        self._landmark_big(pcx, pcy)
        self.places.insert(0, (I['central'], pcx, pcy - 22))
        self.places.insert(0, ('City gate', 0.0, y0 + 3.0))
        # the gate you came in by, and walls / hedges around the city
        self._gate()
        self._edges()
        self._market()
        self._crossings(xs, ys)
        # street lamps and street trees
        self._street_props(xs, ys)
        # routes for the challenges
        self._routes(xs, ys)

    def _street_marks(self, xs, ys):
        I, k = self.info, self.k
        col = (0.95, 0.92, 0.85) if self.genre not in ('puzzle', 'horror') else (0.3, 0.9, 1.0) if self.genre == 'puzzle' else (0.4, 0.38, 0.36)
        glow = self.genre == 'puzzle'
        y0 = self.y0
        for x in xs[1:-1]:
            for y in np.arange(y0 + 8, y0 + self.D - 4, 6.0):
                if any(abs(y - yy) < 6 for yy in self.ys_cache(ys)):
                    continue
                k.box(x, y, 0.01, 0.18, 2.4, 0.02, col, glow=glow)
        for yy in ys[1:-1]:
            for x in np.arange(-self.W / 2 + 4, self.W / 2 - 4, 6.0):
                if any(abs(x - xx) < 6.5 for xx in xs):
                    continue
                k.box(x, yy, 0.01, 2.4, 0.18, 0.02, col, glow=glow)

    @staticmethod
    def ys_cache(ys):
        return ys

    # ---------------------------------------------------------------- blocks of houses
    def _block(self, x0, y0, x1, y1):
        rng = self.rng
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        lots = [(x0, y0, mx, my), (mx, y0, x1, my), (x0, my, mx, y1), (mx, my, x1, y1)]
        for (a0, b0, a1, b1) in lots:
            lx, ly = (a0 + a1) / 2, (b0 + b1) / 2
            # face the nearest street side of the block
            dists = [(ly - y0, 0), (y1 - ly, 180), (lx - x0, -90), (x1 - lx, 90)]
            face = min(dists)[1]
            if rng.random() < 0.13:
                self._garden(a0, b0, a1, b1)
                continue
            w = rng.uniform(8.0, min(11.5, a1 - a0 - 1.6)); d = rng.uniform(7.5, min(11.0, b1 - b0 - 1.6))
            if face in (90, -90):
                w, d = d, w
            h = rng.uniform(self.info['hmin'], self.info['hmax'])
            if self.genre == 'puzzle' and rng.random() < 0.35:
                h *= 1.4
            ox = rng.uniform(-0.6, 0.6); oy = rng.uniform(-0.6, 0.6)
            self.house(lx + ox, ly + oy, w, d, h, face)
            self.map.append(('bld', lx + ox - (w if face in (0, 180) else d) / 2, ly + oy - (d if face in (0, 180) else w) / 2,
                             lx + ox + (w if face in (0, 180) else d) / 2, ly + oy + (d if face in (0, 180) else w) / 2,
                             self._last_col))

    def house(self, x, y, w, d, h, face):
        """w is the width of the front, d the depth; face: 0 front faces -y, 180 +y, 90 +x, -90 -x"""
        I, rng = self.info, self.rng
        a = math.radians(face)
        kk = self.k.sub(x, y, 0, R=rot_z(a))
        wall_no = int(rng.integers(len(I['walls']))); col = I['walls'][wall_no]
        self._last_col = col
        roof_no = int(rng.integers(len(I['roofs']))); roof = I['roofs'][roof_no]
        if self.art:
            self.notes.houses.append(dict(x=x, y=y, w=w, d=d, h=h, face=face, roof=roof_no, wall=wall_no))
        fw, fd = (w, d) if face in (0, 180) else (d, w)
        style = self.genre
        self.fronts.append((x + math.sin(a) * d / 2, y - math.cos(a) * d / 2, face, h, w))
        if style == 'platformer':
            self._candy(kk, x, y, w, d, h, col, fw, fd, np.array([x, y, 0.0]) + rot_z(a) @ np.array([0, -d / 2 - 1.9, 0]))
            return
        self.rect(x - fw / 2, y - fd / 2, x + fw / 2, y + fd / 2)
        tilt = rot_z(rng.uniform(-0.04, 0.04)) if style == 'horror' else None
        kk.box(0, 0, -0.2, w, d, h + 0.2, col, R=tilt, jit=0.03)
        # base band and corner trims
        kk.box(0, 0, -0.2, w + 0.2, d + 0.2, 0.7, shade(col, 0.7))
        trim = shade(col, 0.75) if style != 'puzzle' else None
        for sx in (-1, 1):
            for sy in (-1, 1):
                if style == 'puzzle':
                    kk.box(sx * w / 2, sy * d / 2, 0, 0.14, 0.14, h, I['glass'][int(rng.integers(2))], glow=True)
                else:
                    kk.box(sx * w / 2, sy * d / 2, 0, 0.32, 0.32, h, trim)
        # windows on all four sides
        self._windows(kk, w, d, h, col)
        # the front door
        dc = shade(col, 0.45) if style != 'puzzle' else (0.3, 0.9, 1.0)
        if style == 'puzzle':
            kk.box(0, -d / 2 - 0.06, 0, 1.4, 0.14, 2.3, dc, glow=True); kk.box(0, -d / 2 - 0.1, 2.3, 1.8, 0.2, 0.18, shade(col, 0.6))
        else:                                # a round-topped plank door in a stone frame
            arch_wall(kk, 2.0, 2.75, 1.35, 2.35, 0.3, shade(col, 0.72), y=-d / 2 - 0.24, p=3.0, bevel=0.07, n=9, legs=1)
            kk.box(0, -d / 2 - 0.02, 0, 1.4, 0.14, 2.32, shade((0.5, 0.3, 0.19), 0.7 if style == 'horror' else 1.0)); kk.ball(0.42, -d / 2 - 0.14, 1.1, 0.06, (0.85, 0.65, 0.3))
        kk.box(0, -d / 2 - 0.6, -0.2, 2.4, 1.0, 0.32, shade(I['street'], 0.9))
        if style in ('cozy', 'pvp'):
            awn = [(0.9, 0.35, 0.35), (0.35, 0.55, 0.85), (0.45, 0.7, 0.45), (0.95, 0.7, 0.3)][int(rng.integers(4))]
            for i in range(5):
                kk.box(-1.2 + i * 0.6, -d / 2 - 0.55, 2.55, 0.6, 1.0, 0.08, awn if i % 2 == 0 else (0.97, 0.95, 0.9), R=rot_x(0.3))
        # the roof
        if style == 'horror':
            rh = rng.uniform(2.8, 4.6)
            kk.roof(0, 0, h, d + 0.8 if w > d else w + 0.8, w + 0.8 if w > d else d + 0.8, rh, roof, R=rot_z(math.pi / 2) if w > d else None)
            if rng.random() < 0.6:
                kk.box(w * 0.25, d * 0.2, h, 0.8, 0.8, rh + 1.2, shade(col, 0.6))
                self.chimneys.append(tuple(kk.p(w * 0.25, d * 0.2, h + rh + 1.3)))
            if rng.random() < 0.4:
                kk.cyl(-w / 2 + 0.5, -d / 2 + 0.5, 0, 1.0, h + 1.5, shade(col, 0.9), n=8)
                kk.cone(-w / 2 + 0.5, -d / 2 + 0.5, h + 1.5, 1.4, 3.5, roof, n=8)
        elif style == 'cozy':
            rh = rng.uniform(2.2, 3.4)
            kk.roof(0, 0, h, d + 1.0 if w > d else w + 1.0, w + 1.0 if w > d else d + 1.0, rh, roof, R=rot_z(math.pi / 2) if w > d else None)
            kk.box(w * 0.3, d * 0.1, h, 0.7, 0.7, rh + 0.8, (0.7, 0.45, 0.4))
            self.chimneys.append(tuple(kk.p(w * 0.3, d * 0.1, h + rh + 0.9)))
            for i in range(3):   # flower boxes under the front windows
                kk.box(-w / 3 + i * w / 3, -d / 2 - 0.2, 1.0, 1.0, 0.3, 0.25, (0.55, 0.35, 0.25))
                kk.ball(-w / 3 + i * w / 3, -d / 2 - 0.2, 1.3, 0.25, [(1.0, 0.5, 0.6), (1.0, 0.85, 0.4), (0.8, 0.6, 1.0)][i], squash=0.6)
        elif style == 'pvp':
            kk.box(0, 0, h, w + 0.4, d + 0.4, 0.4, shade(col, 0.85))
            for i in range(int(w // 1.4)):
                for sy in (-1, 1):
                    kk.box(-w / 2 + 0.5 + i * 1.4, sy * (d / 2), h + 0.4, 0.7, 0.4, 0.7, shade(col, 0.9))
            for i in range(int(d // 1.4)):
                for sx in (-1, 1):
                    kk.box(sx * (w / 2), -d / 2 + 0.5 + i * 1.4, h + 0.4, 0.4, 0.7, 0.7, shade(col, 0.9))
            bc = roof if roof[0] > 0.5 or roof[2] > 0.5 else (0.62, 0.22, 0.2)
            kk.box(-w / 4, -d / 2 - 0.08, h * 0.35, 1.2, 0.06, h * 0.55, bc)
            kk.box(w / 4, -d / 2 - 0.08, h * 0.35, 1.2, 0.06, h * 0.55, bc)
            if rng.random() < 0.35:
                kk.cyl(w / 2 - 0.6, d / 2 - 0.6, 0, 1.6, h + 4, shade(col, 0.95), n=10)
                kk.cone(w / 2 - 0.6, d / 2 - 0.6, h + 4, 2.1, 4.0, roof, n=10)
        elif style == 'puzzle':
            g = I['glass'][int(rng.integers(len(I['glass'])))]
            for zz in np.arange(3.0, h, 6.0):
                kk.box(0, 0, zz, w + 0.12, d + 0.12, 0.12, g, glow=True)
            kk.box(0, 0, h, w + 0.3, d + 0.3, 0.3, g, glow=True)
            r = rng.random()
            if r < 0.3:
                kk.cone(0, 0, h + 0.3, min(w, d) * 0.6, h * 0.35, (0.16, 0.18, 0.3), n=4, R=rot_z(math.pi / 4))
            elif r < 0.55:
                kk.cyl(0, 0, h, 0.12, 8.0, g, n=5, glow=True)
                kk.gem(0, 0, h + 8.4, 0.5, 1.0, g, glow=True)
        if self.lamps is not None and rng.random() < 0.18 and style != 'puzzle':
            g = I['glass'][0]
            fx, fy = math.sin(a), -math.cos(a)
            self.lamp((x + fx * (fd / 2 + 1.5), y + fy * (fd / 2 + 1.5), 2.6), shade(g, 0.8), 0.12)

    def _windows(self, kk, w, d, h, col):
        I, rng = self.info, self.rng
        floors = max(1, int((h - 1.0) / 3.2))
        style = self.genre
        for side in range(4):
            L = w if side < 2 else d
            n = max(1, int(L / 3.0))
            for fl in range(floors):
                z = 1.2 + fl * 3.2
                for c in range(n):
                    u = -L / 2 + (c + 0.5) * L / n
                    if side == 0 and fl == 0 and abs(u) < 1.6:
                        continue    # leave room for the door
                    lit = rng.random() < I['lit']
                    gcol = I['glass'][int(rng.integers(len(I['glass'])))] if lit else shade(col, 0.35)
                    ww, hh = (0.9, 1.3) if style != 'puzzle' else (L / n * 0.7, 2.2)
                    if side == 0:
                        x, y, sx, sy = u, -d / 2 - 0.04, ww, 0.1
                    elif side == 1:
                        x, y, sx, sy = u, d / 2 + 0.04, ww, 0.1
                    elif side == 2:
                        x, y, sx, sy = -w / 2 - 0.04, u, 0.1, ww
                    else:
                        x, y, sx, sy = w / 2 + 0.04, u, 0.1, ww
                    if style != 'puzzle':
                        kk.box(x, y, z - 0.08, sx + 0.18 if sx > 0.5 else 0.06, sy + 0.18 if sy > 0.5 else 0.06, hh + 0.16, shade(col, 0.55))
                        if style == 'cozy' and lit:
                            sc_ = (0.45, 0.6, 0.75) if (int(u * 7) % 2) else (0.55, 0.7, 0.45)
                            for sgn in (-1, 1):
                                if sx > 0.5:
                                    kk.box(x + sgn * (ww / 2 + 0.25), y, z, 0.4, 0.08, hh, sc_)
                                else:
                                    kk.box(x, y + sgn * (ww / 2 + 0.25), z, 0.08, 0.4, hh, sc_)
                    kk.box(x, y, z, sx, sy, hh, gcol if lit else shade(gcol, 0.8), glow=lit)
                    if style == 'horror' and not lit and rng.random() < 0.5:
                        kk.box(x, y, z + hh * 0.3, sx * 1.2 if sx > 0.5 else 0.14, sy * 1.2 if sy > 0.5 else 0.14, 0.14, (0.4, 0.3, 0.22))
                    if style in ('cozy', 'horror', 'pvp'):
                        kk.box(x, y, z - 0.12, sx + (0.3 if sx > 0.5 else 0.1), sy + (0.3 if sy > 0.5 else 0.1), 0.1, shade(col, 0.6))

    def _candy(self, kk, x, y, w, d, h, col, fw, fd, fp):
        """Bounce Town houses: stacked candy blocks with a flat roof you can stand on, and a bounce pad in front"""
        rng = self.rng
        cols = self.info['walls']
        z = 0.0
        n = 2 if h < 7 else 3
        hs = [h / n] * n
        for i, hh in enumerate(hs):
            c = cols[(cols.index(col) + i) % len(cols)]
            kk.box(0, 0, z, w - i * 0.4, d - i * 0.4, hh, c)
            kk.box(0, 0, z + hh - 0.25, w - i * 0.4 + 0.3, d - i * 0.4 + 0.3, 0.25, (1, 1, 1))
            z += hh
        kk.box(0, -d / 2 - 0.05, 0, 1.4, 0.12, 2.3, shade(col, 0.6))
        for i in range(int(w // 2.2)):
            kk.ball(-w / 2 + 1.1 + i * 2.2, -d / 2, h * 0.5, 0.45, (0.7, 0.95, 1.0), squash=1.0, glow=True)
        tw, td = fw - (n - 1) * 0.4, fd - (n - 1) * 0.4
        self.plats.append((x - fw / 2, y - fd / 2, x + fw / 2, y + fd / 2, h, h + 0.5))
        self.roofs.append((x, y, h, fw, fd))
        # a coin or a star on some roofs, and the bounce pad
        if rng.random() < 0.5:
            kk.cyl(0, 0, h, 0.6, 0.12, (1.0, 0.85, 0.3), n=12, glow=True)
            if self.art:
                self.notes.houses[-1]['coin'] = True
        if math.hypot(fp[0] - ROOM_AT[0], fp[1] - self.y0 - ROOM_AT[1]) < 5:
            fp = (fp[0], fp[1] - 3.3)                    # this house can be entered (cityrooms.Door): its trampoline stands beside the door
        self.k.cyl(fp[0], fp[1], -0.1, 1.0, 0.35, (0.85, 0.2, 0.3), n=14)
        self.k.cyl(fp[0], fp[1], 0.25, 0.85, 0.12, (1.0, 0.45, 0.5), n=14, glow=True)
        self.springs.append((fp[0], fp[1], 1.1, 0.0, math.sqrt(40 * (h + 1.6)) + 1.0))
        self.plats.append((fp[0] - 0.9, fp[1] - 0.9, fp[0] + 0.9, fp[1] + 0.9, 0.0, 0.2))

    def _garden(self, x0, y0, x1, y1):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for i in range(4):
            self.tree(cx + self.rng.uniform(-4, 4), cy + self.rng.uniform(-4, 4))
        if self.genre == 'horror':
            for i in range(6):
                self._grave(cx - 4 + (i % 3) * 3.5, cy - 2 + (i // 3) * 4)

    def _park(self, x0, y0, x1, y1, plain=False):
        k, rng = self.k, self.rng
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        n_park = len(self.parks) - 1
        g = self.genre
        lawn = {'horror': (0.18, 0.24, 0.17), 'pvp': (0.42, 0.5, 0.3), 'cozy': (0.45, 0.7, 0.38), 'puzzle': (0.1, 0.14, 0.18),
                'platformer': (0.55, 0.88, 0.45)}.get(g, (0.4, 0.6, 0.3))
        k.box(cx, cy, -0.48, x1 - x0 - 1, y1 - y0 - 1, 0.55, lawn)
        # a low border and corner trees
        bc = shade(self.info['edge'], 1.1)
        for (ax, ay) in ((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x0 + 2, y1 - 2), (x1 - 2, y1 - 2)):
            self.tree(ax, ay)
        k.box(cx, y0 + 0.4, 0, x1 - x0 - 1, 0.3, 0.35, bc); k.box(cx, y1 - 0.4, 0, x1 - x0 - 1, 0.3, 0.35, bc)
        k.box(x0 + 0.4, cy, 0, 0.3, y1 - y0 - 1, 0.35, bc); k.box(x1 - 0.4, cy, 0, 0.3, y1 - y0 - 1, 0.35, bc)
        if plain:
            return
        for i in range(6):
            a = i / 6 * math.tau
            x, y = cx + math.cos(a) * 9, cy + math.sin(a) * 9
            if self.art:
                self.notes.beds.append((x, y, i, n_park))
            if g == 'horror':
                self._grave(x, y)
            elif g == 'cozy':
                k.ball(x, y, 0, 0.9, [(1.0, 0.55, 0.65), (1.0, 0.85, 0.4), (0.8, 0.6, 1.0)][i % 3], squash=0.5)
            elif g == 'puzzle':
                k.box(x, y, 0, 1.2, 1.2, 1.2, (0.2, 0.25, 0.4)); k.box(x, y, 1.2, 1.25, 1.25, 0.06, self.info['glass'][i % 2], glow=True)
                self.circles.append((x, y, 0.8))
            elif g == 'platformer':
                self.mushroom(x, y, rng.uniform(1.5, 3.0))
            else:
                k.box(x, y, 0, 0.6, 0.6, 1.4, (0.5, 0.4, 0.3)); self.circles.append((x, y, 0.4))

    # ---------------------------------------------------------------- props
    def tree(self, x, y):
        k, rng, g = self.k, self.rng, self.genre
        z = self.gz(x, y)
        if g == 'horror':
            h = rng.uniform(4.5, 7.5); fine.tree(self.b, 'bare', x, y, z, h, int(rng.integers(50)), bark=(0.27, 0.23, 0.22))
        elif g == 'puzzle':
            h = rng.uniform(3, 5)
            k.cyl(x, y, z, 0.12, h, (0.3, 0.35, 0.5), n=5)
            k.gem(x, y, z + h, 0.8, 1.6, self.info['glass'][int(rng.integers(2))], glow=True)
        elif g == 'platformer':
            self.mushroom(x, y, rng.uniform(2.0, 3.5)); return
        elif g == 'pvp':
            h = rng.uniform(4, 6)
            fine.tree(self.b, 'fir', x, y, z, h * 1.15, int(rng.integers(50)), (0.24, 0.4, 0.29))
        else:
            h = rng.uniform(3.5, 5.5)
            cc = [(0.45, 0.68, 0.35), (0.92, 0.62, 0.72), (0.95, 0.8, 0.4), (0.38, 0.6, 0.32)][int(rng.integers(4))]
            fine.tree(self.b, 'round', x, y, z, h * 1.1, int(rng.integers(50)), shade(cc, 0.9))
            k.cyl(x, y, z + 0.01, h * 0.32, 0.02, shade(self.info['block'], 0.6), n=10)
        if self.art:
            self.notes.trees.append((x, y, h))
        self.circles.append((x, y, 0.35))

    def mushroom(self, x, y, h):
        k = self.k
        i = int(self.rng.integers(3)); c = [(0.86, 0.32, 0.34), (0.36, 0.54, 0.84), (0.92, 0.62, 0.28)][i]
        if self.art:
            self.notes.shrooms.append((x, y, h, i))
        inn.shroom(k.sub(x, y, 0), h - 0.2, 1.4, c, 0.7)
        self.circles.append((x, y, 0.4))

    def _grave(self, x, y):
        k = self.k
        inn.headstone(k.sub(x, y, 0, rot_z(0.12 * math.sin(x * 3 + y)) @ rot_y(0.09 * math.sin(x + y * 5))), int(abs(x * 7 + y * 3)) % 3)
        k.box(x, y - 0.75, -0.05, 1.0, 1.4, 0.12, (0.15, 0.2, 0.14))
        if self.art:
            self.notes.graves.append((x, y))
        self.circles.append((x, y, 0.5))

    def street_lamp(self, x, y):
        k, I = self.k, self.info
        z = self.gz(x, y)
        g = self.genre
        pole = (0.12, 0.11, 0.13) if g != 'platformer' else (1.0, 1.0, 1.0)
        if g == 'puzzle':
            k.box(x, y, z, 0.16, 0.16, 5.0, I['glass'][0], glow=True)
            k.box(x, y, z + 5.0, 0.6, 0.6, 0.12, I['glass'][1], glow=True)
        else:
            k.shape(organic.turned([(0.24, 0), (0.24, 0.1), (0.13, 0.3), (0.1, 0.9), (0.14, 1.0), (0.07, 1.1), (0.06, 3.9), (0.15, 4.12), (0.12, 4.2)], pole if g == 'platformer' else (0.2, 0.18, 0.2), 9), x, y, z)
            k.lantern(x, y, z + 4.2, col=I['lamp'], metal=pole, s=1.3)
        if self.art:
            self.notes.lamps.append((x, y))
        self.circles.append((x, y, 0.15))
        self.lamp((x, y, z + 4.6), shade(I['lamp'], 0.9), 0.06)

    def _street_props(self, xs, ys):
        rng = self.rng
        y0 = self.y0
        for x in xs[1:-1]:
            off = 7.0 if x == 0 else 5.2
            for y in np.arange(y0 + 12, y0 + self.D - 6, 18.0):
                if any(abs(y - yy) < 7 for yy in ys):
                    continue
                s = 1 if int((y - y0) / 18) % 2 else -1
                self.street_lamp(x + s * off, y)
                if self.genre in ('cozy', 'pvp', 'platformer') and rng.random() < 0.6:
                    self.tree(x - s * off, y + 4)
        for yy in ys[1:-1]:
            for x in np.arange(-self.W / 2 + 12, self.W / 2 - 6, 18.0):
                if any(abs(x - xx) < 8 for xx in xs):
                    continue
                s = 1 if int(x / 18) % 2 else -1
                self.street_lamp(x, yy + s * 5.2)
        if self.genre == 'cozy':   # string lights across the main avenue
            for y in np.arange(y0 + 14, y0 + 70, 9.0):
                self.k.string_lights((-6.5, y, 5.2), (6.5, y, 5.2), 14, 0.9, [(1.0, 0.85, 0.5), (1.0, 0.55, 0.6), (0.6, 0.85, 1.0)])
        elif self.genre == 'pvp':  # pennants across the avenue
            for y in np.arange(y0 + 12, y0 + 72, 10.0):
                self.k.string_lights((-6.5, y, 6.2), (6.5, y, 6.2), 12, 1.2, [(0.85, 0.2, 0.2), (0.25, 0.35, 0.8), (0.95, 0.8, 0.4)], r=0.16)
        elif self.genre == 'horror':  # little hanging lanterns
            for y in np.arange(y0 + 14, y0 + 72, 12.0):
                self.k.string_lights((-6.5, y, 5.0), (6.5, y, 5.0), 8, 1.4, [(1.0, 0.6, 0.25), (0.5, 1.0, 0.6)], r=0.12)
        elif self.genre == 'platformer':
            for y in np.arange(y0 + 12, y0 + 72, 8.0):
                self.k.string_lights((-6.5, y, 5.5), (6.5, y, 5.5), 12, 1.0, [(1.0, 0.45, 0.5), (0.5, 0.75, 1.0), (1.0, 0.9, 0.4), (0.6, 0.95, 0.55)], r=0.14)
        elif self.genre == 'puzzle':  # glowing cubes that float and turn above the streets
            for i in range(16):
                x = float(rng.choice([-72.0, -36.0, 0.0, 36.0, 72.0])); y = y0 + rng.uniform(14, self.D - 14)
                b = Fine(False); kc = Kit(b, b)
                s_ = rng.uniform(0.8, 1.6)
                kc.box(0, 0, -s_ / 2, s_, s_, s_, self.info['glass'][i % 3], glow=True)
                at = (x, y, rng.uniform(7, 12)); n = self.shape('pri_float_' + 'abc'[i % 3], at, s_) or self.part('fcube', b, at, glow=True)
                n.setHpr(rng.uniform(0, 90), rng.uniform(0, 90), 0)
                self.spin.append((n, rng.uniform(15, 40), rng.uniform(10, 25), 0))

    # ---------------------------------------------------------------- the gate and the edges of town
    def _gate(self):
        k, I, y0 = self.k, self.info, self.y0
        col = I['edge']
        gy = y0 - 0.5
        for sx in (-1, 1):
            c = np.array(shade(col, 1.1))
            k.shape(organic.turned([(2.05, 0), (1.95, 0.5), (1.7, 1.0), (1.6, 8.8), (1.95, 9.4), (1.95, 10.4), (1.6, 10.4)], [c * 0.75, c * 0.9, c, c * 1.05, c * 1.15, c * 1.1, c * 0.6], 26), sx * 5.7, gy, 0)
            r = np.array(I['roofs'][0]); k.shape(organic.turned([(2.4, 10.2), (2.3, 10.5), (1.3, 12.0), (0.4, 14.2), (0, 14.6)], [r * 0.55, r * 1.05, r * 0.95, r * 1.08, r], 26), sx * 5.7, gy, 0)
            window(k, sx * 5.7, gy + 1.62, 5.4, 0.7, 1.5, tuple(c * 0.9), rot_z(math.pi), inner=I['glass'][0], outer=shade(I['glass'][0], 0.6))
        arch_wall(k.sub(0, gy, 0, rot_z(math.pi)), 9.4, 9.6, 7.9, 7.5, 2.2, shade(col, 1.0), y=-1.1, p=9.0, bevel=0.18, n=17)
        bazaar_lit(k.sub(0, gy, 0, rot_z(math.pi)), -0.5, 7.9, 7.5, shade(self.h.col, 0.85), shade(self.h.col, 0.3))
        self.sign(self.name.upper(), f'{I["sub"]}  ·  4 hidden games to find', 0, gy + 1.25, 8.5, 180, 7.0, 1.4, posts=False)
        self.items.append((Point3(0, y0 + 1.4, 1.4), f'Leave {self.name}', ('leave_hall',), 1.8))
        self.rect(-self.W / 2, gy - 1.2, self.W / 2, gy + 1.2)

    def _outside(self, x, y, gap):
        """the nearest place on the line from the middle of town through (x, y) that is at least gap beyond the wall"""
        cy = self.y0 + self.D / 2; dx, dy = x, y - cy
        t = min((self.W / 2 + gap) / max(1e-6, abs(dx)), (self.D / 2 + gap) / max(1e-6, abs(dy)))
        return (dx * t, cy + dy * t) if t > 1 else (x, y)

    def _edges(self):
        k, I, rng, y0 = self.k, self.info, self.rng, self.y0
        W, D = self.W, self.D
        col = I['edge']
        h = {'horror': 4.0, 'pvp': 8.0, 'cozy': 2.4, 'puzzle': 6.0, 'platformer': 3.0}.get(self.genre, 4.0)
        for (x0, yy0, x1, yy1) in ((-W / 2 - 1, y0, -W / 2 + 1, y0 + D), (W / 2 - 1, y0, W / 2 + 1, y0 + D),
                                   (-W / 2, y0 - 1, W / 2, y0 + 1), (-W / 2, y0 + D - 1, W / 2, y0 + D + 1)):
            k.box((x0 + x1) / 2, (yy0 + yy1) / 2, 0, x1 - x0, yy1 - yy0, h, col)
            self.rect(x0, yy0, x1, yy1)
        # towers along the town wall and a skyline beyond it, fading into the fog
        for i in range(28):
            t = i / 28
            per = 2 * (W + D)
            s = t * per
            if s < W:
                x, y = -W / 2 + s, y0 + D
            elif s < W + D:
                x, y = W / 2, y0 + D - (s - W)
            elif s < 2 * W + D:
                x, y = W / 2 - (s - W - D), y0
            else:
                x, y = -W / 2, y0 + (s - 2 * W - D)
            if abs(y - y0) < 1 and abs(x) < 14:
                continue
            c = np.array(shade(col, 0.95)); H = h + 3
            k.shape(organic.turned([(1.9, 0), (1.6, 0.8), (1.5, H - 0.9), (1.85, H - 0.5), (1.85, H), (0, H)], [c * 0.75, c * 0.95, c, c * 1.12, c * 1.15, c], 16), x, y, 0)
            if self.genre in ('horror', 'pvp', 'cozy'):
                r = np.array(I['roofs'][i % len(I['roofs'])]); k.shape(organic.turned([(2.2, H - 0.1), (2.1, H + 0.15), (0.9, H + 1.9), (0, H + 3.2)], [r * 0.55, r * 1.05, r * 0.95, r * 1.1], 16), x, y, 0)
        for i in range(40):
            a = i / 40 * math.tau
            r = rng.uniform(1.25, 1.5)
            x, y = math.cos(a) * W / 2 * r, y0 + D / 2 + math.sin(a) * D / 2 * r
            hh = rng.uniform(15, 45) if self.genre != 'cozy' else rng.uniform(8, 18)
            c = mix(col, self.theme['fog'][1], 0.55)
            if self.genre in ('cozy', 'platformer'):
                k.ball(x, y, -3, hh * 0.6, mix(I['ground'], self.theme['fog'][1], 0.4), squash=0.6, glow=True)
            elif self.genre == 'puzzle':
                w = rng.uniform(8, 14); f = np.array(self.theme['fog'][1]); c = np.array(c); x, y = self._outside(x, y, w)
                self.gl.soft(*fine.far_tower(x, y, w, hh, f, c * 1.5 + (0.02, 0.03, 0.07), int(i)))
            elif self.genre == 'horror' and i % 3 == 0:              # crooked spires over a dark ridge
                x, y = self._outside(x, y, 8.0)
                f = np.array(self.theme['fog'][1]); s = organic.turned([(3.4, -2), (3.0, hh * 0.6), (3.6, hh * 0.62), (0.9, hh * 0.9), (0, hh * 1.1)], [f, f * 0.8 + 0.01, f * 0.7, f * 0.75, f * 0.75], 6)
                k.shape(s, x, y, 0, glow=True)
            else:
                f = np.array(self.theme['fog'][1])
                foot = rng.uniform(26, 44); x, y = self._outside(x, y, foot * 1.35 + 4)
                fine.peak(self.gl, x, y, -4, foot, hh * (0.55 if self.genre == 'horror' else 1.1), f * (0.62 if self.genre == 'horror' else 0.78) + (0.0, 0.0, 0.02), f, seed=i, snow=f * (0.6 if self.genre == 'horror' else 0.98) + 0.01)

    # ---------------------------------------------------------------- landmarks
    def _landmark_big(self, x, y):
        k, I, g = self.k, self.info, self.genre
        col = self.h.col
        if g == 'horror':      # the old chapel with a tall steeple, graves all around
            k.box(x, y + 4, 0, 12, 20, 9, (0.3, 0.28, 0.3)); self.rect(x - 6, y - 6, x + 6, y + 14)
            k.roof(x, y + 4, 9, 13, 21, 6, (0.14, 0.13, 0.15))
            k.box(x, y - 7, 0, 5, 5, 20, (0.32, 0.3, 0.32)); self.rect(x - 2.5, y - 9.5, x + 2.5, y - 4.5)
            k.cone(x, y - 7, 20, 3.8, 11, (0.2, 0.18, 0.21), n=4, R=rot_z(math.pi / 4))
            for sx in (-1, 1):                    # corner buttresses, a belt of stone, a round-topped door and tall lit windows
                for yy in (-9.4, -4.8):
                    k.box(x + sx * 2.55, y + yy, 0, 0.8, 0.8, 17.0, (0.36, 0.34, 0.37)); k.cone(x + sx * 2.55, y + yy, 17.0, 0.62, 2.0, (0.22, 0.2, 0.23), n=4, R=rot_z(math.pi / 4))
                for yy in (0, 5, 10):
                    k.box(x + sx * 6.2, y + yy, 0, 0.9, 1.0, 7.0, (0.35, 0.33, 0.35))
                    window(k, x + sx * 6.05, y + yy + 2.4, 2.6, 1.1, 3.6, (0.4, 0.38, 0.4), rot_z(sx * math.pi / 2), inner=(0.7, 1.0, 0.62), outer=(0.2, 0.55, 0.36))
            for zz in (5.4, 12.4, 19.7):
                k.box(x, y - 7, zz, 5.5, 5.5, 0.35, (0.4, 0.38, 0.41))
            window(k, x, y - 9.55, 6.6, 1.2, 4.2, (0.42, 0.4, 0.43), inner=(0.7, 1.0, 0.62), outer=(0.2, 0.55, 0.36))
            arch_wall(k.sub(x, y - 9.5, 0), 3.6, 5.0, 2.2, 4.1, 0.5, (0.42, 0.4, 0.43), y=-0.45, p=3.2, bevel=0.1, n=13)
            k.ring(x, y - 9.6, 15, 1.3, 0.12, (0.5, 1.0, 0.6), n=20, R=rot_x(math.pi / 2), glow=True)
            k.cyl(x, y - 9.6, 15 - 1.2, 1.1, 0.05, (0.4, 0.9, 0.55), n=16, R=rot_x(math.pi / 2), glow=True)
            k.box(x, y - 9.55, 0, 2.2, 0.16, 4.0, (0.3, 0.19, 0.13))
            for i in range(24):
                a = i / 24 * math.tau
                self._grave(x + math.cos(a) * 22, y + math.sin(a) * 22)
            self.lamp((x, y - 12, 5), (0.5, 1.0, 0.6), 0.03)
        elif g == 'pvp':       # Champions' Ring: a stone arena with a giant sword in the middle
            R = 20
            for i in range(32):
                a = i / 32 * math.tau
                if min(abs(((a - q) + math.pi) % math.tau - math.pi) for q in (math.pi / 2, -math.pi / 2, 0, math.pi)) < 0.12:
                    continue
                cx, cy = x + math.cos(a) * R, y + math.sin(a) * R
                k.box(cx, cy, 0, 4.2, 2.0, 4.0, (0.6, 0.56, 0.52), R=rot_z(a + math.pi / 2))
                k.box(x + math.cos(a) * (R + 1.4), y + math.sin(a) * (R + 1.4), 0, 4.2, 1.6, 5.6, (0.55, 0.52, 0.5), R=rot_z(a + math.pi / 2))
                self.circles.append((cx, cy, 1.6))
                if i % 4 == 1:
                    k.cyl(x + math.cos(a) * (R + 1.4), y + math.sin(a) * (R + 1.4), 5.6, 0.08, 4, (0.2, 0.2, 0.2), n=4)
                    k.box(x + math.cos(a) * (R + 1.4) + 0.6, y + math.sin(a) * (R + 1.4), 8, 1.2, 0.05, 1.4, (0.8, 0.2, 0.2) if i % 8 == 1 else (0.2, 0.35, 0.8))
            k.cyl(x, y, -0.4, R - 1, 0.45, (0.85, 0.75, 0.55), n=32)
            k.cyl(x, y, 0, 2.6, 1.6, (0.5, 0.48, 0.46), n=10); self.circles.append((x, y, 2.6))
            inn.sword(inn._to(k, 'metal'), x, y, 1.5, 6.2)
            for a in (0.8, 2.4, 3.9, 5.5):
                bx_, by_ = x + math.cos(a) * 12, y + math.sin(a) * 12
                inn.brazier(k.sub(bx_, by_, 0), 1.35)
                self.circles.append((bx_, by_, 0.6)); self.lamp((bx_, by_, 2.5), (1.0, 0.6, 0.3), 0.05)
        elif g == 'cozy':      # a giant teapot fountain
            inn.basin(k.sub(x, y, 0), 10, 0.95, (0.74, 0.64, 0.54)); k.shape(organic.turned([(3.4, 0.4), (2.8, 1.1), (3.3, 1.5), (3.2, 1.6), (0, 1.6)], (0.72, 0.6, 0.48), 32), x, y, 0)
            inn.teapot(k.sub(x, y, 1.55), 4.3, (0.3, 0.55, 0.5), water=True)
            self.circles.append((x, y, 10))
            self.steam_pts.append(Point3(x + 7.4, y, 8.4))
            for i in range(8):
                a = i / 8 * math.tau
                k.box(x + math.cos(a) * 13, y + math.sin(a) * 13, 0, 2.2, 0.8, 0.5, (0.6, 0.42, 0.3), R=rot_z(a + math.pi / 2))
            self.lamp((x, y, 9), (1.0, 0.85, 0.6), 0.02)
        elif g == 'puzzle':    # the great cube: nested glowing frames that turn slowly
            k.cyl(x, y, -0.2, 9, 1.4, (0.14, 0.16, 0.26), n=24); k.ring(x, y, 1.25, 9, 0.12, (0.45, 0.95, 1.0), n=40, glow=True)
            self.circles.append((x, y, 9))
            for s, c in ((7.0, (0.45, 0.95, 1.0)), (4.6, (0.8, 0.55, 1.0)), (2.4, (1.0, 0.85, 0.5))):
                cb = Fine(False); kc = Kit(cb, cb)
                h = s / 2
                for a_ in (-h, h):
                    for b_ in (-h, h):
                        kc.box(a_, b_, -h, 0.18, 0.18, s, c); kc.box(a_, -h, b_ - 0.09, 0.18, s, 0.18, c); kc.box(-h, a_, b_ - 0.09, s, 0.18, 0.18, c)
                n = self.shape('pri_cube_' + {7.0: 'a', 4.6: 'b', 2.4: 'c'}[s], (x, y, 7.5)) or self.part('cube', cb, (x, y, 7.5), glow=True)
                n.setHpr(30, 35, 20)
                self.spin.append((n, 12 * (8 - s) / 4, 8, 5))
            self.lamp((x, y, 7), (0.5, 0.9, 1.0), 0.02)
        elif g == 'platformer':   # the flag tower: platforms spiralling up a pole, a flag on top
            k.cyl(x, y, 0, 1.4, 30, (1.0, 1.0, 1.0), n=12); self.circles.append((x, y, 1.4))
            for i in range(26):
                a = i * 0.62; z = 1.1 + i * 1.05
                px_, py_ = x + math.cos(a) * 4.2, y + math.sin(a) * 4.2
                c = self.info['walls'][i % len(self.info['walls'])]
                k.cyl(px_, py_, z - 0.4, 1.5, 0.4, c, n=10)
                self.plats.append((px_ - 1.3, py_ - 1.3, px_ + 1.3, py_ + 1.3, z, 0.4))
            k.cyl(x, y, 30, 4.2, 0.5, (1.0, 0.85, 0.3), n=16); self.plats.append((x - 3.6, y - 3.6, x + 3.6, y + 3.6, 30.5, 0.5))
            k.cyl(x, y, 30.5, 0.12, 7, (0.9, 0.9, 0.9), n=6)
            k.box(x + 1.5, y, 35, 3.0, 0.08, 2.0, (1.0, 0.35, 0.4))
            k.star(x + 1.5, y - 0.06, 36, 0.6, (1, 1, 1), R=None, glow=True)
            self.places.append(('Top of the Flag Tower', x, y - 1.0))
            self.places[-1] = ('Top of the Flag Tower', x + 2.0, y)
            self.tower_top = (x + 2.0, y, 30.5)

    def _mill(self, x, y, z, h, turn):
        """a clay windmill h high whose sails turn"""
        if self.art:
            return                                                    # cities_art.py stands one here
        hub, sails = windmill(self.k.sub(x, y, z), h)
        bn = Fine(False); kb = Kit(bn, bn); kb.smooth = True; sails(kb)
        node = self.part('mill', bn, (x + hub[0], y + hub[1], z + hub[2])); self.spin.append((node, 0, 0, turn))

    def _landmark_small(self, n, x, y):
        k, I, g = self.k, self.info, self.genre
        if g == 'horror':
            if n % 2 == 0:   # a big dead tree
                self.circles.append((x, y, 1.2)); q = organic.bare_tree((0.3, 0.25, 0.23), 4, 0); s = 12.5 / q.V[:, 2].max(); k.shape(q, x, y, 0, k=s)
                for i in range(6):                # small lanterns left hanging in its branches
                    a = i * 1.05; p = q.V[(q.V[:, 2] > 2.0) & (np.abs(np.arctan2(q.V[:, 1], q.V[:, 0]) - (a - math.pi)) < 0.6)]
                    if len(p):
                        v = p[len(p) // 2] * s; k.lantern(x + v[0], y + v[1], v[2] - 1.0, col=(1.0, 0.7, 0.35), s=1.1); k.cyl(x + v[0], y + v[1], v[2] - 0.4, 0.015, 0.5, (0.2, 0.18, 0.18), n=4)
            else:            # a stone well with a green glow
                k.cyl(x, y, 0, 2.0, 1.1, (0.4, 0.4, 0.42), n=14); k.cyl(x, y, 1.0, 1.7, 0.1, (0.4, 1.0, 0.55), n=14, glow=True)
                for s in (-1, 1):
                    k.box(x + s * 1.8, y, 0, 0.2, 0.2, 3.2, (0.3, 0.22, 0.16))
                k.roof(x, y, 3.0, 4.6, 2.6, 1.4, (0.16, 0.13, 0.14), R=rot_z(math.pi / 2))
                self.circles.append((x, y, 2.0)); self.lamp((x, y, 2), (0.4, 1.0, 0.55), 0.05)
        elif g == 'pvp':     # a knight statue on a plinth
            k.box(x, y, 0, 3.4, 3.4, 0.5, (0.48, 0.45, 0.44)); k.box(x, y, 0.5, 2.8, 2.8, 1.6, (0.58, 0.54, 0.52)); self.circles.append((x, y, 2.0))
            inn.duelist(k.sub(x, y, 2.1), (0.7, 0.68, 0.68), [(0.7, 0.2, 0.18), (0.24, 0.34, 0.62)][n % 2])
        elif g == 'cozy':
            if n % 2 == 0:   # a windmill
                self.circles.append((x, y, 2.6)); self._mill(x, y, 0, 12.0, 25)
            else:            # a bandstand with string lights
                k.cyl(x, y, -0.1, 5, 0.6, (0.9, 0.85, 0.78), n=16)
                for i in range(8):
                    a = i / 8 * math.tau
                    k.cyl(x + math.cos(a) * 4.5, y + math.sin(a) * 4.5, 0.5, 0.15, 3.5, (0.98, 0.96, 0.92), n=6)
                for i in range(16):               # a striped cloth roof with a scalloped hem, and a round lamp in the middle
                    a = i / 16 * math.tau
                    c = np.array((0.76, 0.36, 0.3) if i % 2 else (0.92, 0.84, 0.7)); V = []; 
                    for t in np.linspace(0, 1, 5):
                        for q in (-0.5, 0, 0.5):
                            r = 0.15 + 5.45 * t; b_ = a + q * math.tau / 16; V.append((x + math.cos(b_) * r, y + math.sin(b_) * r, 6.6 - 2.5 * t ** 0.75 - (0.28 if t == 1 and q == 0 else 0)))
                    F = [f for r in range(4) for q in range(2) for f in ((r * 3 + q, r * 3 + q + 3, r * 3 + q + 4), (r * 3 + q, r * 3 + q + 4, r * 3 + q + 1))]
                    self.b.soft(np.array(V), np.array(F), c); self.b.soft(np.array(V) - (0, 0, 0.03), np.array(F)[:, ::-1], c * 0.62)
                k.ball(x, y, 6.7, 0.28, (0.95, 0.78, 0.4)); inn.lampshade(k, x, y, 3.9, 0.6, (1.0, 0.76, 0.42), 1.8)
                for i in range(8):
                    a0, a1 = i / 8 * math.tau, (i + 1) / 8 * math.tau
                    k.string_lights((x + math.cos(a0) * 4.5, y + math.sin(a0) * 4.5, 3.9), (x + math.cos(a1) * 4.5, y + math.sin(a1) * 4.5, 3.9), 7, 0.35, [(1.0, 0.85, 0.5), (1.0, 0.6, 0.5)])
                self.plats.append((x - 4, y - 4, x + 4, y + 4, 0.5, 0.6))
        elif g == 'puzzle':  # a glowing pyramid
            self.rect(x - 5.6, y - 5.6, x + 5.6, y + 5.6)
            for i in range(6):                    # six steps, each with a line of light under its lip
                w = 11.2 - i * 1.8; zz = i * 1.5; g = I['glass'][i % 3]
                k.box(x, y, zz, w - 0.5, w - 0.5, 0.35, shade(g, 0.9), glow=True); k.box(x, y, zz + 0.3, w, w, 1.2, (0.24, 0.28, 0.44))
                if i < 5:
                    for s in (-1, 1):             # small lit windows in the steps
                        for q in range(5 - i):
                            u = (q - (4 - i) / 2) * 1.7
                            k.box(x + u, y + s * w / 2, zz + 0.65, 0.6, 0.06, 0.5, shade(I['glass'][(q + i) % 3], 0.8), glow=True); k.box(x + s * w / 2, y + u, zz + 0.65, 0.06, 0.6, 0.5, shade(I['glass'][(q + i + 1) % 3], 0.8), glow=True)
            k.gem(x, y, 10.8, 1.0, 2.2, (1.0, 0.85, 0.5), glow=True)
            self.lamp((x, y - 8, 4.0), (0.5, 0.8, 1.0), 0.03)
        elif g == 'platformer':   # a cluster of giant mushrooms you can bounce up
            for i, (dx, dy, hh) in enumerate(((0, 0, 7), (5, 3, 4.5), (-5, 2, 5.5), (2, -5, 3))):
                inn.shroom(k.sub(x + dx, y + dy, 0), hh - 0.3, 2.6, [(0.86, 0.32, 0.34), (0.36, 0.54, 0.84), (0.92, 0.62, 0.28), (0.5, 0.74, 0.4)][i], 0.55)
                self.plats.append((x + dx - 2.0, y + dy - 2.0, x + dx + 2.0, y + dy + 2.0, hh + 0.9, 1.4))
                self.circles.append((x + dx, y + dy, 0.6))
            k.cyl(x - 3, y - 5, -0.1, 1.0, 0.35, (0.85, 0.2, 0.3), n=14); k.cyl(x - 3, y - 5, 0.25, 0.85, 0.12, (1.0, 0.45, 0.5), n=14, glow=True)
            self.springs.append((x - 3, y - 5, 1.1, 0.0, 15.0))

    def _maze(self, x0, y0, x1, y1):
        """a hedge maze of glowing walls with a shrine in its heart (Prism City)"""
        k = self.k
        n = 7
        cw = (x1 - x0 - 2) / n
        ox, oy = x0 + 1, y0 + 1
        rng = random.Random(7)
        walls = set()
        for i in range(n):
            for j in range(n):
                walls.add(('v', i, j)); walls.add(('h', i, j))
        seen = {(n // 2, n // 2)}
        stack = [(n // 2, n // 2)]
        while stack:
            i, j = stack[-1]
            nb = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + di < n and 0 <= j + dj < n and (i + di, j + dj) not in seen]
            if not nb:
                stack.pop(); continue
            a, b = rng.choice(nb)
            if a != i:
                walls.discard(('v', max(a, i), j))
            else:
                walls.discard(('h', i, max(b, j)))
            seen.add((a, b)); stack.append((a, b))
        walls.discard(('h', n // 2, 0))   # entrance on the street side
        glow = self.info['glass'][0]
        for (t, i, j) in sorted(walls):          # always in the same order
            if t == 'v' and i == 0:
                continue
            if t == 'h' and j == 0 and i == n // 2:
                continue
            if t == 'v':
                x = ox + i * cw; ya, yb = oy + j * cw, oy + (j + 1) * cw
                self.rect(x - 0.3, ya - 0.3, x + 0.3, yb + 0.3)
                if self.art:
                    self.notes.hedges.append((x, ya, x, yb))
                k.box(x, (ya + yb) / 2, 0, 0.5, cw + 0.5, 2.6, (0.12, 0.3, 0.28)); k.box(x, (ya + yb) / 2, 2.6, 0.55, cw + 0.55, 0.08, glow, glow=True)
            else:
                y = oy + j * cw; xa, xb = ox + i * cw, ox + (i + 1) * cw
                self.rect(xa - 0.3, y - 0.3, xb + 0.3, y + 0.3)
                if self.art:
                    self.notes.hedges.append((xa, y, xb, y))
                k.box((xa + xb) / 2, y, 0, cw + 0.5, 0.5, 2.6, (0.12, 0.3, 0.28)); k.box((xa + xb) / 2, y, 2.6, cw + 0.55, 0.55, 0.08, glow, glow=True)
        # outer border (with the gap at the entrance)
        for (xa, ya, xb, yb) in ((ox, oy + n * cw, ox + n * cw, oy + n * cw), (ox, oy, ox, oy + n * cw), (ox + n * cw, oy, ox + n * cw, oy + n * cw)):
            self.rect(xa - 0.3, ya - 0.3, xb + 0.3, yb + 0.3)
            if self.art:
                self.notes.hedges.append((xa, ya, xb, yb))
            k.box((xa + xb) / 2, (ya + yb) / 2, 0, abs(xb - xa) + 0.5, abs(yb - ya) + 0.5, 2.6, (0.12, 0.3, 0.28))
        for i in range(n):
            if i == n // 2:
                continue
            xa, xb = ox + i * cw, ox + (i + 1) * cw
            self.rect(xa - 0.3, oy - 0.3, xb + 0.3, oy + 0.3)
            if self.art:
                self.notes.hedges.append((xa, oy, xb, oy))
            k.box((xa + xb) / 2, oy, 0, cw + 0.5, 0.5, 2.6, (0.12, 0.3, 0.28))
        self.maze_cell = cw

    def _sky_stack(self, x, y, gm, title):
        """Bounce Town: the game sits on top of a candy tower you climb with bounce pads"""
        k = self.k
        cols = self.info['walls']
        steps = [(x - 8, y - 6, 3.0), (x - 3, y - 9, 6.0), (x + 4, y - 7, 9.0), (x + 7, y - 1, 12.0)]
        for i, (sx, sy, top) in enumerate(steps):
            k.box(sx, sy, 0, 3.2, 3.2, top, cols[i % len(cols)]); k.box(sx, sy, top - 0.25, 3.5, 3.5, 0.25, (1, 1, 1))
            self.plats.append((sx - 1.6, sy - 1.6, sx + 1.6, sy + 1.6, top, top + 0.5))
        k.box(x, y + 2, 0, 9, 9, 15, cols[1]); k.box(x, y + 2, 14.7, 9.4, 9.4, 0.3, (1, 1, 1))
        self.plats.append((x - 4.5, y - 2.5, x + 4.5, y + 6.5, 15.0, 15.5))
        k.cyl(x - 11, y - 6, -0.1, 1.0, 0.35, (0.85, 0.2, 0.3), n=14); k.cyl(x - 11, y - 6, 0.25, 0.85, 0.12, (1.0, 0.45, 0.5), n=14, glow=True)
        self.springs.append((x - 11, y - 6, 1.1, 0.0, 12.0))
        self._roof_shrine(gm, x, y + 3.0, 15.0, title)

    def _roof_shrine(self, gm, x, y, z, title):
        saved = self.floor
        self.floor = lambda a, b: z
        self.shrine(gm, x, y, 0, title)
        self.floor = saved

    # ================================================================ the wild lands (The Wildlands, open world)
    def wild_h(self, x, y):
        v = y - self.y0
        h = 3.0 * math.sin(x * 0.03 + 1.0) * math.sin(v * 0.025) + 1.6 * math.sin(x * 0.07 - v * 0.05) + 0.9 * math.sin(x * 0.11 + v * 0.09 + 2)
        h += max(0.0, abs(x) - 120) * 0.6 + max(0.0, v - 270) * 0.6
        # flat village near the gate
        dv = math.hypot(x, v - 40)
        if dv < 34:
            t = max(0.0, (dv - 22) / 12); h *= t * t
        # the lake
        dl = math.hypot((x + 60) / 1.4, v - 150)
        if dl < 34:
            h = min(h, -2.2 * (1 - (dl / 34) ** 2) + h * (dl / 34) ** 2)
        # windmill hill
        dh = math.hypot(x - 70, v - 120)
        h += 9.0 * math.exp(-(dh / 24) ** 2)
        return h

    @staticmethod
    def _wild_paint(x, y, z, up):
        g = (1.0 + 0.09 * np.sin(x * 0.12 + y * 0.07) + 0.06 * np.sin(x * 0.31 - y * 0.23))[:, None]
        t = np.clip((z - 3) / 6, 0, 1)[:, None]
        c = (np.array([0.31, 0.5, 0.25]) * (1 - t) + np.array([0.48, 0.55, 0.29]) * t) * g
        rock = np.clip((0.83 - up) * 9, 0, 1)[:, None]; bed = np.clip((-0.7 - z) * 2.5, 0, 1)[:, None]; snow = np.clip((z - 13) / 3, 0, 1)[:, None]
        c = c * (1 - rock) + np.array([0.52, 0.48, 0.42]) * rock; c = c * (1 - bed) + np.array([0.6, 0.53, 0.38]) * bed
        return c * (1 - snow) + np.array([0.86, 0.89, 0.94]) * snow

    def _wild(self):
        I, k, rng, y0 = self.info, self.k, self.rng, self.y0
        from .halls_art import NIL
        fine, organic, homestead, inn = (NIL,) * 4 if self.art else _SHAPES          # the new look draws none of this
        self.floor = self.wild_h
        self.shrine_beams, self.boards = [], []
        W, D = self.W, self.D
        # the terrain
        xs = np.arange(-W / 2 - 20, W / 2 + 21, 4.0); ys = np.arange(y0 - 6, y0 + D + 21, 4.0)
        Hm = np.array([[self.wild_h(x, y) for y in ys] for x in xs])
        fine.ground_sheet(self.b, xs, ys, Hm, self._wild_paint)
        # the lake
        lx, ly = -60.0, y0 + 150
        fine.lake(self.gl, lx, ly, -1.15, 47, (0.24, 0.46, 0.6), (0.56, 0.76, 0.82))
        self.map.append(('water', lx - 46, ly - 33, lx + 46, ly + 33))
        # a frontier village around a square near the gate
        vx, vy = 0.0, y0 + 40
        self.map.append(('plaza', vx - 14, vy - 14, vx + 14, vy + 14))
        k.cyl(vx, vy, -0.4, 14, 0.42, (0.62, 0.52, 0.38), n=28)
        k.cyl(vx, vy, 0, 1.6, 1.0, (0.55, 0.53, 0.5), n=12); k.cyl(vx, vy, 0.95, 1.4, 0.06, (0.45, 0.66, 0.85), n=12, glow=True)
        self.circles.append((vx, vy, 1.6))
        for i in range(9):
            a = i / 9 * math.tau + 0.3
            hx, hy = vx + math.cos(a) * 24, vy + math.sin(a) * 24
            if abs(hx) < 7 and hy < vy:
                continue
            self._cabin(hx, hy, a)
        self.places.append((I['central'], vx, vy - 6))
        # paths: dirt strips from the village to the sights
        sights = [(lx + 40, ly - 30), (80.0, y0 + 230), (-95.0, y0 + 250), (70.0, y0 + 120)]
        self.trails = []
        for (sx, sy) in sights:
            n = int(math.hypot(sx - vx, sy - vy) / 3)
            trail = []
            for t in np.linspace(0, 1, n):
                px_, py_ = vx + (sx - vx) * t + 6 * math.sin(t * 7), vy + (sy - vy) * t
                trail.append((px_, py_))
            # the path is laid on the ground itself (each corner follows the hill), so it never floats on a slope
            for (ax, ay), (bx, by) in zip(trail[:-1], trail[1:]):
                dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1.0
                nx, ny = -dy / L * 1.5, dx / L * 1.5
                ex, ey = dx / L * 0.25, dy / L * 0.25
                pts = [(ax - ex - nx, ay - ey - ny), (bx + ex - nx, by + ey - ny), (bx + ex + nx, by + ey + ny), (ax - ex + nx, ay - ey + ny)]
                V = [(x, y, self.wild_h(x, y) + 0.07) for (x, y) in pts]
                self.b.add(V, [(0, 1, 2, 3)], (0.62, 0.52, 0.38), fix=False)
            self.trails.append(trail[3:])
        # the four sights, each with a game
        games = [g for g in GAMES if g[3] == self.genre][:4]
        # 1 the lake pier
        px_, py_ = lx + 40, ly - 30
        for i in range(12):
            k.box(px_ - i * 1.4, py_ + i * 1.0, -0.9, 1.6, 2.4, 0.2, (0.55, 0.4, 0.26), R=rot_z(-0.62))
        self.shrine(games[0], px_ + 3, py_ - 3, -45, I['shrine_names'][0]); self.places.append((I['places'][0], px_ + 6, py_ - 8))
        # 2 the stone circle
        cx, cy = 80.0, y0 + 230
        for i in range(10):
            a = i / 10 * math.tau
            sx, sy = cx + math.cos(a) * 11, cy + math.sin(a) * 11
            k.shape(organic.boulder((0.58, 0.57, 0.55), seed=i, f=5, cuts=6, lump=0.05, boxy=0.75, size=(0.85, 0.62, 2.8), moss=(0.38, 0.48, 0.26)), sx, sy, self.wild_h(sx, sy) + 2.0, rot_z(a)); self.circles.append((sx, sy, 0.9))
            if i % 2 == 0:
                nx, ny = cx + math.cos(a + 0.31) * 11, cy + math.sin(a + 0.31) * 11
                k.shape(organic.boulder((0.6, 0.59, 0.57), seed=i + 20, f=5, cuts=5, lump=0.05, boxy=0.75, size=(3.4, 0.62, 0.5), moss=(0.38, 0.48, 0.26)), (sx + nx) / 2, (sy + ny) / 2, self.wild_h(sx, sy) + 4.95, rot_z(a + math.pi / 2 + 0.31))
        self.shrine(games[1], cx, cy, 0, I['shrine_names'][1]); self.places.append((I['places'][1], cx, cy - 16))
        # 3 the great tree
        tx, ty = -95.0, y0 + 250
        z = self.wild_h(tx, ty)
        self.circles.append((tx, ty, 3.2)); tk = k.sub(tx, ty, z); tk.smooth = True; homestead.old_tree(tk, 27.0)
        for i in range(18):
            a = rng.uniform(0, math.tau); r = rng.uniform(2, 12)
            k.gem(tx + math.cos(a) * r, ty + math.sin(a) * r, z + rng.uniform(14, 26), 0.25, 0.5, (1.0, 0.9, 0.5), glow=True)
        self.shrine(games[2], tx + 8, ty - 8, 45, I['shrine_names'][2]); self.places.append((I['places'][2], tx + 12, ty - 14))
        # 4 the windmill hill lookout
        hx, hy = 70.0, y0 + 120
        z = self.wild_h(hx, hy)
        self.circles.append((hx - 6, hy + 4, 3)); self._mill(hx - 6, hy + 4, z - 0.6, 14.0, 20)
        self.shrine(games[3], hx + 3, hy - 3, 0, I['shrine_names'][3]); self.places.append((I['places'][3], hx + 3, hy - 12))
        # forests, rocks, flowers and campfires
        for i in range(520):
            x = rng.uniform(-W / 2 + 4, W / 2 - 4); y = rng.uniform(y0 + 8, y0 + D - 4)
            if math.hypot(x - vx, y - vy) < 32 or math.hypot((x - lx) / 1.4, y - ly) < 36:
                continue
            if any(math.hypot(x - p[1], y - p[2]) < 11 for p in self.places):      # keep the view of each place open
                continue
            if any(math.hypot(x - s['x'], y - s['y']) < 9 for s in self.shrines) or math.hypot(x - cx, y - cy) < 15:
                continue
            forest = math.sin(x * 0.02 + 1) * math.sin(y * 0.018) > 0.1
            r = rng.random()
            z = self.wild_h(x, y)
            if r < (0.75 if forest else 0.3):
                h = rng.uniform(5, 10)
                fine.tree(self.b, 'fir' if i % 6 else 'round', x, y, z - 0.2, h * (1.1 if i % 6 else 0.8), i, (0.2, 0.4, 0.28) if i % 6 else (0.36, 0.54, 0.26))
                self.circles.append((x, y, 0.4))
                if self.art:
                    self.notes.woods.append((x, y, z, h * (1.1 if i % 6 else 0.8), i))
            elif r < 0.85:
                rr = rng.uniform(0.8, 2.2)
                k.stone(x, y, z, rr, (0.55, 0.54, 0.51), seed=i % 9, f=3, squash=0.7, moss=(0.36, 0.47, 0.25)); self.circles.append((x, y, rr * 0.8))
                if self.art:
                    self.notes.rocks.append((x, y, z, rr, i))
            else:
                if self.art:
                    self.notes.blooms.append((x, y))
                fine.flowers(self.b, x, y, self.wild_h, [(0.95, 0.5, 0.64), (0.98, 0.8, 0.36), (0.72, 0.6, 0.95)][i % 3], i % 40)
        for i in range(700):   # tufts of tall grass
            x = rng.uniform(-W / 2 + 4, W / 2 - 4); y = rng.uniform(y0 + 8, y0 + D - 4)
            if math.hypot((x - lx) / 1.4, y - ly) < 35:
                continue
            z = self.wild_h(x, y)
            gcol = (0.36 + rng.uniform(-0.04, 0.06), 0.58 + rng.uniform(-0.05, 0.05), 0.3)
            if self.art:
                self.notes.grass.append((x, y))
            fine.tuft(self.b, x, y, z, (0.36, 0.55, 0.27) if gcol[0] > 0.37 else (0.32, 0.51, 0.25), i, 1.3)
        for (fx, fy) in ((30.0, y0 + 80), (-40.0, y0 + 210), (100.0, y0 + 180)):
            z = self.wild_h(fx, fy)
            for j in range(9):
                k.stone(fx + math.cos(j * 0.7) * 0.85, fy + math.sin(j * 0.7) * 0.85, z + 0.08, 0.24, (0.5, 0.48, 0.46), seed=j, f=2)
            for j in range(4):
                k.shape(organic.tube([(math.cos(j * 1.6) * 0.6, math.sin(j * 1.6) * 0.6, 0.06), (0, 0, 0.45)], 0.08, (0.36, 0.24, 0.16), n=6), fx, fy, z)
            inn.fire(k, fx, fy, z + 0.1, 0.75)
            self.lamp((fx, fy, z + 1.5), (1.0, 0.6, 0.3), 0.08)
            if self.art:
                self.notes.fires.append((fx, fy, z))
            for j in range(3):
                a = j * 2.1
                k.box(fx + math.cos(a) * 2.4, fy + math.sin(a) * 2.4, z, 1.6, 0.5, 0.45, (0.45, 0.32, 0.22), R=rot_z(a + 1.57))
        # mountains around it all, and clouds
        for i in range(48):
            a = i / 48 * math.tau
            mx, my = math.cos(a) * W * 0.72, y0 + D / 2 + math.sin(a) * D * 0.72
            fine.peak(self.gl, mx, my, -8, rng.uniform(34, 54), rng.uniform(42, 82), (0.4, 0.49, 0.64), (0.68, 0.77, 0.87), seed=i, line=0.86)
        # boards near the village, the way back, edges
        self.board('ring', I['ring'], I['ring_sub'], vx - 9, vy - 11, 0)
        self.board('seek', I['seek'], I['seek_sub'], vx + 9, vy - 11, 0)
        k.box(0, y0 - 0.5, self.wild_h(0, y0) - 0.5, 9, 1.2, 0.6, (0.55, 0.4, 0.26))
        for s in (-1, 1):
            k.box(s * 3.6, y0 - 0.5, -0.5, 0.6, 0.6, 6.5, (0.42, 0.3, 0.2))
        k.box(0, y0 - 0.5, 5.6, 8.4, 0.6, 0.6, (0.42, 0.3, 0.2))
        self.sign(self.name.upper(), f'{I["sub"]}  ·  4 hidden games to find', 0, y0 - 0.1, 4.6, 180, 6.0, 1.2, posts=False)
        self.items.append((Point3(0, y0 + 1.4, self.wild_h(0, y0 + 1.4) + 1.4), f'Leave {self.name}', ('leave_hall',), 1.8))
        self.places.insert(0, ('Trailhead', 0.0, y0 + 3.0))
        self.rect(-W / 2, y0 - 2, W / 2, y0 - 1)
        # routes
        self.ring_route = []
        pts = [(0, 60), (30, 85), (55, 105), (90, 140), (95, 185), (60, 215), (10, 230), (-40, 205), (-30, 100), (-10, 70)]
        for (x, v) in pts:
            self.ring_route.append((x, y0 + v, self.wild_h(x, y0 + v)))
        self.seek_spots = [(x, y, self.wild_h(x, y)) for (x, y) in ((-110.0, y0 + 60), (115.0, y0 + 40), (20.0, y0 + 280), (-20.0, y0 + 180),
                                                                     (120.0, y0 + 260), (-125.0, y0 + 280), (40.0, y0 + 150))]

    def _cabin(self, x, y, a):
        k, rng = self.k, self.rng
        z = self.wild_h(x, y)
        # front faces the village centre
        ang = a - math.pi / 2; self.cabins.append((x, y, z, math.degrees(ang)))
        if self.art:
            self.notes.cabins.append((x, y, z, math.degrees(ang)))
        kk = k.sub(x, y, z, R=rot_z(ang))
        w, d, h = 8.0, 6.5, 3.4
        kk.plank_wall(-w / 2, w / 2, -d / 2, -0.4, h, [(0.62, 0.46, 0.3), (0.56, 0.41, 0.27)], plank=0.4, depth=0.4)
        kk.plank_wall(-w / 2, w / 2, d / 2, -0.4, h, [(0.62, 0.46, 0.3), (0.56, 0.41, 0.27)], plank=0.4, depth=0.4)
        kk.box(0, 0, -0.4, w, d, h + 0.4, (0.58, 0.43, 0.28))
        kk.roof(0, 0, h, d + 1.2, w + 1.2, 2.4, (0.5, 0.3, 0.22), R=rot_z(math.pi / 2))
        kk.box(0, -d / 2 - 0.25, 0, 1.3, 0.12, 2.2, (0.35, 0.22, 0.14))
        for s in (-1, 1):
            kk.box(s * 2.4, -d / 2 - 0.25, 1.2, 1.0, 0.1, 0.9, (1.0, 0.82, 0.5), glow=True)
        kk.box(2.4, d * 0.1, h, 0.8, 0.8, 3.0, (0.55, 0.53, 0.5))
        r = max(w, d) / 2
        self.circles.append((x, y, r * 0.95))
        self.map.append(('bld', x - 4, y - 4, x + 4, y + 4, (0.58, 0.43, 0.28)))
        fx, fy = math.sin(ang), -math.cos(ang)
        self.lamp((x + fx * 4.5, y + fy * 4.5, z + 2.4), (1.0, 0.8, 0.5), 0.1)

    # ================================================================ routes for the city challenges
    def _routes(self, xs, ys):
        y0 = self.y0
        loop = [(0, ys[1]), (36, ys[1]), (72, ys[1]), (72, ys[2] + 18), (72, ys[3]), (36, ys[4]), (36, ys[5] + 18),
                (0, ys[5]), (-36, ys[5]), (-72, ys[4]), (-72, ys[3]), (-36, ys[2]), (-36, ys[1] - 18)]
        loop = loop[:10]
        if self.genre == 'platformer' and getattr(self, 'tower_top', None):
            loop[5] = self.tower_top[:2]
        self.ring_route = [(x, y, (self.tower_top[2] if self.genre == 'platformer' and getattr(self, 'tower_top', None) and (x, y) == self.tower_top[:2] else 0.0))
                           for x, y in loop]
        rng = self.rng
        spots = []
        for i in range(8):
            x = float(rng.choice([-72, -36, 36, 72])) + float(rng.choice([-2.6, 2.6]))
            y = y0 + float(rng.choice([22, 58, 166, 202]))
            spots.append((x, y, 0.0))
        self.seek_spots = spots

    # ================================================================ per frame
    def update(self, dt, p):
        sv = self.g.save
        found = sv.d.setdefault('found_games', [])
        for s in self.shrines:
            if s['gid'] in found:
                continue
            if math.hypot(p.x - s['x'], p.y - s['y']) < 7.0 and abs(p.z - s['z']) < 4.0:
                found.append(s['gid']); sv.write()
                mine = [x for x in self.shrines if x['gid'] in found]
                self.g.ui.toast(f"You found {s['name']}!  {len(mine)} of {len(self.shrines)} games found in {self.name}", 4)
                self.g.particles.burst(self.h.root, Point3(s['x'], s['y'], s['z'] + 3), self.h.col, 50, 6, 1.4, 0.25, -3)
                self.g.add_points(25, f'Found a game in {self.name}')
                self.g.sfx('win', 0.45)
                if len(mine) == len(self.shrines):
                    self.h.reward('city-' + self.genre, 150, f'Found every game in {self.name}')
                    self.g.taskMgr.doMethodLater(2.0, lambda t: self.life.recommend(f'All games of {self.name} found',
                                                 'You found every hidden game in this city. Here are more you might like, from this planet and next door.'), 'cg-recommend')
        if self.close is not None:
            self.close.update(p.x, p.y)
        if self.night is not None:
            self.night.update()
        if self.hidden is not None:
            q = self.g.camera.getPos(self.node); self.hidden.update((q.x, q.y, q.z))
        if self.big is not None:
            self.sky_node.setPos(p.x * 0.8, self.y0 + self.D / 2 + (p.y - self.y0 - self.D / 2) * 0.8, 0)          # the sky goes with you
            t = self.h.t
            for i, s in enumerate(self.big.signs):
                s.setR(5.0 * math.sin(t * 1.3 + i * 1.7) * (0.6 + 0.4 * math.sin(t * 0.37 + i)))
        for n, h, pp, r in self.spin:
            n.setHpr(n.getH() + h * dt, n.getP() + pp * dt, n.getR() + r * dt)
        for g in self.games.values():
            g.update(dt, p)
        self.life.update(dt, p)
        if self.folk is not None:
            self.folk.update(dt, p)

    def found(self):
        f = self.g.save.d.get('found_games', [])
        return [s for s in self.shrines if s['gid'] in f]


# ================================================================================ the two city challenges
def card_board(city, x, y, z, deg, w, hgt):
    """new look: the carved board behind a sign"""
    a = math.radians(deg); city.notes.boards.append(('hall_board', x - math.sin(a) * 0.05, y + math.cos(a) * 0.05, z, deg, dict(sx=w * 1.05, sz=hgt / 0.25 * 1.05)))


class CityGame:
    captures_use = False

    def __init__(self, hall, city, title):
        self.h, self.c, self.g = hall, city, hall.g
        self.title = title
        self.active = False
        self.clock = 0.0

    def action(self, args):
        if args and args[0] == 'start':
            self.start()

    def start(self):
        for g in self.c.games.values():
            if g is not self and g.active:
                g.stop(quiet=True)
        if self.h.mg and self.h.mg.active:
            self.h.mg.stop(quiet=True)
        self.active = True; self.clock = 0.0

    def stop(self, quiet=False):
        self.active = False
        if not quiet:
            self.h.show_hud('')

    def click(self):
        pass


class RingRun(CityGame):
    LIMIT = 150.0

    def __init__(self, hall, city, title, route):
        super().__init__(hall, city, title)
        self.route = route
        self.rings = []
        col = hall.col
        for i, (x, y, z) in enumerate(route):
            b = Builder(); k = Kit(b, b)
            k.ring(0, 0, 0, 2.2, 0.22, (1.0, 0.85, 0.4), n=28, R=rot_x(math.pi / 2))
            k.ring(0, 0, 0, 1.8, 0.06, col, n=28, R=rot_x(math.pi / 2))
            k.cyl(0, 0, 2.3, 0.12, 40, shade(col, 0.8), n=6)
            n = city.part(f'ring{i}', b, (x, y, z + 2.4), glow=True)
            n.hide()
            self.rings.append(n)
        self.next = 0

    def start(self):
        super().start()
        self.next = 0
        for n in self.rings:
            n.hide()
        self._show()
        self.g.ui.toast(f'{self.title}! Run through the golden rings in order. Follow the light pillar.', 3.5)

    def _show(self):
        for i, n in enumerate(self.rings):
            n.show() if i in (self.next, self.next + 1) else n.hide()
            if i == self.next + 1:
                n.setColorScale(1, 1, 1, 1); n.setScale(0.7)
            elif i == self.next:
                n.setScale(1.0)

    def stop(self, quiet=False):
        super().stop(quiet)
        for n in self.rings:
            n.hide()

    def update(self, dt, p):
        if not self.active:
            return
        self.clock += dt
        x, y, z = self.route[self.next]
        n = self.rings[self.next]
        n.setH(n.getH() + 60 * dt)
        d = math.hypot(p.x - x, p.y - y)
        left = self.LIMIT - self.clock
        self.h.show_hud(f'{self.title}  ·  ring {self.next + 1} of {len(self.route)}  ·  {int(left // 60)}:{int(left % 60):02d}',
                        f'Next ring is about {int(d)} m away. Look for the golden light pillar.')
        if d < 2.8 and abs(p.z - z) < 3.0:
            self.g.particles.burst(self.c.node, Point3(x, y, z + 2.4), (1.0, 0.85, 0.4), 30, 5, 0.8, 0.2, -2)
            self.next += 1
            if self.next >= len(self.route):
                self.active = False
                for r in self.rings:
                    r.hide()
                better, b = self.h.best('ring-' + self.h.genre, round(self.clock, 1))
                self.h.show_hud(f'{self.title} done in {int(self.clock // 60)}:{int(self.clock % 60):02d}!',
                                f"Best {int(b // 60)}:{int(b % 60):02d}{'  ·  new best' if better else ''}")
                self.h.reward('ring-' + self.h.genre, 50, f'{self.title} finished')
                self.g.sfx('win', 0.5)
                self.g.taskMgr.doMethodLater(1.4, lambda t: self.c.life.recommend(f'Well run: {self.title}', 'Runners who finish the ring route also love these games from this planet.',
                                             f'Done in {int(self.clock // 60)}:{int(self.clock % 60):02d}', again=self.start), 'cg-recommend')
                return
            self._show()
        if left <= 0:
            self.stop(quiet=True)
            self.h.show_hud(f'Time is up! You passed {self.next} of {len(self.route)} rings.', 'Press E at the board to try again.')


SOUGHT = dict(cozy=('ket_teapot', 0, 1.0), horror=('hol_cat', 0, 1.0), pvp=('iro_helmet', 0, 1.0), puzzle=('clock_gear_c', 0.62, 0.42), platformer=('bou_bunny', 0, 1.0), open=('wil_explorer', 0, 1.0))          # the lost things in the new look: model, height, size


class SeekFind(CityGame):
    def __init__(self, hall, city, title, spots):
        super().__init__(hall, city, title)
        self.spots = spots
        b = Builder(); k = Kit(b, b)
        g = hall.genre
        if city.art and g in SOUGHT:
            pass
        elif g == 'horror':      # a black cat
            k.ball(0, 0, 0.35, 0.4, (0.08, 0.08, 0.1), squash=0.8); k.ball(0, -0.35, 0.75, 0.28, (0.08, 0.08, 0.1))
            for s in (-1, 1):
                k.cone(s * 0.14, -0.38, 0.95, 0.08, 0.2, (0.08, 0.08, 0.1), n=4); k.ball(s * 0.1, -0.6, 0.8, 0.05, (0.6, 1.0, 0.5))
            k.cyl(0, 0.35, 0.3, 0.05, 0.7, (0.08, 0.08, 0.1), n=5, R=rot_x(-0.5))
        elif g == 'pvp':       # a golden helmet on a crate
            k.box(0, 0, 0, 0.9, 0.9, 0.8, (0.5, 0.36, 0.22)); k.dome(0, 0, 0.8, 0.45, (1.0, 0.82, 0.35), squash=1.2)
            k.cone(0, 0, 1.3, 0.12, 0.5, (0.85, 0.2, 0.2), n=6)
        elif g == 'open':      # an explorer with a big hat
            k.cyl(0, 0, 0, 0.3, 1.1, (0.45, 0.55, 0.35), n=8); k.ball(0, 0, 1.35, 0.28, (0.9, 0.75, 0.6))
            k.cyl(0, 0, 1.55, 0.55, 0.06, (0.55, 0.4, 0.25), n=12); k.cyl(0, 0, 1.6, 0.28, 0.25, (0.55, 0.4, 0.25), n=10)
        elif g == 'cozy':      # a little teapot
            k.lathe(0, 0, 0, [(0.2, 0), (0.38, 0.12), (0.42, 0.35), (0.3, 0.55), (0.0, 0.62)], (0.95, 0.6, 0.65), n=14)
            k.cyl(0.35, 0, 0.25, 0.06, 0.35, (0.95, 0.6, 0.65), n=6, R=rot_y(0.8)); k.ball(0, 0, 0.68, 0.07, (0.95, 0.85, 0.4))
        elif g == 'puzzle':    # a golden gear
            k.cyl(0, 0, 0.5, 0.5, 0.15, (1.0, 0.82, 0.35), n=16, R=rot_x(math.pi / 2))
            for i in range(10):
                a = i / 10 * math.tau
                k.box(math.cos(a) * 0.58, 0, 0.5 + math.sin(a) * 0.58, 0.18, 0.15, 0.18, (1.0, 0.82, 0.35), R=rot_y(-a))
        else:                  # a bunny
            k.ball(0, 0, 0.35, 0.35, (0.98, 0.96, 0.95)); k.ball(0, -0.3, 0.7, 0.25, (0.98, 0.96, 0.95))
            for s in (-1, 1):
                k.box(s * 0.1, -0.3, 0.85, 0.08, 0.05, 0.45, (0.98, 0.9, 0.9))
        k.ring(0, 0, 0.05, 0.9, 0.05, (1.0, 0.85, 0.4), n=20, glow=True)
        self.node = city.part('seek', b, (0, 0, 0))
        if city.art and g in SOUGHT:
            from . import assets3d
            name, z, s = SOUGHT[g]; assets3d.place(self.node, name, (0, 0, z), None, s)
        self.node.hide()
        self.spot = None
        self.last_d = None

    def start(self):
        super().start()
        self.spot = random.choice(self.spots)
        x, y, z = self.spot
        self.node.setPos(x, y, z); self.node.show()
        self.last_d = None
        self.g.ui.toast(f'{self.title}: {self.c.info["seek_sub"]}. The hint tells you warmer or colder.', 4)

    def stop(self, quiet=False):
        super().stop(quiet)
        self.node.hide()

    def update(self, dt, p):
        if not self.active:
            if self.node is not None:
                self.node.setH(self.node.getH() + 30 * dt)
            return
        self.clock += dt
        x, y, z = self.spot
        d = math.hypot(p.x - x, p.y - y)
        if self.last_d is None:
            self.last_d = d
        trend = 'warmer' if d < self.last_d - 0.5 else ('colder' if d > self.last_d + 0.5 else 'same')
        if abs(d - self.last_d) > 4:
            self.last_d = d
        heat = 'Burning hot!' if d < 15 else 'Very warm' if d < 35 else 'Warm' if d < 70 else 'Cold' if d < 120 else 'Freezing'
        self.h.show_hud(f'{self.title}  ·  {heat}', f"You are getting {trend}  ·  {int(self.clock // 60)}:{int(self.clock % 60):02d}" if trend != 'same'
                        else f"Keep looking  ·  {int(self.clock // 60)}:{int(self.clock % 60):02d}")
        self.node.setZ(z + 0.15 * abs(math.sin(self.clock * 4)))
        if d < 3.0:
            self.active = False
            self.g.particles.burst(self.c.node, Point3(x, y, z + 1), (1.0, 0.8, 0.5), 40, 4, 1.2, 0.2, -2)
            better, b = self.h.best('seek-' + self.h.genre, round(self.clock, 1))
            self.h.show_hud(f'Found! {int(self.clock // 60)}:{int(self.clock % 60):02d}', f"Best {int(b // 60)}:{int(b % 60):02d}{'  ·  new best' if better else ''}")
            self.h.reward('seek-' + self.h.genre, 40, f'{self.title} found')
            self.g.sfx('win', 0.5)
            self.g.taskMgr.doMethodLater(1.4, lambda t: self.c.life.recommend(f'Found it: {self.title}', 'Good eyes! People who find it fast also love these games.',
                                         f'Found in {int(self.clock // 60)}:{int(self.clock % 60):02d}', again=self.start), 'cg-recommend')
