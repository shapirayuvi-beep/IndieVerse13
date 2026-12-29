"""The game: walking on little planets, flying the ship, and the store woven into the world."""
import gc
import json, math, os, random, sys, time, webbrowser
from pathlib import Path

import numpy as np
from direct.showbase.ShowBase import ShowBase
from direct.interval.IntervalGlobal import LerpPosHprInterval, LerpHprInterval, Sequence, Func, Wait, LerpColorScaleInterval
from panda3d.core import (Vec3, Point3, Quat, SamplerState, AmbientLight, Fog, WindowProperties, CardMaker, LColor, NodePath, Filename,
                          TransparencyAttrib, TextNode, KeyboardButton, ClockObject)
from direct.gui.DirectGui import OnscreenText, DirectFrame, DGG

from . import assets3d, geo, heavens, melt, models, look, stages, space
from . import ui as ui_mod
from .stages import GENRE_COL
from .home import Home, HOME_POS, SPAWN as HOME_SPAWN
from .halls import Hall, HALL_POS, SPAWN as HALL_SPAWN
from .post import LOOKS
from .world import World, SUN_POS, glow_texture
from .ui import UI
from .flight import ripple
from . import bigscreens, devgames
from .data import HALLS, CITY_NAMES, GAME, GAMES, GENRES, SHOP_STALLS, SHOP_ITEMS, TIERS, DEV_TOOLS, PLANETS, PLANET, c as hexc

ROOT = Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent
SAVE = Path.home() / '.cozyrings' / 'save.json'   # the folder keeps its first name on purpose, so saved progress carries over
HIDDEN_GEMS = ['shardball', 'rookruin', 'lantern', 'marrow', 'saltwind', 'paperskies', 'mossymail', 'ring9', 'foldlight', 'mirrorlane', 'pipmoon', 'rabbit']
QUESTS = [('swipe5', 'Swipe 5 games in Game Match', 50, 5), ('visit4', 'Visit 4 planets', 40, 4),
          ('firstgame', 'Add your first game to the library', 100, 1), ('firstitem', 'Buy an item in the Points Shop', 60, 1)]
EYE = 1.7


def smooth(a, b, t):
    t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)


class Save:
    def __init__(self):
        self.d = dict(points=2340, owned=[], wish=[], items=[], taste={}, swipes=0, seen=[], passed=[], visited=['hearth'], claimed=[], last_liked=None, music_on=True, music_vol=0.7, music_track=0, space_track=0, visited_halls=[],
                      ship='acorn', paint='factory', trail='classic', mood='warm')
        try:
            self.d.update(json.loads(SAVE.read_text()))
        except Exception:
            pass

    def write(self):
        try:
            SAVE.parent.mkdir(parents=True, exist_ok=True); SAVE.write_text(json.dumps(self.d))
        except Exception:
            pass

    def __getitem__(self, k):
        return self.d[k]

    def get(self, k, default=None):
        return self.d.get(k, default)

    def __setitem__(self, k, v):
        self.d[k] = v


class Game(ShowBase):
    def __init__(self, autotest=False):
        ShowBase.__init__(self)
        assets3d.warm_up()
        if not (autotest or os.environ.get('COZY_SKIP_TITLE')):
            from . import starkeeper
            starkeeper.read_ahead()
        sys.setswitchinterval(0.001)          # the threads that unpack files let the picture go first
        self.autotest = autotest
        self.disableMouse()
        self.setBackgroundColor(0, 0, 0, 1)
        self.camLens.setNearFar(0.3, 14000); self.camLens.setFov(78)
        bold = Filename.fromOsSpecific(str(ROOT / 'assets' / 'fonts' / 'Comfortaa-Bold.ttf'))
        self.font = self.loader.loadFont(bold.getFullpath()); self.font.setPixelsPerUnit(90)
        self.font_r = self.loader.loadFont(Filename.fromOsSpecific(str(ROOT / 'assets' / 'fonts' / 'Comfortaa-Regular.ttf')).getFullpath()); self.font_r.setPixelsPerUnit(90)
        for fnt in (self.font, self.font_r):        # mipmaps: small words stay smooth instead of breaking into dots
            fnt.setMinfilter(SamplerState.FT_linear_mipmap_linear); fnt.setTextureMargin(8); fnt.setPageSize(512, 512)
        gsg = self.win.getGsg()
        self.simple = bool(os.environ.get('COZY_SIMPLE')) or not gsg.getSupportsGlsl() or (gsg.getDriverShaderVersionMajor(), gsg.getDriverShaderVersionMinor()) < (1, 50)
        if self.simple:
            print('Graphics card without GLSL 1.50: using the simple look')
        loading = OnscreenText('Drawing the galaxy...', pos=(0, 0), scale=0.07, fg=(0.97, 0.94, 0.88, 1), font=self.font, mayChange=True)
        for _ in range(2):
            self.graphicsEngine.renderFrame()

        def progress(i, n, name):
            loading.setText(f'Drawing the galaxy...  {name}  ({i + 1}/{n})')
            self.graphicsEngine.renderFrame()
        self.render.setShaderAuto()
        self.amb = self.render.attachNewNode(AmbientLight('amb')); self.render.setLight(self.amb)
        self.amb.node().setColor(LColor(0.16, 0.17, 0.28, 1))
        self.fog = Fog('fog'); self.fog.setExpDensity(0.0)
        self.save = Save()
        self.shadows = look.install(self) if not self.simple else None
        self.world = World(self, self.font, bold, progress)
        loading.destroy()
        self.render.setLight(self.world.sun_light)
        self.ui = UI(self, self.font, self.font_r)
        self.minimap = None
        self._bloom()
        if self.post:
            self.ui.vig.hide()

        # player body (yaw + up), camera is the head (pitch)
        self.body = self.render.attachNewNode('body')
        self.head = self.body.attachNewNode('head')
        self.vel = Vec3(0)
        self.pitch = 0.0
        self.jet = 2.5
        # ship
        self.ship = self.render.attachNewNode('ship')
        self._aim_np = self.render.attachNewNode('ship-aim')
        self.ship_model = None; self.flame = None; self.ship_moves = None
        self.apply_ship()
        self.ship_vel = Vec3(0); self.ship_landed = True
        from .flight import Flight
        self.flight = Flight(self)
        self.mode = 'foot'
        self.auto = None
        self._air_armed = set()   # planets whose air lands the ship by itself the next time it flies in
        self.match = None
        self.stage = None
        self.stages = {}
        self.home = None
        self.halls = {}
        self.inside = None
        self.comet = None
        self.keys = {}
        self._spawn()
        self._input()
        from .chat import Chat
        self.chat = Chat(self)
        from .minimap import MiniMap
        self.minimap = MiniMap(self)
        from .nav import Nav
        self.nav = Nav(self)
        self.intro = None
        self.taskMgr.doMethodLater(1.5, lambda t: assets3d.warm_up(indoors=True), 'indoor-models')
        if assets3d.on() and not self.simple and not os.environ.get('COZY_NOMELT'):
            self.far_worlds = melt.FarWorlds(self, self.world.by_id.values())
        if not self.simple:
            look.mark_unlit(self.render)
        self.particles = look.Particles(self, glow_texture(64, (1, 1, 1)))
        from .audio import Audio
        self.audio = Audio(self)
        from .discover import Starlights
        self.starlights = Starlights(self)
        self.taskMgr.doMethodLater(3.0, self._journal_tick, 'journal-tick')
        self.accept('l', self.open_journal)
        self.taskMgr.add(self._update, 'update'); bigscreens.start(self)
        self.songs = {}; self.music_zone = None
        self.taskMgr.doMethodLater(0.5, self._music_watch, 'music-watch')
        self.accept('panel-closed', self._panel_closed)
        self._refresh_hud()
        from . import menus
        menus.apply_all(self)
        self.accept('f11', lambda: menus.apply_fullscreen(self, not menus.setting(self, 'fullscreen')) or self.save.write())
        self._fps_watch = dict(t=0.0, n=0, warm=0.0, done=bool(autotest))
        gc.collect(); gc.freeze()        # the galaxy stays for the whole game, so later clean-ups need not look at it
        self._title()
        if autotest:
            from .autotest import run
            run(self)

    # ---------------- title screen ----------------
    def _title(self, force=False):
        if (self.autotest or os.environ.get('COZY_SKIP_TITLE')) and not force:
            self.ui.toast('Welcome to IndieVerse. Press B for the galaxy map, H for help.', 5)
            return
        from .starkeeper import open_title
        self.mode = 'title'; self.title_t = 0.0
        self.camera.wrtReparentTo(self.render)
        self.title = open_title(self)
        self.ui.hud_visible(False)
        self.minimap_visible(False)
        self._set_mouse(False)

    def minimap_visible(self, on):
        mm = getattr(self, 'minimap', None)
        for attr in ('root', 'frame', 'node'):
            n = getattr(mm, attr, None) if mm is not None else None
            if n is not None and hasattr(n, 'show'):
                n.show() if on else n.hide()
                return

    def _begin(self, then=None):
        if self.mode != 'title':
            return
        self.ui.close()
        self.title.destroy(); self.title = None
        self.accept('space', self._on_space)
        self.accept('enter', self._use_key); self.accept('mouse1', self._on_click); self.accept('mouse1-up', self._off_click)
        self.camera.reparentTo(self.head); self.camera.setPosHpr(0, 0, 0, 0, 0, 0)
        self.mode = 'foot'; self.ui.hud_visible(True); self._set_mouse(True)
        self.minimap_visible(True)
        self.ui.toast('Welcome home. Press B for the galaxy map, H for help.', 5)
        if then == 'map':
            self._on_b()
        else:
            self._maybe_intro(self.world.by_id['hearth'], 1.5)

    def _title_cam(self, dt):
        """a slow film-like flight: around Hearth, rising and dipping, with the sun and other worlds drifting by"""
        self.title_t += dt * 0.035
        if getattr(self, 'title', None) is not None:
            self.title.update(dt)
        h = self.world.by_id['hearth']
        a = self.title_t + 2.2
        up = Vec3(*h.pad_dir)
        side = up.cross(Vec3(0, 0, 1)); side.normalize(); fwd = side.cross(up)
        rise = 1.75 + 0.35 * math.sin(self.title_t * 1.7)
        pos = h.center + up * (h.R * rise) + (side * math.cos(a) + fwd * math.sin(a)) * h.R * 1.9
        tgt = h.center + up * h.R * 0.55 + (side * math.cos(a + 1.2) + fwd * math.sin(a + 1.2)) * h.R * 0.35
        self.camera.setPos(pos); self.camera.lookAt(tgt, up)

    # ---------------- setup ----------------
    def _bloom(self):
        self.filters = None; self.post = None
        if self.simple:
            return
        if not os.environ.get('COZY_OLDLOOK'):
            try:
                from .post import Post
                self.post = Post(self)
                self.accept('window-event', self._win_event)
                self.accept('f9', self.toggle_fancy)
                if not self.save.d.get('fancy', True):
                    self.post.set_enabled(False)
                return
            except Exception as e:  # the finishing pass is optional
                print('finishing pass off:', e)
                self.post = None
        try:
            from direct.filter.CommonFilters import CommonFilters
            self.filters = CommonFilters(self.win, self.cam)
            ok = self.filters.setBloom(blend=(0.3, 0.4, 0.3, 0.0), mintrigger=0.72, maxtrigger=1.0, desat=0.3, intensity=0.75, size='medium')
            if ok is False:
                self.filters = None
        except Exception as e:  # bloom is optional
            print('bloom off:', e)

    def _win_event(self, win):
        self.windowEvent(win)
        if self.post:
            self.post.sync_lens()

    def toggle_fancy(self):
        if not getattr(self, 'post', None):
            self.ui.toast('This computer uses the simple look.', 2.5); return
        from . import menus
        cur = menus.setting(self, 'quality')
        if cur != 'low':
            self.save.d['quality_before'] = cur
            menus.apply_quality(self, 'low')
            self.ui.toast('Graphics: Low, faster on slower computers. F9 switches back, Esc > Settings has more.', 3.5)
        else:
            menus.apply_quality(self, self.save.get('quality_before') or 'high', say=True)
        self.save.write()

    def set_look(self, name):
        if getattr(self, 'post', None):
            self.post.set_look(name)

    def _city_shadows(self, hp):
        """sun shadows in the sunny cities; off in halls and in the night towns"""
        if not self.shadows:
            return
        c = getattr(hp, 'city', None)
        on = c is not None and hp.in_city() and c.theme.get('sun', 0) > 0.5       # faint moonlight casts none
        self.shadows.set_active(on); on = self.shadows.on      # Low has no shadows: reading the empty map there made the whole street dark
        look.live(hp.root, 'shadowOn', 1.0 if (on and self.shadows.ok) else 0.0)
        if on:
            self.shadows.follow(self.body.getPos(self.render), Vec3(*c.theme['sun_dir']))

    def set_sky_color(self, r, g, b, a=1.0):
        """the colour behind everything: the window's, and the filter's scene buffer"""
        self.setBackgroundColor(r, g, b, a)
        if getattr(self, 'post', None):
            self.post.set_clear(LColor(r, g, b, a))
        elif getattr(self, 'filters', None) is not None:
            for buf in getattr(self.filters.manager, 'buffers', []):
                buf.setClearColor(LColor(r, g, b, a))

    def _spawn(self):
        home = self.world.by_id['hearth']
        self.planet = home
        up = Vec3(*home.pad_dir)
        self.ship.setPos(home.pad_point + up * 1.95)
        self._orient(self.ship, up, home.center + geo.to_vec3(self.world._frame_at(home, 0.2, 0.6) * home.R))
        d = self.world._frame_at(home, 0.27 * (30 / home.R) ** 0.5 * 1.25, 0.6 + math.pi * 1.25)
        pos = home.surface(d) + geo.to_vec3(d) * EYE
        self.body.setPos(pos)
        self._orient(self.body, geo.to_vec3(d), home.pad_point)
        self.camera.reparentTo(self.head); self.camera.setPos(0, 0, 0); self.camera.setHpr(0, 0, 0)

    def _orient(self, np_, up, look_at):
        np_.lookAt(look_at, up)
        # lookAt tilts the node to face the target; level it so its up matches the surface up
        q = np_.getQuat(self.render)
        self._align_up(np_, up, 1.0)

    def _ease_quat(self, np_, q1, k):
        """turn a node part of the way (k, 0 to 1) to an orientation"""
        q0 = np_.getQuat(self.render)
        if q0.dot(q1) < 0:
            q1 = -q1
        q = q0 * (1 - k) + q1 * k; q.normalize(); np_.setQuat(self.render, q)

    # ---------------- the camera moves between your eyes and the ship instead of cutting ----------------
    GLIDE = 0.75

    def _glide_from_here(self, secs=None):
        """remember where the camera is now; for a moment the view eases from here to its new place"""
        self._glide = [0.0, secs or self.GLIDE, self.camera.getPos(self.render), self.camera.getQuat(self.render)]

    def _glide_step(self, dt):
        G = getattr(self, '_glide', None)
        if G is None:
            return
        G[0] += dt
        if G[0] >= G[1] or self.mode not in ('foot', 'ship', 'auto'):
            self._glide = None
            if self.mode == 'foot':
                self.camera.setPosHpr(0, 0, 0, 0, 0, 0)
            return
        x = G[0] / G[1]; e = x * x * x * (x * (x * 6 - 15) + 10)
        if self.mode == 'foot':
            pos, q1 = self.head.getPos(self.render), self.head.getQuat(self.render)
        else:
            pos, q1 = self.camera.getPos(self.render), self.camera.getQuat(self.render)
        q0 = G[3] if G[3].dot(q1) >= 0 else -G[3]
        q = q0 * (1 - e) + q1 * e; q.normalize()
        self.camera.setPos(self.render, G[2] * (1 - e) + pos * e); self.camera.setQuat(self.render, q)

    def _align_up(self, np_, up, k):
        cur = np_.getQuat(self.render).getUp()
        up = Vec3(up); up.normalize()
        axis = cur.cross(up)
        s = axis.length()
        if s < 1e-6:
            return
        ang = math.atan2(s, cur.dot(up)) * k
        axis /= s
        q = Quat(); q.setFromAxisAngleRad(ang, axis)
        np_.setQuat(self.render, np_.getQuat(self.render) * q)

    def _input(self):
        for k in ('w', 'a', 's', 'd', 'space', 'shift', 'control', 'q', 'e', 'c', 'x', 'arrow_left', 'arrow_right', 'arrow_up', 'arrow_down', 'mouse3'):
            self.accept(k, self.keys.__setitem__, [k, True]); self.accept(k + '-up', self.keys.__setitem__, [k, False])
        self.accept('e', self._on_e); self.accept('f', self._on_f)
        self.accept('t', self._on_t)
        self.accept('v', lambda: self.flight.toggle_assist() if self.mode == 'ship' and not self.ui.open else None)
        self.accept('r', self._on_r)
        self.accept('j', lambda: self.nav.jump() if self.mode in ('ship', 'auto', 'foot') else None)
        self.accept('wheel_up', lambda: self.flight.wheel(1) if self.mode == 'ship' and not self.ui.open else None)
        self.accept('wheel_down', lambda: self.flight.wheel(-1) if self.mode == 'ship' and not self.ui.open else None)
        self.accept('escape', self._on_escape); self.accept('tab', self.open_map); self.accept('m', self._on_m); self.accept('n', self._music_key, ['next']); self.accept('=', self._music_key, ['up']); self.accept('+', self._music_key, ['up']); self.accept('-', self._music_key, ['down']); self.accept('h', self.open_help); self.accept('b', self._on_b); self.accept('g', self._on_g)
        self.accept('space', self._on_space)
        self.accept('arrow_left', self._side_key, [-1]); self.accept('arrow_right', self._side_key, [1])
        self.accept('a', self._side_key, [-1]); self.accept('d', self._side_key, [1])
        self.accept('enter', self._use_key); self.accept('mouse1', self._on_click); self.accept('mouse1-up', self._off_click)
        self.mouse_on = False
        self._set_mouse(True)

    def _set_mouse(self, captured):
        if self.autotest:
            self.mouse_on = False; return
        wp = WindowProperties(); wp.setCursorHidden(captured)
        wp.setMouseMode(WindowProperties.M_confined if captured else WindowProperties.M_absolute)
        self.win.requestProperties(wp)
        self.mouse_on = captured
        if captured:
            self.win.movePointer(0, self.win.getXSize() // 2, self.win.getYSize() // 2)

    def _mouse_delta(self):
        if not self.mouse_on or not self.win.getProperties().getForeground():
            return 0, 0
        md = self.win.getPointer(0)
        cx, cy = self.win.getXSize() // 2, self.win.getYSize() // 2
        dx, dy = md.getX() - cx, md.getY() - cy
        self.win.movePointer(0, cx, cy)
        k = self.save.get('mouse_sens') or 1.0
        return dx * k, dy * k * (-1 if self.save.get('invert_y') else 1)

    # ---------------- per frame ----------------
    def _update(self, task):
        dt = min(ClockObject.getGlobalClock().getDt(), 0.05)
        if self.ui.modal is not None:       # paused: the world waits
            self.audio.update(dt)
            if self.mode == 'title':
                self._title_cam(dt)
            self.ui.update()
            return task.cont
        self._watch_fps(ClockObject.getGlobalClock().getDt())
        mdx, mdy = (0, 0) if self.ui.open else self._mouse_delta()
        if self.mode == 'title':
            self._title_cam(dt)
        elif self.mode == 'intro':
            self.intro.update(dt)
        elif self.mode == 'foot' and not self.ui.open:
            self._foot(dt, mdx, mdy)
        elif self.mode == 'ship' and not self.ui.open:
            self._ship(dt, mdx, mdy)
            self._air_check()
        elif self.mode == 'auto':
            A = self.auto
            moving = any(self.keys.get(k) for k in ('w', 's', 'a', 'd', 'x', 'control'))
            if not moving:
                A['free'] = True
            elif A.get('free'):       # a flight key after the start takes the controls back
                self.nav.cancel_autopilot()
            if self.mode == 'auto':
                self._autopilot(dt)
        elif self.mode == 'stage' and not self.ui.open:
            self.stage.update(dt, mdx, mdy)
        elif self.mode == 'home' and not self.ui.open:
            self._home(dt, mdx, mdy)
        if self.mode == 'home' and self.inside:
            self.inside.update(dt)
        if self.mode in ('ship', 'auto'):
            self._chase_cam(dt)
        self.flight.idle(dt)
        self._glide_step(dt)
        if self.mode in ('ship', 'auto', 'foot'):
            self.starlights.update(dt)
        self.audio.update(dt)
        if self.mode not in ('title', 'intro'):
            self.nav.update(dt)
        else:
            self.nav.hide_all()
        self._environment(dt)
        if not self._build_ahead(dt):
            self._paint_ahead()
        self.ui.update(); self.chat.update(dt)
        if self.minimap is not None:
            self.minimap.update(dt)
        return task.cont

    def _on_b(self):
        if self.minimap is not None:
            self.minimap.toggle_big()

    def _foot(self, dt, mdx, mdy):
        pos = self.body.getPos(self.render)
        p = self.world.planet_at(pos)
        self.planet = p or self.planet
        k = self.keys.get
        if p:
            rel = pos - p.center; dist = rel.length(); up = rel / dist
            g = 15.0 * min(1.0, (p.R * 1.2 / dist) ** 2)
            self._align_up(self.body, up, min(1, dt * 8))
        else:
            up = self.body.getQuat(self.render).getUp(); g = 0; dist = 1e9
        self.body.setH(self.body, -mdx * 0.12)
        self.pitch = max(-85, min(85, self.pitch - mdy * 0.12)); self.head.setP(self.pitch)
        q = self.body.getQuat(self.render)
        fwd, right = q.getForward(), q.getRight()
        ix = (1 if k('d') else 0) - (1 if k('a') else 0)
        iy = (1 if k('w') else 0) - (1 if k('s') else 0)
        speed = 10.5 if k('shift') else 6.0
        want = (fwd * iy + right * ix)
        if want.length() > 0:
            want.normalize(); want *= speed
        vu = self.vel.dot(up); tang = self.vel - up * vu
        grounded = False
        if p:
            h = p.terrain.height(rel)
            grounded = dist <= h + EYE + 0.08
        self._grounded = grounded
        if grounded:
            tang += (want - tang) * min(1, dt * 12)
            vu = max(vu, 0.0)
            self.jet = min(2.5, self.jet + dt)
        else:
            tang += want * dt * (1.2 if p else 0.6)
            vu -= g * dt
            if k('space') and self.jet > 0:
                vu += (g + 6) * dt; self.jet -= dt
            if not p and k('control'):
                vu -= 6 * dt
        self.vel = tang + up * vu
        pos = pos + self.vel * dt
        if p:
            rel = pos - p.center
            if hasattr(p, 'solid'):                 # trunks, walls and boulders of the Blender models
                from . import hearth_art
                rel = hearth_art.push_out(p, rel); pos = p.center + rel
            dist = rel.length(); h = p.terrain.height(rel)
            if dist < h + EYE:
                pos = p.center + rel / dist * (h + EYE)
                vn = self.vel.dot(rel / dist)
                if vn < 0:
                    self.vel -= rel / dist * vn
        self.body.setPos(self.render, pos)
        # what can we use?
        self.focus = None
        prompt = ''
        cam_fwd = self.head.getQuat(self.render).getForward()
        if p:
            best = 1e9
            for it in p.interactables:
                to = it.pos - pos; dd = to.length()
                if dd < it.r + 1.5:
                    facing = cam_fwd.dot(to / max(dd, 1e-3))
                    score = dd - facing * 2
                    if facing > 0.1 and score < best:
                        best, self.focus = score, it
            if self.focus:
                prompt = f'[E]  {self.focus.prompt}'
        if (self.ship.getPos() - pos).length() < 6.5:
            prompt = (prompt + '      ' if prompt else '') + '[F]  Board your ship'
        if p and hasattr(p, 'portal_center') and (p.portal_center - pos).length() < 1.8 and time.time() > getattr(self, 'portal_cool', 0):
            self.portal_cool = time.time() + 4
            self.teleport_menu()
        self.ui.prompt.setText(prompt)
        self.ui.hints.setText('WASD walk   Shift run   Space jump / jetpack\nE use   F ship   T teleport   B map   Tab star list   H help')
        self.ui.speed.setText('')

    def _ship(self, dt, mdx, mdy):
        """flying by hand: the flight model in flight.py does the physics, this shows what is going on"""
        p, state = self.flight.update(dt, mdx, mdy)
        if p:
            self.planet = p
        F = self.flight
        if state == 'landed' and self.ship_landed:
            self.ui.speed.setText('Landed')
        else:
            sp = self.ship_vel.length()
            thr = f'cruise {int(F.cruise * 100)}%' if F.cruise > 0 else f'engine {int(min(1.0, max(0.0, F.spool)) * 100)}%'
            self.ui.speed.setText((F.warn + '\n' if F.warn else '') + f'{sp:4.0f} m/s   {thr}' + ('   boost' if self.keys.get('shift') else '')
                                  + ('' if F.assist else '   assist off'))
        self._ship_prompt(p)

    def _ship_prompt(self, p):
        landed = self.ship_landed
        self.ui.prompt.setText('[F]  Step outside' if landed else ('Slow down near the ground to land' if p else ''))
        self.ui.hints.setText('W/S thrust   A/D slide   Space/Ctrl up/down   Mouse steer   Q/E roll   Shift boost   Wheel cruise\nX brake   V flight assist   R lock target   J autopilot   B map   F step out')

    def _chase_cam(self, dt):
        self.flight.camera(dt)

    # ---------------- boarding ----------------
    def _on_f(self):
        if self.ui.open or self.mode in ('auto', 'stage', 'home'):
            return
        if self.mode == 'foot' and (self.ship.getPos() - self.body.getPos()).length() < 6.5:
            self.board()
        elif self.mode == 'ship':
            pos = self.ship.getPos(); p = self.world.planet_at(pos)
            if p and (self.ship_landed or self.ship_vel.length() < 3):
                self.disembark()
            elif not p:
                self.ui.toast('Land on a planet first')
            else:
                self.ui.toast('Slow down and land first')

    def board(self):
        self._glide_from_here(1.0)
        self.mode = 'ship'
        self.camera.wrtReparentTo(self.render)
        self.flight.cam_off = None; self.flight.cam_vel = Vec3(0); self.flight.cam_up = None
        self.ui.prompt.setText('')

    def disembark(self):
        self._glide_from_here()
        p = self.world.planet_at(self.ship.getPos()) or self.planet
        q = self.ship.getQuat(self.render)
        rel = self.ship.getPos() - p.center; up = rel.normalized()
        side = q.getRight() - up * q.getRight().dot(up); side.normalize()
        spot = self.ship.getPos() + side * 4.5
        d = (spot - p.center).normalized()
        dn = np.array([d.x, d.y, d.z])
        self.body.setPos(p.surface(dn) + d * EYE)
        self._orient(self.body, d, self.ship.getPos() + q.getForward() * 20)
        self.pitch = 0; self.head.setP(0)
        self.camera.reparentTo(self.head); self.camera.setPosHpr(0, 0, 0, 0, 0, 0)
        self.vel = Vec3(0); self.mode = 'foot'; self.ship_landed = True; self.ship_vel = Vec3(0)
        self.flight.flame_k = 0.01; self.flame.setScale(0.01)
        self._glide_step(0.0)
        self._visit(p)

    # ---------------- autopilot ----------------
    def travel(self, pid):
        self.ui.close()
        target = self.world.by_id[pid]
        self.nav.target = target
        if self.mode in ('stage', 'home'):
            self._leave_now()
        if self.mode == 'foot':
            self.board()
        s = self.ship
        p0 = s.getPos(self.render)
        here = self.world.planet_at(p0)
        up0 = (p0 - here.center).normalized() if here else s.getQuat(self.render).getUp()
        up1 = Vec3(*target.pad_dir)
        end = target.pad_point + up1 * 1.95
        front = target.pad_point - (target.center + target.name_dir * target.R); front -= up1 * front.dot(up1); front.normalize()
        bodies = [(SUN_POS, 55.0, 0.0, 1.0)] + [(q.center, q.R * 1.25 if q in (here, target) else q.atmo_top, 0.1 if q is here else 0.0, 0.9 if q is target else 1.0)
                                                for q in self.world.planets]
        p0, c1, c2, b = space.cruise_path(p0, up0, end, up1, front, bodies)
        dist = (b - p0).length()
        dur = max(4.0, min(12.0, dist / 95))
        self.auto = dict(t=0, p0=p0, c1=c1, c2=c2, p3=b, end=end, up0=up0, up1=up1, dur=dur, target=target, phase='cruise')
        self.ship_landed = False
        self.mode = 'auto'
        self.ui.toast(f"Autopilot: flying to {target.d['name']} ({target.d['title']})")

    def _bez(self, A, t):
        return space.bezier((A['p0'], A['c1'], A['c2'], A['p3']), t)

    def _autopilot(self, dt):
        A = self.auto; s = self.ship
        if A['phase'] == 'descend':
            self._air_descend(A, dt)
        elif A['phase'] == 'cruise':
            A['t'] = min(1, A['t'] + dt / A['dur'])
            e = A['t'] * A['t'] * (3 - 2 * A['t'])
            pos = self._bez(A, e); ahead = self._bez(A, min(1, e + 0.02))
            up = A['up0'] * (1 - e) + A['up1'] * e; up.normalize()
            s.setPos(pos)
            if (ahead - pos).length() > 1e-3:              # turn toward the way ahead with some weight, never in one jump
                self._aim_np.setPos(pos); self._aim_np.lookAt(ahead, up)
                self._ease_quat(s, self._aim_np.getQuat(self.render), 1.0 - math.exp(-dt * min(6.0, 1.0 + 1.6 * A['t'] * A['dur'])))
            self.flight.set_flame(1.2, dt)
            self.ui.speed.setText('autopilot')
            if A['t'] >= 1:
                A['phase'] = 'land'; A['t'] = 0; A['from'] = pos; A['fq'] = s.getQuat(self.render)
        else:
            A['t'] = min(1, A['t'] + dt / 3.2)
            e = A['t'] * A['t'] * (3 - 2 * A['t'])              # sinks slowly, moves, and slows down again for the feet
            s.setPos(A['from'] + (A['end'] - A['from']) * e)
            self._align_up(s, A['up1'], min(1, dt * 4))
            self.flight.set_flame(0.5 * (1 - e) + 0.05, dt)
            if A['t'] > 0.74 and not A.get('puff'):          # the engine blows dust off the pad just before the feet touch
                A['puff'] = True; self.flight.touch_dust(A['end'], A['up1'], 34)
            if A['t'] >= 1:
                self.sfx('thunk', 0.35, 0.8)
                self.mode = 'ship'; self.ship_landed = True; self.ship_vel = Vec3(0); self.auto = None
                self.flight.wait_release = True; self.flight.cruise = 0.0
                self._align_up(s, A['up1'], 1.0)
                self.planet = A['target']
                self._visit(A['target'])
                if A.get('air'):
                    self.ui.toast(f"Landed at the village on {A['target'].d['name']}. F steps outside, Space or W takes off again.", 4.5)
                else:
                    self.ui.toast(f"Landed on {A['target'].d['name']}. Press F to step outside.")
        self.ui.prompt.setText('')
        if A.get('air'):
            self.ui.hints.setText(f"Landing by itself at the village on {A['target'].d['name']}.\nSit back, or press any flight key to fly yourself.")
        else:
            self.ui.hints.setText('Autopilot is flying. Sit back, or press any flight key (or J) to take the controls.')

    # ---------------- landing by itself on flying into a planet's air ----------------
    def _air_check(self):
        """the moment a hand-flown ship drops into a planet's air, take it down to the village pad.
        After a take-off (or after the player takes the controls back) that planet only lands the ship
        again once the ship has been out of its air."""
        if self.mode != 'ship' or self.auto is not None:
            return
        pos = self.ship.getPos(self.render)
        armed = self._air_armed
        for p in self.world.planets:
            if (pos - p.center).length() > p.atmo_top * 1.08:
                armed.add(p.id)
        p = self.world.planet_at(pos)
        if p is None:
            return
        if self.ship_landed:
            armed.discard(p.id)
            return
        if p.id in armed and p.pad_dir is not None and (pos - p.center).length() < p.atmo_top:
            armed.discard(p.id)
            from .menus import setting
            if setting(self, 'auto_land'):
                self.auto_land(p)

    def auto_land(self, p):
        """a smooth, cancellable glide from where the ship is, round the planet and down onto the village pad"""
        s = self.ship
        p0 = s.getPos(self.render)
        rel = p0 - p.center; r_in = rel.length(); u0 = rel / r_in
        up1 = Vec3(*p.pad_dir); up1.normalize()
        end = p.pad_point + up1 * 1.95
        cosa = max(-1.0, min(1.0, u0.dot(up1)))
        ang = math.acos(cosa)
        w = up1 - u0 * cosa
        if w.length() < 1e-3:      # straight above the pad, or right on the far side
            w = self.ship_vel - u0 * self.ship_vel.dot(u0)
            if w.length() < 1e-3:
                w = s.getQuat(self.render).getForward(); w = w - u0 * w.dot(u0)
            if w.length() < 1e-3:
                w = Vec3(u0.y, -u0.x, 0) if abs(u0.z) < 0.9 else Vec3(1, 0, 0)
        w.normalize()
        v0 = Vec3(self.ship_vel)
        v0 = v0 - u0 * min(0.0, v0.dot(u0))      # keep the sideways drift, not the dive
        if v0.length() > 25:
            v0 = v0 / v0.length() * 25
        A = dict(phase='descend', air=True, t=0.0, T=0.0, u0=u0, w=w, ang=ang, r_in=r_in,
                 r_safe=max(r_in, p.R * 1.5), v0=v0,
                 end=end, up0=u0, up1=up1, dur=max(3.0, min(7.5, 2.6 + ang * 1.6)), target=p, fq=s.getQuat(self.render))
        r_pad = (end - p.center).length()
        A['r_end'] = r_pad + max(6.0, min(14.0, A['r_safe'] - r_pad))
        A['prev'] = Vec3(p0)
        self.auto = A
        self.nav.target = p
        self.flight.cruise = 0.0
        self.ship_landed = False
        self.mode = 'auto'
        self.sfx('chime2', 0.35, 1.2)
        self.ui.toast(f"Entering the air of {p.d['name']}. Landing you at the village. Any flight key lets you fly yourself.", 4.0)

    def _air_point(self, A, e):
        a = A['ang'] * e
        d = A['u0'] * math.cos(a) + A['w'] * math.sin(a)
        sm = lambda a0, a1, x: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (x - a0) / (a1 - a0))))
        r = A['r_safe'] + (A['r_in'] - A['r_safe']) * (1 - sm(0.0, 0.3, e))
        r += (A['r_end'] - A['r_safe']) * sm(0.7, 1.0, e)
        return A['target'].center + d * r

    def _over_landmark(self, p, pos):
        """lift a point of the landing glide over the top of the world's big landmark (looks only: nothing here can be hit)"""
        top = getattr(p, 'landmark_top', 0.0)
        if not top:
            return pos
        rel = pos - p.center; r = rel.length(); d = rel / r
        away = math.acos(max(-1.0, min(1.0, d.dot(p.landmark_up)))) * p.R          # metres along the ground from its middle
        t = max(0.0, min(1.0, (18.0 - away) / 11.0)); t = t * t * (3 - 2 * t)
        need = (p.landmark_pos - p.center).length() + (top + 4.0) * t
        return p.center + d * max(r, need)

    def _air_descend(self, A, dt):
        s = self.ship; p = A['target']
        A['T'] += dt
        A['t'] = min(1.0, A['t'] + dt / A['dur'])
        e = A['t'] * A['t'] * (3 - 2 * A['t'])
        # carry the ship's own sideways speed for the first moment, so the hand-over from the stick is smooth
        fade = max(0.0, 1.0 - A['t'] / 0.35); off = A['v0'] * (0.5 * (1 - math.exp(-A['T'] / 0.5))) * (fade * fade)
        pos = self._air_point(A, e) + off
        rel = pos - p.center
        if rel.length() < p.R * 1.4:                     # never dip into the hills on the way
            pos = p.center + rel / rel.length() * (p.R * 1.4)
        pos = self._over_landmark(p, pos)
        up = (pos - p.center); up.normalize()
        s.setPos(pos)
        if dt > 0:
            self.ship_vel = (pos - A['prev']) / dt
        A['prev'] = Vec3(pos)
        # stay level, nose toward the village pad (or keep the heading once above it)
        f = A['end'] - pos; f = f - up * f.dot(up)
        if f.length() < 3.0:
            f = s.getQuat(self.render).getForward(); f = f - up * f.dot(up)
        if f.length() > 1e-3:
            self._aim_np.setPos(pos); self._aim_np.lookAt(pos + f, up)
            q1 = self._aim_np.getQuat(self.render)
            q0 = s.getQuat(self.render)
            if q0.dot(q1) < 0:
                q1 = -q1
            k = min(1.0, dt * 2.5)
            q = q0 * (1 - k) + q1 * k; q.normalize()
            s.setQuat(self.render, q)
        else:
            self._align_up(s, up, min(1, dt * 4))
        self.flight.set_flame(0.35 + 0.6 * (1 - e), dt)
        self.ui.speed.setText('landing')
        if A['t'] >= 1:
            A['phase'] = 'land'; A['t'] = 0; A['from'] = pos; A['fq'] = s.getQuat(self.render)

    # ---------------- environment: sky, light, fog ----------------
    def _sky_bodies(self, sky, p):
        """the big neighbour world and the small moon in this planet's sky (none in space, the cabin or the stage)"""
        from panda3d.core import Vec4
        sb = self.world.sky_bodies(p) if p is not None else None
        if sb is None:
            look.live(sky, 'bodyDir', Vec4(0, 0, 1, 0)); look.live(sky, 'moonDir', Vec4(0, 0, 1, 0)); look.live(sky, 'bodyRing', Vec4(0, 0, 0, 0))
            return
        b, m = sb['body'], sb['moon']
        look.live(sky, 'bodyDir', Vec4(float(b[0]), float(b[1]), float(b[2]), sb['bsize']))
        look.live(sky, 'bodyCol', Vec3(*sb['c1'])); look.live(sky, 'bodyCol2', Vec3(*sb['c2']))
        rc = sb['ring']
        look.live(sky, 'bodyRing', Vec4(rc[0], rc[1], rc[2], sb['flat']) if rc else Vec4(0, 0, 0, 0))
        look.live(sky, 'moonDir', Vec4(float(m[0]), float(m[1]), float(m[2]), sb['msize'])); look.live(sky, 'moonCol', Vec3(*sb['mc']))

    def _environment(self, dt):
        if getattr(self, 'post', None) is not None:
            self.post.set_sun(0.5, 0.5, 0.0)
        cam = self.camera.getPos(self.render)
        if self.mode in ('stage', 'home'):
            if getattr(self, 'specks', None) is not None:
                self.specks.tick(dt, cam, None, 1.0, False)
            self._sky_bodies(self.world.sky, None)
            look.live(self.render, 'camPos', cam)
            sky = self.world.sky; sky.setPos(cam); look.live(sky, 'camPos', cam)
            if self.mode == 'home' and self.inside is not self.home:
                hp = self.inside
                self.set_look(f'{hp.genre}_city' if getattr(hp, 'city', None) is not None and hp.in_city() and f'{hp.genre}_city' in LOOKS else hp.genre)
                self._city_shadows(hp)
                if hp.genre == 'shop':
                    self.ui.set_where(f"Bazaar  ·  {hp.name}", f"You have {self.save['points']:,} points. Talk to Astra at the counter.")
                else:
                    pl = next(x for x in PLANETS if x.get('genre') == hp.genre)
                    if getattr(hp, 'city', None) is not None and hp.in_city():
                        c = hp.city
                        self.ui.set_where(f"{pl['name']}  ·  {c.name}", f"{len(c.found())} of {len(c.shrines)} hidden games found. Press B for the map.")
                    elif getattr(hp, 'key', None) is not None:
                        self.ui.set_where(f"{hp.outer.city.name}  ·  {hp.name}", hp.sub)
                    else:
                        self.ui.set_where(f"{pl['name']}  ·  {hp.name}", f"{GENRES[hp.genre][0]} games. Walk up to a frame and press E.")
            elif self.mode == 'home':
                self.set_look('cabin')
                look.live(self.render, 'sunCol', Vec3(1.5, 1.32, 1.08))
                hz = hexc(PLANET['hearth']['sky'][1]); z = hexc(PLANET['hearth']['sky'][0])
                k = 0.55 if self.home.day and hasattr(self.home, 'beams') else 1.0       # through the new windows the sky is a view, not a white sheet
                look.live(sky, 'upv', Vec3(0, 0, 1)); look.live(sky, 'zenith', Vec3(*z) * k); look.live(sky, 'horizon', Vec3(*hz) * k)
                look.live(sky, 'dayAmt', 1.0 if self.home.day else 0.0); look.live(sky, 'atmoAmt', 1.0)
                look.live(sky, 'cloudAmt', 0.55)
                look.live(sky, 'sunDir', Vec3(0.3, 0.9, 0.35).normalized())
                self.ui.set_where('Hearth  ·  Your cabin', 'Day outside.' if self.home.day else 'Night outside. The fire is warm.')
            else:
                self.set_look('stage')
                self.ui.set_where('Lumen  ·  Discovery', self.stage.title_txt if hasattr(self.stage, 'title_txt') else 'Game Match')
            return
        p = self.world.planet_at(cam)
        self.set_look(f'planet_{p.id}' if p else 'space')
        sky = self.world.sky
        sky.setPos(cam)
        look.live(sky, 'camPos', cam)
        sun_dir = (SUN_POS - cam); sun_dir.normalize()
        if getattr(self, 'post', None) is not None and self.post.on:
            # where the sun is on screen, for the light shafts in the finishing pass
            sp = self.cam.getRelativePoint(self.render, SUN_POS)
            k = 0.0; ux = uy = 0.5
            if sp.y > 1.0:
                fx, fy = self.camLens.getFov()
                ux = 0.5 + 0.5 * (sp.x / sp.y) / math.tan(math.radians(fx) / 2)
                uy = 0.5 + 0.5 * (sp.z / sp.y) / math.tan(math.radians(fy) / 2)
                off = max(0.0, abs(ux - 0.5) - 0.5, abs(uy - 0.5) - 0.5)
                k = max(0.0, 1.0 - off / 0.35)
                pl = self.world.planet_at(cam)
                if pl is not None:          # inside an atmosphere the shafts are softer, and gone at night
                    upv = (cam - pl.center).normalized()
                    k *= 0.25 * max(0.0, min(1.0, upv.dot(sun_dir) * 3.0 + 0.3))
            self.post.set_sun(ux, uy, k)
        look.live(sky, 'sunDir', sun_dir)
        look.live(self.world.root, 'camPos', cam)
        for pl in self.world.planets:
            space.see_air(pl, cam)
        look.live(self.world.sun, 'camPos', cam); look.live(self.world.sun, 'haze', 0.0)
        # flying out of or into a world's air takes the sky a moment to follow, however fast the ship is
        here = p
        if p is None and self.mode in ('ship', 'auto') and getattr(self, '_air', 0.0) > 0.01:
            p = self._air_p
        if p:
            rel = cam - p.center; dist = rel.length(); up = rel / dist
            atmo = 1 - smooth(p.R * 1.02, p.atmo_top * 1.05, dist)
            if self.mode in ('ship', 'auto') and p is getattr(self, '_air_p', None):
                atmo = atmo + (self._air - atmo) * math.exp(-2.0 * dt)
            elif self.mode in ('ship', 'auto'):
                atmo *= 1.0 - math.exp(-2.0 * dt)          # just arrived from open space
            self._air = atmo; self._air_p = p
            day = smooth(-0.25, 0.3, up.dot(sun_dir))
            z, hz = hexc(p.d['sky'][0]), hexc(p.d['sky'][1])
            look.live(sky, 'upv', up); look.live(sky, 'zenith', Vec3(*z)); look.live(sky, 'horizon', Vec3(*hz))
            look.live(sky, 'dayAmt', day); look.live(sky, 'atmoAmt', atmo); look.live(self.world.sun, 'haze', day * atmo)
            look.live(sky, 'cloudAmt', {'hearth': 0.55, 'bloomfall': 0.6, 'skyhop': 0.85, 'kettle': 0.5, 'tessera': 0.35,
                                            'lumen': 0.3, 'bazaar': 0.25, 'ironpeak': 0.2, 'hollowmoon': 0.8}.get(p.id, 0.4))
            self._sky_bodies(sky, p)
            fc = [hz[i] * (0.25 + 0.75 * day) for i in range(3)]
            self.fog.setColor(*fc)
            self.fog.setExpDensity(p.d['fog'] * atmo * (0.28 if p.id != 'hollowmoon' else 0.9))
            look.live(self.render, 'fogCol', Vec3(*fc)); look.live(self.render, 'fogDens', self.fog.getExpDensity())
            for k, v in p.look.items():
                look.live(self.render, k, v)
            fl = 1.0 + 0.09 * ripple(self.flight.t)
            pos, col, kk = p.lamp
            extra = list(getattr(self.flight, 'lamps', [])) + getattr(p, 'lights', [])
            look.set_lamps(p.node, [(pos, [c * fl for c in col], kk)] + extra)
            look.set_lamps(self.render, [(pos, [c * fl for c in col], kk)] + extra)
            if hasattr(p, 'fire_pos') and random.random() < dt * 9 and (cam - p.fire_pos).length() < 60:
                up2 = p.fire_pos - p.center; up2.normalize()
                self.particles.spark(self.world.root, p.fire_pos + up2 * 0.3, up2 * random.uniform(1.5, 3.5) + Vec3(random.gauss(0, .4), random.gauss(0, .4), random.gauss(0, .4)),
                                     (1.0, random.uniform(0.5, 0.8), 0.25), random.uniform(0.8, 1.6), 0.12, 0, 0.4)
            if atmo > 0.01:
                self.render.setFog(self.fog)
            else:
                self.render.clearFog()
            base = Vec3(0.13, 0.14, 0.24)
            amb = base + Vec3(*z) * (0.32 * day * atmo) + Vec3(*hz) * 0.06 * atmo
            self.amb.node().setColor(LColor(amb.x, amb.y, amb.z, 1))
            self.set_sky_color(*fc)
            # campfire flicker
            if hasattr(p, 'fire'):
                r = ripple(self.flight.t + 0.4); p.fire.setScale(1 - 0.04 * r, 1 - 0.04 * r, 1 + 0.12 * r)
            if hasattr(p, 'clouds'):
                p.clouds.setH(p.clouds.getH() + dt * 0.25)
            if hasattr(p, 'floaters'):
                p.floaters.setH(p.floaters.getH() + dt * 0.4)
        else:
            look.live(sky, 'atmoAmt', 0.0); look.live(sky, 'dayAmt', 0.0)
            self._sky_bodies(sky, None)
            look.live(self.render, 'sunCol', Vec3(0.86, 0.77, 0.66))
            # out here "up" is toward the sun, so the ship is in daylight whichever world it left
            look.live(self.render, 'pcenter', cam - sun_dir * 1000.0)
            self.render.clearFog()
            look.live(self.render, 'fogDens', 0.0)
            self.amb.node().setColor(LColor(0.13, 0.14, 0.24, 1))
        p = here
        if not self.world.simple and look.ACTIVE:                      # dust in open space, weather on the ground
            if getattr(self, 'specks', None) is None:
                self.specks = heavens.Air(self)
            self.specks.tick(dt, cam, p, smooth(-0.25, 0.3, (cam - p.center).normalized().dot(sun_dir)) if p else 1.0, (self.mode == 'foot' and p is not None) or (p is None and self.mode in ('ship', 'auto')))
        look.live(self.render, 'camPos', cam)
        if self.shadows:
            near = self.world.planet_at(self.body.getPos(self.render) if self.mode == 'foot' else self.ship.getPos())
            on = near is not None and self.mode in ('foot', 'ship', 'auto', 'match', 'title')
            self.shadows.set_active(on)
            if on:
                tgt = self.body.getPos(self.render) if self.mode in ('foot', 'match') else self.ship.getPos()
                if self.mode == 'title':
                    tgt = self.ship.getPos()
                self.shadows.follow(tgt)
        for pl in self.world.planets:
            if hasattr(pl, 'sign'):
                far = max(0.0, min(1.0, ((cam - pl.center).length() / pl.R - 3.6) / 1.4))      # the name fades as the landmark takes over
                pl.sign.hide() if far <= 0.0 else pl.sign.show()
                pl.sign.setAlphaScale(far)
            if hasattr(pl, 'name_label'):               # over the pad it would cover the landmark on the way in; the corner of the screen names the world
                pl.name_label.hide() if self.mode in ('ship', 'auto') else pl.name_label.show()
        where = p or self.planet
        if where:
            self.ui.set_where(f"{where.d['name']}  ·  {where.d['title']}" if p else 'Deep space', where.d['blurb'] if p else 'Press B for the galaxy map')

    # ---------------- input handlers ----------------
    def _on_g(self):
        if not self.ui.open and self.mode in ('foot', 'home'):
            self.ui.take_suggestion()

    def _on_e(self):
        if self.mode == 'home' and not self.ui.open and isinstance(self.inside, Hall) and self.inside.wants_use():
            self.inside.use(); return
        if self.mode in ('foot', 'home') and not self.ui.open and getattr(self, 'focus', None):
            self.act(self.focus.action)
        elif self.mode == 'stage' and not self.ui.open:
            self.stage.use()

    def _use_key(self):
        if self.mode == 'home' and not self.ui.open and isinstance(self.inside, Hall) and self.inside.wants_use():
            self.inside.use(); return
        if self.mode == 'stage' and not self.ui.open:
            self.stage.use()

    def range(self):
        """the horse and the bow of the Wildlands, while you are out there"""
        h = self.inside; r = getattr(getattr(h, 'city', None), 'range', None) if self.mode == 'home' else None; return r if r is not None and r.here() else None

    def sport(self):
        """a game of the open city that takes the mouse button, and perhaps your steps, for itself (duels.py, fair.py)"""
        f = getattr(self.inside, '_city_user', None); u = f() if f is not None and self.mode == 'home' else None; return u if hasattr(u, 'move') else None

    _rode = None

    def _unsaddle(self):
        """into a house or out of the valley: a plain camera again, and the bow away"""
        if self._rode is not None:
            self._rode.away(); self._rode = None

    def _on_click(self):
        r = self.range(); s = self.sport()
        if s is not None and not self.ui.open:
            s.press()
        elif r is None or not r.press():
            self._use_key()

    def _off_click(self):
        r = self.range(); s = self.sport()
        if s is not None:
            s.loose()
        if r is not None:
            r.loose()

    def _on_r(self):
        r = self.range(); s = self.sport()
        if s is not None and not self.ui.open:
            s.quit()
        elif r is not None:
            r.key()
        elif not self.ui.open and self.mode in ('ship', 'auto', 'foot'):
            self.nav.lock()

    def _side_key(self, d):
        if self.mode == 'stage' and not self.ui.open:
            self.stage.side(d)

    def _on_space(self):
        pass

    def _on_t(self):
        if self.mode in ('foot', 'home') and not self.ui.open:
            self.teleport_menu()

    # ---------------- teleport ----------------
    def teleport_menu(self):
        cur = self.world.planet_at(self.body.getPos())
        rows = [(f"{p.d['title']}  ·  {p.d['name']}", p.d['blurb'], 'You are here' if p is cur else 'Teleport',
                 (lambda pid=p.id: self.teleport(pid)), p is not cur) for p in self.world.planets]
        self._panel('Teleport gate', 'Step through to any world. Your ship follows you. (T opens this anywhere on foot.)', rows=rows, wide=True, kind='teleport')

    def teleport(self, pid):
        self.ui.close()
        if self.mode in ('stage', 'home'):
            self._leave_now()
        target = self.world.by_id[pid]
        def arrive():
            self._glide = None
            d = target.portal_arrive
            up = geo.to_vec3(d)
            if self.mode != 'foot':
                self.camera.reparentTo(self.head); self.camera.setPosHpr(0, 0, 0, 0, 0, 0)
            self.mode = 'foot'; self.vel = Vec3(0); self.auto = None
            self.body.setPos(target.surface(d) + up * EYE)
            self._orient(self.body, up, target.pad_point)
            self.pitch = 0; self.head.setP(0)
            here = self.world.planet_at(self.ship.getPos())
            if here is not target:  # the ship follows to the landing pad
                pu = Vec3(*target.pad_dir)
                self.ship.setPos(target.pad_point + pu * 1.95)
                self._orient(self.ship, pu, target.center + geo.to_vec3(self.world._frame_at(target, 0.2, 0.6) * target.R))
                self.ship_landed = True; self.ship_vel = Vec3(0)
            self.planet = target; self._visit(target)
            self.portal_cool = time.time() + 3
            self.ui.toast(f"Welcome to {target.d['name']}  ·  {target.d['title']}", 3)
        # a soft dark veil with a breath of the new world's colour, never a bright flash
        self.fade(arrive, tuple(0.03 + 0.16 * x for x in hexc(target.d['atmo'])), 0.4)

    def _on_escape(self):
        if self.viewer is not None:
            self.viewer.back(); return
        if self.ui.close():
            return
        if self.ui.modal is not None:
            self.ui.modal.back(); return
        if self.mode in ('title', 'intro'):
            return
        if self.mode == 'stage':
            self.close_stage(); return
        self.open_pause()

    def _journal_tick(self, task):
        if self.mode not in ('title', 'intro') and self.ui.modal is None:
            self.journal_check()
        return task.again

    def journal_check(self):
        from . import journal
        journal.check(self)

    def open_journal(self):
        """L or Esc > Journal: your numbers and every achievement with its progress"""
        if self.mode in ('title', 'intro'):
            return
        from . import journal
        self._panel('Journal', journal.summary(self), rows=journal.rows(self), wide=True, kind='home')

    def open_pause(self, settings=False):
        """Esc: the game waits while this menu is up (Resume, Settings, How to play, Planet films, Music, Galaxy map, Quit)"""
        if self.ui.modal is not None:
            return
        from .menus import PauseMenu
        self.ui.drop_tip()
        self.ui.modal = PauseMenu(self, from_title=self.mode == 'title')
        if settings:
            self.ui.modal.settings()
        self._set_mouse(False)
        self.ui.hud_visible(False)

    def _resume_from_pause(self, from_title):
        if from_title or self.mode == 'title':
            return
        self._set_mouse(True)
        self.ui.hud_visible(True)

    def _watch_fps(self, raw_dt):
        """a safety net for slower computers: if the game stays slow for a while, step the graphics down once"""
        w = self._fps_watch
        if w['done'] or self.mode in ('title', 'intro') or self.ui.open:
            return
        w['warm'] += raw_dt
        if w['warm'] < 12.0:
            return
        w['t'] += raw_dt; w['n'] += 1
        if w['t'] >= 6.0:
            fps = w['n'] / w['t']
            w['t'] = 0.0; w['n'] = 0
            if fps < 22:
                from . import menus
                q = menus.setting(self, 'quality')
                if q != 'low' and not self.simple:
                    nq = {'ultra': 'high', 'high': 'medium'}.get(q, 'low')
                    menus.apply_quality(self, nq); self.save.write()
                    self.ui.toast(f'Graphics set to {nq.title()} to keep the game smooth. Esc > Settings to change it.', 5)
                    if nq == 'low':
                        w['done'] = True
                    else:
                        w['warm'] = 0.0
                else:
                    w['done'] = True

    def apply_ship(self):
        """build your ship from the design, paint and trail you picked in the hangar"""
        from . import ships
        sc = self.flame.getScale() if self.flame is not None else Vec3(0.01)
        if self.ship_model is not None:
            self.ship_model.removeNode()
        if self.flame is not None:
            self.flame.removeNode()
        lit, glow, eng = ships.build(self.save.get('ship', 'acorn'), self.save.get('paint', 'factory'))
        self.ship_model = self.ship.attachNewNode('ship-model')
        body = self.ship_model.attachNewNode(lit); design = self.save.get('ship', 'acorn'); design = design if design in ships.FACTORY else 'acorn'; new = ships.model(design) is not None
        self.ship_moves = ships.Moving(body, design) if new else None
        gn = self.ship_model.attachNewNode(glow); look.unlit(gn)
        self.flame = self.ship.attachNewNode(ships.flame(self.save.get('trail', 'classic'), design))
        self.flame.setPos(*eng); look.unlit(self.flame); self.flame.setScale(sc)
        # the hull shines like painted metal; a soft glow round the engine; blinking wing lights
        self.ship_model.setShaderInput('metal', 0.45); self.ship_model.setShaderInput('gloss', 0.9)
        for n in getattr(self, 'ship_fx', []):
            n.removeNode()
        self.ship_fx = []
        tex = glow_texture(64, (1, 1, 1))
        from panda3d.core import CardMaker
        cm = CardMaker('shipglow'); cm.setFrame(-1, 1, -1, 1)
        self.ship.setShaderInput('soft', 1.0 if new else 0.0)      # strong sun keeps the colour of the paint, as on the planets
        self.engine_glow = self.ship.attachNewNode(cm.generate()); self.engine_glow.setPos(eng[0], eng[1] - 0.6, eng[2])
        self.engine_glow.setTexture(tex); self.engine_glow.setBillboardPointEye(); look.additive(self.engine_glow)
        self.engine_glow.setScale(0.5); self.ship_fx.append(self.engine_glow)
        if new:
            self.engine_glow.setColorScale(1, 1, 1, 0)      # dark until the engine runs
        try:
            lo, hi = self.ship_model.getTightBounds(self.ship)
        except Exception:
            lo, hi = Vec3(-2, -2, -1), Vec3(2, 2, 1)
        self.nav_lights = []
        for x, col in ((lo.x * 0.95, (1.0, 0.25, 0.2)), (hi.x * 0.95, (0.25, 1.0, 0.4)), (0.0, (1.0, 1.0, 1.0))):
            n = self.ship.attachNewNode(cm.generate())
            n.setPos(x, (lo.y if x == 0.0 else (lo.y + hi.y) * 0.5), (lo.z + hi.z) * 0.5 + (0.3 if x == 0.0 else 0.0))
            n.setTexture(tex); n.setBillboardPointEye(); look.additive(n); n.setScale(0.35); n.setColorScale(col[0], col[1], col[2], 1)
            self.nav_lights.append(n); self.ship_fx.append(n)
        if new:                                             # the Blender ships have places for their lights, some on parts that move
            (a, p), (b, q) = ships.NEW[design]['lights']
            for n, part, pos in zip(self.nav_lights, (a.replace('R', 'L') if a and a.endswith('R') else a, a, b), (Point3(-p[0], p[1], p[2]), Point3(*p), Point3(*q))):
                m = body.find('**/move_' + part) if part else body
                n.reparentTo(m); n.setPos(pos if not part else m.getRelativePoint(body, pos))

    def _panel_closed(self):
        if self.mode == 'title' or self.ui.modal is not None:
            return
        self._set_mouse(True)
        self.ui.hud_visible(True)

    def _panel(self, *a, **kw):
        if self.mode == 'title' and getattr(self, 'title', None) is not None:
            kw.setdefault('animate', True)
        self.ui.show(*a, **kw)
        self._set_mouse(False)
        self.ui.hud_visible(False)

    # ---------------- store actions ----------------
    def act(self, action):
        kind = action[0]
        if kind == 'game':
            self.game_panel(action[1])
        elif kind == 'genre':
            g = action[1]
            self._panel(f'{GENRES[g][0]} games', GENRES[g][1] + (' Games marked New were added on this computer.' if devgames.of_genre(g) else ' Every game here was checked by a real person.'), accent=GENRE_COL[g],
                        grid=self._grid(devgames.of_genre(g) + [x for x in GAMES if x[3] == g]))
        elif kind == 'catalog':
            self.open_showcase('catalog', devgames.MINE + GAMES, 'Hall of Every Game', 'Every game in the galaxy. Sample games for this prototype.')
        elif kind == 'gems':
            self.open_showcase('gems', [next(x for x in GAMES if x[0] == i) for i in HIDDEN_GEMS], 'Hidden Gems Cave', 'Small games with big hearts that deserve more players.')
        elif kind == 'mystery':
            self.mystery_comet()
        elif kind == 'telescope':
            self.telescope()
        elif kind == 'taste':
            taste = self.save['taste']
            lines = '\n'.join(f"{GENRES[g][0]:<12}  {'*' * max(0, int(v * 2))}" for g, v in sorted(taste.items(), key=lambda x: -x[1])) or 'Swipe a few games in Game Match on Lumen first.'
            self._panel('Your taste map', 'What Game Match learned about you', body=lines, kind='home')
        elif kind == 'map':
            self.open_map()
        elif kind == 'music':
            self.toggle_music()
        elif kind == 'letters':
            from . import kettleplay
            kettleplay.read_all(self)
        elif kind == 'leave_home':
            self.leave_home()
        elif kind == 'hall':
            self.enter_hall(action[1])
        elif kind == 'shopfront':
            self.enter_hall('shop', action[1])
        elif kind == 'mg':
            if self.mode == 'home' and isinstance(self.inside, Hall):
                self.inside.action(action[1:])
        elif kind == 'place':
            self.enter_place(action[1])
        elif kind == 'leave_by':                       # another way out of a place in a city: the back door, the stairs, the cellar
            self.inside.way = action[1]; self._leave_room()
        elif kind == 'read':
            self._panel(action[1], action[2], body=action[3], kind='home')
        elif kind == 'leave_hall':
            self.leave_hall()
        elif kind == 'shop':
            self.shop_action(action[1:])
        elif kind == 'pet':
            self.ui.toast('Purrr... the cat stretches and goes back to sleep.', 2.5)
            self.particles.burst(self.home.root, self.home.cat.getPos() + Vec3(0, 0, 0.6), (1.0, 0.55, 0.7), 14, 1.5, 1.2, 0.18, 0.6)
        elif kind == 'nap':
            self.fade(lambda: self.ui.toast('You nap for a bit. The fire crackles, the cat purrs.', 3), (0.02, 0.01, 0.04))
        elif kind == 'match':
            self.start_match()
        elif kind == 'stall':
            self.stall(action[1])
        elif kind == 'room':                           # the cabin on Hearth from outside, its own page inside, or the room with the mini-game in a city
            if self.mode == 'home' and isinstance(self.inside, Hall):
                self.enter_room()
            elif self.mode == 'home':
                self.room()
            else:
                self.enter_home()
        elif kind == 'library':
            self.library()
        elif kind == 'wishlist':
            ws = [next(x for x in devgames.MINE + GAMES if x[0] == i) for i in self.save['wish'] if i in GAME]
            self._panel('Wishlist', 'Games you liked. You would hear when one drops in price.', body='' if ws else 'Empty for now. Swipe right in Game Match on Lumen.', grid=self._grid(ws) if ws else None, accent=(1.0, 0.55, 0.75))
        elif kind == 'profile':
            self.profile()
        elif kind == 'teleport':
            self.teleport_menu()
        elif kind == 'tool':
            name, text, url = DEV_TOOLS[action[1]]
            self._panel(name, "Developers' Moon", body=text + '\n\nThis opens the current page on the website (cozyrings.com) in your browser. Every tool there is free.',
                        buttons=[('Open in browser', lambda: webbrowser.open(url))] + ([('Add your game here', lambda: bigscreens.open_form(self), False)] if name == 'IndieVerse Studio' else []), kind='dev')

    def _grid(self, games):
        return [(self.world.cover_tex(g[0]), g[1], (lambda gid=g[0]: self.game_panel(gid)), GENRE_COL[g[3]], devgames.price(g[4]) + ('  ·  New' if GAME[g[0]].get('mine') else '')) for g in games]

    def game_panel(self, gid, sub=None):
        if GAME.get(gid, {}).get('mine') or gid not in GAME:            # added by a developer, or taken away again a moment ago
            return bigscreens.game_page(self, gid, sub) if gid in GAME else self.ui.toast('This game is not here any more.')
        g = GAME[gid]; owned = gid in self.save['owned']; wished = gid in self.save['wish']
        price = 'Free' if g['price'] == 0 else f"${g['price']:.2f}"
        items = [it for it in SHOP_ITEMS if it[4] == gid]
        body = (f"{g['blurb']}\n\n{g['rating']} / 5 from players.  Checked by a real person."
                + (f"\n\nIn the Star Shop on Bazaar: {', '.join(it[1] for it in items)}" if items else '')
                + '\n\nPrototype: buying adds the game to your library, no payment is taken.')
        btns = []
        if owned:
            btns.append(('Play', lambda: self.ui.toast(f"Launching {g['title']}... (the store would start it here)")))
        else:
            btns.append(('Get it free' if g['price'] == 0 else f'Buy  {price}', lambda: self.buy(gid)))
        btns.append(('On your wishlist' if wished else 'Add to wishlist', lambda: self.toggle_wish(gid), False))
        chips = [(GENRES[g['genre']][0], GENRE_COL[g['genre']]), (price, (1.0, 0.82, 0.4))]
        if owned:
            chips.append(('In your library', (0.5, 0.9, 0.6)))
        elif wished:
            chips.append(('On your wishlist', (1.0, 0.6, 0.75)))
        self._panel(g['title'], sub or f"by {g['studio']}", body=body, image=self.world.cover_tex(gid), buttons=btns,
                    accent=GENRE_COL[g['genre']], chips=chips, rating=g['rating'])

    def buy(self, gid):
        g = GAME[gid]
        if gid not in self.save['owned']:
            self.save['owned'].append(gid)
            if gid in self.save['wish']:
                self.save['wish'].remove(gid)
            self.add_points(150 if g['price'] else 50, f"{g['title']} is in your library")
        self.game_panel(gid)

    def toggle_wish(self, gid):
        w = self.save['wish']
        w.remove(gid) if gid in w else w.append(gid)
        self.save.write(); self.game_panel(gid)

    @staticmethod
    def _sfx_file(name):
        f = ROOT / 'assets' / 'sfx' / f'{name}.wav'; f = f if f.exists() else f.with_suffix('.ogg'); return Filename.fromOsSpecific(str(f)).getFullpath()

    def sfx(self, name, vol=0.6, rate=1.0):
        """a short sound effect from assets/sfx (made by tools/make_sfx.py); silent if anything is missing"""
        cache = self.__dict__.setdefault('_sfx', {})
        s = cache.get(name, 0)
        if s == 0:
            try:
                s = self.loader.loadSfx(self._sfx_file(name))
            except Exception:
                s = None
            cache[name] = s
        if s is not None:
            try:
                s.setVolume(vol); s.setPlayRate(rate); s.play()
            except Exception:
                pass

    def loop_sfx(self, name):
        """a looping sound (the ship's engine hum), started silent"""
        try:
            s = self.loader.loadSfx(self._sfx_file(name))
            s.setLoop(True); s.setVolume(0.0); s.play()
            return s
        except Exception:
            return None

    def add_points(self, n, why):
        self.save['points'] += n; self.save.write(); self._refresh_hud(); self.ui.toast(f'+{n} points  ·  {why}')

    def tier(self):
        t = TIERS[0][0]
        for name, at in TIERS:
            if self.save['points'] >= at:
                t = name
        return t

    def _refresh_hud(self):
        self.ui.set_points(self.save['points'], self.tier())

    def _visit(self, p):
        if p.id not in self.save['visited']:
            self.save['visited'].append(p.id); self.save.write()
        self._maybe_intro(p)

    # ---------------- planet welcome films ----------------
    def _maybe_intro(self, p, delay=0.9):
        seen = self.save.d.setdefault('intros_seen', [])
        if p.id in seen or self.intro is not None:
            return
        if self.autotest and not os.environ.get('COZY_INTRO'):
            return
        self.taskMgr.doMethodLater(delay, lambda t: self.play_intro(p.id), 'intro-start')

    def play_intro(self, pid):
        """show the welcome film of planet pid (first visits, and replays from the menu or the map)"""
        if self.intro is not None or self.mode not in ('foot', 'ship') or (self.mode == 'ship' and not self.ship_landed):
            if self.mode in ('foot', 'ship'):
                self.ui.toast('Land first, then the film can play.', 2.2)
            else:
                self.ui.toast('Step outside onto a planet to watch the films.', 2.4)
            return
        from .intro import PlanetIntro
        self.ui.close()
        p = self.world.by_id[pid]
        seen = self.save.d.setdefault('intros_seen', [])
        if pid not in seen:
            seen.append(pid); self.save.write()
        self.intro_prev = dict(mode=self.mode, cam_parent=self.camera.getParent(), cam_pos=self.camera.getPos(), cam_hpr=self.camera.getHpr(),
                               fov=self.camLens.getFov()[0])
        self.camera.wrtReparentTo(self.render)
        self.keys.clear()
        self.mode = 'intro'
        self.ui.hud_visible(False)
        for w in (self.ui.where, self.ui.where_sub, self.ui.points, self.ui.rank):
            w.hide()
        if getattr(self, 'music_hud', None) is not None:
            self.music_hud.hide()
        self.intro = PlanetIntro(self, p, self._intro_done)
        for k in ('space', 'enter', 'escape', 'mouse1'):
            self.accept(k, self.intro.finish)

    def _intro_done(self):
        prev = self.intro_prev
        self.intro = None
        self.mode = prev['mode']
        self.camera.reparentTo(prev['cam_parent']); self.camera.setPos(prev['cam_pos']); self.camera.setHpr(prev['cam_hpr'])
        if self.mode == 'ship':
            self.flight.cam_off = None; self.flight.cam_vel = Vec3(0); self.flight.cam_up = None
        self.ui.hud_visible(True)
        for w in (self.ui.where, self.ui.where_sub, self.ui.points, self.ui.rank):
            w.show()
        self.accept('space', self._on_space); self.accept('enter', self._use_key); self.accept('mouse1', self._on_click); self.accept('mouse1-up', self._off_click)
        self.accept('escape', self._on_escape)
        self.keys.clear()
        black = DirectFrame(parent=self.render2d, frameColor=(0, 0, 0, 1), frameSize=(-1, 1, -1, 1), sortOrder=60)
        black.setTransparency(TransparencyAttrib.M_alpha)
        Sequence(LerpColorScaleInterval(black, 0.8, (1, 1, 1, 0), startColorScale=(1, 1, 1, 1)), Func(black.destroy)).start()

    def films_panel(self):
        from .intro import FILMS
        seen = set(self.save.d.get('intros_seen', [])); visited = set(self.save['visited'])
        rows = []
        for pd in PLANETS:
            ok = pd['id'] in seen or pd['id'] in visited
            rows.append((f"{pd['name']}  ·  {pd['title']}", ('Hosted by ' + ', '.join(FILMS[pd['id']]['hosts'])) if ok else 'Land on this planet to unlock its film',
                         'Watch' if ok else 'Locked', (lambda pid=pd['id']: self.play_intro(pid)), ok))
        self._panel('Planet films', 'The welcome film of every planet you have visited. Space skips a film.', rows=rows, kind='map')

    # ---------------- the Star Shop and the hangar ----------------
    def shop_tex(self, iid):
        from . import store
        from panda3d.core import SamplerState
        it = store.ITEM[iid]
        if it['cat'] == 'keepsakes':
            return self.world.cover_tex(it['ref'])
        key = 'shop:' + iid
        if key not in self.world.covers:
            f = f'assets/shop/art/{store.preview_name(iid)}.jpg'       # made from the Blender model, for the new look
            if not (assets3d.on() and (ROOT / f).exists()):
                f = f'assets/shop/{store.preview_name(iid)}.png'
            t = self.loader.loadTexture(f)
            t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setAnisotropicDegree(4)
            self.world.covers[key] = t
        return self.world.covers[key]

    def shop_action(self, args):
        if not args:
            return
        if args[0] == 'astra':
            self.shop_astra()
        elif args[0] == 'cat':
            self.shop_cat(args[1])
        elif args[0] == 'item':
            self.shop_item(args[1])
        elif args[0] == 'hangar':
            self.hangar_panel('ships')

    def _shop_tag(self, iid):
        from . import store
        it = store.ITEM[iid]
        if store.equipped(self.save, iid):
            return 'Using it'
        if store.owned(self.save, iid):
            return 'In your cabin' if it['cat'] in ('cabin', 'keepsakes') else 'Yours'
        return f"{it['price']:,} points"

    def shop_astra(self):
        from . import store
        from .shophall import GREETINGS
        grid = []
        for cid, name, note, col in store.CATS:
            items = [i for i in store.ITEMS if i['cat'] == cid]
            rep = next((i['id'] for i in items if i['price'] > 0), items[0]['id'])
            if cid == 'ships':
                rep = 'ship:whale'
            grid.append((self.shop_tex(rep), name, (lambda c=cid: self.shop_cat(c)), col, f'{len(items)} to look at'))
        for iid in store.PICKS[:4]:
            it = store.ITEM[iid]
            grid.append((self.shop_tex(iid), f"Astra's pick: {it['name']}", (lambda i=iid: self.shop_item(i)), store.CAT[it['cat']][3], self._shop_tag(iid)))
        self._panel("Astra's Star Shop", f'"{random.choice(GREETINGS)}"   You have {self.save["points"]:,} points.',
                    grid=grid, accent=(1.0, 0.72, 0.5), kind='shop')

    def shop_cat(self, cid, page=0):
        from . import store
        name, note, col = store.CAT[cid][1], store.CAT[cid][2], store.CAT[cid][3]
        items = [i for i in store.ITEMS if i['cat'] == cid]
        grid = [(self.shop_tex(i['id']), i['name'], (lambda x=i['id']: self.shop_item(x)), col, self._shop_tag(i['id'])) for i in items]
        self.ui.show(name, f"{note}  You have {self.save['points']:,} points.", grid=grid, accent=(1.0, 0.72, 0.5), kind='shop', page=page)
        self._set_mouse(False); self.ui.hud_visible(False)

    def shop_item(self, iid):
        from . import store
        it = store.ITEM[iid]
        cat = store.CAT[it['cat']]
        own, eq = store.owned(self.save, iid), store.equipped(self.save, iid)
        price = 'Free' if it['price'] == 0 else f"{it['price']:,} points"
        chips = [(cat[1], cat[3]), (price, (1.0, 0.82, 0.4))]
        if eq:
            chips.append(('You are using it', (0.5, 0.95, 0.6)))
        elif own:
            chips.append(('Yours', (0.5, 0.95, 0.6)))
        body = it['blurb']
        tips = {'ships': 'Change ships any time at the console in your hangar, at the back of the shop.',
                'paints': 'Paint jobs work on every ship you own. Pick one here or in the hangar.',
                'trails': 'You will see it every time you fire the engine.',
                'cabin': 'It appears in your cabin on Hearth as soon as you buy it.',
                'moods': 'It changes the string lights and the chandelier in your cabin.',
                'keepsakes': 'It goes in the collection case in your cabin.'}
        body += '\n\n' + tips[it['cat']]
        btns = []
        if not own:
            short = it['price'] - self.save['points']
            if short > 0:
                body += f"\n\nYou need {short:,} more points. Clear the mini-games in the big buildings and finish quests to earn more."
                btns.append((f"Buy  {it['price']:,} points", lambda: self.ui.toast(f"You need {short:,} more points for the {it['name']}.")))
            else:
                btns.append((f"Buy  {it['price']:,} points", lambda: self.shop_buy(iid), True))
        elif it['cat'] in store.EQUIP_KEY and not eq:
            btns.append(('Use it', lambda: self.shop_equip(iid), True))
        btns.append((f'Back to {cat[1]}', lambda: self.shop_cat(it['cat'])))
        self._panel(it['name'], 'Astra says: "' + random.choice(['Ooh, good eye.', 'One of my favourites.', 'Polished it this morning.', 'That one sparkles, doesn\'t it?']) + '"',
                    body=body, image=self.shop_tex(iid), buttons=btns, accent=(1.0, 0.72, 0.5), chips=chips, kind='shop')

    def shop_buy(self, iid):
        from . import store
        it = store.ITEM[iid]
        if store.owned(self.save, iid) or self.save['points'] < it['price']:
            return
        self.save['points'] -= it['price']; self.save['items'].append(iid); self.save.write(); self._refresh_hud()
        where = {'cabin': ' It is in your cabin on Hearth now.', 'keepsakes': ' It is in your collection case now.'}.get(it['cat'], '')
        self.ui.toast(f"You bought the {it['name']}!{where}", 3.5)
        if it['cat'] in store.EQUIP_KEY:
            self.shop_equip(iid, quiet=True)
        self.shop_item(iid)

    def shop_equip(self, iid, quiet=False, reopen=True):
        from . import store
        it = store.ITEM[iid]
        key = store.EQUIP_KEY.get(it['cat'])
        if not key or not store.owned(self.save, iid):
            return
        self.save[key] = it['ref']; self.save.write()
        if key in ('ship', 'paint', 'trail'):
            self.apply_ship()
            hall = self.halls.get('shop')
            if hall is not None and getattr(hall, 'hangar_node', None) is not None and self.inside is hall:
                hall.make_hangar_ship()
        if not quiet:
            self.ui.toast(f"Now using: {it['name']}" + (' (see it in your cabin)' if key == 'mood' else ''), 2.5)
            if reopen:
                self.shop_item(iid)

    def hangar_panel(self, tab='ships'):
        from . import store, ships
        cid = {'ships': 'ships', 'paints': 'paints', 'trails': 'trails'}[tab]
        col = store.CAT[cid][3]
        items = [i for i in store.ITEMS if i['cat'] == cid and store.owned(self.save, i['id'])]

        def pick(iid):
            self.shop_equip(iid, quiet=True)
            self.hangar_panel(tab)
        grid = [(self.shop_tex(i['id']), i['name'], (lambda x=i['id']: pick(x)), col, 'Using it' if store.equipped(self.save, i['id']) else 'Press to use') for i in items]
        s, p, t = self.save.get('ship', 'acorn'), self.save.get('paint', 'factory'), self.save.get('trail', 'classic')
        sub = f"Flying the {ships.DESIGN[s][1]} with {ships.PAINT[p][1].lower()} paint and a {ships.TRAIL[t][1].lower()} flame."
        n_more = len([i for i in store.ITEMS if i['cat'] == cid]) - len(items)
        btns = [('Ships', lambda: self.hangar_panel('ships'), tab == 'ships'), ('Paint jobs', lambda: self.hangar_panel('paints'), tab == 'paints'),
                ('Engine trails', lambda: self.hangar_panel('trails'), tab == 'trails')]
        if n_more:
            btns.append((f'Shop for {n_more} more', lambda: self.shop_cat(cid)))
        self._panel('Your hangar', sub, grid=grid, buttons=btns, accent=(1.0, 0.72, 0.5), kind='shop')

    def stall(self, sid):
        name, note = next((s[1], s[2]) for s in SHOP_STALLS if s[0] == sid)
        rows = []
        for iid, iname, pts, st, frm in SHOP_ITEMS:
            if st != sid:
                continue
            owned = iid in self.save['items']
            rows.append((iname, f"{pts:,} points  ·  from {GAME[frm]['title']}", 'In your cabin' if owned else f'Buy  {pts:,}',
                         (lambda i=iid, pp=pts, nm=iname: self.buy_item(i, pp, nm, sid)), (not owned) and self.save['points'] >= pts))
        self._panel(name, f"{note}  You have {self.save['points']:,} points. Points are earned, never bought.", rows=rows, kind='shop')

    def buy_item(self, iid, pts, name, sid):
        if self.save['points'] < pts or iid in self.save['items']:
            return
        self.save['points'] -= pts; self.save['items'].append(iid); self.save.write(); self._refresh_hud()
        self.ui.toast(f'{name} is now in your cabin on Hearth'); self.stall(sid)

    def room(self):
        from . import store
        items = [store.ITEM[i]['name'] for i in self.save['items'] if i in store.ITEM]
        games = [GAME[i]['title'] for i in self.save['owned']]
        hour = time.localtime().tm_hour
        body = (('Night outside: the stove is warm and the cat is asleep.' if hour < 7 or hour >= 19 else 'Daylight through the window, a cat asleep on the rug.')
                + f"\n\nOn the shelf: {', '.join(games) if games else 'nothing yet. Games you get go here.'}"
                + f"\n\nAround the cabin: {', '.join(items) if items else 'nothing yet. Things from the Star Shop on Bazaar go here.'}")
        self._panel('My cabin', 'Your cozy room. Day and night follow your clock.', body=body, kind='home')

    def library(self):
        games = [next(x for x in GAMES if x[0] == i) for i in self.save['owned']]
        self._panel('Library', 'Your games. Open one to play it.', body='' if games else 'No games yet. Fly to a genre planet and pick one up.',
                    grid=self._grid(games) if games else None, kind='home')

    def profile(self):
        pts = self.save['points']; t = self.tier()
        nxt = next(((n, a) for n, a in TIERS if a > pts), None)
        prog = dict(swipe5=self.save['swipes'], visit4=len(self.save['visited']), firstgame=len(self.save['owned']), firstitem=len(self.save['items']))
        rows = []
        for qid, text, qp, goal in QUESTS:
            done, claimed = prog[qid] >= goal, qid in self.save['claimed']
            rows.append((text, f'{min(prog[qid], goal)} / {goal}   ·   +{qp} points', 'Claimed' if claimed else 'Claim', (lambda q=qid, n=qp, tx=text: self.claim(q, n, tx)), done and not claimed))
        sub = f"{t} supporter  ·  {pts:,} points" + (f"  ·  {nxt[1] - pts:,} to {nxt[0]}" if nxt else '')
        from . import boards
        d = self.profile_data()
        self._panel('By the campfire', 'Quests and your rank', rows=rows, kind='fire', footer=boards.rank_strip(ROOT, d['tier'], d['points'], d['next']))

    def quest_rows(self):
        prog = dict(swipe5=self.save['swipes'], visit4=len(self.save['visited']), firstgame=len(self.save['owned']), firstitem=len(self.save['items']))
        return [(text, prog[qid], goal, qp, prog[qid] >= goal, qid in self.save['claimed']) for qid, text, qp, goal in QUESTS]

    def profile_data(self):
        pts = self.save['points']; t = self.tier()
        cur = next(a for n, a in TIERS if n == t)
        nxt = next(((n, a - pts, a - cur) for n, a in TIERS if a > pts), None)
        stats = [('Games owned', len(self.save['owned'])), ('Wishlist', len(self.save['wish'])),
                 ('Worlds visited', len(self.save['visited'])), ('Shop items', len(self.save['items']))]
        return dict(tier=t, points=pts, next=nxt, stats=stats, quests=self.quest_rows())

    def claim(self, qid, n, text):
        self.save['claimed'].append(qid); self.add_points(n, text); self.profile()

    def telescope(self):
        taste = self.save['taste']
        lines = '\n'.join(f"{GENRES[g][0]:<12} {'#' * max(0, int(v * 2))}{'' if v > 0 else '-'}" for g, v in sorted(taste.items(), key=lambda x: -x[1])) or 'Swipe a few games in Game Match first.'
        ranked = [g for g, v in sorted(taste.items(), key=lambda x: -x[1]) if v > 0]
        recs = [g for g in GAMES if g[3] in ranked and g[0] not in self.save['owned'] and g[0] not in self.save['passed']]
        recs.sort(key=lambda g: (ranked.index(g[3]), -g[5]))
        last = self.save['last_liked']
        if recs:
            sub = f"Because you liked {GAME[last]['title']}" if last else 'Picked from your taste'
            self.open_showcase('telescope', recs[:10], 'Taste Telescope', sub)
        else:
            top = sorted(GAMES, key=lambda g: -g[5])[:8]
            self.open_showcase('telescope', top, 'Taste Telescope', 'The brightest stars right now. Swipe in Game Match and it learns your taste.')

    def open_map(self):
        if self.mode in ('auto', 'title'):
            return
        rows = []
        cur = self.world.planet_at(self.ship.getPos())
        for p in self.world.planets:
            here = cur is p and self.ship_landed
            rows.append((f"{p.d['name']}  ·  {p.d['title']}", p.d['blurb'], 'You are here' if here else 'Fly there', (lambda pid=p.id: self.travel(pid)), not here))
        self._panel('Star map', 'Pick a planet and the ship flies you there.', rows=rows, wide=True, kind='map')

    HELP = [
        ('On foot', 'WASD walk  ·  Shift run  ·  Space jump, hold it in the air for the jetpack  ·  E use what you look at  ·  F board your ship when you stand next to it'),
        ('In the ship', 'Mouse steer  ·  W / S thrust  ·  A / D slide  ·  Space / Ctrl up and down  ·  Q / E roll  ·  Shift boost  ·  mouse wheel sets a cruise speed  ·  X brake  ·  V flight assist on or off. Fly into a planet\'s air and the ship lands itself at the village (any flight key lets you fly yourself). Space or W takes off again, F steps out.'),
        ('Getting around', 'Aim at a planet and press R to lock it: a gold arrow shows the way, J flies you there (any flight key takes over again). B opens the galaxy map, Tab the star list. The solar system has an edge that gently turns you back. Twelve Starlights drift in open space: fly through one to collect it.'),
        ('Places', 'Hearth is home: your cabin and the campfire quests. Lumen is Discovery. Bazaar has the Star Shop and your hangar. On the six genre planets, walk into the big building and you are in its city: hidden games, people to talk to, things to collect, a genre game, and a house on the square with a game of its own.'),
        ('Keys anywhere', 'Esc pause and settings  ·  L journal and achievements  ·  H this page  ·  M mute  ·  - / + volume  ·  N next track  ·  G look at a game tip  ·  F9 quick graphics  ·  F11 full screen'),
    ]

    def open_help(self):
        self._panel('How to play', 'IndieVerse is a little solar system. Every planet is part of the store.', body=self.HELP, wide=True,
                    buttons=[('Galaxy map', self._on_b), ('Star map', self.open_map, False), ('Planet films', self.films_panel, False), ('Music', self.music_panel, False), ('Quit game', self.userExit, False)])

    # ---------------- Discovery stages, the comet and the cabin ----------------
    def _wait_dark(self, ready, then):
        """the veil is dark and what lies behind it is not finished: let it be finished frame by frame, with a small sign that the game is at work"""
        self._hide_world(True)                        # nothing to see: all the time goes into the work
        t0 = time.time(); self.mode = 'veil'          # nobody walks, flies or opens another door meanwhile
        if not hasattr(self, 'veil_word'):
            # a child of the veil, so that it is drawn after it (inside the gui-popup bin only the order in the tree counts)
            self.veil_word = OnscreenText('', parent=self.veil, pos=(0, -0.02), scale=0.05, fg=(0.95, 0.88, 0.74, 1), font=self.font, mayChange=True)
        NodePath.setScale(self.veil_word, self.aspect2d.getScale())      # the veil's own space is stretched to the window

        def look_again(task):
            try:
                done = ready()
            except Exception:                 # the door itself builds it, the old way
                import traceback
                traceback.print_exc(); done = True
            s = time.time() - t0
            if not done:
                self.veil_word.setText('Opening the door' + '.' * (1 + int(s * 2) % 3) if s > 0.5 else '')
                return task.cont
            self.veil_word.setText(''); self.ui.close()
            if s > 0.05:
                print('waited behind the veil', round(s, 2), 's')
            then()
            return task.done
        self.taskMgr.add(look_again, 'veil-wait')

    def fade(self, fn, col=(0.03, 0.02, 0.06), t=0.3, ready=None):
        """a dark veil comes, fn() happens behind it, the veil goes. ready(): asked every frame while it is dark, until it says True"""
        if not hasattr(self, 'veil'):
            self.veil = DirectFrame(parent=self.render2d, frameColor=(1, 1, 1, 1), frameSize=(-1, 1, -1, 1)); self.veil.setBin('gui-popup', 60)
            self.veil.setTransparency(TransparencyAttrib.M_alpha)
        self._veil_mine(None)
        self.veil['frameColor'] = (col[0], col[1], col[2], 1)
        self.veil.show(); self.veil.setColorScale(1, 1, 1, 0)

        def dark():
            self._veil_mine(out); self.veil.show(); self.veil.setColorScale(1, 1, 1, 1)
            out.start() if ready is None else self._wait_dark(ready, out.start)
        out = Sequence(Func(fn), Wait(0.1), LerpColorScaleInterval(self.veil, t * 1.8, (1, 1, 1, 0), blendType='easeInOut'), Func(self.veil.hide))
        Sequence(LerpColorScaleInterval(self.veil, t, (1, 1, 1, 1), blendType='easeInOut'), Func(dark)).start()

    def _veil_mine(self, out):
        """a new veil begins: an older one that is still clearing must not take it away (a door right after a teleport)"""
        old = getattr(self, '_veil_out', None)
        if old is not None and old is not out and old.isPlaying():
            old.finish()
        self._veil_out = out if out is not None else old

    def flash_screen(self, col, t=0.5):
        """a gentle glow over the whole view that swells and goes; weak and slow on purpose, so nothing flashes"""
        if not hasattr(self, 'flash'):
            self.flash = DirectFrame(parent=self.render2d, frameColor=(1, 1, 1, 1), frameSize=(-1, 1, -1, 1)); self.flash.setBin('gui-popup', 50)
            self.flash.setTransparency(TransparencyAttrib.M_alpha)
        self.flash.show(); self.flash.setColorScale(col[0], col[1], col[2], 0)
        Sequence(LerpColorScaleInterval(self.flash, max(0.45, t), (col[0], col[1], col[2], 0.16), blendType='easeInOut'),
                 LerpColorScaleInterval(self.flash, 1.2, (col[0], col[1], col[2], 0), blendType='easeInOut'), Func(self.flash.hide)).start()

    def _get_stage(self, key):
        if key not in self.stages:
            self.stages[key] = stages.MatchArena(self) if key == 'match' else stages.Showcase(self, key)
            if not self.simple:
                look.mark_unlit(self.stages[key].root)
        return self.stages[key]

    def _hide_world(self, hide):
        for n in (self.world.root, self.ship):
            n.hide() if hide else n.show()
        if self.shadows:
            self.shadows.set_active(False)

    def open_stage(self, key, setup=None):
        if self.mode != 'foot':
            return
        self.ui.close()

        def go():
            st = self._get_stage(key)
            if setup:
                setup(st)
            self._hide_world(True); self.world.sky.hide()
            self.stage = st; self.mode = 'stage'
            st.enter()
            self.ui.prompt.setText(''); self.ui.hints.setText(st.hints)
        self.fade(go)

    def open_showcase(self, key, games, title, sub):
        self.open_stage(key, lambda st: st.open(games, title, sub))

    def _leave_now(self):
        if self.mode == 'stage' and self.stage:
            self.stage.leave(); self.stage = None
            self._hide_world(False); self.world.sky.show()
            self.camera.reparentTo(self.head); self.camera.setPosHpr(0, 0, 0, 0, 0, 0)
            self.mode = 'foot'
        elif self.mode == 'home':
            self._unsaddle()
            (self.inside or self.home).leave(); self._hide_world(False); self.world.sky.show()
            self.inside = None
            self.mode = 'foot'

    def close_stage(self):
        if self.mode != 'stage':
            return
        self.ui.close()
        self.fade(self._leave_now)

    def start_match(self):
        self.open_stage('match')

    def end_match(self):
        self.close_stage()

    def swipe(self, d):
        st = self.stage
        if self.mode != 'stage' or not isinstance(st, stages.MatchArena) or st.busy or not st.cur:
            return
        g = GAME[st.cur]; like = d > 0
        self.save['seen'].append(g['id']); self.save['swipes'] += 1
        self.save['taste'][g['genre']] = max(-3, self.save['taste'].get(g['genre'], 0) + (1 if like else -0.5))
        if like:
            if g['id'] not in self.save['wish']:
                self.save['wish'].append(g['id'])
            self.save['last_liked'] = g['id']
        else:
            self.save['passed'].append(g['id'])
        self.save.write()
        self.ui.toast(f"{g['title']} added to your wishlist!" if like else 'Not for me', 1.2)
        if self.save['swipes'] == 5:
            self.ui.toast('Quest done: swipe 5 games. Claim it at the campfire on Hearth.', 3)
        st.slice(d)

    def mystery_comet(self):
        if self.comet and not self.comet.root.isEmpty() and getattr(self.comet, 'busy', True) and time.time() - self.comet_t < 4:
            return
        pool = devgames.MINE + [g for g in GAMES if g[0] not in self.save['owned']] or GAMES
        gid = random.choice(pool)[0]
        self.comet_t = time.time()

        def brought(task=None):
            if self.ui.modal is not None:             # paused in the meantime: the card waits for the player to come back
                self.taskMgr.doMethodLater(0.3, brought, 'comet-card')
            else:
                self.game_panel(gid, 'The mystery comet brought you this one.')
        self.comet = stages.Comet(self, gid, brought)

    # ---------------- the cabin ----------------
    def enter_home(self):
        if self.mode != 'foot':
            return
        self.ui.close()
        if not self.home:
            self.home = Home(self)

        def go():
            self.home_return = (self.body.getPos(self.render), self.body.getQuat(self.render))
            self._hide_world(True)
            self.home.enter()
            self.inside = self.home
            if not self.simple:
                look.mark_unlit(self.home.root)
            self.mode = 'home'; self.vel = Vec3(0)
            self.body.setQuat(self.render, Quat()); self.body.setPos(HOME_POS + Vec3(HOME_SPAWN[0], HOME_SPAWN[1], EYE)); self.body.setH(25)
            self.pitch = -4; self.head.setP(-4)
            self.camera.reparentTo(self.head); self.camera.setPosHpr(0, 0, 0, 0, 0, 0)
            self.ui.toast('Home sweet home. Walk around, the cat is asleep by the fire.', 3.5)
        self.fade(go, (0.05, 0.03, 0.02), ready=lambda: self.home.come(0.05))

    def _tidy(self):
        """give the memory of unloaded halls and cities back. Python alone does this too rarely, so they piled up. Called
        behind the dark veil of a door, because it takes a moment"""
        if getattr(self, '_untidy', False):
            self._untidy = False; gc.collect()

    def enter_hall(self, genre, part=None):
        """go into a hall; part names a department of the Star Shop, when you come in through its own small shop"""
        if self.mode != 'foot':
            return
        self.hall_part = part
        self.ui.close()
        hall = self._hall(genre)

        def go():
            self.hall_from = self.planet
            self._hide_world(True); self.world.sky.hide()
            hall.enter(); self._tidy()
            self.inside = hall
            if not self.simple:
                look.mark_unlit(hall.root)
            self.mode = 'home'; self.vel = Vec3(0)
            if hall.city is not None:
                hall.arrive()
                if self.minimap is not None:
                    self.minimap._htx(hall, 'city', 512, True)         # painted while it is still dark
            else:
                self._stand_in(hall, part)
                self.ui.toast('The Star Shop. Talk to Astra at the counter. Your hangar is through the doors at the back.', 5)
            self.pitch = 2; self.head.setP(2)
            self.camera.reparentTo(self.head); self.camera.setPosHpr(0, 0, 0, 0, 0, 0)
            if genre not in self.save['visited_halls']:
                self.save['visited_halls'] = self.save['visited_halls'] + [genre]; self.save.write()
        self.fade(go, tuple(c * 0.15 for c in GENRE_COL[genre]), ready=lambda: hall.come(0.05))

    def _stand_in(self, hall, part=None):
        """at the door of a room, looking in"""
        self.body.setQuat(self.render, Quat()); x, y, h = getattr(hall, 'PARTS', {}).get(part, (HALL_SPAWN[0], HALL_SPAWN[1], 0))
        self.body.setPos(HALL_POS + Vec3(x, y, EYE)); self.body.setH(h); self.vel = Vec3(0); self.vz = 0.0

    def enter_room(self):
        """from the street of a city into the house with the mini-game"""
        hall = self.inside
        if self.mode != 'home' or getattr(hall, 'city', None) is None:
            return
        from .cityrooms import GAME_OF
        self.ui.close(); room = hall.the_room(); self._go_in(hall, room, 'tea', lambda: f'{room.name}. Find the {GAME_OF[room.genre]} board to play.')

    def enter_place(self, key):
        """from the street of a grown city into one of its places"""
        hall = self.inside
        if self.mode == 'home' and getattr(hall, 'city', None) is not None and hall.city.big is not None:
            self.ui.close(); room = hall.the_place(key); self._go_in(hall, room, key, lambda: f'{room.name}  ·  {room.sub}')

    def _go_in(self, hall, room, key, words):
        big = hall.city.big; room.way = None

        def go():
            hall.leave(); room.enter(); self.inside = room; self.mode = 'home'
            if hasattr(room, 'key'):
                self.sfx('shopbell', 0.3)
            if not self.simple:
                look.mark_unlit(room.root)
            self._stand_in(room, 'door'); self.pitch = 2; self.head.setP(2); self.ui.toast(words(), 4.5)
            if big is not None and key not in self.save.d.setdefault('been_in', []):
                self.save.d['been_in'].append(key); self.save.write()
        self.fade(go, tuple(c * 0.15 for c in room.col), ready=lambda: room.come(0.05))

    def _leave_room(self):
        """back to the street, in front of the house"""
        room = self.inside; hall = room.outer

        def go():
            room.leave(); hall.root.show(); self.inside = hall; self.mode = 'home'; hall.travel_to(*(room.outside() if hasattr(room, 'outside') else hall.door.outside())); self.pitch = 2; self.head.setP(2)
        self.fade(go, tuple(c * 0.15 for c in room.col))

    def _hall(self, genre):
        """the hall of this kind; makes it, and frees the ones you have not visited lately"""
        if genre not in self.halls:
            if genre == 'shop':
                from .shophall import ShopHall
                self.halls[genre] = ShopHall(self)
            else:
                self.halls[genre] = Hall(self, genre)
        hall = self.halls[genre]
        # keep only the two most recent halls (and their cities) in memory; older ones are rebuilt when visited again
        lru = self.__dict__.setdefault('hall_lru', [])
        if genre in lru:
            lru.remove(genre)
        lru.append(genre)
        for old in lru[:-2]:
            h = self.halls.get(old)
            if h is not None and h is not self.inside and hasattr(h, 'unload'):
                h.unload(); self._untidy = True
                print('hall unloaded', old)
        del lru[:-2]
        return hall

    # seconds of building per frame while you walk on a planet, and how long you must have been walking there first
    AHEAD_SLICE, AHEAD_WAIT = 0.005, 1.0

    def _paint_ahead(self):
        """right after the start, paint the big map and the logo ring a little every frame, so B and Esc open at once"""
        a = getattr(self, '_art', None)
        if a is False or self.minimap is None or self.AHEAD_WAIT > 1e6 or self.mode == 'veil':       # behind a door's veil the helpers belong to the room
            return False
        if a is None:
            from .ahead import Ahead
            from .titlescreen import _ring_tex
            wide = self.getAspectRatio() - 0.06
            sizes = [(min(1.42, wide), 0.86), (min(1.22, wide), 0.7), (min(1.42, wide), 0.8), (min(1.42, wide), 0.7)]       # grids, a game's page, lists, help
            a = self._art = Ahead(lambda: ([self.ui.skin.panel(*z) for z in sizes], getattr(self.ui.skin, 'ahead', lambda: None)(), self.minimap._paint_big(), _ring_tex(False), _ring_tex(True)))
        try:
            if a.step(self.AHEAD_SLICE):
                self._art = False
        except Exception:
            self._art = False               # the map paints itself when it is opened
            import traceback
            traceback.print_exc()
        return True

    def _build_ahead(self, dt):
        """while you walk on a planet or fly down to it, build its hall a little every frame, so its door opens without a stop. True while there is work"""
        if self.inside is not None or self.mode not in ('foot', 'ship', 'auto'):
            p = None
        else:
            p = self.planet if self.mode == 'foot' else self.auto['target'] if self.mode == 'auto' and self.auto else self.world.planet_at(self.ship.getPos(self.render))
        key = 'home' if self.mode == 'title' or getattr(p, 'id', '') == 'hearth' else getattr(p, 'hall_key', None)       # Hearth's building is your cabin; the menu is a good time for it too
        if key != getattr(self, '_ahead_key', None):
            self._ahead_key, self._ahead_t = key, 0.0
        if key is None:
            return False
        self._ahead_t += dt
        if self._ahead_t < self.AHEAD_WAIT:
            return False
        if key == 'home':
            return self._home_ahead()
        hall = self._hall(key)
        if hall.ahead is None or (hall.ahead.done and not hall.fresh):
            hall.prebuild()
        a = hall.ahead
        if not a.done:
            try:
                if a.step(self.AHEAD_SLICE):
                    if not self.simple:
                        look.mark_unlit(hall.root)
                    print('hall', key, 'built ahead', round(a.spent, 2), 's (building', round(a.inside, 2), 's) in', a.slices, 'slices, longest', round(a.longest * 1000), 'ms')
            except Exception:
                hall.ahead = None; self.AHEAD_WAIT = 1e9       # never spoil the walk: the door builds it the old way
                import traceback
                traceback.print_exc()
            return True
        return False

    def _home_ahead(self):
        """a little work on the cabin, so its door opens at once. True while there is more"""
        if not self.home:
            self.home = Home(self)
        h = self.home
        if h.ready():
            return False
        h.prebuild(); w = h.work
        try:
            if w.step(self.AHEAD_SLICE):
                print('cabin built ahead', round(w.inside, 2), 's in', w.slices, 'slices, longest', round(w.longest * 1000), 'ms')
        except Exception:
            h.work = None; self.AHEAD_WAIT = 1e9
            import traceback
            traceback.print_exc()
        return True

    def _hall_exit_spot(self, p):
        """a clear patch of ground in front of the hall door, away from the game kiosks, so you
        step out with room to look around (the door is close to some kiosks on small planets)"""
        door = next((it.pos for it in p.interactables if it.action and it.action[0] == 'hall'), p.hall_door[0])
        up = door - p.center; up.normalize()
        out = p.hall_door[0] - door; out -= up * out.dot(up)
        if out.length() < 1e-3:
            out = p.pad_point - door; out -= up * out.dot(up)
        out.normalize(); side = up.cross(out); side.normalize()
        others = [it.pos for it in p.interactables if not (it.action and it.action[0] == 'hall')] + [self.ship.getPos()] * 2
        best, score = p.hall_door[0], -1e9
        for r in (3.6, 4.4, 5.2):
            for a in range(-40, 41, 10):
                ar = math.radians(a)
                c = door + (out * math.cos(ar) + side * math.sin(ar)) * r
                dmin = min([(c - o).length() for o in others] + [6.0])
                s = dmin - abs(a) * 0.01 - r * 0.15
                if s > score:
                    best, score = c, s
        return best

    def leave_hall(self):
        if self.mode != 'home' or self.inside is self.home or self.inside is None:
            return
        if getattr(self.inside, 'outer', None) is not None:
            return self._leave_room()
        genre = self.inside.genre

        def go():
            self._leave_now(); self._tidy()
            p = next(x for x in self.world.planets if getattr(x, 'hall_key', None) == genre)
            front = next((it.pos for it in p.interactables if it.action == ('shopfront', getattr(self, 'hall_part', None))), None)
            if front is not None:                 # out through the small shop you came in by
                door = front; to = p.pad_point - front; to.normalize(); pos = front + to * 2.6
            else:
                pos = self._hall_exit_spot(p)
                door = next((it.pos for it in p.interactables if it.action and it.action[0] == 'hall'), p.hall_door[0])
            up = pos - p.center; up.normalize()
            self.body.setPos(p.surface(np.array([up.x, up.y, up.z])) + up * EYE)
            self._orient(self.body, up, door)    # turn round to see the building you just came out of
            self.pitch = 14; self.head.setP(14); self.vel = Vec3(0)
            self.planet = p
            self.ui.toast('Back outside. Press E at the door to go in again.', 2.5)
        self.fade(go, tuple(c * 0.15 for c in GENRE_COL[genre]))

    def leave_home(self):
        if self.mode != 'home':
            return
        if self.inside is not self.home:
            return self.leave_hall()

        def go():
            self._leave_now()
            p = self.world.by_id['hearth']
            cab = next((it for it in p.interactables if it.action == ('room',)), None)
            if cab is not None:
                to = p.pad_point - cab.pos; to.normalize()
                d = (cab.pos + to * 2.6) - p.center; d.normalize()
                self.body.setPos(p.surface(np.array([d.x, d.y, d.z])) + d * EYE)
                self._orient(self.body, d, p.pad_point)
            else:
                pos, q = self.home_return
                self.body.setQuat(self.render, q); self.body.setPos(self.render, pos)
            self.pitch = 0; self.head.setP(0); self.vel = Vec3(0)
            self.planet = p
        self.fade(go, (0.05, 0.03, 0.02))

    # ---------------- music: original pieces for the cabin and for space ----------------
    MUSIC_EXT = ('.ogg', '.mp3', '.wav', '.flac', '.m4a')
    ZONE_KEY = {'cabin': 'music_track', 'space': 'space_track'}

    def _zone(self):
        if self.mode == 'intro' and self.intro is not None:
            return self.intro.zone
        if self.mode == 'home' and self.inside is not None and self.inside is not self.home:
            return self.inside.genre
        return 'cabin' if self.mode == 'home' else 'space'

    def _tkey(self, zone):
        key = self.ZONE_KEY.get(zone, f'{zone}_track')
        self.save.d.setdefault(key, 0)
        return key

    def playlist(self, zone=None):
        """the original IndieVerse pieces for that place, then any songs the player drops in a music folder"""
        zone = zone or self._zone()
        # the folders are read from disk at most every few seconds (the music watcher asks twice a second,
        # and reading folders that often can make the game stutter on a slow or synced disk)
        cache = self.__dict__.setdefault('_pl_cache', {})
        hit = cache.get(zone)
        now = time.time()
        if hit is not None and now - hit[0] < 4.0:
            return list(hit[1])
        out = []
        for d, own in ((ROOT / 'assets' / 'music' / zone, False), (ROOT / 'music', True), (Path.home() / '.cozyrings' / 'music', True)):
            try:
                out += [(p, own) for p in sorted(d.iterdir()) if p.is_file() and p.suffix.lower() in self.MUSIC_EXT]
            except OSError:
                pass
        cache[zone] = (now, out)
        return list(out)

    @staticmethod
    def _track_name(p):
        n = p.stem
        return n[3:] if len(n) > 3 and n[:2].isdigit() and n[2] == ' ' else n

    def _current(self, zone=None):
        zone = zone or self._zone()
        pl = self.playlist(zone)
        if not pl:
            return None
        return pl[self.save[self._tkey(zone)] % len(pl)][0]

    def _fade(self, snd, a, b, t, stop=False, name='a'):
        tn = f'music-fade-{name}'
        self.taskMgr.remove(tn)

        def step(task):
            k = min(1.0, task.time / t)
            snd.setVolume(a + (b - a) * k)
            if k >= 1.0:
                if stop:
                    snd.stop()
                return task.done
            return task.cont
        self.taskMgr.add(step, tn)

    def _music_watch(self, task):
        """keeps the right music playing for where the player is, crossfading between cabin and space"""
        want = self._zone() if self.save['music_on'] else None
        f = self._current(want) if want else None
        cur = self.songs.get('now')
        if cur is None and f is None:
            return task.again
        if cur is not None and cur[0] == f:
            return task.again
        self._switch_to(f, want)
        return task.again

    def _switch_to(self, f, zone, announce=True):
        old = self.songs.pop('now', None)
        if old is not None:
            self._fade(old[1], old[1].getVolume(), 0.0, 2.5, stop=True, name='out')
        if f is None:
            self.music_zone = None; self._music_hud(); return
        try:
            snd = self.loader.loadMusic(Filename.fromOsSpecific(str(f)))
            if snd is None:
                return
            snd.setLoop(True); snd.setVolume(0.0); snd.play()
            self.songs['now'] = (f, snd)
            self._fade(snd, 0.0, self.save['music_vol'], 3.0, name='in')
            self.music_zone = zone
            if announce and self.mode not in ('title', 'intro'):
                self.ui.toast(f'Now playing: {self._track_name(f)}', 3)
        except Exception as e:
            print('music:', e)
        self._music_hud(flash=True)

    def start_music(self, announce=True):
        self._switch_to(self._current() if self.save['music_on'] else None, self._zone(), announce)

    def stop_music(self):
        self._switch_to(None, None)

    def music_mute(self):
        self.save['music_on'] = not self.save['music_on']; self.save.write()
        if self.save['music_on']:
            self.start_music(False); self.ui.toast('Music on', 1.5)
        else:
            self.stop_music(); self.ui.toast('Music muted', 1.5)
        self._music_hud(flash=True)

    def music_volume(self, d):
        v = round(max(0.0, min(1.0, self.save['music_vol'] + d)), 2)
        self.save['music_vol'] = v; self.save.write()
        cur = self.songs.get('now')
        if cur is not None:
            self.taskMgr.remove('music-fade-in'); cur[1].setVolume(v)
        self.ui.toast(f'Volume {int(v * 100)}%', 1.2)
        self._music_hud(flash=True)

    def music_next(self, d=1, idx=None):
        zone = self._zone(); key = self._tkey(zone)
        pl = self.playlist(zone)
        if not pl:
            return
        self.save[key] = (self.save[key] + d) % len(pl) if idx is None else idx
        self.save['music_on'] = True; self.save.write()
        self.start_music()

    def _music_hud(self, flash=False):
        if not hasattr(self, 'music_hud'):
            self.music_hud = DirectFrame(parent=self.a2dBottomRight, frameColor=(0, 0, 0, 0), frameSize=(-0.1, 0, 0, 0.1), pos=(-0.06, 0, 0.07))
            self.music_hud_t = ui_mod.KeyHints(self.ui, self.music_hud, (0, 0), right=True)
        f = self._current()
        name = self._track_name(f) if f else 'No music'
        state = 'muted' if not self.save['music_on'] else f"vol {int(self.save['music_vol'] * 100)}%"
        self.music_hud_t.setText(f"{name}  ·  {state}   M mute   -/+ volume   N next")
        self.taskMgr.remove('music-hud-hide')
        if self.mode in ('title', 'intro'):
            self.music_hud.hide()
        elif self.mode == 'home':
            self.music_hud.show()
        elif flash:
            # outside the cabin the bar only shows for a moment after a change, so it never covers the view
            self.music_hud.show()
            self.taskMgr.doMethodLater(5.0, lambda t: self.music_hud.hide() if self.mode != 'home' else None, 'music-hud-hide')
        else:
            self.music_hud.hide()

    def toggle_music(self):
        self.music_panel()

    def music_panel(self):
        zone = self._zone()
        pl = self.playlist(zone)
        cur = self.save[self._tkey(zone)] % len(pl) if pl else -1
        hall = CITY_NAMES.get(zone) or HALLS.get(zone, (None,))[0]
        what = ('Original IndieVerse music, made for the cabin' if zone == 'cabin' else
                f'Original IndieVerse music, made for {hall}' if hall else 'Original IndieVerse space music, for flying and exploring')
        rows = []
        for i, (p, own) in enumerate(pl):
            playing = i == cur and self.save['music_on']
            rows.append((self._track_name(p), 'Your song' if own else what,
                         'Playing' if playing else 'Play', (lambda k=i: (self.music_next(0, k), self.music_panel())), not playing))
        vol = int(self.save['music_vol'] * 100)
        place = 'In the cabin' if zone == 'cabin' else (f'In {hall}' if hall else 'Out in space')
        sub = f"{place}  ·  volume {vol}%{'  ·  muted' if not self.save['music_on'] else ''}"
        btns = [('Unmute' if not self.save['music_on'] else 'Mute', lambda: (self.music_mute(), self.music_panel())),
                ('Volume  -', lambda: (self.music_volume(-0.1), self.music_panel()), False),
                ('Volume  +', lambda: (self.music_volume(0.1), self.music_panel()), False),
                ('Next track', lambda: (self.music_next(1), self.music_panel()), False)]
        self._panel('Cabin music' if zone == 'cabin' else (f'{hall} music' if hall else 'Space music'), sub, rows=rows, buttons=btns,
                    kind='home' if zone == 'cabin' else 'map', accent=GENRE_COL[zone] if hall else None,
                    wide=True, animate=not self.ui.open)

    def _on_m(self):
        if self.mode == 'title' or self.ui.open:
            return
        self.music_mute()

    def _music_key(self, kind):
        if self.mode == 'title' or self.ui.open:
            return
        if kind == 'up':
            self.music_volume(0.1)
        elif kind == 'down':
            self.music_volume(-0.1)
        else:
            self.music_next(1)

    def _home(self, dt, mdx, mdy):
        k = self.keys.get
        self.body.setH(self.body, -mdx * 0.12)
        self.pitch = max(-85, min(85, self.pitch - mdy * 0.12)); self.head.setP(self.pitch)
        q = self.body.getQuat(self.render)
        fwd, right = q.getForward(), q.getRight()
        fwd.z = 0; right.z = 0
        ix = (1 if k('d') else 0) - (1 if k('a') else 0)
        iy = (1 if k('w') else 0) - (1 if k('s') else 0)
        rd = self.range(); riding = rd is not None and rd.on
        if rd is None:
            self._unsaddle()
        self._rode = rd
        sp = self.sport()
        if sp is not None and sp.move(dt, ix, iy):                       # it moves you itself: no steps, no doors
            self.focus = None; self.ui.prompt.setText(''); self.ui.hints.setText(sp.hints()); self.ui.speed.setText(''); return
        want = rd.steer(dt, ix, iy, k('shift')) if riding else fwd * iy + right * ix
        if want.length() > 0 and not riding:
            outdoor = isinstance(self.inside, Hall) and self.inside.in_city()
            want.normalize(); want *= (10.5 if k('shift') else 6.0) if outdoor else (4.5 if k('shift') else 2.8)
        self.vel += (want - self.vel) * min(1, dt * 10)
        O = self.inside.root.getPos(self.render)
        loc = self.body.getPos(self.render) - O + self.vel * dt
        if isinstance(self.inside, Hall):
            hall = self.inside
            lift = rd.lift if rd is not None else 0.0; feet = loc.z - EYE - lift
            x, y = hall.collide(loc.x, loc.y, feet)
            g = hall.ground(x, y, feet)
            vz = getattr(self, 'vz', 0.0) - 20.0 * dt
            feet += vz * dt
            grounded = feet <= g + 0.02
            self._grounded = grounded
            if grounded:
                feet = g
                spring = hall.spring_at(x, y, feet)
                if spring:
                    vz = spring; self.particles.burst(hall.root, Point3(x, y, feet + 0.6), (1.0, 0.4, 0.45), 14, 2, 0.5, 0.12, 0)
                elif k('space'):
                    vz = hall.jump
                else:
                    vz = 0.0
            wet = hall.city.big.splash(x, y, feet) if hall.city is not None and hall.city.big is not None else None
            if wet:
                self.particles.burst(hall.root, Point3(x, y, -2.7), (0.75, 0.9, 0.95), 60, 4, 0.9, 0.16, -6); self.sfx('splash', 0.6); self.ui.toast(getattr(hall.city.big.p, 'WORDS', {}).get('splash', 'Splash! You climb out on the quay, dripping.'), 2.6)
                (x, y, feet), vz = wet, 0.0; self.vel = Vec3(0)
            if feet < -30:
                feet, vz = 0.0, 0.0; x, y = HALL_SPAWN
            self.vz = vz
            if rd is not None:
                rd.sit(dt, x, y, feet, grounded)
                lift = rd.lift
            self.body.setPos(self.render, O + Vec3(x, y, feet + EYE + lift))
            if rd is not None:
                rd.follow()
        else:
            x, y = self.inside.collide(loc.x, loc.y)
            self.body.setPos(self.render, O + Vec3(x, y, EYE))
        pos = self.body.getPos(self.render)
        cam_fwd = self.camera.getQuat(self.render).getForward()
        self.focus = None; best = 1e9
        for (ip, prompt, action, r) in self.inside.items:
            wp = O + Vec3(ip)
            to = wp - pos; dd = to.length()
            if dd < r + 1.2:
                facing = cam_fwd.dot(to / max(dd, 1e-3))
                score = dd - facing * 2
                if facing > 0.25 and score < best:
                    best = score
                    from .world import Interactable
                    self.focus = Interactable(wp, prompt, action, None, r)
        self.ui.prompt.setText(f'[E]  {self.focus.prompt}' if self.focus else '')
        tips = ('WASD walk   Shift faster   Space jump   Mouse look\nE use   T teleport   B map   H help' if isinstance(self.inside, Hall)
                              else 'WASD walk   Shift faster   Mouse look\nE use   T teleport   B map   H help')
        if rd is not None:
            tips = (('WASD ride   Shift gallop   Space jump   Mouse look\nClick hold, let go to shoot   R get off   T teleport   B map' if riding else 'WASD walk   Shift faster   Space jump   Mouse look\nClick hold, let go to shoot   R whistle for your horse   E use   B map'))
        self.ui.hints.setText(tips)                                  # once: every new text is drawn anew
        self.ui.speed.setText('')


def smoothing():
    """samples per pixel in the window. Four cost about half of every picture on a small graphics card, and post.py smooths the
    edges by itself, so only Ultra asks for them (from the next start)"""
    try:
        q = json.loads(SAVE.read_text(encoding='utf-8')).get('quality')
    except Exception:
        q = None
    return 4 if q == 'ultra' else 0


def main():
    from panda3d.core import loadPrcFileData
    autotest, ms = '--autotest' in sys.argv, smoothing()
    loadPrcFileData('', '\n'.join(['garbage-collect-states-rate 0.25',          # old looks are cleared away in four pictures, not all in each
        'window-title IndieVerse',
        'win-size 1600 900' if not autotest else 'win-size ' + os.environ.get('COZY_WIN', '1280 720').replace('x', ' '),
        f'framebuffer-multisample {int(ms > 0)}', f'multisamples {ms}',
        'sync-video 1', 'audio-library-name null' if autotest else 'audio-library-name p3openal_audio', 'model-path $MAIN_DIR', 'textures-power-2 none',
    ]))
    os.chdir(ROOT)
    try:
        Game(autotest).run()
    except SystemExit:
        raise
    except BaseException:
        import traceback
        tb = traceback.format_exc()
        print(tb)
        log = Path(os.environ.get('APPDATA', str(Path.home()))) / 'IndieVerse' / 'crash.txt'
        try:
            log.parent.mkdir(parents=True, exist_ok=True); log.write_text(tb, encoding='utf-8')
        except Exception:
            pass
        if sys.platform == 'win32':
            try:
                import ctypes
                last = tb.strip().splitlines()[-1]
                hint = ('\n\nThis usually means the graphics driver is missing or too old. Updating the graphics driver often fixes it.'
                        if 'window' in tb.lower() or 'graphics' in tb.lower() else '')
                ctypes.windll.user32.MessageBoxW(0, f'IndieVerse could not start.\n\n{last}{hint}\n\nDetails were saved to:\n{log}', 'IndieVerse', 0x10)
            except Exception:
                pass
        raise
