"""The round minimap in the top-right corner and the big galaxy map (key B).

Both show the sun, every planet's orbit, every planet with its name, and a golden arrow for where you are and which
way you face. The big map also lists each planet's title and building, and you can click a planet to fly there."""
import math
import numpy as np
from panda3d.core import Filename, Texture, TextureStage, TransparencyAttrib, TextNode, getModelPath
from direct.interval.IntervalGlobal import LerpColorScaleInterval
from direct.gui.DirectGui import DirectFrame, DirectButton, OnscreenText, OnscreenImage, DGG
from . import assets3d, boards, woodwork
from .ahead import away
from .data import PLANETS, HALLS, CITY_NAMES, c as hexc
from .home import g_root

SPAN = 520.0          # world units from the sun to the map's rim
FILL = 0.84           # share of the radius the planets may use
GOLD = (1.0, 0.82, 0.42)
PIC = 2.6             # half the height of a world's picture on the big map, as a share of the plain disc it replaces
PLACE = {'hearth': 'Your cabin', 'lumen': 'Game Match and the Gems cave', 'bazaar': HALLS['shop'][0]}


def _place(p):
    return CITY_NAMES[p['genre']] if p.get('genre') else PLACE.get(p['id'], '')


NUDGE = {'tessera': -14, 'bazaar': 26}      # these two hang close together: their pictures move apart a little (big map pixels)


def _picture(pid):
    """a world with its landmark on top (tools/render_worlds.py) as rows from the top, or None when the picture is missing"""
    try:
        t = Texture()
        if not t.read(Filename(getModelPath().findFile(f'assets/map/{pid}.png'))):
            raise FileNotFoundError(f'assets/map/{pid}.png')
        w, h = t.getXSize(), t.getYSize()
        return np.frombuffer(t.getRamImageAs('RGBA'), np.uint8).reshape(h, w, 4)[::-1].astype(np.float32) / 255
    except Exception as e:
        print('map picture missing:', pid, e)
        return None


def _stamp(c, img, cx, cy, half):
    """draw a picture into a canvas, each pixel the average of the pixels it covers"""
    n = int(round(half * 2)); h = img.shape[0]
    pre = np.dstack([img[..., :3] * img[..., 3:], img[..., 3]])
    s = np.zeros((h + 1, h + 1, 4)); s[1:, 1:] = pre.cumsum(0).cumsum(1)
    e = np.linspace(0, h, n + 1); i = np.clip(e.astype(int), 0, h - 1); f = (e - i)[:, None, None]
    s = s[i] * (1 - f) + s[i + 1] * f
    f = f.reshape(1, -1, 1); s = s[:, i] * (1 - f) + s[:, i + 1] * f
    out = (s[1:, 1:] - s[:-1, 1:] - s[1:, :-1] + s[:-1, :-1]) / (h / n) ** 2
    x0, y0 = int(round(cx - half)), int(round(cy - half))
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(c.w, x0 + n), min(c.h, y0 + n)
    out = out[ya - y0:yb - y0, xa - x0:xb - x0]
    reg = c.a[ya:yb, xa:xb, :3]
    c.a[ya:yb, xa:xb, :3] = reg * (1 - out[..., 3:]) + out[..., :3]


def _uv(x, y):
    """world x, y to -1..1 on the map (y forward is up on the map)"""
    k = FILL / SPAN
    return x * k, y * k


def _brass_rim(c, s, round_):
    """the map's edge in the new look: a brass ring (or frame) with an engraved line and four screws"""
    N = c.a.shape[0]; sh = woodwork.inside(N, N, 0, 0, N, N, N / 2 if round_ else 18 * s); woodwork.moulding(c.a, sh, 0, 17 * s if round_ else 11 * s, seed=11); woodwork.engraved(c.a, sh, 23 * s if round_ else 15 * s, 1.0 * s)
    for k in range(4):
        a = k * math.pi / 2 + (0 if round_ else math.pi / 4); r = N / 2 - 8.5 * s if round_ else (N / 2 - 15 * s) * math.sqrt(2); woodwork.screw(c, N / 2 + math.sin(a) * r, N / 2 - math.cos(a) * r, (6.5 if round_ else 4.5) * s, a + 0.6)
    c.a[..., 3] = np.clip(0.5 - sh[0], 0, 1)


def _map_texture(root, N, big):
    return away(_map_canvas, root, N, big).texture('bigmap' if big else 'minimap')


def _map_canvas(root, N, big):
    """the map with its words still waiting; touches no letters and no scene, so a helper thread may paint it"""
    new = assets3d.on(); c = boards.Canvas(root, N, N, *(((0.055, 0.075, 0.125), (0.025, 0.032, 0.062)) if new else ((0.09, 0.07, 0.2), (0.03, 0.03, 0.09))))
    R = N / 2.0; cx = cy = R
    s = N / 512.0
    rng = np.random.default_rng(9)
    if new:                       # an old star chart: engraved rings and lines from the middle
        for k in range(1, 7):
            c.ring(cx, cy, R * k / 7, 0.7 * s, woodwork.BRASS, 0.13)
        ang = np.arctan2(c.yy + 0.5 - cy, c.xx + 0.5 - cx); far = np.hypot(c.xx + 0.5 - cx, c.yy + 0.5 - cy); st = math.pi / 12; m = np.clip(1.0 * s - np.abs((ang + st / 2) % st - st / 2) * far, 0, 1) * (far > R * 0.16) * 0.14; c.a[..., :3] = c.a[..., :3] * (1 - m[..., None]) + np.array(woodwork.BRASS) * m[..., None]
    c.glow(cx - R * 0.45, cy + R * 0.25, R * 0.7, (0.5, 0.3, 0.85), 0.12 if new else 0.28)
    c.glow(cx + R * 0.5, cy - R * 0.4, R * 0.55, (0.2, 0.55, 0.85), 0.22)
    c.glow(cx + R * 0.1, cy + R * 0.6, R * 0.45, (0.85, 0.35, 0.55), 0.16)
    for _ in range(int(160 * s)):
        x, y = rng.uniform(0, N, 2)
        c.circle(x, y, rng.uniform(0.5, 1.3) * s, (1, 1, 1), rng.uniform(0.25, 0.8))
    for p in PLANETS:   # each planet's orbit around the sun
        u, v = _uv(p['pos'][0], p['pos'][1])
        c.ring(cx, cy, math.hypot(u, v) * R, max(1.0, 1.2 * s), (0.90, 0.72, 0.42) if new else (0.75, 0.7, 1.0), 0.42 if new else 0.2)
    c.glow(cx, cy, R * 0.2, (1.0, 0.75, 0.35), 0.85)
    c.circle(cx, cy, R * 0.04, (1.0, 0.93, 0.62))
    if big:
        c.text('Sun', int(cx), int(cy + R * 0.04 + 30 * s), int(15 * s), (1.0, 0.9, 0.6), True, 'center')
    for p in PLANETS:
        u, v = _uv(p['pos'][0], p['pos'][1])
        px, py = cx + u * R, cy - v * R
        col = hexc(p['atmo']); body = hexc(p['ground'][1]) if 'ground' in p else col
        r = R * (0.05 if big else 0.062) * (p['radius'] / 30.0)
        pic = _picture(p['id'])
        if pic is not None:                # the world itself, named by the landmark on top
            half = R * 0.05 * PIC if big else R * 0.19
            if big:
                py += NUDGE.get(p['id'], 0)
            c.glow(px, py, half * 1.15, col, 0.55)
            _stamp(c, pic, px, py - (half * 0.12 if big else 0), half)
            if big:
                c.text(p['name'], int(px), int(py + half + 10 * s), int(16 * s), (0.98, 0.95, 0.9), True, 'center')
                c.text(p['title'], int(px), int(py + half + 24 * s), int(11 * s), col, True, 'center')
            continue
        c.glow(px, py, r * 3.0, col, 0.6)
        c.circle(px, py, r, body)
        c.circle(px - r * 0.3, py - r * 0.3, r * 0.45, (1, 1, 1), 0.25)
        c.ring(px, py, r + 1.5 * s, 2.2 * s, col, 0.95)
        if big:
            c.text(p['name'], int(px), int(py + r + 22 * s), int(17 * s), (0.98, 0.95, 0.9), True, 'center')
            c.text(p['title'], int(px), int(py + r + 36 * s), int(11 * s), col, True, 'center')
            c.text(_place(p), int(px), int(py + r + 48 * s), int(9 * s), (0.84, 0.77, 0.67), False, 'center')
        else:
            c.text(p['name'], int(px), int(py + r + 26 * s), int(26 * s), (0.98, 0.95, 0.9), True, 'center')
    if new:
        _brass_rim(c, s, True); return c
    c.ring(cx, cy, R - 2 * s, 7 * s, GOLD, 0.95)
    c.ring(cx, cy, R - 11 * s, 1.5 * s, (1, 1, 1), 0.3)
    for k in range(4):   # little compass ticks on the rim
        a = k * math.pi / 2
        c.circle(cx + math.sin(a) * (R - 16 * s), cy - math.cos(a) * (R - 16 * s), 4 * s, GOLD)
    d = np.hypot(c.xx + 0.5 - cx, c.yy + 0.5 - cy)
    c.a[..., 3] = np.clip(R - d, 0, 1)
    return c


def _arrow_texture(root):
    N = 128
    c = boards.Canvas(root, N, N, (0, 0, 0), (0, 0, 0))
    xx, yy = c.xx + 0.5, c.yy + 0.5
    # the arrow is not convex at the notch, so build it from two halves
    def half(sgn, sc):
        a = (64, 64 - 52 * sc); b = (64 + sgn * 40 * sc, 64 + 44 * sc); m = (64, 64 + 22 * sc)
        def edge(p, q):
            return (q[0] - p[0]) * (yy - p[1]) - (q[1] - p[1]) * (xx - p[0])
        e1, e2, e3 = edge(a, b), edge(b, m), edge(m, a)
        return ((e1 >= 0) & (e2 >= 0) & (e3 >= 0)) | ((e1 <= 0) & (e2 <= 0) & (e3 <= 0))
    outer = half(1, 1.12) | half(-1, 1.12)
    inner = half(1, 0.9) | half(-1, 0.9)
    c.a[..., :3] = 1.0
    c.a[..., 3] = 0.0
    c.a[outer, :3] = (0.13, 0.08, 0.06); c.a[outer, 3] = 1.0
    c.a[inner, :3] = GOLD; c.a[inner, 3] = 1.0
    return c.texture('maparrow')


def _dot_texture(root):
    N = 64
    c = boards.Canvas(root, N, N, (0, 0, 0), (0, 0, 0))
    d = np.hypot(c.xx + 0.5 - 32, c.yy + 0.5 - 32)
    c.a[..., :3] = GOLD
    c.a[..., 3] = np.clip(30 - d, 0, 1) * np.clip(d - 24, 0, 1) + np.clip(14 - d, 0, 1)
    return c.texture('mapring')


def _shade(c, k):
    return tuple(min(1.0, x * k) for x in c)


def hall_region(hall, which):
    """the square of the city that a map shows: 'city' for the small one, 'town' for the big one"""
    c = hall.town
    x0, y0, x1, y1 = c.full if c.big is not None else (-c.W / 2, c.y0 - 4, c.W / 2, c.y0 + c.D)
    if c.big is not None and which == 'city':
        return ((x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2)
    return ((x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2 * {'town': 1.16}.get(which, 1.03))


def _shapes(cv, kind, f, P, k, col):
    """what only a grown city has on its map: streets that bend, houses at any angle (k: dots for a metre)"""
    if kind == 'way':
        pts = [P(*q) for q in f[1]]; w = max(1.0, f[2] * k / 2); xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        win = cv._win(min(xs) - w, min(ys) - w, max(xs) + w, max(ys) + w); xx, yy = cv._grid(win); d = np.full(xx.shape, 1e9, np.float32)
        for p, q in zip(pts, pts[1:]):
            ex, ey = q[0] - p[0], q[1] - p[1]; t = np.clip(((xx - p[0]) * ex + (yy - p[1]) * ey) / max(1e-6, ex * ex + ey * ey), 0, 1); d = np.minimum(d, np.hypot(xx - p[0] - t * ex, yy - p[1] - t * ey))
        cv._blend(win, np.clip(w - d + 0.5, 0, 1), col)
    else:
        _, x, y, w, d, face, _ = f; px, py = P(x, y); a = math.radians(face); hw, hd = w * k / 2, d * k / 2; r = hw + hd; win = cv._win(px - r, py - r, px + r, py + r); xx, yy = cv._grid(win); dx, dy = xx + 0.5 - px, py - yy - 0.5
        u, v = np.abs(dx * math.cos(a) + dy * math.sin(a)), np.abs(dy * math.cos(a) - dx * math.sin(a)); cv._blend(win, np.clip(hw - u + 0.5, 0, 1) * np.clip(hd - v + 0.5, 0, 1), col)


def _rim_texture():
    """the brass ring alone, with nothing inside: under it the map of a grown city slides along with you"""
    c = boards.Canvas(g_root(), 512, 512); _brass_rim(c, 1.0, True); d = np.hypot(c.xx + 0.5 - 256, c.yy + 0.5 - 256); c.a[..., 3] *= np.clip(d - 236, 0, 1); return c.texture('maprim')


def _round_card(parent):
    """a round piece of a picture, two units wide"""
    from panda3d.core import Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter
    vd = GeomVertexData('disc', GeomVertexFormat.getV3t2(), Geom.UHStatic); v, t = GeomVertexWriter(vd, 'vertex'), GeomVertexWriter(vd, 'texcoord'); g = GeomTriangles(Geom.UHStatic); n = 64
    for i in range(n + 1):
        x, z = (0, 0) if i == n else (math.cos(i / n * math.tau), math.sin(i / n * math.tau)); v.addData3(x, 0, z); t.addData2(x, z)
    for i in range(n):
        g.addVertices(n, i, (i + 1) % n)
    q = Geom(vd); q.addPrimitive(g); gn = GeomNode('disc'); gn.addGeom(q); return parent.attachNewNode(gn)


def hall_texture(hall, region, N, round_):
    """a top-down plan of a city: streets, blocks, houses, parks, water, and the house you can go into"""
    cx, cy, E = region
    c = hall.town
    I = c.info
    cv = boards.Canvas(g_root(), N, N, tuple(0.6 * a + 0.12 * b for a, b in zip((0.15, 0.11, 0.3), I['edge'])), tuple(0.6 * a + 0.06 * b for a, b in zip((0.08, 0.06, 0.18), I['edge'])))
    s = N / 512.0

    def P(x, y):
        return N / 2 + (x - cx) / E * N / 2, N / 2 - (y - cy) / E * N / 2

    def rect(x0, y0, x1, y1, col, a=1.0, r=1.5):
        (px0, py1), (px1, py0) = P(x0, y0), P(x1, y1)
        w, h = px1 - px0, py1 - py0
        if w < 0.5 or h < 0.5:
            return
        cv.rrect(px0, py0, w, h, min(r * s, w / 2.01, h / 2.01), col, a)
    # the city
    big = c.big; full = c.full; rect(full[0], full[1] - 2, full[2], full[3], _shade(I['ground'], 0.85 if big is None else 0.62)); k = N / 2 / E
    for f in c.map:
        kind = f[0]
        if kind == 'street':
            rect(*f[1:5], _shade(I['street'], 1.05))
        elif kind == 'way':
            _shapes(cv, kind, f, P, k, _shade(I['street'], 1.05))
        elif kind == 'river':
            rect(*f[1:5], (0.22, 0.44, 0.52), r=0)
        elif kind == 'block':
            rect(*f[1:5], _shade(I['block'], 0.9), r=2.5)
        elif kind == 'park':
            rect(*f[1:5], (0.36, 0.6, 0.32) if hall.genre != 'puzzle' else (0.15, 0.3, 0.32), r=3)
        elif kind == 'plaza':
            rect(*f[1:5], _shade(I['street'], 1.2), r=4)
        elif kind == 'water':
            (px0, py1), (px1, py0) = P(f[1], f[2]), P(f[3], f[4])
            cv.circle((px0 + px1) / 2, (py0 + py1) / 2, min(px1 - px0, py1 - py0) / 2, (0.4, 0.62, 0.85))
    for f in c.map:
        if f[0] == 'bld':
            rect(f[1], f[2], f[3], f[4], _shade(f[5], 0.85), r=0.8)
        elif f[0] == 'turned':
            _shapes(cv, 'turned', f, P, k, _shade(f[6], 0.85))
    for (x0, y0, x1, y1) in c.rects:
        if (x1 - x0 > 60 or y1 - y0 > 60) and (big is None or min(abs(x0 - full[0]), abs(x1 - full[2]), abs(y0 - full[1]), abs(y1 - full[3])) < 3):
            rect(x0, y0, x1, y1, _shade(I['edge'], 1.3))
    for (key, title, x, y) in c.boards:
        px, py = P(x, y); cv.circle(px, py, 7 * s, (1.0, 0.85, 0.4)); cv.circle(px, py, 4 * s, (0.2, 0.14, 0.1))
    if c.places:
        nm, x, y = c.places[1] if len(c.places) > 1 else c.places[0]
        px, py = P(x, y + 18)
        cv.star(px, py, 12 * s, (1.0, 0.85, 0.45))
    if hall.door is not None:                         # the house with the mini-game: a lit door
        px, py = P(hall.door.x, hall.door.y); q = 6 * s
        cv.rrect(px - q, py - q, 2 * q, 2 * q, 2 * s, (0.2, 0.14, 0.1), 1.0); cv.rrect(px - q * 0.6, py - q * 0.6, 1.2 * q, 1.2 * q, 1.5 * s, (1.0, 0.72, 0.4), 1.0)
    plates = []                                       # where words are already: x, y, width, height
    if big is not None:                               # every place you can go into is a lit door
        for d in big.doors.values():
            px, py = P(d['x'], d['y']); q = 5.5 * s if N >= 1024 and not round_ else 7.0; cv.rrect(px - q, py - q, 2 * q, 2 * q, 0.4 * q, (0.2, 0.14, 0.1)); cv.rrect(px - q * 0.6, py - q * 0.6, 1.2 * q, 1.2 * q, 0.3 * q, (1.0, 0.72, 0.4))
        if not round_ or N >= 1024:
            for d in big.p.DISTRICTS:
                b = d['box']; px, py = P((b[0] + b[2]) / 2, c.y0 + b[1] + (b[3] - b[1]) * 0.5); wide = (b[2] - b[0]) * k; words = d['name'].upper(); ph = min(15 * s, wide / max(1, len(words)) / 0.62); lines = [words]
                if wide < 200 * s:
                    w = words.split(' '); m = (len(w) + 1) // 2; lines = [' '.join(w[:m]), ' '.join(w[m:])]; ph = 11 * s
                w = max(map(len, lines)) * ph * 0.68 + ph; h = len(lines) * ph * 1.35 + ph * 0.3
                if not round_ and d['key'] != 'square':
                    cv.rrect(px - w / 2, py - h / 2, w, h, 4 * s, (0.09, 0.055, 0.045), 0.66); plates.append((px, py, w, h))
                    for i, q in enumerate(lines):
                        cv.text(q, int(px), int(py - h / 2 + ph * (1.15 + 1.35 * i)), int(ph), (1.0, 0.84, 0.5), True, 'center')
    if N >= 1024 and not round_:
        # names on small dark plates: inside the frame, clear of the marks and of each other
        ph = (13 if big is None else 9.5) * s; h = ph * 1.5; taken = plates
        for (nm, x, y) in ([] if big is not None else list(c.places)) + ([(d['name'], d['x'], d['y']) for d in big.doors.values()] if big is not None else []) + ([(hall.name, hall.door.x, hall.door.y)] if hall.door is not None else []):
            px, py = P(x, y)
            if not (0 < px < N and 0 < py < N):
                continue
            w = len(nm) * ph * 0.58 + ph
            px = min(max(px, w / 2 + 12 * s), N - w / 2 - 12 * s); my = py; g_ = (13 if big is None else 8) * s + h / 2          # above its mark, else below it, else a step further each time
            for dy in [q * (g_ + j * (h + 1) / 2) for j in range(14) for q in (-1, 1)]:
                py = min(max(my + dy, h / 2 + 10 * s), N - h / 2 - 10 * s)
                if not any(abs(t[0] - px) < (t[2] + w) / 2 + 1 and abs(t[1] - py) < (t[3] + h) / 2 + 1 for t in taken):
                    break
            taken.append((px, py, w, h))
            cv.rrect(px - w / 2, py - h / 2, w, h, h * 0.35, (0.10, 0.06, 0.045), 0.86)
            cv.text(nm, int(px), int(py + ph * 0.33), int(ph), (0.98, 0.95, 0.9), True, 'center')
    if big is not None and round_:
        pass                                          # its rim is a picture of its own
    elif assets3d.on():
        _brass_rim(cv, s, round_)
    elif round_:
        R = N / 2.0
        cv.ring(R, R, R - 2 * s, 7 * s, GOLD, 0.95)
        d = np.hypot(cv.xx + 0.5 - R, cv.yy + 0.5 - R)
        cv.a[..., 3] = np.clip(R - d, 0, 1)
    else:
        cv.rframe(0, 0, N, N, 18 * s, 2.6 * s, GOLD, 0.95); cv.rframe(5 * s, 5 * s, N - 10 * s, N - 10 * s, 14 * s, 1 * s, GOLD, 0.4)
        xx, yy = cv.xx + 0.5, cv.yy + 0.5
        r = 18 * s
        qx = np.clip(xx, r, N - r); qy = np.clip(yy, r, N - r)
        cv.a[..., 3] = np.clip(r - np.hypot(xx - qx, yy - qy) + 0.5, 0, 1)
    return cv.texture('hallmap')


class MiniMap:
    R = 0.2   # minimap radius on screen

    def __init__(self, game):
        g = self.g = game
        self.tex = _map_texture(g_root(), 512, False)
        self.arrow_tex = _arrow_texture(g_root())
        self.ring_tex = _dot_texture(g_root())
        self._big_tex = None
        R = self.R
        f = self.frame = DirectFrame(parent=g.a2dTopRight, frameColor=(0, 0, 0, 0), pos=(-0.06 - R, 0, -0.25 - R))
        self.disc = OnscreenImage(image=self.tex, parent=f, scale=R)
        self.disc.setTransparency(TransparencyAttrib.M_alpha)
        self.slide = None                                # the sliding map of a grown city, made when it is first needed
        self.pulse = OnscreenImage(image=self.ring_tex, parent=f, scale=0.03)
        self.pulse.setTransparency(TransparencyAttrib.M_alpha)
        self.arrow = OnscreenImage(image=self.arrow_tex, parent=f, scale=0.028)
        self.arrow.setTransparency(TransparencyAttrib.M_alpha)
        self.where = OnscreenText('', parent=f, pos=(0, -R - 0.045), scale=0.03, fg=(0.97, 0.94, 0.88, 1), font=g.ui.font,
                                  shadow=(0, 0, 0, 0.8), wordwrap=15, mayChange=True)
        self.btn = g.ui._btn(f, 'B   Big map', self.toggle_big, (0, 0, -R - 0.1), primary=False, scale=0.028)
        self.big = None
        self.big_hall = None
        self.t = 0.0
        self.ctx = None          # None = the galaxy, else (hall, 'city')
        self._htex = {}
        self.marks = []
        for i in range(6):
            m = OnscreenImage(image=self.ring_tex, parent=f, scale=0.016); m.setTransparency(TransparencyAttrib.M_alpha); m.hide()
            self.marks.append(m)
        self.arrow.reparentTo(f)

    WINDOW = 78.0            # metres from the middle of the small map to its rim in a grown city

    def _sliding(self, tex):
        """show a map that moves under the brass ring, or (None) the still one"""
        if tex is None:
            if self.slide is not None:
                [n.hide() for n in self.slide]
            self.disc.show(); return
        if self.slide is None:
            n = _round_card(self.frame); n.setScale(self.R * 0.95); rim = OnscreenImage(image=_rim_texture(), parent=self.frame, scale=self.R); rim.setTransparency(TransparencyAttrib.M_alpha); self.slide = (n, rim)
            for m in (*self.marks, self.pulse, self.arrow):
                m.reparentTo(self.frame)
        self.slide[0].setTexture(tex, 1); [n.show() for n in self.slide]; self.disc.hide()

    def _hall(self):
        g = self.g
        ins = g.inside
        if g.mode == 'home' and ins is not None and getattr(ins, 'city', None) is not None:
            return ins
        return None

    def _htx(self, hall, which, N, round_):
        key = (hall.genre, which, N)
        if key not in self._htex:
            self._htex[key] = (hall_texture(hall, hall_region(hall, which), N, round_), hall_region(hall, which))
        return self._htex[key]

    def hall_loc(self, hall, region):
        g = self.g
        p = hall.player()
        cx, cy, E = region
        fwd = g.camera.getQuat(g.render).getForward()
        h = math.degrees(math.atan2(fwd.x, fwd.y))
        c = hall.town
        line = f"{c.name}  ·  {len(c.found())} of {len(c.shrines)} games found"
        if c.big is not None:
            d = c.big.district(p.x, p.y); line = f"{d['name'] if d else c.name}  ·  {len(c.found())} of {len(c.shrines)} games found"
        return (p.x - cx) / E, (p.y - cy) / E, h, line

    # ------------------------------------------------------------ where you are
    def _planet_of(self, pid):
        return next(p for p in PLANETS if p['id'] == pid)

    def locate(self):
        """(x, y, heading in degrees or None, line of text) or None when there is nothing to show"""
        g = self.g
        mode = g.mode
        if mode == 'home':
            ins = g.inside
            if ins is None or ins is g.home:
                p = self._planet_of('hearth'); return p['pos'][0], p['pos'][1], None, 'Inside your cabin on Hearth'
            if getattr(ins, 'genre', None) == 'shop':
                p = self._planet_of('bazaar')
            else:
                p = next(x for x in PLANETS if x.get('genre') == ins.genre)
            if getattr(ins, 'key', None) is not None:          # a shop or a house in a grown city
                return p['pos'][0], p['pos'][1], None, f"Inside {ins.name}  ·  {CITY_NAMES[ins.genre]}"
            return p['pos'][0], p['pos'][1], None, f"Inside {HALLS[ins.genre][0]}" + (f" in {CITY_NAMES[ins.genre]}" if ins.genre in CITY_NAMES else '')
        if mode == 'stage':
            p = self._planet_of('lumen'); return p['pos'][0], p['pos'][1], None, 'On Lumen  ·  Discovery'
        if mode in ('foot', 'ship', 'auto'):
            node = g.body if mode == 'foot' else g.ship
            pos = node.getPos(g.render)
            fwd = g.camera.getQuat(g.render).getForward()
            h = math.degrees(math.atan2(fwd.x, fwd.y)) if abs(fwd.x) + abs(fwd.y) > 0.05 else None
            pl = g.world.planet_at(pos)
            if mode == 'auto' and g.auto:
                line = f"Autopilot to {g.auto['target'].d['name']}"
            elif pl is not None:
                line = f"On {pl.d['name']}  ·  {pl.d['title']}" if mode == 'foot' or g.ship_landed else f"Flying near {pl.d['name']}"
            else:
                near = min(g.world.planets, key=lambda q: (q.center - pos).length())
                line = f"In space  ·  nearest: {near.d['name']}"
            return pos.x, pos.y, h, line
        return None

    def _put(self, img_arrow, img_ring, R, loc, uv=False):
        x, y, h, _ = loc
        u, v = (x, y) if uv else _uv(x, y)
        d = math.hypot(u, v)
        if d > 0.97:   # keep the marker on the rim when you fly far out
            u, v = u / d * 0.97, v / d * 0.97
        img_arrow.setPos(u * R, 0, v * R); img_ring.setPos(u * R, 0, v * R)
        if h is None:
            img_arrow.hide()
        else:
            img_arrow.show(); img_arrow.setR(h)

    # ------------------------------------------------------------ every frame
    def update(self, dt):
        g = self.g
        self.t += dt
        if self.big is not None and g.ui.panel is not self.big:
            self.big = None
        hall = self._hall()
        region = None
        if hall is not None:
            which = 'city'
            grown = hall.town.big is not None
            tex, region = self._htx(hall, which, 1024 if grown else 512, True)
            if self.ctx != (hall, which):
                self._sliding(tex if grown else None)
                if not grown:
                    self.disc.setTexture(tex, 1)
                self.ctx = (hall, which)
            if grown:                                     # a window of the map round you
                q = hall.player(); cx, cy, E = region; w = self.WINDOW; self.slide[0].setTexScale(TextureStage.getDefault(), w / E / 2); self.slide[0].setTexOffset(TextureStage.getDefault(), 0.5 + (q.x - cx) / E / 2, 0.5 + (q.y - cy) / E / 2); region = (q.x, q.y, w)
            loc = self.hall_loc(hall, region); uv = True
        else:
            if self.ctx is not None:
                self._sliding(None); self.disc.setTexture(self.tex, 1); self.ctx = None
            loc = self.locate() if g.mode != 'title' else None; uv = False
        show = loc is not None and not g.ui.open and g.mode not in ('stage', 'intro')   # the Lumen halls fill the screen
        if show:
            self.frame.show()
            self._put(self.arrow, self.pulse, self.R, loc, uv)
            self.pulse.setScale(0.022 + 0.008 * math.sin(self.t * 4))
            if self.where.getText() != loc[3]:
                self.where.setText(loc[3])
                w, two = self.where.textNode.getWidth() * 0.03, self.where.textNode.getNumRows() > 1
                self.where.setX(min(0.0, self.R + 0.03 - w / 2))      # a long name stays inside the window
                self.btn.setZ(-self.R - (0.135 if two else 0.1))
            self._marks(self.marks, hall, region, self.R, 0.016)
        else:
            self.frame.hide()
        if self.big is not None:
            if self.big_hall is not None and hall is self.big_hall:
                bl = self.hall_loc(hall, self.big_region)
                self._put(self.big_arrow, self.big_pulse, self.big_R, bl, True)
                self._marks(self.big_marks, hall, self.big_region, self.big_R, 0.03)
                self.big_where.setText('You are here:  ' + (bl[3] if hall.town.big is None else bl[3].split('  ·  ')[0]))
            elif loc is not None and self.big_hall is None:
                self._put(self.big_arrow, self.big_pulse, self.big_R, loc)
                self.big_where.setText('You are here:  ' + loc[3])
            self.big_pulse.setScale(0.04 + 0.014 * math.sin(self.t * 4))

    def _marks(self, marks, hall, region, R, sc):
        """the hidden games on the map: a gold ring until you find one, then a green one"""
        if hall is None or region is None:
            for m in marks:
                m.hide()
            return
        cx, cy, E = region
        found = self.g.save.d.get('found_games', [])
        sh = hall.town.shrines
        for i, m in enumerate(marks):
            if i >= len(sh):
                m.hide(); continue
            u, v = (sh[i]['x'] - cx) / E, (sh[i]['y'] - cy) / E
            if math.hypot(u, v) > 0.97 and R < 0.5:
                m.hide(); continue
            m.show(); m.setPos(u * R, 0, v * R)
            if sh[i]['gid'] in found:
                m.setColorScale(0.45, 1.0, 0.55, 1); m.setScale(sc)
            else:
                m.setColorScale(1, 1, 1, 1); m.setScale(sc * (1.0 + 0.25 * math.sin(self.t * 5 + i)))

    # ------------------------------------------------------------ the big map
    def _paint_big(self):
        if self._big_tex is None:
            self._big_tex = _map_texture(g_root(), 1024, True)

    def toggle_big(self):
        g = self.g
        if g.mode in ('title', 'veil'):
            return
        if self.big is not None and g.ui.panel is self.big:
            g.ui.close(); self.big = None
            return
        g.ui.close(); g.ui.drop_tip()
        self.big_hall = None
        hall = self._hall()
        if hall is not None:
            return self._open_big_hall(hall)
        self._paint_big()
        ar = g.getAspectRatio()
        f = self.big = DirectFrame(parent=g.aspect2d, frameColor=(0.03, 0.018, 0.012, 0.82), frameSize=(-ar, ar, -1, 1), state=DGG.NORMAL)
        f.setTransparency(TransparencyAttrib.M_alpha)
        R = self.big_R = 0.9
        mx = -0.42 if ar > 1.5 else -0.25
        m = self.big_map = DirectFrame(parent=f, frameColor=(0, 0, 0, 0), pos=(mx, 0, -0.02))
        img = OnscreenImage(image=self._big_tex, parent=m, scale=R); img.setTransparency(TransparencyAttrib.M_alpha)
        here = g.world.planet_at(g.ship.getPos(g.render))
        self.world_buttons = {}
        for p in PLANETS:   # a button over every planet: click to fly there
            u, v = _uv(p['pos'][0], p['pos'][1])
            r = R * 0.05 * PIC
            bt = DirectButton(parent=m, frameColor=((1, 1, 1, 0), (1, 1, 1, 0.25), (1, 0.85, 0.45, 0.22), (1, 1, 1, 0)),
                         frameSize=(-r, r, -r * 1.3, r * 1.1), pos=(u * R, 0, v * R - NUDGE.get(p['id'], 0) / 512 * R), relief=DGG.FLAT, text='',
                         command=self._go, extraArgs=[p['id']])
            self.world_buttons[p['id']] = bt
            bt.bind(DGG.ENTER, lambda e, q=p: self._show_world(q)); bt.bind(DGG.EXIT, lambda e: self._show_world(None))
        self.big_pulse = OnscreenImage(image=self.ring_tex, parent=m, scale=0.045); self.big_pulse.setTransparency(TransparencyAttrib.M_alpha)
        self.big_arrow = OnscreenImage(image=self.arrow_tex, parent=m, scale=0.045); self.big_arrow.setTransparency(TransparencyAttrib.M_alpha)
        # the side panel: what the map shows and how to use it
        sx = mx + R + 0.1
        side = DirectFrame(parent=f, frameColor=(1, 1, 1, 1), frameTexture=g.ui.skin.plate(0.78, 1.24),
                           frameSize=(0, 0.78, -0.62, 0.62), pos=(sx, 0, 0), relief=DGG.FLAT)
        side.setTransparency(TransparencyAttrib.M_alpha)
        OnscreenText('GALAXY MAP', parent=side, pos=(0.39, 0.52), scale=0.055, fg=GOLD + (1,), font=g.ui.font)
        self.big_where = OnscreenText('', parent=side, pos=(0.06, 0.42), scale=0.032, fg=(0.97, 0.94, 0.88, 1), font=g.ui.font,
                                      align=TextNode.A_left, wordwrap=21, mayChange=True)
        rows = [('arrow', 'You. The arrow points the way you face.'),
                ('sun', 'The sun, in the middle of everything.'),
                ('orbit', 'Thin rings are the planets\' orbits.'),
                ('click', 'Click a planet and your ship flies you there (R locks a target in flight, J flies to it).'),
                ('key', 'B or Esc closes the map. Tab opens the star list.')]
        y = 0.27; rows_np = []
        for kind, text in rows:
            if kind == 'arrow':
                ic = OnscreenImage(image=self.arrow_tex, parent=side, pos=(0.09, 0, y + 0.01), scale=0.03)
            elif kind == 'sun':
                ic = OnscreenImage(image=self.ring_tex, parent=side, pos=(0.09, 0, y + 0.01), scale=0.026); ic.setColorScale(1, 0.85, 0.5, 1)
            else:
                ic = OnscreenImage(image=g.ui.skin.icon('orb', GOLD), parent=side, pos=(0.09, 0, y + 0.01), scale=0.022)
            ic.setTransparency(TransparencyAttrib.M_alpha)
            tx = OnscreenText(text, parent=side, pos=(0.15, y), scale=0.03, fg=(0.93, 0.88, 0.80, 1), font=g.ui.font_r if hasattr(g.ui, 'font_r') else g.ui.font,
                              align=TextNode.A_left, wordwrap=20)
            rows_np += [ic, tx]
            y -= 0.12
        self.side = side; self.world_card = None
        self.help = side.attachNewNode('help')
        for n in rows_np:
            n.reparentTo(self.help)
        g.ui._btn(side, 'Planet films', lambda: (self.toggle_big(), g.films_panel()), (0.39, 0, -0.4), primary=False, scale=0.032)
        g.ui._btn(side, 'Close map  (B)', self.toggle_big, (0.39, 0, -0.52), primary=True, scale=0.034)
        g.ui.panel = f; g.ui.dim = None
        f.setColorScale(1, 1, 1, 0); LerpColorScaleInterval(f, 0.2, (1, 1, 1, 1), blendType='easeOut').start()
        g._set_mouse(False); g.ui.hud_visible(False)
        self.update(0.0)

    def _show_world(self, p):
        """pointing at a world on the map shows it large in the side panel: its landmark, its building and what it is about"""
        if self.big is None or self.side.isEmpty():
            return
        if self.world_card is not None:
            self.world_card.destroy(); self.world_card = None
        if p is None:
            self.help.show(); return
        g = self.g
        fr = g.ui.font_r if hasattr(g.ui, 'font_r') else g.ui.font
        self.help.hide()
        w = self.world_card = DirectFrame(parent=self.side, frameColor=(0, 0, 0, 0), frameSize=(0, 0.78, -0.33, 0.36))
        try:
            im = OnscreenImage(image=f"assets/map/{p['id']}.png", parent=w, pos=(0.39, 0, 0.15), scale=0.215); im.setTransparency(TransparencyAttrib.M_alpha)
        except Exception:
            pass                                    # no picture: the words still tell which world it is
        OnscreenText(p['name'], parent=w, pos=(0.39, -0.1), scale=0.045, fg=(0.98, 0.95, 0.9, 1), font=g.ui.font)
        OnscreenText(f"{p['title']}  ·  {_place(p)}", parent=w, pos=(0.39, -0.145), scale=0.03, fg=tuple(hexc(p['atmo'])) + (1,), font=g.ui.font, wordwrap=23)
        OnscreenText(p['blurb'], parent=w, pos=(0.39, -0.215), scale=0.03, fg=(0.93, 0.88, 0.80, 1), font=fr, wordwrap=23)
        OnscreenText('Click to fly there', parent=w, pos=(0.39, -0.32), scale=0.03, fg=GOLD + (1,), font=g.ui.font)

    def _open_big_hall(self, hall):
        g = self.g
        hall.need_city()
        c = hall.town
        ar = g.getAspectRatio()
        f = self.big = DirectFrame(parent=g.aspect2d, frameColor=(0.03, 0.018, 0.012, 0.84), frameSize=(-ar, ar, -1, 1), state=DGG.NORMAL)
        f.setTransparency(TransparencyAttrib.M_alpha)
        tex, region = self._htx(hall, 'town', 1024, False)
        S = self.big_R = 0.9
        self.big_region = region; self.big_hall = hall
        mx = -0.5 if ar > 1.5 else -0.3
        m = DirectFrame(parent=f, frameColor=(0, 0, 0, 0), pos=(mx, 0, -0.03))
        img = OnscreenImage(image=tex, parent=m, scale=S); img.setTransparency(TransparencyAttrib.M_alpha)
        self.big_marks = []
        for i in range(len(c.shrines)):
            mk = OnscreenImage(image=self.ring_tex, parent=m, scale=0.03); mk.setTransparency(TransparencyAttrib.M_alpha)
            self.big_marks.append(mk)
        if c.big is not None:
            for nm, x, yy in c.big.met_at(g.save.d.get('met', [])):
                u, v = (x - region[0]) / region[2] * S, (yy - region[1]) / region[2] * S; dot = OnscreenImage(image=self.ring_tex, parent=m, pos=(u, 0, v), scale=0.011); dot.setTransparency(TransparencyAttrib.M_alpha); dot.setColorScale(0.75, 0.95, 1.0, 1)
        self.big_pulse = OnscreenImage(image=self.ring_tex, parent=m, scale=0.045); self.big_pulse.setTransparency(TransparencyAttrib.M_alpha)
        self.big_arrow = OnscreenImage(image=self.arrow_tex, parent=m, scale=0.04); self.big_arrow.setTransparency(TransparencyAttrib.M_alpha)
        sx = mx + S + 0.08
        side = DirectFrame(parent=f, frameColor=(1, 1, 1, 1), frameTexture=g.ui.skin.plate(0.86, 1.8),
                           frameSize=(0, 0.86, -0.9, 0.9), pos=(sx, 0, -0.03), relief=DGG.FLAT)
        side.setTransparency(TransparencyAttrib.M_alpha)
        fr = g.ui.font_r if hasattr(g.ui, 'font_r') else g.ui.font
        OnscreenText(c.name.upper(), parent=side, pos=(0.43, 0.8), scale=0.05, fg=GOLD + (1,), font=g.ui.font)
        self.big_where = OnscreenText('', parent=side, pos=(0.05, 0.71), scale=0.03, fg=(0.97, 0.94, 0.88, 1), font=g.ui.font,
                                      align=TextNode.A_left, wordwrap=27, mayChange=True)
        found = g.save.d.get('found_games', [])
        OnscreenText(f'HIDDEN GAMES  ·  {len(c.found())} of {len(c.shrines)} found', parent=side, pos=(0.05, 0.6), scale=0.03, fg=GOLD + (1,),
                     font=g.ui.font, align=TextNode.A_left)
        y = 0.53
        for sh in c.shrines:
            ok = sh['gid'] in found
            ic = OnscreenImage(image=g.ui.skin.icon('done' if ok else 'todo', GOLD), parent=side, pos=(0.08, 0, y + 0.01), scale=0.02)
            ic.setTransparency(TransparencyAttrib.M_alpha)
            OnscreenText(f"{sh['name']}  at {sh['title']}" if ok else f"A hidden game near {sh['title']}", parent=side, pos=(0.13, y),
                         scale=0.03, fg=(0.93, 0.88, 0.80, 1), font=fr, align=TextNode.A_left, wordwrap=24)
            y -= 0.07
        OnscreenText('Gold rings are games you have not found.', parent=side, pos=(0.05, y), scale=0.03,
                     fg=(0.80, 0.73, 0.64, 1), font=fr, align=TextNode.A_left, wordwrap=36)
        y -= 0.08
        OnscreenText('CHALLENGES', parent=side, pos=(0.05, y), scale=0.03, fg=GOLD + (1,), font=g.ui.font, align=TextNode.A_left)
        y -= 0.065
        bests = g.save.d.get('mg_best', {})
        for key, title, bx_, by_ in c.boards:
            b = bests.get(f'{key}-{hall.genre}')
            tail = f'  ·  best {int(b // 60)}:{int(b % 60):02d}' if b else ''
            OnscreenText(f'{title}{tail}  (the yellow dot)', parent=side, pos=(0.08, y), scale=0.03, fg=(0.93, 0.88, 0.80, 1), font=fr,
                         align=TextNode.A_left, wordwrap=30)
            y -= 0.07
        y -= 0.05
        OnscreenText('TRAVEL TO', parent=side, pos=(0.05, y), scale=0.03, fg=GOLD + (1,), font=g.ui.font, align=TextNode.A_left)
        y -= 0.075
        if c.big is not None:
            met, folk = g.save.d.get('met', []), c.big.names(); seen = g.save.d.get('districts', []); been = g.save.d.get('been_in', []); n = len(c.big.doors) + 1
            y += 0.085; OnscreenText(f'{len([q for q in folk if q in met])} of {len(folk)} people met  ·  {min(n, len([k for k in been if k in c.big.doors or k == "tea"]))} of {n} places visited', parent=side, pos=(0.05, y + 0.055), scale=0.03, fg=GOLD + (1,), font=g.ui.font, align=TextNode.A_left)
            y -= 0.075
        dests = [(nm, x, yy) for (nm, x, yy) in c.places[:7]] if c.big is None else [(d['name'], d['at'][0], c.y0 + d['at'][1]) if d['key'] in seen or d['key'] == 'square' else (d['name'], None, None) for d in c.big.p.DISTRICTS]
        dests = dests + ([(hall.name, *hall.door.outside()[:2])] if hall.door is not None else [])
        dim = False
        for i, (nm, x, yy) in enumerate(dests):
            col, row = i % 2, i // 2
            cmd = lambda xx=x, y2=yy: self._travel(hall, xx, y2)
            if x is None:                                # you have to walk there once first
                dim = True; OnscreenText(nm, parent=side, pos=(0.23 + col * 0.4, y - row * 0.085 - 0.01), scale=0.027, fg=(0.66, 0.60, 0.53, 1), font=fr); continue
            g.ui._btn(side, nm[:22], cmd, (0.23 + col * 0.4, 0, y - row * 0.085), primary=False, scale=0.029, width=0.385)
        if dim:
            OnscreenText('Dark names: walk there once, then you can travel.', parent=side, pos=(0.43, -0.74), scale=0.026, fg=(0.66, 0.60, 0.53, 1), font=fr)
        g.ui._btn(side, 'Close map  (B)', self.toggle_big, (0.43, 0, -0.84), primary=True, scale=0.03)
        g.ui.panel = f; g.ui.dim = None
        f.setColorScale(1, 1, 1, 0); LerpColorScaleInterval(f, 0.2, (1, 1, 1, 1), blendType='easeOut').start()
        g._set_mouse(False); g.ui.hud_visible(False)
        self.update(0.0)

    def _travel(self, hall, x, y):
        self.g.ui.close(); self.big = None
        hall.travel_to(x, y, 0)
        self.g.ui.toast('Off you go!', 1.5)

    def _go(self, pid):
        g = self.g
        if g.mode == 'auto':
            g.ui.toast('The autopilot is already flying. Wait until you land.', 2.4); return
        here = g.world.planet_at(g.ship.getPos(g.render))
        if here is not None and here.id == pid and g.ship_landed and g.mode == 'foot':
            g.ui.toast(f"You are already on {here.d['name']}.", 2.0); return
        g.ui.close(); self.big = None
        g.travel(pid)
