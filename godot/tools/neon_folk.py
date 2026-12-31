"""Old Ember with Pip-Pip and Moss, who have no bones: moss and embers that live in lamp glass. They come from a game about keeping an inn warm. Built by make_neon.py ember"""
import math
import numpy as np
import make_neon as m
from make_neon import rgb, tint, AMBER, PINK, CREAM, WHITE, TAU, DARK

COPPER, BARK = rgb('c4763f'), rgb('7a5434')


def moss(k, c, r, n, free, greens, size=.036, seed=1, embers=0):
    """a heap grown over with tufts, close together; free(d): here nothing grows, this is the face"""
    q = np.random.default_rng(seed); k.ball(c, .93 * r[0], tint(greens[0], .55), .95, n=18, squash=r[1] / r[0])
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; a = i * 2.39996; h = math.sqrt(1 - y * y); d = np.array([math.cos(a) * h, y, math.sin(a) * h])
        if free(d): continue
        p = np.array(c) + d * np.array([r[0], r[1], r[2]]) * q.uniform(.93, 1.03); s = size * q.uniform(.75, 1.35); g = greens[int(q.integers(len(greens)))] * (.72 + .38 * max(0, d[1] + .25))
        k.ball(p, s, tint(g, q.uniform(.85, 1.15)), .95, n=6, squash=q.uniform(.8, 1.15))
    for i in range(embers):                                                                         # what still glows between the moss
        a, y = q.uniform(0, TAU), q.uniform(-.75, .5); h = math.sqrt(1 - y * y); d = np.array([math.cos(a) * h, y, math.sin(a) * h])
        if free(d): continue
        p = np.array(c) + d * np.array(r) * 1.05; k.box(*p, .022, .022, .022, AMBER if i % 3 else rgb('ff7a3a'), 1, 0, 'glow', (2.2, q.uniform()))


def face(k, y, z, w, eye, mood=0.0):
    """a friendly face on +z: skin like warm bread, dark eyes with a light in them, brows of white moss"""
    k.soft((0, y, z - .035), (w * 2.2, w * 1.72, .15), rgb('f0cf9c'), .7, 2.3, n=22)
    for s in (-1, 1):
        k.soft((s * w * .46, y + w * .16, z + .03), (eye * 2, eye * 2.25, eye * 1.2), rgb('1a1218'), .12, 2.1, n=14); k.box(s * w * .46 - eye * .3, y + w * .16 + eye * .4, z + .03 + eye * .55, eye * .42, eye * .42, .008, WHITE, 1, 0, 'glow', (1.5, 0))
        k.soft((s * w * .78, y - w * .16, z + .012), (w * .3, w * .17, .03), rgb('ff8a70'), .8, 2.2, n=10)
    k.soft((0, y - w * .04, z + .05), (w * .3, w * .24, .06), rgb('d98f62'), .5, 2.2, n=12); k.tube([(-w * .26, y - w * .3, z + .036), (0, y - w * (.4 + mood), z + .045), (w * .26, y - w * .3, z + .036)], .008, rgb('6b3a2b'), .7, n=6, curve=9)


def ember(k):
    k.on('ember'); g = [rgb(h) for h in ('5f8a34', '7fa63f', '4a7238', '9abf52', '6b8f2f')]
    # the foot of the lamp: copper, with holes the warmth looks out of, on two feet of moss
    k.turn((0, 0, 0), [(.0, .07), (.33, .07), (.37, .09), (.375, .12), (.34, .15), (.325, .22), (.36, .25), (.365, .28), (.34, .30), (0, .30)], COPPER, .3, n=36)
    for i in range(14): a = (i + .5) / 14 * TAU; k.soft((.333 * math.cos(a), .185, .333 * math.sin(a)), (.05, .036, .05), AMBER, 1, 2.2, 'glow', (1.9, i * .13), 8)
    for s in (-1, 1): k.soft((s * .15, .045, .13), (.19, .1, .27), BARK, .9, 2.3, n=16); [k.ball((s * .15 + .055 * math.cos(q), .085, .11 + .07 * math.sin(q)), .03, g[int(q) % 5], .95, n=6) for q in np.arange(0, 6, 1.05)]
    # the old one
    free = lambda d: d[2] > .66 and -.62 < d[1] < .42
    moss(k, (0, .575, 0), (.295, .285, .275), 330, free, g, .042, 3, 26); face(k, .575, .235, .175, .034)
    for s in (-1, 1):
        for i in range(4): k.ball((s * (.035 + i * .026), .668 + .012 * math.sin(i * 1.1), .268 - i * .012), .021 - .002 * i, rgb('eef2dc'), .95, n=6)          # brows
        for i in range(9): u = i / 8; k.ball((s * u * .125, .445 - .06 * (1 - u) + .02 * math.sin(i * 2), .262 - .02 * u), .03 - .008 * u, rgb('eef2dc') if i % 2 else rgb('d5dfb8'), .95, n=6)      # a beard
    # glass, four copper wires, the lid
    k.turn((0, 0, 0), [(.335, .30), (.375, .38), (.392, .52), (.38, .68), (.335, .82), (.25, .915), (.2, .94)], rgb('ffd9a0'), .1, 'glass', n=40)
    for i in range(6): a = (i + .5) / 6 * TAU + TAU / 12 * 0; k.tube([(r * math.cos(a), y, r * math.sin(a)) for r, y in ((.35, .29), (.392, .39), (.408, .52), (.396, .68), (.35, .825), (.262, .925), (.2, .95))], .0085, COPPER, .3, n=6, curve=16) if abs(math.cos(a)) > .3 else None
    k.turn((0, 0, 0), [(0, .93), (.235, .93), (.25, .945), (.245, .965), (.2, .985), (.17, 1.03), (.1, 1.065), (.05, 1.075), (0, 1.075)], COPPER, .28, n=32)
    k.tube([(.12 * math.cos(q), 1.13 + .1 * math.sin(q), 0) for q in np.linspace(-.7, math.pi + .7, 20)], .013, COPPER, .3, n=8)
    q = np.random.default_rng(8)
    for i in range(46): a = q.uniform(0, TAU); r = q.uniform(.12, .25); y = np.interp(r, [.1, .17, .2, .25], [1.07, 1.035, .99, .955]); k.ball((r * math.cos(a), y - (.05 * q.uniform() if r > .22 else 0), r * math.sin(a)), q.uniform(.022, .042), g[i % 5] * q.uniform(.85, 1.1), .95, n=6)      # it has grown out over the lid
    # the seed that waits for a place that is dark enough
    k.tube([(.05, 1.06, .1), (.06, 1.16, .14), (.02, 1.25, .19), (-.03, 1.26, .27)], [.014, .011, .009, .007], g[2], .8, n=7, curve=14); k.soft((-.035, 1.205, .285), (.085, .105, .085), rgb('ffcf6b'), 1, 2.1, 'glow', (2.4, .4), 14); k.turn((-.035, 1.245, .285), [(.034, 0), (.03, .014), (.0, .022)], BARK, .8, n=10)
    for a in (.5, 2.7): k.soft((.055 + .06 * math.cos(a), 1.17, .14 + .05 * math.sin(a)), (.1, .014, .055), g[3], .8, 2, n=10)


def small(k, which):
    """Pip-Pip has a wick on the head, Moss has a flower. They say it is the other way round. Both stand about as high as Old Ember, the game makes them small"""
    k.on('small'); g = [rgb(h) for h in (('8fbf4a', 'b5dc6a', '6fa03e') if which else ('d98a3a', 'f0b04e', 'a8642f'))]
    k.turn((0, 0, 0), [(0, .03), (.26, .03), (.3, .06), (.3, .13), (.25, .17), (.0, .17)], COPPER, .3, n=26); k.turn((0, .1, 0), [(.302, -.012), (.31, 0), (.302, .012)], AMBER, 1, 'glow', (1.8, .3 * which), 26)
    moss(k, (0, .52, 0), (.33, .335, .31), 230, lambda d: d[2] > .6 and -.6 < d[1] < .5, g, .052, 5 + which, 12); face(k, .54, .265, .2, .056, .1)
    k.turn((0, 0, 0), [(.3, .16), (.4, .3), (.425, .5), (.4, .7), (.31, .87), (.16, .95), (.12, .955)], rgb('ffe2b0'), .1, 'glass', n=30); k.turn((0, .95, 0), [(0, 0), (.15, 0), (.155, .03), (.09, .06), (0, .065)], COPPER, .3, n=20)
    if which:
        k.tube([(0, 1.0, 0), (.02, 1.12, .02)], .013, g[2], .8, n=6)
        for i in range(5): a = i / 5 * TAU; k.soft((.02 + .055 * math.cos(a), 1.15, .02 + .055 * math.sin(a)), (.075, .025, .075), PINK, .6, 2, n=10)
        k.ball((.02, 1.165, .02), .03, AMBER, 1, 'glow', (2.0, .2), 8)
    else:
        k.tube([(0, 1.0, 0), (.0, 1.08, 0), (.02, 1.13, 0)], .012, DARK, .9, n=6); k.soft((.02, 1.19, 0), (.08, .13, .08), AMBER, 1, 1.8, 'glow', (2.4, .1), 12)
