"""The sounds of Hollow Town and Prism City (stage C3), made here from sine waves and noise with the tools of make_town_sfx.py; nothing recorded or downloaded.

    py -3.13 tools/make_city_sfx.py          writes assets/sfx/loc_*.ogg and a few short sounds"""
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_town_sfx as M
from make_town_sfx import L, SR, T, bell, knock, math, noise, put, swell, t

R = np.random.default_rng(77); made = {}; quiet = lambda: np.zeros(len(T))
hum = lambda f, a, seed: np.sin(math.tau * round(f * L) / L * T) * a * swell(4, seed, .3)


def voice(f, d, seed, wob=5.2):
    """somebody far off, no words"""
    q = t(d); return sum(np.sin(math.tau * f * k * q + 2 * np.sin(math.tau * 4 * q)) / k for k in (1, 2, 3, 4)) * np.sin(math.pi * q / d) ** 2 * (.6 + .4 * np.sin(math.tau * wob * q + seed))


def whisper(d, seed): q = t(d); return noise(1800, 6500, seed, d) * np.sin(math.pi * q / d) * (.35 + .65 * np.abs(np.sin(math.tau * (3.1 + seed % 3) * q)))


def owl(f=370):
    out = np.zeros(int(SR * 1.7))
    for a, d in ((0, .28), (.42, .18), (.68, .75)): q = t(d); i = int(a * SR); out[i:i + len(q)] += np.sin(math.tau * (f * q + 9 * np.sin(math.tau * 5 * q) / 5)) * np.sin(math.pi * q / d) ** 1.4
    return out


def raven(f, seed): q = t(.34); r = np.random.default_rng(seed); return np.tanh(2.2 * sum(np.sin(math.tau * f * k * q + r.uniform(0, 6)) / k ** .7 for k in range(1, 9)) * (.6 + .4 * np.sin(math.tau * 62 * q))) * np.sin(math.pi * q / .34) ** .8


drop = lambda f: np.sin(math.tau * (f * t(.16) + 1500 * t(.16) ** 2)) * np.exp(-t(.16) * 26)
# ------------------------------------------------ Hollow Town
x = noise(140, 650, 1) * .20
for i in range(9): put(x, R.uniform(0, L), voice(R.uniform(140, 250), R.uniform(.4, .9), i), .035)
for a, f in ((.8, 1318), (2.9, 988), (5.1, 1175), (7.4, 880)): put(x, a, bell(f, 2.0, 2.4), .035)
made['loc_lantern'] = x
x = noise(180, 900, 2) * swell(3, 3) * .30 + noise(60, 200, 4) * swell(2, 5) * .35
for i in range(16): put(x, R.uniform(0, L), drop(R.uniform(320, 700)), R.uniform(.03, .09))
for a in (2.0, 6.7): put(x, a, bell(196, 3.0, 1.3), .05); q = t(.8); put(x, a + 1.4, np.sin(math.tau * (150 * q + 14 * np.sin(math.tau * 1.4 * q))) * np.sin(math.pi * q / .8) ** 2, .05)          # a bell in the fog, a boat that creaks
made['loc_fog'] = x
x = noise(120, 520, 6) * swell(3, 7, .3) * .42 + noise(1500, 5000, 8) * swell(5, 9, 0) ** 2 * .10
put(x, 1.2, owl(), .13); put(x, 5.8, owl(330), .07)
made['loc_graves'] = x
x = noise(130, 620, 10) * swell(4, 11, .3) * .34
for a, f in ((.9, 255), (1.35, 250), (4.6, 290), (6.9, 240), (7.35, 236), (7.8, 230)): put(x, a, raven(f, int(a * 10)), .055)
made['loc_ravens'] = x
x = noise(120, 500, 12) * .16
for i in range(60): put(x, .4 + R.uniform(0, 1.9) + (4.6 if i % 2 else 0), knock(R.uniform(700, 1500), 90, 1.0, i), R.uniform(.01, .045))          # somebody claps, behind closed doors
for i, f in enumerate((392, 466, 440, 392, 349, 392)): q = t(1.1); put(x, 2.8 + i * .95, sum(np.sin(math.tau * f * k * q + .5 * np.sin(math.tau * 5.6 * q)) / k ** 1.6 for k in (1, 2, 3, 4, 5)) * np.sin(math.pi * q / 1.1) ** .8, .030)
made['loc_stage'] = x
x = noise(100, 420, 14) * .10
for i in range(15): put(x, R.uniform(0, L), whisper(R.uniform(.5, 1.3), i + 1), R.uniform(.03, .08))
made['loc_whisper'] = x
x = hum(98, .10, 15) + hum(147, .08, 16) + hum(196, .07, 17) + hum(233, .04, 18) + noise(80, 300, 19) * swell(3, 20) * .22
for i in range(6): put(x, i * 1.5 + .5, drop(900), .04)
made['loc_choir'] = x
x = noise(60, 260, 21) * .30
for i in range(70): put(x, R.uniform(0, L), drop(R.uniform(120, 340)), R.uniform(.02, .10))
made['loc_boil'] = x
# ------------------------------------------------ Prism City
x = noise(200, 900, 30) * .08
for i in range(36):
    f = (523, 659, 784, 1047, 784, 659, 587, 880)[(i * 5) % 8] * (1 if i % 4 else .5); q = t(.11); put(x, i * .25, np.tanh(3 * np.sin(math.tau * f * q)) * np.exp(-q * 22), .030 if (i * 7) % 5 else 0)
for i in range(5): put(x, R.uniform(0, L), voice(R.uniform(170, 270), .5, i), .03)
made['loc_arcade'] = x
x = noise(50, 190, 31) * swell(3, 32, .6) * .45
for i in range(18): put(x, i * .5, knock(210 if i % 2 else 170, 32, .3, i % 4), .12); put(x, i * .5 + .25, knock(1500, 110, .3, 2), .03)
for a in (3.1, 7.6): q = t(.7); put(x, a, noise(1800, 6000, 33, .7) * np.exp(-q * 4) * np.minimum(1, q * 40), .10)
made['loc_gears'] = x
x = noise(180, 800, 34) * swell(3, 35) * .14
for i in range(40): f = R.uniform(2100, 3600); q = t(.13); put(x, R.uniform(0, L), np.sin(math.tau * f * q) * np.sin(math.pi * q / .13) ** 2 * (.5 + .5 * np.sin(math.tau * 46 * q)), R.uniform(.008, .03))
for i, f in enumerate((1047, 1568, 1319, 1760)): put(x, .7 + i * 2.2, bell(f, 1.9, 2.4), .025)
made['loc_glow'] = x
x = hum(55, .16, 36) + hum(110, .06, 37) + noise(90, 380, 38) * swell(3, 39) * .22
for i in range(13): put(x, R.uniform(0, L), drop(R.uniform(600, 1300)), R.uniform(.03, .08))
for a in (2.4, 6.2): put(x, a, knock(140, 9, .1, 3), .14)
made['loc_under'] = x
x = noise(240, 1100, 40) * swell(4, 41, .15) * .36
for i, f in enumerate((1760, 2093, 1568, 2637, 1976)): put(x, .3 + i * 1.8, bell(f, 1.5, 3), .020)
made['loc_high'] = x
x = sum(hum(f, .06, 42 + i) for i, f in enumerate((82, 123, 164, 247, 329))) + noise(300, 1500, 47) * swell(2, 48) * .05
made['loc_stars'] = x
x = noise(100, 420, 49) * .08
for i in range(24):
    f = (220, 330, 440, 554, 659, 554, 440, 330)[i % 8]; q = t(.5); put(x, i * .375, (np.sin(math.tau * f * q) + .4 * np.sin(math.tau * f * 2 * q)) * np.exp(-q * 6) * np.minimum(1, q * 90), .045)
made['loc_synth'] = x
# ------------------------------------------------ short ones
q = t(1.1); made['snort'] = noise(260, 1400, 60, 1.1) * np.sin(math.pi * np.minimum(1, q / .55)) ** 2 * (.6 + .4 * np.sin(math.tau * 27 * q)) * .8                    # the horse nobody sees
made['glasstram'] = np.concatenate([bell(1319, .18, 6), bell(1760, .18, 6), bell(2217, 1.0, 4)]) * .5
x = np.zeros(int(SR * 6.6))
for i, f in enumerate((294, 349, 440, 392, 349, 294, 330, 262, 294, 349, 440, 587, 523, 440, 349, 294)): u = t(.62); put(x, .4 * i, sum(np.sin(math.tau * f * k * u + .4 * np.sin(math.tau * 5 * u)) / k ** 1.7 for k in range(1, 6)) * np.exp(-u * 2.4) * np.minimum(1, u * 40), .22)          # a slow waltz for ghosts
for i in range(16): put(x, i * .4, knock(88 if i % 3 == 0 else 210, 22, .3, i % 3), .26 if i % 3 == 0 else .07)
made['ghostwaltz'] = x
x = np.zeros(int(SR * 6.6))
for i in range(32): f = (392, 494, 587, 784, 587, 494, 440, 554)[(i * 3) % 8] * (2 if i % 8 == 7 else 1); u = t(.3); put(x, .2 * i, np.tanh(1.6 * np.sin(math.tau * f * u)) * np.exp(-u * 11), .17)
for i in range(16): put(x, i * .4, knock(100 if i % 2 == 0 else 1900, 24 if i % 2 == 0 else 80, .4, i % 3), .28 if i % 2 == 0 else .08)
made['robotmarch'] = x

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        for n, x in made.items():
            k = max(1.0, np.abs(x).max() / .95)
            with wave.open(os.path.join(tmp, n + '.wav'), 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x / k * 32000).astype('<i2').tobytes())
        py = os.path.join(tmp, 'pack.py'); open(py, 'w').write(M.PACK); r = subprocess.run([M.BLENDER, '-b', '--python', py, '--', tmp, str(M.OUT)], capture_output=True, text=True); print(r.stderr[-400:])
    print(sum((M.OUT / (n + '.ogg')).stat().st_size for n in made) // 1024, 'KB in', len(made), 'files'); print({n: round(float(np.sqrt(np.mean(x ** 2))), 3) for n, x in made.items()})
