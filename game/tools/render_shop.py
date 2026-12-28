"""Render the Star Shop item pictures (assets/shop/*.png) from the same models the game uses.
Run with a display (or Xvfb):  python3 tools/render_shop.py"""
import sys, math, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from panda3d.core import loadPrcFileData
loadPrcFileData('', 'win-size 540 720\naudio-library-name null\nframebuffer-multisample 1\nmultisamples 4\nshow-frame-rate-meter 0')
from direct.showbase.ShowBase import ShowBase
from panda3d.core import (DirectionalLight, AmbientLight, Vec4, Vec3, Point3, CardMaker, Texture, PNMImage, OrthographicLens,
                          NodePath, Camera)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from cozy.geo import Builder
from cozy.kit import Kit
from cozy import ships, decor, store, models

OUT = ROOT / 'assets' / 'shop'
OUT.mkdir(parents=True, exist_ok=True)
base = ShowBase()
base.disableMouse()
dl = DirectionalLight('d'); dl.setColor(Vec4(1.05, 0.98, 0.9, 1)); dn = base.render.attachNewNode(dl); dn.setHpr(-40, -42, 0); base.render.setLight(dn)
dl2 = DirectionalLight('d2'); dl2.setColor(Vec4(0.35, 0.4, 0.6, 1)); dn2 = base.render.attachNewNode(dl2); dn2.setHpr(140, -10, 0); base.render.setLight(dn2)
al = AmbientLight('a'); al.setColor(Vec4(0.38, 0.36, 0.45, 1)); base.render.setLight(base.render.attachNewNode(al))
base.camLens.setFov(32)

# background: its own scene drawn first
bg_scene = NodePath('bg'); bg_cam = Camera('bgcam'); lens = OrthographicLens(); lens.setFilmSize(2, 2); lens.setNearFar(-10, 10); bg_cam.setLens(lens)
bg_cnp = bg_scene.attachNewNode(bg_cam)
dr = base.win.makeDisplayRegion(); dr.setSort(-20); dr.setCamera(bg_cnp)
for i in range(base.win.getNumDisplayRegions()):
    r = base.win.getDisplayRegion(i)
    if r.getCamera() == base.cam:
        r.setClearColorActive(False); r.setClearDepthActive(True)
cm = CardMaker('bgcard'); cm.setFrame(-1, 1, -1, 1)
card = bg_scene.attachNewNode(cm.generate()); card.setY(1); card.setDepthWrite(False); card.setDepthTest(False)


def backdrop(col):
    W, H = 540, 720
    im = Image.new('RGB', (W, H))
    px = np.zeros((H, W, 3))
    yy, xx = np.mgrid[0:H, 0:W]
    top = np.array([0.1, 0.07, 0.2]); bot = np.array([0.04, 0.03, 0.1])
    t = (yy / H)[..., None]
    px[:] = top * (1 - t) + bot * t
    d = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.52) / H) ** 2)[..., None]
    px += np.array(col) * np.clip(0.55 - d * 1.3, 0, 1) * 0.9
    rng = np.random.default_rng(4)
    for _ in range(90):
        x, y = rng.integers(0, W), rng.integers(0, H)
        px[max(0, y - 1):y + 1, max(0, x - 1):x + 1] = 0.6 + rng.random() * 0.4
    im = Image.fromarray((np.clip(px, 0, 1) * 255).astype(np.uint8))
    p = '/tmp/_bg.png'; im.save(p)
    tex = base.loader.loadTexture(p); tex.setMinfilter(Texture.FT_linear)
    base.loader.unloadTexture(tex)
    tex = base.loader.loadTexture(p)
    card.setTexture(tex, 1)


def pedestal(col):
    b, gl = Builder(), Builder()
    k = Kit(b, gl)
    k.cyl(0, 0, -0.3, 1.0, 0.3, (0.16, 0.13, 0.24), n=32)
    k.ring(0, 0, 0.0, 1.0, 0.03, col, n=40, glow=True)
    return b, gl


def snap(b, gl, name, col, cam_dir=(1.0, -1.35, 0.55), fit=1.0, ped=True):
    backdrop(col)
    root = base.render.attachNewNode('item')
    a = root.attachNewNode(b.node('lit'))
    gn = root.attachNewNode(gl.node('glow')); gn.setLightOff(1)
    lo, hi = root.getTightBounds()
    c = (lo + hi) / 2; size = (hi - lo).length()
    if ped:
        pb, pg = pedestal(col)
        s = max(hi.x - lo.x, hi.y - lo.y) * 0.62
        pn = root.attachNewNode(pb.node('p')); pn.setScale(s); pn.setPos(c.x, c.y, lo.z)
        pgn = root.attachNewNode(pg.node('pg')); pgn.setScale(s); pgn.setPos(c.x, c.y, lo.z); pgn.setLightOff(1)
    d = Vec3(*cam_dir); d.normalize()
    dist = size * 1.75 * fit
    base.camera.setPos(c + d * dist + Vec3(0, 0, size * 0.04)); base.camera.lookAt(c)
    for _ in range(3):
        base.graphicsEngine.renderFrame()
    base.win.saveScreenshot(str(OUT / f'{name}.png'))
    root.removeNode()


def build_ship(design, paint, trail=None):
    lit, glow, eng = ships.build(design, paint)
    b, gl = Builder(), Builder()
    holder = NodePath('h')
    return lit, glow, eng


only = sys.argv[1:]
for it in store.ITEMS:
    name = store.preview_name(it['id'])
    if only and not any(o in it['id'] for o in only):
        continue
    col = store.CAT[it['cat']][3]
    if it['cat'] in ('ships', 'paints', 'trails'):
        design = it['ref'] if it['cat'] == 'ships' else ('acorn' if it['cat'] == 'trails' else 'manta')
        paint = it['ref'] if it['cat'] == 'paints' else 'factory'
        lit, glow, eng = ships.build(design, paint)
        backdrop(col)
        root = base.render.attachNewNode('item')
        root.attachNewNode(lit); g = root.attachNewNode(glow); g.setLightOff(1)
        camd = Vec3(1.0, 1.35, 0.5)
        if it['cat'] == 'trails':
            outer, inner = ships.TRAIL[it['ref']][3]
            fb = Builder(); k = Kit(fb)
            from cozy.geo import cone, rot_x
            v, f = cone(0.62, 3.2, 12); fb.add(v, f, outer, M=rot_x(math.radians(90)), o=eng)
            v, f = cone(0.34, 2.0, 10); fb.add(v, f, inner, M=rot_x(math.radians(90)), o=(eng[0], eng[1] - 0.05, eng[2]))
            fl = root.attachNewNode(fb.node('flame')); fl.setLightOff(1)
            camd = Vec3(1.5, -1.0, 0.45)
        lo, hi = root.getTightBounds(); c = (lo + hi) / 2; size = (hi - lo).length()
        pb, pg = pedestal(col)
        s = max(hi.x - lo.x, hi.y - lo.y) * 0.42
        pn = root.attachNewNode(pb.node('p')); pn.setScale(s); pn.setPos(c.x, c.y, lo.z)
        pgn = root.attachNewNode(pg.node('pg')); pgn.setScale(s); pgn.setPos(c.x, c.y, lo.z); pgn.setLightOff(1)
        camd.normalize()
        base.camera.setPos(c + camd * size * 1.45); base.camera.lookAt(c)
        for _ in range(3):
            base.graphicsEngine.renderFrame()
        base.win.saveScreenshot(str(OUT / f'{name}.png'))
        root.removeNode()
    elif it['cat'] == 'cabin':
        b, gl = Builder(), Builder(); decor.build(Kit(b, gl), it['ref'])
        snap(b, gl, name, col)
    elif it['cat'] == 'moods':
        b, gl = Builder(), Builder(); k = Kit(b, gl)
        m = decor.MOOD[it['ref']]
        cols = m[3]
        k.box(0, 0.6, 0, 3.0, 0.2, 2.2, (0.62, 0.4, 0.24))
        for j in range(6):
            k.box(0, 0.5, j * 0.36, 3.0, 0.08, 0.34, [(0.76, 0.54, 0.33), (0.7, 0.49, 0.3)][j % 2])
        k.string_lights((-1.4, 0.4, 2.0), (1.4, 0.4, 2.0), 12, 0.5, cols, r=0.09)
        k.string_lights((-1.4, 0.4, 1.3), (1.4, 0.4, 1.3), 12, 0.35, cols[::-1], r=0.09)
        k.ball(0, 0.0, 0.5, 0.35, tuple(min(1, x * 0.8) for x in m[4]), glow=True)
        k.cyl(0, 0.0, 0, 0.25, 0.2, (0.4, 0.28, 0.2), n=10)
        snap(b, gl, name, tuple(min(1, x) for x in cols[0]), cam_dir=(0.2, -1.4, 0.25), fit=0.9, ped=False)
print('rendered')
