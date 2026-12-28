"""The sounds of Kettleton's districts and places (stage C2), all made here from sine waves and noise, nothing recorded or downloaded.

    py -3.13 tools/make_town_sfx.py          writes assets/sfx/loc_*.ogg (loops) and a few short sounds; Blender packs them small"""
import math
import os
import pathlib
import subprocess
import sys
import tempfile
import wave

import numpy as np

SR = 22050; OUT = pathlib.Path(__file__).resolve().parent.parent / 'assets' / 'sfx'; BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
PACK = """import aud, sys, os, glob
a, b = sys.argv[-2:]
for f in glob.glob(os.path.join(a, '*.wav')):
    aud.Sound.file(f).write(os.path.join(b, os.path.basename(f)[:-4] + '.ogg'), 22050, aud.CHANNELS_MONO, aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_VORBIS, 56000)
"""
L = 9.0; T = np.arange(int(SR * L)) / SR; made = {}


def noise(lo, hi, seed, sec=L):
    """noise between two pitches that joins up with its own beginning"""
    r = np.random.default_rng(seed); n = int(SR * sec); fr = np.arange(n // 2 + 1) / sec; s = np.zeros(len(fr), complex); band = np.exp(-(np.log(np.maximum(fr, 1) / math.sqrt(lo * hi)) / math.log(hi / lo) * 2.2) ** 2); s[1:] = np.exp(1j * r.uniform(0, math.tau, len(fr) - 1)) * band[1:]; x = np.fft.irfft(s, n); return x / np.abs(x).max()


def swell(k, seed, low=.4):
    """a slow rise and fall that repeats with the loop"""
    r = np.random.default_rng(seed); q = sum(np.sin(math.tau * (i + 1) * T / L + r.uniform(0, 6)) / (i + 1) for i in range(k)); q = (q - q.min()) / np.ptp(q); return low + (1 - low) * q


def put(x, at, s, vol=1.0):
    """add a sound at a time; what hangs over the end comes in at the beginning"""
    i = (int(at * SR) + np.arange(len(s))) % len(x); np.add.at(x, i, s * vol)


t = lambda sec: np.arange(int(SR * sec)) / SR


def bell(f, sec=1.4, soft=4.0):
    q = t(sec); return np.exp(-q * soft) * np.minimum(1, q * 300) * (np.sin(math.tau * f * q) + .4 * np.sin(math.tau * f * 2.01 * q) * np.exp(-q * 3) + .2 * np.sin(math.tau * f * 2.98 * q) * np.exp(-q * 5) + .1 * np.sin(math.tau * f * 4.2 * q) * np.exp(-q * 8))


def knock(f, k=40, n=.3, seed=0):
    q = t(.22); r = np.random.default_rng(seed); return np.sin(math.tau * f * q) * np.exp(-q * k) + n * r.uniform(-1, 1, len(q)) * np.exp(-q * k * 2.4)


def bird(seed):
    r = np.random.default_rng(seed); out = np.zeros(int(SR * .9)); p = 0.0
    for _ in range(int(r.integers(2, 5))):
        d = r.uniform(.05, .13); q = t(d); f = r.uniform(2300, 3900); s = np.sin(math.tau * (f * q + r.uniform(-3500, 3500) * q * q)) * np.sin(math.pi * q / d) ** 2; i = int(p * SR); out[i:i + len(s)] += s[:len(out) - i]; p += d + r.uniform(.03, .1)
    return out


R = np.random.default_rng(12)
# ------------------------------------------------ out of doors
x = noise(250, 1300, 1) * swell(4, 2) * .5 + noise(1200, 4200, 3) * swell(7, 4, .1) * .18
for _ in range(46):
    q = t(.09); f = R.uniform(380, 900); put(x, R.uniform(0, L), np.sin(math.tau * (f * q + 1900 * q * q)) * np.sin(math.pi * q / .09) ** 2, R.uniform(.03, .11))
made['loc_river'] = x
x = noise(140, 700, 5) * .2 + sum(np.sin(math.tau * f * T) * a for f, a in ((187 + 0 / L, .05), (374, .03))) * swell(5, 6, 0)         # bees and birds
for i in range(9): put(x, i * L / 9 + R.uniform(0, .6), bird(i), R.uniform(.05, .16))
made['loc_garden'] = x
x = noise(150, 800, 7) * .2
for a, f in ((.4, 690), (.95, 690), (1.5, 700), (3.6, 820), (3.95, 820), (4.3, 815), (4.65, 822), (6.7, 560), (7.3, 560)): put(x, a, knock(f, 26, .5, int(a * 10)), .16); put(x, a + .16, knock(f, 30, .3, 3), .04)
for a in (2.2, 2.75, 5.6, 6.1): q = t(.42); put(x, a, noise(900, 3000, int(a * 9), .42) * np.sin(math.pi * q / .42) ** 2, .12)          # a plane over a plank
made['loc_craft'] = x
x = noise(180, 1500, 8) * swell(3, 9, .5) * .2 + noise(2500, 7000, 10) * swell(6, 11, 0) ** 3 * .22                                 # steam that comes and goes
for i in range(18): put(x, i * .5, knock(1900 if i % 2 else 1650, 110, .2, i), .05)
made['loc_halt'] = x
x = noise(160, 700, 13) * .22
for i in range(11):                                                                                                      # voices far off, no words
    d = R.uniform(.4, .9); q = t(d); f = R.uniform(150, 260); s = sum(np.sin(math.tau * f * k * q + 2 * np.sin(math.tau * 4 * q)) / k for k in (1, 2, 3, 4)) * np.sin(math.pi * q / d) ** 2 * (.6 + .4 * np.sin(math.tau * 5.2 * q)); put(x, R.uniform(0, L), s, .035)
for a in (1.4, 5.2): put(x, a, bell(1480, .8, 6), .05)
made['loc_bakers'] = x
x = noise(110, 520, 14) * swell(3, 15) * .42 + noise(700, 2200, 16) * swell(5, 17, .1) * .08
for i in range(4): put(x, 1 + i * 2.2, bird(40 + i), .05)
made['loc_steps'] = x
# ------------------------------------------------ inside
x = noise(60, 300, 20) * swell(6, 21, .6) * .4
for _ in range(90): put(x, R.uniform(0, L), knock(R.uniform(900, 2600), 160, 1.0, int(R.integers(9e6))), R.uniform(.02, .16) ** 1.2)
made['loc_fire'] = x
x = noise(70, 260, 22) * .1
for i in range(9): put(x, i * 1.0, knock(1250, 90, .4, 1), .13); put(x, i * 1.0 + .5, knock(980, 90, .4, 2), .10)
for a in (2.3, 6.6): q = t(.5); put(x, a, noise(1500, 6000, int(a * 7), .5) * np.sin(math.pi * q / .5) ** 3, .07)          # a page turns
made['loc_clock'] = x
x = noise(80, 260, 23) * .15
for i in range(int(L * 12)): put(x, i / 12, knock(420, 130, .8, i % 5), .07)                                           # a film runs through its gate
made['loc_film'] = x
x = noise(90, 400, 24) * .1 + np.sin(math.tau * 98 * T) * .03
for i, f in enumerate((523, 659, 784, 587, 880, 659, 523)): put(x, .4 + i * 1.23, bell(f, 1.2, 3), .035)
made['loc_strings'] = x
x = noise(300, 1000, 25) * .06
for i in range(9): q = t(.75); put(x, i * 1.0, noise(700, 2600, 30 + i % 3, .75) * np.sin(math.pi * q / .75) ** 2, .06)
for i in range(18): put(x, i * .5 + .2, knock(320, 60, .4, i % 3), .05)
made['loc_wheel'] = x
# ------------------------------------------------ short ones
q = t(.9); made['splash'] = noise(500, 4200, 50, .9) * np.exp(-q * 5) * np.minimum(1, q * 90) * .8 + np.sin(math.tau * (190 * q - 60 * q * q)) * np.exp(-q * 9) * .4
made['trambell'] = np.concatenate([bell(1760, .22, 7), bell(1760, 1.0, 5)]) * .5; made['clockbell'] = bell(262, 3.0, 1.5) * .6 + bell(524, 3.0, 2) * .15; made['shopbell'] = np.concatenate([bell(2093, .12, 9), bell(2637, .9, 6)]) * .3
q = t(1.3); e = np.minimum(1, q * 14) * np.minimum(1, (1.3 - q) * 5); made['tramwhistle'] = (np.sin(math.tau * 784 * q + 3 * np.sin(math.tau * 5 * q) * .3) + .8 * np.sin(math.tau * 988 * q) + .5 * np.sin(math.tau * 1175 * q)) * e * .2 + noise(1500, 5000, 51, 1.3) * e * .1
q = t(2.6); made['purr'] = noise(70, 320, 52, 2.6) * (.5 + .5 * np.sin(math.tau * 24 * q)) * np.sin(math.pi * q / 2.6) ** .6 * (.75 + .25 * np.sin(math.tau * .9 * q)) * .9
x = np.zeros(int(SR * 6.6))
for i, (f, d) in enumerate(((523, 1), (659, 1), (784, 1), (659, 1), (880, 1), (784, 2), (587, 1), (698, 1), (880, 1), (784, 1), (659, 1), (523, 2))):          # a small march for the parade
    a = .4 * sum(z for _, z in ((523, 1), (659, 1), (784, 1), (659, 1), (880, 1), (784, 2), (587, 1), (698, 1), (880, 1), (784, 1), (659, 1), (523, 2))[:i]); u = t(.4 * d); s = sum(np.sin(math.tau * f * k * u) / k ** 1.5 for k in (1, 2, 3, 5)) * np.minimum(1, u * 40) * np.minimum(1, (.4 * d - u) * 12); put(x, a, s, .16)
for i in range(14): put(x, i * .4, knock(95 if i % 2 == 0 else 240, 22, .5, i), .3 if i % 2 == 0 else .14)
made['tune'] = x

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        for n, x in made.items():
            k = max(1.0, np.abs(x).max() / .95)
            with wave.open(os.path.join(tmp, n + '.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x / k * 32000).astype('<i2').tobytes())
        py = os.path.join(tmp, 'pack.py'); open(py, 'w').write(PACK); r = subprocess.run([BLENDER, '-b', '--python', py, '--', tmp, str(OUT)], capture_output=True, text=True); print(r.stderr[-400:])
    print(sum((OUT / (n + '.ogg')).stat().st_size for n in made) // 1024, 'KB in', len(made), 'files')
