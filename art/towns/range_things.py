"""What a rider of the Wildlands sees of themself: a bow in the left hand, the right hand that draws the string, an arrow, and two hands on the reins.
Unlike everything else these look toward +Y, away from the eye: they hang from the camera (the reins' hands from the horse, which looks toward -Y)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
exec(compile(open(os.path.join(HERE, 'prism_district.py'), encoding='utf-8').read().split('\n# -------')[0], 'prism_district.py', 'exec'))
K = Bays('rg_', frame=None, shut=None, glass=None)
glove = clay('glove', '#7a4a2a', .75).m; cuff = clay('cuffl', '#a8713f', .7).m; sleeve = clay('sleeve', '#3f5a4c', .95).m; trim = clay('trim', '#c9a25a', .8).m; wrap = clay('wrap', '#8c3b2e', .85).m; fletch = clay('fletch', '#d8c9a4', .8).m; fletch2 = clay('fletchb', '#a8432f', .8).m; shaft = clay('shaft', '#c79a5e', .6).m; tipm = clay('tipm', '#6b6a68', .4).m
exec(compile(open(os.path.join(HERE, '..', 'lib', 'hands.py'), encoding='utf-8').read(), 'hands.py', 'exec'))
# the bow: its grip at 0, the limbs up and down, bent toward the eye
def limb_(s): return tube([(0, .012, s * .05), (0, .02, s * .16), (0, -.002, s * .32), (0, -.066, s * .48), (0, -.138, s * .60), (0, -.150, s * .66), (0, -.128, s * .70)], [.020, .021, .0185, .0155, .0125, .0105, .0085], oak, sides=12, rough=.0015)
P = [limb_(1), limb_(-1), tube([(0, .014, -.075), (0, .02, 0), (0, .014, .075)], [.0215, .0225, .0215], wrap, sides=14, rough=.002)]
P += [tube([(0, .02 - .0008 * i, s * (.085 + .009 * i)), (0, .02 - .0008 * i, s * (.090 + .009 * i))], [.0232, .0232], trim, sides=14) for s in (-1, 1) for i in range(3)] + [tube([(0, -.075, s * .495), (0, -.092, s * .52)], [.0172, .0165], wrap, sides=12) for s in (-1, 1)]
K.free('bow', P)
K.free('hand', fist((0, .014, -.005), (0, 0, 1), (-.35, -.9, -.2), .047, 1) + arm((-.03, -.055, -.02), (-.24, -.56, -.27), .036))
K.free('pull', fist((0, 0, 0), (0, 0, 1), (.42, -.85, -.22), .044, -1) + arm((.035, -.065, -.018), (.27, -.52, -.24), .034))
# an arrow: nock at 0, tip at +Y .78
P = [tube([(0, 0, 0), (0, .4, 0), (0, .74, 0)], [.0058, .0058, .0052], shaft, sides=8), lathe([(.0075, 0), (.0125, .006), (0, .055)], tipm, at(0, .725, 0, rx=-90), 1, 8), tube([(0, -.004, 0), (0, .014, 0)], [.0072, .0066], wrap, sides=8)]
for i in range(3):
    a = i * tau / 3 + pi / 2; u = V3((cos(a), 0, sin(a))); P.append(slab((.026, .13, .0022), (fletch2, fletch, fletch)[i], at(*(u * .0175 + V3((0, .095, 0))), ry=-math.degrees(a)), 4 + i, (0, 1, 0), .0008, segs=1))
K.free('arrow', P)
# two hands on the reins, in the space of the horse (it looks to -Y)
P = []
for s in (-1, 1):
    P += fist((s * .105, -.3, 1.72), (s * .25, .5, 1), (s * .3, .9, -.05), .046, s) + arm((s * .125, -.235, 1.715), (s * .34, .2, 1.72), .036)
P += [tube([(s * .10, -.31, 1.70), (s * .06, -.24, 1.64), (0, -.16, 1.64)], .009, glove, sides=8) for s in (-1, 1)]; K.free('reins', P)
K.save('town_range', 1024, reach=.05, aodist=.2, keep=2600)
