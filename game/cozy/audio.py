"""Sound of the places: quiet ambience loops under the music (wind on the planets, crickets at night, a deep hum
in space, wind chimes in the towns) that crossfade as you move, footsteps that follow your walking pace and the
ground under you, and a soft thud when you land a jump. All sounds come from tools/make_sfx.py."""
import random
from panda3d.core import Vec3

LOOPS = ('amb_wind', 'amb_night', 'amb_space', 'amb_town')
# what you hear in the districts of a grown city and inside its places: the loop, how loud
DISTRICT = dict(garden=('loc_garden', .30), bakers=('loc_bakers', .26), craft=('loc_craft', .24), halt=('loc_halt', .24), river=('loc_river', .30), steps=('loc_steps', .26))
ROOM = dict(bakery=('loc_fire', .34), books=('loc_clock', .30), flowers=('loc_garden', .24), knit=('loc_clock', .16), toys=('loc_craft', .14), post=('loc_clock', .24), cats=('loc_fire', .24), music=('loc_strings', .30), pottery=('loc_wheel', .30), jam=('loc_fire', .28), cinema=('loc_film', .26))
DISTRICT.update(lantern=('loc_lantern', .30), wharf=('loc_fog', .22), clock=('loc_clock', .20), stage=('loc_stage', .28), canal=('loc_fog', .32), graves=('loc_graves', .30), raven=('loc_ravens', .30),          # Hollow Town
                arcade=('loc_arcade', .26), gears=('loc_gears', .26), glow=('loc_glow', .30), under=('loc_under', .30), heights=('loc_high', .28), stars=('loc_stars', .32))          # Prism City
ROOM.update(nbakery=('loc_fire', .30), fortune=('loc_whisper', .10), lanterns=('loc_craft', .12), wax=('loc_boil', .30), clocks=('loc_clock', .34), puppets=('loc_stage', .20), ghosttea=('loc_whisper', .14), under=('loc_strings', .22), belltower=('loc_ravens', .16), raven=('loc_fire', .28), whispers=('loc_whisper', .30), crypt=('loc_choir', .30))
ROOM.update(lightworks=('loc_glow', .20), glasslib=('loc_stars', .24), clinic=('loc_craft', .12), arcade=('loc_arcade', .32), noodle=('loc_boil', .30), riddle=('loc_whisper', .12), carto=('loc_clock', .16), clockcore=('loc_gears', .34), observatory=('loc_stars', .34), musiclab=('loc_synth', .28), lens=('loc_wheel', .24), capsule=('loc_high', .16))
HARD_FLOORS = {'pvp', 'puzzle', 'shop'}        # stone and metal underfoot; elsewhere earth and grass


class Audio:
    def __init__(self, g):
        self.g = g
        self.loops = {k: g.loop_sfx(k) for k in LOOPS}
        self.vol = {k: 0.0 for k in LOOPS}
        self.last = None
        self.walked = 0.0
        self.was_ground = True
        self.fall = 0.0

    def _targets(self):
        g = self.g
        t = {k: 0.0 for k in LOOPS}
        m = g.mode
        if m in ('title', 'intro', 'stage'):
            return t
        if m == 'home':
            inside = getattr(g, 'inside', None)
            if inside is not None and inside is not getattr(g, 'home', None):
                c = getattr(inside, 'city', None)
                if c is not None and inside.in_city():
                    night = c.theme.get('sun', 1) <= 0
                    t['amb_town'] = 0.22
                    t['amb_night' if night else 'amb_wind'] = 0.12
                    d = c.big.district(*inside.player().xy) if getattr(c, 'big', None) is not None else None
                    if d is not None and d['key'] in DISTRICT:
                        k, v = DISTRICT[d['key']]; t[k] = v; t['amb_town'] = 0.10
                else:
                    t['amb_town'] = 0.08; r = ROOM.get(getattr(inside, 'key', None))
                    if r:
                        t[r[0]] = r[1]; t['amb_town'] = 0.03
            return t
        pos = g.ship.getPos(g.render) if m in ('ship', 'auto') else g.body.getPos(g.render)
        p = g.world.planet_at(pos)
        if p is None:
            t['amb_space'] = 0.3 if m in ('ship', 'auto') else 0.2
            return t
        sun = -p.center
        up = pos - p.center
        if up.length() > 0:
            up.normalize()
        sun.normalize()
        day = up.dot(sun) > -0.1 and p.id != 'hollowmoon'
        near_ground = (pos - p.center).length() < p.R * 1.25
        k = 1.0 if near_ground else 0.5
        if day:
            t['amb_wind'] = 0.2 * k
        else:
            t['amb_night'] = 0.24 * k
        return t

    def update(self, dt):
        g = self.g
        paused = g.ui.modal is not None
        tg = self._targets() if not paused else {}
        for k in tg:
            if k not in self.loops:                                    # a sound of one place is fetched when you come there
                self.loops[k] = g.loop_sfx(k); self.vol[k] = 0.0
        for k, s in self.loops.items():
            if s is None:
                continue
            v = self.vol[k]
            v += (tg.get(k, 0.0) - v) * min(1.0, dt * 0.8)
            self.vol[k] = v
            s.setVolume(v)
        self._steps(dt)

    def _steps(self, dt):
        g = self.g
        if g.mode not in ('foot', 'home') or g.ui.open:
            self.last = None
            return
        pos = g.body.getPos(g.render)
        ground = getattr(g, '_grounded', True)
        if self.last is not None:
            d = pos - self.last
            # land: you were in the air and come down
            if ground and not self.was_ground and self.fall > 0.35:
                g.sfx('land', 0.35)
                self.walked = 0.0
            if not ground:
                self.fall += dt
            else:
                self.fall = 0.0
            if ground and d.length() < 2.0:
                self.walked += d.length()
                stride = 2.3 if g.keys.get('shift') else 1.8
                if self.walked > stride:
                    self.walked = 0.0
                    inside = getattr(g, 'inside', None) if g.mode == 'home' else None
                    if inside is None:
                        hard = False                                   # planet ground
                    elif inside is getattr(g, 'home', None) or getattr(inside, 'genre', None) in HARD_FLOORS:
                        hard = True                                    # the cabin's boards, stone and metal towns
                    elif hasattr(inside, 'in_city') and not inside.in_city():
                        hard = True                                    # hall floors
                    else:
                        hard = False
                    kind = 'step_hard' if hard else 'step_soft'
                    g.sfx(f'{kind}{random.randrange(3)}', 0.16, random.uniform(0.92, 1.08))
        self.was_ground = ground
        self.last = Vec3(pos)
