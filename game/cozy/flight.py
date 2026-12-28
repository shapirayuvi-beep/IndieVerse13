"""Ship flight: a small, self-contained flight model with mass, a spooling engine, smooth turning and a chase camera.

How it feels
  * The engine spools up and down: thrust never jumps from zero to full.
  * In space there is no air, so the ship keeps gliding when you let go. Inside a planet's air there is drag.
  * Turning has inertia: the mouse sets how fast you want to turn, and the ship eases into that turn rate.
  * Flight assist (on by default, V switches it) quietly cancels sideways drift so the ship goes where it points,
    and X brakes. With assist off it is pure Newtonian flight.
  * Speed: W/S push forward and back, the mouse wheel sets a cruise throttle the engine holds for you, Shift boosts.
  * Free 3D movement: A/D slide, Space/Ctrl move up and down, Q/E roll.
  * Planets pull you in gently, and the ground pushes back: a soft bounce with sparks if you hit it too fast,
    and a calm landing if you come down slowly and upright.

All physics runs in fixed 1/120 s steps, whatever the frame rate, so the ship flies the same on every computer."""
import math
import random
from panda3d.core import Vec3, Point3, Quat
from .data import c as hexc

STEP = 1.0 / 120.0

# tuning, in metres and seconds
THRUST = 30.0          # forward acceleration at full throttle
BOOST = 72.0           # forward acceleration with Shift
REVERSE = 20.0
STRAFE = 16.0
LIFT = 18.0
VMAX, VMAX_BOOST = 160.0, 340.0
SPOOL_UP, SPOOL_DOWN = 2.6, 3.6     # how fast the engine answers (1/s)
TURN_MAX = (110.0, 95.0, 150.0)     # yaw, pitch, roll in degrees per second
TURN_RESPONSE = 7.0                 # how quickly the ship reaches the turn rate you ask for (1/s)
MOUSE = 0.1                         # degrees of turn per pixel of mouse
ASSIST_SIDE = 1.6                   # how strongly flight assist removes sideways drift (1/s)
BRAKE = 1.8
AIR_DRAG = 0.55
RESTITUTION = 0.3
GROUND_FRICTION = 0.55


EDGE_SOFT, EDGE_HARD = 700.0, 830.0     # the solar system's soft edge, metres from the Sun (see nav.py)


def turn_toward(g, node, want, angle):
    """rotate node so its nose turns toward the direction want, by at most angle radians"""
    from panda3d.core import Quat
    cur = node.getQuat(g.render).getForward()
    want = Vec3(want); want.normalize()
    axis = cur.cross(want); sn = axis.length()
    if sn < 1e-4:
        if cur.dot(want) > 0:
            return
        axis = node.getQuat(g.render).getUp(); sn = 1.0     # pointing straight away: turn about the ship's own up
    ang = min(angle, math.atan2(sn, cur.dot(want)))
    axis /= sn
    q = Quat(); q.setFromAxisAngleRad(ang, axis)
    node.setQuat(g.render, node.getQuat(g.render) * q)


def smooth(cur, target, rate, dt):
    """move cur toward target, frame-rate independent"""
    return target + (cur - target) * math.exp(-rate * dt)


def ripple(t):
    """a small, smooth unrest between -1 and 1 for flames and lamps; the same at every frame rate, never a flicker"""
    return 0.5 * math.sin(t * 4.3) + 0.3 * math.sin(t * 7.1 + 1.3) + 0.2 * math.sin(t * 2.2 + 4.0)


class Flight:
    def __init__(self, g):
        self.g = g
        self.spool = 0.0          # engine output 0..1 (with boost up to 1.6)
        self.cruise = 0.0         # throttle the engine holds without keys, 0..1
        self.assist = True
        self.rate = [0.0, 0.0, 0.0]   # yaw, pitch, roll in degrees per second
        self.acc = 0.0
        self.bank = 0.0
        self.shake = 0.0
        self.cam_vel = Vec3(0)
        self.cam_up = None
        self.cam_off = None
        self.fov = 78.0
        self.exhaust_t = 0.0
        self.dust_t = 0.0
        self.warn = ''
        self.engine = None
        self.last_pos = None
        self.t = 0.0
        self.sink = 0.0; self.sink_v = 0.0     # the legs give a little on touch-down, then push back
        self.was_down = True
        self.pose_v = None; self.pose_f = None; self.lean = [0.0, 0.0]; self.hover = 0.0

    # ------------------------------------------------------------ inputs
    def wheel(self, d):
        self.cruise = max(0.0, min(1.0, round(self.cruise + d * 0.1, 2)))
        self.g.ui.toast(f'Cruise throttle {int(self.cruise * 100)}%' + ('  (engine idle)' if self.cruise == 0 else ''), 1.4)

    def toggle_assist(self):
        self.assist = not self.assist
        self.g.ui.toast('Flight assist on: the ship goes where it points' if self.assist else
                        'Flight assist off: pure space physics, you keep every bit of momentum', 2.6)

    # ------------------------------------------------------------ per frame
    def update(self, dt, mdx, mdy):
        """returns the planet under the ship (or None); moves the ship and keeps game.ship_vel up to date"""
        g = self.g
        k = g.keys.get
        s = g.ship
        thr = Vec3((1 if k('d') else 0) - (1 if k('a') else 0),
                   (1 if k('w') else 0) - (1 if k('s') else 0),
                   (1 if k('space') else 0) - (1 if (k('control') or k('c')) else 0))
        boost = bool(k('shift'))
        brake = bool(k('x'))
        # turning: the mouse asks for a turn rate, the ship eases into it (mass), keys roll
        want = [0.0, 0.0, 0.0]
        if dt > 0:
            want[0] = max(-TURN_MAX[0], min(TURN_MAX[0], -mdx * MOUSE / dt))
            want[1] = max(-TURN_MAX[1], min(TURN_MAX[1], -mdy * MOUSE / dt))
        want[2] = ((1 if k('e') else 0) - (1 if k('q') else 0)) * TURN_MAX[2]
        pos = s.getPos(g.render)
        p = g.world.planet_at(pos)
        # the engine: forward demand is the key or the cruise throttle, whichever is more
        demand = max(self.cruise, thr.y) if thr.y >= 0 else thr.y
        if boost and demand >= 0:
            demand = max(demand, 1.0) * 1.6
        if g.ship_landed and getattr(self, 'wait_release', False) and thr.z <= 0 and thr.y <= 0:
            self.wait_release = False      # keys let go after the autopilot set the ship down
        if g.ship_landed:
            # (a key still held from the approach does not lift the ship straight off again)
            if (thr.z > 0 or thr.y > 0 or self.cruise > 0) and not getattr(self, 'wait_release', False):
                g.ship_landed = False
                up = (pos - p.center).normalized() if p else s.getQuat(g.render).getUp()
                g.ship_vel = up * 8
                self.spool = 0.3
                g.sfx('whoosh', 0.4, 0.7)
                # a puff of dust from the pad and a small jolt as the ship lifts off
                if p is not None:
                    self.touch_dust(pos, up, 34)
                self.shake = max(self.shake, 0.18)
            else:
                # on the ground you can still turn on the spot to pick a direction for take-off
                self.spool = smooth(self.spool, 0.0, SPOOL_DOWN, dt)
                self.rate = [smooth(self.rate[0], want[0], TURN_RESPONSE, dt), 0.0, 0.0]
                s.setH(s, self.rate[0] * dt)
                self.bank = smooth(self.bank, 0.0, 4.0, dt)
                self._effects(dt, 0.0, 0.0, False, pos)
                return p, 'landed'
        # fixed physics steps
        self.acc += dt
        n = 0
        landed = False
        while self.acc >= STEP and n < 12:
            self.acc -= STEP; n += 1
            for i in range(3):
                self.rate[i] = smooth(self.rate[i], want[i], TURN_RESPONSE, STEP)
            s.setH(s, self.rate[0] * STEP); s.setP(s, self.rate[1] * STEP); s.setR(s, self.rate[2] * STEP)
            rate = SPOOL_UP if abs(demand) > abs(self.spool) else SPOOL_DOWN
            self.spool = smooth(self.spool, demand, rate, STEP)
            landed = self._step(STEP, thr, boost, brake, p) or landed
            if landed:
                break
        if n == 12:
            self.acc = 0.0
        pos = s.getPos(g.render)
        sp = g.ship_vel.length()
        # cosmetic banking of the model when you turn, so turns read clearly
        self.bank = smooth(self.bank, -self.rate[0] * 0.25 - thr.x * 10.0, 4.0, dt)
        self._effects(dt, max(0.0, self.spool), sp, boost, pos)
        return p, 'landed' if landed else 'flying'

    def _step(self, h, thr, boost, brake, p):
        g = self.g
        s = g.ship
        q = s.getQuat(g.render)
        fwd, right, upv = q.getForward(), q.getRight(), q.getUp()
        v = g.ship_vel
        # thrust
        if self.spool >= 0:
            a = fwd * (THRUST * min(self.spool, 1.0) + (BOOST - THRUST) * max(0.0, self.spool - 1.0) / 0.6)
        else:
            a = fwd * (self.spool * REVERSE)
        a += right * (thr.x * STRAFE) + upv * (thr.z * LIFT)
        pos = s.getPos(g.render)
        air = 0.0
        if p:
            rel = pos - p.center; dist = rel.length(); up = rel / dist
            a -= up * 9.0 * min(1.0, (p.R * 1.2 / dist) ** 2)          # gravity
            air = max(0.0, min(1.0, (p.atmo_top - dist) / max(1.0, p.atmo_top - p.R)))
        v = v + a * h
        # flight assist: cancel the drift that is not along the nose (only on axes you are not pushing)
        if self.assist:
            vf, vr, vu = v.dot(fwd), v.dot(right), v.dot(upv)
            if thr.x == 0:
                vr *= math.exp(-ASSIST_SIDE * h)
            if thr.z == 0:
                vu *= math.exp(-ASSIST_SIDE * h * (0.5 if p else 1.0))
            if thr.y == 0 and self.cruise == 0 and air > 0:
                vf *= math.exp(-0.25 * air * h)      # in the air the ship settles; in space it glides on
            v = fwd * vf + right * vr + upv * vu
        if brake:
            v *= math.exp(-BRAKE * h)
        if air > 0:
            v *= math.exp(-AIR_DRAG * air * h)
        # the edge of the solar system: past EDGE_SOFT the ship is slowed, pulled and turned gently back toward the Sun
        r = pos.length()
        if r > EDGE_SOFT:
            n = pos / r
            k = min(1.6, (r - EDGE_SOFT) / (EDGE_HARD - EDGE_SOFT))
            vo = v.dot(n)
            if vo > 0:
                v -= n * vo * (1.0 - math.exp(-2.5 * k * h))
            v -= n * (22.0 * k) * h
            if fwd.dot(n) > -0.3:
                turn_toward(g, s, -n, 0.7 * k * h)
        # a soft top speed: drag that only grows past the limit
        vmax = VMAX_BOOST if (boost or self.spool > 1.05) else VMAX
        sp = v.length()
        if sp > vmax:
            v *= math.exp(-2.5 * h * (sp - vmax) / vmax)
        pos = pos + v * h
        if pos.length() > EDGE_HARD + 40:     # never past the field, whatever the speed
            pos = pos / pos.length() * (EDGE_HARD + 40)
        landed = False
        self.warn = ''
        if p:
            rel = pos - p.center; dist = rel.length(); up = rel / dist
            hgt = p.terrain.height(rel)
            alt = dist - hgt - 1.95
            vn = v.dot(up)
            if alt < 30 and vn < -28:
                self.warn = 'Pull up!'
            # close to the ground and slow: level the ship so it can set down
            if alt < 14 and sp < 22:
                g._align_up(s, up, min(1.0, h * 1.5))
            if alt < 0:
                pos = p.center + up * (hgt + 1.95)
                upright = q.getUp().dot(up) > 0.5
                if sp < 14 and upright:
                    g.ship_landed = True; v = Vec3(0); landed = True; self.cruise = 0.0
                    g._align_up(s, up, 1.0)
                    g.ui.toast(f"Landed on {p.d['name']}. Press F to step outside.")
                    g._visit(p)
                    g.sfx('thunk', 0.35, 0.8)
                    self.touch_dust(pos, up, 28)
                    self.shake = max(self.shake, 0.12)
                elif vn < 0:
                    # a bounce: lose most of the push into the ground, slide a little along it, and get knocked about
                    vt = v - up * vn
                    v = vt * GROUND_FRICTION - up * vn * RESTITUTION
                    hit = min(1.0, -vn / 60.0)
                    self.shake = max(self.shake, 0.3 + hit)
                    for i in range(3):
                        self.rate[i] += random.uniform(-1, 1) * 60 * hit
                    if -vn > 6:
                        g.particles.burst(g.render, pos - up * 1.6, (1.0, 0.75, 0.4), int(20 + 40 * hit), 6 + 10 * hit, 0.7, 0.25, -6)
                        g.sfx('thunk', 0.4 + 0.4 * hit, 0.7)
        s.setPos(g.render, pos)
        g.ship_vel = v
        return landed

    # ------------------------------------------------------------ flame, exhaust, dust, engine sound
    def _effects(self, dt, e, sp, boost, pos):
        g = self.g
        fl = g.flame
        if fl is not None:
            self.set_flame(0.05 + 1.0 * min(e, 1.0) + (0.6 if boost else 0.0), dt)
        # the glow round the engine breathes with the throttle; the wing lights blink; the engine and, near the
        # ground, a landing light shine on the ship's surroundings
        eg = getattr(g, 'engine_glow', None)
        if eg is not None and not eg.isEmpty():
            k = min(1.6, e) if g.mode in ('ship', 'auto') and not g.ship_landed else 0.0
            new = getattr(g, 'ship_moves', None) is not None          # the Blender ships have a soft plume, so only a small halo
            eg.setScale(0.4 + (1.0 if new else 1.6) * k * (1.0 + 0.05 * ripple(self.t)))
            col = self._trail_col()
            eg.setColorScale(col[0], col[1], col[2], 0.30 * min(1.0, k) if new else 0.25 + 0.6 * min(1.0, k))
        lamps = []
        if g.mode in ('ship', 'auto') and fl is not None:
            ep = fl.getPos(g.render)
            if e > 0.05 and not g.ship_landed:
                c = self._trail_col()
                lamps.append((ep, [x * (0.6 + 1.2 * min(e, 1.4)) for x in c], 0.05))
            p = g.world.planet_at(pos)
            if p is not None:
                up = (pos - p.center); alt = up.length() - p.R
                if alt < 30:
                    up.normalize()
                    lamps.append((pos - up * 3.0, [1.4 * (1 - alt / 30)] * 3, 0.012))
        self.lamps = lamps
        # exhaust: glowing particles that trail from the engine, more of them the harder it pushes
        if e > 0.05 and fl is not None:
            self.exhaust_t += dt * (18 + 70 * min(e, 1.6))
            q = g.ship.getQuat(g.render)
            back = -q.getForward()
            col = self._trail_col()
            while self.exhaust_t >= 1.0:
                self.exhaust_t -= 1.0
                ep = fl.getPos(g.render) + back * random.uniform(0.6, 1.6)
                jitter = Vec3(random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1)) * 0.8
                g.particles.spark(g.render, ep, g.ship_vel * 0.85 + back * (6 + 10 * e) + jitter, col, random.uniform(0.35, 0.7),
                                  random.uniform(0.18, 0.34) * (1.3 if boost else 1.0), 0.0, 0.6, 0.4)
        # space dust: tiny specks that stay still in the world, so you can feel how fast you go
        if sp > 12 and g.mode == 'ship' and getattr(g, 'specks', None) is None:          # heavens.Air has taken this over; the simple look still needs it
            self.dust_t += dt * min(60.0, sp * 0.35)
            cam = g.camera.getPos(g.render)
            ahead = g.ship_vel / max(sp, 1e-3)
            while self.dust_t >= 1.0:
                self.dust_t -= 1.0
                d = ahead * random.uniform(20, 60) + Vec3(random.uniform(-18, 18), random.uniform(-18, 18), random.uniform(-12, 12))
                g.particles.spark(g.render, cam + d, Vec3(0), (0.8, 0.85, 1.0), 1.6, random.uniform(0.05, 0.12), 0.0, 0.0)
        # the engine hum follows the spool
        if self.engine is None:
            self.engine = g.loop_sfx('engine')
        if self.engine is not None:
            on = g.mode in ('ship', 'auto')
            vol = (0.06 + 0.22 * min(e, 1.6)) if on and not g.ship_landed else 0.0
            self.engine.setVolume(vol)
            self.engine.setPlayRate(0.75 + 0.45 * min(e, 1.6))

    def set_flame(self, size, dt):
        """ease the engine flame to a size; it is longer than wide when it pushes, and it breathes a little"""
        fl = self.g.flame
        if fl is None:
            return
        self.flame_k = smooth(getattr(self, 'flame_k', 0.05), size, 7.0, dt)
        k = max(0.01, self.flame_k); r = ripple(self.t)
        fl.setScale(k * (1.0 - 0.03 * r), k * (1.0 + 0.09 * r) * (0.9 + 0.2 * min(1.0, k)), k * (1.0 - 0.03 * r)) if self.g.ship_moves is None else self._plume(fl, k)

    def _plume(self, fl, k):
        """the layered flame of a Blender ship: it keeps the width of the engine's mouth and grows in length"""
        from .ships import flicker
        w = min(1.0, k * 2.2); fl.setScale(w * (0.92 + 0.10 * k), max(0.01, k * (0.55 + 0.45 * min(1.5, k))), w * (0.92 + 0.10 * k)); mv = self.g.ship_moves; flicker(fl, self.t, mv.turn, mv.climb)

    def legs_down(self, pos):
        """are the legs wanted? On the ground, close above it, and on the last part of a landing"""
        g = self.g
        if g.ship_landed or g.mode not in ('ship', 'auto'):
            return True
        if g.auto is not None and g.auto['phase'] == 'land':
            return True
        p = g.world.planet_at(pos)
        if p is None:
            return False
        rel = pos - p.center; return rel.length() - p.terrain.height(rel) - 1.95 < 9.0

    def pose(self, dt):
        """small movements of the hull on top of the real flight: it leans into turns, lifts its nose when it speeds up,
        floats a little when it is slow, and sits down on its legs when it lands. Looks only: the ship itself does not move."""
        g = self.g; m = g.ship_model
        self.t += dt
        for i, n in enumerate(getattr(g, 'nav_lights', [])):       # the wing lights swell and fade slowly, never a blink
            if not n.isEmpty():
                n.setAlphaScale(0.55 + 0.4 * math.sin(self.t * 1.9 + i * 2.1))
        if m is None or dt <= 0:
            return
        down = g.ship_landed or g.mode not in ('ship', 'auto')
        if down and not self.was_down:
            self.sink_v = -1.5
        self.was_down = down
        for _ in range(4):                                         # a damped spring in small steps
            h = dt / 4
            self.sink_v += (-150.0 * self.sink - 15.0 * self.sink_v) * h; self.sink += self.sink_v * h
        pos = g.ship.getPos(g.render); q = g.ship.getQuat(g.render); f = q.getForward()
        turn = push = 0.0; sp = 0.0
        if self.pose_f is not None:
            v = (pos - self.pose_v[0]) / dt; sp = v.length()
            if sp < 700:                                           # (a teleport is not a speed)
                push = (v - self.pose_v[1]).dot(f) / dt if self.pose_v[1] is not None else 0.0
                turn = math.degrees(math.asin(max(-1.0, min(1.0, self.pose_f.cross(f).dot(q.getUp()))))) / dt
            else:
                v = None; sp = 0.0
        else:
            v = None
        self.pose_v = (Point3(pos), v); self.pose_f = Vec3(f)
        if down:
            turn = push = 0.0
        elif g.mode == 'auto':
            self.bank = smooth(self.bank, max(-24.0, min(24.0, -turn * 0.35)), 2.2, dt)
        self.lean[0] = smooth(self.lean[0], max(-5.0, min(5.0, push * 0.12)), 2.5, dt)
        self.hover = smooth(self.hover, 0.0 if down else max(0.0, 1.0 - sp / 30.0), 2.0, dt)
        if down and g.mode != 'ship':
            self.bank = smooth(self.bank, 0.0, 4.0, dt)
        wave = math.sin(self.t * 1.5)
        m.setPosHpr(0, 0, max(-0.16, min(0.1, self.sink)) + 0.10 * self.hover * wave,
                    0, self.lean[0] + 0.9 * self.hover * math.sin(self.t * 1.1 + 0.7), self.bank + 1.4 * self.hover * math.sin(self.t * 0.9))
        if g.ship_moves is not None:
            g.ship_moves.pose(dt, self.t, self.legs_down(pos), turn, self.rate[1] if g.mode == 'ship' and not down else 0.0, push, 0.0 if down else min(1.6, getattr(self, 'flame_k', 0.0)))

    def _trail_col(self):
        try:
            from .ships import TRAIL, TRAILS
            outer, inner = TRAIL.get(self.g.save.get('trail', 'classic'), TRAILS[0])[3]
            return tuple(min(1.0, (outer[i] + inner[i]) * 0.6) for i in range(3))
        except Exception:
            return (1.0, 0.7, 0.35)

    def touch_dust(self, pos, up, n):
        """a ring of dust that rolls out over the pad as the ship lifts off or sets down"""
        x = up.cross(Vec3(0, 0, 1) if abs(up.z) < 0.9 else Vec3(1, 0, 0)); x.normalize(); y = up.cross(x)
        new = getattr(self.g, 'ship_moves', None) is not None
        for i in range(n):
            a = math.tau * (i + random.random() * 0.8) / n; d = x * math.cos(a) + y * math.sin(a)
            if new:                                                                                   # real dust for the Blender ships: low, brown and slow, not sparks
                k = random.uniform(0.85, 1.1)
                self.g.particles.spark(self.g.render, pos - up * 1.55 + d * random.uniform(0.6, 2.0), d * random.uniform(3.0, 7.5) + up * random.uniform(0.2, 1.0), (0.80 * k, 0.70 * k, 0.55 * k), random.uniform(1.1, 2.0), random.uniform(0.7, 1.2), 0.0, 1.9, random.uniform(1.6, 2.6), 0.85)
                continue
            self.g.particles.spark(self.g.render, pos - up * 1.5 + d * random.uniform(0.8, 1.8), d * random.uniform(4.0, 8.0) + up * random.uniform(0.3, 1.4),
                                   (0.95, 0.88, 0.75), random.uniform(0.7, 1.3), random.uniform(0.3, 0.5), -0.6, 1.6, 0.7)

    def air_streaks(self, dt):
        """the moment of dropping into a world's air: soft streaks of its own colour slide past the hull"""
        g = self.g
        if g.mode not in ('ship', 'auto') or g.ship_landed or dt <= 0:
            return
        pos = g.ship.getPos(g.render); last = getattr(self, 'streak_pos', None); self.streak_pos = Point3(pos)
        p = g.world.planet_at(pos)
        if p is None or last is None:
            return
        v = (pos - last) / dt; sp = v.length()
        x = ((pos - p.center).length() - p.R) / (p.atmo_top - p.R)
        k = max(0.0, 1.0 - abs(x - 0.85) / 0.4) * max(0.0, min(1.0, (sp - 14.0) / 30.0))       # strongest just under the top of the air
        if k <= 0.0 or sp > 600:
            return
        self.streak_t = getattr(self, 'streak_t', 0.0) + dt * 60.0 * k
        r, gr, b = hexc(p.d['atmo']); f = v / sp
        while self.streak_t >= 1.0:
            self.streak_t -= 1.0
            j = Vec3(random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1)); j -= f * j.dot(f); j.normalize()
            g.particles.spark(g.render, pos + j * random.uniform(2.2, 3.4) + f * random.uniform(1.0, 4.0), v * 0.55 + j * 2.0, (r, gr * 0.95, b * 0.9),
                              random.uniform(0.3, 0.6), random.uniform(0.14, 0.3), 0.0, 0.3, 0.5)

    def idle(self, dt):
        """called every frame by the game when the ship is not being flown by hand"""
        g = self.g
        self.pose(dt)
        self.air_streaks(dt)
        if g.mode not in ('ship', 'auto'):
            self.set_fov(78.0, dt)
            self.last_pos = None
            self.lamps = []
        if self.engine is not None and g.mode != 'ship':
            self.engine.setVolume(0.16 if g.mode == 'auto' else 0.0)
            self.engine.setPlayRate(1.05)

    # ------------------------------------------------------------ chase camera
    def camera(self, dt):
        """a spring that follows the ship with a little natural lag, looks a bit ahead, widens the view with speed"""
        g = self.g
        s = g.ship
        q = s.getQuat(g.render)
        sp = g.ship_vel.length() if g.mode == 'ship' else 0.0
        sp_pos = s.getPos(g.render)
        if g.mode == 'auto' and self.last_pos is not None and dt > 0:
            sp = (sp_pos - self.last_pos).length() / dt
        self.last_pos = Point3(sp_pos)
        if g.camera.getParent() != g.render:
            g.camera.wrtReparentTo(g.render)
            self.cam_vel = Vec3(0); self.cam_up = None; self.cam_off = None
        back = 15.0 + min(sp, 340.0) * 0.012
        want_off = q.xform(Vec3(0, -back, 4.6 + min(sp, 340) * 0.004))
        if self.cam_off is None:
            self.cam_off = g.camera.getPos(g.render) - sp_pos
        # the camera rides with the ship; only its place around the ship eases along (a critically damped spring),
        # so turns get a little natural lag but speed never leaves the camera behind
        w = 6.0
        x = self.cam_off - want_off
        temp = (self.cam_vel + x * w) * dt
        self.cam_vel = (self.cam_vel - temp * w) * math.exp(-w * dt)
        self.cam_off = want_off + (x + temp) * math.exp(-w * dt)
        cp = sp_pos + self.cam_off
        if self.shake > 0:
            self.shake = max(0.0, self.shake - dt * 1.8)
            a = self.shake * 0.5
            cp += Vec3(random.uniform(-a, a), random.uniform(-a, a), random.uniform(-a, a))
        g.camera.setPos(g.render, cp)
        upv = q.getUp()
        if self.cam_up is None:
            self.cam_up = Vec3(upv)
        k = 1.0 - math.exp(-5.0 * dt)
        self.cam_up = self.cam_up * (1 - k) + upv * k
        self.cam_up.normalize()
        look = sp_pos + q.xform(Vec3(0, 8, 1.5))
        if sp > 1:
            look += g.ship_vel * 0.06
        g.camera.lookAt(look, self.cam_up)
        self.set_fov(78.0 + min(14.0, sp * 0.045), dt)

    def set_fov(self, target, dt):
        g = self.g
        f = smooth(self.fov, target, 3.0, dt)
        if abs(f - self.fov) > 0.01:
            self.fov = f
            g.camLens.setFov(f)
            if getattr(g, 'post', None):
                g.post.sync_lens()
