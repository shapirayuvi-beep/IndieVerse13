"""Hand-drawn style boards for the cabin walls: profile, taste, plaques and signs.
Shapes are drawn with numpy, text with Panda's own font renderer, so no extra libraries are needed."""
import math
import numpy as np
from .ahead import away, breathe
from panda3d.core import PNMImage, PNMTextMaker, Filename, LColor, TextNode, Texture, SamplerState

_FONTS = {}


def font(root, bold=True, px=40):
    key = (bold, px)
    if key not in _FONTS:
        name = 'Comfortaa-Bold.ttf' if bold else 'Comfortaa-Regular.ttf'
        tm = PNMTextMaker(Filename.fromOsSpecific(str(root / 'assets' / 'fonts' / name)), 0)
        tm.setPixelSize(px); tm.setScaleFactor(1.0); tm.setNativeAntialias(True)
        _FONTS[key] = tm
    return _FONTS[key]


class Canvas:
    def __init__(self, root, w, h, top=(0.1, 0.09, 0.2), bottom=(0.05, 0.04, 0.1)):
        self.root, self.w, self.h = root, w, h
        t = np.linspace(0, 1, h)[:, None, None]
        self.a = np.ones((h, w, 4), np.float32)
        self.a[..., :3] = np.array(top) * (1 - t) + np.array(bottom) * t
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.yy, self.xx = yy, xx
        self.texts = []
        breathe()

    def _win(self, x0, y0, x1, y1):
        x0 = max(0, int(x0) - 2); y0 = max(0, int(y0) - 2); x1 = min(self.w, int(x1) + 3); y1 = min(self.h, int(y1) + 3)
        return slice(y0, y1), slice(x0, x1)

    def _blend(self, win, mask, col, alpha=1.0):
        m = (mask * alpha)[..., None]
        reg = self.a[win[0], win[1], :3]
        self.a[win[0], win[1], :3] = reg * (1 - m) + np.array(col[:3], np.float32) * m

    def _grid(self, win):
        return self.xx[win[0], win[1]], self.yy[win[0], win[1]]

    def rrect(self, x, y, w, h, r, col, alpha=1.0):
        win = self._win(x, y, x + w, y + h); xx, yy = self._grid(win)
        cx = np.clip(xx, x + r, x + w - r); cy = np.clip(yy, y + r, y + h - r)
        d = np.hypot(xx - cx, yy - cy)
        self._blend(win, np.clip(r - d + 0.5, 0, 1), col, alpha)

    def rframe(self, x, y, w, h, r, th, col, alpha=1.0):
        band = max(r, th) + 2
        for (wx0, wy0, wx1, wy1) in ((x, y, x + w, y + band), (x, y + h - band, x + w, y + h), (x, y + band, x + band, y + h - band), (x + w - band, y + band, x + w, y + h - band)):
            win = self._win(wx0, wy0, wx1, wy1); xx, yy = self._grid(win)
            if xx.size == 0:
                continue
            cx = np.clip(xx, x + r, x + w - r); cy = np.clip(yy, y + r, y + h - r)
            d = np.hypot(xx - cx, yy - cy)
            self._blend(win, np.clip(r - d + 0.5, 0, 1) * np.clip(d - (r - th) + 0.5, 0, 1), col, alpha)

    def circle(self, cx, cy, r, col, alpha=1.0):
        win = self._win(cx - r, cy - r, cx + r, cy + r); xx, yy = self._grid(win)
        d = np.hypot(xx - cx, yy - cy)
        self._blend(win, np.clip(r - d + 0.5, 0, 1), col, alpha)

    def ring(self, cx, cy, r, th, col, alpha=1.0, frac=1.0):
        for win in self._strips(self._win(cx - r, cy - r, cx + r, cy + r)):
            xx, yy = self._grid(win)
            d = np.hypot(xx - cx, yy - cy)
            m = np.clip(r - d + 0.5, 0, 1) * np.clip(d - (r - th) + 0.5, 0, 1)
            if frac < 1.0:
                ang = (np.arctan2(xx - cx, -(yy - cy)) / math.tau) % 1.0
                m = m * (ang <= frac)
            self._blend(win, m, col, alpha)

    def _strips(self, win):
        """a big window in strips of rows, so that painting ahead of time can stop between them"""
        ys, xs = win
        for y in range(ys.start, ys.stop, 96):
            breathe()
            yield slice(y, min(y + 96, ys.stop)), xs

    def glow(self, cx, cy, r, col, alpha=0.5):
        for win in self._strips(self._win(cx - r, cy - r, cx + r, cy + r)):
            xx, yy = self._grid(win)
            d = np.hypot(xx - cx, yy - cy)
            self._blend(win, np.clip(1 - d / r, 0, 1) ** 2, col, alpha)

    def star(self, cx, cy, r, col, alpha=1.0):
        win = self._win(cx - r, cy - r, cx + r, cy + r); xx, yy = self._grid(win)
        ang = np.arctan2(yy - cy, xx - cx)
        d = np.hypot(xx - cx, yy - cy)
        rr = r * (0.5 + 0.5 * (np.cos(5 * ang + math.pi / 2) * 0.5 + 0.5))
        self._blend(win, np.clip(rr - d + 0.5, 0, 1), col, alpha)

    def check(self, cx, cy, s, col):
        for t in np.linspace(0, 1, 30):
            if t < 0.35:
                px, py = cx - s * 0.5 + t / 0.35 * s * 0.35, cy + t / 0.35 * s * 0.35
            else:
                k = (t - 0.35) / 0.65
                px, py = cx - s * 0.15 + k * s * 0.65, cy + s * 0.35 - k * s * 0.75
            self.circle(px, py, s * 0.09, col)

    def text(self, s, x, y, px=40, col=(0.97, 0.94, 0.88), bold=True, align='left'):
        self.texts.append((s, int(x), int(y), px, col, bold, align))

    def texture(self, name='board'):
        def paint():
            t = Texture(name); t.setup2dTexture(self.w, self.h, Texture.T_unsigned_byte, Texture.F_rgba)
            t.setRamImage((np.clip(self.a, 0, 1)[::-1] * 255).astype(np.uint8)[..., [2, 1, 0, 3]].tobytes()); return t
        tex = away(paint)
        if self.texts:
            pnm = PNMImage(); tex.store(pnm)
            for s, x, y, px, col, bold, align in self.texts:
                tm = font(self.root, bold, px)
                while align == 'center' and px > 12 and tm.calcWidth(s) > 0.93 * self.w:      # words wider than the board: smaller letters
                    px = max(12, int(px * 0.92)); tm = font(self.root, bold, px)
                tm.setFg(LColor(col[0], col[1], col[2], 1))
                tm.setAlign({'left': TextNode.A_left, 'center': TextNode.A_center, 'right': TextNode.A_right}[align])
                tm.generateInto(s, pnm, x, y); breathe()
            tex.load(pnm)
        tex.setMinfilter(SamplerState.FT_linear_mipmap_linear); tex.setMagfilter(SamplerState.FT_linear); tex.setAnisotropicDegree(4)
        return tex


TIER_COL = {'Bronze': (0.85, 0.55, 0.3), 'Silver': (0.82, 0.86, 0.92), 'Gold': (1.0, 0.82, 0.35), 'Platinum': (0.7, 0.95, 1.0)}
GOLD = (1.0, 0.83, 0.45)
CREAM = (0.97, 0.94, 0.88)


def _ground(root, w, h, old, **kw):
    """what a board is painted on: wood, brass or paper in the new look, the flat colours `old` without it"""
    from . import assets3d, woodwork
    return (woodwork.ground(root, w, h, **kw), True) if assets3d.on() else (Canvas(root, w, h, *old), False)


def profile_board(root, d):
    """d: tier, points, next (name, need) or None, stats [(label, value)], quests [(text, prog, goal, pts, done, claimed)]"""
    W, H = 1280, 800
    c, new = _ground(root, W, H, ((0.12, 0.1, 0.24), (0.05, 0.04, 0.12)), rim=16, plate=74)
    for i in range(0 if new else 90):  # little stars
        rng = np.random.default_rng(i)
        c.circle(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.8, 2.2), (1, 1, 1), rng.uniform(0.2, 0.7))
    if not new:
        c.glow(260, 300, 420, (0.5, 0.35, 0.9), 0.35); c.glow(1100, 120, 360, (1.0, 0.6, 0.3), 0.18); c.rframe(14, 14, W - 28, H - 28, 34, 8, GOLD)
    c.text('TRAVELER PROFILE', W / 2, 92, 54, GOLD, align='center')
    c.rrect(W / 2 - 150, 112, 300, 4, 2, GOLD, 0.7)
    # medallion
    tc = TIER_COL[d['tier']]
    cx, cy = 255, 360
    c.glow(cx, cy, 230, tc, 0.45)
    c.circle(cx, cy, 150, tuple(x * 0.45 for x in tc))
    c.circle(cx, cy, 128, tc)
    c.ring(cx, cy, 150, 10, GOLD)
    nxt = d['next']
    frac = 1.0 if not nxt else max(0.02, 1 - nxt[1] / max(1, nxt[2]))
    c.ring(cx, cy, 178, 12, (1, 1, 1), 0.15)
    c.ring(cx, cy, 178, 12, GOLD, 1.0, frac)
    c.star(cx, cy - 12, 70, (1, 1, 1), 0.9)
    c.text(d['tier'].upper(), cx, cy + 92, 40, (0.1, 0.08, 0.15), align='center')
    c.text(f"{d['points']:,} points", cx, cy + 250, 46, CREAM, align='center')
    c.text(f"{nxt[1]:,} to {nxt[0]}" if nxt else 'Top rank reached', cx, cy + 300, 30, GOLD, False, align='center')
    # stats tiles
    x0, y0 = 500, 160
    for i, (lab, val) in enumerate(d['stats']):
        x = x0 + (i % 2) * 380; y = y0 + (i // 2) * 128
        c.rrect(x, y, 350, 108, 22, (1, 1, 1), 0.07)
        c.rframe(x, y, 350, 108, 22, 2, GOLD, 0.45)
        c.text(str(val), x + 26, y + 72, 58, GOLD)
        c.text(lab, x + 112, y + 66, 28, CREAM, False)
    # quests
    c.text('Quests', x0, 470, 38, CREAM)
    for i, (text, prog, goal, pts, done, claimed) in enumerate(d['quests'][:4]):
        y = 500 + i * 66
        c.rrect(x0, y, 730, 56, 16, (1, 1, 1), 0.06)
        if done:
            c.circle(x0 + 30, y + 28, 18, (0.4, 0.85, 0.5)); c.check(x0 + 30, y + 30, 22, (0.05, 0.15, 0.08))
        else:
            c.ring(x0 + 30, y + 28, 18, 3, CREAM, 0.6)
        c.text(text, x0 + 62, y + 37, 25, CREAM, False)
        c.rrect(x0 + 545, y + 22, 110, 12, 6, (1, 1, 1), 0.15)
        c.rrect(x0 + 545, y + 22, max(12, 110 * min(1, prog / goal)), 12, 6, (0.4, 0.85, 0.5) if done else GOLD)
        c.text(f'+{pts}', x0 + 712, y + 38, 26, GOLD, align='right')
    return c.texture('profile')


def taste_board(root, taste, genres, cols):
    W, H = 900, 640
    c, new = _ground(root, W, H, ((0.95, 0.9, 0.8), (0.88, 0.8, 0.68)), kind='paper')
    if not new:
        c.rframe(10, 10, W - 20, H - 20, 26, 7, (0.55, 0.36, 0.2))
    c.text('YOUR TASTE', W / 2, 84, 50, (0.35, 0.2, 0.12), align='center')
    c.text('Swipe in Game Match on Lumen and this map learns', W / 2, 124, 24, (0.45, 0.32, 0.22), False, align='center')
    for i, k in enumerate(genres):
        y = 170 + i * 72
        v = max(0.0, min(6.0, taste.get(k, 0)))
        col = cols[k]
        c.text(genres[k][0], 60, y + 36, 32, (0.3, 0.18, 0.1))
        c.rrect(300, y + 12, 520, 32, 16, (0.3, 0.2, 0.12), 0.15)
        c.rrect(300, y + 12, 32 + 488 * v / 6, 32, 16, tuple(x * 0.85 for x in col))
        for s in range(int(round(v))):
            c.star(300 + 40 + s * 34, y + 28, 11, (1, 1, 1), 0.9)
    return c.texture('taste')


def plaque(root, title, sub='', w=512, h=160, wood=True, col=None):
    if wood:
        c, new = _ground(root, w, h, ((0.5, 0.32, 0.18), (0.38, 0.23, 0.12)), rim=8, plate=34)
        if not new:
            c.rframe(6, 6, w - 12, h - 12, 18, 5, GOLD)
        tc = CREAM
    else:
        c, new = _ground(root, w, h, ((0.12, 0.1, 0.22), (0.06, 0.05, 0.12)), rim=8, seed=5)
        if not new:
            c.rframe(6, 6, w - 12, h - 12, 18, 4, col or GOLD)
        tc = col or GOLD
    if sub:
        c.text(title, w / 2, h * 0.48, int(h * 0.3), tc, align='center')
        c.text(sub, w / 2, h * 0.8, int(h * 0.17), CREAM if wood else (0.93, 0.88, 0.8), False, align='center')
    else:
        c.text(title, w / 2, h * 0.64, int(h * 0.4), tc, align='center')
    return c.texture('plaque')


def rank_strip(root, tier, points, nxt):
    """a wide strip: rank medallion, points and the bar to the next rank"""
    W, H = 1500, 190
    c, new = _ground(root, W, H, ((0.16, 0.12, 0.3), (0.08, 0.06, 0.16)), rim=8, plate=38)
    tc = TIER_COL[tier]
    c.glow(100, H / 2, 200, tc, 0.5)
    c.circle(100, H / 2, 64, tuple(x * 0.45 for x in tc)); c.circle(100, H / 2, 54, tc); c.ring(100, H / 2, 66, 6, GOLD)
    c.star(100, H / 2 - 2, 30, (1, 1, 1), 0.9)
    c.text(tier.upper() + ' SUPPORTER', 200, 84, 40, GOLD)
    c.text(f"{points:,} points", 200, 136, 34, CREAM, False)
    frac = 1.0 if not nxt else max(0.02, 1 - nxt[1] / max(1, nxt[2]))
    c.rrect(760, 72, 680, 30, 15, (1, 1, 1), 0.12)
    c.rrect(760, 72, 30 + 650 * frac, 30, 15, tc)
    c.rrect(772, 76, max(10, 640 * frac), 9, 4, (1, 1, 1), 0.35)
    c.text(f"{nxt[1]:,} points to {nxt[0]}" if nxt else 'Top rank reached', 1440, 144, 32, CREAM, False, align='right')
    if new:
        return c.texture('rank')
    c.rframe(2, 2, W - 4, H - 4, 30, 3, GOLD, 0.7)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx = np.clip(xx, 30, W - 30); cy = np.clip(yy, 30, H - 30)
    c.a[..., 3] = np.clip(30 - np.hypot(xx - cx, yy - cy) + 0.5, 0, 1)
    return c.texture('rank')
