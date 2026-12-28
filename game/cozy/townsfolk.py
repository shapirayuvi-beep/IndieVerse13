"""The people of a grown city (stage C2 of the living cities): those with a name, indoors and out, the crowd, the children, the steam tram, the boats and what
happens now and then. Who they are and what they say is data (kettlefolk.py for Kettleton).

Company   the people inside one of the places (townrooms.Place)
Streets   everybody and everything that moves in the new parts of the city; cities.City calls update() every frame
speak()   what somebody says next: a piece of a small story when it is their turn, otherwise a line you have not heard on this visit"""
import math
import random

import numpy as np
from bisect import bisect_right
from panda3d.core import Point3, Vec3

from . import assets3d, folk
from .ahead import breathe

FAR, NEAR = 92.0, 60.0                     # metres: farther away people are neither drawn nor moved; nearer they look at you


# ==================================================================== talking
def person(plan, name): return next((q for q in plan.PEOPLE if q['name'] == name), None)


def place_of(plan, name, talkers=()):
    """in words, where to find somebody"""
    q = person(plan, name)
    if q is None:
        return 'in the old town'
    if q.get('in'):
        return 'at ' + next(p['name'] for p in plan.PLACES if p['key'] == q['in'])
    u, v = q['at']; return 'in ' + next((d['name'] for d in plan.DISTRICTS if d['box'][0] <= u <= d['box'][2] and d['box'][1] <= v < d['box'][3]), 'town')


def piece(plan, done, name, talked):
    """the story piece this person has for you: (thread, step), or None. done: key -> how many steps you have heard"""
    ts = [t for t in plan.THREADS if done.get(t['key'], 0) < len(t['steps']) and t['steps'][done.get(t['key'], 0)][0] == name]
    ts.sort(key=lambda t: -done.get(t['key'], 0))                    # a story you are in the middle of comes first
    return next(((t, done.get(t['key'], 0)) for t in ts if done.get(t['key'], 0) or talked), None)


def next_line(lines, said):
    """the number of a line that has not been said on this visit; when all have been, the round begins again"""
    left = [i for i in range(len(lines)) if i not in said]
    if not left:
        last = said[-1]; said.clear(); left = [i for i in range(len(lines)) if i != last] or [0]
    i = left[0]; said.append(i); return i


def meet(g, name):
    met = g.save.d.setdefault('met', [])
    if name not in met:
        met.append(name); g.save.write()


def speak(g, plan, name, job, lines, where, hall=None):
    """a page with what they say; the button asks for more"""
    met = name in g.save.d.get('met', []); meet(g, name); said = g.__dict__.setdefault('_said', {}).setdefault(name, []); done = g.save.d.setdefault('threads', {}); now = piece(plan, done, name, met); extra = ''; g.__dict__['_talks'] = g.__dict__.get('_talks', 0) + 1
    if now is not None:
        t, k = now; line = t['steps'][k][1]; done[t['key']] = k + 1; g.save.write()
        if k + 1 < len(t['steps']):
            who = t['steps'][k + 1][0]; extra = f"\n\n{t['name']}  ·  {k + 1} of {len(t['steps'])}\nNext: {who}, {place_of(plan, who)}."
        else:
            extra = f"\n\n{t['name']}  ·  the end."; (hall or g.inside).reward('thread-' + t['key'], 40, f"{t['name']}: a story of Kettleton")
    else:
        line = lines[next_line(lines, said)]
    g._last_line = line; btns = [('Tell me more', lambda: speak(g, plan, name, job, lines, where, hall))]
    if g._talks % 4 == 0:                                             # only now and then somebody has a game in mind
        from .data import GAMES
        heard = set(g.save.d.get('heard', [])); gm = random.choice([x for x in GAMES if x[0] not in heard] or GAMES); btns.append(('A game tip?', lambda: g.game_panel(gm[0]), False))
    btns.append(('Goodbye', g.ui.close, False)); g._panel(name, f'{job[:1].upper() + job[1:]}  ·  {where}', body=f'"{line}"{extra}', buttons=btns, kind='home')


class Somebody:
    """a person with a name: busy until you come, then they wave, turn to you and talk with their hands"""
    def __init__(self, parent, q, x, y, z, h):
        self.q, self.x, self.y, self.z, self.h = q, x, y, z, h; kind, which = q['fig']; name = q['name']; self.f = folk.figure(parent, kind, q.get('dye') or folk.dyes(kind, None, None, name), folk.seed_of(name), which, 'who-' + name.replace(' ', '')) or folk.figure(parent, 'critter', folk.dyes('critter', None, None, name), folk.seed_of(name), None, 'who'); self.until = 0.0; self.near = False
        if self.f is None:
            return
        self.f.node.setPos(x, y, z); self.f.node.setH(h); self.f.node.setScale(q.get('size', 1.0)); [self.f.hold(t) for t in (q.get('tools') or '').split()]; self.f.hold('bubble'); self.f.play(q['clip'])

    def talk(self, t):
        if self.f is not None:
            self.f.play('talk', start=0.0); self.until = t + 8.0

    def update(self, dt, t, p):
        if self.f is None:
            return
        f, n = self.f, self.f.node; d = math.hypot(p.x - self.x, p.y - self.y); level = abs(p.z - self.z) < 2.6; sits = self.q['clip'] == 'sit'
        if d < 5 and level and not self.near:
            self.near = True
            if not sits:
                f.play('wave', start=0.0); self.until = t + 1.9
        elif d > 8:
            self.near = False
        want = math.degrees(math.atan2(p.x - self.x, -(p.y - self.y))) if self.near and not sits else self.h; n.setH(n.getH() + ((want - n.getH() + 180) % 360 - 180) * min(1.0, dt * 4))
        if t > self.until:
            f.play(self.q['clip']) if sits or not self.near else f.rest(t)
        f.look_at(p.x, p.y, p.z, dt)


class Company:
    """the people inside a place. room: townrooms.Place"""
    def __init__(self, room):
        self.room, self.plan = room, room.outer.city.big.p; self.who = []
        for q in self.plan.PEOPLE:
            if q.get('in') == room.key:
                x, y, h = q['spot']; s = Somebody(room.node, q, x, y, room.ground(x, y, 0.4) if hasattr(room, '_gp') else 0.0, h)
                self.who.append(s); room.circles.append((x, y, 0.38)); room.items.append((Point3(x, y, 1.4), f"Talk to {q['name']}, {q['job']}", ('mg', 'folk', q['name']), 1.7))

    def arrive(self):
        for s in self.who:
            s.near = False; s.until = 0.0

    def talk(self, name):
        s = next(q for q in self.who if q.q['name'] == name); s.talk(self.room.t); speak(self.room.g, self.plan, name, s.q['job'], s.q['lines'], self.room.name, self.room)

    def update(self, dt, p):
        for s in self.who:
            s.update(dt, self.room.t, p)


# ==================================================================== lines people walk along
class Path:
    """a line of points measured by its length"""
    def __init__(self, pts):
        self.P = np.array(pts, float); d = np.hypot(*(self.P[1:] - self.P[:-1]).T); self.s = np.concatenate([[0], np.cumsum(d)]); self.long = float(self.s[-1]); self.S, self.Q = self.s.tolist(), self.P.tolist()          # plain numbers: many people ask in every picture

    def at(self, s):
        """x, y and the direction there"""
        s = max(0.0, min(self.long, s)); i = min(len(self.S) - 2, bisect_right(self.S, s) - 1); L = max(1e-6, self.S[i + 1] - self.S[i]); f = (s - self.S[i]) / L; a, b = self.Q[i], self.Q[i + 1]
        return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, (b[0] - a[0]) / L, (b[1] - a[1]) / L


KINDS = (('critter', None), ('maker', None), ('traveller', None))


class Streets:
    """the life of the new districts"""
    def __init__(self, city):
        self.c, self.h, self.g, self.big, self.plan = city, city.h, city.h.g, city.big, city.big.p; self.t = 0.0; self.rng = R = np.random.default_rng(77); self.y0 = city.y0; self.walkers, self.people, self.scenes, self.kids, self.errands, self.beasts = [], [], [], [], [], []; P = self.plan; self.greet = 3.0; self.n = self.frame = 0
        for q in P.PEOPLE:
            if 'at' in q:
                u, v = q['at']; y = self.y0 + v; z = self.big.gz(u, y); s = Somebody(city.node, q, u, y, z, q['face']); self.people.append(s); city.items.append((Point3(u, y, z + 1.4), f"Talk to {q['name']}, {q['job']}", ('mg', 'life', 'folk', q['name']), 2.0)); city.circles.append((u, y, 0.42)); breathe()
        for i, (u, v, face, fig, tools, clip) in enumerate(P.SCENES):
            y = self.y0 + v; f = self._figure(fig, i); f.node.setPos(u, y, self.big.gz(u, y)); f.node.setH(face); [f.hold(t) for t in tools.split()]; f.play(clip); self.scenes.append(dict(f=f, x=u, y=y, h=face, clip=clip)); city.circles.append((u, y, 0.36))
        for k, w in enumerate(P.WALKS):
            path = Path([(u, self.y0 + v) for u, v in w['p']]); deck = any(v == 256 for _, v in w['p'])
            for i in range(w['n']):
                f = self._figure(KINDS[(i + k) % 3], 100 + 13 * k + i); tool = ('basket', None, None, 'book', None, 'cup')[(i + 2 * k) % 6]; f.hold(tool) if tool else None
                self.walkers.append(dict(f=f, path=path, s=float(R.uniform(0, path.long)), dir=1 if i % 2 else -1, side=w['side'] * (0.75 + 0.5 * R.random()), speed=float(R.uniform(0.85, 1.45)), pause=0.0, deck=deck, on=True, off=0.0))
        for k, (u, v, r, n) in enumerate(P.CHILDREN):
            for i in range(n):
                f = self._figure((('critter', 'maker')[i % 2], (('mouse', 'rabbit', 'fox')[i % 3], ('squirrel', 'frog', 'cat')[i % 3])[i % 2]), 300 + 9 * k + i); f.node.setScale(0.66 + 0.05 * (i % 3)); self.kids.append(dict(f=f, x=u, y=self.y0 + v, r=r, a=i * 0.55, k=k, i=i))
        for i, (key, d) in enumerate(self.big.doors.items()):
            f = self._figure(KINDS[i % 3], 400 + i); f.hold('basket') if i % 2 else None; s = 1 if i % 2 else -1; ox, oy = math.cos(math.radians(d['deg'])) * s, math.sin(math.radians(d['deg'])) * s; x, y = d['x'], d['y']
            self.errands.append(dict(f=f, path=Path([(x + d['fx'] * 0.2, y + d['fy'] * 0.2), (x + d['fx'] * 2.2, y + d['fy'] * 2.2), (x + d['fx'] * 2.8 + ox * 6, y + d['fy'] * 2.8 + oy * 6)]), s=6.0, dir=-1, wait=float(R.uniform(0, 14)), speed=1.15))
        for kind, u, v, r, n in (('pigeon', -132.5, 169, 2.4, 6), ('pigeon', 128, 158, 2.6, 5), ('rabbit', -150, 30, 5, 3), ('cat', 60, 253, 3, 2), ('cat', -20, 288, 3, 1), ('pigeon', 2, 352, 3, 4)):
            for i in range(n):
                f = folk.figure(city.node, kind, ((.5 + .1 * (i % 3), .46, .42), (.7, .64, .56)), i * 17 + n, None, f'beast-{kind}{u}{i}')
                if f is not None:
                    x, y = u + R.uniform(-r, r), self.y0 + v + R.uniform(-r, r); f.node.setPos(x, y, self.big.gz(x, y)); self.beasts.append(dict(f=f, kind=kind, home=(u, self.y0 + v, r), x=x, y=y, to=(x, y), wait=float(R.uniform(0, 5)), fly=0.0))
            breathe()
        self.tram = Tram(self); self.boats = [Boat(self, 'ket_punt', 266 + 4.4, 1.1, True)]; self.flour = Boat(self, 'ket_boat', 270.0, 3.4, False); self.news = Events(self)

    def _figure(self, fig, i):
        """somebody without a name"""
        kind, which = fig; nm = f'resident{i}'; f = folk.figure(self.c.node, kind, folk.dyes(kind, None, None, nm), folk.seed_of(nm), which, nm) or folk.figure(self.c.node, 'critter', folk.dyes('critter', None, None, nm), folk.seed_of(nm), None, nm); self.n += 1; breathe(); return f

    def followed(self):
        """nodes that move by themselves, for hidden.Hidden: node, height, half width"""
        out = [(s.f.node, 2.4, 1.6) for s in self.people] + [(q['f'].node, 2.4, 1.6) for w in (self.walkers, self.scenes, self.kids, self.errands, self.beasts) for q in w]; return out + [(self.tram.n, 3.6, 4.2)] + [(b.n, 1.0, 5.2) for b in (*self.boats, self.flour)]

    def count(self):
        """how many are out at once in the whole city, the old town included"""
        L = self.c.life; return len(L.walkers) + len(L.strollers) + len(L.idlers) + len(L.talkers) + len(self.people) + len(self.walkers) + len(self.scenes) + len(self.kids) + len(self.errands)

    def high(self, x, y, deck):
        """how high somebody walks there: the ground, or the back of a bridge"""
        v = y - self.y0
        return max(self.big.deck(v - 256) + 0.02, self.big.gz(x, y)) if deck and 256 <= v <= 280 else self.big.gz(x, y)

    def talk(self, name):
        s = next(q for q in self.people if q.q['name'] == name); s.talk(self.t); speak(self.g, self.plan, name, s.q['job'], s.q['lines'], self.where(s.x, s.y), self.h)

    def where(self, x, y):
        d = self.big.district(x, y); return d['name'] if d else self.c.name

    def call(self, node, x, y):
        """a short word to somebody passing by"""
        d = self.big.district(x, y); self.c.life._say(node, random.choice(self.plan.CALLS[d['key'] if d else 'square'])); self.greet = random.uniform(5.0, 9.0)

    # ------------------------------------------------ every frame
    def update(self, dt, p):
        self.t += dt; t = self.t; px, py = p.x, p.y; self.greet -= dt; hurry = 1.45 if self.news.now == 'shower' else 1.0
        for s in self.people:
            if abs(s.x - px) < NEAR and abs(s.y - py) < NEAR:
                s.update(dt, t, p)
        for q in self.scenes:
            if abs(q['x'] - px) < NEAR and abs(q['y'] - py) < NEAR:
                f = q['f']; d = math.hypot(q['x'] - px, q['y'] - py); f.look_at(px, py, p.z, dt, 5.0)
                if q['clip'] == 'idle':
                    f.rest(t)
                if d < 4 and self.greet < 0:
                    self.call(f.node, px, py)
        self.frame += 1
        for i, w in enumerate(self.walkers):                            # those farther off take their steps every third frame, those out of sight every twelfth
            w['late'] = w.get('late', 0.0) + dt; far = abs(w.get('x', px) - px) + abs(w.get('y', py) - py)
            if far > 34 and (self.frame + i) % (3 if w['on'] else 12):
                continue
            dt_, w['late'] = w['late'], 0.0; self._walker(w, dt_, p, hurry)
        for q in self.kids:                                             # a ring of children who run after each other, now this way, now that
            if abs(q['x'] - px) < NEAR and abs(q['y'] - py) < NEAR:
                turn = 1 if int(t / 17 + q['k']) % 2 else -1; q['a'] += turn * dt * 2.5 / q['r']; r = q['r'] + 0.5 * math.sin(t * 0.9 + q['i'] * 2.1); x, y = q['x'] + math.cos(q['a']) * r, q['y'] + math.sin(q['a']) * r; n = q['f'].node; n.setPos(x, y, self.big.gz(x, y)); n.setH(math.degrees(q['a']) + (180 if turn > 0 else 0)); q['f'].walk(2.5, 'run')
        for q in self.errands:
            f, n = q['f'], q['f'].node; far = abs(q['path'].P[0, 0] - px) > NEAR or abs(q['path'].P[0, 1] - py) > NEAR
            if q['wait'] > 0:
                q['wait'] -= dt
                if q['wait'] <= 0 and q['s'] <= 0.01:
                    n.unstash()
                elif q['s'] > 0.01 and not far:
                    f.rest(t); f.look_at(px, py, p.z, dt)
                continue
            q['s'] += q['dir'] * q['speed'] * dt; x, y, dx, dy = q['path'].at(q['s'])
            if q['s'] <= 0:                                             # through the door, and out again after a while
                q['s'], q['dir'], q['wait'] = 0.0, 1, random.uniform(7, 20); n.stash(); continue
            if q['s'] >= q['path'].long:
                q['s'], q['dir'], q['wait'] = q['path'].long, -1, random.uniform(4, 14)
            if not far:
                n.setPos(x, y, self.big.gz(x, y)); n.setH(math.degrees(math.atan2(dx * q['dir'], -dy * q['dir']))); f.walk(q['speed'])
        for b in self.beasts:
            self._beast(b, dt, p)
        self.tram.update(dt, p); [b.update(dt) for b in self.boats]; self.flour.update(dt); self.news.update(dt, p)

    def _walker(self, w, dt, p, hurry):
        """somebody on their way along a street"""
        f, n, t, px, py = w['f'], w['f'].node, self.t, p.x, p.y
        if w['pause'] > 0:
            w['pause'] -= dt
        else:
            w['s'] += w['dir'] * w['speed'] * hurry * dt
            if w['s'] < 0 or w['s'] > w['path'].long:
                w['s'] = min(w['path'].long, max(0.0, w['s'])); w['dir'] *= -1; w['pause'] = random.uniform(1, 5)
            elif random.random() < dt * 0.02:
                w['pause'] = random.uniform(2, 6)
        x, y, dx, dy = w['path'].at(w['s']); w['x'], w['y'] = x, y; near = abs(x - px) < FAR and abs(y - py) < FAR
        if near != w['on']:
            w['on'] = near; n.unstash() if near else n.stash()
        if not near:
            return
        side = w['side'] * w['dir']; want = 0.0; x, y = x + dy * side, y - dx * side; d = math.hypot(px - x, py - y)
        if d < 2.2 and abs(p.z - n.getZ()) < 2:                                       # room for you
            want = (1 if (px - x) * dy - (py - y) * dx < 0 else -1) * (2.2 - d) * 0.8
            if self.greet < 0:
                self.call(n, px, py)
        w['off'] += (want - w['off']) * min(1.0, dt * 4); x, y = x + dy * w['off'], y - dx * w['off']; n.setPos(x, y, self.high(x, y, w['deck'])); n.setH(n.getH() + ((math.degrees(math.atan2(dx * w['dir'], -dy * w['dir'])) - n.getH() + 180) % 360 - 180) * min(1.0, dt * 6))
        if w['pause'] > 0:
            f.rest(t); f.look_at(px, py, p.z, dt)
        else:
            f.walk(w['speed'] * hurry); f.look_at(px, py, p.z, dt, 5.0) if d < 14 else None

    def _beast(self, b, dt, p):
        f, n = b['f'], b['f'].node
        if abs(b['x'] - p.x) > NEAR or abs(b['y'] - p.y) > NEAR:
            return
        close = math.hypot(b['x'] - p.x, b['y'] - p.y) < (2.4 if b['kind'] == 'pigeon' else 1.6 if b['kind'] == 'rabbit' else 0); u, v, r = b['home']
        if close and b['fly'] <= 0:
            a = math.atan2(b['y'] - p.y, b['x'] - p.x) + random.uniform(-.6, .6); b['to'] = (b['x'] + math.cos(a) * 5, b['y'] + math.sin(a) * 5); b['fly'] = 1.6; b['wait'] = 0
        b['fly'] = max(0.0, b['fly'] - dt); b['wait'] -= dt; dx, dy = b['to'][0] - b['x'], b['to'][1] - b['y']; d = math.hypot(dx, dy); up = math.sin(min(1.0, b['fly'] / 1.6) * math.pi) * 1.5 if b['kind'] == 'pigeon' else 0.0
        if d > 0.08 and b['wait'] <= 0:
            s = min(d, (3.6 if b['fly'] > 0 else 0.5) * dt); b['x'] += dx / d * s; b['y'] += dy / d * s; n.setH(math.degrees(math.atan2(dx, -dy))); f.play('fly') if up > 0.05 else f.walk(3.0 if b['fly'] > 0 else 0.5, 'run' if b['fly'] > 0 and b['kind'] != 'pigeon' else 'walk')
        elif b['wait'] <= 0:
            a = random.uniform(0, math.tau); q = r * math.sqrt(random.random()); b['to'] = (u + math.cos(a) * q, v + math.sin(a) * q); b['wait'] = random.uniform(2, 7)
        else:
            f.play('peck') if b['kind'] == 'pigeon' and int(self.t / 2 + b['x']) % 2 else f.rest(self.t)
        n.setPos(b['x'], b['y'], self.big.gz(b['x'], b['y']) + up)


class Tram:
    """the little steam tram: five stops, there and back. She waits for anybody who stands on the rails, and you can ride along"""
    FAST, WAIT, SEAT = 5.2, 11.0, (1.5, 0.0, 2.5)          # on the bench on her roof, where you see the whole town

    def __init__(self, st):
        self.st, T = st, st.plan.TRAM; self.path = Path([(u, st.y0 + v) for u, v in T['p']]); self.stops = [(n, f * self.path.long) for n, f in T['stops']]; self.at = 1; self.s = self.stops[1][1] - 0.5; self.dir = 1; self.v = 0.0; self.wait = self.WAIT; self.riding = False; self.rung = 0.0
        self.n = st.c.node.attachNewNode('tram'); assets3d.place(self.n, 'ket_tram', (0, 0, 0)); self.on, self.off = Point3(0, 0, -99), Point3(0, 0, -99); st.c.items += [(self.on, 'Ride on the roof of the little tram', ('mg', 'life', 'tram'), 3.0), (self.off, 'Get off the tram', ('mg', 'life', 'tram'), 2.4)]; self._put()

    def _put(self):
        a, b = self.path.at(self.s - 1.9), self.path.at(self.s + 1.9); x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; self.deg = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); self.x, self.y = x, y; self.n.setPos(x, y, 0.1); self.n.setH(self.deg)

    def local(self, x, y):
        a = math.radians(self.deg); dx, dy = x - self.x, y - self.y; return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)

    def ride(self):
        g = self.st.g
        if self.riding:
            self.riding = False; a = math.radians(self.deg); s = -1 if abs(self.x) > 104 and self.x * math.sin(a) > 0 or abs(self.x) <= 104 else 1; g.vel = Vec3(0); self.st.h.travel_to(self.x + math.sin(a) * 2.5 * s, self.y - math.cos(a) * 2.5 * s, g.body.getH()); g.ui.toast('Digby lifts his cap. Mind the step!', 2.2)
        else:
            self.riding = True; g.sfx('trambell', 0.5); g.ui.toast('You sit on the roof bench. Look round as you like, press E to get off.', 3.6); g.save.d['rode'] = True

    def update(self, dt, p):
        g = self.st.g; near = abs(p.x - self.x) < 60 and abs(p.y - self.y) < 60; u, w = self.local(p.x, p.y); target = self.stops[self.at][1]; left = (target - self.s) * self.dir; self.rung -= dt
        ahead = not self.riding and abs(w) < 1.9 and 0 < u * self.dir < 9.5 and abs(p.z) < 1.5; want = 0.0
        if self.wait > 0:
            self.wait -= dt
            if self.wait <= 0:
                self.at += self.dir
                if not 0 <= self.at < len(self.stops):
                    self.dir *= -1; self.at += 2 * self.dir
                if near:
                    g.sfx('trambell', 0.4)
        elif left < 0.12:
            self.wait = self.WAIT; self.v = 0.0
            if self.riding:
                g.ui.toast(f'{self.stops[self.at][0]}!', 2.6)
        else:
            want = 0.0 if ahead else min(self.FAST, 0.35 + left * 0.7)
            if ahead and self.rung < 0:
                g.sfx('trambell', 0.5); self.rung = 3.2
        self.v += (want - self.v) * min(1.0, dt * (4.5 if want < self.v else 1.0)); self.s += self.dir * self.v * dt; self._put()
        if near and random.random() < dt * (2.5 + 5 * self.v):
            a = math.radians(self.deg); q = 2.75; g.particles.spark(self.st.c.node, Vec3(self.x + math.cos(a) * q, self.y + math.sin(a) * q, 3.5), Vec3(random.gauss(0, .15), random.gauss(0, .15), random.uniform(.7, 1.2)), (0.94, 0.92, 0.90), 2.4, 0.3, 0, 0.3, 0.35)
        if self.riding:
            from .game import EYE
            a = math.radians(self.deg); sx, sy, sz = self.SEAT; g.body.setPos(self.st.h.root, Point3(self.x + math.cos(a) * sx - math.sin(a) * sy, self.y + math.sin(a) * sx + math.cos(a) * sy, sz + EYE)); g.vel = Vec3(0); g.vz = 0.0; self.off.set(self.x + math.cos(a) * sx, self.y + math.sin(a) * sx, sz + 1.4); self.on.set(0, 0, -99)
        else:
            self.off.set(0, 0, -99); self.on.set(self.x, self.y, 1.4) if self.v < 1.2 else self.on.set(0, 0, -99)
            if abs(u) < 3.85 and abs(w) < 1.6 and p.z < 2.5:                          # her side is solid
                k = (1.6 - abs(w)) * (1 if w >= 0 else -1); a = math.radians(self.deg); g.body.setPos(g.body.getPos() + Vec3(-math.sin(a) * k, math.cos(a) * k, 0))


class Boat:
    """a boat on the river: one drifts up and down all day, the flour boat comes only now and then"""
    def __init__(self, st, model, v, speed, always):
        self.st, self.speed, self.always = st, speed, always; self.n = st.c.node.attachNewNode('boat'); assets3d.place(self.n, model, (0, 0, 0)); self.u, self.v, self.dir = -150.0, v, 1; self.go = always; self.hold = 0.0; self.z = -3.02 if model == 'ket_punt' else -3.2; self.n.setPos(self.u, st.y0 + v, self.z)
        if always:
            f = st._figure(('traveller', 'otter'), 900); f.node.reparentTo(self.n); f.node.setPos(-0.6, 0, 0.18); f.node.setH(90); f.hold('rod'); f.play('hold'); self.rower = f
        else:
            self.u = 186.0; self.dir = -1; self.n.stash()

    def call(self): self.go, self.u, self.dir, self.hold = True, 176.0, -1, 0.0; self.n.unstash()

    def update(self, dt):
        if not self.go:
            return
        if self.hold > 0:
            self.hold -= dt
            if self.hold <= 0:
                self.dir = 1
        else:
            self.u += self.dir * self.speed * dt
            if self.always and abs(self.u) > 168:
                self.dir = -1 if self.u > 0 else 1
            elif not self.always and self.dir < 0 and self.u < 34:
                self.hold = 24.0
            elif not self.always and self.u > 178:
                self.go = False; self.n.stash(); return
        t = self.st.t; h = self.n.getH(); want = 0 if self.dir > 0 else 180; self.n.setPos(self.u, self.st.y0 + self.v + (0 if self.always else 0.6 * math.sin(self.u * 0.05)), self.z + 0.04 * math.sin(t * 1.1)); self.n.setH(h + ((want - h + 180) % 360 - 180) * min(1.0, dt * 0.8)); self.n.setR(1.5 * math.sin(t * 0.9)); self.n.setP(1.2 * math.sin(t * 0.7 + 1))


class Events:
    """something happens every few minutes: the market bell, a parade, a warm shower, the flour boat"""
    def __init__(self, st): self.rain = None; self.st, self.now, self.left, self.wait, self.k, self.band, self.old = st, None, 0.0, 70.0, 0, [], []

    def start(self, key):
        st, g = self.st, self.st.g; e = next(q for q in st.plan.EVENTS if q['key'] == key); self.now, self.left, self.clock = key, e['long'], 0.0
        g.ui.toast(e['words'], 3.6)
        if key == 'boat':
            g.sfx('tramwhistle', 0.35, 0.6); st.flour.call()
        elif key == 'bell':
            self.rings = 3
        elif key == 'parade':
            if not self.band:
                for i in range(12):
                    kind, which = (('maker', 'frog'), ('critter', 'fox'), ('maker', 'cat'), ('traveller', 'badger'), ('maker', 'pig'), ('critter', 'rabbit'), ('maker', 'goose'), ('critter', 'mouse'), ('maker', 'squirrel'), ('traveller', 'ram'), ('maker', 'hog'), ('critter', 'bear'))[i]; f = st._figure((kind, which), 700 + i); f.hold(('lute', 'horn', None, 'crook')[i % 4]) if i % 4 != 2 else None; f.node.setScale(0.7 if i in (7, 8) else 1.0); self.band.append(f)
                    if st.c.hidden is not None:
                        st.c.hidden.follow(f.node)
            self.path = Path([(5.2, st.y0 + 206), (5.2, st.y0 + 112)]); [f.node.unstash() for f in self.band]

    DEEP = 9.0

    def _drops(self):
        """six hundred threads of rain round the player, twice one above the other: the whole of it slides down and starts again unseen"""
        from panda3d.core import LineSegs, TransparencyAttrib
        from . import look
        ls = LineSegs('rain'); ls.setThickness(1.4); R = random.Random(5)
        for _ in range(600):
            a, r = R.uniform(0, 6.283), 1.2 + 15 * R.random() ** 0.7; x, y, z, n = r * math.cos(a), r * math.sin(a), R.uniform(0, self.DEEP), R.uniform(0.25, 0.55)
            for up in (0, self.DEEP):
                ls.setColor(0.80, 0.84, 0.92, 0.0); ls.moveTo(x, y, z + up + n); ls.setColor(0.80, 0.84, 0.92, 0.75); ls.drawTo(x + 0.02, y, z + up)
        n = self.st.c.node.attachNewNode(ls.create()); look.unlit(n); n.setTransparency(TransparencyAttrib.M_alpha); n.setDepthWrite(False); n.setBin('fixed', 18); return n

    def stop(self):
        if self.rain is not None:
            self.rain.stash()
        [f.node.stash() for f in self.band]; self.now = None; a, b = self.st.plan.EVERY; self.wait = random.uniform(a, b)

    def update(self, dt, p):
        st, g = self.st, self.st.g
        if self.now is None:
            self.wait -= dt
            if self.wait <= 0 and not g.ui.open and g.mode == 'home':
                keys = [q['key'] for q in st.plan.EVENTS]; self.start(keys[self.k % len(keys)]); self.k += 1
            return
        self.left -= dt; self.clock += dt
        if self.now == 'bell' and self.rings > 0 and self.clock > (3 - self.rings) * 2.2:
            self.rings -= 1; g.sfx('clockbell', 0.5)
        elif self.now == 'shower':
            k = min(1.0, self.clock / 4, self.left / 6)
            if self.rain is None:
                self.rain = self._drops()
            self.rain.unstash(); self.rain.setPos(p.x, p.y, p.z - 3.0 - self.clock * 8.5 % self.DEEP); self.rain.setAlphaScale(max(0.0, k))
        elif self.now == 'parade':
            for i, f in enumerate(self.band):
                s = self.clock * 1.25 - (i // 2) * 1.7; x, y, dx, dy = self.path.at(s); go = 0 < s < self.path.long; f.node.setPos(x + (0.75 if i % 2 else -0.75), y, 0.0); f.node.setH(math.degrees(math.atan2(dx, -dy))); f.walk(1.25) if go else f.play(('play', 'wave', 'talk')[i % 3])
                if go and abs(x - p.x) < 40 and abs(y - p.y) < 40 and random.random() < dt * 0.8:
                    g.particles.spark(st.c.node, Point3(x, y, 2.2), Vec3(random.gauss(0, .5), random.gauss(0, .5), random.uniform(.8, 1.6)), random.choice(((1.0, .75, .4), (.95, .5, .5), (.6, .8, .7))), 2.2, 0.08, -1.2, 0.0)
            if self.clock % 8 < dt and abs(p.x) < 50 and abs(self.path.at(self.clock)[1] - p.y) < 60:
                g.sfx('tune', 0.35)
        if self.left <= 0:
            self.stop()
