"""The opening screen: the starkeeper's table. A small walnut cabinet has one drawer for every line of the menu; the chosen drawer slides out, and a brass orrery
turns until the thing that belongs to it stands in front and wakes up: the acorn ship lights its engine, the chart draws itself open, wheels turn, a record plays,
a page goes over, the lantern draws its flame down. Hearth lies outside the round window; to start is to fly out through it.

The pictures come from art/title/starkeeper.py by way of tools/make_title_table.py. Everything is placed in dots of a 1920x1080 picture (x to the right, y down)
under one node, so any window shape only moves and scales that node. Without the pictures titlescreen.TitleScreen is shown."""
import json
import math
import os
import random
import threading
import numpy as np
from direct.gui.DirectGui import DGG, DirectButton, DirectFrame, OnscreenImage, OnscreenText
from direct.interval.IntervalGlobal import Func, LerpColorScaleInterval, LerpFunc, Parallel, Sequence, Wait
from panda3d.core import CardMaker, ColorBlendAttrib, Filename, SamplerState, TextNode, TexturePool, TransparencyAttrib
from . import assets3d
from .titlescreen import ART, TitleScreen, _mote_tex, _ring_tex
from .ui import _rgba_tex

TABLE = f'{ART}/table'
FILES = ('room_l', 'room_r', 'arms', 'things', 'bits', 'near')
STEPS, LOOPS = 12, {'gears': 0.62, 'gramophone': 0.55}         # pictures in a sixth of a turn; things that turn round and round (rounds a second)
TURN, WAKE, SLIDE = 0.42, 0.55, 0.20                           # seconds: the orrery's turn, a thing waking, a drawer sliding
ROOM = (-320, 0, 2560, 1080)
_READ = {}                                                     # pictures read ahead
WINDOW = (1250.0, 352.0, 330.0)
WORDS, WORDS_ON = (0.97, 0.87, 0.66, 1), (1.0, 0.97, 0.88, 1)          # pale enamel let into the brass: dark letters were hard to read on the lower drawers


def ready():
    """are the table's pictures here, and does this game show the new look?"""
    return (assets3d.on() or not os.path.exists(f'{ART}/sky.png')) and all(os.path.exists(f'{TABLE}/{n}.jpg') and os.path.exists(f'{TABLE}/{n}_a.png') for n in FILES) and os.path.exists(f'{TABLE}/table.json')


def _read(name):
    alpha = os.path.exists(f'{TABLE}/{name}_a.png'); f = Filename(f'{TABLE}/{name}.jpg'); return TexturePool.loadTexture(f, Filename(f'{TABLE}/{name}_a.png')) if alpha else TexturePool.loadTexture(f)


def read_ahead():
    """read the pictures on a helper thread while the worlds are being built, so the menu does not wait for them"""
    if ready() and not _READ:
        for n in (*FILES, 'far'):
            _READ[n] = None

        def work():
            for n in list(_READ):
                _READ[n] = _read(n)
        t = threading.Thread(target=work, daemon=True); _READ['thread'] = t; t.start()


def open_title(g):
    """the title screen that fits what is installed"""
    return TableScreen(g) if ready() else TitleScreen(g)


# ------------------------------------------------------------------ sums, kept apart so they can be tested
def fit(ar):
    """(scale, first dot at the left edge) for a window of this shape: the cabinet always stays in sight, no edge of the picture ever shows"""
    k = max(1.0, ar / (2560 / 1080 / 1.02)) * 1.02; half = 540 * ar / k; left = 960 - half
    return k, min(left, 46.0)                            # narrow windows look further to the left


def ease(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


def way(now, to, n):
    """how many places to turn from `now` to `to` out of n, the shorter way round"""
    d = (to - now) % n; return d - n if d > n / 2 else d


def spot(o, places):
    """where a thing stands when it is `places` sixths of a turn from the front: (x, y, size, how near 0..1) in dots"""
    a = -math.pi / 2 + places * math.tau / 6; x, y = math.cos(a) * o['r'], math.sin(a) * o['r']; d = y - o['cy']; front = -o['r'] - o['cy']
    return o['px'] + o['F'] * x / d, o['py'] + o['F'] * (o['eye'] - o['z'] + 0.02) / d, front / d, 0.5 - 0.5 * math.sin(a)


class TableScreen(TitleScreen):
    # ---------------------------------------------------------------- pictures
    def _load(self, name):
        t = _READ.pop('thread', None)
        if t is not None:
            t.join()
        t = _READ.get(name) or _read(name)
        t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setMagfilter(SamplerState.FT_linear); t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp); return t

    def _card(self, parent, tex, box, order, part=None, blend=True):
        """a picture (or the part x, y, w, h of it) over box = x, y, w, h in dots"""
        x, y, w, h = box; m = CardMaker('card'); m.setFrame(x, x + w, -y - h, -y)
        if part:
            W, H = tex.getOrigFileXSize() or tex.getXSize(), tex.getOrigFileYSize() or tex.getYSize(); u, v, a, b = part; m.setUvRange((u / W, 1 - (v + b) / H), ((u + a) / W, 1 - v / H))
        n = parent.attachNewNode(m.generate()); n.setTexture(tex); n.setBin('background', order)
        if blend:
            n.setTransparency(TransparencyAttrib.M_alpha)
        return n

    def _light(self, parent, x, y, r, col, order):
        """a soft glow that only adds light"""
        m = CardMaker('glow'); m.setFrame(-1, 1, -1, 1); n = parent.attachNewNode(m.generate()); n.setTexture(_mote_tex()); n.setPos(x, 0, -y); n.setScale(r); n.setBin('background', order)
        n.setAttrib(ColorBlendAttrib.make(ColorBlendAttrib.M_add, ColorBlendAttrib.O_incoming_alpha, ColorBlendAttrib.O_one)); n.setColor(*col, 1); n.setColorScale(1, 1, 1, 0); return n

    def _backdrop(self):
        g = self.g; self.calm = bool(g.save.get('reduced_motion')); self.shot = True; self.layers = {}
        with open(f'{TABLE}/table.json', encoding='utf-8') as f:
            self.info = json.load(f)
        I = self.info; self.orrery = I['orrery']; self.tile = I['boxes']['ship0']; self.shots = []
        self.stage = g.aspect2d.attachNewNode('title-stage'); self.stage.setDepthWrite(False); self.stage.setDepthTest(False); self.nodes.append(self.stage)
        self.sky = self.stage.attachNewNode('sky'); self.world_ = self.stage.attachNewNode('world'); self.room = self.stage.attachNewNode('room'); self.desk = self.stage.attachNewNode('desk')
        v = I['view']; self._card(self.sky, self._load('far'), v['far'], 10, blend=False); self._card(self.world_, self._load('near'), v['near'], 13); self.world_.setColorScale(0.88, 0.87, 0.92, 1)
        x, y, w, h = ROOM; self._card(self.room, self._load('room_l'), (x, y, w / 2, h), 15); self._card(self.room, self._load('room_r'), (x + w / 2, y, w / 2, h), 15)
        # the orrery: twelve pictures make a sixth of a turn, and six sixths look the same
        t = self._load('arms'); bx = I['boxes']['arms0']; self.arms = []
        for i in range(STEPS):
            n = self._card(self.desk, t, bx, 17, (i % 2 * bx[2], i // 2 * bx[3], bx[2], bx[3])); n.hide(); self.arms.append(n)
        b = self._load('bits'); p = I['bits']; self.sun = self._card(self.desk, b, I['boxes']['sun'], 22, p['sun'])
        zx, zy, zw, zh = I['boxes']['sleeper']; sh = self._light(self.room, zx + zw / 2 + 2, zy + zh - 26, 104, (0.05, 0.025, 0.015), 16); sh.setAttrib(TransparencyAttrib.make(TransparencyAttrib.M_alpha)); sh.clearAttrib(ColorBlendAttrib); sh.setSz(40); sh.setColorScale(1, 1, 1, 0.85); self.pet = self.room.attachNewNode('sleeper'); self.pet.setPos(zx + zw / 2, 0, -zy - zh); self._card(self.pet, b, (-zw / 2, -zh, zw, zh), 17, p['sleeper']); self.bits = b
        t = self._load('things'); s = self.tile[2]; ax, ay, _, _ = spot(self.orrery, 0); ox, oy = self.tile[0] - ax, self.tile[1] - ay; self.things = []
        for k, name in enumerate(I['things']):
            root = self.desk.attachNewNode(name); shots = []
            for f in range(8):
                i = k * 8 + f; n = self._card(root, t, (ox, oy, s, s), 20, (i % 7 * s, i // 7 * s, s, s)); n.hide(); shots.append(n)
            self.things.append(dict(root=root, shots=shots, name=name, wake=0.0, turn=0.0, seen=None))
        self.turn = self.turn0 = 0.0; self.turn1 = 0; self.turn_t = 1.0; self.leaving = None
        self._fit()

    def _px(self, x, y):
        return self.left + (x - self.x0) * self.unit, 1.0 * self.k * 0 + (540 - y) * self.unit

    def _fit(self):
        self.ar = self.g.getAspectRatio(); self.k, self.x0 = fit(self.ar); self.unit = self.k / 540; self.left = -self.ar
        self._place(1.0)

    def _place(self, zoom):
        """zoom > 1 goes nearer to the window, as if you rose from the chair"""
        u = self.unit; wx, wy, _ = WINDOW; f = ease((zoom - 1) / 2.4); cx, cz = self._px(wx, wy); self.stage.setScale(u * zoom); self.stage.setPos(cx * (1 - f) - wx * u * zoom, 0, cz * (1 - f) + wy * u * zoom)

    # ---------------------------------------------------------------- the name on the wall
    def _logo(self):
        g = self.g; root = DirectFrame(parent=self.room, frameColor=(0, 0, 0, 0), frameSize=(0, 1, 0, 1), pos=(150, 0, -142)); self.logo = root; sc = 92; root.setBin('background', 30)
        wc, wr = self.ui._text_w('Indie', sc), self.ui._text_w('Verse', sc); tw = wc + wr; word = root.attachNewNode('word'); rs = (tw * 0.62, tw * 0.62 * 520 / 1600); imgs = []
        self._light(root, tw / 2, -26, 420, (0.50, 0.30, 0.14), 24).setColorScale(1, 1, 1, 0.32); root.getChildren()[-1].setSz(210)
        for front in (False, True):
            if front:
                for t, x, c in (('Indie', 0, (0.98, 0.94, 0.84, 1)), ('Verse', wc, (1.0, 0.80, 0.42, 1))):
                    OnscreenText(t, parent=word, pos=(x, 0), scale=sc, fg=c, font=g.font, align=TextNode.A_left, shadow=(0.03, 0.015, 0.01, 0.95), shadowOffset=(0.03, 0.03)).setBin('background', 32)
            m = OnscreenImage(_ring_tex(front), parent=word, pos=(tw / 2, 0, 26), scale=(rs[0], 1, rs[1])); m.setTransparency(TransparencyAttrib.M_alpha); m.setBin('background', 33 if front else 31); imgs.append(m)
        self.ring_imgs, self.ring_scale = tuple(imgs), rs
        OnscreenText('A LITTLE SOLAR SYSTEM OF INDIE GAMES', parent=root, pos=(6, -62), scale=20.5, fg=(0.96, 0.82, 0.55, 1), font=g.font, align=TextNode.A_left, shadow=(0.02, 0.01, 0.01, 0.95)).setBin('background', 32)

    # ---------------------------------------------------------------- the cabinet
    def _menu(self):
        g = self.g; sv = g.save; started = sv['points'] != 2340 or len(sv['visited']) > 1 or sv['owned']
        self.items = [('Continue your journey' if started else 'Start exploring', lambda: self._leave()), ('Galaxy map', lambda: self._leave('map')), ('Settings', lambda: g.open_pause(settings=True)),
                      ('Music', lambda: g.music_panel()), ('How to play', lambda: g.open_help()), ('Quit', self._quit)]
        self.menu = DirectFrame(parent=self.room, frameColor=(0, 0, 0, 0), frameSize=(0, 1, 0, 1)); D = self.info['drawers']; bx, by, bw, bh = self.info['boxes']['drawer']; ox, oy = self.orrery['px'], self.orrery['py']; self.grow = 1.90 / 1.85
        size = min(33.0, 33.0 * 338 / max(self.ui._text_w(t, 33.0) for t, _ in self.items)); xm = (D['x0'] + D['x1']) / 2 - 28; self.rows = []
        for i, (text, _) in enumerate(self.items):
            y = D['y0'] + i * D['dy']; row = self.menu.attachNewNode('drawer'); row.setPos(ox, 0, -oy); shift = D['dy'] * (i - 2) * self.grow          # it grows from the eye's own height, like a real drawer coming nearer
            card = self._card(row, self.bits, (bx - ox, by - oy + shift, bw, bh), 34, self.info['bits']['drawer']); tx, ty = (xm - ox) * self.grow, (y - oy) * self.grow
            glow = self._light(row, tx, ty, 250, (0.95, 0.62, 0.26), 35); glow.setSz(46)
            dim = self._light(row, tx, ty, 225, (0.07, 0.03, 0.01), 35); dim.setAttrib(TransparencyAttrib.make(TransparencyAttrib.M_alpha)); dim.clearAttrib(ColorBlendAttrib); dim.setSz(34); dim.setColorScale(1, 1, 1, 0.55 if i < 2 else 0.30)          # the lamp shines most on the upper plates
            lip = OnscreenText(text, parent=row, pos=(tx - 1.2, -ty - size * 0.30 + 1.8), scale=size, fg=(0.05, 0.022, 0.008, 0.95), font=g.font, align=TextNode.A_center, shadow=(0.05, 0.022, 0.008, 0.7), shadowOffset=(0.07, 0.10)); lip.setBin('background', 36)                  # the dark cut round the letters
            txt = OnscreenText(text, parent=row, pos=(tx, -ty - size * 0.30), scale=size, fg=WORDS, font=g.font, align=TextNode.A_center, mayChange=True); txt.setBin('background', 37)
            hit = DirectButton(parent=self.menu, frameColor=(0, 0, 0, 0), frameSize=(D['x0'] - 10, D['x1'] + 10, -D['dy'] / 2, D['dy'] / 2), pos=(0, 0, -y), relief=DGG.FLAT, command=lambda k=i: self.activate(k), rolloverSound=None, clickSound=None, pressEffect=0)
            hit.bind(DGG.ENTER, lambda e, k=i: self._hover(k)); hit.bind(DGG.B1PRESS, lambda e, k=i: self._press(k)); row.setScale(1 / self.grow); card.hide()
            self.rows.append(dict(row=row, card=card, glow=glow, txt=txt, out=0.0, press=0.0))
        found = len(sv.d.get('found_games', []))
        self.prog = OnscreenText(f"{sv['points']:,} points   ·   {g.tier()} supporter   ·   {len(sv['owned'])} games   ·   {found} hidden finds", parent=self.room, pos=(112, -1050), scale=21, fg=(0.97, 0.86, 0.64, 1), font=g.font, align=TextNode.A_left, shadow=(0.02, 0.01, 0.01, 0.95))
        self.prog.setBin('background', 32)
        m = CardMaker('foot'); m.setFrame(ROOM[0], ROOM[0] + ROOM[2], -1120, -960); m.setUvRange((0, 0), (1, 1)); foot = self.room.attachNewNode(m.generate()); foot.setTexture(self._foot()); foot.setTransparency(TransparencyAttrib.M_alpha); foot.setBin('background', 31); self.sel = 0; self._settle()

    def _foot(self):
        """the desk's near edge lies in shade, so the small words there read well"""
        a = np.zeros((64, 4, 4), np.float32); a[..., :3] = (0.030, 0.016, 0.012); t = np.clip(np.linspace(0, 1.5, 64), 0, 1); a[..., 3] = (0.80 * t * t * (3 - 2 * t))[:, None]; return _rgba_tex(a, 'foot')

    def _settle(self):
        self.turn_t = 1.0; self.turn = float(self.turn1); self._draw_orrery()

    def select(self, i, sound=True):
        if self.ui.open or self.leaving:
            return
        self._hurry(); i %= len(self.items)
        if i == self.sel:
            return
        if sound:
            self.g.sfx('tag', 0.20, 1.35 * random.uniform(0.98, 1.02)); self.g.sfx('step_soft0', 0.16, 1.5 * random.uniform(0.98, 1.02))
        self.turn0 = self.turn; self.turn1 += way(self.sel, i, len(self.items)); self.turn_t = 1.0 if self.calm else 0.0; self.sel = i
        if self.calm:
            self.turn = float(self.turn1)

    def _hover(self, k):
        """the pointer came over a drawer; one that only lies there while you use the keys chooses nothing"""
        w = self.g.mouseWatcherNode; at = (w.getMouseX(), w.getMouseY()) if w.hasMouse() else None; old, self.pointer = getattr(self, 'pointer', at), at
        if at and old and math.dist(at, old) > 0.004:
            self.select(k)

    def _press(self, k):
        if not (self.ui.open or self.leaving):
            self.rows[k]['press'] = 1.0

    def activate(self, i=None):
        if self.ui.open or self.leaving:
            return
        self._hurry()
        if i is not None:
            self.select(i, sound=False)
        self.rows[self.sel]['press'] = 1.0; self.g.sfx('thunk', 0.16, 1.7); self.g.sfx('chime2', 0.16); self.items[self.sel][1]()

    # ---------------------------------------------------------------- going out
    def _leave(self, then=None):
        """rise, and out through the window toward Hearth"""
        self._go(lambda: self.g._begin(then=then), 1.1, 0.0 if self.calm else 2.4)

    def _quit(self):
        self._go(self.g.userExit, 0.55, 0.0)

    def _go(self, done, secs, zoom):
        self.leaving = done; self.black.show(); self.black.setColorScale(1, 1, 1, 0); t = 0.35 if self.calm else secs
        if zoom:
            self.g.sfx('whoosh', 0.22, 0.8)
        side = [LerpColorScaleInterval(n, t * 0.4, (1, 1, 1, 0)) for n in (self.logo, self.prog, self.hint_root)]
        self.out = Sequence(Parallel(LerpFunc(lambda v: self._place(1 + zoom * v * v), t), Sequence(Wait(t * 0.5), LerpColorScaleInterval(self.black, t * 0.5, (1, 1, 1, 1))), *side), Func(done)); self.out.start()

    # ---------------------------------------------------------------- small lights: stars, dust, steam, the lamp, the orrery's sun
    def _sparkles(self):
        r = random.Random(5); tex = _mote_tex(); wx, wy, wr = WINDOW; self.stars, self.dust, self.steam = [], [], []
        for i in range(14):
            a, d = r.uniform(3.3, 6.1), wr * math.sqrt(r.uniform(0, 0.8)); self.stars.append((self._light(self.sky, wx + d * math.cos(a), wy + d * math.sin(a) * 0.9, r.uniform(5, 11), (0.9, 0.95, 1.0), 11), r.uniform(0, 6.3), r.uniform(0.4, 1.1)))
        for i in range(16):
            self.dust.append((self._light(self.desk, 0, 0, r.uniform(2.5, 5.5), (1.0, 0.82, 0.55), 38), r.uniform(720, 1780), r.uniform(250, 900), r.uniform(0, 6.3), r.uniform(0.12, 0.3)))
        for i in range(3):
            self.steam.append((self._light(self.room, 0, 0, 26, (0.62, 0.66, 0.74), 18), i / 3))
        lx, ly = self.info['lamp']; self.lamp = self._light(self.room, lx, ly, 330, (0.80, 0.42, 0.14), 18); sx, sy, sw, sh = self.info['boxes']['sun']; self.halo = self._light(self.desk, sx + sw / 2, sy + sh * 0.52, 190, (0.95, 0.52, 0.18), 23)
        ax, ay, _, _ = spot(self.orrery, 0); self.front = self._light(self.desk, ax, ay - 90, 210, (0.62, 0.40, 0.18), 19)
        self.shoot = OnscreenImage(tex, parent=self.sky); self.shoot.setTransparency(TransparencyAttrib.M_alpha); self.shoot.setBin('background', 12); self.shoot.setColor(1, 0.95, 0.85, 1); self.shoot.hide(); self.shoot_t, self.shoot_path = -4.0, None

    # ---------------------------------------------------------------- waking up; any key goes straight to the end
    def _intro(self):
        g = self.g; self.black = DirectFrame(parent=g.render2d, frameColor=(0.012, 0.010, 0.022, 1), frameSize=(-1, 1, -1, 1), relief=DGG.FLAT); self.black.setBin('gui-popup', 90); self.black.setTransparency(TransparencyAttrib.M_alpha); self.nodes.append(self.black)
        self.lit = [self.room, self.desk]; night = (0.16, 0.19, 0.34, 1); late = [self.logo, self.prog, self.hint_root]; self.ivals = None; self.hello = 1.0; self.first = 1.0
        if self.calm:
            self.ivals = Sequence(LerpColorScaleInterval(self.black, 0.5, (1, 1, 1, 0)), Func(self.black.hide)); self.ivals.start(); return
        for n in self.lit:
            n.setColorScale(*night)
        for n in late:
            n.setColorScale(1, 1, 1, 0)
        self.hello = self.first = 0.0
        def hello(v): self.hello = v
        def first(v): self.first = v
        two = lambda n, r: Func(lambda: g.sfx(n, 0.20, r))
        self.ivals = Parallel(Sequence(LerpColorScaleInterval(self.black, 0.6, (1, 1, 1, 0)), Func(self.black.hide)), Sequence(Wait(0.4), Parallel(*(LerpColorScaleInterval(n, 0.8, (1, 1, 1, 1), blendType='easeInOut') for n in self.lit), two('chime0', 1.0))),
                              Sequence(Wait(0.7), LerpFunc(hello, 0.95)), Sequence(Wait(1.0), Parallel(LerpColorScaleInterval(self.logo, 0.8, (1, 1, 1, 1)), two('chime3', 1.0))), Sequence(Wait(1.6), LerpFunc(first, 0.3)),
                              Sequence(Wait(1.7), Parallel(*(LerpColorScaleInterval(n, 0.6, (1, 1, 1, 1)) for n in late[1:])))); self.ivals.start()

    def _hurry(self):
        if self.ivals is not None and self.ivals.isPlaying():
            self.ivals.finish()

    # ---------------------------------------------------------------- every frame
    def _draw_orrery(self):
        """arms and things at this moment's turn; it moves in steps of five degrees so the things sit still on their plates"""
        far = (1 - ease(getattr(self, 'hello', 1.0))) * 1.0; n = round(-(self.turn - far) * STEPS); step = n % STEPS
        for i, a in enumerate(self.arms):
            a.show() if i == step else a.hide()
        for k, T in enumerate(self.things):
            x, y, s, near = spot(self.orrery, k + n / STEPS); awake = ease(T['wake']); T['at'] = (x, y, s); lift = 9 * awake + (2.5 * math.sin(self.t * 1.7) * awake if T['name'] == 'ship' and not self.calm else 0)
            T['root'].setPos(x, 0, -y + lift); T['root'].setScale(s); c = 0.50 + 0.30 * near + 0.20 * awake; T['root'].setColorScale(c, c, min(1, c * 1.04), 1)
            f = T['turn'] * 8 if T['name'] in LOOPS else T['wake'] * 7; loop = T['name'] in LOOPS; a = int(f) % 8 if loop else min(7, int(f)); b = (a + 1) % 8 if loop else min(7, a + 1); mix = f - math.floor(f); order = 24 + round(near * 8) if near > 0.5 else 18 + round(near * 4)
            for i, q in enumerate(T['shots']):
                if i == a or (i == b and mix > 0.02):
                    q.show(); q.setBin('background', order, i == b and i != a); q.setColorScale(1, 1, 1, 1 if i == a else mix)
                else:
                    q.hide()

    def update(self, dt):
        self.t += dt; t, g = self.t, self.g; self._hud(False)
        if abs(g.getAspectRatio() - self.ar) > 1e-3 and not self.leaving:
            self._fit()
        self.calm = bool(g.save.get('reduced_motion')); mx = my = 0.0
        if g.mouseWatcherNode.hasMouse() and not self.calm:
            mx, my = g.mouseWatcherNode.getMouseX(), g.mouseWatcherNode.getMouseY()
        k = min(1.0, dt * 2.5); self.par[0] += (mx - self.par[0]) * k; self.par[1] += (my - self.par[1]) * k; still = 0.0 if self.calm else 1.0; px = -self.par[0] + 0.18 * math.sin(t * 0.13) * still; pz = -self.par[1] + 0.18 * math.sin(t * 0.17) * still
        for n, d in ((self.sky, -8), (self.world_, -5), (self.room, 3), (self.desk, 6)):          # what is far goes with you, what is near slips away
            n.setPos(px * d, 0, pz * d * 0.7)
        # the orrery turns, the thing in front wakes
        if self.turn_t < 1.0:
            self.turn_t = min(1.0, self.turn_t + dt / (TURN * (1 + 0.35 * (abs(self.turn1 - self.turn0) - 1)))); self.turn = self.turn0 + (self.turn1 - self.turn0) * ease(self.turn_t)
        for i, T in enumerate(self.things):
            on = i == self.sel and self.turn_t > 0.65 and self.hello > 0.95; T['wake'] = max(0.0, min(1.0, T['wake'] + (dt / WAKE if on else -dt / (WAKE * 0.6))))
            if T['name'] in LOOPS and not self.calm:
                T['turn'] = (T['turn'] + dt * LOOPS[T['name']] * T['wake']) % 1.0
        self._draw_orrery(); wake = ease(self.things[self.sel]['wake']); breath = 0.5 + 0.5 * math.sin(t * 0.9) * still; dark = self.sel == len(self.items) - 1
        # drawers
        for i, r in enumerate(self.rows):
            to = 1.0 if i == self.sel and self.first > 0 else 0.0; r['out'] = to if self.calm else r['out'] + max(-dt / SLIDE, min(dt / SLIDE, to - r['out'])); r['press'] = max(0.0, r['press'] - dt / 0.18); e = ease(r['out']) * self.first * (1 - 0.6 * math.sin(math.pi * r['press']))
            r['row'].setScale((1 + (self.grow - 1) * e) / self.grow); r['card'].show() if e > 0.02 else r['card'].hide(); r['glow'].setColorScale(1, 1, 1, 0.04 + e * (0.22 + 0.06 * breath)); r['txt'].setFg(WORDS_ON if to else WORDS)
        # light
        self.lamp.setColorScale(1, 1, 1, 0.30 + 0.03 * breath); self.halo.setColorScale(1, 1, 1, (0.34 + 0.16 * wake + 0.05 * breath) * (1 - 0.5 * wake * dark)); self.front.setColorScale(1, 1, 1, 0.38 * wake * (1 - 0.7 * dark)); kk = 1.0 + 0.010 * math.sin(t * 0.8) * still
        for m in self.ring_imgs:
            m.setScale(self.ring_scale[0] * kk, 1, self.ring_scale[1] * (2.0 - kk))
        self.pet.setScale(1 + 0.006 * math.sin(t * 1.25) * still, 1, 1 + 0.030 * math.sin(t * 1.25) * still)
        for n, ph, sp in self.stars:
            n.setColorScale(1, 1, 1, 0.12 + 0.5 * max(0.0, math.sin(t * sp + ph)) ** 3 * still)
        beat = wake * 26 * abs(math.sin(t * 2.4)) if self.items[self.sel][0] == 'Music' else 0.0          # the dust dances while the record plays
        for n, x, y, ph, sp in self.dust:
            n.setPos(x + math.sin(t * sp + ph) * 46, 0, -(y + math.cos(t * sp * 0.8 + ph) * 30) + beat * math.sin(ph * 3)); n.setColorScale(1, 1, 1, still * 0.55 * max(0.0, math.sin(t * sp * 1.7 + ph)))
        for n, ph in self.steam:
            f = (t * 0.13 + ph) % 1.0; n.setPos(1787 + math.sin(t * 0.7 + ph * 9) * 7 * (0.4 + f), 0, -(905 - 120 * f)); n.setScale(14 + 26 * f, 1, 26 + 30 * f); n.setColorScale(1, 1, 1, 0.16 * math.sin(math.pi * f) * still)
        self._shooting(dt)

    def _shooting(self, dt):
        """now and then a star falls past the window"""
        self.shoot_t += dt
        if self.shoot_path is None and self.shoot_t > 0 and not self.calm:
            r = random.Random(int(self.t * 1000)); x0, y0 = r.uniform(1240, 1420), r.uniform(60, 130); self.shoot_path = (x0, y0, x0 - r.uniform(210, 280), y0 + r.uniform(90, 140)); self.shoot_t = 0.0; self.shoot.show()
        if self.shoot_path is not None:
            x0, y0, x1, y1 = self.shoot_path; f = self.shoot_t / 1.3
            if f >= 1.0:
                self.shoot.hide(); self.shoot_path = None; self.shoot_t = -random.uniform(8.0, 15.0); return
            self.shoot.setPos(x0 + (x1 - x0) * f, 0, -(y0 + (y1 - y0) * f)); self.shoot.setR(math.degrees(math.atan2(y1 - y0, x1 - x0))); self.shoot.setScale(34, 1, 2.2); self.shoot.setColorScale(1, 1, 1, math.sin(f * math.pi) * 0.75)

    def destroy(self):
        out = getattr(self, 'out', None); self.leaving = self.leaving or True
        if out is not None:
            out.pause()
        super().destroy()
