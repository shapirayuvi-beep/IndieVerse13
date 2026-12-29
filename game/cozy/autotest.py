"""Scripted run used to test the game headless: takes screenshots of each part."""
import os
import math
from panda3d.core import Filename, Vec3
from direct.gui.DirectGui import DGG

OUT = os.environ.get('COZY_SHOTS', '/tmp/shots')


class StepClock:
    """Test time that never jumps: a long frame (a hall being built) counts as MAX_STEP seconds at most, so the steps
    after it do not all run in one frame behind the fade."""
    MAX_STEP = 0.1

    def __init__(self):
        self.t = 0.0; self._last = None

    def now(self, real):
        """Advance to the task's real time and return the test time."""
        if self._last is not None:
            self.t += min(self.MAX_STEP, max(0.0, real - self._last))
        self._last = real
        return self.t


def run(g):
    os.makedirs(OUT, exist_ok=True)
    steps = []
    clock = StepClock()
    t = [1.5]

    def at(delay, fn):
        t[0] += delay; steps.append((t[0], fn))

    def until(cond, limit=90.0):
        """the steps after this one wait until cond() is true (a city that is being built takes as long as it takes), or for limit seconds of real time"""
        import time
        w = dict(t=None)

        def f():
            w['t'] = w['t'] or time.monotonic()
            if not cond():
                if time.monotonic() - w['t'] < limit:
                    return 'wait'
                print('WAITED IN VAIN for', getattr(cond, '__name__', 'a step'))
        at(0.05, f)

    def shot(name):
        return lambda: g.win.saveScreenshot(Filename.fromOsSpecific(os.path.join(OUT, name + '.png')))

    def look(h=0, p=0):
        def f():
            g.body.setH(g.body, h); g.pitch = p; g.head.setP(p)
        return f

    def walk(on=True):
        return lambda: g.keys.__setitem__('w', on)

    def hall_tour():
        import math as _m
        if os.environ.get('COZY_DOORDBG'):
            for pl in g.world.planets:
                if not hasattr(pl, 'hall_door'):
                    continue
                pos = pl.hall_door[0]
                print('DOOR', pl.id, 'landmark', round((pl.landmark_pos - pos).length(), 1), 'pad', round((pl.pad_point - pos).length(), 1),
                      'look->landmark', round((pl.hall_look - pl.landmark_pos).length(), 1),
                      sorted((round((it.pos - pos).length(), 1), it.prompt) for it in pl.interactables)[:4])
                ex = g._hall_exit_spot(pl)
                print('EXIT', pl.id, sorted(round((it.pos - ex).length(), 1) for it in pl.interactables)[:3], 'landmark', round((pl.landmark_pos - ex).length(), 1))

        def H(gen):
            # the city, or the room in it when you are inside
            h = g.halls[gen]; h.need_city()
            if g.inside is h.room and h.room is not None:
                return h.room
            return h

        def into_room(gen):
            r = g.halls[gen].the_room(); g.enter_room()
            if r.ahead is None or r.ahead.done:
                r.prebuild()
            r.ahead.finish()

        def hstand(gen, x, y, h, p=0, z=None, quick=False):
            def f():
                hall = H(gen)
                zz = hall.ground(x, y, 50) if z is None else z
                g.body.setPos(hall.root.getPos() + Vec3(x, y, zz + 1.7)); g.body.setH(h); g.pitch = p; g.head.setP(p); g.vz = 0.0
            return f

        def look_at(gen, tx, ty, tz):
            def f():
                hall = H(gen); pp = g.body.getPos(hall.root)
                dx, dy, dz = tx - pp.x, ty - pp.y, tz - pp.z
                g.body.setH(_m.degrees(_m.atan2(-dx, dy))); g.pitch = _m.degrees(_m.atan2(dz, _m.hypot(dx, dy))); g.head.setP(g.pitch)
            return f

        views = {
            'horror': [('foyer', 0, 2.5, 0, 6, None), ('balcony', 0, 12.8, 180, -14, 3.4), ('library', -11.5, 3.0, 27, 2, None),
                       ('portraits', 0, 15.0, 0, 4, None), ('ballroom', 0, 27.5, 0, 4, None), ('lectern', -5.0, 3.0, 90, -4, None)],
            'pvp': [('tunnel', 0, 2.5, 0, 4, None), ('arena', 0, 14.0, 0, 8, None), ('side', -12, 22, -56, 6, None), ('stands', 0, 28, 180, 14, None)],
            'open': [('lodge', 0, 2.0, 0, 2, None), ('valley', 0, 10.5, 0, 3, None), ('hill', -20, 36, -35, -2, None), ('river', 12, 26, 20, 2, None)],
            'cozy': [('entrance', 0, 2.5, 0, 4, None), ('market', -20, 4, -40, 2, None), ('teabar', 0, 34, 0, 0, None), ('stall', 6, 10, 75, 0, None)],
            'puzzle': [('corridor', 0, 2.0, 0, 8, None), ('dome', 0, 9.0, 0, 18, None), ('tiles', 7.0, 12.0, 32, -14, None), ('gears', -6, 30, 40, 8, None)],
            'platformer': [('entrance', 0, 2.5, 0, 10, None), ('course', 9, 4, 28, 28, None), ('top', 0, 0, 0, -25, 'top')],
        }
        only = os.environ.get('COZY_HALL')
        for pid, gen in (('hollowmoon', 'horror'), ('ironpeak', 'pvp'), ('bloomfall', 'open'), ('kettle', 'cozy'), ('tessera', 'puzzle'), ('skyhop', 'platformer')):
            if only and gen != only:
                continue
            quick = bool(os.environ.get('COZY_PEEK'))             # only the room, no city, no play: for looking at it while it is being made
            if quick:
                at(0.1, (lambda gg=gen: (setattr(g, 'mode', 'foot'), g.camera.reparentTo(g.head), g.camera.setPosHpr(0, 0, 0, 0, 0, 0), g.enter_hall(gg)))); at(1.0, lambda gg=gen: H(gg)); at(1.5, lambda gg=gen: into_room(gg)); at(1.5, shot(f'91_{gen}_in'))
                for name, x, y, h, p, z in views[gen]:
                    at(0.1, (lambda gg=gen: (lambda c, hh: (g.body.setPos(hh.root.getPos() + Vec3(c[0], c[1] - 0.6, c[2] + 1.7)), g.body.setH(180), g.head.setP(-25)))(g.halls[gg].course[-2], g.halls[gg])) if z == 'top' else hstand(gen, x, y, h, p, z, True)); at(0.5, shot(f'92_{gen}_{name}'))
                at(0.2, lambda: g.leave_hall()); at(1.2, lambda: g.leave_hall()); at(1.0, lambda: None); continue
            at(0.2, (lambda p=pid: g.teleport(p))); at(2.2, lm_door(pid)); at(0.8, shot(f'90_{gen}_door'))
            at(0.2, (lambda gg=gen: (setattr(g, 'mode', 'foot'), g.camera.reparentTo(g.head), g.camera.setPosHpr(0, 0, 0, 0, 0, 0), g.enter_hall(gg))))
            at(1.0, lambda gg=gen: H(gg)); at(2.0, shot(f'90b_{gen}_arrive')); at(0.2, lambda gg=gen: g.halls[gg].travel_to(*g.halls[gg].door.outside()[:2], g.halls[gg].door.deg)); at(0.8, shot(f'90c_{gen}_room_door'))
            at(0.2, lambda gg=gen: into_room(gg)); at(2.0, shot(f'91_{gen}_in'))
            for name, x, y, h, p, z in views[gen]:
                if z == 'top':
                    at(0.1, (lambda gg=gen: (lambda c: hstand(gg, c[0], c[1] - 0.6, 180, -25, c[2])())(H(gg).course[-2])))
                else:
                    at(0.1, hstand(gen, x, y, h, p, z))
                at(0.8, shot(f'92_{gen}_{name}'))
            at(0.1, lambda gg=gen: H(gg).action(('start',)))
            if gen == 'horror':
                for k in range(6):
                    at(0.15, (lambda gg=gen, kk=k: (lambda c: hstand(gg, c[0] + 0.6, c[1] + 0.6, 0, -10, c[2])())(H(gg).mg.spots[kk])))
                    if k == 2:
                        at(0.3, shot('93_horror_play'))
                at(0.4, shot('94_horror_done'))
            elif gen == 'pvp':
                at(0.1, hstand(gen, 0, 27.0, 0, 6))
                for k in range(5):
                    at(1.1, (lambda gg=gen: (look_at(gg, *tuple(H(gg).mg.targets[0][1]))() if H(gg).mg.targets else None)))
                    if k == 1:
                        at(0.05, shot('93_pvp_play'))
                    at(0.05, lambda: g._use_key())
                at(0.3, shot('94_pvp_score'))
                at(0.1, lambda gg=gen: setattr(H(gg).mg, 'clock', 40.0)); at(0.3, shot('95_pvp_done'))
            elif gen == 'open':
                at(0.1, hstand(gen, 0, 10.5, 0, 0)); at(0.4, shot('93_open_play'))
                for k in range(8):
                    at(0.12, (lambda gg=gen, kk=k: (lambda c: hstand(gg, c[0] + 1.0, c[1] - 1.0, 0, 0)())(H(gg).mg.spots[kk])))
                    at(0.1, (lambda gg=gen, kk=k: print('RELIC', kk, H(gg).mg.spots[kk], H(gg).player(), sum(H(gg).mg.found))))
                at(0.4, shot('94_open_done'))
            elif gen == 'cozy':
                at(1.2, shot('93a_cozy_intro'))
                at(0.1, lambda gg=gen: H(gg).mg._go())
                at(0.1, hstand(gen, -2.0, 31.0, 0, 7)); at(1.2, shot('93_cozy_play'))
                for k in range(3):
                    at(0.1, (lambda gg=gen: H(gg).action(('add', H(gg).mg.orders[H(gg).mg.order][1][0]))))
                    if k == 0:
                        at(0.1, lambda gg=gen: H(gg).action(('add', 'Mint' if 'Mint' not in H(gg).mg.orders[0][1] else 'Lemon' if 'Lemon' not in H(gg).mg.orders[0][1] else 'Honey')))
                        at(0.6, shot('93b_cozy_half'))
                    at(0.1, (lambda gg=gen: H(gg).action(('add', H(gg).mg.orders[H(gg).mg.order][1][1]))))
                    if k == 0:
                        at(0.6, shot('93c_cozy_ready'))
                    at(0.1, lambda gg=gen: H(gg).action(('steep',)))
                    if k == 0:
                        at(0.6, shot('94_cozy_steep'))
                    at(0.2, lambda gg=gen: H(gg).use())
                    at(1.7, lambda: None)
                at(0.4, shot('95_cozy_done'))
                at(0.1, lambda: g.ui.close())
            elif gen == 'puzzle':
                at(0.1, hstand(gen, 0, 17.0, 0, -30)); at(0.5, shot('93_puzzle_play'))
                at(0.1, hstand(gen, -1.3, 23.7, 0, -30)); at(0.4, shot('94_puzzle_step'))
            elif gen == 'platformer':
                for k in range(0, 19, 3):
                    at(0.15, (lambda gg=gen, kk=k: (lambda c: hstand(gg, c[0], c[1], 0, -10, c[2])())(H(gg).course[kk])))
                at(0.2, (lambda gg=gen: (lambda c: hstand(gg, c[0] - 0.8, c[1] - 0.8, 45, -10, c[2])())(H(gg).course[9])))
                at(0.3, shot('93_platformer_play'))
                at(0.15, (lambda gg=gen: (lambda c: hstand(gg, c[0], c[1], 0, -10, c[2])())(H(gg).course[-1])))
                at(0.4, shot('94_platformer_done'))
            at(0.2, lambda: g.leave_hall()); at(1.6, shot(f'95b_{gen}_street')); at(0.1, lambda gg=gen: print('BACK-IN-CITY', gg, g.inside is g.halls[gg])); at(0.2, lambda: g.leave_hall()); at(1.6, shot(f'96_{gen}_out')); at(0.1, lambda: print('OUTSIDE', g.inside, g.mode))
            at(0.2, lambda: print('MG-RESULT', g.save.d.get('mg_won'), g.save.d.get('mg_best')))

    def lm_door(pid):
        def f():
            g.mode = 'debugcam'
            pl = [x for x in g.world.planets if x.id == pid][0]
            pos, d = pl.hall_door
            up = pos - pl.center; up.normalize()
            to = pl.landmark_pos - pos; to -= up * to.dot(up); to.normalize()
            g.camera.reparentTo(g.render); g.camera.setPos(pos - to * 11 + up * 4.5); g.camera.lookAt(pos + to * 1.5 + up * 2.0, up)
        return f

    def shop_tour():
        import math as _m
        from . import store

        def S():
            return g.halls['shop']

        def sstand(x, y, h, p=0):
            def f():
                hall = S()
                g.body.setPos(hall.root.getPos() + Vec3(x, y, hall.ground(x, y, 50) + 1.7)); g.body.setH(h); g.pitch = p; g.head.setP(p); g.vz = 0.0
            return f

        def rich():
            g.save['points'] = max(g.save['points'], 30000); g._refresh_hud()

        def facade(pid, name):
            def f():
                g.mode = 'debugcam'
                pl = [x for x in g.world.planets if x.id == pid][0]
                c = pl.landmark_pos; up = pl.landmark_up
                pos, d = pl.hall_door
                to = c - pos; to -= up * to.dot(up); to.normalize()
                side = up.cross(to); side.normalize()
                g.camera.reparentTo(g.render); g.camera.setPos(c - to * 30 + side * 12 + up * 9); g.camera.lookAt(c + up * 6, up)
            return f
        back = lambda: (setattr(g, 'mode', 'foot'), g.camera.reparentTo(g.head), g.camera.setPosHpr(0, 0, 0, 0, 0, 0))
        for pid in ('bazaar', 'hollowmoon', 'ironpeak', 'bloomfall', 'kettle', 'tessera', 'skyhop'):
            at(0.2, (lambda p=pid: g.teleport(p))); at(1.8, facade(pid, pid)); at(0.7, shot(f'97_front_{pid}')); at(0.1, back)
        at(0.2, lambda: g.teleport('bazaar')); at(1.8, lambda: None)
        at(0.1, lambda: g.enter_hall('shop')); at(1.8, shot('98_shop_in'))
        for (name, x, y, h, p) in (('entrance', 0, 2.5, 0, 8), ('astra', 0, 11.6, 0, 12), ('ships', -10.6, 3.5, 0, -4), ('cabin', 10.7, 3.5, 0, -4),
                                   ('back', 0, 27.0, 0, 6), ('dome', 0, 9.0, 0, 38), ('hangar', 0, 39.5, 0, -4), ('console', 3.0, 40.5, -40, -10),
                                   ('paints', -9.5, 33.5, 0, -2), ('trails', 10.1, 33.5, 0, -2), ('corner', 9.0, 1.5, 40, -6)):
            at(0.1, sstand(x, y, h, p)); at(0.7, shot(f'98_shop_{name}'))
        at(0.1, rich)
        at(0.1, lambda: g.shop_action(('astra',))); at(0.6, shot('99_astra_panel'))
        at(0.1, lambda: g.shop_cat('ships')); at(0.6, shot('99_cat_ships'))
        at(0.1, lambda: g.shop_cat('cabin')); at(0.6, shot('99_cat_cabin'))
        at(0.1, lambda: g.shop_item('ship:whale')); at(0.6, shot('99_item_whale'))
        at(0.1, lambda: g.shop_buy('ship:whale')); at(0.6, shot('99_item_whale_bought'))
        def buy_all():
            for iid in ('paint:aurora', 'trail:violet', 'ship:teapot', 'mood:galaxy') + tuple('decor:' + d for d in ('aquarium', 'jukebox', 'arcade', 'telescope', 'beanbag', 'planetlamp', 'bonsai', 'rocket', 'piano', 'startree')):
                g.shop_buy(iid)
            g.shop_equip('ship:whale', quiet=True); g.shop_equip('paint:aurora', quiet=True); g.shop_equip('trail:violet', quiet=True)
            print('SHOP-OWNED', len([i for i in store.ITEMS if store.owned(g.save, i['id'])]), g.save['ship'], g.save['paint'], g.save['trail'], g.save['mood'])
        at(0.1, buy_all)
        at(0.3, lambda: g.hangar_panel('ships')); at(0.6, shot('99_hangar_panel'))
        at(0.1, lambda: g.hangar_panel('paints')); at(0.6, shot('99_hangar_paints'))
        at(0.1, lambda: g.ui.close())
        at(0.1, sstand(0, 40.0, 0, -6)); at(0.8, shot('98_shop_hangar_new'))
        at(0.1, lambda: g.leave_hall()); at(1.8, shot('98_shop_out'))
        at(0.1, lambda: g.travel('hearth')); at(4.0, shot('98_ship_flying')); at(14.0, shot('98_ship_landed')); at(0.2, lambda: g.disembark()); at(1.0, shot('98_ship_parked'))
        at(0.2, lambda: g.teleport('hearth')); at(2.0, lambda: g.enter_home()); at(1.6, shot('98_home_in'))
        def top():
            g.mode = 'debugcam'
            g.camera.reparentTo(g.render); g.camera.setPos(g.home.root.getPos() + Vec3(0, -0.01, 24)); g.camera.lookAt(g.home.root.getPos())
        at(0.1, top); at(0.6, shot('98_home_top')); at(0.1, lambda: (setattr(g, 'mode', 'home'), g.camera.reparentTo(g.head), g.camera.setPosHpr(0, 0, 0, 0, 0, 0)))
        for name, x, y, h, p in (('98_home_a', 8.6, -6.0, 50, -12), ('98_home_aquarium', 1.0, -2.6, 52, -8), ('98_home_juke', 1.5, 1.0, -141, -8),
                                 ('98_home_arcade', 6.0, -2.5, -134, -6), ('98_home_tele', -5.5, 2.5, 53, -6), ('98_home_rocket', -6.0, -1.0, 118, -4),
                                 ('98_home_lamp', 0.5, 1.0, -37, -4), ('98_home_bean', 0.5, -2.0, 140, -12)):
            at(0.1, (lambda x=x, y=y, h=h, p=p: (g.body.setPos(g.home.root.getPos() + Vec3(x, y, 1.7)), g.body.setH(h), setattr(g, 'pitch', p), g.head.setP(p)))); at(0.7, shot(name))
        at(0.2, lambda: g.leave_home()); at(1.2, lambda: None)

    if os.environ.get('COZY_HOME_ONLY'):
        # the cabin alone, from the same places with and without the new look. The value picks the save: 1 a young player, all everything bought; more words after commas pick pictures
        want = os.environ['COZY_HOME_ONLY'].split(',')
        def fill():
            s = g.save; full = want[0] == 'all'
            for k, vals in (('owned', ['teacup', 'pipmoon', 'lantern', 'wildroot']), ('wish', ['saltwind', 'foldlight', 'skyline', 'mossymail']), ('items', ['lamp', 'globe', 'record', 'rug', 'wp-isles', 'code-skin', 'ghost'])):
                s[k][:] = vals
            if full:
                s['items'][:] = ['cauldron', 'crystal', 'cocoa', 'fern', 'record', 'book-lantern', 'globe', 'ghost', 'wp-isles', 'code-skin'] + ['decor:' + d for d in ('aquarium', 'jukebox', 'arcade', 'telescope', 'beanbag', 'planetlamp', 'bonsai', 'rocket', 'piano', 'startree')]
        def hstand(x, y, h, p, z):
            def f():
                g.body.setPos(g.home.root.getPos() + Vec3(x, y, z)); g.body.setH(h); g.pitch = p; g.head.setP(p)
            return f
        at(0.2, fill); at(0.1, lambda: g.teleport('hearth')); at(1.2, lambda: g.enter_home()); at(1.2, lambda: None)
        for v in (('door', 6.8, -5.3, 20, 0), ('overview', 8.6, -6.0, 50, -12), ('profile', 0, 2.4, 0, 6), ('wishlist', 6.4, -1.9, -90, 8), ('trophies', 4.4, 3.6, 0, 0), ('library', -6.2, 3.4, 0, 4), ('lounge', -1.6, -1.2, 95, -8),
                  ('collection', 3.3, -3.5, 180, -4), ('taste', -1.0, -3.9, 180, 4), ('galaxy', 1.6, -3.4, 0, -18), ('bed', 4.5, 1.0, -40, -8), ('fire', -6.9, 0.2, 90, -2), ('desk', -5.0, -4.2, 172, -6), ('tv', -7.6, -2.6, 165, -12), ('roof', 0, 0, 90, 38),
                  ('window', -6.5, 5.2, 120, 4), ('sofa', -7.6, 1.6, -115, -14), ('exit', 3.6, -2.6, -140, 0), ('curio', 3.3, -4.9, 180, -10), ('sleep', 6.6, 3.2, -45, -14), ('books', -6.2, 5.0, 0, -2),
                  ('aquarium', 1.0, -2.6, 52, -8), ('jukebox', 1.8, -3.6, -106, -6), ('arcade', 6.4, -4.4, -114, -6), ('telescope', -5.9, 3.0, 56, -6), ('rocket', -6.0, -1.0, 118, -4), ('lamp', 0.5, 1.6, -27, -4), ('beanbag', -0.5, -2.6, 137, -14), ('piano', 1.2, -2.6, -70, -8), ('bonsai', 2.3, -2.7, 180, -10), ('tree', 1.4, 1.2, -48, -2)):
            if len(want) > 1 and v[0] not in want:
                continue
            at(0.1, hstand(*v[1:], 1.7)); at(0.45, shot('h_' + v[0]))
        def stats():
            gs = [c.node() for c in g.home.built.findAllMatches('**/+GeomNode')]; tr = sum(q.getGeom(i).getPrimitive(j).getNumFaces() for q in gs for i in range(q.getNumGeoms()) for j in range(q.getGeom(i).getNumPrimitives()))
            print('HOME-STATS nodes', len(gs), 'geoms', sum(q.getNumGeoms() for q in gs), 'triangles', tr, 'melted', getattr(g.home, 'meshes', 0))
        at(0.1, stats); at(0.2, g.userExit)
        os.environ['COZY_SHOP_ONLY'] = '1'; shop_tour = lambda: None
    if os.environ.get('COZY_SHOP_ONLY'):
        shop_tour(); at(0.5, g.userExit)
        steps.sort(key=lambda x: x[0])
        state0 = dict(i=0)

        def tick1(task):
            now = clock.now(task.time)
            while state0['i'] < len(steps) and now >= steps[state0['i']][0]:
                try:
                    steps[state0['i']][1]()
                except Exception:
                    import traceback; traceback.print_exc()
                state0['i'] += 1
            return task.cont
        g.taskMgr.add(tick1, 'autotest')
        return

    def city_tour():
        import time as _t
        only = os.environ.get('COZY_HALL')
        def H(gen):
            g.halls[gen].need_city()
            return g.halls[gen]
        def go(gen, x, y, h, p=0):
            def f():
                H(gen).travel_to(x, y, h); g.pitch = p; g.head.setP(p)
            return f
        for pid, gen in (('hollowmoon', 'horror'), ('ironpeak', 'pvp'), ('bloomfall', 'open'), ('kettle', 'cozy'), ('tessera', 'puzzle'), ('skyhop', 'platformer')):
            if only and gen != only:
                continue
            at(0.2, (lambda p=pid: g.teleport(p)))
            def enter(gg=gen):
                t0 = _t.time()
                g.mode = 'foot'; g.camera.reparentTo(g.head); g.camera.setPosHpr(0, 0, 0, 0, 0, 0); g.enter_hall(gg)
            at(2.2, enter)
            at(1.0, lambda gg=gen: g.halls[gg].need_city())
            at(0.8, lambda gg=gen: print('CITY-STATS', gg, len(H(gg).rects), 'rects', len(H(gg).lamps), 'lamps', len(H(gg).items), 'items'))
            at(1.5, shot(f'71_{gen}_city_in'))
            at(0.1, lambda gg=gen: H(gg).travel_to(*H(gg).door.outside()[:2], H(gg).door.deg)); at(0.8, shot(f'71d_{gen}_room_door'))
            def hello(gg=gen):
                lf = H(gg).city.life
                if lf.walkers:
                    w = lf.walkers[0]['node']; pp = w.getPos(H(gg).root)
                    H(gg).travel_to(pp.x, pp.y - 4.0, 0); lf.greet_cd = 0.0; lf._say(w, 'Hello there!')
            at(0.1, hello); at(0.6, shot(f'71c_{gen}_hello')); at(0.1, lambda gg=gen: print('HELLO', gg, len(getattr(H(gg).city.life, 'says', []))))
            at(0.1, lambda: g.toggle_fancy()); at(1.0, shot(f'71b_{gen}_quicklook')); at(0.1, lambda: g.toggle_fancy())
            at(0.1, lambda: g._on_b()); at(2.0, shot(f'72_{gen}_bigmap')); at(0.1, lambda: g._on_b())
            def tour(gg=gen):
                c = H(gg).city
                for i, (nm, x, y) in enumerate(c.places[1:6]):
                    yield (x, y - 14, 0, nm)
            for i in range(5):
                at(0.2, (lambda gg=gen, ii=i: (lambda pl: H(gg).travel_to(pl[1], pl[2] - 6, 0) if pl else None)(H(gg).city.places[1 + ii] if len(H(gg).city.places) > 1 + ii else None)))
                at(0.2, lambda: (setattr(g, 'pitch', 6), g.head.setP(6)))
                at(1.4, shot(f'73_{gen}_place{i}'))
                if os.environ.get('COZY_PICK'):
                    def pick(gg=gen, ii=i):
                        from panda3d.core import CollisionTraverser, CollisionHandlerQueue, CollisionRay, CollisionNode, GeomNode
                        tr = CollisionTraverser(); q = CollisionHandlerQueue()
                        cn = CollisionNode('pick'); ray = CollisionRay(); cn.addSolid(ray); cn.setFromCollideMask(GeomNode.getDefaultCollideMask()); cn.setIntoCollideMask(0)
                        rn = g.camera.attachNewNode(cn); ray.setOrigin(0, 0, 0); ray.setDirection(0, 1, 0)
                        tr.addCollider(rn, q); tr.traverse(H(gg).root)
                        q.sortEntries()
                        for e in list(q.getEntries())[:4]:
                            print('PICK', ii, e.getIntoNodePath().getName(), round(e.getSurfacePoint(H(gg).root).x, 1), round(e.getSurfacePoint(H(gg).root).y, 1), round(e.getSurfacePoint(H(gg).root).z, 1))
                        print('EYE', ii, tuple(round(v, 1) for v in g.camera.getPos(H(gg).root)))
                        rn.removeNode()
                    at(0.1, pick)
            for j, s_ in enumerate(range(4)):
                at(0.2, (lambda gg=gen, jj=j: (lambda sh: H(gg).travel_to(sh['x'], sh['y'] - 9, 0))(H(gg).city.shrines[jj])))
                at(1.0, shot(f'74_{gen}_shrine{j}'))
            at(0.2, lambda gg=gen: (lambda sh: H(gg).travel_to(sh['x'], sh['y'] - 4.5, 0))(H(gg).city.shrines[0]))
            at(1.0, shot(f'74b_{gen}_found'))
            at(0.2, lambda gg=gen: H(gg).travel_to(0, H(gg).city.y0 + 3.5, 0))
            at(0.1, lambda gg=gen: print('WALK0', gg, tuple(round(v, 1) for v in H(gg).player())))
            at(0.1, lambda: g.keys.__setitem__('w', True)); at(3.0, lambda: g.keys.__setitem__('w', False))
            at(0.1, lambda gg=gen: print('WALK1', gg, tuple(round(v, 1) for v in H(gg).player())))
            at(0.2, lambda gg=gen: (lambda tk: H(gg).travel_to(tk['x'], tk['y'] - 6, 0))(H(gg).city.life.talkers[1]))
            at(1.0, shot(f'78_{gen}_talker'))
            at(0.2, lambda gg=gen: H(gg).action(('life', 'talk', 1))); at(1.0, shot(f'78b_{gen}_talk')); at(0.1, lambda: g.ui.close())
            def act(gg=gen):
                L = H(gg).city.life
                kind = {'pvp': 'strike', 'open': 'vista', 'cozy': 'pet', 'puzzle': 'glyph'}.get(gg)
                if kind:
                    for i in range(4 if kind != 'glyph' else 3):
                        L.action((kind, i % 3))
                tk = L.tokens[0]
                H(gg).travel_to(tk['x'], tk['y'], 0)
            at(0.2, act); at(0.6, shot(f'78c_{gen}_activity'))
            at(0.2, lambda gg=gen: print('LIFE', gg, len(H(gg).city.life.walkers), 'walkers', len(H(gg).city.life.strollers), 'strollers',
                                         len(getattr(H(gg).city.life, 'idlers', [])), 'idlers', len(H(gg).city.life.talkers), 'talkers',
                                         len(H(gg).city.life.posters), 'covers', 'tokens', g.save.d.get('tokens', {}).get(gg)))
            at(0.2, lambda gg=gen: H(gg).action(('city', 'ring', 'start'))); at(1.0, shot(f'75_{gen}_ring'))
            at(0.2, lambda gg=gen: H(gg).action(('city', 'seek', 'start'))); at(1.0, shot(f'76_{gen}_seek'))
            # the genre game: its sign, a moment of play, a tip card and the end page with game suggestions
            def face(gg, x, y, tx, ty, back=5.0, pitch=0):
                d = math.hypot(tx - x, ty - y) or 1.0
                H(gg).travel_to(x, y, math.degrees(math.atan2(-(tx - x), ty - y))); g.pitch = pitch; g.head.setP(pitch)
            def to_board(gg=gen):
                b = next(b for b in H(gg).city.boards if b[0] == 'play')
                face(gg, b[2], b[3] - 6, b[2], b[3], pitch=8)
            at(0.3, to_board); at(1.2, shot(f'79a_{gen}_playsign'))
            at(0.2, lambda gg=gen: H(gg).action(('city', 'play', 'start')))
            def play1(gg=gen):
                G = H(gg).city.games['play']; c = H(gg).city
                if gg == 'horror':
                    cd = G.candles[0]; face(gg, cd['x'], cd['y'] - 1.0, cd['x'], cd['y'] + 6, pitch=-8)
                elif gg == 'pvp':
                    x0, y0, x1, y1 = c.arena; face(gg, (x0 + x1) / 2, G.line_y - 1, (x0 + x1) / 2, y1, pitch=2)
                elif gg == 'open':
                    an = next(a for a in c.life.animals if a['kind'] == 'deer'); x, y = an['pos']
                    face(gg, x, y - 9, x, y, pitch=-6)
                elif gg == 'cozy':
                    face(gg, G.cart[0], G.cart[1] - 8, G.order[0]['x'], G.order[0]['y'], pitch=4)
                elif gg == 'puzzle':
                    face(gg, G.center[0], G.center[1] - 11, G.center[0], G.center[1], pitch=-14)
                else:
                    x0, y0, x1, y1 = c.arena; face(gg, (x0 + x1) / 2, y0 + 3, (x0 + x1) / 2, y1, pitch=-6)
            at(0.3, play1); at(2.6, shot(f'79b_{gen}_playing'))
            def play2(gg=gen):
                G = H(gg).city.games['play']; c = H(gg).city
                if gg == 'pvp':
                    t = next((t for t in G.targets if t['on']), None)
                    if t:
                        cam = g.camera.getPos(H(gg).root)
                        dx, dy, dz = t['x'] - cam.x, t['y'] - cam.y, t['z'] - cam.z
                        H(gg).travel_to(cam.x, cam.y, math.degrees(math.atan2(-dx, dy)))
                        g.pitch = math.degrees(math.atan2(dz + 1.7 - 1.7, math.hypot(dx, dy))); g.head.setP(g.pitch)
                    g._use_key(); g._use_key()
                elif gg == 'open':
                    g._use_key()
                elif gg == 'cozy':
                    t = G.order[0]; H(gg).travel_to(t['x'], t['y'] - 1.5, 0)
                elif gg == 'platformer':
                    j = G.jellies[0]; H(gg).travel_to(j['x'], j['y'], 0)
                print('PLAY', gg, G.title, 'active', G.active)
            at(0.6, play2); at(1.0, shot(f'79c_{gen}_playing2'))
            at(0.2, lambda gg=gen: H(gg).city.life.suggest('Test tip', 'You might like'))
            at(0.8, shot(f'79d_{gen}_tipcard'))
            at(0.2, lambda gg=gen: H(gg).city.games['play'].done(True, 'Test round done', 'Best 0:42', 'Players here also love these games.'))
            at(2.8, shot(f'79e_{gen}_suggestions'))
            at(0.2, lambda: print('RECOMMEND-OPEN', g.ui.open)); at(0.1, lambda: g.ui.close())
            at(0.2, lambda gg=gen: print('CITY', gg, 'found', len(H(gg).city.found()), 'of', len(H(gg).city.shrines), H(gg).city.name))
            at(0.2, lambda: g.leave_hall())

    def map_tour():
        at(0.5, shot('80_minimap_foot'))
        at(0.2, lambda: g._on_b()); at(2.5, shot('81_bigmap'))
        at(0.2, lambda: g._on_b()); at(0.6, shot('82_bigmap_closed'))
        at(0.2, lambda: g._on_b()); at(1.0, lambda: g.minimap._go('kettle')); at(4.0, shot('83_minimap_autopilot'))
        at(0.2, lambda: print('MAP-MODE', g.mode, g.minimap.where.getText()))

    if os.environ.get('COZY_DUMP'):
        import json
        def dump():
            out = {}
            for gen in ('horror', 'pvp', 'open', 'cozy', 'puzzle', 'platformer', 'shop'):
                from .halls import Hall
                if gen == 'shop':
                    from .shophall import ShopHall; h = ShopHall(g)
                else:
                    h = Hall(g, gen)
                h.build()
                out[gen] = dict(bounds=h.bounds, arena=h.arena, rects=h.rects, plats=[p[:5] for p in h.plats], circles=h.circles,
                                items=[(tuple(i[0]), i[1]) for i in h.items])
            json.dump(out, open(os.path.join(OUT, 'dump.json'), 'w'), default=float)
            g.userExit()
        at(2.0, dump)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'

    if os.environ.get('COZY_SHIPS'):
        # stage R7: ships on the pad and in the air. COZY_SHIPS=<design>[.<paint>[.<trail>]],...   COZY_SHIPVIEWS=front,side,back,near,fly,quarter,land,far,dust (the first three, fly and quarter when left out)
        import math as _m
        views = os.environ.get('COZY_SHIPVIEWS', 'front,side,back,fly,quarter').split(',')
        H = g.world.by_id['hearth']
        def round_(deg, far, high, fov=50, aim=0.0):
            def f():
                g.mode = 'shot'; q = g.ship.getQuat(g.render); o = g.ship.getPos(g.render)
                g.camera.reparentTo(g.render); g.camera.setPos(o + q.getRight() * far * _m.sin(_m.radians(deg)) + q.getForward() * far * _m.cos(_m.radians(deg)) + q.getUp() * high)
                g.camera.lookAt(o + q.getUp() * aim, q.getUp()); g.camLens.setFov(fov)
            return f
        def parked():
            g.auto = None; g.ship.setPos(H.pad_point + Vec3(*H.pad_dir) * 1.95); g.ship_landed = True; g.ship_vel = Vec3(0); g._align_up(g.ship, Vec3(*H.pad_dir), 1.0); g.mode = 'shot'; g.flight.set_flame(0.01, 10)
        def flying():
            g.auto = None; d = Vec3(*H.pad_dir); x = d.cross(Vec3(0, 0, 1)); x.normalize(); g.ship.setPos(H.center + d * (H.R + 26) - x * 30); g.ship.lookAt(H.center + d * (H.R + 26) + x * 40, d); g.flight.cam_off = None
            g.ship_landed = False; g.mode = 'ship'; g.ship_vel = x * 16; g.keys['w'] = True; g._air_armed.discard('hearth')
        def dress_(d):
            v = d.split('.')
            def f():
                g.save['ship'] = v[0]; g.save['paint'] = v[1] if len(v) > 1 else 'factory'; g.save['trail'] = v[2] if len(v) > 2 else 'classic'; g.apply_ship()
            return f
        at(0.3, lambda: g.teleport('hearth')); at(2.5, lambda: g.board()); at(0.6, lambda: g.ui.hud_visible(False))
        for d in os.environ['COZY_SHIPS'].split(','):
            tag = d.replace('.', '_'); at(0.05, dress_(d)); at(0.05, parked)
            for v, a in (('front', (35, 8.2, 1.9)), ('side', (92, 8.2, 1.6)), ('back', (150, 8.2, 2.4)), ('near', (52, 4.4, 1.2, 62)), ('far', (40, 26, 4, 50))):
                if v in views:
                    at(0.05, round_(*a)); at(0.35, shot(f'{tag}_{v}'))
            if 'dust' in views:
                at(0.05, round_(60, 10.5, 2.2)); at(0.3, lambda: g.flight.touch_dust(g.ship.getPos(g.render), Vec3(*H.pad_dir), 34)); at(0.35, shot(f'{tag}_dust')); at(0.5, shot(f'{tag}_dust2'))
            if 'fly' in views or 'quarter' in views:
                at(0.05, flying); at(1.5, shot(f'{tag}_fly')); at(0.03, round_(140, 7.5, 2.0)); at(0.12, shot(f'{tag}_quarter')); at(0.02, lambda: g.keys.__setitem__('w', False))
            if 'land' in views:
                def drop():
                    flying(); g.keys['w'] = False; g.auto_land(H)
                at(0.05, drop)
                for i in range(9):
                    at(0.9, round_(70, 9.0, 1.5)); at(0.03, shot(f'{tag}_land{i}')); at(0.02, lambda: setattr(g, 'mode', 'auto' if g.auto else 'ship'))
        at(0.3, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_SHIPSHOT'):
        at(0.3, lambda: g.teleport('hearth')); at(3.0, lambda: g.board()); at(1.5, shot('ship_back'))
        def orbit(h):
            def f():
                g.flight.cam_off = None
                q = g.ship.getQuat(g.render)
                c = g.ship.getPos(g.render) + q.getRight() * 6.5 * __import__('math').sin(__import__('math').radians(h)) + q.getForward() * 6.5 * __import__('math').cos(__import__('math').radians(h)) + q.getUp() * 2.2
                g.camera.reparentTo(g.render); g.camera.setPos(c); g.camera.lookAt(g.ship.getPos(g.render), q.getUp())
                g.mode = 'shot'
            return f
        at(0.2, orbit(140)); at(0.8, shot('ship_side')); at(0.2, orbit(30)); at(0.8, shot('ship_front'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_R1'):
        # stage R1: the same cameras with and without the Blender models (COZY_ART). Each view: eye (metres from the pad, bearing,
        # height), target (metres, bearing, height), and maybe a field of view
        import math as _m
        def r1(e, t, fov=None):
            def f():
                p = g.world.by_id['hearth']; M_ = g.world._facing_basis(p, g.world._frame_at(p, ring / p.R, _m.radians(B['fire'])))
                def at_(m, br, z):
                    if m is None:            # beside the fire: br is the place in the campfire's own x, y
                        q = g.world._frame_at(p, ring / p.R, _m.radians(B['fire'])) * p.R + M_[:, 0] * br[0] + M_[:, 1] * br[1]; d = q / (q @ q) ** 0.5
                    else:
                        d = g.world._frame_at(p, m / p.R, _m.radians(br))
                    return Vec3(*(d * (p.terrain.height(d) + z)))
                a, b = at_(*e), at_(*t); up = Vec3(a); up.normalize()
                g.mode = 'shot'; g.camera.reparentTo(g.render); g.camera.setPos(p.center + a); g.camera.lookAt(p.center + b, up); g.camLens.setFov(fov or 72)
            return f
        at(0.3, lambda: g.teleport('hearth'))
        B = {'cabin': 34.4, 'fire': 214.4, 'tree': 240.0}; ring = 0.27 * (30.0 / g.world.by_id['hearth'].R) ** 0.5 * g.world.by_id['hearth'].R
        want = os.environ['COZY_R1'].split(','); first = True
        for nm, e, aim_, fv in (('village', (15.5, 165, 2.6), (3.0, 20, 2.2), 78), ('cabin', (2.2, 62, 1.7), (ring, 34.4, 2.4), 72), ('porch', (ring - 6.2, 25, 1.7), (ring + 1, 40, 1.6), 72), ('fire', (ring - 2.6, 190, 1.7), (ring + 0.4, 222, 0.8), 70),
                             ('face', (None, (-0.9, -1.75), 1.35), (None, (-2.62, -0.75), 1.05), 62), ('ship', (6.6, 120, 1.7), (0, 0, 1.7), 72), ('shipfront', (6.4, 300, 1.3), (0, 0, 1.9), 72), ('tree', (3.5, 262, 1.9), (18.0, 240, 7.5), 82),
                             ('foot', (13.0, 236, 1.7), (18.0, 243, 1.9), 72), ('ground', (8.6, 80, 1.5), (13.0, 88, 0.0), 65), ('air', (24, 150, 26), (4, 214, 0), 60),
                             ('library', (ring - 5.0, 116, 1.7), (ring, 124.4, 1.9), 72), ('books', (ring - 2.6, 119, 1.7), (ring, 126, 1.5), 66), ('wish', (ring - 5.2, 314, 1.7), (ring, 304.4, 1.7), 72), ('goods', (ring - 2.9, 306, 1.7), (ring, 303, 1.25), 66),
                             ('gate', (ring * 1.5 - 6.2, 70, 1.7), (ring * 1.5, 79.4, 1.9), 72), ('post', (9.4, 160, 1.7), (6.3, 170, 1.7), 66), ('stack', (8.8, 104, 1.7), (5.7, 97, .5), 66),
                             ('camp', (ring - 5.5, 225, 1.7), (ring, 214.4, .9), 78), ('wild', (22, 20, 2.6), (32, 30, 2.0), 72), ('wild2', (24, 300, 2.6), (34, 290, 2.0), 72), ('wild3', (24, 130, 2.6), (34, 120, 2.0), 72), ('wild4', (26, 80, 4), (40, 70, 0), 78), ('sky', (12, 150, 1.7), (17, 20, 13), 84), ('sky2', (20, 330, 1.7), (30, 320, 12), 84), ('high', (8, 150, 60), (4, 30, 0), 60)):
            if want != ['1'] and nm not in want:
                continue
            at(2.7 if first else 0.2, r1(e, aim_, fv)); first = False; at(0.9, shot('r1_' + nm))

        def thing(name, back, high, k):
            """look at one of the copies of a model wherever it stands: k 0 is the one in the best light"""
            def f():
                nm, _, w = name.partition('@'); p = g.world.by_id[w or 'hearth']; ns = [n for n in p.node.getChildren() if n.getName() == nm] or [n for n in getattr(p, 'joined', ()) if n.getName() == nm]; sun = -p.center; sun.normalize()
                ns.sort(key=lambda n: -(n.getPos().normalized().dot(sun) if n.getPos().normalized().dot(sun) < 0.85 else 0)); n = ns[min(k, len(ns) - 1)]; c = n.getPos(); up = c.normalized(); side = sun - up * sun.dot(up); side.normalize(); side = side + up.cross(side) * 0.75; side.normalize()
                if back < 0:            # from its own front
                    side = p.node.getRelativeVector(n, Vec3(0.35, 1, 0)); side.normalize()
                q = (c + side * back).normalized(); eye = q * (p.terrain.height((q.x, q.y, q.z)) + 1.7); g.mode = 'shot'; g.camera.reparentTo(g.render); g.camera.setPos(p.center + eye); g.camera.lookAt(p.center + c + up * high, q); g.camLens.setFov(66)
            return f
        def cloud(k):
            def f():
                p = g.world.by_id['hearth']; sun = -p.center; sun.normalize(); c = sorted((Vec3(*q) for q in p.cloud_at), key=lambda q: -q.normalized().dot(sun))[k]; up = c.normalized(); s = up.cross(sun); s.normalize(); g.mode = 'shot'; g.camera.reparentTo(g.render); g.camera.setPos(p.center + c + s * 17 - up * 3); g.camera.lookAt(p.center + c, up); g.camLens.setFov(66)
            return f
        for k in range(3) if 'cloud' in want else ():
            at(2.7 if first else 0.2, cloud(k * 2 + 1)); first = False; at(0.9, shot(f'cloud{k}'))
        for v in want:                      # o.hearth_pine.8.3 = from 8 m, looking 3 m above its foot; a fourth number picks another copy, name@lumen another world
            if v.startswith('o.'):
                q = v.split('.'); at(2.7 if first else 0.2, thing(q[1], float(q[2]), float(q[3]), int(q[4]) if len(q) > 4 else 0)); first = False; at(0.9, shot('o_' + '_'.join(q[1:])))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    elif os.environ.get('COZY_ARTSHOTS'):
        # the trial Blender models on Hearth: as you walk up, close to each one, and from far off
        import numpy as _np
        def art_view(back, side, aim_x, aim_z, eye=1.7):
            def f():
                p = g.world.by_id['hearth']; F = g.world._facing_basis(p, p.art_dir)
                sd = p.art_dir * p.R - F[:, 1] * back + F[:, 0] * side; sd /= _np.linalg.norm(sd)
                tg = p.art_dir * p.terrain.height(p.art_dir) + F[:, 0] * aim_x + F[:, 2] * aim_z
                g.mode = 'shot'; g.camera.reparentTo(g.render); g.camera.setPos(p.center + Vec3(*(sd * (p.terrain.height(sd) + eye))))
                g.camera.lookAt(p.center + Vec3(*tg), Vec3(*p.art_dir))
            return f
        at(0.3, lambda: g.teleport('hearth')); at(3.0, lambda: g.ship.hide())
        for nm, v in (('approach', (9.5, 1.0, 0.7, 1.3)), ('door', (3.4, -0.6, 0.0, 1.3)), ('rock', (4.2, 5.4, 3.3, 1.0)), ('lamp', (3.0, -2.4, -1.3, 1.6)),
                      ('behind', (-6.0, 2.5, 0.7, 1.2)), ('far', (30.0, 0.0, 0.7, 1.5, 6.0))):
            at(0.2, art_view(*v)); at(1.3, shot('art_' + nm))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_VIEWS'):
        # scenic views: from each village toward its landmarks, and up at the neighbour in its sky
        import math as _m
        def aim(pid, which):
            def f():
                p = g.world.by_id[pid]
                me = g.body.getPos(g.render); up = me - p.center; up.normalize()
                if which == 'sky':
                    sb = g.world.sky_bodies(p)
                    tgt = me + Vec3(*sb['body']) * 500 if sb else me + up * 100
                else:
                    dirs = getattr(p, 'landmark_dirs', [])
                    if not dirs:
                        return
                    kind, d, ang, br = dirs[min(which, len(dirs) - 1)]
                    # stand on the path between the village and the landmark, looking out at it (the ranges behind)
                    import numpy as _np
                    sd = g.world._frame_at_raw(p, max(0.1, ang - 0.24), br + 0.12)
                    g.body.setPos(p.center + Vec3(*sd) * (p.terrain.height(sd) + 1.7))
                    me = g.body.getPos(g.render); up = me - p.center; up.normalize()
                    h = p.terrain.height(d)
                    tgt = p.center + Vec3(*d) * (h + 3)
                v = tgt - me; flat = v - up * v.dot(up)
                g._orient(g.body, up, me + flat)
                pitch = _m.degrees(_m.atan2(v.dot(up), max(1e-3, flat.length())))
                pitch = max(-30, min(60, pitch))
                g.pitch = pitch; g.head.setP(pitch)
            return f
        views = os.environ.get('COZY_VIEWS')
        ids = ('hearth', 'lumen', 'bazaar', 'ironpeak', 'hollowmoon', 'bloomfall', 'kettle', 'tessera', 'skyhop') if views == '1' else views.split(',')
        for pid in ids:
            at(0.3, (lambda q=pid: g.teleport(q))); at(3.0, aim(pid, 0)); at(1.4, shot(f'v_{pid}_0'))
            at(0.1, aim(pid, 1)); at(1.2, shot(f'v_{pid}_1'))
            at(0.1, aim(pid, 'sky')); at(1.2, shot(f'v_{pid}_sky'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_THINGS'):
        # one planet and the models on it to look at from close by, name:metres:height: COZY_THINGS=hollowmoon,hollow_sign:5:1.6,...
        pid, *names = os.environ['COZY_THINGS'].split(',')
        def by_thing(name, r, high):
            def f():
                p = g.world.by_id[pid]; n = p.node.find('**/' + name + ';+s')
                if n.isEmpty():
                    print('THINGS no', name); return
                m = n.getMat(p.node); o = m.getRow3(3); y = m.getRow3(1); y.normalize(); x = m.getRow3(0); x.normalize(); at_ = o - y * r + x * r * 0.25; sd = at_ / at_.length()
                g.ship.hide(); g.body.setPos(p.center + sd * (p.terrain.height((sd.x, sd.y, sd.z)) + 1.7)); me = g.body.getPos(g.render); up = me - p.center; up.normalize()
                v = p.center + o + o / o.length() * high - me; flat = v - up * v.dot(up); g._orient(g.body, up, me + flat); g.pitch = math.degrees(math.atan2(v.dot(up), max(1e-3, flat.length()))); g.head.setP(g.pitch)
            return f
        at(0.3, lambda: g.teleport(pid)); at(2.5, lambda: None)
        for q in names:
            name, r, high = q.split(':'); at(0.1, by_thing(name, float(r), float(high))); at(0.9, shot(f't_{name}'))
        at(0.3, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_FRAMES'):
        # the three standard views of every big landmark place: from the pad, from the path at 25 m, and from orbit on three
        # sides. The art bible (21.10) judges landmarks from these
        import math as _m
        import numpy as _np
        W = g.world.by_id
        def main_dir(p):
            fixed = [x for x in p.landmark_dirs if x[0] in ('giant_tree', 'crystal')]
            return _np.asarray(fixed[0][1] if p.id in ('hearth', 'lumen') and fixed else g.world._landmark_dir(p), float)
        def ground_view(pid, dist):
            def f():
                p = W[pid]; d = main_dir(p); vd = _np.asarray(p.pad_dir, float)
                if dist is None:
                    sd = vd
                else:                                  # on the line that comes over the pad toward the landmark
                    axis = vd - d * (vd @ d); axis /= _np.linalg.norm(axis)
                    sd = d * _m.cos(dist / p.R) + axis * _m.sin(dist / p.R) + _np.cross(d, axis) * -4.5 / p.R; sd /= _np.linalg.norm(sd)
                g.ship.hide()                          # the parked ship fills the view from the pad
                g.body.setPos(p.center + Vec3(*sd) * (p.terrain.height(sd) + 1.7))
                me = g.body.getPos(g.render); up = me - p.center; up.normalize()
                v = p.center + Vec3(*d) * (p.terrain.height(d) + 6.0) - me; flat = v - up * v.dot(up)
                g._orient(g.body, up, me + flat)
                g.pitch = max(-20, min(30, _m.degrees(_m.atan2(v.dot(up), max(1e-3, flat.length()))))); g.head.setP(g.pitch)
            return f
        def orbit_view(pid, k):
            def f():
                p = W[pid]; d = main_dir(p)
                c = _np.array([p.center.x, p.center.y, p.center.z]); ts = -c / _np.linalg.norm(c)     # toward the sun
                a = ts - d * (ts @ d); a /= _np.linalg.norm(a); b = _np.cross(d, a)
                turn = (0.5, 2.6, -1.6)[k]
                off = d * 0.5 + (a * _m.cos(turn) + b * _m.sin(turn)) * 0.87                    # the place sits near the planet's edge
                off /= _np.linalg.norm(off)
                g.ship.setPos(p.center + Vec3(*off) * p.R * (4.2 if pid == 'ironpeak' else 3.3)); g.ship.lookAt(p.center + Vec3(*d) * p.R * (0.8 if pid == 'ironpeak' else 0.45), Vec3(*d)); g.ship_landed = False
                g.ship_vel = Vec3(0); g.flight.cam_off = None; g.ship.hide()
            return f
        ids = os.environ['COZY_FRAMES']
        ids = ('hearth', 'lumen', 'bazaar', 'ironpeak', 'hollowmoon', 'bloomfall', 'kettle', 'tessera', 'skyhop') if ids == '1' else ids.split(',')
        for pid in ids:
            at(0.3, (lambda q=pid: g.teleport(q))); at(3.0, ground_view(pid, None)); at(1.2, shot(f'f_{pid}_pad'))
            at(0.1, ground_view(pid, 25.0)); at(1.2, shot(f'f_{pid}_path'))
        at(0.3, lambda: g.board()); at(0.6, lambda: None)
        for pid in ids:
            for k in range(3):
                at(0.2, orbit_view(pid, k)); at(0.8, orbit_view(pid, k)); at(0.9, shot(f'f_{pid}_orbit{k + 1}'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_CLOSE'):
        # close views of every village place and every landmark of a world, from the side of the pad (landmarks: from the sunny side)
        import math as _m
        import numpy as _np
        W = g.world.by_id
        def near(pid, i, place):
            def f():
                p = W[pid]; C = _np.array([p.center.x, p.center.y, p.center.z]); vd = _np.asarray(p.pad_dir, float)
                if place:
                    it = p.interactables[i]; d = _np.array([it.pos.x, it.pos.y, it.pos.z]) - C; d /= _np.linalg.norm(d); dist, aim = 7.5, 1.9
                else:
                    kind, d, ang, br = p.landmark_dirs[i]; d = _np.asarray(d, float)
                    dist, aim = {'giant_tree': (30, 9), 'windmill': (15, 3.5), 'mushrooms': (17, 3.5), 'monoliths': (24, 5), 'hoodoos': (26, 6), 'arch': (22, 5), 'stones': (14, 2), 'stacked': (10, 2),
                                 'crystal': (12, 2.5), 'cave': (11, 2.5), 'camp': (8, 1), 'probe': (8, 1.2), 'sign': (5, 1.4)}.get(kind, (16, 5))
                sun = -C / _np.linalg.norm(C) if not place and kind != 'cave' else vd
                a = sun - d * (sun @ d); a /= _np.linalg.norm(a); a = a * 0.86 + _np.cross(d, a) * 0.5
                sd = d * _m.cos(dist / p.R) + a * _m.sin(dist / p.R); sd /= _np.linalg.norm(sd)
                eye = p.center + Vec3(*sd) * (p.terrain.height(sd) + 2.2 + dist * 0.1); up = Vec3(*sd)
                g.ship.hide(); g.mode = 'debugcam'; g.camera.reparentTo(g.render); g.camera.setPos(eye); g.camera.lookAt(p.center + Vec3(*d) * (p.terrain.height(d) + aim), up)
            return f
        def foot():
            g.mode = 'foot'; g.camera.reparentTo(g.head); g.camera.setPosHpr(0, 0, 0, 0, 0, 0)
        for pid in os.environ['COZY_CLOSE'].split(','):
            at(0.3, (lambda q=pid: g.teleport(q))); at(2.6, lambda: None)
            for i, x in enumerate(W[pid].landmark_dirs):
                at(0.1, near(pid, i, False)); at(0.8, shot(f'n_{pid}_{x[0]}'))
            acts = [(i, it.action[0]) for i, it in enumerate(W[pid].interactables) if it.action[0] not in ('hall', 'ship')]
            for i, a in ([x for x in acts if x[1] != 'game'] + [x for x in acts if x[1] == 'game'][:1]):
                at(0.1, near(pid, i, True)); at(0.8, shot(f'n_{pid}_at_{a}'))
            at(0.1, foot)
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_DEVGAMES'):
        # a developer adds, changes and removes games through the real form while somebody plays; COZY_DEVGAMES is a trailer file. Needs a throw-away home folder
        import http.client
        import json
        import threading
        from panda3d.core import PNMImage, StringStream
        from . import bigscreens, devgames
        from .data import GAME
        made = {}
        def ask(path, body):
            c = http.client.HTTPConnection('127.0.0.1', g.form.server.server_address[1], timeout=20)
            c.request('POST', f'/{g.form.key}/{path}', body if isinstance(body, bytes) else json.dumps(body).encode(), {'Origin': g.form.origin}); r = json.loads(c.getresponse().read()); c.close(); return r
        def picture(w, h, a, b):
            p = PNMImage(w, h)
            for y in range(h):
                k = y / h
                for x in range(0, w):
                    p.setXel(x, y, *(u + (v - u) * k for u, v in zip(a, b)))
            s = StringStream(); p.write(s, 'a.jpg'); return bytes(s.getData())
        pics = [picture(384, 512, (0.1, 0.2, 0.5), (0.9, 0.6, 0.3)), picture(640, 360, (0.2, 0.5, 0.5), (0.9, 0.8, 0.5)), picture(640, 360, (0.5, 0.2, 0.3), (0.9, 0.7, 0.4))]
        def form(name, **kw):
            def f():
                ref = lambda k, b: ask(k, b)['ref']
                d = dict(title=name, studio='Two Tests', genre='cozy', price=3, blurb='A small game that was added by the test run.', link='https://example.itch.io/test', mine=True, cover=ref('picture', pics[0]), shots=[ref('picture', p) for p in pics[1:]])
                if kw.get('film'):
                    d['trailer'] = ref('trailer', open(os.environ['COZY_DEVGAMES'], 'rb').read())
                if kw.get('was'):
                    d['id'] = made[kw['was']]
                r = ask('save', d); made[name] = r.get('id'); print('DEV save', name, r)
            return lambda: threading.Thread(target=f, daemon=True).start()
        H = lambda: g.halls['cozy']
        def stand(i=0, back=5.0):
            def f():
                s = H().screens.all[i]; H().travel_to(s.x + s.fx * back, s.y + s.fy * back, s.deg); g.pitch = 4; g.head.setP(4)
            return f
        def note(what):
            def f():
                sc = H().screens; print('DEV', what, '| screens', [(s.m['title'], s.film is not None, len(s.pics)) for s in sc.all] if sc else None, '| items', len(H().items), 'circles', len(H().circles), '| mine', [r[1] for r in devgames.MINE], '| wish', [w for w in g.save['wish'] if w.startswith('my-')])
            return f
        at(0.3, lambda: g.open_pause()); at(0.8, shot('v_0_pause')); at(0.1, g.ui.close)
        at(0.2, lambda: bigscreens.open_form(g)); at(0.8, shot('v_1_form_panel')); at(0.1, lambda: g._on_escape()); at(0.3, lambda: g._on_escape()); at(0.3, lambda: print('DEV menus closed', not g.ui.open))
        at(0.2, lambda: g.teleport('kettle')); at(2.5, lambda: (setattr(g, 'mode', 'foot'), g.camera.reparentTo(g.head), g.camera.setPosHpr(0, 0, 0, 0, 0, 0), g.enter_hall('cozy'))); at(2.5, lambda: H().need_city())
        at(5.0, note('no games yet'))
        at(0.1, form('First Light')); at(2.5, note('one added')); at(0.1, shot('v_2_toast')); at(0.1, form('Tide Post', film=True)); at(3.0, lambda: H().travel_to(0, H().city.y0 + 66, 0)); at(1.0, shot('v_3_square'))
        at(0.1, stand()); at(2.5, note('at the newest')); at(0.1, shot('v_4_screen')); at(0.1, lambda: g._on_e()); at(1.0, shot('v_5_page')); at(0.1, lambda: g.toggle_wish(made['Tide Post']))
        at(0.5, note('wished')); at(0.1, lambda: bigscreens.Viewer(g, GAME[made['Tide Post']])); at(1.5, shot('v_6_viewer')); at(0.1, lambda: g._on_e()); at(0.1, lambda: print('DEV world waits', g.ui.open)); at(0.1, lambda: g._on_escape()); at(0.6, shot('v_7_back')); at(0.1, g.ui.close)
        at(1.5, note('trailer again')); at(0.1, form('Tide Post Two', film=True, was='Tide Post')); at(3.0, note('changed while it played')); at(0.1, shot('v_8_changed'))
        at(0.1, lambda: g.open_genre('cozy') if hasattr(g, 'open_genre') else g.act(('genre', 'cozy'))); at(1.0, shot('v_9_grid')); at(0.1, g.ui.close)
        at(0.8, stand()); at(4.5, note('before removing'))
        at(0.1, lambda: bigscreens.game_page(g, made['Tide Post'])); at(0.3, lambda: threading.Thread(target=lambda: print('DEV remove', ask('remove', {'id': made['Tide Post']})), daemon=True).start()); at(1.5, note('removed with its page open')); at(0.1, lambda: print('DEV page closed', not g.ui.open))
        at(0.1, lambda: g.toggle_wish(made['Tide Post'])); at(0.3, lambda: g.game_panel(made['Tide Post'])); at(0.5, shot('v_b_removed')); at(0.1, g.ui.close)
        at(0.1, lambda: threading.Thread(target=lambda: print('DEV remove', ask('remove', {'id': made['First Light']})), daemon=True).start()); at(1.5, note('all removed'))
        at(0.1, form('Last One')); at(0.1, form('In The Way')); at(1.0, lambda: g.leave_hall()); at(2.0, lambda: g.act(('catalog',))); at(1.6, shot('v_a_catalogue')); at(0.1, lambda: threading.Thread(target=lambda: ask('remove', {'id': made['In The Way']}), daemon=True).start()); at(1.5, lambda: print('DEV catalogue closed', g.mode)); at(1.5, lambda: g.act(('match',))); at(1.6, shot('v_c_match')); at(0.1, lambda: g.close_stage()); at(1.5, lambda: g.act(('library',))); at(1.0, shot('v_d_library')); at(0.1, g.ui.close)
        at(0.1, lambda: threading.Thread(target=lambda: print('DEV remove', ask('remove', {'id': made['Last One']})), daemon=True).start()); at(1.5, lambda: print('DEV files left', [p.name for p in devgames.folder().iterdir() if not p.name.startswith('.up-')])); at(0.3, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_DOORS'):
        # the real way in: walk from the landing pad to the big landmark with the W key, press E at its door, come out again
        W = g.world.by_id
        def beauty(pid, back, side, lift, aim):
            def f():
                p = W[pid]; c = p.landmark_pos; up = p.landmark_up
                to = c - p.hall_door[0]; to -= up * to.dot(up); to.normalize(); sd = to.cross(up); sd.normalize()
                g.ship.hide(); g.mode = 'debugcam'
                g.camera.reparentTo(g.render); g.camera.setPos(c - to * back + sd * side + up * lift); g.camera.lookAt(c + up * aim, up)
            return f
        def on_foot():
            g.mode = 'foot'; g.camera.reparentTo(g.head); g.camera.setPosHpr(0, 0, 0, 0, 0, 0)
        def to_pad(pid):
            def f():
                on_foot(); p = W[pid]; up = Vec3(*p.pad_dir); aim = p.hall_door[0] - p.pad_point
                g.body.setPos(p.surface(p.pad_dir) + up * 1.7); g._orient(g.body, up, g.body.getPos() + aim); g.pitch = 0; g.head.setP(0)
            return f
        def note(pid, what):
            def f():
                p = W[pid]; door = [i for i in p.interactables if i.action[0] == 'hall'][0]
                near = min(p.interactables, key=lambda i: (i.pos - g.body.getPos()).length())
                print('DOORS', pid, what, 'mode', g.mode, 'inside', bool(g.inside), 'to door', round((door.pos - g.body.getPos()).length(), 2), 'nearest', near.prompt)
            return f
        ids = os.environ['COZY_DOORS']
        ids = ('hollowmoon', 'ironpeak', 'bloomfall', 'kettle', 'tessera', 'skyhop', 'bazaar') if ids == '1' else ids.split(',')
        for pid in ids:
            tall = {'ironpeak': (30, 14, 9, 11.5)}.get(pid, (24, 13, 8, 6.5))
            at(0.3, (lambda q=pid: g.teleport(q))); at(3.0, beauty(pid, *tall)); at(1.0, shot(f'd_{pid}_1_front'))
            at(0.1, beauty(pid, tall[0], -tall[1], tall[2], tall[3])); at(0.8, shot(f'd_{pid}_2_front'))
            at(0.1, beauty(pid, -tall[0], 6, tall[2] + 4, tall[3])); at(0.8, shot(f'd_{pid}_3_back'))
            at(0.1, to_pad(pid)); at(0.8, shot(f'd_{pid}_4_pad')); at(0.1, walk(True)); at(0.8, shot(f'd_{pid}_5_path'))
            def stop(q=pid):
                p = W[q]; door = [i for i in p.interactables if i.action[0] == 'hall'][0]
                def task(t):
                    if (door.pos - g.body.getPos()).length() < 2.2 or t.time > 6:
                        g.keys['w'] = False; return t.done
                    return t.cont
                g.taskMgr.add(task, 'stop-at-door')
            at(0.1, stop); at(3.4, note(pid, 'at the door')); at(0.1, shot(f'd_{pid}_6_door'))
            at(0.1, lambda: g._on_e()); at(5.0, note(pid, 'after E')); at(0.1, shot(f'd_{pid}_7_inside'))
            at(0.1, lambda: g.leave_hall()); at(2.0, note(pid, 'came out')); at(0.1, shot(f'd_{pid}_8_out'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_HEAVENS'):
        # stage R10: sun, belt, ring, night (lanterns of COZY_HUB_IDS from the ship), sky and air (on foot on COZY_HUB_IDS), with no words on screen
        import math as _m
        import numpy as _n
        from . import heavens as _h
        parts = os.environ['COZY_HEAVENS'].split(','); W = g.world.by_id
        ids = os.environ.get('COZY_HUB_IDS', 'hearth,lumen,bazaar,ironpeak,hollowmoon,bloomfall,kettle,tessera,skyhop').split(',')
        def quiet():
            g.aspect2d.hide()
            for p in g.world.planets:
                p.sign.setScale(0.001)
        def eye(pos, to, up=(0, 0, 1)):
            def f():
                quiet(); g.ship.setPos(Vec3(*pos)); g.ship.lookAt(Vec3(*to), Vec3(*up)); g.ship_landed = False; g.ship_vel = Vec3(0); g.flight.cam_off = None; g.ship.hide()

                def hold(task):
                    g.camera.setPos(g.render, Vec3(*pos)); g.camera.lookAt(g.render, Vec3(*to), Vec3(*up)); return task.cont
                g.taskMgr.remove('heavens-eye'); g.taskMgr.add(hold, 'heavens-eye', sort=45)
            return f
        def view(name, pos, to, up=(0, 0, 1)):
            at(0.1, eye(pos, to, up)); at(0.7, eye(pos, to, up)); at(0.5, shot(name))
        at(0.3, lambda: g.board()); at(0.6, lambda: None)
        if 'sun' in parts:
            view('s_near', (0, -150, 20), (0, 0, 0)); view('s_far', (60, -420, 40), (40, 0, 0))
        if 'belt' in parts:
            for name, places in _h.FOUND.items():
                a, out, up, size = places[0]; o = _n.array([_m.cos(a), _m.sin(a), 0.0]); q = o * (_h.RADIUS + out) + _n.array([0, 0, up]); side = _n.cross(o, (0, 0, 1.0))
                view('b_' + name, q - o * 13 + side * 6 + _n.array([0, 0, 3.0]), q)
            view('b_along', (_m.cos(1.0) * 752, _m.sin(1.0) * 752, 4), (_m.cos(1.25) * 760, _m.sin(1.25) * 760, 0))
        if 'ring' in parts:
            for pid in [i for i in ids if hasattr(W[i], 'ring')]:
                p = W[pid]; up = g.render.getRelativeVector(p.ring, Vec3(0, 0, 1)); s = -p.center; s.normalize(); s = (s - up * s.dot(up)).normalized(); t = up.cross(s)
                q = p.center + s * p.R * 2.3 + up * 2.2; view('r_' + pid, q, q + t * 12 - up * 1.6 - s * 1.5, up); q = p.center + s * p.R * 2.9 + up * 14; view('r_far_' + pid, q, q + t * 30 - up * 9 - s * 14, up)
        if 'night' in parts:
            for pid in ids:
                p = W[pid]; s = -p.center; s.normalize(); side = s.cross(Vec3(0, 0, 1)).normalized(); q = p.center - s * p.R * 3.0 + side * p.R * 1.6; view('n_' + pid, q, p.center)
        if 'air' in parts or 'sky' in parts:
            for pid in ids:
                at(0.1, lambda pid=pid: (g.taskMgr.remove('heavens-eye'), g.teleport(pid), g.ship.show())); at(3.2, quiet)
                def look_(pitch, turn, pid=pid):
                    def f():
                        g.pitch = pitch; g.head.setP(pitch); g.body.setH(g.body, turn)
                    return f
                if 'air' in parts:
                    at(1.8, shot(f'w_{pid}'))
                if 'sky' in parts:
                    sb = g.world.sky_bodies(W[pid])
                    def to_body(pid=pid, sb=sb):
                        v = Vec3(*W[pid].pad_dir); b = Vec3(*sb['body']); g._orient(g.body, v, g.body.getPos() + b * 50); e = _m.degrees(_m.asin(b.dot(v))); g.pitch = e - 6; g.head.setP(e - 6)
                    at(0.1, to_body); at(0.9, shot(f'k_{pid}')); at(0.1, look_(38, 100)); at(0.5, shot(f'k2_{pid}'))
        at(0.4, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_HUB'):
        # the galaxy: every world from orbit with no words on screen (shape), from far away (far), the maps (map), an autopilot
        # trip (auto) and a flight by hand (hand). COZY_HUB=shape,far,map,auto,hand; COZY_HUB_IDS picks worlds
        import math as _m
        import numpy as _n
        parts = os.environ['COZY_HUB'].split(',')
        W = g.world.by_id
        ids = os.environ.get('COZY_HUB_IDS', 'hearth,lumen,bazaar,ironpeak,hollowmoon,bloomfall,kettle,tessera,skyhop').split(',')
        def land_dir(p):
            return _n.array([*p.name_dir])
        def words(on):
            def f():
                for r in (g.aspect2d, g.a2dBackground) if hasattr(g, 'a2dBackground') else (g.aspect2d,):
                    r.show() if on else r.hide()
                for p in g.world.planets:
                    p.sign.setScale(1.0 if on else 0.001)
                for n in g.world.root.findAllMatches('**/label'):
                    n.show() if on else n.hide()
            return f
        def orbit(pid, turn, dist, up_k=0.3, frame=1.0):
            # the landmark stands on the planet's upper edge, seen from its sunny side
            def f():
                p = W[pid]; d = land_dir(p); c = _n.array([*p.center]); ts = -c / _n.linalg.norm(c)
                a = ts - d * (ts @ d); a /= _n.linalg.norm(a); b = _n.cross(d, a)
                off = d * up_k + a * _m.cos(turn) + b * _m.sin(turn); off /= _n.linalg.norm(off)
                g.ship.setPos(p.center + Vec3(*off) * p.R * dist); g.ship.lookAt(p.center + Vec3(*d) * p.R * frame, Vec3(*d)); g.ship_landed = False
                g.ship_vel = Vec3(0); g.flight.cam_off = None; g.ship.hide()
            return f
        at(0.3, lambda: g.board()); at(0.6, lambda: None)
        if 'shape' in parts:
            at(0.1, words(False))
            for pid in ids:
                for k, turn in enumerate((0.5, -0.6)):
                    at(0.1, orbit(pid, turn, 4.4)); at(0.5, orbit(pid, turn, 4.4)); at(0.6, shot(f'h_{pid}_{k + 1}'))
            at(0.1, words(True))
        if 'far' in parts:
            at(0.1, words(False))
            for pid in ids:
                at(0.1, orbit(pid, 0.5, 7.5, 0.25, 0.3)); at(0.5, orbit(pid, 0.5, 7.5, 0.25, 0.3)); at(0.6, shot(f'h_far_{pid}'))
            at(0.1, words(True)); at(0.1, orbit('bazaar', 0.5, 7.5, 0.25, 0.0)); at(0.8, shot('h_hud_bazaar'))
        if 'map' in parts:
            at(0.3, lambda: g.teleport('hearth')); at(3.0, shot('m_small')); at(0.1, lambda: g.minimap.toggle_big()); at(1.5, shot('m_big'))
            at(0.1, lambda: g.messenger.send(DGG.ENTER + g.minimap.world_buttons['ironpeak'].guiId, [None])); at(0.8, shot('m_big_world'))
            at(0.0, lambda: g.messenger.send(DGG.EXIT + g.minimap.world_buttons['ironpeak'].guiId, [None])); at(0.3, shot('m_big_back'))
            at(0.0, lambda: g.minimap.world_buttons['kettle'].commandFunc(None)); at(1.0, lambda: print('MAP click', g.mode, g.auto and g.auto['target'].id, 'map open', g.minimap.big is not None, flush=True))
            at(0.1, lambda: g.ui.close())
        if 'auto' in parts or 'hand' in parts:
            def tell(what):
                return lambda: print('HUB', what, g.mode, g.auto['phase'] if g.auto else None, 'landed' if g.ship_landed else 'air', 'planet', g.planet.id if g.planet else None, flush=True)
            dest = os.environ.get('COZY_HUB_TO', 'bazaar')
        if 'arrive' in parts:                # the end of an autopilot trip to every world: coming in, over the pad, down
            def come(pid):
                def f():
                    g.teleport('hearth' if pid != 'hearth' else 'lumen')
                return f
            def near_end(pid):
                def f():
                    g.ship.show(); g.travel(pid); g.auto['t'] = 0.72; g.flight.cam_off = None
                return f
            for pid in ids:
                at(0.1, come(pid)); at(1.6, near_end(pid)); at(0.1, lambda: g.flight.__setattr__('cam_off', None))
                at(1.0, shot(f'v_{pid}_1')); at(1.3, shot(f'v_{pid}_2')); at(3.2, shot(f'v_{pid}_3'))
        if 'auto' in parts:
            at(0.3, lambda: g.teleport('hearth')); at(3.0, lambda: (g.ship.show(), g.travel(dest)))
            for k in range(10):
                at(0.9, shot(f'a_{k:02d}')); at(0.0, tell(f'auto {k}'))
        if 'hand' in parts:
            def by_hand():
                orbit('ironpeak', 0.4, 9.0, 0.3, 0.2)(); g.ship.show(); g.nav.target = W['ironpeak']; g.ship_vel = g.ship.getQuat(g.render).getForward() * 60
            at(0.2, by_hand); at(0.1, lambda: g.keys.__setitem__('w', True))
            for k in range(14):
                at(0.9, shot(f'b_{k:02d}')); at(0.0, tell(f'hand {k}'))
                if k == 1:
                    at(0.0, lambda: g.keys.__setitem__('w', False))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_BAZAAR'):
        # Bazaar: views of the square, every small shop the real way (stand in front, press E, come out again), and buying
        # every item. COZY_BAZAAR=views, fronts or buy; 1 does all of them
        import numpy as _n
        from . import bazaar, store
        parts = os.environ['COZY_BAZAAR']; parts = ('views', 'fronts', 'buy') if parts == '1' else parts.split(',')
        B = g.world.by_id['bazaar']
        def spot(dist, bearing, look_dist, look_br, up=1.7, pitch=0.0):
            # stand dist metres from the pad on a bearing and look at another place given the same way
            def f():
                d = g.world._frame_at(B, dist / B.R, _m.radians(bearing)) if dist else _n.asarray(B.pad_dir, float)
                t = g.world._frame_at(B, look_dist / B.R, _m.radians(look_br)); v = Vec3(*d)
                g.mode = 'foot'; g.camera.reparentTo(g.head); g.camera.setPosHpr(0, 0, up - 1.7, 0, 0, 0)
                pos = B.surface(d) + v * 1.7; g.body.setPos(pos); g._orient(g.body, v, B.surface(t) + v * 1.7); g.pitch = pitch; g.head.setP(pitch); g.vel = Vec3(0)
            return f
        import math as _m
        def tell(what):
            return lambda: print('BAZAAR', what, 'mode', g.mode, 'inside', type(g.inside).__name__ if g.inside else None, 'focus', getattr(getattr(g, 'focus', None), 'prompt', None),
                                 'points', g.save['points'], 'items', len(g.save['items']), flush=True)
        at(0.2, lambda: g.teleport('bazaar')); at(3.0, lambda: g.ship.hide())
        if 'views' in parts:
            at(0.1, spot(0, 0, 15, 214, pitch=12)); at(1.0, shot('b_pad_shop')); at(0.1, spot(4.5, 214, 15, 214, pitch=6)); at(0.8, shot('b_near_shop')); at(0.1, spot(8, 160, 15, 214, pitch=14)); at(0.8, shot('b_side_shop'))
            for key, (dist, br, _, _) in bazaar.FRONTS.items():
                at(0.1, spot(0, 0, dist, br, pitch=6)); at(0.8, shot(f'b_pad_{key}')); at(0.1, spot(dist - 6.2, br + 8, dist, br, pitch=8)); at(0.8, shot(f'b_near_{key}'))
            at(0.1, spot(0, 0, 12, bazaar.GATE_BEARING, pitch=6)); at(0.8, shot('b_pad_gate'))
            at(0.1, spot(8, 62, 8, 226, 7.0, -4)); at(0.8, shot('b_wide_a')); at(0.1, spot(17, 50, 11, 222, 6.0, -2)); at(0.8, shot('b_wide_b')); at(0.1, spot(18, 12, 11, 202, 6.0, -2)); at(0.8, shot('b_wide_c'))
        if 'fronts' in parts:
            for key, (dist, br, _, _) in bazaar.FRONTS.items():
                at(0.1, spot(dist - 3.6, br, dist, br)); at(0.8, tell('at ' + key)); at(0.1, lambda: g.messenger.send('e')); at(2.6, tell('E ' + key)); at(0.1, shot(f'b_in_{key}'))
                at(0.1, lambda: g.leave_hall()); at(2.2, tell('out ' + key)); at(0.1, shot(f'b_out_{key}'))
        if 'buy' in parts:
            at(0.1, lambda: g.enter_hall('shop'))
            def everything():
                g.save['items'] = []; total = sum(i['price'] for i in store.ITEMS); g.save['points'] = total; bad = 0
                for it in store.ITEMS:
                    if it['price']:
                        was = g.save['points']; g.shop_item(it['id']); g.shop_buy(it['id'])
                        bad += not (store.owned(g.save, it['id']) and was - g.save['points'] == it['price'])
                print('BAZAAR bought', len(g.save['items']), 'of', len([i for i in store.ITEMS if i['price']]), 'wrong', bad, 'points left', g.save['points'], 'of', total, flush=True)
            def walk():
                # can you walk to every counter from the main door and from every small shop? (steps of 0.4 m, no jumping)
                h = g.inside; starts = dict(door=(0.0, 2.0, 0), **h.PARTS)
                for name, (sx, sy, _) in starts.items():
                    seen = {(0, 0)}; todo = [(0, 0)]
                    while todo:
                        i, j = todo.pop()
                        for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            q = (i + a, j + c); x, y = sx + q[0] * 0.4, sy + q[1] * 0.4
                            if q in seen:
                                continue
                            u = h.collide(x, y, 0.0)
                            if abs(u[0] - x) < 0.02 and abs(u[1] - y) < 0.02:
                                seen.add(q); todo.append(q)
                    far = [it[1] for it in h.items if min(_m.hypot(sx + i * 0.4 - it[0].x, sy + j * 0.4 - it[0].y) for i, j in seen) > it[3] * 0.7]
                    print('BAZAAR walk from', name, 'free spots', len(seen), 'counters', len(h.items), 'not reachable', far, flush=True)
            at(2.6, walk); at(0.1, everything); at(0.8, shot('b_bought')); at(0.1, lambda: g.ui.close())
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_FOLK'):
        # the people and animals of one city, seen from fixed places. COZY_FOLK=<genre>[,line|film|rest]: rest is the other four with a name, line sets every kind up in a row
        # on the city's square, film takes a strip of pictures of one walker and one talker. COZY_FOLK=shop looks at Astra
        import math as _m
        what = os.environ['COZY_FOLK'].split(','); gen = what[0]; world = dict(horror='hollowmoon', pvp='ironpeak', open='bloomfall', cozy='kettle', puzzle='tessera', platformer='skyhop', shop='bazaar')[gen]
        at(0.2, lambda: g.teleport(world)); at(2.0, lambda: g.enter_hall(gen))
        def city():
            g.halls[gen].need_city(); return g.halls[gen].city
        def see(n, back, side=0.0, pitch=0, up=0.0):
            # stand `back` metres in front of a figure, on the side it looks to
            def f():
                h = g.halls[gen]; node = n(); a = _m.radians(node.getH() + side); p = node.getPos(h.root); x, y = p.x + _m.sin(a) * back, p.y - _m.cos(a) * back
                h.travel_to(x, y, _m.degrees(_m.atan2(-(p.x - x), p.y - y))); g.body.setZ(g.body.getZ() + up); g.pitch = pitch; g.head.setP(pitch)
            return f
        if gen == 'shop':
            for i, (x, y, h, pp) in enumerate(((0, 11.6, 0, 10), (-2.2, 13.0, -42, 8), (0, 6.0, 0, 6))):
                at(2.5 if not i else 0.2, (lambda x=x, y=y, h=h, pp=pp: (g.body.setPos(g.halls['shop'].root, x, y, 1.7), g.body.setH(h), setattr(g, 'pitch', pp), g.head.setP(pp)))); at(1.2, shot(f'f_shop_{i}'))
        elif 'line' in what:
            row = []
            def line():
                L = city().life; px, py = city().plaza or (0, city().y0 + 30); row[:] = L.line_up(px, py - 34)
                g.halls[gen].travel_to(px, py - 41, 0); g.pitch = -4; g.head.setP(-4)
            at(2.5, line)
            for j, x in enumerate((-7.5, -2.5, 2.5, 7.5)):
                at(0.2, lambda x=x: (lambda P: (g.halls[gen].travel_to(P[0] + x, P[1] - 39.2, 0), setattr(g, 'pitch', -6), g.head.setP(-6)))(city().plaza)); at(1.2, shot(f'f_line_{j}'))
        elif 'film' in what:
            T = lambda: city().life.talkers[2]['node']
            at(2.5, see(T, 2.6, 0, -8))
            for j in range(6):
                at(0.28, shot(f'f_film_{gen}_a{j}'))
            W = lambda: (city().life.strollers or city().life.walkers)[1]['node']
            for j in range(6):
                at(0.02, see(W, 3.4, 90, -10)); at(0.2, shot(f'f_film_{gen}_b{j}'))
        else:
            for i in ((4, 5, 6, 7) if 'rest' in what else (0, 1, 2, 3)):
                at(2.5 if not i % 4 else 0.2, see(lambda i=i: city().life.talkers[i]['node'], 2.4, 18, -6)); at(1.3, shot(f'f_{gen}_talk{i}'))
            for nm, pick, back, side in () if 'rest' in what else (('vendor', lambda: next((i['node'] for i in getattr(city().life, 'idlers', []) if i['kind'] == 'vendor'), None) or city().life.strollers[0]['node'], 3.2, 0),
                                         ('group', lambda: ([i['node'] for i in getattr(city().life, 'idlers', []) if i['kind'] == 'chat'] or [city().life.strollers[1]['node']])[0], 4.2, 150),
                                         ('animal', lambda: city().life.animals[0]['node'], 2.6, 60), ('animal2', lambda: city().life.animals[min(12, len(city().life.animals) - 1)]['node'], 2.6, 60)):
                at(0.2, see(pick, back, side, -10)); at(0.5, see(pick, back, side, -10)); at(0.25, shot(f'f_{gen}_{nm}'))
            at(0.2, lambda: (lambda c: (g.halls[gen].travel_to(0, c.y0 + 9, 0), setattr(g, 'pitch', 0), g.head.setP(0)))(city())); at(1.2, shot(f'f_{gen}_street'))
            at(0.2, lambda: (lambda c: (g.halls[gen].travel_to((c.plaza or (0, 0))[0], (c.plaza or (0, c.y0 + 60))[1] - 30, 0), setattr(g, 'pitch', 0), g.head.setP(0)))(city())); at(1.2, shot(f'f_{gen}_square'))
        at(0.5, g.userExit); os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_LUMEN'):
        # Lumen: views of its places, then the real way through a round of Game Match and the catalog, with keys and mouse.
        # COZY_LUMEN=views, places, round or catalog; 1 does all of them
        parts = os.environ['COZY_LUMEN']; parts = ('views', 'places', 'round', 'catalog') if parts == '1' else parts.split(',')
        W = g.world.by_id
        def place(kind):
            return next(i for i in W['lumen'].interactables if i.action[0] == kind)
        def stand(kind, away, side=0.0, lift=0.0, pitch=0.0):
            # stand `away` metres from a place on the side of the pad and look at it
            def f():
                p = W['lumen']; t = place(kind).pos - p.center; up = Vec3(t); up.normalize()
                to = p.pad_point - p.center - t; to -= up * to.dot(up); to.normalize(); sd = to.cross(up)
                d = t + to * away + sd * side; d.normalize()
                g.mode = 'foot'; g.camera.reparentTo(g.head); g.camera.setPosHpr(0, 0, lift, 0, 0, 0)
                pos = p.surface(__import__('numpy').array([d.x, d.y, d.z])) + d * 1.7
                g.body.setPos(pos); g._orient(g.body, d, pos + (place(kind).pos - pos)); g.pitch = pitch; g.head.setP(pitch); g.vel = Vec3(0)
            return f
        def on_pad(kind, pitch=4.0):
            def f():
                p = W['lumen']; up = Vec3(*p.pad_dir); pos = p.surface(p.pad_dir) + up * 1.7
                g.mode = 'foot'; g.camera.reparentTo(g.head); g.camera.setPosHpr(0, 0, 0, 0, 0, 0)
                g.body.setPos(pos); g._orient(g.body, up, pos + (place(kind).pos - pos)); g.pitch = pitch; g.head.setP(pitch); g.vel = Vec3(0)
            return f
        def say(what):
            def f():
                s = g.save; st = type(g.stage).__name__ if g.stage else None
                print('LUMEN', what, 'mode', g.mode, 'stage', st, 'focus', getattr(getattr(g, 'focus', None), 'prompt', None), 'swipes', s['swipes'], 'wish', len(s['wish']), 'passed', len(s['passed']), 'card', getattr(g.stage, 'cur', None))
            return f
        def walk_to(kind, reach=2.6):
            def f():
                g.keys['w'] = True
                def task(t):
                    if (place(kind).pos - g.body.getPos()).length() < reach or t.time > 6:
                        g.keys['w'] = False; return t.done
                    return t.cont
                g.taskMgr.add(task, 'walk-to')
            return f
        def mouse(dx, n):
            # move the mouse sideways for n frames, through the same update the game calls
            def f():
                st = g.stage; real = st.update; left = [n]
                def upd(dt, mdx, mdy):
                    left[0] -= 1
                    if left[0] < 0 or st.busy:                      # one card for one swing, however slow the frames are
                        st.update = real; left[0] = -1
                    real(dt, mdx + (dx if left[0] >= 0 else 0), mdy)
                st.update = upd
            return f
        at(0.3, lambda: g.teleport('lumen')); at(3.0, lambda: g.ship.hide())
        if 'views' in parts:
            for kind in ('match', 'catalog', 'telescope', 'mystery', 'gems'):
                at(0.2, on_pad(kind)); at(0.9, shot(f'l_pad_{kind}')); at(0.1, stand(kind, 6.0, 1.5, 0.0, 6.0)); at(0.8, shot(f'l_near_{kind}'))
            at(0.1, stand('match', 13.0, 9.0, 5.0, -12.0)); at(0.8, shot('l_wide_a')); at(0.1, stand('match', 9.0, -8.0, 4.5, -18.0)); at(0.8, shot('l_wide_b'))
            at(0.1, stand('catalog', 9.0, -7.0, 3.0, -4.0)); at(0.8, shot('l_wide_c'))
        if 'places' in parts:
            # press E at each of the other places
            def opened(kind):
                return lambda: print('LUMEN place', kind, 'ui', g.ui.open is not None, 'mode', g.mode, 'stage', type(g.stage).__name__, flush=True)
            for kind in ('telescope', 'gems', 'mystery'):          # the comet last: its card comes a few seconds later
                at(0.2, on_pad(kind)); at(0.1, stand(kind, 2.2)); at(0.7, say('near ' + kind)); at(0.1, lambda: g.messenger.send('e')); at(1.8, opened(kind)); at(0.1, shot(f'p_{kind}'))
                at(0.1, lambda: g.messenger.send('escape')); at(1.4, say('Esc ' + kind))
        if 'round' in parts:
            at(0.2, on_pad('match', 0)); at(0.8, say('on the pad')); at(0.1, walk_to('match')); at(3.4, say('at the arena')); at(0.1, stand('match', 6.0, 1.5, 0.0, 6.0)); at(0.8, shot('r01_arena'))
            at(0.1, lambda: g.messenger.send('e')); at(2.0, say('E pressed')); at(0.1, shot('r02_first_card'))
            at(0.1, mouse(9, 14)); at(0.22, shot('r03_lean_right')); at(0.1, mouse(400, 8)); at(0.12, shot('r04_swing_right')); at(0.12, shot('r05_to_portal')); at(0.25, shot('r06_wishlist'))
            at(1.3, say('mouse right')); at(0.1, shot('r07_second_card'))
            at(0.1, mouse(-9, 14)); at(0.22, shot('r08_lean_left')); at(0.1, mouse(-400, 8)); at(0.12, shot('r09_swing_left')); at(0.12, shot('r10_pieces')); at(0.25, shot('r11_pass'))
            at(1.3, say('mouse left')); at(0.1, shot('r12_third_card'))
            at(0.1, lambda: g.messenger.send('d')); at(1.6, say('D key')); at(0.1, lambda: g.messenger.send('arrow_left')); at(1.6, say('left arrow key')); at(0.1, lambda: g.messenger.send('d')); at(0.9, shot('r13_quest')); at(0.8, say('fifth swipe'))
            at(0.1, lambda: g.messenger.send('escape')); at(1.6, say('Esc')); at(0.1, shot('r14_back'))
        if 'catalog' in parts:
            at(0.2, on_pad('catalog', 0)); at(0.8, walk_to('catalog')); at(3.8, say('at the catalog')); at(0.1, shot('c01_monolith'))
            at(0.1, lambda: g.messenger.send('e')); at(2.0, say('E pressed')); at(0.1, shot('c02_open')); at(0.1, lambda: g.messenger.send('d')); at(0.9, shot('c03_next'))
            at(0.1, lambda: g.messenger.send('enter')); at(0.9, shot('c04_game')); at(0.1, lambda: g.messenger.send('escape')); at(0.6, lambda: g.messenger.send('escape')); at(1.6, say('Esc')); at(0.1, shot('c05_back'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_TERRAIN_SHOTS'):
        # each world from orbit, its mountain horizon from the village, and its cave (if it has one)
        import math as _m
        import numpy as _np
        from panda3d.core import Vec3 as _V
        W = g.world.by_id
        def orbit(pid):
            def f():
                p = W[pid]
                c = _np.array([p.center.x, p.center.y, p.center.z]); ts = -c / _np.linalg.norm(c)
                side = _np.cross(ts, [0, 0, 1.0]); side /= _np.linalg.norm(side)
                off = side * 0.75 + ts * 0.45 + _np.asarray(p.pad_dir) * 0.35; off /= _np.linalg.norm(off)
                g.ship.setPos(p.center + _V(*off) * p.R * 2.1); g.ship.lookAt(p.center); g.ship_landed = False
                g.ship_vel = _V(0); g.flight.cam_off = None
            return f
        def stand_look(pid, which):
            def f():
                p = W[pid]
                vd = _np.asarray(p.pad_dir, float)
                if which == 'mtn':
                    rg = p.terrain._ranges() if hasattr(p.terrain, '_ranges') else []
                    tdir = rg[0][0] if rg else g.world._frame_at_raw(p, 1.0, 0.0)
                    lift = 4.0
                else:
                    cv = [x for x in getattr(p, 'landmark_dirs', []) if x[0] == 'cave']
                    if not cv:
                        return
                    tdir = cv[0][1]; lift = 1.5
                tdir = _np.asarray(tdir, float)
                ang = _m.acos(_np.clip(tdir @ vd, -1, 1))
                axis = tdir - vd * (tdir @ vd); axis /= max(1e-6, _np.linalg.norm(axis))
                a0 = 0.34 if which == 'mtn' else max(0.05, ang - 13.0 / p.R)
                sd = vd * _m.cos(a0) + axis * _m.sin(a0)
                g.body.setPos(p.center + _V(*sd) * (p.terrain.height(sd) + 1.7))
                me = g.body.getPos(g.render); up = me - p.center; up.normalize()
                tgt = p.center + _V(*tdir) * (p.terrain.height(tdir) + lift)
                v = tgt - me; flat = v - up * v.dot(up)
                g._orient(g.body, up, me + flat)
                pitch = _m.degrees(_m.atan2(v.dot(up), max(1e-3, flat.length())))
                pitch = max(-20, min(40, pitch)) + (3 if which == 'mtn' else 0)
                g.pitch = pitch; g.head.setP(pitch)
            return f
        ids = os.environ['COZY_TERRAIN_SHOTS']
        ids = ('hearth', 'lumen', 'bazaar', 'ironpeak', 'hollowmoon', 'bloomfall', 'kettle', 'tessera', 'skyhop') if ids == '1' else ids.split(',')
        for pid in ids:
            at(0.3, (lambda q=pid: g.teleport(q))); at(3.0, stand_look(pid, 'mtn')); at(1.4, shot(f't_{pid}_mtn'))
            at(0.1, stand_look(pid, 'cave')); at(1.2, shot(f't_{pid}_cave'))
        at(0.3, lambda: g.board()); at(0.6, lambda: None)
        for pid in ids:
            at(0.2, orbit(pid)); at(1.5, orbit(pid)); at(1.8, shot(f't_{pid}_orbit'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_GROUND_ONLY'):
        for pid in ('hearth', 'bazaar', 'ironpeak', 'bloomfall', 'tessera', 'hollowmoon', 'kettle', 'skyhop', 'lumen'):
            at(0.3, (lambda q=pid: g.teleport(q))); at(3.0, look(75, -8)); at(1.2, shot(f'g_{pid}_a'))
            at(0.1, look(140, 4)); at(1.2, shot(f'g_{pid}_b'))
        at(0.3, lambda: g.board()); at(0.5, lambda: g.keys.__setitem__('space', True)); at(1.5, lambda: g.keys.__setitem__('space', False))
        at(0.1, lambda: g.keys.__setitem__('w', True)); at(1.2, shot('g_ship_thrust')); at(0.1, lambda: g.keys.__setitem__('w', False))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_SPACE_ONLY'):
        from panda3d.core import Vec3 as _V
        def cam_at(pos, tgt):
            def f():
                g.mode = 'auto' if False else g.mode
                g.ship.setPos(pos); g.ship.lookAt(tgt); g.ship_landed = False; g.ship_vel = _V(0)
            return f
        at(0.3, lambda: g.board()); at(0.5, lambda: None)
        W = g.world.by_id
        def look_from(pid, off, look_pid=None):
            def f():
                p = W[pid]; q = W[look_pid] if look_pid else p
                g.ship.setPos(p.center + off); g.ship.lookAt(q.center); g.ship_landed = False; g.ship_vel = _V(0)
                g.flight.cam_off = None
            return f
        at(0.2, look_from('bloomfall', _V(150, -60, 40))); at(2.0, shot('s1_bloomfall_ring'))
        at(0.2, look_from('tessera', _V(-120, 90, 60))); at(2.0, shot('s2_tessera_ring'))
        at(0.2, look_from('ironpeak', _V(110, -100, -30))); at(2.0, shot('s3_ironpeak_ring'))
        at(0.2, look_from('hearth', _V(0, -200, 120), 'lumen')); at(2.0, shot('s4_nebula'))
        def to_starlight(k):
            def f():
                it = g.starlights.items[k]
                g.ship.setPos(it['pos'] + _V(0, -40, 0)); g.ship.lookAt(it['pos']); g.flight.cam_off = None; g.ship_vel = _V(0)
            return f
        at(0.2, to_starlight(0)); at(1.5, shot('s5_starlight_near'))
        def fly_in():
            it = g.starlights.items[0]; g.ship.setPos(it['n'].getPos() + _V(0, -2, 0))
        at(0.2, fly_in); at(0.8, shot('s6_starlight_got')); at(0.1, lambda: print('STARLIGHT', g.starlights.count(), g.save.get('starlights')))
        # on the ground: painted clouds and the ring in the sky
        at(0.3, lambda: g.teleport('bloomfall')); at(3.0, lambda: (setattr(g, 'pitch', 35), g.head.setP(35))); at(1.5, shot('s7_bloomfall_sky'))
        at(0.3, lambda: g.teleport('skyhop')); at(3.0, lambda: (setattr(g, 'pitch', 25), g.head.setP(25))); at(1.5, shot('s8_skyhop_sky'))
        at(0.3, lambda: g.teleport('hearth')); at(3.0, lambda: (setattr(g, 'pitch', 20), g.head.setP(20))); at(1.5, shot('s9_hearth_sky'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_AIR_ONLY'):
        # flying into a planet's air lands the ship by itself; taking off does not land it again at once
        from panda3d.core import Point3 as _P3
        F = g.flight
        def key(k, v):
            return lambda: g.keys.__setitem__(k, v)
        pid = os.environ.get('COZY_AIR_ONLY'); pid = pid if pid in g.world.by_id else 'kettle'
        P = g.world.by_id[pid]
        def rep(tag):
            def f():
                pos = g.ship.getPos(g.render); r = (pos - P.center).length()
                end = P.pad_point + Vec3(*P.pad_dir) * 1.95
                print('AIR', tag, g.mode, 'landed' if g.ship_landed else 'air', 'phase', g.auto['phase'] if g.auto else None,
                      'r/top', round(r / P.atmo_top, 3), 'to_pad', round((pos - end).length(), 2), 'speed', round(g.ship_vel.length(), 1),
                      'armed', P.id in g._air_armed, 'planet', g.planet.id if g.planet else None, 'gt', round(g.taskMgr.globalClock.getFrameTime(), 1), 'up', round(g.ship.getQuat(g.render).getUp().dot((pos - P.center).normalized()), 2))
            return f
        def put(side, dist_k=1.25, speed=70):
            def f():
                g.auto = None; g.mode = 'ship'; g.ship_landed = False; F.cruise = 0.0
                d = Vec3(*P.pad_dir) if side == 'near' else (-Vec3(*P.pad_dir) if side == 'far' else Vec3(*P.pad_dir).cross(Vec3(0, 0, 1)).normalized())
                pos = P.center + d * (P.atmo_top * dist_k)
                g.ship.setPos(pos); g.ship.lookAt(P.center + d.cross(Vec3(0.3, 0.2, 0.9)).normalized() * P.R * 0.6, d)
                fwd = g.ship.getQuat(g.render).getForward()
                g.ship_vel = fwd * speed
            return f
        at(0.3, lambda: g.board()); at(0.4, rep('boarded'))
        for k, side in enumerate(('side', 'far', 'near')):
            at(0.3, put(side)); at(0.1, key('w', True))
            for i in range(44):
                at(0.5, rep(f'{side}{i}'))
                if i in (2, 8, 16, 26):
                    at(0.02, shot(f'a{k}_{side}_{i}'))
                if i == 3:
                    at(0.01, key('w', False))
            at(0.6, shot(f'a{k}_{side}_landed')); at(0.1, rep(f'{side}-end'))
        # take off straight up: must not land again while still in the air of this planet
        at(0.3, key('space', True))
        for i in range(14):
            at(0.5, rep(f'takeoff{i}'))
        at(0.01, shot('a3_takeoff'))
        at(0.1, key('space', False)); at(0.1, key('w', True))
        for i in range(10):
            at(0.5, rep(f'away{i}'))
        at(0.1, key('w', False))
        # turn back toward the planet and fly in again: lands again
        def back():
            pos = g.ship.getPos(g.render); d = (P.center - pos).normalized()
            g.ship.lookAt(P.center, g.ship.getQuat(g.render).getUp()); g.ship_vel = d * 50
        at(0.2, back); at(0.1, key('w', True))
        for i in range(44):
            at(0.5, rep(f'back{i}'))
            if i == 2:
                at(0.01, key('w', False))
        # take the controls back during a landing
        at(0.3, put('side')); at(0.1, key('w', True)); at(1.0, key('w', False)); at(1.0, rep('cancel-before'))
        at(0.3, key('w', True)); at(0.6, rep('cancel-after')); at(0.1, key('w', False)); at(2.0, rep('cancel-2s'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_FLIGHT_ONLY'):
        F = g.flight
        def key(k, v):
            return lambda: g.keys.__setitem__(k, v)
        def rep(tag):
            return lambda: print('FLY', tag, g.mode, 'landed' if g.ship_landed else 'air', 'speed', round(g.ship_vel.length(), 1),
                                 'spool', round(F.spool, 2), 'cruise', F.cruise, 'fov', round(F.fov, 1), 'warn', F.warn,
                                 'dt', round(g.taskMgr.globalClock.getDt(), 3), 'parts', len(g.particles.live), 'alt', round((g.ship.getPos() - g.world.by_id['hearth'].center).length() - g.world.by_id['hearth'].R, 1))
        at(0.3, lambda: g.board()); at(0.5, rep('boarded')); at(0.2, shot('f0_boarded'))
        at(0.1, key('space', True)); at(0.6, key('w', True)); at(1.2, key('space', False))
        at(1.5, rep('climb')); at(0.1, shot('f1_takeoff'))
        fstate = {'m': (0, 0)}
        orig = g._mouse_delta
        g._mouse_delta = lambda: fstate['m'] if fstate['m'] != (0, 0) else orig()
        at(0.1, lambda: fstate.__setitem__('m', (6, -2))); at(1.0, shot('f2_turning')); at(0.5, lambda: fstate.__setitem__('m', (0, 0)))
        at(0.1, key('shift', True)); at(2.5, rep('boost')); at(0.1, shot('f3_boost'))
        at(0.1, key('shift', False)); at(0.1, key('w', False)); at(3.0, rep('glide-3s')); at(0.1, shot('f4_glide'))
        at(0.1, lambda: [F.wheel(1) for _ in range(5)]); at(2.0, rep('cruise50')); at(0.1, shot('f5_cruise'))
        at(0.1, lambda: [F.wheel(-1) for _ in range(5)])
        at(0.1, key('x', True)); at(2.5, rep('brake')); at(0.1, key('x', False))
        def dive():
            p = g.world.by_id['hearth']; g.ship.lookAt(p.center, g.ship.getQuat(g.render).getUp())
        at(0.1, dive); at(0.1, key('w', True)); at(0.1, key('shift', True))
        for i in range(12):
            at(0.5, rep(f'dive{i}'))
            if i == 4:
                at(0.05, shot('f6_dive'))
        at(0.1, key('w', False)); at(0.1, key('shift', False)); at(0.3, shot('f7_after_hit')); at(2.0, rep('after'))
        def place(alt, speed, upright):
            p = g.world.by_id['hearth']; s_ = g.ship
            up = (s_.getPos() - p.center).normalized()
            import numpy as _np
            h = p.terrain.height(up * p.R)
            s_.setPos(p.center + up * (h + 1.95 + alt))
            g._align_up(s_, up, 1.0)
            if not upright:
                s_.setP(s_, -70)
            g.ship_vel = -up * speed; g.ship_landed = False; F.spool = 0.0; F.cruise = 0.0
        at(0.3, lambda: place(25, 45, False))
        for i in range(14):
            at(0.3, rep(f'crash{i}'))
            if i == 9:
                at(0.02, shot('f7_bounce'))
        at(0.5, lambda: place(6, 4, True))
        for i in range(16):
            at(0.5, rep(f'land{i}'))
        at(0.3, shot('f8_landed')); at(0.2, rep('end'))
        at(0.3, lambda: g._on_f()); at(0.8, rep('stepped-out')); at(0.3, shot('f9_out'))
        # targets and the guide arrow
        at(0.3, lambda: g.board()); at(0.1, key('space', True)); at(1.5, key('space', False))
        def aim(pid):
            def f():
                tp = g.world.by_id[pid]; g.ship.lookAt(tp.center, g.ship.getQuat(g.render).getUp())
            return f
        at(0.2, aim('kettle')); at(1.5, shot('n1_aimed')); at(0.1, lambda: g.nav.lock()); at(0.6, shot('n2_locked'))
        at(0.1, lambda: print('NAV target', g.nav.target.id if g.nav.target else None))
        at(0.1, lambda: g.ship.setH(g.ship, 120)); at(1.2, shot('n3_arrow'))
        at(0.2, lambda: g.nav.jump()); at(2.0, lambda: print('NAV mode', g.mode)); at(0.1, shot('n4_auto'))
        at(0.1, key('w', True)); at(0.5, key('w', True)); at(0.6, lambda: print('NAV after key', g.mode)); at(0.1, key('w', False))
        # the edge of the solar system
        def to_edge():
            g.ship.setPos(Vec3(760, 0, 0)); g.ship.lookAt(Point3(2000, 0, 0)); g.ship_vel = Vec3(120, 0, 0); g.ship_landed = False; F.cruise = 1.0
        from panda3d.core import Point3
        at(0.3, to_edge)
        for i in range(10):
            at(0.5, lambda i=i: print('EDGE', i, round(g.ship.getPos().length(), 1), 'v_out', round(g.ship_vel.dot(g.ship.getPos().normalized()), 1),
                                      'nose_out', round(g.ship.getQuat(g.render).getForward().dot(g.ship.getPos().normalized()), 2), g.nav.edge_msg.getText()[:20]))
            if i == 4:
                at(0.05, shot('n5_edge'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_INTRO_ONLY'):
        pid = os.environ.get('COZY_INTRO_ONLY')
        pid = pid if pid in ('hearth', 'lumen', 'bazaar', 'ironpeak', 'hollowmoon', 'bloomfall', 'kettle', 'tessera', 'skyhop') else 'kettle'
        at(0.5, lambda: g.play_intro(pid))
        for i, tt in enumerate((1.2, 3.4, 5.6, 8.2, 12.0, 15.0, 18.4, 21.0, 23.4, 26.0, 28.5, 31.2, 33.5)):
            at(0.3, lambda tt=tt: setattr(g.intro, 't', tt) if g.intro else None)
            at(1.6, shot(f'i{i}_{pid}'))
            at(0.01, lambda i=i: print('INTRO', i, g.mode, g.intro.shot if g.intro else None, round(g.intro.t, 1) if g.intro else None))
        at(0.2, lambda: setattr(g.intro, 't', 40.0) if g.intro else None)
        at(2.0, lambda: print('INTRO-END', g.mode, g.save.d.get('intros_seen')))
        at(0.5, shot('i9_back'))
        at(0.3, lambda: g.play_intro('ironpeak')); at(2.5, shot('i10_ironpeak')); at(0.1, lambda: g.intro.finish())
        at(1.0, lambda: print('SKIP', g.mode)); at(0.3, shot('i11_after_skip'))
        at(0.3, lambda: g.films_panel()); at(0.8, shot('i12_films')); at(0.2, lambda: g.ui.close())
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_TITLE_ONLY'):
        at(0.3, lambda: g._title(force=True))
        at(0.6, shot('00a_title_early')); at(3.2, shot('00b_title')); at(4.0, shot('00c_title_later'))
        at(0.2, lambda: g.messenger.send('arrow_down')); at(0.1, lambda: g.messenger.send('arrow_down'))
        at(1.0, shot('00c2_title_sel2')); at(0.2, lambda: print('TITLE-SEL', g.title.sel, g.render.isHidden()))
        at(0.2, lambda: g.messenger.send('arrow_up')); at(0.1, lambda: g.messenger.send('arrow_up')); at(0.6, shot('00c3_title_sel0'))
        if os.environ.get('COZY_TITLE_ALL'):              # every line of the menu chosen in turn, in the middle of a turn, and the settings over it
            for q in range(1, 6):
                at(0.2, lambda: g.messenger.send('arrow_down')); at(1.3, shot(f'00g_title_{q}'))
            at(0.2, lambda: g.messenger.send('arrow_down')); at(0.22, shot('00h_turning')); at(0.8, lambda: g.open_pause(settings=True)); at(0.9, shot('00i_settings')); at(0.2, lambda: g.messenger.send('escape')); at(0.6, lambda: g.title.activate(0)); at(0.7, shot('00j_leaving')); at(1.4, shot('00k_landed'))
        else:
            at(0.2, lambda: g.music_panel()); at(1.0, shot('00d_title_music')); at(0.2, lambda: g.ui.close())
            at(0.8, shot('00e_title_back'))
            at(0.2, lambda: g._begin()); at(1.5, shot('00f_started'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_PAUSE_ONLY'):
        M = g.messenger
        def info(tag):
            return lambda: print('PAUSE', tag, 'modal', type(g.ui.modal).__name__, 'quality', g.save.get('quality'),
                                 'post', getattr(g.post, 'on', None), 'ao', getattr(g.post, 'ao_on', None),
                                 'shadows', getattr(g.shadows, 'allowed', None), 'sens', g.save.get('mouse_sens'), 'fps', g.save.get('show_fps'))
        at(1.0, lambda: M.send('escape')); at(1.0, shot('p1_pause')); at(0.1, info('open'))
        at(0.2, lambda: M.send('arrow_down')); at(0.3, lambda: M.send('enter')); at(1.0, shot('p2_settings')); at(0.1, info('settings'))
        at(0.2, lambda: M.send('arrow_left')); at(1.0, shot('p3_medium')); at(0.1, info('medium'))
        at(0.2, lambda: M.send('arrow_left')); at(1.0, shot('p4_low')); at(0.1, info('low'))
        at(0.2, lambda: M.send('arrow_right')); at(0.2, lambda: M.send('arrow_right')); at(0.5, info('high'))
        for _ in range(2):
            at(0.15, lambda: M.send('arrow_down'))
        at(0.2, lambda: M.send('arrow_right')); at(0.2, info('sens+'))
        for _ in range(4):
            at(0.15, lambda: M.send('arrow_down'))
        at(0.2, lambda: M.send('enter')); at(0.8, shot('p5_fps_on')); at(0.1, info('fps'))
        at(0.2, lambda: M.send('enter')); at(0.2, info('fps off'))
        at(0.3, lambda: M.send('escape')); at(0.8, shot('p6_back_main'))
        at(0.2, lambda: M.send('arrow_down')); at(0.2, lambda: M.send('arrow_down')); at(0.2, lambda: M.send('enter'))
        at(1.0, shot('p7_help')); at(0.3, lambda: M.send('escape')); at(0.6, shot('p8_after_help')); at(0.1, info('after help'))
        at(0.3, lambda: M.send('escape')); at(0.8, shot('p9_resumed')); at(0.1, info('resumed'))
        at(0.3, lambda: M.send('l')); at(1.0, shot('p9b_journal')); at(0.1, lambda: print('JOURNAL', g.save.get('achievements')))
        at(0.3, lambda: M.send('escape'))
        at(0.3, lambda: g._title(force=True)); at(2.5, lambda: M.send('arrow_down')); at(0.1, lambda: M.send('arrow_down'))
        at(0.3, lambda: M.send('enter')); at(1.0, shot('p10_title_settings')); at(0.1, info('title settings'))
        at(0.3, lambda: M.send('escape')); at(0.8, shot('p11_title_back')); at(0.1, info('title back'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_MOTION'):
        # film strips of things that move, with the brightness of every frame (a flash shows as a jump):
        # COZY_MOTION=out,teleport,auto,lights,wind,water,panel,comet
        import numpy as np
        parts = os.environ['COZY_MOTION'].split(',')
        reel = dict(name=None)

        def record(name, secs, every):
            def f():
                reel.update(name=name, t0=clock.t, end=clock.t + secs, every=every, n=0, lum=[])
            at(0.05, f); t[0] += secs + 0.2

        def film(task):
            if reel['name'] is None:
                return task.cont
            now = clock.t - reel['t0']
            tex = g.win.getScreenshot()
            a = np.frombuffer(tex.getRamImageAs('RGB').getData(), np.uint8).reshape(tex.getYSize(), tex.getXSize(), 3)[::12, ::12] / 255.0
            reel['lum'].append((now, float((a @ np.array([0.2126, 0.7152, 0.0722])).mean())))
            if now >= reel['n'] * reel['every']:
                g.win.saveScreenshot(Filename.fromOsSpecific(os.path.join(OUT, f"{reel['name']}_{reel['n']:02d}.jpg"))); reel['n'] += 1
            if clock.t >= reel['end']:
                L = reel['lum']
                jump = max((abs(y - x) for i, (u, x) in enumerate(L) for v, y in L[i:i + 40] if v - u <= 0.25), default=0)
                print('MOTION', reel['name'], 'frames', len(L), 'brightness', round(min(y for _, y in L), 3), 'to', round(max(y for _, y in L), 3),
                      'largest change in 0.25 s', round(jump, 3),
                      'at', [round(u, 2) for i, (u, x) in enumerate(L) if any(abs(y - x) >= jump - 1e-6 for v, y in L[i:i + 40] if v - u <= 0.25)][:1])
                reel['name'] = None
            return task.cont
        g.taskMgr.add(film, 'film', sort=60)

        def eye(pid, ang, bearing, high, look_ang, look_high=1.0):
            """a still camera above the ground of a world, looking along the same bearing"""
            def f():
                p = g.world.by_id[pid]; g.mode = 'debugcam'; g.camera.wrtReparentTo(g.render)
                def pt(a_, h_):
                    d = g.world._frame_at(p, a_, bearing); return p.surface(d) + Vec3(*[float(x) for x in d]) * h_
                c = pt(ang, high); g.camera.setPos(c); g.camera.lookAt(pt(look_ang, look_high), (c - p.center).normalized())
            return f

        def back():
            g.mode = 'foot'; g.camera.reparentTo(g.head); g.camera.setPosHpr(0, 0, 0, 0, 0, 0)
        if 'lights' in parts:
            at(0.3, g.board); at(2.0, lambda: None); record('lights', 3.0, 0.2)
            at(0.1, g.disembark); at(1.0, lambda: None)
        if 'out' in parts:
            at(0.3, g.board); at(2.5, lambda: None)

            def go_out():
                reel.update(name='out', t0=clock.t, end=clock.t + 1.4, every=0.12, n=0, lum=[]); g.disembark()
            def go_in():
                reel.update(name='board', t0=clock.t, end=clock.t + 1.6, every=0.13, n=0, lum=[]); g.board()
            at(0.3, go_out); at(1.8, go_in); at(2.0, g.disembark); at(1.2, lambda: None)
        if 'teleport' in parts:
            def tp():
                reel.update(name='teleport', t0=clock.t, end=clock.t + 1.6, every=0.13, n=0, lum=[]); g.teleport('kettle')
            at(0.3, tp); at(2.2, lambda: g.teleport('hearth')); at(1.8, lambda: None)
        if 'panel' in parts:
            def close():
                reel.update(name='panel', t0=clock.t, end=clock.t + 0.5, every=0.04, n=0, lum=[]); g.ui.close()
            at(0.3, g.open_journal); at(1.0, close); at(0.9, lambda: None)
        if 'comet' in parts:
            def comet():
                reel.update(name='comet', t0=clock.t, end=clock.t + 4.0, every=0.3, n=0, lum=[]); g.act(('mystery',))
            at(0.3, comet); at(6.0, g.ui.close)
        if 'wind' in parts:
            for pid, a0, br, hi, a1 in (('bloomfall', 0.30, 1.2, 1.7, 0.45), ('hearth', 0.36, 2.4, 1.7, 0.5)):
                if pid == 'bloomfall':            # a meadow with flowers and a tree
                    p = g.world.by_id[pid]
                    a0, br = max(((a_ * 0.1, b_ * 0.2) for a_ in range(4, 16) for b_ in range(31)),
                                 key=lambda q: -abs(p.terrain.height(g.world._frame_at(p, *q)) - p.sea - 0.4)); a1 = a0 + 0.25
                at(0.2, lambda p=pid: g.teleport(p)); at(1.6, eye(pid, a0, br, hi, a1)); at(0.6, lambda: None); record(f'wind_{pid}', 3.0, 0.5)
                at(0.1, back)
        if 'water' in parts:
            def shore():
                p = g.world.by_id['bloomfall']; T = p.terrain
                wet = lambda a_, b_: T.height(g.world._frame_at(p, a_, b_)) - p.sea
                spots = [(a_ * 0.05, b_ * 0.1) for a_ in range(6, 50) for b_ in range(63)]
                a_, b_ = max(spots, key=lambda q: (0.3 < wet(*q) < 1.2) + sum(wet(q[0] + k * 0.06, q[1]) < -0.2 for k in range(1, 6)))
                eye('bloomfall', a_, b_, 2.4, a_ + 0.3, 0.0)()
            at(0.2, lambda: g.teleport('bloomfall')); at(1.6, shore); at(0.6, lambda: None); record('water', 3.0, 0.5); at(0.1, back)
        if 'auto' in parts:
            def fly():
                reel.update(name='auto', t0=clock.t, end=clock.t + 14.0, every=1.0, n=0, lum=[], q=None); g.travel('lumen')
            turn = dict(q=None, top=0.0, spd=[], pos=None)

            def watch(task):
                if g.mode == 'auto':
                    q = g.ship.getQuat(g.render).getForward(); dt = g.taskMgr.globalClock.getDt(); pos = g.ship.getPos(g.render)
                    if turn['q'] is not None and dt > 0:
                        turn['top'] = max(turn['top'], math.degrees(math.acos(max(-1, min(1, q.dot(turn['q']))))) / dt)
                        turn['spd'].append(((pos - turn['pos']).length() / dt, g.auto['phase'] if g.auto else ''))
                    turn['q'] = Vec3(q); turn['pos'] = Vec3(pos)
                return task.cont
            g.taskMgr.add(watch, 'watch', sort=61)
            def said():
                L = [s_ for s_, ph in turn['spd'] if ph == 'land']
                print('MOTION autopilot fastest turn', round(turn['top']), 'degrees per second; landing starts at', round(max(L[:6], default=0), 1), 'm/s')
            at(0.3, fly); at(16.5, said)
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_TITLEART'):
        # the picture behind the title, taken in the game itself. Views: eye distance from the pad, bearing, height / aim distance, bearing, height / view angle / turn left, tilt; more with ';'.
        # Each view gives <n>_all; with COZY_TITLEART_CUT also <n>_sky (without the world we stand on), <n>_black and <n>_white (to cut the world out): tools/make_title_shot.py joins them
        import math as _m
        from panda3d.core import NodePath, Shader
        from .world import SKY_VS
        home = g.world.by_id['hearth']
        def spot(p, m, br, z):
            d = g.world._frame_at(p, m / p.R, _m.radians(br)); return Vec3(*(d * (p.terrain.height(d) + z)))
        def view_(v):
            def f():
                g.aspect2d.hide(); p = g.world.by_id['hearth']; e, t, fov, turn = [[float(x) for x in q.split(',')] for q in v.split('/')]
                for q in g.world.planets:
                    q.sign.reparentTo(NodePath("gone")); [z.removeNode() for z in q.node.findAllMatches("**/label")]
                a, b = spot(p, *e), spot(p, *t); up = Vec3(a).normalized(); g.mode = 'shot'; g.camera.reparentTo(g.render); g.camera.setPos(p.center + a); g.camera.lookAt(p.center + b, up); g.camera.setHpr(g.camera, turn[0], turn[1], 0); g.camLens.setFov(fov[0])
            return f
        def factory():                      # the ship everybody starts with; the save is left as it was
            old = [g.save[k] for k in ('ship', 'paint', 'trail')]; g.save['ship'], g.save['paint'], g.save['trail'] = 'acorn', 'factory', 'classic'; g.apply_ship(); g.save['ship'], g.save['paint'], g.save['trail'] = old
        at(0.1, factory); at(0.1, lambda: g.teleport('hearth')); at(3.0, lambda: None)
        for i, v in enumerate(os.environ['COZY_TITLEART'].split(';')):
            at(0.2, view_(v)); at(1.6, shot(f'{i}_all'))
            if os.environ.get('COZY_TITLEART_CUT'):
                def backdrop(k):
                    def f():
                        g.post.set_enabled(False); g.world.sky.setShader(Shader.make(Shader.SL_GLSL, SKY_VS, f'#version 150\nout vec4 o; void main(){{ o = vec4({k}, {k}, {k}, 1.0); }}'), 5000)
                        for q in g.world.planets:
                            if q is not home:
                                q.node.hide()
                        for n in (g.world.sun, *(getattr(g.world, x) for x in ('belt_node', 'glow', 'corona') if hasattr(g.world, x))):
                            n.hide()
                    return f
                at(0.1, lambda: (home.node.hide(), g.ship.hide())); at(0.6, shot(f'{i}_sky')); at(0.1, lambda: (home.node.show(), g.ship.show()))
                at(0.1, backdrop(0.0)); at(0.5, shot(f'{i}_black')); at(0.1, backdrop(1.0)); at(0.5, shot(f'{i}_white'))
        at(0.3, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_PANELS'):
        # every store panel and every HUD state in one short run
        def stock_up():
            for k, vals in (('owned', ['teacup', 'pipmoon', 'lantern', 'wildroot']), ('items', ['lamp', 'globe', 'record', 'rug']),
                            ('wish', ['saltwind', 'foldlight', 'skyline', 'mossymail'])):
                for v in vals:
                    if v not in g.save[k]:
                        g.save[k].append(v)
        at(0.5, stock_up)
        for name, fn in () if os.environ['COZY_PANELS'] == 'maps' else (('q01_profile', g.profile), ('q02_library', g.library), ('q03_wishlist', lambda: g.act(('wishlist',))),
                         ('q04_starmap', g.open_map), ('q05_help', g.open_help), ('q06_music', g.music_panel), ('q07_films', g.films_panel),
                         ('q08_journal', g.open_journal), ('q09_teleport', g.teleport_menu), ('q10_stall', lambda: g.shop_action(('astra',))),
                         ('q11_game', lambda: g.game_panel('lantern')), ('q12_game_owned', lambda: g.game_panel('teacup')),
                         ('q13_campfire', lambda: g.act(('profile',)))):
            at(0.2, fn); at(0.7, shot(name)); at(0.1, lambda: g.ui.close())
        at(0.3, lambda: g.ui.suggest(g.world.cover_tex('lantern'), 'Lantern Keep', 'You would like this one, a cozy game by a tiny studio.', 'Pip-Pip'))
        at(0.8, shot('q20_tip'))
        at(0.2, lambda: g.ui.toast('You found a hidden game! +50 points')); at(0.4, shot('q21_toast'))
        at(0.1, lambda: g.minimap.toggle_big()); at(1.2, shot('q30_map')); at(0.1, lambda: g.minimap._show_world(g.minimap._planet_of('kettle'))); at(0.4, shot('q31_world')); at(0.1, lambda: g.minimap.toggle_big())
        at(0.3, g.open_pause); at(0.9, shot('q32_pause')); at(0.1, lambda: g.ui.modal.back())
        at(0.5, lambda: g.travel('lumen')); at(4.0, shot('q22_flight'))
        at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    def town_tour(what):
        """a grown city (stage C2): places = into every place and out by every way, talking to everybody there; streets = the districts, everybody out of doors, the tram, the map, what happens now and then"""
        gen = os.environ.get('COZY_HALL', 'cozy'); keys = os.environ.get('COZY_PLACES', '').split(',') if os.environ.get('COZY_PLACES') else None; bad = []
        H = lambda: g.halls[gen]
        def fail(*a): bad.append(a); print('TOWN-WRONG', *a)
        at(0.2, lambda: g.teleport(dict(cozy='kettle', horror='hollowmoon', puzzle='tessera', pvp='ironpeak', platformer='skyhop', open='bloomfall')[gen]))
        def enter(): g.mode = 'foot'; g.camera.reparentTo(g.head); g.camera.setPosHpr(0, 0, 0, 0, 0, 0); g.enter_hall(gen)
        at(2.0, enter); at(1.5, lambda: H().need_city()); at(1.0, shot('t00_in'))
        from .townrooms import WAYS
        from .bigtown import plan_of; plan = plan_of(gen)
        said = {}
        def talk(name, tag):
            def ask(k):
                def f():
                    (g.inside.action(('folk', name)) if tag == 'in' else H().action(('life', 'folk', name))); pan = g.ui.modal
                    if g.ui.modal is None and not g.ui.open: fail('no page', name)
                    said.setdefault(name, set()).add(g._last_line)
                return f
            q = next(q for q in plan.PEOPLE if q['name'] == name)
            for k in range(len(q['lines']) + 2):
                at(0.12, ask(k))
                if k == 1: at(0.7, shot('t2_' + name.replace(' ', '')))
                at(0.05, lambda: g.ui.close())
            at(0.05, lambda: (print('TOWN-SAID', name, len(said[name] & set(q['lines'])), 'of', len(q['lines'])), len(said[name] & set(q['lines'])) < len(q['lines']) and fail('lines missing', name)))
        if what == 'places':
            for p in plan.PLACES:
                key = p['key']
                if p.get('room') or key == 'tea' or keys and key not in keys: continue
                def stand(k=key): d = H().city.big.doors[k]; H().travel_to(d['x'] + d['fx'] * 5.5, d['y'] + d['fy'] * 5.5, d['deg']); g.pitch = 8; g.head.setP(8)
                at(0.2, stand); at(1.0, shot(f't1_{key}_a'))
                for w in (None, *WAYS.get(key, {})):
                    at(0.2, lambda k=key: setattr(g, '_t_in', clock.t) or g.act(('place', k))); at(2.6, lambda k=key: getattr(g.inside, 'key', None) == k or fail('not inside', k))
                    if w is None:
                        at(0.3, shot(f't1_{key}_b')); at(0.1, lambda: g.keys.__setitem__('w', True)); at(0.8, lambda: g.keys.__setitem__('w', False)); at(0.3, shot(f't1_{key}_c'))
                        def near(k=key):          # everything that can be used here can be reached and answers
                            for (ip, words, action, r) in list(g.inside.items):
                                if action[0] == 'mg' and action[1] not in ('folk', 'start', 'sort', 'bell'):
                                    try: g.act(action)
                                    except Exception as e: fail('item', k, words, repr(e))
                                    g.ui.close()
                        at(0.1, near); at(0.8, shot(f't1_{key}_d')); at(0.1, lambda: (g.ui.close(), g.act(('mg', 'start'))) if any(i[2] == ('mg', 'start') for i in g.inside.items) else None); at(1.8, shot(f't1_{key}_e')); at(0.1, lambda: g.inside.mg and hasattr(g.inside.mg, 'stop') and g.inside.mg.stop())
                        for q in plan.PEOPLE:
                            if q.get('in') == key: talk(q['name'], 'in')
                    at(0.2, lambda way=w: g.act(('leave_by', way) if way else ('leave_hall',)))
                    def out(k=key, way=w):
                        if g.inside is not H(): return fail('still inside', k, way)
                        x, y, z = H().player(); d = H().city.big.doors[k]; e = WAYS[k][way] if way else None; ex, ey = (e[0], H().city.y0 + e[1]) if e else (d['x'] + d['fx'] * 2.4, d['y'] + d['fy'] * 2.4)
                        c = H().collide(x, y, z)
                        if math.hypot(x - ex, y - ey) > 1.2 or math.hypot(c[0] - x, c[1] - y) > 0.3: fail('came out at the wrong spot', k, way, round(x, 1), round(y - H().city.y0, 1), round(z, 1))
                        print('TOWN-OUT', k, way, round(x, 1), round(y - H().city.y0, 1), round(z, 1))
                    at(2.2, out); at(0.1, shot(f't1_{key}_out_{w or "door"}'))
        else:
            only = os.environ.get('COZY_ONLY', ''); views = {} if only else plan.VIEWS
            for k, (u, v, h, p) in views.items():
                def go(u=u, v=v, h=h, p=p): H().travel_to(u, H().city.y0 + v, h); g.pitch = p; g.head.setP(p)
                at(0.2, go); at(1.5, shot('t3_' + k))
            for q in plan.PEOPLE:
                if 'at' in q and not only:
                    def by(q=q): a = math.radians(q['face']); s = next(s for s in H().city.folk.people if s.q is q); x, y = s.x + math.sin(a) * 2.2, s.y - math.cos(a) * 2.2; H().travel_to(x, y, math.degrees(math.atan2(-(s.x - x), s.y - y))); g.pitch = 0; g.head.setP(0)
                    at(0.2, by); at(1.0, shot('t4_' + q['name'].replace(' ', ''))); talk(q['name'], 'out')
            for i, name in enumerate(plan.MORE):          # the eight of the old town, with what they have to say since it has grown
                def old(i=i, name=name): k = next(j for j, q in enumerate(H().city.life.talkers) if q['name'] == name); g._last_line = None; H().action(('life', 'talk', k)); said.setdefault(name, set()).add(g._last_line); g.ui.close()
                for _ in range(14): at(0.05, old)
                at(0.05, lambda name=name: (print('TOWN-SAID', name, len(said[name] & set(plan.MORE[name])), 'of', len(plan.MORE[name]), 'new lines'), set(plan.MORE[name]) <= said[name] or fail('lines missing', name)))
            def ride(): T = H().city.folk.tram; H().travel_to(T.x + 3, T.y, 90) if gen == 'cozy' else None; T.wait = 1.0; T.ride()
            at(0.2, ride); at(2.0, shot('t5_tram_a')); at(5.0, shot('t5_tram_b')); at(0.1, lambda: H().city.folk.tram.ride()); at(0.8, shot('t5_tram_c'))
            at(0.1, lambda: g._on_b()); at(1.6, shot('t6_map')); at(0.1, lambda: g._on_b()); at(0.6, shot('t6_minimap'))
            for k, (u, v, h) in plan.SIGHTS.items():
                def happen(k=k, u=u, v=v, h=h): E = H().city.folk.news; E.now and E.stop(); H().travel_to(u, H().city.y0 + v, h); g.pitch = 2; g.head.setP(2); E.start(k)
                at(0.2, happen); at(14.0 if k == 'parade' else 9.0 if k == 'boat' else 5.0, shot('t7_' + k))
            at(0.1, lambda: print('TOWN-COUNT', H().city.folk.count(), 'residents,', len(plan.PEOPLE) + len(H().city.life.talkers), 'with a name,', len({q['fig'] for q in plan.PEOPLE}), 'looks,', len(plan.PLACES), 'places,', len(plan.DISTRICTS), 'districts,', len(plan.THREADS), 'stories'))
        at(0.3, lambda: print('TOWN-DONE', what, len(bad), 'wrong', bad))

    if os.environ.get('COZY_TOWN'):
        town_tour(os.environ['COZY_TOWN']); at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_CITY_ONLY'):
        city_tour(); at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'; os.environ['COZY_DUMP'] = '1'

    if os.environ.get('COZY_MAP_ONLY') and not os.environ.get('COZY_DUMP'):
        map_tour(); at(0.5, g.userExit)
        os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_HALL'] = '__none__'

    if os.environ.get('COZY_SCRIPT'):
        # a list of steps kept outside the game (tests/integration/play/*.py): it gets at(), shot(), walk() and the game itself
        exec(compile(open(os.environ['COZY_SCRIPT'], encoding='utf8').read(), os.environ['COZY_SCRIPT'], 'exec'), dict(g=g, at=at, shot=shot, walk=walk, look=look, until=until, t=t, os=os, math=math, Vec3=Vec3))
        at(0.5, g.userExit); os.environ['COZY_HALLS_ONLY'] = '1'; os.environ['COZY_MAP_ONLY'] = '1'

    if os.environ.get('COZY_HALLS_ONLY'):
        if not os.environ.get('COZY_MAP_ONLY'):
            hall_tour(); at(0.5, g.userExit)
        steps.sort(key=lambda x: x[0])
        state = dict(i=0)

        def tick0(task):
            now = clock.now(task.time)
            while state['i'] < len(steps) and now >= steps[state['i']][0]:
                try:
                    if steps[state['i']][1]() == 'wait':                 # not yet: the clock stands still with the step
                        clock.t = steps[state['i']][0]; break
                except Exception:
                    import traceback; traceback.print_exc()
                state['i'] += 1
            return task.cont
        g.taskMgr.add(tick0, 'autotest')
        return

    at(0, shot('01_spawn'))
    at(0.2, look(60, 5)); at(1.0, shot('02_turn'))
    at(0.2, look(60, 0)); at(1.0, shot('03_turn2'))
    at(0.2, look(90, -5)); at(1.0, shot('04_turn3'))
    at(0.2, walk(True)); at(1.5, walk(False)); at(0.5, shot('05_walked'))
    at(0.2, lambda: g._on_b()); at(2.0, shot('05b_bigmap')); at(0.2, lambda: g._on_b())
    at(0.2, lambda: g.act(('profile',))); at(0.6, shot('06_profile'))
    at(0.2, lambda: g.ui.close())
    at(0.2, lambda: g.travel('lumen')); at(1.5, shot('07_takeoff')); at(2.5, shot('08_space'))
    at(1.0, shot('08b_space')); at(9.0, shot('09_lumen_landed'))
    at(0.2, lambda: g.disembark()); at(1.0, shot('10_lumen_foot'))
    at(0.2, look(180, 0)); at(1.0, shot('11_lumen_look'))
    at(0.2, lambda: g.start_match()); at(1.4, shot('12_match'))
    at(0.2, lambda: g.swipe(1)); at(0.25, shot('13_match_swipe')); at(1.2, shot('13b_match_next'))
    at(0.2, lambda: g.swipe(-1)); at(0.2, shot('14_match_slice')); at(1.2, lambda: g.end_match()); at(1.0, shot('14b_back'))
    at(0.2, lambda: g.act(('catalog',))); at(1.4, shot('15_catalog')); at(0.2, lambda: g._side_key(1)); at(0.8, shot('16_catalog_next'))
    at(0.2, lambda: g.close_stage()); at(1.0, lambda: g.act(('gems',))); at(1.4, shot('17_gems')); at(0.2, lambda: g.close_stage())
    at(1.0, lambda: g.act(('telescope',))); at(1.4, shot('18_telescope')); at(0.2, lambda: g._side_key(1)); at(1.0, shot('18b_telescope_next'))
    at(0.2, lambda: g.close_stage()); at(1.0, look(150, 10)); at(0.3, lambda: g.act(('mystery',))); at(0.9, shot('19_comet')); at(2.2, shot('19b_comet_card'))
    at(1.2, shot('19c_comet_panel')); at(0.2, lambda: g.ui.close())
    def stock():
        for k, vals in (('owned', ['teacup', 'pipmoon', 'lantern', 'wildroot']), ('items', ['lamp', 'globe', 'record', 'rug', 'wp-isles', 'code-skin', 'ghost']),
                        ('wish', ['saltwind', 'foldlight', 'skyline', 'mossymail'])):
            for v in vals:
                if v not in g.save[k]:
                    g.save[k].append(v)
    def stand(x, y, h, p=0):
        def f():
            g.body.setPos(g.home.root.getPos() + Vec3(x, y, 1.7)); g.body.setH(h); g.pitch = p; g.head.setP(p)
        return f
    at(0.2, stock)
    at(0.2, lambda: g.teleport('hearth')); at(2.0, lambda: g.enter_home()); at(1.6, shot('70_home_door'))
    for name, x, y, h, p in (('71_home_overview', 8.6, -6.0, 50, -12), ('72_home_profile', 0, 2.4, 0, 6), ('73_home_wishlist', 6.4, -1.9, -90, 8),
                             ('74_home_trophies', 4.4, 3.6, 0, 0), ('75_home_library', -6.2, 3.4, 0, 4), ('76_home_lounge', -1.6, -1.2, 95, -8),
                             ('77_home_collection', 3.3, -3.5, 180, -4), ('78_home_taste', -1.0, -3.9, 180, 4), ('79_home_galaxy', 1.6, -3.4, 0, -18),
                             ('79b_home_bed', 4.5, 1.0, -40, -8)):
        at(0.1, stand(x, y, h, p)); at(0.7, shot(name))
    at(0.1, lambda: g._music_key('up')); at(0.1, lambda: g._music_key('next')); at(0.1, lambda: g._on_m()); at(0.4, shot('79c_home_muted'))
    at(0.1, lambda: g._on_m()); at(0.1, lambda: g.music_panel()); at(0.6, shot('79d_music_panel'))
    at(0.1, lambda: g.music_volume(-0.1)); at(0.1, lambda: g.music_panel()); at(0.5, lambda: g.ui.close())
    at(0.2, lambda: g.leave_home()); at(1.4, shot('80_outside'))
    hall_tour()
    shop_tour()
    city_tour()
    for pid in (() if os.environ.get('COZY_QUICK') else ('hollowmoon', 'bloomfall', 'bazaar', 'ironpeak', 'kettle', 'tessera', 'skyhop', 'hearth')):
        at(0.2, (lambda p=pid: g.travel(p))); at(16.0, shot(f'20_{pid}_ship'))
        at(0.2, lambda: g.disembark()); at(0.8, shot(f'21_{pid}_foot'))
        at(0.1, look(120, 0)); at(0.8, shot(f'22_{pid}_look'))
    at(0.2, lambda: g.teleport('hollowmoon')); at(2.0, shot('40_tp_hollowmoon'))
    at(0.1, look(180, 5)); at(0.8, shot('41_tp_hollowmoon_look'))
    at(0.2, lambda: g.teleport('kettle')); at(2.0, shot('42_tp_kettle'))
    at(0.1, look(180, 5)); at(0.8, shot('43_tp_kettle_look'))
    at(0.2, lambda: g.teleport('ironpeak')); at(2.0, shot('44_tp_ironpeak')); at(0.1, look(180, 5)); at(0.8, shot('45_tp_ironpeak_look'))
    at(0.2, lambda: g.teleport('tessera')); at(2.0, shot('46_tp_tessera')); at(0.1, look(180, 15)); at(0.8, shot('47_tp_tessera_look'))
    at(0.2, lambda: g.teleport('skyhop')); at(2.0, shot('48_tp_skyhop')); at(0.1, look(180, 15)); at(0.8, shot('49_tp_skyhop_look'))
    at(0.2, lambda: g.teleport('bloomfall')); at(2.0, shot('50_tp_bloomfall')); at(0.1, look(180, 5)); at(0.8, shot('51_tp_bloomfall_look'))
    def lm_view(pid):
        def f():
            g.mode = 'debugcam'
            pl = g.world.planets[pid] if isinstance(g.world.planets, dict) else [x for x in g.world.planets if x.id == pid][0]
            up = pl.landmark_up; c = pl.landmark_pos
            side = up.cross(Vec3(0, 0, 1)); side = side if side.length() > 0.1 else up.cross(Vec3(1, 0, 0)); side.normalize()
            g.camera.reparentTo(g.render); g.camera.setPos(c + up * 9 + side * 22); g.camera.lookAt(c + up * 4, up)
        return f
    for pid in ['ironpeak', 'hollowmoon', 'bloomfall', 'kettle', 'tessera', 'skyhop', 'bazaar', 'lumen']:
        at(0.2, (lambda p=pid: g.teleport(p))); at(1.6, lm_view(pid)); at(0.6, shot(f'60_lm_{pid}'))
    at(0.2, lambda: (setattr(g, 'mode', 'foot'), g.camera.reparentTo(g.head), g.camera.setPosHpr(0, 0, 0, 0, 0, 0)))
    at(0.2, lambda: g.travel('lumen')); at(6.0, shot('52_space_signs'))
    at(0.2, lambda: g.teleport_menu()); at(0.5, shot('53_tp_menu')); at(0.2, lambda: g.ui.close())
    at(0.2, lambda: g.shop_action(('astra',))); at(0.5, shot('30_stall'))
    at(0.2, lambda: g.ui.close()); at(0.2, lambda: g.game_panel('lantern')); at(0.5, shot('31_game'))
    at(0.2, lambda: g.ui.close()); at(0.2, g.open_map); at(0.5, shot('32_map'))
    at(0.2, lambda: g.ui.close()); at(0.2, lambda: g.act(('wishlist',))); at(0.5, shot('33_wishlist'))
    at(0.2, lambda: g.ui.close()); at(0.2, lambda: g.library()); at(0.5, shot('34_library'))
    at(0.2, lambda: g.ui.close()); at(0.2, lambda: g.profile()); at(0.5, shot('35_campfire'))
    at(0.2, lambda: g.ui.close()); at(0.2, lambda: g.game_panel('teacup')); at(0.5, shot('36_game_owned'))
    at(0.2, lambda: g.ui.close()); at(0.2, lambda: g.open_help()); at(0.5, shot('37_help'))
    at(0.2, lambda: g.ui.close()); at(0.2, lambda: g.toggle_music()); at(0.5, shot('38_music'))
    at(0.5, g.userExit)

    state = dict(i=0)

    def tick(task):
        now = clock.now(task.time)
        while state['i'] < len(steps) and now >= steps[state['i']][0]:
            try:
                steps[state['i']][1]()
            except Exception as e:
                import traceback; traceback.print_exc()
            state['i'] += 1
        return task.cont
    g.taskMgr.add(tick, 'autotest')
