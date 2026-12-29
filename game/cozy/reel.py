"""A trailer on a screen in the world. A game added by its maker shows its own film (or its pictures). The galaxy's sample games have no films, so theirs is
made here of what there is: the cover seen close, piece by piece, a line about the game under each piece, and the title at the end."""
import re

from panda3d.core import CardMaker, GeomVertexReader, GeomVertexWriter, TextNode, TransparencyAttrib

from . import look
from .data import GAME, GENRES

SHOT, OPEN, END, LONG = 3.4, 2.4, 4.2, 75.0                   # seconds: one piece of the cover, the maker's name, the title; a film is never longer than LONG
CUTS = ((.5, .82, .62, .5, .68, .52), (.28, .56, .50, .70, .60, .50), (.5, .60, .40, .5, .66, .86))          # where a piece begins and ends: middle x, y, width of the cover seen; its lowest third holds the title and stays out


def lines(blurb, n=3):
    """the words about a game in at most n pieces of about the same length, cut where one breathes"""
    parts = [p.strip() for p in re.split(r'(?<=[.!?,:])\s+', blurb) if p.strip()]
    while len(parts) > n:
        i = min(range(len(parts) - 1), key=lambda k: len(parts[k]) + len(parts[k + 1])); parts[i:i + 2] = [parts[i] + ' ' + parts[i + 1]]
    return parts


def shape(tex):
    """how wide a picture is for its height, as it was drawn: the graphics card may keep it in another size"""
    w, h = tex.getOrigFileXSize(), tex.getOrigFileYSize(); return w / h if w and h else tex.getXSize() / max(1, tex.getYSize())


class Reel:
    def __init__(self, g, parent, w, h, dim=1.0, hold=False):
        """a picture of w by h around the origin of parent, facing -y. dim: how bright its white is"""
        self.g, self.w, self.h = g, w, h; self.top = parent.attachNewNode('reel'); self.dim = dim; self.hold = hold; self.film = None; self.gid = None; self.t = 0.0; self.long = 0.0
        self.back = self._card(self.top, w, h, 0.0); self.back.setColor(0.015, 0.012, 0.02, 1); self.pic = self._card(self.top, w, h, -0.01); self.pic.setTransparency(TransparencyAttrib.M_alpha); self.low = self._card(self.top, w, h * 0.2, -0.02); self.low.setZ(-h * 0.4); self.low.setColor(0.015, 0.012, 0.02, 0.62); self.low.setTransparency(TransparencyAttrib.M_alpha)
        self.words = self._text(h * 0.066, w * 0.9); self.words[1].setPos(0, -0.03, -h * 0.385); self.title = self._text(h * 0.12, w * 0.9); self.small = self._text(h * 0.06, w * 0.9); self.top.hide()

    def _card(self, parent, w, h, y):
        m = CardMaker('reel'); m.setFrame(-w / 2, w / 2, -h / 2, h / 2); n = parent.attachNewNode(m.generate()); n.setY(y); look.unlit(n); return n

    def _text(self, size, wide):
        t = TextNode('reel'); t.setFont(self.g.font); t.setAlign(TextNode.ACenter); t.setTextColor(1, 0.96, 0.88, 1); t.setWordwrap(wide / size); n = self.top.attachNewNode(t); n.setScale(size); n.setY(-0.03); n.setTransparency(TransparencyAttrib.M_alpha); look.unlit(n); n.setShaderOff(10); return t, n

    @property
    def playing(self): return self.gid is not None

    @property
    def left(self): return max(0.0, self.long - self.t)

    def play(self, gid):
        self.stop(); m = GAME[gid]; self.gid, self.t, self.m, self.at = gid, 0.0, m, None; self.lines = lines(m['blurb']); self.shots = []; self.top.show()
        if m.get('mine'):
            from . import bigscreens
            if m.get('trailer'):
                v = self.g.save.get('sfx_vol'); f = bigscreens.Film(self.g, m['trailer'], 1.0 if v is None else v)
                if f.ok:
                    n = f.tex.getVideoLength() if hasattr(f.tex, 'getVideoLength') else 0; self.film = f; self.long = min(LONG, n if n and n > 1 else 30.0) + END; self._whole(f.tex, f.aspect, True); self._say(''); return
            self.shots = [t for t in map(bigscreens.picture, m.get('shots', ())[:5]) if t is not None]
        self.long = OPEN + SHOT * (len(self.shots) or len(self.lines)) + END; self.g.sfx('chime0', 0.3)

    def stop(self):
        if self.film is not None:
            self.pic.clearTexture(); self.film.stop(); self.film = None
        self.gid = None; self.top.hide()

    # ------------------------------------------------------------ what is on the screen
    def _window(self, u0, v0, u1, v1):
        """which part of its image the picture shows. In the points of the card itself: the shader of the world takes no texture matrix"""
        d = self.pic.node().modifyGeom(0).modifyVertexData(); w = GeomVertexWriter(d, 'texcoord'); v = GeomVertexReader(d, 'vertex')
        while not v.isAtEnd():
            q = v.getData3(); w.setData2(u1 if q.x > 0 else u0, v1 if q.z > 0 else v0)

    def _whole(self, tex, aspect, film=False):
        """all of a picture, as large as the screen allows"""
        k = aspect / (self.w / self.h); self.pic.setTexture(tex, 1); self.pic.setPos(0, -0.01, 0); self.pic.setScale(min(1.0, k), 1, min(1.0, 1 / k)); q = tex.getTexScale() if film else (1, 1); self._window(0, 0, q[0], q[1]); self.pic.show()

    def _piece(self, tex, x, y, wide):
        """a piece of the cover fills the screen; wide: how much of its width is seen"""
        tall = wide * shape(tex) * self.h / self.w; x, y = min(1 - wide, max(0, x - wide / 2)), min(1 - tall, max(0, y - tall / 2)); self._window(x, y, x + wide, y + tall)

    def _say(self, words):
        self.words[0].setText(words); (self.words[1].show if words else self.words[1].hide)(); (self.low.show if words else self.low.hide)()

    def _light(self, a):
        a = max(0.0, min(1.0, a)) * self.dim
        for n in (self.pic, self.words[1], self.title[1], self.small[1]):
            n.setColorScale(a, a, a, 1)
        for n in (self.words[1], self.title[1], self.small[1]):
            n.setColorScale(self.dim, self.dim, self.dim, a)

    def _names(self, title, small, z=0.05, x=0.0, size=None):
        for (t, n), words, dz in ((self.title, title, z), (self.small, small, z - 0.17)):
            t.setText(words); n.setPos(x * self.w, -0.03, dz * self.h); (n.show if words else n.hide)()

    def update(self, dt):
        """True while something is shown; at the end the screen goes dark by itself"""
        if self.gid is None:
            return False
        self.t += dt; t, m = self.t, self.m
        if t >= self.long:
            if self.hold:                                             # the title stays on the screen until something else begins
                self.gid = None
            else:
                self.stop()
            return False
        cover = self.g.world.cover_tex(self.gid); end = self.long - END; n = len(self.shots) or len(self.lines)
        if t >= end:
            if self.at != 'end':
                self.at = 'end'; self._say('')
                if self.film is not None:
                    self.pic.clearTexture(); self.film.stop(); self.film = None
                self._whole(cover, shape(cover)); self.pic.setScale(self.pic.getScale() * 0.86); self.pic.setX(-self.w * 0.27); from .devgames import price
                self.title[0].setWordwrap(self.w * 0.5 / (self.h * 0.12)); long = len(m['title']) > 15; self._names(m['title'], f"{GENRES[m['genre']][0]}  ·  {price(m['price'])}", 0.12 if long else 0.02, 0.2); self.small[1].setZ(-0.2 * self.h); self.g.sfx('chime2', 0.3)
            self._light(min(1.0, (t - end) / 0.7, 9.0 if self.hold else (self.long - t) / 0.6))
        elif self.film is not None:
            self._names('', ''); self._light(1.0)
        elif t < OPEN:
            if self.at != 'open':
                self.at = 'open'; self.pic.hide(); self._say(''); self.title[0].setWordwrap(self.w * 0.9 / (self.h * 0.12)); self._names(m['studio'], 'presents', 0.04)
            self._light(min(1.0, t / 0.7, (OPEN - t) / 0.6))
        else:
            i = min(n - 1, int((t - OPEN) / SHOT)); u = (t - OPEN - i * SHOT) / SHOT
            if self.at != i:
                self.at = i; self._names('', ''); self.pic.show()
                if self.shots:
                    p = self.shots[i]; self._whole(p, shape(p))
                else:
                    self.pic.setTexture(cover, 1); self.pic.setPos(0, -0.01, 0); self.pic.setScale(1)
                self._say(self.lines[i] if i < len(self.lines) else '')
            if not self.shots:
                x0, y0, w0, x1, y1, w1 = CUTS[i % len(CUTS)]; k = u * u * (3 - 2 * u) * 0.5 + u * 0.5; self._piece(cover, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, w0 + (w1 - w0) * k)
            self._light(min(1.0, u * SHOT / 0.5, (1 - u) * SHOT / 0.5))
        return True
