"""Everything small of the main city: what one finds, what one holds. Built by make_neon.py finds
Things that live are made of cubes that glow a little; things that somebody made are smooth. Fish and tools look along +z, wings are pieces of their own"""
import math
import numpy as np
from make_neon import Kit, rgb, tint, AMBER, CYAN, PINK, VIOLET, LIME, WHITE, CREAM, DARK, STEEL, RED, TAU

COPPER, WOOD = rgb('c4763f'), rgb('8a5a3a')


def vox(k, f, half, s, o=(0, 0, 0), along=None):
    """cubes of side s wherever f(x, y, z) gives (colour, glow). Cubes that nobody can see are left out"""
    n = [int(math.ceil(h / s)) for h in half]; got = {}
    for i in range(-n[0], n[0] + 1):
        for j in range(-n[1], n[1] + 1):
            for l in range(-n[2], n[2] + 1):
                c = f(i * s, j * s, l * s)
                if c is not None: got[i, j, l] = c
    for (i, j, l), (c, g) in got.items():
        if all((i + a, j + b, l + e) in got for a, b, e in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): continue
        k.box(o[0] + i * s, o[1] + j * s, o[2] + l * s, s * .94, s * .94, s * .94, c, 1, 0, 'voxel', (g, 0))


egg = lambda x, y, z, a, b, c: (x / a) ** 2 + (y / b) ** 2 + (z / c) ** 2


# ------------------------------------------------------------------ in the canal
def fish(k, long, tall, wide, main, belly, spots, tail, g=.7, s=.026, stripes=None):
    """head at +z, tail at -z"""
    k.on('fish')
    def f(x, y, z):
        u = (long / 2 - z) / long
        if 0 <= u <= .78:
            r = math.sin(min(1, u * 1.18 + .1) ** .75 * math.pi) ** .75 if u * 1.18 + .1 < 1 else 0; r = max(r, .2)
            if (x / (wide * r)) ** 2 + (y / (tall * r)) ** 2 <= 1:
                if y < -tall * r * .35: return belly, g * .8
                if stripes and math.sin(u * stripes) > .45: return spots, g * 1.2
                if not stripes and math.sin(u * 21 + 1) * math.cos(y * 40 + u * 9) > .45: return spots, g * 1.3
                return main, g
            if abs(x) < s * .6 and .25 < u < .62 and 0 < y < tall * r + tall * .42 * math.sin((u - .25) / .37 * math.pi): return tail, g * 1.2
        elif u <= 1.0 and abs(x) < s * .6:
            t = (u - .78) / .22
            if tall * (.12 + 1.0 * t) >= abs(y) >= tall * (.45 * max(0, t - .5) * 2): return tail, g * 1.3
        return None
    vox(k, f, (wide + s, tall * 1.6, long / 2 + s), s)
    for q in (-1, 1): k.box(q * wide * .72, tall * .22, long * .335, .035, .042, .042, DARK, .1, .008); k.glow(q * (wide * .72 + .017), tall * .26, long * .345, .008, .015, .015, WHITE, 2)


def button_minnow(k):
    fish(k, .46, .085, .06, rgb('4fc3e8'), rgb('d8f6ff'), rgb('4fc3e8'), rgb('ff8ac4'), .8, .021)
    for i in range(4):
        z = .13 - i * .066
        for q in (-1, 1): k.box(q * (.062 - .006 * i), -.005, z, .014, .034, .034, AMBER, 1, .004, 'voxel', (1.6, 0)); k.box(q * (.071 - .006 * i), -.005, z, .006, .01, .01, DARK, .5)
def slow_perch(k):
    fish(k, .56, .125, .085, rgb('6fae5a'), rgb('e6f2b0'), rgb('2f6a4a'), rgb('ffa45a'), .45, .026, 24)
    for q in (-1, 1): k.box(q * .066, .066, .188, .04, .018, .05, rgb('4a7a3e'), .9, .006)               # half asleep
def lantern_carp(k):
    fish(k, .8, .16, .12, rgb('ff8a3c'), rgb('ffe9c9'), rgb('fff4e2'), rgb('ffb25a'), .75, .032)
    k.tube([(0, .12, .2), (0, .27, .27), (0, .31, .38), (0, .27, .45)], .009, COPPER, .3, n=6, curve=14); k.soft((0, .215, .455), (.085, .1, .085), AMBER, 1, 2.2, 'glow', (3, .2), 14); k.turn((0, .262, .455), [(.036, 0), (.03, .014), (0, .02)], COPPER, .3, n=10)
def moustache_fish(k):
    fish(k, 1.0, .2, .15, rgb('4a55c8'), rgb('b9c4ff'), rgb('6f7df0'), rgb('8f6cff'), .6, .038)
    for q in (-1, 1): k.tube([(0, -.035, .455), (q * .1, -.06, .45), (q * .2, -.03, .42), (q * .25, .035, .40), (q * .215, .06, .40)], [.03, .034, .024, .013, .006], rgb('6b3f28'), .8, n=8, curve=18); k.tube([(q * .06, .12, .35), (q * .14, .135, .31)], .011, rgb('6b3f28'), .8, n=6)


# ------------------------------------------------------------------ in the air
def wings(k, shape, wide, deep, s=.02):
    for q, n in ((1, 'wing_l'), (-1, 'wing_r')): k.on(n); vox(k, lambda x, y, z: shape(x * q, z) if x * q >= s * .8 and abs(y) < s * .5 else None, (wide, 0, deep), s)
def body(k, c, long, r, dark=.4):
    k.on('body'); vox(k, lambda x, y, z: (tint(c, 1 if int((z + 9) / .035) % 2 else dark), .5) if egg(x, y, z, r, r, long / 2) < 1 else None, (r, r, long / 2), .018)
    for q in (-1, 1): k.box(q * r * .62, r * .45, long * .36, .022, .026, .026, DARK, .1, .005); k.tube([(q * .012, r * .6, long * .42), (q * .045, r + .045, long * .42 + .055)], .004, DARK, .6, n=5); k.glow(q * .045, r + .048, long * .42 + .058, .015, .015, .015, AMBER, 2)
def campfire_moth(k):
    def w(x, z):
        a = egg(x - .115, 0, z - .025, .115, 1, .085) < 1 or egg(x - .075, 0, z + .06, .075, 1, .055) < 1
        if not a: return None
        return (rgb('ffe3a0'), 2.2) if math.hypot(x - .13, z - .03) < .026 else ((rgb('8a4a2a'), .3) if math.hypot(x - .13, z - .03) < .045 else (rgb('ff9a4a'), .9 + 3 * x))
    wings(k, w, .24, .12); body(k, rgb('e8c090'), .17, .034, .7)
def blue_hour_butterfly(k):
    def w(x, z):
        up, low = egg(x - .115, 0, z - .075, .115, 1, .095), egg(x - .085, 0, z + .085, .085, 1, .08)
        if min(up, low) >= 1: return None
        return (rgb('22308a'), .35) if min(up, low) > .72 else ((rgb('fff3d0'), 2) if (int(x / .04) + int((z + 1) / .04)) % 5 == 0 else (rgb('4f7dff'), 1.1))
    wings(k, w, .24, .18); body(k, rgb('5a62c0'), .2, .026)
def polite_wasp(k):
    wings(k, lambda x, z: (rgb('d5f6ff'), .9) if egg(x - .075, 0, z + .02 - x * .2, .075, 1, .036) < 1 else None, .16, .08, .018); body(k, rgb('ffc23a'), .19, .05, .12)
    k.on('body'); k.turn((0, .05, .062), [(.05, 0), (.05, .007), (.03, .007), (.03, .046), (0, .046)], DARK, .5, n=14); k.turn((0, .058, .062), [(.0305, 0), (.032, .005), (.0305, .01)], RED, 1, 'glow', (1.5, 0), 14)
def acorn_beetle(k):
    k.on('body')
    vox(k, lambda x, y, z: None if y < 0 or egg(x, y, z, .085, .095, .11) >= 1 else ((rgb('4a2a1a'), .1) if abs(x) < .009 or z > .07 else (rgb('d98a3a'), .45 if (x * x + z * z) > .004 else .8)), (.09, .1, .12), .018)
    for q in (-1, 1):
        k.box(q * .035, .035, .108, .022, .026, .022, DARK, .1, .005); k.glow(q * .037, .042, .12, .009, .009, .005, WHITE, 2)
        for z in (-.05, .0, .05): k.tube([(q * .07, .02, z), (q * .105, .03, z * 1.2), (q * .125, 0, z * 1.35)], .006, DARK, .6, n=5)


# ------------------------------------------------------------------ under the paving stones
def fire_ring_stone(k):
    k.on('it'); vox(k, lambda x, y, z: None if egg(x, y - .085, z, .14, .09, .115) >= 1 else ((AMBER, 2.2) if abs(math.sin(x * 26 + math.cos(z * 22) * 1.6 + y * 9)) < .22 else (rgb('6a6474'), .06)), (.15, .2, .13), .024)
def probe_screw(k):
    k.on('it'); k.turn((0, 0, 0), [(0, 0), (.02, .02)] + [(r, .03 + i * .0125) for i in range(14) for r in ((.032,) if i % 2 else (.043,))] + [(.034, .21), (.066, .215), (.068, .245), (.056, .262), (0, .264)], rgb('b9c4dc'), .22, n=24)
    k.box(0, .262, 0, .1, .012, .016, DARK, .7); k.turn((0, .214, 0), [(.0665, 0), (.0695, .008), (.0665, .016)], CYAN, 1, 'glow', (2, 0), 24)
def cabin_nail(k):
    k.on('it'); k.tube([(.035, 0, 0), (.022, .08, 0), (-.006, .17, 0), (-.03, .255, 0)], [.004, .014, .017, .017], rgb('8f86a8'), .35, n=10, curve=14); k.soft((-.033, .268, 0), (.11, .034, .1), rgb('a79bc4'), .3, 2.6, n=16); k.glow(-.033, .287, 0, .03, .006, .03, AMBER, 1.6)
def root_like_you(k):
    k.on('it'); c = rgb('d9a878')
    vox(k, lambda x, y, z: (tint(c, .92 + .16 * ((int(y * 60) * 7) % 3) / 2), .12) if egg(x, y - .12, z, .06, .09, .05) < 1 or egg(x, y - .235, z, .068, .06, .058) < 1 else None, (.08, .32, .07), .02)
    for q in (-1, 1): k.tube([(q * .04, .13, 0), (q * .095, .15 + .035 * q, .01), (q * .125, .2 if q > 0 else .1, .015)], [.017, .013, .006], c, .8, n=7, curve=10); k.tube([(q * .025, .06, 0), (q * .035, .02, .005), (q * .05, -.02, .012)], [.02, .017, .007], c, .8, n=7, curve=8); k.box(q * .026, .25, .056, .017, .022, .012, DARK, .1, .004)
    k.tube([(-.022, .215, .058), (0, .206, .061), (.022, .215, .058)], .005, rgb('6b3a2b'), .7, n=5, curve=7)
    for i in range(5): a = i / 5 * TAU; k.tube([(0, .28, 0), (.03 * math.cos(a), .33, .03 * math.sin(a)), (.065 * math.cos(a), .335, .065 * math.sin(a))], [.007, .009, .003], LIME, 1, 'voxel', (1.0, 0), 6, 8)


# ------------------------------------------------------------------ what lies about
def branch(k):
    """a spark: a piece of the core that went for a walk"""
    k.on('it'); k.box(0, .16, 0, .085, .085, .085, rgb('fff0c8'), 1, 0, 'glow', (3.4, 0))
    for i, (x, y, z) in enumerate([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]): k.box(x * .068, .16 + y * .068, z * .068, .05, .05, .05, AMBER, 1, 0, 'glow', (2.2, i * .12))
    for i in range(6): a = i * 1.05; k.box(.13 * math.cos(a), .16 + .1 * math.sin(i * 2.3), .13 * math.sin(a), .02, .02, .02, rgb('ff8a3a'), 1, 0, 'glow', (2.4, i * .16))
def stone(k):
    k.on('it'); k.soft((0, .062, 0), (.2, .125, .17), rgb('8d93a8'), .75, 5.5, n=28); k.soft((.02, .124, .015), (.11, .012, .08), LIME, .9, 2.2, 'voxel', (.35, 0), 12)
def apple(k):
    k.on('it'); vox(k, lambda x, y, z: (rgb('ff5a4a') if x + y < .11 else rgb('ffb04a'), .5) if egg(x, y - .085, z, .092, .085, .092) < 1 and not (y > .145 and abs(x) < .02 and abs(z) < .02) else None, (.1, .19, .1), .024)
    k.tube([(0, .14, 0), (.012, .2, 0)], .008, WOOD, .8, n=6); k.box(.045, .195, 0, .06, .02, .03, LIME, 1, .004, 'voxel', (.9, 0))
def mushroom(k):
    k.on('it')
    for x, z, s in ((0, 0, 1), (.085, .03, .55)):
        k.tube([(x, 0, z), (x * .95, .09 * s, z)], [.036 * s, .028 * s], rgb('e6dcff'), .7, n=12); k.turn((x, .075 * s, z), [(0, 0), (.085 * s, .0), (.1 * s, .016 * s), (.088 * s, .055 * s), (.05 * s, .092 * s), (0, .104 * s)], VIOLET, .8, 'voxel', (.75, 0), 22)
        for i in range(6): a = i * 1.05 + s; r = .062 * s * (1 if i % 2 else .6); k.ball((x + r * math.cos(a), .075 * s + (.075 if i % 2 else .092) * s, z + r * math.sin(a)), .013 * s, CYAN, 1, 'glow', (2, i * .1), 8, .6)
def shell(k):
    k.on('it'); P = [(math.cos(t) * r, .05 + .012 * i / 40, math.sin(t) * r) for i in range(41) for t, r in [(i / 40 * 2.3 * TAU, .012 + .085 * (i / 40) ** 1.3)]]
    k.tube(P, [.008 + .05 * (i / 40) ** 1.2 for i in range(41)], rgb('ffd0e4'), .3, n=12); k.tube([(p[0], p[1] + .008 + .05 * (i / 40) ** 1.2, p[2]) for i, p in enumerate(P)], .005, PINK, 1, 'glow', (1.5, .2), 5)
def acorn(k):
    k.on('it'); vox(k, lambda x, y, z: (rgb('ffb566'), .7) if egg(x, y - .06, z, .045, .062, .045) < 1 and y < .08 else ((rgb('7a4a30'), .1) if egg(x, y - .085, z, .056, .035, .056) < 1 and y >= .08 else None), (.06, .13, .06), .015); k.tube([(0, .115, 0), (.008, .15, 0)], .006, WOOD, .8, n=6)
def feather(k):
    k.on('it'); k.tube([(0, .01, -.2), (.01, .03, 0), (.04, .02, .17)], [.006, .005, .002], CREAM, .5, n=6, curve=14)
    for i in range(17):
        t = i / 16; z = -.12 + t * .28; w = .052 * math.sin((t * .85 + .12) * math.pi)
        for q in (-1, 1): k.box(.01 + .1 * max(0, z) * .8 + q * (w / 2 + .004), .028 - .01 * abs(t - .4), z, w, .006, .0135, (rgb('c8b8ff') if i % 4 else rgb('6f5aa8')), 1, 0, 'voxel', (.55, 0))
def boot(k):
    k.on('it'); c = rgb('8a5030'); k.soft((0, .055, .05), (.14, .11, .27), c, .5, 2.8, n=22); k.tube([(0, .07, -.03), (0, .2, -.035), (0, .3, -.03)], [.066, .062, .07], c, .5, n=18); k.turn((0, .285, -.03), [(.07, 0), (.079, .012), (.07, .026)], AMBER, .6, n=18); k.box(0, .012, .045, .135, .026, .27, DARK, .8, .012)
    for i in range(4): k.tube([(-.035, .12 + i * .042, .048 - i * .006), (.035, .13 + i * .042, .048 - i * .006)], .006, CYAN, 1, 'glow', (1.8, i * .2), 5)
    k.tube([(.02, .29, -.03), (.03, .36, -.02), (.015, .4, -.01)], .006, LIME, .8, 'voxel', (.6, 0), 5, 8); k.soft((.015, .41, -.005), (.05, .03, .05), PINK, 1, 2, 'voxel', (1.2, 0), 10)


# ------------------------------------------------------------------ what one holds; the hand is at nought, the thing goes along +z
def grip(k, c, z0=-.24, z1=.12, r=.017): k.tube([(0, 0, z0), (0, 0, z1)], r, c, .6, n=10); k.turn((0, 0, z1), [(r, -.006), (r * 1.5, 0), (r, .012)], AMBER, .3, 'glow', (1.6, 0), 12, 2); k.ball((0, 0, z0), r * 1.35, COPPER, .3, n=10)
def rod(k):
    k.on('it'); grip(k, rgb('2f5f7a')); k.tube([(0, 0, .1), (0, .004, .8), (0, 0, 1.62)], [.013, .009, .004], rgb('3a3f63'), .25, n=8); k.tube([(0, .014, .1), (0, .014, .8), (0, .006, 1.62)], .0028, CYAN, 1, 'glow', (2.4, 0), 5)
    k.turn((0, -.05, .06), [(0, -.018), (.04, -.018), (.04, .018), (0, .018)], COPPER, .3, n=16); k.ball((0, 0, 1.62), .011, CYAN, 1, 'glow', (3, 0), 8)
def net(k):
    k.on('it'); grip(k, rgb('a8456a'), -.3, .1); k.tube([(0, 0, .08), (0, 0, .8)], .013, rgb('4a3f6b'), .3, n=8); R_, zc = .225, 1.02
    k.tube([(R_ * math.cos(a), 0, zc + R_ * math.sin(a)) for a in np.linspace(-math.pi / 2, 1.5 * math.pi, 34)], .0095, PINK, 1, 'glow', (2.2, 0), 7)
    ring = lambda t, a: (R_ * (1 - t ** 2.2 * .86) * math.cos(a) , -t * .42, zc + R_ * (1 - t ** 2.2 * .86) * math.sin(a))
    for i in range(16): a = i / 16 * TAU; k.tube([ring(t, a + t * .5) for t in np.linspace(0, 1, 9)], .0026, rgb('ffc4e4'), 1, 'glow', (1.0, i / 16), 4); k.tube([ring(t, a - t * .5) for t in np.linspace(0, 1, 9)], .0026, rgb('ffc4e4'), 1, 'glow', (1.0, i / 16), 4)
def spade(k):
    """a hook for paving stones"""
    k.on('it'); grip(k, rgb('b5662f'), -.35, .1, .019); k.tube([(0, 0, .08), (0, 0, .78)], .014, STEEL, .2, n=10); k.tube([(0, 0, .76), (0, .0, .88), (0, -.05, .955), (0, -.13, .955), (0, -.165, .885)], [.016, .017, .017, .013, .005], rgb('c9d2e8'), .15, n=10, curve=22)
    k.tube([(-.085, 0, -.35), (.085, 0, -.35)], .017, COPPER, .3, n=10)
    for z in (.3, .42, .54): k.turn((0, 0, z), [(.0145, -.012), (.019, 0), (.0145, .012)], LIME, 1, 'glow', (1.9, z), 12, 2)
def float_(k):
    k.on('it'); k.ball((0, .02, 0), .045, CREAM, .3, n=14); k.turn((0, .02, 0), [(.0455, -.012), (.049, 0), (.0455, .012)], CYAN, 1, 'glow', (2.6, 0), 18); k.tube([(0, .06, 0), (0, .115, 0)], .005, DARK, .5, n=6); k.ball((0, .12, 0), .013, PINK, 1, 'glow', (3, 0), 8)
def letter(k):
    k.on('it'); k.box(0, .02, 0, .34, .012, .234, rgb('2a4a7a'), .1, .005); k.glow(0, .0275, 0, .3, .003, .194, rgb('8fe9ff'), 1.0)
    for q in (-1, 1): k.tube([(q * .15, .031, -.095), (0, .031, .012)], .0035, WHITE, 1, 'glow', (1.6, 0), 5)
    k.soft((0, .032, .012), (.055, .014, .055), PINK, 1, 2.2, 'glow', (1.8, .3), 14)
def key(k):
    k.on('it'); c = rgb('d99a4a'); k.tube([(.052 * math.cos(a), .27 + .052 * math.sin(a), 0) for a in np.linspace(0, TAU, 26)], .013, c, .25, n=9); k.tube([(0, .215, 0), (0, .02, 0)], .012, c, .25, n=9); k.ball((0, .27, 0), .026, AMBER, 1, 'glow', (2.4, 0), 12)
    for y, w in ((.03, .055), (.062, .04), (.09, .055)): k.box(w / 2, y, 0, w, .017, .017, c, .25, .003)
    k.turn((0, .19, 0), [(.013, 0), (.02, .007), (.013, .014)], c, .25, n=12)


# ------------------------------------------------------------------ what lies in the ground
def slab(k, y, tilt, c=rgb('6a6f8a')):
    """one paving stone that has come loose"""
    n = 7
    for i in range(n): u = (i + .5) / n - .5; k.box(u * .5, y + tilt * (u + .5), 0, .5 / n + .001, .05, .42, tint(c, .94 + .03 * (i % 3)), .55)
def crack(k):
    k.on('it'); slab(k, .022, .05); k.box(0, .006, 0, .56, .008, .48, rgb('ffc27a'), 1, 0, 'glow', (1.5, .3))
    for i in range(5): k.box(.3 + .02 * (i % 2), .02 + .03 * i, -.18 + i * .085, .016, .016, .016, AMBER, 1, 0, 'glow', (1.8, i * .2))
def mound(k):
    k.on('it'); k.box(0, .004, 0, .5, .006, .42, rgb('1a1626'), 1)
    for i in range(7): k.box(.27 + i * .062, .035 + .012 * i, .05, .063, .05, .42, tint(rgb('6a6f8a'), .94 + .03 * (i % 3)), .55)
def comet(k):
    """a file that fell out of the net: its corner looks out from under the stone"""
    crack(k); k.box(-.05, .1, .0, .3, .02, .22, rgb('8fe9ff'), 1, 0, 'glow', (2.2, 0))
    for i in range(16): a = i * 2.4; r = .12 + .03 * i; k.box(r * math.cos(a), .12 + .035 * (i % 7), r * math.sin(a), .026, .026, .026, CYAN if i % 3 else PINK, 1, 0, 'glow', (2.2, i / 16))
def comet_box(k):
    k.on('it'); c = rgb('2b3566'); k.box(0, .13, 0, .44, .26, .34, c, .2, .03)
    for q in (-1, 1): k.box(q * .19, .13, 0, .034, .268, .35, COPPER, .3, .01)
    k.glow(0, .13, .172, .3, .008, .004, CYAN, 2); k.glow(0, .262, 0, .33, .004, .26, CYAN, 1.2)
    P = [(math.cos(a) * r, math.sin(a) * r) for i in range(10) for a, r in [(math.pi / 2 + i * TAU / 10, .052 if i % 2 == 0 else .023)]]
    for i in range(10): k.tube([(P[i][0], .19 + P[i][1] * .8, .177), (P[(i + 1) % 10][0], .19 + P[(i + 1) % 10][1] * .8, .177)], .005, AMBER, 1, 'glow', (2.4, 0), 5)


def cat(k):
    """asleep in a ring, the face to +z. Its head and its eyes are pieces of their own: it can look up"""
    fur, dark, pale = rgb('4a3f78'), rgb('9a86e0'), rgb('f3e8f8'); s = .0165; H = (.02, .118, .135)
    def ring(x, y, z):
        r, a = math.hypot(x, z), math.atan2(x, z); w = abs(a) / math.pi                                 # w: 0 at the face, 1 at the back
        t = (a + 2.6) / 3.0                                                                             # the tail lies round the outside, up to the nose
        if 0 < t < 1 and ((r - .218) / .03) ** 2 + ((y - .03) / .03) ** 2 < 1: return (pale, .5) if t > .84 else (fur, .3)
        thick = .05 + .044 * math.sin(min(1, w * 1.1) * math.pi * .66)
        if ((r - .118) / thick) ** 2 + ((y - thick * .8) / thick) ** 2 < 1 and y >= 0:
            if w > .3 and y > .07 and math.sin(a * 11.0) > .72: return dark, 1.0                          # few stripes, and they glow a little
            return (pale, .3) if w < .3 else (fur, .1)
        return None
    k.on('body'); vox(k, ring, (.26, .18, .26), s)
    k.on('head', H); s = .0145
    def head(x, y, z):
        if egg(x, y, z, .102, .08, .08) < 1:
            if z > .03 and y < -.004 and abs(x) < .05: return pale, .4
            return (dark, 1.0) if y > .03 and (abs(x) < s * .6 or abs(abs(x) - .036) < s * .5) and z < .066 else (fur, .1)
        for q in (-1, 1):
            e = (y - .045) / .095
            if 0 <= e < 1 and abs(x * q - .062 - .012 * e) < .036 * (1 - e) + .004 and abs(z) < .016: return ((PINK, .8) if abs(x * q - .062 - .012 * e) < .018 * (1 - e) and z > .008 and e < .75 else (fur, .1))
        return None
    vox(k, head, (.115, .15, .09), s)
    k.box(0, -.004, .083, .02, .013, .012, PINK, 1, 0, 'voxel', (.9, 0))
    for q in (-1, 1):
        k.box(q * .011, -.021, .079, .014, .005, .008, DARK, .8)
        for i in range(2): k.tube([(q * .045, -.018 - i * .012, .07), (q * .13, -.008 - i * .024, .072)], .0016, WHITE, 1, 'glow', (.8, 0), 4)
    k.on('shut', H)
    for q in (-1, 1):
        for i, d in ((-1.5, .008), (-.5, 0), (.5, 0), (1.5, .008)): k.box(q * .043 + i * .011, .012 + d, .076, .011, .008, .012, rgb('150f26'), .8)
    k.on('open', H)
    for q in (-1, 1): k.box(q * .043, .018, .074, .034, .034, .012, AMBER, 1, 0, 'glow', (2.2, 0)); k.box(q * .043, .018, .0815, .009, .034, .006, DARK, .5)


ALL = [cat, button_minnow, slow_perch, lantern_carp, moustache_fish, campfire_moth, blue_hour_butterfly, polite_wasp, acorn_beetle, fire_ring_stone, probe_screw, cabin_nail, root_like_you,
       branch, stone, apple, mushroom, shell, acorn, feather, boot, rod, net, spade, float_, letter, key, crack, mound, comet, comet_box]


def build():
    for f in ALL: k = Kit(); f(k); k.save('neon_' + f.__name__.strip('_'))
