"""joining copies of models (cozy/melt.py): nothing may move, turn, change colour or get lost"""
import os
import sys
import time
import unittest
from pathlib import Path

import numpy as np

os.environ['COZY_ART'] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'game'))
from panda3d.core import BitMask32, LMatrix4f, NodePath, Vec3      # noqa: E402

from cozy import geo, melt      # noqa: E402


def ball(name='ball', n=40):
    b = geo.Builder(); a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = np.array([[np.cos(t) * r, np.sin(t) * r, h] for r, h in ((1, 0), (1, 1), (0.5, 2)) for t in a])
    f = [t for k in (0, n) for i in range(n) for t in ((k + i, k + (i + 1) % n, k + n + i), (k + (i + 1) % n, k + n + (i + 1) % n, k + n + i))]
    b.add(v, np.array(f), (0.8, 0.4, 0.2)); return b.node(name)


class Join(unittest.TestCase):
    def setUp(self):
        self.src = ball(); self.v, self.i = melt.corners(self.src)

    def test_corners_go_where_each_copy_stood(self):
        a = LMatrix4f.scaleMat(2, 2, 2) * LMatrix4f.rotateMat(70, Vec3(0.3, 0.5, 0.8).normalized()) * LMatrix4f.translateMat(5, -3, 2); b = LMatrix4f.translateMat(1, 1, 1)
        gn, top = melt.join([(self.src, a, (1, 1, 1)), (self.src, b, (1, 1, 1))], 'two'); v, i = melt.corners(gn); n = len(self.v)
        self.assertEqual((len(v), len(i), top), (2 * n, 2 * len(self.i), 1.0))
        for k in (0, n // 2, n - 1):
            p = a.xformPoint(Vec3(*[float(x) for x in self.v[k, :3]])); np.testing.assert_allclose(v[k, :3], [p.x, p.y, p.z], atol=1e-4)
        np.testing.assert_allclose(v[n:, :3], self.v[:, :3] + 1, atol=1e-5); np.testing.assert_array_equal(i[len(self.i):], self.i + n)

    def test_turn_does_what_the_transform_does_to_a_direction(self):
        a = LMatrix4f.scaleMat(3, 3, 3) * LMatrix4f.rotateMat(130, Vec3(0.6, -0.2, 0.5).normalized()); v, _ = melt.corners(melt.join([(self.src, a, (1, 1, 1))], 'one')[0])
        q = v[0, 9:13]; d = np.array([0.2, -0.7, 0.4]); got = d + 2 * np.cross(q[:3], np.cross(q[:3], d) + q[3] * d)      # the same sum as in look.py
        w = a.xformVec(Vec3(*[float(x) for x in d])) / 3; np.testing.assert_allclose(got, [w.x, w.y, w.z], atol=1e-4)

    def test_a_tint_brighter_than_one_stays_on_the_node(self):
        one = LMatrix4f.identMat(); gn, top = melt.join([(self.src, one, (1.2, 0.6, 1.2)), (self.src, one, (1, 1, 1))], 'tint'); v, _ = melt.corners(gn)
        c, o = int(v.view('<u4')[0, 6]), int(self.v.view('<u4')[0, 6]); self.assertAlmostEqual(top, 1.2)
        for sh, t in ((16, 1.2), (8, 0.6), (0, 1.2)):
            self.assertAlmostEqual((c >> sh & 255) * top, (o >> sh & 255) * t, delta=1.3)
        self.assertEqual(c >> 24, o >> 24)

    def test_many_corners_get_wide_numbers(self):
        k = 66000 // len(self.v) + 1; v, i = melt.corners(melt.join([(self.src, LMatrix4f.identMat(), (1, 1, 1))] * k, 'many')[0]); self.assertEqual(int(i.max()), len(v) - 1)


class Halos(unittest.TestCase):
    def test_all_lamps_of_a_colour_are_one_mesh(self):
        from panda3d.core import CardMaker
        from cozy import look
        from cozy.world import glow_texture
        root = NodePath('w'); cm = CardMaker('lampglow'); cm.setFrame(-1, 1, -1, 1)
        for i in range(5):
            n = root.attachNewNode(cm.generate()); n.setPos(i * 9, 0, 0); n.setScale(0.5); n.setTexture(glow_texture(128, (1.0, 0.7, 0.35))); look.additive(n)
        melt._halos(root, None); left = root.findAllMatches('**/lampglow'); self.assertEqual(len(left), 1); self.assertEqual(left[0].node().getGeom(0).getPrimitive(0).getNumFaces(), 10)
        b = left[0].getBounds(); self.assertGreater(b.getRadius(), 18)


class Order(unittest.TestCase):
    def test_same_triangles_in_a_kinder_order(self):
        import collections
        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'game' / 'tools')); import build_art
        n = 40; q = np.arange(n * n).reshape(n, n); a, b, c, d = [x.ravel() for x in (q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1])]; t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); np.random.default_rng(3).shuffle(t)
        idx, old = build_art.in_order(t.ravel(), n * n); back = old[idx].reshape(-1, 3)
        self.assertEqual(sorted(map(tuple, back.tolist())), sorted(map(tuple, t.tolist())))                    # none lost, none turned over

        def missed(i):
            q = collections.deque(maxlen=16); k = 0
            for v in i:
                if v not in q:
                    k += 1; q.append(v)
            return k / (len(i) / 3)
        self.assertLess(missed(idx.tolist()), 1.0); self.assertGreater(missed(t.ravel().tolist()), 2.0)


class Far(unittest.TestCase):
    def test_lighter_shares_corners_and_drops_triangles(self):
        g = ball(n=400).getGeom(0); few = melt.lighter(g, 0.35); a, b = g.getPrimitive(0).getNumFaces(), few.getPrimitive(0).getNumFaces()
        self.assertLess(b, 0.7 * a); self.assertGreater(b, 0); self.assertLess(few.getPrimitive(0).getMaxVertex(), g.getVertexData().getNumRows()); self.assertIsNone(melt.lighter(g, 1e-3))

    def test_far_and_back_again(self):
        root = NodePath('render'); cam = root.attachNewNode('cam'); w = type('W', (), {})(); w.node = root.attachNewNode('w'); w.R = 30.0; c = w.node.attachNewNode(ball('decor', 1200))
        tiny = w.node.attachNewNode(ball('speck')); tiny.setPos(9, 0, 0); c.setScale(8); tiny.hide(BitMask32.bit(5)); before = tiny.node().getDrawControlMask(); seen = lambda n: bool(n.node().getDrawShowMask() & BitMask32.bit(0))
        faces = lambda: c.node().getGeom(0).getPrimitive(0).getNumFaces(); full = faces(); base = type('B', (), {})(); base.render, base.cam = root, cam
        base.taskMgr = type('T', (), {'doMethodLater': lambda *a: None})(); fw = melt.FarWorlds(base, [w]); task = type('K', (), {'again': 1})()
        cam.setPos(900, 0, 0); fw.wait[0][2].result(); fw.tick(task); self.assertLess(faces(), full)
        self.assertTrue(seen(c)); self.assertFalse(seen(tiny)); tiny.hide(); tiny.show(); self.assertFalse(seen(tiny))           # the game's own hide and show do not bring a speck back
        fw.light.clear(); fw.tick(task); cam.setPos(60, 0, 0); fw.tick(task); self.assertEqual(faces(), full); self.assertTrue(seen(tiny)); self.assertEqual(tiny.node().getDrawControlMask(), before)

    def test_copies_of_a_model_are_read_and_thinned_once(self):
        """every visit to a town places new copies; the meshes kept for them must not grow (90 MB a visit before stage R11)"""
        from panda3d.core import CardMaker, NodePath
        from cozy import cities_art, melt
        first = NodePath(CardMaker('piece').generate()); home = NodePath('town'); one = cities_art.One(); one.light, one.step = True, 0.05
        def visit():
            n = first.copyTo(home); melt.corners(n.node()); one.thin('hol_box', n.node(), 'body', False); n.removeNode()
        visit(); kept = len(melt._raw), len(cities_art._thin)
        for _ in range(5):
            visit()
        self.assertEqual((len(melt._raw), len(cities_art._thin)), kept)


if __name__ == '__main__':
    unittest.main()
