"""Kettleton's cats: a smooth one, a striped one and a long-haired one with a ruff. The game gives each its colour."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from beast import *
reset(); small()
F = Folk('folk_cat', 'cat'); K = 'cat'; pink = flat('pink', '#b98078', .7).m; amber = flat('amber', '#c9a23c', .15).m; green = flat('green', '#8fae5a', .15).m; inn = flat('inn', '#a98580', .9).m; red = leather('collar', '#8f3b30').m; brass = iron('brass', '#c79a42', '#f0cf80', '#5f5a34', rusty=.1, metal=.85).m; ALL = bones(K)
pale = [((0, -.33, .335), (.045, .05, .03), '#d8d2c8', .25), ((0, -.24, .23), (.05, .06, .09), '#cfc8bc', .3)] + [((s * .065, y, .015), (.04, .07, .035), '#d8d2c8', .25) for s in (-1, 1) for y in (-.18, .16)]
plain = coatfur('catfur', GREY, '#6f6f6f', '#b0b0b0').m; longf = coatfur('catlong', '#969696', '#6a6a6a', '#c4c4c4', pale).m
p = coatfur('tabby', '#9a9a9a', '#777777', '#bcbcbc', pale); y = p.n('SeparateXYZ', Vector=p.pos()); wob = p.noise(9, detail=2, off=4); st = p.math('SINE', p.math('ADD', p.math('MULTIPLY', y.outputs['Y'], 170), p.math('MULTIPLY', wob, 5))); up = p.ramp(y.outputs['Z'], .2, .3); p.col = p.mix(p.math('MULTIPLY', p.math('MULTIPLY', p.ramp(st, .1, .6), up), .9), p.col, lin('#2e2e2e')); tab = p.m
trunk = [((.074, .115, .078), (0, -.09, .275)), ((.08, .12, .08), (0, .09, .27)), ((.06, .08, .07), (0, -.17, .285)), ((.05, .07, .065), (0, -.215, .325))]
head = [((.077, .072, .068), (0, -.262, .388)), ((.034, .032, .026), (0, -.322, .362)), ((.02, .02, .014), (0, -.325, .342))] + two([((.03, .03, .028), (.034, -.29, .362)), ((.022, .02, .019), (.016, -.336, .36))])
def tail(n, r, mat, sh=None): return [F.add(n, tube(curve([(0, .18, .3, 0), (0, .25, .31, 0), (0, .33, .36, 0), (0, .4, .43, 0), (0, .43, .51, 0), (.0, .42, .56, 0)], 40)[:, :3].tolist(), [r * (1 + .15 * sin(i * .16)) * (1 if i < 36 else .85 - .15 * (i - 36)) for i in range(40)], mat, sides=16, rough=.004), 'tail tail2', 260, 1)]
def cat(n, mat, eye, fat=1.0, sh=None, ruff=0):
    T = [((b[0][0] * fat, b[0][1], b[0][2] * fat), b[1]) for b in trunk] + ([((.085, .06, .085), (0, -.2, .29)), ((.07, .045, .06), (0, -.235, .255))] + two([((.035, .035, .04), (.058, -.25, .345))]) if ruff else [])
    o = [F.add(n, skin(K, mat, T, (.034 * fat, .021 * fat, .0175 * fat), head, .0045, shape=sh or furry(.002, 0, None, 30), smooth=3), ALL, 2500, 1)]
    for q, s in (('L', 1), ('R', -1)): o.append(F.add(n + 'ear' + q, ear_leaf(mat, inn, s, (.036, -.25, .435), (.034, .068), (-6, 16, 18), point=2), 'ear' + q, 110, 1))
    return o + eye2(F, n + 'eye', .034, -.312, .397, .0165, eye, 22, True) + [F.add(n + 'nose', join([ball((.009, .007, .0065), pink, at(0, -.353, .368), seg=10), line([(0, -.354, .362), (0, -.352, .353)], .0014, dressed_nose())] + [line([(0, -.352, .353), (s * .009, -.35, .347), (s * .02, -.342, .35)], .0014, dressed_nose()) for s in (-1, 1)]), 'head', 130, fine=True), F.add(n + 'wh', join([tube([(s * .026, -.342, .358 - i * .004), (s * .07, -.35, .364 - i * .012), (s * .105, -.33, .354 - i * .02)], [.0009, .0007, .0004], dressed_shine(), sides=4) for s in (-1, 1) for i in range(3)]), 'head', 130, fine=True, share=.5)]
col = [F.add('collar', join([tube(ring(0, .058, .058, 0, 30), .008, red, at(0, -.222, .318, rx=38), sides=8), ball((.013,) * 3, brass, at(0, -.29, .276), seg=12)]), 'neck chest', 170)]
F.figure('smooth', cat('smooth', plain, amber) + tail('t1', .021, plain) + col, size=.55); F.figure('tabby', cat('tab', tab, green, 1.06) + tail('t2', .023, tab), size=.55)
F.figure('long', cat('long', longf, amber, 1.16, furry(.003, .02, lambda p: 1.0 if p[2] < .33 and p[2] > .1 else .3), 1) + tail('t3', .04, longf), size=.55); F.done(1024, dist=1.25)
