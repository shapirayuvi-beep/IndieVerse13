"""Added games in the world: a big screen for each in the square of its city, their page, and a viewer for the pictures and the trailer.
The games themselves are in devgames.py, the form that adds them in devform.py."""
import atexit
import math
import queue
import threading
import webbrowser

from direct.gui.DirectGui import DGG, DirectFrame
from direct.gui.OnscreenText import OnscreenText
from direct.showbase.DirectObject import DirectObject
from panda3d.core import CardMaker, Filename, MovieTexture, Point3, SamplerState, TextNode, Texture, TexturePool, TextureStage

from . import assets3d, boards, devgames, look
from .data import GAME, GENRES
from .home import card, g_root

W, H, LOW = 3.7, 3.7 * 9 / 16, 1.15                         # the picture on a big screen, and how high it hangs
MOST = 3                                                    # screens in one city; the newest games get them
NEAR, FAR = 13.0, 17.0                                      # the trailer starts and stops
SLIDE = 5.0
# places round the square (x, y from the city's gate, heading), best first; those where something stands are passed over
SQUARE = [(-18, 96, 36), (18, 96, -36), (-24, 92, 47), (24, 92, -47), (-22, 109, 62), (22, 109, -62), (-24, 122, 25), (24, 122, -25)]
VALLEY = [(14, 44, -30), (-20, 54, 40), (32, 72, -40), (-26, 40, 45), (26, 40, -45), (0, 72, 0), (-30, 66, 40), (-36, 80, 45), (36, 96, -20), (-10, 100, 10), (10, 100, -10), (-40, 56, 50)]


def _file(path):
    f = Filename.fromOsSpecific(str(path)); f.setBinary(); return f


def picture(path):
    t = TexturePool.loadTexture(_file(path))
    if t is not None:
        t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setAnisotropicDegree(4); t.setWrapU(Texture.WM_clamp); t.setWrapV(Texture.WM_clamp)
    return t


class Film:
    """a trailer that plays with its sound"""
    def __init__(self, g, path, volume=1.0):
        self.path = _file(path); self.tex = MovieTexture('trailer'); self.ok = bool(self.tex.read(self.path)); self.sound = None
        if not self.ok:
            return
        self.tex.setMinfilter(SamplerState.FT_linear); self.tex.setWrapU(Texture.WM_clamp); self.tex.setWrapV(Texture.WM_clamp)
        self.aspect = max(1, self.tex.getVideoWidth()) / max(1, self.tex.getVideoHeight())
        try:
            s = g.loader.loadSfx(self.path.getFullpath())
            if s is not None and s.length() > 0.1:
                self.sound = s; s.setLoop(True); s.setVolume(volume); self.tex.synchronizeTo(s); s.play()
        except Exception as e:
            print('trailer without sound:', e)
        if self.sound is None:
            self.tex.setLoop(True); self.tex.play()

    def volume(self, v):
        if self.sound is not None:
            self.sound.setVolume(v)

    def stop(self):
        """let go of the file too, so that the form can change or remove it"""
        if self.sound is not None:
            self.tex.unsynchronize(); self.sound.stop(); self.sound = None
        if self.tex is not None:
            self.tex.stop(); TexturePool.releaseTexture(self.tex); self.tex = None
        self.ok = False


def _fit(node, tex, aspect, w=W, h=H):
    """show tex on a card of w by h without stretching it"""
    node.setTexture(tex, 1); k = aspect / (w / h); node.setScale(min(1.0, k), 1, min(1.0, 1 / k)); node.setTexScale(TextureStage.getDefault(), tex.getTexScale() if isinstance(tex, MovieTexture) else (1, 1))


def _card(parent, w, h, name='screen'):
    m = CardMaker(name); m.setFrame(-w / 2, w / 2, -h / 2, h / 2); return parent.attachNewNode(m.generate())


class Screen:
    """one big screen. Its own space: the picture faces -y"""
    def __init__(self, hall, m, x, y, deg):
        self.h, self.m, self.x, self.y, self.deg = hall, m, x, y, deg; c = hall.city; self.z = c.gz(x, y); self.t, self.at, self.film, self.pics = 0.0, -1, None, []
        self.node = n = c.node.attachNewNode('big-screen'); n.setPos(x, y, self.z); n.setH(deg); g = hall.g
        if assets3d.on() and self._wood(n):
            sign = 0.07
        else:
            self._plain(n); sign = 0.09
        back = _card(n, W + 0.04, H + 0.04, 'screen-back'); back.setPos(0, -0.035, LOW + H / 2); back.setColor(0.03, 0.02, 0.02, 1); look.unlit(back)
        self.face = _card(n, W, H); self.face.setPos(0, -0.05, LOW + H / 2); look.unlit(self.face); self.face.hide()
        col = hall.col; words = f"by {m['studio']}  ·  {devgames.price(m['price'])}  ·  New"
        if assets3d.on():
            from . import halls_art
            tex = halls_art.plaque(hall, m['title'], words, 2.9, 0.52)
        else:
            tex = boards.plaque(g_root(), m['title'], words, 900, 160, False, col)
        card(n, tex, -1.45, 1.45, -0.26, 0.26, Point3(0, -sign, LOW - 0.45), 0)
        a = math.radians(deg); self.fx, self.fy = fx, fy = math.sin(a), -math.cos(a); ca, sa = math.cos(a), math.sin(a)
        self.items = [(Point3(x + fx * 2.6, y + fy * 2.6, self.z + 1.6), f"Look at {m['title']}", ('game', m['id']), 2.4)]
        self.lamps = [[Point3(x + fx * 2.4, y + fy * 2.4, self.z + LOW + H + 0.3), (1.0, 0.86, 0.66), 0.05, False]]
        self.circles = [(x + ca * u, y + sa * u, 0.42) for u in (-1.75, -1.05, -0.35, 0.35, 1.05, 1.75)]
        self.got = queue.Queue(); shots = list(m['shots'])
        threading.Thread(target=lambda: self.got.put([t for t in map(picture, shots) if t is not None]), name='pictures', daemon=True).start()       # unpacking takes a moment: not between two pictures of the game

    def _wood(self, n):
        """the carved frame of the halls laid on its side, with its stand, name board and two lanterns"""
        def put(name, pos, scale, r=0.0):
            p = assets3d.place(n, name, pos)
            if p is None:
                return False
            p.setR(r); p.setScale(*scale); return True
        ok = put('hall_frame', (-W / 2, 0, LOW + H / 2), (H, 1.6, W / 1.3), 90) and put('hall_frame', (W / 2, 0.004, LOW + H / 2), (H * 0.998, 1.59, W / 1.3), -90)          # twice, so that both sides have the carved shell
        ok = ok and put('hall_stand', (-W * 0.3, 0.05, 0), (1.15, 1.0, (LOW + H) / 1.3)) and put('hall_stand', (W * 0.3, 0.05, 0), (1.15, 1.0, (LOW + H) / 1.3))
        ok = ok and put('hall_board', (0, -0.01, LOW - 0.45), (3.1, 1.0, 2.3))
        return ok

    def _plain(self, n):
        from .cities import Kit
        from .geo import Builder
        b, gl = Builder(), Builder(); k = Kit(b, gl); oak = (0.42, 0.28, 0.18)
        for s in (-1, 1):
            k.box(s * (W / 2 + 0.12), 0.04, 0, 0.24, 0.24, LOW + H + 0.3, oak); k.box(s * (W / 2 + 0.12), 0.04, 0, 0.5, 0.9, 0.16, oak)
        for z in (LOW - 0.2, LOW + H):
            k.box(0, 0.04, z, W + 0.5, 0.2, 0.2, oak)
        k.box(0, 0.02, LOW - 0.75, 3.1, 0.1, 0.6, oak); n.attachNewNode(b.node('screen-frame'))

    def update(self, dt, d, sound):
        """d: how far the player is; sound: the loudness of effects"""
        if not self.pics:
            try:
                self.pics = self.got.get_nowait()
            except queue.Empty:
                return
        if self.film is not None:
            if d > FAR or sound is None:
                self.quiet()
            else:
                self.film.volume(sound * max(0.0, min(1.0, 1.25 - d / 13.0)) * 0.8); return
        if d < 60 and self.pics:
            self.t += dt; i = int(self.t / SLIDE) % len(self.pics)
            if i != self.at:
                self.at = i; t = self.pics[i]; _fit(self.face, t, t.getXSize() / t.getYSize()); self.face.show()

    def play(self):
        if self.film is None and self.m['trailer'] is not None:
            f = Film(self.h.g, self.m['trailer'], 0.0)
            if f.ok:
                self.film = f; _fit(self.face, f.tex, f.aspect); self.face.show()
            else:
                self.m = dict(self.m, trailer=None)

    def quiet(self):
        if self.film is not None:
            self.face.clearTexture(); self.face.hide(); self.film.stop(); self.film = None; self.at = -1

    def remove(self):
        self.quiet(); self.node.removeNode(); self.pics = []


class Screens:
    """the big screens of one city; they come and go while you play, and everything else in the city stays as it is"""
    def __init__(self, hall):
        self.h, self.all, self.hold = hall, [], 0.0
        for r in devgames.of_genre(hall.genre)[:MOST]:
            at = self._place()
            if at is None:
                break
            s = Screen(hall, GAME[r[0]], *at); self.all.append(s); hall.items += s.items; hall.lamps += s.lamps; hall.circles += s.circles
        if self.all:
            hall._index()
            if not hall.g.simple:
                look.mark_unlit(hall.city.node)

    def _place(self):
        """the first free place, or None"""
        h, c = self.h, self.h.city
        for x, y, deg in VALLEY if h.genre == 'open' else SQUARE:
            y += c.y0; a = math.radians(deg); fx, fy = math.sin(a), -math.cos(a); pts = [(x + math.cos(a) * u + fx * v, y + math.sin(a) * u + fy * v) for u in (-2.1, -1.0, 0, 1.0, 2.1) for v in (-0.6, 0.6, 2.4)]
            free = all(not (r[0] - 0.5 < px < r[2] + 0.5 and r[1] - 0.5 < py < r[3] + 0.5) for px, py in pts for r in (*h.rects, *h.plats)) and all(math.hypot(px - q[0], py - q[1]) > q[2] + 0.5 for px, py in pts for q in h.circles)
            free = free and all(math.hypot(x + fx * 2.6 - i[0].x, y + fy * 2.6 - i[0].y) > i[3] + 2.6 for i in h.items) and all(math.hypot(x - s.x, y - s.y) > 12 for s in self.all)
            z = [c.gz(*p) for p in pts]
            if free and max(z) - min(z) < 0.7:
                return x, y, deg
        return None

    def update(self, dt, p):
        self.hold = max(0.0, self.hold - dt); g = self.h.g; vol = g.save.get('sfx_vol'); vol = 1.0 if vol is None else vol; near = sorted((math.hypot(p.x - s.x, p.y - s.y), i) for i, s in enumerate(self.all))
        calm = g.ui.open or getattr(g, 'viewer', None) is not None
        for k, (d, i) in enumerate(near):
            s = self.all[i]
            if k and s.film is not None:                       # one trailer at a time: the nearest
                s.quiet()
            s.update(dt, d, None if calm else vol)
            if not k and not calm and d < NEAR and s.pics and self.hold <= 0:
                s.play()

    def letgo(self, gid=None):
        for s in self.all:
            if gid is None or s.m['id'] == gid:
                s.quiet()

    def remove(self):
        h = self.h; mine = {id(o) for s in self.all for o in (*s.items, *s.lamps, *s.circles)}
        for s in self.all:
            s.remove()
        for k in ('items', 'lamps', 'circles'):
            setattr(h, k, [o for o in getattr(h, k) if id(o) not in mine])
        if self.all and h.city is not None:
            h._index()
        self.all = []


class Viewer(DirectObject):
    """the trailer and the pictures of one game, as large as the window allows. Left and Right turn, Esc closes"""
    def __init__(self, g, m):
        super().__init__(); self.g, self.m, self.film = g, m, None; g.ui.close(); self.under, g.ui.modal = g.ui.modal, self          # the world waits, as under the pause menu
        g._set_mouse(False); g.ui.hud_visible(False); self.i = 0; self.pages = ([m['trailer']] if m['trailer'] else []) + list(m['shots'])
        self.root = DirectFrame(parent=g.aspect2d, frameColor=(0.025, 0.015, 0.012, 1), frameSize=(-4, 4, -2, 2), relief=DGG.FLAT, state=DGG.NORMAL, sortOrder=60)
        ar = g.getAspectRatio(); self.w = min(2 * ar - 0.5, 1.56 * 16 / 9); self.hh = self.w * 9 / 16; rim = _card(self.root, self.w + 0.03, self.hh + 0.03, 'rim'); rim.setPos(0, 0, 0.1); rim.setColor(0.55, 0.40, 0.20, 1); self.face = _card(self.root, self.w, self.hh); self.face.setZ(0.1)          # drawn in this order
        self.name = OnscreenText('', parent=self.root, pos=(0, 0.1 - self.hh / 2 - 0.075), scale=0.05, fg=(0.97, 0.93, 0.85, 1), font=g.font, align=TextNode.A_center, mayChange=True)
        for x, d, t in ((-0.52, -1, 'Back'), (0.0, 0, 'Close'), (0.52, 1, 'Next')):
            g.ui._btn(self.root, t, (lambda d=d: self.turn(d) if d else self.back()), (x, 0, -0.915), primary=d == 0, scale=0.036, width=0.42)
        for k, d in (('arrow_left', -1), ('arrow_right', 1), ('a', -1), ('d', 1)):
            self.accept(k, self.turn, [d])
        g.viewer = self; self.show()

    def show(self):
        self._stop(); p = self.pages[self.i]; what = 'Trailer' if p == self.m['trailer'] else f"Picture {self.i + (0 if self.m['trailer'] else 1)} of {len(self.m['shots'])}"
        if p == self.m['trailer']:
            v = self.g.save.get('sfx_vol'); self.film = Film(self.g, p, 1.0 if v is None else v)
            if self.film.ok:
                _fit(self.face, self.film.tex, self.film.aspect)
            else:
                what = 'This trailer cannot be played'; self.film = None
        else:
            t = picture(p)
            if t is not None:
                _fit(self.face, t, t.getXSize() / t.getYSize())
        self.name.setText(f"{self.m['title']}  ·  {what}")

    def turn(self, d):
        self.i = (self.i + d) % len(self.pages); self.show()

    def _stop(self):
        if self.film is not None:
            self.face.clearTexture(); self.film.stop(); self.film = None

    def back(self):
        """close and go back to the game's page"""
        self.close(); game_page(self.g, self.m['id'])

    def close(self):
        if self.g.viewer is self:
            self._stop(); self.ignoreAll(); self.root.destroy(); self.g.viewer = None
            if self.g.ui.modal is self:
                self.g.ui.modal = self.under


# ---------------------------------------------------------------- the game's side: pages, news from the form
def start(g):
    """read the added games when the game opens, and listen to the form"""
    g.viewer = g.form = g.dev_page = None; g.devgames_turn = 0; devgames.load(); _forget_missing(g); g.taskMgr.add(lambda task: _listen(g, task), 'added-games')


def _forget_missing(g):
    """an added game that is gone leaves the wishlist too (the save is written the next time the game writes it)"""
    d = g.save.d; gone = lambda i: isinstance(i, str) and i.startswith('my-') and i not in GAME
    for k in ('wish', 'owned'):
        if any(gone(i) for i in d.get(k) or ()):
            d[k] = [i for i in d[k] if not gone(i)]
    if gone(d.get('last_liked')):
        d['last_liked'] = None


def _listen(g, task):
    scr = getattr(getattr(g, 'inside', None), 'screens', None)
    if scr is not None and g.ui.modal is not None:              # the pause menu stops the world: the trailers too
        scr.letgo()
    if g.form is None:
        return task.cont
    while True:
        try:
            what, gid = g.form.news.get_nowait()
        except queue.Empty:
            return task.cont
        if what == 'letgo':
            if scr is not None:
                scr.letgo(gid); scr.hold = 4.0          # the form needs the files for a moment
            if g.viewer is not None and g.viewer.m['id'] == gid:
                g.viewer.close(); g._panel_closed()
            continue
        for k in [k for k in g.world.covers if str(k).startswith('my-')]:
            TexturePool.releaseTexture(g.world.covers.pop(k))
        if what == 'removed' and g.mode == 'stage' and type(g.stage).__name__ in ('MatchArena', 'Showcase'):          # it may be the card in front of the player
            g.close_stage()
        devgames.load(); _forget_missing(g); g.devgames_turn += 1
        if g.dev_page is not None and g.ui.panel is not None and g.dev_page == (gid, g.ui.panel):          # its page is open: show the new one, or none
            if gid in GAME:
                game_page(g, gid)
            else:
                g.ui.close(); g._panel_closed(); g.ui.toast('This game was taken away by its maker.')
        if what in ('added', 'changed') and gid in GAME:
            from .cities import CITIES
            m = GAME[gid]; g.ui.toast(f"{m['title']} is on a big screen in {CITIES[m['genre']]['name']} now." if what == 'added' else f"{m['title']} was changed.", 6)


def open_form(g):
    """Esc > Add your game: the form opens in the browser"""
    from .devform import Form
    if g.form is None:
        try:
            g.form = Form(g_root() / 'assets' / 'form' / 'index.html'); atexit.register(g.form.close)
        except OSError as e:
            print('no form:', e); g._panel('Add your game', body='The form could not be opened on this computer.', kind='dev'); return
    show = lambda: g.autotest or webbrowser.open(g.form.url)
    show(); n = len(devgames.MINE)
    g._panel('Add your game', 'The form is open in your browser', kind='dev', buttons=[('Open it again', show), ('Done', g.ui.close, False)],
             body='Fill in the name, a link, a cover and pictures, and a trailer if you have one. Your game then gets a big screen in the city of its kind.\n\n'
                  'This is a trial: the game stays on this computer, and nothing is sent to the internet.' + (f"\n\nAdded so far: {n} {'game' if n == 1 else 'games'}." if n else ''))


def game_page(g, gid, sub=None):
    """the page of an added game"""
    from .stages import GENRE_COL
    m = GAME[gid]; wished = gid in g.save['wish']; col = GENRE_COL[m['genre']]; host = devgames.host_of(m['link']).removeprefix('www.'); host = host if len(host) <= 34 else '...' + host[-31:]
    g._panel(m['title'], sub or f"by {m['studio']}", body=f"{m['blurb']}\n\nThe link opens {host} in your browser.\n\nAdded on this computer. IndieVerse has not checked this game.", image=g.world.cover_tex(gid), accent=col,
             chips=[(GENRES[m['genre']][0], col), (devgames.price(m['price']), (1.0, 0.82, 0.4)), ('New', (0.5, 0.9, 0.6))],
             buttons=[('Open its page', lambda: webbrowser.open(m['link'])), ('Trailer' if m['trailer'] else 'Pictures', lambda: Viewer(g, m), False), ('Wished' if wished else 'Wishlist', lambda: g.toggle_wish(gid), False)])
    g.dev_page = gid, g.ui.panel
