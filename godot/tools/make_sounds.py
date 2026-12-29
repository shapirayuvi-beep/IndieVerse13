"""Makes the new sounds and the quiet music out of plain numbers:  py -3.13 godot/tools/make_sounds.py     writes godot/audio/*.wav

Nothing is recorded or borrowed: strings, reeds, glass, rain and tunes are all worked out here.
"""
import math
import sys
import wave
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / 'audio'; R = 44100; TAU = math.tau; rng = np.random.default_rng(5)
T = lambda s: np.arange(int(s * R)) / R
hz = lambda n: 440 * 2 ** ((n - 69) / 12)


def save(name, a, peak=.8, rate=R, fade=.004):
    a = np.asarray(a, float); a = a - a.mean(0); a = a / max(1e-9, np.abs(a).max()) * peak
    if fade: k = int(fade * R); w = np.linspace(0, 1, k); w = w if a.ndim == 1 else w[:, None]; a[-k:] *= w[::-1]
    if rate != R: a = soft(a, rate * .42)[::R // rate]
    with wave.open(str(OUT / (name + '.wav')), 'wb') as f: f.setnchannels(1 if a.ndim == 1 else a.shape[1]); f.setsampwidth(2); f.setframerate(rate); f.writeframes((a * 32767).astype('<i2').tobytes())
    print(f'{name:16}{len(a) / rate:6.1f} s')


def band(a, lo, hi, edge=.35):
    """keeps what lies between two pitches, with soft edges; the end runs into the beginning, so loops have no seam"""
    F = np.fft.rfft(a, axis=0); f = np.fft.rfftfreq(len(a), 1 / R) + 1e-9; g = 1 / (1 + (lo / f) ** (2 / edge)) / (1 + (f / hi) ** (2 / edge)); return np.fft.irfft(F * (g if a.ndim == 1 else g[:, None]), len(a), axis=0)
soft = lambda a, hi: band(a, 1., hi, .25)


def kalimba(n, s=1.6, v=1.0):
    t = T(s); f = hz(n); return v * (np.sin(TAU * f * t) * np.exp(-t * 3.4) + .22 * np.sin(TAU * f * 2.0 * t) * np.exp(-t * 6) + .10 * np.sin(TAU * f * 5.4 * t) * np.exp(-t * 26) + .05 * rng.normal(size=len(t)) * np.exp(-t * 160)) * np.minimum(1, t / .003)
def reed(n, s=.5, v=1.0):
    t = T(s); f = hz(n); vib = .004 * np.sin(TAU * 5.2 * t) * np.minimum(1, t / .25); ph = TAU * f * (t + np.cumsum(vib) / R); w = sum(np.sin(ph * k) * a for k, a in ((1, 1), (2, .06), (3, .42), (4, .05), (5, .16), (7, .05))); return v * w * np.minimum(1, t / .035) * np.minimum(1, (s - t) / .09)
def glass(n, s=1.4, v=1.0):
    t = T(s); f = hz(n); return v * (np.sin(TAU * f * t + .5 * np.sin(TAU * 4 * t)) + .28 * np.sin(TAU * f * 2.756 * t) * np.exp(-t * 5)) * np.minimum(1, t / .05) * np.exp(-t * 2.1)
def felt(n, s=3.2, v=1.0):
    """a piano with a cloth between hammer and string"""
    t = T(s); f = hz(n); w = sum(np.sin(TAU * f * k * math.sqrt(1 + .0004 * k * k) * t + k) * a * np.exp(-t * (1.1 + .55 * k) * (f / 260) ** .35) for k, a in ((1, 1), (2, .38), (3, .16), (4, .07), (5, .03))); return v * (w + .02 * band(rng.normal(size=len(t)), 90, 500) * np.exp(-t * 40)) * np.minimum(1, t / .009)
def pad(n, s, v=1.0):
    t = T(s); f = hz(n); w = sum(np.sin(TAU * f * d * t + q) for d, q in ((1, 0), (1.003, 1.1), (.997, 2.3))) + .25 * np.sin(TAU * f * 2 * t); return v * w * np.clip(t / (s * .35), 0, 1) * np.clip((s - t) / (s * .4), 0, 1)


def put(a, at, b, pan=.5):
    i = int(at * R); idx = (np.arange(len(b)) + i) % len(a); np.add.at(a[:, 0], idx, b * math.cos(pan * math.pi / 2)); np.add.at(a[:, 1], idx, b * math.sin(pan * math.pi / 2))
def room(a, wet=.28):
    """a small wooden room: a tail of soft noise folded over the music, round the seam as well"""
    n = len(a); t = np.arange(n) / R; tail = np.stack([band(np.random.default_rng(q).normal(size=n), 180, 2600) * np.exp(-t * 3.1) for q in (1, 2)], 1); tail /= np.sqrt((tail ** 2).sum(0)); w = np.fft.irfft(np.fft.rfft(a, axis=0) * np.fft.rfft(tail, axis=0), n, axis=0); return a + w * wet * np.abs(a).max() / max(1e-9, np.abs(w).max()) * 1.6


def tune(name, beat, bars, chords, melody, lead, low=.5, pads=.10, seed=1):
    """a slow piece that ends where it began. chords: lists of notes for each bar of four; melody: (bar, beat, note)"""
    r = np.random.default_rng(seed); L = bars * 4 * beat; a = np.zeros((int(L * R), 2))
    for b in range(bars):
        ch = chords[b % len(chords)]; at = b * 4 * beat
        for n in ch[1:]: put(a, at, pad(n, 4.6 * beat, pads / 3), r.uniform(.3, .7))
        put(a, at + r.uniform(0, .02), felt(ch[0], 3.6, low), .42)
        for i, k in enumerate((1, 2, 3) if b % 2 else (1, 2.5)): put(a, at + k * beat + r.uniform(-.015, .025), felt(ch[1 + (i + b) % (len(ch) - 1)], 2.6, low * r.uniform(.42, .6)), .55)
    for b, k, n in melody: put(a, (b * 4 + k) * beat + r.uniform(-.012, .028), lead(n, v=r.uniform(.5, .72)), .5 + .12 * math.sin(b))
    save(name, room(a), .62, 22050, 0)


def main():
    save('hum_kalimba', kalimba(72, .8), .6); save('hum_reed', reed(57, .34), .5); save('hum_glass', glass(79, .7), .5)
    t = T(8.0); drops = np.zeros(len(t))
    for i in range(900): k = int(rng.uniform(0, len(t))); q = T(rng.uniform(.004, .02)); b = np.sin(TAU * rng.uniform(900, 4200) * q * (1 + q * 14)) * np.exp(-q * 330) * rng.uniform(.1, 1) ** 2; idx = (k + np.arange(len(b))) % len(drops); drops[idx] += b
    save('rain', band(rng.normal(size=len(t)), 500, 6000) * .33 + band(rng.normal(size=len(t)), 120, 500) * .5 + drops * .7, .7, 22050, 0)
    t = T(4.5); save('thunder_far', band(rng.normal(size=len(t)), 28, 110) * np.minimum(1, t / .5) * np.exp(-t * .9) * (1 + .5 * np.sin(TAU * 1.7 * t + 1)), .55, 22050, .3)
    t = T(.55); save('splash', band(rng.normal(size=len(t)), 500, 5200) * np.exp(-t * 11) * np.minimum(1, t / .006) + .5 * np.sin(TAU * (260 - 220 * t) * t) * np.exp(-t * 16), .6)
    t = T(.22); save('plop', np.sin(TAU * (340 * t + 900 * t * t)) * np.exp(-t * 24) * np.minimum(1, t / .004), .6); t = T(.12); save('nibble', np.sin(TAU * (620 * t + 1400 * t * t)) * np.exp(-t * 42), .35)
    t = T(1.1); save('bite', (np.sin(TAU * 98 * t) + .5 * np.sin(TAU * 196 * t) + .3 * np.sin(TAU * 294 * t) * np.exp(-t * 6)) * np.exp(-t * 3) * np.minimum(1, t / .008), .8)
    t = T(.34); save('swish', band(rng.normal(size=len(t)), 700, 4200) * np.sin(math.pi * np.clip(t / .34, 0, 1)) ** 2.2, .4)
    t = T(.45); save('dig', band(rng.normal(size=len(t)), 160, 2300) * np.exp(-t * 13) * (1 + .7 * np.sin(TAU * 31 * t)) + .8 * np.sin(TAU * 88 * t) * np.exp(-t * 26), .6)
    t = T(.7); save('rustle', band(rng.normal(size=len(t)), 1800, 7500) * (.5 + .5 * np.sin(TAU * 5.2 * t - 1.2)) ** 2 * np.exp(-t * 2.4), .4); t = T(.4); save('paper', band(rng.normal(size=len(t)), 1500, 8000) * (np.exp(-((t - .06) / .03) ** 2) + .8 * np.exp(-((t - .22) / .05) ** 2)), .3)
    def bells(notes, gap, f, tail=1.6): a = np.zeros(int((gap * len(notes) + tail) * R)); [a.__setitem__(slice(int(i * gap * R), int(i * gap * R) + len(q)), a[int(i * gap * R):int(i * gap * R) + len(q)] + q) for i, n in enumerate(notes) for q in [f(n)[:len(a) - int(i * gap * R)]]]; return a
    save('got', bells([72, 76, 79, 84], .11, lambda n: kalimba(n, 1.5)), .5); save('missed', bells([67, 64], .16, lambda n: kalimba(n, .9), .9), .35); save('friend', bells([67, 72, 74, 79, 83], .14, lambda n: glass(n, 1.5)), .45); save('to_bed', bells([79, 76, 72, 67, 64], .34, lambda n: felt(n, 3.0), 3.0), .5)
    t = T(4.2); f = 1500 - 210 * t; w = np.sin(TAU * np.cumsum(f) / R) * .10 + band(rng.normal(size=len(t)), 900, 4000) * .10; w = w * np.sin(math.pi * np.clip(t / 4.2, 0, 1)) ** 1.5; b = bells([96, 91, 88, 93, 86, 91, 84, 88, 79], .38, lambda n: glass(n, 1.2, .35), .9); n = min(len(w), len(b)); save('comet', w[:n] + b[:n], .5)
    # four chords that go round; the tunes are our own
    Em, C, G, D, Am, F, Dm = [40, 55, 59, 64, 66], [36, 52, 55, 59, 64], [43, 50, 55, 59, 62], [38, 54, 57, 62, 64], [45, 52, 57, 60, 64], [41, 53, 57, 60, 67], [38, 53, 57, 60, 65]
    tune('music_evening', .92, 16, [C, G, Am, F, C, Em, F, G], [(0, 1, 76), (0, 2.5, 79), (1, 0, 74), (2, 1, 72), (2, 2, 76), (2, 3.5, 74), (3, 1, 69), (4, 1, 76), (4, 2.5, 79), (5, 0, 83), (5, 2, 79), (6, 1, 81), (6, 2.5, 79), (7, 0, 74), (9, 2, 79), (10, 0, 76), (10, 2, 72), (11, 1, 69), (11, 2.5, 72), (12, 1, 76), (12, 3, 74), (13, 1, 71), (14, 0, 72), (14, 2, 69), (15, 1, 67)], lambda n, v: kalimba(n, 1.8, v), .5, .10, 3)
    tune('music_night', 1.18, 12, [Am, F, C, G, Dm, F], [(0, 2, 76), (1, 1, 72), (2, 2, 79), (3, 1.5, 74), (4, 1, 77), (4, 3, 76), (5, 2, 72), (7, 1, 69), (7, 3, 72), (8, 2, 76), (9, 2, 74), (10, 1, 72), (11, 1, 69)], lambda n, v: glass(n, 2.2, v * .8), .42, .16, 5)
    tune('music_day', .74, 16, [G, D, Em, C, G, C, Am, D], [(0, 0, 74), (0, 1, 79), (0, 2.5, 78), (1, 1, 74), (2, 0, 76), (2, 1.5, 79), (2, 3, 83), (3, 1, 81), (3, 2.5, 79), (4, 1, 74), (4, 2, 79), (5, 0, 76), (5, 2, 72), (6, 1, 76), (6, 2.5, 74), (7, 1, 69), (8, 1, 83), (8, 2.5, 81), (9, 1, 78), (10, 0, 79), (10, 2, 76), (11, 1, 72), (11, 2.5, 76), (12, 0, 74), (12, 2, 79), (13, 1, 76), (14, 1, 72), (14, 2.5, 76), (15, 1, 74)], lambda n, v: kalimba(n, 1.4, v), .46, .07, 7)


PACK = """import aud, os
for n, k in (('music_evening', 80000), ('music_night', 80000), ('music_day', 80000), ('rain', 72000), ('thunder_far', 48000)):
    f = os.path.join(%r, n + '.wav'); aud.Sound.file(f).write(f[:-4] + '.ogg', 22050, aud.CHANNELS_STEREO if n[0] == 'm' else aud.CHANNELS_MONO, aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_VORBIS, k); os.remove(f)
"""


def pack():
    """the long ones become .ogg, a tenth of the size; Blender does it"""
    import subprocess
    import tempfile
    f = Path(tempfile.gettempdir()) / 'pack_sounds.py'; f.write_text(PACK % str(OUT), encoding='utf8'); subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '-b', '--python', str(f)], check=True, stdout=subprocess.DEVNULL)


if __name__ == '__main__': main(); pack()
