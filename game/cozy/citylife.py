"""Life in the cities.

Every city gets: townsfolk who walk its streets, characters who stand somewhere and are happy to chat (each one
recommends a game from the store, from every genre, so you hear about many games), animals and birds, things to
collect, game posters on the houses, one activity of its own, and small ambient touches (fireflies, petals,
embers, chimney smoke) that only play near you so the city stays quick.

The design lessons behind it (landmarks that pull you on, something to find every few steps, people with routines
who notice you, a calm city when the genre wants calm) come from studying successful games, but every character,
name and model here is our own."""
import math
import random
import numpy as np
from panda3d.core import Point3, Vec3, NodePath, TransparencyAttrib
from .geo import Builder, box, cone, cylinder, blob, octa, rot_x, rot_y, rot_z
from .kit import Kit
from .fine import Fine
from .data import GAMES, GENRES
from . import devgames, folk, look, boards
from .home import card, g_root

GENRE_ORDER = ['horror', 'pvp', 'open', 'cozy', 'puzzle', 'platformer']


def shade(c, k):
    return tuple(min(1.0, x * k) for x in c)


# ---------------------------------------------------------------------------------------------- who lives where
PEOPLE = {
    'horror': dict(
        talkers=[('Old Tobias', 'the lamplighter'), ('Wren', 'the gravedigger\'s daughter'), ('Madame Wisp', 'the fortune teller'),
                 ('Brother Ash', 'the bell ringer'), ('Nell', 'who runs the night bakery'), ('Mister Hollis', 'the clockmaker'),
                 ('Pale Agnes', 'a very polite ghost'), ('Crispin', 'the lantern seller')],
        lines=['Keep to the lamplight, friend. And when you get home, try {game}. It kept me up three nights.',
               'Nobody visits the old part of town. Except people who liked {game}. They always come back.',
               'The cards say you will love {game}. The cards are never wrong. Well, nearly never.',
               'When the bell rings at midnight I play {game} to stay brave.',
               'Fresh bread at midnight, and a game recommendation: {game}. Both are good in the dark.',
               'Every clock in this town stopped at the same minute. Strange. Have you played {game}?',
               'Oh! Sorry, I did not mean to float through you. Do you know {game}? Lovely and creepy.',
               'A lantern for the road? No? Then take this tip: {game}.'],
        walkers='cloak', extra='ghost', animal='cat', birds=(0.05, 0.05, 0.06)),
    'pvp': dict(
        talkers=[('Sir Bram', 'the arena champion'), ('Kestrel', 'the archery coach'), ('Old Mags', 'the blacksmith'),
                 ('Tamsin', 'a squire in training'), ('The Herald', 'who announces every duel'), ('Ivo', 'the shield painter'),
                 ('Captain Rook', 'of the city guard'), ('Dame Lysa', 'the retired duellist')],
        lines=['A good duel is all about timing. So is {game}. Try it.',
               'Aim a little higher than you think. Also, play {game} on your day off.',
               'I forged a hundred blades this week. Tonight I am playing {game}. Do the same!',
               'I practise every morning at the dummies. And every evening I play {game}.',
               'Hear ye! Today\'s pick from the Herald: {game}!',
               'Every shield tells a story. {game} tells a good one too.',
               'Quiet streets today. Go and train, or go and try {game}.',
               'I won forty duels and lost one. The one I lost taught me most. So did {game}.'],
        walkers='knight', extra='squire', animal='pigeon', birds=(0.6, 0.6, 0.65)),
    'open': dict(
        talkers=[('Juniper', 'the herbalist'), ('Old Fen', 'the fisherman'), ('Marlow', 'the painter'), ('Ada', 'the shepherd'),
                 ('Sola', 'the stargazer'), ('Ranger Pike', 'who keeps the trails'), ('Teo', 'a traveller resting by the fire'),
                 ('Wick', 'the windmill keeper')],
        lines=['Listen. Wind, birds, water. If you like this quiet, you will like {game}.',
               'Nothing bites today. That is fine. More time to think about {game}.',
               'I paint the hills every morning. They look a little like {game}.',
               'The sheep know every path here. I learned the rest from {game}.',
               'On clear nights you can see the whole galaxy from the stone circle. Then I play {game}.',
               'Follow the paths and the light pillars. And if you want a big world at home: {game}.',
               'I walked here from the far hills. Best company on the way was {game}.',
               'The windmill turns, the bread rises, and I play {game} while I wait.'],
        walkers='deer', extra='rabbit', animal='sheep', birds=(0.3, 0.3, 0.35)),
    'cozy': dict(
        talkers=[('Mabel', 'the baker'), ('Pip', 'the flower seller'), ('Grandpa Oak', 'who reads in the park'), ('Clementine', 'the cafe owner'),
                 ('Barnaby', 'the postman'), ('Hazel', 'the knitter'), ('Tumble', 'the street musician'), ('Fig', 'who knows every cat in town')],
        lines=['Warm buns, warm tea, and a warm game: {game}.',
               'Every flower here has a name. My favourite game has one too: {game}.',
               'I read a chapter, then I play a little {game}. Perfect afternoon.',
               'Sit down, have a cup! Everyone here is playing {game} this week.',
               'I deliver every letter in town. My own letter of advice: try {game}.',
               'I knitted a scarf while playing {game}. Two lovely things at once.',
               'This next tune is for {game}. One, two, three!',
               'There are eight cats in Kettleton. Pet them all! And then, {game}.'],
        walkers='critter', extra='critter', animal='cat', birds=(0.5, 0.35, 0.3)),
    'puzzle': dict(
        talkers=[('Unit Seven', 'a helpful robot'), ('Professor Quill', 'the riddle maker'), ('Lumi', 'a light spirit'), ('Gearwin', 'the city mechanic'),
                 ('Vela', 'the cartographer'), ('Bit', 'a very small robot'), ('Archivist Mox', 'keeper of the glass library'), ('Echo', 'who repeats things')],
        lines=['Calculating your taste... Result: {game}. Confidence: high.',
               'A riddle: what folds, glows and is worth playing? {game}, of course.',
               'Light always finds the shortest path. Your shortest path to fun: {game}.',
               'I fix the gears that turn the great cube. My break-time game is {game}.',
               'I mapped every street of Prism City twice. I mapped {game} three times.',
               'Beep! Bit recommends: {game}! Beep!',
               'Every book in the glass library mentions {game}. Well, one does.',
               '...{game}... {game}... sorry, that was the echo. Try {game}!'],
        walkers='robot', extra='robot', animal='cube', birds=(0.45, 0.95, 1.0)),
    'platformer': dict(
        talkers=[('Bounce', 'the town mascot'), ('Captain Spring', 'who tests every bounce pad'), ('Lolli', 'the candy maker'), ('Zip', 'the fastest kid in town'),
                 ('Grandma Gum', 'who still jumps higher than you'), ('Coach Hop', 'of the rooftop team'), ('Twirl', 'the balloon seller'), ('Nimbus', 'a cloud who lives here')],
        lines=['Boing! Want to go higher? Play {game}!',
               'Every pad in town gets tested twice. {game} passed my test too.',
               'This candy is sugar-free and the fun is free-free. Try {game}!',
               'I ran the whole town in a minute. Now I am racing in {game}.',
               'Back in my day we jumped uphill both ways. You kids have {game}.',
               'Roofs are for running. Weekends are for {game}.',
               'Pop the balloons around town, then pop open {game}.',
               'I float over Bounce Town all day. My favourite view is in {game}.'],
        walkers='jelly', extra='jelly', animal='bunny', birds=(1.0, 1.0, 1.0)),
}

ACTIVITY = {
    'horror': ('fortune', 'Madame Wisp\'s tent'),
    'pvp': ('dummies', 'The training yard'),
    'open': ('vistas', 'Five quiet viewpoints'),
    'cozy': ('cats', 'Eight cats to pet'),
    'puzzle': ('glyphs', 'The glyph pillars'),
    'platformer': ('balloons', 'Twelve balloons to pop'),
}

TOKENS = {'horror': ('ghost light', (0.55, 1.0, 0.65)), 'pvp': ('gold medal', (1.0, 0.8, 0.35)), 'open': ('blue feather', (0.5, 0.75, 1.0)),
          'cozy': ('sugar cube', (1.0, 0.95, 0.85)), 'puzzle': ('prism shard', (0.7, 0.6, 1.0)), 'platformer': ('star coin', (1.0, 0.85, 0.3))}


# ---------------------------------------------------------------------------------------------- models
def person(kind, col, acc, rng, b, gl):
    """a character about 1.6 m tall, facing -y"""
    k, kg = Kit(b, gl), None
    k.smooth = True
    skin = [(0.95, 0.8, 0.65), (0.8, 0.6, 0.45), (0.6, 0.42, 0.3), (0.98, 0.86, 0.75)][int(rng.integers(4))]
    if kind == 'cloak':
        k.cone(0, 0, 0, 0.42, 1.5, col, n=9)
        k.ball(0, 0, 1.38, 0.24, shade(col, 0.8), squash=1.1)
        k.cone(0, 0.02, 1.45, 0.27, 0.5, shade(col, 0.8), n=8)
        k.ball(0, -0.2, 1.38, 0.15, (0.05, 0.05, 0.06), squash=0.9)
        for s in (-1, 1):
            k.ball(s * 0.06, -0.31, 1.4, 0.03, (1.0, 0.85, 0.5), glow=True)
        k.cyl(0.36, -0.12, 0.6, 0.02, 0.9, (0.2, 0.15, 0.1), n=4)
        k.box(0.36, -0.12, 1.4, 0.16, 0.16, 0.2, acc, glow=True)
    elif kind == 'ghost':
        k.ball(0, 0, 1.2, 0.42, (0.6, 0.72, 0.66), squash=1.3, glow=True)
        for i in range(5):
            a = i / 5 * math.tau
            k.cone(math.cos(a) * 0.25, math.sin(a) * 0.25, 0.85, 0.16, -0.35, (0.55, 0.68, 0.62), n=5, glow=True)
        for s in (-1, 1):
            k.ball(s * 0.13, -0.36, 1.3, 0.06, (0.1, 0.15, 0.15))
        k.ball(0, -0.38, 1.12, 0.05, (0.1, 0.15, 0.15), squash=0.5)
    elif kind in ('knight', 'squire'):
        metal = (0.72, 0.74, 0.78)
        for s in (-1, 1):
            k.box(s * 0.12, 0, 0, 0.16, 0.2, 0.75, shade(col, 0.5))
        k.box(0, 0, 0.75, 0.5, 0.3, 0.6, metal if kind == 'knight' else (0.55, 0.42, 0.3))
        k.box(0, -0.16, 0.6, 0.36, 0.04, 0.72, col)
        k.cyl(0, 0, 1.35, 0.17, 0.3, metal if kind == 'knight' else skin, n=10)
        if kind == 'knight':
            k.box(0, -0.16, 1.47, 0.22, 0.03, 0.04, (0.05, 0.05, 0.06))
            k.cone(0, 0, 1.65, 0.08, 0.3, acc, n=6)
        else:
            k.ball(0, 0, 1.55, 0.18, (0.45, 0.3, 0.2), squash=0.6)
        k.box(-0.33, -0.05, 0.75, 0.08, 0.42, 0.55, acc)
        k.box(0.32, -0.1, 0.4, 0.05, 0.05, 1.0, (0.85, 0.88, 0.95))
        k.box(0.32, -0.1, 0.95, 0.2, 0.06, 0.05, (0.95, 0.8, 0.4))
    elif kind == 'robot':
        k.cyl(0, 0, 0.2, 0.35, 0.06, acc, n=14, glow=True)
        k.box(0, 0, 0.35, 0.5, 0.36, 0.6, col)
        k.box(0, -0.19, 0.5, 0.3, 0.02, 0.25, acc, glow=True)
        k.box(0, 0, 1.0, 0.42, 0.38, 0.36, shade(col, 1.15))
        k.box(0, -0.2, 1.1, 0.32, 0.02, 0.1, acc, glow=True)
        k.cyl(0, 0, 1.36, 0.02, 0.25, (0.6, 0.6, 0.7), n=4)
        k.gem(0, 0, 1.66, 0.07, 0.14, acc, glow=True)
        for s in (-1, 1):
            k.box(s * 0.32, 0, 0.45, 0.1, 0.1, 0.45, shade(col, 0.8))
    elif kind == 'jelly':
        k.ball(0, 0, 0.55, 0.55, col, squash=0.95)
        k.ball(-0.18, -0.3, 0.85, 0.12, (1, 1, 1), squash=0.6, glow=True)
        for s in (-1, 1):
            k.ball(s * 0.16, -0.48, 0.65, 0.09, (0.1, 0.08, 0.12))
            k.ball(s * 0.16, -0.54, 0.69, 0.03, (1, 1, 1), glow=True)
        k.ball(0, -0.5, 0.48, 0.07, (0.95, 0.4, 0.5), squash=0.5)
    elif kind == 'critter':
        k.ball(0, 0, 0.55, 0.42, col, squash=1.1)
        k.ball(0, -0.04, 1.15, 0.33, col)
        ears = int(rng.integers(3))
        for s in (-1, 1):
            if ears == 0:
                k.cone(s * 0.18, 0, 1.35, 0.1, 0.28, col, n=5)
            elif ears == 1:
                k.ball(s * 0.22, 0, 1.4, 0.11, col)
            else:
                k.box(s * 0.12, 0, 1.38, 0.08, 0.05, 0.4, col)
            k.ball(s * 0.11, -0.3, 1.2, 0.045, (0.08, 0.06, 0.06))
        k.ball(0, -0.33, 1.1, 0.05, (0.3, 0.2, 0.2))
        k.cyl(0, 0, 0.75, 0.44, 0.15, acc, n=12)
        if rng.random() < 0.5:
            k.cyl(0.38, -0.1, 0.45, 0.14, 0.2, (0.7, 0.5, 0.3), n=8)
        if rng.random() < 0.4:
            k.cyl(0, 0, 1.43, 0.24, 0.05, acc, n=12); k.cyl(0, 0, 1.46, 0.14, 0.18, acc, n=10)
    else:   # a traveller
        k.cyl(0, 0, 0, 0.16, 0.75, shade(col, 0.5), n=8)
        k.cyl(0, 0, 0.75, 0.25, 0.65, col, n=10)
        k.ball(0, 0, 1.55, 0.19, skin)
        k.cyl(0, 0, 1.66, 0.34, 0.04, acc, n=12); k.cyl(0, 0, 1.68, 0.2, 0.18, acc, n=10)
        k.box(0, 0.2, 0.8, 0.35, 0.2, 0.45, (0.5, 0.38, 0.25))


def animal(kind, col, rng, b, gl):
    k = Kit(b, gl)
    k.smooth = True
    if kind == 'cat':
        k.ball(0, 0, 0.3, 0.22, col, squash=0.8)
        k.ball(0, -0.25, 0.42, 0.15, col)
        for s in (-1, 1):
            k.cone(s * 0.08, -0.25, 0.53, 0.05, 0.11, col, n=4)
            k.ball(s * 0.05, -0.38, 0.45, 0.025, (0.9, 0.9, 0.3), glow=True)
        k.cyl(0, 0.22, 0.32, 0.03, 0.4, col, n=5, R=rot_x(-0.6))
        for sx in (-0.1, 0.1):
            for sy in (-0.12, 0.12):
                k.cyl(sx, sy, 0, 0.03, 0.2, col, n=4)
    elif kind == 'deer':
        k.ball(0, 0, 0.95, 0.38, col, squash=0.7, seed=3)
        k.box(0, 0, 0.75, 0.4, 0.9, 0.4, col)
        for sx in (-0.13, 0.13):
            for sy in (-0.35, 0.35):
                k.cyl(sx, sy, 0, 0.04, 0.8, shade(col, 0.7), n=4)
        k.cyl(0, -0.5, 1.0, 0.08, 0.45, col, n=5, R=rot_x(0.5))
        k.ball(0, -0.62, 1.42, 0.14, col)
        for s in (-1, 1):
            k.cyl(s * 0.07, -0.6, 1.55, 0.015, 0.3, (0.75, 0.65, 0.5), n=4, R=rot_y(s * 0.4))
        k.ball(0, 0.45, 1.0, 0.07, (1, 1, 1))
    elif kind == 'rabbit' or kind == 'bunny':
        k.ball(0, 0, 0.18, 0.18, col, squash=0.85)
        k.ball(0, -0.15, 0.3, 0.12, col)
        for s in (-1, 1):
            k.box(s * 0.05, -0.13, 0.4, 0.04, 0.03, 0.2, col)
        k.ball(0, 0.18, 0.2, 0.05, (1, 1, 1))
    elif kind == 'sheep':
        for i in range(6):
            k.ball(math.cos(i) * 0.15, math.sin(i * 1.3) * 0.2, 0.6, 0.25, (0.95, 0.95, 0.92))
        k.ball(0, -0.4, 0.62, 0.14, (0.2, 0.18, 0.18))
        for sx in (-0.12, 0.12):
            for sy in (-0.2, 0.2):
                k.cyl(sx, sy, 0, 0.035, 0.45, (0.2, 0.18, 0.18), n=4)
    elif kind == 'pigeon':
        k.ball(0, 0, 0.12, 0.1, col, squash=0.8); k.ball(0, -0.09, 0.2, 0.06, col); k.cone(0, -0.15, 0.2, 0.02, -0.05, (0.9, 0.7, 0.3), n=4, R=rot_x(math.pi / 2))
    elif kind == 'cube':
        k.box(0, 0, 0.6, 0.5, 0.5, 0.5, col, glow=True)
        k.box(0, 0, 0.55, 0.62, 0.62, 0.04, (0.45, 0.95, 1.0), glow=True)


# ---------------------------------------------------------------------------------------------- the life of one city
from .chatter import CHAT, HELLO


class Life:
    def __init__(self, city):
        self.c = city
        self.h = city.h
        self.g = city.g
        self.genre = city.genre
        self.P = PEOPLE[self.genre]
        self.rng = np.random.default_rng(sum(map(ord, self.genre)) + 11)
        self.figs = {}                         # the figures made in Blender, by name (empty in the old look)
        self.walkers, self.talkers, self.animals, self.flocks = [], [], [], []
        self.strollers = []
        self.tokens = []
        self.posters = []
        self.act = None
        self.t = 0.0

    # ================================================================ static parts, built with the city's builders
    def build_static(self):
        """called while the city's builders are open: posters, stalls, benches, the activity's props"""
        c, k = self.c, self.c.k
        self._posters()
        self._stall_covers()
        getattr(self, '_static_' + ACTIVITY[self.genre][0])()

    def _posters(self):
        """covers of games from every genre on the house fronts, so you see many games just by walking around"""
        c = self.c
        if self.genre == 'open':
            self._notice_board()
            return
        if not c.fronts:
            return
        rng = self.rng
        mine = [g for g in GAMES if g[3] == self.genre]
        others = [g for g in GAMES if g[3] != self.genre]
        rng.shuffle(others)
        pool = mine + others[:10]
        fronts = [f for f in c.fronts if f[3] >= 5.2]
        rng.shuffle(fronts)
        used = []
        for gm in pool:
            spot = None
            for f in fronts:
                if all(math.hypot(f[0] - u[0], f[1] - u[1]) > 25 for u in used):
                    spot = f; break
            if spot is None:
                break
            fronts.remove(spot); used.append(spot)
            x, y, face, h, w = spot
            a = math.radians(face)
            fx, fy = math.sin(a), -math.cos(a)
            out = 0.46 if c.art else 0.2                                 # the new houses' upper floors lean over the street
            px, py = x + fx * out, y + fy * out
            ox, oy = math.cos(a) * min(w * 0.28, 2.2), math.sin(a) * min(w * 0.28, 2.2)   # beside the door, upstairs
            pw, ph = 1.5, 1.95
            z0 = min(h - ph - 0.4, 3.3)
            px += ox; py += oy
            c.k.box(px - fx * 0.03, py - fy * 0.03, z0 - 0.12, pw + 0.24, 0.06, ph + 0.24, (0.95, 0.82, 0.45), R=rot_z(a))
            if c.art:
                c.notes.posters.append((x, y)); c.notes.boards.append(('hall_frame', px - fx * 0.03, py - fy * 0.03, z0, face, dict(sx=pw, sy=pw, sz=pw)))
            card(c.node, self.g.world.cover_tex(gm[0]), -pw / 2, pw / 2, 0, ph, Point3(px + fx * 0.02, py + fy * 0.02, z0), face)
            c.k.box(px + fx * 0.25, py + fy * 0.25, z0 + ph + 0.15, 0.5, 0.12, 0.08, (0.2, 0.18, 0.2), R=rot_z(a))
            px, py = px - fx * (out - 0.2), py - fy * (out - 0.2)                      # where it is used stays as it was
            c.lamp((px + fx * 1.0, py + fy * 1.0, z0 + ph + 0.3), (1.0, 0.92, 0.75), 0.2)
            ix, iy = px + fx * 3.2, py + fy * 3.2
            c.items.append((Point3(ix, iy, 1.6), f'Look at the poster: {gm[1]}', ('game', gm[0]), 3.4))
            self.posters.append((gm[0], px, py))

    def _notice_board(self):
        """the village notice board in The Wildlands: six game covers pinned up by travellers"""
        c, k = self.c, self.c.k
        x, y = 13.0, c.y0 + 26.0
        z = c.gz(x, y)
        k.box(x, y + 0.1, z + 0.6, 7.6, 0.25, 4.6, (0.45, 0.32, 0.2))
        k.roof(x, y + 0.1, z + 5.2, 8.4, 1.4, 0.8, (0.5, 0.3, 0.22), R=rot_z(math.pi / 2))
        for s_ in (-3.6, 3.6):
            k.box(x + s_, y + 0.1, z - 0.5, 0.25, 0.25, 6.0, (0.38, 0.26, 0.16))
        c.rects.append((x - 3.9, y - 0.2, x + 3.9, y + 0.4))
        pool = [g for g in GAMES if g[3] == 'open'][:2] + [g for g in GAMES if g[3] != 'open'][::4][:4]
        for i, gm in enumerate(pool):
            cx_, cz = x - 2.4 + (i % 3) * 2.4, z + 3.0 - (i // 3) * 2.2
            card(c.node, self.g.world.cover_tex(gm[0]), -0.8, 0.8, 0, 1.6 * 1.0, Point3(cx_, y - 0.06, cz - 0.6), 0)
            c.items.append((Point3(cx_, y - 2.2, z + 1.5), f'Look at the notice: {gm[1]}', ('game', gm[0]), 1.3))
            self.posters.append((gm[0], cx_, y))
        tex = boards.plaque(g_root(), 'NOTICE BOARD', 'Games the travellers recommend', 900, 200, True)
        card(c.node, tex, -2.6, 2.6, -0.45, 0.45, Point3(x, y - 0.07, z + 4.75), 0)
        c.lamp((x, y - 2, z + 4), (1.0, 0.85, 0.6), 0.08)

    def _stall_covers(self):
        """each market stall shows a game cover on its front, so the market is also a little game shop"""
        c = self.c
        stalls = getattr(c, 'stalls', [])
        rng = self.rng
        pool = list(GAMES)
        rng.shuffle(pool)
        seen = {p[0] for p in self.posters}
        pool = [g for g in pool if g[0] not in seen] + [g for g in pool if g[0] in seen]
        for i, (x, y, side, name) in enumerate(stalls):
            gm = pool[i % len(pool)]
            face = -90 if side > 0 else 90          # the card faces the avenue
            a = math.radians(face)
            fx, fy = math.sin(a), -math.cos(a)
            q = 0.475 if c.art else 0.75
            cx, cy = x + fx * q, y + fy * q
            card(c.node, self.g.world.cover_tex(gm[0]), -0.55, 0.55, 0, 0.72, Point3(cx, cy, 0.18), face)
            tex = boards.plaque(g_root(), name.upper(), f'Today\'s game pick: {gm[1][:22]}', 700, 170, False, self.h.col)
            card(c.node, tex, -1.5, 1.5, -0.36, 0.36, Point3(x + fx * (1.56 if c.art else 0.95), y + fy * (1.56 if c.art else 0.95), 2.52 if c.art else 2.95), face)
            if c.art:
                from .cities import card_board
                card_board(c, x + fx * 1.525, y + fy * 1.525, 2.52, face, 3.0, 0.72)
            c.items.append((Point3(x + fx * 2.2, y + fy * 2.2, 1.4), f'{name} stall: look at {gm[1]}', ('game', gm[0]), 1.8))
            self.posters.append((gm[0], x, y))

    def _bench(self, x, y, a, col=(0.5, 0.36, 0.24)):
        k = self.c.k
        z = self.c.gz(x, y)
        kk = k.sub(x, y, z, R=rot_z(a))
        kk.box(0, 0, 0.42, 1.8, 0.5, 0.08, col)
        kk.box(0, 0.22, 0.5, 1.8, 0.06, 0.45, col)
        for s in (-0.8, 0.8):
            kk.box(s, 0, 0, 0.08, 0.45, 0.42, (0.2, 0.18, 0.18))
        self.c.circles.append((x, y, 0.7))
        if self.c.art:
            self.c.notes.benches.append((x, y, a))

    # ---------------------------------------------------------------- the six activities: their props
    def _static_fortune(self):
        c, k = self.c, self.c.k
        park = next((p for p in c.parks if p[0] == ('park', 1)), c.parks[0])
        x, y = park[1] + 6, park[2] + 4
        for i in range(10):
            a = i / 10 * math.tau
            k.box(x + math.cos(a) * 3, y + math.sin(a) * 3, 0, 1.9, 0.1, 3.2, (0.38, 0.12, 0.35) if i % 2 else (0.55, 0.2, 0.5), R=rot_z(a + math.pi / 2))
        k.cone(x, y, 3.0, 3.6, 2.6, (0.3, 0.1, 0.28), n=10)
        k.star(x, y, 5.9, 0.4, (1.0, 0.85, 0.5), glow=True)
        k.cyl(x, y, 0, 0.5, 0.8, (0.3, 0.2, 0.15), n=8)
        k.ball(x, y, 1.05, 0.3, (0.6, 0.9, 1.0), glow=True)
        c.lamp((x, y, 2), (0.6, 0.5, 1.0), 0.1)
        c.circles.append((x, y, 0.6))
        self.fortune = (x, y)

    def _static_dummies(self):
        c, k = self.c, self.c.k
        park = next((p for p in c.parks if p[0] == ('park', 0)), c.parks[0])
        cx, cy = park[1], park[2]
        k.box(cx, cy, -0.2, 18, 14, 0.25, (0.78, 0.68, 0.5))
        self.dummy_spots = []
        for i in range(6):
            x, y = cx - 7.5 + (i % 3) * 7.5, cy - 3 + (i // 3) * 6
            k.cyl(x, y, 0, 0.12, 1.0, (0.45, 0.32, 0.2), n=6)
            self.dummy_spots.append((x, y))
            c.circles.append((x, y, 0.45))
        for s in (-1, 1):
            k.box(cx + s * 9.2, cy, 0, 0.2, 14, 1.0, (0.45, 0.32, 0.2))
        c.k.box(cx, cy + 7.2, 0, 18, 0.2, 1.0, (0.45, 0.32, 0.2))

    def _static_vistas(self):
        c = self.c
        y0 = c.y0
        spots = [(-35.0, y0 + 110, 'the lake shines below, birds skim the water'), (95.0, y0 + 205, 'the stone circle and the far hills'),
                 (70.0, y0 + 128, 'from windmill hill you see the whole valley'), (-120.0, y0 + 230, 'the great tree, older than the mountains'),
                 (10.0, y0 + 262, 'the far mountains, snow catching the light')]
        self.vista_spots = []
        for (x, y, line) in spots:
            self._bench(x, y, 0.0)
            self.vista_spots.append((x, y, line))
            c.items.append((Point3(x, y - 1.0, c.gz(x, y) + 1.2), 'Sit on the bench and take in the view', ('mg', 'life', 'vista', len(self.vista_spots) - 1), 1.8))

    def _static_cats(self):
        pass

    def _static_glyphs(self):
        c, k = self.c, self.c.k
        px, py = c.plaza
        self.glyph_spots = []
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            x, y = px + math.cos(a) * 15, py + math.sin(a) * 15
            k.box(x, y, 0, 1.4, 1.4, 3.0, (0.14, 0.16, 0.26))
            k.box(x, y, 3.0, 1.6, 1.6, 0.2, (0.45, 0.95, 1.0), glow=True)
            c.rects.append((x - 0.7, y - 0.7, x + 0.7, y + 0.7))
            self.glyph_spots.append((x, y))
            fx, fy = (px - x), (py - y); d = math.hypot(fx, fy); fx, fy = fx / d, fy / d
            c.items.append((Point3(x + fx * 1.6, y + fy * 1.6, 1.4), 'Turn the glyph pillar', ('mg', 'life', 'glyph', i), 1.8))

    def _static_balloons(self):
        pass

    # ================================================================ moving parts, after the city's geometry is made
    def build_moving(self):
        c = self.c
        rng = self.rng
        P = self.P
        g = self.genre
        palette = c.info['walls'] + [shade(x, 0.8) for x in c.info['roofs']]
        # --- the townsfolk who walk around
        if g == 'open':
            self._wildlife()
            for i, trail in enumerate(getattr(c, 'trails', [])[:4]):
                node = self._person(f'hiker{i}', 'traveller', palette[i % len(palette)], c.info['glass'][0], rng)
                self.strollers.append(dict(node=node, kind='poly', path=trail, u=rng.uniform(0, 1), dir=1, speed=0.8,
                                           float=False, hop=False, ph=rng.uniform(0, 6), pause=0.0))
        else:
            nodes, edges = self._street_graph()
            n_walk = 58 if g != 'horror' else 26
            for i in range(n_walk):
                kind = P['walkers'] if i % 3 else P['extra']
                if g == 'horror' and i % 2 == 0:
                    kind = 'ghost'
                node = self._person(f'walker{i}', kind, palette[int(rng.integers(len(palette)))], c.info['glass'][int(rng.integers(len(c.info['glass'])))], rng)
                a = int(rng.integers(len(nodes)))
                w = dict(node=node, graph=(nodes, edges), at=a, to=None, t=0.0, speed=rng.uniform(1.0, 1.7) * (0.7 if kind == 'ghost' else 1.0),
                         side=1 if rng.random() < 0.5 else -1, float=kind == 'ghost', hop=kind == 'jelly', pause=rng.uniform(0, 3), ph=rng.uniform(0, 6))
                self._next_leg(w)
                self.walkers.append(w)
            # --- animals
            n_an = 8 if g == 'cozy' else 5
            for i in range(n_an):
                kind = P['animal']
                col = [(0.1, 0.1, 0.12), (0.95, 0.6, 0.3), (0.95, 0.95, 0.92), (0.55, 0.55, 0.6), (0.6, 0.45, 0.35)][i % 5] if kind == 'cat' else \
                    (0.55, 0.58, 0.65) if kind == 'pigeon' else (0.3, 0.25, 0.5) if kind == 'cube' else (0.98, 0.96, 0.95)
                node = self._beast(f'animal{i}', kind, col, rng)
                park = c.parks[i % len(c.parks)]
                hx, hy = park[1] + rng.uniform(-8, 8), park[2] + rng.uniform(-8, 8)
                an = dict(node=node, home=(hx, hy), pos=[hx, hy], tgt=[hx, hy], speed=0.8 if kind != 'cube' else 1.5, pause=0, kind=kind, z=0.0, petted=False)
                self.animals.append(an)
        # --- shoppers strolling up and down the market, and people walking around the big landmark
        if g != 'open':
            y0 = c.y0
            px_, py_ = c.plaza
            ring_r = {'horror': 26.0, 'pvp': 25.5, 'cozy': 15.0, 'puzzle': 13.5, 'platformer': 9.5}[g]
            paths = []
            for i in range(16 if g != 'horror' else 8):
                side = -1 if i % 2 else 1
                paths.append(('line', [(side * 2.4, y0 + 8), (side * 2.4, y0 + 70)]))
            for i in range(12 if g != 'horror' else 8):
                paths.append(('ring', (px_, py_, ring_r + (i % 3) * 1.2)))
            for i, (pk, path) in enumerate(paths):
                kind = P['walkers'] if i % 3 else P['extra']
                if g == 'horror' and i % 3 == 0:
                    kind = 'ghost'
                node = self._person(f'stroller{i}', kind, palette[int(rng.integers(len(palette)))], c.info['glass'][int(rng.integers(len(c.info['glass'])))], rng)
                self.strollers.append(dict(node=node, kind=pk, path=path, u=rng.uniform(0, 1), dir=1 if rng.random() < 0.5 else -1,
                                           speed=rng.uniform(0.9, 1.4), float=kind == 'ghost', hop=kind == 'jelly', ph=rng.uniform(0, 6),
                                           pause=0.0))
        # --- stall keepers and little groups chatting on corners
        if g != 'open':
            self._crowds(palette)
        # --- the characters you can talk to
        self._talkers()
        # --- birds circling overhead
        for i in range(3 if g != 'platformer' else 0):
            b = Fine(False); k = Kit(b, b)
            for j in range(7):
                a = j / 7 * math.tau
                r = 6 + (j % 3) * 1.5
                for s in (-1, 1):
                    k.box(math.cos(a) * r + s * 0.25, math.sin(a) * r, j * 0.4, 0.5, 0.12, 0.03, P['birds'], R=rot_z(a) @ rot_y(s * 0.4))
            fx = self.rng.uniform(-c.W / 3, c.W / 3); fy = c.y0 + self.rng.uniform(40, c.D - 30)
            fl = folk.figure(c.node, 'flock', (P['birds'], P['birds']), i, None, f'birds{i}'); node = fl.node if fl else c.part('birds', b, (fx, fy, 26 + i * 4), glow=g == 'puzzle'); node.setPos(fx, fy, 26 + i * 4)
            self.flocks.append((node, 18 + i * 6))
        # --- things to collect
        self._tokens()
        # --- the activity's moving parts
        getattr(self, '_moving_' + ACTIVITY[self.genre][0])()

    def _crowds(self, palette):
        c, rng = self.c, self.rng
        P = self.P
        self.idlers = []
        spots = []
        for (x, y, side, name) in getattr(c, 'stalls', []):
            spots.append((x + side * 1.2, y, -90 * side, 'vendor'))
        px, py = c.plaza
        for (dx, dy) in ((-20, -24), (20, -24), (-24, 22), (24, 22)):
            gx, gy = px + dx, py + dy
            for j in range(3):
                a = j / 3 * math.tau
                x, y = gx + math.cos(a) * 1.1, gy + math.sin(a) * 1.1
                spots.append((x, y, math.degrees(math.atan2(gx - x, -(gy - y))), 'chat'))
        for p in c.parks[:6]:
            gx, gy = p[1] - 7, p[2] + 7
            for j in range(2):
                x, y = gx + (j - 0.5) * 1.6, gy
                spots.append((x, y, 90 if j == 0 else -90, 'chat'))
        for i, (x, y, h, kind) in enumerate(spots):
            pk = P['walkers'] if i % 2 else P['extra']
            if self.genre == 'horror' and kind == 'chat' and i % 3 == 0:
                pk = 'ghost'
            node = self._person(f'idler{i}', pk, palette[int(rng.integers(len(palette)))], c.info['glass'][int(rng.integers(len(c.info['glass'])))], rng)
            node.setPos(x, y, 0); node.setH(h)
            c.circles.append((x, y, 0.4))
            self.idlers.append(dict(node=node, h=h, ph=rng.uniform(0, 6), kind=kind, ghost=pk == 'ghost'))

    def line_up(self, x, y):
        """every kind of person and animal in a row, for pictures (COZY_FOLK=<genre>,line)"""
        rng = np.random.default_rng(3); cols = [(0.35, 0.45, 0.6), (0.62, 0.36, 0.26), (0.42, 0.5, 0.34), (0.7, 0.58, 0.36)]; out = []
        for i, kind in enumerate(('cloak', 'ghost', 'knight', 'squire', 'robot', 'jelly', 'critter', 'traveller', 'cat', 'deer', 'rabbit', 'sheep', 'pigeon', 'cube')):
            n = self._person('line-' + kind, kind, cols[i % 4], (0.95, 0.72, 0.35), rng) if i < 8 else self._beast('line-' + kind, kind, (0.62, 0.5, 0.38), rng); n.setPos(x - 9.1 + i * 1.4, y, self.c.gz(x, y)); out.append(n)
        return out

    def _person(self, name, kind, col, acc, rng, which=None):
        """someone in this city: the figure made in Blender (folk.py), or the old shape"""
        f = folk.figure(self.c.node, kind, folk.dyes(kind, col, acc, name), folk.seed_of(self.genre + name), which, name)
        if f is not None:
            self.figs[name] = f; return f.node
        b, gl = Fine(False), Fine(False); person(kind, col, acc, rng, b, gl); return self._node(name, b, gl)

    def _beast(self, name, kind, col, rng):
        f = folk.figure(self.c.node, kind, (col, col), folk.seed_of(self.genre + name), None, name)
        if f is not None:
            self.figs[name] = f; return f.node
        b, gl = Fine(False), Fine(False); animal(kind, col, rng, b, gl); return self._node(name, b, gl)

    def _fig(self, node):
        """the Blender figure behind a node, or None for an old shape"""
        return self.figs.get(node.getName())

    def _node(self, name, b, gl):
        n = NodePath(name)
        n.reparentTo(self.c.node)
        v, f = cylinder(0.42, 0.02, 10, 0.012); b.add(v, f, shade(self.c.info['ground'], 0.45))
        n.attachNewNode(b.node(name + '-lit'))
        if gl.P or gl.S:
            look.unlit(n.attachNewNode(gl.node(name + '-glow')))
        return n

    # ---------------------------------------------------------------- streets as a graph for walkers
    def _street_graph(self):
        c = self.c
        xs, ys = c.xs[1:-1], c.ys[:-1]
        nodes = []
        idx = {}
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                if x == 0 and abs(y - c.plaza[1]) < 1:
                    continue
                idx[(i, j)] = len(nodes)
                nodes.append((x, y + (4 if j == 0 else 0)))
        edges = {n: [] for n in range(len(nodes))}
        for (i, j), n in idx.items():
            for (di, dj) in ((1, 0), (0, 1)):
                m = idx.get((i + di, j + dj))
                if m is None:
                    continue
                if di == 0 and xs[i] == 0 and ys[j] < c.plaza[1] < ys[j + 1]:
                    continue
                if dj == 0 and abs(ys[j] - c.plaza[1]) < 1:
                    continue
                edges[n].append(m); edges[m].append(n)
        return nodes, edges

    def _next_leg(self, w):
        nodes, edges = w['graph']
        nb = edges[w['at']]
        if not nb:
            w['to'] = w['at']; return
        choices = [n for n in nb if n != w.get('prev')] or nb
        w['prev'] = w['at']
        w['to'] = random.choice(choices)
        w['t'] = 0.0

    def _wildlife(self):
        c, rng = self.c, self.rng
        y0 = c.y0; wild = folk.assets3d.on() and folk.model('folk_horse_saddled') is not None                # with the Blender animals the valley has its own hunters and herds (wildrange.py)
        herds = [('deer', (0.62, 0.45, 0.3), (40.0, y0 + 170), 6, 12), ('deer', (0.58, 0.42, 0.28), (-90.0, y0 + 120), 5, 10),
                 ('rabbit', (0.75, 0.65, 0.55), (-20.0, y0 + 90), 6, 8), ('rabbit', (0.85, 0.82, 0.78), (60.0, y0 + 250), 5, 8),
                 ('sheep', (1, 1, 1), (0.0, y0 + 40), 7, 9)]
        herds = herds[-1:] if wild else herds; n = 0
        for kind, col, (hx, hy), count, rad in herds:
            for i in range(count):
                node = self._beast(f'animal{n}', kind, col, rng); n += 1
                if kind == 'sheep':
                    a = rng.uniform(0, math.tau); r = rng.uniform(16, 22)
                    px, py = hx + math.cos(a) * r, hy + math.sin(a) * r
                else:
                    px, py = hx + rng.uniform(-rad, rad), hy + rng.uniform(-rad, rad)
                self.animals.append(dict(node=node, home=(px, py), pos=[px, py], tgt=[px, py], speed=0.9 if kind != 'rabbit' else 2.4,
                                         pause=rng.uniform(0, 4), kind=kind, z=0.0, rad=rad, petted=False))
        if wild:
            from .wildrange import Range
            c.range = Range(self)

    # ---------------------------------------------------------------- talkers
    def _talk_spots(self):
        c = self.c
        if self.genre == 'open':
            y0 = c.y0
            pier = next((s for s in c.shrines if s['title'] == 'The Lake Pier'), None)
            spots = [(-14.0, y0 + 30, 0), (-45.0, y0 + 121.6, 125) if pier else (-30.0, y0 + 110, 0), (62.0, y0 + 112, 0), (8.0, y0 + 52, 180),
                     (74.0, y0 + 222, 0), (6.0, y0 + 10, 0), (32.0, y0 + 84, 0), (-60.0, y0 + 205, 0)]
            return spots
        spots = [(5.0, c.y0 + 9, 0)]
        px, py = c.plaza
        spots += [(px - 14, py - 20, 0), (px + 14, py - 20, 0)]
        for p in c.parks:
            if p[0][0] in ('park', 'board'):
                spots.append((p[1] + 5, p[2] - 7, 0))
        return spots[:8]

    def _talkers(self):
        c, rng = self.c, self.rng
        gi = GENRE_ORDER.index(self.genre)
        mine = [g for g in GAMES if g[3] == self.genre]
        rest = []
        for k in range(1, 6):
            gg = GENRE_ORDER[(gi + k) % 6]
            rest.append([g for g in GAMES if g[3] == gg])
        picks = [mine[0], rest[0][gi % 4], rest[1][(gi + 1) % 4], rest[2][(gi + 2) % 4], mine[1], rest[3][(gi + 3) % 4], rest[4][gi % 4], rest[0][(gi + 2) % 4]]
        palette = c.info['walls']
        for i, (x, y, h) in enumerate(self._talk_spots()):
            name, role = self.P['talkers'][i]
            kind = self.P['walkers'] if i % 2 == 0 else self.P['extra']
            if self.genre == 'horror' and name == 'Pale Agnes':
                kind = 'ghost'
            if self.genre == 'open':
                kind = 'traveller'
            if self.genre == 'horror' and name == 'Madame Wisp':
                x, y = self.fortune[0] - 1.6, self.fortune[1]
            if folk.assets3d.on():
                kind = folk.kind_of(name, (self.P['walkers'], self.P['extra'], kind), kind)
            fig = folk.figure(c.node, kind, folk.dyes(kind, None, None, name), folk.seed_of(name), folk.role(name)[0], f'talker{i}')
            b, gl = Fine(False), Fine(False)
            if fig is None:
                person(kind, palette[i % len(palette)], c.info['glass'][0], rng, b, gl)
            # a little floating speech bubble so you can tell who wants to talk
            kb = Kit(gl, gl)
            kb.ball(0, 0, 2.25, 0.22, (1, 1, 1), squash=0.8, glow=True)
            kb.cone(0.08, 0, 2.0, 0.08, 0.15, (1, 1, 1), n=4, glow=True)
            for j in (-1, 0, 1):
                kb.ball(j * 0.08, -0.2, 2.25, 0.03, (0.3, 0.3, 0.4), glow=True)
            if fig is None:
                node = self._node(f'talker{i}', b, gl)
            else:
                node = fig.node; self.figs[f'talker{i}'] = fig; _, tools, fig.job = folk.role(name); fig.play(fig.job); node.setScale(folk.SMALL.get(name, 1.0))
                for q in tools:
                    fig.hold(q)
                if fig.hold('bubble') is None:
                    look.unlit(node.attachNewNode(gl.node(f'talker{i}-glow')))
            z = c.gz(x, y)
            node.setPos(x, y, z); node.setH(h)
            gm = picks[i % len(picks)]
            ip = Point3(x, y, z + 1.4)
            c.items.append((ip, f'Talk to {name}, {role}', ('mg', 'life', 'talk', i), 2.0))
            c.circles.append((x, y, 0.45))
            self.talkers.append(dict(node=node, name=name, role=role, game=gm, line=self.P['lines'][i], x=x, y=y, h=h, ph=rng.uniform(0, 6)))

    # ---------------------------------------------------------------- collectibles
    def _tokens(self):
        c, rng = self.c, self.rng
        name, col = TOKENS[self.genre]
        spots = []
        if self.genre == 'open':
            for i in range(20):
                for _ in range(40):
                    x = rng.uniform(-c.W / 2 + 10, c.W / 2 - 10); y = rng.uniform(c.y0 + 15, c.y0 + c.D - 10)
                    if c.wild_h(x, y) > -0.5 and all(math.hypot(x - s[0], y - s[1]) > 25 for s in spots):
                        spots.append((x, y, c.wild_h(x, y) + 0.9)); break
        else:
            roofs = list(c.roofs)
            rng.shuffle(roofs)
            n_roof = 9 if self.genre == 'platformer' else 0
            for (x, y, h, fw, fd) in roofs[:n_roof]:
                spots.append((x, y, h + 0.9))
            if c.tower_top:
                spots.append((c.tower_top[0] - 2, c.tower_top[1], c.tower_top[2] + 0.9))
            # alleys between houses, park corners and quiet ends of streets
            for (role, cx, cy, x0, y0, x1, y1) in c.parks:
                spots.append((x0 + 3, y1 - 3, 0.9))
            for f in c.fronts:
                if len(spots) >= 20:
                    break
                if rng.random() < 0.12:
                    a = math.radians(f[2])
                    bx, by = -math.sin(a), math.cos(a)   # behind the house
                    sx, sy = f[0] + bx * 13, f[1] + by * 13
                    if all(math.hypot(sx - s[0], sy - s[1]) > 18 for s in spots):
                        spots.append((sx, sy, 0.9))
            while len(spots) < 20:
                x = float(rng.choice(c.xs[1:-1])) + rng.uniform(-3, 3); y = c.y0 + rng.uniform(12, c.D - 12)
                spots.append((x, y, 0.9))
        got = self.g.save.d.setdefault('tokens', {}).setdefault(self.genre, [])
        for i, (x, y, z) in enumerate(spots[:20]):
            b = Fine(False); k = Kit(b, b)
            if self.genre == 'horror':
                k.ball(0, 0, 0, 0.25, col, glow=True); k.ball(0, 0, 0.18, 0.12, (1, 1, 1), glow=True)
            elif self.genre == 'pvp':
                k.cyl(0, 0, -0.3, 0.3, 0.07, col, n=14, R=rot_x(math.pi / 2), glow=True); k.box(0, 0, 0.0, 0.12, 0.02, 0.4, (0.8, 0.2, 0.2), glow=True)
            elif self.genre == 'open':
                k.box(0, 0, -0.3, 0.06, 0.02, 0.6, col, glow=True)
                for j in range(5):
                    k.box(0.06, 0, -0.2 + j * 0.1, 0.18, 0.015, 0.06, col, R=rot_y(0.5), glow=True)
            elif self.genre == 'cozy' and c.art:                              # a sugar lump: soft edges, each side its own tone, a few bright grains
                for s, q in ((0.30, 0.26), (0.26, 0.30)):
                    k.box(0, 0, -q / 2, s, 0.26, q, (0.74, 0.62, 0.50), glow=True)
                k.box(0, 0, -0.13, 0.26, 0.30, 0.26, (0.86, 0.76, 0.62), glow=True); k.box(0, 0, 0.145, 0.25, 0.25, 0.012, (1.0, 0.95, 0.84), glow=True)
                for j in range(9):
                    k.box(math.sin(j * 2.4) * 0.10, -0.150, math.cos(j * 3.1) * 0.10, 0.018, 0.006, 0.018, (1.0, 0.97, 0.88), glow=True); k.box(math.sin(j * 1.7) * 0.10, 0.150, math.cos(j * 2.3) * 0.10, 0.018, 0.006, 0.018, (1.0, 0.97, 0.88), glow=True)
            elif self.genre == 'cozy':
                k.box(0, 0, -0.15, 0.3, 0.3, 0.3, col, glow=True)
            elif self.genre == 'puzzle':
                k.gem(0, 0, 0, 0.22, 0.6, col, glow=True)
            else:
                k.cyl(0, 0, -0.32, 0.32, 0.08, col, n=16, R=rot_x(math.pi / 2), glow=True); k.star(0, -0.05, 0, 0.18, (1, 1, 1), glow=True)
            node = c.part(f'token{i}', b, (x, y, z), glow=True)
            if i in got:
                node.hide()
            self.tokens.append(dict(node=node, x=x, y=y, z=z, i=i))

    # ---------------------------------------------------------------- activities: moving parts
    def _moving_fortune(self):
        self.act = dict(kind='fortune')

    def _moving_dummies(self):
        self.dummies = []
        for i, (x, y) in enumerate(self.dummy_spots):
            b = Fine(False); k = Kit(b, b)
            k.ball(0, 0, 0.6, 0.35, (0.85, 0.75, 0.5), squash=1.4); k.ball(0, 0, 1.25, 0.22, (0.85, 0.75, 0.5))
            k.box(0, 0, 0.75, 1.1, 0.12, 0.1, (0.6, 0.45, 0.3))
            k.cyl(0, -0.36, 0.75, 0.25, 0.03, (0.85, 0.2, 0.2), n=12, R=rot_x(math.pi / 2))
            node = self.c.shape('iro_dummy', (x, y, 0.95)) or self.c.part(f'dummy{i}', b, (x, y, 0.95))
            self.dummies.append(dict(node=node, wob=0.0))
            self.c.items.append((Point3(x, y - 1.2, 1.3), 'Strike the training dummy', ('mg', 'life', 'strike', i), 1.6))
        self.act = dict(kind='dummies', hits=0)

    def _moving_vistas(self):
        self.act = dict(kind='vistas')

    def _moving_cats(self):
        self.act = dict(kind='cats')
        for j, an in enumerate(self.animals):
            ip = Point3(an['pos'][0], an['pos'][1], 0.6)
            an['item'] = ip
            self.c.items.append((ip, 'Pet the cat', ('mg', 'life', 'pet', j), 1.4))

    def _moving_glyphs(self):
        cols = [(0.45, 0.95, 1.0), (0.8, 0.55, 1.0), (1.0, 0.85, 0.5), (0.5, 1.0, 0.6)]
        self.glyph_cols = cols
        self.glyph_state = [1, 2, 3, 2]
        self.glyph_target = 0
        self.glyph_nodes = []
        for i, (x, y) in enumerate(self.glyph_spots):
            b = Fine(False); k = Kit(b, b)
            k.gem(0, 0, 0, 0.5, 1.2, (1, 1, 1), glow=True)
            k.ring(0, 0, 0, 0.8, 0.05, (1, 1, 1), n=20, R=rot_x(math.pi / 2), glow=True)
            node = self.c.part(f'glyph{i}', b, (x, y, 4.4), glow=True)
            self.glyph_nodes.append(node)
        b = Fine(False); k = Kit(b, b)
        k.ring(0, 0, 0, 10.5, 0.05 if self.c.art else 0.25, (1, 1, 1), n=48, glow=True)
        px, py = self.c.plaza
        self.glyph_ring = self.c.part('glyph-ring', b, (px, py, 1.45), glow=True)
        self._glyph_paint()
        self.act = dict(kind='glyphs', solved=False)

    def _glyph_paint(self):
        for i, n in enumerate(self.glyph_nodes):
            c = self.glyph_cols[self.glyph_state[i]]
            n.setColorScale(c[0], c[1], c[2], 1)
        c = self.glyph_cols[self.glyph_target]
        self.glyph_ring.setColorScale(c[0], c[1], c[2], 1)

    def _moving_balloons(self):
        c, rng = self.c, self.rng
        self.balloons = []
        spots = []
        roofs = sorted(c.roofs, key=lambda r: -r[2])
        for (x, y, h, fw, fd) in roofs[:8]:
            spots.append((x, y, h + 2.2))
        for p in c.parks[:4]:
            spots.append((p[1] - 6, p[2] + 6, 2.0))
        got = self.g.save.d.setdefault('balloons', [])
        cols = [(1.0, 0.4, 0.45), (0.45, 0.65, 1.0), (1.0, 0.85, 0.35), (0.5, 0.9, 0.55), (0.85, 0.55, 1.0)]
        for i, (x, y, z) in enumerate(spots[:12]):
            b = Fine(False); k = Kit(b, b)
            k.ball(0, 0, 0.6, 0.6, cols[i % len(cols)], squash=1.2)
            k.ball(-0.18, -0.4, 0.85, 0.12, (1, 1, 1), squash=0.7, glow=True)
            k.cyl(0, 0, -1.2, 0.01, 1.2, (0.95, 0.95, 0.95), n=3)
            node = c.part(f'balloon{i}', b, (x, y, z))
            if i in got:
                node.hide()
            self.balloons.append(dict(node=node, x=x, y=y, z=z, i=i))
        self.act = dict(kind='balloons')

    # ================================================================ actions from E presses
    def action(self, args):
        kind = args[0]
        g = self.g
        if kind == 'talk':
            self.talk(args[1])
        elif kind == 'horse':
            self.c.range.mount()
        elif kind == 'pike':
            self.c.range.read_list()
        elif kind == 'folk':                                          # somebody in the new parts of a grown city
            self.c.folk.talk(args[1])
        elif kind == 'tram':
            self.c.folk.tram.ride()
        elif kind == 'strike':
            d = self.dummies[args[1]]
            d['wob'] = 1.0
            self.act['hits'] += 1
            n = self.act['hits']
            x, y = self.dummy_spots[args[1]]
            g.particles.burst(self.c.node, Point3(x, y, 1.6), (1.0, 0.85, 0.5), 18, 3, 0.5, 0.12, -2)
            g.sfx('thunk', 0.4, random.uniform(0.9, 1.1))
            if n < 30:
                g.ui.toast(f'Whack! {n} strikes. Thirty earns the training badge.', 1.4)
                if n in (10, 20):
                    self.suggest('Sir Bram, the arena champion', 'Strong arm! Take that energy into')
            elif n == 30:
                self.h.reward('dummies', 40, 'Training badge from Ironhold')
                self.recommend('Training badge earned', 'Thirty strikes! Fighters who train here also love these games.', 'The dummies need a rest.')
        elif kind == 'vista':
            x, y, line = self.vista_spots[args[1]]
            seen = g.save.d.setdefault('vistas', [])
            g.body.setH(0); g.pitch = 4; g.head.setP(4)
            if args[1] not in seen:
                seen.append(args[1]); g.save.write()
                g.ui.toast(f'You sit for a while: {line}.  {len(seen)} of {len(self.vista_spots)} views', 4.5)
                if len(seen) == len(self.vista_spots):
                    self.h.reward('vistas', 60, 'Saw every view in The Wildlands')
                    self.recommend('Every view seen', 'You found all five quiet places. People who love the view also love these games.', 'The Wildlands look good from every bench.')
                elif len(seen) in (2, 4):
                    self.suggest('Marlow, the painter', 'A view like this is the start of a good story. For a big world at home, try')
            else:
                g.ui.toast(f'You sit for a while: {line}.', 3.5)
        elif kind == 'pet':
            an = self.animals[args[1]]
            g.particles.burst(self.c.node, Point3(an['pos'][0], an['pos'][1], 0.8), (1.0, 0.5, 0.65), 16, 1.5, 1.2, 0.16, 0.6)
            an['pause'] = 3.0; an['petted'] = True
            petted = g.save.d.setdefault('cats', [])
            if args[1] not in petted:
                petted.append(args[1]); g.save.write()
                g.ui.toast(f'Purr... {len(petted)} of {len(self.animals)} Kettleton cats petted.', 2.5)
                if len(petted) == len(self.animals):
                    self.h.reward('cats', 50, 'Petted every cat in Kettleton')
                    self.recommend('Every cat petted', 'All eight cats of Kettleton are purring. Cat lovers here also love these games.', 'Fig says you are now an honorary cat person.')
                elif len(petted) in (3, 6):
                    self.suggest('Fig, who knows every cat in town', 'This one likes you! Something as warm as a purring cat:')
            else:
                g.ui.toast('Purr... this one already knows you.', 1.8)
        elif kind == 'glyph':
            if self.act.get('solved'):
                g.ui.toast('The glyphs already shine together. The cube hums happily.', 2.2); return
            i = args[1]
            self.glyph_state[i] = (self.glyph_state[i] + 1) % 4
            self._glyph_paint()
            g.sfx(f'chime{self.glyph_state[i]}', 0.45)
            g.ui.toast('The pillar clicks to a new colour. Make all four match the ring around the cube.', 2.4)
            if all(s == self.glyph_target for s in self.glyph_state):
                self.act['solved'] = True
                px, py = self.c.plaza
                g.particles.burst(self.c.node, Point3(px, py, 7.5), (0.45, 0.95, 1.0), 80, 9, 1.4, 0.3, -2)
                g.sfx('win', 0.5)
                self.h.reward('glyphs', 60, 'Solved the glyph pillars of Prism City')
                self.recommend('The glyphs shine together', 'You solved the pillars of Prism City. Puzzlers who solve it also love these games.', 'The great cube hums happily.')

    def talk(self, i):
        t = self.talkers[i]
        g = self.g
        gm = t['game']
        if self.genre == 'horror' and t['name'] == 'Madame Wisp':   # the fortune teller draws a new card every time
            gm = random.choice(GAMES)
        # the first time they tell you their tip; after that they talk about their own life, and pick you a new game
        talks = g.save.d.setdefault('talks', {})
        key = f'{self.genre}:{i}'
        n = talks.get(key, 0)
        talks[key] = n + 1
        if self.c.folk is not None:
            from . import townsfolk
            more = getattr(self.c.big.p, 'MORE', {}).get(t['name']); townsfolk.meet(g, t['name'])
            if more and n:                                            # after the first tip they have a life of their own to talk about
                t['hop'] = 1.0; townsfolk.speak(g, self.c.big.p, t['name'], t['role'], (CHAT[self.genre][i % len(CHAT[self.genre])],) + tuple(more), self.c.folk.where(t['x'], t['y']), self.h); return
        if n == 0 or self.genre not in CHAT:
            line = t['line'].format(game=gm[1])
        else:
            heard0 = set(g.save.d.get('heard', []))
            fresh = [x for x in GAMES if x[0] not in heard0] or list(GAMES)
            gm = fresh[(n * 7 + i * 3) % len(fresh)]; new = devgames.of_genre(self.genre)
            if new and n % 2:                                                 # every other visit: a game a developer added
                gm = new[(n // 2 + i) % len(new)]
            chat = CHAT[self.genre][i % len(CHAT[self.genre])]
            line = f"{chat}  And since you came back: try {gm[1]}."
        g.save.write()
        heard = g.save.d.setdefault('heard', [])
        if gm[0] not in heard and not gm[0].startswith('my-'):
            heard.append(gm[0]); g.save.write()
        genre = GENRES[gm[3]][0]
        body = (f'"{line}"\n\n{gm[1]}  ·  {genre}  ·  by {gm[2]}\n{gm[6]}\n\n'
                f'You have heard about {len(heard)} of {len(GAMES)} games from the people of the galaxy.')
        g._panel(t['name'], f'{t["role"].capitalize()}  ·  {self.c.name}', body=body, image=g.world.cover_tex(gm[0]),
                 buttons=[(f'Look at {gm[1][:18]}', lambda gid=gm[0]: g.game_panel(gid)), ('Thanks!', g.ui.close, False)], kind='home')
        t['hop'] = 1.0

    # ================================================================ game tips: a card while you play, a page when you finish
    NEAR = {'horror': 'puzzle', 'pvp': 'platformer', 'open': 'cozy', 'cozy': 'open', 'puzzle': 'horror', 'platformer': 'pvp'}

    def picks(self, n=4):
        """this planet's games, the ones you have not heard of first, then one from a neighbouring genre"""
        sv = self.g.save
        heard, owned = set(sv.d.get('heard', [])), set(sv['owned'])
        mine = [gm for gm in GAMES if gm[3] == self.genre]
        mine.sort(key=lambda gm: (gm[0] in owned, gm[0] in heard))
        near = [gm for gm in GAMES if gm[3] == self.NEAR[self.genre]]
        near.sort(key=lambda gm: (gm[0] in owned, gm[0] in heard, -gm[5]))
        new = devgames.of_genre(self.genre)[:1]
        return new + mine[:n - len(new)] + near[:1]

    def _heard(self, gid):
        heard = self.g.save.d.setdefault('heard', [])
        if gid not in heard and not gid.startswith('my-'):            # the count is of the galaxy's own games
            heard.append(gid); self.g.save.write()

    def suggest(self, who, line, gm=None):
        """a small card on the left that does not stop play; G opens the game"""
        g = self.g
        if gm is None:
            heard = set(g.save.d.get('heard', []))
            pool = [x for x in GAMES if x[3] == self.genre and x[0] not in heard] or \
                   [x for x in GAMES if x[3] == self.NEAR[self.genre] and x[0] not in heard] or \
                   [x for x in GAMES if x[3] == self.genre]
            gm = random.choice(pool)
        self._heard(gm[0])
        g.ui.suggest(g.world.cover_tex(gm[0]), gm[1], f'{line} {gm[1]}, {GENRES[gm[3]][0].lower()} by {gm[2]}.', who,
                     cb=lambda gid=gm[0]: g.game_panel(gid))

    def recommend(self, title, why, line='', again=None):
        """the end-of-activity page: your result and a row of games from this planet you might like"""
        g = self.g
        if g.ui.open or g.mode != 'home':
            print('recommend skipped:', 'panel open' if g.ui.open else g.mode)
            return
        games = self.picks()
        for gm in games:
            self._heard(gm[0])
        from .stages import GENRE_COL
        btns = [('Keep exploring', g.ui.close, False)]
        if again is not None:
            btns.insert(0, ('Play again', lambda: (g.ui.close(), again())))
        g._panel(title, why, body=line, grid=g._grid(games), buttons=btns, accent=GENRE_COL[self.genre])

    # ================================================================ every frame
    def _say(self, node, text):
        """a short line that floats over someone's head for a moment"""
        from panda3d.core import TextNode
        if not hasattr(self, 'says'):
            self.says = []
        for sy in self.says:
            if sy[0].getParent() == node:           # one line at a time over one head
                sy[1] = 0.0
                sy[0].hide()
        tn = TextNode('hello'); tn.setText(text); tn.setFont(self.g.font); tn.setAlign(TextNode.ACenter)
        tn.setTextColor(1, 0.97, 0.9, 1); tn.setShadow(0.05, 0.05); tn.setShadowColor(0, 0, 0, 0.8)
        tn.setCardColor(0.085, 0.05, 0.035, 0.62); tn.setCardAsMargin(0.35, 0.35, 0.15, 0.2); tn.setCardDecal(True)
        np_ = node.attachNewNode(tn); np_.setScale(0.32); np_.setPos(0, 0, 2.6); np_.setBillboardPointEye()
        np_.setLightOff(1); np_.setShaderOff(10); np_.setDepthWrite(False); np_.setBin('fixed', 30); np_.setTransparency(TransparencyAttrib.M_alpha)
        self.says.append([np_, 2.6])

    def _turn(self, w, i, px, py, dt, gone):
        """The time that has passed for somebody since their last turn, or 0.0 when it is not their turn yet. Near you everybody moves in every picture; from
        some 30 m on every second, from 50 m every third, and those behind a house or far away only now and then"""
        if 'late' not in w:                                          # the first turn puts them in their place
            w['late'] = 0.0; return dt or 1e-4
        w['late'] = late = w['late'] + dt; n = w['node']
        if w.get('looked', 0) <= self.beat:                          # how far away: that changes slowly
            q = n.getPos(); far = abs(q.x - px) + abs(q.y - py); w['looked'] = self.beat + 8; w['every'] = 12 if far > 110 or n in gone and far > 8 else 1 if far < 30 else 2 if far < 50 else 3
        if (self.beat + i) % w['every'] and late < 0.5:
            return 0.0
        w['late'] = 0.0; return late or 1e-4

    def update(self, dt, p):
        self.t += dt
        c = self.c
        self.greet_cd = getattr(self, 'greet_cd', 2.0) - dt
        if not hasattr(self, 'says'):
            self.says = []
        for sy in self.says:
            sy[1] -= dt
            if sy[1] <= 0:
                sy[0].removeNode()
            else:
                sy[0].setZ(2.6 + (2.6 - sy[1]) * 0.12)
                n = sy[0].getParent(); far = math.hypot(n.getX() - p.x, n.getY() - p.y)      # words right in front of your nose fill the view and cannot be read
                sy[0].setAlphaScale(min(1.0, sy[1] / 0.6) * min(1.0, max(0.0, (far - 2.8) / 1.5)))
        self.says = [sy for sy in self.says if sy[1] > 0]
        t = self.t
        px, py = p.x, p.y
        real = dt; self.beat = getattr(self, 'beat', 0) + 1; gone = c.hidden.gone if c.hidden is not None else ()
        # walkers
        for i, w in enumerate(self.walkers):
            n = w['node']; dt = self._turn(w, i, px, py, real, gone)
            if dt == 0.0:
                continue
            if w['pause'] > 0:
                w['pause'] -= dt; f = self._fig(n)
                if f is not None and abs(n.getX() - px) < 60 and abs(n.getY() - py) < 60:
                    f.rest(self.t); f.look_at(px, py, p.z, dt)
                continue
            nodes, edges = w['graph']
            a, b = nodes[w['at']], nodes[w['to']]
            L = max(1.0, math.hypot(b[0] - a[0], b[1] - a[1]))
            w['t'] += dt * w['speed'] / L
            if w['t'] >= 1.0:
                w['at'] = w['to']; self._next_leg(w)
                if random.random() < 0.25:
                    w['pause'] = random.uniform(1.0, 4.0)
                continue
            dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            ox, oy = -dy * 3.0 * w['side'], dx * 3.0 * w['side']
            x = a[0] + (b[0] - a[0]) * w['t'] + ox
            y = a[1] + (b[1] - a[1]) * w['t'] + oy
            if abs(x - px) > 90 or abs(y - py) > 90:
                n.setPos(x, y, 0); continue
            ph = t * 7 * w['speed'] + w['ph']
            if w['float']:
                z = 0.4 + 0.25 * math.sin(t * 1.5 + w['ph'])
            elif w['hop']:
                z = abs(math.sin(ph * 0.6)) * 0.6
            else:
                z = abs(math.sin(ph)) * 0.07
            d = math.hypot(px - x, py - y)
            if d < 4.5 and self.greet_cd <= 0 and random.random() < 0.6:     # a quick hello as you pass
                self._say(n, random.choice(HELLO.get(self.genre, ['Hello!'])))
                self.greet_cd = random.uniform(5.0, 9.0)
            if d < 3.0:   # step aside when you walk right at them
                x += (x - px) / max(d, 0.1) * (3.0 - d) * 0.6
                y += (y - py) / max(d, 0.1) * (3.0 - d) * 0.6
            n.setH(math.degrees(math.atan2(dx, -dy)))
            f = self._fig(n)
            if f is not None:
                n.setPos(x, y, 0); f.walk(w['speed']); f.look_at(px, py, p.z, dt, 5.0); continue
            n.setPos(x, y, z)
            n.setR(math.sin(ph) * 3.0 if not w['float'] else 0)
        # market shoppers and landmark walkers
        for i, w in enumerate(self.strollers):
            n = w['node']; dt = self._turn(w, i, px, py, real, gone)
            if dt == 0.0:
                continue
            if w['pause'] > 0:
                w['pause'] -= dt
            else:
                if w['kind'] == 'line':
                    (ax, ay), (bx, by) = w['path']
                    L = math.hypot(bx - ax, by - ay)
                    w['u'] += w['dir'] * dt * w['speed'] / L
                    if w['u'] > 1 or w['u'] < 0:
                        w['u'] = min(1.0, max(0.0, w['u'])); w['dir'] *= -1; w['pause'] = random.uniform(0.5, 3.0)
                    if random.random() < dt * 0.08:
                        w['pause'] = random.uniform(1.5, 4.0)    # stop to look at a stall
                    x, y = ax + (bx - ax) * w['u'], ay + (by - ay) * w['u']
                    dx, dy = 0.0, w['dir'] * (1 if by > ay else -1)
                elif w['kind'] == 'poly':
                    pts = w['path']
                    seg = len(pts) - 1
                    w['u'] += w['dir'] * dt * w['speed'] / (3.0 * seg)
                    if w['u'] > 1 or w['u'] < 0:
                        w['u'] = min(1.0, max(0.0, w['u'])); w['dir'] *= -1; w['pause'] = random.uniform(4.0, 10.0)
                    f = w['u'] * seg; i0 = min(seg - 1, int(f)); fr = f - i0
                    (ax, ay), (bx, by) = pts[i0], pts[i0 + 1]
                    x, y = ax + (bx - ax) * fr, ay + (by - ay) * fr
                    dx, dy = (bx - ax) * w['dir'], (by - ay) * w['dir']
                else:
                    cx, cy, r = w['path']
                    w['u'] += w['dir'] * dt * w['speed'] / (math.tau * r)
                    a = w['u'] * math.tau
                    x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
                    dx, dy = -math.sin(a) * w['dir'], math.cos(a) * w['dir']
                w['last'] = (x, y, dx, dy)
            if 'last' not in w:
                continue
            x, y, dx, dy = w['last']
            if abs(x - px) > 80 or abs(y - py) > 80:
                n.setPos(x, y, 0); continue
            ph = t * 7 * w['speed'] + w['ph']
            moving = w['pause'] <= 0
            if w['float']:
                z = 0.4 + 0.25 * math.sin(t * 1.5 + w['ph'])
            elif w['hop']:
                z = abs(math.sin(ph * 0.6)) * 0.6 if moving else 0.0
            else:
                z = abs(math.sin(ph)) * 0.07 if moving else 0.0
            d = math.hypot(px - x, py - y)
            if d < 2.5:
                x += (x - px) / max(d, 0.1) * (2.5 - d) * 0.6
                y += (y - py) / max(d, 0.1) * (2.5 - d) * 0.6
            if moving:
                n.setH(math.degrees(math.atan2(dx, -dy)))
            f = self._fig(n)
            if f is not None:
                n.setPos(x, y, c.gz(x, y) if c.floor else 0.0); f.look_at(px, py, p.z, dt, 5.0)
                f.walk(w['speed']) if moving else f.rest(t)
                continue
            n.setPos(x, y, z + (c.gz(x, y) if c.floor else 0.0))
            n.setR(math.sin(ph) * 3.0 if moving and not w['float'] else 0)
        # talkers turn to face you when you come close, and fidget a bit
        for i, tk in enumerate(self.talkers):
            n = tk['node']; dt = self._turn(tk, i, px, py, real, gone)
            if dt == 0.0:
                continue
            d = math.hypot(px - tk['x'], py - tk['y'])
            if d < 7:
                want = math.degrees(math.atan2(px - tk['x'], -(py - tk['y'])))
                cur = n.getH()
                diff = (want - cur + 180) % 360 - 180
                n.setH(cur + diff * min(1.0, dt * 4))
            f = self._fig(n)
            if f is not None:                                    # at work until you come; then a wave, and a talk with the hands
                near = d < 7
                if near and not tk.get('near'):
                    f.play('wave', start=0.0); tk['until'] = t + 1.9
                tk['near'] = near if d < 7 or d > 9 else tk.get('near')
                if tk.get('hop', 0.0) > 0:
                    tk['hop'] = 0.0; f.play('talk', start=0.0); tk['until'] = t + 9.0
                if t > tk.get('until', 0.0):
                    f.rest(t) if near else f.play(f.job)
                f.look_at(px, py, p.z, dt); n.setZ(c.gz(tk['x'], tk['y'])); continue
            hop = tk.get('hop', 0.0)
            if hop > 0:
                tk['hop'] = max(0.0, hop - dt * 1.5)
            base = c.gz(tk['x'], tk['y'])
            n.setZ(base + abs(math.sin(t * 9)) * 0.3 * min(1.0, tk.get('hop', 0.0)) + 0.03 * math.sin(t * 2 + tk['ph']))
        # people standing around: they shift their weight, nod and gesture
        for i, it in enumerate(getattr(self, 'idlers', [])):
            n = it['node']; dt = self._turn(it, i, px, py, real, gone)
            if dt == 0.0:
                continue
            if abs(n.getX() - px) > 70 or abs(n.getY() - py) > 70:
                continue
            f = self._fig(n)
            if f is not None:                                    # a group talks in turns; a stall keeper looks after the goods
                f.look_at(px, py, p.z, dt, 6.0)
                turn = int(t / 5 + it['ph']) % 3
                f.play('talk') if turn == 0 and it['kind'] == 'chat' else f.play('polish') if turn == 0 else f.rest(t)
                continue
            ph = t * 1.6 + it['ph']
            if it['ghost']:
                n.setZ(0.4 + 0.2 * math.sin(ph))
            else:
                n.setZ(0.04 * abs(math.sin(ph * 2)))
            n.setH(it['h'] + 10 * math.sin(ph * 0.7))
            n.setR(2.5 * math.sin(ph))
        # animals
        if getattr(c, 'range', None) is not None:
            c.range.update(real, p)
        for i, an in enumerate(self.animals):
            if 'own' in an:                                      # wildrange.py moves these
                continue
            n = an['node']; dt = self._turn(an, i, px, py, real, gone)
            if dt == 0.0:
                continue
            if an['pause'] > 0:
                an['pause'] -= dt
            else:
                tx, ty = an['tgt']; x, y = an['pos']
                d = math.hypot(tx - x, ty - y)
                if d < 0.3:
                    hx, hy = an['home']
                    rad = an.get('rad', 9)
                    an['tgt'] = [hx + random.uniform(-rad, rad), hy + random.uniform(-rad, rad)]
                    an['pause'] = random.uniform(1.5, 6.0) if an['kind'] != 'rabbit' else random.uniform(0.3, 2.0)
                else:
                    step = min(d, an['speed'] * dt)
                    an['pos'] = [x + (tx - x) / d * step, y + (ty - y) / d * step]
                    n.setH(math.degrees(math.atan2(tx - x, -(ty - y))))
                    if an['kind'] == 'deer' and math.hypot(px - x, py - y) < 12:   # deer keep their distance
                        an['tgt'] = [x + (x - px) * 1.5, y + (y - py) * 1.5]; an['speed'] = 4.0
                    elif an['kind'] == 'deer':
                        an['speed'] = 0.9
            x, y = an['pos']
            z = c.gz(x, y); f = self._fig(n)
            if f is not None:
                n.setPos(x, y, z)
                if abs(x - px) < 80 and abs(y - py) < 80:
                    an['petted'] = an.get('petted') and an['pause'] > 0; f.roam(an['pause'], an['speed'], an.get('petted'), t)
                    f.look_at(px, py, p.z, dt)
                if 'item' in an:
                    an['item'].set(x, y, z + 0.6)
                continue
            if an['kind'] == 'rabbit' or an['kind'] == 'bunny':
                z += abs(math.sin(t * 8 + x)) * 0.25 if an['pause'] <= 0 else 0
            elif an['kind'] == 'cube':
                z += 0.3 * math.sin(t * 2 + x)
                n.setH(t * 40)
            n.setPos(x, y, z)
            if 'item' in an:
                an['item'].set(x, y, z + 0.6)
        dt = real
        # birds
        for node, sp in self.flocks:
            node.setH(node.getH() + sp * dt)
        # collectibles
        name, col = TOKENS[self.genre]
        got = self.g.save.d.setdefault('tokens', {}).setdefault(self.genre, [])
        for tk in self.tokens:
            if tk['i'] in got:
                continue
            if abs(px - tk['x']) + abs(py - tk['y']) > 90:
                continue
            n = tk['node']
            n.setH(t * 90 + tk['i'] * 20); n.setZ(tk['z'] + 0.15 * math.sin(t * 3 + tk['i']))
            if abs(px - tk['x']) < 1.6 and abs(py - tk['y']) < 1.6 and abs(p.z + 0.9 - tk['z']) < 1.8:
                got.append(tk['i']); self.g.save.write(); n.hide()
                self.g.particles.burst(c.node, Point3(tk['x'], tk['y'], tk['z']), col, 24, 3, 0.6, 0.12, -2)
                self.g.save['points'] += 5; self.g._refresh_hud()
                self.g.ui.toast(f'+5 points  ·  {name} {len(got)} of {len(self.tokens)}', 2.0)
                self.g.sfx('pickup', 0.45)
                if len(got) == len(self.tokens):
                    self.h.reward('tokens-' + self.genre, 100, f'Collected every {name} in {c.name}')
                    self.recommend(f'Every {name} found', f'You collected all {len(self.tokens)} in {c.name}. Collectors here also love these games.')
                elif len(got) % 5 == 0:
                    tk_ = self.talkers[len(got) // 5 % len(self.talkers)] if self.talkers else None
                    self.suggest(f'{tk_["name"]}, {tk_["role"]}' if tk_ else 'A tip for you', f'{len(got)} found! While you look for the rest, try')
        # activity bits
        if self.genre == 'pvp':
            for d in self.dummies:
                if d['wob'] > 0:
                    d['wob'] = max(0.0, d['wob'] - dt * 1.2)
                    d['node'].setR(math.sin(self.t * 20) * 25 * d['wob'])
        elif self.genre == 'puzzle':
            for i, n in enumerate(self.glyph_nodes):
                n.setH(t * 40 + i * 30); n.setZ(4.4 + 0.15 * math.sin(t * 2 + i))
        elif self.genre == 'platformer':
            got_b = self.g.save.d.setdefault('balloons', [])
            for bl in self.balloons:
                if bl['i'] in got_b:
                    continue
                bl['node'].setZ(bl['z'] + 0.3 * math.sin(t * 1.4 + bl['i']))
                if math.hypot(px - bl['x'], py - bl['y']) < 1.6 and abs(p.z + 1.2 - bl['z']) < 2.2:
                    got_b.append(bl['i']); self.g.save.write(); bl['node'].hide()
                    self.g.particles.burst(c.node, Point3(bl['x'], bl['y'], bl['z'] + 0.6), (1.0, 0.8, 0.9), 40, 5, 0.6, 0.15, -3)
                    self.g.ui.toast(f'Pop! {len(got_b)} of {len(self.balloons)} balloons.', 2.0)
                    self.g.sfx('pop', 0.55)
                    if len(got_b) == len(self.balloons):
                        self.h.reward('balloons', 60, 'Popped every balloon in Bounce Town')
                        self.recommend('Every balloon popped', 'Twelve pops! Jumpers who reach every balloon also love these games.', 'Twirl will need to blow up some more.')
                    elif len(got_b) in (4, 8):
                        self.suggest('Twirl, the balloon seller', 'Pop! If you like getting up high, try')
        # ambient touches near you
        self._ambient(dt, p)

    def _ambient(self, dt, p):
        g, c = self.g, self.c
        sp = g.particles.spark
        r = random.random
        gen = self.genre
        if gen == 'horror':
            if r() < dt * 7:
                q = Point3(p.x + random.uniform(-14, 14), p.y + random.uniform(-14, 14), random.uniform(0.4, 2.5))
                sp(c.node, q, Vec3(random.gauss(0, .2), random.gauss(0, .2), random.uniform(-0.05, 0.15)), (0.55, 1.0, 0.6), 3.5, 0.1, 0, 0.1)
        elif gen == 'pvp':
            if r() < dt * 4:
                q = Point3(p.x + random.uniform(-12, 12), p.y + random.uniform(-12, 12), random.uniform(0.3, 1.5))
                sp(c.node, q, Vec3(random.gauss(0, .1), random.gauss(0, .1), random.uniform(0.5, 1.2)), (1.0, 0.55, 0.25), 2.0, 0.07, 0, 0.2)
        elif gen == 'open':
            if r() < dt * 3:
                q = Point3(p.x + random.uniform(-10, 10), p.y + random.uniform(-10, 10), c.gz(p.x, p.y) + random.uniform(0.4, 1.6))
                col = [(1.0, 0.85, 0.4), (0.9, 0.7, 1.0), (1.0, 1.0, 1.0)][int(r() * 3)]
                sp(c.node, q, Vec3(random.gauss(0, .4), random.gauss(0, .4), random.gauss(0, .15)), col, 3.0, 0.09, 0, 0.2)
        elif gen == 'cozy':
            if r() < dt * 5:
                q = Point3(p.x + random.uniform(-12, 12), p.y + random.uniform(-12, 12), random.uniform(5, 8))
                sp(c.node, q, Vec3(random.gauss(0, .3), random.gauss(0, .3), -0.6), [(1.0, 0.7, 0.8), (1.0, 0.9, 0.6)][int(r() * 2)], 6.0, 0.09, 0, 0.0)
        elif gen == 'puzzle':
            if r() < dt * 6:
                q = Point3(p.x + random.uniform(-12, 12), p.y + random.uniform(-12, 12), random.uniform(0.3, 4))
                sp(c.node, q, Vec3(0, 0, random.uniform(0.2, 0.5)), c.info['glass'][int(r() * 2)], 2.5, 0.08, 0, 0.1)
        else:
            if r() < dt * 3:
                q = Point3(p.x + random.uniform(-10, 10), p.y + random.uniform(-10, 10), random.uniform(0.2, 1.0))
                sp(c.node, q, Vec3(random.gauss(0, .2), random.gauss(0, .2), random.uniform(0.6, 1.2)), (0.8, 0.95, 1.0), 3.0, 0.18, 0, 0.1)
        # chimney smoke, only from chimneys close to you
        if c.chimneys and r() < dt * 6:
            near = [ch for ch in c.chimneys if abs(ch[0] - p.x) < 50 and abs(ch[1] - p.y) < 50]
            if near:
                ch = random.choice(near)
                sp(c.node, Point3(*ch), Vec3(random.gauss(0, .1), random.gauss(0, .1), random.uniform(0.6, 1.0)),
                   (0.55, 0.55, 0.55) if gen == 'horror' else (0.92, 0.9, 0.88), 3.5, 0.35, 0, 0.3, 0.4)
