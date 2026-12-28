"""The pause menu (Esc) and the Settings page, in the same style as the painted title screen: a gold arrow-shaped
bar on the chosen line, thin gold divider lines, a small IndieVerse logo and key hints at the bottom right.

Settings (saved with the game): graphics quality (Low / Medium / High), full screen, mouse sensitivity, invert
mouse, music volume, effects volume and an FPS counter. apply_all() puts them into effect at start-up."""
import math
from direct.gui.DirectGui import DirectFrame, DirectButton, OnscreenText, OnscreenImage, DGG
from direct.showbase.DirectObject import DirectObject
from direct.interval.IntervalGlobal import LerpColorScaleInterval, LerpPosInterval, Parallel, Sequence, Func
from panda3d.core import TextNode, TransparencyAttrib, SamplerState, WindowProperties
from . import bigscreens
from .ui import GOLD, CHALK, SOFT, INK, KeyHints

QUALITY = ['low', 'medium', 'high', 'ultra']
QUALITY_NAME = {'low': 'Low  (fastest)', 'medium': 'Medium', 'high': 'High', 'ultra': 'Ultra  (sharpest)'}
DEFAULTS = dict(quality='high', fullscreen=False, mouse_sens=1.0, invert_y=False, sfx_vol=0.8, show_fps=False, auto_land=True, reduced_motion=False)


def setting(g, k):
    v = g.save.get(k)
    if v is None:
        v = DEFAULTS[k]
        if k == 'quality' and g.save.get('fancy') is False:
            v = 'low'
    return v


def _tex(g, name):
    t = g.loader.loadTexture(f'assets/title/{name}.png')
    t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setMagfilter(SamplerState.FT_linear)
    return t


# ------------------------------------------------------------------ putting settings into effect
def apply_quality(g, q, say=False):
    q = q if q in QUALITY else 'high'
    post = getattr(g, 'post', None)
    if post is not None and getattr(post, 'ok', False):
        post.set_enabled(q != 'low')
        post.set_ao(q in ('high', 'ultra'))
        post.set_rays(q in ('high', 'ultra'))
        post.set_scale({'low': 0.7, 'medium': 0.85}.get(q, 1))
    lod = {'low': 7.0, 'medium': 2.0}.get(q, 1.0); g.cam.node().setLodScale(lod)        # lighter meshes start nearer; Panda takes it times the distance squared, so 4 would mean half as far
    from . import look
    if look.ACTIVE:
        for n in g.render.findAllMatches('**/grass/+LODNode'):                         # the grass keeps its own reach, or the meadow would end at your feet
            far = float(n.getTag('far') or n.node().getIn(0)); n.setTag('far', str(far)); n.node().setSwitch(0, far * math.sqrt(lod / {'low': 1.5, 'medium': 1.25}.get(q, 1.0)), 0.0)
    for n in g.render.findAllMatches('**/grass/fine'):        # Low leaves the thickest layer of grass out
        n.hide() if q == 'low' else n.show()
    sh = getattr(g, 'shadows', None)
    if sh is not None:
        sh.allowed = q != 'low'
        if not sh.allowed:
            sh.set_active(False)
    g.save['quality'] = q
    g.save.d['fancy'] = q != 'low'
    home = getattr(g, 'home', None)
    if g.__dict__.get('mode') == 'home' and hasattr(home, 'beams') and home.light != {'low': 2, 'medium': 1}.get(q, 0):
        home.enter()                                          # the cabin's furniture is melted for one level of detail
    if say:
        g.ui.toast({'low': 'Graphics: Low. Fastest, softer picture, simple light.', 'medium': 'Graphics: Medium. Glow and shadows, a slightly softer picture.',
                    'high': 'Graphics: High. Every effect on.',
                    'ultra': 'Graphics: Ultra. Sharper shadows start the next time you open the game.'}[q], 3.5)


def apply_fullscreen(g, on):
    if g.autotest:
        g.save['fullscreen'] = bool(on); return
    wp = WindowProperties()
    if on:
        di = g.pipe.getDisplayInformation() if hasattr(g.pipe, 'getDisplayInformation') else None
        w, h = g.pipe.getDisplayWidth(), g.pipe.getDisplayHeight()
        if w <= 0 or h <= 0:
            w, h = 1920, 1080
        wp.setFullscreen(True); wp.setSize(w, h)
    else:
        wp.setFullscreen(False); wp.setSize(1600, 900); wp.setOrigin(-2, -2)
    g.win.requestProperties(wp)
    g.save['fullscreen'] = bool(on)


def apply_sfx_volume(g, v):
    v = max(0.0, min(1.0, v))
    for m in getattr(g, 'sfxManagerList', []) or []:
        m.setVolume(v)
    g.save['sfx_vol'] = v


def apply_fps(g, on):
    g.setFrameRateMeter(bool(on))
    g.save['show_fps'] = bool(on)


def apply_all(g):
    apply_quality(g, setting(g, 'quality'))
    apply_sfx_volume(g, setting(g, 'sfx_vol'))
    apply_fps(g, setting(g, 'show_fps'))
    if setting(g, 'fullscreen'):
        apply_fullscreen(g, True)


# ------------------------------------------------------------------ a list in the title style
class GoldList:
    """menu lines with a gold arrow bar on the chosen one; a line is (label, action) or (label, value_fn, change_fn)"""

    def __init__(self, g, parent, x0, y0, dy, width, scale=0.046):
        self.g = g
        self.root = DirectFrame(parent=parent, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1))
        self.x0, self.y0, self.dy, self.w, self.sc = x0, y0, dy, width, scale
        bh = 0.086
        bm = (640, 84)
        self.bw = width + 0.02
        self.slats = g.ui.skin.paper                       # the new look: every line is a wooden slat, the chosen one a brass plate
        self.bar = OnscreenImage(g.ui.skin.pill('gold', 1200, 96) if self.slats else _tex(g, 'menu_bar'), parent=self.root, scale=(self.bw / 2, 1, bh / 2))
        self.bar.setTransparency(TransparencyAttrib.M_alpha)
        self.diamond = OnscreenImage(_tex(g, 'menu_diamond'), parent=self.root, scale=0.025)
        self.diamond.setTransparency(TransparencyAttrib.M_alpha)
        if self.slats:
            self.diamond.hide(); self.bar.setBin('unsorted', 5)
        self.rows, self.lines, self.sel, self.bar_z = [], [], 0, y0
        self.on_pick = None

    def set(self, lines, sel=0):
        for r in self.rows:
            r['row'].destroy()
        self.rows, self.lines = [], lines
        g = self.g
        for i, line in enumerate(lines):
            y = self.y0 - i * self.dy
            row = DirectFrame(parent=self.root, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), pos=(0, 0, y))
            ln = DirectFrame(parent=row, frameColor=(0.86, 0.78, 0.6, 0.3), frameSize=(self.x0, self.x0 + self.w * 0.86, -0.0016, 0.0016),
                             pos=(0, 0, -self.dy / 2 + 0.004), relief=DGG.FLAT)
            ln.setTransparency(TransparencyAttrib.M_alpha)
            if self.slats:
                ln.destroy(); ln = OnscreenImage(g.ui.skin.pill('glass', 1200, 96), parent=row, pos=(self.x0 - 0.035 + self.bw / 2, 0, 0), scale=(self.bw / 2, 1, 0.043)); ln.setTransparency(TransparencyAttrib.M_alpha)
            txt = OnscreenText(line[0], parent=row, pos=(self.x0 + 0.035, -0.016), scale=self.sc, fg=CHALK, font=g.font,
                               align=TextNode.A_left, shadow=(0.02, 0.03, 0.08, 0.75), shadowOffset=(0.004, 0.004), mayChange=True)
            val, ways = None, []
            if len(line) == 3:
                val = OnscreenText('', parent=row, pos=(self.x0 + self.w - 0.15, -0.016), scale=self.sc * 0.86, fg=GOLD, font=g.font,
                                   align=TextNode.A_right, shadow=(0.02, 0.03, 0.08, 0.75), mayChange=True)
                for sx, d, ch in ((self.x0 + self.w - 0.51, -1, '<'), (self.x0 + self.w - 0.11, 1, '>')):
                    b = DirectButton(parent=row, text=ch, text_font=g.font, text_scale=self.sc * 0.9, text_fg=GOLD, frameColor=(0, 0, 0, 0),
                                     frameSize=(-0.03, 0.03, -0.035, 0.035), pos=(sx, 0, 0), relief=DGG.FLAT, text_pos=(0, -0.014),
                                     command=lambda k=i, dd=d: self.change(k, dd), rolloverSound=None, clickSound=None)
                    b.bind(DGG.ENTER, lambda e, k=i: self.select(k)); ways.append(b)
            hit = DirectButton(parent=row, frameColor=(0, 0, 0, 0), frameSize=(self.x0 - 0.04, self.x0 + self.w - 0.55 if len(line) == 3 else self.x0 + self.w,
                                                                               -self.dy / 2, self.dy / 2),
                               relief=DGG.FLAT, command=lambda k=i: self.pick(k), rolloverSound=None, clickSound=None, pressEffect=0)
            hit.bind(DGG.ENTER, lambda e, k=i: self.select(k))
            self.rows.append(dict(row=row, txt=txt, val=val, line=ln, ways=ways))
        self.sel = max(0, min(sel, len(lines) - 1))
        self.bar_z = self.y0 - self.sel * self.dy
        self.refresh()

    def refresh(self):
        for k, r in enumerate(self.rows):
            on = k == self.sel
            r['txt'].setFg(INK if on else (CHALK[0], CHALK[1], CHALK[2], 0.88))
            r['txt'].setShadow((0, 0, 0, 0) if on else (0.02, 0.03, 0.08, 0.75))
            r['line'].setColorScale(1, 1, 1, 0 if on else 1)
            if r['val'] is not None:
                r['val'].setText(str(self.lines[k][1]()))
                r['val'].setFg(INK if on else GOLD)
                for b in r['ways']:
                    b['text_fg'] = INK if on else GOLD
        self.bar.setPos(self.x0 - 0.035 + self.bw / 2, 0, self.bar_z)
        self.diamond.setPos(self.x0 - 0.09, 0, self.bar_z)

    def select(self, i, sound=True):
        i %= len(self.lines)
        if sound and i != self.sel:
            self.g.sfx('tag', 0.22, 1.4)
        self.sel = i
        self.refresh()

    def move(self, d):
        self.select(self.sel + d)

    def change(self, i, d):
        self.select(i, sound=False)
        line = self.lines[i]
        if len(line) == 3:
            line[2](d)
            self.g.sfx('tag', 0.3, 1.1 if d > 0 else 0.9)
            self.refresh()

    def pick(self, i=None):
        i = self.sel if i is None else i
        line = self.lines[i]
        if len(line) == 3:
            self.change(i, 1)
        else:
            self.select(i, sound=False)
            self.g.sfx('pop', 0.3)
            line[1]()

    def update(self, dt):
        ty = self.y0 - self.sel * self.dy
        self.bar_z += (ty - self.bar_z) * min(1.0, dt * 14)
        self.bar.setZ(self.bar_z); self.diamond.setZ(self.bar_z)

    def destroy(self):
        self.root.destroy()


# ------------------------------------------------------------------ the pause menu
class PauseMenu(DirectObject):
    def __init__(self, g, from_title=False):
        super().__init__()
        self.g, self.ui, self.from_title = g, g.ui, from_title
        self.t = 0.0
        self.holder = DirectFrame(parent=g.a2dLeftCenter, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1), sortOrder=41)
        self.dim = DirectFrame(parent=self.holder, frameColor=(0.015, 0.02, 0.05, 0.62 if not from_title else 0.5), frameSize=(-1, 5, -2, 2),
                               relief=DGG.FLAT, state=DGG.NORMAL)
        self.dim.setTransparency(TransparencyAttrib.M_alpha)
        self.left = DirectFrame(parent=self.holder, frameColor=(0, 0, 0, 0), frameSize=(0, 0.1, 0, 0.1))
        # the game's corner displays step aside while the menu is up
        self.hidden = []
        ui = self.ui
        for w in (ui.where, ui.where_sub, ui.points, ui.rank, getattr(g, 'music_hud', None), getattr(ui, 'toast_f', None),
                  getattr(getattr(g, 'minimap', None), 'frame', None), getattr(getattr(g, 'title', None), 'menu', None),
                  getattr(getattr(g, 'title', None), 'logo', None), getattr(getattr(g, 'title', None), 'hint_root', None)):
            if w is not None and not w.isHidden():
                w.hide(); self.hidden.append(w)
        # a soft darker band behind the list that fades into the view
        band = DirectFrame(parent=self.left, frameColor=(1, 1, 1, 0.92), frameTexture=self.ui.skin.shade(), frameSize=(-0.1, 2.1, -1.2, 1.2), relief=DGG.FLAT)
        band.setTransparency(TransparencyAttrib.M_alpha)
        if self.ui.skin.paper:                             # a board with a brass rim under the list
            back = DirectFrame(parent=self.left, frameColor=(1, 1, 1, 1), frameTexture=self.ui.skin.panel(1.36, 1.78), frameSize=(0.03, 1.39, -0.82, 0.96), relief=DGG.FLAT); back.setTransparency(TransparencyAttrib.M_alpha)
        from .titlescreen import _ring_tex
        sc = 0.09
        wc = self.ui._text_w('Indie', sc); wr = self.ui._text_w('Verse', sc); tw = wc + wr
        logo = self.left.attachNewNode('logo'); logo.setPos(0.2, 0, 0.74)
        rs = (tw * 0.62, tw * 0.62 * 520 / 1600)
        for front in (False, True):
            if front:
                OnscreenText('Indie', parent=logo, pos=(0, 0), scale=sc, fg=CHALK, font=g.font, align=TextNode.A_left, shadow=(0, 0, 0, 0.8))
                OnscreenText('Verse', parent=logo, pos=(wc, 0), scale=sc, fg=GOLD, font=g.font, align=TextNode.A_left, shadow=(0, 0, 0, 0.8))
            im = OnscreenImage(_ring_tex(front), parent=logo, pos=(tw / 2, 0, 0.025), scale=(rs[0], 1, rs[1]))
            im.setTransparency(TransparencyAttrib.M_alpha)
        self.head = OnscreenText('', parent=self.left, pos=(0.2, 0.56), scale=0.06, fg=CHALK, font=g.font, align=TextNode.A_left,
                                 shadow=(0, 0, 0, 0.8), mayChange=True)
        self.sub = OnscreenText('', parent=self.left, pos=(0.2, 0.485), scale=0.034, fg=(SOFT[0], SOFT[1], SOFT[2], 1), font=g.font,
                                align=TextNode.A_left, shadow=(0, 0, 0, 0.8), mayChange=True, wordwrap=34)
        self.list = GoldList(g, self.left, 0.19, 0.3, 0.1, 1.06)
        # key hints
        self.hints = KeyHints(self.ui, g.a2dBottomRight, (-0.08, 0.08), 0.036, right=True)
        self.page = None
        self.main()
        for k, fn in (('arrow_up', lambda: self._key(lambda: self.list.move(-1))), ('arrow_down', lambda: self._key(lambda: self.list.move(1))),
                      ('w', lambda: self._key(lambda: self.list.move(-1))), ('s', lambda: self._key(lambda: self.list.move(1))),
                      ('arrow_left', lambda: self._key(lambda: self.list.change(self.list.sel, -1))),
                      ('arrow_right', lambda: self._key(lambda: self.list.change(self.list.sel, 1))),
                      ('a', lambda: self._key(lambda: self.list.change(self.list.sel, -1))),
                      ('d', lambda: self._key(lambda: self.list.change(self.list.sel, 1))),
                      ('enter', lambda: self._key(self.list.pick))):
            self.accept(k, fn)
        for n in (self.dim, self.left):
            n.setColorScale(1, 1, 1, 0)
        self.left.setX(-0.08)
        self.ival = Parallel(LerpColorScaleInterval(self.dim, 0.25, (1, 1, 1, 1)), LerpColorScaleInterval(self.left, 0.3, (1, 1, 1, 1)),
                             LerpPosInterval(self.left, 0.35, (0, 0, 0), blendType='easeOut'))
        self.ival.start()
        g.taskMgr.add(self._tick, 'pause-menu')

    def _key(self, fn):
        if self.ui.panel is not None:      # a page (help, music, films) is open on top
            return
        fn()

    def _tick(self, task):
        dt = min(task.time - getattr(self, '_last', task.time), 0.05) if hasattr(self, '_last') else 0.016
        self._last = task.time
        self.list.update(dt)
        return task.cont

    # ---------------------------------------------------------------- pages
    def main(self):
        g = self.g
        self.page = 'main'
        where = g.planet.d['name'] + '  ·  ' + g.planet.d['title'] if getattr(g, 'planet', None) else 'Deep space'
        if g.mode == 'home' and getattr(g, 'inside', None) is not None:
            c = getattr(g.inside, 'city', None); where = c.name if c is not None else getattr(g.inside, 'name', 'Inside')
        self.head.setText('Paused')
        self.sub.setText(f"{where}\n{g.save['points']:,} points  ·  {g.tier()} supporter")
        lines = [('Resume', self.close),
                 ('Settings', self.settings),
                 ('Journal', g.open_journal),
                 ('How to play', g.open_help),
                 ('Planet films', g.films_panel),
                 ('Music', g.music_panel),
                 ('Add your game', lambda: bigscreens.open_form(g)),
                 ('Galaxy map', lambda: (self.close(), g._on_b())),
                 ('Quit game', g.userExit)]
        self.list.set(lines, 0)
        self.hints.setText('Up/Down choose   Enter pick   Esc back to the game')

    def settings(self):
        g = self.g
        self.page = 'settings'
        self.head.setText('Settings')
        self.sub.setText('Changes take effect at once and are saved.\nLeft and Right change a value.')

        def q_val():
            return QUALITY_NAME[setting(g, 'quality')] if not g.simple else 'Simple (this card)'

        def q_chg(d):
            if g.simple:
                return
            i = QUALITY.index(setting(g, 'quality'))
            apply_quality(g, QUALITY[max(0, min(len(QUALITY) - 1, i + d))], say=True); g.save.write()

        def pct(k):
            return lambda: f"{int(round(setting(g, k) * 100))}%"

        def sens_chg(d):
            g.save['mouse_sens'] = round(max(0.3, min(2.5, setting(g, 'mouse_sens') + d * 0.1)), 2); g.save.write()

        def music_chg(d):
            g.music_volume(0.1 * d)

        def sfx_chg(d):
            apply_sfx_volume(g, round(setting(g, 'sfx_vol') + d * 0.1, 2)); g.save.write()
            g.sfx('pop', 0.5)

        def onoff(k):
            return lambda: 'On' if setting(g, k) else 'Off'

        def toggle(k, fn=None):
            def f(d):
                v = not setting(g, k)
                if fn:
                    fn(g, v)
                else:
                    g.save[k] = v
                g.save.write()
            return f

        lines = [('Graphics quality', q_val, q_chg),
                 ('Full screen', onoff('fullscreen'), toggle('fullscreen', apply_fullscreen)),
                 ('Mouse sensitivity', pct('mouse_sens'), sens_chg),
                 ('Invert mouse', onoff('invert_y'), toggle('invert_y')),
                 ('Music volume', lambda: f"{int(round(g.save['music_vol'] * 100))}%" + ('' if g.save['music_on'] else '  (muted)'), music_chg),
                 ('Effects volume', pct('sfx_vol'), sfx_chg),
                 ('Show frame rate', onoff('show_fps'), toggle('show_fps', apply_fps)),
                 ('Automatic landing', onoff('auto_land'), toggle('auto_land')),
                 ('Calm menus', onoff('reduced_motion'), toggle('reduced_motion')),
                 ('Back', self.back)]
        self.list.set(lines, 0)
        self.hints.setText('Up/Down choose   Left/Right change   Esc back')

    def back(self):
        """Esc: from Settings back to the list, from the list back to the game"""
        if self.page == 'settings' and not self.from_title:
            self.main(); self.list.select(1, sound=False)
            return True
        self.close()
        return True

    def close(self):
        g = self.g
        if g.ui.modal is not self:
            return
        g.ui.modal = None
        self.ignoreAll()
        g.taskMgr.remove('pause-menu')
        try:
            self.ival.finish()
        except Exception:
            pass
        self.list.destroy(); self.holder.destroy(); self.hints.destroy()
        for w in self.hidden:
            if not w.isEmpty():
                w.show()
        if hasattr(g, '_resume_from_pause'):
            g._resume_from_pause(self.from_title)
