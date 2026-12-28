"""Lumen's great landmark: seven crystals up to 22 m high that broke through the slate from below. They push the thin sheets of stone aside; between their feet stand smaller ones,
broken points lie about, and light leaks out of the cracks."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from crystal import *
from inside import glows
reset(); RAD = 30.0; R = random.Random(41); rn = np.random.default_rng(41); cm = crystalpaint().m; sl = slate(); K, G = [], []; plainm = bpy.data.materials.new('plain'); g_ = lambda x, y: ground(x, y, RAD) - .05
SP = [(.9, .5, 22.0, .04, .4), (-2.2, .8, 16.5, .17, 2.9), (3.3, -.6, 14.5, .22, 6.0), (-.6, -2.4, 11.5, .24, 4.5), (1.2, 3.1, 12.5, .2, 1.3), (-3.9, -1.8, 8.5, .38, 3.6), (4.6, 2.0, 8.0, .42, .5)]
for i, (x, y, h, lean, a) in enumerate(SP):
    M = Matrix.Translation((x, y, g_(x, y) - .6)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(lean, 4, 'Y'); r = .55 + h * .055; K.append(spire(h, r, cm, M, 60 + i, broken=i == 5, dark=.05))
    for j in range(3 if h > 11 else 2): b = j * 2.2 + i; k = R.uniform(.30, .62); K.append(spire(h * k, r * .46, cm, M @ Matrix.Translation((math.cos(b) * r * .86, math.sin(b) * r * .86, 0)) @ Matrix.Rotation(b, 4, 'Z') @ Matrix.Rotation(R.uniform(.02, .10), 4, 'Y'), 90 + i * 5 + j, broken=j == 2))      # crystals that grew along the big one
for i in range(26):
    a = i / 26 * math.tau + R.uniform(-.15, .15); r = R.uniform(4.2, 6.9); h = R.uniform(1.0, 4.0) * (1 if r < 6 else .6); x, y = r * math.cos(a), r * math.sin(a); K.append(spire(h, .10 + h * .085, cm, Matrix.Translation((x, y, g_(x, y) - .25)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(R.uniform(.15, .65), 4, 'Y'), 200 + i, broken=i % 6 == 3))
for x, y, h, rz in ((7.6, -2.2, 2.6, 30), (-7.4, 2.4, 1.9, 140), (2.0, -7.8, 1.5, 200)): K.append(spire(h, .34, cm, Matrix.Translation((x, y, g_(x, y) + .20)) @ at(rz=rz, ry=0) @ at(ry=84), 300 + int(h * 9), broken=True))
PL = []
for i in range(74):
    a = i * 2.39996; t = (i + .5) / 74; r = 3.6 + 4.8 * t; x, y = r * math.cos(a), r * math.sin(a); up = 1.05 * (1 - t) ** .8 + rn.uniform(-.08, .12); s = rn.uniform(.8, 1.5) * (1.25 - .55 * t); PL.append((np.array([x, y, g_(x, y) + .75 * (1 - t) * s + .05]), np.array([s * .95, s * 1.15, rn.uniform(.07, .14)]), np.array((Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(-up * .95, 3, 'Y') @ Matrix.Rotation(rn.uniform(-.25, .25), 3, 'X') @ Matrix.Rotation(rn.uniform(0, 3), 3, 'Z')))))
def bed(P): x, y, z = P.T; r = np.hypot(x, y); h = z - ground(x, y, RAD) + .05; lay = np.floor(h / .16); base = np.maximum((h - 1.15 * np.exp(-(r / 4.8) ** 2) - .05 - .25 * fb(P * (1, 1, .3), .5, 3, 4)) * .8, r - 7.6 - .6 * fb(P * (1, 1, 0), .5, 2, 3)); base = np.maximum(base, -h - 1.0); return np.minimum(base, sheets(P, PL))
c = Clay(bed, (-9.8, -9.8, -3.2), (9.8, 9.8, 4.0), .13 if FAST else .075); V = c.V.copy(); c.push(fb(V, 1.6, 4, 6) * .03 + fb(V * (1, 1, 6), .9, 3, 2) * .02); sh = c.shade(14); N = c.nrm(); hh = V[:, 2] - ground(V[:, 0], V[:, 1], RAD); h = c.done(sl.m, 2, moss=np.clip(N[:, 2] - .7, 0, 1) * .6 + np.clip((.10 - hh) * 3, 0, .7), deep=np.clip(sh * 8, -1, 1)); tick('slate')
for i in range(13):                                                                  # light in the cracks
    a = i / 13 * math.tau + .2; pts = [(math.cos(a + .08 * math.sin(j * 2 + i)) * q, math.sin(a + .08 * math.sin(j * 2 + i)) * q) for j, q in enumerate(np.linspace(2.6, R.uniform(4.6, 6.4), 6))]; G.append((tube([(x, y, g_(x, y) + 1.12 * math.exp(-(math.hypot(x, y) / 4.8) ** 2) + .12) for x, y in pts], [.10, .09, .075, .06, .04, .01], plainm, sides=5), '#5fb8c8', '#b8f4f0'))
print('dense', tri_count(h), 'kept', sum(tri_count(k) for k in K))
finish_landmark('lumen_crown', h, 15000, 26, dict(near=40), weight=lambda q: 1.4 if q.z < 5 else .8, parts=dict(glow=glows(G) if not os.environ.get('ART_LOOK') else None), keep=K, reach=.16)
