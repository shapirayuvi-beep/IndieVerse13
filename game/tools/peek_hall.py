"""One great hall alone, without the galaxy: pictures in a few seconds, how long it takes to build, and the lists that decide what you can bump into.

    cd game && COZY_ART=1 py -3.13 tools/peek_hall.py horror <folder for pictures> ["x,y,heading,pitch;..."]      (COZY_PROFILE=1 lists the slow functions, COZY_LISTS=file writes the lists)
"""
import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); os.chdir(sys.path[0])
if not os.environ.get('PEEK_SAVE'):
    os.environ['USERPROFILE'] = tempfile.mkdtemp()              # never the player's own save
from cozy import game as G

if hasattr(G, 'configure'):
    G.configure()
from direct.showbase.ShowBase import ShowBase
from panda3d.core import AmbientLight, Filename, LColor, Vec3, loadPrcFileData
loadPrcFileData('', f'win-size {os.environ.get("PEEK_WIN", "1280 720")}\nsync-video 0\naudio-library-name null\ntextures-power-2 none')
VIEWS = {'horror': '0,2.5,0,6;-11.5,3,27,2;0,15,0,4;0,27.5,0,4;-5,3,90,-4;5,8,140,8;13,3,-20,0;14,36,60,4;0,12.8,180,-14,3.4',
         'pvp': '0,2.5,0,4;0,14,0,8;-12,22,-56,6;0,28,180,14;6,20,-30,2;0,22,0,-2;12,40,140,8',
         'open': '0,2,0,2;0,10.5,0,3;-20,36,-35,-2;12,26,20,2;4,6,120,0;0,24,0,4;-30,55,-30,4;10,70,10,8;3,4,-100,2',
         'cozy': '0,2.5,0,4;-20,4,-40,2;0,34,0,0;6,10,75,0;-10,40,55,0;12,44,150,8;0,28,180,6;-9,18,90,0;16,20,130,10',
         'puzzle': '0,2,0,8;0,9,0,18;7,12,32,-14;-6,30,40,8;-4,20,30,0;12,34,120,4;8,24,180,10;0,24,0,40',
         'platformer': '0,2.5,0,10;9,4,28,28;-12,10,-50,8;0,30,180,20;14,30,130,6;-6,14,-30,40',
         'shop': '0,2,0,4;0,14,0,8;-8,20,60,2;8,20,-60,2;0,30,180,6;10,8,-70,0;-10,34,120,0;0,41,0,4;6,52,130,4;0,16,0,40'}


class World:
    def __init__(self, base): self.base, self.covers = base, {}
    cover_tex = G.World.cover_tex
    planets = []; by_id = {}


class Peek(G.Game):
    def __init__(self, genre):
        ShowBase.__init__(self); from cozy import look
        self.autotest = True; self.setBackgroundColor(0, 0, 0, 1); self.camLens.setNearFar(0.05, 14000); self.camLens.setFov(78); f = Filename.fromOsSpecific(str(G.ROOT / 'assets' / 'fonts' / 'Comfortaa-Bold.ttf')); self.font = self.font_r = self.loader.loadFont(f.getFullpath()); self.font.setPixelsPerUnit(90)
        for _ in range(3):
            self.graphicsEngine.renderFrame()
        self.simple = bool(os.environ.get('COZY_SIMPLE')); self.render.setShaderAuto(); self.amb = self.render.attachNewNode(AmbientLight('amb')); self.render.setLight(self.amb); self.amb.node().setColor(LColor(.16, .17, .28, 1))
        self.save = G.Save(); self.save.d['quality'] = os.environ.get('PEEK_QUALITY', 'high'); self.shadows = look.install(self) if not self.simple else None; self.world = World(self); self.post = None; self.inside = None; self.halls = {}
        self.body = self.render.attachNewNode('body'); self.head = self.body.attachNewNode('head'); self.camera.reparentTo(self.head); self._bloom(); self.particles = look.Particles(self, G.glow_texture(64, (1, 1, 1))) if not self.simple else None

    def hall(self, genre):
        from cozy.halls import Hall
        if genre == 'shop':
            from cozy.shophall import ShopHall as Hall
        t = time.perf_counter(); h = Hall(self, genre); h._build_room(); print('BUILD', genre, round(time.perf_counter() - t, 2), 's'); return h


def lists(h):
    r = lambda q: [round(float(v), 4) for v in q]
    return dict(rects=[r(q) for q in h.rects], plats=[r(q) for q in h.plats], circles=[r(q) for q in h.circles], springs=[r(q) for q in h.springs], lamps=[r([*l[0], *l[1], l[2]]) for l in h.lamps], bounds=r(h.bounds), arena=repr(h.arena), jump=h.jump,
                items=[[*r(i[0]), i[1], repr(i[2]), i[3]] for i in h.items], mg=type(h.mg).__name__, spots=repr([[round(float(v), 3) for v in s] for s in getattr(h.mg, 'spots', [])]), steam=[r(s) for s in h.steam])


if __name__ == '__main__':
    genre, out = sys.argv[1], sys.argv[2]; g = Peek(genre); os.makedirs(out, exist_ok=True)
    if os.environ.get('COZY_ART'):                                    # files from the disk first, so that BUILD is the building alone
        from cozy import assets3d, halls_art; t = time.perf_counter(); halls_art.ready(genre); print('READ', round(time.perf_counter() - t, 2), 's')
    if os.environ.get('COZY_PROFILE'):
        import cProfile, pstats; pr = cProfile.Profile(); pr.enable()
    h = g.hall(genre)
    if os.environ.get('COZY_PROFILE'):
        pr.disable(); pstats.Stats(pr).sort_stats('tottime').print_stats(14)
    if os.environ.get('COZY_LISTS'):
        json.dump(lists(h), open(os.environ['COZY_LISTS'], 'w'))
    from cozy.halls import HALL_POS
    from cozy import look
    if not g.simple:
        look.mark_unlit(h.root)
    g.taskMgr.step(); h.root.show(); h.root.setShaderInput('pcenter', Vec3(HALL_POS - Vec3(0, 0, 1e5))); h.apply_theme(h.theme); h.t = 2.0; w = sys.argv[3] if len(sys.argv) > 3 else VIEWS[genre]
    for _ in range(4):
        g.graphicsEngine.renderFrame(); g.taskMgr.step()
    if g.post:
        g.set_look(genre); g.post.sync_lens()
    for i, v in enumerate(w.split(';')):
        q = [float(c) for c in v.split(',')]; z = q[4] if len(q) > 4 else h.ground(q[0], q[1], 50); p = Vec3(q[0], q[1], z + 1.7); g.body.setPos(HALL_POS + p); g.body.setH(q[2]); g.head.setP(q[3]); h._set_lamps(p, 1.0); g.render.setShaderInput('camPos', HALL_POS + p)
        for _ in range(4):
            g.graphicsEngine.renderFrame(); g.taskMgr.step()
        tex = g.win.getScreenshot(); tex.write(Filename.fromOsSpecific(os.path.abspath(f'{out}/{i}.png')))
    if len(w) and not os.environ.get('PEEK_QUIET'):
        n = h.node.findAllMatches('**/+GeomNode'); print('NODE meshes', len(n), 'triangles', sum(x.getPrimitive(0).getNumFaces() for c in n for x in c.node().getGeoms()))
    sys.stdout.flush(); os._exit(0)
