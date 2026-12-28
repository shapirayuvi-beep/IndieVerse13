"""Paints the hand-drawn scenes of the planet welcome films, in the same painted style as the opening menu.

Every planet gets two scenes, each made of layers so the film can move them (parallax, drifting clouds, hosts that
bob, hop and wave, floating things that bob):
  A  "the vista": night above the clouds, the planet big in the sky in its own colours, and its three hosts on a
     stone ledge in front of it with a lantern.  The film opens and closes on this scene.
  B  "the land": the planet's own landscape in daylight with its main building (a cabin, a crystal spire, a
     market, an arena, a crooked house, a lodge under a big tree, a teapot tea house, an observatory with floating
     cubes, floating jump platforms), and the three hosts in front.

Everything is drawn from code (shapes, gradients and noise), so the art is original to IndieVerse.
Run:  python3 tools/make_film_art.py            (all planets)
      python3 tools/make_film_art.py kettle     (one planet)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import make_title_art as T            # the painting kit of the opening menu
from cozy.data import PLANETS

W, H = 1600, 900
T.W, T.H, T.SS = W, H, 2
T.YY, T.XX = [a.astype(np.float32) for a in np.mgrid[0:H, 0:W]]
XX, YY = T.XX, T.YY
C, Layer, ell, poly, rect, line, smooth, glow = T.C, T.Layer, T.ell, T.poly, T.rect, T.line, T.smooth, T.glow


def noise(scale, octaves=4, seed=0, w=W, h=H):
    return T.noise(scale, octaves, seed, w, h)
OUT_ROOT = Path(__file__).resolve().parent.parent / 'assets' / 'films'

# the hosts' colours, matching the 3D hosts in cozy/intro.py
HOSTS = {
    'hearth': ('moss', [(0.45, 0.75, 0.4), (0.55, 0.85, 0.5), (0.4, 0.65, 0.45)], (1.0, 0.85, 0.5)),
    'lumen': ('star', [(0.75, 0.65, 1.0), (0.55, 0.85, 1.0), (1.0, 0.75, 0.95)], (0.8, 0.9, 1.0)),
    'bazaar': ('merchant', [(0.95, 0.6, 0.3), (0.85, 0.35, 0.35), (1.0, 0.8, 0.4)], (1.0, 0.8, 0.4)),
    'ironpeak': ('beetle', [(0.75, 0.25, 0.22), (0.35, 0.4, 0.55), (0.8, 0.6, 0.3)], (1.0, 0.6, 0.3)),
    'hollowmoon': ('wisp', [(0.2, 0.25, 0.22), (0.28, 0.2, 0.3), (0.22, 0.22, 0.28)], (0.55, 1.0, 0.65)),
    'bloomfall': ('antler', [(0.55, 0.45, 0.35), (0.65, 0.55, 0.42), (0.5, 0.42, 0.38)], (1.0, 0.7, 0.85)),
    'kettle': ('mushroom', [(0.95, 0.85, 0.7), (0.9, 0.75, 0.6), (1.0, 0.9, 0.8)], (1.0, 0.75, 0.45)),
    'tessera': ('cube', [(0.3, 0.75, 0.75), (0.55, 0.5, 0.95), (0.35, 0.6, 0.9)], (0.5, 1.0, 0.95)),
    'skyhop': ('bean', [(1.0, 0.5, 0.6), (0.5, 0.75, 1.0), (1.0, 0.85, 0.35)], (1.0, 1.0, 0.8)),
}
RINGED = {'bloomfall', 'tessera', 'ironpeak'}


def mix(a, b, t):
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


def shade_x(col, x0, x1, lo=0.62, hi=1.12):
    """colour lit from the left: brighter at x0, darker at x1"""
    return np.asarray(col, np.float32) * (lo + (hi - lo) * smooth(x1, x0, XX))[..., None]


def shaded_ball(L, cx, cy, rx, ry, col, rim=None):
    m = ell(cx, cy, rx, ry)
    nx, ny = (XX - cx) / rx, (YY - cy) / ry
    lum = np.clip(-0.55 * nx - 0.6 * ny + 0.55 * np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)), 0, 1)
    c = np.asarray(col, np.float32) * (0.55 + 0.6 * smooth(0.1, 0.85, lum))[..., None]
    L.over(c, m)
    if rim is not None:
        r = m * smooth(0.6, 1.0, np.sqrt(nx * nx + ny * ny)) * smooth(-0.2, 0.6, nx)
        L.over(rim, r * 0.55)
    return m


def eyes(L, cx, cy, sep, r, look=(0.15, 0.1)):
    for s in (-1, 1):
        L.over(C('#fbf6ea'), ell(cx + s * sep, cy, r, r * 1.15))
        L.over(C('#141018'), ell(cx + s * sep + look[0] * r, cy + look[1] * r, r * 0.55, r * 0.65))
        L.over(C('#ffffff'), ell(cx + s * sep - r * 0.15, cy - r * 0.35, r * 0.2, r * 0.2))


# ------------------------------------------------------------------ the hosts, as painted characters
def host(kind, col, gl, cx, fy, s, rim):
    """one host standing with its feet at (cx, fy); s is its height scale (1.0 = about 200 px). Returns a Layer."""
    L = Layer()
    col = np.asarray(col, np.float32); gl = np.asarray(gl, np.float32)
    dark = col * 0.55
    u = 100 * s
    L.over(C('#000000'), ell(cx, fy + 2, u * 0.55, u * 0.09) * 0.35)        # a soft shadow on the ground
    if kind == 'moss':
        by = fy - u * 0.62
        shaded_ball(L, cx, by, u * 0.62, u * 0.6, col, rim)
        for i in range(7):
            a = math.pi + i / 6 * math.pi
            shaded_ball(L, cx + math.cos(a) * u * 0.5, by - u * 0.25 + math.sin(a) * u * 0.38, u * 0.2, u * 0.18, np.minimum(1, col * 1.2))
        L.over(C('#5a4028'), line([(cx, by - u * 0.75), (cx + u * 0.05, by - u * 1.2)], 3 * s))
        L.over(gl, ell(cx + u * 0.05, by - u * 1.27, u * 0.12, u * 0.12)); L.add(gl * 0.8, glow(cx + u * 0.05, by - u * 1.27, u * 0.6, 2))
        eyes(L, cx, by - u * 0.05, u * 0.2, u * 0.11)
        for sd in (-1, 1):
            shaded_ball(L, cx + sd * u * 0.48, by + u * 0.35, u * 0.14, u * 0.14, dark)
    elif kind == 'star':
        by = fy - u * 1.15
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = u * (0.62 if i % 2 == 0 else 0.28)
            pts.append((cx + r * math.cos(a), by + r * math.sin(a)))
        m = poly(pts)
        L.over(shade_x(col, cx - u * 0.6, cx + u * 0.6, 0.7, 1.15), m)
        L.over(np.minimum(1, col * 1.3), poly([(cx + (x - cx) * 0.45 - u * 0.06, by + (y - by) * 0.45 - u * 0.06) for x, y in pts]) * 0.5)
        L.add(gl * 0.5, glow(cx, by, u * 1.0, 2.2))
        ring = ell(cx, by - u * 0.95, u * 0.32, u * 0.08) * (1 - ell(cx, by - u * 0.95, u * 0.26, u * 0.05))
        L.over(gl, ring); L.add(gl * 0.6, ndimage.gaussian_filter(ring, 4) * 2)
        eyes(L, cx, by - u * 0.02, u * 0.13, u * 0.075)
        L.over(gl, poly([(cx - u * 0.15, fy - u * 0.25), (cx + u * 0.15, fy - u * 0.25), (cx, fy - u * 0.02)]) * 0.8)
        L.add(gl * 0.6, glow(cx, fy - u * 0.15, u * 0.35, 2))
    elif kind == 'merchant':
        L.over(shade_x(dark, cx - u * 0.45, cx + u * 0.45), poly([(cx - u * 0.36, fy - u * 0.9), (cx + u * 0.36, fy - u * 0.9),
                                                               (cx + u * 0.46, fy), (cx - u * 0.46, fy)]))
        shaded_ball(L, cx, fy - u * 1.05, u * 0.52, u * 0.46, col, rim)
        for i in range(7):
            a = math.pi * (0.2 + i * 0.1)
            L.over(C('#e2b45f'), ell(cx + math.cos(a) * u * 0.38, fy - u * 1.12 + math.sin(a) * u * 0.32, u * 0.05, u * 0.05))
        hy = fy - u * 1.68
        for sd in (-1, 1):
            L.over(shade_x(col, cx - u * 0.6, cx + u * 0.6), poly([(cx + sd * u * 0.22, hy - u * 0.1), (cx + sd * u * 0.62, hy - u * 0.32),
                                                                 (cx + sd * u * 0.28, hy + u * 0.12)]))
        shaded_ball(L, cx, hy, u * 0.34, u * 0.33, col, rim)
        eyes(L, cx, hy, u * 0.12, u * 0.07)
        L.over(C('#c8323c'), poly([(cx - u * 0.2, hy - u * 0.25), (cx + u * 0.2, hy - u * 0.25), (cx + u * 0.16, hy - u * 0.52), (cx - u * 0.16, hy - u * 0.52)]))
        L.over(C('#e2b45f'), line([(cx + u * 0.1, hy - u * 0.52), (cx + u * 0.26, hy - u * 0.38)], 2.5 * s))
    elif kind == 'beetle':
        for sd in (-1, 1):
            L.over(dark, rect(cx + sd * u * 0.18 - u * 0.08, fy - u * 0.7, cx + sd * u * 0.18 + u * 0.08, fy))
        shaded_ball(L, cx, fy - u * 1.05, u * 0.5, u * 0.6, col, rim)
        L.over(C('#d9d2c6'), poly([(cx - u * 0.03, fy - u * 1.62), (cx + u * 0.03, fy - u * 1.62), (cx + u * 0.5, fy - u * 0.75), (cx - u * 0.5, fy - u * 0.75)]) * 0.35)
        L.over(dark * 0.6, line([(cx, fy - u * 1.6), (cx, fy - u * 0.5)], 3 * s))
        hy = fy - u * 1.75
        shaded_ball(L, cx, hy, u * 0.28, u * 0.26, col, rim)
        L.over(C('#f2d99a'), poly([(cx - u * 0.06, hy - u * 0.15), (cx + u * 0.06, hy - u * 0.15), (cx + u * 0.02, hy - u * 0.7)]))
        for sd in (-1, 1):
            L.over(gl, ell(cx + sd * u * 0.11, hy + u * 0.02, u * 0.055, u * 0.055)); L.add(gl * 0.5, glow(cx + sd * u * 0.11, hy, u * 0.15, 2))
        # a wooden practice sword
        L.over(C('#c9ccd4'), poly([(cx + u * 0.55, fy - u * 0.4), (cx + u * 0.62, fy - u * 0.4), (cx + u * 0.6, fy - u * 1.55), (cx + u * 0.57, fy - u * 1.6)]))
        L.over(C('#e2b45f'), rect(cx + u * 0.42, fy - u * 0.45, cx + u * 0.75, fy - u * 0.38))
    elif kind == 'wisp':
        cloak = poly([(cx, fy - u * 1.55), (cx + u * 0.55, fy), (cx - u * 0.55, fy)])
        L.over(shade_x(np.maximum(col, 0.18), cx - u * 0.5, cx + u * 0.5, 0.8, 1.6), cloak)
        for k in range(5):
            x = cx - u * 0.45 + k * u * 0.22
            L.over(C('#0d0f12'), poly([(x, fy), (x + u * 0.11, fy - u * 0.12), (x + u * 0.22, fy)]))
        L.over(C('#1c1716'), rect(cx - u * 0.24, fy - u * 1.62, cx + u * 0.24, fy - u * 1.55))
        L.over(gl, rect(cx - u * 0.19, fy - u * 2.0, cx + u * 0.19, fy - u * 1.62))
        L.add(gl * 0.9, glow(cx, fy - u * 1.8, u * 1.0, 2.2))
        L.over(C('#1c1716'), poly([(cx - u * 0.27, fy - u * 2.0), (cx + u * 0.27, fy - u * 2.0), (cx, fy - u * 2.28)]))
        for sd in (-1, 1):
            L.over(C('#0b0b0b'), ell(cx + sd * u * 0.08, fy - u * 1.83, u * 0.04, u * 0.05))
    elif kind == 'antler':
        L.over(shade_x(col, cx - u * 0.35, cx + u * 0.35), poly([(cx - u * 0.26, fy - u * 1.1), (cx + u * 0.26, fy - u * 1.1), (cx + u * 0.34, fy), (cx - u * 0.34, fy)]))
        L.over(C('#8cbf66'), rect(cx - u * 0.35, fy - u * 0.95, cx + u * 0.35, fy - u * 0.85))
        hy = fy - u * 1.42
        shaded_ball(L, cx, hy, u * 0.3, u * 0.36, np.minimum(1, col * 1.15), rim)
        eyes(L, cx, hy - u * 0.02, u * 0.12, u * 0.07)
        for sd in (-1, 1):
            br = [(cx + sd * u * 0.14, hy - u * 0.3), (cx + sd * u * 0.32, hy - u * 0.62), (cx + sd * u * 0.48, hy - u * 0.92)]
            L.over(C('#6f4d34'), line(br, 4 * s))
            L.over(C('#6f4d34'), line([br[1], (cx + sd * u * 0.58, hy - u * 0.6)], 3 * s))
            for (x, y) in br[1:] + [(cx + sd * u * 0.58, hy - u * 0.6)]:
                shaded_ball(L, x, y, u * 0.1, u * 0.09, (0.45, 0.75, 0.35))
            L.over(gl, ell(cx + sd * u * 0.5, hy - u * 0.97, u * 0.07, u * 0.07)); L.add(gl * 0.6, glow(cx + sd * u * 0.5, hy - u * 0.97, u * 0.2, 2))
    elif kind == 'mushroom':
        by = fy - u * 0.52
        shaded_ball(L, cx, by, u * 0.5, u * 0.52, col, rim)
        eyes(L, cx, by - u * 0.08, u * 0.17, u * 0.09)
        for sd in (-1, 1):
            L.over(C('#ff9d9d'), ell(cx + sd * u * 0.3, by + u * 0.08, u * 0.08, u * 0.05) * 0.8)
        cap = ell(cx, by - u * 0.42, u * 0.78, u * 0.45) * (YY < by - u * 0.3)
        L.over(shade_x(C('#d94d4d'), cx - u * 0.8, cx + u * 0.8), cap)
        for dx, dy, r in ((-0.4, -0.55, 0.1), (0.05, -0.72, 0.12), (0.45, -0.52, 0.09), (-0.15, -0.45, 0.07)):
            L.over(C('#fff6e6'), ell(cx + dx * u, by + dy * u, r * u, r * u * 0.8) * cap)
        # a little teacup
        L.over(C('#f6efe4'), ell(cx + u * 0.6, by + u * 0.15, u * 0.15, u * 0.12) * (YY > by + u * 0.1))
        L.over(C('#f6efe4'), line([(cx + u * 0.75 + u * 0.06 * math.cos(a), by + u * 0.2 + u * 0.06 * math.sin(a)) for a in np.linspace(-1.4, 1.4, 12)], 2 * s))
    elif kind == 'cube':
        by = fy - u * 0.35
        L.over(shade_x(col, cx - u * 0.3, cx + u * 0.3), poly([(cx, by - u * 0.85), (cx + u * 0.32, by - u * 0.4), (cx, by + u * 0.05), (cx - u * 0.32, by - u * 0.4)]))
        L.add(gl * 0.4, glow(cx, by - u * 0.35, u * 0.6, 2))
        ring = ell(cx, by - u * 0.4, u * 0.5, u * 0.12) * (1 - ell(cx, by - u * 0.4, u * 0.45, u * 0.09))
        L.over(gl, ring * 0.9)
        hc = np.minimum(1, col * 1.15)
        hy = fy - u * 1.6; hs = u * 0.36
        L.over(hc * 1.12, poly([(cx - hs, hy - hs * 0.6), (cx, hy - hs * 1.05), (cx + hs, hy - hs * 0.6), (cx, hy - hs * 0.15)]))
        L.over(hc * 0.8, poly([(cx - hs, hy - hs * 0.6), (cx, hy - hs * 0.15), (cx, hy + hs * 0.95), (cx - hs, hy + hs * 0.5)]))
        L.over(hc * 0.62, poly([(cx + hs, hy - hs * 0.6), (cx, hy - hs * 0.15), (cx, hy + hs * 0.95), (cx + hs, hy + hs * 0.5)]))
        L.over(gl, poly([(cx - hs * 0.8, hy + hs * 0.05), (cx - hs * 0.1, hy + hs * 0.4), (cx - hs * 0.1, hy + hs * 0.55), (cx - hs * 0.8, hy + hs * 0.2)]))
        L.add(gl * 0.5, glow(cx - hs * 0.45, hy + hs * 0.3, u * 0.3, 2))
        for sd in (-1, 1):
            L.over(gl, rect(cx + sd * u * 0.55 - u * 0.07, by - u * 0.55, cx + sd * u * 0.55 + u * 0.07, by - u * 0.41))
    else:   # bean
        by = fy - u * 0.75
        L.over(C('#bfc0cc'), ell(cx, fy - u * 0.08, u * 0.26, u * 0.1))
        shaded_ball(L, cx, by, u * 0.5, u * 0.68, col, rim)
        eyes(L, cx, by - u * 0.22, u * 0.18, u * 0.11)
        L.over(C('#ff6f86'), ell(cx, by + u * 0.02, u * 0.08, u * 0.05))
        for sd in (-1, 1):
            tip = (cx + sd * u * 0.32, by - u * 1.15)
            L.over(C('#4a4a55'), line([(cx + sd * u * 0.14, by - u * 0.6), tip], 2.5 * s))
            L.over(gl, ell(tip[0], tip[1], u * 0.08, u * 0.08)); L.add(gl * 0.6, glow(tip[0], tip[1], u * 0.22, 2))
    return L


# ------------------------------------------------------------------ helpers for landscapes
def ridge(y0, amp, seed, scale=260, octaves=4):
    """a hill line across the picture: y of the top edge for every x"""
    n = noise(scale, octaves, seed, W, 8)[4]
    return y0 - amp * (n - 0.5) * 2


def fill_below(top):
    return np.clip(YY - top[None, :] + 0.5, 0, 1)


def save(L, d, name, meta, opaque=False):
    T.OUT = d
    T.Layer.save(L, name, meta, crop=not opaque, opaque=opaque)
    if opaque:      # a full-screen backdrop is kept as a small JPEG
        p = d / f'{name}.png'
        Image.open(p).convert('RGB').save(d / f'{name}.jpg', quality=90)
        p.unlink()
        meta[name]['file'] = f'{name}.jpg'
    else:
        meta[name]['file'] = f'{name}.png'


# ------------------------------------------------------------------ scene A: the vista
def scene_a(p, d, meta):
    pid = p['id']
    zen, hor = C(p['sky'][0]), C(p['sky'][1])
    atmo = C(p['atmo'])
    low, high, rock, acc = [C(c) for c in p['ground']]
    kind, cols, gl = HOSTS[pid]
    gl = np.asarray(gl, np.float32)
    rng = np.random.default_rng(abs(hash(pid)) % 9999)
    # sky
    L = Layer()
    t = YY / H
    top = mix(C('#060914'), zen, 0.18)
    mid = mix(C('#0d1628'), zen, 0.3)
    bot = mix(C('#16303a'), atmo, 0.35)
    col = np.where((t < 0.55)[..., None], top + (mid - top) * (t / 0.55)[..., None], mid + (bot - mid) * ((t - 0.55) / 0.45)[..., None])
    col = col + atmo * 0.22 * (glow(1180, 560, 950, 1.6))[..., None]
    n = noise(360, 5, 3 + len(pid))
    col = col + mix(zen, atmo, 0.5) * 0.3 * (smooth(0.5, 0.75, n) * (1 - t) * 0.6)[..., None]
    col = col + (noise(3, 1, 5) - 0.5)[..., None] * 0.012
    L.rgb = col.astype(np.float32); L.a[:] = 1
    stars = np.zeros((H, W), np.float32)
    for _ in range(700):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.8)
        stars[int(y), int(x)] = max(stars[int(y), int(x)], rng.uniform(0.15, 0.7) ** 1.6)
    L.rgb += np.clip(ndimage.gaussian_filter(stars, 0.6) * 3.2, 0, 1)[..., None] * C('#fff3dc')
    for _ in range(7):
        x, y, s = rng.uniform(60, 900), rng.uniform(30, 420), rng.uniform(0.5, 1.0)
        dx, dy = np.abs(XX - x), np.abs(YY - y)
        cross = np.exp(-dy ** 2 / 1.2) * np.exp(-dx / (12 * s)) + np.exp(-dx ** 2 / 1.2) * np.exp(-dy / (12 * s))
        L.rgb += (np.clip(cross, 0, 1) * 0.9 + glow(x, y, 14 * s, 2) * 0.8)[..., None] * C('#fff1d0')
    save(L, d, 'a_sky', meta, opaque=True)
    # the planet, big, lower right, with its ring if it has one
    PX, PY, PR = 1150, 600, 430
    L = Layer()
    tilt = math.radians(-14)
    ca, sa = math.cos(tilt), math.sin(tilt)
    lx = (XX - PX) * ca + (YY - PY) * sa
    ly = -(XX - PX) * sa + (YY - PY) * ca
    if pid in RINGED:
        rr = np.hypot(lx / (PR * 1.75), ly / (PR * 0.36))
        band = smooth(0.78, 0.8, rr) * (1 - smooth(0.98, 1.0, rr))
        stripes = 0.75 + 0.25 * np.sin(rr * 60)
        rc = mix(acc, high, 0.4) * stripes[..., None]
        L.over(rc * 0.85, band * (ly < 0) * 0.9)
    nx, ny = (XX - PX) / PR, (YY - PY) / PR
    r2 = nx * nx + ny * ny
    nz = np.sqrt(np.clip(1 - r2, 0, 1))
    Lt = np.array([-0.62, -0.5, 0.6]); Lt /= np.linalg.norm(Lt)
    dif = np.clip(nx * Lt[0] + ny * Lt[1] + nz * Lt[2], 0, 1)
    u = np.arcsin(np.clip(nx / np.maximum(np.sqrt(np.clip(1 - ny ** 2, 0, 1)), 1e-3), -1, 1)) / math.pi + 0.5
    v = np.arcsin(np.clip(ny, -1, 1)) / math.pi + 0.5
    big = noise(240, 6, 21 + len(pid) * 3, 1024, 512)
    land = ndimage.map_coordinates(big, [v * 511, u * 1023], order=1)
    cl = noise(45, 5, 33 + len(pid), 1024, 512)
    cloud = ndimage.map_coordinates(cl, [v * 511, (u * 1023 + 40) % 1023], order=1)
    surf = mix(rock * 0.7, low, smooth(0.3, 0.55, land)[..., None])
    surf = mix(surf, high, smooth(0.56, 0.72, land)[..., None])
    surf = mix(surf, acc, (smooth(0.74, 0.8, land) * 0.6)[..., None])
    cw = smooth(0.6, 0.75, cloud) * 0.45
    surf = surf * (1 - cw[..., None]) + mix(C('#f2ecdc'), hor, 0.25) * cw[..., None]
    lit = 0.16 + 0.95 * smooth(0.0, 0.85, dif) ** 0.9
    pc = surf * lit[..., None] + mix(C('#0c1a2a'), zen, 0.3) * (1 - lit)[..., None] * 0.55
    pc += ((1 - nz) ** 3.5 * smooth(0.0, 0.5, dif + 0.15))[..., None] * mix(C('#f4e7b8'), atmo, 0.5) * 0.9
    pc += ((1 - nz) ** 2 * 0.3)[..., None] * atmo
    edge = np.clip((1 - np.sqrt(r2)) * PR + 0.5, 0, 1)
    L.over(pc * 0.86, edge)
    dd = (np.sqrt(r2) - 1) * PR
    halo = np.exp(-np.maximum(dd, 0) / 24) * (dd > -1) * (1 - edge) * 0.65 * (0.35 + 0.65 * smooth(-0.6, 0.6, -(nx * 0.8 + ny * 0.6)))
    L.over(atmo, halo)
    if pid in RINGED:
        rr = np.hypot(lx / (PR * 1.75), ly / (PR * 0.36))
        band = smooth(0.78, 0.8, rr) * (1 - smooth(0.98, 1.0, rr))
        stripes = 0.75 + 0.25 * np.sin(rr * 60)
        rc = mix(acc, high, 0.4) * stripes[..., None]
        L.over(rc, band * (ly >= 0) * 0.92)
    save(L, d, 'a_planet', meta)
    # far clouds, tinted by the planet's horizon
    T.CL_TOP, T.CL_MID, T.CL_LOW = mix(C('#f3e6bd'), hor, 0.35), mix(C('#c9cfb4'), atmo, 0.3), mix(C('#56727a'), zen, 0.3)
    L = Layer()
    blobs = T.bank(660, 1700, 830, 0, 70, 95, 150, 4, 1) + T.bank(220, 560, 720, 0, 25, 45, 70, 5, 1)
    T.billows(L, blobs, warm=0.8)
    L.rgb = L.rgb * 0.6 + mix(C('#2d5560'), zen, 0.4) * 0.4
    save(L, d, 'a_clouds_far', meta)
    L = Layer()
    blobs = T.bank(800, 1700, 1000, 0, 50, 120, 180, 8, 1)
    T.billows(L, blobs, warm=0.92)
    save(L, d, 'a_clouds_near', meta)
    # the stone ledge, with a lantern post
    L = Layer()
    sface, sdark = mix(C('#1b2a2e'), rock, 0.25), mix(C('#0e171b'), rock, 0.15)
    stop = mix(C('#33494a'), rock, 0.35)
    LX, LY = 830, 690
    face = poly([(0, LY + 22), (LX + 10, LY + 22), (LX + 10, LY + 70), (LX + 50, LY + 70), (LX + 50, H), (0, H)])
    L.over(sface + (sdark - sface) * smooth(LY, H, YY)[..., None], face)
    L.over(stop + (mix(C('#5b7a72'), atmo, 0.3) - stop) * glow(720, LY, 360, 1.5)[..., None] * 0.6,
           poly([(0, LY), (LX, LY), (LX + 10, LY + 10), (LX + 10, LY + 24), (0, LY + 24)]))
    L.over(mix(C('#9cc2b4'), atmo, 0.4), line([(0, LY + 1), (LX, LY + 1), (LX + 10, LY + 11)], 2) * 0.7)
    jl = np.zeros((H, W), np.float32)
    for x in (130, 290, 450, 610, 770):
        jl = np.maximum(jl, line([(x, LY + 24), (x, H)], 2))
    jl = np.maximum(jl, line([(0, LY + 110), (LX + 10, LY + 110)], 2))
    L.over(sdark, jl * 0.8)
    for x0 in (180, 500):
        L.over(C('#d9a35f') * 0.6, line([(x0 + 40 + 16 * math.cos(a), LY + 160 + 16 * math.sin(a)) for a in np.linspace(0, 6.3, 40)], 1.6))
    # lantern on a post at the edge
    lx0 = 90
    L.over(C('#1a2328'), rect(lx0 - 5, LY - 190, lx0 + 5, LY))
    L.over(C('#1a2328'), line([(lx0, LY - 188), (lx0 + 50, LY - 188), (lx0 + 50, LY - 172)], 4))
    L.over(C('#ffd27a'), ell(lx0 + 50, LY - 150, 12, 17))
    L.over(C('#2a2a30'), rect(lx0 + 36, LY - 172, lx0 + 64, LY - 166))
    L.add(C('#ffb45a') * 0.8, glow(lx0 + 50, LY - 150, 130, 2))
    # bushes with glowing flowers in the planet's accent colour
    leaf = mix(C('#2b4a3e'), low, 0.35)
    for _ in range(40):
        x, y, rr = rng.uniform(-20, 210), rng.uniform(LY + 40, H + 10), rng.uniform(15, 34)
        a = rng.uniform(0, 6.28)
        pts = [(x + rr * math.cos(a + tt) * (1.0 if k % 2 == 0 else 0.45), y + rr * math.sin(a + tt) * (1.0 if k % 2 == 0 else 0.45))
               for k, tt in enumerate(np.linspace(0, 6.28, 9)[:-1])]
        L.over(leaf * rng.uniform(0.8, 1.2), poly(pts))
    fl = np.zeros((H, W), np.float32)
    for _ in range(36):
        fl = np.maximum(fl, ell(rng.uniform(0, 200), rng.uniform(LY + 50, H - 10), 4, 6))
    L.over(mix(acc, C('#ffffff'), 0.3), fl)
    L.add(acc * 0.55, ndimage.gaussian_filter(fl, 6) * 3)
    save(L, d, 'a_ledge', meta)
    rim = mix(C('#9fe0d0'), atmo, 0.5)
    for i, (hx, sc) in enumerate(((540, 1.55), (330, 1.35), (735, 1.3))):
        Lh = host(kind, cols[i], gl, hx, LY + 4, sc, rim)
        save(Lh, d, f'a_host{i}', meta)
        meta[f'a_host{i}']['foot'] = [hx, LY + 4]
    meta['_a'] = dict(planet=[PX, PY, PR], lantern=[lx0 + 50, LY - 150])


# ------------------------------------------------------------------ scene B: the land, with its main building
def landmark(L, F, pid, p, x, y):
    """the planet's main building standing on the ground at (x, y). F collects floating parts that bob."""
    low, high, rock, acc = [C(c) for c in p['ground']]
    warm = C('#ffd27a')
    def win(x0, y0, w, h):
        L.over(warm, rect(x0, y0, x0 + w, y0 + h)); L.add(C('#ffb45a') * 0.35, glow(x0 + w / 2, y0 + h / 2, 30, 2))
    if pid == 'hearth':       # a log cabin with a smoking chimney and a ship pad beside it
        L.over(shade_x(C('#8a5a3a'), x - 120, x + 120), rect(x - 120, y - 120, x + 120, y))
        for k in range(6):
            L.over(C('#5a3a26'), rect(x - 120, y - 120 + k * 20, x + 120, y - 118 + k * 20))
        L.over(shade_x(C('#4a6a3a'), x - 150, x + 150), poly([(x - 150, y - 115), (x, y - 220), (x + 150, y - 115)]))
        L.over(C('#6e6156'), rect(x + 60, y - 240, x + 92, y - 170))
        win(x - 80, y - 85, 38, 36); win(x + 42, y - 85, 38, 36)
        L.over(C('#5a3a26'), rect(x - 18, y - 70, x + 18, y))
        L.over(C('#9aa3ad'), ell(x + 260, y - 6, 90, 16))
        L.over(C('#f2c14e'), ell(x + 260, y - 6, 90, 16) * (1 - ell(x + 260, y - 6, 80, 12)))
    elif pid == 'lumen':      # a crystal spire with floating game cards round it
        for k, (dx, h, w) in enumerate(((0, 330, 70), (-70, 200, 45), (75, 230, 50), (-130, 120, 32), (135, 140, 34))):
            g = poly([(x + dx - w, y), (x + dx - w * 0.6, y - h * 0.8), (x + dx, y - h), (x + dx + w * 0.6, y - h * 0.8), (x + dx + w, y)])
            L.over(shade_x(mix(high, acc, 0.35), x + dx - w, x + dx + w, 0.55, 1.25), g)
            L.over(C('#ffffff'), line([(x + dx - w * 0.6, y - h * 0.8), (x + dx, y - h)], 2) * 0.5)
        L.add(acc * 0.5, glow(x, y - 200, 260, 2))
        for k in range(6):
            a = k / 6 * math.tau
            cx, cy = x + math.cos(a) * 230, y - 210 + math.sin(a) * 70
            F.over(C('#f6f0ff'), rect(cx - 22, cy - 30, cx + 22, cy + 30))
            F.over(mix(acc, C('#6a5bd6'), k / 6), rect(cx - 18, cy - 26, cx + 18, cy + 14))
            F.add(acc * 0.3, glow(cx, cy, 50, 2))
    elif pid == 'bazaar':     # striped market tents under bunting
        for k, (dx, c1) in enumerate(((-200, '#c8323c'), (0, '#e8a33a'), (200, '#3a8ac8'))):
            tx = x + dx
            L.over(C('#7a5030'), rect(tx - 85, y - 100, tx + 85, y))
            st = (np.floor((XX - tx) / 24) % 2)[...]
            roof = poly([(tx - 105, y - 95), (tx, y - 190), (tx + 105, y - 95)])
            L.over(mix(C(c1), C('#f6ecd8'), st[..., None] * 0.85), roof)
            L.over(C('#3a2618'), rect(tx - 70, y - 90, tx + 70, y - 10) * 0.6)
            for j in range(4):
                L.over(mix(acc, C('#ffd27a'), j / 4), ell(tx - 45 + j * 30, y - 40, 11, 11))
        pts = [(x - 330 + k * 22, y - 215 + 30 * math.sin(k / 30 * math.pi)) for k in range(31)]
        L.over(C('#3a2618'), line(pts, 2))
        for k in range(0, 31, 2):
            px_, py_ = pts[k]
            F.over(C(['#c8323c', '#e8a33a', '#3a8ac8', '#f6ecd8'][k % 4]), poly([(px_ - 8, py_), (px_ + 8, py_), (px_, py_ + 18)]))
    elif pid == 'ironpeak':   # a round stone arena with banners
        L.over(shade_x(mix(rock, C('#6a5a5a'), 0.5), x - 230, x + 230), poly([(x - 230, y), (x - 210, y - 150), (x + 210, y - 150), (x + 230, y)]))
        for k in range(9):
            ax = x - 180 + k * 45
            L.over(C('#2a1a1a'), ell(ax, y - 75, 14, 30) * (YY > y - 92))
            L.over(C('#2a1a1a'), rect(ax - 14, y - 75, ax + 14, y - 30))
        L.over(mix(rock, C('#ffffff'), 0.15), rect(x - 215, y - 160, x + 215, y - 148))
        for k in range(5):
            bx = x - 180 + k * 90
            L.over(C('#3a2a2a'), rect(bx - 2, y - 250, bx + 2, y - 150))
            F.over(C(['#b8483a', '#3a4a7a', '#f08a4b'][k % 3]), poly([(bx + 2, y - 248), (bx + 52, y - 238), (bx + 2, y - 205)]))
        L.add(acc * 0.25, glow(x, y - 100, 260, 2))
    elif pid == 'hollowmoon':  # a crooked house with glowing windows and lanterns
        hx = x
        L.over(shade_x(C('#2a2630'), hx - 110, hx + 110, 0.7, 1.3), poly([(hx - 110, y), (hx - 100, y - 170), (hx + 105, y - 180), (hx + 115, y)]))
        L.over(C('#17131c'), poly([(hx - 135, y - 160), (hx - 10, y - 300), (hx + 130, y - 175)]))
        L.over(C('#2a2630'), poly([(hx + 20, y - 240), (hx + 25, y - 360), (hx + 75, y - 350), (hx + 70, y - 210)]))
        L.over(C('#17131c'), poly([(hx + 12, y - 350), (hx + 50, y - 420), (hx + 90, y - 345)]))
        for (wx, wy) in ((-70, -130), (40, -135), (-20, -70), (40, -300)):
            L.over(C('#c8f0a0'), rect(hx + wx, y + wy, hx + wx + 28, y + wy + 34))
            L.add(C('#8fe08a') * 0.5, glow(hx + wx + 14, y + wy + 17, 60, 2))
        L.over(C('#0e0b12'), rect(hx - 20, y - 60, hx + 12, y))
        for lx_ in (-230, 200, 300):
            L.over(C('#141016'), rect(x + lx_ - 3, y - 120, x + lx_ + 3, y))
            F.over(C('#c8f0a0'), ell(x + lx_, y - 128, 10, 13))
            F.add(C('#8fe08a') * 0.6, glow(x + lx_, y - 128, 70, 2))
    elif pid == 'bloomfall':  # a lodge under a huge blossom tree
        L.over(C('#5a3a28'), poly([(x + 120, y), (x + 140, y - 260), (x + 170, y - 260), (x + 200, y)]))
        for k in range(26):
            r = np.random.default_rng(k)
            bx, by, br = x + 155 + r.uniform(-170, 170), y - 300 + r.uniform(-110, 60), r.uniform(45, 80)
            L.over(mix(C('#ec92c4'), C('#ffd0e0'), r.uniform(0, 1)) * (0.75 + 0.3 * smooth(bx + br, bx - br, XX))[..., None], ell(bx, by, br, br * 0.85))
        L.over(shade_x(C('#8a6a4a'), x - 140, x + 60), rect(x - 140, y - 100, x + 60, y))
        L.over(shade_x(C('#4f8a3c'), x - 170, x + 90), poly([(x - 170, y - 95), (x - 40, y - 180), (x + 90, y - 95)]))
        win(x - 110, y - 70, 34, 30); win(x + 10, y - 70, 34, 30)
        # a deer in the meadow
        dx_, dy_ = x - 320, y + 10
        L.over(C('#a8784a'), ell(dx_, dy_ - 50, 46, 22))
        for k in (-30, -15, 22, 35):
            L.over(C('#8a5e3a'), rect(dx_ + k - 3, dy_ - 40, dx_ + k + 3, dy_))
        L.over(C('#a8784a'), poly([(dx_ + 36, dy_ - 60), (dx_ + 52, dy_ - 100), (dx_ + 64, dy_ - 96), (dx_ + 50, dy_ - 55)]))
        L.over(C('#a8784a'), ell(dx_ + 62, dy_ - 102, 14, 10))
        L.over(C('#6f4d34'), line([(dx_ + 58, dy_ - 110), (dx_ + 50, dy_ - 140), (dx_ + 40, dy_ - 150)], 2.5))
        L.over(C('#6f4d34'), line([(dx_ + 66, dy_ - 110), (dx_ + 74, dy_ - 140), (dx_ + 86, dy_ - 148)], 2.5))
    elif pid == 'kettle':     # a teapot-shaped tea house with steam
        L.over(shade_x(C('#e8d8c0'), x - 150, x + 150), ell(x, y - 110, 150, 115) * (YY < y))
        L.over(shade_x(C('#c46a4a'), x - 130, x + 130), ell(x, y - 205, 120, 45) * (YY < y - 190))
        L.over(C('#c46a4a'), ell(x, y - 252, 20, 14))
        L.over(shade_x(C('#e8d8c0'), x + 130, x + 240), poly([(x + 130, y - 120), (x + 215, y - 200), (x + 240, y - 190), (x + 150, y - 70)]))
        hm = ell(x - 165, y - 115, 50, 60) * (1 - ell(x - 165, y - 115, 30, 40))
        L.over(C('#d9c8b0'), hm)
        L.over(C('#8a5a2a'), ell(x, y - 30, 26, 34) * (YY < y))
        win(x - 95, y - 140, 34, 30); win(x + 60, y - 140, 34, 30)
        L.over(C('#c46a4a'), rect(x - 150, y - 100, x + 150, y - 92) * ell(x, y - 110, 150, 115))
    elif pid == 'tessera':    # an observatory dome with floating cubes
        L.over(shade_x(C('#2e6a72'), x - 120, x + 120), rect(x - 120, y - 140, x + 120, y))
        dome = ell(x, y - 140, 125, 115) * (YY < y - 138)
        L.over(shade_x(C('#b9f0e0'), x - 125, x + 125, 0.6, 1.1), dome)
        L.over(C('#14353b'), poly([(x - 18, y - 250), (x + 18, y - 250), (x + 12, y - 140), (x - 12, y - 140)]))
        L.over(C('#3a4a52'), poly([(x - 10, y - 230), (x + 120, y - 320), (x + 132, y - 300), (x + 4, y - 212)]))
        win(x - 80, y - 90, 30, 40); win(x + 50, y - 90, 30, 40)
        for k, (cx, cy, s) in enumerate(((x - 260, y - 260, 40), (x + 250, y - 300, 34), (x - 180, y - 380, 26), (x + 330, y - 160, 30), (x + 120, y - 430, 22))):
            c = mix(C('#3fb7b0'), C('#8a7af0'), k / 5)
            F.over(c * 1.1, poly([(cx - s, cy - s * 0.5), (cx, cy - s), (cx + s, cy - s * 0.5), (cx, cy)]))
            F.over(c * 0.8, poly([(cx - s, cy - s * 0.5), (cx, cy), (cx, cy + s), (cx - s, cy + s * 0.5)]))
            F.over(c * 0.6, poly([(cx + s, cy - s * 0.5), (cx, cy), (cx, cy + s), (cx + s, cy + s * 0.5)]))
            F.add(C('#7ff0e0') * 0.25, glow(cx, cy, s * 2.2, 2))
    else:                     # skyhop: floating jump platforms with a spring and coins
        for k, (cx, cy, w) in enumerate(((x - 260, y - 120, 110), (x - 40, y - 230, 120), (x + 200, y - 330, 110), (x + 380, y - 200, 90))):
            F.over(shade_x(C('#7ac86a'), cx - w, cx + w), ell(cx, cy, w, 22) * (YY < cy + 2))
            F.over(shade_x(C('#8a6a4a'), cx - w, cx + w), poly([(cx - w, cy), (cx + w, cy), (cx + w * 0.5, cy + 50), (cx, cy + 70), (cx - w * 0.5, cy + 50)]))
            F.over(C('#ffd36b'), ell(cx, cy - 60, 12, 14))
            F.add(C('#ffd36b') * 0.4, glow(cx, cy - 60, 40, 2))
        L.over(C('#c8c8d8'), line([(x - 260 + 6 * math.sin(k), y - 50 - k * 6) for k in range(12)], 6))
        L.over(C('#ff6f86'), rect(x - 285, y - 125, x - 235, y - 115))


def scene_b(p, d, meta):
    pid = p['id']
    zen, hor = C(p['sky'][0]), C(p['sky'][1])
    atmo = C(p['atmo'])
    low, high, rock, acc = [C(c) for c in p['ground']]
    kind, cols, gl = HOSTS[pid]
    dark_world = pid == 'hollowmoon'
    # sky with a sun glow and soft painted cloud streaks
    L = Layer()
    t = YY / H
    col = mix(zen, hor, smooth(0.0, 0.78, t)[..., None] ** 1.2)
    col = col + mix(C('#fff2d0'), hor, 0.3) * (glow(1250, 300, 520, 1.8) * (0.25 if dark_world else 0.55))[..., None]
    n = noise(200, 5, 7 + len(pid))
    streak = smooth(0.55, 0.72, n) * smooth(0.05, 0.25, t) * (1 - smooth(0.55, 0.7, t))
    col = mix(col, mix(C('#ffffff'), hor, 0.35), (streak * (0.25 if dark_world else 0.55))[..., None])
    col = col + (noise(3, 1, 5) - 0.5)[..., None] * 0.01
    L.rgb = col.astype(np.float32); L.a[:] = 1
    if dark_world:   # night stars and a pale moon
        rng = np.random.default_rng(3)
        st = np.zeros((H, W), np.float32)
        for _ in range(500):
            st[int(rng.uniform(0, H * 0.6)), int(rng.uniform(0, W))] = rng.uniform(0.2, 0.8)
        L.rgb += np.clip(ndimage.gaussian_filter(st, 0.6) * 3, 0, 1)[..., None] * C('#e8f0e0')
        L.over(C('#dfe8d0'), ell(1250, 230, 70, 70)); L.add(C('#c8f0a0') * 0.3, glow(1250, 230, 260, 2))
    save(L, d, 'b_sky', meta, opaque=True)
    haze = mix(hor, zen, 0.2)
    # far hills
    L = Layer()
    top = ridge(560, 90, 11 + len(pid), 300)
    L.over(mix(rock, haze, 0.6), fill_below(top))
    top2 = ridge(610, 60, 21 + len(pid), 220)
    L.over(mix(mix(rock, high, 0.4), haze, 0.45), fill_below(top2))
    save(L, d, 'b_far', meta)
    # the landmark (and the floating bits) on the middle hill
    L = Layer(); F = Layer()
    mx, my = 1000, 690
    landmark(L, F, pid, p, mx, my)
    save(L, d, 'b_landmark', meta)
    if F.a.max() > 0.01:
        save(F, d, 'b_float', meta)
    # middle hill
    L = Layer()
    top = ridge(700, 45, 31 + len(pid), 260)
    hc = mix(high, haze, 0.15) * (0.85 + 0.25 * smooth(900, 500, YY))[..., None]
    L.over(hc, fill_below(top))
    rng = np.random.default_rng(5 + len(pid))
    for _ in range(14):   # little trees or stones along the hill
        x = rng.uniform(0, W)
        if abs(x - mx) < 330:
            continue
        y = top[int(min(W - 1, max(0, x)))] + 6
        if pid in ('tessera', 'ironpeak', 'lumen'):
            L.over(mix(rock, high, 0.3) * 0.8, poly([(x - 18, y), (x - 8, y - 36), (x + 10, y - 30), (x + 20, y)]))
        else:
            L.over(C('#3a2a1e'), rect(x - 3, y - 30, x + 3, y))
            tree = mix(low, C('#1e3a2a'), 0.35) if pid != 'bloomfall' else mix(C('#ec92c4'), low, 0.3)
            L.over(tree * (0.8 + 0.3 * smooth(x + 30, x - 30, XX))[..., None], ell(x, y - 52, 30, 36))
    save(L, d, 'b_mid', meta)
    # near ground with grass and flowers
    L = Layer()
    top = ridge(790, 30, 41 + len(pid), 400, 3)
    gc = mix(low, C('#000000'), 0.15) * (1.05 - 0.35 * smooth(790, 900, YY))[..., None]
    L.over(gc, fill_below(top))
    gr = np.zeros((H, W), np.float32)
    for _ in range(160):
        x = rng.uniform(0, W); y = top[int(x)] + rng.uniform(4, 90)
        gr = np.maximum(gr, line([(x, y), (x + rng.uniform(-6, 6), y - rng.uniform(10, 24))], 2))
    L.over(mix(low, C('#ffffff'), 0.15), gr)
    fl = np.zeros((H, W), np.float32)
    for _ in range(50):
        x = rng.uniform(0, W); y = top[int(x)] + rng.uniform(6, 100)
        fl = np.maximum(fl, ell(x, y, 4, 4))
    L.over(acc, fl)
    if dark_world:
        L.add(C('#c8f0a0') * 0.4, ndimage.gaussian_filter(fl, 5) * 3)
    save(L, d, 'b_near', meta)
    # mist band for the moody worlds
    if pid in ('hollowmoon', 'tessera', 'lumen'):
        L = Layer()
        m = smooth(0.45, 0.7, noise(160, 4, 9)) * smooth(640, 720, YY) * (1 - smooth(780, 860, YY))
        L.over(mix(hor, C('#ffffff'), 0.3), m * 0.55)
        save(L, d, 'b_mist', meta)
    rim = mix(C('#ffffff'), hor, 0.5)
    for i, (hx, sc) in enumerate(((620, 1.7), (330, 1.45), (870, 1.35))):
        fy = int(top[hx]) + 40
        Lh = host(kind, cols[i], gl, hx, fy, sc, rim)
        save(Lh, d, f'b_host{i}', meta)
        meta[f'b_host{i}']['foot'] = [hx, fy]


def main(ids):
    for p in PLANETS:
        if ids and p['id'] not in ids:
            continue
        d = OUT_ROOT / p['id']
        d.mkdir(parents=True, exist_ok=True)
        meta = {}
        scene_a(p, d, meta)
        scene_b(p, d, meta)
        meta['_size'] = dict(w=W, h=H)
        (d / 'layers.json').write_text(json.dumps(meta, indent=1))
        print('done', p['id'])


if __name__ == '__main__':
    main(sys.argv[1:])
