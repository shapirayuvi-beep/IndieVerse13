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
            extra = f"\n\n{t['name']}  ·  the end."; (hall or g.inside).reward('thread-' + t['key'], 40, f"{t['name']}: a story of {getattr(plan, 'TOWN', 'Kettleton')}")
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
# who fills the streets, unless the plan has a CAST of its own: those who walk, what they carry, the children (kind, which)
CAST = dict(walk=KINDS, tools=('basket', None, None, 'book', None, 'cup'), door='basket', kids=(('critter', 'mouse'), ('maker', 'frog'), ('critter', 'fox'), ('maker', 'squirrel'), ('critter', 'rabbit'), ('maker', 'cat')))


class Streets:
    """the life of the new districts"""
    def __init__(self, city):
        self.c, self.h, self.g, self.big, self.plan = city, city.h, city.h.g, city.big, city.big.p; self.t = 0.0; self.few = city.g.save.get('quality') == 'low'; self.rng = R = np.random.default_rng(77); self.y0 = city.y0; self.walkers, self.people, self.scenes, self.kids, self.errands, self.beasts = [], [], [], [], [], []; P = self.plan; C = dict(CAST, **getattr(P, 'CAST', {})); self.greet = 3.0; self.n = self.frame = 0
        for q in P.PEOPLE:
            if 'at' in q:
                u, v = q['at']; y = self.y0 + v; z = self.big.gz(u, y); s = Somebody(city.node, q, u, y, z, q['face']); self.people.append(s); city.items.append((Point3(u, y, z + 1.4), f"Talk to {q['name']}, {q['job']}", ('mg', 'life', 'folk', q['name']), 2.0)); city.circles.append((u, y, 0.42)); breathe()
        for i, (u, v, face, fig, tools, clip) in enumerate(P.SCENES):
            y = self.y0 + v; f = self._figure(fig, i); f.node.setPos(u, y, self.big.gz(u, y)); f.node.setH(face); [f.hold(t) for t in tools.split()]; f.play(clip); self.scenes.append(dict(f=f, x=u, y=y, h=face, clip=clip)); city.circles.append((u, y, 0.36))
        for k, w in enumerate(P.WALKS):
            path = Path([(u, self.y0 + v) for u, v in w['p']]); deck = w.get('deck', any(q[1] == 256 for q in w['p']))
            for i in range(w['n']):
                f = self._figure(C['walk'][(i + k) % len(C['walk'])], 100 + 13 * k + i); tool = C['tools'][(i + 2 * k) % len(C['tools'])]; f.hold(tool) if tool else None
                self.walkers.append(dict(f=f, path=path, s=float(R.uniform(0, path.long)), dir=1 if i % 2 else -1, side=w['side'] * (0.75 + 0.5 * R.random()), speed=float(R.uniform(0.85, 1.45)), pause=0.0, deck=deck, on=True, off=0.0))
        for k, (u, v, r, n) in enumerate(P.CHILDREN):
            for i in range(n):
                f = self._figure(C['kids'][i % len(C['kids'])], 300 + 9 * k + i); f.node.setScale(0.66 + 0.05 * (i % 3)); self.kids.append(dict(f=f, x=u, y=self.y0 + v, r=r, a=i * 0.55, k=k, i=i))
        for i, (key, d) in enumerate(self.big.doors.items()):
            f = self._figure(C['walk'][i % len(C['walk'])], 400 + i); f.hold(C['door']) if i % 2 and C['door'] else None; s = 1 if i % 2 else -1; ox, oy = math.cos(math.radians(d['deg'])) * s, math.sin(math.radians(d['deg'])) * s; x, y = d['x'], d['y']
            self.errands.append(dict(f=f, path=Path([(x + d['fx'] * 0.2, y + d['fy'] * 0.2), (x + d['fx'] * 2.2, y + d['fy'] * 2.2), (x + d['fx'] * 2.8 + ox * 6, y + d['fy'] * 2.8 + oy * 6)]), s=6.0, dir=-1, wait=float(R.uniform(0, 14)), speed=1.15))
        for kind, u, v, r, n, *dye in P.BEASTS:
            for i in range(n):
                f = folk.figure(city.node, kind, dye[0] if dye else ((.5 + .1 * (i % 3), .46, .42), (.7, .64, .56)), i * 17 + n, None, f'beast-{kind}{u}{i}')
                if f is not None:
                    x, y = u + R.uniform(-r, r), self.y0 + v + R.uniform(-r, r); f.node.setPos(x, y, self.big.gz(x, y)); self.beasts.append(dict(f=f, kind=kind, home=(u, self.y0 + v, r), x=x, y=y, to=(x, y), wait=float(R.uniform(0, 5)), fly=0.0))
            breathe()
        self.tram = Tram(self, P.RIDE); self.boats = [Boat(self, b, i) for i, b in enumerate(P.BOATS)]; self.news = Events(self)

    def _figure(self, fig, i):
        """somebody without a name"""
        kind, which = fig; nm = f'resident{i}'; f = folk.figure(self.c.node, kind, folk.dyes(kind, None, None, nm), folk.seed_of(nm), which, nm) or folk.figure(self.c.node, 'critter', folk.dyes('critter', None, None, nm), folk.seed_of(nm), None, nm); self.n += 1; breathe(); return f

    def followed(self):
        """nodes that move by themselves, for hidden.Hidden: node, height, half width"""
        out = [(s.f.node, 2.4, 1.6) for s in self.people] + [(q['f'].node, 2.4, 1.6) for w in (self.walkers, self.scenes, self.kids, self.errands, self.beasts) for q in w]; return out + [(self.tram.n, 3.6, 4.2)] + [(b.n, 2.0, 5.2) for b in self.boats]

    def count(self):
        """how many are out at once in the whole city, the old town included"""
        L = self.c.life; return len(L.walkers) + len(L.strollers) + len(L.idlers) + len(L.talkers) + len(self.people) + len(self.walkers) + len(self.scenes) + len(self.kids) + len(self.errands)

    def high(self, x, y, deck):
        """how high somebody walks there: the ground, or the back of a bridge"""
        v = y - self.y0
        z = self.big.over(x, y) if deck else None; return self.big.gz(x, y) if z is None else max(z, self.big.gz(x, y))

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
        self.frame += 1; gone = self.c.hidden.gone if self.c.hidden is not None else ()
        def due(w, i, x, y, n):                                        # the time since their last turn, or 0: near you every picture, farther off every third, behind a house every twelfth
            w['late'] = w.get('late', 0.0) + dt; far = abs(x - px) + abs(y - py)
            if far > 34 and (self.frame + i) % (12 if n in gone else 3):
                return 0.0
            late, w['late'] = w['late'], 0.0; return late
        for i, s in enumerate(self.people):
            if abs(s.x - px) < NEAR and abs(s.y - py) < NEAR and (late := due(s.__dict__, i, s.x, s.y, s.f.node if s.f is not None else None)):
                s.update(late, t, p)
        for i, q in enumerate(self.scenes):
            if abs(q['x'] - px) < NEAR and abs(q['y'] - py) < NEAR and due(q, i, q['x'], q['y'], q['f'].node):
                f = q['f']; d = math.hypot(q['x'] - px, q['y'] - py); f.look_at(px, py, p.z, dt, 5.0)
                if q['clip'] == 'idle':
                    f.rest(t)
                if d < 4 and self.greet < 0:
                    self.call(f.node, px, py)
        for i, w in enumerate(self.walkers):                            # those farther off take their steps every third frame, those out of sight every twelfth
            w['late'] = w.get('late', 0.0) + dt; far = abs(w.get('x', px) - px) + abs(w.get('y', py) - py)
            if far > 34 and (self.frame + i) % (3 if w['on'] and w['f'].node not in gone else 12):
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
        for i, b in enumerate(self.beasts):
            if abs(b['x'] - px) < NEAR and abs(b['y'] - py) < NEAR and (late := due(b, i, b['x'], b['y'], b['f'].node)):
                self._beast(b, late, p)
        self.tram.update(dt, p); [b.update(dt) for b in self.boats]; self.news.update(dt, p)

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
        x, y, dx, dy = w['path'].at(w['s']); w['x'], w['y'] = x, y; far_ = 72.0 if self.few else FAR; near = abs(x - px) < far_ and abs(y - py) < far_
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
    """what carries you through the city: a little steam tram, a lamplighter's cart, a tram of light. There and back between its stops; it waits for anybody who stands
    in its way, and you can ride along. All it is comes from the plan (RIDE)"""
    FAST, WAIT, SEAT = 5.2, 11.0, (1.5, 0.0, 2.5)          # on the bench on her roof, where you see the whole town

    def __init__(self, st, T):
        self.st, self.T = st, T; self.FAST, self.WAIT, self.SEAT, self.half, self.lift = T.get('fast', self.FAST), T.get('wait', self.WAIT), T.get('seat', self.SEAT), T.get('half', (3.85, 1.6)), T.get('lift', 0.1); self.path = Path([(u, st.y0 + v) for u, v in T['p']]); self.stops = [(n, f * self.path.long) for n, f in T['stops']]; self.at = 1; self.s = self.stops[1][1] - 0.5; self.dir = 1; self.v = 0.0; self.wait = self.WAIT; self.riding = False; self.rung = 0.0
        self.n = st.c.node.attachNewNode('tram'); body = self.n.attachNewNode('body'); assets3d.place(body, T['model'], (0, 0, 0)); self.body = body; [folk_on(st, self.n, *q) for q in T.get('crew', ())]; self.lamps = [Point3(0, 0, -99) for _ in T.get('lamps', ())]; st.c.lamps += [[q, T.get('glow', (1.0, 0.8, 0.5)), 0.05, False] for q in self.lamps]; self.on, self.off = Point3(0, 0, -99), Point3(0, 0, -99); st.c.items += [(self.on, T['on'], ('mg', 'life', 'tram'), 3.0), (self.off, T['off'], ('mg', 'life', 'tram'), 2.4)]; self._put(); self.talk = None; self.was = None
        if T.get('mates'):
            from .ridetalk import RideTalk
            self.talk = RideTalk(self, T)

    def _put(self):
        a, b = self.path.at(self.s - self.half[0] / 2), self.path.at(self.s + self.half[0] / 2); x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; self.deg = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); self.x, self.y = x, y; self.z = self.st.high(x, y, True); self.n.setPos(x, y, self.z + self.lift); back = self.T.get('turns') and self.dir < 0; self.n.setH(self.deg + (180 if back else 0)); k = -1 if back else 1
        for q, (u, w, up) in zip(self.lamps, self.T.get('lamps', ())):
            c, s = math.cos(math.radians(self.deg)) * k, math.sin(math.radians(self.deg)) * k; q.set(x + c * u - s * w, y + s * u + c * w, self.z + up)

    def local(self, x, y):
        a = math.radians(self.deg); dx, dy = x - self.x, y - self.y; return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)

    def ride(self):
        g = self.st.g
        if self.riding:
            self.riding = False; self.was = None; self.talk and self.talk.leave(); a = math.radians(self.deg); w = self.half[1] + 0.9; s = -1 if self.T.get('side') is None and (abs(self.x) > 104 and self.x * math.sin(a) > 0 or abs(self.x) <= 104) else 1; g.vel = Vec3(0); self.st.h.travel_to(self.x + math.sin(a) * w * s, self.y - math.cos(a) * w * s, g.body.getH()); g.ui.toast(self.T['bye'], 2.2)
        else:
            self.riding = True; g.sfx(self.T.get('bell', 'trambell'), 0.5); g.ui.toast(self.T['hello'], 3.6); g.save.d['rode'] = True
            if self.talk is not None:                                      # take the seat across from whoever rides along
                g.body.setH(self.deg - 90); g.pitch = -3; g.head.setP(-3); self.talk.board()

    def update(self, dt, p):
        g = self.st.g; near = abs(p.x - self.x) < 60 and abs(p.y - self.y) < 60; u, w = self.local(p.x, p.y); target = self.stops[self.at][1]; left = (target - self.s) * self.dir; self.rung -= dt
        ahead = not self.riding and abs(w) < self.half[1] + 0.3 and 0 < u * self.dir < 9.5 and abs(p.z - self.z) < 1.5; want = 0.0
        if self.wait > 0:
            self.wait -= dt
            if self.wait <= 0:
                self.at += self.dir
                if not 0 <= self.at < len(self.stops):
                    self.dir *= -1; self.at += 2 * self.dir
                if near:
                    g.sfx(self.T.get('bell', 'trambell'), 0.4)
        elif left < 0.12:
            self.wait = self.WAIT; self.v = 0.0
            if self.riding:
                g.ui.toast(f'{self.stops[self.at][0]}!', 2.6); self.talk and self.talk.stop(self.stops[self.at][0])
        else:
            want = 0.0 if ahead else min(self.FAST, 0.35 + left * 0.7)
            if ahead and self.rung < 0:
                g.sfx(self.T.get('bell', 'trambell'), 0.5); self.rung = 3.2
        self.v += (want - self.v) * min(1.0, dt * (4.5 if want < self.v else 1.0)); self.s += self.dir * self.v * dt; self._put()
        if self.T.get('steam', True) and near and random.random() < dt * (2.5 + 5 * self.v):
            a = math.radians(self.deg); q = 2.75; g.particles.spark(self.st.c.node, Vec3(self.x + math.cos(a) * q, self.y + math.sin(a) * q, 3.5), Vec3(random.gauss(0, .15), random.gauss(0, .15), random.uniform(.7, 1.2)), (0.94, 0.92, 0.90), 2.4, 0.3, 0, 0.3, 0.35)
        if self.riding:
            from .game import EYE
            if self.talk is not None:                                      # you turn with her round the corners
                g.body.setH(g.body.getH() + ((self.deg - self.was + 180) % 360 - 180 if self.was is not None else 0)); self.was = self.deg; self.talk.update(dt)
            a = math.radians(self.deg); sx, sy, sz = self.SEAT; sx *= -1 if self.T.get('turns') and self.dir < 0 else 1; sz += self.z; g.body.setPos(self.st.h.root, Point3(self.x + math.cos(a) * sx - math.sin(a) * sy, self.y + math.sin(a) * sx + math.cos(a) * sy, sz + EYE)); g.vel = Vec3(0); g.vz = 0.0; self.off.assign(g.body.getPos(self.st.h.root) + g.camera.getQuat(g.render).getForward()); self.on.set(0, 0, -99)
        else:
            self.off.set(0, 0, -99); self.on.set(self.x, self.y, self.z + 1.4) if self.v < 1.2 else self.on.set(0, 0, -99)
            if abs(u) < self.half[0] and abs(w) < self.half[1] and abs(p.z - self.z) < 2.5:                          # her side is solid
                k = (self.half[1] - abs(w)) * (1 if w >= 0 else -1); a = math.radians(self.deg); g.body.setPos(g.body.getPos() + Vec3(-math.sin(a) * k, math.cos(a) * k, 0))


def folk_on(st, node, fig, x, y, z, h, tools, clip, i, size=1.0, dye=None):
    """somebody who rides along on a cart or a boat"""
    f = st._figure(fig, i) if dye is None else folk.figure(st.c.node, fig[0], dye, i, fig[1], f'crew{i}'); f.node.reparentTo(node); f.node.setPos(x, y, z); f.node.setH(h); f.node.setScale(size); [f.hold(t) for t in tools.split()]; f.play(clip); return f


class Boat:
    """a boat on the water: some drift up and down all day, one comes only when it is called (an event). q: a line of BOATS in the plan"""
    def __init__(self, st, q, i):
        self.st, self.q, self.speed, self.always, self.v, self.z = st, q, q['speed'], q.get('always', True), q['v'], q['z']; self.a, self.b = q['ends']; self.n = st.c.node.attachNewNode('boat'); assets3d.place(self.n, q['model'], (0, 0, 0)); self.dir = 1; self.go = self.always; self.hold = 0.0; self.u = q.get('from', self.a + 18.0); self.halt = q.get('halt', 34.0)
        self.crew = [folk_on(st, self.n, *k) for k in q.get('crew', ())]; self.n.setPos(self.u, st.y0 + self.v, self.z)
        if not self.always:
            self.u = self.b + 18.0; self.dir = -1; self.n.stash()

    def call(self): self.go, self.u, self.dir, self.hold = True, self.b + 8.0, -1, 0.0; self.n.unstash()

    def update(self, dt):
        if not self.go:
            return
        if self.hold > 0:
            self.hold -= dt
            if self.hold <= 0:
                self.dir = 1
        else:
            self.u += self.dir * self.speed * dt
            if self.always and not self.a <= self.u <= self.b:
                self.dir = -1 if self.u > self.b else 1
            elif not self.always and self.dir < 0 and self.u < self.halt:
                self.hold = 24.0
            elif not self.always and self.u > self.b + 10:
                self.go = False; self.n.stash(); return
        t = self.st.t; h = self.n.getH(); want = 0 if self.dir > 0 else 180; self.n.setPos(self.u, self.st.y0 + self.v + (0 if self.always else self.q.get('sway', 0.6) * math.sin(self.u * 0.05)), self.z + 0.04 * math.sin(t * 1.1)); self.n.setH(h + ((want - h + 180) % 360 - 180) * min(1.0, dt * 0.8)); self.n.setR(1.5 * math.sin(t * 0.9)); self.n.setP(1.2 * math.sin(t * 0.7 + 1))


class Events:
    """something happens every few minutes: the market bell, a parade, a warm shower, the flour boat"""
    def __init__(self, st): self.rain = None; self.st, self.now, self.left, self.wait, self.k, self.band, self.old = st, None, 0.0, 70.0, 0, [], []

    def start(self, key):
        st, g = self.st, self.st.g; e = next(q for q in st.plan.EVENTS if q['key'] == key); self.now, self.left, self.clock, self.told = key, e['long'], 0.0, e
        g.ui.toast(e['words'], 3.6)
        if key == 'boat':
            g.sfx(e.get('sound', 'tramwhistle'), 0.35, 0.6); [b.call() for b in st.boats if not b.always]
        elif key == 'stars':
            g.sfx(e.get('sound', 'chime4'), 0.35, 0.6)
        elif key == 'bell':
            self.rings = e.get('rings', 3)
        elif key == 'parade':
            if not self.band:
                for i, (fig, tool, size) in enumerate(st.plan.PARADE['band']):
                    f = st._figure(fig, 700 + i); f.hold(tool) if tool else None; f.node.setScale(size); self.band.append(f)
                    if st.c.hidden is not None:
                        st.c.hidden.follow(f.node)
            self.path = Path([(u, st.y0 + v) for u, v in st.plan.PARADE['p']]); [f.node.unstash() for f in self.band]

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
        if self.now == 'bell' and self.rings > 0 and self.clock > (self.told.get('rings', 3) - self.rings) * 2.2:
            self.rings -= 1; g.sfx(self.told.get('sound', 'clockbell'), 0.5)
        elif self.now == 'shower':
            k = min(1.0, self.clock / 4, self.left / 6)
            if self.rain is None:
                self.rain = self._drops()
            self.rain.unstash(); self.rain.setPos(p.x, p.y, p.z - 3.0 - self.clock * 8.5 % self.DEEP); self.rain.setAlphaScale(max(0.0, k))
        elif self.now == 'fog':                                      # it comes up from the water, stays a while, and goes
            k = max(0.0, min(1.0, self.clock / 8, self.left / 8)); d, c = st.c.theme['fog']; st.h.root.setShaderInput('fogDens', d * (1 + 1.1 * k))
        elif self.now == 'stars':                                    # they fall slowly, far up, one after the other
            if random.random() < dt * 1.1 * min(1.0, self.clock / 5, self.left / 6):
                a, r = random.uniform(0, math.tau), random.uniform(16, 46); x, y, z = p.x + math.cos(a) * r, p.y + math.sin(a) * r, p.z + random.uniform(17, 27); b = random.uniform(0, math.tau)
                for i in range(9):
                    g.particles.spark(st.c.node, Point3(x - math.cos(b) * 0.45 * i, y - math.sin(b) * 0.45 * i, z + 0.24 * i), Vec3(math.cos(b) * 6.5, math.sin(b) * 6.5, -3.4), ((1.0, .92, .7), (.7, .9, 1.0))[i % 2], 2.6 - 0.12 * i, 0.20 - 0.017 * i, 0, 0.0)
        elif self.now == 'parade':
            for i, f in enumerate(self.band):
                s = self.clock * 1.25 - (i // 2) * 1.7; x, y, dx, dy = self.path.at(s); go = 0 < s < self.path.long; k = 0.75 if i % 2 else -0.75; x, y = x - dy * k, y + dx * k; f.node.setPos(x, y, st.high(x, y, True)); f.node.setH(math.degrees(math.atan2(dx, -dy))); f.walk(1.25) if go else f.play(('play', 'wave', 'talk')[i % 3])
                if go and abs(x - p.x) < 40 and abs(y - p.y) < 40 and random.random() < dt * 0.8:
                    g.particles.spark(st.c.node, Point3(x, y, 2.2), Vec3(random.gauss(0, .5), random.gauss(0, .5), random.uniform(.8, 1.6)), random.choice(st.plan.PARADE.get('sparks', ((1.0, .75, .4), (.95, .5, .5), (.6, .8, .7)))), 2.2, 0.08, -1.2, 0.0)
            if self.clock % 8 < dt and math.hypot(*(a - b for a, b in zip(self.path.at(self.clock)[:2], (p.x, p.y)))) < 60:
                g.sfx(st.plan.PARADE.get('tune', 'tune'), 0.35)
        if self.left <= 0:
            self.stop()
