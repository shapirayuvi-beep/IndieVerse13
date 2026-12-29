"""Gloved hands and sleeves as you see your own. Run inside a set's script (it uses glove, cuff, sleeve and trim from there)."""
from mathutils import Vector as V3
def arm(a, b, r=.045):
    """a sleeve from wrist a back to b, wider toward the elbow, with a leather cuff that is laced"""
    a, b = V3(a), V3(b); d = (b - a).normalized(); m = lambda t: tuple(a + (b - a) * t); L = (b - a).length
    P = [tube([m(.12), m(.3), m(.6), m(1.0)], [r * 1.12, r * 1.3, r * 1.55, r * 1.75], sleeve, sides=18, rough=.004), tube([m(-.02), m(.05), m(.2), m(.36)], [r * .98, r * 1.1, r * 1.22, r * 1.42], cuff, sides=18, rough=.002)]
    for t in (.02, .34): P.append(tube([m(t - .012 / L), m(t + .012 / L)], [r * (1.12 if t < .1 else 1.5)] * 2, trim, sides=18))
    return P
def fist(c, ax, back, r=.045, thumb=1):
    """a gloved hand closed round a stick: c its middle, ax the way of the stick, back the way to the wrist"""
    c, ax, back = V3(c), V3(ax).normalized(), V3(back).normalized(); out = ax.cross(back).normalized() * thumb; P = [ball((r * .82, r * .95, r * .82), glove, at(*(c + back * r * .75)), 1, 18)]
    for i in range(4):
        o = c + ax * r * (.72 - .48 * i); P.append(ball((r * .4, r * .4, r * .34), glove, at(*(o - back * r * .25 + out * r * .5)), 2 + i, 12)); P.append(ball((r * .36, r * .36, r * .32), glove, at(*(o - back * r * .62)), 8 + i, 12)); P.append(ball((r * .36, r * .38, r * .32), glove, at(*(o - back * r * .35 - out * r * .5)), 14 + i, 12))
    P += [ball((r * .36, r * .36, r * .5), glove, at(*(c + ax * r * 1.0 - out * r * .35 + back * r * .1)), 20, 12), ball((r * .3, r * .3, r * .34), glove, at(*(c + ax * r * 1.15 - out * r * .62 - back * r * .25)), 21, 12)]
    return [fuse(P, .0055, glove, smooth=3)]
