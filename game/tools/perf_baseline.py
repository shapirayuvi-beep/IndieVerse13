"""Measure start-up time, frame rate, scene size and memory. Run it with no other copy of the game open:

    cd game && py -3.13 tools/perf_baseline.py <out.json> [planets|places|quality|match|shop|ships|orbit|split|freeze|ultra|long|art|r1|home] [planet,planet]

It drives the real game with vsync off at the normal 1600x900 window and does not change game code. The save folder
follows USERPROFILE, so point that at a temporary folder to keep a real save untouched.
"""
import time
T0 = time.perf_counter()
import ctypes, json, math, os, statistics, sys
from ctypes import wintypes
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); OUT = Path(sys.argv[1]).resolve(); PART = sys.argv[2] if len(sys.argv) > 2 else 'planets'
os.chdir(ROOT)
from panda3d.core import GeomNode, SceneGraphAnalyzer, Vec3, WindowProperties, loadPrcFileData

loadPrcFileData('', '\n'.join(['garbage-collect-states-rate 0.25', 'window-title IndieVerse perf', 'win-size 1600 900', 'framebuffer-multisample 0', 'multisamples 0',      # as cozy.game.smoothing() gives on every level but Ultra
    
                               'sync-video 0', 'audio-library-name null', 'model-path $MAIN_DIR', 'textures-power-2 none']))
if os.name == 'nt':                    # while this runs the PC does not fall asleep, and Windows does not slow this program down when its window is not the one in front
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000003); _p = (ctypes.c_uint32 * 3)(1, 1, 0); ctypes.windll.kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    print('not slowed', ctypes.windll.kernel32.SetProcessInformation(ctypes.c_void_p(ctypes.windll.kernel32.GetCurrentProcess()), 4, _p, 12))
if os.environ.get('COZY_HIDDEN'):      # draw into memory: no window, so nothing the PC's user does can cover it or slow it
    loadPrcFileData('', 'window-type offscreen')
from cozy import autotest, menus
from cozy.game import Game, Save

SETTLE, SAMPLE = 0.8, 1.8
if os.environ.get('COZY_HIDDEN'):
    SETTLE, SAMPLE = 0.3, 0.3
PASSES = 2   # every scene is measured twice, in separate rounds, so an unstable machine shows up in the numbers
PLANETS = ('hearth', 'lumen', 'bazaar', 'ironpeak', 'hollowmoon', 'bloomfall', 'kettle', 'tessera', 'skyhop')
if len(sys.argv) > 3:
    PLANETS = tuple(sys.argv[3].split(','))     # a few planets only, to compare two versions in turn


class MemCounters(ctypes.Structure):
    _fields_ = [('cb', wintypes.DWORD), ('faults', wintypes.DWORD)] + [(n, ctypes.c_size_t) for n in (
        'peak_ws', 'ws', 'qpp', 'qp', 'qpnp', 'qnp', 'pagefile', 'peak_pagefile', 'private')]


def memory_mb():
    """(working set, private bytes) of this process in MB."""
    m = MemCounters(); m.cb = ctypes.sizeof(m)
    k = ctypes.WinDLL('kernel32'); k.GetCurrentProcess.restype = wintypes.HANDLE
    ps = ctypes.WinDLL('psapi'); ps.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    if not ps.GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(m), m.cb):
        return None, None
    return round(m.ws / 2**20), round(m.private / 2**20)


def in_view(g):
    """Meshes and triangles inside the camera's view (visible nodes only; the shadow pass comes on top)."""
    lens = g.camLens.makeBounds(); geoms = tris = 0
    for np_ in g.render.findAllMatches('**/+GeomNode'):
        if np_.isHidden():
            continue
        b = np_.getBounds().makeCopy()   # in the parent's space
        if not b.isEmpty() and not b.isInfinite():
            b.xform(np_.getParent().getMat(g.cam))
        if b.isEmpty() or not lens.contains(b):
            continue
        n = np_.node(); geoms += n.getNumGeoms()
        for i in range(n.getNumGeoms()):
            tris += sum(p.getNumFaces() for p in (n.getGeom(i).getPrimitive(j) for j in range(n.getGeom(i).getNumPrimitives())))
    return geoms, tris


def full_speed():
    """Ask Windows not to slow this process down when its window is not in front. Returns True if Windows agreed."""
    class State(ctypes.Structure):
        _fields_ = [('version', wintypes.ULONG), ('control', wintypes.ULONG), ('state', wintypes.ULONG)]
    k = ctypes.WinDLL('kernel32'); k.GetCurrentProcess.restype = wintypes.HANDLE
    k.SetProcessInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    st = State(1, 1, 0)   # execution-speed throttling: controlled by us, off
    return bool(k.SetProcessInformation(k.GetCurrentProcess(), 4, ctypes.byref(st), ctypes.sizeof(st)))


def in_front(g):
    if HIDDEN:
        return None
    u = ctypes.WinDLL('user32'); u.GetForegroundWindow.restype = ctypes.c_void_p
    return u.GetForegroundWindow() == g.win.getWindowHandle().getIntHandle()


autotest.run = lambda g: None
if PART == 'ultra':         # Ultra's sharper shadows are made at the start, so the game has to start with it
    _init = Save.__init__
    Save.__init__ = lambda self: (_init(self), self.d.update(quality='ultra'))[0]
FULL_SPEED = full_speed()
g = Game(True)
g.graphicsEngine.renderFrame(); g.graphicsEngine.renderFrame()
HIDDEN = not hasattr(g.win, 'requestProperties')
if not HIDDEN:
    wp0 = WindowProperties(); wp0.setZOrder(WindowProperties.Z_top); wp0.setForeground(True); g.win.requestProperties(wp0)
res = dict(part=PART, full_speed=FULL_SPEED, startup_s=round(time.perf_counter() - T0, 1), gpu=g.win.getGsg().getDriverRenderer(), driver=g.win.getGsg().getDriverVersion(),
           size=[g.win.getXSize(), g.win.getYSize()], simple=bool(g.simple), memory_start=memory_mb(), rows=[])


def save():
    OUT.parent.mkdir(parents=True, exist_ok=True); OUT.write_text(json.dumps(res, indent=1))


def spin(sec):
    ts = [time.perf_counter()]
    while ts[-1] - ts[0] < sec:
        g.taskMgr.step(); ts.append(time.perf_counter())
    return [b - a for a, b in zip(ts, ts[1:])]


def measure(name):
    spin(SETTLE); d = spin(SAMPLE); d.sort()
    geoms, tris = in_view(g); ws, priv = memory_mb()
    row = dict(scene=name, quality=g.save['quality'], fps=round(len(d) / sum(d), 1), median_ms=round(statistics.median(d) * 1000, 1),
               p95_ms=round(d[int(len(d) * 0.95)] * 1000, 1), frames=len(d), meshes_in_view=geoms, tris_in_view=tris, ws_mb=ws, private_mb=priv, mode=g.mode, in_front=in_front(g))
    if os.environ.get('PERF_DRAW'):          # the picture alone, without the game's own work; with PERF_DRAW=2 what that work is
        ts = []
        for _ in range(60):
            t = time.perf_counter(); g.graphicsEngine.renderFrame(); ts.append(time.perf_counter() - t)
        row['draw_ms'] = round(statistics.median(ts) * 1000, 1)
        if os.environ['PERF_DRAW'] == '2':
            import cProfile, pstats; pr = cProfile.Profile(); pr.enable(); n = len(spin(2.0)); pr.disable(); print('FRAMES', n); pstats.Stats(pr).strip_dirs().sort_stats('cumtime').print_stats(42)
    res['rows'].append(row); print(row, flush=True); save()


def split(name):
    """Where the frame time goes: whole frame, drawing alone, and drawing alone in a tiny window (almost no pixels)."""
    def render_only():
        ts = []
        for _ in range(60):
            t = time.perf_counter(); g.graphicsEngine.renderFrame(); ts.append(time.perf_counter() - t)
        return round(statistics.median(ts) * 1000, 1)
    spin(SETTLE); full = round(statistics.median(spin(SAMPLE)) * 1000, 1); draw = render_only()
    wp = WindowProperties(); wp.setSize(320, 180); g.win.requestProperties(wp); spin(1.0); tiny = render_only()
    size = [g.win.getXSize(), g.win.getYSize()]
    wp.setSize(1600, 900); g.win.requestProperties(wp); spin(1.0)
    row = dict(scene=name, split=True, full_ms=full, draw_ms=draw, draw_tiny_window_ms=tiny, tiny_size=size)
    res['rows'].append(row); print(row, flush=True); save()


def go(pid):
    g.teleport(pid); spin(1.4)


def space():
    if g.mode != 'ship':
        g.board()
    p = g.world.by_id['hearth']
    g.ship.setPos(p.center + Vec3(0, -200, 120)); g.ship.lookAt(g.world.by_id['lumen'].center)
    g.ship_landed = False; g.ship_vel = Vec3(0); g.flight.cam_off = None


def hall(genre):
    g.enter_hall(genre); d = spin(1.0); t0 = time.perf_counter()
    while g.inside is None and time.perf_counter() - t0 < 60:      # the city is finished behind the veil
        d += spin(0.25)
    d += spin(1.0)
    res.setdefault('hall_freeze_s', {}).setdefault(genre, round(max(d), 2))


menus.apply_quality(g, 'ultra' if PART == 'ultra' else os.environ.get('PERF_QUALITY', 'high'))
if PART != 'freeze' and not os.environ.get('PERF_AHEAD'):
    g.AHEAD_WAIT = 1e9      # the frame rate of the place itself, without the hall being built during the walk
if PART == 'freeze':
    # the longest frame while the hall is built ahead during a walk, and when its door opens afterwards
    for pid in PLANETS:
        key = getattr(g.world.by_id[pid], 'hall_key', None)
        if key is None:
            continue
        go(pid); before = statistics.median(spin(0.6)) * 1000; walk = []; t0 = time.perf_counter()
        while time.perf_counter() - t0 < 40:
            walk += spin(0.25); h = g.halls.get(key)
            if h is not None and h.ahead is not None and h.ahead.done:
                break
        took = time.perf_counter() - t0; walk.sort()
        g.enter_hall(key); door = sorted(spin(2.0)); g.leave_hall(); out = sorted(spin(1.2))
        row = dict(hall=key, frame_ms=round(before, 1), walk_median_ms=round(statistics.median(walk) * 1000, 1), walk_worst_ms=[round(x * 1000) for x in walk[-3:]],
                   ready_after_s=round(took, 1), door_worst_ms=[round(x * 1000) for x in door[-3:]], leave_worst_ms=round(out[-1] * 1000))
        res['rows'].append(row); print(row, flush=True)
elif PART == 'planets':
    for _ in range(PASSES):
        for pid in PLANETS:
            go(pid); measure(f'{pid} village')
elif PART == 'quality':
    # Ultra is left out here: it only takes effect at the next start
    for _ in range(PASSES):
        space()
        for q in ('low', 'medium', 'high'):
            menus.apply_quality(g, q); measure('space')
        go('hearth')
        for q in ('low', 'medium', 'high'):
            menus.apply_quality(g, q); measure('hearth village')
elif PART == 'ultra':
    for _ in range(PASSES):
        space(); measure('space')
        for pid in ('hearth', 'bloomfall', 'tessera'):
            go(pid); measure(f'{pid} village')
elif PART == 'long':
    # does memory keep growing? the same round of worlds, halls and cities again and again
    for n in range(5):
        for pid, gen in (('hollowmoon', 'horror'), ('kettle', 'cozy'), ('bazaar', 'shop')):
            go(pid); hall(gen)
            if gen != 'shop':
                spin(1.0)
            g.leave_hall(); spin(0.8)
        go('hearth'); g.open_journal(); spin(0.5); g.ui.close(); spin(0.5)
        row = dict(round=n + 1, memory=memory_mb(), nodes=len(g.render.findAllMatches('**')), tasks=len(g.taskMgr.getAllTasks()))
        res['rows'].append(row); print(row, flush=True)
elif PART == 'art':
    # the Blender trial models on Hearth (set COZY_ART=1), seen close, with and without them in turn
    go('hearth'); p = g.world.by_id['hearth']; F = g.world._facing_basis(p, p.art_dir); things = [n for n in p.node.getChildren() if n.getName().startswith('hearth_')]
    sd = p.art_dir * p.R - F[:, 1] * 4.5 + F[:, 0] * 0.8; sd = sd / (sd @ sd) ** 0.5; tg = p.art_dir * (p.terrain.height(p.art_dir) + 1.2) + F[:, 0] * 0.8
    g.mode = 'shot'; g.camera.reparentTo(g.render); g.camera.setPos(p.center + Vec3(*(sd * (p.terrain.height(sd) + 1.7)))); g.camera.lookAt(p.center + Vec3(*tg), Vec3(*p.art_dir))
    for q in ('high', 'low'):
        menus.apply_quality(g, q)
        for _ in range(4):
            for show in (False, True):
                for n in things:
                    n.show() if show else n.hide()
                measure(f'art corner, {len(things) if show else 0} models')
elif PART == 'r1':
    # Hearth's village from fixed places, to run once with COZY_ART=1 and once without. draw_ms leaves the window's turn on
    # the screen out, so it holds even when another window covers this one
    import math
    go('hearth'); p = g.world.by_id['hearth']; g.mode = 'shot'; g.camera.reparentTo(g.render)

    def spot(m, br, z):
        d = g.world._frame_at(p, m / p.R, math.radians(br)); return Vec3(*(d * (p.terrain.height(d) + z)))
    for q in ('high', 'low'):
        menus.apply_quality(g, q)
        for nm, e, t in (('over the village', (15.5, 165, 2.6), (3, 20, 2.2)), ('at the pad', (6.6, 120, 1.7), (0, 0, 1.7)), ('by the fire', (5.6, 190, 1.7), (9, 222, 1.0)), ('at the tree', (3.5, 262, 1.9), (18, 240, 7.5))):
            a = spot(*e); up = Vec3(a); up.normalize(); g.camera.setPos(p.center + a); g.camera.lookAt(p.center + spot(*t), up); measure(nm)
            ts = []         # steady pace over a long run: the queue to the graphics card is full, so this is its real cost
            for _ in range(9):
                t0 = time.perf_counter()
                for _ in range(12):
                    g.graphicsEngine.renderFrame()
                g.win.getScreenshot()       # waits until the card has really finished
                ts.append((time.perf_counter() - t0) / 12)
            res['rows'][-1]['draw_ms'] = round(min(ts[1:]) * 1000, 1); print('   draw_ms', res['rows'][-1]['draw_ms'], flush=True); save()
elif PART == 'home':
    # inside the cabin with every piece of furniture bought
    g.save['items'][:] = ['cauldron', 'crystal', 'cocoa', 'fern', 'record', 'globe', 'ghost', 'lamp'] + ['decor:' + d for d in ('aquarium', 'jukebox', 'arcade', 'telescope', 'beanbag', 'planetlamp', 'bonsai', 'rocket', 'piano', 'startree')]
    go('hearth'); g.enter_home()
    for q in ('high', 'low'):
        menus.apply_quality(g, q)
        for nm, x, y, h, p in (('cabin from the door', 8.6, -6.0, 50, -12), ('cabin lounge', -1.6, -1.2, 95, -8), ('cabin from the fire', -8.0, 0, -90, 0)):
            g.body.setPos(g.home.root.getPos() + Vec3(x, y, 1.7)); g.body.setH(h); g.pitch = p; g.head.setP(p); measure(nm)
            ts = []         # steady pace over a long run: the queue to the graphics card is full, so this is its real cost
            for _ in range(9):
                t0 = time.perf_counter()
                for _ in range(12):
                    g.graphicsEngine.renderFrame()
                g.win.getScreenshot()       # waits until the card has really finished
                ts.append((time.perf_counter() - t0) / 12)
            res['rows'][-1]['draw_ms'] = round(min(ts[1:]) * 1000, 1); print('   draw_ms', res['rows'][-1]['draw_ms'], flush=True); save()
elif PART == 'match':
    go('lumen')
    for key in ('match', 'catalog'):
        if key == 'match':
            g.start_match()
        else:
            g.act(('catalog',))
        spin(2.5); measure(key + ' stage'); measure(key + ' stage'); g.close_stage(); spin(2.0)
elif PART == 'shop':
    go('bazaar')
    for _ in range(PASSES):
        hall('shop'); measure('shop hall'); g.leave_hall(); spin(1.5)
elif PART == 'ships':
    # what the ship itself costs: on the pad, in flight, in the shop's ship aisle and in the hangar. COZY_ART=1 or not
    g.save['ship'] = os.environ.get('PERF_SHIP', 'lantern'); g.apply_ship()
    for _ in range(PASSES):
        go('hearth'); g.board(); spin(1.0); measure('on the pad, on board'); g.ship.hide(); measure('on the pad, ship hidden'); g.ship.show(); space(); g.keys['w'] = True; spin(0.8); measure('in flight'); g.ship.hide(); measure('in flight, ship hidden'); g.ship.show(); g.keys['w'] = False
    go('bazaar'); hall('shop')
    for _ in range(PASSES):
        for nm, x, y, h in (('shop, ship aisle', -10.5, 4.0, 0), ('shop, from the door', 0, 2.0, 20)):
            g.body.setPos(g.inside.node.getPos() + Vec3(x, y, 1.7)); g.body.setH(h); g.pitch = 0; g.head.setP(0); measure(nm)
elif PART == 'orbit':
    # close above the air of a world, where the planet, its air and its ring fill the view
    space()
    for _ in range(PASSES):
        for pid in PLANETS:
            p = g.world.by_id[pid]; d = Vec3(*[float(x) for x in g.world._landmark_dir(p)]); s = -p.center; s.normalize()
            off = d * 0.5 + s; off.normalize()
            g.ship.setPos(p.center + off * p.R * 2.3); g.ship.lookAt(p.center + d * p.R * 0.6, d); g.ship_landed = False
            g.ship_vel = Vec3(0); g.flight.cam_off = None; spin(0.5)
            g.ship.setPos(p.center + off * p.R * 2.3); g.ship_vel = Vec3(0); measure(f'{pid} orbit')
elif PART == 'cities':
    # the main street and the square of each city, where its people are. PERF_CITIES=<genre>,<genre>
    WORLD = dict(horror='hollowmoon', pvp='ironpeak', open='bloomfall', cozy='kettle', puzzle='tessera', platformer='skyhop')
    for gen in os.environ.get('PERF_CITIES', 'cozy,pvp').split(','):
        go(WORLD[gen]); hall(gen); spin(2.0); c = g.halls[gen].city; px, py = c.plaza or (0, c.y0 + 60)
        for _ in range(PASSES):
            g.halls[gen].travel_to(0, c.y0 + 9, 0); measure(f'{gen} street'); g.halls[gen].travel_to(px, py - 30, 0); measure(f'{gen} square')
        g.leave_hall(); spin(1.5)
elif PART == 'walk':
    # Kettleton on foot through all its districts and through some doors, PASSES times: every frame over 50 ms, and the memory after each round
    from cozy.halls import HALL_POS
    ROUTE = ((0, 9), (0, 100), (0, 214), (-106, 217), (-106, 128), (-136, 133), (-152, 165), (-138, 199), (-106, 212), (0, 217), (0, 300), (0, 349), (0, 222), (106, 217), (112, 160), (136, 150), (136, 205), (112, 90), (146, 84), (127, 36), (106, 36), (0, 36), (-106, 36), (-136, 40), (-140, 70), (-106, 88), (-30, 90))
    GEN = os.environ.get('PERF_CITY', 'cozy')                        # another city: PERF_CITY=<genre>, and PERF_ROUTE='u,v;u,v;...' for the way through it
    if os.environ.get('PERF_ROUTE'):
        ROUTE = tuple(tuple(float(q) for q in p.split(',')) for p in os.environ['PERF_ROUTE'].split(';'))
    if os.environ.get('PERF_TOP'):                                   # keep the window in sight: Windows gives a covered one only some seven pictures a second
        from panda3d.core import WindowProperties
        wp = WindowProperties(); wp.setZOrder(WindowProperties.Z_top); g.win.requestProperties(wp); spin(0.5)
    # a hidden picture is never shown, so the graphics card's queue would grow until the driver stops for seconds; every frame waits for its own (Panda's own gl-finish waits after every step: useless)
    finish = ctypes.windll.opengl32.glFinish if os.environ.get('COZY_HIDDEN') else lambda: None
    import collections, gc, threading; seen, clean, deep, clock, total = [], [], [], [0], collections.Counter(); me = threading.main_thread().ident

    def watch():                                                     # what every thread is at, a hundred times a second
        import native_stack; since = 0
        while True:
            time.sleep(0.01); since += 1
            if clock[0] and time.perf_counter() - clock[0] > 0.4 and since > 25:                  # a long one: look into the compiled parts as well
                since = 0; deep.append(native_stack.names(native_stack.look(me), 45))
            names = {t.ident: t.name for t in threading.enumerate()}
            for who, f in sys._current_frames().items():
                if who == threading.get_ident():
                    continue
                out = []
                while f is not None and len(out) < 5:
                    q = f.f_code; out.append(f'{os.path.basename(q.co_filename)[:-3]}.{q.co_name}:{f.f_lineno}'); f = f.f_back
                seen.append((time.perf_counter(), 'MAIN' if who == me else names.get(who, '?'), ' < '.join(out)))
    gc.callbacks.append(lambda when, info: clean.append((time.perf_counter(), when, info.get('generation'), info.get('collected'))))
    if os.environ.get('PERF_WHY'):
        threading.Thread(target=watch, daemon=True).start()
    go(dict(horror='hollowmoon', pvp='ironpeak', open='bloomfall', cozy='kettle', puzzle='tessera', platformer='skyhop')[GEN]); hall(GEN); spin(2.0); h = g.halls[GEN]; c = h.city; rounds = []
    for r in range(int(os.environ.get('PERF_ROUNDS', 2))):
        slow, n, doors, every = [], 0, [], []
        lo, hi = (int(q) for q in os.environ.get('PERF_LEGS', '0,99').split(','))          # only these legs of the walk, for a quick look
        if os.environ.get('PERF_PARTS'):                             # what each part of the picture costs while standing still: hide it and look
            def cost(k=8):
                e = []
                for _ in range(k):
                    t = time.perf_counter(); g.taskMgr.step(); u = time.perf_counter(); finish(); e.append((time.perf_counter() - t, u - t))
                return statistics.median(q[0] for q in e) * 1000, statistics.median(q[1] for q in e) * 1000
            things = {f'render/{q.getName()}': q for q in g.render.getChildren()}; things |= {f'2d/{q.getName()}': q for q in g.aspect2d.getChildren()}; things['2d'] = g.render2d; things['hall'] = h.root; things |= {f'hall/{q.getName()}': q for q in h.root.getChildren()}
            things = {k: q for k, q in things.items() if not q.isStashed() and not q.isHidden() and not q.isAncestorOf(g.camera)}; h.travel_to(0, c.y0 + 150, 0); spin(3.0); diff = collections.defaultdict(list); full = []
            for _ in range(3):
                for k, q in things.items():
                    p1 = cost(); q.hide(); p2 = cost(); q.show(); full.append(p1); diff[k].append((p1[0] - p2[0], p1[1] - p2[1]))
            print('PARTS standing', [round(statistics.median(q[i] for q in full), 1) for i in (0, 1)], {k: [round(statistics.median(q[i] for q in v), 1) for i in (0, 1)] for k, v in sorted(diff.items(), key=lambda t: -statistics.median(q[0] for q in t[1])) if abs(statistics.median(q[0] for q in v)) > 0.3})
        if os.environ.get('PERF_COUNT'):                             # how many pieces are sent to the card, and of what, from a few places along the way
            from panda3d.core import LODNode, Point3
            def count(q, seen, name, deep):
                n = q.node()
                if n.isOverallHidden() or q.isStashed() or q.isHidden(g.cam.node().getCameraMask()):
                    return
                if q != h.root:
                    b = n.getBounds()
                    if b.isEmpty() and not n.isGeomNode():
                        return
                    if not b.isEmpty() and not b.isInfinite():
                        b = b.makeCopy(); b.xform(q.getParent().getMat(g.cam)); 
                        if not g.camLens.makeBounds().contains(b):
                            return
                if n.isGeomNode():
                    seen[name][0] += n.getNumGeoms(); seen[name][1] += sum(e.getPrimitive(0).getNumFaces() for e in n.getGeoms() if e.getNumPrimitives())
                kids = q.getChildren()
                if isinstance(n, LODNode):
                    d = (q.getRelativePoint(g.cam, Point3(0)) - n.getCenter()).length(); kids = [k for i, k in enumerate(q.getChildren()) if i < n.getNumSwitches() and n.getOut(i) <= d < n.getIn(i)]
                for k in kids:
                    count(k, seen, f'{name}/{k.getName()}' if deep else name, deep - 1 if deep else 0)
            for u, v, a in ((0, 9, 0), (0, 100, 0), (72, 100, 0), (-72, 100, 0), (0, 150, 180), (36, 190, 90)):
                h.travel_to(u, c.y0 + v, a); spin(1.5); seen = collections.defaultdict(lambda: [0, 0]); count(h.root, seen, '', int(os.environ['PERF_COUNT'])); e = []
                for _ in range(40):
                    t = time.perf_counter(); g.taskMgr.step(); finish(); e.append((time.perf_counter() - t) * 1000)
                print('COUNT', (u, v, a), round(statistics.median(e), 1), 'ms', [sum(q[i] for q in seen.values()) for i in (0, 1)], '; '.join(f'{k} {q[0]} {q[1] // 1000}k' for k, q in sorted(seen.items(), key=lambda t: -t[1][0])[:26]))
            os._exit(0)
        if os.environ.get('PERF_SETS'):                              # what each kind of thing in the city costs from two places: all of a kind hidden together, in turns with nothing hidden
            import re
            import numpy as np
            for u, v, a in ((0, 9, 0), (0, 100, 0)):
                h.travel_to(u, c.y0 + v, a); spin(2.0); got = {}
                kinds = collections.defaultdict(list)
                for q in c.node.getChildren():
                    k = re.sub(r'[-0-9].*', '', q.getName()); n = ''.join(q.getName().split('-')[:2]).rstrip('0123456789-') if k == 'body' else k; kinds['people' if k in ('walker', 'stroller', 'idler', 'resident', 'person', 'folk') or q.getName().startswith('folk') else n].append(q)
                def one(m=6):
                    e, w = [], []
                    for _ in range(m):
                        t = time.perf_counter(); g.graphicsEngine.renderFrame(); x = time.perf_counter(); finish(); e.append(x - t); w.append(time.perf_counter() - t)
                    return np.array([statistics.median(e), statistics.median(w)]) * 1000
                full = []
                for k, some in kinds.items():
                    if len(some) < 1:
                        continue
                    d = []
                    for _ in range(4):
                        p1 = one(); full.append(p1); up = [q for q in some if not q.isStashed()]; [q.stash() for q in up]; p2 = one(); [q.unstash() for q in up]; d.append(p1 - p2)
                    got[k] = (np.median(d, 0).round(2).tolist(), len(some))
                print('SETS', (u, v, a), 'all [program, with the card]', np.median(full, 0).round(1).tolist(), {k: v for k, v in sorted(got.items(), key=lambda t: -t[1][0][1])[:16]})
            os._exit(0)
        if os.environ.get('PERF_PROFILE'):                           # which functions the time goes to: standing, then walking up the avenue
            import cProfile, pstats
            for what, pace in (('standing', 0.0), ('walking', 0.16)):
                h.travel_to(0, c.y0 + 100, 0); spin(3.0); pr = cProfile.Profile(); e, w = [], []
                for k in range(150):
                    y = c.y0 + 100 + pace * k; g.body.setPos(HALL_POS + Vec3(0, y, h.ground(0, y, 50) + 1.7)); g.vel = Vec3(0); g.vz = 0.0
                    t = time.perf_counter(); pr.enable(); g.taskMgr.step(); pr.disable(); u = time.perf_counter(); finish(); e.append((time.perf_counter() - t) * 1000); w.append((time.perf_counter() - u) * 1000)
                st = pstats.Stats(pr).stats; print('PROFILE', what, 'median', round(statistics.median(e), 1), 'waiting for the card', round(statistics.median(w), 1), 'most', round(max(e)))
                for name, i, n in (('own', 2, 22), ('with what it calls', 3, 26)):
                    print('  ', name, '; '.join(f'{os.path.basename(k[0])[:-3]}.{k[2][:44]} {v[i] / 150 * 1000:.2f} x{v[0] / 150:.0f}' for k, v in sorted(st.items(), key=lambda q: -q[1][i])[:n]))
            os._exit(0)
        for (a, b), (a2, b2) in list(zip(ROUTE, ROUTE[1:]))[lo:hi]:
            long = math.hypot(a2 - a, b2 - b); s = 0.0; g.body.setH(math.degrees(math.atan2(-(a2 - a), b2 - b))); last = time.perf_counter(); cpu = time.process_time()
            while s < long:
                x, y = a + (a2 - a) * s / long, c.y0 + b + (b2 - b) * s / long; g.body.setPos(HALL_POS + Vec3(x, y, h.ground(x, y, 50) + 1.7)); clock[0] = time.perf_counter(); g.vel = Vec3(0); g.vz = 0.0; g.taskMgr.step(); finish()
                now = time.perf_counter(); dt = now - last; last = now; s += float(os.environ.get('PERF_PACE', 8)) * min(dt, 0.1); n += 1; every.append(dt)
                if dt > 0.05:
                    slow.append((round(x), round(y - c.y0), round(dt * 1000), round((time.process_time() - cpu) * 1000)))          # the last: how long this program itself was at work; far less means Windows held it up
                if dt > 0.09 and os.environ.get('PERF_WHY'):
                    q = collections.Counter((w, s) for _, w, s in list(seen)); print('LONG', round(x), round(y - c.y0), round(dt * 1000), 'ms', 'clean-up', [(e[1], e[2], round((e[0] - now + dt) * 1000), e[3]) for e in clean]); [print('    ', v, *k) for k, v in q.most_common(3)]; [print('   DEEP', ' | '.join(e)) for e in deep[:12]]; deep.clear()
                if os.environ.get('PERF_WHY'):
                    [total.update([s]) for _, w, s in list(seen) if w == 'MAIN']
                seen.clear(); clean.clear(); cpu = time.process_time()
        print('TASKS', [(t.getName(), round(t.getAverageDt() * 1000, 2)) for t in sorted(g.taskMgr.getAllTasks(), key=lambda t: -t.getAverageDt())[:12]])
        clock[0] = 0; [print('WHERE', round(100 * v / total.total(), 1), '%', s) for s, v in total.most_common(45)]
        for k in (os.environ.get('PERF_DOORS', 'bakery,cats,cinema').split(',') if c.big is not None else ()):
            d = c.big.doors[k]; h.travel_to(d['x'] + d['fx'] * 14, d['y'] + d['fy'] * 14, d['deg']); spin(2.0); h.travel_to(d['x'] + d['fx'] * 3, d['y'] + d['fy'] * 3, d['deg']); walk = spin(1.5); t = time.perf_counter(); g.act(('place', k)); fr = []
            while getattr(g.inside, 'key', None) != k and time.perf_counter() - t < 9:
                fr += spin(0.02)
            into = time.perf_counter() - t; after = spin(1.0); g.act(('leave_hall',)); back = spin(2.0); doors.append((k, dict(before=round(max(walk) * 1000), into_s=round(into, 2), veil=round(max(fr) * 1000), inside=round(max(after) * 1000), back=round(max(back) * 1000))))
        row = dict(scene='walk', round=r, quality=g.save['quality'], frames=n, median_ms=round(statistics.median(every) * 1000, 1), over_50=len(slow), jumps=[q for q in slow if q[2] > max(50, 3000 * statistics.median(every))], p95_ms=round(sorted(every)[int(len(every) * 0.95)] * 1000, 1), over_100=sum(e > 0.1 for e in every), worst_ms=round(max(every) * 1000), doors=doors, memory=memory_mb()); res['rows'].append(row); print(row, flush=True); save()
elif PART == 'split':
    go('hearth'); split('hearth village')
    go('hollowmoon'); hall('horror'); split('horror hall')
else:
    for pid, gen in (('hollowmoon', 'horror'), ('bloomfall', 'open'), ('bazaar', 'shop')):
        go(pid); hall(gen); measure(f'{gen} arrival')
        if gen != 'shop':
            measure(f'{gen} city')
            if gen == 'open':
                for q in ('low', 'medium'):
                    menus.apply_quality(g, q); measure('open city')
                menus.apply_quality(g, 'high')
        g.leave_hall(); spin(1.5)
a = SceneGraphAnalyzer(); a.addNode(g.render.node())
res['scene_total'] = dict(geoms=a.getNumGeoms(), geom_nodes=a.getNumGeomNodes(), vertices=a.getNumVertices(), texture_mb=round(a.getTextureBytes() / 2**20))
save(); print('startup', res['startup_s'], res['scene_total'], res.get('hall_freeze_s'), res['memory_start'])
os._exit(0)
