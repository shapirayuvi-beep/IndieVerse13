"""Walks a grown city without anybody at the keys: can you get everywhere, does anybody stand in a wall, what does the crowd cost?

    cd game && COZY_ART=1 py -3.13 tools/check_town.py cozy [map.png]        ends with a list of what is wrong (nothing listed: all good)"""
import math
import os
import sys
import time
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import peek_hall as P          # noqa: E402  (also turns the save folder away from the player's own)
from panda3d.core import PNMImage, Filename, Point3, Vec3          # noqa: E402

STEP_ = 0.75


def flood(h, x0, y0):
    """all you can walk to from here: {(i, j): heights}"""
    z = h.ground(x0, y0, 5); seen = {(0, 0): [z]}; q = deque([(0, 0, z)])
    while q:
        i, j, z = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = (i + a, j + b); x, y, zz, ok = x0 + i * STEP_, y0 + j * STEP_, z, True
            for _ in range(3):                                    # in steps no longer than the ones you take
                x, y = x + a * STEP_ / 3, y + b * STEP_ / 3; cx, cy = h.collide(x, y, zz)[:2]
                if abs(cx - x) + abs(cy - y) > 0.12:
                    ok = False; break
                zz = h.ground(x, y, zz)
            if ok and all(abs(zz - s) > 0.8 for s in seen.get(k, ())):
                seen.setdefault(k, []).append(zz); q.append((*k, zz))
    return seen


if __name__ == '__main__':
    genre = sys.argv[1]; g = P.Peek(genre); g.sfx = lambda *a, **k: None; g.mode = 'home'
    from cozy import assets3d
    from cozy.cities import City
    from cozy.cities_art import NEEDED
    from cozy.halls import HALL_POS, Hall
    [assets3d.load(n) for n in NEEDED.get(genre, ())] if assets3d.on() else None
    h = Hall(g, genre); h.root.show(); h.rects, h.plats, h.circles, h.items, h.lamps, h.springs, h.steam, h.spin, h.bob, h.floor_fn, h.cross = [], [], [], [], [], [], [], [], [], None, None
    c = h.town = City(h, 150.0); h._build_city(); h._index(); g.inside = h; F = c.folk; bad = []; y0 = c.y0; print('CITY', type(h.city).__name__, 'bounds', c.bounds, 'residents', F.count())
    LIVE = os.environ.get('TOWN_LIVE')          # only the two minutes of life
    t = time.perf_counter(); seen = {} if LIVE else flood(h, 0.0, y0 + 3.0); print('FLOOD', len(seen), 'spots', round(time.perf_counter() - t, 1), 's')

    if LIVE:
        from types import SimpleNamespace as NS; g.ui = NS(toast=lambda *a, **k: print('TOAST', a[0]), open=False); ms = []
        F.news.wait = 5.0
        for i in range(2400):                                         # two minutes of life, walking up the avenue and round the river
            a = i / 2400; p = Point3(0.5, y0 + 5 + 250 * min(1, a * 1.6), 0) if a < 0.62 else Point3((a - 0.62) * 300, y0 + 253, 0); p.z = h.ground(p.x, p.y, 50); g.body.setPos(HALL_POS + p + Vec3(0, 0, 1.7)); t = time.perf_counter(); F.update(0.05, p); ms.append((time.perf_counter() - t) * 1000)
        ms.sort(); print('CROWD ms median', round(ms[1200], 2), 'p99', round(ms[2376], 2), 'worst', round(ms[-1], 2))
        sys.stdout.flush(); os._exit(0)

    def reach(x, y, z, r):
        i, j = x / STEP_, (y - y0 - 3.0) / STEP_; n = int(r / STEP_) + 1
        return any(math.hypot(a - i, b - j) * STEP_ <= r and any(abs(s - z) < 2.6 for s in seen.get((a, b), ())) for a in range(int(i) - n, int(i) + n + 2) for b in range(int(j) - n, int(j) + n + 2))
    for k, d in c.big.doors.items():
        if not reach(d['x'] + d['fx'] * 1.6, d['y'] + d['fy'] * 1.6, d['z'], 1.0):
            bad.append(('door', k, round(d['x'], 1), round(d['y'] - y0, 1)))
    for i in c.items:
        if i[0].z > -50 and not reach(i[0].x, i[0].y, i[0].z - 1.3, i[3]):
            bad.append(('item', i[1], round(i[0].x, 1), round(i[0].y - y0, 1), round(i[0].z, 1)))
    for s in c.shrines:
        if not reach(s['x'], s['y'], s['z'], 4):
            bad.append(('shrine', s['name'], round(s['x'], 1), round(s['y'] - y0, 1)))
    from cozy.townrooms import WAYS
    mine = {q['key'] for q in F.plan.PLACES}
    for w, v in WAYS.items():
        if w not in mine:
            continue
        for n, (u, vv, hd, words) in v.items():
            x, y = u, y0 + vv; z = h.ground(x, y, 50); q = h.collide(x, y, z)
            if abs(q[0] - x) + abs(q[1] - y) > 0.3 or not reach(x, y, z, 0.8):
                bad.append(('way', w, n, u, vv, round(z, 2), 'moves', round(q[0] - x, 1), round(q[1] - y, 1)))

    def stuck(x, y, z, own=0.0):
        """how far a wall pushes somebody who stands here (their own ring does not count)"""
        keep = h._gc; h._gc = {k: [o for o in v if own == 0 or math.hypot(o[0] - x, o[1] - y) > 0.05] for k, v in keep.items() if k == h._cell(x, y)}; q = h.collide(x, y, z); h._gc = keep; return math.hypot(q[0] - x, q[1] - y)
    for s in F.people:
        if stuck(s.x, s.y, s.z, 1) > 0.15:
            bad.append(('person', s.q['name'], s.q['at'], round(stuck(s.x, s.y, s.z, 1), 2)))
    for n, s in enumerate(F.scenes):
        if stuck(s['x'], s['y'], s['f'].node.getZ(), 1) > 0.15:
            bad.append(('scene', n, s['x'], round(s['y'] - y0, 1), round(stuck(s['x'], s['y'], s['f'].node.getZ(), 1), 2)))
    done = set()
    for w in F.walkers:
        for d in (-1, 1):
            key = (id(w['path']) if False else tuple(w['path'].P[0]), d)
            if key in done:
                continue
            done.add(key); s = 0.0; hit = []
            while s < w['path'].long:
                x, y, dx, dy = w['path'].at(s); side = abs(w['side']) * d; x, y = x + dy * side, y - dx * side; z = F.high(x, y, w['deck'])
                if stuck(x, y, z) > 0.35:
                    hit.append((round(x), round(y - y0)))
                s += 1.0
            if hit:
                bad.append(('walk', tuple(round(float(v), 1) for v in w['path'].P[0] - (0, y0)), d, len(hit), hit[:9]))
    T = F.tram; s = 0.0; hit = []
    while s < T.path.long:
        x, y, _, _ = T.path.at(s)
        if stuck(x, y, F.high(x, y, True)) > 0.2:
            hit.append((round(x), round(y - y0)))
        s += 1.0
    bad += [('tram', len(hit), hit[:12])] if hit else []
    for k, (u, v, r, n) in enumerate(F.plan.CHILDREN):
        hit = [i for i in range(16) if stuck(u + math.cos(i / 16 * math.tau) * r, y0 + v + math.sin(i / 16 * math.tau) * r, h.ground(u, y0 + v, 50)) > 0.3]
        bad += [('children', k, u, v, hit)] if len(hit) > 0 else []
    if len(sys.argv) > 2:
        x0, _, x1, yy = c.bounds; W, H_ = int((x1 - x0) / STEP_) + 2, int((yy - y0) / STEP_) + 8; im = PNMImage(W, H_)
        for (i, j), zs in seen.items():
            a, b = int(i - x0 / STEP_), H_ - 3 - j
            if 0 <= a < W and 0 <= b < H_:
                z = max(zs); im.setXel(a, b, 0.35 + min(0.5, max(0, z) / 12), 0.6 if len(zs) == 1 else 0.2, 0.35 if z > -1 else 0.9)
        im.write(Filename.fromOsSpecific(os.path.abspath(sys.argv[2])))
    print('WRONG', len(bad)); [print('  ', *b) for b in bad]; sys.stdout.flush(); os._exit(0)
