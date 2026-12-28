"""The halls that lie under the open sky in the new look: the duel arena, the lodge valley, the sky course; and what they share: a painted sky, ground, grass and rivers.

The ground borrows the planets' ground images and shader. A planet's shader measures from the planet's middle, so a flat hall gets a middle far below its floor.
"""
import math
import numpy as np
from panda3d.core import Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter, LODNode, NodePath, PTA_LVecBase4f, SamplerState, Texture, Vec3, Vec4
from . import assets3d, geo, look
from .ahead import away, breathe
from .halls_art import flame, unit

DEEP = 900.0          # how far below the floor the middle of the make-believe planet lies


def _below(h, n):
    p = h.node.getPos(h.node.getTop()); n.setShaderInput('pcenter', Vec3(p.x, p.y, p.z - DEEP))


def noise(w, h, cells, rng, octaves=5):
    """soft noise that joins left to right, 0..1, h rows by w columns; cells: (across, up) of the coarsest step"""
    out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0; cx, cy = cells
    for _ in range(octaves):
        g = rng.random((cy + 2, cx)).astype(np.float32); x = np.arange(w) / w * cx; y = np.arange(h) / h * cy; i, j = x.astype(int), y.astype(int); f, q = x - i, (y - j)[:, None]; f = f * f * (3 - 2 * f); q = q * q * (3 - 2 * q)
        a, b = g[j][:, i % cx], g[j][:, (i + 1) % cx]; c, d = g[j + 1][:, i % cx], g[j + 1][:, (i + 1) % cx]; out += amp * ((a + (b - a) * f) * (1 - q) + (c + (d - c) * f) * q); tot += amp; amp *= 0.5; cx *= 2; cy *= 2; breathe()
    return out / tot


def _sky_picture(top, mid, low, sun, sun_col, cloud, under, cover, seed, down, ranges, stars):
    """the picture on the dome of sky(), painted on a helper thread"""
    W, H = 1536, 512; rng = np.random.default_rng(seed); v = np.linspace(down, 1, H, dtype=np.float32)[:, None]; el = v * math.pi / 2; az = np.linspace(-math.pi, math.pi, W, endpoint=False, dtype=np.float32)[None, :]
    t = np.clip(v, 0, 1) ** 0.62; top, mid, low = (np.asarray(c, np.float32) for c in (top, mid, low)); a = np.clip(t / 0.4, 0, 1)[..., None]; b = np.clip((t - 0.4) / 0.6, 0, 1)[..., None]; img = (low * (1 - a) + mid * a) * (1 - b) + top * b; img = np.broadcast_to(img, (H, W, 3)).copy(); lit = np.full((H, W), 0.5, np.float32)
    if sun:
        sa, se = math.radians(sun[0]), math.radians(sun[1]); c = np.sin(el) * math.sin(se) + np.cos(el) * math.cos(se) * np.cos(az - sa); d = np.arccos(np.clip(c, -1, 1)); lit = np.exp(-d * 1.1); img += np.exp(-(d / 0.42) ** 1.4)[..., None] * np.asarray(sun_col, np.float32) * 0.42; disc = np.clip((0.055 - d) / 0.006, 0, 1)[..., None]
    n = noise(W, H, (7, 5), rng, 6); wisp = noise(W, H, (3, 14), rng, 5); band = np.exp(-((v - 0.27) / 0.2) ** 2); dens = np.clip((n * 0.75 + wisp * 0.35 + band * 0.12 - (1.02 - cover * 0.8)) * 5.5, 0, 1) * np.clip((v - 0.02) * 9, 0, 1); up = np.roll(dens, -9, 0); shade = np.clip(0.75 + (dens - up) * 0.9 - dens * 0.35 + lit * 0.45, 0, 1.25)[..., None]
    col = np.asarray(under, np.float32) * (1 - np.clip(shade, 0, 1)) + np.asarray(cloud, np.float32) * shade; img = img * (1 - dens[..., None] * 0.92) + col * dens[..., None] * 0.92
    if sun:
        img = img * (1 - disc * (1 - 0.75 * dens[..., None])) + np.asarray((1.0, 0.93, 0.74), np.float32) * disc * (1 - 0.75 * dens[..., None])
    for k, (hgt, c) in enumerate(ranges):                          # hills and peaks, one behind the other
        r = noise(W, 1, (5 + 4 * k, 1), rng, 7)[0]; edge = hgt * (0.35 + 1.1 * np.abs(r * 2 - 1) ** 0.8 + 0.25 * r); m = np.clip((edge[None, :] - v) * H * 0.7, 0, 1)[..., None]; g = np.gradient(np.convolve(np.r_[edge[-4:], edge, edge[:4]], np.ones(5) / 5, 'same')[4:-4]) * 260; tone = np.clip(1 + g, 0.8, 1.2)[None, :, None]; foot = np.clip(1 - v / max(hgt, 0.01), 0, 1)[..., None] * 0.45
        img = img * (1 - m) + (np.asarray(c, np.float32) * tone * (1 - foot) + low * foot) * m
    if stars:                                    # each its own brightness; thicker along one band
        x = rng.integers(0, W, stars); y = rng.integers(int(H * 0.2), H, stars); p = rng.random(stars) ** 5 * 0.9 + 0.12; tint = np.array([(1, 0.9, 0.75), (0.8, 0.9, 1), (1, 1, 1)])[rng.integers(3, size=stars)]; img[y, x] += (p[:, None] * tint).astype(np.float32); big = p > 0.6
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            img[np.clip(y[big] + dy, 0, H - 1), (x[big] + dx) % W] += (p[big, None] * tint[big] * 0.4).astype(np.float32)
    t = Texture('sky'); t.setup2dTexture(W, H, Texture.T_unsigned_byte, Texture.F_rgb); t.setRamImage((np.clip(img, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy().tobytes()); t.setMinfilter(SamplerState.FT_linear); t.setMagfilter(SamplerState.FT_linear); t.setWrapV(SamplerState.WM_clamp)
    return t


def sky(h, top, mid, low, sun=None, sun_col=(1, 0.8, 0.5), cloud=(1, 0.95, 0.9), under=(0.7, 0.7, 0.8), cover=0.5, seed=1, down=-0.25, ranges=(), stars=0):
    """a painted dome: colours from the zenith to the horizon, banks of cloud lit from the sun's side, and ranges of far hills (height, colour). sun: (azimuth from +y toward +x in degrees, height in degrees)"""
    t = away(_sky_picture, top, mid, low, sun, sun_col, cloud, under, cover, seed, down, ranges, stars)
    vd = GeomVertexData('sky', GeomVertexFormat.getV3t2(), Geom.UH_static); vw, tw = GeomVertexWriter(vd, 'vertex'), GeomVertexWriter(vd, 'texcoord'); tr = GeomTriangles(Geom.UH_static); m, k = 48, 14
    for j in range(k + 1):
        e = (down + (1 - down) * j / k)
        for i in range(m + 1):
            q = (i / m * 2 - 1) * math.pi; vw.addData3(900 * math.cos(e * math.pi / 2) * math.sin(q), 900 * math.cos(e * math.pi / 2) * math.cos(q), 900 * math.sin(e * math.pi / 2)); tw.addData2(i / m, j / k)
    for j in range(k):
        for i in range(m):
            a = j * (m + 1) + i; tr.addVertices(a, a + 1, a + m + 2); tr.addVertices(a, a + m + 2, a + m + 1)
    g = Geom(vd); g.addPrimitive(tr); gn = GeomNode('sky'); gn.addGeom(g); n = h.node.attachNewNode(gn); n.setTexture(t); n.setTwoSided(True); look.unlit(n); n.setShaderInput('fogDens', 0.0); look.draw_late(n, 10); n.setY(30); return n


def land(h, V, F, C, first='grass', tints=((1, 1, 1, 0),) * 3, lines=(), terrain=1.0, rock=(0.5, 0.47, 0.42)):
    """ground of a hall with the planets' images on it: V points, F triangles, C colours; lines: worn paths ((x, y), (x, y), half width)"""
    from .geo import Builder
    b = Builder(); b.soft(V, F, C); n = h.node.attachNewNode(b.node('land')); tex = [assets3d.image('hearth_ground_' + k) for k in (first, 'soil', 'rock')]
    if not look.ACTIVE or not all(tex):
        return n
    P = lambda p: np.array([p[0], p[1], DEEP]) / math.sqrt(p[0] ** 2 + p[1] ** 2 + DEEP ** 2)
    A, B = PTA_LVecBase4f.emptyArray(8), PTA_LVecBase4f.emptyArray(8); A.setElement(0, Vec4(0, 0, -1, -9)); B.setElement(0, Vec4(0, 0, -1, 0))          # the first is the landing pad of a planet: none here
    for i in range(1, 8):
        p, q, w = lines[i - 1] if i <= len(lines) else ((0, 0), (0, 0), -9.0); A.setElement(i, Vec4(*map(float, P(p)), float(w))); B.setElement(i, Vec4(*map(float, P(q)), 0))
    n.setShader(look.ground_shader(), 2)
    for k, t in zip(('grassTex', 'soilTex', 'rockTex'), tex):
        n.setShaderInput(k, t)
    for k, t in zip(('tintG', 'tintS', 'tintR'), tints):
        n.setShaderInput(k, Vec4(*t))
    _below(h, n); n.setShaderInput('pRad', DEEP); n.setShaderInput('pAmp', 1.0); n.setShaderInput('terrain', terrain); n.setShaderInput('seaLvl', 0.0); n.setShaderInput('rockTint', Vec3(*rock)); n.setShaderInput('pathA', A); n.setShaderInput('pathB', B); n.hide(look.SHADOW_MASK); return n


def water(h, V, F, col=(0.16, 0.30, 0.32)):
    """a stretch of water with the waves of the planets' seas"""
    n = look.water_skin(np.asarray(V, float), np.asarray(F)); n.reparentTo(h.node); _below(h, n); n.setShaderInput('waterCol', Vec3(*col)); n.setTwoSided(True); return n


def tufts(h, pts, colours, B=7, cell=13.0, far=34.0, tall=1.0, flowers=0.0, seed=7):
    """tufts of bent grass at pts (x, y, z, slope along x, slope along y), in squares that thin out with distance"""
    if not look.ACTIVE or not len(pts):
        return
    rng = np.random.default_rng(seed); pts = np.asarray(pts, float); n = len(pts); m = n * B; R = np.repeat(pts, B, 0); r = 0.26 * np.sqrt(rng.random(m)); a = rng.random(m) * math.tau; u, v = r * np.cos(a), r * np.sin(a)
    foot = R[:, :3] + np.stack([u, v, u * R[:, 3] + v * R[:, 4] - 0.03], 1); dr = np.sin(pts[:, 0] * 0.31 + 1) * np.sin(pts[:, 1] * 0.27) + 0.4 * np.sin(pts[:, 0] * 0.9 - pts[:, 1] * 0.7); L = tall * np.repeat(rng.uniform(0.55, 1.25, n) * (1 + 0.25 * dr), B) * rng.uniform(0.12, 0.36, m)
    o = a + rng.normal(0, 0.7, m); lean = np.stack([np.cos(o), np.sin(o), 0 * o], 1); side = np.stack([-np.sin(o), np.cos(o), 0 * o], 1) * (rng.uniform(0.007, 0.013, m) * (1 + tall * 0.2))[:, None]; bend = (rng.uniform(0.15, 0.75, m) * L)[:, None]; up = np.array([0, 0, 1.0]); mid = foot + up * (L * 0.55)[:, None] + lean * bend * 0.3; tip = foot + up * (L * 0.95)[:, None] + lean * bend
    pal = np.array(colours, float); k = np.clip(np.repeat(np.clip(dr * 0.4 + 0.45, 0, 1), B) + rng.normal(0, 0.16, m), 0, 1) * 2.999; i = k.astype(int); C = pal[i] + (pal[i + 1] - pal[i]) * (k - i)[:, None]
    P = np.stack([foot - side, foot + side, mid + side * 0.8, foot - side, mid + side * 0.8, mid - side * 0.8, mid - side * 0.8, mid + side * 0.8, tip], 1); lv = np.array([0, 0, 1, 0, 1, 1, 1, 1, 2]); br, al = np.array([0.52, 0.95, 1.28])[lv], np.array([0.97, 0.9, 0.7])[lv]
    col = np.concatenate([C[:, None] * br[None, :, None], np.broadcast_to(al[None, :, None], (m, 9, 1))], 2); nr = np.broadcast_to((up + lean * 0.35)[:, None], P.shape); q = np.repeat((np.floor(pts[:, 0] / cell) * 1000 + np.floor(pts[:, 1] / cell)).astype(int), B); order = np.tile(np.arange(B) % 3, n); holder = h.node.attachNewNode('grass')
    fl = np.flatnonzero(rng.random(n) < flowers); fp = pts[fl, :3] + rng.uniform(-0.15, 0.15, (len(fl), 3)) * (1, 1, 0); H = rng.uniform(0.2, 0.38, len(fl)) * tall; hue = np.array([(0.93, 0.90, 0.80), (0.88, 0.70, 0.30), (0.62, 0.52, 0.78), (0.86, 0.46, 0.42)])[(np.sin(fp[:, 0] * 0.23 + fp[:, 1] * 0.17) * 1.99 + 2).astype(int)]; tri = []; top_ = fp + up * H[:, None]
    ex, ey = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]); tri.append((fp - ex * 0.006, fp + ex * 0.006, top_, np.tile((0.30, 0.38, 0.16), (len(fl), 1))))
    for j in range(5):
        w = j / 5 * math.tau; d, s = ex * math.cos(w) + ey * math.sin(w), ey * math.cos(w) - ex * math.sin(w); tri.append((top_, top_ + d * 0.05 - s * 0.024 + up * 0.015, top_ + d * 0.05 + s * 0.024 + up * 0.015, hue))
    tri.append((top_ + up * 0.014 + ex * 0.015, top_ + up * 0.014 - ex * 0.01 + ey * 0.014, top_ + up * 0.014 - ex * 0.01 - ey * 0.014, np.tile((0.90, 0.66, 0.18), (len(fl), 1)))); Pf = np.concatenate([np.stack(t[:3], 1) for t in tri]); Cf = np.concatenate([np.concatenate([np.repeat(t[3][:, None], 3, 1), np.full((len(fl), 3, 1), 0.75)], 2) for t in tri]); qf = np.tile((np.floor(pts[fl, 0] / cell) * 1000 + np.floor(pts[fl, 1] / cell)).astype(int), len(tri))
    for c in np.unique(q):
        for step in range(3):
            z = (q == c) & (order == step); f = (qf == c) if step == 0 else np.zeros(len(qf), bool); pp = np.concatenate([P[z].reshape(-1, 3), Pf[f].reshape(-1, 3)])
            if not len(pp):
                continue
            mid_ = pp.mean(0); w_ = geo.weld(pp - mid_, np.concatenate([nr[z].reshape(-1, 3), np.tile(up, (f.sum() * 3, 1))]), np.concatenate([col[z].reshape(-1, 4), Cf[f].reshape(-1, 4)])); node = NodePath(geo.make_geom(*w_[:3], 'blades', w_[3])); lod = LODNode('patch'); lod.addSwitch(far * (1, 0.72, 0.5)[step], 0.0); ln = holder.attachNewNode(lod); ln.setPos(*mid_); node.reparentTo(ln); assets3d.leaves(node).setShader(look.blade_shader(), 3); breathe()
    holder.hide(look.SHADOW_MASK); return holder


def brazier(h, x, y, s=1.0):
    h.stage.put('iron_brazier', x, y, 0, x * 37 + y * 11, s, glow=(1, 0.8, 0.6)); h.fires.append((x, y, 1.38 * s, 0.85 * s, 1.15 * s, x + y)); h.stage.glows.append((x, y, 1.7 * s, 1.3 * s))


# ---------------------------------------------------------------- the Duel Hall
CROWD = [f'crowd_{k}_{p}' for k in ('bear', 'rabbit', 'fox', 'mouse') for p in ('sit', 'up')]


def pvp(h, S):
    C, R = (0.0, 30.0), 18.0; rng = np.random.default_rng(11); W = 333 / 22
    h.theme.update(fog=(0.0045, (0.62, 0.40, 0.32)), amb=((0.34, 0.27, 0.33), (0.24, 0.16, 0.11), (0.42, 0.25, 0.16)), sun=0.78, sun_col=(1.4, 0.95, 0.62), sun_dir=(-0.62, 0.50, 0.60))
    sky(h, (0.15, 0.20, 0.40), (0.62, 0.40, 0.42), (0.98, 0.68, 0.42), (-51, 9), (1.0, 0.62, 0.3), (1.0, 0.72, 0.52), (0.42, 0.29, 0.38), 0.52, 4)
    # sand, raked in rings by the feet of the duellists, darker in the tunnel's shade
    rr = np.r_[0, np.linspace(0.8, R + 0.5, 26)]; n = 72; V = [(C[0], C[1], 0.0)]
    for r in rr[1:]:
        for i in range(n):
            a = i / n * math.tau; V.append((C[0] + math.cos(a) * r, C[1] + math.sin(a) * r, 0.035 * math.sin(r * 2.1 + math.sin(a * 3)) * min(1, r / 3) * (r < R - 0.4) - 0.02 + 0.10 * max(0, r - R + 1.6)))
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [t for j in range(len(rr) - 2) for i in range(n) for a, b in [(1 + j * n + i, 1 + j * n + (i + 1) % n)] for t in ((a, a + n, b + n), (a, b + n, b))]; V = np.array(V); d = np.hypot(V[:, 0] - C[0], V[:, 1] - C[1]); C3 = np.array([0.62, 0.47, 0.31]) * (1 - 0.22 * np.clip((d - R + 2.5) / 2.5, 0, 1))[:, None]
    land(h, V, np.array(F), C3, 'soil', ((1.05, 0.84, 0.62, 0.7), (1.16, 0.93, 0.68, 0.75), (1.6, 1.2, 0.9, 0.5)), [((0, 13), (0, 28), 1.3), ((-9, 30), (9, 30), 2.2)], 0.25)
    for i in range(4):
        S.put('arena_tunnel', 0, 3.15 * i)
    S.put('arena_gate', 0, 12.6); S.put('hall_exit', 0, 0.3, 0, 180, glow=(1.0, 0.72, 0.42))
    for i in range(22):
        a = -90 + 13.5 + W * (i + 0.5); S.put('arena_stand', *C, 0, a)
        if i % 4 != 1:
            S.put('arena_canopy', *C, 0, a, tint=((1, 1, 1), (1.0, 0.86, 0.66))[i % 2])
    for s, x in ((-1, -90 - 13.5), (1, -90 + 13.5)):                # the stands end in stepped walls beside the gate
        S.put('arena_cheek', *C, 0, x)
    for i in range(12):
        S.put('arena_inlay', *C, 0, i * 30)
    S.put('arena_sword', *C)
    for i in range(14):
        a = i / 14 * math.tau + 0.11; S.put('arena_banner', C[0] + math.cos(a) * 31.5, C[1] + math.sin(a) * 31.5, 0, math.degrees(a) - 90, tint=((1, 1, 1), (1.25, 1.35, 0.9))[i % 2])
    for s, nm in ((-1, 'arena_statue_a'), (1, 'arena_statue_b')):
        a = math.radians(90 + s * 32); S.put(nm, C[0] + math.cos(a) * 15.5, C[1] + math.sin(a) * 15.5, 0, math.degrees(a) - 90 - s * 12)
    for x, y, _ in [c for c in h.circles if abs(c[2] - 0.5) < 0.01 or abs(c[2] - 0.35) < 0.01]:
        brazier(h, x, y, 0.8 if y < 12 else 1.15)
    # the crowd: everybody leans or cheers in their own way; the seats by the gate stay free
    dyes = ((1.0, 1.0, 1.0), (0.75, 0.95, 1.1), (1.05, 1.1, 0.75), (0.85, 0.85, 1.15), (1.1, 0.95, 0.9)); k = 0
    for t in range(1, 9):
        r = R + 0.6 + t * 1.3 + 0.42; z = 1.4 + 0.75 * (t + 1); n = int(r * math.radians(333 - 14) / 1.0)
        for i in range(n):
            if rng.random() < (0.62 if S.low else 0.36):
                continue
            a = -90 + 13.5 + 7 + (333 - 14) * (i + rng.uniform(0.3, 0.7)) / n; k += 1; b = math.radians(a)
            S.put(CROWD[int(rng.integers(8))] if rng.random() < 0.8 else CROWD[int(rng.integers(4)) * 2], C[0] + math.cos(b) * r, C[1] + math.sin(b) * r, z - 0.45, a - 90 + rng.uniform(-16, 16), rng.uniform(1.0, 1.16), tint=dyes[int(rng.integers(5))], lv=0 if t < 3 and not S.low else 1)
    h.crowd = k; S.shade(h.node, -18, 12, 18, 48, px=8, z=0.10, dark=0.5)


# ---------------------------------------------------------------- the Sky Gym
def platformer(h, S):
    from .halls_in import one
    rng = np.random.default_rng(5); C = (0.0, 21.0); h.wires = None
    h.theme.update(fog=(0.0028, (0.66, 0.80, 0.94)), amb=((0.40, 0.47, 0.58), (0.20, 0.21, 0.15), (0.30, 0.34, 0.40)), sun=0.8, sun_col=(1.22, 1.06, 0.86), sun_dir=(-0.45, -0.5, 0.74))
    sky(h, (0.20, 0.42, 0.74), (0.45, 0.67, 0.90), (0.84, 0.91, 0.95), (222, 48), (1.0, 0.9, 0.7), (1.0, 0.99, 0.95), (0.62, 0.74, 0.88), 0.60, 6, down=-0.6, ranges=())
    xs = np.linspace(-23, 23, 47); ys = np.linspace(-3, 43, 47); X, Y = np.meshgrid(xs, ys, indexing='ij'); d = np.maximum(np.abs(X), np.abs(Y - 20)); Z = np.where(d > 20.4, -0.12 * (d - 20.4) ** 2 * (1.2 + 0.5 * np.sin(X * 1.3 + Y)), 0.0) - 0.004; n = len(ys); i, j = np.meshgrid(np.arange(46), np.arange(46), indexing='ij'); a = (i * n + j).ravel()
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)]); co = np.array([0.33, 0.45, 0.17]) * (1 + 0.12 * np.sin(V[:, :1] * 0.7) * np.sin(V[:, 1:2] * 0.6))
    for (x, y, r) in [(c[0], c[1], 1.5) for c in h.course[:5]] + [(0, 21, 1.6)] + [(s * 17, y, 3.0) for s in (-1, 1) for y in (7, 30)]:
        co *= (1 - 0.42 * np.clip(1.25 - np.hypot(V[:, 0] - x - 0.5, V[:, 1] - y - 0.5) / r / 1.2, 0, 1))[:, None]
    c0 = h.course[0]; sp = h.springs[0]; lines = [((0, 0), (-2.4, 4.6), 0.9), ((-2.4, 4.6), (c0[0], c0[1]), 0.8), ((0, 1), (sp[0], sp[1]), 0.6), ((sp[0], sp[1]), (0, 38), 0.6), ((-14, 7), (14, 7), 0.6), ((-14, 30), (14, 30), 0.6)]
    land(h, V, F, co, 'grass', ((0.95, 1.0, 0.84, 0.15), (1.15, 1.02, 0.90, 0.2), (1.35, 1.15, 1.02, 0.4)), lines, 1.0, (0.62, 0.52, 0.42))
    pts = []
    for x, y in rng.uniform((-19.6, 0.5), (19.6, 39.5), (3600 if not S.low else 1200, 2)):
        if all(_off((x, y), a, b) > w + 0.35 for a, b, w in lines) and not (abs(abs(x) - 17) < 1.8 and min(abs(y - 7), abs(y - 30)) < 2.3) and math.hypot(x - sp[0], y - sp[1]) > 1.3 and math.hypot(x, y - 21) > 1.0:
            pts.append((x, y, 0, 0, 0))
    tufts(h, pts, ((0.26, 0.42, 0.15), (0.34, 0.52, 0.19), (0.45, 0.60, 0.25), (0.60, 0.68, 0.34)), flowers=0.10, tall=0.9)
    for k in range(10):                                            # the yard's fence: nets one sees through, a sail here and there
        x = -18 + 4 * k; nm = ('sky2_net', 'sky2_sail', 'sky2_net', 'sky2_net', 'sky2_sail_b')
        for y, dg, o in ((0.0, 180, 1), (40.0, 0, 3)):
            if not (o == 1 and abs(x) < 3.0):
                S.put(nm[(k + o) % 5], x, y, 0, dg)
        S.put(nm[(k + 2) % 5], -20.0, 2 + 4 * k, 0, 90); S.put(nm[(k + 4) % 5], 20.0, 2 + 4 * k, 0, -90)
        for y in (0.0, 40.0):
            S.put('sky2_bunting', x, y, 6.0, 0)
        for x_ in (-20.0, 20.0):
            S.put('sky2_bunting', x_, 2 + 4 * k, 6.0, 90)
    S.put('sky2_sail', -2, -0.25, 0, 180); S.put('sky2_sail_b', 2, -0.25, 0, 180); S.put('hall_exit', 0, 0.3, 0, 180, glow=(1.0, 0.95, 0.8))
    # the course: islands, and every third stand is a timber deck on a spar of the mast
    top = h.course[-1][2]
    for k, (x, y, z) in enumerate(h.course):
        big = k in (0, 6, 12, 18); th = math.degrees(math.atan2(y - C[1], x - C[0]))
        if k % 3 == 2:
            S.put(('sky2_deck', 'sky2_deck_b')[k % 2], x, y, z); S.put('sky2_spar', C[0], C[1], z - 1.22, th)
        else:
            nm = 'sky2_isle_big' if big else ('sky2_isle_a', 'sky2_isle_b')[k % 2]; S.put(nm, x, y, z, 0 if big else 90 * (k % 4), sz=min(1.0, (z + 0.06) / 2.7)); m = 1.0 if big else 0.8
            tufts(h, [(x + u * m, y + v * m, z, 0, 0) for u, v in rng.uniform(-1.2, 1.2, (26 if not S.low else 10, 2))], ((0.26, 0.42, 0.15), (0.34, 0.52, 0.19), (0.45, 0.60, 0.25), (0.60, 0.68, 0.34)), cell=60, far=26, flowers=0.2, tall=0.8, seed=k)
            if big and 0 < k < 18:
                S.put('hearth_bush', x + 1.0, y + 1.0, z, 40 * k, 0.45); S.put('sky_sock', x - 1.15, y + 1.1, z, 30 * k, 0.6)
    for q in range(int(math.ceil((top + 3) / 3))):
        S.put('sky2_mast', *C, 3 * q, 50 * q)
    S.put('sky2_shoe', *C); S.put('sky2_nest', *C, 3 * math.ceil((top + 3) / 3), 20)
    fx, fy, ft = h.flag; S.put('sky2_pole', fx, fy, ft); h.spin.append((one(h, 'sky2_flag', fx, fy, ft), 40, 0, 0)); S.put('sky2_tramp', sp[0], sp[1])
    for s in (-1, 1):
        for y in (7.0, 30.0):
            S.put('sky2_stack', s * 17.0, y, 0, 0 if s > 0 else 180); S.put('hearth_bush', s * 17.2, y + 1.2, 4.6, 70 * y, 0.6); S.put('hearth_young', s * 17.4, y - 1.0, 4.55, 33 * y, 0.5)
    S.put('sky2_start', -3.0, 6.0)
    for k, (x, y, z) in enumerate(((-6, 6, 3.5), (6, 9, 4.2), (14, 33, 6.0), (-16, 34, 8.0))):
        n = one(h, 'sky2_star', x, y, z); h.bob.append((n, z, 0.2, 1.3, k)); h.spin.append((n, 15, 0, 0))
    for i, (nm, x, y, d) in enumerate(h.extra):
        S.put(nm, x, y, 0, d)
    # the land beyond the nets: islands near and far, and kites
    for k in range(22):
        a = k * 2.399; r = 32 + 3.2 * k; s = (2.2, 3.4, 1.6, 4.6)[k % 4] * (1 + r / 90); S.put(('sky_isle_a', 'sky_isle_b', 'sky_isle_c')[k % 3], math.cos(a) * r, 20 + math.sin(a) * r, -5 + (k * 7) % 19 + r * 0.05, 57 * k, s, lv=1)
        if k % 2 == 0:
            S.put('hearth_young', math.cos(a) * r, 20 + math.sin(a) * r, -5 + (k * 7) % 19 + r * 0.05, 31 * k, 0.42 * s, lv=1)
    for x, y in ((-17.5, 20), (17.5, 19), (-9, 38.2)):
        S.put('sky_kite', x, y, 0, 60 * x)


def _off(p, a, b):
    """how far p is from the line a b"""
    breathe()
    a, b, p = np.asarray(a, float), np.asarray(b, float), np.asarray(p, float); e = b - a; t = np.clip(((p - a) @ e) / max(e @ e, 1e-9), 0, 1); return float(np.linalg.norm(p - a - e * t))


# ---------------------------------------------------------------- the Explorer's Lodge and its valley
def valley(h, S):
    rng = np.random.default_rng(21); hv = h._hv; rx = h.river_x
    h.theme.update(fog=(0.0055, (0.72, 0.80, 0.86)), amb=((0.33, 0.39, 0.48), (0.20, 0.19, 0.12), (0.30, 0.31, 0.30)), sun=1.0, sun_col=(1.45, 1.18, 0.82), sun_dir=(-0.55, -0.42, 0.62))
    sky(h, (0.22, 0.42, 0.70), (0.50, 0.68, 0.84), (0.90, 0.88, 0.80), (208, 36), (1.0, 0.86, 0.6), (1.0, 0.98, 0.92), (0.62, 0.70, 0.82), 0.52, 12, down=-0.3, ranges=((0.24, (0.52, 0.62, 0.76)), (0.15, (0.40, 0.52, 0.60)), (0.085, (0.30, 0.42, 0.38))))
    # the lodge; its roof keeps the sun off, which the light of the game does not know, so what is inside is painted darker
    IN = (0.50, 0.46, 0.43)
    for s in (-1, 1):
        for k in range(3):
            S.put('lodge_wall', s * 7.0, 1.5 + 3 * k, 0, -90 * s, sx=1.053, tint=IN); S.put('lodge_wall', s * 7.27, 1.5 + 3 * k, 0, 90 * s, sx=1.053)
        for k in range(2):
            S.put('lodge_wall', s * (1.4 + 2.85 * (k + 0.5)), 0.2, 0, 180, tint=IN); S.put('lodge_wall', s * (1.4 + 2.85 * (k + 0.5)), -0.28, 0, 0)
        S.put('lodge_post', s * 6.8, 9.0, 0, 0)
    S.put('lodge_wall', 0, 0.2, 3.4, 180, sz=0.32, tint=IN); S.put('lodge_wall', 0, -0.28, 3.4, 0, sz=0.32)
    for k in range(3):
        S.put('lodge_roof', 0, 0.1 + 3.0 * k, tint=(0.62, 0.60, 0.58))
        for i in range(5):
            S.put('lodge_floor', -5.6 + 2.8 * i, 1.5 + 3 * k, 0, 180 * ((i + k) % 2), sx=0.985, tint=IN)
    S.put('lodge_gable', 0, 0.25, 5.0, 180, tint=IN); S.put('lodge_gable', 0, -0.3, 5.0, 0); S.put('hall_exit', 0, 0.3, 0, 180, glow=(1.0, 0.85, 0.62)); S.put('lodge_table', 0, 4.6, tint=IN); S.put('lodge_rug', 0, 2.2, 0, 0, tint=IN)
    for s in (-1, 1):
        S.put('lodge_drawers', s * 6.84, 4.8, 0, -90 * s, sx=0.62, tint=IN) ;  S.put('hall_sconce', s * 1.72, 0.4, 2.2, 180); S.put('hall_lantern', s * 6.4, 9.0, 2.6, -90 * s, 0.8)
        S.put('hall_pendant', s * 3.4, 3.1, 2.9, 20, 0.95); S.put('hall_pendant', s * 3.4, 6.1, 2.9, 50, 0.95)
    S.put('lodge_gear', -5.3, 0.36, 0, 180, tint=IN); S.put('lodge_map', -4.9, 0.38, 3.85, 180, 0.8, tint=IN); S.put('lodge_map', 6.8, 7.95 - 3.3, 3.9, -90, 0.8, tint=IN); S.put('lodge_map', -6.8, 4.75, 3.9, 90, 0.8, tint=IN); S.put('lodge_rolls', 6.55, 1.1, tint=IN); S.put('lodge_globe', 6.45, 8.1, 0, 0, 0.9, tint=IN); S.put('lodge_rolls', -6.55, 8.2, 0, 90, tint=IN)
    # the ground of the valley; darker under trees and stones, bare where people walk
    keep = [(c[0], c[1], c[2]) for c in h.circles]; xs = np.arange(-52, 52.1, 1.0); ys = np.arange(8.4, 96, 1.0); X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = np.array([[hv(x, y) for y in ys] for x in xs]); over = np.maximum(np.abs(X) - 42, 0) + np.maximum(Y - 85, 0)
    Z[:, 0] = -0.06; dark = np.zeros(X.shape)
    for x, y, r in keep:
        big = 2.6 if r < 0.4 else r * 1.5; dark = np.maximum(dark, 0.55 * np.clip(1.15 - np.hypot(X - x - 0.7, Y - y - 0.5) / big, 0, 1))
    dark = np.maximum(dark, 0.6 * ((np.abs(X) < 8.5) & (Y < 10)))
    n = len(ys); i, j = np.meshgrid(np.arange(len(xs) - 1), np.arange(n - 1), indexing='ij'); a = (i * n + j).ravel(); V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)]); wet = np.clip((-0.25 - V[:, 2]) * 3, 0, 1)[:, None]
    col = (np.array([0.32, 0.42, 0.17]) + np.array([0.12, 0.05, 0.03]) * np.clip((V[:, 2:3] - 1.2) / 4, 0, 1)) * (1 + 0.12 * np.sin(V[:, :1] * 0.45 + V[:, 1:2] * 0.2)) * (1 - wet) + np.array([0.40, 0.35, 0.26]) * wet; col = col * (1 - dark.reshape(-1, 1))
    b1, b2 = (rx(30), 30.0), (rx(62), 62.0); lines = [((0, 9), (1, 21), 0.8), ((1, 21), (b1[0] - 5.5, 30), 0.7), ((b1[0] + 5.5, 30), (28, 30.5), 0.6), ((b1[0] - 6, 30), (-20, 42), 0.6), ((-20, 42), (b2[0] - 5.5, 62), 0.6), ((b2[0] + 5.0, 62), (0.5, 66), 0.6), ((-20, 48), (-29, 60), 0.5)]
    land(h, V, F, col, 'grass', ((0.92, 0.94, 0.80, 0.15), (1.0, 0.92, 0.80, 0.2), (1.05, 1.0, 0.90, 0.35)), lines, 1.0, (0.50, 0.47, 0.42)); R = [(rx(y), y) for y in np.arange(11.5, 87.1, 0.75)]
    Vw = [(x + s * 3.4, y, -0.52) for x, y in R for s in (-1, 1)]; Fw = [t for k in range(len(R) - 1) for t in ((2 * k, 2 * k + 1, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 2))]
    if look.ACTIVE:
        water(h, Vw, Fw, (0.13, 0.27, 0.27)); zf = hv(0, 85)
        rows = [((-3.9 - 0.4 * t, 88.6 - 1.5 * t ** 2.0, zf + 13.9 * (1 - t ** 1.7) - 0.6), (3.9 + 0.4 * t, 88.6 - 1.5 * t ** 2.0, zf + 13.9 * (1 - t ** 1.7) - 0.6)) for t in np.linspace(0, 1, 12)]; look.falling_water(rows).reparentTo(h.node)
    S.put('vale_bridge', rx(30), 30.0); S.put('vale_bridge', rx(62), 62.0)
    # trees, bushes and rocks on the places the game keeps free of feet
    for k, (x, y, r) in enumerate(keep):
        z = hv(x, y)
        if abs(r - 0.35) < 0.01:
            q = (k * 7) % 10
            if q < 6:
                S.put(('hearth_pine', 'hearth_pine_b', 'hearth_pine_c')[k % 3], x, y, z - 0.12, 47 * k, (0.85, 1.1, 1.35)[k % 3] * rng.uniform(0.85, 1.15))
            else:
                S.put(('hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d')[k % 4], x, y, z - 0.12, 31 * k, rng.uniform(0.62, 0.85), tint=((1, 1, 1), (1.15, 0.95, 0.75), (0.95, 1.05, 0.9))[k % 3])
        elif r not in (0.65, 1.3, 2.4) and r < 1.4:
            S.put(('hearth_rock', 'hearth_rock_b', 'hearth_rock_c', 'hearth_rock_d')[k % 4], x, y, z - 0.1, 53 * k, r / 1.05)
    walls = [(s * 47.5, 14 + 11.0 * k, -90 * s) for s in (-1, 1) for k in range(7)] + [(s * (18 + 11.5 * k), 90.5, 0) for s in (-1, 1) for k in range(3)] + [(s * (18.5 + 11.5 * k), 4.0, 180) for s in (-1, 1) for k in range(3)]
    for k, (x, y, d) in enumerate(walls):
        S.put(('vale_cliff_a', 'vale_cliff_b')[(k * 5 // 3) % 2], x, y, hv(max(-42, min(42, x)), min(84, y)) - 1.0, d + rng.uniform(-7, 7), rng.uniform(0.95, 1.25), lv=1 if S.low else 0)
        for q in range(3):
            o = rng.uniform(-5, 5); fx, fy = unit(d); S.put(('hearth_pine_b', 'hearth_rock', 'hearth_bush', 'hearth_pine_c')[(k + q) % 4], x + fx * (1.8 + q) + fy * o, y + fy * (1.8 + q) - fx * o, hv(max(-44, min(44, x + fx * 3)), y) - 0.2, 77 * k + 30 * q, rng.uniform(0.7, 1.3), lv=1)
    for s in (-1, 1):                                              # what grows beside the lodge closes the gap to the cliffs
        S.put('hearth_pine_b', s * 10.0, 6.4, -0.2, 40, 1.15); S.put('hearth_bush', s * 9.0, 8.6, -0.1, 80 * s, 1.1); S.put('hearth_rock', s * 11.2, 8.4, -0.2, 50, 1.2)
    S.put('vale_fall', 0, 87.6, hv(0, 85) - 1.0, 0)
    for k, (x, y, z) in enumerate(((-22, 40, 0.3), (-18, 47, -0.2), (24, 52, 0.6))):
        S.put(('vale_arch', 'vale_arch_b', 'vale_arch')[k], x, y, hv(x, y), math.degrees(z))
        for q, (u, v) in enumerate(((4.6, 1.2), (-4.4, -1.6))):
            S.put(('vale_column', 'vale_column_b')[(k + q) % 2], x + u, y + v, hv(x + u, y + v) - 0.1, 60 * k)
    S.put('ruin_tower', -30.0, 64.0, hv(-30, 64) - 0.4, 200, 0.85); S.put('rock_arch', 32.0, 30.0, hv(32, 30) - 0.3, 0, 0.44)
    for x, y, z in h.mg.spots if hasattr(h.mg, 'spots') else []:
        S.put('vale_plinth', x, y, z)
    for k in range(70):                                            # along the water: reeds, stones, ferns under the trees
        y = rng.uniform(14, 84); s = rng.choice((-1, 1)); o = rng.uniform(2.4, 4.2); x = rx(y) + s * o
        if min(abs(y - 30), abs(y - 62)) > 2.2:
            S.put(('hearth_reeds', 'hearth_rock_d', 'hearth_reeds', 'hearth_pebbles', 'hearth_rock_b')[k % 5], x, y, hv(x, y) - 0.05, 40 * k, rng.uniform(0.35, 0.6) if k % 5 in (1, 4) else rng.uniform(0.8, 1.2), lv=1)
    for k, (x, y, r) in enumerate(keep):
        if abs(r - 0.35) < 0.01 and k % 2:
            S.put(('hearth_fern', 'hearth_bush_b', 'hearth_fern')[k % 3], x + 0.9, y - 0.7, hv(x + 0.9, y - 0.7) - 0.05, 71 * k, 0.8, lv=1)
    G = rng.uniform((-42, 10.2), (42, 85), (9000 if not S.low else 3000, 2)); free = (np.abs(G[:, 0] - 10 * np.sin(0.06 * G[:, 1])) > 3.5) & ~((np.abs(G[:, 0]) < 7.8) & (G[:, 1] < 10.6))
    for p, q, w in lines:
        p, d = np.array(p, float), np.subtract(q, p); t = np.clip((G - p) @ d / (d @ d), 0, 1)[:, None]; free &= np.linalg.norm(G - p - t * d, axis=1) > w + 0.3
    pts = []
    for x, y in G[free]:
        z = hv(x, y); sx, sy = (hv(x + 0.2, y) - z) / 0.2, (hv(x, y + 0.2) - z) / 0.2
        if math.hypot(sx, sy) < 0.7:
            pts.append((x, y, z, sx, sy))
        breathe()
    tufts(h, pts, ((0.28, 0.36, 0.13), (0.37, 0.45, 0.17), (0.48, 0.54, 0.23), (0.62, 0.60, 0.32)), flowers=0.07, tall=1.15, cell=21.0)
