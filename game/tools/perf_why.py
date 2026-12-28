"""What costs the time?  py -3.13 tools/perf_why.py [village|pad|tree|cabin] [WxH] [high|low]     draws one place in memory, about a minute on mains power.
Prints the time of a frame, how many meshes and triangles are really in the picture, and which things bring them. Run it at 1600x900 and at 160x90: what stays
slow in the small picture is the processor and the corners of the meshes, the rest is painting. Compare only runs on mains power: on battery everything is about
four times slower."""
import collections, math, os, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
os.environ.setdefault('COZY_ART', '1'); os.environ['COZY_SKIP_TITLE'] = '1'; os.environ.setdefault('COZY_HOUR', '22')
from panda3d.core import GeomNode, LODNode, Vec3, loadPrcFileData
where, size, quality = (sys.argv[1:] + ['village', '1600x900', 'high'][len(sys.argv) - 1:])[:3]
loadPrcFileData('', f"window-type offscreen\nwin-size {size.replace('x', ' ')}\nframebuffer-multisample 0\nsync-video 0\naudio-library-name null\nmodel-path $MAIN_DIR\ntextures-power-2 none")
from cozy import autotest, menus
from cozy.game import Game
autotest.run = lambda g: None; Game.AHEAD_WAIT = 1e9
SPOTS = {'village': ((15.5, 165, 2.6), (3, 20, 2.2)), 'pad': ((6.6, 120, 1.7), (0, 0, 1.7)), 'tree': ((3.5, 262, 1.9), (18, 240, 7.5))}
t0 = time.time(); g = Game(True); p = g.world.by_id['hearth']


def steps(secs):
    t = time.time()
    while time.time() - t < secs:
        g.taskMgr.step()


def cost(rounds=6):
    best = 1e9
    for _ in range(rounds):
        t = time.perf_counter()
        for _ in range(8):
            g.graphicsEngine.renderFrame()
        g.win.getScreenshot(); best = min(best, (time.perf_counter() - t) / 8)          # the picture is fetched so that the card has really finished
    return best * 1000


def spot(m, br, z):
    d = g.world._frame_at(p, m / p.R, math.radians(br)); return Vec3(*(d * (p.terrain.height(d) + z)))


def shown(top, label):
    """(meshes, triangles) in the picture for each child of top"""
    lens = g.camLens.makeBounds(); mask = g.cam.node().getCameraMask(); draws, tris = collections.Counter(), collections.Counter(); k = g.cam.node().getLodScale() ** 0.5

    def walk(n, tag):
        nd = n.node()
        if n.isStashed() or n.isHidden() or not nd.getDrawShowMask() & mask:
            return
        b = n.getBounds().makeCopy()
        if b.isEmpty():
            return
        if not b.isInfinite():
            b.xform(n.getParent().getMat(g.cam))
        if not lens.contains(b):
            return
        ch = list(n.getChildren())
        if isinstance(nd, LODNode):
            d = (g.cam.getPos(n) - nd.getCenter()).length() * k; ch = [n.getChild(i) for i in range(n.getNumChildren()) if nd.getOut(i) <= d < nd.getIn(i)]
        if isinstance(nd, GeomNode):
            draws[tag] += nd.getNumGeoms(); tris[tag] += sum(q.getPrimitive(j).getNumFaces() for q in nd.getGeoms() for j in range(q.getNumPrimitives()))
        for c in ch:
            walk(c, tag)
    for c in top.getChildren():
        walk(c, label + c.getName())
    return draws, tris


steps(1); g.teleport('hearth'); steps(4)
if where == 'cabin':
    g.save['items'][:] = ['cauldron', 'crystal', 'cocoa', 'fern', 'record', 'globe', 'ghost', 'lamp'] + ['decor:' + d for d in ('aquarium', 'jukebox', 'arcade', 'telescope', 'beanbag', 'planetlamp', 'bonsai', 'rocket', 'piano', 'startree')]
menus.apply_quality(g, quality)
if where == 'cabin':
    g.enter_home(); steps(3); g.body.setPos(g.home.root.getPos() + Vec3(8.6, -6.0, 1.7)); g.body.setH(50); g.pitch = -12; g.head.setP(-12); groups = [(g.home.built, '')]
else:
    e, a = SPOTS[where]; g.mode = 'shot'; g.camera.reparentTo(g.render); u = spot(*e); up = Vec3(u); up.normalize(); g.camera.setPos(p.center + u); g.camera.lookAt(p.center + spot(*a), up)
    groups = [(p.node, 'hearth/'), *((w.node, w.id + '/') for w in g.world.by_id.values() if w is not p)]
steps(2); D, T = collections.Counter(), collections.Counter()
for top, label in groups:
    d, t = shown(top, label); D += d; T += t
d, t = shown(g.render, ''); print(f'== {where} {size} {quality}: {cost():.1f} ms, {sum(d.values())} meshes, {sum(t.values())} triangles (ready after {time.time() - t0:.0f} s)', flush=True)
for name, n in sorted(D.items(), key=lambda kv: -T[kv[0]])[:24]:
    print(f'   {n:3d} meshes {T[name]:7d} triangles  {name}')
