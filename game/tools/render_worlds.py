"""Render the pictures of the nine worlds that the galaxy map shows (assets/map/<world>.png), from the game's own models.
The map shows each world as a small ball so its landmark reads at a glance.
Run after a landmark changes:  cd game && py -3.13 tools/render_worlds.py [whole:<folder>]
With whole:<folder> it draws the complete planets in their true proportions into that folder instead (to check the shapes).
The save folder follows USERPROFILE, so point that at a temporary folder to keep a real save untouched."""
import math, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
os.environ.setdefault('COZY_SKIP_TITLE', '1')
import numpy as np
from panda3d.core import (Camera, Filename, OrthographicLens, SamplerState, Texture, Vec3, Vec4, loadPrcFileData)
loadPrcFileData('', 'win-size 640 360\naudio-library-name null\nmodel-path .\ntextures-power-2 none')
from cozy.game import Game

WHOLE = len(sys.argv) > 1 and sys.argv[1].startswith('whole:')
OUT = Path(sys.argv[1][6:]).resolve() if WHOLE else ROOT / 'assets' / 'map'; OUT.mkdir(parents=True, exist_ok=True)
N, SS = 384, 4                                   # finished size, and how many times larger it is drawn first
g = Game()
for _ in range(30):
    g.taskMgr.step()
buf = g.win.makeTextureBuffer('worlds', N * SS, N * SS, None, True)
lens = OrthographicLens(); cam = g.render.attachNewNode(Camera('worlds', lens))
dr = buf.makeDisplayRegion(); dr.setCamera(cam); dr.setClearDepthActive(True); dr.setClearColorActive(True)
for n in g.render.getChildren():                 # nothing but the planets
    if n != g.world.root and n != cam:
        n.hide()
for n in g.world.root.getChildren():
    n.hide()
for n in g.world.root.findAllMatches('**/label'):
    n.hide()
g.render.clearFog(); g.render.setShaderInput('fogDens', 0.0); g.render.setShaderInput('shadowOn', 0.0)


def shoot(col):
    dr.setClearColor(Vec4(*col, 1))
    g.graphicsEngine.renderFrame(); g.graphicsEngine.renderFrame()
    t = buf.getTexture(); a = np.frombuffer(t.getRamImageAs('RGB'), np.uint8).reshape(N * SS, N * SS, 3)[::-1].astype(np.float32) / 255
    return a.reshape(N, SS, N, SS, 3).mean((1, 3))


for p in g.world.planets:
    for q in g.world.planets:
        q.node.show() if q is p else q.node.hide()
    p.atmo.hide()
    for extra in ('ring', 'clouds', 'floaters'):          # loose pieces blur the shape
        if hasattr(p, extra):
            getattr(p, extra).hide()
    d = np.array([*p.name_dir]); ts = np.asarray(p.pad_dir, float)          # seen from the pad's side, the front of the landmark
    a = ts - d * (ts @ d); a /= np.linalg.norm(a); b = np.cross(d, a)
    off = d * 0.24 + a * math.cos(0.35) + b * math.sin(0.35); off /= np.linalg.norm(off)
    top = max(getattr(p, 'landmark_top', 0.0), 15.0) if p.id != 'hearth' else 20.0
    lo, hi = -p.R * 1.22, p.R + top * 1.12
    if not WHOLE:
        lo = -p.R * 0.2
    size = max(hi - lo, p.R * (2.7 if WHOLE else 1.3))
    lens.setFilmSize(size, size); lens.setNearFar(1, 1000)
    pos = p.center + Vec3(*off) * 300 + Vec3(*d) * ((lo + hi) / 2)
    cam.setPos(pos); cam.lookAt(pos - Vec3(*off) * 300, Vec3(*d))
    key = d * 0.55 + off * 0.75 + np.cross(d, off) * -0.45; key /= np.linalg.norm(key)      # one key light for all nine
    p.node.setShaderInput('sunOv', Vec4(*key, 1)); g.world.root.setShaderInput('camPos', pos)
    k, w = shoot((0, 0, 0)), shoot((1, 1, 1))
    alpha = np.clip(1 - (w - k).mean(2), 0, 1)
    rgb = np.clip(k / np.maximum(alpha, 1e-3)[..., None], 0, 1)
    rgb = np.clip(rgb * (1.55 if p.id == 'hollowmoon' else 1.06), 0, 1)
    if not WHOLE:                                    # keep a ball of 0.6 radii under the landmark, shaded round at its edge
        yy, xx = np.mgrid[0:N, 0:N]; x = (xx + 0.5 - N / 2) / N * size / p.R; y = (N / 2 - yy - 0.5) / N * size / p.R + (lo + hi) / 2 / p.R
        q = np.hypot(x, y - 0.45) / 0.6; px = p.R / size * N * 0.6
        ball = np.clip((1 - q) * px + 0.5, 0, 1); above = np.where(y < 1.15, np.clip((0.44 - np.hypot(x, y - 1.15)) * px + 0.5, 0, 1), np.clip((0.44 - np.abs(x)) * px + 0.5, 0, 1))
        alpha = alpha * np.maximum(ball, above)
        rgb = rgb * (1 - 0.6 * np.clip((q - 0.55) / 0.45, 0, 1) ** 2 * np.clip((0.92 - y) / 0.25, 0, 1))[..., None]
    img = np.dstack([rgb[..., ::-1], alpha])[::-1]                    # bottom row first, blue green red alpha
    t = Texture(p.id); t.setup2dTexture(N, N, Texture.T_unsigned_byte, Texture.F_rgba)
    t.setRamImage((img * 255 + 0.5).astype(np.uint8).tobytes())
    t.write(Filename.fromOsSpecific(str(OUT / f'{p.id}.png')))
    print('drawn', p.id, 'covers', round(float((alpha > 0.5).mean()), 2), flush=True)
os._exit(0)
