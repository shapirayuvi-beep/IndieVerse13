"""Builds the neon street out of plain numbers:  py -3.13 godot/tools/make_neon.py     writes art/models/neon_*.glb and art/tex/neon_grunge*.png

Every corner carries its colour; what the letters u and v mean depends on the material (neon/shaders/<material>.gdshader):
  wall    u, v in metres on the face, alpha: how rough (1 concrete, 0 polished)        glow    u: how strong, v: when it breathes
  room    u, v from 0 to 1 across a window, alpha: which room stands behind it          tower   u, v in metres, alpha: which tower
  voxel   u: how much it glows, v: how far along a swimming body                       glass   nothing
Axes are Godot's: y up, the street runs along -z, the evening walk begins near z = 8.
"""
import json
import concurrent.futures
import hashlib
import math
import pathlib
import pickle
import sys
import tempfile

import numpy as np

from bring_art import HERE, Glb, save_png

TAU = math.tau; rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); R = np.random.default_rng(11)
CYAN, PINK, AMBER, VIOLET, LIME, RED, BLUE, WHITE = (rgb(h) for h in ('35e8ff', 'ff3fb4', 'ffb04a', '9a5cff', '7dffb2', 'ff4a55', '3f7bff', 'fff1d8'))
CONC, STEEL, DARK, NAVY, PLUM, TEAL, RUST, CREAM = (rgb(h) for h in ('5a5c72', '6d7388', '23243a', '2b3358', '4b2f5a', '27515e', '7a4a42', 'd9cdbb'))


class Kit:
    """pieces gathered by chunk and material; a chunk is one building, so that each can have its own lamps"""
    def __init__(self): self.d = {}; self.chunk = ''; self.M = np.eye(3); self.o = np.zeros(3)
    def on(self, chunk, origin=(0, 0, 0), out='z'):
        """local axes from here on: u along the wall, v up, w out of the wall"""
        self.chunk = chunk; w = dict(x=(1, 0, 0), X=(-1, 0, 0), z=(0, 0, 1), Z=(0, 0, -1))[out]; v = np.array([0, 1, 0]); self.M = np.stack([np.cross(v, w), v, np.array(w)], 1).astype(float); self.o = np.array(origin, float); return self
    def put(self, mat, P, N, UV, C, chunk=None):
        """P, N: n x 3 corners of triangles, three by three; the front is where the normal points"""
        P, N = np.asarray(P, float), np.asarray(N, float); UV = np.broadcast_to(np.asarray(UV, float), (len(P), 2)); C = np.asarray(C, float); C = np.broadcast_to(np.append(C, .8) if C.shape[-1] == 3 and C.ndim == 1 else C, (len(P), 4)); t = P.reshape(-1, 3, 3); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); bad = (f * N.reshape(-1, 3, 3).mean(1)).sum(1) > 0
        i = np.arange(len(P)).reshape(-1, 3); i[bad] = i[bad][:, ::-1]; i = i[np.linalg.norm(f, axis=1) > 1e-10].ravel()
        i = i.reshape(-1, 3)[:, ::-1].ravel()                                                    # glb wants the other way round
        self.d.setdefault((chunk or self.chunk, mat), []).append((P[i] @ self.M.T + self.o, N[i] @ self.M.T, UV[i], C[i]))

    # ---- shapes
    def box(self, u, v, w, su, sv, sw, col, a=.8, b=0., mat='wall', uv=None):
        """a box round (u, v, w); b rounds its edges"""
        c = np.array([u, v, w], float); h = np.array([su, sv, sw], float) / 2; b = min(b, h.min() * .8); P, N, U = [], [], []; I = h - b
        col = np.append(col, a) if len(col) == 3 else col
        def quad(p, n):
            for k in (0, 1, 2, 0, 2, 3): P.append(p[k]); N.append(n[k])
        for ax in range(3):
            e, f = (ax + 1) % 3, (ax + 2) % 3
            for s in (-1, 1):
                q = []
                for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = np.zeros(3); p[ax] = s * h[ax]; p[e] = x * I[e]; p[f] = y * I[f]; q.append(p)
                n = np.zeros(3); n[ax] = s; quad(q, [n] * 4)
                if b:
                    for t in (-1, 1):                                                          # the edge between this side and the side along e
                        if s == 0: continue
                        m = np.zeros(3); m[e] = t; z = []
                        for (na, g) in ((n, -1), (n, 1), (m, 1), (m, -1)): p = np.zeros(3); p[ax] = s * (h[ax] if na is n else I[ax]); p[e] = t * (h[e] if na is m else I[e]); p[f] = g * I[f]; z.append(p)
                        quad(z, [n, n, m, m])
        if b:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        s = np.array([sx, sy, sz])
                        for ax in range(3): p = s * I; p[ax] = s[ax] * h[ax]; n = np.zeros(3); n[ax] = s[ax]; P.append(p); N.append(n)
        P, N = np.array(P), np.array(N); k = np.abs(N).argmax(1); Q = P + c
        U = np.where((k == 0)[:, None], Q[:, [2, 1]], np.where((k == 1)[:, None], Q[:, [0, 2]], Q[:, [0, 1]])) if uv is None else np.broadcast_to(np.array(uv, float), (len(P), 2)); self.put(mat, Q, N, U, col)
    def glow(self, u, v, w, su, sv, sw, col, k=1.0, t=0.0): self.box(u, v, w, su, sv, sw, col, 1, 0, 'glow', (k, t))
    def tube(self, pts, r, col, a=.5, mat='wall', uv=None, n=8, curve=0, caps=True):
        P = np.array(pts, float)
        if curve:
            k = np.vstack([P[0], P, P[-1]]); out = []
            for t in np.linspace(0, len(P) - 1, curve): i = min(int(t), len(P) - 2); x = t - i; p, q, s, e = k[i], k[i + 1], k[i + 2], k[i + 3]; out.append(q + .5 * x * (s - p + x * (2 * p - 5 * q + 4 * s - e + x * (3 * (q - s) + e - p))))
            P = np.array(out)
        r = np.asarray(r, float); r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r) if r.ndim else np.full(len(P), float(r)); ang = np.arange(n) / n * TAU; V, N = [], []; x = None; L = np.append(0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1)))
        for i in range(len(P)):
            d = P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]; d /= max(1e-9, np.linalg.norm(d)); x = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)) if x is None else x - d * (x @ d); x = x / np.linalg.norm(x); y = np.cross(d, x); q = x * np.cos(ang)[:, None] + y * np.sin(ang)[:, None]; N.append(q); V.append(P[i] + q * r[i])
        p, m, U = [], [], []
        for i in range(len(P) - 1):
            for j in range(n):
                e = (j + 1) % n
                for a_, b_ in ((i, j), (i, e), (i + 1, e), (i, j), (i + 1, e), (i + 1, j)): p.append(V[a_][b_]); m.append(N[a_][b_]); U.append((b_ / n * .4, L[a_]))
        if caps:
            for i, s in ((0, -1), (-1, 1)):
                d = s * (P[1] - P[0] if i == 0 else P[-1] - P[-2]); d /= max(1e-9, np.linalg.norm(d))
                for j in range(1, n - 1): p += [V[i][0], V[i][j], V[i][j + 1]]; m += [d] * 3; U += [(0, 0)] * 3
        self.put(mat, p, m, U if uv is None else uv, np.append(col, a))
    def turn(self, c, prof, col, a=.4, mat='wall', uv=None, n=20, axis=1):
        """a turned thing: (radius, height) points round an upright (axis 1) or outward (axis 2) line"""
        pr = np.array(prof, float); an = np.arange(n + 1) / n * TAU; t = np.gradient(pr, axis=0); nr = np.stack([t[:, 1], -t[:, 0]], 1); nr /= np.maximum(1e-9, np.linalg.norm(nr, axis=1, keepdims=True)); p, m, U = [], [], []
        def at(r, h, q): return (r * math.cos(q), h, r * math.sin(q)) if axis == 1 else (r * math.cos(q), r * math.sin(q), h)
        area = (np.diff(pr[:, 1]) * (pr[:-1, 0] + pr[1:, 0])).sum(); s = 1 if area >= 0 else -1
        for i in range(len(pr) - 1):
            for j in range(n):
                for a_, b_ in ((i, j), (i, j + 1), (i + 1, j + 1), (i, j), (i + 1, j + 1), (i + 1, j)): p.append(at(*pr[a_], an[b_])); m.append(at(nr[a_, 0] * s, nr[a_, 1] * s, an[b_])); U.append((an[b_] * .3, pr[a_, 1]))
        self.put(mat, np.array(p) + np.array(c, float), m, U if uv is None else uv, np.append(col, a))
    def ball(self, c, r, col, a=.4, mat='wall', uv=None, n=12, squash=1.0): t = np.linspace(-math.pi / 2, math.pi / 2, n // 2 + 2); self.turn(c, np.stack([np.cos(t) * r, np.sin(t) * r * squash], 1), col, a, mat, uv, n)
    def soft(self, c, size, col, a=.5, p=2.6, mat='wall', uv=None, n=20, wave=0.):
        """a pillow, a pebble, a pressed shell: a ball drawn towards a box (p: how far)"""
        h = np.array(size, float) / 2; m = n // 2 + 2; A, B = np.meshgrid(np.linspace(-math.pi / 2, math.pi / 2, m), np.arange(n + 1) / n * TAU, indexing='ij'); d = np.stack([np.cos(A) * np.cos(B), np.sin(A), np.cos(A) * np.sin(B)], 2); q = (np.abs(d) ** p).sum(2, keepdims=True) ** (-1 / p); V = d * q * h; N = np.sign(d) * np.abs(d * q) ** (p - 1) / h; N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
        if wave: V = V + N * (wave * np.sin(V[..., :1] * 19 + 2 * np.sin(V[..., 2:] * 7)) * np.cos(V[..., 2:] * 13))
        i, j = [x.ravel() for x in np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij')]; I = np.stack([i, i, i + 1, i, i + 1, i + 1], 1).ravel(); J = np.stack([j, j + 1, j + 1, j, j + 1, j], 1).ravel(); P = V[I, J] + np.array(c, float); self.put(mat, P, N[I, J], P[:, [0, 1]] + P[:, [2, 2]] * (.7, .3) if uv is None else uv, np.append(col, a))
    def crate(self, u, v, w, s, col):
        self.box(u, v, w, s * .94, s * .94, s * .94, tint(col, .75), .85); b = s * .1
        for x in (-1, 1):
            for y in (-1, 1): q = s / 2 - b / 2; self.box(u + x * q, v + y * q, w, b, b, s, col, .7, .008); self.box(u + x * q, v, w + y * q, b, s, b, col, .7, .008); self.box(u, v + x * q, w + y * q, s, b, b, col, .7, .008)
        for x, y in ((0, 1), (-1, 0), (0, 0), (1, 0), (0, -1)): self.glow(u + x * s * .11, v + y * s * .11, w + s * .475, s * .085, s * .085, .012, AMBER if (u * 7) % 2 > 1 else CYAN, 1.2)
        self.box(u + s * .475, v, w, .012, s * .3, s * .42, CREAM * .8, .8)
    def pane(self, u, v, w, su, sv, col, seed, mat='room'):
        x, y = su / 2, sv / 2; P = np.array([(-x, -y), (x, -y), (x, y), (-x, -y), (x, y), (-x, y)]); self.put(mat, np.column_stack([P + (u, v), np.full(6, w)]), [(0, 0, 1)] * 6, P / (su, sv) + .5, np.append(col, seed))
    def disc(self, u, v, w, r, col, seed, n=32, mat='room'):
        a = np.arange(n + 1) / n * TAU; P, U = [], []
        for j in range(n):
            for q in ((0, 0), (math.cos(a[j]), math.sin(a[j])), (math.cos(a[j + 1]), math.sin(a[j + 1]))): P.append((u + q[0] * r, v + q[1] * r, w)); U.append((q[0] * .5 + .5, q[1] * .5 + .5))
        self.put(mat, P, [(0, 0, 1)] * len(P), U, np.append(col, seed))
    def shell(self, u, v, w0, w1, su, sv, col, a=.3, k=3.4, inner=False, n=48, lip=.12, back=True, mat='wall'):
        """a capsule lying in the wall: a soft square drawn from w0 (deep) to w1 (street). inner: we stand in it"""
        an = np.arange(n + 1) / n * TAU; c, s = np.cos(an), np.sin(an); q = (np.abs(c) ** k + np.abs(s) ** k) ** (-1 / k); ring = np.stack([c * q, s * q], 1); nr = np.stack([np.sign(c) * np.abs(c * q) ** (k - 1), np.sign(s) * np.abs(s * q) ** (k - 1)], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True)
        rows = [(w0, 1, 0)] + ([(w1, 1, 0)] if inner or not lip else [(w1 - lip, 1, 0), (w1 - lip * .3, 1 - .3 * lip / su, .7), (w1, 1 - lip * 1.6 / su, 1)]); p, m, U = [], [], []; H = np.array([su / 2, sv / 2]); L = np.append(0, np.cumsum(np.linalg.norm(np.diff(ring * H, axis=0), axis=1)))
        def at(i, j): z, sc, _ = rows[i]; return (*(ring[j] * H * sc + (u, v)), z)
        def no(i, j): f = rows[i][2]; e = np.array([*nr[j] * (1 - f), f]); e /= np.linalg.norm(e); return -e if inner else e
        for i in range(len(rows) - 1):
            for j in range(n):
                for a_, b_ in ((i, j), (i, j + 1), (i + 1, j + 1), (i, j), (i + 1, j + 1), (i + 1, j)): p.append(at(a_, b_)); m.append(no(a_, b_)); U.append((L[b_], rows[a_][0]))
        if back:
            z, sc, _ = rows[0] if inner else rows[-1]
            for j in range(n):
                for q2 in ((0, 0), ring[j] * H * sc, ring[j + 1] * H * sc): p.append((u + q2[0], v + q2[1], z)); m.append((0, 0, 1)); U.append(tuple(q2))
        self.put(mat, p, m, U, np.append(col, a))
    def save(self, name):
        g = Glb(); tris = 0; lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
        for (chunk, mat), ps in self.d.items():
            p, n, u, c = (np.vstack([q[k] for q in ps]) for k in range(4)); c = np.clip(c, 0, 1); tris += len(p) // 3; g.j['scenes'][0]['nodes'].append(g.mesh(f'{chunk}-{mat}', mat, p, n, u, np.concatenate([lin(c[:, :3]), c[:, 3:]], 1)))
        g.save(HERE / 'art/models' / (name + '.glb')); print(f'{name:22}{tris:7} triangles in {len(self.d)} pieces')


tint = lambda c, k: np.clip(np.asarray(c) * k, 0, 1)
pick = lambda seq: seq[int(R.integers(len(seq)))]
ROOMS = [rgb(h) for h in ('ffb765', 'ffcf8a', 'ff9a5a', '7fd8ff', 'ff8ac4', 'ffd9a8', 'b79bff')]


# ------------------------------------------------------------------ parts of a front
def window(k, u, v, w, su, sv, frame=DARK, seed=None):
    seed = R.uniform(.02, .98) if seed is None else seed; k.pane(u, v, w + .015, su, sv, pick(ROOMS), seed); f = .07
    for s in (-1, 1): k.box(u + s * (su / 2 + f / 2), v, w + .05, f, sv + 2 * f, .14, frame, .4, .015); k.box(u, v + s * (sv / 2 + f / 2), w + .05, su, f, .14, frame, .4, .015)
    k.box(u, v - sv / 2 - .1, w + .1, su + .3, .06, .26, tint(frame, 1.3), .5, .01)
    if su > 1.3: k.box(u + su * .12, v, w + .04, .04, sv, .06, frame, .4)
def cooler(k, u, v, w, s=1.0):
    k.box(u, v, w + .2 * s, .86 * s, .6 * s, .4 * s, rgb('a9adb8'), .5, .03); k.turn((u - .12 * s, v, w + .4 * s), [(.24 * s, 0), (.24 * s, .03), (.19 * s, .03), (.19 * s, .005), (0, .005)], DARK, .5, n=16, axis=2)
    for i in range(3): a = i * TAU / 3 + .4; k.box(u - .12 * s + math.cos(a) * .09 * s, v + math.sin(a) * .09 * s, w + .42 * s, .13 * s, .05 * s, .01, STEEL, .4)
    for i in range(4): k.box(u + .29 * s, v - .16 * s + i * .1 * s, w + .405 * s, .16 * s, .03 * s, .02, DARK, .6)
    for q in (-1, 1): k.box(u + q * .3 * s, v - .33 * s, w + .2 * s, .05, .06, .44 * s, DARK, .5)
    if R.random() < .6: k.glow(u + .3 * s, v + .22 * s, w + .41 * s, .05, .025, .02, pick([LIME, CYAN]), 1.4)
def plantpot(k, u, v, w, s=1.0, col=None, leaf=None):
    k.turn((u, v, w), [(.09 * s, 0), (.12 * s, .05 * s), (.14 * s, .2 * s), (.15 * s, .21 * s), (.12 * s, .22 * s), (0, .2 * s)], pick([RUST, TEAL, CREAM, PLUM]) if col is None else col, .7, n=14); leaf = rgb('4fae7a') if leaf is None else leaf
    big = s > 1.3
    for i in range(20 if big else 9): a = R.uniform(0, TAU); t = R.uniform(.12, .3) * s; h = R.uniform(.18, .5) * s; k.tube([(u, v + .18 * s, w), (u + math.cos(a) * t * .5, v + .2 * s + h * .8, w + math.sin(a) * t * .5), (u + math.cos(a) * t, v + .2 * s + h * .85, w + math.sin(a) * t)], [.006 * s, (.016 if big else .032) * s, .002], tint(leaf, R.uniform(.7, 1.5)), .6, n=5, curve=6, caps=False)
def balcony(k, u, v, w, su, col):
    k.box(u, v, w + .45, su, .12, .9, tint(CONC, .8), .9, .02); k.glow(u, v - .07, w + .86, su * .96, .025, .03, col, 1.3, R.random())
    for i in range(int(su / .16) + 1): k.box(u - su / 2 + .03 + i * (su - .06) / int(su / .16), v + .5, w + .87, .022, .9, .022, STEEL, .3)
    for h in (.96,): k.box(u, v + h, w + .87, su, .05, .06, STEEL, .3, .01)
    for i in range(int(R.integers(1, 4))): plantpot(k, u + R.uniform(-.4, .4) * su, v + .06, w + .62, R.uniform(.8, 1.25))
    if R.random() < .6:                                                                      # washing on a line
        k.tube([(u - su / 2, v + 1.75, w + .6), (u, v + 1.66, w + .62), (u + su / 2, v + 1.75, w + .6)], .008, DARK, n=4, curve=8)
        for i in range(3): k.box(u + (i - 1) * su * .27, v + 1.4 - .04 * i, w + .61, .3, .5 - .08 * i, .015, pick([PINK, CREAM, AMBER, CYAN, VIOLET]) * .7, .95)
def pipes(k, u, v0, v1, w, n=2, col=None):
    for i in range(n):
        c = tint(pick([STEEL, RUST, TEAL]) if col is None else col, R.uniform(.6, 1)); r = R.uniform(.035, .075); x = u + i * .17; k.tube([(x, v0, w + .09), (x, v1, w + .09)], r, c, .4, n=9)
        for y in np.arange(v0 + .8, v1, 2.1): k.tube([(x, y - .04, w + .09), (x, y + .04, w + .09)], r * 1.35, tint(c, .7), .5, n=9)
def shutters(k, u, v, w, su, sv, col):
    for i in range(int(sv / .13)): k.box(u, v - sv / 2 + .065 + i * .13, w + .03, su, .11, .05, col, .55, .02)
def greeble(k, u, v, w, su, sv, col):
    for i in range(int(su * sv * 2.2)): a, b = R.uniform(.12, .55), R.uniform(.08, .5); k.box(u + R.uniform(-.5, .5) * (su - a), v + R.uniform(-.5, .5) * (sv - b), w + .03, a, b, R.uniform(.05, .16), tint(col, R.uniform(.6, 1.25)), .55, .012)
    if R.random() < .7: k.glow(u + R.uniform(-.3, .3) * su, v + R.uniform(-.3, .3) * sv, w + .13, .05, R.uniform(.1, .5), .02, pick([CYAN, PINK, AMBER]), 1.3, R.random())
def roof(k, W, H, D, col):
    k.box(W / 2, H + .2, -D / 2 + .1, W + .3, .4, D + .3, tint(col, .7), .9, .04)
    for i in range(3): u = R.uniform(.8, W - .8); k.box(u, H + 1.0, R.uniform(-3, -.9), R.uniform(.8, 1.8), R.uniform(.8, 1.8), 1.2, tint(STEEL, .6), .7, .04)
    for i in range(3): u = R.uniform(.4, W - .4); h = R.uniform(2, 5); k.tube([(u, H, -.8), (u, H + h, -.8)], [.04, .012], DARK, n=5); k.ball((u, H + h, -.8), .06, pick([RED, CYAN]), 1, 'glow', (2.2, R.random()), 8)
    u = R.uniform(1, W - 1); k.turn((u, H + 1.3, -.9), [(.02, 0), (.4, .08), (.62, .24), (.6, .25), (.38, .11), (0, .05)], CREAM * .7, .4, n=18, axis=2)


def front(k, W, H, base, col, accent, floors0=3.5, D=5.0, bays=None, seed=0):
    """everything above the shops: bays of windows, balconies, coolers and pipes, no two storeys alike"""
    global R; R = np.random.default_rng(seed); k.box(W / 2, (H + floors0) / 2, -D / 2, W, H - floors0, D, col, .92, .05); n = bays or max(2, round(W / 2.3)); bw = W / n; fl = 2.9; m = int((H - floors0) / fl)
    for i in range(n + 1): k.box(min(max(i * bw, .16), W - .16), (H + floors0) / 2, .1, .3, H - floors0, .26, tint(col, .78), .9, .04)
    for j in range(m):
        y = floors0 + j * fl; k.box(W / 2, y + .06, .16, W, .18, .42, tint(col, .62), .85, .03)
        if j % 2 == 0: k.glow(W / 2, y - .045, .33, W * .98, .03, .03, accent, 1.6, .1 * j)
        for i in range(n):
            u = (i + .5) * bw; v = y + fl / 2 + .1; q = R.random()
            if q < .30: window(k, u, v, .02, bw * .62, 1.5)
            elif q < .52:
                window(k, u, v - .02, .02, bw * .66, 1.9); balcony(k, u, y + .12, .15, bw * .86, pick([accent, AMBER]))
            elif q < .70:                                                                    # a room that sticks out over the street
                d = R.uniform(.5, .9); c = tint(pick([NAVY, PLUM, TEAL, RUST, STEEL]), R.uniform(.8, 1.2)); k.box(u, v, d / 2, bw * .8, 2.3, d, c, .6, .06); window(k, u, v, d, bw * .56, 1.35, tint(c, .5)); k.glow(u, v - 1.17, d - .05, bw * .7, .03, .03, pick([accent, AMBER, CYAN]), 1.5, R.random())
            elif q < .84: window(k, u - bw * .14, v + .1, .02, bw * .4, 1.2); cooler(k, u + bw * .24, v - .55, .05, .9)
            elif q < .93: greeble(k, u, v, .02, bw * .75, 2.1, tint(col, .9))
            else: shutters(k, u, v, .02, bw * .6, 1.7, tint(pick([TEAL, RUST, STEEL]), .8))
    for i in range(2): pipes(k, pick([0, 1, n - 1]) * bw + .32, floors0, H, .02, int(R.integers(1, 4)))
    for i in range(3):                                                                       # bundles of cable that sag along the front
        y = R.uniform(floors0 + .2, H * .75); a, b = sorted(R.uniform(0, W, 2)); k.tube([(a, y, .42), ((a + b) / 2, y - R.uniform(.15, .5), .5), (b, y + R.uniform(-.3, .3), .42)], .018, tint(DARK, .6), n=5, curve=12)
    roof(k, W, H, D, col)


def shop(k, W, deep, col, accent, high=3.3, inside=None, D=5.0, floor=None):
    """an open ground floor we can look into: side posts, a lintel, back wall, floor and ceiling"""
    c = tint(CONC, .7) if inside is None else inside
    for s in (0, 1): k.box(.2 if s == 0 else W - .2, high / 2, -deep / 2 + .1, .4, high, deep + .25, col, .85, .05)
    k.box(W / 2, high + .1, -deep / 2 + .15, W, .42, deep + .5, tint(col, .8), .8, .04); k.box(W / 2, high / 2, -deep - .1, W - .7, high, .2, c, .9); k.box(W / 2, .0, -deep / 2, W - .7, .06, deep, tint(c, .8) if floor is None else floor, .5)
    k.glow(W / 2, high - .13, .28, W - 1.0, .045, .045, accent, 2.0)
    for s in (.45, W - .45): k.glow(s, high / 2, .235, .035, high - .5, .035, accent, 1.7, .3)
def awning(k, u, v, w, su, out, a, b):
    n = max(4, round(su / .42))
    for i in range(n):
        x = u - su / 2 + (i + .5) * su / n; c = a if i % 2 else b; m = su / n / 2; A, B = np.array([v, w]), np.array([v - .42, w + out]); q = [(x - m, *A), (x + m, *A), (x + m, *B), (x - m, *B)]; nn = np.array([0, out, .42]); nn /= np.linalg.norm(nn)
        for s, d in ((1, .02), (-1, 0)): k.put('wall', [np.array(q[t]) + nn * d for t in (0, 1, 2, 0, 2, 3)], [nn * s] * 6, [(q[t][0], q[t][2]) for t in (0, 1, 2, 0, 2, 3)], np.append(c, .95))
        k.turn((x, B[0] - .0, B[1]), [(0, -.14), (m * .75, -.09), (m, 0), (m, .012), (0, .012)], c, .95, n=10)
def stool(k, u, w, col=RED):
    k.turn((u, 0, w), [(.2, 0), (.2, .02), (.035, .05), (.035, .46), (.12, .5), (.19, .52), (.2, .56), (.18, .6), (0, .61)], col, .35, n=18); k.turn((u, .2, w), [(.12, -.012), (.135, 0), (.12, .012), (.105, 0), (.12, -.012)], STEEL, .2, n=16)
def lantern(k, u, v, w, r=.17, col=None, s=1.35):
    col = rgb('ff7a3a') if col is None else col; t = np.linspace(-1.2, 1.2, 15); k.turn((u, v, w), [(r * math.cos(x) * (1 + .045 * (i % 2)), r * s * math.sin(x)) for i, x in enumerate(t)], col, 1, 'glow', (1.5, .37 * u), 18)
    for q in (-1, 1): k.turn((u, v + q * r * s * .95, w), [(0, -.02), (r * .45, -.02), (r * .45, .02), (0, .02)], DARK, .5, n=12)
    k.tube([(u, v + r * s, w), (u, v + r * s + .3, w)], .008, DARK, n=4)


# ------------------------------------------------------------------ what stands in the shops
def noodles(k, W, d):
    wood = rgb('8a5638'); k.box(W / 2, .5, -.25, W - 1.4, 1.0, .5, tint(wood, .7), .7, .04)
    for i in range(12): k.box(.9 + i * (W - 1.8) / 11, .5, .01, .06, .9, .03, tint(wood, 1.1), .7)
    k.box(W / 2, 1.04, -.2, W - 1.2, .09, .8, wood, .25, .03); k.glow(W / 2, .96, .19, W - 1.3, .025, .025, AMBER, 1.6)
    for i in range(3):                                                                        # pots with steam
        u = 1.5 + i * .8; k.turn((u, 1.08, -1.15), [(.24, 0), (.27, .02), (.28, .32), (.3, .34), (.28, .36), (.25, .34), (.24, .28), (0, .27)], STEEL, .2, n=20)
    k.box(2.3, .55, -1.2, 2.8, 1.06, .7, tint(STEEL, .7), .35, .03); k.glow(2.3, .6, -.84, 2.4, .05, .02, RED, 1.1)
    for i in range(5):                                                                        # bowls on the counter
        u = 1.3 + i * (W - 2.6) / 4; k.turn((u, 1.09, -.08), [(.05, 0), (.055, .025), (.12, .09), (.15, .13), (.14, .13), (.1, .095), (0, .09)], pick([RED, CREAM, TEAL, NAVY]), .2, n=18); k.turn((u, 1.185, -.08), [(.125, 0), (0, .012)], rgb('ffd27a'), .5, n=14); k.tube([(u - .05, 1.2, -.12), (u + .2, 1.27, .02)], .007, wood, n=4); k.tube([(u - .03, 1.2, -.14), (u + .22, 1.27, .0)], .007, wood, n=4)
    for j in range(2):
        y = 1.75 + j * .5; k.box(W / 2 + 1.3, y, -d + .2, W * .5, .05, .36, wood, .6, .01)
        for i in range(9): u = W / 2 + 1.3 + (i - 4) * .33; h = R.uniform(.18, .34); k.turn((u, y + .03, -d + .2), [(.06, 0), (.07, .02), (.07, h * .6), (.03, h * .78), (.03, h), (0, h)], pick([AMBER, RED, LIME, CREAM, TEAL, PINK]) * .8, .2, n=10)
    k.box(1.9, 2.55, -1.2, 2.2, .3, .9, tint(STEEL, .8), .3, .05); k.box(1.9, 2.95, -1.2, .7, .6, .5, tint(STEEL, .6), .3, .03)
    for i in range(6): lantern(k, .9 + i * (W - 1.8) / 5, 2.72 + .05 * (i % 2), .75, .15 + .02 * (i % 3), pick([rgb('ff7a3a'), rgb('ff9a45'), rgb('ff5a4a')]))
    for i in range(6): u = .75 + i * (W - 1.5) / 6 + .25; k.box(u, 2.5, .02, (W - 1.5) / 6 - .04, .5, .015, tint(rgb('b3302f') if i % 2 else rgb('263a66'), 1), .95)
    awning(k, W / 2, 3.35, .25, W - .5, 1.05, rgb('c8413c'), rgb('e8d9c0'))
    for i in range(5): stool(k, 1.3 + i * (W - 2.6) / 4, .62)
def cabinet(k, u, w, col, face, s=1.0):
    """an arcade machine: the side as a line, drawn across"""
    side = [(0, 0), (.62, 0), (.62, .72), (.78, .86), (.74, .94), (.5, 1.02), (.36, 1.5), (.58, 1.62), (.58, 1.84), (0, 1.84)]; hw = .34 * s; S = np.array(side) * s; c = S.mean(0); n = len(S)
    for q in (-1, 1):
        for i in range(n): P = [c, S[i], S[(i + 1) % n]]; k.put('wall', [(u + q * hw, p[1], w + p[0]) for p in P], [(q, 0, 0)] * 3, [(p[0], p[1]) for p in P], np.append(col, .3))
        for i in range(1, 9): a, b = S[i], S[(i + 1) % n]; k.tube([(u + q * hw, a[1], w + a[0]), (u + q * hw, b[1], w + b[0])], .014, face, 1, 'glow', (1.5, .2), 5)
    for i in range(1, 9):
        a, b = S[i], S[(i + 1) % n]; d = b - a; nn = np.array([0, -d[0], d[1]]); nn /= np.linalg.norm(nn); q = [(u - hw, a[1], w + a[0]), (u + hw, a[1], w + a[0]), (u + hw, b[1], w + b[0]), (u - hw, b[1], w + b[0])]; scr, top = i == 5, i == 7
        k.put('glow' if top else ('screen' if scr else 'wall'), [np.array(q[t]) - nn * (.0 if not scr else .03) for t in (0, 1, 2, 0, 2, 3)], [nn] * 6, (1.6, .5) if top else ([(0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1)] if scr else (.5, .5)), np.append(face if top or scr else tint(col, .7), R.random() if scr else .4))
    k.tube([(u - .12 * s, .97 * s, w + .63 * s), (u - .12 * s, 1.08 * s, w + .66 * s)], .012, STEEL, n=6); k.ball((u - .12 * s, 1.1 * s, w + .665 * s), .035 * s, RED, .1, n=10)
    for i in range(4): k.turn((u + (.03 + .07 * (i % 2 + (i // 2) * .8)) * s, (.985 - .03 * (i // 2)) * s, w + (.6 + .05 * (i // 2)) * s), [(.024, 0), (.024, .014), (0, .018)], [CYAN, PINK, AMBER, LIME][i], 1, 'glow', (.9, 0), 8)
DOTS = dict(star=('...#...', '...#...', '#######', '.#####.', '..###..', '.##.##.', '.#...#.'), heart=('.##.##.', '#######', '#######', '.#####.', '..###..', '...#...'), cat=('#.....#', '##...##', '#######', '#.###.#', '#######', '.#####.'),
            comet=('......##', '....###.', '..###...', '.####...', '#####...', '####....', '.##.....'))
def dots(k, u, v, w, what, s, col, t=0.0):
    """a picture of small lights on a wall; u, v: its middle"""
    g = DOTS[what]
    for j, line_ in enumerate(g):
        for i, c in enumerate(line_):
            if c == '#': k.glow(u + (i - (len(line_) - 1) / 2) * s, v - (j - (len(g) - 1) / 2) * s, w, s * .84, s * .84, .03, tint(col, .85 + .15 * ((i + j) % 2)), 1.15, t)
def bottle(k, u, v, w, s, col, q=None, strong=.62):
    q = int(R.integers(3)) if q is None else q
    pr = [[(.05, 0), (.085, .03), (.095, .1), (.07, .16), (.025, .2), (.025, .27), (.034, .28), (0, .28)], [(.07, 0), (.075, .02), (.03, .2), (.025, .3), (.034, .31), (0, .31)], [(.06, 0), (.065, .01), (.065, .22), (.03, .26), (.03, .3), (0, .3)]][q]; k.turn((u, v, w), np.array(pr) * s, col, 1, 'glow', (strong, u * .7 + v), 14 if s > 1.3 else 10)
def seat_table(k, u, w, top, edge, seats=()):
    k.turn((u, 0, w), [(.24, 0), (.24, .03), (.05, .07), (.05, .66), (.4, .69), (.46, .71), (.46, .75), (0, .76)], top, .35, n=26); k.turn((u, .73, w), [(.462, -.012), (.475, 0), (.462, .012), (.45, 0), (.462, -.012)], edge, 1, 'glow', (1.4, .3), 30)
    for q, c in seats: stool(k, u, w + q, c)
MACHINES = [.95 + .98 * i for i in range(7)]                                                  # where the arcade machines stand; neon/neon_shops.gd knows them too
def arcade(k, W, d):
    """one walks in here: seven machines along the back, the claw on the right, a counter with small prizes on the left, and a floor that lights up under the feet (that part is made in the game)"""
    for i, u in enumerate(MACHINES): cabinet(k, u, -d + .05, [NAVY, PLUM, TEAL, rgb('5a2a66'), RUST, NAVY, PLUM][i], [CYAN, PINK, LIME, AMBER, VIOLET, CYAN, PINK][i], 1.12 if i == 3 else 1.0)
    dots(k, MACHINES[3], 2.62, -d + .03, 'comet', .11, AMBER, .1)
    for u, q, c in ((1.45, 'heart', PINK), (2.55, 'star', CYAN), (5.3, 'cat', LIME), (6.4, 'star', VIOLET)): dots(k, u, 2.55, -d + .03, q, .085, c, u * .2)
    u, q = 6.75, -1.6; k.box(u, .45, q, 1.15, .9, 1.0, rgb('c03a78'), .3, .06)                   # the machine with the claw
    for a in (-1, 1):
        for b in (-1, 1): k.box(u + a * .54, 1.45, q + b * .46, .05, 1.1, .05, rgb('ffd0ea'), .3)
    k.box(u, 2.1, q, 1.2, .3, 1.05, rgb('c03a78'), .3, .06); k.glow(u, 2.1, q + .54, 1.0, .16, .02, PINK, 1.6); k.glow(u - .61, 2.1, q, .02, .16, .9, PINK, 1.6); k.box(u, 1.45, q, 1.06, 1.08, .9, CYAN, .1, 0, 'glass')
    for i in range(34): k.ball((u + R.uniform(-.42, .42), .98 + R.uniform(0, .3), q + R.uniform(-.34, .34)), R.uniform(.07, .11), pick([AMBER, CYAN, PINK, LIME, CREAM, VIOLET]) * .9, .7, n=9)
    k.box(u - .6, .62, q, .04, .3, .4, DARK, .3, .01); k.glow(u - .625, .8, q, .01, .03, .4, AMBER, 1.6); k.tube([(u - .58, .92, q + .3), (u - .72, 1.0, q + .3)], .014, STEEL, n=6); k.ball((u - .73, 1.02, q + .3), .04, RED, .2, n=10)
    k.box(.68, .5, -2.0, .54, 1.0, 1.6, PLUM * 1.2, .5, .05); k.box(.7, 1.03, -2.0, .62, .07, 1.7, rgb('d9a8ff'), .3, .02); k.glow(.96, .52, -2.0, .02, .05, 1.5, CYAN, 1.5)      # the counter
    for i in range(6): c = pick([CYAN, PINK, AMBER, LIME]); k.soft((.68 + R.uniform(-.1, .1), 1.16, -1.35 - i * .26), (.2, .2, .2), c * .8, .8, 2.4, n=12); k.ball((.74, 1.31, -1.35 - i * .26), .07, c * .8, .8, n=9)
    for i in range(3): k.box(.44, 1.55 + i * .42, -2.0, .1, .04, 1.5, STEEL, .4); [k.soft((.5, 1.66 + i * .42, -1.45 - j * .28), (.14, .17, .16), pick([AMBER, PINK, CYAN, LIME, CREAM]) * .8, .8, 2.3, n=10) for j in range(5)]
    for i in range(5): k.glow(W / 2, 3.12, -.5 - i * 1.05, W - 1.6, .04, .06, [PINK, VIOLET, CYAN][i % 3], 1.2, i * .3)
    for s in (-1, 1): k.glow(W / 2 + s * (W / 2 - .42), .09, -d / 2, .03, .04, d - .3, PINK if s < 0 else CYAN, 1.3, .4)
    for i in range(8):
        for j in range(6):
            if (i + j) % 2 and not (2 <= i <= 5 and 1 <= j <= 3): k.box(.75 + (i + .5) * (W - 1.5) / 8, .035, -(j + .5) * d / 6, (W - 1.5) / 8, .012, d / 6, PLUM * .9, .15)
def potions(k, W, d):
    """a bar with five large bottles to drink from, a wall full of small ones, a kettle as big as a bath, and a table for two"""
    wood = rgb('4a3350'); q = -3.6; k.box(W / 2, .5, q, W * .6, 1.0, .55, wood, .5, .05); k.box(W / 2, 1.03, q, W * .63, .08, .72, tint(wood, 1.5), .3, .02); k.glow(W / 2, .93, q + .3, W * .58, .03, .02, LIME, 1.4)
    k.box(W / 2, .17, q - .74, W * .63, .34, .86, tint(wood, .9), .6, .02)                        # a step behind it, to look over the top
    for i in range(9): k.box(W / 2 + (i - 4) * .48, .47, q + .285, .4, .74, .03, tint(wood, 1.25), .5, .015)
    for i, c in enumerate([LIME, AMBER, CYAN, WHITE, PINK]):                                    # the five: small, tall, light, glowing, petals
        u = 2.1 + .8 * i; k.turn((u, 1.07, q + .05), [(.15, 0), (.16, .02), (.12, .04), (0, .04)], STEEL, .2, n=18); bottle(k, u, 1.11, q + .05, 1.65, c, i % 3, 1.0); k.turn((u + .2, 1.07, q + .17), [(.03, 0), (.045, .09), (.04, .09), (.027, .01), (0, .01)], tint(c, .8), .1, n=12)
    for j in range(5):
        y = .55 + j * .5; k.box(W / 2, y, -d + .22, W - 1.2, .05, .4, tint(wood, 1.3), .5, .01); k.glow(W / 2, y + .44, -d + .06, W - 1.3, .02, .02, [VIOLET, LIME, CYAN, PINK, AMBER][j], .8)
        for i in range(int((W - 1.6) / .26)): bottle(k, .9 + i * .26 + R.uniform(-.03, .03), y + .03, -d + .24, R.uniform(.8, 1.15), pick([LIME, PINK, CYAN, AMBER, VIOLET, RED]))
    u, q = 6.1, -2.0                                                                         # the kettle; what is in it moves (neon/neon_shops.gd)
    k.turn((u, .16, q), [(.2, 0), (.44, .1), (.56, .34), (.5, .6), (.47, .64), (.52, .7), (.56, .7), (.56, .74), (.46, .74), (.43, .64), (0, .6)], tint(DARK, 1.7), .3, n=30)
    for i in range(3): a = i * TAU / 3 + .5; k.tube([(u + math.cos(a) * .36, .3, q + math.sin(a) * .36), (u + math.cos(a) * .46, .0, q + math.sin(a) * .46)], [.06, .045], DARK, .4, n=8)
    for i in range(7): a = i * TAU / 7; k.glow(u + math.cos(a) * .2, .06, q + math.sin(a) * .2, .12, .05, .12, AMBER, 1.5, i * .14)
    k.tube([(u + .3, .8, q - .1), (u + .5, 1.55, q - .25)], .022, tint(wood, 1.9), .6, n=8)
    seat_table(k, 1.6, -1.5, tint(wood, 1.7), VIOLET); stool(k, .92, -1.5, VIOLET * .8); stool(k, 2.28, -1.5, TEAL * 1.4); k.turn((1.5, .76, -1.42), [(.035, 0), (.055, .09), (.05, .09), (.033, .01), (0, .01)], CREAM, .2, n=14); k.turn((1.72, .76, -1.6), [(.035, 0), (.055, .09), (.05, .09), (.033, .01), (0, .01)], PINK, .2, n=14)
    for i in range(7): lantern(k, .95 + i * (W - 1.9) / 6, 2.72 - .14 * (i % 2), [-.9, -2.3, -1.4, -2.7, -1.2, -2.3, -.8][i], .11, [VIOLET, LIME, PINK, CYAN, AMBER, VIOLET, LIME][i], 1.1)
    for i in range(4): plantpot(k, .68 if i < 2 else W - .68, .03, -.35 - .45 * (i % 2), 1.5 - .25 * (i % 2), leaf=[LIME * .8, VIOLET, CYAN * .8, PINK * .8][i])
    for s in (.75, W - .75):                                                                  # herbs hang on the walls to dry
        for i in range(4): k.tube([(s, 2.9, -2.9 - i * .5), (s, 2.5, -2.9 - i * .5)], [.01, .07], pick([LIME, VIOLET, PINK]) * .6, .9, n=7)
def repairs(k, W, d):
    """a bench full of small things, a mirror with a stand for whoever wants to look different, and the big friendly robot that is being mended"""
    c0 = 1.95; k.box(c0, .82, -d + .5, 3.0, .08, .8, rgb('9a6a45'), .5, .02)
    for i in range(4): k.box(c0 + (i - 1.5) * .92, .4, -d + .5, .08, .8, .7, STEEL, .4)
    for i in range(16): greeble(k, c0 + (i % 8 - 3.5) * .38, 1.5 + (i // 8) * .75, -d + .02, .4, .5, pick([STEEL, RUST, TEAL, AMBER * .6]))
    for i in range(5): u = 1.5 + i * .48; s = R.uniform(.7, 1.15); k.box(u, .86 + .12 * s, -d + .42, .3 * s, .24 * s, .3 * s, pick([RUST, TEAL, STEEL, AMBER * .7]), .45, .03); k.glow(u, .86 + .14 * s, -d + .42 + .155 * s, .12 * s, .05 * s, .01, pick([CYAN, LIME, AMBER]), 1.3, R.random())
    k.turn((.85, .86, -d + .55), [(.2, 0), (.2, .03), (.16, .05), (0, .05)], TEAL, .3, n=20); k.turn((.85, .915, -d + .55), [(.15, 0), (0, .004)], CYAN, 1, 'glow', (1.5, .2), 20)      # the little one sleeps here
    u, q = 4.5, -d + .06                                                                     # the mirror
    k.soft((u, 1.3, q), (1.22, 2.36, .16), rgb('8fb7c4'), .3, 4.5, n=36); k.soft((u, 1.3, q + .06), (1.02, 2.14, .1), rgb('16203a'), .08, 4.5, n=36)
    for s in (-1, 1): k.glow(u + s * .56, 1.3, q + .09, .035, 1.9, .03, WHITE, 1.9, .2)
    for a, b, h in ((-.24, 1.9, .5), (.2, 1.2, .8), (-.1, .7, .3)): k.glow(u + a, b, q + .115, .025, h, .004, tint(CYAN, .8), .5)
    dots(k, u, 2.78, -d + .03, 'star', .07, AMBER, .3); k.turn((u, .03, -d + 1.0), [(.62, 0), (.62, .05), (.56, .08), (0, .08)], STEEL, .3, n=34); k.turn((u, .09, -d + 1.0), [(.57, -.01), (.585, .0), (.57, .012), (.555, .0), (.57, -.01)], CYAN, 1, 'glow', (1.8, .1), 34)
    u, q = 6.3, -2.9                                                                         # a big friendly robot that is being mended
    k.soft((u, .95, q), (1.06, 1.0, .74), rgb('e0a03c'), .35, 3.4, n=36); k.soft((u, 1.72, q), (.78, .56, .6), CREAM, .3, 3.2, n=32); k.box(u, 1.73, q + .29, .56, .3, .03, DARK, .1, .03); k.box(u, .32, q, .7, .3, .5, DARK, .5, .06); k.box(u, .12, q, 1.0, .2, .9, tint(STEEL, .6), .6, .05)
    for s in (-1, 1):
        k.glow(u + s * .13, 1.74, q + .31, .1, .13, .012, AMBER, 2.0); k.tube([(u + s * .55, 1.25, q), (u + s * .74, .95, q + .1), (u + s * .62, .62, q + .35)], [.1, .085, .08], STEEL, .4, n=12, curve=10); k.ball((u + s * .55, 1.27, q), .15, rgb('e0a03c'), .4); k.ball((u + s * .6, .56, q + .38), .12, CREAM, .4)
    k.tube([(u, 1.98, q), (u, 2.2, q)], .02, DARK, n=6); k.ball((u, 2.23, q), .05, RED, 1, 'glow', (2., .2), 9); k.glow(u - .2, 1.1, q + .36, .2, .12, .02, CYAN, 1.3); k.turn((u + .2, 1.1, q + .35), [(.09, 0), (.09, .02), (0, .025)], RED, .3, axis=2)
    for i in range(7): k.tube([(1.2 + i * .85, 3.1, -1.5), (1.3 + i * .85, 2.6 - .1 * (i % 3), -1.5), (1.2 + i * .85, 2.35 - .1 * (i % 3), -1.55)], .02, pick([RED, CYAN, AMBER]) * .6, .5, n=6, curve=9)
    for x, y, q, s in ((.75, .28, -.75, .5), (.78, .73, -.75, .4), (.72, .23, -1.3, .4)): k.crate(x, y, q, s, rgb('6b7a5a') if s == .5 else RUST)
    for i in range(3): k.glow(W / 2, 3.1, -.9 - i * 1.2, 2.6, .05, .1, WHITE, 1.1, i * .2)
    for i in range(5): k.box(W / 2 - 2.6 + i * 1.3, .034, -1.1, .7, .008, .1, AMBER * .8, .6)
def bolt(k):
    """the small lamp robot that comes along; it floats, so it has no legs"""
    k.on('bolt'); k.soft((0, 0, 0), (.34, .30, .30), CREAM, .25, 2.8, n=30); k.soft((0, .0, .1), (.27, .2, .14), rgb('16203a'), .1, 3.2, n=26)
    for s in (-1, 1): k.soft((s * .06, .01, .172), (.05, .075, .014), CYAN, 1, 2.2, 'glow', (2.2, .1), 14); k.soft((s * .19, -.02, 0), (.06, .14, .12), rgb('ff9a5a'), .3, 2.6, n=16); k.tube([(s * .19, -.1, 0), (s * .23, -.19, .05)], [.022, .03], STEEL, .3, n=8)
    k.turn((0, -.15, 0), [(.1, .02), (.12, -.02), (.07, -.06), (0, -.06)], STEEL, .3, n=20); k.turn((0, -.215, 0), [(.065, 0), (.03, -.05), (0, -.06)], AMBER, 1, 'glow', (2.0, .4), 16); k.tube([(0, .14, 0), (.02, .25, -.02)], .009, STEEL, n=6); k.ball((.02, .27, -.02), .032, AMBER, 1, 'glow', (2.4, .7), 12)


# ------------------------------------------------------------------ the capsules and the home
CW, CH = 3.3, 2.75
def capsule(k, u, v, w, col, accent, seed):
    k.shell(u, v, -4, w, CW - .14, CH - .14, col, .28); k.turn((u, v + .05, w), [(.93, -.01), (.96, .05), (.86, .1), (.8, .06), (.8, 0)], tint(col, .5), .3, n=36, axis=2); k.disc(u, v + .05, w + .02, .82, pick(ROOMS), seed)
    k.turn((u, v + .05, w), [(1.0, .012), (1.03, .03), (1.06, .012), (1.03, 0), (1.0, .012)], accent, 1, 'glow', (1.8, u * .3), 36, 2)
    for s in (-1, 1): k.box(u + s * 1.28, v - .9, w + .02, .3, .4, .06, tint(col, .55), .4, .02); k.glow(u + s * 1.28, v - .9, w + .06, .16, .03, .01, accent, 1.2); k.box(u + s * 1.36, v + .9, w + .01, .16, .16, .05, tint(col, .6), .4, .03)
def capsules(k, W, H):
    cols = [rgb(h) for h in ('d7d9e6', 'c9a8c8', '8fb7c4', 'e0b79a', '9aa0c8', 'cfd3d0')]; x0 = (W - 3 * CW) / 2; a, b = x0 + CW, x0 + 2 * CW; k.box(a / 2, H / 2, -3.2, a, H, 3.6, DARK, .9); k.box((b + W) / 2, H / 2, -3.2, W - b, H, 3.6, DARK, .9); k.box(W / 2, (H + CH + .12) / 2, -3.2, CW, H - CH - .12, 3.6, DARK, .9)      # room is left for ours
    for j in range(4):
        for i in range(3):
            if j == 0 and i == 1: continue                                                   # ours
            capsule(k, x0 + (i + .5) * CW, .12 + (j + .5) * CH, [.0, .35, .12, .5, .22][(i * 2 + j * 3) % 5] if j else .0, cols[(i + j * 2) % 6], [CYAN, PINK, AMBER, VIOLET][(i + j) % 4], R.uniform(.35, .98))
    for i in range(4): k.box(x0 + i * CW, H / 2, -.15, .16, H, .3, tint(STEEL, .7), .4, .03); k.glow(x0 + i * CW, H / 2, .01, .02, H * .96, .02, BLUE, .9, i * .2)
    for j in (1, 2, 3):                                                                       # walks along the storeys, with stairs between them
        y = .12 + j * CH - .02; k.box(W / 2, y, .75, W - .4, .07, .62, tint(STEEL, .5), .5, .01); k.glow(W / 2, y - .045, 1.05, W - .5, .025, .025, [PINK, CYAN, AMBER][j - 1], 1.4, j * .2)
        for i in range(int(W / .3)): k.box(.3 + i * .3, y + .42, 1.04, .02, .8, .02, STEEL, .3)
        k.box(W / 2, y + .84, 1.04, W - .5, .04, .05, STEEL, .3)
        for i in range(3): plantpot(k, x0 + (i + .12) * CW + R.uniform(-.1, .2), y + .035, .9, .8)
    k.box(W / 2, H + .15, -1.8, W + .2, .3, 6, tint(DARK, 1.4), .8, .04)
    for i in range(3): k.turn((x0 + (i + .5) * CW, H + .3, -1.6), [(.7, 0), (.74, .05), (.74, 1.2), (.5, 1.5), (0, 1.6)], tint(STEEL, .7), .4, n=20)
    pipes(k, .06, 0, H, .0, 2); pipes(k, W - .3, 0, H, .0, 2)


def home(k):
    """one capsule we live in. u from the middle of the door, w = 0 the street; it is deep and warm"""
    cream, wood, d, y = rgb('e6d8c6'), rgb('a86f48'), 4.2, .12 + CH / 2; k.shell(0, y, -d, 0, CW - .3, CH - .04, cream, .75, 4.6, inner=True); k.box(0, .1, -d / 2, CW - .5, .12, d, wood, .45, .01)
    for i in range(9): k.box(-1.25 + i * .3125, .163, -d / 2, .012, .004, d, tint(wood, .5), .6)
    for s in (-1, 1): k.glow(s * 1.2, y + 1.17, -d / 2, .03, .03, d - .5, AMBER, 1.1)
    k.shell(0, y, -.6, -.02, CW - .16, CH - .16, rgb('d7d9e6'), .3, 4.6, back=False)
    # bed at the back, across
    k.box(0, .36, -d + .62, 2.5, .42, 1.1, tint(wood, .8), .5, .06); k.soft((0, .64, -d + .62), (2.44, .24, 1.06), CREAM, .95, 7, n=36); k.soft((.38, .71, -d + .64), (1.72, .26, 1.16), rgb('6d5bb0'), .98, 6, n=64, wave=.007); k.soft((-.44, .79, -d + .64), (.34, .13, 1.17), rgb('ffb9d9'), .98, 4.5, n=36, wave=.004); k.soft((-.92, .85, -d + .60), (.46, .24, .78), CREAM, .98, 3, n=28, wave=.004)
    for i in range(6): a = i * .33; k.box(-.1 + a, .842, -d + .4 + .22 * (i % 3), .1, .012, .1, [AMBER, PINK, CYAN][i % 3] * .9, .95)
    k.ball((-.62, .98, -d + .95), .13, rgb('8fd8c8'), .95, n=14); [k.ball((-.62 + s * .07, 1.1, -d + .95), .045, rgb('8fd8c8'), .95, n=8) for s in (-1, 1)]; [k.glow(-.62 + s * .045, 1.0, -d + 1.075, .022, .03, .01, DARK, .1) for s in (-1, 1)]
    k.disc(.0, 1.72, -d + .03, .5, CYAN, .5, mat='screen'); k.turn((0, 1.72, -d), [(.5, .02), (.54, .06), (.58, .02)], tint(wood, .7), .4, n=32, axis=2)
    # desk with a computer, on the left as we come in
    k.box(-1.02, .74, -1.75, .56, .06, 1.35, wood, .35, .02)
    for z in (-2.35, -1.15): k.box(-1.02, .42, z, .46, .6, .05, tint(wood, .7), .5, .01)
    k.box(-1.2, 1.12, -1.75, .05, .52, .86, DARK, .3, .02); P = [(-1.17, .9 + .44 * b, -1.75 + .78 * (.5 - a)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1))]; k.put('screen', P, [(1, 0, 0)] * 6, [(a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1))], np.append(PINK, .3)); k.box(-1.2, .82, -1.75, .06, .12, .1, DARK, .3)
    for j in range(4):
        for i in range(9): k.box(-.92 + j * .05, .782, -2.05 + i * .06, .04, .022, .05, [CREAM, PINK, CYAN][(i * 3 + j) % 7 // 3], .5)
    k.turn((-.86, .77, -1.32), [(.04, 0), (.045, .1), (.04, .1), (.035, .09), (0, .09)], RED, .3, n=12); k.turn((-.55, 0.17, -1.7), [(.22, 0), (.22, .03), (.04, .05), (.04, .36), (.2, .4), (.22, .47), (0, .5)], PLUM * 1.4, .8, n=20)
    # shelf with small things, on the right
    for j in range(3):
        v = .95 + j * .42; k.box(1.22, v, -1.7, .3, .04, 1.5, wood, .5, .01)
        for i in range(6):
            z = -1.08 - i * .24; q = (i + j) % 4; c = pick([PINK, CYAN, AMBER, LIME, VIOLET, CREAM, RED]) * .85
            if q == 0: [k.box(1.2, v + .13, z + t * .045 - .06, .16, .2 + .03 * (t % 2), .036, pick([RED, NAVY * 1.5, TEAL, AMBER, PLUM * 1.5]), .8) for t in range(4)]
            elif q == 1: plantpot(k, 1.2, v + .02, z, .55)
            elif q == 2: k.box(1.2, v + .1, z, .05, .16, .13, c, .4, .01); k.box(1.17, v + .12, z, .01, .07, .1, DARK, .2)
            else: k.ball((1.2, v + .08, z), .06, c, .3, n=10)
    k.box(1.2, .42, -1.7, .4, .5, 1.5, cream * .85, .6, .03); [k.box(.99, .42, -1.2 - i * .5, .02, .3, .4, cream, .5, .01) for i in range(3)]
    k.turn((.12, .168, -1.75), [(.78, 0), (.8, .012), (.76, .02), (0, .02)], rgb('c25f7c'), .99, n=36); k.turn((.12, .19, -1.75), [(.56, 0), (.5, .003), (.44, 0)], CREAM, .99, n=36); k.turn((.12, .19, -1.75), [(.24, 0), (0, .003)], AMBER * .9, .99, n=24)
    plantpot(k, 1.05, .16, -.62, 1.7); lantern(k, .12, 2.15, -1.75, .2, rgb('ffc27a'), .9)
    for i in range(9): k.ball((-1.2 + i * .3, 2.33 - .07 * math.sin(i / 8 * math.pi) - .03, -d + .15), .028, [AMBER, PINK, CYAN][i % 3], 1, 'glow', (2, i * .3), 7)
    k.chunk = 'home_front'                                                                    # what stands between us and the room
    k.shell(0, y, -.02, .06, CW - .1, CH - .1, rgb('d7d9e6'), .3, 4.6, back=False, lip=.05); k.turn((0, 2.75, .06), [(0, 0), (.02, .02), (0, .03)], CYAN, n=6, axis=2)
    for u in (-.99, .99): k.box(u, y, .02, .9, CH - .75, .03, CYAN, .1, 0, 'glass')
    for u in (-.55, .55): k.box(u, y - .05, .04, .06, CH - .6, .08, DARK, .3, .01); k.glow(u, y - .05, .09, .02, CH - .8, .01, CYAN, 1.7)
    k.glow(0, y + 1.0, .09, 1.1, .03, .01, CYAN, 1.7); k.box(0, .09, .3, 1.5, .1, .6, STEEL * .6, .5, .02); k.glow(0, .13, .6, 1.4, .03, .02, CYAN, 1.5)
    k.chunk = 'home_door'; k.box(0, y - .05, -.03, 1.06, CH - .72, .03, CYAN, .1, 0, 'glass'); k.glow(-.45, y, .0, .03, .5, .02, PINK, 1.4)


# ------------------------------------------------------------------ the square: a core of light, a tree of pixels, a gate
def square(k):
    k.on('core', (0, 0, -16)); st = rgb('5b5f86')
    k.turn((0, 0, 0), [(1.75, 0), (1.75, .36), (1.68, .42), (1.2, .42), (1.13, .36), (1.13, 0)], st, .5, n=48); k.turn((0, .24, 0), [(1.765, -.02), (1.79, 0), (1.765, .02)], CYAN, 1, 'glow', (1.8, 0), 48); k.turn((0, .03, 0), [(1.12, 0), (0, .02)], NAVY, .2, n=40)
    for i in range(10): a = i / 10 * TAU; k.tube([(1.12 * math.cos(a), .05, 1.12 * math.sin(a)), (.35 * math.cos(a), .07, .35 * math.sin(a))], .018, AMBER, 1, 'glow', (1.7, i * .1), 5)
    k.turn((0, 0, 0), [(.42, 0), (.38, .12), (.2, .2), (.24, .34), (0, .34)], STEEL, .3, n=24)
    for i in range(8): a = (i + .5) / 8 * TAU; k.turn((1.44 * math.cos(a), .42, 1.44 * math.sin(a)), [(.2, 0), (.23, .03), (.22, .07), (.16, .1), (0, .1)], [PLUM * 1.5, RUST, TEAL, rgb('c25f7c')][i % 4], .98, n=16)
    k.on('tree', (-5.1, 0, -16.4)); s = .19; bark, grid = rgb('5a3f5e'), {}
    def vox(p, c, g=.0): grid[tuple(np.round(np.array(p) / s).astype(int))] = (c, g)
    def limb(a, b, r0, r1):
        a, b = np.array(a, float), np.array(b, float); m = int(np.linalg.norm(b - a) / s * 2)
        for t in np.linspace(0, 1, m):
            r = r0 + (r1 - r0) * t; q = a + (b - a) * t; n = int(r / s) + 1
            for x in range(-n, n + 1):
                for z in range(-n, n + 1):
                    if math.hypot(x, z) * s <= r: vox(q + (x * s, 0, z * s), tint(bark, R.uniform(.75, 1.2)))
    limb((0, 0, 0), (.15, 1.7, 0), .42, .27); limb((.15, 1.6, 0), (1.3, 3.0, .5), .24, .1); limb((.1, 1.5, 0), (-1.1, 3.1, .2), .24, .1); limb((.15, 1.7, 0), (.1, 3.8, -.6), .22, .1); limb((-.5, 2.4, .1), (-.4, 3.3, 1.2), .15, .1)
    for i in range(7): a = i / 7 * TAU; limb((0, .1, 0), (.75 * math.cos(a), .0, .75 * math.sin(a)), .2, .1)
    blobs = [((1.4, 3.3, .5), 1.05), ((-1.2, 3.4, .2), 1.15), ((.1, 4.2, -.6), 1.2), ((-.4, 3.6, 1.2), .95), ((.7, 3.9, .9), .8), ((-.9, 4.1, -.9), .8)]
    for c, r in blobs:
        n = int(r / s) + 1
        for x in range(-n, n + 1):
            for y in range(-n, n + 1):
                for z in range(-n, n + 1):
                    p = np.array([x, y * 1.25, z]) * s; q = np.linalg.norm(p) / r
                    if .72 < q + R.uniform(-.12, .12) < 1.02 and R.random() < .8: h = np.clip(.5 + p[1] / r * .6 + R.uniform(-.2, .2), 0, 1); vox(np.array(c) + np.array([x, y, z]) * s, rgb('b8327f') * (1 - h) + rgb('ff9ad0') * h, .32 + .35 * h)
    for (x, y, z), (c, g) in grid.items(): k.box(x * s, y * s + s / 2, z * s, s * .93, s * .93, s * .93, c, 1, 0, 'voxel', (g, 0))
    k.on('planter', (-5.1, 0, -16.4))
    k.turn((0, 0, 0), [(1.35, 0), (1.35, .3), (1.22, .36), (1.12, .3), (1.12, .1)], st, .6, n=8); k.turn((0, .12, 0), [(1.14, 0), (0, .05)], rgb('2f4a3c'), .95, n=8); k.turn((0, .2, 0), [(1.36, -.015), (1.385, 0), (1.36, .015)], PINK, 1, 'glow', (1.5, .2), 8)
def lamp(k, u, w, turn=1, h=3.7):
    k.turn((u, 0, w), [(.16, 0), (.16, .1), (.09, .16), (.06, .4), (.045, h - .5)], DARK, .4, n=12); k.tube([(u, h - .55, w), (u, h, w), (u + turn * .5, h + .12, w), (u + turn * .95, h, w)] if turn else [(u, h - .5, w), (u, h, w)], .035, DARK, n=8, curve=12); x = u + turn * .95; k.turn((x, h - .1, w), [(.05, .12), (.2, .04), (.24, -.02), (0, -.02)], DARK, .4, n=18); k.turn((x, h - .13, w), [(.2, 0), (.1, -.05), (0, -.06)], rgb('ffd29a'), 1, 'glow', (3., u), 16)


def street(k):
    """small things along the pavements, cables overhead, the broken end of the road"""
    k.on('things')
    def bin_(x, z, c): k.box(x, .45, z, .55, .85, .5, c, .5, .05); k.box(x, .92, z, .6, .1, .55, tint(c, .6), .4, .03); k.glow(x, .7, z + .255, .3, .05, .01, LIME, 1.2)
    def vend(x, z, s, c, a):                                                                  # a machine that sells drinks; s: which way it looks
        k.box(x, 1.0, z, .75, 2.0, 1.0, c, .35, .06); k.box(x + s * .37, 1.22, z, .04, 1.3, .82, DARK, .2, .01); k.glow(x + s * .39, 1.9, z, .02, .12, .8, a, 1.8)
        for i in range(4):
            k.glow(x + s * .385, .72 + i * .3, z, .02, .02, .78, WHITE, 1.0)
            for j in range(6): k.turn((x + s * .4, .74 + i * .3, z - .32 + j * .128), [(.035, 0), (.04, .01), (.04, .15), (.02, .18), (0, .18)], pick([RED, CYAN, LIME, AMBER, PINK, VIOLET]), 1, 'glow', (.7, 0), 7)
        k.box(x + s * .38, .35, z, .03, .22, .6, DARK, .3)
    vend(3.95, -1.42, -1, rgb('b8354a'), PINK); vend(3.95, -.29, -1, rgb('2c5f9a'), CYAN); vend(3.95, -2.55, -1, rgb('2f7a6a'), LIME); bin_(-3.9, -3.7, TEAL); bin_(3.9, -10.4, PLUM)
    for x, z, t in ((-3.2, 6.8, 0), (3.2, .6, 0), (-3.2, -7.8, 0), (3.2, -9.5, 0)): lamp(k, x, z, -1 if x > 0 else 1)
    for x, z in ((3.75, 8.6), (-3.75, 11.0), (-6.6, -20.6), (8.35, -13.45), (8.1, -11.4), (8.2, -12.3)): plantpot(k, x, 0, z, 2.3, leaf=pick([rgb('4fae7a'), rgb('3f9aa0'), rgb('b05aa8')]))
    for x, z in ((3.95, 4.7), (3.65, 5.2), (4.0, 5.4)): h = R.uniform(.4, .6); k.crate(x, h / 2, z, h, pick([RUST, rgb('8a7a55'), TEAL]))
    # the stall where furniture is given away; what stands on it comes from the game (neon/neon_house.gd)
    wood = rgb('a8683f'); k.box(7.15, .48, -20.34, 2.6, .92, .5, tint(wood, .75), .7, .04); k.box(7.15, .97, -20.34, 2.76, .07, .68, wood, .4, .03); k.glow(7.15, .9, -20.0, 2.5, .025, .025, AMBER, 1.5)
    for i in range(9): k.box(6.03 + i * .28, .47, -20.07, .24, .84, .03, tint(wood, 1.0 + .2 * (i % 2)), .7, .01)
    for x in (5.86, 8.44):
        for z in (-20.05, -22.0): k.tube([(x, 0, z), (x, 2.72 if z > -21 else 3.1, z)], .045, tint(wood, .7), .6, n=8)
    for y in (.5, 1.1, 1.7): k.box(7.3, y, -21.88, 2.3, .05, .4, tint(wood, 1.1), .6, .015); k.glow(7.3, y - .035, -21.68, 2.2, .015, .015, AMBER, 1.0)
    k.box(7.3, 1.2, -22.1, 2.4, 2.3, .05, tint(wood, .6), .8, .01); awning(k, 7.15, 3.12, -22.05, 2.9, 1.1, rgb('3f8f8a'), rgb('f3dcc0')); awning(k, 7.15, 2.74, -21.0, 2.9, 1.15, rgb('3f8f8a'), rgb('f3dcc0'))
    for i in range(4): lantern(k, 6.1 + i * .7, 2.2 + .05 * (i % 2), -20.35, .1, [AMBER, rgb('ff7a5a'), AMBER, rgb('ff9ac0')][i], 1.2)
    k.box(7.3, .15, -21.2, 2.6, .3, 1.0, tint(wood, .9), .7, .02)
    for i in range(3): k.tube([(8.62, .05, -20.9 - i * .12), (8.56, 1.5 + .2 * i, -20.85 - i * .12)], .035, tint(wood, 1.2 - .15 * i), .7, n=6)
    # a scooter that floats a little
    x, z = 3.0, 6.5; paint, dark = rgb('ff7a4a'), rgb('2a2b3d')
    k.soft((x, .62, z + .36), (.36, .36, .80), paint, .22, 2.8); k.soft((x, .56, z + .74), (.26, .22, .2), dark, .5); k.soft((x, .86, z + .40), (.30, .15, .66), dark, .7, 3.2); k.soft((x, .34, z - .22), (.34, .10, .92), dark, .5, 3.6)
    k.soft((x, .30, z + .1), (.30, .16, 1.0), tint(paint, .6), .3, 3); k.soft((x, .70, z - .60), (.42, .66, .13), paint, .22, 2.6); k.soft((x, .93, z - .70), (.2, .2, .13), CREAM, .2, 2.4);
    k.tube([(x, .95, z - .6), (x, 1.14, z - .5)], .032, STEEL, .3); k.tube([(x - .32, 1.13, z - .40), (x - .16, 1.18, z - .5), (x + .16, 1.18, z - .5), (x + .32, 1.13, z - .40)], .02, STEEL, .3, curve=12)
    for s in (-1, 1): k.tube([(x + s * .24, 1.16, z - .455), (x + s * .35, 1.12, z - .385)], .032, dark, .8); k.tube([(x + s * .2, 1.18, z - .5), (x + s * .25, 1.36, z - .54)], .009, STEEL, n=5); k.soft((x + s * .27, 1.38, z - .54), (.13, .09, .03), dark, .15); k.tube([(x + s * .17, .36, z - .5), (x + s * .172, .40, z + .1), (x + s * .185, .62, z + .5)], .011, CYAN, 1, 'glow', (1.8, .2), 5, 12)
    for q in (-.66, .60): k.turn((x, .19, z + q), [(.10, -.06), (.23, -.03), (.25, .0), (.23, .05), (.1, .09), (0, .09)], dark, .3, n=22); k.turn((x, .125, z + q), [(.2, 0), (0, -.01)], CYAN, 1, 'glow', (2.4, q), 20)
    k.soft((x, .93, z - .765), (.13, .13, .03), WHITE, 1, 2, 'glow', (2.6, 0)); k.glow(x, .64, z + .845, .15, .045, .02, RED, 2.2); k.box(x, .98, z + .86, .34, .26, .3, tint(CREAM, .9), .6, .04); k.glow(x, .98, z + 1.015, .12, .1, .01, PINK, 1.3)
    for i in range(11):                                                                       # cables from roof to roof
        z = 9 - i * 1.9 + R.uniform(-.6, .6); y0, y1 = R.uniform(5.2, 9.5, 2); X = 4.4; k.tube([(-X, y0, z), (0, min(y0, y1) - R.uniform(.5, 1.1), z + R.uniform(-.6, .6)), (X, y1, z + R.uniform(-1, 1))], R.uniform(.012, .03), tint(DARK, .5), .6, n=5, curve=18)
    for z, c0 in ((6.6, .0), (1.2, .5), (-7.6, .2)):                                             # lanterns on a line across the street
        P = [(-4.3, 4.6, z), (0, 3.95, z - .2), (4.3, 4.7, z)]; k.tube(P, .012, DARK, n=4, curve=16)
        for i in range(1, 8): t = i / 8; x = -4.3 + 8.6 * t; y = 4.6 * (1 - t) + 4.7 * t - .7 * 4 * t * (1 - t) * .98; lantern(k, x, y - .3, z - .2 * 4 * t * (1 - t), .11, [rgb('ff7a3a'), rgb('ff5a8a'), rgb('ffb04a')][i % 3], 1.15)
    k.on('things')
    for i, (x0, c) in enumerate(((-2.2, CYAN), (-1.9, CYAN), (-1.25, PINK), (1.1, AMBER), (1.45, CYAN), (2.25, PINK))):       # the lines of a circuit in the road
        P = [(x0, 12.0)]; z = 12.0
        while z > -12.5: z2 = z - R.uniform(1.5, 4.5); d = pick([-.25, .25, 0, 0]); x1 = np.clip(P[-1][0] + d, -2.45, 2.45); P += [(P[-1][0], z2), (x1, z2 - abs(x1 - P[-1][0]))]; z = P[-1][1]
        run = 0
        for (a, z0), (b, z1) in zip(P, P[1:]):
            L = math.hypot(b - a, z1 - z0)
            if L < 1e-4: continue
            n = np.array([-(z1 - z0), b - a]) / L * .014; q = [(a - n[0], .006, z0 - n[1]), (a + n[0], .006, z0 + n[1]), (b + n[0], .006, z1 + n[1]), (b - n[0], .006, z1 - n[1])]; t = [run, run, run + L, run + L]; k.put('trace', [q[j] for j in (0, 1, 2, 0, 2, 3)], [(0, 1, 0)] * 6, [(t[j], i * .37) for j in (0, 1, 2, 0, 2, 3)], np.append(c, 1)); run += L
    k.on('bridge', (0, 0, -10.2)); k.box(0, 6.2, 0, 9.4, .3, 1.9, NAVY, .6, .05); k.box(0, 8.4, 0, 9.4, .22, 2.0, NAVY, .6, .05)     # a bridge from house to house
    for s in (-1, 1):
        k.glow(0, 6.02, s * .93, 9.2, .04, .04, PINK, 1.8); k.box(0, 7.3, s * .9, 9.2, 2.0, .04, CYAN, .1, 0, 'glass')
        for i in range(8): k.box(-4.4 + i * 1.257, 7.3, s * .92, .08, 2.1, .08, STEEL, .4)
    for i in range(4): plantpot(k, -3.4 + i * 2.2, 6.35, .3, 1.5); k.glow(-3 + i * 2, 8.26, 0, .9, .03, .2, AMBER, 1.6)
    k.on('edge')                                                                              # here the world is not finished: the road comes apart into cubes
    for i in range(420):
        t = R.random() ** 1.6; s = .5 * (1 - t) * R.uniform(.5, 1.1) + .09; p = (R.uniform(-5.5, 5.5), -.2 - R.uniform(0, 1.8) * (1 - t) - (s / 2) + R.uniform(-1.5, 2.2) * t, 12.2 + t * 11 + R.uniform(0, .6))
        if p[1] > -.35 and p[2] < 14.5: continue
        k.box(*p, s, s, s, pick([NAVY, DARK, PLUM, TEAL * .7]), .7); q = R.random()
        if q < .35: k.glow(p[0], p[1] + s / 2, p[2], s * .8, .012, s * .8, pick([CYAN, PINK, VIOLET]), .9, q * 3)


# ------------------------------------------------------------------ the city far away, a flyer, a fish of light
def city(k):
    global R; R = np.random.default_rng(5); k.on('city'); cs = [rgb(h) for h in ('1d2350', '2a1f4e', '142f4a', '30204a', '1a2a5a')]
    def tower(x, z, w, h, y0=-60, c=None, spire=True):
        c = pick(cs) if c is None else c; s = R.random(); y = y0; W = w; n = int(R.integers(2, 5)); H = h - y0
        for i in range(n):
            t = H * [.62, .2, .11, .07][i] * R.uniform(.85, 1.1); k.box(x, y + t / 2, z, W, t, W * R.uniform(.8, 1.1), c, s, 0, 'tower'); y += t
            k.glow(x, y - .3, z, W * 1.015, .16, W * 1.015, pick([CYAN, PINK, AMBER, VIOLET, BLUE]), R.uniform(1.2, 2.2), s); W *= R.uniform(.55, .82)
        for q in (-1, 1):
            if R.random() < .6: k.box(x + q * w * .52, y0 + H * .35, z + R.uniform(-.3, .3) * w, w * .18, H * .7, w * .3, tint(c, 1.3), s + .1, 0, 'tower')
        if spire: k.tube([(x, y, z), (x, y + h * .22, z)], [w * .05, w * .01], tint(c, 1.5), .5, n=5); k.ball((x, y + h * .22, z), w * .05, RED, 1, 'glow', (2.5, s), 6)
    for i in range(16): x = R.uniform(-52, 52); tower(x, R.uniform(-74, -58), R.uniform(5, 9), R.uniform(-6, 9) + abs(x) * .22)
    for i in range(20):
        x = R.uniform(-75, 75); tower(x, R.uniform(-100, -72), R.uniform(8, 13), R.uniform(16, 40) * (.55 if abs(x) < 14 else 1))
    for i in range(26): x = R.uniform(-150, 150); tower(x, R.uniform(-175, -125), R.uniform(12, 20), R.uniform(26, 70) * (.6 if abs(x - 6) < 22 else 1))
    c = rgb('241b52')                                                                         # the great server in the middle: cubes on cubes
    for w, y0, y1 in ((34, -60, 8), (27, 8, 28), (20, 28, 46), (13, 46, 62), (7, 62, 74)): k.box(5, (y0 + y1) / 2, -138, w, y1 - y0, w, c, .37, 0, 'tower'); k.glow(5, y1 - .4, -138, w * 1.02, .35, w * 1.02, [PINK, CYAN][w % 2], 1.6, w * .1)
    k.glow(5, 95, -138, .9, 44, .9, CYAN, 2.2)
    for i in range(60):                                                                       # behind and beside us as well, only simple
        a = R.uniform(-.5, 3.64); r = R.uniform(48, 90); x, z = math.cos(a) * r, math.sin(a) * r * .9 + 5
        if z > -10: tower(x, z, R.uniform(7, 14), R.uniform(8, 34), spire=False)
    for near, far, n, w, h in ((40, 62, 15, (6, 10), (-9, 12)), (66, 100, 26, (8, 14), (4, 30)), (105, 165, 36, (12, 20), (16, 52))):      # and what one sees from the roof of the house, towards the east
        for i in range(n): a = -1.15 + 2.3 * (i + R.uniform(.1, .9)) / n; r = R.uniform(near, far); tower(12 + math.cos(a) * r, -3 + math.sin(a) * r, R.uniform(*w), R.uniform(*h), spire=i % 3 == 0)
def flyer(k):
    k.on('flyer'); c = rgb('8a93b8'); k.tube([(0, 0, -1.6), (0, .02, -1.2), (0, .1, -.3), (0, .12, .5), (0, .08, 1.3), (0, .06, 1.6)], [.1, .42, .6, .62, .5, .3], c, .2, n=16, curve=20); k.ball((0, .42, -.15), .48, DARK, .05, n=16, squash=.75)
    for s in (-1, 1):
        k.box(s * .72, -.05, .7, .5, .16, 1.3, tint(c, .7), .3, .06); k.box(s * .62, -.05, -.8, .34, .14, .7, tint(c, .7), .3, .05); k.glow(s * .72, -.05, 1.37, .4, .1, .04, RED, 3, .1); k.glow(s * .3, -.02, -1.5, .22, .08, .06, WHITE, 3.5); k.glow(s * .72, -.15, .7, .36, .02, 1.1, CYAN, 2)
def koi(k):
    k.on('koi'); L = 3.4; w = lambda u: .46 * math.sin(min(1, u * 1.02 + .05) ** .62 * math.pi) ** .8 + .02
    def dot(p, u, c, g, s=.05): k.box(*p, s, s, s, c, 1, 0, 'voxel', (g, u))
    for i in range(34):
        u = i / 33; r = w(u); z = (u - .5) * L; n = max(4, int(r * 40))
        for j in range(n):
            a = (j + .5 * (i % 2)) / n * TAU; x, y = math.cos(a) * r * .72, math.sin(a) * r; spot = math.sin(u * 13 + 1) * math.cos(a * 2 + u * 5) + .5 * math.sin(a); c = rgb('ff6a3c') if spot > .25 else rgb('c8f6ff'); dot((x, y, z), u, c, 1.2)
    for i in range(16):
        for j in range(-7, 8):
            t = i / 15; q = j / 7
            if abs(q) < .22 and t > .45: continue
            dot((0, q * (.12 + .62 * t), L * .47 + t * (.75 + .3 * abs(q))), 1 + t * .35, rgb('ff9a6a') if (i + j) % 3 else rgb('c8f6ff'), 1.1, .04)
    for s in (-1, 1):
        for i in range(9):
            for j in range(6): t, q = i / 8, j / 5; dot((s * (.27 + t * .62), -.16 - t * .22, -L * .24 + q * .3 + t * .4), .25 + .1 * t, rgb('ffb08a'), 1., .036)
        dot((s * .21, .12, -L * .40), .1, DARK, .0, .1)
        for i in range(8): dot((s * (.12 + i * .02), -.05 - i * .04, -L * .5 - i * .035), .0, AMBER, 1., .025)
    for i in range(12):
        for j in range(4): t = i / 11; dot((0, w(.25 + .4 * t) + .03 + j * .055 * math.sin((t * .8 + .15) * math.pi), (-.25 + .4 * t) * L), .25 + .4 * t, rgb('ff9a6a'), 1.1, .04)


# ------------------------------------------------------------------ dirt and drips for the walls: one picture for all of them
def grunge(n=512):
    r = np.random.default_rng(3); f = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(f, f)
    def cloud(p, sx=1., sy=1., lo=1.): d = np.hypot(X * sx, Y * sy); d[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * d ** -p * (d >= lo)).real; a -= a.min(); a /= a.max(); s = np.argsort(np.argsort(a.ravel())).reshape(n, n) / (n * n); return .5 * a + .5 * s
    big, fine, drip = cloud(1.7), cloud(.9, lo=6), cloud(1.5, .35, 5.); hgt = .6 * big + .5 * fine; gx, gy = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 9, (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * 9
    save_png(HERE / 'art/tex/neon_grunge.png', np.stack([big, fine, drip], 2).astype(np.float32)); nn = np.stack([-gx, gy, np.ones_like(gx)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save_png(HERE / 'art/tex/neon_grunge_nrm.png', (nn * .5 + .5).astype(np.float32))


def heaven(k, a, s, n):
    """how much of the sky one sees from every place, 0 to 1: the street in small boxes, and light that comes down through them layer by layer"""
    H = n[1] + 26; N = np.array([n[0], H, n[2]]); full = np.zeros(N[::-1], bool)
    for (chunk, mat), ps in k.d.items():
        if mat not in ('wall', 'voxel', 'room') or chunk == 'street.things': continue
        T = np.vstack([q[0] for q in ps]).reshape(-1, 3, 3); m = np.clip(np.ceil(np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1) / .2).astype(int), 1, 80)
        for q in np.unique(m):
            t = T[m == q]; i, j = np.meshgrid(np.arange(q + 1), np.arange(q + 1)); g = i + j <= q; u, v = i[g] / q, j[g] / q; P = t[:, None, 0] * (1 - u - v)[None, :, None] + t[:, None, 1] * u[None, :, None] + t[:, None, 2] * v[None, :, None]; c = np.floor((P.reshape(-1, 3) - a) / s).astype(int); c = c[np.all((c >= 0) & (c < N), 1)]; full[c[:, 2], c[:, 1], c[:, 0]] = True
    store = pathlib.Path(tempfile.gettempdir()) / 'neon_parts' / f'sky_{hashlib.md5(np.packbits(full).tobytes()).hexdigest()}.npy'
    if store.exists(): return np.load(store)                                                    # the same boxes, the same sky
    todo = []; iz, ix = np.meshgrid(np.arange(n[2]), np.arange(n[0]), indexing='ij')
    for el in (18, 38, 60, 84):
        for az in np.arange(12 if el < 80 else 3) * TAU / (12 if el < 80 else 3) + el: d = 1 / math.tan(math.radians(el)) * s[1]; w = math.sin(math.radians(el)) * math.cos(math.radians(el)) + .05; dx, dz = math.cos(az) * d / s[0], math.sin(az) * d / s[2]; m = max(1, math.ceil(max(abs(dx), abs(dz)))); todo.append((dx, dz, m, w))
    def some(part):                                                                              # numpy lets several threads count at once
        got = np.zeros((n[2], n[1], n[0]), np.float32)
        for dx, dz, m, w in part: walk(np.ones((n[2], n[0]), np.float32), full, got, H, dx, dz, m, w, iz, ix, n)
        return got
    with concurrent.futures.ThreadPoolExecutor(6) as ex: got = sum(ex.map(some, [todo[i::6] for i in range(6)]))
    r = np.clip(got / sum(q[3] for q in todo), 0, 1) ** .8; np.save(store, r); return r
def walk(L, full, got, H, dx, dz, m, w, iz, ix, n):
    for y in range(H - 1, -1, -1):
        for q in range(m):                                                                    # a flat ray crosses several boxes in one layer
            x, z = np.round(ix + dx / m).astype(int), np.round(iz + dz / m).astype(int)
            fx, fz = ix + dx / m, iz + dz / m; x0, z0 = np.floor(fx).astype(int), np.floor(fz).astype(int); tx, tz = fx - x0, fz - z0; P = np.pad(L * ~full[:, y, :], 1, constant_values=1); g = lambda zz, xx: P[np.clip(zz + 1, 0, n[2] + 1), np.clip(xx + 1, 0, n[0] + 1)]
            L = (g(z0, x0) * (1 - tx) + g(z0, x0 + 1) * tx) * (1 - tz) + (g(z0 + 1, x0) * (1 - tx) + g(z0 + 1, x0 + 1) * tx) * tz
        if y < n[1]: got[:, y, :] += w * L
    return L
def light(k):
    """neon/lamps.json to art/light/street.bin: size, corner, extent, then three pictures in space (half floats, r g b a): signs, lamps, and the way the light comes"""
    d = json.loads((HERE / 'neon/lamps.json').read_text('utf8')); a, b, s = (np.array(d[q], float) for q in ('from', 'to', 'step')); n = np.round((b - a) / s).astype(int); G = [a[i] + (np.arange(n[i]) + .5) * s[i] for i in range(3)]; Z, Y, X_ = np.meshgrid(G[2], G[1], G[0], indexing='ij'); P = np.stack([X_, Y, Z], 3).astype(np.float32)
    lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); inside = {q: np.all((P >= r[:3]) & (P <= r[3:]), 3) for q, r in d['rooms'].items()}; outside = ~np.any(list(inside.values()), 0) if inside else np.ones(P.shape[:3], bool)
    out = {q: np.zeros(P.shape[:3] + (4,), np.float32) for q in ('neon', 'warm', 'way')}; total = np.full(P.shape[:3], 1e-5, np.float32)      # warm.a: the lamps of the player's house, whose colour is chosen
    for l in d["lamps"]:
        v = np.array(l["at"], np.float32) - P; r = np.linalg.norm(v, axis=3); kk = np.maximum(1 - (r / l['reach']) ** 4, 0) ** 2 * np.maximum(r, .3) ** -1.2 * l['power'] * (inside[l['room']] if l.get('room') else outside); c = lin(rgb(l.get('ink', 'ffb673')))
        if l['kind'] == 'home': out['warm'][..., 3] += kk
        else: out[l['kind']][..., :3] += kk[..., None] * c
        w = kk * float(c @ (.3, .5, .2)); total += w; out['way'][..., :3] += (w / np.maximum(r, .3))[..., None] * v
    out['way'] /= total[..., None]; out['way'][..., 3] = heaven(k, a, s, n) * ~inside['archive']; f = HERE / 'art/light/street.bin'; f.write_bytes(np.array(n, '<i4').tobytes() + np.array([*a, *(n * s)], '<f4').tobytes() + b''.join(out[q].astype('<f2').tobytes() for q in ('neon', 'warm', 'way'))); print(f'light {n} from {len(d["lamps"])} lamps, {f.stat().st_size / 1e6:.1f} MB')


X = 4.45
def main():
    todo = set(sys.argv[1:]) or {'grunge', 'street', 'home', 'rooms', 'furniture', 'canal', 'boat', 'bus', 'city', 'flyer', 'koi', 'ember', 'bolt', 'finds', 'feasts', 'archive', 'light'}
    if 'grunge' in todo: grunge()
    for f in (city, flyer, koi, bolt):
        if f.__name__ in todo: q = Kit(); f(q); q.save('neon_' + f.__name__)
    if 'ember' in todo:
        import neon_folk as e
        for n, made_ in (('ember', e.ember), ('pip', lambda q: e.small(q, 0)), ('moss', lambda q: e.small(q, 1))): q = Kit(); made_(q); q.save('neon_' + n)
    if 'finds' in todo:
        import neon_finds; neon_finds.build()
    for n in ('feasts', 'archive'):
        if n in todo: __import__('neon_' + n).build()
    import neon_home as h, neon_rooms as r
    if 'furniture' in todo:
        import neon_furniture as f; q = Kit(); f.furniture(q); q.save('neon_furniture')
    parts = dict(street=whole_street, home=lambda: made(h.outside, h.inside), rooms=lambda: made(r.rooms), canal=lambda: made(h.canal), boat=lambda: made(h.boat), bus=lambda: made(h.bus)); keep = pathlib.Path(tempfile.gettempdir()) / 'neon_parts'; keep.mkdir(exist_ok=True)
    for n in parts:
        if n in todo or ('light' in todo and n in ('street', 'home', 'rooms', 'canal') and not (keep / n).exists()): q = parts[n](); q.save('neon_' + n); (keep / n).write_bytes(pickle.dumps(q.d))
    if 'light' in todo: q = Kit(); q.d = {(n + '.' + c, t): v for n in ('street', 'home', 'rooms', 'canal') for (c, t), v in pickle.loads((keep / n).read_bytes()).items()}; light(q)
def made(*how):
    k = Kit()
    for f in how: f(k)
    return k
def whole_street():
    k = Kit()
    # left side, from near to far (they look to +x, so u runs away from us)
    k.on('arcade', (-X, 0, 11.6), 'x'); front(k, 7.8, 15.5, 0, rgb('4a4470'), PINK, seed=2); shop(k, 7.8, 5.4, rgb('4a4470'), PINK, inside=PLUM * .8, floor=rgb('2a2350')); arcade(k, 7.8, 5.4)
    k.on('noodle', (-X, 0, 3.7), 'x'); front(k, 7.0, 12.6, 0, rgb('6a4a50'), AMBER, seed=4, floors0=3.9); shop(k, 7.0, 2.6, rgb('6a4a50'), AMBER, inside=rgb('6b4a40'), high=3.7); noodles(k, 7.0, 2.6)
    k.on('potion', (-X, 0, -3.4), 'x'); front(k, 7.4, 18.5, 0, rgb('3a4668'), VIOLET, seed=7); shop(k, 7.4, 5.2, rgb('3a4668'), VIOLET, inside=rgb('3a2a4a')); potions(k, 7.4, 5.2)
    # right side (they look to -x, u runs towards us)
    global R; R = np.random.default_rng(21); k.on('capsules', (X, 0, -2.2), 'X'); capsules(k, 11.2, 11.4); k.box(-.4, 8, -2.6, .8, 16, 5, NAVY, .9, .05); k.box(12.0, 8, -2.6, 1.6, 16, 5, NAVY, .9, .05)
    k.on('home', (X, 0, 3.4), 'X'); home(k)
    k.on('repair', (X, 0, -10.8), 'X'); front(k, 7.8, 14.5, 0, rgb('41586a'), CYAN, seed=9); shop(k, 7.8, 4.2, rgb('41586a'), CYAN, inside=rgb('4a5560')); repairs(k, 7.8, 4.2)
    # round the square
    k.on('west', (-8.8, 0, -10.8), 'x'); front(k, 12.8, 16.5, 0, rgb('4c3a66'), CYAN, seed=13, floors0=3.4); lower(k, 12.8, rgb('4c3a66'), 3.4)
    for z, w, h, c, q in ((-14.3, 3.5, 15.2, rgb('4a3f66'), 17), (-23.6, 2.9, 12.6, rgb('5a4460'), 19)):       # two towers, and between them there is room for one small house
        k.on('east', (8.8, 0, z), 'X'); front(k, w, h, 0, c, AMBER, seed=q, floors0=3.4, D=6.0, bays=1); lower(k, w, c, 3.4, 1)
    for z, o in ((-14.3, 'Z'), (-20.7, 'z')):                                                   # their sides, over the roof of the house
        k.on('east', (8.8 if o == 'z' else 14.8, 0, z), o); pipes(k, 1.0, 4.2, 12, .02, 2); cooler(k, 2.6, 8.2, .02); window(k, 4.0, 8.4, .02, 1.3, 1.4); window(k, 2.2, 10.6, .02, 1.3, 1.4)
    for n, x, s in (('west', -8.8, 1), ('east', 8.8, -1)):                                      # the sides that look towards the square and the city
        k.on(n, (x if s > 0 else X, 0, -10.8), 'Z'); w = 8.8 - X; c = rgb('3a4668') if s > 0 else rgb('41586a')
        k.on(n, ((-X if s > 0 else 8.8), 0, -10.8), 'Z'); k.box(w / 2, 7, .02, w, 14, .1, c, .9)
        for j in range(4): window(k, w / 2, 2.0 + j * 2.9, .08, 1.6, 1.4)
        pipes(k, .4, 0, 13, .05, 2); cooler(k, w - .7, 5.4, .06)
    square(k); street(k); return k
def lower(k, W, col, H, n=4):
    """a ground floor with doors and lit windows, for houses we only pass by"""
    k.box(W / 2, H / 2, -2.5, W, H, 5, tint(col, .8), .9, .04); b = W / n
    for i in range(n):
        u = (i + .5) * b
        if i % 2: k.box(u, 1.15, .05, 1.2, 2.3, .16, tint(col, .5), .5, .04); k.box(u, 1.12, .12, .95, 2.05, .08, pick([TEAL, RUST, PLUM]), .4, .03); k.glow(u, 2.42, .16, 1.1, .05, .05, AMBER, 2.0); k.glow(u + .32, 1.1, .17, .04, .2, .02, CYAN, 1.5); awning(k, u, 2.95, .1, 1.9, .7, PLUM * 1.3, NAVY * 1.4); plantpot(k, u - .85, 0, .35, 1.5)
        else: window(k, u, 1.6, .03, b * .66, 1.5); k.box(u, .62, .22, b * .66, .3, .32, RUST * .8, .8, .03); [plantpot(k, u + (t - 2) * .36, .68, .22, .7) for t in range(5)]


if __name__ == '__main__': main()
