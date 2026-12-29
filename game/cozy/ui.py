"""On-screen interface: HUD, prompts, toasts and the store panels.
Panels are glowing space-glass cards: a painted nebula background with gold trim, row cards with icons and
progress bars, pill buttons with hover glow, game cards with genre halos, and a hero layout for game pages."""
import math
import re
from direct.gui.DirectGui import DirectFrame, DirectButton, OnscreenText, OnscreenImage, DGG
from direct.interval.IntervalGlobal import LerpScaleInterval, LerpColorScaleInterval, LerpPosInterval, Parallel
from panda3d.core import TextNode, TransparencyAttrib, Texture, SamplerState, CardMaker, NodePath
import numpy as np
from .ahead import away
from .boards import Canvas
from . import assets3d, woodwork

INK = (0.13, 0.08, 0.07, 1)
GOLD = (0.98, 0.8, 0.38, 1)
CHALK = (0.97, 0.94, 0.88, 1)
SOFT = (0.86, 0.79, 0.70, 1)
GREEN = (0.45, 0.9, 0.55)
ACCENTS = {'default': (0.62, 0.45, 1.0), 'fire': (1.0, 0.55, 0.25), 'shop': (1.0, 0.7, 0.3), 'map': (0.35, 0.75, 1.0),
           'game': (0.62, 0.45, 1.0), 'home': (1.0, 0.65, 0.35), 'teleport': (0.4, 0.95, 1.0), 'dev': (0.55, 0.8, 1.0)}


def vignette_tex(w=512, h=288):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    a = np.clip((r - 0.55) / 0.75, 0, 1) ** 1.6 * 0.75
    img = np.zeros((h, w, 4), np.uint8); img[..., 0:3] = (24, 6, 10); img[..., 3] = (a * 255).astype(np.uint8)
    t = Texture('vignette'); t.setup2dTexture(w, h, Texture.T_unsigned_byte, Texture.F_rgba); t.setRamImage(img.tobytes())
    return t


def _rgba_tex(a, name):
    img = np.clip(a, 0, 1)
    data = (img[::-1] * 255).astype(np.uint8)[..., [2, 1, 0, 3]]
    t = Texture(name); t.setup2dTexture(img.shape[1], img.shape[0], Texture.T_unsigned_byte, Texture.F_rgba)
    t.setRamImage(data.tobytes()); t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setMagfilter(SamplerState.FT_linear)
    t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp)
    return t


def _stretch(a, w, h):
    """a small picture (rows, columns, colours) made larger, smoothly"""
    def axis(n, m):
        t = np.clip((np.arange(m) + 0.5) * n / m - 0.5, 0, n - 1); i = np.minimum(t.astype(int), n - 2)
        return i, (t - i).astype(np.float32)
    i, f = axis(a.shape[1], w); a = a[:, i] * (1 - f[None, :, None]) + a[:, i + 1] * f[None, :, None]
    i, f = axis(a.shape[0], h)
    return a[i] * (1 - f[:, None, None]) + a[i + 1] * f[:, None, None]


def _alpha_mask(w, h, r, x=0, y=0, ww=None, hh=None):
    ww = w if ww is None else ww; hh = h if hh is None else hh
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = np.clip(xx, x + r, x + ww - r); cy = np.clip(yy, y + r, y + hh - r)
    d = np.hypot(xx - cx, yy - cy)
    return np.clip(r - d + 0.5, 0, 1)


def _diamond(c, x, y, r, col):
    win = c._win(x - r, y - r, x + r, y + r); xx, yy = c._grid(win)
    d = np.abs(xx - x) + np.abs(yy - y)
    c._blend(win, np.clip(r - d + 0.5, 0, 1), col, 1.0)


class Skin:
    """paints and caches every texture the panels use (the older look; woodwork.py has the wood and brass one)"""
    paper = False              # are game cards and titles paper, with dark words?

    def __init__(self):
        self.cache = {}

    def get(self, key, fn):
        if key not in self.cache:
            self.cache[key] = away(fn)
        return self.cache[key]

    def panel(self, W, H):
        """the big panel, the same for every page of one size; show() adds the page's own colour as a glow on top"""
        def make():
            pw = 1400; ph = int(pw * H / W)
            sw, sh = pw // 6, ph // 6           # the soft colours need no detail: paint them small and stretch
            q = Canvas(None, sw, sh, (0.11, 0.08, 0.22), (0.035, 0.03, 0.09))
            q.glow(sw * 0.92, sh * 0.95, sw * 0.4, (1.0, 0.55, 0.35), 0.16)
            q.glow(sw * 0.7, sh * 0.25, sw * 0.3, (0.3, 0.6, 1.0), 0.1)
            c = Canvas(None, pw, ph)
            c.a[..., :3] = _stretch(q.a[..., :3], pw, ph)
            rng = np.random.default_rng(int(W * 100 + H * 10))
            for i in range(160):
                c.circle(rng.uniform(0, pw), rng.uniform(0, ph), rng.uniform(0.6, 2.0), (1, 1, 1), rng.uniform(0.15, 0.6))
            for i in range(5):
                x, y = rng.uniform(0, pw), rng.uniform(0, ph)
                c.glow(x, y, 14, (1, 1, 1), 0.5); c.circle(x, y, 2.2, (1, 1, 1), 0.9)
            c.rrect(26, 26, pw - 52, pw / (2 * W) * 0.2, 30, (1, 1, 1), 0.04)
            c.rframe(10, 10, pw - 20, ph - 20, 40, 5, GOLD[:3], 0.95)
            c.rframe(22, 22, pw - 44, ph - 44, 30, 2, GOLD[:3], 0.35)
            for (x, y) in ((40, 40), (pw - 40, 40), (40, ph - 40), (pw - 40, ph - 40)):
                c.glow(x, y, 26, (0.62, 0.45, 1.0), 0.6); _diamond(c, x, y, 9, GOLD[:3])
            c.a[..., 3] = _alpha_mask(pw, ph, 40, 4, 4, pw - 8, ph - 8) * 0.97
            return _rgba_tex(c.a, 'panel')
        return self.get(('panel', round(W, 3), round(H, 3)), make)

    def plate(self, W, H, accent=(0.62, 0.45, 1.0)):
        """a small panel for things beside the game (tips, map notes, captions): same glass and gold as the big ones"""
        def make():
            k = 520; pw, ph = int(W * k), int(H * k)
            c = Canvas(None, pw, ph, (0.12, 0.09, 0.23), (0.05, 0.04, 0.12))
            c.glow(pw * 0.1, ph * 0.08, max(pw, ph) * 0.6, accent, 0.22)
            c.rframe(3, 3, pw - 6, ph - 6, 22, 3, GOLD[:3], 0.9)
            c.rframe(10, 10, pw - 20, ph - 20, 16, 1.5, GOLD[:3], 0.3)
            c.a[..., 3] = _alpha_mask(pw, ph, 22, 2, 2, pw - 4, ph - 4) * 0.93
            return _rgba_tex(c.a, 'plate')
        return self.get(('plate', round(W, 2), round(H, 2), accent), make)

    def haze(self):
        """a soft dark cloud behind words that sit straight on the game's picture"""
        def make():
            w, h = 256, 64
            img = np.zeros((h, w, 4), np.float32); img[..., :3] = (0.045, 0.026, 0.02)
            x = np.clip((1 - np.abs(np.linspace(-1, 1, w))) * 7, 0, 1)[None, :]; y = np.clip((1 - np.abs(np.linspace(-1, 1, h))) * 2.6, 0, 1)[:, None]
            img[..., 3] = (x * x * (3 - 2 * x)) * (y * y * (3 - 2 * y)) * 0.62
            return _rgba_tex(img, 'haze')
        return self.get('haze', make)

    def rule(self):
        """the thin gold line with a diamond under a panel's title; it fades out at both ends"""
        def make():
            w, h = 1024, 32
            xx = np.abs(np.linspace(-1, 1, w))[None, :]; yy = np.abs(np.arange(h) - h / 2 + 0.5)[:, None]
            a = np.clip(1.6 - yy, 0, 1) * np.clip((1 - xx) * 3, 0, 1) * 0.6
            d = np.abs(np.arange(w) - w / 2 + 0.5)[None, :] + yy
            a = np.maximum(a * (d > 18), np.clip(12.5 - d, 0, 1))
            img = np.zeros((h, w, 4), np.float32); img[..., :3] = GOLD[:3]; img[..., 3] = a
            return _rgba_tex(img, 'rule')
        return self.get('rule', make)

    def keycap(self):
        def make():
            s = 96
            c = Canvas(None, s, s, (0.3, 0.25, 0.46), (0.13, 0.1, 0.24))
            c.rframe(3, 3, s - 6, s - 6, 22, 5, GOLD[:3], 0.85)
            c.a[..., 3] = _alpha_mask(s, s, 22, 2, 2, s - 4, s - 4) * 0.92
            return _rgba_tex(c.a, 'keycap')
        return self.get('keycap', make)

    def shade(self):
        """dark on the left, clear on the right"""
        def make():
            img = np.zeros((4, 256, 4), np.float32); img[..., :3] = (0.025, 0.02, 0.07)
            t = np.linspace(0, 1, 256); img[..., 3] = 1 - t * t * (3 - 2 * t)
            return _rgba_tex(img, 'shade')
        return self.get('shade', make)

    def card(self, accent, w=900, h=120):
        def make():
            c = Canvas(None, w, h, (0.17, 0.14, 0.3), (0.1, 0.08, 0.19))
            c.glow(0, h / 2, h * 1.6, accent, 0.35)
            c.rrect(0, 8, 8, h - 16, 4, accent, 1.0)
            c.rframe(1, 1, w - 2, h - 2, 22, 2, GOLD[:3], 0.35)
            c.a[..., 3] = _alpha_mask(w, h, 22) * 0.88
            return _rgba_tex(c.a, 'card')
        return self.get(('card', accent, w, h), make)

    def pill(self, kind, w=420, h=110):
        def make():
            if kind == 'gold':
                c = Canvas(None, w, h, (1.0, 0.88, 0.5), (0.92, 0.62, 0.22))
                c.rrect(14, 8, w - 28, h * 0.42, h * 0.2, (1, 1, 1), 0.28)
                c.rframe(2, 2, w - 4, h - 4, h / 2 - 2, 3, (1, 0.95, 0.75), 0.9)
            elif kind == 'gold_hi':
                c = Canvas(None, w, h, (1.0, 0.95, 0.65), (1.0, 0.72, 0.3))
                c.rrect(14, 8, w - 28, h * 0.42, h * 0.2, (1, 1, 1), 0.4)
                c.rframe(2, 2, w - 4, h - 4, h / 2 - 2, 4, (1, 1, 0.9), 1.0)
            elif kind == 'glass':
                c = Canvas(None, w, h, (0.3, 0.26, 0.48), (0.18, 0.15, 0.32))
                c.rrect(14, 8, w - 28, h * 0.4, h * 0.2, (1, 1, 1), 0.08)
                c.rframe(2, 2, w - 4, h - 4, h / 2 - 2, 3, GOLD[:3], 0.7)
            elif kind == 'glass_hi':
                c = Canvas(None, w, h, (0.42, 0.36, 0.64), (0.26, 0.22, 0.44))
                c.rrect(14, 8, w - 28, h * 0.4, h * 0.2, (1, 1, 1), 0.14)
                c.rframe(2, 2, w - 4, h - 4, h / 2 - 2, 4, GOLD[:3], 1.0)
            elif kind == 'done':
                c = Canvas(None, w, h, (0.22, 0.42, 0.3), (0.14, 0.3, 0.2))
                c.rframe(2, 2, w - 4, h - 4, h / 2 - 2, 3, GREEN, 0.8)
            else:
                c = Canvas(None, w, h, (0.26, 0.24, 0.32), (0.2, 0.18, 0.25))
                c.rframe(2, 2, w - 4, h - 4, h / 2 - 2, 2, (0.6, 0.58, 0.66), 0.6)
            c.a[..., 3] = _alpha_mask(w, h, h / 2)
            return _rgba_tex(c.a, 'pill')
        return self.get(('pill', kind, w, h), make)

    def bar(self):
        def make():
            w, h = 256, 32
            c = Canvas(None, w, h, (1, 1, 1), (0.85, 0.85, 0.85))
            c.rrect(6, 3, w - 12, h * 0.35, 5, (1, 1, 1), 0.6)
            c.a[..., 3] = _alpha_mask(w, h, h / 2)
            return _rgba_tex(c.a, 'bar')
        return self.get('bar', make)

    def icon(self, kind, accent=(0.62, 0.45, 1.0)):
        def make():
            s = 128
            c = Canvas(None, s, s, (0, 0, 0), (0, 0, 0))
            if kind == 'done':
                c.glow(64, 64, 64, GREEN, 0.7); c.circle(64, 64, 44, (0.3, 0.75, 0.42)); c.ring(64, 64, 46, 4, (0.8, 1, 0.85))
                c.check(64, 66, 52, (0.05, 0.2, 0.08))
            elif kind == 'todo':
                c.glow(64, 64, 60, accent, 0.5); c.circle(64, 64, 44, tuple(x * 0.35 for x in accent)); c.ring(64, 64, 46, 4, GOLD[:3])
                c.star(64, 64, 26, (1, 0.95, 0.8))
            else:
                c.glow(64, 64, 64, accent, 0.7); c.circle(64, 64, 40, accent); c.circle(52, 50, 14, (1, 1, 1), 0.55); c.ring(64, 64, 42, 3, GOLD[:3])
            yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
            d = np.hypot(xx - 64, yy - 64)
            c.a[..., 3] = np.clip(1 - d / 64, 0, 1) ** 0.6
            return _rgba_tex(c.a, 'icon')
        return self.get(('icon', kind, accent), make)

    def halo(self, col):
        def make():
            s = 256
            yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
            d = np.hypot(xx - s / 2, yy - s / 2) / (s / 2)
            a = np.zeros((s, s, 4), np.float32); a[..., :3] = col; a[..., 3] = np.clip(1 - d, 0, 1) ** 2
            return _rgba_tex(a, 'halo')
        return self.get(('halo', col), make)

    def gamecard(self, col):
        def make():
            w, h = 300, 470
            c = Canvas(None, w, h, (0.2, 0.16, 0.34), (0.08, 0.06, 0.15))
            c.glow(w / 2, h * 0.38, w * 0.9, col, 0.4)
            c.rframe(2, 2, w - 4, h - 4, 24, 3, GOLD[:3], 0.8)
            c.a[..., 3] = _alpha_mask(w, h, 24) * 0.95
            return _rgba_tex(c.a, 'gamecard')
        return self.get(('gamecard', col), make)

    def star(self, on=True):
        def make():
            s = 64
            c = Canvas(None, s, s, (0, 0, 0), (0, 0, 0))
            c.star(32, 32, 28, GOLD[:3] if on else (0.4, 0.38, 0.5))
            c.a[..., 3] = np.clip(c.a[..., :3].max(axis=2) * 3, 0, 1)
            return _rgba_tex(c.a, 'star')
        return self.get(('star', on), make)


KEYS = {'WASD', 'W', 'A', 'S', 'D', 'E', 'F', 'B', 'T', 'H', 'J', 'R', 'V', 'X', 'Q', 'L', 'M', 'N', 'G', 'Shift', 'Space', 'Ctrl', 'Tab', 'Esc',
        'Enter', 'Up', 'Down', 'Left', 'Right', 'Mouse', 'Click', 'Wheel', '-', '+'}


class KeyHints:
    """key hints drawn as little keys with their action beside them. Text comes in as before: 'E use   F ship' (three spaces between
    hints, a line break between rows); a row that does not name keys is written as a plain sentence"""

    def __init__(self, ui, parent, pos, scale=0.034, right=False, center=False, more=()):
        self.keys = KEYS | set(more); self.ui, self.sc, self.right, self.center = ui, scale, right, center
        self.root = parent.attachNewNode('key-hints'); self.root.setPos(pos[0], 0, pos[1])
        self.body = None; self.text = ''

    def _t(self, s, x, z, col, font, sc):
        t = TextNode('hint'); t.setFont(font); t.setText(s); t.setTextColor(*col); t.setShadow(0.05, 0.05); t.setShadowColor(0.02, 0.02, 0.06, 0.9)
        n = self.words.attachNewNode(t.generate()); n.setScale(sc); n.setPos(x, 0, z)
        return t.getWidth() * sc

    def _cap(self, x, z, w, h):
        r = h * 0.45
        for a, b, u0, u1 in ((x, x + r, 0, 0.45), (x + r, x + w - r, 0.45, 0.55), (x + w - r, x + w, 0.55, 1)):
            if b > a:
                m = CardMaker('cap'); m.setFrame(a, b, z - h / 2, z + h / 2); m.setUvRange((u0, 0), (u1, 1))
                n = self.caps.attachNewNode(m.generate()); n.setTexture(self.ui.skin.keycap())

    def setText(self, text):
        if text == self.text:
            return
        self.text = text
        if self.body is not None:
            self.body.removeNode()
        self.body = self.root.attachNewNode('body'); self.caps = self.body.attachNewNode('caps'); self.words = self.body.attachNewNode('words')
        text = re.sub(r'\[(\w+)\]\s+', r'\1 ', text)        # '[E]  Open' is the key E and what it does
        sc = self.sc; rows = text.split('\n') if text else []; widest = 0
        for i, line in enumerate(rows):
            z = (len(rows) - 1 - i) * sc * 1.75; x = 0.0
            for part in [p.strip() for p in line.split('   ') if p.strip()]:
                key, _, rest = part.partition(' ')
                if rest and all(k in self.keys for k in key.split('/')):
                    w = self.ui._text_w(key, sc * 0.82) + sc * 0.8
                    self._cap(x, z + sc * 0.26, w, sc * 1.35)
                    self._t(key, x + sc * 0.4, z, GOLD, self.ui.font, sc * 0.82)
                    x += w + sc * 0.35
                    x += self._t(rest, x, z, CHALK, self.ui.font, sc) + sc * 0.9
                else:
                    x += self._t(part, x, z, CHALK, self.ui.font, sc) + sc * 0.9
            widest = max(widest, x - sc * 0.9)
        self.caps.setTransparency(TransparencyAttrib.M_alpha); self.caps.flattenStrong(); self.words.flattenStrong()         # one mesh for all keys and one for all words
        self.width = widest
        if rows:
            m = CardMaker('haze'); m.setFrame(-sc * 2.2, widest + sc * 2.2, -sc * 1.3, (len(rows) - 1) * sc * 1.75 + sc * 1.9)
            n = self.body.attachNewNode(m.generate(), -1); n.setTexture(self.ui.skin.haze()); n.setTransparency(TransparencyAttrib.M_alpha)
        if self.right or self.center:
            self.body.setX(-widest if self.right else -widest / 2)

    def show(self):
        self.root.show()

    def hide(self):
        self.root.hide()

    def isHidden(self):
        return self.root.isHidden()

    def destroy(self):
        self.root.removeNode()


class UI:
    def __init__(self, base, font, font_regular):
        self.base, self.font, self.font_r = base, font, font_regular
        self.skin = (woodwork.skin(Skin, _rgba_tex) if assets3d.on() else Skin)()
        self.vig = OnscreenImage(vignette_tex(), parent=base.render2d, pos=(0, 0, 0), scale=(1, 1, 1))
        self.vig.setTransparency(TransparencyAttrib.M_alpha); self.vig.setBin('background', 10)
        # soft dark plates behind the corner text, so it reads over bright skies and snow-white clouds
        import numpy as _np
        h_, w_ = 64, 256
        yy, xx = _np.mgrid[0:h_, 0:w_].astype(_np.float32)
        img = _np.zeros((h_, w_, 4), _np.float32); img[..., :3] = (0.045, 0.026, 0.02)
        img[..., 3] = _np.clip(1 - xx / w_, 0, 1) ** 1.4 * _np.clip(1 - _np.abs(yy - h_ / 2) / (h_ / 2), 0, 1) ** 0.8 * 0.6
        ptex = _rgba_tex(img, 'hud-plate')
        self.plate_l = OnscreenImage(ptex, parent=base.a2dTopLeft, pos=(0.5, 0, -0.12), scale=(0.62, 1, 0.1))
        self.plate_r = OnscreenImage(ptex, parent=base.a2dTopRight, pos=(-0.32, 0, -0.12), scale=(-0.4, 1, 0.1))
        for pl_ in (self.plate_l, self.plate_r):
            pl_.setTransparency(TransparencyAttrib.M_alpha)
        self.where = OnscreenText('', parent=base.a2dTopLeft, pos=(0.07, -0.1), scale=0.055, fg=CHALK, align=TextNode.A_left, font=font, shadow=(0, 0, 0, .6), mayChange=True)
        self.where_sub = OnscreenText('', parent=base.a2dTopLeft, pos=(0.07, -0.16), scale=0.036, fg=(0.93, 0.88, 0.80, 1), align=TextNode.A_left, font=font, shadow=(0, 0, 0, .6), mayChange=True)
        self.points = OnscreenText('', parent=base.a2dTopRight, pos=(-0.07, -0.1), scale=0.05, fg=GOLD, align=TextNode.A_right, font=font, shadow=(0, 0, 0, .6), mayChange=True)
        self.rank = OnscreenText('', parent=base.a2dTopRight, pos=(-0.07, -0.16), scale=0.035, fg=CHALK, align=TextNode.A_right, font=font, shadow=(0, 0, 0, .6), mayChange=True)
        self._tn = TextNode('measure'); self._tn.setFont(font)
        self.hints = KeyHints(self, base.a2dBottomLeft, (0.06, 0.07))
        self.prompt = KeyHints(self, base.a2dBottomCenter, (0, 0.28), 0.048, center=True)      # what E or F would do right now
        self.toast_f = DirectFrame(parent=base.a2dTopCenter, frameColor=(1, 1, 1, 1), frameTexture=self.skin.pill('glass', 600, 110),
                                   frameSize=(-0.5, 0.5, -0.045, 0.045), pos=(0, 0, -0.13), relief=DGG.FLAT)
        self.toast_f.setTransparency(TransparencyAttrib.M_alpha); self.toast_f.setBin('gui-popup', 70)
        self.toast_t = OnscreenText('', parent=self.toast_f, pos=(0, -0.013), scale=0.042, fg=GOLD, font=font, mayChange=True)
        self.toast_f.hide(); self._toast_until = 0
        self.cross = OnscreenText('·', pos=(0, -0.02), scale=0.09, fg=(1, 1, 1, 0.7), font=font, mayChange=False)
        self.panel = None
        self.dim = None
        self.modal = None      # the pause menu, when it is up
        self.speed = OnscreenText('', parent=base.a2dBottomRight, pos=(-0.07, 0.2), scale=0.042, fg=CHALK, align=TextNode.A_right, font=font, shadow=(0, 0, 0, .7), mayChange=True)

    # ---------- hud ----------
    def set_where(self, a, b=''):
        self.where.setText(a); self.where_sub.setText(b)

    def set_points(self, pts, tier):
        self.points.setText(f'{pts:,} points'); self.rank.setText(f'{tier} supporter')

    def toast(self, text, secs=2.8):
        self.toast_t.setText(text)
        w = self._text_w(text, 0.042) + 0.14
        self.toast_f['frameSize'] = (-w / 2, w / 2, -0.045, 0.045)
        if self.toast_f.isHidden():
            self._toast_a = 0.0; self.toast_f.setColorScale(1, 1, 1, 0)
        self.toast_f.show()
        self._toast_until = self.base.clock.getFrameTime() + secs

    def suggest(self, tex, title, line, who='', secs=8.0, cb=None):
        """a small game card that slides in on the left without stopping play; G opens the game"""
        if getattr(self, 'sug', None) is not None:
            self.sug.destroy()
        acc = (1.0, 0.75, 0.4)
        f = DirectFrame(parent=self.base.a2dLeftCenter, frameColor=(1, 1, 1, 1), frameTexture=self.skin.plate(0.82, 0.36, acc),
                        frameSize=(0, 0.82, -0.18, 0.18), pos=(0.04, 0, -0.08), relief=DGG.FLAT)
        f.setTransparency(TransparencyAttrib.M_alpha); f.setBin('gui-popup', 60)
        self._img(f, tex, (0.12, 0, 0), 0.085, 0.13)
        OnscreenText(who or 'A tip for you', parent=f, pos=(0.23, 0.1), scale=0.03, fg=GOLD, font=self.font_r, align=TextNode.A_left)
        OnscreenText(title, parent=f, pos=(0.23, 0.045), scale=0.042 * min(1.0, 0.54 / max(self._text_w(title, 0.042), 0.01)), fg=CHALK, font=self.font, align=TextNode.A_left)          # a long name gets smaller, never a second line
        OnscreenText(line, parent=f, pos=(0.23, -0.02), scale=0.03, fg=(0.93, 0.88, 0.80, 1), font=self.font_r, align=TextNode.A_left, wordwrap=18.5)
        OnscreenText('Press G to look at it', parent=f, pos=(0.23, -0.14), scale=0.03, fg=GOLD, font=self.font, align=TextNode.A_left)
        f.setX(-0.9)
        LerpPosInterval(f, 0.35, (0.04, 0, -0.08), blendType='easeOut').start()
        self.sug, self.sug_cb = f, cb
        self._sug_until = self.base.clock.getFrameTime() + secs

    def drop_tip(self):
        """take the tip card away: something bigger (a panel, the pause menu, the big map) comes over it"""
        if getattr(self, 'sug', None) is not None:
            self.sug.destroy(); self.sug = None; self.sug_cb = None

    def take_suggestion(self):
        if getattr(self, 'sug', None) is None or self.sug_cb is None:
            return False
        cb = self.sug_cb
        self.sug.destroy(); self.sug = None; self.sug_cb = None
        cb()
        return True

    def update(self):
        for pl_, w_ in ((self.plate_l, self.where), (self.plate_r, self.points)):
            vis = not w_.isHidden() and bool(w_.getText())
            if vis == pl_.isHidden():
                pl_.show() if vis else pl_.hide()
        self.toast_f.setZ(-0.07 if self.panel is not None else -0.235)      # above a panel, or under the corner names
        if not self.toast_f.isHidden():                  # messages fade in and out
            left = self._toast_until - self.base.clock.getFrameTime()
            step = min(0.05, self.base.clock.getDt())
            self._toast_a = min(1.0, getattr(self, '_toast_a', 0.0) + step / 0.18) if left > 0 else self._toast_a - step / 0.35
            self.toast_f.setColorScale(1, 1, 1, max(0.0, self._toast_a))
            if self._toast_a <= 0.0 and left <= 0:
                self.toast_f.hide(); self._toast_until = 0
        if getattr(self, 'sug', None) is not None and self.base.clock.getFrameTime() > self._sug_until:
            self.sug.destroy(); self.sug = None; self.sug_cb = None

    def hud_visible(self, on):
        for w in (self.prompt, self.cross, self.hints, self.speed):
            w.show() if on else w.hide()

    # ---------- panels ----------
    @property
    def open(self):
        return self.panel is not None or self.modal is not None

    def _drop_ghost(self):
        gh = getattr(self, '_ghost', None)
        if gh is not None:
            gh[0].pause(); gh[1].removeNode(); self._ghost = None

    def _leave_ghost(self):
        """a closed panel is gone at once for the mouse and the game; only its picture shrinks and fades away"""
        self._drop_ghost()
        root = self.base.aspect2d.attachNewNode('panel-leaving'); root.setTransparency(TransparencyAttrib.M_alpha); root.setBin('gui-popup', 40)
        for w in (self.dim, self.panel):
            if w is not None and not w.isEmpty():
                w.copyTo(root)
        for n in root.findAllMatches('**/+PGItem'):
            n.node().setActive(False)
        inner = root.getChild(root.getNumChildren() - 1)
        iv = Parallel(LerpColorScaleInterval(root, 0.16, (1, 1, 1, 0), startColorScale=(1, 1, 1, 1), blendType='easeIn'),
                      LerpScaleInterval(inner, 0.16, inner.getScale() * 0.96, blendType='easeIn'))
        self._ghost = (iv, root)
        iv.setDoneEvent('panel-left'); self.base.acceptOnce('panel-left', self._drop_ghost); iv.start()

    def close(self):
        if self.panel:
            if self.modal is None:
                self._leave_ghost()
            self.panel.destroy(); self.panel = None
            if self.dim:
                self.dim.destroy(); self.dim = None
            self.base.messenger.send('panel-closed')
            return True
        return False

    def _text_h(self, text, scale, wrap, font=None):
        t = TextNode('measure-h'); t.setFont(font or self.font_r); t.setWordwrap(wrap); t.setText(text)
        return t.getHeight() * scale

    def _text_w(self, text, scale, font=None):
        self._tn.setFont(font or self.font)
        return self._tn.calcWidth(text) * scale

    def _snd(self, kind):
        """soft interface sounds, shared by every button (quiet, and following the effects volume)"""
        cache = self.__dict__.setdefault('_snds', {})
        if kind not in cache:
            try:
                name, vol, rate = {'hover': ('tag', 0.12, 1.6), 'click': ('pop', 0.3, 1.0)}[kind]
                snd = self.base.loader.loadSfx(f'assets/sfx/{name}.wav')
                snd.setVolume(vol); snd.setPlayRate(rate)
                cache[kind] = snd
            except Exception:
                cache[kind] = None
        return cache[kind]

    def _btn(self, parent, text, cmd, pos, primary=True, scale=0.042, width=None, disabled=False, done=False):
        w = width or max(0.24, self._text_w(text, scale) + 0.12)
        h = scale * 2.0
        if disabled:
            kinds = ('done',) * 4 if done else ('off',) * 4
            fg = (0.75, 1.0, 0.8, 1) if done else (0.72, 0.7, 0.78, 1)
        elif primary:
            kinds = ('gold', 'gold_hi', 'gold_hi', 'off'); fg = INK
        else:
            kinds = ('glass', 'glass_hi', 'glass_hi', 'off'); fg = CHALK
        texs = [self.skin.pill(k) for k in kinds]
        b = DirectButton(parent=parent, text=text, text_font=self.font, text_scale=scale, text_fg=fg, text_pos=(0, -scale * 0.35),
                         command=None if disabled else cmd, pos=pos, relief=DGG.FLAT, frameColor=(1, 1, 1, 1),
                         frameTexture=texs, frameSize=(-w / 2, w / 2, -h / 2, h / 2), pressEffect=1, rolloverSound=self._snd('hover'), clickSound=self._snd('click'))
        b.setTransparency(TransparencyAttrib.M_alpha)
        b._w = w
        return b

    def _bar(self, parent, x, y, w, frac, col):
        t = self.skin.bar()
        bg = DirectFrame(parent=parent, frameColor=(1, 1, 1, 0.12), frameTexture=t, frameSize=(x, x + w, y - 0.011, y + 0.011), relief=DGG.FLAT)
        bg.setTransparency(TransparencyAttrib.M_alpha)
        f = max(0.03, min(1.0, frac))
        fg = DirectFrame(parent=parent, frameColor=(col[0], col[1], col[2], 1), frameTexture=t, frameSize=(x, x + w * f, y - 0.011, y + 0.011), relief=DGG.FLAT)
        fg.setTransparency(TransparencyAttrib.M_alpha)

    def _img(self, parent, tex, pos, sx, sz):
        i = OnscreenImage(image=tex, parent=parent, pos=pos, scale=(sx, 1, sz)); i.setTransparency(TransparencyAttrib.M_alpha)
        return i

    def show(self, title, sub='', body='', image=None, buttons=(), grid=None, rows=None, page=0, wide=False,
             accent=None, chips=None, rating=None, kind='default', animate=True, footer=None):
        """grid: list of (texture, caption, callback[, genre colour, price]); rows: list of (text, small, button_text, cb, enabled)"""
        self.close(); self._drop_ghost()              # the next page takes its place directly
        self.drop_tip()
        acc = tuple(accent) if accent else ACCENTS.get(kind, ACCENTS['default'])
        ar = self.base.getAspectRatio()
        W = min(1.42 if (wide or grid or rows) else 1.22, ar - 0.06)
        hero = image is not None
        x0 = -W + (0.98 if hero else 0.11)
        parts = [('', body)] if isinstance(body, str) else list(body)       # body: a string, or (heading, text) pairs
        parts = [p for p in parts if p[1]]
        bsc = 0.04 if isinstance(body, str) else 0.036
        bwrap = ((W - 0.11) - x0) / bsc
        body_h = sum(self._text_h(x, bsc, bwrap) + (0.055 if h else 0) + 0.025 for h, x in parts)
        # the panel is as tall as what it holds, up to the full height
        TOP = 0.33                                      # where the content starts, under the title and its gold line
        per = 5
        nrow = 1 if (buttons or len(grid or ()) <= per) else 2
        pages = (len(grid) - 1) // (per * nrow) + 1 if grid else ((len(rows) - 1) // per + 1 if rows else 1)
        gap = 0.2
        need = TOP + body_h + (0.1 if chips else 0) + (0.17 if buttons else 0.0) + (0.12 if pages > 1 else 0.0) + 0.09
        if rows:
            need += min(per, len(rows)) * gap
        if grid:
            need += 0.6 if nrow == 1 else 1.26
        if footer is not None:
            need += 0.36
        if hero:
            need = max(need, 1.36)
        H = min(0.86, max(0.4, math.ceil(need * 5) / 10))
        if grid and nrow == 2:
            H = 0.86
        self.dim = DirectFrame(parent=self.base.aspect2d, frameColor=(0.03, 0.018, 0.012, 0.6), frameSize=(-4, 4, -2, 2), relief=DGG.FLAT, sortOrder=50)
        self.dim.setTransparency(TransparencyAttrib.M_alpha)
        f = DirectFrame(parent=self.base.aspect2d, frameColor=(1, 1, 1, 1), frameTexture=self.skin.panel(W, H),
                        frameSize=(-W, W, -H, H), relief=DGG.FLAT, pos=(0, 0, 0.0), sortOrder=51)
        f.setTransparency(TransparencyAttrib.M_alpha)
        self.panel = f
        # the page's colour: a soft glow from the top left corner, cut off at the panel's edge
        gx, gz, gr = -W * 0.76, H * 0.8, W * 0.9
        gx0, gz1 = -W + 0.02, H - 0.02
        m = CardMaker('glow'); m.setFrame(gx0, gx + gr, max(-H + 0.02, gz - gr), gz1)
        m.setUvRange(((gx0 - gx + gr) / (2 * gr), (max(-H + 0.02, gz - gr) - gz + gr) / (2 * gr)), (1, (gz1 - gz + gr) / (2 * gr)))
        n = f.attachNewNode(m.generate()); n.setTexture(self.skin.halo((1.0, 1.0, 1.0))); n.setTransparency(TransparencyAttrib.M_alpha); n.setColor(acc[0], acc[1], acc[2], 0.13 if self.skin.paper else 0.32)
        if animate:
            f.setScale(0.93); f.setColorScale(1, 1, 1, 0)
            Parallel(LerpScaleInterval(f, 0.16, 1.0, blendType='easeOut'), LerpColorScaleInterval(f, 0.16, (1, 1, 1, 1))).start()
        top = H - 0.135
        rx0, rx1 = (x0, W - 0.1) if hero else (-W + 0.1, W - 0.1)
        self._img(f, self.skin.rule(), ((rx0 + rx1) / 2, 0, H - 0.265), (rx1 - rx0) / 2, 0.022)
        if hero:
            cx = -W + 0.5
            self._img(f, self.skin.halo(acc), (cx, 0, 0.0), 0.62, min(0.72, H))
            fr = DirectFrame(parent=f, frameColor=(1, 1, 1, 1), frameTexture=self.skin.gamecard(acc), frameSize=(-0.33, 0.33, -0.52, 0.52), pos=(cx, 0, -0.02), relief=DGG.FLAT)
            fr.setTransparency(TransparencyAttrib.M_alpha)
            self._img(f, image, (cx, 0, 0.02), 0.29, 0.39)
            if rating is not None:
                for k in range(5):
                    self._img(f, self.skin.star(k < round(rating)), (cx - 0.16 + k * 0.08, 0, -0.45), 0.032, 0.032)
        al = TextNode.A_left if hero else TextNode.A_center
        if self.skin.paper:                            # the title is written on a strip of paper
            tw = min(self._text_w(title, 0.078) + 0.2, W * 2 - 0.5); mid = x0 + tw / 2 - 0.06 if hero else 0.0
            self._img(f, self.skin.label(), (mid, 0, top + 0.022), tw / 2, 0.058)
            OnscreenText(title, parent=f, pos=(mid, top), scale=0.07 if tw > W * 2 - 0.51 else 0.078, fg=INK, font=self.font, align=TextNode.A_center)
        else:
            OnscreenText(title, parent=f, pos=(x0 if hero else 0, top), scale=0.078, fg=CHALK, font=self.font, align=al,
                         shadow=(acc[0] * 0.4, acc[1] * 0.4, acc[2] * 0.4, 0.9), shadowOffset=(0.04, 0.04))
        if sub:
            OnscreenText(sub, parent=f, pos=(x0 if hero else 0, top - 0.072), scale=0.036, fg=GOLD, font=self.font_r, align=al,
                         wordwrap=((W - 0.1 - x0) if hero else (2 * W - 0.4)) / 0.036)
        y = H - TOP - 0.02
        if chips:
            cxp = x0
            for text, col in chips:
                w = self._text_w(text, 0.034) + 0.08
                ch = DirectFrame(parent=f, frameColor=(col[0], col[1], col[2], 1), frameTexture=self.skin.bar(), frameSize=(cxp, cxp + w, y - 0.028, y + 0.03), relief=DGG.FLAT)
                ch.setTransparency(TransparencyAttrib.M_alpha)
                OnscreenText(text, parent=f, pos=(cxp + w / 2, y - 0.01), scale=0.034, fg=INK, font=self.font)
                cxp += w + 0.025
            y -= 0.1
        for head, text in parts:
            if head:
                OnscreenText(head, parent=f, pos=(x0, y - 0.012), scale=0.038, fg=GOLD, font=self.font, align=TextNode.A_left)
                y -= 0.055
            OnscreenText(text, parent=f, pos=(x0, y - 0.012), scale=bsc, fg=(0.95, 0.91, 0.84, 1), font=self.font_r, align=TextNode.A_left, wordwrap=bwrap)
            y -= self._text_h(text, bsc, bwrap) + 0.025
        if grid:
            start = page * per * nrow
            items = grid[start:start + per * nrow]
            span = 2 * W - 0.3
            shift = (per - len(items)) * span / per / 2 if pages == 1 and nrow == 1 else 0       # a short row sits in the middle
            for i, it in enumerate(items):
                tex, cap, cb = it[0], it[1], it[2]
                col = tuple(it[3]) if len(it) > 3 else acc
                price = it[4] if len(it) > 4 else None
                cx = -W + 0.15 + shift + span / per * (i % per + 0.5)
                cy = y + 0.02 - 0.25 - (i // per) * 0.63
                self._img(f, self.skin.halo(col), (cx, 0, cy + 0.02), 0.3, 0.38)
                fr = DirectFrame(parent=f, frameColor=(1, 1, 1, 1), frameTexture=self.skin.gamecard(col), frameSize=(-0.15, 0.15, -0.31, 0.25), pos=(cx, 0, cy), relief=DGG.FLAT)
                fr.setTransparency(TransparencyAttrib.M_alpha)
                b = DirectButton(parent=f, image=tex, scale=(0.125, 1, 0.168), pos=(cx, 0, cy + 0.05), relief=None, command=cb, pressEffect=1)
                b.setTransparency(TransparencyAttrib.M_alpha)
                OnscreenText(cap, parent=f, pos=(cx, cy - 0.17), scale=0.03, fg=INK if self.skin.paper else CHALK, font=self.font, wordwrap=9)
                if price is not None:
                    OnscreenText(price, parent=f, pos=(cx, cy - 0.262 if self.skin.paper else cy - 0.275), scale=0.03, fg=(0.45, 0.24, 0.05, 1) if self.skin.paper else GOLD, font=self.font)
            self._pager(f, H, pages, page, lambda p: self.show(title, sub, body, image, buttons, grid, rows, p, wide, accent, chips, rating, kind, False, footer))
        if rows:
            chunk = rows[page * per:(page + 1) * per]
            cw = 2 * W - 0.22
            y0 = y + 0.02 - 0.085
            for i, (text, small, btext, cb, enabled) in enumerate(chunk):
                ry = y0 - i * gap
                done = (not enabled) and btext in ('Claimed', 'You are here', 'In your cabin', 'On your wishlist', 'Done')
                card = DirectFrame(parent=f, frameColor=(1, 1, 1, 1), frameTexture=self.skin.card(acc), frameSize=(-cw / 2, cw / 2, -0.085, 0.085), pos=(0, 0, ry), relief=DGG.FLAT)
                card.setTransparency(TransparencyAttrib.M_alpha)
                self._img(f, self.skin.icon('done' if done else ('todo' if btext == 'Claim' else 'orb'), acc), (-cw / 2 + 0.1, 0, ry), 0.062, 0.062)
                tx = -cw / 2 + 0.2
                OnscreenText(text, parent=f, pos=(tx, ry + 0.012), scale=0.042, fg=CHALK, font=self.font, align=TextNode.A_left)
                m = re.match(r'\s*(\d[\d,]*)\s*/\s*(\d[\d,]*)', small or '')
                if m:
                    a, b2 = int(m.group(1).replace(',', '')), int(m.group(2).replace(',', ''))
                    rest = small[m.end():].strip(' ·')
                    self._bar(f, tx, ry - 0.045, 0.42, a / max(1, b2), GREEN if a >= b2 else acc)
                    OnscreenText(f'{min(a, b2)} / {b2}' + (f'     {rest}' if rest else ''), parent=f, pos=(tx + 0.45, ry - 0.055), scale=0.032, fg=GOLD, font=self.font, align=TextNode.A_left)
                else:
                    OnscreenText(small, parent=f, pos=(tx, ry - 0.055), scale=0.033, fg=SOFT, font=self.font_r, align=TextNode.A_left)
                if btext:
                    self._btn(f, btext, cb, (cw / 2 - 0.22, 0, ry), enabled, 0.034, width=0.36, disabled=not enabled, done=done)
            self._pager(f, H, pages, page, lambda p: self.show(title, sub, body, image, buttons, grid, rows, p, wide, accent, chips, rating, kind, False, footer))
        if buttons:
            made = [self._btn(f, bt[0], bt[1], (0, 0, -H + (0.25 if pages > 1 else 0.15)), bt[2] if len(bt) > 2 else True, 0.044) for bt in buttons]
            total = sum(b._w for b in made) + 0.05 * (len(made) - 1)
            bx = x0 if hero else -total / 2
            for b in made:
                b.setX(bx + b._w / 2); bx += b._w + 0.05
        if footer is not None:
            fw = W - 0.14
            self._img(f, footer, (0, 0, -H + 0.09 + fw * 190 / 1500), fw, fw * 190 / 1500)
        self._btn(f, 'X', self.close, (W - 0.13, 0, H - 0.13), False, 0.036, width=0.11)
        OnscreenText('Esc', parent=f, pos=(W - 0.13, H - 0.22), scale=0.03, fg=SOFT, font=self.font_r)
        return f

    def _pager(self, f, H, pages, page, go):
        if pages <= 1:
            return
        if page > 0:
            self._btn(f, '<  Back', lambda: go(page - 1), (-0.32, 0, -H + 0.1), False, 0.034)
        if page < pages - 1:
            self._btn(f, 'More  >', lambda: go(page + 1), (0.32, 0, -H + 0.1), False, 0.034)
        for k in range(pages):
            dot = DirectFrame(parent=f, frameColor=GOLD if k == page else (1, 1, 1, 0.3), frameTexture=self.skin.bar(),
                              frameSize=(-0.012, 0.012, -0.012, 0.012), pos=(-0.04 * (pages - 1) / 2 + k * 0.04, 0, -H + 0.1), relief=DGG.FLAT)
            dot.setTransparency(TransparencyAttrib.M_alpha)
