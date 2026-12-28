"""One city alone, without the galaxy: pictures in a few seconds, how long it takes to build, its speed, and the lists that decide what you can bump into and use.

    cd game && COZY_ART=1 py -3.13 tools/peek_city.py cozy <folder for pictures> ["x,y,heading,pitch[,z];..."]      y counts from the city's gate
    COZY_OLD_CITY=1 the city in its old look, COZY_SPEED=1 times each view, COZY_LISTS=file writes the lists, COZY_PROFILE=1 lists the slow functions, PEEK_QUALITY=low
"""
import json
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import peek_hall as P          # noqa: E402  (also turns the save folder away from the player's own)
from panda3d.core import Filename, Point3, Vec3          # noqa: E402

VIEWS = {'cozy': '0,3.5,0,3;0,30,0,3;-10,66,0,8;0,78,0,8;36,20,0,3;-33,100,-20,2;-54,20,20,4;54,46,-60,3;90,14,0,10;-90,150,0,10;20,130,150,4;0,150,0,2;0,100,0,-20,55;-104,4,-45,-12,40'}


def lists(c):
    r = lambda q: [round(float(v), 3) if not isinstance(v, str) else v for v in q]
    L = c.life
    return dict(rects=[r(q) for q in c.rects], plats=[r(q) for q in c.plats], circles=[r(q) for q in c.circles], springs=[r(q) for q in c.springs], lamps=[r([*l[0], *l[1], l[2]]) for l in c.lamps], bounds=r(c.bounds),
                items=[[*r(i[0]), i[1], repr(i[2]), i[3]] for i in c.items], places=[r(p) for p in c.places], map=[repr(m) for m in c.map], route=[r(q) for q in c.ring_route], seek=[r(q) for q in c.seek_spots], fronts=[r(q) for q in c.fronts],
                shrines=[[s['gid'], *r((s['x'], s['y'], s['z']))] for s in c.shrines], boards=[r(b) for b in c.boards], stalls=[r(s) for s in getattr(c, 'stalls', [])], chimneys=[r(q) for q in c.chimneys], steam=[r(q) for q in c.steam_pts],
                talkers=[[t['name'], *r((t['x'], t['y'], t['h']))] for t in L.talkers], tokens=[r((t['x'], t['y'], t['z'])) for t in L.tokens], animals=[r(a['home']) for a in L.animals], posters=[r(p) for p in L.posters])


if __name__ == '__main__':
    genre, out = sys.argv[1], sys.argv[2]; g = P.Peek(genre); os.makedirs(out, exist_ok=True)
    from cozy import assets3d, look
    from cozy.cities_art import NEEDED
    from cozy.cities import City
    from cozy.halls import HALL_POS, Hall
    from cozy.citylife import Life
    if assets3d.on():
        t = time.perf_counter(); [assets3d.load(n) for n in NEEDED.get(genre, ())]; print('READ', round(time.perf_counter() - t, 2), 's')
    h = Hall(g, genre); h.root.show(); h.rects, h.plats, h.circles, h.items, h.lamps, h.springs, h.steam, h.spin, h.bob, h.floor_fn, h.cross = [], [], [], [], [], [], [], [], [], None, None
    if os.environ.get('COZY_PROFILE'):
        import cProfile, pstats; pr = cProfile.Profile(); pr.enable()
    t = time.perf_counter(); c = h.town = City(h, 150.0); h._build_city(); print('BUILD', genre, round(time.perf_counter() - t, 2), 's');
    if os.environ.get('COZY_PROFILE'):
        pr.disable(); pstats.Stats(pr).strip_dirs().sort_stats('tottime').print_stats(26); pstats.Stats(pr).strip_dirs().sort_stats('cumtime').print_stats(45)
    if os.environ.get('COZY_LISTS'):
        json.dump(lists(c), open(os.environ['COZY_LISTS'], 'w'))
    h.root.setShaderInput('pcenter', Vec3(HALL_POS - Vec3(0, 0, 1e5))); h.apply_theme(c.theme); h.t = 2.0
    for _ in range(4):
        g.graphicsEngine.renderFrame(); g.taskMgr.step()
    if g.post:
        from cozy import menus
        from cozy.post import LOOKS
        g.set_look(genre + '_city' if genre + '_city' in LOOKS else genre); g.post.sync_lens(); menus.apply_quality(g, g.save.d['quality'])
    ms, best = [], []
    for i, v in enumerate((sys.argv[3] if len(sys.argv) > 3 else VIEWS[genre]).split(';')):
        print('VIEW', i, flush=True); q = [float(k) for k in v.split(',')]; y = c.y0 + q[1]; z = q[4] if len(q) > 4 else h.ground(q[0], y, 50); p = Vec3(q[0], y, z + 1.7)
        g.body.setPos(HALL_POS + p); g.body.setH(q[2]); g.head.setP(q[3]); h._set_lamps(p, 1.0); g.render.setShaderInput('camPos', HALL_POS + p); c.life.update(0.03, Point3(p))
        if getattr(c, 'close', None) is not None:
            c.close.settle(q[0], y)
        if getattr(c, 'night', None) is not None:
            c.night.update()
        if getattr(c, 'hidden', None) is not None:
            c.hidden.turn = 0; c.hidden.update((p.x, p.y, p.z)); print('HIDDEN', c.hidden.off, 'of', len(c.hidden.parts))
        if getattr(c, 'folk', None) is not None:
            c.folk.greet = 9.0; [c.folk.update(0.05, Point3(p)) for _ in range(14)]
        for _ in range(8 if os.environ.get('COZY_SPEED') else 4):
            g.graphicsEngine.renderFrame(); g.taskMgr.step()
        if os.environ.get('COZY_TRY'):          # a file with something to try out at every view
            exec(open(os.environ['COZY_TRY']).read())
        if os.environ.get('COZY_SPEED'):
            a = []
            for _ in range(24):
                t = time.perf_counter(); g.graphicsEngine.renderFrame(); a.append((time.perf_counter() - t) * 1000)
            ms.append(statistics.median(a)); best.append(sorted(a)[2])
        else:
            g.win.getScreenshot().write(Filename.fromOsSpecific(os.path.abspath(f'{out}/{i:02d}.png')))
    n = c.node.findAllMatches('**/+GeomNode'); print('NODE meshes', len(n), 'triangles', sum(x.getPrimitive(0).getNumFaces() for k in n for x in k.node().getGeoms() if x.getNumPrimitives()))
    if ms:
        print('BEST', [round(b, 1) for b in best]); print('SPEED', genre, 'median %.1f' % statistics.median(ms), 'worst %.1f' % max(ms), [round(m, 1) for m in ms])
    sys.stdout.flush(); os._exit(0)
