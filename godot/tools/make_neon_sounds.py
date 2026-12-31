"""Makes the music and the air of the neon street out of plain numbers:  py -3.13 godot/tools/make_neon_sounds.py     writes godot/audio/music_neon*.ogg and city_*.ogg

A warm machine: two saws a hair apart behind a soft filter, a round bass, small bells made of a square, a drum that never hurries. The tunes are our own.
Three pieces, one for the day, one for the evening, one for the night; and what one hears between them: rain on the window, the hum of signs, the canal, the core, a train far away.
"""
from math import pi as math_pi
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


def night():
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


def tine(n, s, v): t = T(s); f = hz(n); return v * np.sin(TAU * f * t + 1.1 * np.exp(-t * 5) * np.sin(TAU * f * t) + .25 * np.exp(-t * 14) * np.sin(TAU * 7 * f * t)) * np.minimum(1, t / .005) * np.exp(-t * 1.5) * np.clip((s - t) / .1, 0, 1)      # an electric piano in the next room
def hush(n, s, v): t = T(s); f = hz(n); w = np.sin(TAU * f * t + .06 * np.minimum(1, t / .5) * f / 5.1 * np.sin(TAU * 5.1 * t) * .02 * TAU) + .22 * np.sin(TAU * 2 * f * t) + .07 * np.sin(TAU * 3 * f * t); return v * w * np.minimum(1, t / .09) * np.clip((s - t) / (s * .45), 0, 1)      # somebody hums, but it is a machine


def day():
    """light feet: felt piano, a thumb piano for the tune, a shaker that comes in later"""
    beat, bars = .69, 24; r = np.random.default_rng(12); a = np.zeros((int(bars * 4 * beat * R), 2)); dry = np.zeros_like(a)
    A = [[43, 59, 62, 66, 71], [40, 55, 59, 62, 67], [48, 60, 64, 67, 71], [50, 57, 59, 64, 66]]; B = [[48, 60, 64, 67, 71], [47, 57, 62, 66, 69], [45, 60, 64, 67, 72], [50, 60, 62, 66, 69]]
    for b in range(bars):
        ch = (B if 16 <= b < 24 else A)[b % 4]; at = b * 4 * beat; full = b >= 8
        for i, n in enumerate(ch[1:]): put(a, at, m.pad(n, 4.7 * beat, .022), .2 + .2 * i)
        put(a, at, m.felt(ch[0], 3.2, .30), .45); put(a, at + 2.5 * beat, m.felt(ch[0] + 7, 2.0, .16), .45)
        for i, k in enumerate((.5, 1.5, 2, 3, 3.5) if b % 2 else (.5, 1.5, 2.5, 3)): put(a, at + k * beat + r.uniform(-.01, .02), m.felt(ch[1 + (i * 2 + b) % 4], 2.0, .17 * r.uniform(.7, 1)), .3 + .1 * (i % 4))
        if full:
            put(dry, at, bass(ch[0], 1.6 * beat, .17))
            for i in range(8): put(dry, at + i * beat / 2 + (.05 if i % 2 else 0), brush(.03 if i % 2 else .014, r), .6)
            for k in (1, 3): put(dry, at + k * beat + .01, tap(.045, r), .42)
    one = [(0, 0, 74), (0, 1, 78), (0, 1.5, 79), (1, .5, 76), (1, 2, 74), (2, 0, 71), (2, 1, 74), (2, 2.5, 76), (3, .5, 78), (3, 2, 74), (4, 0, 74), (4, 1, 78), (4, 1.5, 79), (4, 3, 83), (5, 1, 81), (5, 2.5, 79), (6, 0, 76), (6, 1.5, 79), (6, 3, 74), (7, 1, 76)]
    two = [(16, 0, 83), (16, 1.5, 81), (16, 2.5, 79), (17, .5, 78), (17, 2, 74), (18, 0, 76), (18, 1, 79), (18, 2.5, 84), (19, .5, 81), (19, 2.5, 78), (20, 0, 79), (20, 1.5, 76), (21, 0, 78), (21, 2, 74), (22, .5, 72), (22, 2, 76), (23, 1, 74), (23, 2.5, 69)]
    for b, k, n in one + [(b + 8, k, n) for b, k, n in one if (b, k) != (4, 3)] + two: put(a, (b * 4 + k) * beat + r.uniform(-.01, .02), m.kalimba(n, 1.5, .30), .55); (b >= 8 and put(a, (b * 4 + k + 1.5) * beat, m.kalimba(n, 1.2, .06), .85))
    save('music_neon_day', room(a, .26) + dry, .62, R // 2, 0)


def evening():
    """the lamps go on: electric piano, a round bass, somebody hums"""
    beat, bars = .80, 20; r = np.random.default_rng(31); a = np.zeros((int(bars * 4 * beat * R), 2)); dry = np.zeros_like(a)
    A = [[41, 57, 60, 64, 67], [50, 57, 60, 64, 65], [46, 57, 58, 62, 65], [48, 58, 62, 65, 67]]; B = [[46, 58, 62, 65, 69], [45, 55, 60, 64, 67], [43, 58, 62, 65, 69], [48, 58, 60, 64, 67]]
    for b in range(bars):
        ch = (B if 8 <= b < 12 else A)[b % 4]; at = b * 4 * beat
        for i, n in enumerate(ch[1:]): put(a, at + i * .018, tine(n, 3.6 * beat, .10), .25 + .16 * i); put(a, at + 2.5 * beat + i * .012, tine(n, 1.5 * beat, .06), .25 + .16 * i); put(a, at, warm(n, 4.6 * beat, .013), .7 - .15 * i)
        put(dry, at, bass(ch[0], 2.3 * beat, .30)); put(dry, at + 2.5 * beat, bass(ch[0], .9 * beat, .20)); put(dry, at + 3.5 * beat, bass(ch[0] + 7 if ch[0] < 45 else ch[0] - 5, .5 * beat, .13))
        if b >= 4:
            put(dry, at, kick(.26)); put(dry, at + 2.5 * beat, kick(.18))
            for k in (1, 3): put(dry, at + k * beat + .014, tap(.07, r), .54)
            for i in range(8): put(dry, at + i * beat / 2 + (.055 if i % 2 else 0), brush(.026 + .014 * (i % 2), r), .4)
    tune = [(1, 1, 72, 1.5), (1, 2.5, 69, 1.5), (2, 0, 70, 2), (2, 2.5, 74, 1.5), (3, 0, 72, 3), (4, 1, 76, 1), (4, 2, 79, 2), (5, 0, 77, 1), (5, 1, 76, 1), (5, 2, 72, 2), (6, 0, 74, 1.5), (6, 1.5, 70, 2.5), (7, 0, 72, 3), (8, 0, 77, 1.5), (8, 1.5, 74, 2.5), (9, 0, 76, 1.5), (9, 1.5, 72, 2.5), (10, 0, 74, 1), (10, 1, 77, 1), (10, 2, 81, 2), (11, 0, 79, 3), (13, 1, 72, 1.5), (13, 2.5, 69, 1.5), (14, 0, 70, 2), (14, 2.5, 74, 1.5), (15, 0, 72, 3), (17, 1, 69, 1), (17, 2, 72, 2), (18, 0, 70, 1.5), (18, 1.5, 65, 2.5), (19, 0, 67, 3)]
    for b, k, n, long in tune: put(a, (b * 4 + k) * beat + r.uniform(0, .03), hush(n, (long + .5) * beat, .10), .46); put(a, (b * 4 + k) * beat, bell(n + 12, 1.4, .018), .75)
    save('music_neon_evening', room(a, .32) + dry, .62, R // 2, 0)


def air():
    r = np.random.default_rng(77); noise = lambda n: r.normal(size=n)
    t = T(9.0); n = len(t); taps = np.zeros(n)                                       # rain on the window: dull outside, single drops on the glass
    for i in range(150): k = int(r.uniform(0, n)); q = T(r.uniform(.02, .05)); f = r.uniform(700, 2100); b = np.sin(TAU * f * q) * np.exp(-q * 150) * r.uniform(.15, 1) ** 2; taps[(k + np.arange(len(b))) % n] += b
    save('city_window', band(noise(n), 90, 900) * .30 + taps * .5, .5, R // 2, 0)
    t = T(6.0); n = len(t); w = sum(np.sin(TAU * 100 * k * t + k) * a for k, a in ((1, .5), (2, 1), (3, .3), (4, .42), (6, .16), (8, .08)))      # a transformer and gas in a tube
    save('city_sign', w * (1 + .10 * np.sin(TAU * t / 3) + .05 * np.sin(TAU * 7 * t)) + band(noise(n), 2500, 6000) * .10, .4, R // 2, 0)
    t = T(12.0); n = len(t); a = np.zeros(n)                                        # small waves against a wall
    for i in range(16): k = int((i + r.uniform(-.3, .3)) / 16 * n); q = T(r.uniform(.5, 1.1)); L = q[-1]; b = band(noise(len(q)), 220, r.uniform(700, 1500)) * np.sin(math_pi * np.clip(q / L, 0, 1)) ** 2 * r.uniform(.4, 1); a[(k + np.arange(len(b))) % n] += b
    for i in range(14): k = int(r.uniform(0, n)); q = T(.12); f = r.uniform(260, 620); b = np.sin(TAU * (f * q + 900 * q * q)) * np.exp(-q * 34) * r.uniform(.1, .4); a[(k + np.arange(len(b))) % n] += b
    save('city_canal', a + band(noise(n), 60, 260) * .25, .5, R // 2, 0)
    t = T(12.0); n = len(t); a = np.zeros((n, 1)); a = np.zeros(n)                    # the core: an open chord that breathes, and sparks of glass
    for j, q in enumerate((45, 52, 57, 64)): f = round(hz(q) * 12) / 12; a += .22 * np.sin(TAU * f * t) * (.65 + .35 * np.sin(TAU * t * (1 + j) / 12 + j * 1.7))
    for i in range(26): k = int(r.uniform(0, n)); b = m.glass(int(r.choice([81, 84, 88, 91, 93])), .8, r.uniform(.02, .09)); a[(k + np.arange(len(b))) % n] += b
    save('city_core', a, .5, R // 2, 0)
    t = T(16.0); n = len(t); s_ = np.exp(-((t - 7.5) / 3.0) ** 2); bend_ = 1 - .035 * np.tanh((t - 7.5) / 1.6)      # the Line: it comes, sings, and is gone
    ph = np.cumsum(bend_) / R; w = sum(np.sin(TAU * hz(q) * ph) * a_ for q, a_ in ((50, .5), (57, .35), (62, .2), (69, .08))) + band(noise(n), 90, 700) * 1.1
    save('city_line', w * s_, .5, R // 2, .3)
    t = T(4.0); w = sum(np.sin(TAU * f * t) * a_ for f, a_ in ((196, .7), (294, .4), (392.5, .25))) * (.6 + .4 * np.sin(TAU * t / 2)); save('city_stone', w, .4, R // 2, 0)


def main():
    """loudness in numbers, then all of it to .ogg"""
    import subprocess, tempfile, wave
    from pathlib import Path
    night(); day(); evening(); air()
    names = sorted(f.stem for f in m.OUT.glob('*.wav') if f.stem.startswith(('music_neon', 'city_')))
    for q in names:
        with wave.open(str(m.OUT / (q + '.wav'))) as f: a = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(float) / 32768
        print(f'{q:20} peak {20 * np.log10(np.abs(a).max()):6.1f} dB   average {20 * np.log10(np.sqrt((a ** 2).mean())):6.1f} dB')
    code = m.PACK.split('for n, k in (')[1].split('):')[0]; p = m.PACK.replace(code, repr(tuple((q, 88000 if q[0] == 'm' else 64000) for q in names))[1:-1])
    f = Path(tempfile.gettempdir()) / 'pack_neon.py'; f.write_text(p % str(m.OUT), encoding='utf8'); subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '-b', '--python', str(f)], check=True, stdout=subprocess.DEVNULL)


if __name__ == '__main__': main()
