"""The Star Shop: the building on Bazaar where you spend your points.
Small from outside, big inside: a marble hall under a starry glass dome. Astra, the shopkeeper, floats
on a golden star behind the round counter in the middle and shows you her picks. Behind the
arches on the left is the ship gallery (cool light on dark slate), on the right the furniture boutique (amber
light on wood). At the back are two rooms of their own: the paint workshop (rose light) and the engine trail
room (violet dusk), and between them the doors to your hangar, where you swap your ship, its paint and its
flame. The small shops outside (bazaar.py) lead straight to these parts. Coordinates are local: the door is at (0, 0) and you look toward +y as you come in."""
import math
import random
import numpy as np
from panda3d.core import Vec3, Point3
from .ahead import breathe
from . import bazaar, folk, look, boards, ships, decor, home_art, organic, store
from .geo import Builder, box, rot_x, rot_y, rot_z
from .kit import Kit
from .halls import Hall, GOLD
from .home import card, g_root
from .data import c as hexc
from . import halls_art

bazaar, organic = halls_art.Hush(bazaar), halls_art.Hush(organic)      # silent while the new-look shop is laid out (halls_art.py)

MARBLE = [hexc('#d6bd98'), hexc('#c6a780')]
TRIM = hexc('#5a3a7a')
WALL = hexc('#dcc4a4')
PAPER = {-1: [hexc('#4a5680'), hexc('#526090')], 1: [hexc('#e0b088'), hexc('#e8bc96')], 0: [hexc('#dcc4a4'), hexc('#e2ccae')]}      # left, right, ends
ARCADE = 5.25                   # the arches that part the middle from the two wings
ROOM = 30.75                    # where the two rooms at the back begin
PINK, MINT, SKY = hexc('#ff9ac0'), hexc('#7ae8c8'), hexc('#8ac8ff')

SHIP_SPOTS = [(-13.6, y) for y in (8.0, 14.5, 21.0, 27.5)] + [(-7.4, y) for y in (8.0, 14.5, 21.0, 27.5)]
DECOR_SPOTS = [(7.6, y) for y in (7.0, 12.4, 17.8, 23.2, 28.6)] + [(13.8, y) for y in (7.0, 12.4, 17.8, 23.2, 28.6)]
COUNTER = (0.0, 17.0)
HANGAR_TT = (0.0, 50.0)

GREETINGS = [
    "Welcome, traveler! Every ship here was polished by me. Twice.",
    "Oh, a visitor! Have a look around, and mind the star dust.",
    "Back again? I saved the shiniest things for you.",
    "Points well spent are points that sparkle. That's my motto.",
]


class ShopHall(Hall):
    # where you arrive when you come in through one of the small shops on the square (bazaar.py): x, y, heading
    PARTS = {'hangar': (0.0, 40.2, 0), 'paints': (-10.2, 31.2, 0), 'cabin': (10.7, 3.6, 0), 'trails': (10.1, 31.2, 0)}

    def __init__(self, game, genre='shop'):
        super().__init__(game, genre)
        self.astra = None; self.fig = None
        self.hangar_node = None

    # ---------------------------------------------------------------- build
    def _build_shop(self):
        b, gl, rng = self.b, self.gl, self.rng
        new = self.stage is not None; k = halls_art.NIL if new else Kit(b, gl, rng=rng); k.glass = halls_art.NIL if new else Builder()
        H = 9.0
        self.bounds = (-15.6, 0.4, 15.6, 59.4)
        self.theme = dict(fog=(0.004, (0.16, 0.1, 0.24)), amb=((0.36, 0.31, 0.38), (0.2, 0.15, 0.15), (0.34, 0.26, 0.36)), sun=0.0)
        # marble floor in big checker tiles, and a long red carpet from the door to the counter
        for ix in range(16):
            for iy in range(19):
                x, y = -15 + ix * 2 + 1, iy * 2 + 1
                if abs(x) < ARCADE or y < 5.6:
                    k.box(x, y, -0.2, 1.98, 1.98, 0.2, MARBLE[(ix + iy) % 2])
                elif y > ROOM - 1:
                    k.box(x, y, -0.2, 1.98, 1.98, 0.2, [(0.66, 0.38, 0.28), (0.72, 0.44, 0.32)][(ix + iy) % 2] if x < 0 else [(0.26, 0.2, 0.38), (0.3, 0.23, 0.44)][(ix + iy) % 2])
                elif x < 0:
                    k.box(x, y, -0.2, 1.98, 1.98, 0.2, [(0.24, 0.27, 0.38), (0.28, 0.31, 0.43)][(ix + iy) % 2])
                else:                                      # wooden boards
                    for j in range(3):
                        k.box(x + (j - 1) * 0.66, y, -0.2, 0.64, 1.99, 0.2, tuple(np.array([0.56, 0.36, 0.22]) * (0.9 + 0.1 * ((ix * 3 + j + iy) % 3))))
        k.box(0, 7.4, 0.0, 3.0, 14.4, 0.03, hexc('#b8283a'))
        k.box(0, 7.4, 0.0, 3.3, 14.4, 0.02, GOLD)
        k.cyl(COUNTER[0], COUNTER[1], 0.0, 5.6, 0.03, hexc('#6a3a8a'), n=40)
        k.ring(COUNTER[0], COUNTER[1], 0.04, 5.6, 0.06, GOLD, n=48, glow=True)
        k.star(COUNTER[0], COUNTER[1], 0.06, 3.6, hexc('#8a5ab8'), depth=0.02, R=rot_x(math.pi / 2))
        # walls: wainscot, striped paper, gold trim, arched windows full of stars
        self._walls(k, H)
        # the glass dome over the counter, with a ring of beams and hanging star lamps
        self._dome(k, H)
        self._arcades(k)
        self._counter(k)
        self._astra()
        self._ships(k)
        self._decor(k)
        self._back_wall(k)
        self._corners(k)
        self._hangar(k)
        if not new:
            look.additive(self.node.attachNewNode(k.glass.node('glass')))
        # the way out
        self.door_out(TRIM, (0.45, 0.35, 0.6))
        self.sign('THE STAR SHOP', 'Ships, cabin treasures and shiny things', 0, 0.35, 5.0, 180, 5.0, 1.0)
        # draw the shop's panel skins with the shop, so the first panel opens at once
        try:
            ui = self.g.ui; ar = self.g.getAspectRatio()
            ui.skin.panel(min(1.42, ar - 0.06), 0.86)
            for c in store.CATS:
                breathe(); ui.skin.halo(tuple(c[3])); ui.skin.gamecard(tuple(c[3]))
        except Exception:
            pass

    def _walls(self, k, H):
        for (x0, x1, y, face) in ((-16, 16, 0.0, 1), (-16, -4.5, 38.0, -1), (4.5, 16, 38.0, -1)):
            if y == 0.0:
                self.wall_with_doors('x', 0.0, -16, 16, [(0, 2.6)], H, WALL)
            else:
                self.wall(x0, y - 0.2, x1, y + 0.2, H, WALL)
        self.bx(self.b, 0, 38.0, 7.0, 9.0, 0.4, H - 7.0, WALL)
        self.wall(-16.2, 0, -15.8, 38, H, WALL); self.wall(15.8, 0, 16.2, 38, H, WALL)
        # paper and trim on the inside faces
        for (x, y0, y1) in ((-15.78, 0, 38), (15.78, 0, 38)):
            j = 0
            for yy in np.arange(y0, y1, 0.6):
                self.bx(self.b, x, yy + 0.3, 1.2, 0.02, 0.6, H - 1.2, PAPER[1 if x > 0 else -1][j % 2]); j += 1
            self.bx(self.b, x, (y0 + y1) / 2, 0, 0.08, y1 - y0, 1.2, TRIM)
            self.bx(self.b, x, (y0 + y1) / 2, 1.16, 0.12, y1 - y0, 0.1, GOLD)
            self.bx(self.b, x, (y0 + y1) / 2, H - 0.5, 0.12, y1 - y0, 0.14, GOLD)
            # arched windows with a starry night outside
            s = 1 if x > 0 else -1
            for yy in (4.0, 34.0):
                self.bx(self.gl, x - s * 0.01, yy, 2.0, 0.03, 2.4, 3.6, hexc('#2a2a6a'))
                for j in range(14):
                    self.bx(self.gl, x - s * 0.03, yy + random.uniform(-1.1, 1.1), random.uniform(2.1, 5.4), 0.02, 0.06, 0.06, (1, 1, 0.9))
                for (dy, h) in ((-1.25, 4.4), (1.25, 4.4)):
                    self.bx(self.b, x - s * 0.05, yy + dy, 1.8, 0.12, 0.2, h, GOLD)
                self.bx(self.b, x - s * 0.05, yy, 1.8, 0.12, 2.7, 0.2, GOLD)
                self.bx(self.b, x - s * 0.05, yy, 6.0, 0.12, 2.7, 0.2, GOLD)
        for (y, x0, x1) in ((0.22, -16, 16), (37.78, -16, -4.5), (37.78, 4.5, 16)):
            j = 0
            for xx in np.arange(x0, x1, 0.6):
                self.bx(self.b, xx + 0.3, y, 1.2, 0.6, 0.02, H - 1.2, PAPER[0][j % 2]); j += 1
            self.bx(self.b, (x0 + x1) / 2, y, 0, x1 - x0, 0.08, 1.2, TRIM)
            self.bx(self.b, (x0 + x1) / 2, y, 1.16, x1 - x0, 0.12, 0.1, GOLD)
            self.bx(self.b, (x0 + x1) / 2, y, H - 0.5, x1 - x0, 0.12, 0.14, GOLD)
        # ceiling with coffers outside the dome
        k.box(0, 19, H, 32.4, 38.4, 0.3, hexc('#4a2a6a'))
        for x in np.arange(-14, 15, 4.0):
            k.box(x, 19, H - 0.3, 0.3, 38, 0.3, GOLD)
        for y in np.arange(2, 38, 4.0):
            k.box(0, y, H - 0.3, 32, 0.3, 0.3, GOLD)
        # wall sconces
        for (x, y) in ((-15.7, 11), (-15.7, 24), (15.7, 11), (15.7, 24), (-8, 0.25), (8, 0.25)):
            s = (1 if x < 0 else -1) if abs(x) > 15 else 0
            dy = 1 if y < 1 else 0
            k.box(x + s * 0.1, y + dy * 0.1, 3.0, 0.3, 0.3, 0.2, GOLD)
            k.ball(x + s * 0.25, y + dy * 0.25, 3.45, 0.22, hexc('#fff0c8'), glow=True)
            self.lamp((x + s * 1.2, y + dy * 1.2, 3.5), (0.5, 0.42, 0.3) if dy else (0.7, 0.78, 1.0) if x < 0 else (0.75, 0.55, 0.34), 0.05)

    def _arch(self, k, x, y, W, H, w, h, col, turn=0.0, depth=0.5):
        """a sandstone arch to walk through, its middle at (x, y); its two feet stop you"""
        s = k.sub(x, y, 0, rot_z(turn)); s.smooth = True
        for yy, f in ((-depth / 2, 0.0), (depth / 2, math.pi)):           # two halves, so it has a front on both sides
            bazaar.arch_wall(s.sub(0, 0, 0, rot_z(f)), W, H, w, h, depth / 2 + 0.01, col, y=-depth / 2, p=40, bevel=0.06, n=13, legs=2, inner=np.asarray(col) * 0.8)
        c, t = abs(math.cos(turn)), abs(math.sin(turn)); a = (W + w) / 4; f = (W - w) / 2
        for q in (-1, 1):
            cx, cy = x + q * a * c, y + q * a * t; hx, hy = (f * c + depth * t) / 2, (f * t + depth * c) / 2
            self.rects.append((cx - hx, cy - hy, cx + hx, cy + hy))

    def _arcades(self, k):
        """the arches of the two wings, and the paint workshop and engine trail room at the back"""
        stone, band = bazaar.SAND * 0.95, bazaar.BAND
        for sx, spots, step, tint in ((-1, (11.25, 17.75, 24.25), 6.5, (0.95, 0.97, 1.0)), (1, (9.7, 15.1, 20.5, 25.9), 5.4, (1.0, 0.72, 0.36))):
            x = sx * ARCADE; y0, y1 = spots[0] - step / 2, spots[-1] + step / 2
            for y in spots:
                self._arch(k, x, y, step, 6.0, step - 1.3, 4.9, stone, math.pi / 2)
            k.box(x, (y0 + y1) / 2, 6.0, 0.8, y1 - y0 + 0.3, 0.22, tuple(band)); k.box(x, (y0 + y1) / 2, 6.22, 0.62, y1 - y0 + 0.1, 0.12, GOLD)
            for y in np.arange(y0, y1 + 0.1, step):                         # a lamp on both sides of every pillar
                for s in (-1, 1):
                    k.lantern(x + s * 0.5, y, 2.7, col=tint if s == sx else (1.0, 0.84, 0.52), metal=(0.2, 0.13, 0.1), s=1.0)
        # two rooms: a front with an arch, a side wall to the middle of the hall, and a low beamed ceiling
        for sx, title, sub, wall, tint in ((-1, 'PAINT WORKSHOP', 'Paint any ship you own', (0.6, 0.42, 0.36), (1.0, 0.66, 0.62)), (1, 'ENGINE TRAIL ROOM', 'A new colour for your flame', (0.3, 0.22, 0.46), (0.72, 0.48, 1.0))):
            cx = sx * 10.5
            self._arch(k, cx, ROOM, 10.4, 6.0, 5.2, 4.3, stone)
            self.wall(sx * ARCADE - 0.2, ROOM - 0.25, sx * ARCADE + 0.2, 37.8, 6.0, tuple(stone))
            k.box(cx, 34.3, 5.7, 10.4, 7.0, 0.3, tuple(np.array(wall) * 0.6))
            for y in (32.2, 34.0, 35.8):
                k.box(cx, y, 5.45, 10.4, 0.28, 0.28, (0.38, 0.24, 0.15))
            k.box(cx, ROOM, 6.0, 10.6, 0.75, 0.22, tuple(band))
            for (x, y, w, d) in ((sx * 15.74, 34.3, 0.05, 7.0), (sx * (ARCADE + 0.23), 34.3, 0.05, 7.0), (cx, 37.72, 10.4, 0.05)):
                k.box(x, y, 1.27, w, d, 4.3, wall)
            self.sign(title, sub, cx, ROOM - 0.42, 5.13, 0, 4.4, 0.86, (1100, 215))
            for x in (cx - 2.2, cx + 2.2):
                k.cyl(x, 33.6, 4.2, 0.02, 1.3, (0.2, 0.15, 0.12), n=4); k.ball(x, 33.6, 4.05, 0.24, tint, glow=True)
                self.lamp((x, 33.4, 3.7), tuple(c * (0.75 if sx < 0 else 1.2) for c in tint), 0.05)
            for s in (-1, 1):
                k.lantern(cx + s * 3.3, ROOM - 0.5, 2.7, col=tint, metal=(0.2, 0.13, 0.1), s=1.2)
        s = k.sub(); s.smooth = True
        # the workshop: a bench with open jars, a board of colour drops, and splashes on the floor
        s.shape(organic.made_of(organic.slab(1.2, 3.6, 0.95, bazaar.WOODC * 1.2, bevel=0.06), organic.WOOD), -14.9, 33.9, 0); self.rects.append((-15.5, 32.1, -14.3, 35.7))
        for i, p in enumerate([q for q in ships.PAINTS if q[3]]):
            c = np.array(p[3]['hull2'])
            if i < 5:
                bazaar.jar(s, -14.9, 32.6 + i * 0.65, 0.95, 0.24, c)
            for j in range(3):                                              # drops on the wall over the bench
                s.shape(organic.drum(0.24 - 0.04 * j, 0.05, np.array(p[3][('hull', 'hull2', 'accent')[j]]), 14), -15.66, 31.9 + i * 0.75, 3.6 - j * 0.5, rot_y(math.pi / 2))
            a = i * 2.4; r = 1.2 + 0.32 * i; x, y = -10.4 + math.cos(a) * r * 1.2, 34.0 + math.sin(a) * r * 0.55
            s.shape(organic.drum(0.3 + 0.07 * (i % 3), 0.02, c, 14), x, y, 0.0); s.shape(organic.drum(0.12, 0.02, c, 10), x + 0.42, y + 0.16, 0.0)

    def _dome(self, k, H):
        cx, cy = COUNTER
        R = 8.0
        # a round opening in the ceiling with a glowing starry dome above
        k.lathe(cx, cy, H - 0.01, [(R, 0.0), (R * 0.92, 2.2), (R * 0.7, 4.0), (R * 0.38, 5.3), (0.0, 5.7)], hexc('#2a1a5a'), n=40, glow=True)
        for i in range(16):
            a = i / 16 * math.tau
            kk = k.sub(cx, cy, H, rot_z(a))
            for j in range(6):
                t0, t1 = j / 6, (j + 1) / 6
                p0 = (R * math.cos(t0 * math.pi / 2), 5.7 * math.sin(t0 * math.pi / 2))
                p1 = (R * math.cos(t1 * math.pi / 2), 5.7 * math.sin(t1 * math.pi / 2))
                L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
                kk.box((p0[0] + p1[0]) / 2, 0, (p0[1] + p1[1]) / 2 - 0.08, L + 0.1, 0.16, 0.16, GOLD, R=rot_y(-ang))
        for i in range(140):
            a = random.uniform(0, math.tau); t = random.uniform(0.05, 1.0) * math.pi / 2
            r = R * 0.97 * math.cos(t); z = H + 5.5 * math.sin(t)
            k.gem(cx + math.cos(a) * r, cy + math.sin(a) * r, z, 0.05, 0.1, (1, 1, 0.9) if i % 4 else PINK, glow=True)
        k.ring(cx, cy, H - 0.2, R + 0.15, 0.25, GOLD, n=56)
        # hanging star lamps that slowly turn
        for i in range(6):
            a = i / 6 * math.tau + 0.3
            sx, sy = cx + math.cos(a) * 5.0, cy + math.sin(a) * 5.0
            k.cyl(sx, sy, 6.2, 0.015, H + 1.5 - 6.2, hexc('#30303a'), n=3)
            if self.stage is None:
                sb = Builder()
                Kit(sb, sb).star(0, 0, 0, 0.55, hexc('#ffe08a'), depth=0.18)
                n = self.part('star-lamp', sb, (sx, sy, 6.0), glow=True)
                self.spin.append((n, 40 + i * 6, 0, 0))
            self.lamp((sx, sy, 5.8), (0.8, 0.63, 0.4), 0.04)

    def _counter(self, k):
        cx, cy = COUNTER
        k.cyl(cx, cy, 0, 2.6, 1.05, hexc('#6a3a8a'), n=32)
        k.cyl(cx, cy, 1.05, 2.8, 0.12, GOLD, n=32)
        k.cyl(cx, cy, 0, 2.7, 0.15, hexc('#3a2050'), n=32)
        for i in range(24):
            a = i / 24 * math.tau
            k.box(cx + math.cos(a) * 2.62, cy + math.sin(a) * 2.62, 0.2, 0.08, 0.08, 0.8, GOLD, R=rot_z(a))
        # a till, a bell, gift boxes and jars of star candy on the counter
        k.box(cx - 1.4, cy - 1.6, 1.17, 0.7, 0.5, 0.45, hexc('#e8b04a'), R=rot_z(-0.5))
        k.box(cx - 1.4, cy - 1.6, 1.62, 0.6, 0.06, 0.25, hexc('#3a2a4a'), R=rot_z(-0.5) @ rot_x(-0.4))
        k.lathe(cx + 1.4, cy - 1.7, 1.17, [(0.18, 0.0), (0.16, 0.12), (0.06, 0.25), (0.0, 0.3)], GOLD, n=12)
        k.ball(cx + 1.4, cy - 1.7, 1.48, 0.04, GOLD)
        for (dx, dy, s, col) in ((-2.0, 0.4, 0.4, PINK), (-1.8, 1.1, 0.3, MINT), (2.0, 0.2, 0.36, SKY)):
            k.box(cx + dx, cy + dy, 1.17, s, s, s, col)
            k.box(cx + dx, cy + dy, 1.17, s + 0.02, 0.06, s + 0.02, GOLD)
            k.box(cx + dx, cy + dy, 1.17, 0.06, s + 0.02, s + 0.02, GOLD)
        for j, col in enumerate((PINK, MINT, hexc('#ffd24a'))):
            x = cx + 1.0 + j * 0.4; y = cy + 1.5
            k.cyl(x, y, 1.17, 0.15, 0.4, hexc('#e8f8ff'), n=10)
            for m in range(4):
                k.star(x, y, 1.27 + m * 0.07, 0.07, col, depth=0.02, R=rot_z(m), glow=True)
        self.circles.append((cx, cy, 2.85))
        # Astra's speech board, high above the counter, facing the door
        self.sign("ASTRA'S STAR SHOP", 'Talk to Astra: press E at the counter', cx, cy - 0.3, 4.8, 0, 4.2, 0.9, (1200, 260))
        self.items.append((Point3(cx, cy - 3.6, 1.5), 'Talk to Astra (shop)', ('shop', 'astra'), 2.2))

    def _astra(self):
        """Astra: a little star keeper standing on a big golden star that floats behind the counter"""
        cx, cy = COUNTER
        ab, ag = Builder(), Builder()
        k = Kit(ab, ag); k.smooth = True
        gold, skin, dress, hair = hexc('#ffd24a'), hexc('#f2c8a8'), hexc('#6a3ac8'), hexc('#ff8ad0')
        # the star she stands on (lying flat), with a soft glow under it
        k.star(0, 0, 0, 1.05, gold, depth=0.16, R=rot_x(math.pi / 2), glow=True)
        k.star(0, 0, -0.02, 0.62, hexc('#fff6c8'), depth=0.18, R=rot_x(math.pi / 2), glow=True)
        node = self.node.attachNewNode('astra'); fig = folk.figure(node, 'astra', None, 5)      # the star keeper made in Blender, on the same star
        if fig is None:
            self._astra_old(k, gold, skin, dress, hair)
        else:
            fig.node.setPos(0, 0, 0.1); self.fig = fig
        node.setPos(cx, cy + 0.9, 1.6)
        if self.stage is None or fig is None:
            node.attachNewNode(ab.node('astra'))
            look.unlit(node.attachNewNode(ag.node('astra-glow')))
        else:                                       # the new look has a star of beaten gold for her
            from .halls_in import one
            one(self, 'trade_seat', 0, 0, 0).reparentTo(node)
        self.astra = node
        self.bob.append((node, 1.6, 0.12, 1.4, 0.0))
        self.lamp((cx, cy - 3.0, 4.0), (0.7, 0.6, 0.5), 0.05)

    def _astra_old(self, k, gold, skin, dress, hair):
        """her older, simple shape"""
        # dress: a cone with little stars on it
        k.cone(0, 0, 0.18, 0.42, 0.9, dress, n=14)
        k.cyl(0, 0, 0.16, 0.43, 0.06, gold, n=14)
        for j in range(6):
            a = j / 6 * math.tau
            k.star(math.cos(a) * 0.36, math.sin(a) * 0.36 - 0.02, 0.45 + (j % 2) * 0.18, 0.06, gold, depth=0.01, R=rot_z(a + math.pi / 2), glow=True)
        # arms, one holding a little wand
        for s in (-1, 1):
            k.cyl(s * 0.2, 0, 0.78, 0.055, 0.42, skin, n=6, R=rot_y(s * (2.3 if s < 0 else 2.0)))
        k.cyl(0.46, -0.05, 0.62, 0.02, 0.5, gold, n=5, R=rot_x(0.2))
        k.star(0.46, -0.15, 1.13, 0.13, hexc('#fff6c8'), depth=0.04, glow=True)
        # head with big eyes, rosy cheeks and a smile
        k.ball(0, 0, 1.35, 0.36, skin, level=2, seed=1)
        for s in (-1, 1):
            k.ball(s * 0.13, -0.31, 1.38, 0.07, hexc('#2a2040'), level=1, squash=1.3)
            k.ball(s * 0.13 + 0.025, -0.37, 1.42, 0.022, (1, 1, 1), glow=True)
            k.ball(s * 0.22, -0.27, 1.26, 0.05, hexc('#ff9ab0'), level=1, squash=0.5)
        k.box(0, -0.34, 1.23, 0.1, 0.02, 0.025, hexc('#c84a6a'))
        # hair: soft pink curls and a bun with a star pin
        for j in range(9):
            a = math.pi * (0.1 + 0.8 * j / 8)
            k.ball(math.cos(a) * 0.33, 0.06 + math.sin(a) * 0.08, 1.52 + math.sin(a) * 0.1, 0.13, hair, level=1, seed=j)
        k.ball(0, 0.12, 1.75, 0.2, hair, level=1, seed=3)
        k.star(0.12, 0.05, 1.88, 0.11, gold, depth=0.03, glow=True)

    def _plaque(self, title, sub, x, y, z, hdeg, w=1.6):
        tex = boards.plaque(g_root(), title[:22], sub, 640, 160, False, self.col) if self.stage is None else halls_art.plaque(self, title[:22], sub, w, w * 0.25)
        if self.stage is not None:
            halls_art.sign(self, tex, x, y, z, hdeg, w, w * 0.25, False)
            return
        card(self.node, tex, -w / 2, w / 2, -w * 0.125, w * 0.125, Point3(x, y, z), hdeg)

    def _ships(self, k):
        designs = [d for d in ships.DESIGNS if d[2] > 0]
        for (x, y), d in zip(SHIP_SPOTS, designs):
            iid = 'ship:' + d[0]
            k.cyl(x, y, 0, 1.75, 0.5, hexc('#3a2a5a'), n=28)
            k.cyl(x, y, 0.5, 1.6, 0.06, hexc('#2a1e44'), n=28)
            k.ring(x, y, 0.53, 1.62, 0.05, store.CAT['ships'][3], n=36, glow=True)
            k.ring(x, y, 0.03, 1.78, 0.05, GOLD, n=36)
            lit, glow, eng = ships.build(d[0], 'factory', far=9.0)
            holder = self.node.attachNewNode('ship-' + d[0]); holder.setPos(x, y, 0.55 + 1.95 * 0.55); holder.setScale(0.55)
            holder.attachNewNode(lit); look.unlit(holder.attachNewNode(glow))
            holder.setH(random.uniform(0, 360))
            self.spin.append((holder, 18 + (hash(d[0]) % 7), 0, 0))
            side = 1 if x < -10 else -1          # face the aisle between the rows
            hd = 90 if side > 0 else -90
            self._plaque(d[1], f'{d[2]:,} points', x + side * 1.8, y, 0.75, hd, 1.5)
            self.circles.append((x, y, 1.8))
            self.items.append((Point3(x + side * 2.6, y, 1.5), f'Look at the {d[1]}', ('shop', 'item', iid), 1.6))
            self.lamp((x + side * 1.5, y, 3.2), (0.8, 0.9, 1.2), 0.05)
        self.sign('SHIPS', 'New ships to fly. Swap them in the hangar', -10.5, 24.25, 4.6, 0, 4.0, 0.85, (1000, 220))
        for x in (-12.2, -8.8):
            k.cyl(x, 24.27, 5.0, 0.025, 4.0, GOLD, n=4)
        self.items.append((Point3(-10.5, 24.25, 1.5), 'Browse all ships', ('shop', 'cat', 'ships'), 1.8))

    def _decor(self, k):
        for (x, y), d in zip(DECOR_SPOTS, decor.DECOR):
            iid = 'decor:' + d[0]
            k.box(x, y, 0, 3.0, 3.0, 0.3, hexc('#e8dcc8'))
            k.box(x, y, 0.3, 2.8, 2.8, 0.05, hexc('#6a4a8a'))
            k.box(x, y, 0.0, 3.1, 3.1, 0.06, GOLD)
            side = 1 if x < 11 else -1          # face the aisle between the rows
            if home_art.decor(self.node, d[0], (x, y, 0.35), 90 * side) is None:
                b, gl = (self.b, self.gl) if self.stage is None else (Builder(), Builder())
                decor.build(Kit(b, gl, rot_z(math.pi / 2 * side), np.array([x, y, 0.35]), self.rng), d[0])
                if self.stage is not None:                      # a piece without a new model keeps its old shape
                    self.node.attachNewNode(b.node('decor')); look.unlit(self.node.attachNewNode(gl.node('decor-glow')))
            self._plaque(d[1], f'{d[2]:,} points', x + side * 1.56, y, 0.45, 90 if side > 0 else -90, 1.4)
            self.circles.append((x, y, 1.45))
            ax = x + side * 2.5
            self.items.append((Point3(ax, y, 1.5), f'Look at the {d[1]}', ('shop', 'item', iid), 1.6))
            self.lamp((x, y, 3.6), (0.85, 0.62, 0.4), 0.05)
        self.sign('FOR YOUR CABIN', 'Furniture that appears in your cabin on Hearth', 10.7, 20.5, 4.6, 0, 4.4, 0.85, (1100, 220))
        for x in (8.9, 12.5):
            k.cyl(x, 20.52, 5.0, 0.025, 4.0, GOLD, n=4)
        self.items.append((Point3(10.7, 20.5, 1.5), 'Browse all cabin furniture', ('shop', 'cat', 'cabin'), 1.8))

    def _back_wall(self, k):
        # paint jobs: shelves of paint cans on the left of the hangar doors
        y = 37.4
        for z in (0.9, 2.0, 3.1):
            k.box(-10.1, y, z, 7.6, 0.7, 0.08, hexc('#6a4a3a'))
        for i, p in enumerate(ships.PAINTS):
            pal = ships.palette('manta', p[0])
            for row, z in enumerate((0.98, 2.08, 3.18)):
                x = -13.5 + i * 0.95 + (row % 2) * 0.2
                col = [pal['hull'], pal['hull2'], pal['trim']][row]
                k.cyl(x, y, z, 0.28, 0.6, col, n=12)
                k.cyl(x, y, z + 0.6, 0.29, 0.05, hexc('#c8c8d0'), n=12)
                k.box(x, y - 0.27, z + 0.18, 0.3, 0.02, 0.22, pal['accent'])
        self.items.append((Point3(-9.5, 35.4, 1.5), 'Browse paint jobs', ('shop', 'cat', 'paints'), 2.0))
        # engine trails: glass tubes with coloured flames on the right
        for i, t in enumerate(ships.TRAILS):
            x = 6.6 + i * 1.4
            outer, inner = t[3]
            k.cyl(x, y - 0.3, 0, 0.45, 0.4, hexc('#3a3a4a'), n=12)
            for z in (0.42, 3.0):
                k.ring(x, y - 0.3, z, 0.42, 0.05, GOLD, n=18)
            t_ = np.linspace(0, 1, 26); wide = 0.08 + 0.2 * np.sin(t_ * math.pi)          # the trail turns up through the glass
            for turn, c, r in ((0.0, outer, 0.075), (math.pi, inner, 0.045)):
                P = np.column_stack([np.cos(t_ * 11 + turn + i) * wide, np.sin(t_ * 11 + turn + i) * wide, 0.45 + t_ * 2.5])
                k.shape(organic.tube(P, np.full(26, r), c, n=5, tip=False, bands=0, foot=1.0, mat=organic.PLAIN), x, y - 0.3, 0, glow=True)
            tube = organic.turned([(0.4, 0.42), (0.4, 3.0)], [np.multiply(outer, 0.16)] * 2, n=16); k.glass.soft(tube.V + (x, y - 0.3, 0), tube.F, tube.C[:, :3], N=tube.N)
            k.box(x, y - 0.3, 3.0, 0.9, 0.7, 0.2, hexc('#3a3a4a'))
            bazaar.pool(k, x, y - 0.9, 0.9, outer, 0.35, z=0.0)
        self.lamp((10.1, y - 2.4, 2.4), (0.6, 0.45, 0.85), 0.05)
        self.items.append((Point3(10.1, 35.4, 1.5), 'Browse engine trails', ('shop', 'cat', 'trails'), 2.0))
        # the hangar doorway: big sliding doors standing open
        for s in (-1, 1):
            k.box(s * 4.7, 38.0, 0, 0.6, 0.8, 7.0, TRIM)
            for j in range(5):
                k.box(s * 4.7, 37.58, 0.4 + j * 1.3, 0.5, 0.05, 0.14, hexc('#ffd24a') if j % 2 else hexc('#30303a'))
        k.box(0, 38.0, 7.0, 10.0, 0.8, 0.5, TRIM)
        self.sign('YOUR HANGAR', 'Swap your ship, its paint and its flame', 0, 37.5, 8.0, 0, 4.6, 0.8, (1100, 200))

    def _corners(self, k):
        # cabin lights: a row of little lamps, one for each mood
        for i, m in enumerate(decor.MOODS):
            x, y = -14.2, 3.0 + i * 0.9
            k.cyl(x, y, 0, 0.18, 0.08, GOLD, n=10)
            k.cyl(x, y, 0.08, 0.03, 1.3, GOLD, n=5)
            k.ball(x, y, 1.5, 0.22, m[3][0], glow=True)
            for j, c in enumerate(m[3]):
                k.gem(x + 0.25, y, 1.1 + j * 0.15, 0.05, 0.1, c, glow=True)
            self.lamp((x + 0.6, y, 1.5), m[3][0], 0.1)
        self.sign('CABIN LIGHTS', 'Light moods for your cabin', -12.6, 1.0, 2.6, 0, 2.8, 0.7, (800, 200))
        self.items.append((Point3(-12.6, 5.0, 1.5), 'Browse cabin lights', ('shop', 'cat', 'moods'), 2.0))
        # keepsakes: a glass case of little things from the games
        x0 = 13.2
        k.box(x0, 4.5, 0, 2.2, 4.0, 1.0, hexc('#6a4a3a'))
        k.glass.add(*box(2.0, 3.8, 1.2), (0.1, 0.13, 0.15), o=(x0, 4.5, 1.6))
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.box(x0 + sx * 0.97, 4.5 + sy * 1.87, 1.0, 0.08, 0.08, 1.2, GOLD)
        k.box(x0, 4.5, 2.2, 2.2, 4.0, 0.1, GOLD)
        for i in range(8):
            k.gem(x0 + (i % 2) * 0.7 - 0.35, 3.0 + (i // 2) * 0.9, 1.4, 0.12, 0.3, [PINK, MINT, SKY, GOLD][i % 4], glow=True)
        self.rects.append((x0 - 1.1, 2.5, x0 + 1.1, 6.5))
        self.sign('KEEPSAKES', 'Little things from the games you love', 13.2, 1.0, 2.6, 0, 2.8, 0.7, (800, 200))
        self.items.append((Point3(11.2, 4.5, 1.5), 'Browse keepsakes', ('shop', 'cat', 'keepsakes'), 2.0))

    def _hangar(self, k):
        H2 = 11.0
        for (x0, y0, x1, y1) in ((-11.2, 38, -10.8, 60), (10.8, 38, 11.2, 60)):
            self.wall(x0, y0, x1, y1, H2, (0.5, 0.4, 0.37))
        self.wall(-11, 59.8, -4.5, 60.2, H2, (0.5, 0.4, 0.37)); self.wall(4.5, 59.8, 11, 60.2, H2, (0.5, 0.4, 0.37))
        # clay ribs carry a round roof, as the hangar outside
        v = k.sub(); v.smooth = True
        for y in (39.2, 43.4, 47.6, 51.8, 56.0):
            bazaar.arch_wall(v, 21.6, 11.0, 20.6, 10.7, 0.55, bazaar.CLAY * 0.9, y=y, p=40, bevel=0.05, n=17, legs=2, inner=bazaar.CLAY * 0.7)
        for y in (45.5, 53.9):
            for x in (-5.5, 5.5):
                k.cyl(x, y, 7.6, 0.03, 3.4, (0.2, 0.18, 0.2), n=4); k.ball(x, y, 7.4, 0.35, (0.95, 0.97, 1.0), glow=True)
        # metal floor with hazard stripes
        for ix in range(11):
            for iy in range(11):
                k.box(-10 + ix * 2, 39 + iy * 2, -0.2, 1.96, 1.96, 0.2, hexc('#4a4a58') if (ix + iy) % 2 else hexc('#56566a'))
        for i in range(12):
            k.box(-10.5 + i * 1.9, 39.0, 0.0, 0.9, 0.6, 0.02, hexc('#ffd24a'), R=rot_z(0.6))
        # the open launch doors at the back: you can see space through them
        k.box(0, 60.1, 0, 9.0, 0.1, 9.0, hexc('#14103a'), glow=True)
        for i in range(60):
            k.gem(random.uniform(-4.3, 4.3), 60.0, random.uniform(0.4, 8.6), 0.04, 0.08, (1, 1, 0.9), glow=True)
        k.ball(2.2, 60.0, 6.2, 0.9, hexc('#ff9a6a'), glow=True)
        k.ring(2.2, 59.9, 6.2, 1.4, 0.06, hexc('#ffe0a0'), R=rot_x(1.2), glow=True)
        k.box(0, 60.0, H2 - 2.0, 9.2, 0.4, 2.0, (0.5, 0.4, 0.37))
        for s in (-1, 1):
            k.box(s * 5.4, 59.6, 0, 1.6, 0.6, 9.0, (0.6, 0.5, 0.46))
        k.box(0, 49, H2, 22.4, 22.4, 0.3, hexc('#3a3a48'))
        for x in np.arange(-9, 10, 3.0):
            k.box(x, 49, H2 - 0.5, 0.25, 22, 0.5, hexc('#6a6a7a'))
        # the turntable your ship stands on
        tx, ty = HANGAR_TT
        k.cyl(tx, ty, 0, 5.2, 0.3, hexc('#30303c'), n=40)
        k.ring(tx, ty, 0.3, 5.0, 0.08, hexc('#7affc8'), n=48, glow=True)
        k.ring(tx, ty, 0.32, 3.4, 0.05, hexc('#7affc8'), n=40, glow=True)
        self.circles.append((tx, ty, 5.0))
        # arms, crates and tanks around the edges
        for (x, y) in ((-9.0, 42.0), (9.0, 56.0)):
            k.cyl(x, y, 0, 0.8, 0.6, hexc('#ffd24a'), n=12)
            ak = k.sub(x, y, 0.6, rot_z(0.8 if x < 0 else -2.4))
            ak.cyl(0, 0, 0, 0.25, 3.5, hexc('#e8b030'), n=8, R=rot_x(-0.5))
            ak.cyl(0, 1.7, 3.0, 0.2, 2.5, hexc('#e8b030'), n=8, R=rot_x(-1.6))
            ak.box(0, 4.2, 2.8, 0.6, 0.6, 0.6, hexc('#30303a'))
            self.circles.append((x, y, 0.9))
        for (x, y, s) in ((-9.2, 52.0, 1.2), (-8.0, 53.2, 0.9), (-9.3, 54.4, 1.0), (8.8, 41.5, 1.1), (9.4, 46.0, 1.3)):
            k.box(x, y, 0, s, s, s, hexc('#a8784a'), R=rot_z(x * 0.3), jit=0.05)
            k.box(x, y, s * 0.45, s + 0.02, s * 0.2, s * 0.1, hexc('#7a5434'), R=rot_z(x * 0.3))
            self.circles.append((x, y, s * 0.7))
        for y in (44.0, 47.0):
            k.cyl(-9.6, y, 0, 0.7, 4.0, hexc('#c8323c'), n=14)
            k.ball(-9.6, y, 4.0, 0.7, hexc('#c8323c'), squash=0.5)
            self.circles.append((-9.6, y, 0.8))
        # the console
        cxn, cyn = 5.8, 43.0
        k.box(cxn, cyn, 0, 1.8, 1.0, 1.0, hexc('#30303c'))
        k.box(cxn, cyn - 0.1, 1.0, 1.8, 0.9, 0.12, hexc('#3a3a4a'), R=rot_x(-0.35))
        k.box(cxn, cyn - 0.12, 1.12, 1.4, 0.6, 0.04, hexc('#7affc8'), R=rot_x(-0.35), glow=True)
        for j in range(5):
            k.ball(cxn - 0.7 + j * 0.35, cyn - 0.5, 0.95, 0.05, [PINK, MINT, SKY, GOLD, PINK][j], glow=True)
        self.circles.append((cxn, cyn, 1.0))
        self.sign('HANGAR', 'Press E at the console to change your ship', cxn, cyn + 0.6, 2.6, 0, 2.8, 0.65, (900, 200))
        self.items.append((Point3(cxn, cyn - 1.4, 1.5), 'Change your ship (hangar)', ('shop', 'hangar'), 1.8))
        for (x, y) in ((-6, 44), (6, 54), (-6, 55), (0, 42)):
            self.lamp((x, y, 7.0), (1.0, 0.98, 1.1), 0.02)
        self.lamp((tx, ty, 6.0), (1.4, 1.3, 1.2), 0.015)
        self.make_hangar_ship()

    def make_hangar_ship(self):
        if self.hangar_node is not None:
            h = self.hangar_node.getH(); self.hangar_node.removeNode()
            self.spin = [s for s in self.spin if s[0] is not self.hangar_node]
        else:
            h = 200
        save = self.g.save
        lit, glow, eng = ships.build(save.get('ship', 'acorn'), save.get('paint', 'factory'))
        n = self.node.attachNewNode('hangar-ship'); n.setPos(HANGAR_TT[0], HANGAR_TT[1], 0.3 + 1.95 * 1.1); n.setScale(1.1)
        n.attachNewNode(lit); look.unlit(n.attachNewNode(glow))
        fl = n.attachNewNode(ships.flame(save.get('trail', 'classic'), save.get('ship', 'acorn'))); fl.setPos(*eng); fl.setScale(0.7); look.unlit(fl)
        n.setH(h)
        self.hangar_node = n
        self.spin.append((n, 14, 0, 0))
        if not self.g.simple:
            look.mark_unlit(n)

    def enter(self):
        super().enter()
        self.make_hangar_ship()        # you may have changed ships since the shop was built
        self.show_hud('')
        # load the item pictures one per frame in the background, so the shop panels open without a pause
        todo = [i['id'] for i in store.ITEMS]

        def preload(task):
            if not todo or self.g.inside is not self:
                return task.done
            try:
                self.g.shop_tex(todo.pop(0))
            except Exception:
                pass
            return task.cont
        self.g.taskMgr.remove('shop-preload'); self.g.taskMgr.add(preload, 'shop-preload')

    def greeting(self):
        return random.choice(GREETINGS)
