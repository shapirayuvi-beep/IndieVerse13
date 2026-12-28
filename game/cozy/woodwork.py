"""The look of menus and boards from stage R10 on: dark stained wood, brass that has been touched a lot, paper and engraved lines. Everything is painted here in
code, so it adds nothing to the download. ui.Skin and boards.py ask for it; without the new models (COZY_ART) they keep their older look."""
import functools
import math
import numpy as np
from .ahead import away, breathe
from .boards import Canvas

BRASS = (0.80, 0.60, 0.31); WALNUT = ((0.205, 0.128, 0.086), (0.105, 0.064, 0.047)); PAPER = ((0.90, 0.83, 0.68), (0.80, 0.70, 0.53)); INK = (0.17, 0.10, 0.07)
_LIGHT = np.array([-0.45, -0.75]) / math.hypot(0.45, 0.75)          # from the upper left; rows grow downward


def _smooth(rng, h, w, ch, cw):
    """soft noise: a small random picture stretched to h by w"""
    a = rng.random((ch + 2, cw + 2)).astype(np.float32); y = np.linspace(0, ch, h, dtype=np.float32); x = np.linspace(0, cw, w, dtype=np.float32); i, j = y.astype(int), x.astype(int); fy, fx = y - i, x - j; fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    r = a[:, j] * (1 - fx) + a[:, j + 1] * fx; return r[i] * (1 - fy)[:, None] + r[i + 1] * fy[:, None]


@functools.lru_cache(maxsize=8)
def _grain(w, h, seed):
    """0..1: planks' long fibres, a few wide rings, now and then a knot"""
    rng = np.random.default_rng(seed); k = max(1.0, h / 90.0); bend = _smooth(rng, h, w, max(2, int(h / 140)), max(2, int(w / 420))) * 5.0; y = np.arange(h, dtype=np.float32)[:, None] / 13.0 + bend; breathe()
    rings = 0.5 + 0.5 * np.sin(y * 1.55 + 2.2 * np.sin(y * 0.37)); fibre = _smooth(rng, h, w, int(h / 2.2), max(3, int(w / 150))); breathe(); fine = _smooth(rng, h, w, int(h / 1.3), max(3, int(w / 60))); breathe()
    return np.clip(0.40 * rings + 0.38 * fibre + 0.22 * fine, 0, 1).astype(np.float32)


def wood(a, tones=WALNUT, seed=1, planks=0):
    """fill the picture with stained wood; planks: how many boards lie one above the other"""
    h, w = a.shape[:2]; g = _grain(w, h, seed)[..., None]; a[..., :3] = np.array(tones[1], np.float32) * (1 - g) + np.array(tones[0], np.float32) * g
    if planks > 1:
        rng = np.random.default_rng(seed + 50); y = np.arange(h, dtype=np.float32); step = h / planks
        for i in range(planks):
            s = slice(int(i * step), int((i + 1) * step)); a[s, :, :3] *= rng.uniform(0.88, 1.10); a[s, :, :3] = np.roll(a[s, :, :3], int(rng.integers(w)), axis=1)
        d = np.abs((y + step / 2) % step - step / 2); a[..., :3] *= (1 - 0.62 * np.exp(-(d / 1.7) ** 2))[:, None, None]; a[..., :3] += (0.030 * np.exp(-(((y % step) - 4.0) / 1.5) ** 2))[:, None, None]
    breathe()


def paper(a, seed=2):
    """fill the picture with old paper: fibres, stains, darker toward the edges"""
    h, w = a.shape[:2]; rng = np.random.default_rng(seed); t = _smooth(rng, h, w, max(2, h // 60), max(2, w // 60)) * 0.55 + _smooth(rng, h, w, max(3, h // 5), max(3, w // 7)) * 0.25 + rng.random((h, w)).astype(np.float32) * 0.20
    x, y = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :], np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]; e = np.exp(-np.minimum(x, y) / (0.05 * min(w, h) + 3)); t = np.clip(t * 0.8 + 0.15 - 0.55 * e, 0, 1)[..., None]
    a[..., :3] = np.array(PAPER[1], np.float32) * (1 - t) + np.array(PAPER[0], np.float32) * t; breathe()


def inside(w, h, x, y, ww, hh, r):
    """how far each dot is from the edge of a rounded box: negative inside. Also the way out of it"""
    X = np.abs(np.arange(w, dtype=np.float32)[None, :] + 0.5 - x - ww / 2) - ww / 2 + r; Y = np.abs(np.arange(h, dtype=np.float32)[:, None] + 0.5 - y - hh / 2) - hh / 2 + r
    px, py = np.maximum(X, 0), np.maximum(Y, 0); d = np.hypot(px, py); corner = d > 0; side = X > Y
    nx = np.where(corner, px / np.maximum(d, 1e-6), side) * np.sign(np.arange(w) + 0.5 - x - ww / 2)[None, :]; ny = np.where(corner, py / np.maximum(d, 1e-6), ~side) * np.sign(np.arange(h) + 0.5 - y - hh / 2)[:, None]
    breathe(); return d + np.minimum(np.maximum(X, Y), 0) - r, nx.astype(np.float32), ny.astype(np.float32)


def _over(a, m, col):
    m = m[..., None]; a[..., :3] = a[..., :3] * (1 - m) + col * m


def moulding(a, shape, at, th, metal=BRASS, seed=3, k=1.0):
    """a round brass rod along the edge `shape`, its outer side at depth `at`, th wide"""
    d, nx, ny = shape; t = (-d - at) / th; m = np.clip((0.5 - np.abs(t - 0.5)) * th + 0.5, 0, 1)
    if m.max() <= 0:
        return
    p = np.clip(1 - 2 * t, -1, 1); lit = (nx * _LIGHT[0] + ny * _LIGHT[1]) * p * 0.95 + np.sqrt(np.maximum(0, 1 - p * p)) * 0.55; h, w = d.shape; rub = _smooth(np.random.default_rng(seed), h, w, max(2, h // 26), max(2, w // 26)); breathe()
    v = (0.40 + 0.62 * np.clip(lit, -0.4, 1.2) + 0.16 * (rub - 0.5))[..., None]; c = np.array(metal, np.float32) * v * 1.25 * k + np.array((1.0, 0.90, 0.66), np.float32) * (np.clip(lit - 0.72, 0, 1)[..., None] ** 1.5) * 1.1 * k
    shade = np.clip(1 - np.abs(-d - at - th - 3.0) / 5.0, 0, 1) * 0.42; _over(a, shade * (-d > at + th * 0.9), np.zeros(3, np.float32)); _over(a, m, c); breathe()


def engraved(a, shape, at, th=1.4, col=BRASS, alpha=0.55):
    """a thin cut line, dark on one side and catching light on the other"""
    d = -shape[0] - at; _over(a, np.clip(th - np.abs(d) + 0.5, 0, 1) * alpha, np.array(col, np.float32)); _over(a, np.clip(1.2 - np.abs(d + th + 0.8), 0, 1) * 0.5, np.zeros(3, np.float32))


def screw(c, x, y, r, turn, metal=BRASS):
    """a brass screw head with its slot"""
    win = c._win(x - r - 3, y - r - 3, x + r + 3, y + r + 3); xx, yy = c._grid(win); dx, dy = xx - x, yy - y; d = np.hypot(dx, dy); c._blend(win, np.clip(r + 2.5 - d, 0, 1) * 0.55, (0, 0, 0))
    lit = 0.62 + 0.42 * (dx * _LIGHT[0] + dy * _LIGHT[1]) / r; m = np.clip(r - d + 0.5, 0, 1)[..., None]; a = c.a[win[0], win[1], :3]; col = np.array(metal, np.float32) * lit[..., None] * 1.25; c.a[win[0], win[1], :3] = a * (1 - m) + col * m
    s = np.abs(dx * math.sin(turn) - dy * math.cos(turn)); c._blend(win, np.clip(r * 0.16 + 0.8 - s, 0, 1) * (d < r * 0.82), (0.16, 0.10, 0.06), 0.9)


def corners(c, x, y, w, h, size, seed=0):
    """brass plates over the four corners of a frame: a quarter leaf with an engraved edge and two screws"""
    for i, (sx, sy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
        cx, cy = x + sx * w, y + sy * h; win = c._win(cx - size - 2, cy - size - 2, cx + size + 2, cy + size + 2); xx, yy = c._grid(win); u, v = (xx - cx) * (1 - 2 * sx), (yy - cy) * (1 - 2 * sy)
        d = np.maximum(np.maximum(-u, -v), np.hypot(np.maximum(u, 0), np.maximum(v, 0)) - size * (0.80 + 0.12 * np.cos(4 * np.arctan2(np.maximum(v, 0), np.maximum(u, 0) + 1e-3)))); m = np.clip(-d + 0.5, 0, 1); c._blend(win, np.clip(4 - d, 0, 1) * (d > 0) * (u > 0) * (v > 0), (0, 0, 0), 0.45)
        rng = np.random.default_rng(seed + i); rub = _smooth(rng, *u.shape, 5, 5); lit = 0.86 + 0.28 * (rub - 0.5) - 0.16 * (yy - cy + size) / (2 * size); edge = np.clip(1 - np.abs(-d - 1.6) / 1.8, 0, 1) * 0.42
        reg = c.a[win[0], win[1], :3]; col = np.array(BRASS, np.float32) * lit[..., None] + edge[..., None] * np.array((0.5, 0.42, 0.28), np.float32); m = m[..., None]; c.a[win[0], win[1], :3] = reg * (1 - m) + col * m; c._blend(win, np.clip(1.1 - np.abs(-d - size * 0.11), 0, 1) * (m[..., 0] > 0.5), (0.24, 0.15, 0.07), 0.8)
        for a, b in ((0.24, 0.52), (0.52, 0.24)):
            screw(c, cx + (1 - 2 * sx) * size * a, cy + (1 - 2 * sy) * size * b, max(2.6, size * 0.085), rng.uniform(0, 3))


def board(w, h, r, th, seed=1, tones=WALNUT, planks=0, plate=0, well=0.0, glow=None, out=2):
    """a wooden board with a brass rim, ready to be written on: (Canvas, the distance picture). well: how much darker the middle is, so words read well"""
    c = Canvas(None, w, h); wood(c.a, tones, seed, planks); sh = inside(w, h, out, out, w - 2 * out, h - 2 * out, r)
    if well:
        c.a[..., :3] *= (1 - well * np.clip((-sh[0] - th) / (0.12 * min(w, h) + 8), 0, 1))[..., None]
    if glow:
        c.glow(*glow)
    moulding(c.a, sh, 0, th, seed=seed); engraved(c.a, sh, th * 2.3, max(0.9, th * 0.13))
    if plate:
        corners(c, out + th * 0.15, out + th * 0.15, w - 2 * out - th * 0.3, h - 2 * out - th * 0.3, plate, seed)
    c.a[..., 3] = np.clip(0.5 - sh[0], 0, 1); return c, sh


# ------------------------------------------------------------------ the pictures of ui.Skin
def skin(Skin, tex):
    """a Skin whose plates are wood, brass and paper. The same names and sizes, so no page has to know. tex turns an array into a texture"""
    class Wooden(Skin):
        paper = True

        def whole(self):
            """the tallest board, painted once; every page's board is cut out of it, so opening a page of a new size never has to wait"""
            return self.get('whole', lambda: board(1160, 820, 25, 12, seed=4, planks=7, plate=55, well=0.42, out=3)[0].a)

        def panel(self, W, H):
            def make():
                a = self.whole(); h = min(len(a), int(1160 * H / W)); up = h // 2; dn = h - up; f = min(24, up // 3); b = np.concatenate([a[:up], a[-dn:]])
                if h < len(a):                                    # the two halves melt into each other over a few rows
                    k = np.linspace(0, 1, f, dtype=np.float32)[:, None, None]; b[up - f:up] = a[up - f:up] * (1 - k) + a[len(a) - dn - f:len(a) - dn] * k
                return tex(b, 'panel')
            return self.get(('panel', round(W, 3), round(H, 3)), make)

        def ahead(self):
            """the plates most pages share, painted before anybody opens one"""
            from .ui import ACCENTS
            self.whole(); self.label(); self.rule(); self.halo((1.0, 1.0, 1.0)); [self.pill(k) for k in ('gold', 'gold_hi', 'glass', 'glass_hi', 'off', 'done')]; self.pill('glass', 1200, 150); self.pill('glass', 1200, 300); self.pill('glass', 1200, 96); self.pill('gold', 1200, 96)      # the strips of the halls and of the match
            for acc in ACCENTS.values():
                self.card(acc); [self.icon(k, acc) for k in ('done', 'todo', 'orb')]

        def plate(self, W, H, accent=(0.62, 0.45, 1.0)):
            def make():
                k = 520; w, h = int(W * k), int(H * k); c, sh = board(w, h, 15, 7, seed=6, planks=max(1, int(h / 110)), plate=30 if min(w, h) > 130 else 0, well=0.38); return tex(c.a, 'plate')
            return self.get(('plate', round(W, 2), round(H, 2)), make)

        def label(self, w=1000, h=130):
            """a strip of paper under a page's title, held by two brass nails"""
            def make():
                c = Canvas(None, w, h); paper(c.a, 5); rng = np.random.default_rng(8); up, dn = _smooth(rng, 1, w, 1, 40)[0] * 7 + 2, _smooth(rng, 1, w, 1, 46)[0] * 7 + 2; y, x = np.arange(h)[:, None], np.arange(w)[None, :]; side = _smooth(rng, 1, h, 1, 9)[0][:, None] * 8 + 2
                m = np.clip(np.minimum(np.minimum(y - up, h - 1 - dn - y), np.minimum(x - side, w - 1 - side[::-1] - x)) + 0.5, 0, 1); c.a[..., :3] *= (0.80 + 0.20 * np.clip(np.minimum(y - up, h - dn - y) / 9, 0, 1))[..., None]
                for t in (up + 13, h - 14 - dn):
                    c.a[..., :3] *= (1 - 0.34 * np.clip(1.3 - np.abs(y - t), 0, 1) * (x > 40) * (x < w - 40))[..., None]
                for q in (28, w - 28):
                    screw(c, q, h / 2, 8, 0.7 + q)
                c.a[..., 3] = m; return tex(c.a, 'label')
            return self.get(('label', w, h), make)

        def haze(self):
            t = Skin.haze(self); return t

        def rule(self):
            """an engraved line with a small brass star in the middle"""
            def make():
                w, h = 1024, 32; xx = np.abs(np.linspace(-1, 1, w))[None, :]; y = np.arange(h)[:, None] - h / 2 + 0.5; a = np.clip((1 - xx) * 4, 0, 1); img = np.zeros((h, w, 4), np.float32)
                up, dn = np.clip(1.5 - np.abs(y + 1.2), 0, 1) * a, np.clip(1.5 - np.abs(y - 1.4), 0, 1) * a; img[..., :3] = np.where((up > dn)[..., None], (0.04, 0.02, 0.015), np.array(BRASS) * 1.05); img[..., 3] = np.maximum(up * 0.9, dn * 0.85)
                u = np.arange(w)[None, :] - w / 2 + 0.5; d = np.sqrt(np.abs(u)) + np.sqrt(np.abs(y)); m = np.clip((3.9 - d) * 2.0, 0, 1) * 1.0; lit = 0.85 + 0.35 * np.sign(-u * 0.5 - y); img[..., :3] = img[..., :3] * (1 - m[..., None]) + np.array(BRASS) * lit[..., None] * 1.15 * m[..., None]
                img[..., 3] = np.maximum(img[..., 3], m); return tex(img, 'rule')
            return self.get('rule', make)

        def keycap(self):
            def make():
                s = 96; c, sh = board(s, s, 20, 7, seed=9, well=0.25, out=3); c.a[..., 3] *= 0.97; return tex(c.a, 'keycap')
            return self.get('keycap', make)

        def shade(self):
            def make():
                img = np.zeros((4, 256, 4), np.float32); img[..., :3] = (0.045, 0.026, 0.020); t = np.linspace(0, 1, 256); img[..., 3] = 1 - t * t * (3 - 2 * t); return tex(img, 'shade')
            return self.get('shade', make)

        def card(self, accent, w=900, h=120):
            """a slat that lies on the panel; a ribbon of the page's colour is tucked under its left end"""
            def make():
                c = Canvas(None, w, h); wood(c.a, ((0.330, 0.212, 0.138), (0.200, 0.122, 0.082)), 12); sh = inside(w, h, 3, 3, w - 6, h - 6, 10); d = -sh[0]; lit = sh[1] * _LIGHT[0] + sh[2] * _LIGHT[1]
                c.a[..., :3] *= (1 + 0.55 * lit * np.clip(1 - d / 5, 0, 1))[..., None]; engraved(c.a, sh, 10, 0.9, alpha=0.42); rib = tuple(0.72 * v + 0.10 * b for v, b in zip(accent, BRASS)); c.rrect(20, -6, 16, h + 12, 1, rib, 0.92); c.rrect(20, -6, 3, h + 12, 1, (0, 0, 0), 0.22); c.rrect(33, -6, 3, h + 12, 1, (1, 1, 1), 0.12)
                screw(c, w - 15, 15, 4.4, 0.6); screw(c, w - 15, h - 15, 4.4, 2.0); c.a[..., 3] = np.clip(0.5 - sh[0], 0, 1); return tex(c.a, 'card')
            return self.get(('card', accent, w, h), make)

        def pill(self, kind, w=420, h=110):
            def make():
                hi = kind.endswith('_hi'); r = min(h * 0.30, 30); c = Canvas(None, w, h); sh = inside(w, h, 3, 3, w - 6, h - 6, r); y = np.linspace(0, 1, h, dtype=np.float32)[:, None]; rng = np.random.default_rng(len(kind))
                if kind.startswith('gold'):                       # polished brass, brushed along its length
                    v = 1.10 - 0.42 * y + 0.10 * np.exp(-((y - 0.26) / 0.10) ** 2) + 0.12 * (_smooth(rng, h, w, h // 2, 6) - 0.5) + 0.10 * (_smooth(rng, h, w, 3, 6) - 0.5); c.a[..., :3] = np.array((0.96, 0.75, 0.40) if not hi else (1.0, 0.85, 0.52), np.float32) * v[..., None]
                    moulding(c.a, sh, 0, 6, k=1.05 if hi else 0.92); engraved(c.a, sh, 11, 0.9, (0.42, 0.27, 0.12), 0.75)
                elif kind.startswith('glass'):                    # dark wood with a brass rim
                    wood(c.a, ((0.40, 0.255, 0.165), (0.25, 0.155, 0.105)) if hi else ((0.300, 0.190, 0.125), (0.180, 0.112, 0.078)), 15); moulding(c.a, sh, 0, 6 if h < 130 else 7, k=1.1 if hi else 0.88)
                elif kind == 'done':                              # copper that has gone green
                    c.a[..., :3] = np.array((0.20, 0.37, 0.30), np.float32) * (0.80 + 0.45 * _smooth(rng, h, w, 6, 18))[..., None]; moulding(c.a, sh, 0, 5, (0.36, 0.55, 0.43), k=0.9)
                else:                                             # plain iron
                    c.a[..., :3] = np.array((0.225, 0.205, 0.20), np.float32) * (0.85 + 0.3 * _smooth(rng, h, w, 6, 18))[..., None]; moulding(c.a, sh, 0, 5, (0.42, 0.39, 0.37), k=0.8)
                c.a[..., 3] = np.clip(0.5 - sh[0], 0, 1); return tex(c.a, 'pill')
            return self.get(('pill', kind, w, h), make)

        def icon(self, kind, accent=(0.62, 0.45, 1.0)):
            """a brass medal with enamel in the page's colour"""
            def make():
                s = 128; c = Canvas(None, s, s); sh = inside(s, s, 14, 14, 100, 100, 50); c.a[..., :3] = 0; en = (0.22, 0.46, 0.33) if kind == 'done' else tuple(0.55 * v + 0.05 for v in accent)
                rr = np.hypot(c.xx - 52, c.yy - 46) / 70; c.a[..., :3] = np.array(en, np.float32) * (1.28 - 0.62 * np.clip(rr, 0, 1.3))[..., None]; moulding(c.a, sh, 0, 11); a = np.clip(0.5 - sh[0], 0, 1)
                if kind == 'done':
                    c.check(64, 66, 46, (0.95, 0.90, 0.76))
                elif kind == 'todo':
                    c.star(64, 64, 27, (0.98, 0.88, 0.62))
                else:
                    c.circle(64, 64, 9, (0.98, 0.88, 0.62), 0.9); c.ring(64, 64, 22, 2, (0.98, 0.88, 0.62), 0.6)
                c.a[..., 3] = np.maximum(a, np.clip(1 - np.hypot(c.xx - 66, c.yy - 70) / 60, 0, 1) * 0.5); return tex(c.a, 'icon')
            return self.get(('icon', kind, accent), make)

        def gamecard(self, col):
            """a sheet of paper with room for the picture and the name, pinned by a brass nail"""
            def make():
                w, h = 300, 470; c = Canvas(None, w, h); paper(c.a, 7); sh = inside(w, h, 5, 5, w - 10, h - 10, 8); c.a[..., :3] *= (1 - 0.30 * np.exp(np.minimum(sh[0], 0) / 5.0))[..., None]; engraved(c.a, sh, 9, 0.8, tuple(0.45 * v + 0.12 for v in col), 0.75)
                c.rrect(16, h - 26, w - 32, 7, 2, tuple(0.62 * v + 0.08 for v in col), 0.80); c.a[..., 3] = np.clip(0.5 - sh[0], 0, 1); return tex(c.a, 'gamecard')
            return self.get(('gamecard', col), make)

        def star(self, on=True):
            def make():
                s = 64; c = Canvas(None, s, s, (0, 0, 0), (0, 0, 0)); c.star(33, 34, 29, (0.12, 0.07, 0.04)); c.star(32, 32, 27, (0.93, 0.68, 0.28) if on else (0.62, 0.52, 0.40)); c.star(31, 30, 17, (1.0, 0.86, 0.52) if on else (0.70, 0.60, 0.47), 0.7); c.a[..., 3] = np.clip(c.a[..., :3].max(axis=2) * 9, 0, 1); return tex(c.a, 'star')
            return self.get(('star', on), make)
    return Wooden


# ------------------------------------------------------------------ boards inside the world (boards.py)
def ground(root, w, h, kind='wood', rim=9, plate=0, seed=3):
    """a canvas to write a board on: framed dark wood, or a pinned sheet of paper"""
    c = Canvas(root, w, h); c.a = away(_bare, w, h, kind, rim, plate, seed).copy(); return c


@functools.lru_cache(maxsize=10)
def _bare(w, h, kind, rim, plate, seed):
    """the board before anything is written on it. A town has dozens of one size, so it is painted once, on a helper thread while the game goes on"""
    if kind == 'paper':
        c = Canvas(None, w, h); paper(c.a, seed); sh = inside(w, h, 0, 0, w, h, 4); c.a[..., :3] *= (1 - 0.35 * np.exp(np.minimum(sh[0], 0) / 9.0))[..., None]; engraved(c.a, sh, 20, 1.4, (0.36, 0.22, 0.12), 0.7)
        for x in (26, w - 26):
            for y in (26, h - 26):
                screw(c, x, y, 10, x + y)
    else:
        c, _ = board(w, h, 10, rim, seed=seed, planks=max(1, int(h / 170)), plate=plate, well=0.36, out=0); c.a[..., 3] = 1.0
    return c.a
