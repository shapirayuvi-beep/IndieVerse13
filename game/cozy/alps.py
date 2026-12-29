"""The mountains round the Wildlands: ridges that branch into smaller ridges, coloured by height, steepness and the way they face. Only looked at, never walked on."""
import math

import numpy as np

from . import look
from .geo import Builder

_P = np.random.default_rng(41).permutation(256); _P = np.concatenate([_P, _P]); _A = np.arange(16) / 16 * math.tau; _G = np.stack([np.cos(_A), np.sin(_A)], 1)


def perlin(x, y):
    """smooth noise between about -0.7 and 0.7"""
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; i &= 255; j &= 255

    def dot(a, b):
        g = _G[_P[_P[(i + a) & 255] + ((j + b) & 255)] & 15]; return g[..., 0] * (u - a) + g[..., 1] * (v - b)
    s, t = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10); p, q = dot(0, 0), dot(0, 1); return (p + s * (dot(1, 0) - p)) * (1 - t) + (q + s * (dot(1, 1) - q)) * t


def ridges(x, y, f=1 / 170.0, n=6):
    """0 in the valleys to about 1 on the crests: small ridges grow only out of large ones, as water cuts them"""
    wx, wy = x + 34 * perlin(x * f * 0.9 + 5.2, y * f * 0.9 + 1.3), y + 34 * perlin(x * f * 0.9 + 9.7, y * f * 0.9 + 2.8); s, a, w = 0.0, 0.56, 1.0
    for k in range(n):
        r = (1 - np.minimum(1, np.abs(perlin(wx * f + 17.3 * k, wy * f - 9.1 * k)) * 2.1)) ** 2 * w; s = s + r * a; w = np.clip(r * 2.3, 0, 1); f *= 2.09; a *= 0.5
    return s


def height(X, Y, near, box):
    """the land goes on from the edge of the valley (near) and climbs. box: x0, y0, x1, y1 of the valley"""
    x0, y0, x1, y1 = box; u, v = np.clip(X, x0, x1), np.clip(Y, y0, y1); d = np.hypot(X - u, Y - v); t = np.clip(d / 150, 0, 1); t = t * t * (3 - 2 * t); gate = 1 - np.exp(-((X / 34) ** 2)) * (Y < y0) * 0.85; r = ridges(X, Y); big = 0.62 + 0.55 * (0.5 + 0.7 * perlin(X / 260 + 3, Y / 260 + 8))
    return near - 0.02 * (d > 0) + t * gate * (8 + 150 * r ** 1.25 * big) - np.clip((d - 215) / 85, 0, 1) ** 2 * 70


def colour(X, Y, Z):
    dx, dy = np.gradient(Z, axis=0) / max(1e-3, X[1, 0] - X[0, 0]), np.gradient(Z, axis=1) / max(1e-3, Y[0, 1] - Y[0, 0]); up = 1 / np.sqrt(1 + dx * dx + dy * dy); n = perlin(X / 31, Y / 31); m = perlin(X / 9, Y / 9); S = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1)[..., None]
    band = 0.5 + 0.5 * np.sin(Z * 0.42 + 3.2 * n + X * 0.012); rock = np.array([0.36, 0.35, 0.37]) * (1 - band[..., None]) + np.array([0.52, 0.47, 0.42]) * band[..., None]; rock = rock * (0.9 + 0.35 * m[..., None])
    scree = np.array([0.50, 0.48, 0.44]); grass = np.array([0.26, 0.37, 0.13]) * (1 + 0.5 * n[..., None]); wood = np.array([0.13, 0.21, 0.11])
    c = rock + (scree - rock) * S(0.70, 0.86, up) * 0.7; lush = S(0.60, 0.76, up + 0.10 * n) * (1 - S(48, 74, Z + 20 * n)); green = grass + (wood - grass) * S(26, 44, Z + 14 * n) * 0.8; c = c + (green - c) * lush
    white = S(66, 88, Z + 26 * n + 9 * m) * S(0.44, 0.62, up + 0.10 * m); high = S(118, 140, Z + 10 * n) * S(0.30, 0.46, up); s = np.maximum(white, high); return c + (np.array([1.16, 1.22, 1.34]) - c) * s


def put(h, V, F, C):
    """into the valley's node, painted by its corners alone: the ground's own images would show as stripes from so far away"""
    b = Builder(); b.soft(V, F, C); q = h.node.attachNewNode(b.node('alps')); q.setShaderInput('grain', 1.6); q.setShaderInput('gloss', 0.05); q.hide(look.SHADOW_MASK) if look.ACTIVE else None; return q


def forest(h, V, n, box, seed=5):
    """dark pines on the lower slopes, two rough cones each: from the valley they are a wood"""
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = box; P = V[(V[:, 2] > 14) & (V[:, 2] < 74)]
    if not len(P):
        return
    P = P[rng.integers(0, len(P), n * 3)] + np.column_stack([rng.uniform(-3, 3, (n * 3, 2)), np.zeros(n * 3)]); keep = perlin(P[:, 0] / 38, P[:, 1] / 38) + rng.uniform(-0.25, 0.25, len(P)) - (P[:, 2] - 40) / 130 > -0.06; keep &= np.hypot(P[:, 0] - np.clip(P[:, 0], x0, x1), P[:, 1] - np.clip(P[:, 1], y0, y1)) < 190; P = P[keep][:n]; m = len(P); H = rng.uniform(5.5, 10.5, m); k = 5
    a = np.arange(k) / k * math.tau; VV, FF, CC, o = [], [], [], 0; tone = np.array([0.10, 0.17, 0.10]) * rng.uniform(0.75, 1.5, (m, 1)) + np.array([0.02, 0.012, 0]) * rng.random((m, 1))
    for lo, hi, r in ((0.02, 0.68, 0.24), (0.42, 1.0, 0.16)):
        q = a[None] + rng.uniform(0, 6, (m, 1)); ring = np.stack([P[:, :1] + np.cos(q) * r * H[:, None], P[:, 1:2] + np.sin(q) * r * H[:, None], np.repeat(P[:, 2:] - 1.2 + (lo * H)[:, None], k, 1)], -1); tip = np.column_stack([P[:, :2], P[:, 2] - 1.2 + hi * H])[:, None]; v = np.concatenate([ring, tip], 1).reshape(-1, 3); b = np.arange(m)[:, None] * (k + 1) + o; i = np.arange(k)[None]
        VV.append(v); FF.append(np.stack([b + i, b + (i + 1) % k, np.broadcast_to(b + k, (m, k))], -1).reshape(-1, 3)); c = np.repeat(tone[:, None], k + 1, 1); c[:, :k] *= 0.7; c[:, k] *= 1.35; CC.append(c.reshape(-1, 3)); o += len(v)
    b = Builder(); b.soft(np.concatenate(VV), np.concatenate(FF), np.concatenate(CC)); q = h.node.attachNewNode(b.node('far-pines')); q.hide(look.SHADOW_MASK) if look.ACTIVE else None; return q
