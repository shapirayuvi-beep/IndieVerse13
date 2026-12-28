"""Paints the IndieVerse space sky: a deep blue night with a soft milky band, coloured nebula clouds (violet, teal,
rose and a little warm gold), dark dust lanes, thousands of stars of different colours, a few bright ones with a
glow, and four small distant galaxies. Saved as assets/sky/space.jpg in the layout the sky shader reads
(longitude across, latitude up). The sky is composed, not random: the bright warm core of the galaxy sits on the
band with dark dust lanes across it, a glowing nebula shell curls beside it, a huge ringed gas giant with two small
moons hangs far away on the other side, and one big spiral galaxy and four small ones float in the dark.
Everything is generated from shapes and noise, so it is original. Run:
    python3 tools/make_space_sky.py
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

W, H = 4096, 2048
OUT = Path(__file__).resolve().parent.parent / 'assets' / 'sky'
rng = np.random.default_rng(11)

# direction of every pixel (same mapping as the shader: u = atan(y, x) / 2pi + 0.5, v = asin(z) / pi + 0.5)
u = (np.arange(W, dtype=np.float32) + 0.5) / W
v = (np.arange(H, dtype=np.float32) + 0.5) / H
lon = (u - 0.5) * 2 * math.pi
lat = (v - 0.5) * math.pi
LON, LAT = np.meshgrid(lon, lat)
DX, DY, DZ = np.cos(LAT) * np.cos(LON), np.cos(LAT) * np.sin(LON), np.sin(LAT)


def noise3(scale, octaves, seed):
    """smooth value noise on the sphere (3D, so no seam and no pinch at the poles)"""
    r = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        g = int(scale * 2 ** o) + 2
        grid = r.random((g + 1, g + 1, g + 1)).astype(np.float32)
        X = (DX + 1) * 0.5 * (g - 1); Y = (DY + 1) * 0.5 * (g - 1); Z = (DZ + 1) * 0.5 * (g - 1)
        out += ndimage.map_coordinates(grid, [X, Y, Z], order=1, mode='wrap').astype(np.float32) * amp
        tot += amp; amp *= 0.5
    return out / tot


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def _dir(lon_deg, lat_deg):
    lo, la = math.radians(lon_deg), math.radians(lat_deg)
    return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)], np.float32)


def _frame(c, roll=0.0):
    """local coordinates round direction c: x, y on the sky (radians, small angles) and z = cos(angle)"""
    up = np.array([0, 0, 1.0], np.float32) if abs(c[2]) < 0.9 else np.array([1.0, 0, 0], np.float32)
    e1 = np.cross(up, c); e1 /= np.linalg.norm(e1); e2 = np.cross(c, e1)
    ca, sa = math.cos(roll), math.sin(roll)
    e1, e2 = e1 * ca + e2 * sa, -e1 * sa + e2 * ca
    z = DX * c[0] + DY * c[1] + DZ * c[2]
    x = (DX * e1[0] + DY * e1[1] + DZ * e1[2]) / np.maximum(z, 1e-3)
    y = (DX * e2[0] + DY * e2[1] + DZ * e2[2]) / np.maximum(z, 1e-3)
    return x, y, z


def galactic_core(img, nb):
    """the bright, warm heart of the galaxy on the band, crossed by dark dust"""
    c = _dir(35, 8)
    c = c - nb * (c @ nb); c /= np.linalg.norm(c)            # on the band itself
    ang = np.arccos(np.clip(DX * c[0] + DY * c[1] + DZ * c[2], -1, 1))
    band_d = np.abs(DX * nb[0] + DY * nb[1] + DZ * nb[2])
    bulge = np.exp(-(ang / 0.32) ** 2) * np.exp(-(band_d / 0.09) ** 2) + np.exp(-(ang / 0.12) ** 2) * 0.8
    halo = np.exp(-(ang / 0.7) ** 2) * np.exp(-(band_d / 0.25) ** 2)
    img += bulge[..., None] * np.array([1.0, 0.82, 0.58]) * 0.9 + halo[..., None] * np.array([0.6, 0.45, 0.5]) * 0.25
    lanes = smooth(0.48, 0.62, noise3(9, 4, 21)) * np.exp(-(band_d / 0.05) ** 2) * np.exp(-(ang / 0.6) ** 2)
    img *= (1 - 0.7 * lanes)[..., None]


def nebula_shell(img):
    """a glowing nebula shaped like a broken shell, rose outside and teal inside"""
    c = _dir(62, 20)
    x, y, z = _frame(c, 0.5)
    r = np.hypot(x, y * 1.2)
    n = noise3(8, 4, 31)
    shell = np.exp(-((r - 0.16) / (0.05 + 0.04 * n)) ** 2) * (z > 0) * smooth(0.25, 0.55, n)
    inner = np.exp(-(r / 0.12) ** 2) * (z > 0) * smooth(0.4, 0.7, noise3(12, 4, 33))
    img += shell[..., None] * np.array([0.95, 0.42, 0.55]) * 0.7 + inner[..., None] * np.array([0.25, 0.7, 0.75]) * 0.35


def gas_giant(img):
    """a huge, far away ringed gas giant with soft bands, lit from one side, and two small moons"""
    c = _dir(-128, -12)
    x, y, z = _frame(c, 0.35)
    R = 0.16
    r = np.hypot(x, y) / R
    on = (r < 1) & (z > 0)
    nz = np.sqrt(np.clip(1 - r * r, 0, 1))
    L = np.array([-0.65, 0.45, 0.6]); L /= np.linalg.norm(L)
    lam = np.clip((x / R) * L[0] + (y / R) * L[1] + nz * L[2], 0, 1)
    lat = y / R
    bands = 0.82 + 0.18 * np.sin(lat * 15 + 2.0 * noise3(14, 3, 41) * 3) + 0.06 * np.sin(lat * 41)
    tb = (0.5 + 0.5 * np.sin(lat * 6.0 + 1.5 * noise3(10, 3, 43)))[..., None]
    base = np.array([0.9, 0.84, 0.7]) * (1 - tb) + np.array([0.42, 0.68, 0.7]) * tb
    col = base * (bands * (0.06 + 0.95 * smooth(0.0, 0.9, lam) ** 0.8))[..., None]
    col += (1 - nz)[..., None] ** 3 * np.array([0.9, 0.7, 0.5]) * 0.5 * smooth(0.0, 0.4, lam)[..., None]
    edge = np.clip((1 - r) * R * 900, 0, 1) * (z > 0)
    # the ring: a tilted ellipse, its back half hidden by the planet
    tilt = 0.28
    rx, ry = x / R, y / R
    q = np.hypot(rx, ry / tilt)
    ring = (smooth(1.45, 1.5, q) - smooth(2.15, 2.25, q)) * (z > 0)
    ring *= 0.75 + 0.25 * np.sin(q * 40)
    ring *= np.where((r < 1) & (ry < 0), 0.0, 1.0)       # behind the planet on the upper side
    shadow = np.where((ry > 0) & (np.abs(rx) < 0.95) & (ry < 0.6), 0.35, 1.0)
    rc = np.array([0.95, 0.86, 0.7]) * 0.75
    img[:] = img * (1 - edge[..., None]) + col * edge[..., None]
    img += (ring * shadow)[..., None] * rc * 0.8
    img += (np.exp(-np.maximum(r - 1, 0) * 40) * (r > 1) * (z > 0) * 0.25)[..., None] * np.array([0.9, 0.7, 0.5])
    for (ox, oy, mr, mc) in ((2.6, 0.9, 0.12, (0.75, 0.72, 0.7)), (-2.3, -1.4, 0.08, (0.8, 0.66, 0.55))):
        mx, my = x / R - ox, y / R - oy
        mr2 = np.hypot(mx, my) / mr
        m_on = np.clip((1 - mr2) * 30, 0, 1) * (z > 0)
        mnz = np.sqrt(np.clip(1 - mr2 ** 2, 0, 1))
        ml = np.clip(mx / mr * L[0] + my / mr * L[1] + mnz * L[2], 0, 1)
        mcol = np.array(mc) * (0.05 + 0.95 * ml)[..., None]
        img[:] = img * (1 - m_on[..., None]) + mcol * m_on[..., None]


def big_spiral(img):
    c = _dir(150, 34)
    x, y, z = _frame(c, 1.1)
    X = x / 0.085; Y = y / 0.085 * 2.0
    rr = np.hypot(X, Y) + 1e-4
    th = np.arctan2(Y, X)
    arms = 0.5 + 0.5 * np.cos(2 * th - 5.5 * np.log(rr))
    g = (np.exp(-rr * 2.0) * (0.3 + 0.7 * arms) + np.exp(-(rr / 0.15) ** 2) * 1.0) * (z > 0)
    img += g[..., None] * np.array([1.0, 0.9, 0.8]) * 0.55
    img += (np.exp(-rr * 1.2) * (z > 0) * 0.08)[..., None] * np.array([0.6, 0.7, 1.0])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    img = np.zeros((H, W, 3), np.float32)
    img[:] = (0.010, 0.012, 0.032)
    # the milky band along a tilted great circle
    tilt = math.radians(24)
    nb = np.array([0.0, math.sin(tilt), math.cos(tilt)], np.float32)
    band_d = np.abs(DX * nb[0] + DY * nb[1] + DZ * nb[2])          # 0 on the band
    band = np.exp(-(band_d / 0.2) ** 2)
    n1 = noise3(3, 6, 1); n2 = noise3(5, 5, 2); n3 = noise3(2, 5, 3); n4 = noise3(7, 4, 4)
    img += band[..., None] * (0.08 + 0.22 * n1[..., None]) * np.array([0.55, 0.6, 0.85])
    # nebula clouds: each colour lives where its own noise is high, stronger near the band
    near = 0.35 + 0.65 * np.exp(-(band_d / 0.45) ** 2)
    for col, nn, lo, hi, k in (((0.45, 0.25, 0.75), n1, 0.48, 0.76, 0.22),    # violet
                               ((0.15, 0.55, 0.62), n2, 0.5, 0.78, 0.18),     # teal
                               ((0.75, 0.3, 0.55), n3, 0.58, 0.82, 0.16),     # rose
                               ((0.85, 0.6, 0.3), n4, 0.66, 0.86, 0.1)):      # warm gold
        m = smooth(lo, hi, nn) * near
        img += m[..., None] * np.array(col) * k * 2.6
    # dark dust lanes along the band
    dust = smooth(0.5, 0.7, noise3(6, 4, 9)) * np.exp(-(band_d / 0.12) ** 2)
    img *= (1 - 0.55 * dust)[..., None]
    galactic_core(img, nb)
    nebula_shell(img)
    # stars: many faint, some coloured, a few bright with a glow; more of them in the band
    n = 26000
    sx = rng.integers(0, W, n); sy = rng.integers(0, H, n)
    keep = rng.random(n) < (np.cos(lat[sy]) * 0.9 + 0.1)          # even on the sphere
    sx, sy = sx[keep], sy[keep]
    m = len(sx)
    b = rng.power(5, m) * 0.35 + rng.random(m) ** 10 * 1.4
    b *= 0.7 + 0.6 * band[sy, sx]
    tint = np.array([(1, 1, 1), (0.78, 0.86, 1), (1, 0.88, 0.7), (1, 0.75, 0.7), (0.85, 0.95, 1)], np.float32)[rng.integers(0, 5, m)]
    stars = np.zeros_like(img)
    np.add.at(stars, (sy, sx), tint * b[:, None])
    glow = ndimage.gaussian_filter(stars * (b[None, None, :1] if False else 1), (3, 3, 0)) * 6
    img += stars + glow * 0.35
    bright = b > 1.35
    for x, y, bb, t in zip(sx[bright], sy[bright], b[bright], tint[bright]):
        r = int(8 + bb * 6)
        x0, x1, y0, y1 = x - r, x + r + 1, max(0, y - r), min(H, y + r + 1)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        dx, dy = np.abs(xx - x).astype(np.float32), np.abs(yy - y).astype(np.float32)
        cross = (np.exp(-dy ** 2 / 0.8) * np.exp(-dx / (r * 0.3)) + np.exp(-dx ** 2 / 0.8) * np.exp(-dy / (r * 0.3))) * 0.5
        img[y0:y1, :, :][:, np.arange(x0, x1) % W] += (cross[..., None] * t * bb * 0.3).astype(np.float32)
    # four small distant galaxies: tilted soft spirals
    for gx, gy, size, ang, col in ((0.18, 0.66, 46, 25, (1.0, 0.9, 0.78)), (0.61, 0.3, 34, -40, (0.8, 0.88, 1.0)),
                                   (0.83, 0.72, 28, 70, (1.0, 0.85, 0.9)), (0.4, 0.82, 22, 10, (0.9, 0.95, 1.0))):
        cx, cy = int(gx * W), int(gy * H)
        R = size * 2
        yy, xx = np.mgrid[cy - R:cy + R + 1, cx - R:cx + R + 1].astype(np.float32)
        a = math.radians(ang)
        X = (xx - cx) * math.cos(a) + (yy - cy) * math.sin(a)
        Y = (-(xx - cx) * math.sin(a) + (yy - cy) * math.cos(a)) * 2.4
        rr = np.hypot(X, Y) / size + 1e-4
        th = np.arctan2(Y, X)
        arms = 0.5 + 0.5 * np.cos(2 * th - 5.0 * np.log(rr))
        g = np.exp(-rr * 2.2) * (0.35 + 0.65 * arms) + np.exp(-(rr / 0.12) ** 2) * 0.9
        img[cy - R:cy + R + 1, cx - R:cx + R + 1] += (g[..., None] * np.array(col) * 0.5).astype(np.float32)
    big_spiral(img)
    gas_giant(img)
    img = 1 - np.exp(-img * 1.3)          # soft tone curve so bright parts never clip hard
    data = (np.clip(img, 0, 1) ** (1 / 1.05) * 255).astype(np.uint8)[::-1]   # file rows go top (north) to bottom
    Image.fromarray(data, 'RGB').save(OUT / 'space.jpg', quality=92, subsampling=0)
    print('saved', OUT / 'space.jpg')


if __name__ == '__main__':
    main()
