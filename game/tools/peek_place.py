"""The places of a grown city from inside, alone: pictures of each in a few seconds.

    cd game && COZY_ART=1 py -3.13 tools/peek_place.py <folder> [key,key,...] ["x,y,heading,pitch;..."]"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); GENRE = os.environ.get('PEEK_CITY', 'cozy'); sys.argv = [sys.argv[0], GENRE, *sys.argv[1:]]
from peek_hall import Peek, Vec3
from panda3d.core import Filename, Point3
from cozy import look, townrooms
from cozy.bigtown import plan_of
from cozy.halls import HALL_POS

VIEWS = dict(bakery='0,1.6,-12,2;-3,2.6,-40,0;0.6,8,-40,0;5.5,12,140,-4', books='0,1.4,0,8;-3.6,1.4,-30,6;2.6,10,120,-8,2.6;0,8,180,6', flowers='0,1.6,0,6;0.8,9,0,4;0,17.6,0,8;-1,20,170,6', knit='0,1.4,0,4;-3.4,3.6,-40,2;3.6,9,130,2', toys='0,1.4,0,-4;-2.8,1.6,-30,-6;3,3,40,-4',
             post='0,1.4,0,4;-4,1.6,-30,4;0,6.2,0,8;4.4,7,130,2', cats='0,1.4,0,-3;-4,4.4,-60,-6;3.6,7.8,130,-4', music='0,1.4,0,4;0,5.6,0,4;-3.4,7.6,-90,2', pottery='0,1.4,0,2;-4.8,2,-40,0;3,3,60,-4', jam='0,1.4,10,2;3,1.4,30,0;-3,4,-60,0', cinema='0,1.6,0,4;-3,7.7,-8,4;4,11.6,160,4')


class Outer:
    """as much of a city as a place needs"""
    def __init__(self, g):
        self.g, self.genre = g, GENRE; self.city = self; self.big = self; self.p = plan_of(GENRE); self.y0 = 0.0; self.doors = {q['key']: dict(q, x=0, y=0, z=0, fx=0, fy=-1, deg=0) for q in self.p.PLACES}


if __name__ == '__main__':
    out = sys.argv[2]; keys = sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else [q['key'] for q in plan_of(GENRE).PLACES]; os.makedirs(out, exist_ok=True); g = Peek(GENRE); o = Outer(g); print('READY', townrooms.ready())
    for key in keys:
        t = time.perf_counter(); h = townrooms.Place(o, key); h._build_room(); print('BUILD', key, round(time.perf_counter() - t, 2), 's'); h.root.show(); g.inside = h
        if not g.simple:
            look.mark_unlit(h.root)
        h.root.setShaderInput('pcenter', Vec3(HALL_POS - Vec3(0, 0, 1e5))); h.apply_theme(h.theme); h.hud = None
        if g.post:
            g.set_look(GENRE); g.post.sync_lens()
        for i, v in enumerate((sys.argv[4] if len(sys.argv) > 4 else VIEWS.get(key, '0,1.4,0,3;-2.6,2.6,-35,2;2.6,7.4,140,0')).split(';')):
            q = [float(c) for c in v.split(',')]; z = q[4] if len(q) > 4 else 0.0; p = Vec3(q[0], q[1], z + 1.7); g.body.setPos(HALL_POS + p); g.body.setH(q[2]); g.head.setP(q[3])
            for _ in range(6):
                h.update(0.05); g.body.setPos(HALL_POS + p); look.live(g.render, 'camPos', HALL_POS + p); g.graphicsEngine.renderFrame(); g.taskMgr.step()
            g.win.getScreenshot().write(Filename.fromOsSpecific(os.path.abspath(f'{out}/{key}{i}.png')))
        n = h.node.findAllMatches('**/+GeomNode'); print('NODE', key, 'meshes', len(n), 'triangles', sum(x.getPrimitive(0).getNumFaces() for c in n for x in c.node().getGeoms())); h.unload(); h.root.removeNode()
    sys.stdout.flush(); os._exit(0)
