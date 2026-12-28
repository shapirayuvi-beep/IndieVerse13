"""Finding your way between planets.

* A marker sits on the planet you are pointing at, with its name and distance. R locks it as your target.
* While a target is locked, a golden arrow at the edge of the screen points to it whenever it is off screen.
* J flies you there on autopilot (with the landing at the end); any flight key, or J again, takes back control.
* Close to the target planet the ship eases off its speed, so it is easy to drop into the air and land.
* The solar system has an edge: a faint energy field fades in as you near it, a message tells you where you are,
  and the ship is gently slowed and turned back toward the Sun (the physics lives in flight.py)."""
import math
from direct.gui.DirectGui import DirectFrame, OnscreenText, OnscreenImage
from panda3d.core import Vec3, Point3, Point2, TextNode, TransparencyAttrib, LineSegs, NodePath, ColorBlendAttrib
from .ui import GOLD, CHALK
from . import look

EDGE_SOFT, EDGE_HARD = 700.0, 830.0     # metres from the Sun


def edge_shell(radius):
    """a sphere of faint latitude and longitude lines: the boundary field"""
    ls = LineSegs('edge'); ls.setThickness(2.0)
    ls.setColor(0.45, 0.85, 1.0, 1.0)
    n = 64
    for k in range(1, 12):
        el = -math.pi / 2 + k * math.pi / 12
        for i in range(n + 1):
            a = i / n * math.tau
            p = (math.cos(el) * math.cos(a) * radius, math.cos(el) * math.sin(a) * radius, math.sin(el) * radius)
            ls.moveTo(*p) if i == 0 else ls.drawTo(*p)
    for j in range(24):
        a = j / 24 * math.tau
        for i in range(n + 1):
            el = -math.pi / 2 + i / n * math.pi
            p = (math.cos(el) * math.cos(a) * radius, math.cos(el) * math.sin(a) * radius, math.sin(el) * radius)
            ls.moveTo(*p) if i == 0 else ls.drawTo(*p)
    np_ = NodePath(ls.create())
    np_.setShaderOff(20); np_.setLightOff(1); np_.setFogOff(1)
    np_.setTransparency(TransparencyAttrib.M_alpha)
    np_.setAttrib(ColorBlendAttrib.make(ColorBlendAttrib.M_add, ColorBlendAttrib.O_incoming_alpha, ColorBlendAttrib.O_one))
    np_.setDepthWrite(False); np_.setBin('fixed', 10)
    np_.hide(look.SHADOW_MASK)
    return np_


class Nav:
    def __init__(self, g):
        self.g = g
        self.target = None
        a2d = g.aspect2d
        self.mark = DirectFrame(parent=a2d, frameColor=(0, 0, 0, 0), frameSize=(0, 0.01, 0, 0.01))
        self.brackets = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                h = DirectFrame(parent=self.mark, frameColor=(1, 1, 1, 0.9), frameSize=(0, 0.05 * -sx, -0.003, 0.003))
                v = DirectFrame(parent=self.mark, frameColor=(1, 1, 1, 0.9), frameSize=(-0.003, 0.003, 0, 0.05 * -sy))
                self.brackets.append((h, v, sx, sy))
        self.mark_name = OnscreenText('', parent=self.mark, pos=(0, 0), scale=0.036, fg=CHALK, font=g.font, shadow=(0, 0, 0, 0.8), mayChange=True)
        self.mark_sub = OnscreenText('', parent=self.mark, pos=(0, 0), scale=0.03, fg=GOLD, font=g.font_r, shadow=(0, 0, 0, 0.8), mayChange=True)
        self.mark.hide()
        self.arrow = OnscreenText('>', parent=a2d, pos=(0, 0), scale=0.09, fg=GOLD, font=g.font, shadow=(0, 0, 0, 0.8), mayChange=True)
        self.arrow_lbl = OnscreenText('', parent=a2d, pos=(0, 0), scale=0.03, fg=GOLD, font=g.font, shadow=(0, 0, 0, 0.8), mayChange=True)
        self.arrow.hide(); self.arrow_lbl.hide()
        self.edge_msg = OnscreenText('', parent=g.a2dTopCenter, pos=(0, -0.4), scale=0.045, fg=(0.6, 0.9, 1.0, 1), font=g.font,
                                     shadow=(0, 0, 0, 0.8), mayChange=True)
        self.shell = edge_shell(EDGE_HARD)
        self.shell.reparentTo(g.render)
        self.shell.setColorScale(1, 1, 1, 0); self.shell.hide()
        self.assist_said = None

    # ------------------------------------------------------------ keys
    def lock(self):
        g = self.g
        if g.mode not in ('ship', 'auto', 'foot'):
            return
        aimed = self._aimed()
        here = g.world.planet_at(g.ship.getPos(g.render))
        if aimed is None:    # nothing in front: cycle through the planets, nearest first
            pos = g.ship.getPos(g.render)
            order = sorted([p for p in g.world.planets if p is not here], key=lambda p: (p.center - pos).length())
            if not order:
                return
            if self.target in order:
                aimed = order[(order.index(self.target) + 1) % len(order)]
            else:
                aimed = order[0]
        self.target = aimed
        g.ui.toast(f"Target: {aimed.d['name']} ({aimed.d['title']}). Follow the gold arrow, or press J for autopilot.", 3.5)
        g.sfx('pickup', 0.35)

    def jump(self):
        """J: autopilot to the target (or cancel the autopilot)"""
        g = self.g
        if g.ui.open:
            return
        if g.mode == 'auto':
            self.cancel_autopilot(); return
        if self.target is None:
            aimed = self._aimed()
            if aimed is None:
                g.ui.toast('Pick a target first: point at a planet and press R (or click one on the B map).', 3.5); return
            self.target = aimed
        if g.mode in ('ship', 'foot'):
            g.travel(self.target.id)

    def cancel_autopilot(self):
        g = self.g
        if g.mode != 'auto' or g.auto is None:
            return
        A = g.auto
        q = g.ship.getQuat(g.render)
        speed = {'cruise': 60.0, 'descend': 25.0}.get(A['phase'], 8.0)
        g.ship_vel = q.getForward() * speed
        g.auto = None; g.mode = 'ship'; g.ship_landed = False
        g.flight.spool = 0.3
        g.ui.toast('Autopilot off. You have the controls. J to hand them back.', 2.6)

    # ------------------------------------------------------------ helpers
    def _aimed(self, cone=10.0):
        g = self.g
        cam = g.camera.getPos(g.render)
        fwd = g.camera.getQuat(g.render).getForward()
        here = g.world.planet_at(g.ship.getPos(g.render)) if g.mode in ('ship', 'auto') else g.world.planet_at(g.body.getPos(g.render))
        best = None
        for p in g.world.planets:
            if p is here:
                continue
            v = p.center - cam; d = v.length()
            if d < 1:
                continue
            ang = math.degrees(math.acos(max(-1.0, min(1.0, v.dot(fwd) / d))))
            lim = cone + math.degrees(math.atan2(p.R, d))
            if ang < lim and (best is None or ang < best[0]):
                best = (ang, p)
        return best[1] if best else None

    def _project(self, pt):
        """world point -> (x, z) in aspect2d, and whether it is in front of the camera"""
        g = self.g
        pc = g.camera.getRelativePoint(g.render, pt)
        p2 = Point2()
        front = pc.y > 0
        if front and g.camLens.project(pc, p2):
            return p2.x * g.getAspectRatio(), p2.y, True
        # behind or off the film: a direction for the edge arrow
        x, z = pc.x, pc.z
        if not front:
            x, z = -x if abs(x) > 1e-3 else 0.001, -z
        return x, z, False

    # ------------------------------------------------------------ per frame
    def update(self, dt):
        g = self.g
        flying = g.mode in ('ship', 'auto') and not g.ui.open
        on_foot = g.mode == 'foot' and not g.ui.open
        self.mark.hide(); self.arrow.hide(); self.arrow_lbl.hide()
        # the edge of the solar system
        if g.mode in ('ship', 'auto'):
            r = g.ship.getPos(g.render).length()
            k = max(0.0, min(1.0, (r - (EDGE_SOFT - 80)) / (EDGE_HARD - EDGE_SOFT + 80)))
            if k > 0:
                self.shell.show(); self.shell.setColorScale(1, 1, 1, 0.05 + 0.5 * k)
            else:
                self.shell.hide()
            if r > EDGE_SOFT and not g.save.d.get('edge_seen'):
                g.save.d['edge_seen'] = True; g.save.write()
            self.edge_msg.setText('Edge of the solar system: turning you back toward the Sun' if r > EDGE_SOFT else
                                  ('You are near the edge of the solar system' if r > EDGE_SOFT - 60 else ''))
        else:
            self.shell.hide(); self.edge_msg.setText('')
        if not (flying or on_foot):
            return
        here = g.world.planet_at(g.ship.getPos(g.render) if flying else g.body.getPos(g.render))
        if self.target is not None and here is self.target and (g.ship_landed or on_foot):
            self.target = None       # arrived
        show = self.target if self.target is not None else (self._aimed() if flying else None)
        if show is None or show is here:
            return
        locked = show is self.target
        cam = g.camera.getPos(g.render)
        dist = max(0.0, (show.center - cam).length() - show.R)
        x, z, on = self._project(show.center)
        ar = g.getAspectRatio()
        if on and abs(x) < ar - 0.05 and abs(z) < 0.95:
            # brackets that hug the planet's disc
            d = (show.center - cam).length()
            ang = math.atan2(show.R * 1.15, d)
            size = max(0.06, min(0.6, math.tan(ang) / math.tan(math.radians(g.camLens.getFov()[1] / 2))))
            self.mark.setPos(x, 0, z); self.mark.show()
            col = (1.0, 0.82, 0.4, 1) if locked else (1, 1, 1, 0.75)
            for h, v, sx, sy in self.brackets:
                h.setPos(sx * size, 0, sy * size); v.setPos(sx * size, 0, sy * size)
                h['frameColor'] = col; v['frameColor'] = col
            self.mark_name.setPos(0, size + 0.05)
            self.mark_name.setText(show.d['name'] + ('  (target)' if locked else ''))
            self.mark_sub.setPos(0, -size - 0.06)
            hint = 'J autopilot' if locked else 'R lock target'
            self.mark_sub.setText(f"{show.d['title']}  ·  {dist:,.0f} m  ·  {hint}" if flying else f"{show.d['title']}  ·  {dist:,.0f} m")
        elif locked:
            # off screen: an arrow on the edge of the screen points the way
            a = math.atan2(z, x)
            ex, ez = math.cos(a), math.sin(a)
            sc = min((ar - 0.12) / max(abs(ex), 1e-4), 0.82 / max(abs(ez), 1e-4))
            px, pz = ex * sc, ez * sc
            self.arrow.setPos(px, pz - 0.03); self.arrow.setR(-math.degrees(a)); self.arrow.show()
            self.arrow_lbl.setPos(px - ex * 0.12, pz - ez * 0.1 - 0.01)
            self.arrow_lbl.setText(f"{show.d['name']}  {dist:,.0f} m"); self.arrow_lbl.show()
        # approach assist: near the target planet, ease the speed down so dropping in and landing is easy
        if flying and g.mode == 'ship' and locked and g.flight.assist:
            dd = (g.ship.getPos(g.render) - show.center).length()
            sp = g.ship_vel.length()
            if dd < show.atmo_top * 2.2 and sp > 40 and not g.keys.get('shift'):
                g.ship_vel *= math.exp(-0.9 * dt)
                if self.assist_said is not show:
                    self.assist_said = show
                    g.ui.toast(f"Approach assist: slowing down for {show.d['name']}. Come down gently to land, or press J.", 3.5)

    def hide_all(self):
        self.mark.hide(); self.arrow.hide(); self.arrow_lbl.hide(); self.edge_msg.setText('')
