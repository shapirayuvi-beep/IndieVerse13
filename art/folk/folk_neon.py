"""People of the neon street, each from another kind of computer game. The player: a round helmet whose face is a screen with eyes of pixels, an arcade stick on top,
a quilted jacket and a cartridge on the back. A knight made of cubes, whose plume comes apart into single pixels. Pieces with tint 3 shine by themselves."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import neonwear
from dressed import *
reset(); small(); neonwear.paints(); from neonwear import *
F = Folk('folk_neon', 'biped')
# ---- the player's head
helm = [F.add('helm', soft_ball(white), 'head', 1300, share=1.5), F.add('visor', join([screen(.134, .083, 1.285), rim(.137, .086, 1.285, .0065, graph)]), 'head', 620, share=1.2)]
eye = [(i, k) for i in (0, 1) for k in (0, 1, 2)]
face = [F.add('face', join([pixels(eye, S, -.0665, 1.273, cyan), pixels(eye, S, .048, 1.273, cyan), pixels([(-1.5, 1), (-.5, 0), (.5, 0), (1.5, 1)], S * .72, 0, 1.232, cyan), pixels([(0, 0), (1, 0)], S * .8, -.098, 1.245, pink), pixels([(0, 0), (1, 0)], S * .8, .083, 1.245, pink)]), 'head', 330, 3, share=.6)]
def phones():
    P = [tube([(sin(a) * .187, .01, 1.285 + cos(a) * .172) for a in np.linspace(-1.45, 1.45, 34)], .0135, graph, sides=10, square=.4)]
    for s in (-1, 1): P += [lathe([(.052, 0), (.066, .008), (.07, .022), (.066, .04), (.05, .05), (.03, .053)], A, at(s * .158, .008, 1.275, ry=s * 90), sides=34), lathe([(.071, .018), (.074, .024), (.071, .03)], graph, at(s * .158, .008, 1.275, ry=s * 90), sides=34)]
    return P
ph = [F.add('phones', join(phones()), 'head', 760, 1), F.add('rings', join([tube([(s * .2105, .008 + cos(a) * .036, 1.275 + sin(a) * .036) for a in [k / 24 * tau for k in range(25)]], .0055, pink, sides=6) for s in (-1, 1)]), 'head', 220, 3, share=.5)]
stick = [F.add('stick', join([lathe([(.05, 0), (.052, .008), (.04, .018), (.018, .026), (.014, .03)], graph, at(0, .0, 1.43), sides=30), tube([(0, 0, 1.45), (.006, .004, 1.505)], .0085, graph, sides=10), ball((.03, .03, .03), red, at(.008, .005, 1.525), seg=22)]), 'head', 300)]
F.figure('player', helm + face + ph + stick + clothes(F))
# ---- a knight of cubes
steelv = [iron(n, c, h, '#6a6480', bump=.0006, rusty=.04, metal=.3).m for n, c, h in (('st0', '#a9b1d0', '#dfe4f6'), ('st1', '#bcc4e0', '#eef1ff'), ('st2', '#969ec0', '#cdd4ec'))]; gold = iron('goldv', '#e2ab4a', '#ffe19a', '#8a5a2a', rusty=.1, metal=.6).m
pick_ = lambda i, j, k: steelv[(i * 5 + j * 3 + k * 7) % 3]
def helmcut(i, j, k):
    edge = (i in (0, 6)) + (j in (0, 6)) + (k == 6)
    if edge >= 2 and (k == 6 or (i in (0, 6) and j in (0, 6))): return False
    if j == 0 and k == 3 and 1 <= i <= 5: return rubber
    if k == 5 and edge: return gold
    if i == 3 and k == 6: return gold
    return True
kh = [cubes(F, 'khelm', hull(7, 7, 7, (0, .0, 1.145), helmcut, pick_), 'head', share=1.2), cubes(F, 'kneck', hull(5, 5, 2, (0, .0, 1.06), lambda i, j, k: True, lambda *a: rubber, .044), 'neck', size=.044)]
kface = [F.add('kface', join([slab((V * .8, .014, V * .8), amber, at(s * V * 1.05, -V * 3 - .021, 1.145 + V * 3), cuts=(0, 0, 0), edge=.002, rough=0, segs=1) for s in (-1, 1)]), 'head', 60, 3, share=.6)]
plume = [(0, y, z, pink) for y, z in ((-.03, 1.49), (.02, 1.505), (.07, 1.5), (.02, 1.553), (.07, 1.55), (.12, 1.535), (.12, 1.485), (.17, 1.51), (.17, 1.455), (.215, 1.47), (.215, 1.415), (.255, 1.42))]
kpl = [cubes(F, 'kplume', plume, 'head', 3, .046, .7), cubes(F, 'kbits', [(.0, .3, 1.40, pink), (.012, .325, 1.33, pink), (-.01, .3, 1.27, pink)], 'head', 3, .026, .5)]
gamb = F.add('gamb', shell([(.38, .222, .206, 0), (.42, .218, .202, 0), (.54, .192, .178, 0), (.64, .176, .162, 0), (.78, .176, .16, -.004), (.92, .166, .14, -.002), (1.02, .13, .11, 0), (1.08, .1, .096, .004)], A, .01, 11, gather=.64, seed=3, wall=.02), 'coat', 800, 1)
def chestcut(i, j, k):
    if (i in (0, 7)) and (j in (0, 6)): return False
    if k == 0 and i in (0, 7): return False
    if False and (i - 3.5, k - 3) in [(a * .5, b) for a, b in ((-3, 1), (-1, 1), (1, 1), (3, 1), (-3, 0), (-1, 0), (1, 0), (3, 0), (-1, -1), (1, -1))]: return B
    return True
kc = [cubes(F, 'kchest', hull(8, 7, 7, (0, -.002, .69), chestcut, pick_), 'chest', share=1.0)]
kheart = [F.add('kheart', pixels(HEART, .034, 0, .86, pink, lambda x, z, off: -.002 - .0485 * 3.5 - .002 - off, .002), 'chest', 140, 3, share=.6)]
kb = belt(F, 'kbelt', leather('kstrap', '#5b3d4d').m, gold, .655, .185, .172, -.002, .045)
def pad(s): return [(s * (.172 + .05 * i), (j - 1.5) * .05, 1.085 - .05 * k - .022 * i, gold if (k == 2 and i == 2) else steelv[(i + j + k) % 3]) for i in range(3) for j in range(4) for k in range(3) if not (i == 2 and k == 0) and not (i == 0 and k == 2) and not (i == 1 and j in (1, 2) and k > 0)]
kp = [cubes(F, 'kpad' + q, pad(s), 'upper' + q) for q, s in (('L', 1), ('R', -1))]; ks = arms(F, 'ksleeve', A, 1, r=(.068, .058, .05))
def arm(s): return [(s * (.296 + (i - 1) * .051), -.02 + (j - 1) * .051, .752 - .05 * k, gold if k == 0 and i == 2 and j == 1 else steelv[(i + 2 * j + k) % 3]) for i in range(3) for j in range(3) for k in range(3) if not (i == 1 and j == 1)]
ka = [cubes(F, 'kfore' + q, arm(s), 'fore' + q, size=.05) for q, s in (('L', 1), ('R', -1))]
def shin(s): return [(s * .112 + (i - 1) * .051, (j - 1) * .051, .30 - .05 * k, gold if k == 0 and j == 0 and i == 1 else steelv[(i + j + 2 * k) % 3]) for i in range(3) for j in range(3) for k in range(4) if not (i == 1 and j == 1)]
def foot(s): return [(s * .116 + (i - 1) * .05, .035 - j * .05, .035 + .05 * k, steelv[(i * 2 + j + k) % 3]) for i in range(3) for j in range(5) for k in range(2) if not (k == 1 and j > 2) and not (j == 4 and i != 1)]
kl = [cubes(F, 'kshin' + q, shin(s), 'shin' + q, size=.048) for q, s in (('L', 1), ('R', -1))] + [cubes(F, 'kfoot' + q, foot(s), 'foot' + q, size=.05) for q, s in (('L', 1), ('R', -1))]; kt = legs(F, 'khose', ink, 0, cuff=False, r=(.088, .06, .046))
F.figure('knight', kh + kface + kpl + [gamb] + kc + kheart + kb + kp + ks + ka + ['gloveL', 'gloveR'] + kl + kt)
F.done(1024, dist=.95)
