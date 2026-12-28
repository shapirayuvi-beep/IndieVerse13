"""The crowd of the Duel Hall and the guests of the tea house: the dressed animals of folk_critter.py, sitting still or cheering, light enough for two hundred of them."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'lib'))
from rooms import *
from posed import *
src = open(os.path.join(here, '..', 'folk', 'folk_critter.py'), encoding='utf8').read().rstrip().split('\n')
src = '\n'.join(src[:-1]).replace("cloth('dyeA', GREY)", "cloth('dyeA', '#b0503c')").replace("cloth('dyeB', GREY)", "cloth('dyeB', '#4a6a80')"); globals_ = dict(globals(), __file__=os.path.join(here, '..', 'folk', 'folk_critter.py')); exec(compile(src, 'folk_critter', 'exec'), globals_)
F = globals_['F']; made = []; P_ = moves.P
def cheer(k):
    p = dict(moves.sit(.2 * k)); s = -1 if k % 2 else 1
    p.update(P_(uarmL=(-150 + 12 * k, -22, 0), farmL=(-24, 0, 0), uarmR=(-138 - 9 * k, 24, 0), farmR=(-32, 0, 0), chest=(-6, 0, 5 * s), head=(-10, 0, 8 * s))); return p
def lean(k):
    p = dict(moves.sit(.3)); p.update(P_(spine=(20, 0, 4), chest=(8, 0, 0), head=(-18, 0, -10), uarmL=(-26, -4, 0), farmL=(-34, 0, 26), uarmR=(-26, 4, 0), farmR=(-34, 0, -26))); return p
kinds = [(n, ps) for n, ps, _ in F.figures]
for i, (n, ps) in enumerate(kinds):
    for tag, pose in (('sit', moves.sit(.1 + .2 * i) if i % 2 else lean(i)), ('up', cheer(i))):
        o = join(bend(F, ps, pose)); reduce(o, 5200); made.append(('crowd_%s_%s' % (n, tag), o, {}, dict(size=2)))
keep = {m[1] for m in made}
for x in list(bpy.data.objects):
    if x not in keep: bpy.data.objects.remove(x)
done(made, 'hall_crowd', size=2048, lods=(.16, .045), gap=4)
