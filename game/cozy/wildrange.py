"""The living Wildlands: you come in on horseback, at a gallop. Herds graze, foxes and rabbits scatter, wolves hunt in packs, boars charge, an old bear wants its peace.
You carry a bow: hold the mouse button to draw, let go to shoot. An animal that is hit lies down, and after a while it is gone; there is no blood. The village is safe:
no hunter goes in and no arrow leaves your bow there. Ranger Pike keeps a list of what the valley needs, and thanks you with a game that suits you.

game._home asks rider() for the speed and height of the horse; everything else runs in update()."""
import math
import random

from direct.gui.DirectGui import DirectFrame
from panda3d.core import NodePath, Point3, Vec3

from . import assets3d, finds, folk, geo, look

LIFT, CANTER, GALLOP = 0.80, 9.5, 16.0                     # how much higher your eyes are in the saddle; metres a second
SAFE = 36.0                                                # metres round the well of the village
# hits it takes, run, walk, body (radius, half length, height of its middle), size, how near you may come, name
KINDS = {
    'deer': (2, 12.0, 0.9, .34, .55, .95, 1.0, 17, 'a deer'), 'rabbit': (1, 7.5, 1.8, .22, .2, .18, 1.0, 9, 'a rabbit'), 'fox': (1, 10.0, 1.5, .26, .45, .5, 1.05, 14, 'a fox'),
    'boar': (3, 9.5, 0.9, .36, .6, .62, 1.1, 6, 'a boar'), 'wolf': (2, 11.5, 1.6, .32, .62, .78, 1.22, 30, 'a wolf'), 'bear': (6, 9.0, 0.9, .62, .9, 1.05, 1.5, 15, 'the old bear'), 'horse': (0, 13.0, 1.1, .4, .7, 1.2, 1.0, 11, 'a wild horse'),
}
# kind, figures, middle (x, metres from the gate), how many, how far they spread
HERDS = (
    ('deer', '', (40, 170), 7, 13), ('deer', '', (-92, 112), 5, 11), ('deer', '', (18, 252), 6, 12), ('deer', '', (112, 200), 5, 10), ('deer', '', (-30, 205), 4, 9),
    ('rabbit', '', (-22, 92), 5, 8), ('rabbit', '', (58, 262), 5, 8), ('rabbit', '', (46, 88), 4, 7), ('rabbit', '', (-106, 176), 4, 8), ('fox', '', (30, 126), 1, 14), ('fox', '', (-70, 226), 2, 12), ('fox', '', (104, 92), 1, 14),
    ('boar', '', (-112, 214), 4, 9), ('boar', '', (106, 150), 3, 8), ('wolf', '', (-22, 262), 4, 10), ('wolf', '', (112, 252), 4, 10), ('bear', '', (-108, 268), 1, 7), ('horse', 'grey bay', (-12, 150), 5, 12), ('horse', 'bay grey', (70, 180), 3, 9),
)
# Ranger Pike's list: what, how many, what he says, what kind of game he thanks you with, points
LIST = (
    ('deer', 3, 'Three deer for the lodge. The herds have grown too large for the meadow.', ('wander', 'calm'), 30), ('wolf', 3, 'Wolves come down to the sheep. Drive a pack off: three will do.', ('fast', 'scary'), 45),
    ('boar', 2, 'Two boars. They have dug up the graveyard of old wagons, and they charge.', ('fast', 'funny'), 45), ('bear', 1, 'The old bear by the great tree has taken to eating canoes. Stay in the saddle.', ('scary', 'story'), 80),
)


def turn(a, b, most):
    """from angle a toward b, at most this many degrees"""
    d = (b - a + 180) % 360 - 180; return a + max(-most, min(most, d))


class Range:
    def __init__(self, life):
        self.life, self.c, self.h, self.g = life, life.c, life.c.h, life.c.g if hasattr(life.c, 'g') else life.c.h.g; self.t = 0.0; self.beasts = []; self.arrows = []; self.root = self.c.node
        self.horse = folk.figure(self.root, 'horse', None, 3, 'saddled', 'my-horse'); self.on = False; self.lift = 0.0; self.face = 0.0; self.speed = 0.0; self.auto = None; self.phase = 0.0; self.call = False; self.tilt = 0.0; self.at = Vec3(3.0, self.c.y0 + 7, 0); self.fov = 78.0
        self.reins = self._model('rg_reins', self.horse.node); self.eye = self.root.attachNewNode('eye'); self.hand = self.eye.attachNewNode('bow-hand'); 
        self.bow = self._model('rg_bow', self.hand); self.fist = self._model('rg_hand', self.hand); self.pull = self._model('rg_pull', self.hand); self.nocked = self._model('rg_arrow', self.hand); self.string = [self._string() for _ in range(2)]
        self.held = False; self.draw = 0.0; self.after = 0.0; self.pose = 0.0; self.hearts = 5; self.hurt_t = 99.0; self.danger = 0.0; self.pips = None; self.told = set(); self.packs = {}; self.item = [Point3(0, 0, -99), 'Get on your horse', ('mg', 'life', 'horse'), 2.4]
        self.hand.hide(); self._people(); self._place_horse(); x, y = 6.6, self.c.y0 + 24.0; z = self.c.gz(x, y); self.c.items += [self.item, (Point3(x, y - 0.4, z + 1.5), "Read Ranger Pike's hunting list", ('mg', 'life', 'pike'), 1.9)]
        self.board = self._model('po_rack', self.root); self.board.setPos(x, y, z + 0.95); self.board.setScale(0.8); self.post = self._model('wil_post', self.root); self.post.setPos(x, y + 0.12, z); self.c.circles.append((x, y, 0.5))

    def _model(self, name, parent):
        n = assets3d.load(name)
        return assets3d.place(parent, name, (0, 0, 0)) if n is not None else parent.attachNewNode(name)

    def _string(self):
        b = geo.Builder(); v, f = geo.cylinder(0.0022, 1.0, 5); b.add(v, f, (0.86, 0.80, 0.66)); n = self.hand.attachNewNode(b.node('string')); return n

    def _people(self):
        rng = self.life.rng
        for k, (kind, which, (hx, hy), count, rad) in enumerate(HERDS):
            herd = dict(kind=kind, at=[hx, self.c.y0 + hy], home=(hx, self.c.y0 + hy), rad=rad, move=random.uniform(10, 40), n=k)
            if kind == 'wolf':
                self.packs[k] = dict(calm=6.0, hunt=0.0, herd=herd)
            for i in range(count):
                names = which.split(); f = folk.figure(self.root, kind if kind in ('deer', 'rabbit', 'horse') else 'beast', None, folk.seed_of(f'{kind}{k}{i}'), names[i % len(names)] if names else kind if kind not in ('deer', 'rabbit') else None, f'wild{k}-{i}')
                if f is None:
                    continue
                s = KINDS[kind][6] * rng.uniform(0.92, 1.08); f.node.setScale(s); a = dict(own=True, kind=kind, node=f.node, fig=f, herd=herd, s=s, hp=KINDS[kind][0], state='graze', t=rng.uniform(0, 5), pos=[0.0, 0.0], h=rng.uniform(0, 360), v=0.0, tgt=None, late=0.0, home=herd['home'])
                self._put(a); self.beasts.append(a); self.life.animals.append(a)

    def _put(self, a):
        """a place near its herd, dry and clear"""
        hx, hy = a['herd']['at']; r = a['herd']['rad']
        for _ in range(12):
            x, y = hx + random.uniform(-r, r), hy + random.uniform(-r, r)
            if self.c.gz(x, y) > -0.6:
                break
        a['pos'] = [x, y]; a['tgt'] = [x, y]; a['node'].setPos(x, y, self.c.gz(x, y)); a['node'].setH(a['h'])

    # ------------------------------------------------------------ in the saddle
    def here(self):
        """are you out in the valley (not in a house)?"""
        return self.g.inside is self.h and self.h.in_city()

    def arrive(self):
        """through the gate at a gallop, past the well and out along the trail to the lake, until you take the reins"""
        y0 = self.c.y0; self.path = self._smooth([(x, y0 + v) for x, v in ((0, 3.5), (0, 14), (-0.5, 25), (-3.6, 34), (-4, 44), (-6.8, 54), (-10.9, 61.4), (-13, 74), (-10, 90), (-11, 104), (-17, 118), (-22, 132))]); self.mount(True); self.auto = 0.0; self.speed = 11.0; self.face = 0.0; self.hearts = 5; self.g.sfx('whinny', 0.5)
        self.h.show_hud('')

    @staticmethod
    def _smooth(P, step=1.5):
        out = []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; n = max(1, int(math.hypot(c[0] - b[0], c[1] - b[1]) / step))
            for k in range(n):
                u = k / n; out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u ** 3) for j in (0, 1)))
        return out + [P[-1]]

    def mount(self, quiet=False):
        g = self.g; self.on = True; self.call = False; self.item[0].set(0, 0, -99); self.speed = 0.0; self.face = self.horse.node.getH() + 180
        if not quiet:
            p = g.body.getPos(self.h.root); g.body.setPos(self.h.root, self.at.x, self.at.y, p.z); g.body.setH(self.h.root, self.face); g.sfx('whinny', 0.35)

    def dismount(self):
        g = self.g; self.on = False; self.auto = None; a = math.radians(self.face); p = g.body.getPos(self.h.root); g.body.setPos(self.h.root, p.x - math.cos(a) * 1.3, p.y - math.sin(a) * 1.3, p.z); self.at = Vec3(p.x, p.y, self.c.gz(p.x, p.y)); self._place_horse(); g.vel = Vec3(0); self.speed = 0.0

    def key(self):
        """R: get off; on foot it calls the horse, and beside it you get on"""
        if not self.here() or self.g.ui.open:
            return False
        p = self.h.player()
        if self.on:
            self.dismount()
        elif math.hypot(p.x - self.at.x, p.y - self.at.y) < 4.0:
            self.mount()
        else:
            self.call = True; self.g.sfx('whistle', 0.45); self.g.ui.toast('You whistle. Your horse comes.', 1.8)
            if math.hypot(p.x - self.at.x, p.y - self.at.y) > 60:                   # it was near all the time
                a = math.radians(self.g.body.getH(self.h.root)); self.at = Vec3(p.x + math.sin(a) * 38, p.y - math.cos(a) * 38, 0)
        return True

    def steer(self, dt, ix, iy, fast):
        """the reins: how fast and where to, and how quickly the horse gives in to it"""
        g = self.g; root = self.h.root
        if self.auto is not None:
            if ix or iy or g.keys.get('space') or self.held:
                self.auto = None
            else:
                p = g.body.getPos(root); P = self.path; i = min(range(len(P)), key=lambda k: (P[k][0] - p.x) ** 2 + (P[k][1] - p.y) ** 2); q = P[min(len(P) - 1, i + 5)]
                if i >= len(P) - 4:
                    self.auto = None
                else:
                    old = self.face; self.face = turn(old, math.degrees(math.atan2(-(q[0] - p.x), q[1] - p.y)), 130 * dt); g.body.setH(g.body.getH() + self.face - old); self.speed += (14.0 - self.speed) * min(1.0, dt * 1.5)
        if self.auto is None:
            g.body.setH(g.body.getH() - ix * 80 * dt); p = g.body.getPos(root); wet = self._wet(p.x, p.y, 1.35); want = (GALLOP if fast else CANTER) if iy > 0 else -2.0 if iy < 0 else 0.0
            if wet:
                want *= 0.5
            self.speed += max(-14 * dt, min(9 * dt, want - self.speed))
            if abs(self.speed) > 0.4:
                self.face = turn(self.face, g.body.getH(root), (190 - 6 * abs(self.speed)) * dt)
            elif abs((g.body.getH(root) - self.face + 180) % 360 - 180) > 100:
                self.face = turn(self.face, g.body.getH(root), 90 * dt)               # it turns on the spot when you look behind you
        a = math.radians(self.face); return Vec3(-math.sin(a), math.cos(a), 0) * self.speed

    def sit(self, dt, x, y, feet, grounded):
        """after your own step: the horse under you, the sway of its gait, its hoofs"""
        cam = self.g.camera; f = self.horse; self.lift += ((LIFT if self.on else 0.0) - self.lift) * min(1.0, dt * 7); fov = 78.0
        if self.on:
            v = abs(self.speed); self.at = Vec3(x, y, feet); a = math.radians(self.face); dx, dy = -math.sin(a), math.cos(a); tilt = math.degrees(math.atan2(self.c.gz(x + dx, y + dy) - self.c.gz(x - dx, y - dy), 2.0)) if grounded else 0.0; self.tilt += (max(-26, min(26, tilt)) - self.tilt) * min(1.0, dt * 5)
            f.node.setPos(x, y, feet); f.node.setHpr(self.face + 180, -self.tilt, 0)
            if v > 0.4:
                f.walk(v, 'run' if v > 4.5 else 'walk')
            else:
                f.rest(self.t)
            turn_ = v / (folk.Figure.STRIDE['horse'] * (2.2 if v > 4.5 else 1.0)); was = self.phase; self.phase += turn_ * dt; k = min(1.0, v / 9); cam.setPos(0.012 * k * math.sin(self.phase * math.pi), 0, 0.055 * k * math.sin(self.phase * math.tau)); cam.setHpr(0, 0.55 * k * math.sin(self.phase * math.tau + 1), 0)
            if grounded and v > 0.8:
                for b in (0.0, 0.22, 0.5):
                    if math.floor(self.phase - b) > math.floor(was - b):
                        self.g.sfx('hoof%d' % random.randrange(3), 0.16 + 0.22 * k, random.uniform(0.9, 1.1))
                        if v > 8 and random.random() < 0.5:
                            self.g.particles.spark(self.h.root, Point3(x - dx * 0.9, y - dy * 0.9, feet + 0.15), Vec3(random.gauss(0, .5), random.gauss(0, .5), 0.6), (0.55, 0.47, 0.34), 0.7, 0.35, 0, 1.5, 0.6, 0.35)
            fov += 6.0 * max(0.0, min(1.0, (v - 8) / 8))
        else:
            cam.setPos(0, 0, 0); cam.setHpr(0, 0, 0)
        fov -= 9.0 * self.draw; self.fov += (fov - self.fov) * min(1.0, dt * 5); self.g.camLens.setFov(self.fov)

    def follow(self):
        """the hand with the bow hangs before your eyes, but lives in the valley, in its light"""
        self.eye.setMat(self.g.camera.getMat(self.root))

    def _place_horse(self):
        z = self.c.gz(self.at.x, self.at.y); self.horse.node.setPos(self.at.x, self.at.y, z); self.item[0].set(self.at.x, self.at.y, z + 1.3)

    def _horse(self, dt, p):
        """your horse while you are on foot: it waits, or comes when you whistle"""
        d = math.hypot(p.x - self.at.x, p.y - self.at.y); f = self.horse
        if self.call and d > 2.6:
            v = min(13.0, 2.0 + d); h = math.degrees(math.atan2(p.x - self.at.x, -(p.y - self.at.y))); f.node.setHpr(turn(f.node.getH(), h, 240 * dt), 0, 0); self.at += Vec3(p.x - self.at.x, p.y - self.at.y, 0) / d * v * dt; self._place_horse(); f.walk(v, 'run' if v > 4.5 else 'walk')
        else:
            if self.call:
                self.call = False; self.g.sfx('whinny', 0.3)
            f.rest(self.t); f.look_at(p.x, p.y, p.z, dt); f.node.setP(0)

    # ------------------------------------------------------------ the bow
    def press(self):
        """the mouse goes down. True: the bow has it"""
        if not self.here() or self.g.ui.open or self.h.wants_use():
            return False
        if self.auto is not None:
            self.auto = None
        p = self.h.player()
        if self._safe(p.x, p.y):
            self.g.ui.toast('No arrows in the village. Out on the meadow you may draw.', 2.0); return True
        if self.after <= 0:
            self.held = True; self.g.sfx('creak', 0.3)
        return True

    def loose(self):
        if not self.held:
            return
        self.held = False; g = self.g; d = self.draw
        if d < 0.3 or not self.here() or g.ui.open:
            return
        cam = g.camera; o = cam.getPos(self.h.root); fwd = self.h.root.getRelativeVector(cam, Vec3(0, 1, 0)); fwd.normalize(); up = self.h.root.getRelativeVector(cam, Vec3(0, 0, 1)); v = (fwd + up * 0.012) * (30 + 45 * d); v += Vec3(g.vel) * 0.3
        n = assets3d.place(self.root, 'rg_arrow', (0, 0, 0)); n.setPos(o + fwd * 0.9); n.lookAt(self.root, Point3(o + fwd * 5)); self.arrows.append(dict(n=n, p=Vec3(o + fwd * 0.6), v=v, t=0.0, hard=2 if d > 0.8 else 1, on=None)); self.draw = 0.0; self.after = 0.32; g.sfx('twang', 0.5, 0.92 + 0.16 * d)
        while len(self.arrows) > 24:
            self.arrows.pop(0)['n'].removeNode()

    def _bow(self, dt, p):
        out = self.here() and not self.g.ui.open and not self._safe(p.x, p.y) and self.h._city_user() is None and self.auto is None; self.after = max(0.0, self.after - dt)
        if self.held and not out:
            self.held = False
        self.draw = min(1.0, self.draw + dt / 0.62) if self.held else max(0.0, self.draw - dt * 5); up = 1.0 if self.held or self.after > 0 else 0.0; self.pose += (up - self.pose) * min(1.0, dt * 11); u = self.pose
        if not out and u < 0.02:
            self.hand.hide(); self.reins.show() if self.on else self.reins.hide(); return
        riding = self.on and u < 0.06; self.reins.show() if riding else self.reins.hide()
        if self.on and u < 0.06:                                      # the bow is on your back while both hands hold the reins
            self.hand.hide(); return
        self.hand.show(); e = 1 - (1 - self.draw) ** 2; sway = 0.004 * math.sin(self.t * 1.9)
        self.hand.setPos(-0.20 + 0.17 * u + sway, 0.80 + 0.12 * u, -0.46 + 0.36 * u + 0.004 * math.sin(self.t * 2.7)); self.hand.setHpr(-6 * u, 0, 48 - 34 * u); back = 0.34 * e; s = Point3(0.0, -0.150 - back, 0.012)
        self.pull.setPos(s.x + 0.008, s.y - 0.012, s.z - 0.012); self.pull.show() if self.held or self.draw > 0.05 else self.pull.hide(); self.nocked.setPos(0.024, s.y, 0.03); self.nocked.setScale(1, 0.88, 1); self.nocked.show() if self.after <= 0 else self.nocked.hide()
        for n, k in zip(self.string, (1, -1)):
            a = Point3(0, -0.148, 0.66 * k); d = s - a; n.setPos(a); n.setScale(1, 1, d.length()); look_up(n, d)
        cross = self.h.cross
        if cross is not None:
            cross.show() if self.held else cross.hide()

    def _fly(self, dt):
        g = self.g
        for a in list(self.arrows):
            a['t'] += dt
            if a['on'] is not None:
                if a['t'] > 14:
                    a['n'].removeNode(); self.arrows.remove(a)
                continue
            left = dt
            while left > 0 and a['on'] is None:
                s = min(left, 0.012); left -= s; a['v'].z -= 7.5 * s; p0 = Vec3(a['p']); a['p'] += a['v'] * s; p1 = a['p']; hit = self._struck(p0, p1)
                if hit is not None:
                    self._hit(hit, a); break
                z = self.c.gz(p1.x, p1.y); x, y = self.h._solid(p1.x, p1.y, p1.z)
                if p1.z < z:
                    a['on'] = 'ground'; g.sfx('thunk', 0.18, 1.4); self._startle(p1.x, p1.y, 8.0)
                elif p1.z < z + 4 and math.hypot(x - p1.x, y - p1.y) > 0.3:
                    a['on'] = 'wood'; g.sfx('thunk', 0.35, 1.1); self._startle(p1.x, p1.y, 8.0)
                elif a['t'] > 5:
                    a['on'] = 'gone'; a['t'] = 99
            if a['on'] is None or a['on'] in ('ground', 'wood'):
                n = a['n']; d = Vec3(a['v']); d.normalize(); n.setPos(Point3(a['p'] - d * (0.55 if a['on'] else 0.78))); n.lookAt(self.root, Point3(a['p'] + d))

    def _struck(self, p0, p1):
        for b in self.beasts:
            k = KINDS[b['kind']]
            if b['state'] == 'down' or not k[0] or abs(b['pos'][0] - p1.x) > 3 or abs(b['pos'][1] - p1.y) > 3:
                continue
            s = b['s']; h = math.radians(b['h']); fx, fy = math.sin(h), -math.cos(h); c = Vec3(b['pos'][0], b['pos'][1], self.c.gz(*b['pos']) + k[5] * s); q = (p0 + p1) * 0.5 - c; u = max(-k[4] * s, min(k[4] * 1.25 * s, q.x * fx + q.y * fy)); d = q - Vec3(fx, fy, 0.16 * max(0.0, u)) * u
            if d.length() < k[3] * s + 0.13 + (0.15 if b['kind'] == 'rabbit' else 0):
                b['front'] = u > k[4] * 0.55 * s; return b
        return None

    def _hit(self, b, a):
        g = self.g; a['on'] = 'beast'; a['t'] = 99; k = KINDS[b['kind']]; hard = a['hard'] + (1 if b.get('front') else 0); b['hp'] -= hard; x, y = b['pos']; g.sfx('thunk', 0.5); g.particles.burst(self.root, Point3(a['p']), (0.95, 0.86, 0.62), 14, 2.0, 0.5, 0.10, -3)
        if b['hp'] <= 0:
            b['state'] = 'down'; b['t'] = 0.0; b['v'] = 0.0; b['fig'].look(0, 0, 1.0); b['fig'].play('down', start=0, fade=0.45); self._startle(x, y, 26.0, b); self._count(b, b.get('front'))
        else:
            if b['kind'] == 'wolf':
                self._rouse(b['herd']['n'])
            elif b['kind'] in ('boar', 'bear'):
                b['state'] = 'charge'; b['t'] = 0.0; b['bit'] = False; g.sfx('growl', 0.6, 0.7 if b['kind'] == 'bear' else 1.2)
            else:
                self._flee(b, *self._me())
            g.ui.toast('Hit! It is still on its feet.' if b['kind'] != 'bear' else f"Hit! The bear takes {b['hp']} more.", 1.3); self._startle(x, y, 20.0, b)

    # ------------------------------------------------------------ Ranger Pike's list
    def _count(self, b, clean):
        g, sv = self.g, self.g.save; kind = b['kind']; n = sv.d.setdefault('hunt', {}); n[kind] = n.get(kind, 0) + 1; done = sv.d.setdefault('hunted', 0); w = LIST[done] if done < len(LIST) else None; words = f"{'A clean shot. ' if clean else ''}You brought down {KINDS[kind][8]}"
        if w is not None and w[0] == kind:
            k = sv.d['hunt_now'] = sv.d.get('hunt_now', 0) + 1
            if k >= w[1]:
                sv.d['hunted'] = done + 1; sv.d['hunt_now'] = 0; g.add_points(w[4], "Ranger Pike's list"); g.sfx('win', 0.45); self.thank = (2.2, w[3])
            else:
                words += f', {k} of {w[1]} for Ranger Pike'
        elif sum(n.values()) % 6 == 0:
            self.thank = (2.2, ('wander',))
        sv.write(); g.ui.toast(words + '.', 2.6)

    thank = None

    def _thanks(self, dt):
        if self.thank is None or self.danger > 0:
            return
        t, wants = self.thank; t -= dt; self.thank = (t, wants)
        if t <= 0 and not self.g.ui.open and not self.g.chat.open:
            self.thank = None; sv = self.g.save; gid = finds.match(sv, wants, genre='open'); m = finds.GAME[gid]; n = sv.d.get('hunted', 0); more = f" Next on my list: {LIST[n][2]}" if n < len(LIST) else ''
            finds.offer(self.g, gid, 'Ranger Pike', f"Well shot. When the lamps are lit I play {m['title']}. {m['blurb']} {finds.why(gid, wants)}", lambda yes, more=more: self.g.ui.toast('Ranger Pike:' + more, 5.0) if more and yes is not None else None)

    def read_list(self):
        sv = self.g.save.d; n = sv.get('hunted', 0); got = sum(sv.get('hunt', {}).values())
        if n < len(LIST):
            w = LIST[n]; words = f"{n + 1} of {len(LIST)}: {w[2]} So far {sv.get('hunt_now', 0)} of {w[1]}."
        else:
            words = f'All done, and {got} animals in all. The valley is in balance. Every sixth one still earns you a tip from me.'
        self.g.chat.say("Ranger Pike's list", words, [('I will see to it', lambda: None), ('How do I shoot?', lambda: self.g.ui.toast('Out on the meadow: hold the mouse button until the bow is drawn, let go to shoot. Aim a little high when it is far.', 6.0))], secs=20)

    # ------------------------------------------------------------ the animals
    def _me(self): p = self.h.player(); return p.x, p.y

    def _wet(self, x, y, deep=1.0):
        """in the lake, deeper than this? (the meadows have dry hollows that lie as low as its bed)"""
        return self.c.gz(x, y) < -deep and math.hypot((x + 60) / 1.4, y - self.c.y0 - 150) < 34

    def _safe(self, x, y): return math.hypot(x, y - self.c.y0 - 40) < SAFE or y < self.c.y0 + 10

    def _flee(self, b, x, y, long=None):
        if b['state'] not in ('down', 'flee'):
            b['state'] = 'flee'; b['t'] = long or random.uniform(3.5, 6.0); b['wob'] = random.uniform(-28, 28)
        b['from'] = (x, y)

    def _startle(self, x, y, r, but=None):
        for b in self.beasts:
            if b is not but and b['kind'] in ('deer', 'rabbit', 'fox', 'horse') and math.hypot(b['pos'][0] - x, b['pos'][1] - y) < r:
                self._flee(b, x, y)

    def _rouse(self, k):
        """a pack has seen you"""
        pk = self.packs[k]
        if pk['hunt'] > 0:
            return
        pk['hunt'] = 45.0; self.g.sfx('howl', 0.55, random.uniform(0.95, 1.05))
        if 'wolf' not in self.told:
            self.told.add('wolf'); self.g.ui.toast('Wolves! Hold the mouse button to draw your bow, or gallop away: they stay out of the village.', 5.0)
        else:
            self.g.ui.toast('The wolves have your scent.', 2.2)
        for b in self.beasts:
            if b['herd'] is pk['herd'] and b['state'] != 'down':
                b['state'] = 'circle'; b['t'] = random.uniform(1.0, 4.0); b['side'] = random.choice((-1, 1))

    def bite(self, n, b):
        """teeth or tusks: you lose courage, and so does the horse"""
        g = self.g; self.hearts -= n; self.hurt_t = 0.0; g.sfx('thunk', 0.6, 0.6); g.sfx('whinny' if self.on else 'fail', 0.4); x, y = self._me(); d = max(0.5, math.hypot(x - b['pos'][0], y - b['pos'][1])); g.vel += Vec3((x - b['pos'][0]) / d, (y - b['pos'][1]) / d, 0) * 6; self.shake = 0.5
        if self.hearts <= 0:
            self.hearts = 5; self.auto = None; self.held = False

            def wake():
                self.h.travel_to(-5.0, self.c.y0 + 27, -40); self.speed = 0.0; self.at = Vec3(-7.5, self.c.y0 + 25, 0); self.on = False; self.lift = 0.0; self._place_horse(); [self._calm(k) for k in self.packs]
                g.ui.toast('Ranger Pike found you and brought you back to the village. Your horse is here too. Rest a moment, then try again.', 5.5)
            g.fade(wake, (0.05, 0.03, 0.03), 0.6)

    shake = next_go = 0.0

    def _calm(self, k):
        pk = self.packs[k]; pk['hunt'] = 0.0; pk['calm'] = 40.0
        for b in self.beasts:
            if b['herd'] is pk['herd'] and b['state'] not in ('down', 'graze'):
                self._flee(b, *self._me(), 5.0)

    def _hearts(self, dt):
        """five small lights over the hints: your courage. Only to be seen when it matters"""
        self.hurt_t += dt; self.danger = max(0.0, self.danger - dt)
        if self.hearts < 5 and self.hurt_t > 7:
            self.hearts += 1; self.hurt_t = 3.0
        if self.pips is None:
            self.pips = DirectFrame(parent=self.g.aspect2d, frameColor=(0.10, 0.06, 0.045, 0.72), frameSize=(-0.17, 0.17, -0.034, 0.034), pos=(0, 0, 0.60)); self.dots = []
            for i in range(5):
                q = DirectFrame(parent=self.pips, frameColor=(1, 1, 1, 1), frameSize=(-0.015, 0.015, -0.015, 0.015), pos=(-0.12 + 0.06 * i, 0, 0)); q.setR(45); self.dots.append(q)
            self.shown = None
        see = self.here() and not self.g.ui.open and (self.danger > 0 or self.hearts < 5); now = (see, self.hearts)
        if now != self.shown:
            self.shown = now; self.pips.show() if see else self.pips.hide()
            for i, q in enumerate(self.dots):
                q['frameColor'] = (0.92, 0.42, 0.30, 1) if i < self.hearts else (0.30, 0.24, 0.20, 1)

    def update(self, dt, p):
        self.t += dt; px, py = p.x, p.y
        if not self.on:
            self._horse(dt, p)
        self._bow(dt, p); self._fly(dt); self._thanks(dt); self._hearts(dt); safe = self._safe(px, py); beat = int(self.t * 60)
        for k, pk in self.packs.items():
            self._pack(k, pk, dt, px, py, safe)
        for hd in {id(b['herd']): b['herd'] for b in self.beasts}.values():        # herds wander from meadow to meadow
            hd['move'] -= dt
            if hd['move'] <= 0 and hd['kind'] in ('deer', 'horse', 'rabbit', 'boar'):
                hd['move'] = random.uniform(25, 60); hd['at'] = [hd['home'][0] + random.uniform(-20, 20), hd['home'][1] + random.uniform(-18, 18)]
        for i, b in enumerate(self.beasts):
            far = abs(b['pos'][0] - px) + abs(b['pos'][1] - py); b['late'] += dt
            if (i + self.life.beat) % (1 if far < (40 if self.g.save.get('quality') == 'low' else 70) or b['state'] not in ('graze', 'down') and far < 70 else 3 if far < 130 else 10):
                continue
            step, b['late'] = b['late'], 0.0; self._live(b, min(step, 0.4), px, py, p.z, safe, far)
        if self.shake > 0:
            self.shake = max(0.0, self.shake - dt); self.g.camera.setR(self.shake * 3.0 * math.sin(self.t * 30))

    def _pack(self, k, pk, dt, px, py, safe):
        mine = [b for b in self.beasts if b['herd'] is pk['herd'] and b['state'] != 'down']; pk['calm'] = max(0.0, pk['calm'] - dt)
        if pk['hunt'] > 0:
            pk['hunt'] -= dt; near = min((math.hypot(b['pos'][0] - px, b['pos'][1] - py) for b in mine), default=999)
            if near < 40:
                self.danger = 2.0
            if not mine or safe or near > 62 or pk['hunt'] <= 0 or len(mine) <= 1:
                if mine and len(mine) <= 1:
                    self.g.ui.toast('The pack has had enough. The last one turns tail.', 2.6)
                self._calm(k); pk['calm'] = 60.0
        elif pk['calm'] <= 0 and not safe and self.auto is None and any(math.hypot(b['pos'][0] - px, b['pos'][1] - py) < 30 for b in mine):
            self._rouse(k)
        elif mine and random.random() < dt / 45 and pk['calm'] <= 0:                # now and then they run after deer, for you to see. The deer are faster
            prey = min((b for b in self.beasts if b['kind'] == 'deer' and b['state'] != 'down'), key=lambda b: math.hypot(b['pos'][0] - mine[0]['pos'][0], b['pos'][1] - mine[0]['pos'][1]), default=None)
            if prey is not None:
                for b in mine:
                    b['state'] = 'chase'; b['t'] = random.uniform(6, 9); b['prey'] = prey

    def _live(self, b, dt, px, py, pz, safe, far):
        kind = b['kind']; hp, run, walk, r, half, mid, _, shy, _ = KINDS[kind]; f = b['fig']; x, y = b['pos']; st = b['state']; b['t'] -= dt if st != 'down' else -dt; d = math.hypot(px - x, py - y); want, v, quick = None, 0.0, 200.0
        if st == 'down':
            if b['t'] > 7 and not b.get('gone'):
                b['gone'] = True; self.g.particles.burst(self.root, Point3(x, y, self.c.gz(x, y) + 0.4), (1.0, 0.86, 0.5), 26, 1.0, 1.4, 0.12, 0.6); b['node'].hide()
            elif b['t'] > 80 and math.hypot(px - b['herd']['at'][0], py - b['herd']['at'][1]) > 55:
                b.update(gone=False, state='graze', hp=hp, t=2.0, v=0.0); self._put(b); b['node'].show(); f.play('idle', fade=0)
            return
        if st == 'graze':
            near = shy * (1.35 if self.on and abs(self.speed) > 8 else 1.0)
            if kind in ('deer', 'rabbit', 'fox', 'horse') and d < near and not self._safe(x, y):
                self._startle(x, y, 9.0); self._flee(b, px, py)
            elif kind == 'boar' and d < shy and not safe or kind == 'bear' and d < shy * 0.62 and not safe:
                b['state'] = 'charge'; b['t'] = 0.0; b['bit'] = False; self.g.sfx('growl', 0.6, 0.7 if kind == 'bear' else 1.2)
            elif kind == 'bear' and d < shy and not safe:
                want = math.degrees(math.atan2(px - x, -(py - y))); quick = 80.0
                if 'bear' not in self.told:
                    self.told.add('bear'); self.g.sfx('growl', 0.55, 0.65); self.g.ui.toast('The old bear has seen you. Ride back slowly, or aim well: it takes many arrows.', 4.0)
            elif b['t'] <= 0:
                tx, ty = b['tgt']; e = math.hypot(tx - x, ty - y)
                if e < 0.8:
                    a, q = random.uniform(0, math.tau), b['herd']['rad'] * math.sqrt(random.random()); b['tgt'] = [b['herd']['at'][0] + math.cos(a) * q, b['herd']['at'][1] + math.sin(a) * q]; b['t'] = random.uniform(2, 9) if kind != 'rabbit' else random.uniform(0.5, 3)
                else:
                    want = math.degrees(math.atan2(tx - x, -(ty - y))); v = walk * (3.2 if e > 26 else 1.0); quick = 120.0
        elif st == 'flee':
            fx, fy = b['from']; want = math.degrees(math.atan2(x - fx, -(y - fy))) + b.get('wob', 0) + (22 * math.sin(self.t * 5 + b['h']) if kind == 'rabbit' else 0); v = run * b['s']
            if b['t'] <= 0:
                if d < shy * 1.1:
                    b['t'] = 1.5; b['from'] = (px, py)
                else:
                    b['state'] = 'graze'; b['t'] = 1.0; b['tgt'] = [x, y]
        elif st == 'circle':                                        # round you, just out of reach, then in
            a = math.atan2(y - py, x - px) + b['side'] * 0.55; ring = 8.5; want = math.degrees(math.atan2(px + math.cos(a) * ring - x, -(py + math.sin(a) * ring - y))); v = min(run, 5.0 + max(0.0, d - ring) * 1.4)
            if b['t'] <= 0 and d < 14 and (self.t < self.next_go or any(q['state'] == 'lunge' for q in self.beasts)):
                b['t'] = random.uniform(0.2, 0.6)                    # one at a time, with a breath in between: time to aim at the next
            elif b['t'] <= 0 and d < 14:
                self.next_go = self.t + 2.4; b['state'] = 'lunge'; b['t'] = 2.6; self.g.sfx('growl', 0.45, random.uniform(1.0, 1.25))
        elif st == 'lunge':
            want = math.degrees(math.atan2(px - x, -(py - y))); v = run * 1.04; quick = 260.0
            if d < 1.7:
                f.play('bite', start=0, fade=0.1); self.bite(1, b); b['state'] = 'back'; b['t'] = 1.6
            elif b['t'] <= 0:
                b['state'] = 'back'; b['t'] = 1.0
        elif st == 'back':
            want = math.degrees(math.atan2(x - px, -(y - py))); v = run * 0.7
            if b['t'] <= 0:
                b['state'] = 'circle'; b['t'] = random.uniform(1.6, 4.2); b['side'] = random.choice((-1, 1))
        elif st == 'charge':
            self.danger = max(self.danger, 1.5); want = math.degrees(math.atan2(px - x, -(py - y))); v = run; quick = 95.0 if kind == 'boar' else 150.0
            if d < r + 1.5:
                f.play('bite', start=0, fade=0.1); self.bite(2 if kind == 'bear' else 1, b); b['state'] = 'flee' if kind == 'boar' else 'wait'; b['from'] = (px, py); b['t'] = 2.5 if kind == 'boar' else 1.6
            elif b['t'] < -(7 if kind == 'boar' else 14) or safe or d > 48:
                b['state'] = 'graze'; b['t'] = 3.0; b['tgt'] = list(b['herd']['at'])
        elif st == 'wait':
            want = math.degrees(math.atan2(px - x, -(py - y)))
            if b['t'] <= 0:
                b['state'] = 'charge'; b['t'] = 0.0
        elif st == 'chase':
            q = b['prey']; want = math.degrees(math.atan2(q['pos'][0] - x, -(q['pos'][1] - y))); v = run * 0.86; self._flee(q, x, y, 4.0); q['from'] = (x, y)
            if b['t'] <= 0 or q['state'] == 'down':
                b['state'] = 'graze'; b['t'] = 2.0; b['tgt'] = list(b['herd']['at'])
        b['v'] += (v - b['v']) * min(1.0, dt * 4)
        if b.get('round', 0) > 0:                                   # something stood in the way: go round it
            b['round'] -= dt; want = b['h'] if want is None else want + 85 * b['way']; quick = max(quick, 260.0)
        if want is not None and (v > 0 or kind == 'bear'):
            b['h'] = turn(b['h'], want, quick * dt)
        if b['v'] > 0.15:
            h = math.radians(b['h']); nx, ny = x + math.sin(h) * b['v'] * dt, y - math.cos(h) * b['v'] * dt; y0 = self.c.y0; swim = self._wet(nx, ny) and kind != 'bear'; home = self._safe(nx, ny) and not self._safe(x, y)
            if swim or home or abs(nx) > 138 or not y0 + 14 < ny < y0 + 292:
                b['h'] = turn(b['h'], math.degrees(math.atan2(b['herd']['home'][0] - x, -(b['herd']['home'][1] - y))), 420 * dt); b['wob'] = 0; b['from'] = (nx, ny) if st == 'flee' else b.get('from'); nx, ny = x, y
                if swim or home:
                    nx, ny = x + math.sin(math.radians(b['h'])) * b['v'] * dt * 0.6, y - math.cos(math.radians(b['h'])) * b['v'] * dt * 0.6
                    if self._wet(nx, ny) or self._safe(nx, ny) and not self._safe(x, y):
                        nx, ny = x, y
            elif far < 90:
                nx, ny = self.h._solid(nx, ny, self.c.gz(nx, ny)); b['held'] = b.get('held', 0.0) + dt if math.hypot(nx - x, ny - y) < 0.4 * b['v'] * dt else 0.0
                if b['held'] > 0.12:
                    b['way'] = -b.get('way', 1) if b.get('round', 0) > 0 or not b.get('way') else b['way']; b['round'] = 0.8; b['held'] = -0.5
            b['pos'][0], b['pos'][1] = x, y = nx, ny
        n = b['node']; here = (x, y, b['h'], far < 90)
        if b.get('here') != here:                                   # one that grazes on the spot stands as it stood
            b['here'] = here; h = math.radians(b['h']); s = 0.5 * b['s']; z = self.c.gz(x, y); n.setPos(x, y, z); n.setH(b['h'])
            if far < 90:
                n.setP(-math.degrees(math.atan2(self.c.gz(x + math.sin(h) * s, y - math.cos(h) * s) - self.c.gz(x - math.sin(h) * s, y + math.cos(h) * s), 2 * s)))
        if far < 90:
            if f.clip != 'bite' or b['state'] in ('circle', 'flee', 'charge') and b['t'] < (0.6 if st == 'back' else 99):
                f.walk(max(0.3, b['v'] / b['s']), 'run' if b['v'] > 2.6 else 'walk') if b['v'] > 0.25 else f.rest(self.t)
            f.look_at(px, py, pz, dt, 26.0 if kind in ('wolf', 'bear') else 14.0)

    def away(self):
        """you leave the valley or go into a house: the camera is a plain one again"""
        self.held = False; self.draw = 0.0; self.hand.hide(); g = self.g; g.camera.setPosHpr(0, 0, 0, 0, 0, 0); g.camLens.setFov(78); self.fov = 78.0
        if self.pips is not None:
            self.pips.hide(); self.shown = None


def look_up(n, d):
    """turn a stick that stands on z so that it points along d"""
    n.setHpr(0, 0, 0); q = Vec3(d); q.normalize(); n.setHpr(math.degrees(math.atan2(-q.x, q.y)) if abs(q.x) + abs(q.y) > 1e-6 else 0, -math.degrees(math.atan2(math.hypot(q.x, q.y), q.z)), 0)
