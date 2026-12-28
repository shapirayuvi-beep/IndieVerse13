"""The opening screen: a painted night above the clouds. A big teal planet with the Lantern Ring (a floating ring
town) in front of it, cloud-wrapped towers with ring gates, and a little traveller with a coral scarf sitting on an
old stone ledge beside a lantern. The IndieVerse logo sits in a thin golden orbit emblem at the top left, the menu
runs down the left with a gold arrow-shaped bar on the chosen line, and key hints sit at the bottom right.

The picture is made of layers (painted by tools/make_title_art.py) that move a little on their own and with the
mouse: clouds drift, the ring town bobs, the scarf sways in the wind, the lantern flickers, stars twinkle and now
and then a shooting star crosses the sky. Arrow keys or W/S move the gold bar, Enter or a click picks."""
import functools
import json
import math
import os
import random
import numpy as np
from direct.gui.DirectGui import DirectFrame, DirectButton, OnscreenText, OnscreenImage, DGG
from direct.showbase.DirectObject import DirectObject
from direct.interval.IntervalGlobal import LerpColorScaleInterval, LerpPosInterval, Sequence, Wait, Parallel, Func
from panda3d.core import TextNode, TransparencyAttrib, SamplerState
from . import assets3d
from .ahead import away
from .ui import _rgba_tex, GOLD, CHALK, SOFT, INK
from .boards import Canvas


@functools.lru_cache(maxsize=2)
def _ring_tex(front):
    return away(_ring_picture, front)


def _ring_picture(front):
    """one half of a tilted golden ring, with a soft glow; front=True is the half that passes in front of the word"""
    w, h = 1600, 520
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    a = math.radians(-8)
    X = (xx - cx) * math.cos(a) - (yy - cy) * math.sin(a)
    Y = (xx - cx) * math.sin(a) + (yy - cy) * math.cos(a)
    R = np.hypot(X / (w * 0.46), Y / (h * 0.2))
    d = np.abs(R - 1.0) * (w * 0.46) * 0.22
    core = np.clip(1.0 - d / 3.2, 0, 1)
    glow = np.exp(-(d / 14.0) ** 2) * 0.55
    inner = np.clip(1.0 - np.abs(R - 0.955) * (w * 0.46) * 0.22 / 1.6, 0, 1) * 0.45
    half = (Y > 0) if front else (Y <= 0)      # image rows grow downward: Y > 0 is the lower, nearer half
    alpha = np.clip(core + glow + inner, 0, 1) * half
    img = np.zeros((h, w, 4), np.float32)
    img[..., 0] = 1.0; img[..., 1] = 0.82 + 0.12 * core; img[..., 2] = 0.42 + 0.4 * core
    img[..., 3] = alpha
    return _rgba_tex(img, 'logo-ring')

def _mote_tex():
    c = Canvas(None, 64, 64, (0, 0, 0), (0, 0, 0))
    c.glow(32, 32, 30, (1.0, 0.9, 0.7), 1.0); c.circle(32, 32, 3, (1, 1, 1), 1.0)
    c.a[..., 3] = np.clip(c.a[..., :3].max(axis=2), 0, 1)
    return _rgba_tex(c.a, 'mote')




ART = 'assets/title'
DEPTH = {'sky': 0.15, 'planet': 0.3, 'station': 0.4, 'clouds_far': 0.5, 'towers': 0.6, 'clouds_near': 0.8,
         'ledge': 1.0, 'scarf': 1.0, 'hero': 1.0, 'lantern': 1.0, 'vignette': 0.0}
ORDER = ['sky', 'planet', 'station', 'clouds_far', 'towers', 'clouds_near', 'ledge', 'scarf', 'hero', 'lantern', 'vignette']
SHOT = ['far', 'near', 'vignette']           # stage R10: a picture taken in the game itself, in two depths (tools/make_title_shot.py)
DEPTH.update(far=0.2, near=0.9)
FULL = dict(x=0, y=0, w=1920, h=1080); FIRE = (1622, 822)
ZOOM = 1.035


def _shot_ready():
    return (assets3d.on() or not os.path.exists(f'{ART}/sky.png')) and all(os.path.exists(f'{ART}/shot/{n}') for n in ('far.jpg', 'near.jpg', 'near_a.png'))


def _tex(g, name):
    if name in ('far', 'near'):
        t = g.loader.loadTexture(f'{ART}/shot/{name}.jpg', *([f'{ART}/shot/near_a.png'] if name == 'near' else []))
    else:
        t = g.loader.loadTexture(f'{ART}/{name}.png')
    t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setMagfilter(SamplerState.FT_linear)
    t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp)
    return t


class TitleScreen(DirectObject):
    def __init__(self, g):
        super().__init__()
        self.g, self.ui = g, g.ui
        self.nodes, self.motes = [], []
        self.t = 0.0
        self.sel = 0
        self.par = [0.0, 0.0]
        with open(f'{ART}/layers.json', encoding='utf-8') as f:
            self.meta = json.load(f)
        self._backdrop()
        self._logo()
        self._menu()
        self._hints()
        self._sparkles()
        # the 3D world is hidden behind the painting while the title is up
        g.render.hide()
        for k, fn in (('arrow_up', lambda: self.move(-1)), ('arrow_down', lambda: self.move(1)), ('w', lambda: self.move(-1)),
                      ('s', lambda: self.move(1)), ('enter', self.activate)):
            self.accept(k, fn)
        self._intro()

    # ---------------------------------------------------------------- the painted backdrop
    def _backdrop(self):
        g = self.g
        self.stage = g.aspect2d.attachNewNode('title-stage')
        self.stage.setDepthWrite(False); self.stage.setDepthTest(False)
        self.nodes.append(self.stage)
        self.layers = {}
        pts = self.meta['_points']
        self.shot = _shot_ready()
        for i, name in enumerate(SHOT if self.shot else ORDER):
            m = self.meta.get(name, FULL)
            holder = self.stage.attachNewNode(name)
            # pivot points: the scarf turns round the neck, the ring town round its middle, the hero breathes from the ledge
            if name == 'scarf':
                pv = pts['scarf_pivot']
            elif name == 'station':
                pv = pts['station']
            elif name == 'hero':
                pv = [m['x'] + m['w'] / 2, m['y'] + m['h']]
            elif name == 'lantern':
                pv = pts['lantern']
            else:
                pv = [m['x'] + m['w'] / 2, m['y'] + m['h'] / 2]
            img = OnscreenImage(_tex(g, name), parent=holder)
            img.setTransparency(TransparencyAttrib.M_alpha)
            img.setBin('background', 10 + i * 2)
            self.layers[name] = dict(holder=holder, img=img, pv=pv, m=m)
        self._fit()

    def _px(self, x, y):
        """a pixel of the 1920x1080 painting to a point on screen (the painting covers the window)"""
        return (x / 960.0 - 1.0) * (16 / 9) * self.k, (1.0 - y / 540.0) * self.k

    def _fit(self):
        ar = self.g.getAspectRatio()
        self.ar = ar
        self.k = max(1.0, ar / (16 / 9)) * ZOOM
        for name, L in self.layers.items():
            m, pv = L['m'], L['pv']
            hx, hz = self._px(*pv)
            cx, cz = self._px(m['x'] + m['w'] / 2, m['y'] + m['h'] / 2)
            L['base'] = (hx, hz)
            L['holder'].setPos(hx, 0, hz)
            L['img'].setPos(cx - hx, 0, cz - hz)
            L['img'].setScale(m['w'] / 960.0 * (16 / 9) * self.k / 2, 1, m['h'] / 540.0 * self.k / 2)

    # ---------------------------------------------------------------- the logo in its orbit emblem
    def _logo(self):
        g = self.g
        root = DirectFrame(parent=g.a2dTopLeft, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), pos=(0.24, 0, -0.34))
        self.logo = root; self.nodes.append(root)
        em = self.meta['emblem']
        eh = 0.56; ew = eh * em['w'] / em['h']
        emb = OnscreenImage(_tex(g, 'emblem'), parent=root, pos=(ew / 2 - 0.12, 0, -0.03), scale=(ew / 2, 1, eh / 2))
        emb.setTransparency(TransparencyAttrib.M_alpha)
        self.emblem = emb
        sc = 0.165
        wc = self.ui._text_w('Indie', sc); wr = self.ui._text_w('Verse', sc)
        tw = wc + wr
        lx = 0.06
        logo = root.attachNewNode('word')
        logo.setPos(lx, 0, -0.06)
        rx = tw / 2
        rs = (tw * 0.62, tw * 0.62 * 520 / 1600)
        back = OnscreenImage(_ring_tex(False), parent=logo, pos=(rx, 0, 0.045), scale=(rs[0], 1, rs[1]))
        back.setTransparency(TransparencyAttrib.M_alpha)
        OnscreenText('Indie', parent=logo, pos=(0, 0), scale=sc, fg=CHALK, font=g.font, align=TextNode.A_left,
                     shadow=(0.03, 0.04, 0.1, 0.9), shadowOffset=(0.025, 0.025))
        OnscreenText('Verse', parent=logo, pos=(wc, 0), scale=sc, fg=GOLD, font=g.font, align=TextNode.A_left,
                     shadow=(0.03, 0.04, 0.1, 0.9), shadowOffset=(0.025, 0.025))
        front = OnscreenImage(_ring_tex(True), parent=logo, pos=(rx, 0, 0.045), scale=(rs[0], 1, rs[1]))
        front.setTransparency(TransparencyAttrib.M_alpha)
        self.ring_imgs = (back, front); self.ring_scale = rs
        OnscreenText('A LITTLE SOLAR SYSTEM OF INDIE GAMES', parent=root, pos=(lx + 0.012, -0.24), scale=0.032, fg=(0.95, 0.8, 0.5, 1),
                     font=g.font, align=TextNode.A_left, shadow=(0, 0, 0, 0.8))

    # ---------------------------------------------------------------- the menu
    def _menu(self):
        g = self.g
        sv = g.save
        started = sv['points'] != 2340 or len(sv['visited']) > 1 or sv['owned']
        self.items = [('Continue your journey' if started else 'Start exploring', g._begin),
                      ('Galaxy map', lambda: g._begin(then='map')),
                      ('Settings', lambda: g.open_pause(settings=True)),
                      ('Music', lambda: g.music_panel()),
                      ('How to play', lambda: g.open_help()),
                      ('Quit', g.userExit)]
        # a soft shade under the menu, so every line reads over the clouds and the wall
        sh = DirectFrame(parent=g.a2dLeftCenter, frameColor=(1, 1, 1, 0.82), frameTexture=self.ui.skin.shade(), frameSize=(0, 1.5, -1.05, 1.05), relief=DGG.FLAT)
        sh.setTransparency(TransparencyAttrib.M_alpha); sh.setBin('background', 45); self.nodes.append(sh)
        root = DirectFrame(parent=g.a2dLeftCenter, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), pos=(0.2, 0, 0.0))
        self.menu = root; self.nodes.append(root)
        self.x0, self.y0, self.dy, self.iw = 0.07, 0.2, 0.104, 0.72
        bm = self.meta['menu_bar']
        bh = 0.09; bw = max(bh * bm['w'] / bm['h'], self.ui._text_w(self.items[0][0], 0.05) + 0.19)
        self.bar = OnscreenImage(_tex(g, 'menu_bar'), parent=root, pos=(self.x0 - 0.035 + bw / 2, 0, self.y0), scale=(bw / 2, 1, bh / 2))
        self.bar.setTransparency(TransparencyAttrib.M_alpha)
        self.diamond = OnscreenImage(_tex(g, 'menu_diamond'), parent=root, pos=(self.x0 - 0.09, 0, self.y0), scale=0.026)
        self.diamond.setTransparency(TransparencyAttrib.M_alpha)
        self.rows = []
        for i, (text, cb) in enumerate(self.items):
            y = self.y0 - i * self.dy
            row = DirectFrame(parent=root, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), pos=(0, 0, y))
            ln = DirectFrame(parent=row, frameColor=(0.86, 0.78, 0.6, 0.32), frameSize=(self.x0, self.x0 + self.iw * 0.8, -0.0016, 0.0016),
                             pos=(0, 0, -self.dy / 2 + 0.004), relief=DGG.FLAT)
            ln.setTransparency(TransparencyAttrib.M_alpha)
            txt = OnscreenText(text, parent=row, pos=(self.x0 + 0.035, -0.016), scale=0.05, fg=CHALK, font=g.font,
                               align=TextNode.A_left, shadow=(0.02, 0.03, 0.08, 0.75), shadowOffset=(0.004, 0.004), mayChange=True)
            hit = DirectButton(parent=row, frameColor=(0, 0, 0, 0), frameSize=(self.x0 - 0.04, self.x0 + self.iw, -self.dy / 2, self.dy / 2),
                               relief=DGG.FLAT, command=lambda k=i: self.activate(k), rolloverSound=None, clickSound=None,
                               pressEffect=0)
            hit.bind(DGG.ENTER, lambda e, k=i: self.select(k))
            self.rows.append(dict(row=row, txt=txt, y=y, line=ln))
        # your progress, quietly under the menu
        found = len(sv.d.get('found_games', []))
        self.prog = OnscreenText(f"{sv['points']:,} points   ·   {g.tier()} supporter   ·   {len(sv['owned'])} games   ·   {found} hidden finds",
                                 parent=g.a2dTopRight, pos=(-0.08, -0.08), scale=0.034, fg=(0.96, 0.9, 0.76, 1), font=g.font,
                                 align=TextNode.A_right, shadow=(0, 0, 0, 0.9))
        self.nodes.append(self.prog)
        self.bar_z = self.y0
        self.select(0, sound=False)

    def select(self, i, sound=True):
        if self.ui.open:
            return
        i %= len(self.items)
        if sound and i != self.sel:
            self.g.sfx('tag', 0.25, 1.4)
        self.sel = i
        for k, r in enumerate(self.rows):
            on = k == i
            r['txt'].setFg(INK if on else (CHALK[0], CHALK[1], CHALK[2], 0.86))
            r['txt'].setShadow((0, 0, 0, 0) if on else (0.02, 0.03, 0.08, 0.75))
            r['line'].setColorScale(1, 1, 1, 0 if on else 1)

    def move(self, d):
        if self.ui.open:
            return
        self.select(self.sel + d)

    def activate(self, i=None):
        if self.ui.open:
            return
        if i is not None:
            self.select(i, sound=False)
        self.g.sfx('pop', 0.35)
        self.items[self.sel][1]()

    # ---------------------------------------------------------------- key hints at the bottom right
    def _hints(self):
        g = self.g
        root = DirectFrame(parent=g.a2dBottomRight, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), pos=(-0.1, 0, 0.1 if not getattr(self, 'info', None) else 0.052))
        self.hint_root = root; self.nodes.append(root)
        x = 0.0
        for j, (key, label) in enumerate([('key_mouse', 'Click'), ('key_enter', 'Select'), ('key_updown', 'Move')]):
            if j:
                dot = DirectFrame(parent=root, frameColor=(0.86, 0.78, 0.6, 0.6), frameSize=(-0.005, 0.005, -0.005, 0.005),
                                  pos=(x - 0.04, 0, 0), relief=DGG.FLAT)
                dot.setR(45)
                x -= 0.08
            w = self.ui._text_w(label, 0.036)
            x -= w
            OnscreenText(label, parent=root, pos=(x, -0.012), scale=0.036, fg=(0.96, 0.93, 0.86, 1), font=g.font,
                         align=TextNode.A_left, shadow=(0, 0, 0, 0.8))
            x -= 0.05
            k = OnscreenImage(_tex(g, key), parent=root, pos=(x, 0, 0), scale=0.033)
            k.setTransparency(TransparencyAttrib.M_alpha)
            x -= 0.04
        for a, b in ((x - 0.2, x - 0.02), (0.02, 0.09)):
            ln = DirectFrame(parent=root, frameColor=(0.86, 0.78, 0.6, 0.35), frameSize=(a, b, -0.0015, 0.0015), relief=DGG.FLAT)
            ln.setTransparency(TransparencyAttrib.M_alpha)

    # ---------------------------------------------------------------- twinkles, fireflies, a lantern glow, shooting stars
    def _sparkles(self):
        tex = _mote_tex()
        r = random.Random(5)
        for i in range(22):     # twinkling stars in the open sky
            x, y = r.uniform(120, 1300), r.uniform(20, 520)
            m = OnscreenImage(tex, parent=self.stage, scale=r.uniform(0.006, 0.014))
            m.setTransparency(TransparencyAttrib.M_alpha); m.setBin('background', 11)
            self.motes.append(dict(n=m, kind='star', px=(x, y), ph=r.uniform(0, 6.3), sp=r.uniform(0.8, 2.2), d=DEPTH['sky']))
        for i in range(14):     # fireflies by the glowing flowers and the lantern
            x, y = (r.uniform(700, 1860), r.uniform(640, 1000)) if self.shot else (r.uniform(20, 760), r.uniform(640, 1040))
            m = OnscreenImage(tex, parent=self.stage, scale=r.uniform(0.007, 0.012))
            m.setTransparency(TransparencyAttrib.M_alpha); m.setBin('background', 40); m.setColor(0.8, 0.75, 1.0, 1)
            self.motes.append(dict(n=m, kind='fly', px=(x, y), ph=r.uniform(0, 6.3), sp=r.uniform(0.3, 0.8), d=1.0))
        lg = OnscreenImage(tex, parent=self.stage, scale=0.09)
        lg.setTransparency(TransparencyAttrib.M_alpha); lg.setBin('background', 41); lg.setColor(1, 0.75, 0.4, 1)
        self.motes.append(dict(n=lg, kind='lamp', px=FIRE if self.shot else tuple(self.meta['_points']['lantern']), ph=0, sp=1, d=1.0))
        self.shoot = OnscreenImage(tex, parent=self.stage)        # one shooting star, reused
        self.shoot.setTransparency(TransparencyAttrib.M_alpha); self.shoot.setBin('background', 12)
        self.shoot.setColor(1, 0.95, 0.85, 1); self.shoot.hide()
        self.shoot_t = -4.0
        self.shoot_path = None

    # ---------------------------------------------------------------- arrival
    def _intro(self):
        g = self.g
        self.black = DirectFrame(parent=g.render2d, frameColor=(0.01, 0.01, 0.03, 1), frameSize=(-1, 1, -1, 1), relief=DGG.FLAT)
        self.black.setBin('gui-popup', 90); self.black.setTransparency(TransparencyAttrib.M_alpha)
        self.nodes.append(self.black)
        for n in (self.logo, self.hint_root, self.prog, self.bar, self.diamond):
            n.setColorScale(1, 1, 1, 0)
        lz = self.logo.getZ()
        self.logo.setX(0.16)
        seq = [Sequence(LerpColorScaleInterval(self.black, 1.6, (1, 1, 1, 0), blendType='easeIn'), Func(self.black.hide)),
               Sequence(Wait(0.6), Parallel(LerpColorScaleInterval(self.logo, 1.2, (1, 1, 1, 1)),
                                            LerpPosInterval(self.logo, 1.4, (0.24, 0, lz), blendType='easeOut')))]
        for i, r in enumerate(self.rows):
            r['row'].setColorScale(1, 1, 1, 0); r['row'].setX(-0.06)
            seq.append(Sequence(Wait(1.0 + i * 0.1), Parallel(LerpColorScaleInterval(r['row'], 0.5, (1, 1, 1, 1)),
                                                              LerpPosInterval(r['row'], 0.6, (0, 0, r['y']), blendType='easeOut'))))
        seq.append(Sequence(Wait(1.25), Parallel(LerpColorScaleInterval(self.bar, 0.5, (1, 1, 1, 1)),
                                                 LerpColorScaleInterval(self.diamond, 0.5, (1, 1, 1, 1)))))
        seq.append(Sequence(Wait(1.8), LerpColorScaleInterval(self.prog, 0.8, (1, 1, 1, 1))))
        seq.append(Sequence(Wait(2.2), LerpColorScaleInterval(self.hint_root, 0.8, (1, 1, 1, 1))))
        self.ivals = Parallel(*seq); self.ivals.start()

    def _hud(self, on):
        ui = self.ui
        for w in (ui.where, ui.where_sub, ui.points, ui.rank, getattr(self.g, 'music_hud', None), getattr(ui, 'toast_f', None)):
            if w is not None and not (on and w is ui.toast_f):
                w.show() if on else w.hide()

    # ---------------------------------------------------------------- every frame
    def update(self, dt):
        self.t += dt
        t = self.t
        g = self.g
        self._hud(False)
        if abs(g.getAspectRatio() - self.ar) > 1e-3:
            self._fit()
        # parallax: follow the mouse a little, and drift slowly on their own
        mx = my = 0.0
        if g.mouseWatcherNode.hasMouse():
            mx, my = g.mouseWatcherNode.getMouseX(), g.mouseWatcherNode.getMouseY()
        k = min(1.0, dt * 2.5)
        self.par[0] += (mx - self.par[0]) * k; self.par[1] += (my - self.par[1]) * k
        px = -self.par[0] * 0.03 + math.sin(t * 0.07) * 0.012
        pz = -self.par[1] * 0.018 + math.sin(t * 0.09) * 0.006
        for name, L in self.layers.items():
            d = DEPTH[name]
            hx, hz = L['base']
            x, z = hx + px * d, hz + pz * d
            h = L['holder']
            if name == 'clouds_far':
                x += math.sin(t * 0.045) * 0.02
            elif name == 'clouds_near':
                x += math.sin(t * 0.06 + 1.0) * 0.03
            elif name == 'station':
                z += math.sin(t * 0.55) * 0.01
                h.setR(math.sin(t * 0.3) * 0.6)
            elif name == 'scarf':
                h.setR(math.sin(t * 1.3) * 3.5 + math.sin(t * 3.1) * 1.4 - 1.0)
            elif name == 'hero':
                h.setSz(1.0 + 0.008 * math.sin(t * 1.6))
            h.setPos(x, 0, z)
        # the gold bar glides to the chosen line
        ty = self.y0 - self.sel * self.dy
        self.bar_z += (ty - self.bar_z) * min(1.0, dt * 14)
        self.bar.setZ(self.bar_z); self.diamond.setZ(self.bar_z)
        self.diamond.setR(math.sin(t * 1.4) * 6)
        # the logo ring breathes
        kk = 1.0 + 0.012 * math.sin(t * 0.8)
        for img in self.ring_imgs:
            img.setScale(self.ring_scale[0] * kk, 1, self.ring_scale[1] * (2.0 - kk))
        # twinkles, fireflies, lantern
        for m in self.motes:
            x, y = m['px']
            d = m['d']
            if m['kind'] == 'fly':
                x += math.sin(t * m['sp'] + m['ph']) * 30; y += math.cos(t * m['sp'] * 1.3 + m['ph']) * 18
                a = max(0.0, math.sin(t * m['sp'] * 2 + m['ph'])) * 0.8
            elif m['kind'] == 'lamp':
                a = 0.55 + 0.12 * math.sin(t * 7.0) + 0.08 * math.sin(t * 13.0 + 1.0)
            else:
                a = 0.25 + 0.6 * max(0.0, math.sin(t * m['sp'] + m['ph'])) ** 3
            sx, sz = self._px(x, y)
            m['n'].setPos(sx + px * d, 0, sz + pz * d)
            m['n'].setColorScale(1, 1, 1, a)
        # a shooting star every little while
        self.shoot_t += dt
        if self.shoot_path is None and self.shoot_t > 0:
            r = random.Random(int(t * 1000))
            x0, y0 = r.uniform(700, 1400), r.uniform(30, 160)
            self.shoot_path = (x0, y0, x0 - r.uniform(380, 560), y0 + r.uniform(140, 220))
            self.shoot_t = 0.0
            self.shoot.show()
        if self.shoot_path is not None:
            x0, y0, x1, y1 = self.shoot_path
            f = self.shoot_t / 1.1
            if f >= 1.0:
                self.shoot.hide(); self.shoot_path = None
                self.shoot_t = -random.uniform(5.0, 9.0)
            else:
                sx, sz = self._px(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)
                bx, bz = self._px(x0, y0)
                ex, ez = self._px(x1, y1)
                ang = math.degrees(math.atan2(ez - bz, ex - bx))
                self.shoot.setPos(sx + px * 0.15, 0, sz + pz * 0.15)
                self.shoot.setR(-ang)
                self.shoot.setScale(0.09, 1, 0.006)
                self.shoot.setColorScale(1, 1, 1, math.sin(f * math.pi) * 0.9)

    def destroy(self):
        self.ignoreAll()
        self._hud(True)
        try:
            self.ivals.finish()
        except Exception:
            pass
        for m in self.motes:
            m['n'].destroy()
        self.shoot.destroy()
        for n in self.nodes:
            n.destroy() if hasattr(n, 'destroy') else n.removeNode()
        self.nodes, self.motes = [], []
        self.g.render.show()
