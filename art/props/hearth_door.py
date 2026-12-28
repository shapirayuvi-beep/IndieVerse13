"""An old doorway: uneven dry-laid stones, a sagging oak lintel, and a plank door somebody painted long ago and patched since."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(5); P = []
st = stone('stone', '#80838a', '#4a4d57', '#b3b3ae', mossy=False).m
oak = wood('oak', '#6a5440', '#3a2c22', '#978067').m
blue = wood('door', '#8a6743', '#4c3421', '#b08d62', paint='#3f6a6a', worn=0.62).m
new = wood('patch', '#a18a68', '#6e5b43', '#c2ad8a').m
fe = iron('iron').m
W, H = 1.5, 2.45                                                                              # the opening
for side in (-1, 1):
    z = -0.25; i = 0
    while z < H - 0.05:
        h = min(R.uniform(0.24, 0.42), H - z); w = R.uniform(0.34, 0.56); d = R.uniform(0.42, 0.52)
        P.append(slab((w, d, h - 0.018), st, at(side * (W / 2 + w / 2), R.uniform(-.03, .03), z + h / 2, ry=R.uniform(-1.6, 1.6), rz=R.uniform(-3, 3)),
                      seed=100 + i + (side > 0) * 50, cuts=(2, 2, 2), edge=0.03, rough=0.014, chips=0.07))
        z += h; i += 1
P.append(slab((2.75, 0.44, 0.34), oak, at(0.04, -0.03, H + 0.135, ry=0.8), seed=3, cuts=(9, 1, 1), edge=0.035, rough=0.014, bend=0.045, chips=0.04, grain='x'))
for k, (x, w, a) in enumerate([(-0.98, 0.5, -3), (-0.42, 0.56, 2), (0.2, 0.62, -1), (0.8, 0.52, 3)]):          # capping stones on the beam
    h = R.uniform(0.15, 0.24); P.append(slab((w, 0.46, h), st, at(x, 0.0, H + 0.31 + h / 2, ry=a), seed=200 + k, cuts=(2, 2, 1), edge=0.03, rough=0.015, chips=0.07))
P.append(slab((1.9, 0.75, 0.2), st, at(0.02, -0.2, -0.02, rz=1.5), seed=300, cuts=(4, 2, 1), edge=0.04, rough=0.016, chips=0.06))   # the step, worn by feet
x = -W / 2 + 0.02; i = 0                                                                        # boards
for w in (0.27, 0.33, 0.25, 0.35, 0.26):
    top = H - R.uniform(0.02, 0.05); bot = 0.11 + R.uniform(0, 0.035)
    P.append(slab((w - 0.012, 0.055, top - bot), new if i == 3 else blue, at(x + w / 2, R.uniform(-.007, .007), (top + bot) / 2, ry=R.uniform(-.25, .25)), seed=400 + i, cuts=(1, 0, 9), edge=0.007, rough=0.004, bend=0.008))
    x += w; i += 1
for z, a in ((0.5, 0.7), (1.98, -0.5)):                                                          # iron straps, beaten thin, with nails
    P.append(slab((1.12, 0.014, 0.085), fe, at(-0.17, -0.043, z, ry=a), seed=500 + int(z * 10), cuts=(8, 0, 1), edge=0.004, rough=0.004, grain='x'))
    P.append(tube([(-W / 2 + 0.015, -0.05, z - 0.085), (-W / 2 + 0.015, -0.05, z + 0.085)], 0.026, fe, seed=int(z * 9), sides=10))
    P.append(lathe([(0.075, 0), (0.07, 0.012), (0.02, 0.016)], fe, at(0.42, -0.036, z + (0.007 if a < 0 else -0.007), rx=90), seed=7, sides=9))
    for n in range(5):
        P.append(lathe([(0.018, 0), (0.015, 0.008), (0.005, 0.013)], fe, at(-0.62 + n * 0.225 + R.uniform(-.02, .02), -0.05, z - (n * 0.225 - 0.45) * math.radians(a), rx=90), seed=n, sides=7))
P.append(slab((1.34, 0.045, 0.16), oak, at(0.0, 0.055, 0.5), seed=520, cuts=(4, 0, 1), edge=0.008, rough=0.004, grain='x'))             # ledges and brace behind
P.append(slab((1.34, 0.045, 0.16), oak, at(0.0, 0.055, 1.98), seed=521, cuts=(4, 0, 1), edge=0.008, rough=0.004, grain='x'))
P.append(slab((0.15, 0.04, 1.72), oak, at(0.0, 0.055, 1.24, ry=36), seed=522, cuts=(1, 0, 5), edge=0.008, rough=0.004))
P.append(slab((0.34, 0.018, 0.2), new, at(-0.3, -0.04, 1.12, ry=4), seed=530, cuts=(2, 0, 1), edge=0.005, rough=0.003, grain='x'))       # a patch over a hole, four nails
for dx, dz in ((-.14, .065), (.14, .075), (-.14, -.07), (.145, -.06)):
    P.append(lathe([(0.012, 0), (0.004, 0.009)], fe, at(-0.3 + dx, -0.048, 1.12 + dz, rx=90), sides=6))
P.append(slab((0.1, 0.012, 0.22), fe, at(0.57, -0.036, 1.22), seed=540, cuts=(1, 0, 2), edge=0.004, rough=0.003))                       # ring handle on a plate
ring = [(0.57 + math.sin(a) * 0.066, -0.066 - 0.012 * (1 - math.cos(a)), 1.2 - 0.066 + math.cos(a) * 0.066) for a in [k / 18 * math.tau for k in range(19)]]
P.append(tube(ring, 0.0115, fe, seed=2, sides=7)); P.append(tube([(0.57, -0.03, 1.2), (0.57, -0.08, 1.2)], 0.018, fe, sides=8))
o = join(P); print('door triangles', tri_count(o))
unwrap(o, 66, 0.002); bake(o, 'hearth_door', 2048, aodist=0.5)
l1 = low_from(o, 4200, 'lod1'); l2 = low_from(o, 900, 'lod2')
export('hearth_door', dict(lod0=o, lod1=l1, lod2=l2), 'hearth_door'); review(o, 'hearth_door', 'hearth_door', dist=0.8)
