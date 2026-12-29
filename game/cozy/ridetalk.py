"""Somebody sits across from you on the tram: they ask what you feel like playing, tell you about the games they love while the city goes by, and get off
at their stop; then the next traveller sits down. Who rides along comes from the plan of the city (RIDE['mates'])."""
import math
import random

from . import finds, folk

MOODS = (('Something calm', 'calm'), ('Something scary', 'scary'), ('Something fast', 'fast'), ('Something clever', 'clever'))
COMPANY = (('Just me', 'solo'), ('With a friend', 'friends'), ('Either is fine', None))
SHOWN = 3                       # games a traveller has to tell about before you talk about something else


class RideTalk:
    def __init__(self, tram, T):
        self.tram, self.g, self.T = tram, tram.st.g, T; self.mates = []; self.i = -1; self.wait = None; self.next = None; self.shown = self.games = 0; self.wants = []; self.busy = 0.0; self.t = 0.0
        x, y, z, h = T['mate']
        for q in T['mates']:
            kind, which = q['fig']; f = folk.figure(tram.n, kind, q.get('dye') or folk.dyes(kind, None, None, q['name']), folk.seed_of(q['name']), which, 'mate-' + q['name'].replace(' ', ''))
            if f is not None:
                f.node.setPos(x, y, z); f.node.setH(h); f.node.setScale(q.get('size', 1.0)); [f.hold(t) for t in q.get('tools', '').split()]; f.play('sit'); f.node.stash(); self.mates.append((q, f))

    @property
    def mate(self): return self.mates[self.i][0]

    def say(self, words, options=(), then=None, secs=None):
        self.g.chat.say(self.mate['name'], words, options, sub='' if options else self.mate['job'], secs=secs or 1.6 + len(words) * 0.055); self.busy = 1.5 + len(words) * 0.04; self.mates[self.i][1].play('sittalk'); self.next = then; self.wait = None if options else (secs or 1.6 + len(words) * 0.055) + 0.5

    # ------------------------------------------------------------ who sits there
    def board(self):
        """the ride begins"""
        if self.mates:
            d = self.g.save.d; self.i = (d.get('mates', -1) + 1) % len(self.mates); d['mates'] = self.i; self._sit(); self.wait, self.next = 1.4, self.hello

    def _sit(self):
        for k, (q, f) in enumerate(self.mates):
            f.node.unstash() if k == self.i else f.node.stash()
        self.shown = 0; self.said = []

    def leave(self):
        self.g.chat.close(); self.wait = self.next = None
        for q, f in self.mates:
            f.node.stash()

    def stop(self, name):
        """the tram stands at a stop: whoever has told you their games gets off, and somebody else gets on"""
        if self.i < 0 or self.shown < 2 or self.g.chat.open or len(self.mates) < 2:
            return
        self.say(f'{name}! {self.mate["bye"]}', then=self._change, secs=4.0)

    def _change(self):
        self.board(); self.g.sfx('chime2', 0.3)

    # ------------------------------------------------------------ what they talk about
    def hello(self):
        self.say(self.mate['hello'] + ' What do you feel like playing?', [(w, lambda t=t: self.company(t)) for w, t in MOODS])

    def company(self, mood):
        self.wants = [mood]; self.say(self.mate['moods'][mood] + ' And who is playing?', [(w, lambda t=t: self.ready(t)) for w, t in COMPANY])

    def ready(self, who):
        self.wants += [who] if who else []; self.offer()

    def offer(self):
        gid = finds.match(self.g.save, self.wants); m = finds.GAME[gid]; self.shown += 1; self.games += 1; f = self.mates[self.i][1]; f.play('sittalk'); self.busy = 6.0
        opening = self.mate['opens'][(self.shown - 1) % len(self.mate['opens'])]; finds.offer(self.g, gid, self.mate['name'], f"{opening} {m['blurb']} {finds.why(gid, self.wants)}", self.answered, more='What else do you have?')
        if self.games == 1:
            self.tram.st.h.reward(*self.T.get('reward', ('ridetalk', 30, 'Talked about games on the light tram')))

    def answered(self, yes):
        q = self.mate
        if yes is None:                                       # they look at the page: carry on when it is closed
            self.wait, self.next = 0.8, self.more; return
        if self.shown >= SHOWN:
            self.say(q['yes'] if yes else q['no'], then=self.more)
        elif yes:
            self.say(q['yes'], then=self.offer)
        else:
            self.offer()

    def more(self):
        self.say('We have a little time until the next stop.', [('Another game, please', self.offer), ('I want something else', self.hello), ('Tell me about yourself', self.story), ('Just look outside', self.quiet)])

    def story(self):
        left = [s for s in self.mate['stories'] if s not in self.said] or list(self.mate['stories']); s = left[0]; self.said.append(s); self.say(s, then=self.more, secs=3.0 + len(s) * 0.06)

    def quiet(self): self.say('Good idea. The city is prettiest from here.', secs=3.0)

    # ------------------------------------------------------------
    def update(self, dt):
        if self.i < 0 or not self.mates:
            return
        self.t += dt; q, f = self.mates[self.i]; f.look(0.0, 8.0, dt)                                          # you sit right across: they look you in the eye
        if self.busy > 0:
            self.busy -= dt
            if self.busy <= 0:
                f.play('sit')
        if self.wait is not None and not self.g.ui.open:
            self.wait -= dt
            if self.wait <= 0:
                self.wait = None; go, self.next = self.next, None
                if go is not None:
                    go()
