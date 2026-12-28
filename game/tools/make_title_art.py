"""Paints the opening-screen backdrop for CozyRings: a quiet night above the clouds, a big teal planet with the
Lantern Ring (a floating ring town) in front of it, cloud-wrapped towers with ring gates, and a little traveller in
a plum cloak and a long coral scarf sitting on an old stone ledge with a lantern.

Everything here is drawn from code (shapes, gradients and noise), so the art is original to CozyRings.
Each part is saved as its own picture in assets/title/ so the title screen can move them gently (parallax,
drifting clouds, a bobbing ring town, a scarf in the wind). Run:  python3 tools/make_title_art.py
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

W, H = 1920, 1080
SS = 3
OUT = Path(__file__).resolve().parent.parent / 'assets' / 'title'
rng = np.random.default_rng(7)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def C(hexs):
    hexs = hexs.lstrip('#')
    return np.array([int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


class Layer:
    def __init__(self):
        self.rgb = np.zeros((H, W, 3), np.float32)
        self.a = np.zeros((H, W), np.float32)

    def over(self, col, m):
        """paint colour (constant or HxWx3) with coverage m"""
        m = np.clip(m, 0, 1)[..., None]
        col = np.broadcast_to(np.asarray(col, np.float32), self.rgb.shape)
        a0 = self.a[..., None]
        out_a = m + a0 * (1 - m)
        self.rgb = np.where(out_a > 1e-6, (col * m + self.rgb * a0 * (1 - m)) / np.maximum(out_a, 1e-6), self.rgb)
        self.a = out_a[..., 0]

    def add(self, col, m):
        """light that adds on top (glows), kept as straight colour so it also works on empty parts"""
        m = np.clip(m, 0, 1)
        pre = self.rgb * self.a[..., None] + np.asarray(col, np.float32) * m[..., None]
        a = np.clip(self.a + m * (1 - self.a), 0, 1)
        self.rgb = pre / np.maximum(a, 1e-4)[..., None]
        self.a = a

    def save(self, name, meta, crop=True, opaque=False):
        img = np.concatenate([np.clip(self.rgb, 0, 1), self.a[..., None]], axis=2)
        x0, y0, x1, y1 = 0, 0, W, H
        if crop:
            ys, xs = np.nonzero(self.a > 0.004)
            if len(xs):
                x0, x1 = max(0, xs.min() - 2), min(W, xs.max() + 3)
                y0, y1 = max(0, ys.min() - 2), min(H, ys.max() + 3)
        img = img[y0:y1, x0:x1]
        mode = 'RGB' if opaque else 'RGBA'
        data = (img[..., :3] if opaque else img) * 255
        Image.fromarray(data.round().astype(np.uint8), mode).save(OUT / f'{name}.png', optimize=True)
        meta[name] = dict(x=int(x0), y=int(y0), w=int(x1 - x0), h=int(y1 - y0))
        print(name, meta[name])


def mask(draw_fn):
    """anti-aliased coverage from a PIL drawing (drawn 3x larger, then shrunk)"""
    im = Image.new('L', (W * SS, H * SS), 0)
    d = ImageDraw.Draw(im)
    draw_fn(d, SS)
    return np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255


def poly(pts):
    return mask(lambda d, s: d.polygon([(x * s, y * s) for x, y in pts], fill=255))


def ell(cx, cy, rx, ry):
    return mask(lambda d, s: d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=255))


def rect(x0, y0, x1, y1):
    return mask(lambda d, s: d.rectangle([x0 * s, y0 * s, x1 * s - 1, y1 * s - 1], fill=255))


def line(pts, width, closed=False):
    def f(d, s):
        p = [(x * s, y * s) for x, y in pts]
        if closed:
            p = p + [p[0]]
        d.line(p, fill=255, width=max(1, int(width * s)), joint='curve')
    return mask(f)


def noise(scale, octaves=4, seed=0, w=W, h=H):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        gw, gh = max(2, int(w / scale) + 2), max(2, int(h / scale) + 2)
        g = r.random((gh, gw)).astype(np.float32)
        up = np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC), np.float32)
        out += up * amp; tot += amp; amp *= 0.5; scale /= 2
    return out / tot


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def glow(cx, cy, r, power=2.0):
    d = np.hypot(XX - cx, YY - cy) / r
    return np.clip(1 - d, 0, 1) ** power


# ------------------------------------------------------------------ sky
def sky(meta):
    L = Layer()
    t = YY / H
    top, mid, low = C('#070b1c'), C('#0f1a30'), C('#1b3846')
    col = np.where((t < 0.55)[..., None], top + (mid - top) * (t / 0.55)[..., None],
                   mid + (low - mid) * ((t - 0.55) / 0.45)[..., None])
    # the planet's light warms the right side of the sky
    col = col + C('#1f4a52') * (glow(1440, 690, 1100, 1.6) * 0.55)[..., None]
    # soft nebula
    n = noise(420, 5, 3)
    neb = smooth(0.5, 0.75, n) * (1 - t) * 0.5
    col = col + (C('#3a2a6a') * 0.35)[None, None] * neb[..., None]
    n2 = noise(300, 4, 11)
    col = col + (C('#1c5a60') * 0.25)[None, None] * (smooth(0.55, 0.8, n2) * t)[..., None]
    # grain
    col = col + (noise(3, 1, 5) - 0.5)[..., None] * 0.012
    L.rgb = col.astype(np.float32); L.a[:] = 1
    # stars
    stars = np.zeros((H, W), np.float32)
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.85) ** 1.0
        b = rng.uniform(0.15, 0.7) ** 1.6
        xi, yi = int(x), int(y)
        if 0 <= xi < W and 0 <= yi < H:
            stars[yi, xi] = max(stars[yi, xi], b)
    stars = ndimage.gaussian_filter(stars, 0.6) * 3.2
    L.rgb += np.clip(stars, 0, 1)[..., None] * C('#fff3dc')
    # a few bright four-point sparkles
    for x, y, s in [(570, 70, 1.0), (748, 278, 1.1), (1040, 52, 0.8), (322, 470, 0.6), (880, 150, 0.55), (1780, 40, 0.6),
                    (690, 520, 0.5), (210, 300, 0.45), (1260, 120, 0.5)]:
        dx, dy = np.abs(XX - x), np.abs(YY - y)
        cross = (np.exp(-dy ** 2 / 1.2) * np.exp(-dx / (14 * s)) + np.exp(-dx ** 2 / 1.2) * np.exp(-dy / (14 * s)))
        L.rgb += (np.clip(cross, 0, 1) * 0.9 + glow(x, y, 16 * s, 2) * 0.8)[..., None] * C('#fff1d0')
    # a thin orbit arc with a little moon, across the upper sky
    arc = []
    for i in range(140):
        a = math.radians(196 + i * 0.62)
        arc.append((1560 + 980 * math.cos(a), 1180 + 1180 * math.sin(a)))
    m = line(arc, 1.6)
    fade = smooth(560, 900, XX) * (1 - smooth(1100, 1300, XX))
    L.rgb += (m * fade * 0.35)[..., None] * C('#e8d7a6')
    L.rgb += (glow(938, 103, 14, 1.0) * 0.25)[..., None] * C('#c9d6e8')
    moon = ell(938, 103, 9, 9)
    shade = 0.55 + 0.45 * np.clip(((938 - XX) + (103 - YY)) / 12, 0, 1)
    L.over(C('#9fb1c9') * shade[..., None], moon)
    L.save('sky', meta, crop=False, opaque=True)


# ------------------------------------------------------------------ planet
PCX, PCY, PR = 1440, 690, 600


def planet(meta):
    L = Layer()
    nx, ny = (XX - PCX) / PR, (YY - PCY) / PR
    r2 = nx * nx + ny * ny
    inside = r2 < 1
    nz = np.sqrt(np.clip(1 - r2, 0, 1))
    Lt = np.array([-0.62, -0.5, 0.6]); Lt = Lt / np.linalg.norm(Lt)
    dif = np.clip(nx * Lt[0] + ny * Lt[1] + nz * Lt[2], 0, 1)
    # surface: sample noise on a curved map so lands bend round the globe
    u = (np.arcsin(np.clip(nx / np.maximum(np.sqrt(np.clip(1 - ny ** 2, 0, 1)), 1e-3), -1, 1)) / math.pi + 0.5)
    v = np.arcsin(np.clip(ny, -1, 1)) / math.pi + 0.5
    big = noise(260, 6, 21, 1024, 512)
    land = ndimage.map_coordinates(big, [v * 511, u * 1023], order=1)
    cl = noise(90, 5, 33, 1024, 512)
    cloud = ndimage.map_coordinates(cl, [v * 511, (u * 1023 * 1.0 + 40) % 1023], order=1)
    ocean = C('#17414e') + (C('#2c6a70') - C('#17414e')) * smooth(0.3, 0.55, land)[..., None]
    lm = smooth(0.535, 0.56, land)
    lcol = C('#7d9a78') + (C('#c9c79a') - C('#7d9a78')) * smooth(0.58, 0.72, land)[..., None]
    surf = ocean * (1 - lm[..., None]) + lcol * lm[..., None]
    # shoreline glint
    surf += (smooth(0.52, 0.535, land) * (1 - lm) * 0.18)[..., None] * C('#bfe6d8')
    cw = smooth(0.58, 0.7, cloud) * 0.75
    surf = surf * (1 - cw[..., None]) + C('#e6e2cf') * cw[..., None]
    # light: soft painterly bands
    lit = 0.16 + 0.95 * smooth(0.0, 0.85, dif) ** 0.9
    shadow_tint = C('#0c2433')
    col = surf * lit[..., None] + shadow_tint * (1 - lit)[..., None] * 0.6
    rim = (1 - nz) ** 3.5 * smooth(0.0, 0.5, dif + 0.15)
    col += rim[..., None] * C('#f4e7b8') * 0.9
    col += ((1 - nz) ** 2 * 0.25)[..., None] * C('#5fb3b0')
    L.rgb = (col * 0.84).astype(np.float32)
    edge = np.clip((1 - np.sqrt(r2)) * PR + 0.5, 0, 1)
    L.a = edge
    # atmosphere halo
    d = (np.sqrt(r2) - 1) * PR
    halo = np.exp(-np.maximum(d, 0) / 26) * (d > -1)
    side = 0.35 + 0.65 * smooth(-0.6, 0.6, -(nx * 0.8 + ny * 0.6))
    hcol = C('#8fd6c4') * 0.6 + C('#f2e3ad') * 0.4
    halo_m = (halo * side * 0.6) * (1 - edge)
    L.rgb = np.where((edge > 0)[..., None], L.rgb, hcol)
    L.a = np.clip(L.a + halo_m, 0, 1)
    L.save('planet', meta)


# ------------------------------------------------------------------ the Lantern Ring (a floating ring town)
SCX, SCY = 1300, 420


def ring_band(rx, ry, th, tilt):
    """a thick tilted ring seen at an angle: outer ellipse minus a slightly raised inner ellipse"""
    pts_o, pts_i = [], []
    ca, sa = math.cos(tilt), math.sin(tilt)
    for i in range(240):
        a = 2 * math.pi * i / 240
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts_o.append((SCX + x * ca - y * sa, SCY + x * sa + y * ca))
        x2, y2 = (rx - th) * math.cos(a), (ry - th * 0.42) * math.sin(a) - th * 0.18
        pts_i.append((SCX + x2 * ca - y2 * sa, SCY + x2 * sa + y2 * ca))
    return poly(pts_o) * (1 - poly(pts_i))


def station(meta):
    tilt = math.radians(-9)
    ca, sa = math.cos(tilt), math.sin(tilt)
    # rotated coords about the station centre
    lx = (XX - SCX) * ca + (YY - SCY) * sa
    ly = -(XX - SCX) * sa + (YY - SCY) * ca
    far = smooth(2, -2, ly)          # back half of the ring
    band = ring_band(300, 86, 38, tilt)
    # shading for the ring: top face lighter, outer wall darker, lit from the upper left
    t = np.clip((ly + 86) / 172, 0, 1)
    base = C('#2a3d45') * (1 - t)[..., None] + C('#1a2930') * t[..., None]
    base += (smooth(-0.2, -1.0, lx / 300) * 0.12)[..., None] * C('#cfe3d6')
    def paint_ring(L, part):
        L.over(base, band * part)
        # a lighter inner rim line and a dark outer line
        inner = line([(SCX + (262) * math.cos(a) * ca - ((60) * math.sin(a) - 7) * sa,
                       SCY + (262) * math.cos(a) * sa + ((60) * math.sin(a) - 7) * ca) for a in np.linspace(0, 2 * math.pi, 200)], 2.2)
        L.over(C('#8fb7ad'), inner * part * 0.7)
        # warm windows all the way round
        wins = np.zeros((H, W), np.float32)
        for k in range(64):
            a = 2 * math.pi * k / 64 + 0.04
            if (k * 7) % 5 == 0:
                continue
            x, y = 281 * math.cos(a), 74 * math.sin(a) + 3
            px, py = SCX + x * ca - y * sa, SCY + x * sa + y * ca
            near = math.sin(a) > 0
            s = 3.2 if near else 2.2
            wins = np.maximum(wins, ell(px, py, s, s * 1.3) * (1.0 if near else 0.6))
        L.over(C('#ffd27a'), wins * part)
        L.add(C('#ffb45a') * 0.35, ndimage.gaussian_filter(wins * part, 5) * 2.5)
    L = Layer()
    paint_ring(L, far)
    # the hub: a floating island with a glass dome, little houses and hanging lanterns
    rock = poly([(SCX - 120, SCY - 8), (SCX + 120, SCY - 8), (SCX + 70, SCY + 50), (SCX + 22, SCY + 120), (SCX - 8, SCY + 165),
                 (SCX - 30, SCY + 110), (SCX - 80, SCY + 48)])
    rcol = C('#23343a') * (1 - smooth(SCY - 8, SCY + 160, YY))[..., None] + C('#121c22') * smooth(SCY - 8, SCY + 160, YY)[..., None]
    rcol += (smooth(SCX + 10, SCX - 100, XX) * 0.1)[..., None] * C('#bfe0d2')
    L.over(rcol, rock)
    top = ell(SCX, SCY - 8, 122, 22)
    L.over(C('#4f6f68') * (0.8 + 0.3 * smooth(SCX + 100, SCX - 100, XX))[..., None], top)
    # houses on the island
    for hx, hw, hh, roof in [(-92, 26, 34, '#c9785c'), (-58, 30, 48, '#d9a35f'), (52, 30, 40, '#c9785c'), (86, 24, 30, '#8f6aa8')]:
        x0 = SCX + hx - hw / 2; y1 = SCY - 12; y0 = y1 - hh
        L.over(C('#3c5658'), rect(x0, y0, x0 + hw, y1))
        L.over(C(roof), poly([(x0 - 4, y0 + 2), (x0 + hw / 2, y0 - hw * 0.55), (x0 + hw + 4, y0 + 2)]))
        L.over(C('#ffd889'), rect(x0 + hw * 0.35, y0 + hh * 0.35, x0 + hw * 0.65, y0 + hh * 0.62))
    # the dome
    dome = ell(SCX, SCY - 18, 62, 62) * (YY < SCY - 14)
    dcol = C('#5aa69c') * (0.55 + 0.5 * smooth(SCX + 60, SCX - 60, XX + YY - SCY))[..., None]
    L.over(dcol, dome * 0.92)
    L.over(C('#e9f4dc'), line([(SCX - 38 + 30 * math.cos(a), SCY - 50 + 30 * math.sin(a)) for a in np.linspace(3.5, 4.6, 20)], 3) * 0.8)
    L.over(C('#3a5a58'), line([(SCX - 62, SCY - 16), (SCX + 62, SCY - 16)], 3))
    # tall slender spire with a beacon
    L.over(C('#2d4248'), poly([(SCX - 7, SCY - 78), (SCX + 7, SCY - 78), (SCX + 2, SCY - 200), (SCX - 2, SCY - 200)]))
    L.over(C('#d9a35f'), ell(SCX, SCY - 204, 6, 6))
    L.add(C('#ffcf7a') * 0.8, glow(SCX, SCY - 204, 40, 2.2))
    # hanging lanterns under the island
    for lx2, ln in [(-50, 70), (-14, 120), (20, 90), (52, 52)]:
        x = SCX + lx2
        y0 = SCY + 30 + abs(lx2) * 0.2
        L.over(C('#1e2b30'), line([(x, y0), (x, y0 + ln)], 1.6))
        L.over(C('#ffd27a'), ell(x, y0 + ln + 6, 5, 7))
        L.add(C('#ffb45a') * 0.5, glow(x, y0 + ln + 6, 28, 2))
    paint_ring(L, 1 - far)
    L.save('station', meta)


# ------------------------------------------------------------------ clouds
CL_TOP, CL_MID, CL_LOW = C('#f3e6bd'), C('#c9cfb4'), C('#56727a')


def billows(L, blobs, light=(-0.35, -0.85, 0.4), warm=1.0):
    Lt = np.array(light); Lt = Lt / np.linalg.norm(Lt)
    for (x, y, r) in sorted(blobs, key=lambda b: b[1] - b[2] * 0.2):
        x0, x1 = int(max(0, x - r - 2)), int(min(W, x + r + 3))
        y0, y1 = int(max(0, y - r - 2)), int(min(H, y + r + 3))
        if x0 >= x1 or y0 >= y1:
            continue
        xx, yy = XX[y0:y1, x0:x1], YY[y0:y1, x0:x1]
        nx, ny = (xx - x) / r, (yy - y) / r
        d = np.sqrt(nx * nx + ny * ny)
        cov = np.clip((1 - d) * r + 0.5, 0, 1)
        nz = np.sqrt(np.clip(1 - d * d, 0, 1))
        lum = np.clip(nx * Lt[0] + ny * Lt[1] + nz * Lt[2], 0, 1)
        # painterly: three soft bands
        b1 = smooth(0.25, 0.4, lum); b2 = smooth(0.62, 0.75, lum)
        col = CL_LOW + (CL_MID - CL_LOW) * b1[..., None] + (CL_TOP - CL_MID) * b2[..., None]
        col = col * warm + CL_MID * (1 - warm)
        edge = smooth(0.9, 1.0, d) * 0.12 * smooth(0.2, -0.4, ny)
        col = col * (1 - edge[..., None]) + CL_LOW * 0.8 * edge[..., None]
        sub = Layer.__new__(Layer)
        m = cov[..., None]
        a0 = L.a[y0:y1, x0:x1][..., None]
        out = m + a0 * (1 - m)
        L.rgb[y0:y1, x0:x1] = np.where(out > 1e-6, (col * m + L.rgb[y0:y1, x0:x1] * a0 * (1 - m)) / np.maximum(out, 1e-6), L.rgb[y0:y1, x0:x1])
        L.a[y0:y1, x0:x1] = out[..., 0]


def bank(x0, x1, base, hmin, hmax, rmin, rmax, seed, rows=3):
    r = np.random.default_rng(seed)
    out = []
    for row in range(rows):
        x = x0
        while x < x1:
            rr = r.uniform(rmin, rmax) * (1 - row * 0.18)
            hh = r.uniform(hmin, hmax) * (1 - row * 0.3)
            out.append((x, base - hh + row * rr * 0.55, rr))
            x += rr * r.uniform(0.7, 1.1)
    return out


def clouds_far(meta):
    L = Layer()
    blobs = bank(800, 1980, 820, 0, 110, 70, 130, 4, 2)
    blobs += bank(240, 640, 800, 0, 40, 40, 70, 5, 2)            # a low bank behind the ledge
    blobs += [(1720, 640, 130), (1830, 690, 120), (1590, 720, 90), (900, 760, 80)]
    billows(L, blobs, warm=0.8)
    # haze over the far clouds so they sit back
    L.rgb = L.rgb * 0.7 + C('#2d5560') * 0.3
    L.save('clouds_far', meta)


def clouds_near(meta):
    L = Layer()
    blobs = bank(600, 1990, 1120, 0, 110, 100, 180, 8, 2)
    blobs += [(760, 1000, 120), (1000, 960, 130), (1300, 990, 120), (1640, 950, 140), (1900, 960, 150)]
    billows(L, blobs, warm=0.92)
    L.rgb = L.rgb * 0.9 + C('#2d5560') * 0.1
    L.save('clouds_near', meta)


# ------------------------------------------------------------------ towers with ring gates
def towers(meta):
    L = Layer()
    def tower(x, w, top, base, roof, depth, wins=True, seed=0):
        r = np.random.default_rng(seed)
        haze = depth
        body = C('#1b2c33') * (1 - haze) + C('#4d7279') * haze
        lit = C('#5e8c89') * (1 - haze) + C('#86aaa6') * haze
        m = rect(x - w / 2, top, x + w / 2, base)
        shade = body + (lit - body) * smooth(x - w * 0.1, x - w / 2, XX)[..., None] * 0.9
        L.over(shade, m)
        # ledges
        for k in range(int((base - top) / 70)):
            y = top + 40 + k * 70
            L.over(lit * 0.9, rect(x - w / 2 - 5, y, x + w / 2 + 5, y + 6))
        if roof == 'dome':
            L.over(shade, ell(x, top, w / 2 + 2, w * 0.45) * (YY < top + 1))
            L.over(C('#d9a35f') * (1 - haze) + C('#a9b5a0') * haze, ell(x, top - w * 0.45 - 6, 5, 5))
        elif roof == 'spire':
            L.over(shade, poly([(x - w / 2 - 4, top + 2), (x, top - w * 1.6), (x + w / 2 + 4, top + 2)]))
        elif roof == 'flat':
            L.over(lit, rect(x - w / 2 - 8, top - 8, x + w / 2 + 8, top))
        if wins:
            for k in range(r.integers(2, 6)):
                wy = top + 30 + r.uniform(0, (base - top) * 0.6)
                wx = x + r.uniform(-w * 0.3, w * 0.3)
                on = r.random() < 0.7
                c = C('#ffd27a') if on else C('#3a5560')
                L.over(c * (1 - haze * 0.4), rect(wx - 3, wy, wx + 3, wy + 9))
                if on:
                    L.add(C('#ffb45a') * 0.25 * (1 - haze), glow(wx, wy + 4, 18, 2))

    def gate(x, y, r, th, depth):
        """a standing ring gate, the CozyRings sign, on a short pillar"""
        haze = depth
        body = C('#1d2f36') * (1 - haze) + C('#4d7279') * haze
        lit = C('#7aa7a1') * (1 - haze) + C('#9bbdb7') * haze
        ring = ell(x, y, r, r) * (1 - ell(x, y, r - th, r - th))
        L.over(body + (lit - body) * smooth(x, x - r, XX)[..., None], ring)
        L.over(body, rect(x - th * 0.8, y + r - 4, x + th * 0.8, y + r + 140))
        inner = ell(x, y, r - th, r - th) * (1 - ell(x, y, r - th - 3, r - th - 3))
        L.over(C('#ffd27a'), inner * 0.5 * (1 - haze))

    # far, hazy
    tower(1090, 34, 690, 900, 'spire', 0.75, seed=1)
    tower(1150, 46, 730, 900, 'dome', 0.7, seed=2)
    gate(1240, 700, 46, 9, 0.7)
    tower(1520, 40, 650, 900, 'flat', 0.72, seed=3)
    tower(1590, 30, 700, 900, 'spire', 0.75, seed=4)
    # nearer
    tower(1430, 70, 610, 1000, 'dome', 0.25, seed=5)
    tower(1500, 44, 690, 1000, 'flat', 0.3, seed=6)
    gate(1690, 650, 70, 13, 0.2)
    tower(1010, 52, 720, 1000, 'spire', 0.3, seed=7)
    tower(880, 40, 790, 1000, 'dome', 0.35, seed=8)
    # a tall tower at the right edge with balconies
    tower(1880, 120, 160, 1080, 'flat', 0.05, seed=9)
    for y in (300, 470, 640, 810):
        L.over(C('#2c444b'), rect(1800, y, 1920, y + 12))
        L.over(C('#5e8c89'), rect(1800, y, 1920, y + 3))
    for y in (340, 520, 700):
        L.over(C('#ffd27a'), rect(1838, y, 1848, y + 18))
        L.add(C('#ffb45a') * 0.3, glow(1843, y + 9, 26, 2))
    # dark rocky hill bottom right
    hill = poly([(1250, 1080), (1380, 990), (1520, 950), (1700, 930), (1920, 960), (1920, 1080)])
    hc = C('#142127') + (C('#2a4247') - C('#142127')) * smooth(1080, 940, YY)[..., None] * 0.7
    L.over(hc, hill)
    L.over(C('#5e8c89') * 0.8, line([(1380, 990), (1520, 950), (1700, 930), (1920, 960)], 2.2))
    L.save('towers', meta)


# ------------------------------------------------------------------ foreground ledge
def ledge(meta):
    L = Layer()
    stone_top, stone_face, stone_dark, moss = C('#33494a'), C('#1b2a2e'), C('#0e171b'), C('#5f7d5b')
    # main ledge block
    LX = 960
    top = poly([(0, 770), (LX, 770), (LX + 12, 782), (LX + 12, 800), (0, 800)])
    face = poly([(0, 798), (LX + 12, 798), (LX + 12, 860), (LX + 60, 860), (LX + 60, 1080), (0, 1080)])
    step = poly([(LX - 60, 852), (LX + 100, 852), (LX + 112, 864), (LX + 112, 880), (LX - 60, 880)])
    stepf = poly([(LX - 60, 878), (LX + 112, 878), (LX + 112, 1080), (LX - 60, 1080)])
    fc = stone_face + (stone_dark - stone_face) * smooth(800, 1080, YY)[..., None]
    L.over(fc, face)
    L.over(fc * 0.9, stepf)
    tc = stone_top + (C('#5b7a72') - stone_top) * glow(860, 770, 420, 1.5)[..., None] * 0.6
    L.over(tc, top)
    L.over(tc * 0.9, step)
    # block joints and carved panels
    jl = np.zeros((H, W), np.float32)
    for x in (150, 330, 520, 690, 880):
        jl = np.maximum(jl, line([(x, 800), (x, 1080)], 2))
    for y in (880, 970):
        jl = np.maximum(jl, line([(0, y), (900, y)], 2))
    L.over(stone_dark, jl * 0.8)
    for x0, y0 in ((190, 900), (380, 900), (560, 990), (740, 900)):
        L.over(stone_dark * 1.2, rect(x0, y0, x0 + 100, y0 + 50))
        L.over(C('#2f4447'), line([(x0, y0), (x0 + 100, y0), (x0 + 100, y0 + 50)], 2))
        L.over(C('#d9a35f') * 0.6, line([(x0 + 50 + 16 * math.cos(a), y0 + 25 + 16 * math.sin(a)) for a in np.linspace(0, 6.3, 40)], 1.6))
    # lit top edge
    L.over(C('#9cc2b4'), line([(0, 771), (LX, 771), (LX + 12, 783)], 2) * 0.7)
    # moss on top
    mn = noise(30, 3, 41)
    mm = top * smooth(0.55, 0.62, mn) * (1 - smooth(775, 790, YY) * 0.6)
    L.over(moss, mm)
    # left pillar
    pil = poly([(0, 0), (86, 0), (86, 800), (0, 800)])
    pc = C('#1a272c') + (C('#2e4448') - C('#1a272c')) * smooth(80, 20, XX)[..., None]
    L.over(pc, pil)
    for y in range(40, 800, 110):
        L.over(C('#0e171b'), rect(0, y, 86, y + 6))
        L.over(C('#3f5a5c'), rect(0, y + 6, 86, y + 8))
    L.over(C('#3f5a5c'), rect(70, 0, 74, 800) * 0.6)
    # little ring carving on the pillar
    for y in (180, 400, 620):
        L.over(C('#d9a35f') * 0.75, line([(40 + 18 * math.cos(a), y + 18 * math.sin(a)) for a in np.linspace(0, 6.3, 40)], 2))
    # glowing bell flowers: a bush at bottom left and vines hanging from the top
    r = np.random.default_rng(12)
    leaf = C('#2b4a3e'); leaf2 = C('#3e6650')
    bush = []
    for _ in range(70):
        bush.append((r.uniform(-30, 250), r.uniform(800, 1090), r.uniform(18, 40)))
    for _ in range(26):
        bush.append((r.uniform(60, 130) + r.uniform(-20, 20), r.uniform(0, 230), r.uniform(10, 24)))
    for x, y, rr in bush:
        a = r.uniform(0, 6.28)
        pts = [(x + rr * math.cos(a + t) * (1.0 if k % 2 == 0 else 0.45), y + rr * math.sin(a + t) * (1.0 if k % 2 == 0 else 0.45))
               for k, t in enumerate(np.linspace(0, 6.28, 9)[:-1])]
        L.over(leaf if r.random() < 0.6 else leaf2, poly(pts))
    fl = np.zeros((H, W), np.float32)
    for _ in range(46):
        x, y = r.uniform(0, 240), r.uniform(810, 1070)
        fl = np.maximum(fl, ell(x, y, 5, 7))
    for _ in range(14):
        x, y = r.uniform(60, 150), r.uniform(10, 230)
        fl = np.maximum(fl, ell(x, y, 4, 6))
    L.over(C('#bba7ff'), fl)
    L.add(C('#8f7dff') * 0.55, ndimage.gaussian_filter(fl, 7) * 3)
    L.save('ledge', meta)


# ------------------------------------------------------------------ the traveller (back view, sitting) and a lantern
HX, HY = 800, 770   # where the traveller sits


def hero(meta):
    L = Layer()
    plum, plum_l, plum_d = C('#4a2d5c'), C('#7a5590'), C('#2a1838')
    rim = C('#9fe0d0')
    # cloak: a soft bell from the shoulders to the ledge
    cloak = poly([(HX - 30, HY - 128), (HX + 30, HY - 128), (HX + 58, HY - 70), (HX + 74, HY - 8), (HX + 70, HY + 2),
                  (HX - 72, HY + 2), (HX - 74, HY - 10), (HX - 58, HY - 72)])
    cc = plum + (plum_d - plum) * smooth(HX - 30, HX + 70, XX)[..., None] * 0.7
    cc += (smooth(HY - 120, HY, YY) * 0.1)[..., None] * plum_l
    L.over(cc, cloak)
    # folds
    for fx in (-30, 0, 28):
        L.over(plum_d, line([(HX + fx, HY - 80), (HX + fx * 1.4, HY)], 3) * 0.6)
    # gold stitched hem
    L.over(C('#e2b45f'), line([(HX - 72, HY - 6), (HX + 72, HY - 6)], 3))
    L.over(C('#e2b45f'), line([(HX - 4 + 10 * math.cos(a), HY - 44 + 10 * math.sin(a)) for a in np.linspace(0, 6.3, 30)], 2) * 0.8)
    # rim light from the planet on the right edge
    L.over(rim, line([(HX + 30, HY - 128), (HX + 58, HY - 70), (HX + 74, HY - 8)], 3) * 0.6)
    # little backpack with a bedroll
    L.over(C('#6a4434'), ell(HX - 3, HY - 76, 24, 28))
    L.over(C('#8a5a44'), ell(HX - 7, HY - 82, 16, 18))
    L.over(C('#c9a07a'), ell(HX - 3, HY - 104, 28, 9))
    L.over(C('#5b3a2c'), line([(HX - 24, HY - 70), (HX + 18, HY - 70)], 3))
    # head in a knitted beanie with a pom-pom
    hx, hy = HX + 2, HY - 166
    L.over(C('#e9dfc7') * 0.9, ell(hx, hy, 44, 42))
    knit = (np.sin((XX - hx) * 0.45) * 0.5 + 0.5) * 0.12
    L.over(C('#b9ac90'), ell(hx, hy, 44, 42) * knit)
    L.over(C('#e07a5f'), ell(hx, hy + 24, 44, 14) * (YY > hy + 16))
    L.over(C('#f0e6cf'), ell(hx - 4, hy - 46, 15, 15))
    L.over(rim, line([(hx + 30 + 0 * 0, hy - 30), (hx + 42, hy - 6), (hx + 40, hy + 14)], 2.5) * 0.55)
    # two tiny antenna sprouts poking out of the beanie
    L.over(C('#7fc79a'), line([(hx - 18, hy - 36), (hx - 30, hy - 62)], 3))
    L.over(C('#7fc79a'), ell(hx - 31, hy - 64, 6, 4))
    L.save('hero', meta)
    # the scarf: wrapped round the neck, with a long tail lifting in the wind (its own picture so it can sway)
    S = Layer()
    coral, coral_d, cream = C('#e07a5f'), C('#b04f43'), C('#f3e2c2')
    S.over(coral, ell(HX + 2, HY - 128, 40, 13))
    pts = []
    for i in range(30):
        t = i / 29
        x = HX - 20 - t * 190
        y = HY - 132 + t * 30 + math.sin(t * 5.5) * 16 * t
        pts.append((x, y))
    upper = [(x, y - 11 * (1 - 0.45 * i / 29)) for i, (x, y) in enumerate(pts)]
    lower = [(x, y + 11 * (1 - 0.45 * i / 29)) for i, (x, y) in enumerate(pts)][::-1]
    tail = poly(upper + lower)
    S.over(coral + (coral_d - coral) * smooth(HY - 140, HY - 95, YY)[..., None], tail)
    stripes = np.zeros((H, W), np.float32)
    for k in range(5):
        x = HX - 60 - k * 32
        stripes = np.maximum(stripes, line([(x, HY - 160), (x - 8, HY - 70)], 6))
    S.over(cream, stripes * tail)
    # fringe at the end
    ex, ey = pts[-1]
    for k in range(5):
        S.over(cream, line([(ex, ey - 6 + k * 3), (ex - 16, ey - 8 + k * 4.5)], 2))
    S.save('scarf', meta)
    # the lantern next to the traveller
    G = Layer()
    lx, ly = HX + 118, HY
    G.add(C('#ffb45a') * 0.5, glow(lx, ly - 26, 120, 2.2))
    G.over(C('#2a2a33'), rect(lx - 13, ly - 8, lx + 13, ly))
    G.over(C('#ffd889'), ell(lx, ly - 26, 12, 17))
    G.over(C('#2a2a33'), line([(lx - 13, ly - 10), (lx - 11, ly - 44), (lx + 11, ly - 44), (lx + 13, ly - 10)], 3))
    G.over(C('#2a2a33'), poly([(lx - 15, ly - 44), (lx, ly - 58), (lx + 15, ly - 44)]))
    G.over(C('#2a2a33'), line([(lx - 7, ly - 58), (lx, ly - 70), (lx + 7, ly - 58)], 2.5))
    G.add(C('#fff0c0') * 0.9, glow(lx, ly - 26, 14, 1.5))
    G.save('lantern', meta)


def vignette(meta):
    L = Layer()
    d = np.hypot((XX - W / 2) / (W * 0.62), (YY - H / 2) / (H * 0.7))
    a = smooth(0.65, 1.25, d) * 0.65
    # and a soft dark wash behind the menu on the left so the words read clearly
    a = np.maximum(a, smooth(760, 120, XX) * smooth(80, 260, YY) * smooth(800, 640, YY) * 0.4)
    # and behind the key hints at the bottom right
    a = np.maximum(a, smooth(860, 1060, YY) * smooth(1050, 1600, XX) * 0.6)
    L.rgb[:] = C('#03050d'); L.a = a
    L.save('vignette', meta, crop=False)


# ------------------------------------------------------------------ menu pieces (gold bar, diamond, key badges, emblem)
def small(w, h, fn, name, meta):
    """draws a small picture with PIL at 3x and shrinks it"""
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), SS, im)
    im = im.resize((w, h), Image.LANCZOS)
    im.save(OUT / f'{name}.png', optimize=True)
    meta[name] = dict(w=w, h=h)


def ui_bits(meta):
    gold_l, gold_d = (255, 226, 150), (184, 128, 52)

    def bar(d, s, im):
        w, h = 640 * s, 84 * s
        pts = [(26 * s, 4 * s), (w - 40 * s, 4 * s), (w - 4 * s, h / 2), (w - 40 * s, h - 4 * s), (26 * s, h - 4 * s), (4 * s, h / 2)]
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
        g = np.zeros((im.size[1], im.size[0], 4), np.float32)
        t = np.linspace(0, 1, im.size[0])[None, :]
        v = np.linspace(0, 1, im.size[1])[:, None]
        for c in range(3):
            g[..., c] = gold_l[c] + (gold_d[c] - gold_l[c]) * (t ** 1.3) - 26 * (v - 0.35) ** 2 * 4
        g[..., 3] = np.asarray(m, np.float32) * (1 - 0.35 * t ** 2)
        im.paste(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGBA'))
        d.line(pts + [pts[0]], fill=(255, 240, 200, 220), width=int(2 * s), joint='curve')
        d.line([(30 * s, 12 * s), (w - 60 * s, 12 * s)], fill=(255, 250, 225, 120), width=int(2 * s))
    small(640, 84, bar, 'menu_bar', meta)

    def diamond(d, s, im):
        c = 24 * s
        d.polygon([(c, 3 * s), (2 * c - 3 * s, c), (c, 2 * c - 3 * s), (3 * s, c)], outline=(255, 226, 150, 255), width=int(3 * s))
        d.polygon([(c, 13 * s), (2 * c - 13 * s, c), (c, 2 * c - 13 * s), (13 * s, c)], fill=(255, 226, 150, 255))
    small(48, 48, diamond, 'menu_diamond', meta)

    def key(glyph):
        def f(d, s, im):
            r = 34 * s
            d.ellipse([3 * s, 3 * s, 2 * r - 3 * s, 2 * r - 3 * s], outline=(246, 238, 220, 235), width=int(3 * s))
            c = r
            col = (246, 238, 220, 255)
            if glyph == 'enter':
                d.line([(c + 12 * s, c - 13 * s), (c + 12 * s, c + 3 * s), (c - 10 * s, c + 3 * s)], fill=col, width=int(4 * s), joint='curve')
                d.polygon([(c - 18 * s, c + 3 * s), (c - 8 * s, c - 6 * s), (c - 8 * s, c + 12 * s)], fill=col)
            elif glyph == 'updown':
                d.polygon([(c, c - 20 * s), (c - 11 * s, c - 5 * s), (c + 11 * s, c - 5 * s)], fill=col)
                d.polygon([(c, c + 20 * s), (c - 11 * s, c + 5 * s), (c + 11 * s, c + 5 * s)], fill=col)
            elif glyph == 'mouse':
                d.rounded_rectangle([c - 11 * s, c - 17 * s, c + 11 * s, c + 17 * s], radius=11 * s, outline=col, width=int(3 * s))
                d.line([(c, c - 17 * s), (c, c - 4 * s)], fill=col, width=int(3 * s))
        return f
    for g in ('enter', 'updown', 'mouse'):
        small(68, 68, key(g), f'key_{g}', meta)

    def emblem(d, s, im):
        gc = (226, 186, 110, 255); gf = (226, 186, 110, 120)
        cx, cy, R = 230 * s, 250 * s, 190 * s
        d.arc([cx - R, cy - R, cx + R, cy + R], start=58, end=338, fill=gc, width=int(3 * s))
        R2 = 140 * s
        d.arc([cx - R2, cy - R2, cx + R2, cy + R2], start=150, end=300, fill=gf, width=int(2 * s))
        a = math.radians(-38)
        px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        d.ellipse([px - 13 * s, py - 13 * s, px + 13 * s, py + 13 * s], fill=(150, 120, 70, 255), outline=gc, width=int(3 * s))
        d.line([(30 * s, cy + 2 * s), (cx - R - 4 * s, cy + 2 * s)], fill=gc, width=int(2 * s))
        d.line([(cx + 40 * s, cy + R * 0.62), (1060 * s, cy + R * 0.62)], fill=gf, width=int(2 * s))
        d.line([(cx + 60 * s, cy - R * 0.62), (640 * s, cy - R * 0.62)], fill=gc, width=int(2 * s))
        d.line([(70 * s, 0), (70 * s, 140 * s), (92 * s, 162 * s)], fill=gf, width=int(2 * s), joint='curve')
        d.line([(170 * s, 0), (170 * s, 50 * s)], fill=gc, width=int(2 * s))
        d.ellipse([86 * s, 158 * s, 100 * s, 172 * s], outline=gc, width=int(2 * s))
    small(1080, 470, emblem, 'emblem', meta)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}
    sky(meta); planet(meta); station(meta); clouds_far(meta); towers(meta); clouds_near(meta); ledge(meta); hero(meta); vignette(meta); ui_bits(meta)
    meta['_size'] = dict(w=W, h=H)
    meta['_points'] = dict(scarf_pivot=[HX - 10, HY - 130], lantern=[HX + 118, HY - 26], station=[SCX, SCY], planet=[PCX, PCY, PR])
    (OUT / 'layers.json').write_text(json.dumps(meta, indent=1))
