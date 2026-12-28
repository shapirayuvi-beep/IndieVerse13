"""Discovery stages: places you step into from Lumen. Each is its own little scene far away from the planets.
- MatchArena: Game Match, slice game cards with a sword on a floating platform in a nebula
- Showcase: a carousel of game cards in a themed room (catalog hall, hidden gems cave, taste telescope)
- Comet: the mystery comet that crashes next to you on Lumen and brings a game"""
import math
import random
import numpy as np
from panda3d.core import (NodePath, Vec3, Point3, CardMaker, TextNode, TransparencyAttrib, Texture, SamplerState, ClockObject)
from direct.interval.IntervalGlobal import (Sequence, Parallel, Func, Wait, LerpPosInterval, LerpHprInterval, LerpScaleInterval,
                                            LerpColorScaleInterval, LerpPosHprScaleInterval)
from direct.gui.DirectGui import OnscreenText, DirectFrame, OnscreenImage, DGG

from . import devgames, geo, models, look, lumen, lumen_art, organic
from .kit import Kit
from .geo import Builder, basis_from_up, box, cone, cylinder, blob, octa, torus, disc, rot_x, rot_y, rot_z
from .data import GAME, GENRES, c as hexc

GENRE_COL = {'pvp': (1.0, 0.45, 0.35), 'horror': (0.55, 1.0, 0.6), 'open': (1.0, 0.6, 0.85), 'cozy': (1.0, 0.76, 0.35),
             'puzzle': (0.4, 1.0, 0.95), 'platformer': (0.55, 0.75, 1.0), 'shop': (1.0, 0.72, 0.5)}
STAGE_BASE = Point3(0, 0, -20000)
CREAM = (0.97, 0.94, 0.88, 1)


def ring_texture(size=512):
    """telescope eyepiece: black outside a soft circle, brass rim"""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = np.hypot(xx - size / 2, yy - size / 2) / (size / 2)
    a = np.clip((r - 0.86) / 0.06, 0, 1)
    img = np.zeros((size, size, 4), np.float32)
    rim = np.exp(-((r - 0.885) / 0.018) ** 2)
    img[..., 2] = 0.85 * rim; img[..., 1] = 0.62 * rim; img[..., 0] = 0.3 * rim  # BGR
    img[..., 3] = np.clip(a + rim, 0, 1)
    t = Texture('eyepiece'); t.setup2dTexture(size, size, Texture.T_unsigned_byte, Texture.F_rgba)
    t.setRamImage((img * 255).astype(np.uint8).tobytes()); return t


def text3d(parent, text, font, pos, scale, col=CREAM, billboard=False):
    tn = TextNode('t'); tn.setText(text); tn.setFont(font); tn.setAlign(TextNode.A_center); tn.setTextColor(*col)
    tn.setShadow(0.04, 0.04); tn.setShadowColor(0, 0, 0, 0.6)
    n = parent.attachNewNode(tn); n.setPos(pos); n.setScale(scale); look.unlit(n); n.setShaderOff(10)     # flat letters: the world's shader would darken them
    n.setBin('fixed', 12); n.setDepthWrite(False)      # card, shadow, letters in order, so the shadow never covers the letters
    if billboard:
        n.setBillboardPointEye()
    return n


def make_card(parent, tex, col, w=1.5, h=2.0):
    """a thick glowing game card: dark body, golden frame, cover art, halo behind"""
    card = parent.attachNewNode('card')
    b = Builder()
    v, f = box(w, 0.1, h, -h / 2); b.add(v, f, (0.13, 0.1, 0.2))
    v, f = octa(0.18, 0.3, -0.15); b.add(v, f, (0.95, 0.78, 0.4), M=rot_x(math.radians(-90)), o=(0, 0.06, 0))
    if lumen_art.ready():
        lumen_art.card_frame(card, w - 0.06, h - 0.06)
    else:
        card.attachNewNode(b.node('body'))
        fb = Builder(); lumen.card_frame(Kit(fb), w - 0.06, h - 0.06)
        look.unlit(card.attachNewNode(fb.node('frame')))
    cm = CardMaker('cover'); cm.setFrame(-w / 2 + 0.04, w / 2 - 0.04, -h / 2 + 0.04, h / 2 - 0.04)
    cov = card.attachNewNode(cm.generate()); cov.setY(-0.056); cov.setTexture(tex); look.unlit(cov)
    halo = card.attachNewNode(CardMaker('halo').generate()); halo.setPos(-1.6, 0.4, -1.9)
    halo.setScale(3.2, 1, 3.8)
    from .world import glow_texture
    halo.setTexture(glow_texture(128, (1, 1, 1))); look.additive(halo); halo.setColorScale(col[0], col[1], col[2], 0.85)
    card.setPythonTag('halo', halo); card.setPythonTag('cover', cov)
    return card


class Stage:
    name = 'stage'
    hints = 'Esc leave'

    def __init__(self, game, slot, dome_cols, look_in):
        self.g = game
        self.root = game.render.attachNewNode(self.name)
        self.root.setPos(STAGE_BASE + Vec3(slot * 900, 0, 0))
        self.dome = look.nebula_dome(game.world.stars_tex, *dome_cols) if not game.simple else None
        if self.dome:
            self.dome.reparentTo(self.root)
        for k, v in dict(pcenter=Vec3(self.root.getPos() - Vec3(0, 0, 1e5)), sunAmt=0.0, nightAmb=1.0, fogDens=0.0, shadowOn=0.0).items():
            self.root.setShaderInput(k, v)
        for k, v in look_in.items():
            self.root.setShaderInput(k, v)
        self.t = 0.0
        self.motes = []
        self.root.hide()

    def lamps(self, lamps):
        look.set_lamps(self.root, [(self.root.getPos() + Vec3(*p), c, k) for p, c, k in lamps])

    def add_motes(self, n, col, box_=(14, 14, 6), size=(0.06, 0.16)):
        from .world import glow_texture
        tex = glow_texture(64, (1, 1, 1))
        cm = CardMaker('mote'); cm.setFrame(-0.5, 0.5, -0.5, 0.5)
        for i in range(n):
            m = self.root.attachNewNode(cm.generate())
            p = Vec3(random.uniform(-box_[0], box_[0]), random.uniform(-box_[1], box_[1]), random.uniform(0.2, box_[2]))
            m.setPos(p); m.setScale(random.uniform(*size)); m.setBillboardPointEye(); m.setTexture(tex)
            c = col[i % len(col)]
            m.setColorScale(c[0], c[1], c[2], 1); look.additive(m)
            self.motes.append((m, p, random.uniform(0, 6.3)))

    def tick_motes(self):
        for m, p, ph in self.motes:
            m.setPos(p + Vec3(math.sin(self.t * 0.3 + ph) * 0.6, math.cos(self.t * 0.25 + ph * 1.3) * 0.6, math.sin(self.t * 0.5 + ph) * 0.4 + (self.t * 0.15 + ph) % 1.5))

    def enter(self):
        self.root.show()

    def leave(self):
        self.root.hide()

    def update(self, dt, mdx, mdy):
        self.t += dt
        if self.dome:
            self.dome.setPos(self.g.render, self.g.camera.getPos(self.g.render))
            self.dome.setShaderInput('camPos', self.g.camera.getPos(self.g.render))
        self.tick_motes()

    def side(self, d):
        pass

    def use(self):
        pass


# ---------------------------------------------------------------- Game Match
class MatchArena(Stage):
    name = 'match-arena'
    hints = 'Swing the sword: right to wishlist, left to pass\nMouse swing   A/D swing   Esc leave'

    def __init__(self, game):
        super().__init__(game, 0, ((0.05, 0.02, 0.12), (0.55, 0.15, 0.55), (0.15, 0.65, 0.85)),
                         dict(skyCol=Vec3(0.26, 0.22, 0.46), bounceCol=Vec3(0.16, 0.08, 0.22), rimCol=Vec3(0.55, 0.42, 1.0)))
        self.build()
        self.card = None
        self.swing = 0.0
        self.hist = []
        self.busy = False
        self.cur = None

    def build(self):
        rng = np.random.default_rng(5); new = lumen_art.ready()
        lumen_art.stage(self.root) if new else self.old_floor(rng)
        self.sky_and_signs(new)

    def old_floor(self, rng):
        b = Builder()
        # floating platform: the same stone steps, brass and pedestal as the arena on Lumen (lumen.py), on a rocky underside
        gl, mb = Builder(), Builder()
        k = Kit(b, gl, rng=np.random.default_rng(5)); k.metal, k.smooth = mb, True
        lumen.arena_floor(k, 1.75, inner=0.7); lumen.pedestal(k, 1.15, 0.72)
        lumen.paving(k, 7.05, 8.9, 26, 0.5, lumen.STONE_COL * 0.92)
        v, f = disc(8.95, 40, -0.12, 0.6); b.add(v, f, tuple(lumen.STONE_COL * 0.55))
        v, f = cone(9.0, 9.0, 14, -0.7); b.add(v, f, (0.24, 0.2, 0.32), M=rot_x(math.pi), o=(0, 0, -0.7), jitter=0.08, rng=rng)
        look.unlit(self.root.attachNewNode(gl.node('arena-glow')))
        mn = self.root.attachNewNode(mb.node('arena-brass')); mn.setShaderInput('metal', 0.6); mn.setShaderInput('gloss', 0.8)
        # crystals around the edge, the tallest behind the card
        cb = Builder(); ck = Kit(cb)
        for i in range(10):
            a = i / 10 * math.tau + 0.3
            if abs(math.sin(a)) < 0.35 and math.cos(a) < 0:
                pass
            if math.sin(a) < -0.6:
                continue  # keep the view toward the camera open
            for j in range(3):
                h = rng.uniform(5.0, 8.5) if j == 0 else rng.uniform(1.8, 3.6); q = a + (j - 1) * 0.13 * (j > 0); r = 9.2 if j == 0 else 8.5
                ck.shape(lumen._spire(h, 0.16 + h * 0.06, 100 + i * 3 + j), math.cos(q) * r, math.sin(q) * r, -0.2, rot_z(q) @ rot_y(rng.uniform(0.05, 0.3)), glow=True)
        cn = look.unlit(self.root.attachNewNode(cb.node('crystals'))); cn.setColorScale(1.2, 1.2, 1.2, 1)
        # floating islets with small crystals
        for i in range(9):
            a = rng.uniform(0, math.tau); r = rng.uniform(18, 34)
            o = np.array([math.cos(a) * r, abs(math.sin(a)) * r + 6, rng.uniform(-6, 9)])
            r1 = rng.uniform(1.6, 3.2)
            for s_, dz, size in ((0, 0.0, (r1, r1 * 0.9, r1 * 0.42)), (1, -r1 * 0.55, (r1 * 0.66, r1 * 0.6, r1 * 0.75))):
                q = organic.boulder((0.3, 0.26, 0.42), seed=i * 2 + s_, f=4, cuts=3, lump=0.1, size=size); b.soft(q.V, q.F, q.C, N=q.N, o=o + np.array([0, 0, dz]))
            for k in range(int(rng.integers(1, 4))):
                models.crystal(b, np.eye(3), o + np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), 0.8]), rng, rng.uniform(0.4, 0.8), col=(0.4, 0.72, 0.9))
        self.root.attachNewNode(b.node('arena'))

    def sky_and_signs(self, new):
        self.rings = []
        for R, col, sp in ((3.0, (0.4, 0.8, 0.85), 12),):
            rb = Builder(); v, f = torus(R, 0.04, 72, 4); rb.add(v, f, col, fix=False)
            r = self.root.attachNewNode(rb.node('ring')); r.setZ(0.14); look.additive(r); r.setColorScale(1, 1, 1, 0.5)
            self.rings.append((r, sp))
        # a giant ringed planet in the sky
        pb = Builder(); V, F = geo.ico(4); V = np.asarray(V, float)
        lit = np.clip(V @ np.array([-0.5, -0.3, 0.8]) * 0.6 + 0.45, 0.05, 1) * (1 + 0.1 * np.sin(V[:, 2] * 13 + np.sin(V[:, 0] * 3)))      # soft cloud bands
        pb.soft(V * 70, F, np.array([0.95, 0.55, 0.45]) * lit[:, None] + np.array([0.1, 0.05, 0.2]), N=V)
        planet = self.root.attachNewNode(pb.node('bigplanet')); planet.setPos(-170, 320, 90); look.unlit(planet)
        rb = Builder(); v, f = torus(115, 9, 90, 3); rb.add(v, f, (0.95, 0.8, 0.6), fix=False)
        ring = planet.attachNewNode(rb.node('bigring')); ring.setScale(1, 1, 0.08); ring.setHpr(20, 70, 10); look.additive(ring); ring.setColorScale(1, 1, 1, 0.5)
        # pass / wishlist signs and the golden wishlist portal
        f = self.g.font
        self.signs = {}
        for side, word, col, tint in ((-1, 'PASS', (0.86, 0.76, 1.0, 1), (0.72, 0.6, 1.0)), (1, 'WISHLIST', (1.0, 0.86, 0.5, 1), lumen.GOLD)):
            s = self.root.attachNewNode('sign'); s.setPos(side * 2.05, 0.3, 2.2)
            if new:
                lumen_art.pointer(s, side, 0.95)
            else:
                ab = Builder(); lumen.arrow(Kit(ab), side, 0.95, col=np.array(tint), with_heart=side > 0); look.unlit(s.attachNewNode(ab.node('arrow')))
            text3d(s, word, f, Point3(side * 0.35, 0, -0.98), 0.36, col)
            self.signs[side] = s
        pb2 = Builder(); v, f2 = torus(1.3, 0.12, 40, 6); pb2.add(v, f2, (1.0, 0.82, 0.4), fix=False)
        self.portal = self.root.attachNewNode(pb2.node('portal')); self.portal.setPos(6.6, 3.0, 2.4); self.portal.setP(90)
        if new:                                    # brass that catches the lamps, not a flat yellow ring
            self.portal.setShaderInput('metal', 0.5); self.portal.setShaderInput('gloss', 0.8); self.portal.setColorScale(0.9, 0.78, 0.62, 1)
        else:
            look.unlit(self.portal)
        from .world import glow_texture
        pg = self.portal.attachNewNode(CardMaker('pg').generate()); pg.setPos(-1.4, 0, -1.4); pg.setScale(2.8); pg.setP(-90)
        pg.setTexture(glow_texture(128, (1, 1, 1))); look.additive(pg); pg.setColorScale(1, 0.8, 0.4, 0.9); pg.setTwoSided(True)
        self.lamps([((0, -1.2, 3.2), (1.0, 1.0, 1.0), 0.06), ((-6, 2, 3), (0.8, 0.45, 1.3), 0.02), ((6, 2, 3), (1.4, 0.95, 0.45), 0.02),
                    ((0, -8, 7), (0.75, 0.8, 1.0), 0.004)])
        self.add_motes(110, [(0.6, 1.0, 1.0), (1.0, 0.6, 1.0), (1.0, 0.9, 0.6)])

    def enter(self):
        super().enter()
        g = self.g
        g.camera.reparentTo(self.root); g.camera.setPos(0, -6.4, 2.35); g.camera.lookAt(self.root, Point3(0, 0, 1.95))
        self.cam_hpr = g.camera.getHpr()
        self.pivot = g.camera.attachNewNode('sword-pivot'); self.pivot.setPos(1.05, 2.5, -1.45); self.pivot.setR(24); self.pivot.setH(-8)
        if lumen_art.ready():
            self.sword = self.pivot.attachNewNode('sword'); lumen_art.sword(self.sword); self.sword.setScale(0.42)
        else:
            self.sword = self.pivot.attachNewNode(models.hero_sword()); self.sword.setScale(0.42)
            look.mark_unlit(self.sword)
        self.plate = DirectFrame(parent=g.a2dBottomCenter, frameColor=(1, 1, 1, 1), frameTexture=g.ui.skin.plate(1.36, 0.2), frameSize=(-0.68, 0.68, 0.095, 0.295), relief=DGG.FLAT); self.plate.setTransparency(TransparencyAttrib.M_alpha)      # so the words read on any floor
        self.title = OnscreenText('', parent=g.a2dBottomCenter, pos=(0, 0.205), scale=0.07, fg=CREAM, font=g.font, mayChange=True, shadow=(0, 0, 0, .8))
        self.info = OnscreenText('', parent=g.a2dBottomCenter, pos=(0, 0.14), scale=0.04, fg=(0.95, 0.85, 0.6, 1), font=g.font_r, mayChange=True, shadow=(0, 0, 0, .8))
        self.meter = DirectFrame(parent=g.a2dBottomLeft, frameColor=(1, 1, 1, 1), frameTexture=g.ui.skin.plate(0.64, 0.52), frameSize=(0, 0.64, -0.01, 0.51), pos=(0.05, 0, 0.2), relief=DGG.FLAT); self.meter.setTransparency(TransparencyAttrib.M_alpha)
        OnscreenText('Your taste', parent=self.meter, pos=(0.04, 0.44), scale=0.035, fg=CREAM, font=g.font, align=TextNode.ALeft)
        self.bars = {}
        for i, k in enumerate(GENRES):
            y = 0.37 - i * 0.058
            OnscreenText(GENRES[k][0], parent=self.meter, pos=(0.04, y), scale=0.03, fg=(0.9, 0.88, 0.95, 1), font=g.font_r, align=TextNode.ALeft)
            DirectFrame(parent=self.meter, frameColor=(1, 1, 1, 0.1), frameSize=(0.25, 0.58, y - 0.008, y + 0.02))
            c = GENRE_COL[k]
            self.bars[k] = DirectFrame(parent=self.meter, frameColor=(c[0], c[1], c[2], 0.95), frameSize=(0.25, 0.26, y - 0.008, y + 0.02))
        self.busy = False
        self.next_card()

    def leave(self):
        super().leave()
        for n in ('title', 'info', 'meter', 'plate'):
            getattr(self, n).destroy()
        self.pivot.removeNode()
        if self.card:
            self.card.removeNode(); self.card = None

    def next_card(self):
        g = self.g
        seen = g.save['seen'][-12:]
        from .data import GAMES
        pool = [x for x in devgames.MINE if x[0] not in seen] + [x for x in GAMES if x[0] not in seen and x[0] not in g.save['owned']] or GAMES
        w = [1 + max(0, g.save['taste'].get(x[3], 0)) * 0.7 for x in pool]
        gid = random.choices(pool, w)[0][0]
        self.cur = gid
        gm = GAME[gid]; col = GENRE_COL[gm['genre']]
        if self.card:
            self.card.removeNode()
        self.card = make_card(self.root, g.world.cover_tex(gid), col)
        self.card.setPos(0, 0.4, -1.0); self.card.setScale(0.2)
        Parallel(LerpPosInterval(self.card, 0.45, Point3(0, 0, 2.05), blendType='easeOut'), LerpScaleInterval(self.card, 0.45, 1.0, blendType='easeOut')).start()
        self.g.particles.burst(self.root, Point3(0, 0, 0.3), col, 26, 4.0, 0.8, 0.25, -1.0, spread=Vec3(0, 0, 1))
        self.lamps([((0, -1.2, 3.2), tuple(x * 1.3 for x in col), 0.06), ((-6, 2, 3), (0.8, 0.45, 1.3), 0.02), ((6, 2, 3), (1.4, 0.95, 0.45), 0.02),
                    ((0, -8, 7), (0.75, 0.8, 1.0), 0.004)])
        stars = '★' * int(round(gm['rating'])) if False else devgames.stars(gm['rating'], True)
        self.title.setText(gm['title'])
        self.info.setText(f"{GENRES[gm['genre']][0]}   ·   {gm['studio']}   ·   {'Free' if gm['price'] == 0 else '$%.2f' % gm['price']}   ·   {stars}")
        for k, bar in self.bars.items():
            v = max(-3, min(6, g.save['taste'].get(k, 0)))
            bar['frameSize'] = (0.25, 0.25 + 0.01 + max(0, v) / 6 * 0.32, bar['frameSize'][2], bar['frameSize'][3])
        self.busy = False; self.hist = []      # every card starts with a fresh swing, also when slow frames make the clock lag

    def update(self, dt, mdx, mdy):
        super().update(dt, mdx, mdy)
        for r, sp in self.rings:
            r.setH(r.getH() + sp * dt)
        self.portal.setR(self.portal.getR() + 40 * dt)
        g = self.g
        now = self.t
        self.hist = [(t, d) for t, d in self.hist if now - t < 0.25] + [(now, mdx)]
        self.swing = max(-60, min(60, self.swing + mdx * 0.25)) * math.exp(-dt * 3)
        lean = self.swing / 60
        self.signs[-1].setScale(1 + max(0, -lean) * 0.3); self.signs[1].setScale(1 + max(0, lean) * 0.3)
        if self.card and not self.busy:
            self.card.setZ(2.05 + math.sin(self.t * 1.6) * 0.07)
            self.card.setHpr(lean * 25 + math.sin(self.t * 0.9) * 4, 0, lean * -8)
            self.sword.setR(self.swing)
            total = sum(d for _, d in self.hist)
            if abs(total) > g.win.getXSize() * 0.22:
                g.swipe(1 if total > 0 else -1)
        g.camera.setHpr(self.cam_hpr + Vec3(-lean * 3, 0, 0))

    def side(self, d):
        self.g.swipe(d)

    def slice(self, d):
        """the visual half of a swipe; the game records the choice"""
        if self.busy or not self.card:
            return
        self.busy = True
        card = self.card; self.card = None
        col = (1.0, 0.84, 0.45) if d > 0 else (0.8, 0.55, 1.0)
        Sequence(LerpHprInterval(self.sword, 0.1, (0, 0, 80 * d)), LerpHprInterval(self.sword, 0.3, (0, 0, 0))).start()
        self.slash(d, col)
        if d > 0:  # into the golden portal
            card.getPythonTag('halo').setColorScale(1, 0.85, 0.45, 1)
            Sequence(Parallel(LerpPosHprScaleInterval(card, 0.5, self.portal.getPos(), (220, 0, 0), 0.15, blendType='easeIn')),
                     Func(self.g.particles.burst, self.root, self.portal.getPos(), col, 50, 7.0, 1.0, 0.3, -2.0),
                     Func(card.removeNode), Wait(0.15), Func(self.next_card)).start()
            Sequence(Wait(0.5), LerpScaleInterval(self.portal, 0.12, 1.4), LerpScaleInterval(self.portal, 0.3, 1.0)).start()
        else:  # sliced in pieces
            self.shatter(card, col)
            Sequence(Wait(0.75), Func(self.next_card)).start()

    def slash(self, d, col):
        b = Builder()
        n = 18
        for i in range(n):  # a crescent arc
            a0, a1 = -1.1 + i / n * 2.2, -1.1 + (i + 1) / n * 2.2
            w0, w1 = 0.2 * math.sin((i / n) * math.pi), 0.2 * math.sin(((i + 1) / n) * math.pi)
            p = [(math.cos(a0) * 1.6, 0, math.sin(a0) * 1.6), (math.cos(a1) * 1.6, 0, math.sin(a1) * 1.6),
                 (math.cos(a1) * (1.6 - w1), 0, math.sin(a1) * (1.6 - w1)), (math.cos(a0) * (1.6 - w0), 0, math.sin(a0) * (1.6 - w0))]
            b.add(p, [(0, 1, 2, 3)], (1, 1, 1), fix=False)
        s = self.root.attachNewNode(b.node('slash')); s.setTwoSided(True); look.additive(s)
        s.setPos(0, -0.4, 2.05); s.setR(-30 * d); s.setH(180 if d < 0 else 0)
        s.setColorScale(col[0], col[1], col[2], 1); s.setScale(0.6)
        Sequence(Parallel(LerpScaleInterval(s, 0.3, 1.4), LerpColorScaleInterval(s, 0.3, (col[0], col[1], col[2], 0))), Func(s.removeNode)).start()

    def shatter(self, card, col):
        cov = card.getPythonTag('cover')
        tex = cov.getTexture()
        pos = card.getPos(self.root)
        card.removeNode()
        pieces = []
        nx, ny = 3, 4
        for i in range(nx):
            for j in range(ny):
                cm = CardMaker('piece')
                x0, x1 = -0.7 + i * 1.4 / nx, -0.7 + (i + 1) * 1.4 / nx
                z0, z1 = -0.94 + j * 1.88 / ny, -0.94 + (j + 1) * 1.88 / ny
                cm.setFrame(x0, x1, z0, z1); cm.setUvRange((i / nx, j / ny), ((i + 1) / nx, (j + 1) / ny))
                pc = self.root.attachNewNode(cm.generate()); pc.setTexture(tex); pc.setPos(pos); pc.setTwoSided(True)
                look.unlit(pc); pc.setTransparency(TransparencyAttrib.M_alpha)
                cen = Vec3((x0 + x1) / 2, 0, (z0 + z1) / 2)
                vel = Vec3(cen.x * 5 - 2.5, random.uniform(-1, 2), cen.z * 3 + random.uniform(1, 3))
                pieces.append([pc, vel, Vec3(random.uniform(-400, 400), random.uniform(-400, 400), random.uniform(-400, 400))])
        self.g.particles.burst(self.root, pos, col, 40, 6.0, 0.8, 0.25, -3.0)
        state = dict(t=0.0)

        def fly(task):
            dt = min(ClockObject.getGlobalClock().getDt(), 0.05); state['t'] += dt
            for p in pieces:
                pc, v, w = p
                v.z -= 9 * dt
                pc.setPos(pc.getPos() + v * dt); pc.setHpr(pc.getHpr() + w * dt)
                pc.setColorScale(1, 1, 1, max(0, 1 - state['t'] / 1.1))
            if state['t'] > 1.1:
                for p in pieces:
                    p[0].removeNode()
                return task.done
            return task.cont
        self.g.taskMgr.add(fly, 'shatter')


# ---------------------------------------------------------------- Showcases
THEMES = {
    'catalog': dict(slot=1, dome=((0.03, 0.03, 0.1), (0.25, 0.2, 0.85), (0.95, 0.45, 0.8)), title='Hall of Every Game',
                    look=dict(skyCol=Vec3(0.25, 0.24, 0.42), bounceCol=Vec3(0.1, 0.08, 0.2), rimCol=Vec3(0.5, 0.5, 1.0))),
    'gems': dict(slot=2, dome=((0.02, 0.05, 0.06), (0.1, 0.5, 0.5), (0.6, 0.25, 0.8)), title='Hidden Gems Cave',
                 look=dict(skyCol=Vec3(0.1, 0.14, 0.18), bounceCol=Vec3(0.06, 0.05, 0.1), rimCol=Vec3(0.3, 0.9, 0.9))),
    'telescope': dict(slot=3, dome=((0.04, 0.02, 0.1), (0.8, 0.3, 0.6), (0.3, 0.6, 1.0)), title='Taste Telescope',
                      look=dict(skyCol=Vec3(0.3, 0.26, 0.42), bounceCol=Vec3(0.12, 0.1, 0.18), rimCol=Vec3(0.8, 0.6, 1.0))),
}


class Showcase(Stage):
    hints = 'A/D browse   E/Enter open the game   Esc leave'

    def __init__(self, game, kind):
        th = THEMES[kind]
        self.name = f'showcase-{kind}'
        super().__init__(game, th['slot'], th['dome'], th['look'])
        self.kind = kind
        self.cards = []
        self.sel = 0
        self.ang = 0.0
        self.acc = 0.0
        self.ring = self.root.attachNewNode('ring')
        self.refl = None
        getattr(self, 'build_' + kind)()

    # --- theme scenery
    def build_catalog(self):
        rng = np.random.default_rng(3)
        b = Builder()
        v, f = disc(34, 48, 0.0, 0.3); b.add(v, f, (0.07, 0.06, 0.13))
        for i in range(12):
            a = i / 12 * math.tau
            if math.sin(a) < -0.7:
                continue
            v, f = box(0.8, 0.8, 11, 0); b.add(v, f, (0.22, 0.2, 0.36), M=rot_z(a), o=(math.cos(a) * 24, math.sin(a) * 24, 0))
            v, f = box(1.2, 1.2, 0.5, 11); b.add(v, f, (0.95, 0.8, 0.45), M=rot_z(a), o=(math.cos(a) * 24, math.sin(a) * 24, 0))
        floor = self.root.attachNewNode(b.node('hall'))
        floor.setTransparency(TransparencyAttrib.M_alpha); floor.setAlphaScale(0.8); floor.setBin('transparent', 5)
        for R, col in ((9.5, (0.5, 0.6, 1.0)), (14.5, (1.0, 0.55, 0.9)), (19.0, (1.0, 0.85, 0.45))):
            rb = Builder(); v, f = torus(R, 0.035, 90, 4); rb.add(v, f, col, fix=False)
            r = self.root.attachNewNode(rb.node('line')); r.setZ(0.02); look.additive(r)
        from .world import glow_texture
        for i in range(12):  # light pillars
            a = i / 12 * math.tau + math.pi / 12
            cm = CardMaker('beam'); cm.setFrame(-0.6, 0.6, 0, 14)
            if math.sin(a) < -0.6:
                continue
            bm = self.root.attachNewNode(cm.generate()); bm.setPos(math.cos(a) * 25, math.sin(a) * 25, 0); bm.setBillboardAxis()
            bm.setTexture(glow_texture(128, (1, 1, 1))); look.additive(bm); bm.setColorScale(0.6, 0.6, 1.0, 0.35)
        self.lamps([((0, -9, 5), (1.1, 1.0, 1.1), 0.006), ((-8, 0, 4), (0.5, 0.5, 1.3), 0.01), ((8, 0, 4), (1.3, 0.5, 1.0), 0.01), ((0, 6, 6), (1.0, 0.85, 0.5), 0.01)])
        self.add_motes(80, [(0.6, 0.7, 1.0), (1.0, 0.7, 1.0)], (16, 16, 8))

    def build_gems(self):
        rng = np.random.default_rng(8)
        b = Builder()
        V, F = geo.ico(3)
        V = V * (24 * rng.uniform(0.9, 1.1, (len(V), 1))); V[:, 2] *= 0.55
        b.add(V, [tuple(f[::-1]) for f in F], (0.2, 0.16, 0.24), jitter=0.12, rng=rng, fix=False)
        v, f = disc(23, 24, 0.0, 0.4); b.add(v, f, (0.17, 0.14, 0.2), jitter=0.1, rng=rng)
        for i in range(40):  # stalagmites and boulders
            a = rng.uniform(0, math.tau); r = rng.uniform(11, 21)
            o = (math.cos(a) * r, math.sin(a) * r, 0)
            if abs(o[0]) < 8 and o[1] < -3:
                continue
            if i % 2:
                v, f = cone(rng.uniform(0.5, 1.2), rng.uniform(1.5, 4.5), 6); b.add(v, f, (0.26, 0.2, 0.3), o=o, jitter=0.1, rng=rng)
            else:
                v, f = blob(rng.uniform(0.8, 1.8), 1, seed=i, squash=0.6); b.add(v, f, (0.24, 0.2, 0.28), o=o)
        cave = self.root.attachNewNode(b.node('cave')); cave.setTwoSided(True)
        gb = Builder()
        for i in range(34):  # glowing crystal clusters
            a = rng.uniform(0, math.tau); r = rng.uniform(9, 20)
            if abs(math.cos(a) * r) < 8 and math.sin(a) * r < -3:
                continue
            col = [(0.4, 1.0, 1.0), (1.0, 0.5, 1.0), (1.0, 0.85, 0.4)][i % 3]
            models.crystal(gb, rot_z(rng.uniform(0, 6)), (math.cos(a) * r, math.sin(a) * r, 0), rng, rng.uniform(1.0, 2.6), col=col)
        for i in range(16):  # crystals hanging from the ceiling
            a = rng.uniform(0, math.tau); r = rng.uniform(4, 16)
            models.crystal(gb, rot_x(math.pi), (math.cos(a) * r, math.sin(a) * r, 12.5 - r * 0.3), rng, rng.uniform(0.8, 1.8), col=[(0.4, 1.0, 1.0), (1.0, 0.5, 1.0)][i % 2])
        look.unlit(self.root.attachNewNode(gb.node('gems')))
        text3d(self.root, 'HIDDEN GEMS', self.g.font, Point3(0, 7, 5.6), 0.9, (0.6, 1.0, 1.0, 1))
        self.lamps([((-7, 3, 3), (0.3, 1.2, 1.2), 0.012), ((7, 3, 3), (1.2, 0.45, 1.2), 0.012), ((0, -9, 4), (1.0, 0.85, 0.65), 0.008), ((0, 6, 8), (1.0, 0.8, 0.4), 0.01)])
        self.add_motes(90, [(0.5, 1.0, 1.0), (1.0, 0.6, 1.0), (1.0, 0.9, 0.5)], (14, 14, 7))

    def build_telescope(self):
        self.lamps([((0, -8, 4), (1.1, 1.0, 1.1), 0.004), ((-10, 4, 4), (1.2, 0.5, 1.0), 0.006), ((10, 4, 4), (0.5, 0.8, 1.3), 0.006)])
        self.add_motes(160, [(1.0, 1.0, 1.0), (0.7, 0.8, 1.0), (1.0, 0.8, 0.9)], (30, 20, 12), (0.04, 0.12))

    # --- cards
    def open(self, games, title, sub=''):
        for c in self.cards:
            c.removeNode()
        if self.refl:
            self.refl.removeNode(); self.refl = None
        self.ring.setH(0)
        for ln in getattr(self, 'lines', []):
            ln.removeNode()
        self.lines = []
        self.games = [x[0] for x in games]
        self.title_txt, self.sub_txt = title, sub
        n = len(self.games)
        self.cards = []
        if self.kind == 'telescope':
            self.pos = [Point3(i * 3.4, 3.0 * math.cos(i * 0.9), 1.6 + 1.3 * math.sin(i * 1.4)) for i in range(n)]
        else:
            self.R = max(5.0, n * 0.5)
        for i, gid in enumerate(self.games):
            col = GENRE_COL[GAME[gid]['genre']]
            c = make_card(self.ring, self.g.world.cover_tex(gid), col)
            if self.kind == 'telescope':
                c.setPos(self.pos[i])
            else:
                a = i / n * math.tau
                c.setPos(self.R * math.sin(a), -self.R * math.cos(a), 1.7); c.setH(math.degrees(a))
                if self.kind == 'gems':  # a crystal cradle under each card
                    gb = Builder(); rng = np.random.default_rng(i)
                    models.crystal(gb, np.eye(3), (0, 0, -1.75), rng, 0.45, col=col)
                    look.unlit(c.attachNewNode(gb.node('cradle')))
            self.cards.append(c)
        if self.kind == 'telescope':
            from .world import glow_texture
            for i in range(n - 1):
                a, b2 = self.pos[i], self.pos[i + 1]
                cm = CardMaker('line'); cm.setFrame(0, 1, -0.03, 0.03)
                ln = self.ring.attachNewNode(cm.generate()); ln.setPos(a); ln.lookAt(b2); ln.setH(ln.getH() - 90)
                ln.setSx((b2 - a).length()); look.additive(ln); ln.setColorScale(0.8, 0.85, 1.0, 0.5); ln.setTwoSided(True)
                self.lines.append(ln)
        if self.kind == 'catalog':
            self.refl = self.ring.copyTo(self.root); self.refl.setSz(-1)
            self.refl.setTransparency(TransparencyAttrib.M_alpha); self.refl.setColorScale(1, 1, 1, 0.22); self.refl.setBin('transparent', 6)
        self.sel = 0
        self.ang = 0.0
        self._focus(instant=True)

    def enter(self):
        super().enter()
        g = self.g
        g.camera.reparentTo(self.root)
        self.head = OnscreenText(self.title_txt, parent=g.a2dTopCenter, pos=(0, -0.2), scale=0.075, fg=CREAM, font=g.font, shadow=(0, 0, 0, .8), mayChange=True)
        self.subt = OnscreenText(self.sub_txt, parent=g.a2dTopCenter, pos=(0, -0.27), scale=0.038, fg=(0.95, 0.85, 0.6, 1), font=g.font_r, shadow=(0, 0, 0, .8), mayChange=True)
        self.title = OnscreenText('', parent=g.a2dBottomCenter, pos=(0, 0.42), scale=0.065, fg=CREAM, font=g.font, mayChange=True, shadow=(0, 0, 0, .8))
        self.info = OnscreenText('', parent=g.a2dBottomCenter, pos=(0, 0.35), scale=0.038, fg=(0.95, 0.85, 0.6, 1), font=g.font_r, mayChange=True, shadow=(0, 0, 0, .8))
        self.blurb = OnscreenText('', parent=g.a2dBottomCenter, pos=(0, 0.29), scale=0.034, fg=(0.9, 0.9, 0.95, 1), font=g.font_r, mayChange=True, shadow=(0, 0, 0, .8), wordwrap=40)
        self.eye = OnscreenImage(ring_texture(), parent=g.render2d, scale=(1, 1, 1), sort=-10) if self.kind == 'telescope' else None
        if self.eye:
            self.eye.setTransparency(TransparencyAttrib.M_alpha)
        self._focus(instant=True)

    def leave(self):
        super().leave()
        for n in ('head', 'subt', 'title', 'info', 'blurb'):
            getattr(self, n).destroy()
        if self.eye:
            self.eye.destroy()

    def _focus(self, instant=False):
        if not self.cards:
            return
        gid = self.games[self.sel]; gm = GAME[gid]
        for i, c in enumerate(self.cards):
            on = i == self.sel
            c.getPythonTag('cover').setColorScale(1, 1, 1, 1) if on else c.getPythonTag('cover').setColorScale(0.55, 0.55, 0.6, 1)
            col = GENRE_COL[GAME[self.games[i]]['genre']]
            c.getPythonTag('halo').setColorScale(col[0], col[1], col[2], 1.0 if on else 0.3)
            if instant:
                c.setScale(1.25 if on else 1.0)
            else:
                LerpScaleInterval(c, 0.25, 1.25 if on else 1.0).start()
        if hasattr(self, 'title') and self.title:
            try:
                self.title.setText(gm['title'])
                self.info.setText(f"{GENRES[gm['genre']][0]}   ·   {gm['studio']}   ·   {'Free' if gm['price'] == 0 else '$%.2f' % gm['price']}   ·   {devgames.stars(gm['rating'], True)}   ·   {self.sel + 1} / {len(self.games)}")
                self.blurb.setText(gm['blurb'])
            except Exception:
                pass
        if self.kind == 'telescope':
            self.cam_goal = self.pos[self.sel] + Vec3(0, -6.0, 0.5)
            if instant:
                self.g.camera.setPos(self.cam_goal); self.g.camera.lookAt(self.root, self.pos[self.sel])
        elif instant:
            self.g.camera.setPos(0, -self.R - 5.6, 2.0); self.g.camera.lookAt(self.root, Point3(0, -self.R, 1.58))

    def side(self, d):
        if not self.cards:
            return
        self.sel = (self.sel + d) % len(self.cards)
        self._focus()

    def use(self):
        if self.cards:
            self.g.game_panel(self.games[self.sel])

    def update(self, dt, mdx, mdy):
        super().update(dt, mdx, mdy)
        self.acc += mdx
        if abs(self.acc) > 90:
            self.side(1 if self.acc > 0 else -1); self.acc = 0
        self.acc *= math.exp(-dt * 2)
        if not self.cards:
            return
        n = len(self.cards)
        for i, c in enumerate(self.cards):
            base_z = self.pos[i].z if self.kind == 'telescope' else 1.7
            c.setZ(base_z + math.sin(self.t * 1.3 + i) * 0.06 + (0.02 if i == self.sel else 0))
        if self.kind == 'telescope':
            cam = self.g.camera
            cur = cam.getPos(self.root)
            cam.setPos(self.root, cur + (self.cam_goal - cur) * min(1, dt * 4))
            cam.lookAt(self.root, cam.getPos(self.root) + Vec3(0, 6.0, -0.4))
            self.ring.setH(0)
        else:
            goal = -self.sel / n * 360.0
            cur = self.ring.getH()
            dd = (goal - cur + 180) % 360 - 180
            self.ring.setH(cur + dd * min(1, dt * 6))
            if self.refl:
                self.refl.setH(self.ring.getH())


# ---------------------------------------------------------------- Mystery comet
class Comet:
    """A comet streaks down and crashes next to you. A game card rises out of the crater."""

    def __init__(self, game, gid, done):
        g = self.g = game
        p = g.world.planet_at(g.body.getPos(g.render))
        self.p = p
        pos = g.body.getPos(g.render)
        up = pos - p.center; up.normalize()
        fwd = g.body.getQuat(g.render).getForward()
        fwd = fwd - up * fwd.dot(up); fwd.normalize()
        right = fwd.cross(up)
        spot = pos + fwd * 6.5 + right * 3.5
        d = spot - p.center
        self.impact = p.center + d / d.length() * p.terrain.height(d)
        self.up = up
        self.start = self.impact + up * 20 + fwd * 48 - right * 12
        self.gid, self.done = gid, done
        from .world import glow_texture
        self.tex = glow_texture(128, (1, 1, 1))
        root = self.root = g.render.attachNewNode('comet')
        b = Builder(); v, f = blob(0.9, 1, seed=4); b.add(v, f, (1.0, 0.95, 0.8))
        self.head = look.unlit(root.attachNewNode(b.node('head')))
        cm = CardMaker('cg'); cm.setFrame(-1, 1, -1, 1)
        self.glow = root.attachNewNode(cm.generate()); self.glow.setScale(4.5); self.glow.setBillboardPointEye(); self.glow.setTexture(self.tex)
        look.additive(self.glow); self.glow.setColorScale(1.0, 0.8, 0.5, 1)
        self.t = 0.0
        self.dur = 1.6
        g.taskMgr.add(self._fly, 'comet')
        g.ui.toast('Look up! A comet is coming in...', 2.0)

    def _fly(self, task):
        g = self.g
        self.t = task.time
        k = min(1.0, self.t / self.dur)
        e = k * k
        p = self.start + (self.impact - self.start) * e
        self.head.setPos(p); self.glow.setPos(p)
        for _ in range(4):
            g.particles.spark(g.render, p + Vec3(random.gauss(0, .3), random.gauss(0, .3), random.gauss(0, .3)),
                              Vec3(random.gauss(0, .6), random.gauss(0, .6), random.gauss(0, .6)),
                              random.choice([(1.0, 0.75, 0.4), (1.0, 0.95, 0.8), (0.7, 0.85, 1.0)]), random.uniform(0.5, 1.1), random.uniform(0.3, 0.8), 0, 1.0, 0.5)
        if k >= 1.0:
            self._impact()
            return task.done
        return task.cont

    def _impact(self):
        g = self.g
        self.head.removeNode(); self.glow.removeNode()
        g.particles.burst(g.render, self.impact + self.up * 0.5, (1.0, 0.8, 0.45), 90, 12.0, 1.2, 0.4, -6.0, spread=self.up)
        g.particles.burst(g.render, self.impact + self.up * 0.5, (0.6, 0.85, 1.0), 40, 7.0, 1.0, 0.3, -4.0, spread=self.up)
        g.flash_screen((1, 0.95, 0.85), 0.5)
        # shockwave ring and a glowing crater
        rb = Builder(); v, f = torus(1.0, 0.08, 48, 4); rb.add(v, f, (1.0, 0.85, 0.5), fix=False)
        ring = self.root.attachNewNode(rb.node('wave')); ring.setPos(self.impact + self.up * 0.2)
        ring.lookAt(self.impact + self.up * 5); ring.setP(ring.getP() - 90)
        look.additive(ring)
        Sequence(Parallel(LerpScaleInterval(ring, 0.8, 9.0), LerpColorScaleInterval(ring, 0.8, (1, 1, 1, 0))), Func(ring.removeNode)).start()
        cm = CardMaker('crater'); cm.setFrame(-1, 1, -1, 1)
        cr = self.root.attachNewNode(cm.generate()); cr.setPos(self.impact + self.up * 0.15); cr.lookAt(self.impact + self.up * 5)
        cr.setTexture(self.tex); look.additive(cr); cr.setColorScale(1.0, 0.6, 0.3, 1); cr.setScale(3.0); cr.setTwoSided(True)
        self.crater = cr
        # the card rises and spins
        gm = GAME[self.gid]
        card = make_card(self.root, g.world.cover_tex(self.gid), GENRE_COL[gm['genre']], 1.2, 1.6)
        card.setPos(self.impact); card.setScale(0.1)
        cam = g.camera.getPos(g.render)
        top = self.impact + self.up * 2.4
        card.lookAt(cam, self.up)
        card.setH(card.getH() + 180)
        h = card.getH()
        Sequence(Parallel(LerpPosInterval(card, 1.2, top, blendType='easeOut'), LerpScaleInterval(card, 1.2, 1.0, blendType='easeOut'),
                          LerpHprInterval(card, 1.2, (h + 720, card.getP(), card.getR()), blendType='easeOut')),
                 Wait(0.5), Func(self.done)).start()
        self.card = card
        g.taskMgr.doMethodLater(25, lambda t: self.remove(), 'comet-clean')

    def remove(self):
        if not self.root.isEmpty():
            self.root.removeNode()
