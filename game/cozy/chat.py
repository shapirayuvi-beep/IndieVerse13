"""Somebody speaks to you while the world goes on: a small wooden card at the foot of the picture with what they say, up to four answers on the
keys 1 to 4, and the cover of a game when one is on the table. Nothing stops: you can ride, sit or walk while you answer."""
from direct.gui.DirectGui import DGG, DirectFrame
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import TextNode, TransparencyAttrib

GOLD, CHALK, SOFT = (1.0, 0.82, 0.42, 1), (0.98, 0.95, 0.9, 1), (0.93, 0.88, 0.80, 1)
W, PACE = 1.9, 55.0            # width of the card; letters a second


class Chat:
    def __init__(self, g):
        self.g, self.f, self.options, self.home, self.left = g, None, [], None, None
        for i in range(4):
            g.accept(str(i + 1), self.pick, [i])

    @property
    def open(self): return self.f is not None

    def say(self, who, text, options=(), gid=None, sub='', secs=None):
        """options: (words, what happens). Without any the card goes away by itself after secs"""
        self.close(); g = self.g; ui = g.ui; self.options = list(options); self.home = g.inside; self.left = secs if secs else (None if options else 2.0 + len(text) * 0.06); ui.drop_tip(); self.text, self.n = text, 0.0
        x0 = -W / 2 + (0.36 if gid else 0.08); wrap = (W / 2 - 0.07 - x0) / 0.04; lines = max(1, round(ui._text_h(text, 0.04, wrap) / 0.045)); rows = (len(self.options) + 1) // 2; H = max(0.42 if gid else 0.0, 0.13 + 0.05 * lines + (0.05 if sub else 0) + 0.075 * rows + 0.03)
        f = self.f = DirectFrame(parent=g.a2dBottomCenter, frameColor=(1, 1, 1, 1), frameTexture=ui.skin.plate(W, H, GOLD[:3]), frameSize=(-W / 2, W / 2, 0, H), pos=(0, 0, 0.17), relief=DGG.FLAT); f.setTransparency(TransparencyAttrib.M_alpha); f.setBin('gui-popup', 55)
        if gid:
            ui._img(f, g.world.cover_tex(gid), (-W / 2 + 0.185, 0, H / 2), min(0.125, H * 0.32), min(0.18, H * 0.44))
        z = H - 0.075; OnscreenText(who, parent=f, pos=(x0, z), scale=0.043, fg=GOLD, font=g.font, align=TextNode.A_left)
        if sub:
            from .data import GAME
            t = GAME[gid]['title'] if gid else ''; z -= 0.05; OnscreenText(f'{t}  ·  {sub}' if t else sub, parent=f, pos=(x0, z), scale=0.032, fg=SOFT, font=ui.font_r, align=TextNode.A_left)
        self.words = OnscreenText('', parent=f, pos=(x0, z - 0.058), scale=0.04, fg=CHALK, font=ui.font_r, align=TextNode.A_left, wordwrap=wrap, mayChange=True); wide = (W / 2 - 0.05 - x0) / 2
        from .ui import KeyHints
        for i, (label, _) in enumerate(self.options):
            k = KeyHints(ui, f, (x0 + wide * (i % 2), 0.045 + 0.075 * (rows - 1 - i // 2)), 0.036, more='1234'); k.setText(f'{i + 1} {label}')
        ui.prompt.hide(); self.update(0.0)

    def pick(self, i):
        g = self.g
        if self.f is None or g.ui.open or i >= len(self.options) or self.f.isHidden():
            return False
        fn = self.options[i][1]; self.close(); g.sfx('tag', 0.25); fn(); return True

    def close(self):
        if self.f is not None:
            self.f.destroy(); self.f = None; self.options = []
            if not self.g.ui.open:
                self.g.ui.prompt.show()

    def update(self, dt):
        if self.f is None:
            return
        g = self.g
        if g.inside is not self.home or g.mode != 'home':              # you went somewhere else: the talk is over
            self.close(); return
        if g.ui.open:
            self.f.hide(); return
        if self.f.isHidden():
            self.f.show(); g.ui.prompt.hide()
        if self.n < len(self.text):
            self.n += dt * PACE; self.words.setText(self.text[:int(self.n) + 1])
        elif self.left is not None:
            self.left -= dt
            if self.left <= 0:
                self.close()
