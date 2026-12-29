"""Synthesise the small sound effects (all original, made from sine waves and noise)."""
import wave, math, pathlib
import numpy as np

SR = 22050
OUT = pathlib.Path(__file__).resolve().parent.parent / 'assets' / 'sfx'


def save(name, x):
    x = np.clip(x, -1, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / f'{name}.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32000).astype('<i2').tobytes())


def t(sec):
    return np.arange(int(SR * sec)) / SR


def bell(f, sec=1.2, amp=0.5):
    tt = t(sec)
    env = np.exp(-tt * 4.0) * np.minimum(1, tt * 300)
    return amp * env * (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.01 * tt) * np.exp(-tt * 3) + 0.15 * np.sin(2 * np.pi * f * 3.98 * tt) * np.exp(-tt * 6))


def seq(notes, gap, sec=0.9, amp=0.4):
    out = np.zeros(int(SR * (gap * len(notes) + sec)))
    for i, f in enumerate(notes):
        s = bell(f, sec, amp); a = int(i * gap * SR)
        out[a:a + len(s)] += s
    return out


rng = np.random.default_rng(3)
# six chime pads (a pentatonic scale) for Memory Chimes
for i, f in enumerate([523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]):
    save(f'chime{i}', bell(f, 1.1, 0.45))
save('pickup', seq([1046.5, 1318.5], 0.07, 0.5, 0.3))
save('win', seq([523.25, 659.25, 783.99, 1046.5, 1318.5], 0.09, 1.0, 0.33))
save('fail', seq([392.0, 311.1], 0.18, 0.8, 0.35))
tt = t(0.25)
save('pop', (rng.uniform(-1, 1, len(tt)) * np.exp(-tt * 40) * 0.5 + np.sin(2 * np.pi * 900 * tt * (1 - tt)) * np.exp(-tt * 25) * 0.4))
tt = t(0.18)
save('thunk', np.sin(2 * np.pi * 140 * tt) * np.exp(-tt * 30) * 0.8 + rng.uniform(-1, 1, len(tt)) * np.exp(-tt * 60) * 0.3)
tt = t(0.35)
save('whoosh', rng.uniform(-1, 1, len(tt)) * np.sin(np.pi * tt / 0.35) ** 2 * 0.25)
tt = t(0.22)
click = np.zeros(len(tt)); click[:300] = rng.uniform(-1, 1, 300) * np.linspace(1, 0, 300) * 0.7
click[2200:2600] += rng.uniform(-1, 1, 400) * np.linspace(1, 0, 400) * 0.5
save('shutter', click)
save('tag', seq([659.25, 987.77], 0.05, 0.4, 0.35))
tt = t(0.5)
save('ghost', np.sin(2 * np.pi * (300 + 120 * np.sin(tt * 18)) * tt) * np.sin(np.pi * tt / 0.5) * 0.25)
# a seamless engine hum (every part repeats a whole number of times in 2 s, so the loop has no click)
tt = t(2.0)
hum = (0.5 * np.sin(2 * np.pi * 55 * tt) + 0.3 * np.sin(2 * np.pi * 110 * tt + 0.5) + 0.15 * np.sin(2 * np.pi * 165.5 * tt)
       + 0.12 * np.sin(2 * np.pi * 220 * tt + 1.0)) * (0.8 + 0.2 * np.sin(2 * np.pi * 3 * tt))
spec = np.zeros(len(tt) // 2 + 1, complex)
fr = np.arange(len(spec)) / 2.0
spec[1:] = np.exp(1j * rng.uniform(0, 2 * np.pi, len(spec) - 1)) / (1 + (fr[1:] / 180.0) ** 2)
noise = np.fft.irfft(spec, len(tt)); noise /= np.abs(noise).max()       # periodic, so it loops cleanly
save('engine', (hum * 0.5 + noise * 0.6) * 0.8)


def periodic_noise(sec, f_lo, f_hi, seed):
    """band-limited noise that repeats exactly every `sec` seconds (so a loop has no seam)"""
    r = np.random.default_rng(seed)
    n = int(SR * sec)
    spec = np.zeros(n // 2 + 1, complex)
    fr = np.arange(len(spec)) / sec
    band = np.exp(-((np.log(np.maximum(fr, 1) / math.sqrt(f_lo * f_hi))) / math.log(f_hi / f_lo) * 2.2) ** 2)
    spec[1:] = np.exp(1j * r.uniform(0, 2 * np.pi, len(spec) - 1)) * band[1:]
    x = np.fft.irfft(spec, n)
    return x / (np.abs(x).max() + 1e-9)


# footsteps: soft grass/earth and a harder stone tap, three of each so walking never sounds like a machine
for k in range(3):
    tt = t(0.16)
    r = np.random.default_rng(20 + k)
    hiss = r.uniform(-1, 1, len(tt))
    soft = np.convolve(hiss, np.ones(18) / 18, mode='same') * np.exp(-tt * (28 + k * 4)) * 0.8
    soft += np.sin(2 * np.pi * (85 + k * 9) * tt) * np.exp(-tt * 45) * 0.35
    save(f'step_soft{k}', soft * 0.9)
    tap = np.convolve(hiss, np.ones(4) / 4, mode='same') * np.exp(-tt * (55 + k * 6)) * 0.6
    tap += np.sin(2 * np.pi * (190 + k * 20) * tt) * np.exp(-tt * 70) * 0.35
    save(f'step_hard{k}', tap * 0.9)
# landing from a jump: a soft double thud
tt = t(0.3)
land = np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 22) * 0.6 + np.convolve(rng.uniform(-1, 1, len(tt)), np.ones(12) / 12, 'same') * np.exp(-tt * 18) * 0.5
save('land', land)
# ambience loops (8 s, seamless), played very quietly under the music
L = 8.0
tt = t(L)
wind = periodic_noise(L, 120, 900, 31) * (0.55 + 0.45 * np.sin(2 * np.pi * tt / L) ** 2) * 0.5
save('amb_wind', wind)
# night: wind plus crickets (chirps whose timing repeats inside the loop)
cr = np.zeros(len(tt))
r = np.random.default_rng(32)
for start in np.sort(r.uniform(0, L - 0.4, 34)):
    a = int(start * SR); n = int(0.06 * SR)
    seg = np.sin(2 * np.pi * r.uniform(3800, 4600) * np.arange(n) / SR) * np.sin(np.pi * np.arange(n) / n) ** 2
    for rep in range(3):
        b = a + rep * int(0.085 * SR)
        if b + n < len(cr):
            cr[b:b + n] += seg * 0.18
save('amb_night', periodic_noise(L, 100, 600, 33) * 0.3 + cr)
# space: a deep calm hum with a slow shimmer
hum = (np.sin(2 * np.pi * 41.0 * tt) * 0.35 + np.sin(2 * np.pi * 61.5 * tt + 1) * 0.2) * (0.7 + 0.3 * np.sin(2 * np.pi * tt / L))
shim = periodic_noise(L, 1500, 5000, 34) * (0.5 + 0.5 * np.sin(2 * np.pi * 2 * tt / L)) * 0.08
save('amb_space', hum * 0.6 + shim)
# town: soft wind and far-away wind chimes
town = periodic_noise(L, 150, 800, 35) * 0.25
for start, f in ((0.7, 1318.5), (2.9, 1567.98), (4.4, 1174.66), (6.3, 1760.0)):
    s_ = bell(f, 1.4, 0.08); a = int(start * SR)
    m = min(len(s_), len(town) - a); town[a:a + m] += s_[:m]
save('amb_town', town)
print('ok', sorted(p.name for p in OUT.iterdir()))
# the long ones ship as .ogg, a tenth of the size (game.py takes either)
import subprocess
for n in ('amb_wind', 'amb_night', 'amb_space', 'amb_town'):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(OUT / f'{n}.wav'), '-c:a', 'libvorbis', '-q:a', '5', str(OUT / f'{n}.ogg')], check=True); (OUT / f'{n}.wav').unlink()
