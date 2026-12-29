"""Bounce Town's fair on the big square: a cannon that shoots you over the roofs through stars and bubbles with games in them, a booth where jellies
pop out of tubs and tell by their colour what you feel like playing, and a balloon that takes you up over the town while its pilot talks about games."""
import math
import random

from panda3d.core import Point3, Vec3

from . import assets3d, finds, folk
from .duels import Sport, clamp, near
from .ridetalk import RideTalk

G = 11.0


def air(hall, x, y, feet):
    """where you are while you fly, and the height of what is below: houses are as high as they are (for walkers they are endless)"""
    c = hall.city; x0, y0, x1, y1 = c.bounds; x, y = clamp(x, x0 + 1, x1 - 1), clamp(y, y0 + 1, y1 - 1); floor = hall.ground(x, y, feet + 0.4)
    for rx, ry, h, w, d in c.roofs:
        if abs(x - rx) < w / 2 + 0.3 and abs(y - ry) < d / 2 + 0.3:
            if feet > h - 1.2:
                floor = max(floor, h)
            else:
                m = min((w / 2 + 0.3 - abs(x - rx), 0), (d / 2 + 0.3 - abs(y - ry), 1)); x, y = (rx + math.copysign(w / 2 + 0.31, x - rx), y) if m[1] == 0 else (x, ry + math.copysign(d / 2 + 0.31, y - ry))
    if feet < 2.2:
        x, y = hall.collide(x, y, feet)
    return x, y, floor


class Cannon(Sport):
    """aim with the mouse, click to fly, steer in the air. Bubbles with a cover in them are games: the ones you fly through are yours to look at"""
    V, TIP = 27.0, 2.3

    def __init__(self, hall, city):
        super().__init__(hall, city, 'The Sky Cannon'); X, Y = city.plaza; self.x, self.y = X - 27, Y - 27; self.z = city.gz(self.x, self.y); self.base = self.model('bp_carriage', None, (self.x, self.y, self.z), -45); self.tube = self.model('bp_barrel', self.base, (0, 0.1, 1.35)); self.tube.setP(38)
        city.circles.append((self.x, self.y, 1.5)); city.items.append((Point3(self.x + 1.7, self.y - 1.0, self.z + 1.4), 'Climb into the Sky Cannon', ('mg', 'city', 'cannon', 'start'), 2.6)); self.pads = [(X + 27, Y - 27, 50), (X - 27, Y + 27, 50), (X + 27, Y + 27, 100)]
        for x, y, _ in self.pads:
            self.model('bp_cushion', None, (x, y, city.gz(x, y) + 0.02)); city.springs.append((x, y, 3.4, city.gz(x, y), 13.0))
        self.stars = [self.model('bp_star', None, (0, 0, 0)) for _ in range(9)]; [n.hide() for n in self.stars]; self.bubbles = []; self.state = 'off'

    def _bubble(self, gid, at):
        from panda3d.core import CardMaker
        n = self.root.attachNewNode('bubble'); n.setPos(*at); q = n.attachNewNode(CardMaker('cover').generate()); q.setScale(3.4, 1, 4.7); q.setPos(-1.7, 0, -2.35); q.setTexture(self.g.world.cover_tex(gid)); n.setLightOff(); n.setTwoSided(True); from . import look; look.unlit(n) if look.ACTIVE else None
        s = self.model('bp_star', n, (0, 0.05, 2.75), 0, 1.6); return dict(n=n, gid=gid, at=Vec3(*at), got=False)

    def _path(self, yaw, el, t):
        a, e = math.radians(yaw), math.radians(el); v = self.V; return Vec3(self.x - math.sin(a) * math.cos(e) * v * t, self.y + math.cos(a) * math.cos(e) * v * t, self.z + 1.9 + math.sin(e) * v * t - G * t * t / 2)

    def start(self):
        super().start(); g = self.g; [b['n'].removeNode() for b in self.bubbles]; self.bubbles = []; self.state = 'aim'; self.caught = []; self.stars_got = 0; self.pad = 0; self.yaw, self.el = -90.0, 45.0; self.rate = 1.0; games = finds.rank(g.save, ('fast', 'funny'))[:12]; random.shuffle(games)
        for i, (yaw, el, t) in enumerate(((-90, 47, 2.0), (0, 47, 2.0), (-32, 52, 2.4), (-58, 43, 1.7))):
            finds.offered(g.save, games[i]); self.bubbles.append(self._bubble(games[i], self._path(yaw, el, t))); self.bubbles[-1]['n'].setH(yaw)
        for n, (yaw, el, t) in zip(self.stars, ((-90, 47, 1.1), (-90, 47, 2.9), (-90, 47, 3.5), (0, 47, 1.1), (0, 47, 2.9), (0, 47, 3.5), (-32, 52, 1.4), (-32, 52, 3.2), (-58, 43, 2.6))):
            n.setPos(Point3(self._path(yaw, el, t))); n.setScale(2.4); n.show()
        g.body.setH(self.h.root, -45); g.pitch = 40; g.head.setP(40); g.ui.toast('Three cushions, four bubbles. Point the cannon and click to fly!', 3.5)

    def stop(self, quiet=False):
        was = self.active; super().stop(quiet); [n.hide() for n in self.stars]; [b['n'].hide() for b in self.bubbles]; self.state = 'off'
        if was:
            self.h.cross.hide() if self.h.cross is not None else None

    def quit(self):
        if self.state in ('aim', 'fuse'):
            self.put(self.x + 2.4, self.y - 2.0, self.z)
        super().quit()

    def hints(self): return 'Mouse aim   Click fire!   R stop' if self.state == 'aim' else 'WASD steer in the air   Mouse look'

    def click(self):
        if self.state == 'aim':
            self.state, self.fuse = 'fuse', 0.9; self.g.sfx('creak', 0.4, 1.3)

    def move(self, dt, ix, iy):
        g = self.g; root = self.h.root
        if self.state in ('aim', 'fuse'):
            if self.state == 'aim':
                self.yaw = clamp(near(0, g.body.getH(root)), -130, 40); self.el = clamp(g.pitch, 22, 66)
            self.base.setH(self.yaw); self.tube.setP(self.el); a, e = math.radians(self.yaw), math.radians(self.el); f = Vec3(-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)); o = Vec3(self.x, self.y, self.z + 1.35) + f * self.TIP + Vec3(0, 0, 0.55); self.p = o; self.put(o.x, o.y, o.z - 1.7, self.yaw); g.pitch = self.el; g.head.setP(self.el); shake = 0.02 if self.state == 'fuse' else 0.0; g.camera.setPos(random.uniform(-shake, shake), 0, random.uniform(-shake, shake)); return True
        if self.state != 'fly':
            return False
        h = math.radians(g.body.getH(root)); self.v += Vec3(-math.sin(h) * iy + math.cos(h) * ix, math.cos(h) * iy + math.sin(h) * ix, 0) * 9.0 * dt; self.v.z -= G * dt; old = Vec3(self.p); self.p += self.v * dt; p = self.p; hall = self.h; feet = p.z - 1.7; x, y, ground = air(hall, p.x, p.y, max(feet, min(feet + 1.0, old.z - 1.7)))
        if math.hypot(x - p.x, y - p.y) > 0.02 and feet < 34:                       # a wall is soft here
            n = Vec3(x - p.x, y - p.y, 0); n.normalize(); k = self.v.dot(n); self.v -= n * (1.7 * k if k < 0 else 0); p.x, p.y = x, y; g.sfx('boing', 0.4, 1.2)
        X, Y = self.c.plaza; d = math.hypot(p.x - X, p.y - Y)
        if d < 1.9 and feet < 30:
            n = Vec3(p.x - X, p.y - Y, 0) / max(d, .01); k = self.v.dot(n); self.v -= n * (1.8 * k if k < 0 else 0); g.sfx('boing', 0.5, 0.9)
        if feet <= ground and self.v.z < 0:
            p.z = ground + 1.7; self._land(ground)
        look = clamp(math.degrees(math.atan2(self.v.z, max(4.0, math.hypot(self.v.x, self.v.y)))), -48, 60); g.pitch += (look - g.pitch) * min(1.0, dt * 1.6); g.head.setP(g.pitch); g.body.setPos(root, Point3(p)); g.vel = Vec3(0); g.vz = 0.0; g.camera.setPos(0, 0, 0); g.camLens.setFov(78 + clamp(self.v.length() * 0.5, 0, 14)); return True

    def _land(self, ground):
        g = self.g; pad = next((q for q in self.pads if math.hypot(self.p.x - q[0], self.p.y - q[1]) < 4.6), None); down = -self.v.z; self.bounces += 1; g.particles.burst(self.h.root, Point3(self.p.x, self.p.y, ground + 0.3), (1.0, 0.85, 0.5), 30, 4, 0.7, 0.15, -4)
        if pad and not self.pad:
            self.pad = pad[2]; g.sfx('cheer', 0.5); g.ui.toast(f'On the cushion! +{pad[2]}', 2.0)
        if self.bounces >= (3 if pad else 4) or down < 3.5:
            self.state = 'down'; self.rest = 0.6; self.v = Vec3(0); return
        self.v.z = down * (0.55 if pad else 0.45); self.v.x *= 0.35 if pad else 0.6; self.v.y *= 0.35 if pad else 0.6; g.sfx('boing', 0.6, random.uniform(0.85, 1.1))

    def update(self, dt, p):
        self.t += dt
        if not self.active:
            return
        g = self.g; self.clock += dt
        if self.state == 'fuse':
            self.fuse -= dt; g.particles.spark(self.h.root, Point3(self.x + random.uniform(-.2, .2), self.y + random.uniform(-.2, .2), self.z + 2.0), Vec3(0, 0, 1), (1.0, 0.8, 0.4), 0.5, 0.12, 0, 1, 0.3)
            if self.fuse <= 0:
                a, e = math.radians(self.yaw), math.radians(self.el); self.v = Vec3(-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)) * self.V; self.state = 'fly'; self.bounces = 0; g.sfx('boom', 0.8); g.sfx('whoosh', 0.7, 0.7); g.particles.burst(self.h.root, Point3(self.p), (1.0, 0.95, 0.85), 70, 7, 1.0, 0.3, 0)
        for n in self.stars:
            n.setH(120 * self.t)
            if self.state == 'fly' and not n.isHidden() and (Vec3(n.getPos()) - self.p).length() < 3.0:
                n.hide(); self.stars_got += 1; g.sfx(f'chime{min(5, self.stars_got)}', 0.5); g.particles.burst(self.h.root, n.getPos(), (1.0, 0.85, 0.35), 30, 4, 0.7, 0.16, 0)
        for b in self.bubbles:
            if not b['got']:
                b['n'].setZ(b['at'].z + 0.25 * math.sin(self.t * 1.7 + b['at'].x)); q = b['at'] - Vec3(g.camera.getPos(self.h.root)); b['n'].setH(math.degrees(math.atan2(-q.x, q.y)))
                if self.state == 'fly' and (b['at'] - self.p).length() < 4.0:
                    b['got'] = True; b['n'].hide(); self.caught.append(b['gid']); g.sfx('pop', 0.7); g.particles.burst(self.h.root, Point3(b['at']), (0.7, 0.95, 1.0), 60, 6, 0.9, 0.2, 0); g.ui.toast(f"Caught {finds.GAME[b['gid']]['title']}!", 2.0)
        if self.h.cross is not None:
            self.h.cross.show() if self.state == 'aim' else self.h.cross.hide()
        self.h.show_hud('The Sky Cannon' if self.state in ('aim', 'fuse') else f'{self.stars_got} stars  ·  {len(self.caught)} games caught', 'Point at a bubble, a little higher, and click' if self.state == 'aim' else 'Hold on!' if self.state == 'fuse' else 'Steer to the bubbles, then down to a cushion')
        if self.state == 'down':
            self.rest -= dt
            if self.rest <= 0:
                self._done()

    def _done(self):
        got = list(self.caught); pts = self.stars_got * 10 + len(got) * 25 + self.pad; better, best = self.h.best('cannon', pts, lower_is_better=False); self.stop(); self.g.sfx('win', 0.5)
        if pts >= 60:
            self.h.reward('cannon', 50, 'Flew over the roofs of Bounce Town')
        head = f"{pts} points{', your best yet' if better else ''}! "

        def show(k, first=''):
            if k >= len(got):
                self.g.chat.say('Captain Plop', 'Another flight? The cannon is still warm.', [('Fire me again!', self.start), ('Not now', lambda: None)]); return
            m = finds.GAME[got[k]]; finds.offer(self.g, got[k], 'Captain Plop', f"{first}{'You flew right through this one' if k == 0 else 'And through this one'}. {m['title']}: {m['blurb']}", after=lambda yes: show(k + 1))
        if got:
            show(0, head)
        else:
            gid = finds.match(self.g.save, ('fast', 'funny')); m = finds.GAME[gid]; finds.offer(self.g, gid, 'Captain Plop', f"{head}You missed the bubbles, but this one followed you down. {m['title']}: {m['blurb']}", end=('Fire me again!', self.start))


# the colours of the jellies and what they stand for
MOODS = (('fast', 'red', 0), ('calm', 'blue', 1), ('funny', 'yellow', 2), ('clever', 'green', 3), ('story', 'violet', 4))
WORDS = dict(fast='something fast', calm='something calm', funny='something funny', clever='something clever', story='something with a story')


class Bop(Sport):
    """jellies pop out of the tubs. Each colour is a mood: the ones you bop most decide which game you get"""
    TIME = 40.0

    def __init__(self, hall, city):
        super().__init__(hall, city, 'Bop a Mood'); X, Y = city.plaza; self.x, self.y = X + 15.0, Y - 29.0; self.z = city.gz(self.x, self.y); self.mallet = self.model('bp_mallet', self.eye, s=0.8); self.tubs = []; self.pops = []
        for row, n, d in ((0, 3, 2.35), (1, 4, 3.75)):
            for i in range(n):
                u = (i - (n - 1) / 2) * (1.95 if row == 0 else 1.9); x, y = self.x + u, self.y + d; self.model('bp_tub', None, (x, y, self.z), 30 * i, 0.92); self.tubs.append((x, y, self.z + 0.28)); city.circles.append((x, y, 0.75))
        for i, (tag, _, k) in enumerate(MOODS * 2):
            f = folk.figure(self.root, 'jelly', folk.JELLY[k], 20 + i, None, f'mood{i}'); f.node.hide(); self.pops.append(dict(f=f, tag=tag, tub=None, t=0.0, life=0.0, hit=0.0))
        city.items.append((Point3(self.x, self.y + 0.9, self.z + 1.2), 'Bop a mood: a game for how you feel', ('mg', 'city', 'bop', 'start'), 2.5)); self.swing = 1.0

    def start(self):
        super().start(); self.count = {t: 0 for t, _, _ in MOODS}; self.n = 0; self.next = 0.6; self.swing = 1.0; self.put(self.x, self.y, self.z, 0.0); self.g.pitch = -20; self.g.head.setP(-20); self.g.ui.toast('Red is fast, blue is calm, yellow is funny, green is clever, violet tells a story. Bop what you feel like!', 5.0)
        [self._away(q) for q in self.pops]

    def stop(self, quiet=False):
        super().stop(quiet); [self._away(q) for q in self.pops]; self.h.cross.hide() if self.h.cross is not None else None

    def _away(self, q): q['f'].node.hide(); q['tub'] = None; q['hit'] = 0.0

    def hints(self): return 'Mouse aim   Click bop!   R stop'

    def move(self, dt, ix, iy): self.put(self.x, self.y, self.z, clamp(near(0, self.g.body.getH(self.h.root)), -70, 70)); return True

    def click(self):
        if self.active and self.swing >= 0.75:
            self.swing = 0.0; self.done_ = False; self.g.sfx('whoosh', 0.3, 1.3)

    def _bop(self):
        g = self.g; r = self.h.root; o = g.camera.getPos(r); d = r.getRelativeVector(g.camera, Vec3(0, 1, 0)); best = None
        for q in self.pops:
            if q['tub'] is None or q['hit'] > 0 or q['up'] < 0.35:
                continue
            x, y, z = self.tubs[q['tub']]; to = Vec3(x, y, z + 0.75 * q['up']) - o; k = to.dot(d); off = (to - d * k).length()
            if off < 0.62 and (best is None or off < best[0]):
                best = (off, q)
        if best is None:
            g.sfx('thunk', 0.3, 0.8); return
        q = best[1]; q['hit'] = 0.45; self.count[q['tag']] += 1; self.n += 1; x, y, z = self.tubs[q['tub']]; g.sfx('boing', 0.6, 0.9 + 0.12 * (self.n % 5)); c = folk.JELLY[next(k for t, _, k in MOODS if t == q['tag'])][0]; g.particles.burst(r, Point3(x, y, z + 0.8), c, 34, 4, 0.6, 0.14, -3)

    def update(self, dt, p):
        if not self.active:
            return
        g = self.g; self.clock += dt; self.t += dt; left = self.TIME - self.clock; self.next -= dt
        if self.next <= 0 and left > 1.5:
            free = [q for q in self.pops if q['tub'] is None]; used = {q['tub'] for q in self.pops}; tubs = [i for i in range(len(self.tubs)) if i not in used]; self.next = random.uniform(0.35, 0.75) * (1 - 0.35 * self.clock / self.TIME)
            if free and tubs and len(free) > 5:
                q = random.choice(free); q.update(tub=random.choice(tubs), t=0.0, life=random.uniform(1.3, 2.1), hit=0.0, up=0.0); q['f'].node.show(); g.sfx('pop', 0.25, random.uniform(0.9, 1.3))
        for q in self.pops:
            if q['tub'] is None:
                continue
            q['t'] += dt; x, y, z = self.tubs[q['tub']]; t = q['t']; u = min(1.0, t / 0.16) if t < q['life'] else 1 - (t - q['life']) / 0.2; flat = 1.0
            if q['hit'] > 0:
                q['hit'] -= dt; flat = 0.35 + 0.3 * math.sin(q['hit'] * 40) ** 2; u = min(u, q['hit'] / 0.25)
                if q['hit'] <= 0:
                    self._away(q); continue
            if u <= 0:
                self._away(q); continue
            q['up'] = u; n = q['f'].node; w = 1.15; n.setPos(x, y, z - 1.0 * (1 - u) + 0.05 * math.sin(t * 9)); n.setScale(w / flat ** 0.4, w / flat ** 0.4, w * flat); n.setH(math.degrees(math.atan2(p.x - x, -(p.y - y))))
        was = self.swing; self.swing = min(1.0, self.swing + dt / 0.34)
        if was < 0.4 <= self.swing:
            self._bop()
        u = self.swing; s = math.sin(math.pi * min(1.0, u / 0.4) / 2) if u < 0.4 else 1 - (u - 0.4) / 0.6; self.mallet.setPos(0.46 - 0.38 * s, 0.86 + 0.24 * s, -0.56 + 0.10 * s + 0.005 * math.sin(self.t * 2)); self.mallet.setHpr(0, -8 - 74 * s, 14 - 18 * s); self.hands(); self.h.cross.show() if self.h.cross is not None else None
        top = sorted(self.count.items(), key=lambda q: -q[1]); self.h.show_hud(f'{self.n} bopped  ·  {max(0, int(left) + 1)} s', '   '.join(f'{next(c for m, c, _ in MOODS if m == t)} {t} {n}' for t, n in self.count.items()))
        if left <= 0:
            wants = [t for t, n in top if n][:2]; better, best = self.h.best('bop', self.n, lower_is_better=False); feel = ' and '.join(WORDS[w] for w in wants) or 'nothing in particular'; self.prize(self.n >= 12, 'Auntie Wobble', f'{self.n} bops! And I see it now: you feel like {feel}.', wants or ('funny',), None, 'bop', 50, 'Bopped a dozen moods at the fair')


PILOTS = (
    dict(name='Pilot Fluff', job='who has never once looked down', fig=('jelly', 'leaf'), size=0.95, hello='Up we go! I only look at the sky. You can tell me what is below.', bye='Ground! I can feel it. I will not look.',
         moods=dict(calm='Mmm. Like up here.', scary='Scary? Then do NOT look at the ropes.', fast='We do four knots! That is very fast for a balloon.', clever='Oh, a thinker. Balloons like thinkers. They are light.'),
         opens=('The wind told me about this one.', 'And this one floated by last week.', 'And this is the one I play when we are stuck on a chimney.'), yes='Hooray! Hold it tight, things fall far from here.', no='Then we let it go. Bye bye!',
         stories=("I was a cushion once. Then somebody sat on me and I went UP.", "The balloon has a name, but she only tells it above forty metres. We go to twenty-six.", "I collect clouds. They never stay. I do not mind.")),
    dict(name='Granny Skipwell', job='jumped off everything in town, twice', fig=('critter', 'rabbit'), size=0.95, hello='In you hop, dear. Mind the edge, or do not, everything is soft down there.', bye='Down again. Pity. Well, I shall jump off something.',
         moods=dict(calm='Lovely. My knees say yes.', scary='Ooh, I like a good shiver. Keeps the ears up.', fast='Now you are talking! Faster than Grandpa, I hope.', clever='Brains and a tail. You will go far.'),
         opens=('My grandchildren will not stop about this one.', 'I beat all of them at this one.', 'And this one I play with the door locked.'), yes='That is the spirit, dear.', no='No? More for me.',
         stories=("I hold the record for the Flag Tower: eleven bounces and a sandwich.", "They told me to act my age. I looked it up. It says nothing about trampolines.", "See the green roof? I landed there in the spring. They gave me soup. Now I land there on Fridays.")),
)


class Balloon(Sport):
    """a slow round over the roofs with somebody who knows games; Space jumps out (everything is soft down there)"""
    LONG = 150.0

    def __init__(self, hall, city):
        super().__init__(hall, city, 'The Balloon'); X, Y = city.plaza; self.home = (X + 30.5, Y + 3.0, city.gz(X + 30.5, Y + 3.0)); self.n = self.root.attachNewNode('balloon'); self.n.setPos(*self.home); self.model('bp_basket', self.n); self.skin = self.model('bp_envelope', self.n); self.skin.setTwoSided(True); self.away_ = False
        city.items.append((Point3(self.home[0] - 0.9, self.home[1] - 0.6, self.home[2] + 1.2), 'Go up in the balloon', ('mg', 'city', 'balloon', 'start'), 2.4)); city.rect(self.home[0] - .8, self.home[1] - .8, self.home[0] + .8, self.home[1] + .8); st = type('Line', (), dict(g=self.g, h=hall))(); self.talk = RideTalk(type('Basket', (), dict(n=self.n, st=st))(), dict(mate=(-0.42, 0.42, 0.08, 45), mates=PILOTS, reward=('balloontalk', 30, 'Talked about games high over Bounce Town')))
        [f.play('idle') for _, f in self.talk.mates]; self.jump = None

    def start(self): super().start(); self.t = 0.0; self.jump = None; self.talk.board(); self.g.sfx('whoosh', 0.4, 0.6); self.g.body.setH(self.h.root, 20); self.g.pitch = -4

    def stop(self, quiet=False):
        was = self.active; super().stop(quiet)
        if was:
            self.talk.leave(); self.n.setPos(*self.home); self.n.setHpr(0, 0, 0)

    def quit(self): self._out()

    def _out(self):
        """over the edge: you fall, you bounce, all is well"""
        if self.jump is None and self.t > 3:
            p = self.n.getPos(); a = math.radians(self.g.body.getH(self.h.root)); self.talk.leave(); self.jump = dict(p=Vec3(p.x - math.sin(a) * 1.4, p.y + math.cos(a) * 1.4, p.z + 1.9), v=Vec3(-math.sin(a) * 3, math.cos(a) * 3, 4.0), n=0); self.g.sfx('whoosh', 0.6); self.g.chat.say(self.talk.mate['name'], 'Everybody does that. Wheee!', secs=2.5)

    def hints(self): return 'Mouse look   Space jump out   1 to 4 answer'

    def press(self): pass

    def way(self, t):
        """where the basket is after t seconds"""
        X, Y = self.c.plaza; hx, hy, hz = self.home; k = clamp(t / 22, 0, 1); d = clamp((self.LONG - t) / 22, 0, 1); s = lambda u: u * u * (3 - 2 * u); up = s(min(k, d)); a = math.atan2(hy - Y, hx - X) + math.tau * s(clamp((t - 8) / (self.LONG - 16), 0, 1)); r = math.hypot(hx - X, hy - Y) + 30 * s(clamp((t - 14) / 24, 0, 1)) * s(clamp((self.LONG - 14 - t) / 24, 0, 1)); return Vec3(X + r * math.cos(a), Y + r * math.sin(a), hz + 25.0 * up)

    def move(self, dt, ix, iy):
        g = self.g; j = self.jump
        if j is not None:
            hall = self.h; j['v'].z -= G * dt; j['p'] += j['v'] * dt; p = j['p']; feet = p.z - 1.7; p.x, p.y, fl = air(hall, p.x, p.y, feet)
            if feet <= fl and j['v'].z < 0:
                p.z = fl + 1.7; j['n'] += 1; g.sfx('boing', 0.7, 1.0 + 0.1 * j['n']); g.particles.burst(hall.root, Point3(p.x, p.y, fl + 0.2), (1.0, 0.85, 0.5), 24, 4, 0.6, 0.14, -4); j['v'] = Vec3(j['v'].x * .6, j['v'].y * .6, -j['v'].z * 0.55)
                if j['n'] > 3 or j['v'].z < 2.5:
                    self.stop(); self.h.reward('leap', 30, 'Jumped out of a balloon'); g.body.setPos(hall.root, Point3(p)); g.vel = Vec3(0); g.vz = 0.0; return True
            g.body.setPos(hall.root, Point3(p)); g.vel = Vec3(0); return True
        if g.keys.get('space') and self.t > 3:
            self._out(); return True
        p = self.n.getPos(); a = math.radians(g.body.getH(self.h.root)); g.body.setPos(self.h.root, p.x + 0.28, p.y - 0.28, p.z + 0.08 + 1.62); g.vel = Vec3(0); g.vz = 0.0; return True

    def update(self, dt, p):
        if not self.active:
            return
        self.clock += dt; self.t += dt; t = self.t; self.n.setPos(Point3(self.way(t))); self.n.setHpr(0, 1.2 * math.sin(t * 0.7), 1.0 * math.sin(t * 0.5)); self.eye.hide()
        if self.jump is None:
            self.talk.update(dt)
            if random.random() < dt * 0.25:
                self.g.sfx('whoosh', 0.12, 0.5)
            if t >= self.LONG:
                self.stop(); self.put(self.home[0] - 1.9, self.home[1] - 1.9, self.home[2]); self.h.reward('balloon', 40, 'Went round Bounce Town in the balloon'); self.g.ui.toast('Down again, soft as a feather.', 2.4)


def add(city):
    """into the finished Bounce Town (new look only)"""
    h = city.h
    city.games['cannon'], city.games['bop'], city.games['balloon'] = Cannon(h, city), Bop(h, city), Balloon(h, city)
