"""Your cabin on Hearth, inside: a big cozy log hall you walk around in.
Zones: the fireplace lounge, your Traveler Profile board, the game library wall, a trophy cabinet for quests,
a wishlist gallery, a collection case with Points Shop items, a taste board, a galaxy map table, a TV nook and a bed.
Everything is rebuilt from your save each time you walk in."""
import json
import math
import os
import random
import time
import numpy as np
from panda3d.core import NodePath, Vec3, Point3, CardMaker, TransparencyAttrib
from . import geo, models, look, boards
from .ahead import send_up
from .geo import Builder, box, cone, cylinder, blob, octa, torus, disc, rot_x, rot_y, rot_z
from .flight import ripple
from .data import GAME, GENRES, SHOP_ITEMS, PLANETS, c as hexc
from .stages import text3d, GENRE_COL
from .decor import MOOD, MOODS
from . import decor as decor_models
from . import home_art
from .kit import Kit

HOME_POS = Point3(5000, 0, -20000)
W, D, H = 10.0, 7.0, 3.9
RIDGE = 2.7
WOOD = [(0.62, 0.4, 0.24), (0.56, 0.36, 0.21), (0.66, 0.44, 0.27), (0.6, 0.38, 0.22)]
LOG = [(0.76, 0.54, 0.33), (0.7, 0.49, 0.3)]
DARK = (0.4, 0.26, 0.15)
GOLD = (1.0, 0.82, 0.42)
DOOR = (6.8, -D)
SPAWN = (6.8, -D + 1.7)
# windows: (wall axis, wall coord, from, to, z0, z1)
WINDOWS = [('y', -D, -6.6, -4.0, 1.1, 2.6), ('x', -W, 3.6, 5.4, 1.1, 2.7), ('x', -W, -5.4, -3.6, 1.1, 2.7), ('x', W, 3.4, 5.6, 1.2, 2.7)]
ITEM_HINT = {'seasonal': 'Seasonal Market', 'decor': 'Cabin Decor', 'wallpaper': 'Wallpaper Gallery', 'codes': 'Code Vault', 'books': 'Art Book Library'}


def card(parent, tex, x0, x1, z0, z1, pos, h=0, unlit=True):
    cm = CardMaker('card'); cm.setFrame(x0, x1, z0, z1)
    n = parent.attachNewNode(cm.generate()); n.setPos(pos); n.setH(h); n.setTexture(tex)
    if unlit:
        look.unlit(n)
    return n


def g_root():
    from .game import ROOT
    return ROOT


class _Done:
    """work that was done at once, not ahead of time"""
    done, error = True, None


class Home:
    def __init__(self, game):
        self.g = game
        self.root = game.render.attachNewNode('home')
        self.root.setPos(HOME_POS)
        self.root.hide()
        self.t = 0.0
        self.built = None
        self.work = None        # the building work, done while you walk on Hearth or behind the veil (ahead.Ahead)
        self.shows = None       # what the room was built from: it stays for the next visit as long as this is the same

    # ------------------------------------------------------------ helpers
    @staticmethod
    def _segments(a, b, holes):
        segs = [(a, b)]
        for h0, h1 in holes:
            out = []
            for s0, s1 in segs:
                if h1 <= s0 or h0 >= s1:
                    out.append((s0, s1))
                else:
                    if h0 > s0:
                        out.append((s0, h0))
                    if h1 < s1:
                        out.append((h1, s1))
            segs = out
        return [(s0, s1) for s0, s1 in segs if s1 - s0 > 0.05]

    def _frame(self, b, M, o, w, h, z0, th=0.1, col=GOLD, depth=0.08):
        """a picture frame on a wall; M maps local x along the wall"""
        for (sx, sz, px, pz) in ((w + 2 * th, th, 0, z0 + h), (w + 2 * th, th, 0, z0 - th), (th, h, -w / 2 - th / 2, z0), (th, h, w / 2 + th / 2, z0)):
            v, f = box(sx, depth, sz, pz); b.add(v, f, col, M=M, o=np.asarray(o) + M @ np.array([px, 0, 0]))

    # ------------------------------------------------------------ build
    def build(self):
        if self.built:
            self.built.removeNode()
        g = self.g
        self.owned = set(g.save['items'])
        node = self.built = self.root.attachNewNode('room')
        self.rng = np.random.default_rng(12)
        self.b = Builder()      # lit wood, cloth, stone, metal
        self.gl = Builder()     # unlit glowing bits
        self.node = node
        self.solid = []   # (x, y, r) circles you can't walk through
        self.items = []   # interactables: (pos, prompt, action, r)
        if home_art.ready():        # the room made of the Blender models (stage R3)
            home_art.build(self)
            self._close(); send_up(node, g.win.getGsg() if g.win else None)
            return
        self._shell()
        self._fireplace()
        self._lounge()
        self._library()
        self._profile()
        self._trophies()
        self._wishlist()
        self._collection()
        self._taste_and_desk()
        self._galaxy_table()
        self._bed_and_tv()
        self._plants_and_lights()
        self._decor()
        self._letters()
        self._close()

    def _letters(self):
        """the rack for letters beside the door (old look)"""
        for z in (1.0, 1.4, 1.8, 2.2):
            v, f = box(1.6, 0.24, 0.05, z); self.b.add(v, f, DARK, o=(9.0, -D + 0.35, 0))
        for k, _ in enumerate(self.g.save.d.get('letters', [])[:12]):
            v, f = box(0.3, 0.02, 0.2, 1.05 + 0.4 * (2 - k // 4)); self.b.add(v, f, (0.92, 0.86, 0.72), o=(9.6 - 0.4 * (k % 4), -D + 0.4, 0))
        self.items.append((Point3(9.0, -D + 0.7, 1.6), 'Read your letters', ('letters',), 1.7))

    def _close(self):
        """turn the hand-drawn pieces into two meshes"""
        self.node.attachNewNode(self.b.node('room-lit'))
        look.unlit(self.node.attachNewNode(self.gl.node('room-glow')))

    def _shell(self):
        b, rng = self.b, self.rng
        n = int(2 * D / 0.42)
        for i in range(n):
            y = -D + 0.21 + i * 0.42
            x0 = -W
            while x0 < W:
                L = min(W - x0, rng.uniform(1.6, 3.6))
                v, f = box(L - 0.02, 0.4, 0.12, -0.12); b.add(v, f, WOOD[int(rng.integers(4))], o=(x0 + L / 2, y, 0), jitter=0.05, rng=rng)
                x0 += L
        oy = {-D: [(DOOR[0] - 0.7, DOOR[0] + 0.7, 0, 2.5)], D: []}
        ox = {W: [], -W: []}
        for ax, at, a0, a1, z0, z1 in WINDOWS:
            (oy if ax == 'y' else ox)[at].append((a0, a1, z0, z1))
        rows = int(H / 0.34) + 1
        for at, ops in oy.items():
            for k in range(rows):
                z = 0.17 + k * 0.34
                for s0, s1 in self._segments(-W - 0.2, W + 0.2, [(o0, o1) for o0, o1, oz0, oz1 in ops if oz0 - 0.1 < z < oz1 + 0.1]):
                    v, f = cylinder(0.18, s1 - s0, 7); b.add(v, f, LOG[k % 2], M=rot_y(math.pi / 2), o=(s0, at, z), jitter=0.04, rng=rng)
        for at, ops in ox.items():
            for k in range(rows):
                z = 0.17 + k * 0.34
                for s0, s1 in self._segments(-D - 0.2, D + 0.2, [(o0, o1) for o0, o1, oz0, oz1 in ops if oz0 - 0.1 < z < oz1 + 0.1]):
                    v, f = cylinder(0.18, s1 - s0, 7); b.add(v, f, LOG[(k + 1) % 2], M=rot_x(-math.pi / 2), o=(at, s0, z), jitter=0.04, rng=rng)
        for x in (-W, W):
            for y in (-D, D):
                v, f = box(0.5, 0.5, H + 0.2); b.add(v, f, (0.5, 0.33, 0.2), o=(x, y, 0))
        for x in (-W, W):
            b.add([(x, -D, H), (x, D, H), (x, 0, H + RIDGE)], [(0, 1, 2)], (0.62, 0.42, 0.26), fix=False)
            for k in range(1, 8):
                z = H + k * RIDGE / 8; hw = D * (1 - k / 8)
                v, f = box(0.06, 2 * hw, 0.03, z); b.add(v, f, (0.5, 0.33, 0.2), o=(x - np.sign(x) * 0.03, 0, 0))
        for sgn in (-1, 1):
            for i in range(14):
                y0, y1 = sgn * D * (1 - i / 14), sgn * D * (1 - (i + 1) / 14)
                z0, z1 = H + RIDGE * (i / 14), H + RIDGE * ((i + 1) / 14)
                b.add([(-W - 0.3, y0, z0), (W + 0.3, y0, z0), (W + 0.3, y1, z1), (-W - 0.3, y1, z1)], [(0, 1, 2, 3)],
                      (0.46, 0.3, 0.18) if i % 2 else (0.42, 0.27, 0.16), fix=False)
        ang = math.atan2(RIDGE, D)
        for x in np.arange(-W + 1.6, W - 1.0, 2.6):
            v, f = box(0.28, 2 * D, 0.28, H - 0.06); b.add(v, f, DARK, o=(x, 0, 0))
            for sgn in (-1, 1):
                v, f = box(0.22, math.hypot(D, RIDGE), 0.22, -0.11); b.add(v, f, DARK, M=rot_x(-sgn * ang), o=(x, sgn * D / 2, H + RIDGE / 2 - 0.12))
            v, f = box(0.2, 0.2, RIDGE - 0.1, H + 0.1); b.add(v, f, DARK, o=(x, 0, 0))
        v, f = box(2 * W, 0.32, 0.32, H + RIDGE - 0.3); b.add(v, f, DARK)
        for sgn in (-1, 1):
            v, f = box(2 * W, 0.2, 0.2, H + RIDGE * 0.45 - 0.1); b.add(v, f, DARK, o=(0, sgn * D * 0.55, 0))
        for (sx, sy, x, y) in ((2 * W, 0.08, 0, -D + 0.2), (2 * W, 0.08, 0, D - 0.2), (0.08, 2 * D, -W + 0.2, 0), (0.08, 2 * D, W - 0.2, 0)):
            v, f = box(sx, sy, 0.16, 0); b.add(v, f, DARK, o=(x, y, 0))
        glass = Builder()
        for ax, at, a0, a1, z0, z1 in WINDOWS:
            c, w2, h2 = (a0 + a1) / 2, a1 - a0, z1 - z0
            M = np.eye(3) if ax == 'y' else rot_z(math.pi / 2)
            o = np.array([c, at, 0]) if ax == 'y' else np.array([at, c, 0])
            for (sx, sz, px, pz) in ((w2 + 0.2, 0.12, 0, z1), (w2 + 0.2, 0.12, 0, z0 - 0.12), (0.12, h2, -w2 / 2 - 0.06, z0), (0.12, h2, w2 / 2 + 0.06, z0),
                                     (0.06, h2, 0, z0), (w2, 0.06, 0, (z0 + z1) / 2)):
                v, f = box(sx, 0.18, sz, pz); b.add(v, f, (0.92, 0.86, 0.74), M=M, o=o + M @ np.array([px, 0, 0]))
            inward = np.array([0, -np.sign(at) * 0.16, 0]) if ax == 'y' else np.array([-np.sign(at) * 0.16, 0, 0])
            v, f = box(w2 + 0.4, 0.34, 0.08, z0 - 0.16); b.add(v, f, (0.85, 0.78, 0.66), M=M, o=o + inward)
            glass.add([(-w2 / 2, 0, z0), (w2 / 2, 0, z0), (w2 / 2, 0, z1), (-w2 / 2, 0, z1)], [(0, 1, 2, 3)], (0.75, 0.88, 1.0), M=M, o=o, fix=False)
            for sgn in (-1, 1):
                v, f = box(0.35, 0.1, h2 + 0.6, z0 - 0.3); b.add(v, f, (0.75, 0.32, 0.28), M=M, o=o + inward * 0.9 + M @ np.array([sgn * (w2 / 2 + 0.35), 0, 0]))
        gn = self.node.attachNewNode(glass.node('glass')); gn.setTwoSided(True); gn.setTransparency(TransparencyAttrib.M_alpha)
        gn.setAlphaScale(0.12); gn.setBin('transparent', 2); gn.setDepthWrite(False); look.unlit(gn)
        v, f = box(1.3, 0.12, 2.4); b.add(v, f, (0.45, 0.28, 0.17), o=(DOOR[0], -D + 0.02, 0))
        for k in range(5):
            v, f = box(0.04, 0.14, 2.3, 0.05); b.add(v, f, (0.36, 0.22, 0.13), o=(DOOR[0] - 0.52 + k * 0.26, -D + 0.02, 0))
        v, f = blob(0.06, 1, seed=1); self.gl.add(v, f, GOLD, o=(DOOR[0] + 0.48, -D + 0.12, 1.1))
        v, f = box(1.6, 1.0, 0.03, 0.005); b.add(v, f, (0.55, 0.3, 0.25), o=(DOOR[0], -D + 0.8, 0))
        self.items.append((Point3(DOOR[0], -D + 0.4, 1.2), 'Go outside', ('leave_home',), 1.6))

    def _fireplace(self):
        b, gl, rng, node = self.b, self.gl, self.rng, self.node
        x0 = -W + 0.2
        stone = lambda: tuple(np.array([0.58, 0.55, 0.52]) * rng.uniform(0.78, 1.1))
        for k in range(6):
            z = k * 0.32
            for y in np.arange(-1.9, 1.91, 0.48):
                if abs(y) < 0.85 and z < 1.15:
                    continue
                v, f = box(1.05, 0.46, 0.3, z); b.add(v, f, stone(), o=(x0 + 0.5, y + rng.uniform(-0.03, 0.03), 0))
        v, f = box(1.45, 4.3, 0.18, 1.95); b.add(v, f, (0.38, 0.24, 0.14), o=(x0 + 0.6, 0, 0))
        for z in np.arange(2.13, H + RIDGE, 0.32):
            for y in np.arange(-1.0, 1.01, 0.4):
                v, f = box(0.7, 0.38, 0.3, z); b.add(v, f, stone(), o=(x0 + 0.3, y, 0))
        v, f = box(1.9, 3.8, 0.1); b.add(v, f, (0.42, 0.4, 0.4), o=(x0 + 1.2, 0, 0))
        v, f = box(0.5, 1.6, 1.1, 0.05); b.add(v, f, (0.08, 0.06, 0.06), o=(x0 + 0.2, 0, 0))
        for a in (0.3, -0.3, 1.5, 0.9):
            v, f = cylinder(0.1, 1.2, 6, -0.6); b.add(v, f, (0.35, 0.22, 0.12), M=rot_z(a) @ rot_x(math.pi / 2), o=(x0 + 0.6, 0, 0.18))
        for r, h, col in ((0.42, 1.1, (1.0, 0.42, 0.1)), (0.28, 0.85, (1.0, 0.7, 0.22)), (0.14, 0.55, (1.0, 0.95, 0.6))):
            for dy in (-0.22, 0.05, 0.25):
                v, f = cone(r * rng.uniform(0.8, 1.0), h * rng.uniform(0.75, 1.1), 6, 0.15); gl.add(v, f, col, o=(x0 + 0.62, dy, 0))
        self.fire_pos = Point3(x0 + 0.65, 0, 0.6)
        from .world import glow_texture
        cm = CardMaker('fireglow'); cm.setFrame(-1, 1, -1, 1)
        fg = node.attachNewNode(cm.generate()); fg.setPos(x0 + 0.8, 0, 0.7); fg.setScale(1.8); fg.setBillboardPointEye()
        fg.setTexture(glow_texture(128, (1, 0.6, 0.25))); look.additive(fg); fg.setColorScale(1, 0.65, 0.35, 0.9)
        self.fire_glow = fg
        for y in (-1.7, -1.4, 1.45, 1.75):
            hh = 0.2 + abs(y) % 0.3
            v, f = cylinder(0.06, hh, 6, 2.13); b.add(v, f, (0.96, 0.92, 0.82), o=(x0 + 0.62, y, 0))
            v, f = octa(0.045, 0.13, 2.15 + hh); gl.add(v, f, (1.0, 0.85, 0.45), o=(x0 + 0.62, y, 0))
        if 'globe' in self.owned:
            v, f = disc(0.15, 8, 2.17, 0.08); b.add(v, f, (0.4, 0.28, 0.2), o=(x0 + 0.62, 0.6, 0))
            v, f = blob(0.17, 1, seed=3); gl.add(v, f, (0.85, 0.92, 1.0), o=(x0 + 0.62, 0.6, 2.36))
        last = self.g.save['last_liked'] or (self.g.save['owned'][0] if self.g.save['owned'] else 'teacup')
        self._frame(b, rot_z(math.pi / 2), (x0 + 0.68, 0, 0), 1.3, 1.7, 2.45, 0.12, GOLD, 0.1)
        card(node, self.g.world.cover_tex(last), -0.65, 0.65, 0, 1.7, Point3(x0 + 0.74, 0, 2.45), 90)
        self.solid.append((x0 + 0.5, 0, 2.0))
        self.items.append((Point3(x0 + 1.6, 0, 0.8), 'Warm up by the fire (rank and quests)', ('profile',), 2.4))

    def _lounge(self):
        b, gl = self.b, self.gl
        rx = -6.2
        for r, col in ((2.9, (0.62, 0.22, 0.2)), (2.5, (0.92, 0.82, 0.62)), (2.0, (0.3, 0.52, 0.55)), (1.4, (0.92, 0.82, 0.62)), (0.8, (0.72, 0.3, 0.25))):
            v, f = disc(r, 32, 0.02 + (2.9 - r) * 0.005, 0.02); b.add(v, f, col, M=np.diag([1.15, 1, 1]), o=(rx, 0, 0))
        if 'rug' in self.owned:
            v, f = disc(1.6, 28, 0.03, 0.03); b.add(v, f, (0.12, 0.14, 0.32), o=(7.0, 2.0, 0))
            v, f = disc(0.6, 20, 0.05, 0.03); b.add(v, f, (0.95, 0.6, 0.35), o=(7.0, 2.0, 0))
            v, f = torus(1.0, 0.09, 36, 3); b.add(v, f, (0.95, 0.85, 0.55), M=np.diag([1, 0.55, 0.05]), o=(7.0, 2.0, 0.05), fix=False)
        sx = -3.5
        sage, sage2 = (0.46, 0.6, 0.45), (0.4, 0.53, 0.4)
        v, f = box(1.05, 3.2, 0.44); b.add(v, f, sage2, o=(sx, 0, 0.05))
        for y in (-1.02, 0, 1.02):
            v, f = box(0.95, 1.0, 0.18, 0.49); b.add(v, f, sage, o=(sx - 0.04, y, 0))
        v, f = box(0.32, 3.2, 0.8, 0.47); b.add(v, f, sage2, o=(sx + 0.4, 0, 0))
        for y in (-1.7, 1.7):
            v, f = box(1.05, 0.28, 0.66, 0.05); b.add(v, f, sage2, o=(sx, y, 0))
        for y, col, a in ((-1.1, (0.95, 0.72, 0.3), 0.2), (1.1, (0.85, 0.45, 0.45), -0.25), (0.0, (0.95, 0.9, 0.8), 0.05)):
            v, f = box(0.16, 0.52, 0.52, 0); b.add(v, f, col, M=rot_z(a) @ rot_y(-0.3), o=(sx + 0.18, y, 0.68))
        for k in range(6):
            v, f = box(0.78, 0.45, 0.04, 0.7); b.add(v, f, [(0.75, 0.25, 0.22), (0.9, 0.8, 0.6)][k % 2], o=(sx - 0.1, 1.7, k * 0.004))
        self.solid += [(sx, -1.0, 0.7), (sx, 0, 0.7), (sx, 1.0, 0.7), (sx, 1.7, 0.4), (sx, -1.7, 0.4)]
        for (ax, ay, ang) in ((-6.6, -3.3, 35), (-6.6, 3.3, -35)):
            M = rot_z(math.radians(ang + 180)); o = np.array([ax, ay, 0])
            for (bx, by, bz, px, py, pz, col) in ((0.95, 0.95, 0.42, 0, 0, 0.05, (0.78, 0.42, 0.3)), (0.85, 0.85, 0.16, -0.03, 0, 0.47, (0.85, 0.5, 0.36)),
                                                 (0.25, 0.95, 0.88, 0.35, 0, 0.42, (0.78, 0.42, 0.3)), (0.95, 0.2, 0.62, 0, -0.45, 0.05, (0.78, 0.42, 0.3)),
                                                 (0.95, 0.2, 0.62, 0, 0.45, 0.05, (0.78, 0.42, 0.3))):
                v, f = box(bx, by, bz, pz); b.add(v, f, col, M=M, o=o + M @ np.array([px, py, 0]))
            self.solid.append((ax, ay, 0.65))
        tx = -5.2
        v, f = cylinder(0.75, 0.08, 14, 0.42); b.add(v, f, (0.5, 0.32, 0.19), M=np.diag([0.7, 1.1, 1]), o=(tx, 0, 0))
        v, f = cylinder(0.12, 0.42, 6); b.add(v, f, (0.42, 0.27, 0.16), o=(tx, 0, 0))
        v, f = disc(0.4, 10, 0.02, 0.02); b.add(v, f, (0.42, 0.27, 0.16), o=(tx, 0, 0))
        for dy, col in ((-0.35, (0.95, 0.93, 0.88)), (0.1, (0.55, 0.75, 0.85))):
            v, f = cylinder(0.07, 0.13, 8, 0.5); b.add(v, f, col, o=(tx + 0.1, dy, 0))
            v, f = disc(0.06, 8, 0.62, 0.005); b.add(v, f, (0.35, 0.2, 0.12), o=(tx + 0.1, dy, 0))
        for k in range(3):
            v, f = box(0.36, 0.26, 0.05, 0.5 + k * 0.05); b.add(v, f, [(0.85, 0.3, 0.3), (0.3, 0.5, 0.85), (0.95, 0.8, 0.35)][k], M=rot_z(k * 0.2), o=(tx - 0.15, 0.5, 0))
        if 'cocoa' in self.owned:
            v, f = cylinder(0.12, 0.2, 8, 0.5); b.add(v, f, (0.75, 0.3, 0.25), o=(tx - 0.2, -0.2, 0))
        self.solid.append((tx, 0, 0.75))
        lx, ly = -3.3, 2.6
        v, f = cylinder(0.04, 1.6, 6); b.add(v, f, (0.25, 0.22, 0.2), o=(lx, ly, 0))
        v, f = disc(0.22, 10, 0.03, 0.03); b.add(v, f, (0.25, 0.22, 0.2), o=(lx, ly, 0))
        if 'lamp' in self.owned:
            v, f = blob(0.26, 2, seed=5); gl.add(v, f, (0.98, 0.94, 0.8), o=(lx, ly, 1.8))
        else:
            v, f = cone(0.34, 0.38, 10, 1.55, r2=0.18); gl.add(v, f, (1.0, 0.85, 0.6), o=(lx, ly, 0))
        self.lamp_pos = Point3(lx, ly, 1.75)
        self.solid.append((lx, ly, 0.25))
        cb = Builder(); cx, cy = -6.0, 1.2
        orange = (0.92, 0.58, 0.28)
        v, f = blob(0.34, 1, seed=2, squash=0.45); cb.add(v, f, orange, o=(0, 0, 0.12))
        v, f = blob(0.17, 1, seed=6); cb.add(v, f, orange, o=(0.28, 0.1, 0.2))
        for dy in (0.03, 0.17):
            v, f = cone(0.06, 0.12, 4, 0.3); cb.add(v, f, (0.85, 0.5, 0.25), o=(0.3, dy, 0))
        v, f = torus(0.28, 0.05, 12, 4); cb.add(v, f, (0.85, 0.5, 0.22), M=np.diag([1, 1, 0.5]), o=(-0.05, 0, 0.08), fix=False)
        self.cat = self.node.attachNewNode(cb.node('cat')); self.cat.setPos(cx, cy, 0.04); self.cat.setH(-30)
        self.items.append((Point3(cx, cy, 0.4), 'Pet the cat', ('pet',), 1.4))
        self.solid.append((cx, cy, 0.4))

    def _library(self):
        """a whole wall of shelves on the back wall with your games standing face out"""
        b, gl, rng, node = self.b, self.gl, self.rng, self.node
        x0, x1, y = -9.0, -3.4, D - 0.42
        for x in np.arange(x0, x1 + 0.01, (x1 - x0) / 4):
            v, f = box(0.1, 0.46, 3.0); b.add(v, f, DARK, o=(x, y, 0))
        for z in (0.05, 0.75, 1.45, 2.15, 2.9):
            v, f = box(x1 - x0 + 0.1, 0.46, 0.07, z); b.add(v, f, DARK, o=((x0 + x1) / 2, y, 0))
            if z > 0.1:
                v, f = box(x1 - x0 - 0.2, 0.04, 0.02, z - 0.025); gl.add(v, f, (1.0, 0.82, 0.5), o=((x0 + x1) / 2, y - 0.18, 0))
        v, f = box(x1 - x0 + 0.1, 0.04, 3.0); b.add(v, f, (0.28, 0.18, 0.11), o=((x0 + x1) / 2, y + 0.22, 0))
        owned = list(self.g.save['owned'])
        slots = [(x, z) for z in (1.52, 0.82, 2.22, 0.12) for x in np.arange(x0 + 0.38, x1 - 0.2, 0.52)]
        cm = CardMaker('box'); cm.setFrame(-0.2, 0.2, 0, 0.54)
        for i, (x, z) in enumerate(slots):
            if i < len(owned):
                gid = owned[i]
                v, f = box(0.42, 0.12, 0.56, z); b.add(v, f, (0.15, 0.12, 0.2), o=(x, y - 0.06, 0))
                c = node.attachNewNode(cm.generate()); c.setPos(x, y - 0.125, z + 0.01); c.setTexture(self.g.world.cover_tex(gid)); look.unlit(c)
            elif i % 3 != 2:
                bx = x - 0.22
                while bx < x + 0.22:
                    w2 = rng.uniform(0.05, 0.09); h2 = rng.uniform(0.36, 0.56)
                    col = [(0.75, 0.3, 0.25), (0.3, 0.45, 0.65), (0.85, 0.7, 0.35), (0.35, 0.55, 0.4), (0.6, 0.4, 0.6), (0.9, 0.88, 0.8)][int(rng.integers(6))]
                    v, f = box(w2, 0.3, h2, z); b.add(v, f, col, o=(bx + w2 / 2, y - 0.02, 0)); bx += w2 + 0.005
            else:
                v, f = blob(0.12, 1, seed=i); b.add(v, f, [(0.8, 0.5, 0.4), (0.5, 0.7, 0.8), (0.9, 0.85, 0.6)][i % 3], o=(x, y - 0.05, z + 0.12))
        n = len(owned)
        tex = boards.plaque(g_root(), 'LIBRARY', f"{n} game{'s' if n != 1 else ''} on the shelf" if n else 'Games you get show up here', 640, 170)
        card(node, tex, -1.1, 1.1, -0.29, 0.29, Point3((x0 + x1) / 2, y - 0.26, 3.32))
        self.solid += [(x, y, 0.5) for x in np.arange(x0 + 0.5, x1, 0.9)]
        self.items.append((Point3((x0 + x1) / 2, y - 0.8, 1.3), 'Open your game library', ('library',), 2.6))

    def _profile(self):
        """the Traveler Profile board, centre of the back wall, with a console table under it"""
        b, gl, node, g = self.b, self.gl, self.node, self.g
        y = D - 0.24
        bw, bh, z0 = 3.6, 2.25, 1.25
        self._frame(b, np.eye(3), (0, y, 0), bw, bh, z0, 0.14, GOLD, 0.12)
        tex = boards.profile_board(g_root(), g.profile_data())
        card(node, tex, -bw / 2, bw / 2, 0, bh, Point3(0, y - 0.07, z0), 0)
        for sx in (-1.4, 0, 1.4):
            v, f = cylinder(0.05, 0.35, 6, 0); b.add(v, f, (0.85, 0.7, 0.35), M=rot_x(math.radians(60)), o=(sx, y - 0.05, z0 + bh + 0.2))
            v, f = box(0.36, 0.1, 0.06, -0.03); gl.add(v, f, (1.0, 0.9, 0.7), o=(sx, y - 0.25, z0 + bh + 0.32))
        v, f = box(2.6, 0.5, 0.08, 0.86); b.add(v, f, (0.5, 0.32, 0.19), o=(0, y - 0.3, 0))
        for sx in (-1.15, 1.15):
            v, f = box(0.08, 0.4, 0.86); b.add(v, f, (0.42, 0.27, 0.16), o=(sx, y - 0.3, 0))
        for sx in (-0.9, 0.9):
            v, f = cylinder(0.05, 0.3, 6, 0.94); b.add(v, f, (0.85, 0.65, 0.3), o=(sx, y - 0.3, 0))
            v, f = cylinder(0.04, 0.2, 6, 1.24); b.add(v, f, (0.96, 0.92, 0.82), o=(sx, y - 0.3, 0))
            v, f = octa(0.04, 0.12, 1.45); gl.add(v, f, (1.0, 0.85, 0.45), o=(sx, y - 0.3, 0))
        v, f = octa(0.16, 0.42, 0.95); gl.add(v, f, boards.TIER_COL[g.tier()], o=(0, y - 0.3, 0))
        self.solid += [(-0.8, y - 0.3, 0.45), (0.8, y - 0.3, 0.45)]
        self.items.append((Point3(0, y - 1.0, 1.6), 'Look at your Traveler Profile (rank and quests)', ('profile',), 2.6))
        # a gramophone for the cabin music
        gx, gy = -2.4, 5.7
        v, f = cylinder(0.35, 0.06, 10, 0.72); b.add(v, f, (0.5, 0.32, 0.19), o=(gx, gy, 0))
        v, f = cylinder(0.05, 0.72, 6); b.add(v, f, (0.42, 0.27, 0.16), o=(gx, gy, 0))
        v, f = box(0.42, 0.42, 0.22, 0.78); b.add(v, f, (0.45, 0.28, 0.16), o=(gx, gy, 0))
        v, f = disc(0.17, 14, 1.02, 0.015); b.add(v, f, (0.08, 0.08, 0.1), o=(gx, gy, 0))
        v, f = cylinder(0.025, 0.35, 5, 0); b.add(v, f, (0.85, 0.65, 0.3), M=rot_x(-0.5), o=(gx + 0.12, gy, 1.0))
        v, f = cone(0.06, 0.5, 12, 0, r2=0.34); b.add(v, f, (0.95, 0.75, 0.35), M=rot_x(-1.0), o=(gx + 0.12, gy + 0.15, 1.28))
        self.solid.append((gx, gy, 0.4))
        self.items.append((Point3(gx, gy, 1.1), 'Cabin music (gramophone)', ('music',), 1.5))
        self.spot_profile = Point3(0, D - 1.6, 3.4)

    def _trophies(self):
        """a glass cabinet with one trophy per quest: gold when done, dark when still to do"""
        b, gl, node, g = self.b, self.gl, self.node, self.g
        x0, x1, y = 2.6, 6.2, D - 0.45
        cx = (x0 + x1) / 2
        v, f = box(x1 - x0, 0.6, 0.5); b.add(v, f, DARK, o=(cx, y, 0))
        for x in (x0, x1):
            v, f = box(0.1, 0.6, 2.9); b.add(v, f, DARK, o=(x, y, 0))
        v, f = box(x1 - x0 + 0.1, 0.62, 0.12, 2.9); b.add(v, f, DARK, o=(cx, y, 0))
        for z in (0.5, 1.3, 2.1):
            v, f = box(x1 - x0 - 0.1, 0.5, 0.04, z); gl.add(v, f, (0.8, 0.9, 1.0), o=(cx, y, 0))
        v, f = box(x1 - x0, 0.03, 2.4); b.add(v, f, (0.2, 0.15, 0.25), o=(cx, y + 0.28, 0.5))
        rows = g.quest_rows()
        xs = np.linspace(x0 + 0.7, x1 - 0.7, 2)
        for i, (text, prog, goal, pts, done, claimed) in enumerate(rows):
            x = xs[i % 2]; z = 1.34 if i < 2 else 0.54
            tgt = gl if done else b
            cup = (1.0, 0.8, 0.35) if done else (0.25, 0.22, 0.28)
            v, f = box(0.3, 0.3, 0.08); b.add(v, f, (0.2, 0.16, 0.12), o=(x, y, z))
            v, f = cylinder(0.04, 0.18, 6, 0.08); tgt.add(v, f, cup, o=(x, y, z))
            v, f = cone(0.17, 0.3, 10, 0.26, r2=0.24); tgt.add(v, f, cup, o=(x, y, z))
            for sgn in (-1, 1):
                v, f = torus(0.08, 0.02, 10, 3); tgt.add(v, f, cup, M=rot_x(math.pi / 2), o=(x + sgn * 0.25, y, z + 0.44), fix=False)
            tex = boards.plaque(g_root(), text.split(' in ')[0][:26], 'Done' if done else f'{min(prog, goal)} / {goal}', 512, 150, False,
                                (0.5, 1.0, 0.6) if done else (0.95, 0.85, 0.6))
            card(node, tex, -0.55, 0.55, -0.16, 0.16, Point3(x, y - 0.32, z - 0.12), 0)
        tex = boards.plaque(g_root(), 'TROPHIES', f"{sum(1 for r in rows if r[4])} of {len(rows)} quests done", 640, 170)
        card(node, tex, -1.0, 1.0, -0.27, 0.27, Point3(cx, y - 0.34, 3.3))
        v, f = octa(0.3, 0.7, 2.15); gl.add(v, f, boards.TIER_COL[g.tier()], o=(cx, y, 0))
        self.solid += [(x0 + 0.6, y, 0.5), (cx, y, 0.5), (x1 - 0.6, y, 0.5)]
        self.items.append((Point3(cx, y - 1.0, 1.3), 'Look at your trophies (quests to claim)', ('profile',), 2.4))
        self.spot_trophy = Point3(cx, y - 1.4, 3.2)

    def _wishlist(self):
        """a gallery wall on the right with golden frames for every wishlisted game"""
        b, gl, node, g = self.b, self.gl, self.node, self.g
        x = W - 0.24
        M = rot_z(math.pi / 2)
        wish = list(g.save['wish'])[:8]
        ys = [-4.3, -2.7, -1.1, 0.5]
        for i in range(8):
            yy = ys[i % 4]; z0 = 2.15 if i < 4 else 0.36
            self._frame(b, M, (x, yy, 0), 1.0, 1.32, z0, 0.1, GOLD, 0.1)
            if i < len(wish):
                gid = wish[i]; gm = GAME[gid]
                card(node, g.world.cover_tex(gid), -0.5, 0.5, 0, 1.32, Point3(x - 0.04, yy, z0), -90)
                tex = boards.plaque(g_root(), gm['title'][:20], f"{GENRES[gm['genre']][0]}  ·  {'Free' if gm['price'] == 0 else '$%.2f' % gm['price']}", 512, 140, False, GENRE_COL[gm['genre']])
                card(node, tex, -0.5, 0.5, -0.14, 0.14, Point3(x - 0.05, yy, z0 - 0.22), -90)
                self.items.append((Point3(x - 0.8, yy, z0 + 0.66), f"Look at {gm['title']}", ('game', gid), 1.1))
            else:
                v, f = box(0.06, 1.0, 1.32, z0); b.add(v, f, (0.18, 0.15, 0.24), o=(x - 0.02, yy, 0))
                v, f = octa(0.12, 0.3, z0 + 0.5); gl.add(v, f, (0.6, 0.55, 0.8), o=(x - 0.08, yy, 0))
        n = len(g.save['wish'])
        sub = f"{n} game{'s' if n != 1 else ''} you liked" if n else 'Swipe right in Game Match on Lumen'
        tex = boards.plaque(g_root(), 'WISHLIST', sub, 640, 170)
        card(node, tex, -1.2, 1.2, -0.32, 0.32, Point3(x - 0.06, -1.9, 3.75), -90)
        v, f = box(0.6, 6.0, 0.03, 0.01); b.add(v, f, (0.55, 0.25, 0.22), o=(W - 1.3, -1.9, 0))  # runner rug along the gallery
        self.items.append((Point3(W - 1.9, -1.9, 1.5), 'Open your wishlist', ('wishlist',), 2.6))
        self.spot_wish = Point3(W - 1.8, -1.9, 3.6)

    def _collection(self):
        """a display case on the front wall with your Points Shop items"""
        b, gl, node = self.b, self.gl, self.node
        x0, x1, y = 1.2, 5.4, -D + 0.42
        cx = (x0 + x1) / 2
        v, f = box(x1 - x0, 0.6, 0.8); b.add(v, f, DARK, o=(cx, y, 0))
        for x in (x0, x1):
            v, f = box(0.1, 0.6, 2.6); b.add(v, f, DARK, o=(x, y, 0))
        v, f = box(x1 - x0 + 0.1, 0.62, 0.12, 2.6); b.add(v, f, DARK, o=(cx, y, 0))
        v, f = box(x1 - x0 - 0.1, 0.5, 0.04, 1.65); gl.add(v, f, (0.85, 0.92, 1.0), o=(cx, y, 0))
        v, f = box(x1 - x0, 0.03, 1.8); b.add(v, f, (0.2, 0.15, 0.25), o=(cx, y - 0.28, 0.8))
        owned = [it for it in SHOP_ITEMS if it[0] in self.owned]
        slots = [(x, z) for z in (0.8, 1.69) for x in np.linspace(x0 + 0.55, x1 - 0.55, 4)]
        for i, (x, z) in enumerate(slots):
            v, f = disc(0.2, 10, z + 0.06, 0.06); b.add(v, f, (0.85, 0.7, 0.4), o=(x, y, 0))
            if i < len(owned):
                it = owned[i]
                self._item_model(it, x, y, z + 0.08)
                tex = boards.plaque(g_root(), it[1][:20], ITEM_HINT[it[3]], 512, 140, False)
                card(node, tex, -0.42, 0.42, -0.11, 0.11, Point3(x, y + 0.33, z + 0.03), 180)
            else:
                v, f = octa(0.07, 0.18, z + 0.1); gl.add(v, f, (0.5, 0.45, 0.65), o=(x, y, 0))
        n = len(owned)
        sub = f"{n} item{'s' if n != 1 else ''} from the Points Shop" if n else 'Buy items on Bazaar and they show up here'
        tex = boards.plaque(g_root(), 'COLLECTION', sub, 640, 170)
        card(node, tex, -1.1, 1.1, -0.29, 0.29, Point3(cx, y + 0.34, 2.98), 180)
        self.solid += [(x0 + 0.6, y, 0.5), (cx, y, 0.5), (x1 - 0.6, y, 0.5)]
        self.items.append((Point3(cx, y + 1.0, 1.3), 'Look at your collection', ('room',), 2.4))

    def _item_model(self, it, x, y, z):
        b, gl = self.b, self.gl
        iid, cat = it[0], it[3]
        o = np.array([x, y, z])
        if iid == 'cauldron':
            v, f = blob(0.16, 1, seed=9, squash=0.8); b.add(v, f, (0.18, 0.18, 0.2), o=o + (0, 0, 0.13))
            v, f = disc(0.12, 10, 0.24, 0.02); gl.add(v, f, (0.55, 1.0, 0.45), o=o)
        elif iid == 'crystal':
            v, f = cylinder(0.08, 0.06, 8); b.add(v, f, (0.5, 0.35, 0.2), o=o)
            v, f = blob(0.12, 1, seed=11); gl.add(v, f, (0.75, 0.55, 1.0), o=o + (0, 0, 0.17))
        elif iid == 'ghost':
            v, f = blob(0.14, 1, seed=8, squash=1.3); b.add(v, f, (0.97, 0.97, 1.0), o=o + (0, 0, 0.17))
            for dx in (-0.04, 0.04):
                v, f = box(0.025, 0.02, 0.035, 0.2); b.add(v, f, (0.1, 0.1, 0.12), o=o + (dx, -0.12, 0))
        elif iid == 'globe':
            v, f = cylinder(0.1, 0.05, 8); b.add(v, f, (0.4, 0.28, 0.2), o=o)
            v, f = blob(0.13, 1, seed=3); gl.add(v, f, (0.85, 0.92, 1.0), o=o + (0, 0, 0.17))
        elif iid == 'cocoa':
            for dx in (-0.08, 0.08):
                v, f = cylinder(0.05, 0.09, 8); b.add(v, f, (0.75, 0.3, 0.25), o=o + (dx, 0, 0))
        elif iid == 'lamp':
            v, f = blob(0.14, 2, seed=5); gl.add(v, f, (0.98, 0.94, 0.8), o=o + (0, 0, 0.16))
        elif iid == 'fern':
            v, f = cylinder(0.08, 0.12, 8); b.add(v, f, (0.75, 0.45, 0.3), o=o)
            for k in range(6):
                v, f = cone(0.03, 0.25, 3); b.add(v, f, (0.3, 0.6, 0.3), M=rot_z(k) @ rot_y(0.6), o=o + (0, 0, 0.1))
        elif iid == 'record':
            v, f = box(0.3, 0.24, 0.07); b.add(v, f, (0.35, 0.22, 0.14), o=o)
            v, f = disc(0.1, 14, 0.09, 0.01); b.add(v, f, (0.08, 0.08, 0.1), o=o)
        elif iid == 'rug':
            v, f = disc(0.17, 16, 0.02, 0.02); b.add(v, f, (0.12, 0.14, 0.32), o=o)
            v, f = torus(0.12, 0.015, 20, 3); gl.add(v, f, (0.95, 0.85, 0.55), M=np.diag([1, 0.6, 0.2]), o=o + (0, 0, 0.03), fix=False)
        elif cat == 'wallpaper':
            v, f = box(0.3, 0.04, 0.24, 0.02); b.add(v, f, GOLD, o=o)
            card(self.node, self.g.world.cover_tex(it[4]), -0.12, 0.12, 0.03, 0.23, Point3(x, y + 0.03, z), 180)
        elif cat == 'codes':
            v, f = box(0.2, 0.14, 0.03, 0.02); gl.add(v, f, (0.4, 1.0, 0.9), o=o)
            v, f = octa(0.05, 0.12, 0.06); gl.add(v, f, (1.0, 0.9, 0.5), o=o)
        else:
            for k in range(2):
                v, f = box(0.24, 0.18, 0.04, k * 0.045); b.add(v, f, [(0.2, 0.25, 0.45), (0.6, 0.3, 0.3)][k], M=rot_z(k * 0.3), o=o)

    def _taste_and_desk(self):
        b, gl, node, g = self.b, self.gl, self.node, self.g
        y = -D + 0.24
        bw, bh, z0 = 2.6, 1.85, 1.15
        self._frame(b, np.eye(3), (-1.0, y, 0), bw, bh, z0, 0.12, (0.6, 0.4, 0.24), 0.1)
        tex = boards.taste_board(g_root(), g.save['taste'], GENRES, GENRE_COL)
        card(node, tex, -bw / 2, bw / 2, 0, bh, Point3(-1.0, y + 0.06, z0), 180)
        self.items.append((Point3(-1.0, y + 1.0, 1.6), 'Look at your taste map', ('taste',), 2.2))
        dx, dy = -5.3, -D + 0.5
        v, f = box(1.7, 0.75, 0.06, 0.76); b.add(v, f, (0.6, 0.4, 0.24), o=(dx, dy, 0))
        for ox in (-0.78, 0.78):
            v, f = box(0.06, 0.65, 0.76); b.add(v, f, (0.5, 0.33, 0.2), o=(dx + ox, dy, 0))
        v, f = box(0.66, 0.06, 0.44, 0.86); b.add(v, f, (0.2, 0.2, 0.24), o=(dx, dy + 0.12, 0))
        cm = CardMaker('pc'); cm.setFrame(-0.3, 0.3, 0.89, 1.27)
        pc = node.attachNewNode(cm.generate()); pc.setPos(dx, dy + 0.16, 0); pc.setH(180); pc.setColor(0.18, 0.2, 0.45, 1); look.unlit(pc)
        t = text3d(node, 'IndieVerse', g.font, Point3(dx, dy + 0.17, 1.05), 0.1, (0.97, 0.94, 0.88, 1)); t.setH(180)
        v, f = box(0.5, 0.5, 0.46); b.add(v, f, (0.45, 0.3, 0.2), o=(dx, dy + 0.8, 0))
        if 'crystal' in self.owned:
            v, f = blob(0.12, 1, seed=11); gl.add(v, f, (0.75, 0.55, 1.0), o=(dx + 0.6, dy, 0.92))
        self.solid += [(dx - 0.45, dy, 0.42), (dx + 0.45, dy, 0.42)]
        self.items.append((Point3(dx, dy + 0.7, 1.1), 'Check your wishlist on the computer', ('wishlist',), 1.5))

    def _galaxy_table(self):
        """a round table with a brass orrery: every planet of the galaxy, glowing once you have visited it"""
        b, node, g = self.b, self.node, self.g
        cx, cy = 1.6, -0.6
        v, f = cylinder(1.5, 0.1, 22, 0.86); b.add(v, f, (0.5, 0.32, 0.19), o=(cx, cy, 0))
        v, f = cylinder(0.16, 0.86, 8); b.add(v, f, (0.42, 0.27, 0.16), o=(cx, cy, 0))
        v, f = disc(0.6, 12, 0.03, 0.03); b.add(v, f, (0.42, 0.27, 0.16), o=(cx, cy, 0))
        for r, col in ((2.6, (0.2, 0.25, 0.42)), (2.1, (0.55, 0.45, 0.3))):
            v, f = disc(r, 28, 0.02 + (2.6 - r) * 0.01, 0.02); b.add(v, f, col, o=(cx, cy, 0))
        orr = self.orrery = node.attachNewNode('orrery'); orr.setPos(cx, cy, 0.96); orr.setScale(1.4)
        ob = Builder(); og = Builder()
        v, f = cylinder(0.04, 0.24, 6); ob.add(v, f, (0.85, 0.65, 0.3))
        v, f = blob(0.16, 2, seed=1); og.add(v, f, (1.0, 0.85, 0.5), o=(0, 0, 0.26))
        visited = set(g.save['visited'])
        self.orbit_nodes = []
        for i, p in enumerate(PLANETS):
            r = 0.28 + i * 0.075
            v, f = torus(r, 0.006, 40, 3); ob.add(v, f, (0.85, 0.65, 0.3), o=(0, 0, 0.26), fix=False)
            pn = orr.attachNewNode(f'orbit{i}')
            bb = Builder()
            col = hexc(p['ground'][1]) if p['id'] in visited else (0.3, 0.3, 0.33)
            v, f = blob(0.024 + p['radius'] * 0.0007, 1, seed=i); bb.add(v, f, col, o=(r, 0, 0.26))
            m = pn.attachNewNode(bb.node('p'))
            if p['id'] in visited:
                look.unlit(m)
            pn.setH(i * 47)
            self.orbit_nodes.append((pn, 30 / (1 + i * 0.6)))
        orr.attachNewNode(ob.node('brass'))
        look.unlit(orr.attachNewNode(og.node('sun')))
        tex = boards.plaque(g_root(), 'GALAXY MAP', f"{len(visited)} of {len(PLANETS)} worlds visited", 512, 150)
        pl = card(node, tex, -0.5, 0.5, -0.15, 0.15, Point3(cx, cy - 1.52, 0.72), 0); pl.setTwoSided(True)
        self.solid.append((cx, cy, 1.55))
        self.items.append((Point3(cx, cy, 1.4), 'Look at your galaxy map (star map)', ('map',), 2.6))

    def _bed_and_tv(self):
        b, gl, node, g = self.b, self.gl, self.node, self.g
        bx, by = 8.4, 4.8
        v, f = box(2.0, 2.4, 0.42); b.add(v, f, (0.5, 0.32, 0.2), o=(bx, by, 0))
        v, f = box(1.9, 2.3, 0.24, 0.42); b.add(v, f, (0.95, 0.93, 0.88), o=(bx, by, 0))
        v, f = box(2.1, 0.14, 1.4); b.add(v, f, (0.45, 0.28, 0.17), o=(bx, D - 0.12, 0))
        quilt = [(0.85, 0.45, 0.35), (0.95, 0.8, 0.5), (0.45, 0.6, 0.75), (0.6, 0.75, 0.5), (0.9, 0.62, 0.65)]
        for i in range(5):
            for j in range(4):
                v, f = box(0.38, 0.39, 0.07, 0.66); b.add(v, f, quilt[(i * 3 + j * 2) % 5], o=(bx - 0.76 + i * 0.38, by - 1.15 + j * 0.39, 0))
        for x in (bx - 0.45, bx + 0.45):
            v, f = box(0.7, 0.36, 0.2, 0.66); b.add(v, f, (0.98, 0.97, 0.95), o=(x, by + 0.85, 0))
        if 'ghost' in self.owned:
            v, f = blob(0.16, 1, seed=8, squash=1.2); b.add(v, f, (0.97, 0.97, 1.0), o=(bx + 0.5, by + 0.5, 0.95))
        v, f = box(0.5, 0.45, 0.55); b.add(v, f, DARK, o=(bx - 1.4, D - 0.5, 0))
        v, f = cone(0.18, 0.25, 8, 0.85, r2=0.1); gl.add(v, f, (1.0, 0.85, 0.6), o=(bx - 1.4, D - 0.5, 0))
        self.solid += [(bx, by - 0.7, 1.0), (bx, by + 0.5, 1.0), (bx - 1.4, D - 0.5, 0.35)]
        self.items.append((Point3(bx - 1.1, by - 0.8, 0.8), 'Take a nap', ('nap',), 1.6))
        tx, ty = -8.6, -D + 0.45
        v, f = box(1.8, 0.6, 0.55); b.add(v, f, (0.5, 0.32, 0.19), o=(tx, ty, 0))
        v, f = box(1.5, 0.5, 0.95, 0.55); b.add(v, f, (0.15, 0.13, 0.16), o=(tx, ty + 0.05, 0))
        pick = (g.save['owned'] or ['pipmoon'])[0]
        card(node, g.world.cover_tex(pick), -0.66, 0.66, 0.62, 1.42, Point3(tx, ty + 0.31, 0), 180)
        for k, col in enumerate(((0.55, 0.35, 0.7), (0.9, 0.55, 0.35))):
            v, f = blob(0.5, 1, seed=4 + k, squash=0.6); b.add(v, f, col, o=(tx - 0.5 + k * 1.1, ty + 1.8, 0.3))
        self.solid += [(tx - 0.5, ty, 0.5), (tx + 0.5, ty, 0.5), (tx - 0.5, ty + 1.8, 0.45), (tx + 0.6, ty + 1.8, 0.45)]
        self.items.append((Point3(tx, ty + 1.2, 1.0), 'Play a game on the TV', ('library',), 1.8))

    def _plants_and_lights(self):
        b, gl = self.b, self.gl
        for (px, py) in ((-W + 0.6, -D + 0.6), (-2.8, D - 0.6), (W - 0.6, -D + 0.6), (-W + 0.6, D - 0.6), (W - 0.7, 1.6)):
            if (px, py) == (W - 0.6, -D + 0.6) and 'decor:arcade' in self.owned:
                continue
            v, f = cylinder(0.28, 0.5, 8); b.add(v, f, (0.72, 0.42, 0.3), o=(px, py, 0))
            for k in range(6):
                v, f = blob(0.32, 1, seed=k + 20, squash=1.4); b.add(v, f, (0.28, 0.5, 0.3) if k % 2 else (0.34, 0.58, 0.32), o=(px + math.cos(k) * 0.16, py + math.sin(k) * 0.16, 0.75 + k * 0.22))
            self.solid.append((px, py, 0.38))
        for (px, py) in ((-1.3, 2.2), (4.3, 1.8), (-7.5, -1.0)):
            v, f = cylinder(0.006, 0.9, 3, H - 0.9); b.add(v, f, (0.3, 0.3, 0.3), o=(px, py, 0))
            v, f = cylinder(0.18, 0.2, 8, H - 1.1); b.add(v, f, (0.85, 0.85, 0.8), o=(px, py, 0))
            for k in range(7):
                v, f = cone(0.05, 0.6, 3); b.add(v, f, (0.32, 0.58, 0.32), M=rot_z(k * 0.9) @ rot_y(2.4), o=(px, py, H - 0.95))
        if 'cauldron' in self.owned:
            v, f = blob(0.38, 1, seed=9, squash=0.8); b.add(v, f, (0.18, 0.18, 0.2), o=(-2.9, -D + 0.9, 0.32))
            v, f = disc(0.29, 10, 0.6, 0.02); gl.add(v, f, (0.55, 1.0, 0.45), o=(-2.9, -D + 0.9, 0))
            self.solid.append((-2.9, -D + 0.9, 0.45))
        mood = MOOD.get(self.g.save.get('mood', 'warm'), MOODS[0])
        cols = mood[3]
        k = 0
        for (a0, a1, fixed, ax) in ((-W + 0.3, W - 0.3, -D + 0.25, 'x'), (-W + 0.3, W - 0.3, D - 0.25, 'x'), (-D + 0.3, D - 0.3, W - 0.25, 'y'), (-D + 0.3, D - 0.3, -W + 0.25, 'y')):
            n = int((a1 - a0) / 0.42)
            for i in range(n + 1):
                t = i / n; s = a0 + (a1 - a0) * t
                sag = math.sin((t * 6 % 1) * math.pi) * 0.2
                p = (s, fixed, H - 0.22 - sag) if ax == 'x' else (fixed, s, H - 0.22 - sag)
                v, f = octa(0.05, 0.1, -0.05); gl.add(v, f, cols[k % 3], o=p); k += 1
        cx, cy, cz = -1.0, 0.0, H + 0.6
        v, f = cylinder(0.02, RIDGE - 0.9, 4, cz); b.add(v, f, (0.2, 0.2, 0.2), o=(cx, cy, 0))
        v, f = torus(0.9, 0.05, 24, 4); b.add(v, f, (0.35, 0.24, 0.15), o=(cx, cy, cz), fix=False)
        for sgn in ((1, 0), (0, 1)):
            v, f = box(1.8 if sgn[0] else 0.06, 1.8 if sgn[1] else 0.06, 0.06, cz - 0.03); b.add(v, f, (0.35, 0.24, 0.15), o=(cx, cy, 0))
        for i in range(8):
            a = i / 8 * math.tau
            o = (cx + math.cos(a) * 0.9, cy + math.sin(a) * 0.9, 0)
            v, f = cylinder(0.04, 0.18, 6, cz + 0.05); b.add(v, f, (0.96, 0.92, 0.82), o=o)
            v, f = octa(0.04, 0.12, cz + 0.25); gl.add(v, f, cols[i % len(cols)], o=o)
        self.chandelier = Point3(cx, cy, cz)
        self.chandelier_col = mood[4]

    # where the furniture from the Star Shop goes: (x, y, turn in degrees, collision radius)
    DECOR_SPOTS = {'aquarium': (-2.3, 0.0, 90, 0.85), 'jukebox': (4.6, -4.4, -90, 0.6), 'arcade': (9.15, -5.6, -90, 0.6),
                   'telescope': (-8.6, 4.8, -90, 0.45), 'beanbag': (-2.2, -4.4, 150, 0.6), 'planetlamp': (2.2, 4.9, 0, 0.3),
                   'bonsai': (2.3, -4.6, 180, 0.4), 'rocket': (-9.2, -2.7, 90, 0.5), 'piano': (4.6, -1.4, -90, 0.9),
                   'startree': (3.4, 3.0, 0, 0.5)}

    def _decor(self):
        for iid, (x, y, a, r) in self.DECOR_SPOTS.items():
            if 'decor:' + iid not in self.owned:
                continue
            z = 0.0
            if iid == 'bonsai':
                v, f = box(0.8, 0.6, 0.7); self.b.add(v, f, (0.5, 0.32, 0.19), o=(x, y, 0))
                z = 0.7
            k = Kit(self.b, self.gl, rot_z(math.radians(a)), (x, y, z), self.rng)
            decor_models.build(k, iid)
            self.solid.append((x, y, r))
            if iid == 'piano':
                self.items.append((Point3(x - 1.2, y, 1.2), 'Play a little tune on the piano', ('music',), 1.4))
            elif iid == 'jukebox':
                self.items.append((Point3(x - 1.1, y, 1.2), 'Pick a song on the jukebox', ('music',), 1.4))
            elif iid == 'arcade':
                self.items.append((Point3(x - 1.1, y, 1.2), 'Play your games on the arcade cabinet', ('library',), 1.4))

    # ------------------------------------------------------------ enter / leave / per frame
    def come(self, seconds):
        """build the room for about this long behind the dark veil; True once it stands (see halls.Hall.come)"""
        if self.ready():
            return True
        self.prebuild()
        return self.work.push(seconds) and self.ready()

    def _now(self):
        """everything the room shows: your things, games, points and picture quality. Music and the like change nothing in it"""
        return json.dumps({k: v for k, v in self.g.save.d.items() if not k.endswith(('_track', '_vol')) and k not in ('music_on', 'show_fps', 'intros_seen', 'visited_halls')}, sort_keys=True, default=str)

    def ready(self):
        """does the room stand, just as it should look now?"""
        return self.work is not None and self.work.done and self.work.error is None and self.shows == self._now()

    def prebuild(self):
        """start building the room, unless that is under way; call self.work.step() every frame"""
        if self.work is None or self.work.done:
            from .ahead import Ahead
            self.shows = self._now(); self.work = Ahead(self.build)

    def enter(self):
        if self.work is None or not self.work.done or self.work.error is not None:
            if self.work is not None:
                self.work.drop()
            self.shows = self._now(); self.build(); self.work = _Done()
        self.root.show()
        hour = int(os.environ.get('COZY_HOUR', time.localtime().tm_hour))         # COZY_HOUR: for test pictures
        self.day = 7 <= hour < 19
        self.win_light = (0.75, 0.72, 0.62) if self.day else (0.2, 0.26, 0.5)
        self.root.setShaderInput('pcenter', Vec3(HOME_POS - Vec3(0, 0, 1e5)))
        self.root.setShaderInput('sunAmt', 0.0); self.root.setShaderInput('shadowOn', 0.0); self.root.setShaderInput('fogDens', 0.0)
        self.root.setShaderInput('skyCol', Vec3(0.24, 0.18, 0.15)); self.root.setShaderInput('bounceCol', Vec3(0.17, 0.1, 0.07))
        self.root.setShaderInput('rimCol', Vec3(0.25, 0.15, 0.08)); self.root.setShaderInput('nightAmb', 1.0)
        self._set_lamps(1.0)
        if hasattr(self, 'beams'):
            home_art.light(self)

    def _set_lamps(self, fl):
        P = self.root.getPos(); d = 0.62 if self.day and hasattr(self, 'beams') else 1.0        # by day the sun does part of the fire's work
        look.set_lamps(self.root, [(P + self.fire_pos + Vec3(0.8, 0, 0.2), (2.2 * fl * d, 1.0 * fl * d, 0.4 * fl * d), 0.05),
                                   (P + self.chandelier - Vec3(0, 0, 0.3), getattr(self, 'chandelier_col', (1.25, 0.95, 0.6)), 0.025),
                                   (P + self.lamp_pos, (1.0, 0.75, 0.48), 0.12),
                                   (P + self.spot_profile, (1.1, 0.95, 0.75), 0.06),
                                   (P + self.spot_wish, (1.0, 0.85, 0.65), 0.05),
                                   (P + self.spot_trophy, (0.9, 0.9, 1.0), 0.07)])

    def leave(self):
        self.root.hide()

    def update(self, dt):
        self.t += dt
        fl = 1.0 + 0.09 * ripple(self.t)
        self._set_lamps(fl)
        self.fire_glow.setScale(1.8 * (1.0 + 0.05 * ripple(self.t + 0.5)))
        self.cat.setSz(1 + 0.04 * math.sin(self.t * 1.6))
        for pn, sp in self.orbit_nodes:
            pn.setH(pn.getH() + sp * dt)
        if random.random() < dt * 8:
            self.g.particles.spark(self.root, self.fire_pos + Vec3(random.uniform(-.1, .1), random.uniform(-.4, .4), 0.4),
                                   Vec3(random.gauss(0.2, .1), random.gauss(0, .15), random.uniform(0.8, 1.6)), (1.0, random.uniform(0.5, 0.8), 0.25),
                                   random.uniform(0.6, 1.2), 0.06, 0, 0.3)

    def collide(self, x, y):
        x = max(-W + 0.5, min(W - 0.5, x)); y = max(-D + 0.5, min(D - 0.5, y))
        for (cx, cy, r) in self.solid:
            dx, dy = x - cx, y - cy; d = math.hypot(dx, dy); rr = r + 0.3
            if d < rr:
                if d < 1e-4:
                    dx, dy, d = 1, 0, 1
                x, y = cx + dx / d * rr, cy + dy / d * rr
        return x, y
