"""Composes the cabin music from scratch: two original ambient pieces, synthesized here with numpy.
  1. Archive Rain   - warm detuned synth pads, deep drone, rain on the window, distant thunder, a sparse bell melody
  2. Snow District  - colder glassy pads, wind, crystal chimes, a slow low pulse
and two space pieces for flying and walking outside the cabin:
  3. Orbit Drift       - floating lydian pads with a high shimmer, sub drone, a soft slow arpeggio, stardust, far-off signal sweeps
  4. Starlight Harbor  - warm pads and a wordless choir, a slow pulse, a dark lead line now and then
and one piece for the hall on each genre planet: Dust Sheets (horror), Duel at Dusk (PvP), Map of the Hills (open world),
Steam and Saucers (cozy), Gears in Bloom (puzzle) and Coin Garden (platformer).
Nothing is sampled; every sound is made from oscillators and filtered noise. Each piece loops seamlessly.
Usage: python3 compose.py OUT_DIR [cabin] [space] [horror] [pvp] [open] [cozy] [puzzle] [platformer]   (needs numpy + scipy, writes .ogg through ffmpeg)"""
import os
import subprocess
import sys
import numpy as np
from scipy import signal

SR = 44100
rng = np.random.default_rng(17)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), 'low'); return signal.lfilter(b, a, x)


def hp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), 'high'); return signal.lfilter(b, a, x)


def bp(x, f0, f1, order=2):
    b, a = signal.butter(order, [f0 / (SR / 2), f1 / (SR / 2)], 'band'); return signal.lfilter(b, a, x)


def env_adsr(n, a, r):
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / a) * np.minimum(1.0, (n / SR - t) / r)
    e = np.clip(e, 0, 1)
    return e * e * (3 - 2 * e)


def saw(f, n, ph=None):
    ph = rng.uniform() if ph is None else ph
    return 2 * ((ph + np.arange(n) * f / SR) % 1.0) - 1


def tri(f, n):
    return 2 * np.abs(saw(f, n)) - 1


def place(buf, x, at):
    at = int(at * SR); end = min(len(buf), at + len(x))
    if end > at:
        buf[at:end] += x[:end - at]


def reverb(x, secs=5.5, mix=0.45, damp=4500, seed=0):
    r = np.random.default_rng(seed)
    n = int(secs * SR)
    t = np.arange(n) / SR
    out = []
    for ch in range(2):
        ir = r.standard_normal(n) * np.exp(-t * 6.9 / secs)
        ir = lp(ir, damp); ir[:int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
        ir /= np.sqrt((ir ** 2).sum())
        out.append(signal.fftconvolve(x[ch], ir)[:len(x[ch])])
    wet = np.stack(out)
    return x * (1 - mix) + wet * mix * 2.2


def pad_layer(L, chords, seg, voices_fn, gain, fade=7.0):
    out = np.zeros((2, L))
    for k, (start, notes) in enumerate(chords):
        n = int((seg + fade * 2) * SR)
        e = env_adsr(n, fade, fade)
        for ch in range(2):
            s = np.zeros(n)
            for m in notes:
                s += voices_fn(m, n, ch)
            place(out[ch], s * e * gain, max(0.0, start - fade * 0.5))
    return out


def bell(f, dur, bright=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 0.9) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 2.2) * bright
         + 0.22 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 4.0) * bright + 0.12 * np.sin(2 * np.pi * f * 0.5 * t) * np.exp(-t * 0.6))
    a = np.minimum(1, t / 0.008)
    return s * a


def delay(x, secs, fb=0.45, mix=0.35):
    d = int(secs * SR)
    y = x.copy()
    for k in range(1, 6):
        w = (fb ** k) * mix
        if d * k >= x.shape[1]:
            break
        src = 1 - (k % 2)  # ping pong
        y[k % 2, d * k:] += x[src, :-d * k] * w
    return y


def loop_seam(x, L, xf=8.0):
    n = int(xf * SR)
    head = x[:, :L].copy()
    tail = x[:, L:L + n]
    t = np.linspace(0, np.pi / 2, n)
    head[:, :n] = head[:, :n] * np.sin(t) + tail * np.cos(t)
    return head


def master(x):
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    x = np.tanh(x * 1.3) / np.tanh(1.3)
    return x / (np.abs(x).max() + 1e-9) * 0.82


def write_ogg(x, path):
    pcm = (np.clip(x.T, -1, 1) * 32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-',
                    '-c:a', 'libvorbis', '-q:a', '5', path], input=pcm, check=True)


# ------------------------------------------------------------------ 1. Archive Rain
def archive_rain(L_s=184):
    extra = 12
    L = int(L_s * SR); T = int((L_s + extra) * SR)
    seg = 23.0
    # D minor colours: Dm9, Bbmaj7(#11), Gm9, A7sus4 -> Fmaj9, Cadd9/E, Bbmaj9, Asus4
    prog = [[50, 57, 60, 64, 65], [46, 53, 57, 62, 64], [43, 50, 53, 57, 58], [45, 52, 55, 57, 62],
            [41, 48, 52, 55, 57], [40, 48, 55, 59, 62], [46, 53, 57, 60, 62], [45, 52, 57, 59, 62]]
    chords = [(i * seg, prog[i % len(prog)]) for i in range(int((L_s + extra) / seg) + 1)]

    def warm(m, n, ch):
        f = hz(m); s = np.zeros(n)
        for d in (-9, 0, 8):
            s += saw(f * 2 ** ((d + (3 if ch else -3)) / 1200), n)
        dark = lp(s, 700); bright = lp(s, 2600)
        swell = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi * 2, n))  # filter opens mid-chord, like a slow brass swell
        return (dark * (1 - swell * 0.6) + bright * swell * 0.6) / 3
    pads = pad_layer(T, chords, seg, warm, 0.16)
    # deep drone on the root of each chord, two octaves down, with a slow breathing LFO
    drone = np.zeros((2, T))
    for start, notes in chords:
        n = int((seg + 10) * SR); t = np.arange(n) / SR
        f = hz(notes[0] - 12)
        s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2 * t + 0.4) + 0.5 * lp(saw(f, n), 220)) * (0.8 + 0.2 * np.sin(2 * np.pi * t / 9))
        e = env_adsr(n, 5, 5)
        for ch in range(2):
            place(drone[ch], s * e * 0.22, max(0.0, start - 2.5))
    # rain: two layers of filtered noise plus single drops on the glass
    rain = np.zeros((2, T))
    tt = np.arange(T) / SR
    swell = 0.8 + 0.2 * np.sin(2 * np.pi * tt / 37) + 0.1 * np.sin(2 * np.pi * tt / 11)
    for ch in range(2):
        w = rng.standard_normal(T)
        rain[ch] = lp(hp(w, 500), 8000) * 0.11 * swell + lp(np.cumsum(rng.standard_normal(T)) * 0.002, 300) * 0.25
        drops = np.zeros(T)
        idx = rng.integers(0, T, int(L_s * 9))
        drops[idx] = rng.uniform(0.2, 1.0, len(idx)) * rng.choice([1, -1], len(idx))
        drops = bp(drops, 1800, 5200) * 0.8
        rain[ch] += drops
    rain[0] = hp(rain[0], 40); rain[1] = hp(rain[1], 40)
    # distant thunder
    thunder = np.zeros((2, T))
    for at in (31, 97, 152):
        n = int(9 * SR); t = np.arange(n) / SR
        rumble = lp(np.cumsum(rng.standard_normal(n)), 120)
        rumble /= np.abs(rumble).max() + 1e-9
        e = np.minimum(1, t / 0.9) * np.exp(-t * 0.45) * (1 + 0.5 * np.sin(2 * np.pi * t * 0.7))
        for ch in range(2):
            place(thunder[ch], rumble * e * (0.22 if ch else 0.18), at)
    # sparse bell melody on a D minor pentatonic, with ping-pong echoes
    mel = np.zeros((2, T))
    scale = [62, 65, 67, 69, 72, 74, 77]
    t0 = 9.0; last = 3
    while t0 < L_s + extra - 10:
        phrase = int(rng.integers(2, 5))
        for k in range(phrase):
            last = int(np.clip(last + rng.integers(-2, 3), 0, len(scale) - 1))
            b = bell(hz(scale[last]), 7.0, 0.7) * rng.uniform(0.6, 1.0)
            pan = rng.uniform(0.25, 0.75)
            mel[0, :] += 0; place(mel[0], b * (1 - pan) * 0.22, t0); place(mel[1], b * pan * 0.22, t0)
            t0 += rng.choice([1.5, 2.25, 3.0])
        t0 += rng.uniform(9, 17)
    mel = delay(mel, 0.62, 0.5, 0.45)
    music = reverb(pads + drone * 0.55 + mel, 6.0, 0.5, 4200, 1)
    mix = music + rain * 0.7 + thunder
    return master(loop_seam(mix, L, 8.0))


# ------------------------------------------------------------------ 2. Snow District
def snow_district(L_s=176):
    extra = 12
    L = int(L_s * SR); T = int((L_s + extra) * SR)
    seg = 22.0
    # F# minor, colder voicings: F#m(add9), Dmaj7, Bm9, C#sus4 -> Amaj9, Emaj7/G#, Dmaj9, C#m7
    prog = [[54, 61, 64, 68, 73], [50, 57, 61, 64, 69], [47, 54, 57, 61, 62], [49, 56, 59, 61, 66],
            [45, 52, 56, 59, 64], [44, 52, 56, 59, 63], [50, 57, 61, 64, 66], [49, 56, 59, 64, 68]]
    chords = [(i * seg, prog[i % len(prog)]) for i in range(int((L_s + extra) / seg) + 1)]

    def glass(m, n, ch):
        f = hz(m + 12); s = np.zeros(n)
        for d in (-6, 0, 7):
            s += tri(f * 2 ** ((d + (4 if ch else -4)) / 1200), n)
        s = lp(s, 3200) / 3
        t = np.arange(n) / SR
        return s * (0.85 + 0.15 * np.sin(2 * np.pi * t * 0.13 + ch))
    pads = pad_layer(T, chords, seg, glass, 0.11)

    def lowpad(m, n, ch):
        f = hz(m); s = saw(f * 2 ** ((-5 if ch else 5) / 1200), n) + saw(f, n)
        return lp(s, 500) / 2
    low = pad_layer(T, chords, seg, lowpad, 0.12)
    # wind: noise through a few bands whose levels drift
    wind = np.zeros((2, T)); tt = np.arange(T) / SR
    for ch in range(2):
        w = rng.standard_normal(T); acc = np.zeros(T)
        for k, (f0, f1) in enumerate(((200, 500), (450, 900), (800, 1600), (1500, 3000))):
            lfo = 0.5 + 0.5 * np.sin(2 * np.pi * tt / (17 + k * 6) + k * 1.7 + ch)
            acc += bp(w, f0, f1) * lfo ** 2
        wind[ch] = acc * 0.09
    # crystal chimes: high, sparse, glinting
    chimes = np.zeros((2, T))
    scale = [78, 80, 81, 85, 88, 90, 92]
    t0 = 5.0
    while t0 < L_s + extra - 8:
        for k in range(int(rng.integers(1, 4))):
            b = bell(hz(scale[int(rng.integers(len(scale)))]), 6.0, 1.0) * rng.uniform(0.3, 0.7)
            pan = rng.uniform(0.1, 0.9)
            place(chimes[0], b * (1 - pan) * 0.09, t0); place(chimes[1], b * pan * 0.09, t0)
            t0 += rng.uniform(0.15, 0.6)
        t0 += rng.uniform(4, 11)
    chimes = delay(chimes, 0.47, 0.55, 0.5)
    # slow low pulse, like a far-off heartbeat of the city
    pulse = np.zeros((2, T))
    for at in np.arange(2.0, L_s + extra - 2, 4.0):
        n = int(1.6 * SR); t = np.arange(n) / SR
        p = np.sin(2 * np.pi * 46 * t * (1 - t * 0.05)) * np.exp(-t * 3.2) * np.minimum(1, t / 0.02)
        for ch in range(2):
            place(pulse[ch], p * 0.2, at)
    # a slow lead line, soft saw through a dark filter, appearing now and then
    lead = np.zeros((2, T))
    line = [69, 68, 66, 64, 66, 61]
    for i, at in enumerate(np.arange(30, L_s - 20, 44)):
        for j, m in enumerate(line[i % 2:i % 2 + 4]):
            n = int(5.5 * SR)
            s = lp(saw(hz(m), n) + saw(hz(m) * 1.004, n), 1400) * env_adsr(n, 1.2, 3.0) * 0.07
            t = np.arange(n) / SR
            s *= 1 + 0.02 * np.sin(2 * np.pi * 5 * t)
            place(lead[0], s * 0.8, at + j * 4.2); place(lead[1], s, at + j * 4.2 + 0.03)
    music = reverb(pads + low + chimes + lead, 7.0, 0.55, 5200, 2)
    mix = music + wind + pulse
    return master(loop_seam(mix, L, 8.0))


# ------------------------------------------------------------------ 3. Orbit Drift (space)
def stardust(T, gain, seed):
    """high, airy noise that drifts slowly from side to side: the feeling of open space"""
    r = np.random.default_rng(seed); tt = np.arange(T) / SR
    out = np.zeros((2, T))
    for ch in range(2):
        w = r.standard_normal(T)
        a = bp(w, 3500, 9000) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 23 + ch * 1.3)) ** 2
        b = bp(w, 900, 1800) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 41 + ch)) ** 3
        out[ch] = (a * 0.5 + b * 0.8) * gain
    return out


def arp_line(T, chords, seg, bpm, gain, start_off, every, length, octave=12):
    """soft plucked arpeggio, the slow sequencer feel of the cabin pieces but calmer, in sections"""
    out = np.zeros((2, T)); step = 60.0 / bpm / 2
    for sec in np.arange(start_off, T / SR - length - 5, every):
        n_steps = int(length / step)
        for k in range(n_steps):
            at = sec + k * step
            ci = int(at // seg) % len(chords)
            notes = sorted(chords[ci][1])[1:]
            pat = [0, 1, 2, 3, 2, 1, 3, 2]
            m = notes[pat[k % len(pat)] % len(notes)] + octave
            n = int(1.4 * SR); t = np.arange(n) / SR
            f = hz(m)
            s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 3.5) * np.minimum(1, t / 0.004)
            fade = np.sin(np.pi * k / n_steps) ** 1.5
            pan = 0.5 + 0.35 * np.sin(k * 0.7)
            place(out[0], s * (1 - pan) * gain * fade, at); place(out[1], s * pan * gain * fade, at)
    return delay(out, step * 3, 0.55, 0.55)


def orbit_drift(L_s=212):
    extra = 12
    L = int(L_s * SR); T = int((L_s + extra) * SR)
    seg = 26.5
    # C lydian and friends, open and floating: Cmaj9(#11), Am(add9), Fmaj7, Gsus2 -> Em9, Cmaj7/B, Dadd9, Fmaj9
    prog = [[48, 55, 59, 62, 66], [45, 52, 59, 60, 64], [41, 48, 52, 57, 60], [43, 50, 55, 57, 62],
            [40, 47, 54, 55, 59], [47, 52, 55, 60, 64], [50, 57, 62, 64, 66], [41, 48, 55, 57, 64]]
    chords = [(i * seg, prog[i % len(prog)]) for i in range(int((L_s + extra) / seg) + 1)]

    def soft(m, n, ch):
        f = hz(m); s = np.zeros(n)
        for d in (-7, 0, 6):
            s += saw(f * 2 ** ((d + (4 if ch else -4)) / 1200), n)
        return lp(s, 1100) / 3

    def shimmer(m, n, ch):
        f = hz(m + 24); t = np.arange(n) / SR
        return tri(f * 2 ** ((5 if ch else -5) / 1200), n) * (0.6 + 0.4 * np.sin(2 * np.pi * t * 0.09 + ch * 2)) * 0.5
    pads = pad_layer(T, chords, seg, soft, 0.15, 8.0) + pad_layer(T, chords, seg, shimmer, 0.045, 9.0)
    sub = np.zeros((2, T))
    for start, notes in chords:
        n = int((seg + 12) * SR); t = np.arange(n) / SR
        f = hz(notes[0] - 12)
        sn = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 1.5 * t)) * (0.85 + 0.15 * np.sin(2 * np.pi * t / 13))
        for ch in range(2):
            place(sub[ch], sn * env_adsr(n, 6, 6) * 0.13, max(0.0, start - 3))
    arp = arp_line(T, chords, seg, 72, 0.08, 20.0, 64.0, 34.0)
    dust = stardust(T, 0.08, 31)
    # rare "radio" sweeps: a filtered tone gliding far away, like a signal from another ship
    sweeps = np.zeros((2, T))
    for at in (48, 131, 190):
        n = int(7 * SR); t = np.arange(n) / SR
        f = 900 * 2 ** (np.sin(2 * np.pi * t / 7) * 0.6)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 7) ** 2 * 0.03
        place(sweeps[0], s * 0.6, at); place(sweeps[1], s, at + 0.25)
    mel = np.zeros((2, T))
    scale = [67, 69, 71, 74, 76, 78, 79, 83]
    t0 = 14.0; last = 4
    while t0 < L_s + extra - 10:
        for k in range(int(rng.integers(2, 4))):
            last = int(np.clip(last + rng.integers(-2, 3), 0, len(scale) - 1))
            b = bell(hz(scale[last]), 8.0, 0.5) * rng.uniform(0.5, 0.9)
            pan = rng.uniform(0.2, 0.8)
            place(mel[0], b * (1 - pan) * 0.15, t0); place(mel[1], b * pan * 0.15, t0)
            t0 += rng.choice([2.0, 2.5, 3.33])
        t0 += rng.uniform(14, 24)
    mel = delay(mel, 0.83, 0.55, 0.5)
    music = reverb(pads + sub * 0.7 + arp + mel + sweeps, 8.0, 0.6, 5200, 3)
    return master(loop_seam(music + dust, L, 9.0))


# ------------------------------------------------------------------ 4. Starlight Harbor (space)
def starlight_harbor(L_s=196):
    extra = 12
    L = int(L_s * SR); T = int((L_s + extra) * SR)
    seg = 24.5
    # E major, warm and a little wistful: Emaj9, C#m9, Amaj7, B6sus -> G#m7, F#m9, Aadd9, Bsus4
    prog = [[40, 47, 51, 54, 56], [37, 44, 47, 51, 52], [45, 52, 56, 59, 61], [47, 54, 56, 59, 64],
            [44, 51, 54, 59, 61], [42, 49, 52, 56, 57], [45, 52, 57, 59, 61], [47, 54, 59, 61, 64]]
    chords = [(i * seg, prog[i % len(prog)]) for i in range(int((L_s + extra) / seg) + 1)]

    def warm(m, n, ch):
        f = hz(m); s = np.zeros(n)
        for d in (-10, 0, 9):
            s += saw(f * 2 ** ((d + (3 if ch else -3)) / 1200), n)
        swell = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi * 2, n))
        return (lp(s, 650) * (1 - swell * 0.5) + lp(s, 2200) * swell * 0.5) / 3

    def choir(m, n, ch):
        # a wordless "ah": a saw pushed through two vowel formants
        f = hz(m + 12)
        s = saw(f * 2 ** ((6 if ch else -6) / 1200), n) + saw(f * 1.003, n)
        return (bp(s, 650, 900) + 0.6 * bp(s, 1050, 1350)) * 0.9
    pads = pad_layer(T, chords, seg, warm, 0.15, 7.5) + pad_layer(T, chords, seg, choir, 0.05, 9.0)
    drone = np.zeros((2, T))
    for start, notes in chords:
        n = int((seg + 10) * SR); t = np.arange(n) / SR
        f = hz(notes[0] - 12 if notes[0] >= 43 else notes[0])
        sn = (np.sin(2 * np.pi * f * t) + 0.4 * lp(saw(f, n), 200)) * (0.8 + 0.2 * np.sin(2 * np.pi * t / 11))
        for ch in range(2):
            place(drone[ch], sn * env_adsr(n, 5, 5) * 0.2, max(0.0, start - 2.5))
    arp = arp_line(T, chords, seg, 66, 0.07, 36.0, 72.0, 30.0, 24)
    dust = stardust(T, 0.07, 47)
    pulse = np.zeros((2, T))
    for at in np.arange(3.0, L_s + extra - 2, 5.0):
        n = int(1.8 * SR); t = np.arange(n) / SR
        p = np.sin(2 * np.pi * 41 * t * (1 - t * 0.04)) * np.exp(-t * 2.8) * np.minimum(1, t / 0.03)
        for ch in range(2):
            place(pulse[ch], p * 0.1, at)
    lead = np.zeros((2, T))
    lines = [[71, 69, 68, 66], [68, 66, 64, 63], [73, 71, 68, 71]]
    for i, at in enumerate(np.arange(40, L_s - 20, 52)):
        for j, m in enumerate(lines[i % len(lines)]):
            n = int(6 * SR); t = np.arange(n) / SR
            s = lp(saw(hz(m), n) + saw(hz(m) * 1.005, n), 1300) * env_adsr(n, 1.4, 3.2) * 0.06
            s *= 1 + 0.025 * np.sin(2 * np.pi * 4.6 * t)
            place(lead[0], s * 0.85, at + j * 4.6); place(lead[1], s, at + j * 4.6 + 0.04)
    music = reverb(pads + drone * 0.6 + arp + lead, 7.5, 0.58, 4800, 4)
    return master(loop_seam(music + dust + pulse, L, 9.0))


# ------------------------------------------------------------------ the six genre halls (shorter loops)
def _chords(prog, seg, L_s, extra):
    return [(i * seg, prog[i % len(prog)]) for i in range(int((L_s + extra) / seg) + 1)]


def _kick(f0=55, dur=0.5, amp=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (1 + 2.5 * np.exp(-t * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * amp


def _pluck(f, dur=1.2, bright=0.4, decay=4.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + bright * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * decay) + bright * 0.4 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * decay * 1.5)
    return s * np.exp(-t * decay * 0.6) * np.minimum(1, t / 0.003)


def _put(buf, x, at, pan=0.5, g=1.0):
    place(buf[0], x * (1 - pan) * g, at); place(buf[1], x * pan * g, at)


def hall_horror(L_s=112):
    """The Abandoned House: a cold minor drone, creaks, a broken music box and a far-off heartbeat"""
    extra = 10; L = int(L_s * SR); T = int((L_s + extra) * SR); tt = np.arange(T) / SR
    out = np.zeros((2, T))
    for ch in range(2):  # drone: root, minor second and a tritone that slowly beat against each other
        for m, g in ((38, 0.28), (39, 0.12), (44, 0.12), (50, 0.1)):
            f = hz(m) * (1 + (0.002 if ch else -0.002))
            x = saw(f, T); lfo = 0.5 + 0.5 * np.sin(2 * np.pi * tt / 19 + m)
            out[ch] += (lp(x, 380) * (1 - lfo) + lp(x, 650) * lfo) * g * 0.2
    wind = np.zeros((2, T))
    for ch in range(2):
        w = rng.standard_normal(T)
        wind[ch] = bp(w, 300, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 13 + ch * 2)) ** 3 * 0.12
    creaks = np.zeros((2, T))
    for at in np.arange(6, L_s, 9.5) + rng.uniform(-2, 2, len(np.arange(6, L_s, 9.5))):
        n = int(rng.uniform(0.6, 1.4) * SR); t = np.arange(n) / SR
        f = rng.uniform(180, 420) * (1 + 0.3 * np.sin(2 * np.pi * t * rng.uniform(0.5, 1.5)))
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-((t - n / SR / 2) ** 2) / 0.08)
        _put(creaks, bp(x, 600, 2500) * 0.05, at, rng.uniform(0.1, 0.9))
    box_ = np.zeros((2, T))   # a music box, slightly out of tune, playing a slow minor phrase
    phrase = [74, 77, 76, 74, 70, 69, 70, 74, 73]
    for at in (14, 58, 92):
        for k, m in enumerate(phrase):
            _put(box_, bell(hz(m) * rng.uniform(0.992, 1.008), 3.0, 1.2) * 0.09, at + k * 0.62 * rng.uniform(0.95, 1.1), 0.3 + 0.05 * k)
    beat = np.zeros((2, T))
    for at in np.arange(3, L_s + extra - 2, 1.6):
        _put(beat, _kick(42, 0.4, 0.22), at); _put(beat, _kick(42, 0.4, 0.15), at + 0.28)
    beat *= (0.5 + 0.5 * np.sin(2 * np.pi * tt / 40)) ** 2
    music = reverb(out + box_ + creaks, 6.5, 0.55, 3500, 11)
    return master(loop_seam(music + wind + beat, L, 7.0))


def hall_pvp(L_s=104):
    """The Duel Hall: a low pulsing ostinato, war drums, brass-like swells, tense but not loud"""
    extra = 10; L = int(L_s * SR); T = int((L_s + extra) * SR)
    bpm = 92; step = 60 / bpm / 2
    prog = [[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59], [40, 47, 52, 56]]
    seg = step * 32
    chords = _chords(prog, seg, L_s, extra)

    def brass(m, n, ch):
        f = hz(m); s = saw(f * (1.003 if ch else 0.997), n) + saw(f, n)
        sw = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi * 2, n))
        return (lp(s, 500) * (1 - sw) + lp(s, 1800) * sw) / 2
    pads = pad_layer(T, chords, seg, brass, 0.12, 3.0)
    ost = np.zeros((2, T))
    for k in range(int((L_s + extra - 1) / step)):
        at = k * step; ci = int(at // seg) % len(prog)
        root = prog[ci][0] - 12
        m = root + [0, 0, 12, 0, 7, 0, 12, 10][k % 8]
        n = int(step * 0.95 * SR); t = np.arange(n) / SR
        x = lp(saw(hz(m), n) + saw(hz(m) * 1.01, n), 700 + 400 * (k % 4 == 0)) * np.exp(-t * 6) * 0.11
        _put(ost, x, at, 0.45 + 0.1 * (k % 2))
    drums = np.zeros((2, T))
    for k in range(int((L_s + extra - 1) / (step * 2))):
        at = k * step * 2
        if k % 4 in (0, 3) or (k % 8 == 6):
            _put(drums, _kick(58, 0.6, 0.45), at)
        if k % 4 == 2:
            n = int(0.35 * SR); t = np.arange(n) / SR
            sn = bp(rng.standard_normal(n), 300, 2500) * np.exp(-t * 14) * 0.25 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 20) * 0.2
            _put(drums, sn, at, 0.55)
        if k % 2 == 1:
            n = int(0.08 * SR); hh = hp(rng.standard_normal(n), 6000) * np.exp(-np.arange(n) / SR * 60) * 0.05
            _put(drums, hh, at + step, 0.7)
    lead = np.zeros((2, T))
    line = [69, 72, 71, 67, 69, 64]
    for i, at in enumerate(np.arange(seg * 2, L_s - 10, seg * 2)):
        for j, m in enumerate(line):
            n = int(step * 3.6 * SR)
            x = lp(saw(hz(m), n) + saw(hz(m) * 1.004, n), 1600) * env_adsr(n, 0.15, 0.6) * 0.06
            _put(lead, x, at + j * step * 4, 0.5)
    music = reverb(pads + ost + lead, 3.5, 0.35, 4000, 12)
    return master(loop_seam(music + drums, L, 4.0))


def hall_open(L_s=120):
    """The Explorer's Lodge: wide open pads, a breathy flute-like melody and birdsong"""
    extra = 12; L = int(L_s * SR); T = int((L_s + extra) * SR)
    seg = 15.0
    prog = [[48, 55, 60, 64, 67], [53, 60, 64, 69, 72], [45, 52, 60, 64, 71], [55, 62, 67, 71, 74]]
    chords = _chords(prog, seg, L_s, extra)

    def open_pad(m, n, ch):
        f = hz(m); s = tri(f * (1.002 if ch else 0.998), n) + 0.5 * saw(f, n)
        return lp(s, 1500) / 1.5
    pads = pad_layer(T, chords, seg, open_pad, 0.13, 5.0)
    flute = np.zeros((2, T))
    scale = [72, 74, 76, 79, 81, 84]
    t0 = 6.0; last = 2
    while t0 < L_s + extra - 8:
        for k in range(int(rng.integers(3, 6))):
            last = int(np.clip(last + rng.integers(-2, 3), 0, len(scale) - 1))
            dur = rng.choice([0.8, 1.2, 1.8])
            n = int((dur + 0.6) * SR); t = np.arange(n) / SR
            f = hz(scale[last]) * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.4))
            x = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.15 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env_adsr(n, 0.12, 0.5)
            x += bp(rng.standard_normal(n), 1500, 4000) * env_adsr(n, 0.05, 0.3) * 0.08
            _put(flute, x * 0.09, t0, 0.55)
            t0 += dur
        t0 += rng.uniform(5, 10)
    birds = np.zeros((2, T))
    for at in np.sort(rng.uniform(2, L_s, 26)):
        for k in range(int(rng.integers(2, 5))):
            n = int(0.12 * SR); t = np.arange(n) / SR
            f0 = rng.uniform(2800, 4200)
            f = f0 * (1 + 0.25 * np.sin(np.pi * t / 0.12))
            x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12) ** 2 * 0.03
            _put(birds, x, at + k * 0.16, rng.uniform(0.1, 0.9))
    breeze = np.zeros((2, T)); tt = np.arange(T) / SR
    for ch in range(2):
        breeze[ch] = bp(rng.standard_normal(T), 400, 1600) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 17 + ch)) ** 2 * 0.05
    music = reverb(pads + flute, 5.0, 0.45, 5500, 13)
    return master(loop_seam(music + delay(birds, 0.3, 0.3, 0.3) + breeze, L, 6.0))


def hall_cozy(L_s=110):
    """The Kettle Tea House: a soft electric piano with warm jazzy chords, brushes, rain-free vinyl crackle"""
    extra = 10; L = int(L_s * SR); T = int((L_s + extra) * SR)
    bpm = 72; beat = 60 / bpm
    prog = [[53, 57, 60, 64, 67], [50, 53, 57, 60, 64], [55, 58, 62, 65, 69], [48, 52, 55, 59, 62]]   # Fmaj9, Dm9, Gm9, Cmaj7(9)
    bar = beat * 4
    keys = np.zeros((2, T))

    def ep(f, dur):
        n = int(dur * SR); t = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3) + 0.08 * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t * 12)
        return s * np.exp(-t * 1.1) * np.minimum(1, t / 0.004) * (1 + 0.12 * np.sin(2 * np.pi * 4.5 * t))
    nb = int((L_s + extra - 2) / bar)
    for k in range(nb):
        ch = prog[k % 4]; at = k * bar
        for j, m in enumerate(ch):
            _put(keys, ep(hz(m), bar * 1.2) * 0.05, at + j * 0.02 + (beat * 2.5 if k % 2 else 0) * 0, 0.35 + j * 0.07)
            if k % 2 == 1:
                _put(keys, ep(hz(m), beat * 1.5) * 0.03, at + beat * 2.5 + j * 0.015, 0.4 + j * 0.05)
        bass = prog[k % 4][0] - 12
        for b_, off in ((bass, 0), (bass + 7, beat * 2)):
            n = int(beat * 1.8 * SR); t = np.arange(n) / SR
            _put(keys, np.sin(2 * np.pi * hz(b_) * t) * np.exp(-t * 1.5) * np.minimum(1, t / 0.01) * 0.075, at + off, 0.5)
    mel = np.zeros((2, T))
    scale = [72, 74, 76, 77, 79, 81, 84]
    for k in range(nb):
        if k % 4 in (1, 2):
            last = int(rng.integers(1, 5))
            for j in range(4):
                if rng.random() < 0.75:
                    last = int(np.clip(last + rng.integers(-2, 3), 0, len(scale) - 1))
                    _put(mel, ep(hz(scale[last]), beat * 1.6) * 0.04, k * bar + j * beat + rng.choice([0, beat / 2]), 0.6)
    brush = np.zeros((2, T))
    for k in range(int((L_s + extra - 1) / (beat / 2))):
        n = int(0.18 * SR); t = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 2500, 8000) * np.exp(-t * (18 if k % 2 else 10)) * (0.035 if k % 4 == 2 else 0.018)
        _put(brush, x, k * beat / 2, 0.6)
        if k % 4 == 0:
            _put(brush, _kick(60, 0.3, 0.16), k * beat / 2)
    crackle = np.zeros((2, T))
    for ch in range(2):
        c = np.zeros(T); idx = rng.integers(0, T, int(L_s * 30)); c[idx] = rng.uniform(-1, 1, len(idx))
        crackle[ch] = hp(c, 1500) * 0.06 + lp(rng.standard_normal(T), 4000) * 0.004
    music = reverb(keys + mel, 2.8, 0.3, 5000, 14)
    return master(loop_seam(music + brush + crackle, L, 4.0))


def hall_puzzle(L_s=104):
    """The Clockwork Observatory: a ticking clock, interlocking music-box patterns and soft glassy pads"""
    extra = 10; L = int(L_s * SR); T = int((L_s + extra) * SR)
    bpm = 84; step = 60 / bpm / 2
    prog = [[50, 57, 62, 66, 69], [47, 54, 59, 62, 66], [43, 50, 55, 59, 62], [45, 52, 57, 61, 64]]
    seg = step * 32
    chords = _chords(prog, seg, L_s, extra)

    def glass(m, n, ch):
        f = hz(m + 12); return lp(tri(f * (1.003 if ch else 0.997), n), 2500)
    pads = pad_layer(T, chords, seg, glass, 0.05, 3.0)
    arp = np.zeros((2, T))
    pat_a = [0, 2, 4, 2, 3, 1, 4, 3]
    pat_b = [4, 3, 1, 2, 0, 1, 3, 2, 4, 0, 2, 1]
    for k in range(int((L_s + extra - 2) / step)):
        at = k * step; ci = int(at // seg) % len(prog)
        notes = prog[ci]
        _put(arp, _pluck(hz(notes[pat_a[k % 8]] + 12), 1.0, 0.3, 5.0) * 0.06, at, 0.3)
        if k % 3 == 0:   # a second pattern in threes, so the two lock together differently each bar
            _put(arp, bell(hz(notes[pat_b[(k // 3) % 12]] + 24), 2.0, 0.8) * 0.03, at + step * 0.5, 0.75)
    tick = np.zeros((2, T))
    for k in range(int((L_s + extra - 1) / (step * 2))):
        n = int(0.03 * SR); t = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 3000 if k % 2 else 2200, 7000) * np.exp(-t * 300) * 0.12
        _put(tick, x, k * step * 2, 0.4 if k % 2 else 0.6)
    bass = np.zeros((2, T))
    for i, (start, notes) in enumerate(chords):
        n = int(seg * SR); t = np.arange(n) / SR
        _put(bass, np.sin(2 * np.pi * hz(notes[0] - 12) * t) * env_adsr(n, 1.5, 2.0) * 0.15, start, 0.5)
    music = reverb(pads + arp + bass, 4.5, 0.45, 6000, 15)
    return master(loop_seam(music + tick, L, 4.0))


def hall_platformer(L_s=96):
    """The Sky Gym: bright, bouncy and calm: a plucky major arpeggio, a round bass, a soft beat and chimes"""
    extra = 8; L = int(L_s * SR); T = int((L_s + extra) * SR)
    bpm = 108; step = 60 / bpm / 2
    prog = [[48, 55, 60, 64, 67], [45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [43, 50, 55, 59, 62]]
    seg = step * 16
    chords = _chords(prog, seg, L_s, extra)

    def soft(m, n, ch):
        f = hz(m); return lp(saw(f * (1.003 if ch else 0.997), n) + saw(f, n), 1400) / 2
    pads = pad_layer(T, chords, seg, soft, 0.06, 1.5)
    arp = np.zeros((2, T)); bass = np.zeros((2, T)); drums = np.zeros((2, T))
    pat = [0, 2, 3, 4, 3, 2, 4, 1]
    for k in range(int((L_s + extra - 2) / step)):
        at = k * step; ci = int(at // seg) % len(prog); notes = prog[ci]
        _put(arp, _pluck(hz(notes[pat[k % 8]] + 12), 0.6, 0.6, 7.0) * 0.07, at, 0.35 if k % 2 else 0.65)
        if k % 4 in (0, 3):
            n = int(step * 1.6 * SR); t = np.arange(n) / SR
            b_ = notes[0] - 12 + (7 if k % 8 == 3 else 0)
            x = np.sin(2 * np.pi * hz(b_) * t) * (1 + 0.3 * np.sin(2 * np.pi * hz(b_) * 2 * t)) * np.exp(-t * 5) * np.minimum(1, t / 0.005) * 0.2
            _put(bass, x, at)
        if k % 4 == 0:
            _put(drums, _kick(62, 0.35, 0.32), at)
        if k % 4 == 2:
            n = int(0.2 * SR); t = np.arange(n) / SR
            _put(drums, bp(rng.standard_normal(n), 1000, 5000) * np.exp(-t * 22) * 0.12, at, 0.55)
        n = int(0.05 * SR)
        _put(drums, hp(rng.standard_normal(n), 7000) * np.exp(-np.arange(n) / SR * 80) * (0.035 if k % 2 else 0.02), at, 0.7)
    chimes = np.zeros((2, T))
    for at in np.arange(seg, L_s, seg * 2):
        for j, m in enumerate([79, 84, 88, 91]):
            _put(chimes, bell(hz(m), 2.5, 1.0) * 0.05, at + j * step, 0.3 + j * 0.15)
    music = reverb(pads + arp + bass + chimes, 2.5, 0.3, 6500, 16)
    return master(loop_seam(music + drums, L, 3.0))


def hall_shop(L_s=100):
    """The Star Shop: a bright, bouncy shop tune: electric piano chords, a walking bass, shaker and a glockenspiel melody"""
    extra = 10; L = int(L_s * SR); T = int((L_s + extra) * SR)
    bpm = 96; beat = 60 / bpm; bar = beat * 4
    prog = [[60, 64, 67, 71, 74], [57, 60, 64, 67, 71], [62, 65, 69, 72, 76], [55, 59, 62, 65, 69]]   # Cmaj9, Am9, Dm9, G9
    keys = np.zeros((2, T)); bass = np.zeros((2, T)); drums = np.zeros((2, T)); glock = np.zeros((2, T))

    def ep(f, dur):
        n = int(dur * SR); t = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4) + 0.1 * np.sin(2 * np.pi * f * 5 * t) * np.exp(-t * 14)
        return s * np.exp(-t * 2.2) * np.minimum(1, t / 0.003) * (1 + 0.1 * np.sin(2 * np.pi * 5 * t))
    nb = int((L_s + extra - 2) / bar)
    for k in range(nb):
        ch = prog[k % 4]; at = k * bar
        for hit in (0.0, 1.5, 2.5, 3.5) if k % 2 else (0.0, 1.0, 2.5, 3.0):
            for j, m in enumerate(ch[1:]):
                _put(keys, ep(hz(m), beat * 0.9) * 0.032, at + hit * beat + j * 0.01, 0.3 + j * 0.1)
        root = ch[0] - 24
        walk = [root, root + 7, root + 12, root + 10] if k % 2 else [root, root + 4, root + 7, root + 9]
        for j, m in enumerate(walk):
            n = int(beat * 0.95 * SR); t = np.arange(n) / SR
            x = (np.sin(2 * np.pi * hz(m) * t) + 0.2 * np.sin(2 * np.pi * hz(m) * 2 * t)) * np.exp(-t * 2.5) * np.minimum(1, t / 0.008)
            _put(bass, x * 0.09, at + j * beat, 0.5)
        for j in range(8):
            n = int(0.09 * SR); t = np.arange(n) / SR
            x = bp(rng.standard_normal(n), 5000, 11000) * np.exp(-t * 45) * (0.03 if j % 2 else 0.018)
            _put(drums, x, at + j * beat / 2, 0.65)
        for j in (0, 2):
            _put(drums, _kick(58, 0.35, 0.18), at + j * beat)
        n = int(0.2 * SR); t = np.arange(n) / SR
        _put(drums, bp(rng.standard_normal(n), 1200, 5000) * np.exp(-t * 22) * 0.05, at + beat, 0.45)
        _put(drums, bp(rng.standard_normal(n), 1200, 5000) * np.exp(-t * 22) * 0.05, at + 3 * beat, 0.45)
    scale = [76, 79, 81, 83, 84, 86, 88, 91]
    motif = [0, 2, 4, 3, 2, 4, 6, 5]
    for k in range(nb):
        if k % 4 in (0, 1, 2) and k > 1:
            shift = [0, 1, -1, 0][k % 4]
            for j, d in enumerate(motif):
                if (j + k) % 3 == 2 and rng.random() < 0.5:
                    continue
                m = scale[int(np.clip(d + shift, 0, len(scale) - 1))]
                _put(glock, bell(hz(m), 1.4, 1.2) * 0.04, k * bar + j * beat / 2, 0.35 + 0.3 * (j % 2))
    sparkle = np.zeros((2, T))
    for at in np.arange(0, L_s, bar * 2):
        for j, m in enumerate([96, 100, 103, 107]):
            _put(sparkle, bell(hz(m), 1.2, 0.8) * 0.012, at + bar * 1.75 + j * 0.06, 0.2 + j * 0.2)
    music = reverb(keys + glock + sparkle, 2.2, 0.28, 6500, 21)
    return master(loop_seam(music + bass + drums, L, 3.0))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    for sub, name, fn in (('cabin', '01 Archive Rain', archive_rain), ('cabin', '02 Snow District', snow_district),
                          ('space', '01 Orbit Drift', orbit_drift), ('space', '02 Starlight Harbor', starlight_harbor),
                          ('horror', '01 Dust Sheets', hall_horror), ('pvp', '01 Duel at Dusk', hall_pvp),
                          ('open', '01 Map of the Hills', hall_open), ('cozy', '01 Steam and Saucers', hall_cozy),
                          ('puzzle', '01 Gears in Bloom', hall_puzzle), ('platformer', '01 Coin Garden', hall_platformer),
                          ('shop', '01 Window Shopping', hall_shop)):
        if len(sys.argv) > 2 and sub not in sys.argv[2:]:
            continue
        os.makedirs(os.path.join(out, sub), exist_ok=True)
        x = fn()
        rms = np.sqrt((x ** 2).mean())
        x = x * min(1.0, 10 ** (-14.5 / 20) / rms)   # keep every piece at about the same loudness
        write_ogg(x, os.path.join(out, sub, name + '.ogg'))
        print(name, x.shape[1] / SR, 's')
