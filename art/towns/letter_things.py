"""Things for the new pastimes of Kettleton: the rack for letters that hangs in the cabin, a letter with a seal, and what a game is baked of (a bowl, a heap that
the game dyes, a pie with a place for the picture). The rack has its back at y 0 and its lower edge at z 0; the rest stands on z 0."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
exec(compile(open(os.path.join(HERE, 'prism_district.py'), encoding='utf-8').read().split('\n# -------')[0], 'prism_district.py', 'exec'))
K = Bays('po_', frame=None, shut=None, glass=None)
crust = clay('crust', '#b9752f', .7).m; gold = clay('goldc', '#d89a48', .7).m; flour = clay('flour', '#e8e2d6', .3).m; bowlc = clay('bowlc', '#5f8c8a', .85).m; seal = clay('seal', '#9c2f2a', .9).m; env = clay('env', '#e6d8b8', .3).m; env2 = clay('env2', '#d8c69e', .3).m
# the rack: four by three pigeonholes, a carved top, a small lamp on each side
P = [slab((1.66, .04, 1.2), oak, at(0, -.02, .62), 1, (4, 0, 2), .015), slab((1.8, .3, .06), oak, at(0, -.15, 0), 2, (4, 1, 0), .02), slab((1.86, .32, .07), oak, at(0, -.16, 1.24), 3, (4, 1, 0), .025), slab((1.2, .1, .2), oak, at(0, -.1, 1.38), 4, (3, 0, 1), .05), slab((.56, .03, .13), bz, at(0, -.165, 1.385), 5, (0, 0, 0), .02)]
P += [slab((.045, .26, 1.2), oak, at(-.8 + .4 * i, -.14, .62), 6 + i, (0, 0, 2), .01) for i in range(5)] + [slab((1.62, .25, .035), oak, at(0, -.14, .42 + .4 * j), 12 + j, (3, 0, 0), .01) for j in range(2)] + [ball((.012, .012, .012), br, at(-.6 + .4 * i, -.275, .415 + .4 * j), 1, 7) for i in range(4) for j in range(-1, 3)]
P += [tube([(s * .86, -.04, 1.0), (s * .93, -.12, 1.06), (s * .93, -.14, .98)], .014, br, sides=6) for s in (-1, 1)] + [lathe([(.02, .12), (.07, .1), (.075, .09), (.02, .1)], br, at(s * .93, -.14, .87), 2, 12) for s in (-1, 1)]
K.free('rack', P, dict(glow=glows([(ball((.045, .045, .055), plain(), at(s * .93, -.14, .92), 1, 12), '#ff9a48', '#ffdca0') for s in (-1, 1)])))
# a letter, 32 by 21 cm, standing on its long side, its flap and seal to -Y
P = [slab((.32, .012, .21), env, at(0, 0, .105), 1, (2, 0, 1), .003, .0015, segs=1)] + [sheet(lambda u, v: ((u - .5) * .318 * (1 - v), -.0075 - .003 * sin(pi * u) * (1 - v), .208 - .125 * v), env2, None, 2, 10, 8, .0025)] + [lathe([(.03, 0), (.032, .003), (.027, .006), (.02, .005), (0, .006)], seal, at(0, -.0095, .088, rx=90), 3, 16)]
K.free('letter', P)
P = [lathe([(.07, 0), (.075, .015), (.13, .05), (.17, .12), (.176, .125), (.166, .12), (.12, .055), (0, .035)], bowlc, None, 1, 24)]; K.free('bowl', P)
P = [ball((.145, .145, .062), flour, at(0, 0, .105), 2, 16)] + [ball((.022, .02, .016), flour, at(.09 * cos(i * 2.4) * (i % 3 + 1) / 3, .09 * sin(i * 2.4) * (i % 3 + 1) / 3, .165 - .012 * (i % 3)), i, 8) for i in range(9)]; K.free('heap', P)
# the pie: a tin, a plaited rim; the picture of the game lies on top, 40 by 53 cm
P = [lathe([(.36, 0), (.4, .02), (.45, .1), (.455, .11), (.44, .1), (0, .08)], br, None, 1, 36), lathe([(.43, .09), (.42, .15), (.36, .165), (0, .168)], gold, None, 2, 36)] + [ball((.052, .038, .03), (crust, gold)[i % 2], at(cos(a) * .415, sin(a) * .415, .155, rz=math.degrees(a) + 60), i, 9) for i, a in enumerate(np.linspace(0, tau, 26, endpoint=False))]
P += [slab((.07, .03, .012), crust, at(s * .3, y, .172, rz=s * 40 + 60 * k), 3 + k, (1, 0, 0), .005, segs=1) for s in (-1, 1) for k, y in enumerate((-.12, 0, .12))]; K.free('pie', P)
K.save('town_post', 1024, reach=.05, aodist=.3, keep=2600)
