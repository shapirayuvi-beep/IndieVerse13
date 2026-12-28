"""Unit tests for the lights of a night city (game/cozy/nightlight.py). Run: py -3.13 tests/unit/cities/test_nightlight.py"""
import os
import sys
import unittest

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'game')); sys.path.insert(0, os.getcwd())
import numpy as np
from panda3d.core import Plane, Point3, Vec3

from cozy import nightlight as N


class Town:
    y0, D, genre = 0.0, 200.0, 'puzzle'


def flat(a, out, up): return (a, out, up)


class Lights(unittest.TestCase):
    def test_quad_corners_and_facing(self):
        s = N.Sheets(); s.quad((1, 2, 3), (2, 0, 0), (0, 0, 4), (1, 0, 0))
        self.assertEqual([v[:3] for v in s.V], [(1, 2, 3), (3, 2, 3), (3, 2, 7), (1, 2, 7)]); self.assertEqual(s.V[0][3:6], (0, -1, 0)); self.assertEqual(len(s.F), 2)

    def test_pool_fades_to_nothing(self):
        s = N.Sheets(); s.pool(0, 0, 0, 2, 2, (1, 1, 1), 0.5)
        self.assertEqual(s.V[0][9], 0.5); self.assertTrue(all(v[9] == 0 for v in s.V if v[0] ** 2 + v[1] ** 2 > 3.99)); self.assertLess(max(max(f) for f in s.F), len(s.V))

    def test_every_window_lies_inside_its_bay(self):
        for name, slots in N.GLASS.items():
            for x0, x1, z0, z1 in slots:
                self.assertTrue(-1.55 <= x0 < x1 <= 1.55 and 0 <= z0 < z1 <= 6.0, name)

    def test_same_lights_every_time(self):
        got = []
        for _ in range(2):
            t = N.NightLights(Town(), False); [t.bay('u_grid', flat, 0, 1.0, 1.0, True) for _ in range(20)]; got.append((t.panes.V, t.bright.V))
        self.assertEqual(*got); self.assertTrue(got[0][0]); self.assertEqual(len(got[0][0]), len(got[0][1]))          # what glows in the street glows in the mirror

    def test_unknown_wall_has_no_windows(self):
        t = N.NightLights(Town(), False); t.bay('u_prism', flat, 0, 1.0, 1.0, True); self.assertFalse(t.panes.V)

    def test_mesh_has_all_its_corners(self):
        s = N.Sheets(); s.box(0, 0, 0, 1, 2, 3, (1, 1, 1)); n = s.node('box'); lo, hi = n.getTightBounds(); self.assertEqual((lo, hi), (Point3(0), Point3(1, 2, 3)))

    def test_wet_shader_fits_the_world_shader(self):
        self.assertIn('mirTex', N._wet_fs(3))          # its assertions fail when the paving's shader changes under it

    def test_far_windows_lie_before_their_wall(self):
        N._GLOWS['test_wall'] = (np.array([(-0.5, 0.035, 1.0), (0.5, 0.035, 1.0), (0.5, -0.4, 2.0)], np.float32), np.ones((3, 3), np.float32), np.array([(0, 1, 2)], np.uint32)); self.addCleanup(N._GLOWS.pop, 'test_wall')
        piece = lambda dg, **kw: ('test_wall', 10.0, 20.0, 3.0, dg, None, kw)
        V, F = N.lamplit([[piece(0), piece(90), piece(0, glow=False)]], False); self.assertEqual((V.shape, F.max()), ((6, 12), 5))
        np.testing.assert_allclose(V[0, :3], (9.5, 19.97, 4.0), atol=1e-5); np.testing.assert_allclose(V[2, :3], (10.5, 19.6, 5.0), atol=1e-5)          # 3.5 cm behind the wall becomes 3 cm before it; what stands out stays
        np.testing.assert_allclose(V[3, :3], (10.03, 19.5, 4.0), atol=1e-5); self.assertIsNone(N.lamplit([[piece(0, glow=False)]], False))

    def test_every_mood_is_whole(self):
        for name, m in N.MOODS.items():
            self.assertEqual(set(m), set(N.MOODS['puzzle']), name)

    def test_mirror_plane(self):
        m = Plane(Vec3(0, 0, 1), Point3(0, 0, 0.02)).getReflectionMat(); p = m.xformPoint(Point3(1, 2, 1.72)); self.assertAlmostEqual(p.z, -1.68, 4)


if __name__ == '__main__':
    unittest.main()
