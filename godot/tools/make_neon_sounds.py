"""Makes the slow night music of the neon street out of plain numbers:  py -3.13 godot/tools/make_neon_sounds.py     writes godot/audio/music_neon.ogg

A warm machine: two saws a hair apart behind a soft filter, a round bass, small bells made of a square, a drum that never hurries. The tune is our own.
"""
import make_sounds as m
from make_sounds import R, T, TAU, band, hz, np, put, room, save, soft

BEAT, BARS = .84, 16
CHORDS = [[45, 60, 64, 67, 71], [41, 57, 60, 64, 67], [48, 59, 62, 64, 67], [43, 59, 62, 64, 69]]          # Am9, Fmaj7, Cmaj9, G6
TUNE = [(0, 1.5, 76), (0, 3, 79), (1, 1, 76), (2, 1.5, 74), (2, 2.5, 76), (3, 1, 71), (4, 1.5, 76), (4, 3, 81), (5, 1, 79), (5, 3, 76), (6, 1.5, 74), (7, 1, 74), (7, 2.5, 71), (9, 1, 84), (9, 2.5, 83), (10, 1, 79), (11, 1, 81), (11, 3, 79), (12, 1.5, 76), (13, 1, 72), (13, 2.5, 76), (14, 1, 74), (15, 1, 71)]


def saw(f, t, n=14): return sum(np.sin(TAU * f * k * t) / k for k in range(1, n + 1) if f * k < 7000)
def warm(n, s, v): t = T(s); f = hz(n); w = soft(saw(f * 1.0025, t) + saw(f * .9975, t + .3), 900 + 2.2 * f); return v * w * np.clip(t / (s * .3), 0, 1) * np.clip((s - t) / (s * .35), 0, 1)
def bass(n, s, v): t = T(s); f = hz(n - 12 if n > 45 else n); return v * (np.sin(TAU * f * t) + .35 * np.sin(TAU * 2 * f * t) * np.exp(-t * 3)) * np.minimum(1, t / .02) * np.exp(-t * .7) * np.clip((s - t) / .15, 0, 1)
def bell(n, s, v): t = T(s); f = hz(n); w = sum(np.sin(TAU * f * k * t) / k * np.exp(-t * (2 + k)) for k in (1, 3, 5)); return v * w * np.minimum(1, t / .004)
def kick(v): t = T(.35); return v * np.sin(TAU * (46 * t + 5.5 * (1 - np.exp(-t * 26)))) * np.exp(-t * 11)
def brush(v, r): t = T(.12); return v * band(r.normal(size=len(t)), 4500, 11000) * np.exp(-t * 48)
def tap(v, r): t = T(.2); return v * (band(r.normal(size=len(t)), 900, 5200) * np.exp(-t * 26) + .4 * np.sin(TAU * 210 * t) * np.exp(-t * 30))


def main():
    r = np.random.default_rng(8); a = np.zeros((int(BARS * 4 * BEAT * R), 2)); dry = np.zeros_like(a)
    for b in range(BARS):
        ch = CHORDS[b % 4]; at = b * 4 * BEAT
        for i, n in enumerate(ch[1:]): put(a, at, warm(n, 4.7 * BEAT, .045), .2 + .2 * i)
        put(dry, at, bass(ch[0], 2.4 * BEAT, .34)); put(dry, at + 2.5 * BEAT, bass(ch[0], 1.4 * BEAT, .24))
        for i in range(8): put(a, at + i * BEAT / 2 + (.03 if i % 2 else 0), bell(ch[1 + (i * 3 + b) % 4] + 12, 1.1, .045 + .02 * (i % 4 == 0)), .3 + .4 * (i % 2))
        if b >= 2:
            for k in (0, 2.5): put(dry, at + k * BEAT, kick(.42))
            for k in (1, 3): put(dry, at + k * BEAT + .012, tap(.10, r), .52)
            for i in range(8): put(dry, at + i * BEAT / 2 + (.04 if i % 2 else 0), brush(.035 + .02 * (i % 2), r), .62)
    for b, k, n in TUNE: put(a, (b * 4 + k) * BEAT + r.uniform(-.01, .02), m.glass(n, 2.6, .15), .5); put(a, (b * 4 + k + .75) * BEAT, m.glass(n, 2.0, .05), .8)
    save('music_neon', room(a, .34) + dry, .62, R // 2, 0)
    m.PACK = m.PACK.replace("('music_evening', 80000), ('music_night', 80000), ('music_day', 80000), ('rain', 72000), ('thunder_far', 48000)", "('music_neon', 88000),"); assert 'music_day' not in m.PACK; m.pack()


if __name__ == '__main__': main()
