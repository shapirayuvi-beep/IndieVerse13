"""The campfire: a sooty stone ring, charred logs, a kettle on a forked tripod, and two split-log seats worn smooth."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(6); P = []; H = []
sp = stone('stone', '#85868a', '#4a4c55', '#b6b5ae', settled=True); sp.col = soot(sp, sp.col, (0, 0, .15), 1.15, .85); st = sp.m
bk = wood('bark', '#6d5138', '#33251b', '#96785a', bump=.014, mossy=True).m; cut = wood('cut', '#b08d62', '#7a5836', '#d4b98c').m; fe = iron('iron', '#33302f').m
cp = wood('char', '#3a2c24', '#120e0d', '#6a5a50', bump=.014); cp.col = soot(cp, cp.col, (0, 0, .2), .75, .92, '#0d0b0b'); char = cp.m; ash = flat('ash', '#4a4643', .95); ash.col = ash.mix(ash.ramp(ash.noise(5), .4, .6), lin('#2a2625'), lin('#7d7873')); ash = ash.m
leather = flat('leather', '#6b4329', .6).m; enamel = iron('enamel', '#3f6a74', '#c9d2cf', '#2a2a2c', rusty=.35, metal=.25).m
for i in range(13):
    a = i / 13 * math.tau + R.uniform(-.06, .06); s = R.uniform(.3, .44); b = boulder((s, s * .75, s * .62), st, seed=i + 3, voxel=s * .05, moss=0, masses=1, cuts=9, strata=.02); reduce(b, 190)
    b.data.transform(at(math.cos(a) * 1.02, math.sin(a) * 1.02, s * .3, rx=R.uniform(-12, 12), rz=math.degrees(a) + 90)); setmoss(b, .55); P.append(b)
P.append(lathe([(1.0, -.12), (.95, .02), (.6, .075), (.25, .12), (.02, .13)], ash, seed=3, sides=22, rough=.05))
for i in range(6):                                                                     # logs burnt thin in the middle
    a = i / 6 * math.tau + .3; q = R.uniform(.72, .9); P.append(tube([(math.cos(a) * q, math.sin(a) * q, .09), (math.cos(a) * q * .55, math.sin(a) * q * .55, .27), (math.cos(a + .3) * .07, math.sin(a + .3) * .07, .5)], [.1, .085, .045], char, seed=20 + i, sides=9, rough=.025))
for i in range(9): a, q = R.uniform(0, 6.28), R.uniform(.1, .5); P.append(slab((.13, .1, .08), char, at(math.cos(a) * q, math.sin(a) * q, .14, rx=R.uniform(0, 90), rz=R.uniform(0, 90)), seed=40 + i, cuts=(1, 1, 1), edge=.02, rough=.02))
for i in range(16): a, q = R.uniform(0, 6.28), R.uniform(0, .5) ** .8; H.append(ball((R.uniform(.03, .06),) * 3, fe, at(math.cos(a) * q, math.sin(a) * q, .145), seed=i, seg=7, rough=.02))
top = Vector((0, 0, 2.05))
for i in range(3):
    a = i / 3 * math.tau + .5; f = Vector((math.cos(a) * 1.42, math.sin(a) * 1.42, -.05)); e = top + (top - f) * .12 + Vector((R.uniform(-.05, .05),) * 3); P.append(tube([f, f.lerp(e, .33) + Vector((.03, -.02, 0)), f.lerp(e, .7), e], [.042, .038, .034, .026], bk, seed=60 + i, sides=8, rough=.012))
P.append(tube([(math.cos(k * .8) * .075, math.sin(k * .8) * .075, 1.96 + k * .0055) for k in range(30)], .011, cut, sides=5))
ch = [(0, 0, 1.98 - k * .05) for k in range(17)]
for k, c in enumerate(ch): P.append(tube([(c[0] + (math.cos(a) * .013 if k % 2 else 0), c[1] + (0 if k % 2 else math.cos(a) * .013), c[2] + math.sin(a) * .03) for a in [j / 7 * math.tau for j in range(8)]], .0045, fe, sides=4))
K = at(0, 0, .82); P.append(lathe([(.1, 0), (.165, .03), (.185, .1), (.17, .19), (.12, .25), (.105, .262), (.1, .27), (.06, .3), (.02, .305), (.022, .325), (.03, .34), (.01, .355)], enamel, K, sides=18, rough=.004, seed=2))
P.append(tube([(.15, 0, .92), (.24, 0, .98), (.27, 0, 1.07), (.31, 0, 1.1)], [.035, .026, .019, .016], enamel, sides=9)); P.append(tube([(math.cos(a) * .15, 0, 1.03 + math.sin(a) * .15) for a in [k / 12 * math.pi for k in range(13)]], .0085, fe, sides=6))
def seat(x, bend):                                                                     # half logs on stubs, tops worn pale
    pts = [(x + bend * (1 - (t * 2 - 1) ** 2), -1.15 + 2.3 * t, .34 + .012 * math.sin(t * 9)) for t in [k / 8 for k in range(9)]]; o = tube(pts, [.29, .275, .27, .28, .27, .265, .27, .275, .285], bk, seed=int(x * 7), sides=16, rough=.02)
    for v in o.data.vertices: v.co.z = min(v.co.z, .46 + .008 * math.sin(v.co.y * 7))
    P.append(setmoss(o, .5)); P.append(slab((.44, .02, 2.24), cut, at(x + bend * .7, 0, .463, rx=90), seed=90, cuts=(2, 0, 8), edge=.006, rough=.006))
    for y, q in ((-1.15, 90), (1.15, -90)): P.append(lathe([(.26, 0), (.25, .012), (.02, .02)], cut, at(x, y, .32, rx=q), sides=16, seed=91))
    for y in (-.7, .75): P.append(tube([(x - .2, y, .02), (x + .2, y, .0)], .12, bk, seed=int(y * 9), sides=8, rough=.015))
seat(-2.55, -.12); seat(2.55, .1)
P.append(lathe([(.035, 0), (.042, .01), (.042, .09), (.036, .09), (.034, .015)], enamel, at(2.62, .55, .475), sides=12)); P.append(tube([(2.665, .55, .555), (2.7, .55, .54), (2.695, .55, .505), (2.66, .55, .49)], .006, enamel, sides=5))
P.append(slab((.24, .17, .035), leather, at(2.5, .1, .49, rz=20), seed=95, cuts=(1, 1, 0), edge=.008, rough=.003)); P.append(slab((.225, .155, .02), flat('paper', '#d8c9a4', .9).m, at(2.503, .097, .492, rz=20), cuts=(0, 0, 0), edge=.002))
for i in range(5): P.append(tube([(1.35 + .13 * (i % 3), 1.75, .06 + .12 * (i // 3)), (1.3 + .13 * (i % 3), 2.4, .06 + .12 * (i // 3))], .062, bk, seed=100 + i, sides=8, rough=.012))
o = join(P); print('tris', tri_count(o)); unwrap(o, 66, .002); bake(o, 'hearth_campfire', 2048, aodist=.45); g = join(H)
export('hearth_campfire', dict(lod0=o, lod1=low_from(o, 4000, 'l1'), lod2=low_from(o, 900, 'l2'), glow=g), 'hearth_campfire', size=5, near=9); review(o, 'hearth_campfire', 'hearth_campfire', extra=[g], dist=.6)
