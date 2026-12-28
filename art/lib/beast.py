"""Four-legged animals: one skin melted from trunk, legs, neck and head, laid over the joints of moves.SHAPES."""
from dressed import *

def skin(kind, mat, trunk, legs, head, voxel, fat=(1, 1), paw=(1, 1, 1), shape=None, smooth=4):
    """trunk and head: balls; legs: radii at hip, knee, ankle"""
    s = moves.SHAPES[kind]; h, l, w = s['h'], s['l'], s['w']; P = [ball(b[0], mat, at(*b[1], *(b[2:] + (0, 0, 0))[:3]), seg=24) for b in trunk + head]
    for a, y in (('F', -l / 2), ('B', l / 2)):
        kn = .02 if a == 'F' else -.03; r = [v * (1.0 if a == 'F' else 1.12) for v in legs]
        for q in (1, -1):
            x = q * w; P.append(ball((r[0] * 1.15, r[0] * 1.75, h * (.24 if a == 'F' else .19)), mat, at(x * .8, y + (.02 if a == 'F' else -.06) * h, h * .86, rx=12 if a == 'F' else -14), seg=20)); P.append(limb([(x * .55, y, h * .92, r[0] * .6), (x * .9, y, h * .84, r[0] * .95), (x, y, h * .7, r[0] * .85), (x, y + kn * h, h * .5, r[1]), (x, y + (.0 if a == 'F' else .03 * h), h * .26, r[2]), (x, y, h * .1, r[2] * 1.05), (x, y - .01 * h, h * .03, r[2] * .9)], mat, 1, 0, sides=18, rows=20, rough=0)); P.append(ball((r[2] * 1.35 * paw[0], r[2] * 1.9 * paw[1], r[2] * 1.05 * paw[2]), mat, at(x, y - r[2] * .7, r[2] * .95 * paw[2]), seg=14))
    return fuse(P, voxel, mat, smooth=smooth, shape=shape)
def bones(kind): return ' '.join(b[0] for b in moves.RIGS[kind][0] if b[0] != 'root')
def eye2(F, n, x, y, z, r, col=None, turn=30, slit=False):
    """round wet eyes; with a colour they get a ring and a dark middle"""
    P = []
    for s in (-1, 1):
        c = V3((s * x, y, z)); d = V3((s * sin(math.radians(turn)), -cos(math.radians(turn)), 0)); P.append(ball((r, r, r * 1.05), col or dressed_eye(), at(*c), seg=16))
        if col: P.append(ball((r * (.42 if slit else .6), r * .2, r * .74), dressed_eye(), at(*(c + d * r * .86), rz=s * turn), seg=12))
        P.append(ball((r * .24,) * 3, dressed_shine(), at(*(c + d * r * .92 + V3((-r * .25, 0, r * .4)))), seg=8))
    return [F.add(n, join(P), 'head', 200, share=2.0)]
def dressed_eye(): import dressed; return dressed.EYE
def dressed_shine(): import dressed; return dressed.SHINE
def dressed_nose(): import dressed; return dressed.NOSE
