"""Planet intro films: the first time you arrive on a planet, its people welcome you with a short film, like the
official welcome video a country shows when you land there.

Every planet has three original alien hosts in the style of its genre, its own colours and its own music. The film,
about 35 seconds, mixes hand-painted scenes in the style of the opening menu (made by tools/make_film_art.py: the
planet big in a night sky with its hosts on a lantern-lit ledge, and the planet's own land with its main building)
with 3D shots of the real planet: the painted vista with the planet's name, a sweeping arrival from space, the hosts
saying hello, the painted land, a turn around the main building with the planet's games, a pull back to space, and
the painted vista again to say goodbye. The painted scenes move: parallax, drifting clouds, bobbing and hopping
hosts, floating things, fireflies, a flickering lantern and a shooting star. Letterbox
bars, cross-fades, styled titles and subtitles frame it like a cinema trailer. Space, Enter, Esc or a click skips.
The game remembers which films you have seen; the menu (H) and the galaxy map (B) can play any of them again."""
import math
import random
import numpy as np
from direct.gui.DirectGui import DirectFrame, OnscreenText, OnscreenImage, DGG
from direct.interval.IntervalGlobal import LerpColorScaleInterval, LerpPosInterval, Sequence, Wait, Parallel, Func
import json
import os
from panda3d.core import SamplerState
from panda3d.core import Vec3, Point3, TextNode, TransparencyAttrib, NodePath
from .geo import Builder, to_vec3, rot_x, rot_y, rot_z
from .kit import Kit
from .data import GAMES, GENRES, HALLS
from . import look
from .ui import GOLD, CHALK, SOFT

# ------------------------------------------------------------------------------------------ the hosts and their words
FILMS = {
    'hearth': dict(alien='moss', cols=[(0.45, 0.75, 0.4), (0.55, 0.85, 0.5), (0.4, 0.65, 0.45)], glow=(1.0, 0.85, 0.5),
                   hosts=['Pip-Pip', 'Moss', 'Old Ember'],
                   lines=['Welcome home, traveller! Hearth is small, but it is all yours.',
                          'Your cabin, your library and your ship pad are here. Everything you collect comes home.',
                          'From Hearth, every world in the galaxy is one short flight away.'],
                   tag='Your cabin, your games, your rank', close='Welcome home'),
    'lumen': dict(alien='star', cols=[(0.75, 0.65, 1.0), (0.55, 0.85, 1.0), (1.0, 0.75, 0.95)], glow=(0.8, 0.9, 1.0),
                  hosts=['Glim', 'Nova', 'Quasi'],
                  lines=['Welcome to Lumen, where the games find you.',
                         'Swipe through Game Match, dig in the Hidden Gems cave, and browse every game in the catalog.',
                         'Tell us what you like, and Lumen will light the way.'],
                  tag='Discovery: find your next favourite', close='Let Lumen light the way'),
    'bazaar': dict(alien='merchant', cols=[(0.95, 0.6, 0.3), (0.85, 0.35, 0.35), (1.0, 0.8, 0.4)], glow=(1.0, 0.8, 0.4),
                   hosts=['Tally', 'Brass', 'Coinwhisker'],
                   lines=['Welcome to Bazaar, the friendliest market in the galaxy!',
                          'Visit Astra at the Star Shop: ships, paint, engine trails and treasures for your cabin.',
                          'Everything here costs points, never money. Play, explore, and spend them with us!'],
                   tag='The Star Shop and its treasures', close='Spend your points with us'),
    'ironpeak': dict(alien='beetle', cols=[(0.75, 0.25, 0.22), (0.35, 0.4, 0.55), (0.8, 0.6, 0.3)], glow=(1.0, 0.6, 0.3),
                     hosts=['Vexa', 'Grom', 'Kiri'],
                     lines=['Welcome to Ironpeak, home of friendly rivals!',
                            'Step into Ironhold, a city of banners and arenas, and train in its Duel Hall.',
                            'Grab a sword, find a rival, and play the best duel games in the galaxy.'],
                     tag='Duels, arenas and friendly rivals', close='May your aim be true'),
    'hollowmoon': dict(alien='wisp', cols=[(0.2, 0.25, 0.22), (0.28, 0.2, 0.3), (0.22, 0.22, 0.28)], glow=(0.55, 1.0, 0.65),
                       hosts=['Flicker', 'Moth', 'Grimsby'],
                       lines=['Welcome... to Hollowmoon. Do not worry, we only look scary.',
                              'Walk the streets of Hollow Town, and if you are brave, visit the Abandoned House.',
                              'Light a candle, keep it close, and try the spookiest games we know.'],
                       tag='Lanterns, fog and things that go bump', close='Keep your lantern lit'),
    'bloomfall': dict(alien='antler', cols=[(0.55, 0.45, 0.35), (0.65, 0.55, 0.42), (0.5, 0.42, 0.38)], glow=(1.0, 0.7, 0.85),
                      hosts=['Fern', 'Sorrel', 'Tumble'],
                      lines=['Welcome to Bloomfall! Every hill here hides a story.',
                             "Walk into The Wildlands, where the deer roam free, and call at the Explorer's Lodge.",
                             'Big worlds, slow walks, and games you can happily get lost in.'],
                      tag='Wander anywhere', close='Go and get lost'),
    'kettle': dict(alien='mushroom', cols=[(0.95, 0.85, 0.7), (0.9, 0.75, 0.6), (1.0, 0.9, 0.8)], glow=(1.0, 0.75, 0.45),
                   hosts=['Biscuit', 'Clove', 'Little Mabel'],
                   lines=["Welcome to Kettle! The kettle's always on.",
                          'Stroll through Kettleton for buns, cats and good company, and pop into the Tea House.',
                          'Warm games for slow evenings. Stay as long as you like.'],
                   tag='Farms, bakeries and warm little towns', close='The tea is ready'),
    'tessera': dict(alien='cube', cols=[(0.3, 0.75, 0.75), (0.55, 0.5, 0.95), (0.35, 0.6, 0.9)], glow=(0.5, 1.0, 0.95),
                    hosts=['Q-3', 'Prism', 'Lemma'],
                    lines=['Greetings. You have arrived on Tessera. Probability of fun: very high.',
                           'Prism City glows all night. Its floor of lights is in the Lightworks.',
                           'Every puzzle has an answer. Our favourite answers are games.'],
                    tag='Fold, turn and click', close='Solve something lovely'),
    'skyhop': dict(alien='bean', cols=[(1.0, 0.5, 0.6), (0.5, 0.75, 1.0), (1.0, 0.85, 0.35)], glow=(1.0, 1.0, 0.8),
                   hosts=['Boing', 'Zippy', 'Puff'],
                   lines=['Boing! Welcome to Skyhop!',
                          'Bounce into Bounce Town right over the rooftops, and train at the Jump School!',
                          'Jump, dash, land it, do it again. Our favourite games do exactly that!'],
                   tag='Jump, dash, land it', close='Bounce on in!'),
}


def alien(kind, col, glow, rng):
    """an original alien host about 1.6 to 2.2 m tall, facing -y; returns (lit builder, glow builder)"""
    b, gl = Builder(), Builder()
    k = Kit(b, gl); k.smooth = True
    eye = (0.06, 0.06, 0.08)
    dark = tuple(c * 0.55 for c in col)
    if kind == 'moss':          # round moss sprite with a glowing seed lamp
        k.ball(0, 0, 0.55, 0.55, col, squash=1.05)
        for i in range(6):
            a = i / 6 * math.tau
            k.ball(math.cos(a) * 0.42, math.sin(a) * 0.42, 0.95, 0.16, tuple(min(1, c * 1.2) for c in col))
        k.cyl(0, 0, 1.05, 0.03, 0.5, (0.35, 0.25, 0.15), n=5)
        k.ball(0, 0, 1.6, 0.13, glow, glow=True)
        for s in (-1, 1):
            k.ball(s * 0.17, -0.45, 0.68, 0.09, (1, 1, 1)); k.ball(s * 0.17, -0.53, 0.68, 0.05, eye)
            k.ball(s * 0.36, -0.1, 0.12, 0.13, dark)
    elif kind == 'star':        # a floating five-pointed star being with a halo
        k.star(0, 0, 1.3, 0.55, col, depth=0.22)
        k.ring(0, 0, 2.0, 0.35, 0.03, glow, n=24, glow=True)
        for s in (-1, 1):
            k.ball(s * 0.13, -0.2, 1.38, 0.07, (1, 1, 1)); k.ball(s * 0.13, -0.25, 1.38, 0.04, eye)
        k.cone(0, 0, 0.2, 0.18, 0.6, glow, n=8, glow=True)
    elif kind == 'merchant':    # a round-bellied trader with big ears, a fez and a coin necklace
        k.cyl(0, 0, 0, 0.42, 0.9, dark, n=14, r2=0.5)
        k.ball(0, 0, 1.05, 0.5, col, squash=0.9)
        k.ball(0, 0, 1.65, 0.34, col)
        for s in (-1, 1):
            k.cone(s * 0.33, 0, 1.75, 0.16, 0.45, col, n=6, R=rot_y(s * 0.9))
            k.ball(s * 0.12, -0.3, 1.7, 0.07, (1, 1, 1)); k.ball(s * 0.12, -0.35, 1.7, 0.04, eye)
        k.cyl(0, 0, 1.92, 0.2, 0.26, (0.8, 0.15, 0.2), n=12, r2=0.17); k.ball(0, 0.05, 2.22, 0.04, GOLD[:3])
        for i in range(7):
            a = math.pi + (i - 3) * 0.28
            k.cyl(math.sin(a) * 0.42, math.cos(a) * 0.42, 1.25 - abs(i - 3) * 0.04, 0.06, 0.02, GOLD[:3], n=10, R=rot_x(math.pi / 2), glow=True)
    elif kind == 'beetle':      # an armoured horned beetle knight
        for s in (-1, 1):
            k.cyl(s * 0.18, 0, 0, 0.1, 0.7, dark, n=8)
        k.ball(0, 0, 1.05, 0.48, col, squash=1.25)
        k.dome(0, 0.05, 1.05, 0.5, (0.85, 0.82, 0.78), squash=1.25)
        k.ball(0, -0.05, 1.75, 0.27, col)
        k.cone(0, -0.18, 1.9, 0.08, 0.55, (0.95, 0.85, 0.6), n=6, R=rot_x(-0.5))
        for s in (-1, 1):
            k.ball(s * 0.1, -0.27, 1.78, 0.05, glow, glow=True)
            k.cone(s * 0.12, 0, 1.95, 0.025, 0.4, dark, n=4, R=rot_y(s * 0.5))
        k.box(0.48, -0.1, 0.6, 0.05, 0.05, 1.3, (0.75, 0.78, 0.82)); k.box(0.48, -0.1, 1.2, 0.25, 0.06, 0.06, GOLD[:3])
    elif kind == 'wisp':        # a cloaked wisp with a lantern for a head
        k.cone(0, 0, 0, 0.5, 1.6, col, n=12)
        k.box(0, 0, 1.55, 0.42, 0.42, 0.06, (0.12, 0.1, 0.1))
        k.box(0, 0, 1.6, 0.34, 0.34, 0.42, glow, glow=True)
        k.cone(0, 0, 2.02, 0.3, 0.22, (0.12, 0.1, 0.1), n=4, R=rot_z(math.pi / 4))
        for s in (-1, 1):
            k.ball(s * 0.08, -0.18, 1.8, 0.045, (0.05, 0.05, 0.05))
            k.cone(s * 0.34, -0.05, 0.9, 0.08, 0.5, col, n=5, R=rot_y(s * 2.4))
    elif kind == 'antler':      # a gentle wanderer with antlers made of leaves and blossoms
        k.cyl(0, 0, 0, 0.32, 1.1, col, n=12, r2=0.26)
        k.ball(0, -0.05, 1.42, 0.3, tuple(min(1, c * 1.15) for c in col), squash=1.2)
        for s in (-1, 1):
            k.ball(s * 0.11, -0.3, 1.5, 0.06, (1, 1, 1)); k.ball(s * 0.11, -0.35, 1.5, 0.035, eye)
            for j in range(3):
                k.cyl(s * (0.15 + j * 0.12), 0, 1.7 + j * 0.15, 0.025, 0.25, (0.45, 0.32, 0.22), n=4, R=rot_y(s * 0.7))
                k.ball(s * (0.22 + j * 0.13), 0, 1.92 + j * 0.15, 0.1, (0.45, 0.75, 0.35))
            k.ball(s * 0.5, 0, 2.28, 0.07, glow, glow=True)
        k.cyl(0, 0, 0.9, 0.36, 0.08, (0.55, 0.75, 0.4), n=12)
    elif kind == 'mushroom':    # a fluffy little being under a spotted mushroom cap
        k.ball(0, 0, 0.5, 0.48, col, squash=1.1)
        k.dome(0, 0, 0.95, 0.68, (0.85, 0.3, 0.3), squash=0.6)
        for i in range(6):
            a = i / 6 * math.tau
            k.ball(math.cos(a) * 0.45, math.sin(a) * 0.45, 1.18, 0.09, (1, 0.97, 0.9))
        for s in (-1, 1):
            k.ball(s * 0.15, -0.42, 0.62, 0.08, (1, 1, 1)); k.ball(s * 0.15, -0.49, 0.62, 0.045, eye)
            k.ball(s * 0.26, -0.38, 0.47, 0.06, (1.0, 0.6, 0.6))
        k.ball(0.45, -0.25, 0.55, 0.14, (1, 1, 1)); k.cyl(0.45, -0.25, 0.6, 0.06, 0.12, (0.9, 0.6, 0.6), n=8)
    elif kind == 'cube':        # a floating crystal body under a cube head
        k.gem(0, 0, 0.5, 0.35, 1.0, col, glow=False)
        k.box(0, 0, 1.25, 0.6, 0.6, 0.6, tuple(min(1, c * 1.15) for c in col))
        k.box(0, -0.31, 1.45, 0.45, 0.02, 0.14, glow, glow=True)
        for s in (-1, 1):
            k.box(s * 0.48, 0, 0.8, 0.15, 0.15, 0.15, glow, glow=True)
        k.ring(0, 0, 0.35, 0.5, 0.025, glow, n=24, glow=True)
    else:                       # 'bean': a springy jelly bean with antennae
        k.ball(0, 0, 0.6, 0.48, col, squash=1.35)
        k.cyl(0, 0, -0.05, 0.25, 0.15, (0.75, 0.75, 0.8), n=10)
        for s in (-1, 1):
            k.ball(s * 0.16, -0.42, 0.85, 0.11, (1, 1, 1)); k.ball(s * 0.16, -0.51, 0.85, 0.06, eye)
            k.cyl(s * 0.15, 0, 1.2, 0.02, 0.45, (0.3, 0.3, 0.35), n=4, R=rot_y(s * 0.35))
            k.ball(s * 0.3, 0, 1.62, 0.08, glow, glow=True)
        k.ball(0, -0.47, 0.62, 0.07, (1.0, 0.45, 0.55), squash=0.5)
    return b, gl



# ------------------------------------------------------------------------------------------ the painted scenes
FILM_ART = 'assets/films'
ORDER = {'A': ['a_sky', 'a_planet', 'a_clouds_far', 'a_ledge', 'a_host1', 'a_host0', 'a_host2', 'a_clouds_near'],
         'B': ['b_sky', 'b_far', 'b_landmark', 'b_float', 'b_mid', 'b_mist', 'b_near', 'b_host1', 'b_host2', 'b_host0']}
DEPTH = {'sky': 0.08, 'planet': 0.22, 'clouds_far': 0.42, 'ledge': 0.9, 'clouds_near': 1.15, 'far': 0.3, 'landmark': 0.5,
         'float': 0.55, 'mid': 0.62, 'mist': 0.7, 'near': 0.92}


def film_art_ready(pid):
    return os.path.exists(f'{FILM_ART}/{pid}/layers.json')


class Painted:
    """one painted scene of a film: its layers pan with parallax, clouds drift, the hosts breathe, hop and wave,
    floating things bob, fireflies glow and (in the night vista) a lantern flickers and a shooting star crosses"""

    def __init__(self, g, pid, scene, glow):
        self.g, self.scene = g, scene
        with open(f'{FILM_ART}/{pid}/layers.json', encoding='utf-8') as f:
            meta = json.load(f)
        self.W, self.H = meta['_size']['w'], meta['_size']['h']
        self.root = g.aspect2d.attachNewNode(f'film-{scene}')
        self.root.setDepthWrite(False); self.root.setDepthTest(False)
        self.layers = []
        for i, name in enumerate(ORDER[scene]):
            if name not in meta:
                continue
            m = meta[name]
            t = g.loader.loadTexture(f'{FILM_ART}/{pid}/{m["file"]}', f'{FILM_ART}/{pid}/{m["alpha"]}') if 'alpha' in m else g.loader.loadTexture(f'{FILM_ART}/{pid}/{m["file"]}')
            t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setMagfilter(SamplerState.FT_linear)
            t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp)
            holder = self.root.attachNewNode(name)
            img = OnscreenImage(t, parent=holder)
            img.setTransparency(TransparencyAttrib.M_alpha)
            img.setBin('background', 10 + i * 2)
            key = name[2:]
            host = int(key[4:]) if key.startswith('host') else -1
            pv = m.get('foot') or [m['x'] + m['w'] / 2, m['y'] + m['h'] / 2]
            d = DEPTH.get(key, 0.95 if host >= 0 else 0.5)
            self.layers.append(dict(name=key, holder=holder, img=img, m=m, pv=pv, d=d, host=host, ph=i * 1.3))
        # fireflies and sparkles in the planet's glow colour, a lantern glow and one shooting star
        from .titlescreen import _mote_tex
        tex = _mote_tex()
        r = random.Random(len(pid) * 7 + (1 if scene == 'B' else 0))
        self.motes = []
        n_fly = 16 if scene == 'A' else 20
        for i in range(n_fly):
            x, y = (r.uniform(20, 900), r.uniform(560, 880)) if scene == 'A' else (r.uniform(0, self.W), r.uniform(520, 880))
            mn = OnscreenImage(tex, parent=self.root, scale=r.uniform(0.006, 0.012))
            mn.setTransparency(TransparencyAttrib.M_alpha); mn.setBin('background', 60); mn.setColor(glow[0], glow[1], glow[2], 1)
            self.motes.append(dict(n=mn, kind='fly', px=(x, y), ph=r.uniform(0, 6.3), sp=r.uniform(0.3, 0.9), d=0.95))
        if scene == 'A':
            for i in range(14):
                mn = OnscreenImage(tex, parent=self.root, scale=r.uniform(0.006, 0.013))
                mn.setTransparency(TransparencyAttrib.M_alpha); mn.setBin('background', 11)
                self.motes.append(dict(n=mn, kind='star', px=(r.uniform(40, 1000), r.uniform(20, 420)), ph=r.uniform(0, 6.3), sp=r.uniform(0.8, 2.2), d=0.08))
            if '_a' in meta:
                lg = OnscreenImage(tex, parent=self.root, scale=0.08)
                lg.setTransparency(TransparencyAttrib.M_alpha); lg.setBin('background', 59); lg.setColor(1, 0.75, 0.4, 1)
                self.motes.append(dict(n=lg, kind='lamp', px=tuple(meta['_a']['lantern']), ph=0, sp=1, d=0.9))
        self.shoot = OnscreenImage(tex, parent=self.root)
        self.shoot.setTransparency(TransparencyAttrib.M_alpha); self.shoot.setBin('background', 12)
        self.shoot.setColor(1, 0.95, 0.85, 1); self.shoot.hide()
        self.speaker = -1
        self.zoom = (1.0, 1.08)
        self.focus = (0.0, 0.0)
        self.ar = None
        self.root.hide()

    def _px(self, x, y):
        return (x / (self.W / 2) - 1.0) * (16 / 9) * self.k, (1.0 - y / (self.H / 2)) * self.k

    def _fit(self):
        ar = self.g.getAspectRatio()
        self.ar = ar
        self.k = max(1.0, ar / (16 / 9)) * 1.06
        for L in self.layers:
            m, pv = L['m'], L['pv']
            hx, hz = self._px(*pv)
            cx, cz = self._px(m['x'] + m['w'] / 2, m['y'] + m['h'] / 2)
            L['base'] = (hx, hz)
            L['holder'].setPos(hx, 0, hz)
            L['img'].setPos(cx - hx, 0, cz - hz)
            L['img'].setScale(m['w'] / (self.W / 2) * (16 / 9) * self.k / 2, 1, m['h'] / (self.H / 2) * self.k / 2)

    def show(self, zoom=(1.0, 1.08), focus=(0.0, 0.0), speaker=-1):
        self.zoom, self.focus, self.speaker = zoom, focus, speaker
        self.shoot_t, self.shoot_path = 0.6, None
        self._fit()
        self.root.show()

    def hide(self):
        self.root.hide()

    def update(self, t, u):
        if abs(self.g.getAspectRatio() - (self.ar or 0)) > 1e-3:
            self._fit()
        e = ease(u)
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * e
        fx, fz = self.focus
        self.root.setScale(z)
        self.root.setPos(-fx * (z - 1), 0, -fz * (z - 1))
        px = (e - 0.5) * -0.1
        pz = math.sin(t * 0.4) * 0.006
        for L in self.layers:
            hx, hz = L['base']
            d = L['d']
            x, y = hx + px * d, hz + pz * d
            h = L['holder']
            n = L['name']
            if n == 'clouds_far':
                x += t * 0.006
            elif n == 'clouds_near':
                x -= t * 0.012
            elif n == 'mist':
                x += math.sin(t * 0.3) * 0.03
            elif n == 'planet':
                y += math.sin(t * 0.35) * 0.004
            elif n == 'float':
                y += math.sin(t * 1.3) * 0.012
                h.setR(math.sin(t * 0.7) * 0.6)
            elif L['host'] >= 0:
                i = L['host']
                y += 0.006 * math.sin(t * 2.0 + L['ph'])
                sq = 1.0 + 0.02 * math.sin(t * 2.0 + L['ph'])
                rot = 2.0 * math.sin(t * 1.3 + L['ph'])
                if i == self.speaker or self.speaker == 9:
                    hop = abs(math.sin(t * 4.2 + L['ph']))
                    y += 0.03 * hop
                    sq = 1.0 + 0.07 * (1 - hop) - 0.03
                    rot += 5.0 * math.sin(t * 6.0 + L['ph'])
                h.setScale(2.0 - sq, 1, sq)
                h.setR(rot)
            h.setPos(x, 0, y)
        for m in self.motes:
            x, y = m['px']
            if m['kind'] == 'fly':
                x += math.sin(t * m['sp'] + m['ph']) * 26; y += math.cos(t * m['sp'] * 1.3 + m['ph']) * 16 - (t * 6) % 40
                a = max(0.0, math.sin(t * m['sp'] * 2 + m['ph'])) * 0.85
            elif m['kind'] == 'lamp':
                a = 0.55 + 0.12 * math.sin(t * 7.0) + 0.08 * math.sin(t * 13.0 + 1.0)
            else:
                a = 0.25 + 0.6 * max(0.0, math.sin(t * m['sp'] + m['ph'])) ** 3
            sx, sz = self._px(x, y)
            m['n'].setPos(sx + px * m['d'], 0, sz + pz * m['d'])
            m['n'].setColorScale(1, 1, 1, a)
        if self.scene == 'A':
            if self.shoot_path is None and t > self.shoot_t:
                r = random.Random(int(t * 100))
                x0, y0 = r.uniform(500, 1100), r.uniform(30, 140)
                self.shoot_path = (x0, y0, x0 - r.uniform(330, 480), y0 + r.uniform(120, 190), t)
                self.shoot.show()
            if self.shoot_path is not None:
                x0, y0, x1, y1, t0 = self.shoot_path
                f = (t - t0) / 1.0
                if f >= 1.0:
                    self.shoot.hide(); self.shoot_path = (0, 0, 0, 0, 1e9)
                else:
                    sx, sz = self._px(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)
                    bx, bz = self._px(x0, y0); ex, ez = self._px(x1, y1)
                    self.shoot.setPos(sx, 0, sz); self.shoot.setR(-math.degrees(math.atan2(ez - bz, ex - bx)))
                    self.shoot.setScale(0.08, 1, 0.006); self.shoot.setColorScale(1, 1, 1, math.sin(f * math.pi) * 0.9)

    def destroy(self):
        self.root.removeNode()

def _shadow_tex():
    from .ui import _rgba_tex
    w, h = 512, 192
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    img = np.zeros((h, w, 4), np.float32); img[..., 0:3] = (0.02, 0.01, 0.05)
    img[..., 3] = np.clip(1 - r, 0, 1) ** 1.5 * 0.7
    return _rgba_tex(img, 'title-shadow')


def _slerp(a, b, t):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    d = float(np.clip(a @ b, -1, 1)); om = math.acos(d)
    if om < 1e-4:
        return a
    return (math.sin((1 - t) * om) * a + math.sin(t * om) * b) / math.sin(om)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class PlanetIntro:
    SHOTS = (4.8, 5.2, 4.8, 4.8, 4.6)           # the 3D-only film, used if the painted scenes are missing
    # the full film: (kind, which, seconds). '3d' shots use the camera moves in _camera; 'paint' scenes are painted
    SEQ = (('paint', 'A', 6.5), ('3d', 0, 4.2), ('3d', 1, 5.2), ('paint', 'B', 6.8), ('3d', 3, 5.2), ('3d', 4, 3.2), ('paint', 'C', 5.0))

    def __init__(self, g, planet, on_done):
        self.g, self.p, self.on_done = g, planet, on_done
        self.f = FILMS.get(planet.id, FILMS['hearth'])
        self.t = 0.0
        self.ivals = []
        self.shot = -1
        self.done_ = False
        self.ui_nodes, self.nodes = [], []
        self.zone = planet.d.get('genre') or ('shop' if planet.id == 'bazaar' else 'space')
        p = planet
        self.C = Vec3(p.center)
        self.pad = np.array(p.pad_dir, float)
        rng = np.random.default_rng(7)
        # three hosts a little way from the pad, facing the camera spot of shot 2
        a0 = 0.16 * (30 / p.R) ** 0.5
        self.host_dirs = [g.world._frame_at(p, a0, b) for b in (1.0, 1.22, 0.78)]
        mid = self.host_dirs[0]
        self.host_mid = mid
        cam_dir = g.world._frame_at(p, a0 * 2.5, 1.0)
        self.cam2 = self._surf(cam_dir, 2.2)
        self.hosts = []
        for i, d in enumerate(self.host_dirs):
            lit, glw = alien(self.f['alien'], self.f['cols'][i], self.f['glow'], rng)
            n = g.render.attachNewNode('host')
            n.attachNewNode(lit.node('host-lit'))
            look.unlit(n.attachNewNode(glw.node('host-glow')))
            pos = self._surf(d, 0.0)
            up = to_vec3(d)
            flat = self.cam2 - up * (self.cam2 - pos).dot(up)       # look level, not up at the camera
            n.setPos(pos); n.lookAt(flat, up); n.setH(n, 180)
            n.setScale(1.15 if i == 0 else 1.0)
            self.hosts.append(dict(node=n, base=Point3(pos), up=Vec3(up), ph=i * 1.7))
            self.nodes.append(n)
        # the main building of the planet
        bld = None
        for it in p.interactables:
            if it.action and it.action[0] in ('hall', 'room', 'match', 'catalog'):
                bld = it.pos; break
        if bld is None:
            bld = p.pad_point
        bd = np.array([bld.x - p.center.x, bld.y - p.center.y, bld.z - p.center.z]); bd /= np.linalg.norm(bd)
        self.bld_dir = bd
        self.bld = Point3(bld)
        # games to show in shot 4
        genre = p.d.get('genre')
        pool = [gm for gm in GAMES if gm[3] == genre] if genre else sorted(GAMES, key=lambda gm: -gm[5])
        self.games = pool[:3]
        # the painted scenes (fall back to the plain 3D film if they are missing)
        self.painted = {}
        if film_art_ready(p.id):
            try:
                self.painted = {'A': Painted(g, p.id, 'A', self.f['glow']), 'B': Painted(g, p.id, 'B', self.f['glow'])}
            except Exception as e:
                print('film art not loaded:', e)
                self.painted = {}
        if self.painted:
            self.seq = self.SEQ
        else:
            self.seq = tuple(('3d', i, d) for i, d in enumerate(self.SHOTS))
        self.paint_on = None
        self._overlay()
        self._film_title()
        self.prev_fov = g.camLens.getFov()[0]

    # -------------------------------------------------------------------- geometry helpers
    def _surf(self, d, above):
        d = np.asarray(d, float); d = d / np.linalg.norm(d)
        h = self.p.terrain.height(d)
        return self.C + to_vec3(d) * (h + above)

    def _basis(self, d):
        up = to_vec3(d); ref = Vec3(0, 0, 1) if abs(up.z) < 0.9 else Vec3(1, 0, 0)
        s = up.cross(ref); s.normalize(); f = s.cross(up); f.normalize()
        return up, s, f

    # -------------------------------------------------------------------- screen dressing
    def _overlay(self):
        g = self.g
        ar = g.getAspectRatio()
        self.fade = DirectFrame(parent=g.render2d, frameColor=(0, 0, 0, 1), frameSize=(-1, 1, -1, 1), sortOrder=60)
        self.fade.setTransparency(TransparencyAttrib.M_alpha)
        self.top = DirectFrame(parent=g.a2dTopCenter, frameColor=(0, 0, 0, 1), frameSize=(-ar - 0.1, ar + 0.1, -0.14, 0), sortOrder=59)
        self.bot = DirectFrame(parent=g.a2dBottomCenter, frameColor=(0, 0, 0, 1), frameSize=(-ar - 0.1, ar + 0.1, 0, 0.14), sortOrder=59)
        self.top.setZ(0.14); self.bot.setZ(-0.14)
        self._go(LerpPosInterval(self.top, 0.9, (0, 0, 0), blendType='easeOut'))
        self._go(LerpPosInterval(self.bot, 0.9, (0, 0, 0), blendType='easeOut'))
        self.ui_nodes += [self.fade, self.top, self.bot]
        acc = self.f['glow']
        # the title card
        tc = self.title = DirectFrame(parent=g.aspect2d, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), pos=(0, 0, 0.18))
        sh = OnscreenImage(_shadow_tex(), parent=tc, pos=(0, 0, 0.03), scale=(1.25, 1, 0.42)); sh.setTransparency(TransparencyAttrib.M_alpha)
        OnscreenText('W E L C O M E   T O', parent=tc, pos=(0, 0.2), scale=0.042, fg=GOLD, font=g.font, shadow=(0, 0, 0, 0.8))
        OnscreenText(self.p.d['name'], parent=tc, pos=(0, 0.0), scale=0.24, fg=CHALK, font=g.font,
                     shadow=(acc[0] * 0.5, acc[1] * 0.5, acc[2] * 0.5, 0.95), shadowOffset=(0.035, 0.035))
        OnscreenText(self.p.d['title'].upper() + '   ·   ' + self.f['tag'], parent=tc, pos=(0, -0.1), scale=0.04, fg=(0.95, 0.88, 0.75, 1),
                     font=g.font_r, shadow=(0, 0, 0, 0.8))
        line = DirectFrame(parent=tc, frameColor=(GOLD[0], GOLD[1], GOLD[2], 0.85), frameTexture=g.ui.skin.bar(), frameSize=(-0.45, 0.45, -0.003, 0.003),
                           pos=(0, 0, -0.15), relief=DGG.FLAT)
        line.setTransparency(TransparencyAttrib.M_alpha)
        tc.setColorScale(1, 1, 1, 0)
        self.ui_nodes.append(tc)
        # subtitles: who speaks and what they say, on a glass strip above the lower bar
        self.sub = DirectFrame(parent=g.a2dBottomCenter, frameColor=(1, 1, 1, 1), frameTexture=g.ui.skin.pill('glass', 1400, 160),
                               frameSize=(-1.0, 1.0, -0.075, 0.075), pos=(0, 0, 0.27), relief=DGG.FLAT)
        self.sub.setTransparency(TransparencyAttrib.M_alpha)
        self.sub_who = OnscreenText('', parent=self.sub, pos=(0, 0.028), scale=0.032, fg=GOLD, font=g.font, mayChange=True)
        self.sub_txt = OnscreenText('', parent=self.sub, pos=(0, -0.025), scale=0.036, fg=CHALK, font=g.font_r, mayChange=True, wordwrap=52)
        self.sub.setColorScale(1, 1, 1, 0)
        self.ui_nodes.append(self.sub)
        self.skip = OnscreenText('Space  skip', parent=g.a2dBottomRight, pos=(-0.1, 0.055), scale=0.036, fg=(1, 1, 1, 0.8), font=g.font, align=TextNode.A_right)
        self.ui_nodes.append(self.skip)
        self.chip = OnscreenText('', parent=g.a2dTopLeft, pos=(0.08, -0.085), scale=0.036, fg=(1, 1, 1, 0.8), font=g.font, align=TextNode.A_left, mayChange=True)
        self.chip.setText(f"A welcome film from the people of {self.p.d['name']}")
        self.ui_nodes.append(self.chip)
        self.cards = None
        self.closing = None
        self.ftitle_rings = None
        self._go(LerpColorScaleInterval(self.fade, 1.2, (1, 1, 1, 0), startColorScale=(1, 1, 1, 1)))

    def _film_title(self):
        """the planet's name in the style of the opening menu: chalk and gold letters inside a thin golden ring"""
        g = self.g
        from .titlescreen import _ring_tex
        root = self.ftitle = DirectFrame(parent=g.a2dTopLeft, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), pos=(0.22, 0, -0.42))
        name = self.p.d['name']
        sc = 0.17
        tw = g.ui._text_w(name, sc)
        acc = self.f['glow']
        rs = (tw * 0.66, tw * 0.66 * 520 / 1600)
        word = root.attachNewNode('word')
        back = OnscreenImage(_ring_tex(False), parent=word, pos=(tw / 2, 0, 0.05), scale=(rs[0], 1, rs[1])); back.setTransparency(TransparencyAttrib.M_alpha)
        OnscreenText(name, parent=word, pos=(0, 0), scale=sc, fg=CHALK, font=g.font, align=TextNode.A_left,
                     shadow=(acc[0] * 0.25, acc[1] * 0.25, acc[2] * 0.35, 0.95), shadowOffset=(0.025, 0.025))
        front = OnscreenImage(_ring_tex(True), parent=word, pos=(tw / 2, 0, 0.05), scale=(rs[0], 1, rs[1])); front.setTransparency(TransparencyAttrib.M_alpha)
        self.ftitle_rings = (back, front, rs)
        OnscreenText('W E L C O M E   T O', parent=root, pos=(0.01, 0.2), scale=0.036, fg=GOLD, font=g.font, align=TextNode.A_left, shadow=(0, 0, 0, 0.8))
        bar = DirectFrame(parent=root, frameColor=(GOLD[0], GOLD[1], GOLD[2], 0.8), frameSize=(0.42, 0.42 + max(0.1, tw - 0.42), -0.0015, 0.0015),
                          pos=(0, 0, 0.21), relief=DGG.FLAT)
        bar.setTransparency(TransparencyAttrib.M_alpha)
        OnscreenText(self.p.d['title'].upper(), parent=root, pos=(0.01, -0.1), scale=0.034, fg=(0.89, 0.75, 0.48, 1), font=g.font_r,
                     align=TextNode.A_left, shadow=(0, 0, 0, 0.8))
        OnscreenText(self.f['tag'], parent=root, pos=(0.01, -0.155), scale=0.04, fg=CHALK, font=g.font_r, align=TextNode.A_left, shadow=(0, 0, 0, 0.8))
        root.setColorScale(1, 1, 1, 0)
        self.ui_nodes.append(root)
        # the goodbye card, in the same place and style
        cb = self.fclose = DirectFrame(parent=g.a2dTopLeft, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), pos=(0.22, 0, -0.4))
        OnscreenText(self.f['close'], parent=cb, pos=(0, 0), scale=0.11, fg=CHALK, font=g.font, align=TextNode.A_left,
                     shadow=(acc[0] * 0.25, acc[1] * 0.25, acc[2] * 0.35, 0.95), shadowOffset=(0.02, 0.02))
        bar2 = DirectFrame(parent=cb, frameColor=(GOLD[0], GOLD[1], GOLD[2], 0.8), frameSize=(0, max(0.4, g.ui._text_w(self.f['close'], 0.11)), -0.0015, 0.0015),
                           pos=(0, 0, -0.05), relief=DGG.FLAT)
        bar2.setTransparency(TransparencyAttrib.M_alpha)
        OnscreenText(f"{self.p.d['name']}  ·  {self.p.d['blurb']}", parent=cb, pos=(0.005, -0.11), scale=0.034, fg=GOLD, font=g.font_r,
                     align=TextNode.A_left, shadow=(0, 0, 0, 0.8))
        cb.setColorScale(1, 1, 1, 0)
        self.ui_nodes.append(cb)

    def _go(self, iv):
        iv.start(); self.ivals.append(iv)

    def _say(self, who, text):
        self.sub_who.setText(who); self.sub_txt.setText(text)
        self._go(Sequence(LerpColorScaleInterval(self.sub, 0.2, (1, 1, 1, 0)), LerpColorScaleInterval(self.sub, 0.5, (1, 1, 1, 1))))

    def _cut(self):
        """a quick dip through black between shots"""
        self._go(Sequence(LerpColorScaleInterval(self.fade, 0.18, (1, 1, 1, 0.85), startColorScale=(1, 1, 1, 0)),
                 LerpColorScaleInterval(self.fade, 0.4, (1, 1, 1, 0))))

    def _show_cards(self):
        g = self.g
        f = self.cards = DirectFrame(parent=g.a2dRightCenter, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), pos=(0.4, 0, 0.12))
        self.ui_nodes.append(f)
        for i, gm in enumerate(self.games):
            y = 0.32 - i * 0.33
            fr = DirectFrame(parent=f, frameColor=(1, 1, 1, 1), frameTexture=g.ui.skin.gamecard(self.f['glow']), frameSize=(-0.11, 0.11, -0.16, 0.15),
                             pos=(-0.2, 0, y), relief=DGG.FLAT)
            fr.setTransparency(TransparencyAttrib.M_alpha)
            im = OnscreenImage(g.world.cover_tex(gm[0]), parent=f, pos=(-0.2, 0, y + 0.02), scale=(0.09, 1, 0.12)); im.setTransparency(TransparencyAttrib.M_alpha)
            OnscreenText(gm[1], parent=f, pos=(-0.34, y + 0.02), scale=0.032, fg=CHALK, font=g.font, align=TextNode.A_right, shadow=(0, 0, 0, 0.8))
            OnscreenText(f"by {gm[2]}", parent=f, pos=(-0.34, y - 0.025), scale=0.03, fg=GOLD, font=g.font_r, align=TextNode.A_right, shadow=(0, 0, 0, 0.8))
        f.setColorScale(1, 1, 1, 0)
        self._go(Parallel(LerpPosInterval(f, 0.8, (0, 0, 0.12), blendType='easeOut'), LerpColorScaleInterval(f, 0.8, (1, 1, 1, 1))))

    def _show_closing(self):
        g = self.g
        f = self.closing = DirectFrame(parent=g.aspect2d, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), pos=(0, 0, 0.3))
        OnscreenText(self.f['close'], parent=f, pos=(0, 0), scale=0.1, fg=CHALK, font=g.font, shadow=(0.3, 0.2, 0.5, 0.9), shadowOffset=(0.03, 0.03))
        OnscreenText(f"{self.p.d['name']}  ·  {self.p.d['blurb']}", parent=f, pos=(0, -0.07), scale=0.034, fg=GOLD, font=g.font_r, shadow=(0, 0, 0, 0.8))
        f.setColorScale(1, 1, 1, 0)
        self._go(LerpColorScaleInterval(f, 0.9, (1, 1, 1, 1)))
        self.ui_nodes.append(f)

    # -------------------------------------------------------------------- the five shots
    def _camera(self, shot, u):
        """camera position, look-at point and up vector for shot number shot at progress u (0..1)"""
        C, R = self.C, self.p.R
        up0, s0, f0 = self._basis(self.pad)
        if shot == 0:     # the arrival: a long arc from space toward the side of the planet with the pad
            e = ease(u)
            a = -1.4 + 1.1 * e
            el = 1.15 - 0.45 * e
            dist = R * (5.2 - 2.3 * e)
            dirv = up0 * math.cos(el) + (s0 * math.cos(a) + f0 * math.sin(a)) * math.sin(el)
            return C + dirv * dist, C + up0 * R * 0.3 * e, up0
        if shot == 1:     # the hosts say hello: a slow dolly toward them
            e = ease(u)
            hm = self._surf(self.host_mid, 1.0)
            up = to_vec3(self.host_mid)
            cam = self.cam2 + (hm - self.cam2) * (0.05 + 0.18 * e) + up * (0.4 - 0.3 * e)
            side = (hm - cam).cross(up); side.normalize()
            return cam + side * (0.8 * (e - 0.5)), hm + up * 0.2, up
        if shot == 2:     # a low flight over the land from the hosts to the building, looking ahead to the horizon
            e = ease(u)
            d = _slerp(self.host_mid, self.bld_dir, 0.05 + 0.8 * e)
            ahead = _slerp(self.host_mid, self.bld_dir, min(1.0, 0.45 + 0.7 * e))
            up = to_vec3(d)
            return self._surf(d, 9.0 + 6.0 * math.sin(e * math.pi)), self._surf(ahead, 6.0), up
        if shot == 3:     # a slow turn around the main building
            e = ease(u)
            up, s, f = self._basis(self.bld_dir)
            to_pad = to_vec3(self.pad) - up * to_vec3(self.pad).dot(up)
            if to_pad.length() > 1e-4:
                to_pad.normalize()
            else:
                to_pad = f
            side = up.cross(to_pad)
            a = -0.7 + 1.2 * e
            dirv = to_pad * math.cos(a) + side * math.sin(a)
            target = self.bld + up * 3.5
            return self.bld + dirv * (16 - 3 * e) + up * (5.5 + 2 * e), target, up
        # shot 4: pull back to space, the planet turning below
        e = ease(u)
        up = to_vec3(self.bld_dir)
        dist = R * (1.2 + 3.6 * e)
        side = up.cross(up0 if abs(up.dot(up0)) < 0.95 else s0); side.normalize()
        cam = C + up * dist + side * R * 1.2 * e
        look_at = self.bld * (1 - e) + C * e
        look_at = Point3(look_at.x, look_at.y, look_at.z)
        return cam, look_at, up * (1 - e) + up0 * e

    def update(self, dt):
        if self.done_:
            return
        g = self.g
        self.t += dt
        for w in (getattr(g, 'music_hud', None), g.ui.toast_f):
            if w is not None:
                w.hide()
        t = self.t
        acc = 0.0
        seg, u, ts = len(self.seq) - 1, 1.0, 0.0
        for i, (_, _, dur) in enumerate(self.seq):
            if t < acc + dur:
                seg, u, ts = i, (t - acc) / dur, t - acc
                break
            acc += dur
        if seg != self.shot:
            self._enter(seg)
        kind, which, _ = self.seq[seg]
        if kind == 'paint':
            P = self.painted['B' if which == 'B' else 'A']
            P.update(t, u)
            if self.ftitle_rings and which == 'A':
                back, front, rs = self.ftitle_rings
                kk = 1.0 + 0.015 * math.sin(t * 0.9)
                for im in (back, front):
                    im.setScale(rs[0] * kk, 1, rs[1] * (2.0 - kk))
        else:
            pos, at, up = self._camera(which, u)
            g.camera.setPos(g.render, pos)
            g.camera.lookAt(at, up)
            fov = 70.0 if which in (1, 3) else 64.0
            g.camLens.setFov(fov)
            if getattr(g, 'post', None):
                g.post.sync_lens()
        # the 3D hosts breathe, bob and turn toward the camera; the one speaking bounces a little
        speaker = {1: 0, 2: 1, 3: 2}.get(which, -1) if kind == '3d' else -1
        for i, h in enumerate(self.hosts):
            n = h['node']
            bob = 0.05 * math.sin(t * 2.0 + h['ph'])
            if i == speaker:
                bob += 0.12 * abs(math.sin(t * 6.0))
            n.setPos(h['base'] + h['up'] * (bob + (0.35 if self.f['alien'] in ('star', 'cube') else 0.0)))
            n.setR(4 * math.sin(t * 1.4 + h['ph']) + (6 * math.sin(t * 7) if i == speaker else 0))
        if t >= sum(d for _, _, d in self.seq):
            self.finish()

    def _paint(self, which):
        """switch the painted scene on (A, B or C, C being A seen while saying goodbye) or off (None)"""
        g = self.g
        for k, P in self.painted.items():
            P.hide()
        # in the painted land the hosts stand low in the picture, so the subtitles move up into the sky there
        if which == 'B':
            self.sub.reparentTo(g.a2dTopCenter); self.sub.setPos(0, 0, -0.27)
        else:
            self.sub.reparentTo(g.a2dBottomCenter); self.sub.setPos(0, 0, 0.27)
        if which is None:
            g.render.show()
            self.paint_on = None
            return
        g.render.hide()
        P = self.painted['B' if which == 'B' else 'A']
        if which == 'A':
            P.show(zoom=(1.0, 1.1), focus=(-0.55, -0.25), speaker=-1)
        elif which == 'B':
            P.show(zoom=(1.0, 1.07), focus=(-0.1, -0.3), speaker=1)
        else:
            P.show(zoom=(1.12, 1.0), focus=(-0.55, -0.25), speaker=9)
        self.paint_on = which

    def _enter(self, seg):
        prev = self.shot
        self.shot = seg
        f = self.f
        kind, which, dur = self.seq[seg]
        if seg > 0:
            self._cut()        # switch while the screen is darkest
            self._go(Sequence(Wait(0.17), Func(self._paint, which if kind == 'paint' else None)))
        else:
            self._paint(which if kind == 'paint' else None)
        if kind == 'paint' and which == 'A':
            self._go(Sequence(Wait(0.9), Parallel(LerpColorScaleInterval(self.ftitle, 1.1, (1, 1, 1, 1)),
                                                  LerpPosInterval(self.ftitle, 1.3, (0.22, 0, -0.42), startPos=(0.12, 0, -0.42), blendType='easeOut')),
                              Wait(max(0.5, dur - 3.0)), LerpColorScaleInterval(self.ftitle, 0.6, (1, 1, 1, 0))))
        elif kind == 'paint' and which == 'B':
            self._say(f['hosts'][1], f['lines'][1])
        elif kind == 'paint' and which == 'C':
            self._go(LerpColorScaleInterval(self.sub, 0.4, (1, 1, 1, 0)))
            self._go(Sequence(Wait(0.4), Parallel(LerpColorScaleInterval(self.fclose, 1.0, (1, 1, 1, 1)),
                                                  LerpPosInterval(self.fclose, 1.2, (0.22, 0, -0.4), startPos=(0.12, 0, -0.4), blendType='easeOut'))))
            self._go(Sequence(Wait(max(0.5, dur - 1.0)), LerpColorScaleInterval(self.fade, 0.9, (1, 1, 1, 1), startColorScale=(1, 1, 1, 0))))
        elif which == 0:
            if not self.painted:
                self._go(Sequence(Wait(1.0), LerpColorScaleInterval(self.title, 1.0, (1, 1, 1, 1)), Wait(2.0),
                         LerpColorScaleInterval(self.title, 0.7, (1, 1, 1, 0))))
            self._go(LerpColorScaleInterval(self.sub, 0.3, (1, 1, 1, 0)))
        elif which == 1:
            self._say(f"{f['hosts'][0]} of {self.p.d['name']}", f['lines'][0])
        elif which == 2:
            self._say(f['hosts'][1], f['lines'][1])
        elif which == 3:
            self._say(f['hosts'][2], f['lines'][2])
            self._show_cards()
        elif which == 4:
            self._go(LerpColorScaleInterval(self.sub, 0.5, (1, 1, 1, 0)))
            if self.cards is not None:
                self._go(LerpColorScaleInterval(self.cards, 0.6, (1, 1, 1, 0)))
            if not self.painted:
                self._show_closing()
                self._go(Sequence(Wait(3.6), LerpColorScaleInterval(self.fade, 0.9, (1, 1, 1, 1), startColorScale=(1, 1, 1, 0))))

    def finish(self):
        if self.done_:
            return
        self.done_ = True
        g = self.g
        for iv in self.ivals:
            try:
                iv.pause()
            except Exception:
                pass
        g.camLens.setFov(self.prev_fov)
        if getattr(g, 'post', None):
            g.post.sync_lens()
        for n in self.ui_nodes:
            try:
                n.destroy()
            except Exception:
                pass
        for n in self.nodes:
            n.removeNode()
        for P in self.painted.values():
            P.destroy()
        g.render.show()
        self.on_done()
