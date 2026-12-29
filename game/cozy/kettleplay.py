"""Two pastimes of Kettleton that end in a game: the letters at the Tramway Post Halt, which you can send on to your cabin, and the bakehouse of The Golden Crust,
where you bake a game after your own taste. (The cinema is townrooms.Pictures.)"""
import math
import random

from panda3d.core import CardMaker, Point3, Vec3

from . import finds, look
from .data import GAME
from .halls_in import one
from .townrooms import Meter, Sort

# who writes about which game, and what
MAIL = {
    'ironbloom': ('Thistle, a gardener with a sword', "My roses have grown shoulder plates. I blame this game. Come and duel me between the tomatoes, I water at six."),
    'lowtide': ('Captain Wade', "We fenced on the sandbar until the sea took the floor away. I lost my hat and my temper, and I want to go again."),
    'shardball': ('The children of the hoop yard', "We need one more player!! The ball breaks but that is ALLOWED."),
    'rookruin': ('An old friend of Quillon', "I took his castle and the board fell apart under it. I have not stopped thinking about that move for a week."),
    'lantern': ('Somebody at a lighthouse', "I am writing this by one lantern. I counted the stairs again tonight. There was one more than yesterday."),
    'hollowpines': ('The night clerk', "Room 9 has rung for towels. We do not have a room 9. Would you take my shift?"),
    'whisper': ('Reed, of Reed and String', "I repaired a radio and it said my name, from the kitchen. I live alone and I have no kitchen."),
    'marrow': ('Your corner shop', "We are open all night. One customer pays in teeth. Otherwise the work is easy and there is tea."),
    'wildroot': ('Fern', "I followed a blackbird for an hour and found a ruin with a door in it. No arrow told me to. That was the best part."),
    'saltwind': ('Beck, end of the quay', "I drew my own map of the sea. Half of it is wrong. I love it more than any right one."),
    'paperskies': ('Juno, the painter', "They drew a whole world in pencil and gave me an eraser. I walked through a wall today. Tell nobody."),
    'moths': ('A traveller without an address', "We only move at night. By morning the desert is gone and we drink coffee where it was."),
    'teacup': ('Mira, by the harbour', "A boat came in this morning with leaves that smell like rain. I saved you a cup. Do hurry, it is a small cup."),
    'mossymail': ('A colleague of Marjoram', "My snail is slow, but nobody in the forest is ever angry with a snail. I recommend this line of work."),
    'ring9': ('Poppy Crumb', "They bake in space! The dough floats! I have written to them twice about the crumbs."),
    'snowdrop': ('Woolsey', "Outside it snows, inside somebody tells a story, and I turn the heel of a sock. If that is your kind of evening, this is your kind of game."),
    'foldlight': ('Bramley', "I folded a lighthouse in half. On purpose, this time. The light came out on the other side."),
    'tangram': ('Twig', "I made a boat out of seven bits and it FLOATED. Then I made a better one and it did not."),
    'clockgarden': ('Tock, of The Tin Whistle', "Every flower has a key in its back. Wind them in the wrong order and the bees are cross. I was up until two."),
    'mirrorlane': ('Two sisters', "I go left, she goes right, and we are the same person. It is the only thing we have agreed about in years."),
    'pipmoon': ('A paper hero', "I am nine centimetres tall and I am going to the moon. It is folded, so it is nearer than it looks."),
    'hopcomet': ('Digby, the tram driver', "I drive a tram all day. In the evening I ride comets. I missed one, so this letter comes from orbit."),
    'skyline': ('A runner', "Every roof is one breath long. I have run it forty times. The sun has come up forty times."),
    'rabbit': ('Cinder', "There is a rabbit on the chimneys. It carries carrots. I will not say more, I am a cat and this is painful for me."),
}
SLOTS, FULL = 12, 40              # letters that show in the rack at home, and how many are kept


def letter_of(gid):
    """who writes, and what they say about this game"""
    m = GAME[gid]; return MAIL.get(gid) or (m['studio'], f"We made this with our own hands: {m['blurb']} We would love to know what you think of it.")


def keep(save, gid):
    """one more letter in the rack at home, the newest first; False if that game's letter is there already"""
    q = save.d.setdefault('letters', [])
    if gid in q:
        return False
    q.insert(0, gid); del q[FULL:]; save.write(); return True


def read_all(g):
    """at the rack in the cabin"""
    q = [i for i in g.save.d.get('letters', []) if i in GAME]
    if not q:
        g._panel('Your letters', 'The rack is still empty', body='Letters about games wait for you at the Tramway Post Halt in Kettleton. The ones you like are sent here.', kind='home'); return
    g._panel('Your letters', f"{len(q)} {'letter' if len(q) == 1 else 'letters'} about games, sent on from Kettleton", grid=[(g.world.cover_tex(i), letter_of(i)[0].split(',')[0], (lambda i=i: read(g, i))) for i in q], kind='home')


def read(g, gid):
    who, words = letter_of(gid); m = GAME[gid]

    def away():
        g.save.d['letters'].remove(gid); g.save.write(); read_all(g)

    def wish(): finds.wish(g, gid); read(g, gid)
    has = gid in g.save['wish'] or gid in g.save['owned']; g._panel(f'A letter from {who}', f"About {m['title']}", body=f'"{words}"\n\n{m["blurb"]}', image=g.world.cover_tex(gid), kind='home',
             buttons=[('See the game', lambda: g.game_panel(gid)), ('On your wishlist' if has else 'Add to wishlist', (lambda: None) if has else wish, False), ('Throw it away', away, False), ('Back', lambda: read_all(g), False)])


# ==================================================================== the post office
class Post(Sort):
    """the sack to sort, as before; and a letter for you: it comes flying from the wall of pigeonholes, opens before you, and you say where it goes"""
    def __init__(self, h, start=(0.0, 8.0, 2.0), out=(-1.6, 0.9, 3.45)):
        super().__init__(h); self.a, self.b = Vec3(*start), Vec3(*out); self.n = one(h, 'po_letter', 0, 0, 0, 0, 1.5); self.n.hide(); self.pic = self._stamp(); self.k = None; self.t = 0.0; self.way = None; self.gid = None; self.read_ = 0; self.sent = 0

    def _stamp(self):
        m = CardMaker('stamp'); m.setFrame(0.145, 0.215, 0.19, 0.283); c = self.n.attachNewNode(m.generate()); c.setY(-0.022); look.unlit(c); return c

    def action(self, args):
        if args[0] == 'letter':
            self.letter()
        else:
            super().action(args)

    def letter(self):
        if self.active:
            self.h.g.ui.toast('First the sack. Then the post for you.', 2.0); return
        if self.way in ('come', 'here'):
            return
        g = self.h.g; self.h.g.chat.close(); self.gid = finds.match(g.save, genre='cozy', skip=g.save.d.get('letters', [])); self.pic.setTexture(g.world.cover_tex(self.gid), 1); p = self.h.player(); a = math.radians(g.body.getH(self.h.root)); self.by = Vec3(p.x, p.y, 0)
        self.at = Vec3(p.x - math.sin(a) * 0.95, p.y + math.cos(a) * 0.95, 1.62); self.face = math.degrees(a); self.way, self.t = 'come', 0.0; self.n.show(); g.sfx('whoosh', 0.35, 1.2)

    def _open(self):
        g = self.h.g; gid = self.gid; who, words = letter_of(gid); m = GAME[gid]; self.way = 'here'; g.sfx('shutter', 0.35, 1.3); finds.heard(g, gid); self.read_ += 1
        if self.read_ == 1:
            self.h.reward('letters', 20, 'Read a letter at the Tramway Post Halt')
        from .data import GENRES
        g.chat.say(f'A letter from {who}', f'"{words}"', [('Send it to my cabin', self.home), ('Give me another', self.other), ('Open the game', lambda: (g.game_panel(gid), self._again())), ('No more post today', self.done)], gid=gid, sub=f"{GENRES[m['genre']][0]}  ·  {m['studio']}")

    def _again(self): self.t = 0.0; self.way = 'wait'

    def home(self):
        g = self.h.g; new = keep(g.save, self.gid); finds.like(g, self.gid, 0.3); self.way, self.t = 'go', 0.0; self.sent += 1; g.sfx('thunk', 0.35, 1.3); g.ui.toast(f"Stamped! The letter about {GAME[self.gid]['title']} is on its way to your cabin on Hearth." if new else 'That one is in your rack already.', 3.4)
        if self.sent == 3:
            self.h.reward('letters3', 35, 'Three letters sent home')

    def other(self): finds.no(self.h.g, self.gid); self.way, self.t = 'back', 0.0

    def done(self): self.way, self.t = 'back', 0.0; self.gid = None

    def update(self, dt, p):
        super().update(dt, p)
        if self.way is None:
            return
        g = self.h.g; self.t += dt; t = self.t; n = self.n
        if self.way in ('here', 'wait'):
            n.setPos(self.at + Vec3(0, 0, 0.02 * math.sin(self.h.t * 1.7))); n.setHpr(self.face + 5 * math.sin(self.h.t * 0.9), 0, 2 * math.sin(self.h.t * 1.3))
            if self.way == 'wait' and not g.ui.open and t > 0.4:
                self._open()
            elif self.way == 'here' and not g.chat.open and not g.ui.open or math.hypot(p.x - self.by.x, p.y - self.by.y) > 1.8:
                g.chat.close(); self.done()
            return
        u = min(1.0, t / (1.3 if self.way == 'come' else 1.0)); u = u * u * (3 - 2 * u); a, b = {'come': (self.a, self.at), 'go': (self.at, self.b), 'back': (self.at, self.a)}[self.way]
        n.setPos(a + (b - a) * u + Vec3(0, 0, 0.6 * math.sin(math.pi * u))); n.setHpr(self.face + 360 * (1 - u) if self.way == 'come' else self.face + 300 * u, 0, 18 * math.sin(math.pi * 2 * u))
        if t > (1.35 if self.way == 'come' else 1.05):
            if self.way == 'come':
                self._open()
            else:
                n.hide(); was = self.way; self.way = None
                if was == 'go' or self.gid is not None:               # the next one, as long as you stay
                    self.letter()

    def _done(self):
        super()._done()
        if self.right >= 7:                                           # her thanks: a letter
            self.gid = None; self.letter()


# ==================================================================== the bakehouse
STEPS = (
    ('First the dough. How long shall it rise?', (('Quick flatbread', 'short', 'I play in short bites'), ('Slow sourdough', 'long', 'I want many evenings'), ('Any dough', None, 'I do not mind')), (.86, .80, .66)),
    ('Now the filling. What should it taste of?', (('Moon sugar', 'calm', 'calm'), ('Midnight pepper', 'scary', 'scary'), ('Popping ginger', 'fast', 'fast'), ('Riddle raisins', 'clever', 'clever')), None),
    ('A spice on top. One pinch only!', (('Giggle seeds', 'funny', 'funny'), ('Story bark', 'story', 'a story'), ('Wander thyme', 'wander', 'a wide world'), ('No spice', None, 'plain')), None),
    ('And who is going to eat it?', (('One big slice', 'solo', 'just me'), ('Slices for friends', 'friends', 'with friends'), ('Whoever comes', None, 'either')), (.90, .66, .40)),
)
DYE = dict(short=(.95, .84, .62), long=(.62, .46, .30), calm=(.80, .84, 1.0), scary=(.30, .26, .36), fast=(1.0, .50, .28), clever=(.52, .30, .56), funny=(1.0, .82, .30), story=(.56, .34, .20), wander=(.48, .72, .36), solo=(.96, .70, .50), friends=(.96, .52, .56))


class GameBake(Meter):
    """bake your own game: four choices go into the bowl, you knead, you watch the oven, and out comes the game that suits what you put in"""
    captures_use = False

    def __init__(self, h, table, oven, bowl=(4.05, 8.62, 0.93)):
        super().__init__(h); self.table, self.oven, self.spot = table, oven, Vec3(*bowl); self.bowl = one(h, 'po_bowl', *bowl, 0, 1.7); self.pie = one(h, 'po_pie', oven[0], oven[1] + 0.9, 0.98, 0, 1.0); self.pie.hide(); self.heaps = []; self.phase = None; self.wait = 0.0
        m = CardMaker('game'); m.setFrame(-0.2, 0.2, -0.265, 0.265); c = self.lid = self.pie.attachNewNode(m.generate()); c.setP(-90); c.setZ(0.178); look.unlit(c); c.hide()

    def start(self):
        if self.active:
            return
        super().start(); self.i = 0; self.wants = []; self.good = 0; self.phase = 'choose'; [n.removeNode() for n in self.heaps]; self.heaps = []; self.pie.hide(); self.lid.hide(); self.wait = 0.2; self.h.show_hud('BAKE YOUR OWN GAME', 'Poppy asks, you choose')

    def stop(self, quiet=False):
        self.phase = None; self.captures_use = False; super().stop(quiet)

    def _ask(self):
        q, options, _ = STEPS[self.i]; g = self.h.g; g.chat.say('Poppy Crumb', q, [(f'{name}  ({hint})', lambda n=name, t=tag: self._into(n, t)) for name, tag, hint in options])

    def _into(self, name, tag):
        g = self.h.g; k = len(self.heaps); a = k * 2.2; n = one(self.h, 'po_heap', self.spot.x + 0.045 * math.cos(a) * (k > 0), self.spot.y + 0.045 * math.sin(a) * (k > 0), self.spot.z + 0.6, 80 * k, 1.35 - 0.12 * k, DYE.get(tag, (.90, .86, .78))); self.heaps.append(n); self.fall = 0.0; g.sfx('pop', 0.4, 0.9 + 0.1 * k)
        if tag:
            self.wants.append(tag)
        self.i += 1; self.wait = 1.0; self.h.show_hud('BAKE YOUR OWN GAME', f'{name} goes in')

    def _needle(self, phase, zone, wide, title, words):
        self.phase = phase; self.t = 0.0; self.captures_use = True; self.gauge(zone, wide); self.h.show_hud(title, words)

    def click(self):
        if not self.active or not self.captures_use:
            return
        s = self.grade(); g = self.h.g; self.good += s; g.sfx('chime3' if s == 2 else 'pickup' if s else 'fail', 0.45)
        if self.phase == 'knead':
            g.particles.burst(self.h.root, Point3(self.spot.x, self.spot.y, 1.2), (0.95, 0.9, 0.8), 18, 1.2, 0.8, 0.09, -1); self.turns += 1
            if self.turns < 3:
                self.gauge(random.uniform(0.25, 0.75), 0.075 - 0.01 * self.turns); self.h.show_hud(f'KNEAD {self.turns + 1} OF 3', 'E in the green'); return
            self.captures_use = False; self.h.meter.hide(); self.phase = 'carry'; self.wait = 0.7; g.ui.toast('Into the oven with it!', 2.0); [n.hide() for n in self.heaps]; g.sfx('whoosh', 0.35, 0.8)
        elif self.phase == 'oven':
            g.ui.toast('Golden! Poppy claps, once, with flour.' if s == 2 else 'Good crust. A little shy of golden.' if s else 'Still pale. It will do.' if self.v < self.zone else 'Dark, but honest.', 2.6); self.captures_use = False; self.h.meter.hide(); self.phase = 'out'; self.wait = 0.0; self.t = 0.0; self.from_ = self.pie.getPos()
            self.order = finds.rank(g.save, self.wants)[:4]; self.lid.setTexture(g.world.cover_tex(self.order[0]), 1); self.lid.show(); g.particles.burst(self.h.root, Point3(self.oven[0], self.oven[1] + 0.6, 1.3), (1.0, 0.75, 0.4), 30, 1.8, 0.9, 0.1, -1)

    def update(self, dt, p):
        super().update(dt, p)
        if self.heaps and self.heaps[-1].getZ() > self.spot.z + 0.05 + 0.03 * len(self.heaps):
            self.fall += dt * 6; self.heaps[-1].setZ(max(self.spot.z + 0.05 + 0.03 * len(self.heaps), self.heaps[-1].getZ() - self.fall * dt))
        if not self.active or self.h.g.ui.open:
            return
        g = self.h.g
        if math.hypot(p.x - self.table[0], p.y - self.table[1]) > 5.5:
            g.chat.close(); self.stop(); self.pie.hide(); g.ui.toast('Poppy puts a cloth over the bowl. It will wait for you.', 2.4); return
        if self.wait > 0:
            self.wait -= dt
            if self.wait > 0:
                return
            if self.phase == 'choose':
                if self.i < len(STEPS):
                    self._ask()
                else:
                    self.turns = 0; self._needle('knead', random.uniform(0.3, 0.7), 0.085, 'KNEAD 1 OF 3', 'E in the green')
            elif self.phase == 'carry':
                self.pie.show(); self.pie.setScale(0.72); self.pie.setPos(self.oven[0], self.oven[1] + 0.9, 0.98); self.pie.setColorScale(1.15, 1.05, 0.9, 1); self.lid.hide(); self._needle('oven', random.uniform(0.62, 0.8), 0.05, 'IN THE OVEN', 'E: take it out when it is golden')
            return
        if self.phase == 'choose' and not g.chat.open:                # the question was lost (a panel, another talk): ask again
            self.wait = 0.4
        elif self.phase == 'knead':
            self.t += dt; self.point(0.5 + 0.46 * math.sin(self.t * (1.7 + 0.35 * self.turns)))
        elif self.phase == 'oven':
            self.t += dt; v = self.t * 0.17; self.point(v); k = min(1.0, v); self.pie.setScale(0.72 + 0.28 * k); self.pie.setColorScale(1.2 - 0.35 * k, 1.1 - 0.42 * k, 0.95 - 0.5 * k, 1)
            if v >= 1.0:
                self.click()
        elif self.phase == 'out':
            self.t += dt; u = min(1.0, self.t / 1.6); u = u * u * (3 - 2 * u); a = math.radians(g.body.getH(self.h.root)); to = Vec3(p.x - math.sin(a) * 1.05, p.y + math.cos(a) * 1.05, 1.5); at = self.from_ + (to - self.from_) * u; self.pie.setPos(at + Vec3(0, 0, 0.5 * math.sin(math.pi * u))); self.pie.setHpr(math.degrees(a), 74 * u, 0); self.pie.setScale(1 - 0.18 * u); self.lid.setColorScale(1, 1, 1, 1)
            if self.t > 2.0:
                self.phase = 'show'; self._reveal(0)

    def _reveal(self, k):
        g = self.h.g; gid = self.order[k]; finds.offered(g.save, gid); t = finds.tags(gid); hit = [w for w in self.wants if w in t]; m = GAME[gid]; self.lid.setTexture(g.world.cover_tex(gid), 1)
        words = f"{'Your game is ready' if k == 0 else 'The second slice'}: {m['title']}! {m['blurb']} " + (finds.why(gid, self.wants) if hit else '') + (f" That is {len(hit)} of the {len(self.wants)} things you put in." if self.wants else '')
        g.sfx('win' if k == 0 else 'chime2', 0.4); self.h.show_hud('YOUR GAME', m['title'])
        finds.offer(g, gid, 'Poppy Crumb', words, lambda yes: self._after(k, yes), more='Another slice' if k + 1 < len(self.order) and k < 2 else 'Not this time')
        if k == 0:
            b, best = self.h.best('gamebake', self.good, False); self.h.reward('gamebake', 45, 'Baked your own game at The Golden Crust')

    def _after(self, k, yes):
        if yes is False and k < 2 and k + 1 < len(self.order):
            self._reveal(k + 1); return
        self.stop(); self.pie.hide(); [n.removeNode() for n in self.heaps]; self.heaps = []
        if yes:
            self.h.g.particles.burst(self.h.root, Point3(self.pie.getPos()), (1.0, 0.82, 0.45), 30, 1.8, 1.0, 0.1, -0.5)


class Bakery:
    """both things to bake at Poppy's table: a game, or bread"""
    def __init__(self, bread, game): self.bread, self.game = bread, game

    @property
    def now(self): return self.game if self.game.active else self.bread

    active = property(lambda s: s.now.active); captures_use = property(lambda s: s.now.captures_use)

    def action(self, args):
        if not self.active:
            (self.game if args[0] == 'game' else self.bread).start()

    def click(self): self.now.click()

    def stop(self, quiet=False): self.bread.stop(quiet) if self.bread.active else None; self.game.stop(quiet) if self.game.active else None

    def update(self, dt, p): self.bread.update(dt, p); self.game.update(dt, p)
