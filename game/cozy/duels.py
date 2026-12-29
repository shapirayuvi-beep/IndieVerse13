"""Ironhold's three sports: a duel with blunt swords in the Champions' Ring, the tilt with lances on horseback, and pumpkins from the siege yard's catapult.
Nobody is hurt: whoever runs out of hearts bows. And whoever you met shows you a game they love, or that suits how you played."""
import math
import random

from direct.gui.DirectGui import DirectFrame
from panda3d.core import Point3, Quat, Vec3

from . import assets3d, finds, folk
from .cities import CityGame

clamp = lambda v, a, b: max(a, min(b, v))


def near(a, b): return (b - a + 180) % 360 - 180


class Sport(CityGame):
    """what the games of the open city have in common that take the mouse button for themselves (and R to stop)"""
    captures_use = True

    def __init__(self, hall, city, title):
        super().__init__(hall, city, title); self.root = city.node; self.eye = self.root.attachNewNode('my-hands'); self.eye.hide(); self.t = 0.0; self.told = False

    def model(self, name, parent=None, pos=(0, 0, 0), dg=0.0, s=1.0):
        n = (parent or self.root).attachNewNode(name); n.setPos(*pos); n.setH(dg); n.setScale(s); assets3d.place(n, name, (0, 0, 0)); return n

    def start(self):
        super().start(); self.g.chat.close(); self.t = 0.0; self.eye.show(); self.last = None

    def stop(self, quiet=False):
        super().stop(quiet); self.eye.hide(); self.h.show_hud(''); self.g.camera.setPosHpr(0, 0, 0, 0, 0, 0); self.g.camLens.setFov(78)

    def quit(self): self.stop(); self.g.ui.toast('You step out of the game. Come back whenever you like.', 2.2)

    def press(self): self.click()

    def loose(self): pass

    def move(self, dt, ix, iy): return False

    def hints(self): return 'Mouse look   R stop'

    def put(self, x, y, feet, h=None):
        """you, at this place of the city"""
        g = self.g; g.body.setPos(self.h.root, x, y, feet + 1.7); g.vel = Vec3(0); g.vz = 0.0
        if h is not None:
            g.body.setH(self.h.root, h)

    def gone(self):
        """True if you went away by the map meanwhile"""
        p = self.h.player(); q = self.last; self.last = Point3(p); return q is not None and math.hypot(p.x - q.x, p.y - q.y) > 9.0

    def hands(self): self.eye.setMat(self.g.camera.getMat(self.root))

    def prize(self, won, who, line, wants, genre, key, pts, why):
        """the end: points, and a game from whoever stands before you"""
        self.stop(); self.g.sfx('win' if won else 'fail', 0.5)
        if won:
            self.h.reward(key, pts, why)
        gid = finds.match(self.g.save, wants, genre=genre); m = finds.GAME[gid]
        finds.offer(self.g, gid, who, f"{line} {m['title']}: {m['blurb']} {finds.why(gid, wants)}", end=('Once more!', self.start))


class Pips:
    """a row of small hearts at the top: yours on the left, theirs on the right"""

    def __init__(self, g, n, x, col):
        self.f = [DirectFrame(parent=g.aspect2d, frameColor=(0.05, 0.03, 0.03, 0.75), frameSize=(-0.024, 0.024, -0.024, 0.024), pos=(x + 0.062 * i, 0, 0.63)) for i in range(n)]; self.q = [DirectFrame(parent=f, frameColor=col, frameSize=(-0.017, 0.017, -0.017, 0.017)) for f in self.f]
        [f.setR(45) for f in self.f]

    def show(self, n): [q.show() if i < n else q.hide() for i, q in enumerate(self.q)]

    def away(self): [f.destroy() for f in self.f]; self.f = []


# name, figure, hearts, seconds it shows where the blow comes from, how often it blocks, pause between blows, games they love, first words, words when beaten, words when they win
CHAMPIONS = (
    ('Squire Fennel', ('squire', 'sfox'), 4, 0.95, 0.35, 1.9, ('fast', 'short'), 'My first real duel! Be nice. No, do not be nice!', 'Well struck! I play this one to get quicker.', 'I won? I won! You need something to train your fingers.'),
    ('Dame Ottilie', ('knight', 'beaked'), 5, 0.72, 0.5, 1.5, ('clever', 'friends'), 'I have read your stance already. Shall we?', 'You think with your feet. Then you will like this one.', 'You looked at my sword. Look at my shoulder. And at this.'),
    ('Sir Aldous', ('knight', 'winged'), 6, 0.54, 0.6, 1.15, ('fast', 'friends', 'long'), 'Champion of this ring for eleven summers. Raise your shield, friend.', 'Eleven summers, and now you! Take the best duelling game I know.', 'A fine fight. Come back when you have played this one through.'),
)


class Duel(Sport):
    """click to strike, hold the right button (or Shift) to raise the shield. They show which side the blow comes from; a blow you catch leaves them open"""
    MID = (-9.6, 2.0)                       # the middle of the fight, seen from the middle of the ring

    def __init__(self, hall, city):
        super().__init__(hall, city, 'The Duel'); X, Y = city.plaza; self.X, self.Y = X, Y; self.sword = self.model('ip_sword', self.eye); self.shield = self.model('ip_shield', self.eye, s=0.72); self.pips = None; self.foes = []
        for q in CHAMPIONS:
            f = folk.figure(self.root, q[1][0], folk.dyes(q[1][0], None, None, q[0]), folk.seed_of(q[0]), q[1][1], 'foe-' + q[0].replace(' ', '')); f.hold('sword'); f.hold('shield'); f.node.setScale(1.12); f.node.setPos(X - 4.5 + 4.4 * len(self.foes), Y - 14.6, city.gz(X, Y - 14.6) + 0.12); f.play('guard'); self.foes.append(f)
        self.homes = [Point3(f.node.getPos()) for f in self.foes]; city.items += [(Point3(p.x, p.y, 1.5), f'Duel with {q[0]}', ('mg', 'city', 'duel', 'start', i), 2.3) for i, (p, q) in enumerate(zip(self.homes, CHAMPIONS))]; self.i = 0

    def action(self, args):
        if len(args) > 1:
            self.i = args[1]
        self.start()

    def start(self):
        super().start(); g = self.g; q = self.q = CHAMPIONS[self.i]; f = self.f = self.foes[self.i]; self.mine, self.theirs = 5, q[2]; self.x, self.y = self.X + self.MID[0], self.Y + self.MID[1] + 1.4; self.face = 180.0; self.state, self.left = 'greet', 2.6; self.side = 'o'; self.swing = 1.0; self.dir = 1; self.up = 0.0; self.jolt = 0.0; self.open = 0.0; self.hit = False
        self.put(self.x, self.y - 4.0, self.floor(), 0.0); g.pitch = -4; g.head.setP(-4); f.play('salute', start=0); self.pips = (Pips(g, 5, -1.03, (0.90, 0.30, 0.26, 1)), Pips(g, q[2], 0.78, (0.95, 0.74, 0.34, 1))); g.chat.say(q[0], q[7], secs=3.4); g.sfx('clang', 0.3, 1.2); g.sfx('cheer', 0.25)

    def floor(self): return self.c.gz(self.X, self.Y) + 0.12

    def stop(self, quiet=False):
        was = self.active; super().stop(quiet)
        if self.pips:
            [p.away() for p in self.pips]; self.pips = None
        if was:
            self.f.node.setPos(self.homes[self.i]); self.f.node.setH(0); self.f.play('guard')

    def hints(self): return 'WASD step   Click strike   Right button hold the shield up\nWatch which side the blow comes from   R stop'

    def guard(self): k = self.g.keys.get; return bool(k('mouse3') or k('shift')) and self.swing >= 1.0

    def click(self):
        if self.active and self.swing >= 1.0 and self.state != 'greet' and not self.guard():
            self.swing = 0.0; self.dir = -self.dir; self.hit = False; self.g.sfx('whoosh', 0.35, random.uniform(1.0, 1.25))

    def move(self, dt, ix, iy):
        """short steps in the sand, always inside the ring and never through each other"""
        g = self.g; h = math.radians(g.body.getH(self.h.root)); v = 3.4 * (0.5 if self.guard() else 1.0); p = self.h.player(); x = p.x + (-math.sin(h) * iy + math.cos(h) * ix) * v * dt; y = p.y + (math.cos(h) * iy + math.sin(h) * ix) * v * dt; dx, dy = x - self.x, y - self.y; d = max(0.01, math.hypot(dx, dy))
        if d < 1.55:
            x, y = self.x + dx / d * 1.55, self.y + dy / d * 1.55
        mx, my = self.X + self.MID[0], self.Y + self.MID[1]; dx, dy = x - mx, y - my; d = math.hypot(dx, dy)
        if d > 5.6:
            x, y = mx + dx / d * 5.6, my + dy / d * 5.6
        self.last = None; self.put(x, y, self.floor()); return True

    def _strike(self):
        """my blade arrives"""
        p = self.h.player(); dx, dy = self.x - p.x, self.y - p.y; d = math.hypot(dx, dy); h = self.g.body.getH(self.h.root); aim = abs(near(h, math.degrees(math.atan2(-dx, dy)))); g = self.g
        if d > 2.9 or aim > 34:
            return
        at = Point3(p.x + dx * 0.72, p.y + dy * 0.72, p.z + 1.25)
        if self.open <= 0 and self.state in ('wait', 'step') and random.random() < self.q[4]:
            self.f.play('block', fade=.08); self.state, self.left = 'block', 0.45; g.sfx('clang', 0.45, random.uniform(0.9, 1.1)); g.particles.burst(self.h.root, at, (1.0, 0.85, 0.5), 14, 3, 0.35, 0.06, -4); self.jolt = 0.6; return
        self.theirs -= 2 if self.open > 0 else 1; g.sfx('thunk', 0.6, 0.85); g.particles.burst(self.h.root, at, (0.95, 0.85, 0.62), 22, 3.2, 0.5, 0.10, -3)
        if self.open > 0:
            g.ui.toast('Right into the opening! That counts twice.', 1.4)
        self.open = 0.0; self.f.play('reel', fade=.08); self.state, self.left = 'reel', 0.75

    def _blow(self):
        """their blade arrives"""
        p = self.h.player(); d = math.hypot(self.x - p.x, self.y - p.y); g = self.g; h = g.body.getH(self.h.root); aim = abs(near(h, math.degrees(math.atan2(-(self.x - p.x), self.y - p.y))))
        if d > 3.0:
            self.state, self.left = 'wait', 0.5; return                                       # you stepped back in time
        if self.guard() and self.up > 0.6 and aim < 50:
            g.sfx('clang', 0.7, random.uniform(0.92, 1.05)); self.jolt = 1.0; self.open = 1.5; self.f.play('reel', fade=.12); self.state, self.left = 'open', 1.5; f = g.camera.getPos(self.h.root) + self.h.root.getRelativeVector(g.camera, Vec3(0, 0.8, -0.1)); g.particles.burst(self.h.root, Point3(f), (1.0, 0.85, 0.5), 18, 2.5, 0.4, 0.05, -4)
            if not self.told:
                self.told = True; g.ui.toast('Caught! Now they are open: strike!', 2.0)
            return
        self.mine -= 1; g.sfx('thunk', 0.7, 0.7); self.jolt = 1.6; self.state, self.left = 'wait', self.q[5] * 0.8

    def update(self, dt, p):
        if not self.active:
            return
        g = self.g; self.clock += dt; self.t += dt; self.left -= dt; f = self.f; q = self.q; dx, dy = p.x - self.x, p.y - self.y; d = max(0.01, math.hypot(dx, dy)); self.face += clamp(near(self.face, math.degrees(math.atan2(dx, -dy))), -200 * dt, 200 * dt); self.open = max(0.0, self.open - dt); self.jolt = max(0.0, self.jolt - dt * 3.5)
        if self.state in ('wait', 'step'):
            want = clamp(d - 2.3, -1, 1) * 2.2; self.x += dx / d * want * dt; self.y += dy / d * want * dt; side = math.sin(self.t * 0.7) * 0.6; self.x += -dy / d * side * dt; self.y += dx / d * side * dt
            if self.left <= 0 and d < 3.2:
                self.side = random.choice('rlo'); self.state, self.left = 'wind', q[3] * random.uniform(0.85, 1.2); f.play('wind_' + self.side, fade=.16); g.sfx('creak', 0.12, 1.3)
        elif self.left <= 0:
            if self.state == 'wind':
                f.play('hit_' + self.side, fade=.10); self.state, self.left = 'hit', 0.12; g.sfx('whoosh', 0.45, 0.8); self.x += dx / d * 0.25; self.y += dy / d * 0.25
            elif self.state == 'hit':
                self.state, self.left = 'back', 0.35; self._blow()
            else:
                self.state, self.left = 'wait', q[5] * random.uniform(0.6, 1.2); f.play('guard', fade=.2)
        f.node.setPos(self.x, self.y, self.floor()); f.node.setH(self.face)
        # my own arms
        was = self.swing; self.swing = min(1.0, self.swing + dt / 0.42)
        if was < 0.42 <= self.swing and not self.hit:
            self.hit = True; self._strike()
        up = 1.0 if self.guard() else 0.0; self.up += (up - self.up) * min(1.0, dt * 14); u = self.swing; s = self.dir; e = lambda a, b: clamp((u - a) / (b - a), 0, 1) ** 2 * (3 - 2 * clamp((u - a) / (b - a), 0, 1)); wind, cut, back = e(0, .28), e(.28, .55), e(.62, 1.0); k = (wind - cut) if u < 0.62 else -(1 - back); jolt = self.jolt * math.sin(self.t * 60) * 0.012; bob = 0.006 * math.sin(self.t * 2.2)
        cross = k if u < 1.0 else 0.0; self.sword.setPos(0.27 + 0.20 * s * cross - 0.05 * abs(cross), 0.62 + 0.22 * cut * (1 - back), -0.30 + 0.10 * wind * (1 - cut) - 0.06 * self.up + bob + jolt); self.sword.setHpr(0, -24 + 38 * wind * (1 - cut) - 58 * cut * (1 - back), -10 + 62 * s * cross)
        self.shield.setPos(-0.44 + 0.18 * self.up + jolt, 0.72 - 0.04 * self.jolt, -0.42 + 0.14 * self.up - bob); self.shield.setHpr(16 * (1 - self.up), -8 * (1 - self.up), 0); g.camera.setPos(0, 0, jolt * 1.5); g.camera.setR(self.jolt * 1.2 * math.sin(self.t * 25)); self.hands()
        self.pips[0].show(self.mine); self.pips[1].show(self.theirs); tip = {'r': 'The blow comes from your left!', 'l': 'The blow comes from your right!', 'o': 'The blow comes from above!'}[self.side] if self.state == 'wind' else 'They are open. Strike!' if self.open > 0 else 'Hold the right button to raise your shield. Click to strike.'
        self.h.show_hud(f'You and {q[0]}', tip)
        if self.theirs <= 0 or self.mine <= 0:
            won = self.theirs <= 0; w = g.save.d.setdefault('duels', [])
            if won and q[0] not in w:
                w.append(q[0]); g.save.write()
            g.sfx('cheer', 0.5); n = len(g.save.d['duels'])
            self.prize(won, q[0], q[8] if won else q[9], q[6], 'pvp', 'duel-' + q[1][1], 40, f'Won a duel with {q[0]}'); self.f.play('salute' if won else 'wave')
            if won and n == 3:
                self.h.reward('duel-all', 100, "Champion of the Champions' Ring")


# name, figure, how well they aim, games they love, words at the end when you win / lose
RIDERS = (('Lady Marrin', ('squire', 'sotter'), (0, 1, 1, 2), ('fast', 'funny'), 'I am covered in splinters and I regret nothing! You ride like someone in this game.', 'Up you get! Nobody falls for long. This one is as quick as a tilt.'),
          ('The Quiet Knight', ('knight', 'great'), (1, 1, 2, 3), ('friends', 'long'), '... Well ridden. My sister and I play this one in winter.', '... A good seat. Practise with this.'))


class Joust(Sport):
    """three rides along the tilt: W to spur the horse, the mouse aims the lance, and what counts is where its tip points when you meet"""
    LEN, OFF = 31.0, 1.45

    def __init__(self, hall, city):
        super().__init__(hall, city, 'The Tilt'); X, Y = city.plaza; self.X, self.Y = X, Y + 32.0; self.lance = self.model('ip_lance', self.eye); z = city.gz(X, self.Y); self.z = z
        self.mine = folk.figure(self.root, 'horse', None, 3, 'saddled', 'my-jouster'); self.reins = self.model('rg_reins', self.mine.node); self.foe = folk.figure(self.root, 'horse', None, 8, 'saddled', 'their-jouster'); self.riders = []
        for q in RIDERS:
            f = folk.figure(self.foe.node, q[1][0], folk.dyes(q[1][0], None, None, q[0]), folk.seed_of(q[0]), q[1][1], 'rider-' + q[0].replace(' ', '')); f.hold('shield'); f.node.setPos(0, 0.12, 0.86); f.play('ride'); f.node.hide(); self.riders.append(f)
        self.riders[0].node.show(); self.their = self.model('ip_lance', self.foe.node, (-0.34, -0.2, 1.58)); self.their.setHpr(180 + 12, 2, 0)
        for i in range(17):
            self.model('iro_fence', None, (X - 24 + 3.0 * i, self.Y, z), 0); city.rect(X - 25.5 + 3.0 * i, self.Y - 0.12, X - 22.5 + 3.0 * i, self.Y + 0.12)
        self.spot = (X - self.LEN + 1.0, self.Y - 3.2); self.i = 0; self._park(); city.items += [(Point3(self.spot[0], self.spot[1], z + 1.4), 'Ride in the tilt', ('mg', 'city', 'joust', 'start'), 2.6)]

    def _park(self):
        z = self.z; self.mine.node.setPos(self.spot[0], self.spot[1], z); self.mine.node.setHpr(110, 0, 0); self.foe.node.setPos(self.X + self.LEN - 1, self.Y + self.OFF, z); self.foe.node.setHpr(-90, 0, 0); self.mine.play('idle'); self.foe.play('idle'); self.reins.hide()

    def start(self):
        super().start(); self.i = len(self.g.save.d.setdefault('tilts', [])) % 2; [f.node.show() if k == self.i else f.node.hide() for k, f in enumerate(self.riders)]; self.q = RIDERS[self.i]; self.run, self.score = 0, [0, 0]; self.reins.show(); self.g.chat.say(self.q[0], 'Three rides. Aim for the shield, and keep your heels down.', secs=3.6); self._line_up()

    def stop(self, quiet=False):
        was = self.active; super().stop(quiet)
        if was:
            self._park(); self._aside(False); p = self.h.player(); self.put(p.x, self.Y - 4.6, self.z); self.h.cross.hide() if self.h.cross is not None else None

    def hints(self): return 'W spur your horse   Mouse aim the lance at the shield\nR stop'

    def _aside(self, on=True):
        """whoever strolls along the tilt steps back while the horses run"""
        L = self.c.life; F = [w['node'] for w in L.strollers + getattr(L, 'idlers', []) + L.talkers if isinstance(w, dict) and 'node' in w]
        for n in F:
            d = n.getY() - self.Y
            if on and abs(d) < 4.4 and abs(n.getX() - self.X) < self.LEN + 4:
                self.moved.setdefault(n, n.getY()); n.setY(self.Y + (4.4 if d > 0 else -4.4))
        if not on:
            [n.setY(y) for n, y in self.moved.items()]; self.moved = {}

    moved = {}

    def _line_up(self):
        self.run += 1; self.x, self.v = -self.LEN, 0.0; self.fx, self.fv = self.LEN, 0.0; self.wait = 2.6; self.met = False; self.near = 9.0; self.phase = 0.0; self.crash = 0.0; self.g.sfx('whinny', 0.3); self.put(self.X + self.x, self.Y - self.OFF, self.z + 0.8, -90.0); self.g.pitch = -3; self.g.head.setP(-3); self.sway = random.uniform(0, 6); self.lance.show(); self.their.show(); self.riders[self.i].play('ride')

    def click(self): pass

    def move(self, dt, ix, iy):
        self.wait -= dt; go = self.wait <= 0
        if go and self.x < self.LEN - 1:
            top = 12.5 if iy > 0 else 8.5; brake = self.x > self.LEN - 13; self.v += clamp((3.0 if brake else top) - self.v, -13 * dt, 6 * dt); self.x += self.v * dt
        else:
            self.v = 0.0
        if go and self.fx > -self.LEN + 1:
            self.fv += clamp((3.0 if self.fx < -self.LEN + 13 else 11.0) - self.fv, -13 * dt, 6 * dt); self.fx -= self.fv * dt
        else:
            self.fv = 0.0
        cam = self.g.camera; was = self.phase; self.phase += self.v / 5.7 * dt; k = min(1.0, self.v / 9); cam.setPos(0, 0, 0.05 * k * math.sin(self.phase * math.tau) + 0.02 * self.crash * math.sin(self.t * 50)); cam.setR(-5 * self.crash * math.sin(self.t * 18)); self.g.camLens.setFov(78 + 5 * k)
        for b in (0.0, 0.22, 0.5):
            if self.v > 0.8 and math.floor(self.phase - b) > math.floor(was - b):
                self.g.sfx('hoof%d' % random.randrange(3), 0.18 + 0.25 * k, random.uniform(0.9, 1.1)); self.g.particles.spark(self.h.root, Point3(self.X + self.x - 0.8, self.Y - self.OFF, self.z + 0.15), Vec3(random.gauss(0, .5), random.gauss(0, .5), 0.6), (0.55, 0.47, 0.34), 0.7, 0.35, 0, 1.5, 0.6, 0.35)
        h = self.g.body.getH(self.h.root); self.put(self.X + self.x, self.Y - self.OFF, self.z + 0.8, -90 + clamp(near(-90, h), -70, 70)); return True

    def _meet(self):
        """the lances arrive: where does mine point?"""
        g = self.g; r = self.h.root; o = g.camera.getPos(r); d = r.getRelativeVector(g.camera, Vec3(0, 1, 0)); aim = self._target(); off = self.near; fast = self.v > 9.5; pts = (3 if fast else 2) if off < 0.38 else 1 if off < 0.85 else 0; them = random.choice(self.q[2]); self.score[0] += pts; self.score[1] += them; self.met = True
        if pts:
            g.sfx('crack', 0.8); g.sfx('clang', 0.4, 0.8); self.riders[self.i].play('reel', fade=.08); g.particles.burst(r, aim, (0.90, 0.80, 0.58), 60, 7, 0.9, 0.13, -6); self.lance.hide(); g.sfx('cheer', 0.5)
        if them:
            self.crash = 1.0; self.their.hide(); g.sfx('crack', 0.5, 0.85)
        g.ui.toast(('Right on the shield! Your lance bursts into splinters.' if pts > 1 else 'A touch! It counts.' if pts else 'Past them. Aim for the shield.') + (f'  +{pts}' if pts else ''), 2.2)

    def _target(self): return Point3(self.X + self.fx - 0.45, self.Y + self.OFF - 0.18, self.z + 1.72)

    def update(self, dt, p):
        if not self.active:
            return
        self._aside(); g = self.g; self.clock += dt; self.t += dt; self.crash = max(0.0, self.crash - dt * 1.4); a = self.t + self.sway; k = min(1.0, self.v / 10)
        for f, x, y, h, v in ((self.mine, self.x, -self.OFF, 90, self.v), (self.foe, self.fx, self.OFF, -90, self.fv)):
            f.node.setPos(self.X + x, self.Y + y, self.z); f.node.setHpr(h, 0, 0); f.walk(v, 'run' if v > 4.5 else 'walk') if v > 0.4 else f.play('idle')
        self.lance.setPos(0.30, 0.10, -0.40 + 0.02 * math.sin(self.phase * math.tau)); self.lance.setHpr(5.2 + 1.0 * k * math.sin(a * 2.1), 6.6 + 1.3 * k * math.sin(a * 3.3), 0); self.hands(); self.h.cross.show() if self.h.cross is not None else None
        if not self.met and self.fx - self.x < 8.5:                    # the last few steps count, and the best of them
            r = self.h.root; to = self._target() - g.camera.getPos(r); d = r.getRelativeVector(g.camera, Vec3(0, 1, 0)); d.normalize(); self.near = min(self.near, (to - d * to.dot(d)).length())
        if not self.met and self.fx - self.x < 4.4:
            self._meet()
        n = max(1, math.ceil(self.wait)); self.h.show_hud(f'Ride {self.run} of 3  ·  you {self.score[0]}, {self.q[0]} {self.score[1]}', f'Ready... {n}' if self.wait > 0 else 'Hold W to spur your horse, and point the lance at the shield' if not self.met else 'Easy now, easy')
        if self.met and self.x > self.LEN - 6:
            if self.run < 3:
                self._line_up()
            else:
                won = self.score[0] > self.score[1]; q = self.q; w = g.save.d['tilts']
                if won:
                    w.append(q[0]); g.save.write()
                self.prize(won, q[0], q[4] if won else q[5], q[3], 'pvp', 'tilt', 60, 'Won the tilt of Ironhold')


class Siege(Sport):
    """six pumpkins, one wall of crates with straw knights on it: hold to wind the arm down, let go to throw"""
    AT = (13.2, -10.5)
    G = 12.0

    def __init__(self, hall, city):
        super().__init__(hall, city, 'The Siege Yard'); X, Y = city.plaza; x, y = X + self.AT[0], Y + self.AT[1]; self.x, self.y, self.z = x, y, city.gz(x, y) + 0.12; self.cata = self.model('ip_cata', None, (x, y, self.z)); self.arm = self.model('ip_arm', self.cata, (0, 0, 0.72)); self.ammo = self.model('ip_pumpkin', self.arm, (0, -1.62, 0.06)); self.shot = None; self.wind = 0.0; self.held = False; self.yaw = 0.0
        city.circles.append((x, y, 1.35)); city.items.append((Point3(x, y - 1.6, self.z + 1.1), 'Throw pumpkins with the catapult', ('mg', 'city', 'siege', 'start'), 2.4)); self.pile = [self.model('ip_pumpkin', None, (x + 1.5 + 0.42 * (i % 3), y - 0.6 + 0.40 * (i // 3), self.z), 50 * i, 0.9 + 0.05 * (i % 3)) for i in range(6)]
        self.bits = []; wx, wy = X + 12.6, Y + 9.5
        for lay, n in enumerate((6, 5, 4)):
            for i in range(n):
                self.bits.append(self._bit('prop_crate' if (i + lay) % 3 else 'prop_barrel', wx + (i - (n - 1) / 2) * 1.12, wy, self.z + lay * 0.92, 0.46, 0.92))
        for i in range(3):
            self.bits.append(self._bit('iro_dummy', wx + (i - 1) * 1.12, wy, self.z + 3 * 0.92, 0.36, 1.5, True))
        self.set_up()

    def _bit(self, name, x, y, z, r, h, knight=False):
        n = self.model(name, None, (x, y, z)); a, b = n.getTightBounds(); k = h / max(0.1, (b - a).z); n.setScale(k); a, b = n.getTightBounds(); return dict(n=n, at=(x + (x - (a.x + b.x) / 2), y + (y - (a.y + b.y) / 2), z + z - a.z), c=(x, y, z + h / 2), r=r, h=h, knight=knight, name=name)

    def set_up(self):
        for b in self.bits:
            b.update(p=Vec3(*b['c']), v=Vec3(0), w=Vec3(0), state='stands', t=0.0); b['n'].setPos(*b['at']); b['n'].setHpr(0, 0, 0); b['n'].show()

    def start(self):
        super().start(); self.left, self.down, self.combo = 6, 0, 0; self.set_up(); [n.show() for n in self.pile]; self.ammo.show(); self.wind = 0.0; self.held = False; self.over = None; self.shot and self.shot['n'].removeNode(); self.shot = None; self.put(self.x, self.y - 3.0, self.z, 0.0); self.g.pitch = 2; self.g.head.setP(2); self.g.chat.say('Master Trebb', 'Six pumpkins and one wall. The straw gentlemen on top are paid for this. Hold, aim, let go!', secs=5.0)

    def stop(self, quiet=False): super().stop(quiet); self.held = False

    def hints(self): return 'Mouse aim   Click hold to wind the arm, let go to throw\nR stop'

    def press(self):
        if self.active and self.shot is None and self.left > 0 and self.over is None:
            self.held = True; self.g.sfx('creak', 0.4, 0.8)

    def click(self): self.press() if not self.held else self.loose()

    def loose(self):
        if self.held and self.wind > 0.12:
            a = math.radians(self.yaw); v = 9.0 + 11.0 * self.wind; el = math.radians(42); self.left -= 1; self.ammo.hide(); [n.hide() for n in self.pile[max(0, self.left - 1):]]; n = self.model('ip_pumpkin', None); self.shot = dict(n=n, p=Vec3(self.x - math.sin(a) * 0.6, self.y + math.cos(a) * 0.6, self.z + 2.5), v=Vec3(-math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el)) * v, t=0.0, hits=0); self.g.sfx('boom', 0.45, 1.4); self.g.sfx('whoosh', 0.5, 0.7); self.kick = 1.0
        self.held = False

    kick = 0.0

    def move(self, dt, ix, iy):
        h = near(0, self.g.body.getH(self.h.root)); h = clamp(h, -38, 38); a = math.radians(h); self.yaw = h; u, w = -1.75, -2.5; self.put(self.x + math.cos(a) * u - math.sin(a) * w, self.y + math.sin(a) * u + math.cos(a) * w, self.z + 0.55, h); return True

    def _knock(self, b, v):
        if b['state'] == 'stands':
            b['state'] = 'flies'; b['v'] = Vec3(v); b['w'] = Vec3(random.uniform(-220, 220), random.uniform(-220, 220), random.uniform(-160, 160)); self.down += 1; self.shot and self.shot.__setitem__('hits', self.shot['hits'] + 1)

    def _fall(self):
        """whatever has nothing under it any more comes down as well"""
        S = [b for b in self.bits if b['state'] == 'stands']
        for b in S:
            z = b['c'][2] - b['h'] / 2
            if z > self.z + 0.3 and sum(abs(b['c'][0] - o['c'][0]) < 0.95 and abs(o['c'][2] + o['h'] / 2 - z) < 0.2 for o in S) < (1 if b['knight'] else 2):
                self._knock(b, Vec3(random.uniform(-1, 1), random.uniform(0, 1.6), 0.4))

    def update(self, dt, p):
        if not self.active:
            return
        g = self.g; self.t += dt; self.clock += dt; self.wind = min(1.0, self.wind + dt / 1.25) if self.held else self.wind if self.kick > 0 else max(0.0, self.wind - dt * 4); self.kick = max(0.0, self.kick - dt * 2.2); self.cata.setH(self.yaw)
        self.arm.setP(-62 + 74 * self.wind if self.kick <= 0 else -78 + 16 * (1 - self.kick) + 8 * self.kick * math.sin(self.t * 40))
        if self.shot is None and self.left > 0 and self.kick <= 0 and self.ammo.isHidden():
            self.ammo.show()
        s = self.shot
        if s is not None:
            s['t'] += dt
            for _ in range(3):
                q = dt / 3; s['v'].z -= self.G * q; s['p'] += s['v'] * q
                for b in self.bits:
                    if b['state'] == 'stands' and abs(s['p'].x - b['c'][0]) < b['r'] + 0.24 and abs(s['p'].y - b['c'][1]) < b['r'] + 0.24 and abs(s['p'].z - b['c'][2]) < b['h'] / 2 + 0.24:
                        self._knock(b, s['v'] * 0.55 + Vec3(random.uniform(-1.5, 1.5), 0, random.uniform(1.5, 3.5))); s['v'] *= 0.72; g.sfx('crack', 0.5, random.uniform(0.9, 1.2)); g.sfx('thunk', 0.6); g.particles.burst(self.h.root, Point3(s['p']), (1.0, 0.6, 0.22), 26, 4, 0.7, 0.13, -6)
            s['n'].setPos(Point3(s['p'])); s['n'].setHpr(0, -300 * s['t'], 40 * s['t'])
            if s['p'].z < self.z + 0.1 or s['t'] > 6:
                g.sfx('splash', 0.35, 0.7); g.particles.burst(self.h.root, Point3(s['p'].x, s['p'].y, self.z + 0.2), (1.0, 0.55, 0.18), 50, 5, 0.9, 0.17, -7); s['n'].removeNode(); self.shot = None; n = s['hits']; g.ui.toast('Splat. A little to the side, or a little more pull.' if not n else f'{n} down with one pumpkin!', 2.0); g.sfx('cheer', 0.5) if n > 2 else None
                if self.left == 0 or self.down == len(self.bits):
                    self.over = 2.2
        self._fall()
        for b in self.bits:
            if b['state'] == 'flies':
                b['v'].z -= self.G * dt; b['p'] += b['v'] * dt; b['n'].setHpr(b['n'].getHpr() + b['w'] * dt); lo = self.z + 0.3
                if b['p'].z < lo:
                    b['p'].z = lo; b['v'] = Vec3(b['v'].x * 0.5, b['v'].y * 0.5, -b['v'].z * 0.3); b['w'] *= 0.4
                    if b['v'].length() < 0.6:
                        b['state'] = 'lies'
                c = Vec3(*b['at']) - Vec3(*b['c']); b['n'].setPos(Point3(b['p'] + b['n'].getQuat().xform(c)))
        self.eye.hide(); self.h.show_hud(f'{self.down} of {len(self.bits)} down  ·  {self.left} pumpkins left', f'Pull: {round(self.wind * 100)}%' if self.held else 'Hold the button to wind the arm down')
        if self.over is not None:
            self.over -= dt
            if self.over <= 0:
                k = self.down; better, best = self.h.best('siege', k, lower_is_better=False); won = k >= 10
                self.prize(won, 'Master Trebb', f"{k} of {len(self.bits)}! {'The wall is firewood. I am so proud.' if won else 'The straw gentlemen thank you for your mercy.'} You like to think before you throw, so:" if k else 'You missed a wall. A whole wall! I admire that. Here is a gentler target.', ('clever', 'funny'), None, 'siege', 50, 'Knocked down the wall of the siege yard')


def add(city):
    """into the finished Ironhold (new look only)"""
    h = city.h
    city.games['duel'], city.games['joust'], city.games['siege'] = Duel(h, city), Joust(h, city), Siege(h, city)
