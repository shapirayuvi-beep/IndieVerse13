"""Blender models: the textured shader stays in step with the world shader, and models load, stand up right and fall back."""
import sys
import unittest
from pathlib import Path

GAME = Path(__file__).resolve().parents[3] / 'game'
sys.path.insert(0, str(GAME))
import numpy as np  # noqa: E402
from panda3d.core import LODNode, NodePath, Vec3  # noqa: E402
from cozy import assets3d, data, hearth_art, home_art, look, store  # noqa: E402

MODELS = sorted(f.stem for f in (GAME / 'assets' / 'models').glob('*.bmz'))


class TexturedShader(unittest.TestCase):
    def test_every_change_to_the_world_shader_is_found(self):
        fs = look._textured_fs()                 # raises if the text it replaces is gone
        self.assertIn('nrmTex', fs)
        self.assertNotIn('uniform float metal;', fs)


class Models(unittest.TestCase):
    def test_a_missing_model_gives_none(self):
        self.assertIsNone(assets3d.place(NodePath('r'), 'no_such_model', (0, 0, 0)))

    def test_all_models_load_with_images_and_lighter_far_meshes(self):
        self.assertTrue(MODELS)
        for name in MODELS:
            with self.subTest(name):
                n = assets3d.load(name)
                self.assertIsNotNone(n)
                self.assertIsInstance(n.find('**/+LODNode').node(), LODNode)
                tris = [sum(g.getPrimitive(0).getNumFaces() for q in c.findAllMatches('**/+GeomNode') for g in q.node().getGeoms()) for c in n.find('**/+LODNode').getChildren()]
                self.assertEqual(tris, sorted(tris, reverse=True))

    def test_things_that_stand_have_their_foot_near_zero(self):
        for name, low in (('hearth_rock', 0.6), ('hearth_door', 0.6), ('hearth_lamp', 0.6), ('hearth_cabin', 0.6), ('hearth_pad', 0.7), ('great_tree', 1.6), ('hearth_tree', 0.8)):
            with self.subTest(name):
                lo, hi = assets3d.load(name).getTightBounds()
                self.assertLess(abs(lo.z), low); self.assertGreater(hi.z, 1.5)

    def test_the_ship_has_every_slot_a_paint_job_can_change(self):
        n = assets3d.load('ship_acorn')
        for slot in assets3d.PAINTED:
            self.assertFalse(n.find('**/' + slot).isEmpty(), slot)
        lo, hi = n.getTightBounds()
        self.assertAlmostEqual(lo.z, -1.95, delta=0.08)        # the feet touch the pad

    def test_the_parts_that_move_turn_round_their_own_joint(self):
        n = assets3d.load('traveller')
        self.assertAlmostEqual(n.find('**/part_head').getZ(), 0.64, places=3)
        self.assertAlmostEqual(n.find('**/part_arm').getZ(), 0.5, places=3)

    def test_place_puts_the_models_up_along_the_given_up(self):
        M = np.array([[0., 0, 1], [1, 0, 0], [0, 1, 0]])        # its z axis points along world x
        n = assets3d.place(NodePath('r'), 'hearth_door', (5, 0, 0), M)
        lo, hi = n.getTightBounds(n.getParent())
        self.assertGreater(hi.x, 6.5)


class Cabin(unittest.TestCase):
    """stage R3: the cabin inside, the furniture of the Star Shop, the keepsakes and the old places"""
    def test_every_model_the_cabin_needs_is_there(self):
        for n in home_art.NEEDED + hearth_art.PLACES:
            with self.subTest(n):
                self.assertIsNotNone(assets3d.load(n))

    def test_everything_sold_has_a_model(self):
        for i in store.ITEMS:
            if i['cat'] == 'cabin':
                self.assertIn(i['ref'], home_art.DECOR); self.assertTrue((GAME / 'assets' / 'shop' / 'art' / (store.preview_name(i['id']) + '.jpg')).exists(), i['id'])
        for it in data.SHOP_ITEMS:
            self.assertTrue(it[0] in home_art.KEEP or it[3] in home_art.KEEP_KIND, it[0])

    def test_furniture_stands_on_the_floor_and_fits_under_the_beams(self):
        for n in ('home_sofa', 'home_armchair', 'home_bed', 'home_desk', 'home_library', 'home_cabinet', 'home_case', 'home_startable', 'home_tv') + tuple('decor_' + d for d in home_art.DECOR):
            with self.subTest(n):
                lo, hi = assets3d.load(n).getTightBounds(); self.assertLess(abs(lo.z), 0.12); self.assertLess(hi.z, home_art.H); self.assertGreater(hi.z, 0.4)

    def test_melting_keeps_places_and_saves_draws(self):
        s = home_art.Set(); k = 6
        for i in range(k):
            s.put('home_stool', 2.0 * i, 3.0, 0, 90)
        r = NodePath('r'); self.assertEqual(s.melt(r), 1); lo, hi = r.getTightBounds(); a, b = assets3d.load('home_stool').getTightBounds()
        self.assertAlmostEqual((lo.x + hi.x) / 2, 2.0 * (k - 1) / 2, delta=0.1); self.assertAlmostEqual((lo.y + hi.y) / 2, 3.0, delta=0.1); self.assertAlmostEqual(hi.z, b.z, delta=0.01)        # b also counts the lighter far meshes

    def test_the_wall_joints_meet_and_leave_the_boards_free(self):
        for row in (home_art.BACK, home_art.FRONT):
            self.assertEqual((row[0], row[-1]), (-home_art.W, home_art.W)); self.assertEqual(list(row), sorted(row)); self.assertEqual(len(row), 9)
        self.assertFalse([x for x in home_art.BACK if abs(x) < 2.1]); self.assertFalse([x for x in home_art.FRONT if -2.4 < x < 0.4])

    def test_the_shade_is_under_the_furniture(self):
        s = home_art.Set(); s.put('home_bed', 0, 0); t = s.shadows(); a = np.frombuffer(bytes(t.getRamImage()), np.uint8).reshape(t.getYSize(), t.getXSize(), 4)[..., 3]
        self.assertGreater(int(a[a.shape[0] // 2, a.shape[1] // 2]), 150); self.assertLess(int(a[a.shape[0] // 2, a.shape[1] // 4]), 30)


class Library(unittest.TestCase):
    """stage R2: the shared village pieces"""
    def test_every_model_hearth_needs_is_there(self):
        for n in hearth_art.NEEDED + tuple(n for k in hearth_art.KINDS.values() for n in k[0]) + ('travel_gate',):
            with self.subTest(n):
                self.assertIsNotNone(assets3d.load(n))

    def test_things_seen_often_have_four_shapes(self):
        for kind in ('broadleaf', 'bush', 'rock_group', 'rock'):
            self.assertGreaterEqual(len(set(hearth_art.KINDS[kind][0])), 4, kind)

    def test_the_gate_ring_turns_round_its_own_middle_and_leaves_room_to_walk(self):
        n = assets3d.load('travel_gate'); r = n.find('**/part_ring'); lo, hi = r.getTightBounds(r)
        self.assertAlmostEqual(r.getZ(), 2.2, places=3); self.assertLess(abs(lo.x + hi.x), 0.12); self.assertLess(abs(lo.z + hi.z), 0.12)
        self.assertGreater(hi.x, 1.6)

    def test_an_arrow_points_at_its_place(self):
        d = np.array([0., 0, 1]); B = np.eye(3)
        for t, deg in (((1, 0, 1), 0), ((0, 1, 1), 90), ((-1, 0, 1), 180), ((0, -2, 1), -90)):
            self.assertAlmostEqual(hearth_art.bearing(d, B, np.array(t, float)), deg, places=5)


class Shaders(unittest.TestCase):
    def test_leaf_and_ground_shaders_stay_in_step_with_the_world_shader(self):
        self.assertIn('discard', look._leaf_fs())                 # both raise if the text they replace is gone
        self.assertNotIn('gl_FrontFacing', look._leaf_fs())
        self.assertIn('trodden', look._ground_fs()); self.assertNotIn('discard', look._blade_fs())


class Walking(unittest.TestCase):
    class Planet:
        id = 'hearth'

    def test_a_walker_is_pushed_out_of_a_trunk_and_keeps_height(self):
        p = self.Planet(); hearth_art.block(p, (0, 0, 30.0), 1.0)
        out = hearth_art.push_out(p, Vec3(0.4, 0, 31.7), r=0.35)
        self.assertAlmostEqual((out - Vec3(0, 0, 31.7)).length(), 1.35, delta=0.05)
        self.assertAlmostEqual(out.z, 31.7, delta=0.1)

    def test_a_walker_outside_or_on_a_planet_without_models_is_left_alone(self):
        p = self.Planet(); q = Vec3(3, 0, 31.7)
        self.assertEqual(hearth_art.push_out(p, q), q)
        hearth_art.block(p, (0, 0, 30.0), 1.0)
        self.assertEqual(hearth_art.push_out(p, q), q)


if __name__ == '__main__':
    unittest.main()
