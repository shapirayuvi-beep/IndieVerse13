"""The big screens of added games in one city, with made-up games in a throw-away home folder: pictures of each screen, the page and the viewer.

    cd game && COZY_ART=1 py -3.13 tools/peek_screens.py cozy <folder for pictures> <picture.png> <picture.png> [trailer.mp4]
"""
import math
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import peek_hall as P          # noqa: E402  (turns the save folder away from the player's own)
from panda3d.core import Filename, Point3, PNMImage, StringStream, Vec3          # noqa: E402

if __name__ == '__main__':
    genre, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); g = P.Peek(genre)
    from cozy.ui import UI
    r = Filename.fromOsSpecific(str(P.G.ROOT / 'assets' / 'fonts' / 'Comfortaa-Regular.ttf')); g.font_r = g.loader.loadFont(r.getFullpath()); g.font_r.setPixelsPerUnit(90); g.ui = UI(g, g.font, g.font_r); g.minimap = None; g._set_mouse = lambda on: None
    from cozy import bigscreens, devgames, look, menus
    from cozy.cities import City
    from cozy.data import GAME
    from cozy.halls import HALL_POS, Hall
    from cozy.post import LOOKS
    assert 'emp' in str(devgames.folder()), devgames.folder()

    def jpeg(f, w, h):
        a = PNMImage(Filename.fromOsSpecific(os.path.abspath(f))); k = max(w / a.getXSize(), h / a.getYSize()); b = PNMImage(max(w, round(a.getXSize() * k)), max(h, round(a.getYSize() * k))); b.quickFilterFrom(a)
        c = PNMImage(w, h); c.copySubImage(b, 0, 0, (b.getXSize() - w) // 2, (b.getYSize() - h) // 2, w, h); s = StringStream(); c.write(s, 'a.jpg'); return bytes(s.getData())
    names = [('Tidal Clock', 'Two Tests', 4.5, 'A clock that runs on the tide, and you are its only keeper. Wind it, or the sea stops.'), ('Lighthouse Letters, Part Two', 'The Long Studio Name Company', 0, 'Letters wash up on the shore.  ' + 'Answer them all. ' * 8), ('Owl Post', 'Nim', 12, 'Carry the night mail between nine sleepy towers.')]
    for i, (t, s, p, b) in enumerate(names):
        v, bad = devgames.check(dict(title=t, studio=s, price=p, blurb=b, genre=genre, link='https://example.itch.io/tidal-clock')); assert not bad, bad
        film = None
        if i == 2 and len(sys.argv) > 5:
            import shutil; film = os.path.join(os.environ['USERPROFILE'], 'film'); shutil.copyfile(sys.argv[5], film)
        devgames.store(v, jpeg(sys.argv[3 + i % 2], 768, 1024), [jpeg(sys.argv[3 + i % 2], 1280, 720), jpeg(sys.argv[4 - i % 2], 1280, 720)], film); time.sleep(0.02)
    h = g.inside = Hall(g, genre); g.mode = 'home'; g.form = None; g.home = None; h.root.show(); h.rects, h.plats, h.circles, h.items, h.lamps, h.springs, h.steam, h.spin, h.bob, h.floor_fn, h.cross = [], [], [], [], [], [], [], [], [], None, None
    c = h.town = City(h, 150.0); h._build_city(); bigscreens.start(g); n = len(h.items), len(h.lamps), len(h.circles)
    if g.post:
        g.set_look(genre + '_city' if genre + '_city' in LOOKS else genre); g.post.sync_lens(); menus.apply_quality(g, g.save.d['quality'])
    h.root.setShaderInput('pcenter', Vec3(HALL_POS - Vec3(0, 0, 1e5))); h.apply_theme(c.theme); h.t = 2.0

    def stand(x, y, head, pitch=3.0):
        p = Vec3(x, y, h.ground(x, y, 50) + 1.7); g.body.setPos(HALL_POS + p); g.body.setH(head); g.head.setP(pitch); h._set_lamps(p, 1.0); g.render.setShaderInput('camPos', HALL_POS + p)
        if getattr(c, 'close', None) is not None:
            c.close.settle(x, y)
        if getattr(c, 'night', None) is not None:
            c.night.update()
        return Point3(p)

    def shot(name):
        for _ in range(3):
            g.taskMgr.step()
        g.win.getScreenshot().write(Filename.fromOsSpecific(os.path.abspath(f'{out}/{name}.png')))

    def run(p, secs):
        t = time.time(); a = []
        while time.time() - t < secs:
            q = time.perf_counter(); h._screens(0.016, p); g.taskMgr.step(); a.append((time.perf_counter() - q) * 1000)
        return a
    p = stand(0, c.y0 + 66, 0); run(p, 1.5); shot('0_square')
    S = h.screens.all; print('SCREENS', [(s.m['title'], round(s.x), round(s.y - c.y0), s.deg, len(s.pics)) for s in S], 'added', len(h.items) - n[0], len(h.lamps) - n[1], len(h.circles) - n[2])
    for i, s in enumerate(S):
        p = stand(s.x + s.fx * 5.2, s.y + s.fy * 5.2, s.deg, 5); a = run(p, 2.0); print('FRAME', s.m['title'], 'film', s.film is not None, 'median %.1f worst %.1f ms' % (statistics.median(a), max(a[1:]))); shot(f'{i + 1}_screen')
    s = S[0]; p = stand(s.x + s.fx * 11 + 4, s.y + s.fy * 11, s.deg + 20, 4); run(p, 0.4); shot('4_side')
    g.viewer = None; bigscreens.game_page(g, S[0].m['id']); run(p, 0.6); shot('5_page'); bigscreens.game_page(g, S[-1].m['id']); run(p, 0.5); shot('6_page_long')
    v = bigscreens.Viewer(g, GAME[S[0].m['id']]); run(p, 1.2); shot('7_viewer'); v.turn(1); run(p, 0.2); shot('8_viewer_picture'); v.close()
    h.screens.remove(); print('BACK', (len(h.items), len(h.lamps), len(h.circles)) == n); devgames.remove(S[0].m['id'] if S else devgames.MINE[0][0]); print('REMOVED', len([1 for q in devgames.folder().iterdir()])); sys.stdout.flush(); os._exit(0)
