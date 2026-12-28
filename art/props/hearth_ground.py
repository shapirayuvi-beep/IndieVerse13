"""Three ground images that repeat without a seam: meadow grass seen from above, trodden earth with pebbles, cracked rock. Alpha holds the height."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); N = 1024; g = np.random.default_rng(2); yy, xx = np.mgrid[0:N, 0:N]; OUT = os.path.join(ROOT, 'art', 'textures', 'hearth_ground'); os.makedirs(OUT, exist_ok=True)
fx = np.fft.fftfreq(N) * N; ff = np.sqrt(fx[:, None] ** 2 + fx[None, :] ** 2); ff[0, 0] = 1
def cloud(beta, lo=1, hi=512):                                   # noise made from whole waves repeats by itself
    s = np.fft.fft2(g.normal(size=(N, N))) / ff ** beta * (ff >= lo) * (ff <= hi); v = np.fft.ifft2(s).real; r = np.argsort(np.argsort(v.ravel())); return (r / r.size).reshape(N, N)
hexs = lambda *c: np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in c])
def ramp(v, cols): t = np.linspace(0, 1, len(cols)); return np.stack([np.interp(v, t, cols[:, i]) for i in range(3)], -1)
def save(name, rgb, h):
    im = bpy.data.images.new(name, N, N, alpha=True); im.pixels = np.dstack([np.clip(rgb, 0, 1), np.clip(h, .01, 1)]).astype('f').ravel(); im.filepath_raw = os.path.join(OUT, 'hearth_ground_%s.png' % name); im.file_format = 'PNG'; im.alpha_mode = 'CHANNEL_PACKED'; im.save()
def shade(h, k): gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); return 1 + np.clip((gx + gy) * k, -.35, .35)
base = cloud(1.4); big = cloud(1.8, 1, 8)
# grass: 26,000 blades, the low ones first, dark at the foot
col = ramp(base, hexs('#323b1c', '#3f4a22', '#4d582b')); hgt = .05 + .1 * base; B = 26000; order = np.sort(g.random(B)); cx, cy = g.random(B) * N, g.random(B) * N; ang = g.random(B) * math.tau; L = g.uniform(26, 62, B) * (.7 + .5 * order); cur = g.normal(0, .55, B)
pal = hexs('#43531f', '#566a29', '#6b8034', '#83954a', '#a3a45c'); pick = np.clip(order * .45 + g.random(B) * .4 + .25 * big[cy.astype(int), cx.astype(int)] - .06, 0, 1); bc = ramp(pick, pal); bc[g.random(B) < .05] = hexs('#b49f62')[0]
for lo in range(0, B, 1000):
    s = slice(lo, lo + 1000)
    for t in np.linspace(0, 1, 60):
        a = ang[s] + cur[s] * t; x = cx[s] + np.cos(a) * L[s] * t; y = cy[s] + np.sin(a) * L[s] * t; w = 2.3 * (1 - t) ** .6
        for o in (-1, -.5, 0, .5, 1):
            ix = (x - np.sin(a) * o * w).astype(int) % N; iy = (y + np.cos(a) * o * w).astype(int) % N; col[iy, ix] = bc[s] * ((.72 + .34 * t) * (1 + .10 * o))[..., None]; hgt[iy, ix] = .15 + .75 * order[s] * (.4 + .6 * t)
save('grass', col, hgt)
# earth: packed soil, pebbles, a few dead blades
h = .35 * cloud(1.5) + .25 * cloud(.9, 8); col = ramp(cloud(1.3), hexs('#4d3b2a', '#654f39', '#7d654a', '#927a5a')) * (.85 + .3 * cloud(.5, 30))[..., None]; st = hexs('#7c7a78', '#96918a', '#6a6460', '#a59a88')
for i in range(620):
    r = 3 + 17 * g.random() ** 4; x, y = g.random(2) * N; q = int(r * 1.6 + 2); ix, iy = np.meshgrid(np.arange(int(x) - q, int(x) + q), np.arange(int(y) - q, int(y) + q)); a = g.random() * 3; dx, dy = ix - x, iy - y; u, v = (dx * math.cos(a) + dy * math.sin(a)) / r, (dy * math.cos(a) - dx * math.sin(a)) / r / .72; th = np.arctan2(v, u); d = np.sqrt(u * u + v * v) * (1 + .1 * np.sin(th * 3 + i) + .06 * np.sin(th * 5 + i)); X, Y = ix % N, iy % N
    sh = np.clip(1.35 - np.sqrt((u - .25) ** 2 + (v - .25) ** 2), 0, .35); col[Y, X] *= (1 - sh * (d >= 1) * 1.1)[..., None]; k = d < 1; dome = np.sqrt(np.clip(1 - d * d, 0, 1)); col[Y[k], X[k]] = (st[i % 4] * (.62 + .4 * dome[k] - .12 * (u + v)[k])[:, None]) * (.9 + .2 * base[Y[k], X[k]])[:, None]; h[Y[k], X[k]] = .5 + .02 * r * dome[k]
save('soil', col * shade(h, 3.2)[..., None], h)
# rock: plates with cracks between them, lichen
P = g.random((70, 2)) * N; d1 = np.full((N, N), 1e9); d2 = d1.copy(); idn = np.zeros((N, N), int); wx, wy = xx + 60 * (cloud(1.8, 1, 60) - .5), yy + 60 * (cloud(1.8, 1, 60) - .5)
for i, (px, py) in enumerate(P):
    dx = np.abs(wx - px) % N; dx = np.minimum(dx, N - dx); dy = np.abs(wy - py) % N; dy = np.minimum(dy, N - dy); d = np.hypot(dx, dy * 1.6); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1); idn = np.where(m, i, idn)
crack = np.clip((d2 - d1) / 14, 0, 1); lev = g.random(70)[idn]; h = .3 * lev + .2 * crack + .45 * cloud(1.3); col = ramp(np.clip(.3 * lev + .7 * cloud(1.1), 0, 1), hexs('#55555c', '#6d6c70', '#85827f', '#9d978d')) * (.72 + .28 * crack)[..., None]
lic = np.clip((cloud(1.5, 2) - .8) * 9, 0, 1) * crack; col = col * (1 - .6 * lic[..., None]) + hexs('#9a9a5c')[0] * .6 * lic[..., None]; save('rock', col * shade(h, 4)[..., None], h)
export('hearth_ground', {'lod0': leafcards([((0, 0, 0), (0, -1, 0), (0, 0, 1), 1, 0, (0, -1, 0), (1, 1, 1))])}, 'hearth_ground')
