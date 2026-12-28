"""Stage R7: the nine Blender ships. Run: py -3.13 -m unittest discover -s tests/unit -t ."""
import os
import sys
import unittest
from pathlib import Path

GAME = Path(__file__).resolve().parents[3] / 'game'
sys.path.insert(0, str(GAME))
from panda3d.core import GeomNode, NodePath, Vec3  # noqa: E402
from cozy import assets3d, ships  # noqa: E402

SLOTS = ('hull', 'hull2', 'trim', 'accent', 'dark')


def triangles(n):
    return sum(g.getPrimitive(i).getNumPrimitives() for c in [n, *n.findAllMatches('**/+GeomNode')] if isinstance(c.node(), GeomNode) for g in c.node().getGeoms() for i in range(g.getNumPrimitives()))


class ShipModels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = os.environ.get('COZY_ART'); os.environ['COZY_ART'] = '1'

    @classmethod
    def tearDownClass(cls):
        os.environ.pop('COZY_ART') if cls.before is None else os.environ.__setitem__('COZY_ART', cls.before)

    def test_every_design_has_a_model(self):
        for d in ships.DESIGNS:
            self.assertIn(d[0], ships.NEW); self.assertIsNotNone(ships.model(d[0]), d[0])

    def test_names_prices_and_ids_are_unchanged(self):
        self.assertEqual({d[0]: d[2] for d in ships.DESIGNS}, {'acorn': 0, 'manta': 1400, 'needle': 1800, 'lantern': 1600, 'whale': 2400, 'saucer': 1500, 'bumble': 1200, 'prism': 3000, 'teapot': 2000})
        self.assertEqual([p[0] for p in ships.PAINTS], ['factory', 'midnight', 'sakura', 'mint', 'ember', 'royal', 'aurora', 'snow'])

    def test_triangle_budget(self):
        for d in ships.NEW:
            n = NodePath(ships.build(d)[0]); t = triangles(n)
            self.assertTrue(18000 <= t <= 41000, f'{d}: {t} triangles')

    def test_far_ship_is_light_and_only_for_the_shop(self):
        n = NodePath(ships.build('whale', 'factory', far=9.0)[0]); far = n.find('**/far')
        self.assertFalse(far.isEmpty()); self.assertLess(triangles(far), 4500)
        self.assertTrue(NodePath(ships.build('whale')[0]).find('**/far').isEmpty())

    def test_every_colour_of_a_paint_job_reaches_the_ship(self):
        for d in ships.NEW:
            src = ships.model(d)
            for s in SLOTS:
                found = [*src.findAllMatches('**/' + s), *src.findAllMatches('**/part_*.' + s)]
                self.assertTrue(found, f'{d} has nothing in {s}')

    def test_moving_parts_are_there(self):
        for d, new in ships.NEW.items():
            m = ships.Moving(NodePath(ships.build(d)[0]), d)
            for part in new['moves']:
                self.assertIn(part, m.parts, d)
            self.assertEqual(sum(p.startswith('leg') for p in m.parts), 3, d); self.assertEqual(sum(p.startswith('shin') for p in m.parts), 3, d)
            self.assertTrue(any(p.startswith('nozzle') for p in m.parts), d)

    def test_standing_feet_touch_the_ground_and_folded_legs_are_higher(self):
        for d in ships.NEW:
            top = NodePath('t'); n = top.attachNewNode(ships.build(d)[0]); m = ships.Moving(n, d)
            low = min(c.getTightBounds(top)[0].z for k, (c, _, _) in m.parts.items() if k.startswith('shin'))
            self.assertAlmostEqual(low, -1.95, delta=0.06, msg=d); m.legs(0.0)
            up = min(c.getTightBounds(top)[0].z for k, (c, _, _) in m.parts.items() if k.startswith('shin'))
            self.assertGreater(up, low + 0.2, d); m.legs(1.0)
            self.assertAlmostEqual(min(c.getTightBounds(top)[0].z for k, (c, _, _) in m.parts.items() if k.startswith('shin')), low, places=3)

    def test_legs_fold_and_come_back_with_time(self):
        n = NodePath(ships.build('acorn')[0]); m = ships.Moving(n, 'acorn')
        for _ in range(120): m.pose(1 / 60, 0.0, False, 0, 0, 0, 1)
        self.assertEqual(m.down, 0.0)
        for _ in range(120): m.pose(1 / 60, 0.0, True, 0, 0, 0, 0)
        self.assertEqual(m.down, 1.0)

    def test_wild_input_keeps_the_parts_in_reach(self):
        n = NodePath(ships.build('manta')[0]); m = ships.Moving(n, 'manta')
        for i in range(400): m.pose(0.5 if i % 7 == 0 else 1 / 60, i / 60, False, (-1) ** (i // 30) * 9000, 9000, 1e5, 1.6)
        for k, (c, ax, _) in m.parts.items():
            if ax is None:
                self.assertLess(max(abs(v) for v in c.getHpr()), 45, k)

    def test_flame_sits_at_every_engine(self):
        for d, new in ships.NEW.items():
            f = NodePath(ships.flame('ion', d)); eng = Vec3(*ships.build(d)[2]); at = sorted(tuple(round(v, 3) for v in eng + p.getPos()) for p in f.findAllMatches('plume'))
            self.assertEqual(at, sorted(tuple(round(float(v), 3) for v in p) for p, _ in new['mouths']), d)

    def test_old_ship_when_the_new_look_is_off_or_a_file_is_missing(self):
        keep = os.environ.pop('COZY_ART')
        try:
            self.assertIsNone(ships.model('manta')); self.assertGreater(triangles(NodePath(ships.build('manta')[0])), 50)
        finally:
            os.environ['COZY_ART'] = keep
        was = assets3d._cache.get('ship_manta'); assets3d._cache['ship_manta'] = None
        try:
            lit, glow, eng = ships.build('manta', 'royal'); self.assertTrue(lit.getName().startswith('ship-manta')); self.assertEqual(len(eng), 3)
        finally:
            assets3d._cache['ship_manta'] = was

    def test_every_paintable_colour_knows_what_it_was_baked_with(self):
        for d in ships.NEW:
            src = ships.model(d)
            for s in SLOTS:
                self.assertRegex(src.getTag('base_' + s), '^#[0-9a-f]{6}$', (d, s))
            self.assertLessEqual(set(src.getTag('mask').split()), set(SLOTS), d)


class ShopPictures(unittest.TestCase):
    def test_every_item_with_a_model_has_its_new_picture(self):
        from cozy import store
        for it in store.ITEMS:
            if it['cat'] != 'keepsakes':
                f = GAME / 'assets' / 'shop' / 'art' / (store.preview_name(it['id']) + '.jpg'); self.assertTrue(f.exists() and f.stat().st_size > 9000, f.name)
                self.assertTrue((GAME / 'assets' / 'shop' / (store.preview_name(it['id']) + '.png')).exists(), 'the old picture stays for the old look')


if __name__ == '__main__':
    unittest.main()
