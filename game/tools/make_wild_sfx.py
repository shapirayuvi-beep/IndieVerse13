"""The sounds of the Wildlands, of Ironhold's sports and of Bounce Town's fair, made from sines and noise like those of make_sfx.py: hoofs, a whinny, a howl, a growl, a bow, a whistle."""
import pathlib
import wave

import numpy as np

SR = 22050; OUT = pathlib.Path(__file__).resolve().parent.parent / 'assets' / 'sfx'


def t(sec): return np.arange(int(SR * sec)) / SR


def save(name, x):
    with wave.open(str(OUT / f'{name}.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32000).astype('<i2').tobytes())


rng = np.random.default_rng(11)


def low(x, hz):
    """a soft low-pass"""
    k = 1 - np.exp(-2 * np.pi * hz / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x):
        s += k * (v - s); y[i] = s
    return y


def gliss(f, n=1.0):
    return np.sin(2 * np.pi * np.cumsum(f) / SR * n)


for i, f in enumerate((74, 82, 68)):                                    # a hoof on turf: a dull knock and a little earth
    tt = t(0.16); save(f'hoof{i}', np.sin(2 * np.pi * f * tt * (1 - 0.8 * tt)) * np.exp(-tt * 30) * 0.8 + low(rng.uniform(-1, 1, len(tt)), 900) * np.exp(-tt * 45) * 0.9)
tt = t(1.15); u = tt / 1.15; f = 620 + 420 * np.sin(np.pi * np.minimum(1, u * 1.7)) - 330 * u + 46 * np.sin(2 * np.pi * 13 * tt) * (0.3 + u)
env = np.minimum(1, tt * 25) * (1 - u) ** 0.8 * (0.72 + 0.28 * np.sin(2 * np.pi * 13 * tt)); save('whinny', low((gliss(f) + 0.5 * gliss(f, 2) + 0.3 * gliss(f, 3) + 0.25 * rng.uniform(-1, 1, len(tt))) * env * 0.30, 2600))
tt = t(2.6); u = tt / 2.6; f = 265 + 190 * np.clip(u * 5, 0, 1) ** 1.5 - 60 * np.clip((u - 0.7) / 0.3, 0, 1) + 5 * np.sin(2 * np.pi * 5 * tt); env = np.minimum(1, tt * 5) * np.clip((1 - u) * 3, 0, 1)
x = (gliss(f) + 0.35 * gliss(f, 2) + 0.1 * gliss(f, 3)) * env * 0.33; y = x.copy()
for d, k in ((0.21, .35), (0.43, .2), (0.71, .11)):                     # it comes back from the mountains
    n = int(d * SR); y[n:] += x[:-n] * k
save('howl', low(y, 1500))
tt = t(0.9); env = np.minimum(1, tt * 14) * np.clip((0.9 - tt) * 3, 0, 1); f = 78 + 10 * np.sin(2 * np.pi * 3 * tt); saw = sum(gliss(f, k) / k for k in range(1, 9)); save('growl', low((saw * 0.5 + rng.uniform(-1, 1, len(tt)) * 0.5) * (0.6 + 0.4 * np.sin(2 * np.pi * 27 * tt)) * env * 0.8, 700))
tt = t(0.35); save('twang', (np.sin(2 * np.pi * 176 * tt * (1 - 0.25 * tt)) + 0.5 * np.sin(2 * np.pi * 353 * tt)) * np.exp(-tt * 17) * 0.45 + rng.uniform(-1, 1, len(tt)) * np.exp(-tt * 38) * 0.28)
tt = t(0.5); c = np.zeros(len(tt))
for k in range(9):
    a = int((0.03 + 0.045 * k + 0.012 * rng.random()) * SR); w = np.arange(220); c[a:a + 220] += np.sin(2 * np.pi * (300 + 25 * k) * w / SR) * np.exp(-w / 45) * (0.25 + 0.03 * k)
save('creak', low(c, 1800))
tt = t(0.75); f = np.where(tt < 0.3, 1500 + 900 * (tt / 0.3) ** 2, np.where(tt < 0.42, 1900, 2350 - 900 * np.clip((tt - 0.42) / 0.33, 0, 1))); env = np.where((tt > 0.31) & (tt < 0.40), 0.0, 1.0) * np.minimum(1, tt * 30) * np.clip((0.75 - tt) * 9, 0, 1); save('whistle', low(gliss(f) * env * 0.35, 3500))
tt = t(0.8); x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, a, d in ((743, .5, 9), (1187, .45, 11), (1960, .4, 13), (2911, .3, 17), (4130, .2, 24))); save('clang', (x + rng.uniform(-1, 1, len(tt)) * np.exp(-tt * 90) * 0.6) * 0.42)
tt = t(0.45); x = np.zeros(len(tt))                                      # wood that splinters
for k in range(14):
    a = int(rng.uniform(0, 0.16) * SR); w = np.arange(900); x[a:a + 900] += np.sin(2 * np.pi * rng.uniform(380, 1500) * w / SR) * np.exp(-w / rng.uniform(40, 150)) * rng.uniform(0.2, 0.55)
save('crack', x * 0.6 + rng.uniform(-1, 1, len(tt)) * np.exp(-tt * 26) * 0.4)
tt = t(1.0); save('boom', np.sin(2 * np.pi * np.cumsum(95 * np.exp(-tt * 5) + 34) / SR) * np.exp(-tt * 4.5) * 0.85 + low(rng.uniform(-1, 1, len(tt)), 700) * np.exp(-tt * 9) * 0.9)
tt = t(0.55); save('boing', gliss(150 + 230 * (1 - np.exp(-tt * 7)) + 26 * np.sin(2 * np.pi * 15 * tt) * np.exp(-tt * 3)) * np.exp(-tt * 5.5) * 0.6)
tt = t(2.0); x = np.zeros(len(tt))                                       # a small crowd: many voices that go up together
for k in range(26):
    f0 = rng.uniform(170, 420); a = rng.uniform(0, 0.25); e = np.clip((tt - a) * 6, 0, 1) * np.clip((rng.uniform(1.2, 1.9) - tt) * 2.2, 0, 1); f = f0 * (1 + 0.22 * np.clip(tt - a, 0, 0.5) + 0.012 * np.sin(2 * np.pi * rng.uniform(4, 7) * tt + k)); x += (gliss(f) + 0.6 * gliss(f, 2) + 0.4 * gliss(f, 3)) * e
save('cheer', low(x * 0.035 + rng.uniform(-1, 1, len(tt)) * 0.10 * np.clip(tt * 6, 0, 1) * np.clip((1.9 - tt) * 1.5, 0, 1), 2200))
# the long ones ship as .ogg, a tenth of the size (game.py takes either)
import subprocess
for n in ('howl', 'cheer'):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(OUT / f'{n}.wav'), '-c:a', 'libvorbis', '-q:a', '5', str(OUT / f'{n}.ogg')], check=True); (OUT / f'{n}.wav').unlink()
