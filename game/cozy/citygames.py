"""One genre game in every city, each made to feel like the genre it belongs to:

  Hollow Town   Candle Night     light ten graveyard candles before your lantern burns out, and dodge the ghosts
  Ironhold      The Archery Range  aim and shoot at targets that pop up, slide and hide, in 45 seconds
  The Wildlands Photo Safari     a calm one with no clock: photograph eight animals and sights
  Kettleton     The Tea Round    carry a tray of tea to five townsfolk who are waiting for it
  Prism City    Memory Chimes    the pads sing a tune, you walk it back, and it grows longer
  Bounce Town   Jelly Tag        catch eight bouncy jellies before the minute is up

Playing them is also a way to find games: townsfolk tip you off about games while you play, and the end
screen always shows games from the same planet (and one from a neighbouring genre) you might like."""
import math
import random
import numpy as np
from panda3d.core import Point3, Vec3, TransparencyAttrib
from direct.gui.DirectGui import DirectFrame, OnscreenText, DGG
from .geo import Builder, rot_x, rot_y, rot_z
from .kit import Kit
from .cities import CityGame, shade
from . import folk


def mmss(s):
    s = max(0, int(s))
    return f'{s // 60}:{s % 60:02d}'


class GenreGame(CityGame):
    key = 'play'
    title = ''
    sub = ''
    win_pts = 50

    def __init__(self, hall, city):
        super().__init__(hall, city, self.title)
        self.life = None

    # called once the city's nodes exist
    def build_moving(self):
        pass

    def done(self, won, headline, line, why):
        """end of a round: sound, points, best score, and a page of games you might like"""
        self.active = False
        g = self.g
        g.sfx('win' if won else 'fail', 0.55)
        played = g.save.d.setdefault('genre_played', [])
        if self.h.genre not in played:
            played.append(self.h.genre); g.save.write()
        if won:
            self.h.reward('play-' + self.h.genre, self.win_pts, f'{self.title} in {self.c.name}')
        self.h.show_hud(headline, line)
        if self.h.cross is not None:
            self.h.cross.hide()
        g.taskMgr.doMethodLater(1.4, lambda t: self.c.life.recommend(
            f'{"Well played" if won else "Nice try"}: {self.title}', why, f'{headline}\n{line}', again=self.start), 'cg-recommend')

    def stop(self, quiet=False):
        super().stop(quiet)
        if self.h.cross is not None:
            self.h.cross.hide()


# ================================================================================ Hollow Town: Candle Night
class CandleNight(GenreGame):
    title = 'Candle Night'
    sub = 'Light ten candles in the dark'
    FUEL = 55.0

    def __init__(self, hall, city):
        super().__init__(hall, city)
        c, k = city, city.k
        x0, y0, x1, y1 = city.arena
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.box = (x0 + 1.5, y0 + 1.5, x1 - 1.5, y1 - 1.5)
        k.box(cx, cy, -0.47, x1 - x0 - 1, y1 - y0 - 1, 0.55, (0.13, 0.16, 0.12))
        # a crooked iron fence with a gap at the front
        for i in range(int((x1 - x0) / 1.2)):
            x = x0 + 0.6 + i * 1.2
            for y in (y0 + 0.6, y1 - 0.6):
                if y == y0 + 0.6 and abs(x - cx) < 3:
                    continue
                k.box(x, y, 0, 0.07, 0.07, 1.6 + 0.2 * math.sin(i * 1.7), (0.12, 0.12, 0.14))
                k.cone(x, y, 1.6 + 0.2 * math.sin(i * 1.7), 0.07, 0.2, (0.12, 0.12, 0.14), n=4)
        for i in range(int((y1 - y0) / 1.2)):
            y = y0 + 0.6 + i * 1.2
            for x in (x0 + 0.6, x1 - 0.6):
                k.box(x, y, 0, 0.07, 0.07, 1.6 + 0.2 * math.sin(i * 1.3), (0.12, 0.12, 0.14))
        rng = np.random.default_rng(66)
        self.candles = []
        spots = []
        while len(spots) < 10:
            x, y = rng.uniform(x0 + 3, x1 - 3), rng.uniform(y0 + 5, y1 - 3)
            if all(math.hypot(x - a, y - b) > 6 for a, b in spots):
                spots.append((x, y))
        for (x, y) in spots:
            k.cyl(x, y, 0, 0.35, 0.6, (0.3, 0.3, 0.32), n=8)
            k.cyl(x, y, 0.6, 0.14, 0.4, (0.92, 0.88, 0.78), n=8)
            c.circles.append((x, y, 0.35))
            self.candles.append(dict(x=x, y=y, lit=False))
        for i in range(16):
            x, y = rng.uniform(x0 + 2, x1 - 2), rng.uniform(y0 + 4, y1 - 2)
            if all(math.hypot(x - s[0], y - s[1]) > 2.5 for s in spots):
                c._grave(x, y)
        city.board('play', self.title, self.sub, cx, y0 - 1.0, 0)
        self.ghosts = []

    def build_moving(self):
        from .citylife import person
        for cd in self.candles:
            b = Builder(); k = Kit(b, b)
            k.cone(0, 0, 0, 0.12, 0.38, (1.0, 0.75, 0.3), n=6, glow=True)
            k.ball(0, 0, 0.1, 0.2, (1.0, 0.55, 0.15), glow=True)
            n = self.c.part('candle', b, (cd['x'], cd['y'], 1.0), glow=True)
            n.hide(); cd['node'] = n
        for i in range(4):
            f = folk.figure(self.c.node, 'ghost', None, i, None, f'cn-ghost{i}')
            if f is not None:
                n = f.node; n.hide(); f.play('walk', 1.3)
            else:
                b, gl = Builder(), Builder()
                person('ghost', (0.85, 0.98, 0.92), (0.4, 1.0, 0.6), np.random.default_rng(i), b, gl)
                n = self.c.life._node(f'cn-ghost{i}', b, gl)
                n.hide(); n.setTransparency(TransparencyAttrib.M_alpha); n.setColorScale(1, 1, 1, 0.75)
            self.ghosts.append(dict(node=n, fig=f, x=0.0, y=0.0, vx=0.0, vy=0.0, cool=0.0))

    def start(self):
        super().start()
        x0, y0, x1, y1 = self.box
        self.fuel = self.FUEL; self.lit = 0
        for cd in self.candles:
            cd['lit'] = False; cd['node'].hide()
        for i, gh in enumerate(self.ghosts):
            gh['x'], gh['y'] = random.uniform(x0, x1), random.uniform((y0 + y1) / 2, y1)
            gh['node'].show(); gh['cool'] = 2.0
        self.g.ui.toast('Candle Night: walk up to each candle to light it. Ghosts blow your lantern down, so keep away from them.', 5)

    def stop(self, quiet=False):
        super().stop(quiet)
        for gh in self.ghosts:
            gh['node'].hide()

    def update(self, dt, p):
        if not self.active:
            return
        self.clock += dt
        self.fuel -= dt
        x0, y0, x1, y1 = self.box
        for cd in self.candles:
            if not cd['lit'] and math.hypot(p.x - cd['x'], p.y - cd['y']) < 1.5:
                cd['lit'] = True; cd['node'].show(); self.lit += 1; self.fuel = min(self.FUEL, self.fuel + 6)
                self.g.sfx('pickup', 0.5)
                self.g.particles.burst(self.c.node, Point3(cd['x'], cd['y'], 1.2), (1.0, 0.75, 0.35), 20, 2.5, 0.6, 0.12, -1)
                self.c.lamp((cd['x'], cd['y'], 1.6), (1.0, 0.6, 0.25), 0.25)
                if self.lit in (4, 8):
                    self.c.life.suggest('Old Tobias, the lamplighter', 'Nicely lit! Games that light up the dark, like this one:')
        for gh in self.ghosts:
            if gh['cool'] > 0:
                gh['cool'] -= dt
            dx, dy = p.x - gh['x'], p.y - gh['y']
            d = math.hypot(dx, dy)
            sp = 2.2 + self.clock * 0.02
            if d < 12 and gh['cool'] <= 0:
                gh['vx'] += dx / max(d, 0.1) * sp * dt * 2; gh['vy'] += dy / max(d, 0.1) * sp * dt * 2
            else:
                gh['vx'] += random.uniform(-1, 1) * dt * 3; gh['vy'] += random.uniform(-1, 1) * dt * 3
            v = math.hypot(gh['vx'], gh['vy'])
            if v > sp:
                gh['vx'] *= sp / v; gh['vy'] *= sp / v
            gh['x'] = min(x1, max(x0, gh['x'] + gh['vx'] * dt)); gh['y'] = min(y1, max(y0, gh['y'] + gh['vy'] * dt))
            n = gh['node']
            n.setPos(gh['x'], gh['y'], 0.0 if gh['fig'] else 0.3 + 0.25 * math.sin(self.clock * 2 + gh['x']))
            n.setH(math.degrees(math.atan2(gh['vx'], -gh['vy'])))
            if d < 1.4 and gh['cool'] <= 0:
                self.fuel -= 8; gh['cool'] = 3.0
                gh['vx'], gh['vy'] = -dx / max(d, 0.1) * 6, -dy / max(d, 0.1) * 6
                self.g.sfx('ghost', 0.6)
                self.g.particles.burst(self.c.node, Point3(p.x, p.y, 1.4), (0.5, 1.0, 0.6), 26, 3, 0.8, 0.14, 0)
                self.g.ui.toast('Whooo! A ghost blew your lantern down. Light candles to fill it again.', 2.2)
        self.h.show_hud(f'Candle Night  ·  {self.lit} of {len(self.candles)} candles  ·  lantern {mmss(self.fuel)}',
                        'Walk up to an unlit candle. Keep away from the ghosts.')
        if self.lit == len(self.candles):
            better, b = self.h.best('play-horror', round(self.clock, 1))
            for gh in self.ghosts:
                gh['node'].hide()
            self.done(True, f'Every candle is lit, in {mmss(self.clock)}!', f"Best {mmss(b)}{'  ·  new best' if better else ''}",
                      'People who light every candle in Hollow Town also love these spooky games.')
        elif self.fuel <= 0:
            for gh in self.ghosts:
                gh['node'].hide()
            self.done(False, f'Your lantern went out. {self.lit} of {len(self.candles)} candles lit.', 'Press E at the sign to try again.',
                      'The night is long. While you rest, here are some spooky games to try.')


# ================================================================================ Ironhold: The Archery Range
class Archery(GenreGame):
    title = 'The Archery Range'
    sub = 'Hit targets for 45 seconds'
    captures_use = True
    TIME = 45.0

    def __init__(self, hall, city):
        super().__init__(hall, city)
        c, k = city, city.k
        x0, y0, x1, y1 = city.arena
        cx = (x0 + x1) / 2
        self.line_y = y0 + 4.0
        k.box(cx, (y0 + y1) / 2, -0.47, x1 - x0 - 1, y1 - y0 - 1, 0.55, (0.5, 0.6, 0.34))
        k.box(cx, self.line_y, 0.0, x1 - x0 - 4, 0.25, 0.04, (0.95, 0.92, 0.85))
        for i in range(5):     # lanes
            lx = x0 + 3 + i * (x1 - x0 - 6) / 4
            k.box(lx, (self.line_y + y1) / 2, 0.0, 0.12, y1 - self.line_y - 2, 0.03, (0.85, 0.82, 0.7))
        k.box(cx, y1 - 1.2, 0, x1 - x0 - 2, 2.0, 3.2, (0.6, 0.45, 0.3))     # the straw wall at the back
        for i in range(int((x1 - x0 - 2) / 1.4)):
            k.box(x0 + 1.7 + i * 1.4, y1 - 2.25, 0, 1.3, 0.1, 3.0, (0.85, 0.72, 0.4) if i % 2 else (0.8, 0.66, 0.36))
        c.rect(x0 + 1, y1 - 2.3, x1 - 1, y1)
        for s in (-1, 1):   # banner poles
            px = cx + s * (x1 - x0) / 2.4
            k.cyl(px, self.line_y - 1.0, 0, 0.08, 5, (0.3, 0.25, 0.2), n=6)
            k.box(px + s * 0.6, self.line_y - 1.0, 3.2, 1.2, 0.05, 1.8, (0.75, 0.15, 0.15) if s < 0 else (0.15, 0.3, 0.7))
            c.circles.append((px, self.line_y - 1.0, 0.1))
        k.box(cx - 5, self.line_y - 1.6, 0, 1.6, 0.6, 1.0, (0.45, 0.32, 0.2))    # a rack of bows
        for i in range(4):
            k.cyl(cx - 5.6 + i * 0.4, self.line_y - 1.6, 1.0, 0.03, 1.4, (0.55, 0.35, 0.2), n=4, R=rot_y(0.2))
        c.rect(cx - 5.8, self.line_y - 1.9, cx - 4.2, self.line_y - 1.3)
        self.lanes = [x0 + 3 + i * (x1 - x0 - 6) / 4 for i in range(5)]
        self.dists = [y1 - 6, y1 - 10, y1 - 14]
        self.bounds_x = (x0 + 3, x1 - 3)
        city.board('play', self.title, self.sub, cx + 6, y0 - 1.0, 0)

    def build_moving(self):
        self.targets = []
        for i in range(5):
            b = Builder(); k = Kit(b, b)
            for r, col in ((1.0, (0.95, 0.95, 0.92)), (0.72, (0.2, 0.35, 0.8)), (0.46, (0.85, 0.2, 0.2)), (0.2, (1.0, 0.85, 0.3))):
                k.cyl(0, -0.02 * (1.0 - r), 0, r, 0.08 + 0.02 * (1.0 - r), col, n=24, R=rot_x(math.pi / 2))
            k.box(0, 0.1, -1.7, 0.1, 0.1, 1.7, (0.4, 0.28, 0.18))
            k.box(0, 0.4, -1.7, 1.0, 0.1, 0.1, (0.4, 0.28, 0.18))
            n = self.c.part(f'target{i}', b, (0, 0, -10))
            n.hide()
            self.targets.append(dict(node=n, up=0.0, life=0.0, x=0.0, y=0.0, z=1.7, vx=0.0, on=False))
        b = Builder(); k = Kit(b, b)
        k.cyl(0, 0, 0, 0.025, 0.9, (0.5, 0.36, 0.22), n=4, R=rot_x(-math.pi / 2))
        k.cone(0, 0.9, 0, 0.06, 0.18, (0.7, 0.7, 0.75), n=4, R=rot_x(-math.pi / 2))
        for s in (-1, 1):
            k.box(s * 0.04, 0.05, 0, 0.06, 0.18, 0.01, (0.95, 0.95, 0.95))
        self.arrow_proto = self.c.part('arrow', b, (0, 0, -10)); self.arrow_proto.hide()
        self.arrows = []

    def start(self):
        super().start()
        self.score, self.shots, self.hits = 0, 0, 0
        self.spawn_t = 0.0
        for t in self.targets:
            t['on'] = False; t['node'].hide()
        for a in self.arrows:
            a.removeNode()
        self.arrows = []
        if self.h.cross is not None:
            self.h.cross.show()
        self.g.ui.toast('The Archery Range: point at a target and click (or press E) to shoot. The gold middle is worth 10.', 4.5)

    def stop(self, quiet=False):
        super().stop(quiet)
        for t in getattr(self, 'targets', []):
            t['on'] = False; t['node'].hide()

    def _spawn(self):
        free = [t for t in self.targets if not t['on']]
        if not free:
            return
        t = random.choice(free)
        t['on'] = True; t['up'] = 0.0
        t['life'] = random.uniform(3.0, 5.0) * (1.0 - min(0.4, self.clock / 120))
        t['x'] = random.choice(self.lanes); t['y'] = random.choice(self.dists)
        t['vx'] = random.choice((0.0, 0.0, 1.4, -1.4)) * (1 + self.clock / 45)
        t['node'].show()
        self.g.sfx('whoosh', 0.25)

    def click(self):
        if not self.active:
            return
        h, g = self.h, self.g
        cam = g.camera.getPos(h.root)
        fwd = h.root.getRelativeVector(g.camera, Vec3(0, 1, 0)); fwd.normalize()
        self.shots += 1
        g.sfx('whoosh', 0.35, 1.5)
        best = None
        for t in self.targets:
            if not t['on'] or t['up'] < 0.6 or abs(fwd.y) < 1e-3:
                continue
            k = (t['y'] - 0.06 - cam.y) / fwd.y
            if k <= 0:
                continue
            q = cam + fwd * k
            d = math.hypot(q.x - t['x'], q.z - t['z'])
            if d < 1.0 and (best is None or k < best[0]):
                best = (k, t, d, q)
        if best is None:
            k = (self.dists[0] + 4.5 - cam.y) / fwd.y if abs(fwd.y) > 1e-3 else -1
            if 0 < k < 60:
                self._stick(cam + fwd * k, fwd)
            return
        k, t, d, q = best
        pts = 10 if d < 0.2 else 6 if d < 0.46 else 3 if d < 0.72 else 1
        self.score += pts; self.hits += 1
        self._stick(q, fwd, t['node'])
        g.sfx('thunk', 0.6)
        g.particles.burst(self.c.node, Point3(q.x, q.y - 0.1, q.z), (1.0, 0.85, 0.4) if pts == 10 else (1.0, 1.0, 1.0), 16 + pts, 3, 0.5, 0.12, -2)
        g.ui.toast(f'+{pts}' + ('  Bullseye!' if pts == 10 else ''), 1.0)
        t['life'] = min(t['life'], 0.5)

    def _stick(self, q, fwd, parent=None):
        a = self.arrow_proto.copyTo(self.c.node)
        a.show(); a.setPos(q - fwd * 0.75)
        a.lookAt(q + fwd)
        if parent is not None:
            a.wrtReparentTo(parent)
        self.arrows.append(a)
        if len(self.arrows) > 24:
            self.arrows.pop(0).removeNode()

    def update(self, dt, p):
        if not self.active:
            return
        self.clock += dt
        self.spawn_t -= dt
        if self.spawn_t <= 0:
            self._spawn(); self.spawn_t = random.uniform(0.8, 1.6) * (1.0 - min(0.4, self.clock / 90))
        for t in self.targets:
            if not t['on']:
                continue
            t['life'] -= dt
            if t['life'] <= 0:
                t['up'] = max(0.0, t['up'] - dt * 4)
                if t['up'] <= 0:
                    t['on'] = False; t['node'].hide()
                    for a in list(self.arrows):
                        if a.getParent() == t['node']:
                            a.removeNode(); self.arrows.remove(a)
            else:
                t['up'] = min(1.0, t['up'] + dt * 4)
            t['x'] += t['vx'] * dt
            if not (self.bounds_x[0] < t['x'] < self.bounds_x[1]):
                t['vx'] *= -1; t['x'] = min(self.bounds_x[1], max(self.bounds_x[0], t['x']))
            t['node'].setPos(t['x'], t['y'], t['z'] - 1.7 * (1 - t['up']))
            t['node'].setP(-90 * (1 - t['up']))
        left = self.TIME - self.clock
        acc = int(100 * self.hits / max(1, self.shots))
        self.h.show_hud(f'The Archery Range  ·  {self.score} points  ·  {mmss(left)}', f'{self.hits} hits from {self.shots} arrows ({acc}%). Gold middle 10, red 6, blue 3.')
        if self.shots in (12,) and not getattr(self, '_tipped', False):
            self._tipped = True
            self.c.life.suggest('Kestrel, the archery coach', 'Good aim! If you like this, try:')
        if left <= 0:
            self._tipped = False
            for t in self.targets:
                t['on'] = False; t['node'].hide()
            better, b = self.h.best('play-pvp', self.score, lower_is_better=False)
            won = self.score >= 60
            self.done(won, f'{self.score} points from {self.shots} arrows!', f"Best {b}{'  ·  new best' if better else ''}" + ('' if won else '  ·  60 points wins the badge'),
                      'Archers in Ironhold also love these games of skill and duels.')


# ================================================================================ The Wildlands: Photo Safari
class PhotoSafari(GenreGame):
    title = 'Photo Safari'
    sub = 'Photograph eight wild things'
    captures_use = True
    win_pts = 60

    def __init__(self, hall, city):
        super().__init__(hall, city)
        y0 = city.y0
        self.sights = [('the windmill', 64.0, y0 + 124, 10.0), ('the stone circle', 80.0, y0 + 230, 3.0),
                       ('the great tree', -95.0, y0 + 250, 18.0), ('the lake', -60.0, y0 + 150, 0.0)]
        city.board('play', self.title, self.sub, -10.0, y0 + 14.0, 0)
        self.frame = None

    def _subjects(self):
        """(name, x, y, z, max distance)"""
        L = self.c.life
        out = []
        for an in L.animals:
            x, y = an['pos']
            if an.get('state') == 'down':
                continue
            out.append(({'deer': 'a deer', 'rabbit': 'a rabbit', 'sheep': 'a sheep', 'horse': 'a wild horse', 'wolf': 'a wolf', 'fox': 'a fox', 'boar': 'a boar', 'bear': 'the old bear'}.get(an['kind'], an['kind']), x, y, self.c.gz(x, y) + 0.6, 40.0))
        for w in L.strollers:
            if w['kind'] == 'poly' and 'last' in w:
                out.append(('a hiker', w['last'][0], w['last'][1], self.c.gz(w['last'][0], w['last'][1]) + 1.2, 40.0))
        for node, sp in L.flocks:
            q = node.getPos(self.c.node)
            b = node.getTightBounds(self.c.node)
            if b:
                q = (b[0] + b[1]) * 0.5
            out.append(('a flock of birds', q.x, q.y, q.z, 90.0))
        for (nm, x, y, z) in self.sights:
            out.append((nm, x, y, self.c.gz(x, y) + z, 170.0))
        return out

    NEED = ['a deer', 'a rabbit', 'a sheep', 'a hiker', 'a flock of birds', 'the windmill', 'the stone circle', 'the great tree']

    def start(self):
        super().start()
        self.got = []
        self._frame(True)
        self.g.ui.toast('Photo Safari: point the camera and click (or press E) to take a photo. Get close to animals. Take your time.', 5)

    def _frame(self, on):
        g = self.g
        if on and self.frame is None:
            self.frame = DirectFrame(parent=g.aspect2d, frameColor=(0, 0, 0, 0), frameSize=(-1, 1, -1, 1))
            for sx in (-1, 1):
                for sy in (-1, 1):
                    DirectFrame(parent=self.frame, frameColor=(1, 1, 1, 0.85), frameSize=(0, 0.12 * -sx, 0, 0.008 * -sy), pos=(sx * 0.55, 0, sy * 0.36))
                    DirectFrame(parent=self.frame, frameColor=(1, 1, 1, 0.85), frameSize=(0, 0.008 * -sx, 0, 0.12 * -sy), pos=(sx * 0.55, 0, sy * 0.36))
            DirectFrame(parent=self.frame, frameColor=(1, 0.3, 0.3, 0.9), frameSize=(-0.012, 0.012, -0.012, 0.012), pos=(0.5, 0, 0.31))
            self.flash = DirectFrame(parent=g.render2d, frameColor=(1, 1, 1, 0), frameSize=(-1, 1, -1, 1), sortOrder=40)
            self.flash.setTransparency(TransparencyAttrib.M_alpha)
            self.flash_a = 0.0
        if self.frame is not None:
            self.frame.show() if on else self.frame.hide()

    def stop(self, quiet=False):
        super().stop(quiet)
        self._frame(False)

    def done(self, *a, **kw):
        self._frame(False)
        super().done(*a, **kw)

    def click(self):
        if not self.active:
            return
        g, h = self.g, self.h
        g.sfx('shutter', 0.7)
        self.flash_a = 1.0
        cam = g.camera.getPos(h.root)
        fwd = h.root.getRelativeVector(g.camera, Vec3(0, 1, 0)); fwd.normalize()
        best = None
        for (nm, x, y, z, far) in self._subjects():
            v = Vec3(x, y, z) - cam
            d = v.length()
            if d > far or d < 0.5:
                continue
            v /= d
            ang = math.degrees(math.acos(max(-1.0, min(1.0, v.dot(fwd)))))
            lim = 9.0 + (300.0 / max(d, 8.0) if nm.startswith('the ') else 0.0)
            if ang < lim and (best is None or ang < best[0]):
                best = (ang, nm, d)
        if best is None:
            g.ui.toast('Click! A lovely photo of... the sky. Point the middle of the frame at an animal or a sight.', 2.4)
            return
        nm = best[1]
        if nm in self.got:
            g.ui.toast(f'Another photo of {nm}. Your album already has one.', 2.0)
            return
        if nm not in self.NEED:
            g.ui.toast(f'A nice photo of {nm}.', 1.8)
            return
        self.got.append(nm)
        g.sfx('pickup', 0.5)
        g.ui.toast(f'Snap! {nm.capitalize()} goes in the album. {len(self.got)} of {len(self.NEED)}.', 2.6)
        if len(self.got) in (2, 5):
            self.c.life.suggest('Sola, the stargazer', f'That photo of {nm} reminds me of a game you would like:')
        if len(self.got) == len(self.NEED):
            better, b = self.h.best('play-open', round(self.clock, 1))
            self._frame(False)
            self.done(True, f'Your album is full, in {mmss(self.clock)}!', f"Best {mmss(b)}{'  ·  new best' if better else ''}",
                      'Explorers who fill the Wildlands album also love these big open worlds.')

    def update(self, dt, p):
        if self.frame is not None and getattr(self, 'flash_a', 0) > 0:
            self.flash_a = max(0.0, self.flash_a - dt * 1.8)          # the shutter: the view dims softly and comes back
            self.flash['frameColor'] = (0.03, 0.02, 0.06, 0.45 * math.sin(math.pi * self.flash_a))
        if not self.active:
            return
        self.clock += dt
        left = [n for n in self.NEED if n not in self.got]
        self.h.show_hud(f'Photo Safari  ·  {len(self.got)} of {len(self.NEED)} photos  ·  {mmss(self.clock)}',
                        'Still to find: ' + ', '.join(left[:4]) + ('...' if len(left) > 4 else ''))


# ================================================================================ Kettleton: The Tea Round
class TeaRound(GenreGame):
    title = 'The Tea Round'
    sub = 'Bring tea to five townsfolk'
    LIMIT = 210.0

    def __init__(self, hall, city):
        super().__init__(hall, city)
        c, k = city, city.k
        x0, y0, x1, y1 = city.arena
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        k.box(cx, cy, -0.47, x1 - x0 - 1, y1 - y0 - 1, 0.55, (0.52, 0.72, 0.4))
        k.box(cx, cy, -0.44, 14, 14, 0.55, (0.86, 0.78, 0.66))
        # the tea cart
        kk = k.sub(cx, cy + 2, 0)
        kk.box(0, 0, 0.4, 3.2, 1.4, 1.0, (0.55, 0.32, 0.25))
        kk.box(0, 0, 1.4, 3.4, 1.6, 0.08, (0.95, 0.9, 0.82))
        for s in (-1, 1):
            kk.cyl(s * 1.3, -0.75, 0.35, 0.35, 0.1, (0.25, 0.2, 0.18), n=12, R=rot_y(math.pi / 2))
            kk.box(s * 1.5, 0.6, 1.4, 0.08, 0.08, 1.6, (0.9, 0.88, 0.85))
        for i in range(6):
            kk.box(-1.5 + i * 0.6 + 0.3, 0.3, 3.0, 0.6, 1.8, 0.06, (0.95, 0.45, 0.5) if i % 2 else (1.0, 0.97, 0.92), R=rot_x(-0.2))
        kk.lathe(-0.6, 0, 1.48, [(0.2, 0), (0.32, 0.1), (0.34, 0.3), (0.22, 0.48), (0.0, 0.52)], (0.95, 0.6, 0.65), n=14)
        for i in range(4):
            kk.cyl(0.3 + i * 0.3, -0.2, 1.48, 0.1, 0.12, (1, 1, 1), n=8)
        c.rect(cx - 1.7, cy + 1.2, cx + 1.7, cy + 2.8)
        for (tx, ty) in ((cx - 4.5, cy - 3.5), (cx + 4.5, cy - 3.5), (cx - 4.5, cy + 5), (cx + 4.5, cy + 5)):
            k.cyl(tx, ty, 0, 0.08, 0.75, (0.3, 0.25, 0.2), n=5); k.cyl(tx, ty, 0.75, 0.8, 0.06, (0.98, 0.95, 0.9), n=16)
            k.cyl(tx, ty, 0.81, 0.08, 0.1, (0.95, 0.7, 0.4), n=8)
            for s in (-1, 1):
                k.box(tx + s * 1.1, ty, 0, 0.5, 0.5, 0.45, (0.55, 0.38, 0.28))
            c.circles.append((tx, ty, 0.8))
        c.k.string_lights((x0 + 2, y0 + 2, 3.2), (x1 - 2, y1 - 2, 3.2), 18, 0.8, [(1.0, 0.8, 0.5), (1.0, 0.6, 0.65)])
        c.k.string_lights((x1 - 2, y0 + 2, 3.2), (x0 + 2, y1 - 2, 3.2), 18, 0.8, [(1.0, 0.8, 0.5), (0.7, 0.85, 1.0)])
        c.lamp((cx, cy, 3), (1.0, 0.85, 0.65), 0.04)
        self.cart = (cx, cy)
        city.board('play', self.title, self.sub, cx, y0 - 1.0, 0)

    def build_moving(self):
        b = Builder(); k = Kit(b, b)
        k.cyl(0, 0, 0, 0.7, 60, (1.0, 0.75, 0.55), n=10, glow=True)
        k.cyl(0, 0, 0, 1.6, 0.12, (1.0, 0.85, 0.6), n=20, glow=True)
        self.beam = self.c.part('tea-beam', b, (0, 0, 0), glow=True)
        self.beam.hide()
        self.beam.setTransparency(TransparencyAttrib.M_alpha); self.beam.setColorScale(1, 1, 1, 0.55)

    def start(self):
        super().start()
        ts = list(self.c.life.talkers)
        random.shuffle(ts)
        self.order = ts[:5]
        self.served = 0
        self._mark()
        self.g.ui.toast('The Tea Round: five people are waiting for tea. Follow the warm light to each one.', 4.5)

    def _mark(self):
        t = self.order[self.served]
        self.beam.setPos(t['x'], t['y'], self.c.gz(t['x'], t['y'])); self.beam.show()

    def stop(self, quiet=False):
        super().stop(quiet)
        self.beam.hide()

    def update(self, dt, p):
        if not self.active:
            return
        self.clock += dt
        t = self.order[self.served]
        d = math.hypot(p.x - t['x'], p.y - t['y'])
        self.beam.setH(self.clock * 30)
        left = self.LIMIT - self.clock
        self.h.show_hud(f'The Tea Round  ·  {self.served} of 5 served  ·  {mmss(left)}',
                        f'{t["name"]} is waiting, about {int(d)} m away. Follow the warm light.')
        if d < 2.8:
            self.served += 1
            t['hop'] = 1.0
            self.g.sfx('pickup', 0.5)
            self.g.particles.burst(self.c.node, Point3(t['x'], t['y'], 2.0), (1.0, 0.85, 0.6), 24, 2.5, 0.9, 0.14, -0.5)
            self.c.life.suggest(f'{t["name"]}, {t["role"]}', 'Thank you, dear! Here is a game to go with your tea:')
            if self.served >= 5:
                self.beam.hide()
                better, b = self.h.best('play-cozy', round(self.clock, 1))
                stars = 3 if self.clock < 90 else 2 if self.clock < 140 else 1
                self.done(True, f'All five cups served in {mmss(self.clock)}!  ' + '*' * stars, f"Best {mmss(b)}{'  ·  new best' if better else ''}",
                          'Everyone in Kettleton who does the tea round loves these cosy games.')
                return
            self._mark()
        if left <= 0:
            self.beam.hide()
            self.done(False, f'The tea went cold. {self.served} of 5 cups served.', 'Press E at the sign to brew a new pot.',
                      'Put the kettle on and have a look at these cosy games.')


# ================================================================================ Prism City: Memory Chimes
class MemoryChimes(GenreGame):
    title = 'Memory Chimes'
    sub = 'Walk back the tune of the pads'
    COLS = [(0.45, 0.95, 1.0), (0.8, 0.55, 1.0), (1.0, 0.85, 0.5), (0.5, 1.0, 0.6), (1.0, 0.5, 0.6), (0.6, 0.7, 1.0)]
    ROUNDS = 6

    def __init__(self, hall, city):
        super().__init__(hall, city)
        c, k = city, city.k
        x0, y0, x1, y1 = city.arena
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 1
        k.box(cx, cy - 1, -0.47, x1 - x0 - 1, y1 - y0 - 1, 0.55, (0.08, 0.1, 0.16))
        k.cyl(cx, cy, -0.3, 9.5, 0.4, (0.14, 0.16, 0.26), n=36)
        k.ring(cx, cy, 0.12, 9.5, 0.08, (0.45, 0.95, 1.0), n=48, glow=True)
        k.cyl(cx, cy, 0, 0.6, 1.2, (0.14, 0.16, 0.26), n=8)
        c.circles.append((cx, cy, 0.7))
        self.pads = []
        for i in range(6):
            a = i / 6 * math.tau + math.pi / 2
            x, y = cx + math.cos(a) * 6, cy + math.sin(a) * 6
            k.cyl(x, y, 0, 1.75, 0.08, (0.1, 0.1, 0.16), n=24)
            self.pads.append((x, y))
        self.center = (cx, cy)
        city.board('play', self.title, self.sub, cx, y0 - 1.0, 0)

    def build_moving(self):
        self.pad_nodes = []
        for i, (x, y) in enumerate(self.pads):
            b = Builder(); k = Kit(b, b)
            k.cyl(0, 0, 0, 1.5, 0.12, (1, 1, 1), n=24, glow=True)
            n = self.c.part(f'chime{i}', b, (x, y, 0.06), glow=True)
            self.pad_nodes.append(n)
        b = Builder(); k = Kit(b, b)
        k.gem(0, 0, 0, 0.55, 1.6, (1, 1, 1), glow=True)
        self.crystal = self.c.part('chime-crystal', b, (self.center[0], self.center[1], 1.6), glow=True)
        self.glow = [0.0] * 6
        self._paint()

    def _paint(self):
        for i, n in enumerate(self.pad_nodes):
            c = self.COLS[i]; k = 0.28 + 0.72 * self.glow[i]
            n.setColorScale(c[0] * k, c[1] * k, c[2] * k, 1)
            n.setZ(0.06 + 0.1 * self.glow[i])

    def start(self):
        super().start()
        self.seq = [random.randrange(6) for _ in range(3)]
        self.round = 0
        self._show_seq()
        self.g.ui.toast('Memory Chimes: watch and listen, then walk over the pads in the same order.', 4.5)

    def _show_seq(self):
        self.state = 'show'; self.step = 0; self.wait = 1.2; self.inp = 0
        self.on_pad = self._pad_at(self.h.player())

    def _pad_at(self, p):
        for i, (x, y) in enumerate(self.pads):
            if math.hypot(p.x - x, p.y - y) < 1.6:
                return i
        return None

    def _ring(self, i):
        self.glow[i] = 1.0
        self.g.sfx(f'chime{i}', 0.55)

    def update(self, dt, p):
        self.glow = [max(0.0, x - dt * 2.2) for x in getattr(self, 'glow', [0.0] * 6)]
        if hasattr(self, 'pad_nodes'):
            self._paint()
            self.crystal.setH(self.crystal.getH() + dt * 40)
        if not self.active:
            return
        self.clock += dt
        L = len(self.seq)
        if self.state == 'show':
            self.wait -= dt
            if self.wait <= 0:
                if self.step < L:
                    self._ring(self.seq[self.step]); self.step += 1; self.wait = max(0.45, 0.75 - self.round * 0.05)
                else:
                    self.state = 'input'; self.inp = 0
            self.h.show_hud(f'Memory Chimes  ·  round {self.round + 1} of {self.ROUNDS}  ·  {L} notes', 'Watch and listen...')
            return
        pad = self._pad_at(p)
        if pad is not None and pad != self.on_pad:
            if pad == self.seq[self.inp]:
                self._ring(pad); self.inp += 1
                if self.inp == L:
                    self.round += 1
                    self.g.particles.burst(self.c.node, Point3(self.center[0], self.center[1], 2.4), self.COLS[pad], 40, 5, 1.0, 0.2, -2)
                    if self.round == 3:
                        self.c.life.suggest('Professor Quill, the riddle maker', 'What a memory! Your brain would enjoy this one:')
                    if self.round >= self.ROUNDS:
                        better, b = self.h.best('play-puzzle', round(self.clock, 1))
                        self.done(True, f'You sang back all {self.ROUNDS} tunes!', f"Time {mmss(self.clock)}  ·  best {mmss(b)}{'  ·  new best' if better else ''}",
                                  'Minds that remember every chime in Prism City love these puzzle games.')
                        return
                    self.seq.append(random.randrange(6))
                    self.g.ui.toast(f'Right! Round {self.round + 1}: one more note.', 1.8)
                    self._show_seq()
                    return
            else:
                self.glow[pad] = 1.0
                better, b = self.h.best('play-puzzle-rounds', self.round, lower_is_better=False)
                self.done(self.round >= 4, f'Oops, wrong pad. You finished {self.round} of {self.ROUNDS} rounds.', f"Best {b} rounds{'  ·  new best' if better else ''}  ·  four rounds wins the badge",
                          'Every great puzzler slips sometimes. Here are puzzle games to sharpen your memory.')
                return
        self.on_pad = pad
        self.h.show_hud(f'Memory Chimes  ·  round {self.round + 1} of {self.ROUNDS}  ·  note {self.inp + 1} of {L}', 'Walk over the pads in the order they sang.')


# ================================================================================ Bounce Town: Jelly Tag
class JellyTag(GenreGame):
    title = 'Jelly Tag'
    sub = 'Tag eight jellies in a minute'
    TIME = 60.0

    def __init__(self, hall, city):
        super().__init__(hall, city)
        c, k = city, city.k
        x0, y0, x1, y1 = city.arena
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        k.box(cx, cy, -0.47, x1 - x0 - 1, y1 - y0 - 1, 0.55, (0.6, 0.9, 0.55))
        cols = [(1.0, 0.45, 0.55), (0.45, 0.7, 1.0), (1.0, 0.85, 0.35), (0.6, 0.9, 0.5)]
        for i in range(int((x1 - x0) / 2)):    # a candy-stripe fence
            for y in (y0 + 0.8, y1 - 0.8):
                x = x0 + 1 + i * 2
                if y == y0 + 0.8 and abs(x - cx) < 3:
                    continue
                k.cyl(x, y, 0, 0.16, 1.1, cols[i % 4], n=8); k.ball(x, y, 1.15, 0.22, (1, 1, 1))
        for i in range(int((y1 - y0) / 2)):
            for x in (x0 + 0.8, x1 - 0.8):
                y = y0 + 1 + i * 2
                k.cyl(x, y, 0, 0.16, 1.1, cols[i % 4], n=8); k.ball(x, y, 1.15, 0.22, (1, 1, 1))
        for (bx, by) in ((cx - 7, cy - 5), (cx + 7, cy - 5), (cx, cy + 7)):    # mushrooms to dodge around
            k.cyl(bx, by, 0, 0.5, 1.4, (0.98, 0.95, 0.88), n=10); k.dome(bx, by, 1.3, 2.0, (1.0, 0.45, 0.5), squash=0.6)
            c.circles.append((bx, by, 0.6))
        self.box = (x0 + 2, y0 + 2, x1 - 2, y1 - 2)
        self.obst = [(cx - 7, cy - 5), (cx + 7, cy - 5), (cx, cy + 7)]
        city.board('play', self.title, self.sub, cx, y0 - 1.0, 0)

    def build_moving(self):
        from .citylife import person
        self.jellies = []
        cols = [(1.0, 0.45, 0.55), (0.45, 0.7, 1.0), (1.0, 0.85, 0.35), (0.6, 0.9, 0.5), (0.85, 0.55, 1.0)]
        for i in range(8):
            f = folk.figure(self.c.node, 'jelly', folk.JELLY[i % 5], i, None, f'jt-jelly{i}')
            if f is not None:
                n = f.node
            else:
                b, gl = Builder(), Builder()
                person('jelly', cols[i % 5], (1, 1, 1), np.random.default_rng(40 + i), b, gl)
                n = self.c.life._node(f'jt-jelly{i}', b, gl)
            n.hide()
            self.jellies.append(dict(node=n, fig=f, x=0.0, y=0.0, vx=0.0, vy=0.0, tagged=False, ph=random.uniform(0, 6)))

    def start(self):
        super().start()
        x0, y0, x1, y1 = self.box
        for j in self.jellies:
            j['x'], j['y'] = random.uniform(x0, x1), random.uniform((y0 + y1) / 2, y1)
            j['tagged'] = False; j['node'].show(); j['node'].setScale(1)
        self.tags = 0
        self.g.ui.toast('Jelly Tag: run into the jellies to tag them. They are quick, so corner them against the fence.', 4.5)

    def stop(self, quiet=False):
        super().stop(quiet)
        for j in self.jellies:
            j['node'].hide()

    def update(self, dt, p):
        if not self.active:
            return
        self.clock += dt
        x0, y0, x1, y1 = self.box
        sp = 5.2 + self.clock * 0.03
        for j in self.jellies:
            if j['tagged']:
                continue
            dx, dy = j['x'] - p.x, j['y'] - p.y
            d = math.hypot(dx, dy)
            if d < 9:
                j['vx'] += dx / max(d, 0.1) * dt * 14; j['vy'] += dy / max(d, 0.1) * dt * 14
            else:
                j['vx'] += random.uniform(-1, 1) * dt * 6; j['vy'] += random.uniform(-1, 1) * dt * 6
            # walls push back a little, so jellies slide along the fence and can be cornered
            for (ox, oy) in self.obst:
                od = math.hypot(j['x'] - ox, j['y'] - oy)
                if od < 2.5:
                    j['vx'] += (j['x'] - ox) / max(od, 0.1) * dt * 20; j['vy'] += (j['y'] - oy) / max(od, 0.1) * dt * 20
            v = math.hypot(j['vx'], j['vy'])
            if v > sp:
                j['vx'] *= sp / v; j['vy'] *= sp / v
            j['vx'] *= (1 - dt * 0.5); j['vy'] *= (1 - dt * 0.5)
            nx, ny = j['x'] + j['vx'] * dt, j['y'] + j['vy'] * dt
            if not (x0 < nx < x1):
                j['vx'] *= -0.3; nx = min(x1, max(x0, nx))
            if not (y0 < ny < y1):
                j['vy'] *= -0.3; ny = min(y1, max(y0, ny))
            j['x'], j['y'] = nx, ny
            n = j['node']
            ph = self.clock * 7 + j['ph']
            n.setPos(nx, ny, abs(math.sin(ph)) * 0.8)
            n.setH(math.degrees(math.atan2(j['vx'], -j['vy'])))
            sq = 1 - 0.18 * (1 - abs(math.sin(ph)))
            n.setScale(1 / sq ** 0.5, 1 / sq ** 0.5, sq)
            if math.hypot(p.x - nx, p.y - ny) < 1.4:
                j['tagged'] = True; self.tags += 1
                n.hide()
                self.g.sfx('tag', 0.55)
                self.g.particles.burst(self.c.node, Point3(nx, ny, 1.0), (1.0, 0.85, 0.95), 36, 4, 0.7, 0.16, -3)
                if self.tags == 4:
                    self.c.life.suggest('Coach Hop, of the rooftop team', 'Quick feet! You would be great at:')
        left = self.TIME - self.clock
        self.h.show_hud(f'Jelly Tag  ·  {self.tags} of {len(self.jellies)} tagged  ·  {mmss(left)}', 'Run into a jelly to tag it. Corner them against the fence.')
        if self.tags == len(self.jellies):
            better, b = self.h.best('play-platformer', round(self.clock, 1))
            self.done(True, f'All eight jellies tagged in {mmss(self.clock)}!', f"Best {mmss(b)}{'  ·  new best' if better else ''}",
                      'Players who tag every jelly in Bounce Town love these jump-and-run games.')
        elif left <= 0:
            for j in self.jellies:
                j['node'].hide()
            self.done(False, f'Time! You tagged {self.tags} of {len(self.jellies)} jellies.', 'Press E at the sign to play again.',
                      'Warm up your jumping legs with these platform games.')


GENRE_GAME = {'horror': CandleNight, 'pvp': Archery, 'open': PhotoSafari, 'cozy': TeaRound, 'puzzle': MemoryChimes, 'platformer': JellyTag}
