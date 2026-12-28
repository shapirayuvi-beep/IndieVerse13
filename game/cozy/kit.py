"""A small modelling kit: place shapes in a local frame (x right, y back, z up) that is mapped onto a
planet surface or into a room by a 3x3 basis M and an origin o. Lit shapes go to one Builder, glowing
(unlit) shapes to another, so windows, neon and lanterns can shine at night."""
import math
import numpy as np
from . import organic
from .geo import Builder, box, cone, cylinder, blob, octa, torus, disc, prism_roof, rot_x, rot_y, rot_z

I3 = np.eye(3)


def star_shape(r_out, r_in, depth, points=5):
    """a puffy 3D star lying in the x/z plane (facing -y), centred at the origin"""
    v = [(0, -depth, 0), (0, depth, 0)]
    for i in range(points * 2):
        a = math.pi / 2 + i / (points * 2) * math.tau
        r = r_out if i % 2 == 0 else r_in
        v.append((r * math.cos(a), 0, r * math.sin(a)))
    n = points * 2
    f = []
    for i in range(n):
        a, b = 2 + i, 2 + (i + 1) % n
        f.append((0, a, b)); f.append((1, b, a))
    return v, f


def lathe_z(profile, n=16):
    """profile: list of (radius, z) bottom to top; revolve around z"""
    v, f = [], []
    for (r, z) in profile:
        for i in range(n):
            a = i / n * math.tau
            v.append((r * math.cos(a), r * math.sin(a), z))
    for k in range(len(profile) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
    # caps
    if profile[0][0] > 0:
        f.append(tuple(range(n - 1, -1, -1)))
    if profile[-1][0] > 0:
        last = (len(profile) - 1) * n
        f.append(tuple(range(last, last + n)))
    return v, f


class Kit:
    smooth = False   # set True on a kit to give its round shapes (balls, columns, cones, rings, lathes) soft shading

    R = None         # the planet's radius, for shapes wide enough to feel the curve of the ground

    font_path = None  # the font for solid letters (signature.py)
    metal = None      # a third Builder, for shiny metal parts
    glass = None      # a fourth one, for see-through light: glass and pools of lamp light

    def dip(self, x, y):
        """how far the curved ground lies below the level at (x, y)"""
        return -(x * x + y * y) / (2 * self.R) if self.R else 0.0

    def __init__(self, b, gl=None, M=None, o=(0, 0, 0), rng=None):
        self.b = b
        self.gl = gl if gl is not None else b
        self.M = np.asarray(M if M is not None else I3, float)
        self.o = np.asarray(o, float)
        self.rng = rng if rng is not None else np.random.default_rng(1)

    def sub(self, x=0, y=0, z=0, R=None):
        """a kit whose origin is moved (and turned by R) inside this one"""
        k = Kit(self.b, self.gl, self.M @ (R if R is not None else I3), self.p(x, y, z), self.rng)
        k.smooth = self.smooth; k.R = self.R; k.font_path = self.font_path; k.metal = self.metal
        return k

    def p(self, x, y, z):
        return self.o + self.M @ np.array([x, y, z], float)

    def mesh(self, v, f, col, x=0, y=0, z=0, R=None, glow=False, fix=True, jit=0.0, smooth=False):
        M = self.M @ R if R is not None else self.M
        tgt = self.gl if glow else self.b
        if smooth:
            tgt.add(v, f, col, M=M, o=self.p(x, y, z), jitter=jit, rng=self.rng if jit else None, fix=fix, smooth=True)
        else:
            tgt.add(v, f, col, M=M, o=self.p(x, y, z), jitter=jit, rng=self.rng if jit else None, fix=fix)

    def shape(self, s, x=0, y=0, z=0, R=None, k=1.0, glow=False, tint=1.0):
        """place a soft Shape from organic.py, scaled by k"""
        M = self.M @ R if R is not None else self.M
        (self.gl if glow else self.b).soft(s.V * k, s.F, s.C * (tint, tint, tint) + (0, 0, 0) if s.C.shape[1] == 3 else s.C * (tint, tint, tint, 1), N=s.N, M=M, o=self.p(x, y, z))

    def stone(self, x, y, z, r, col, seed=0, f=3, squash=0.7, R=None, **kw):
        """a weathered boulder of radius r with its middle at x, y, z"""
        self.shape(organic.boulder(col, seed=seed, f=f, squash=squash, **kw), x, y, z, R, k=r)

    def slab(self, x, y, z, sx, sy, sz, col, R=None, bevel=0.06, edge=1.3, foot=0.85):
        """a box like box(), with thin bevels painted lighter"""
        self.shape(organic.slab(sx, sy, sz, col, bevel=bevel, edge=edge, foot=foot), x, y, z, R)

    def box(self, x, y, z, sx, sy, sz, col, R=None, glow=False, jit=0.0):
        """box centred on x,y, from z to z+sz"""
        v, f = box(sx, sy, sz, 0)
        self.mesh(v, f, col, x, y, z, R, glow, jit=jit)

    def cyl(self, x, y, z, r, h, col, n=12, r2=None, R=None, glow=False, jit=0.0):
        if self.smooth and n > 4 and not getattr(self.b, 'fine', False):
            self.shape(organic.drum(r, h, col, max(n, 12) if r > 0.25 else max(n, 8), r2=r2), x, y, z, R, glow=glow)
            return
        v, f = cone(r, h, n, 0, r2=r if r2 is None else r2) if (r2 is None or r2 > 0) else cone(r, h, n, 0)
        self.mesh(v, f, col, x, y, z, R, glow, jit=jit)

    def cone(self, x, y, z, r, h, col, n=12, R=None, glow=False):
        if self.smooth and n > 4 and not getattr(self.b, 'fine', False):
            self.shape(organic.drum(r, h, col, max(n, 12) if r > 0.25 else max(n, 8), r2=0.0), x, y, z, R, glow=glow)
            return
        v, f = cone(r, h, n, 0)
        self.mesh(v, f, col, x, y, z, R, glow)

    def ball(self, x, y, z, r, col, level=1, squash=1.0, seed=0, R=None, glow=False):
        if self.smooth and not glow and not getattr(self.b, 'fine', False):
            from .geo import ico
            V, F = ico(max(level, 2 if r > 0.12 else 1))
            V = np.asarray(V, float) * r; V[:, 2] *= squash      # round, not lumpy: a soft clay shape
            self.mesh(V, [tuple(q) for q in F], col, x, y, z, R, glow, smooth=True)
            return
        v, f = blob(r, level, seed=abs(int(seed)), squash=squash)
        self.mesh(v, f, col, x, y, z, R, glow)

    def dome(self, x, y, z, r, col, squash=1.0, n=16, R=None, glow=False, full=False):
        """a smooth glass dome (half sphere, or a whole one with full=True)"""
        steps = 6
        prof = []
        a0 = -math.pi / 2 if full else 0.0
        for i in range(steps + 1):
            a = a0 + (math.pi / 2 - a0) * i / steps
            prof.append((max(0.0, r * math.cos(a)), r * math.sin(a) * squash))
        prof[-1] = (0.0, prof[-1][1])
        if full:
            prof[0] = (0.0, prof[0][1])
        self.lathe(x, y, z, prof, col, n, R, glow)

    def gem(self, x, y, z, r, h, col, R=None, glow=False):
        v, f = octa(r, h, -h / 2)
        self.mesh(v, f, col, x, y, z, R, glow)

    def ring(self, x, y, z, R0, r, col, n=24, m=6, R=None, glow=False):
        v, f = torus(R0, r, n, m)
        self.mesh(v, f, col, x, y, z, R, glow, fix=False, smooth=self.smooth)

    def roof(self, x, y, z, sx, sy, h, col, R=None):
        v, f = prism_roof(sx, sy, h, 0)
        self.mesh(v, f, col, x, y, z, R)

    def lathe(self, x, y, z, profile, col, n=16, R=None, glow=False):
        if (self.smooth or getattr(self.b, 'fine', False)) and n > 4:
            self.shape(organic.turned(profile, col, n), x, y, z, R, glow=glow)
            return
        v, f = lathe_z(profile, n)
        self.mesh(v, f, col, x, y, z, R, glow, fix=False)

    def star(self, x, y, z, r, col, depth=0.25, R=None, glow=False, inner=0.45):
        v, f = star_shape(r, r * inner, depth)
        self.mesh(v, f, col, x, y, z, R, glow, fix=False)

    def quad(self, pts, col, glow=False, two=True):
        """a flat polygon from local points"""
        P = [tuple(self.p(*q)) for q in pts]
        (self.gl if glow else self.b).add(P, [tuple(range(len(P)))], col, fix=False)
        if two:
            (self.gl if glow else self.b).add(P, [tuple(range(len(P) - 1, -1, -1))], col, fix=False)

    def plank_wall(self, x0, x1, y, z0, z1, cols, plank=0.32, depth=0.2, along='x'):
        """horizontal planks / logs stacked up a wall"""
        z = z0; k = 0
        while z < z1 - 0.01:
            h = min(plank, z1 - z)
            if along == 'x':
                self.box((x0 + x1) / 2, y, z, x1 - x0, depth, h - 0.02, cols[k % len(cols)], jit=0.04)
            else:
                self.box(y, (x0 + x1) / 2, z, depth, x1 - x0, h - 0.02, cols[k % len(cols)], jit=0.04)
            z += h; k += 1

    def window(self, x, y, z, w, h, frame, glass, glow=True, cross=True, face=-1):
        """a framed window on a wall whose outside is toward y*face"""
        t = 0.09
        self.box(x, y, z - t, w + 2 * t, 0.16, t, frame)
        self.box(x, y, z + h, w + 2 * t, 0.16, t, frame)
        self.box(x - w / 2 - t / 2, y, z, t, 0.16, h, frame)
        self.box(x + w / 2 + t / 2, y, z, t, 0.16, h, frame)
        self.box(x, y + face * 0.02, z, w, 0.1, h, glass, glow=glow)
        if cross:
            self.box(x, y + face * 0.07, z + h / 2 - 0.03, w, 0.05, 0.06, frame)
            self.box(x, y + face * 0.07, z, 0.06, 0.05, h, frame)
        self.box(x, y + face * 0.1, z - t - 0.06, w + 0.4, 0.28, 0.08, frame)

    def lantern(self, x, y, z, col=(1.0, 0.78, 0.4), metal=(0.15, 0.12, 0.12), s=1.0):
        self.box(x, y, z, 0.32 * s, 0.32 * s, 0.05 * s, metal)
        self.box(x, y, z + 0.05 * s, 0.24 * s, 0.24 * s, 0.34 * s, col, glow=True)
        for dx in (-1, 1):
            for dy in (-1, 1):
                self.box(x + dx * 0.13 * s, y + dy * 0.13 * s, z + 0.05 * s, 0.04 * s, 0.04 * s, 0.34 * s, metal)
        self.cone(x, y, z + 0.39 * s, 0.24 * s, 0.18 * s, metal, n=4, R=rot_z(math.pi / 4))
        self.cyl(x, y, z + 0.55 * s, 0.03 * s, 0.1 * s, metal, n=5)

    def string_lights(self, a, b, n, sag, cols, r=0.07):
        a = np.asarray(a, float); b = np.asarray(b, float)
        prev = None
        for i in range(n + 1):
            t = i / n
            q = a + (b - a) * t; q[2] -= sag * 4 * t * (1 - t)
            if prev is not None:
                d = q - prev; L = np.linalg.norm(d)
                if L > 1e-4:
                    yaw = math.atan2(d[1], d[0]); pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
                    v, f = box(L, 0.02, 0.02, -0.01)
                    self.mesh(v, f, (0.12, 0.1, 0.1), *(prev + d / 2), R=rot_z(yaw) @ rot_y(-pitch))
            if 0 < i < n:
                self.gem(q[0], q[1], q[2] - 0.08, r, r * 2.2, cols[i % len(cols)], glow=True)
            prev = q
