"""what the houses of a city hide is not drawn (cozy/hidden.py): nothing in sight may ever be switched off"""
import sys
import unittest
from pathlib import Path

import numpy as np

GAME = Path(__file__).resolve().parents[3] / 'game'; sys.path.insert(0, str(GAME))
from panda3d.core import GeomNode, NodePath          # noqa: E402
from cozy import hidden, melt          # noqa: E402


def world():
    """an empty field of 90 by 90 m with one wall, 6 m high, from x 30 to 60 and y 40 to 44"""
    h = np.full((60, 60), -50.0, np.float32); h[20:40, 27:29] = 6.0; return h


class Skyline(unittest.TestCase):
    def setUp(self): self.eye = (45.0, 20.0, 1.7); self.line = hidden.skyline(world(), 0.0, 0.0, self.eye)

    def see(self, *box): return bool(hidden.seen(self.line, self.eye, [box])[0])

    def test_behind_the_wall_is_hidden(self): self.assertFalse(self.see(44, 60, 46, 62, 3.0))
    def test_a_tower_behind_the_wall_is_seen(self): self.assertTrue(self.see(44, 60, 46, 62, 30.0))
    def test_beside_and_before_the_wall_is_seen(self): self.assertTrue(self.see(5, 60, 7, 62, 3.0)); self.assertTrue(self.see(44, 32, 46, 34, 1.0)); self.assertTrue(self.see(44, 2, 46, 4, 1.0))
    def test_half_out_is_seen(self): self.assertTrue(self.see(44, 60, 88, 62, 3.0))
    def test_what_is_next_to_you_is_always_seen(self): self.assertTrue(self.see(44, 22, 46, 23, 0.1))


class Slices(unittest.TestCase):
    def test_a_skyline_taken_in_parts_is_the_same(self):
        eye = (45.0, 20.0, 1.7); whole = hidden.skyline(world(), 0.0, 0.0, eye); parts = np.empty_like(whole); k = hidden.RAYS // hidden.SLICES
        [hidden.skyline(world(), 0.0, 0.0, eye, parts, q * k, q * k + k) for q in range(hidden.SLICES)]; self.assertEqual(hidden.RAYS % hidden.SLICES, 0); np.testing.assert_array_equal(whole, parts)


class Split(unittest.TestCase):
    def test_cutting_a_mesh_loses_nothing(self):
        from cozy.geo import Builder
        b = Builder()
        for x in (0.0, 30.0, 70.0):
            b.add(np.array([(x, 0, 0), (x + 1, 0, 0), (x, 1, 0)], float), np.array([(0, 1, 2)]), (1, 1, 1))
        root = NodePath('r'); n = root.attachNewNode(b.node('ground')); box = n.getTightBounds(); out = melt.split(n, 20.0)
        if out.getName() == 'parts':
            geoms = [g for q in out.findAllMatches('**/+GeomNode') for g in q.node().getGeoms()]; self.assertEqual(len(geoms), 3)
        else:
            geoms = list(out.node().getGeoms())
        self.assertEqual(sum(g.getPrimitive(0).getNumFaces() for g in geoms), 3); new = root.getTightBounds(); self.assertEqual((tuple(box[0]), tuple(box[1])), (tuple(new[0]), tuple(new[1])))


if __name__ == '__main__':
    unittest.main()
