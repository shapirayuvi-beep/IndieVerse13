"""Find where the game stops for a moment, the way a player meets it, and what it was doing then:

    cd game && COZY_ART=1 py -3.13 tools/stall_why.py [world,world] [seconds on foot before the door]

For every world: arrive in the ship, step out, wait, go through its door, stay, come out. Prints every frame longer than
STALL ms with the place in the code where most of it was spent. PERF_QUALITY=low|high. Run it alone.
"""
import collections, os, sys, threading, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
from panda3d.core import Vec3, loadPrcFileData
loadPrcFileData('', 'window-title IndieVerse stall\nwin-size 1600 900\nsync-video 0\naudio-library-name null\nmodel-path $MAIN_DIR\ntextures-power-2 none\nframebuffer-multisample 0\nmultisamples 0')
if os.environ.get('COZY_HIDDEN'):
    loadPrcFileData('', 'window-type offscreen')
from cozy import ahead, autotest, menus
from cozy.game import Game
STALL = float(os.environ.get('STALL', 60))
WORLDS = (sys.argv[1] if len(sys.argv) > 1 else 'hollowmoon,ironpeak').split(','); WAIT = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
autotest.run = lambda g: None
g = Game(True); menus.apply_quality(g, os.environ.get('PERF_QUALITY', 'low'))
main = threading.main_thread().ident; stacks = []; T = time.perf_counter


def watch():
    while True:
        time.sleep(0.008); fr = sys._current_frames(); now = T(); f = fr.get(main); names = []
        now_on = ahead._now; b = [fr[t.ident] for t in threading.enumerate() if now_on is not None and t is now_on.thread and t.ident in fr]      # two builders may be under way, only one has the turn
        def path(f):
            out = []
            while f is not None:
                c = f.f_code
                if 'cozy' in c.co_filename or not out:
                    out.append(f'{Path(c.co_filename).stem}.{c.co_name}:{f.f_lineno}')
                f = f.f_back
            return out
        names = path(f)
        if any('ahead.step' in n for n in names) and b:
            names = ['BUILD'] + path(b[-1])
        stacks.append((now, ' < '.join(names[:6])))


threading.Thread(target=watch, daemon=True).start()


def spin(sec, name):
    t0 = a = T(); n = 0; worst = 0; lost = 0
    while T() - t0 < sec:
        stacks.clear(); g.taskMgr.step(); b = T(); d = (b - a) * 1000; n += 1; worst = max(worst, d)
        if d > STALL:
            lost += d; c = collections.Counter(s for _, s in list(stacks)); k = sum(c.values()) or 1
            print(f'  {name} +{a - t0:.1f}s: {d:.0f} ms'); [print(f'      {v * 100 // k}% {s}') for s, v in c.most_common(3)]
        a = b
    print(f'{name}: worst {worst:.0f} ms, {n / sec:.0f} fps, stalls total {lost:.0f} ms', flush=True)


spin(float(os.environ.get('FIRST', 3)), 'start')
for pid in WORLDS:
    p = g.world.by_id[pid]
    if g.mode == 'foot':
        g.board()
    g.travel(pid); t = T()
    print('==', pid)
    while g.mode == 'auto' and T() - t < 20:
        spin(1.0, 'flight')
    spin(0.5, 'landed'); g.disembark() if g.mode == 'ship' else None
    spin(WAIT, 'step out')
    key = getattr(p, 'hall_key', None)
    if pid == 'hearth':
        g.enter_home(); spin(3, 'cabin in'); g.leave_home(); spin(2.5, 'cabin out'); continue
    if key is None:
        continue
    g.enter_hall(key); t = T()
    while g.inside is None and T() - t < 40:
        spin(0.5, 'veil')
    print(f'{key}: from E to standing inside {T() - t:.1f} s', flush=True); spin(4, 'inside'); h = g.inside
    if getattr(h, 'door', None) is not None:
        h.travel_to(h.door.x + h.door.fx * 20, h.door.y + h.door.fy * 20, h.door.deg); spin(6, 'near the room'); t = T(); g.enter_room()
        while g.inside is h and T() - t < 20:
            spin(0.2, 'veil')
        print(f'{key}: into the room {T() - t:.1f} s', flush=True); spin(1.5, 'in the room'); g.leave_hall(); spin(2, 'back in the street')
    g.leave_hall(); spin(2.5, 'door out')
os._exit(0)
