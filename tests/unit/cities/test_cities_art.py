"""The new look of the cities: when it is on, which models it needs, and that a street's pieces add up."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

GAME = Path(__file__).resolve().parents[3] / 'game'
sys.path.insert(0, str(GAME))
from cozy import assets3d, cities_art as A  # noqa: E402


class City:
    chimneys = []


class Town:
    def __init__(self): self.city, self.things, self.low = City(), A.Things(False), False


def home(**k): return dict(dict(x=10.0, y=20.0, w=9.0, d=8.0, h=6.5, face=0, roof=1, wall=2, poster=False), **k)


class NewLook(unittest.TestCase):
    def setUp(self):
        old = os.environ.pop('COZY_OLD_CITY', None); self.addCleanup(lambda: old is not None and os.environ.__setitem__('COZY_OLD_CITY', old))

    def test_every_model_on_the_lists_is_shipped(self):
        have = {f.stem for f in (GAME / 'assets' / 'models').glob('*.bmz')}
        for city, names in A.NEEDED.items():
            with self.subTest(city):
                self.assertEqual(sorted(set(names) - have), [])

    def test_one_missing_model_brings_the_old_city_back(self):
        lost = A.NEEDED['cozy'][5]
        with mock.patch.object(assets3d, 'on', lambda: True), mock.patch.object(assets3d, 'load', lambda n: None if n == lost else object()):
            self.assertFalse(A.ready('cozy'))
        with mock.patch.object(assets3d, 'on', lambda: True), mock.patch.object(assets3d, 'load', lambda n: object()):
            self.assertTrue(A.ready('cozy')); self.assertFalse(A.ready('no such city'))

    def test_the_old_look_can_be_asked_for(self):
        with mock.patch.object(assets3d, 'on', lambda: True), mock.patch.object(assets3d, 'load', lambda n: object()), mock.patch.dict(os.environ, COZY_OLD_CITY='1'):
            self.assertFalse(A.ready('cozy'))


class House(unittest.TestCase):
    def pieces(self, **k): return A.house(Town(), home(**k), True)[0]

    def test_the_same_house_is_built_the_same_twice(self):
        self.assertEqual(repr(self.pieces()), repr(self.pieces()))

    def test_every_house_has_one_door_in_the_middle_of_its_front(self):
        for face, dx, dy in ((0, 0, -4), (90, 4, 0), (180, 0, 4), (270, -4, 0)):
            with self.subTest(face):
                doors = [p for p in self.pieces(face=face, x=10.0 + face) if p[0] == 'ket_g_door']; self.assertEqual(len(doors), 1)
                self.assertAlmostEqual(doors[0][1], 10.0 + face + dx, 3); self.assertAlmostEqual(doors[0][2], 20.0 + dy, 3)

    def test_a_poster_hangs_on_a_plain_wall(self):
        for i in range(30):
            P = self.pieces(poster=True, x=3.0 * i, h=5.5); up = [p for p in P if p[0].startswith('ket_u_') and abs(p[3] - A.G) < 1e-6]
            self.assertTrue(up); right = max((p for p in up if p[4] == 0), key=lambda p: p[1]); self.assertEqual(right[0], 'ket_u_plain')

    def test_cards_stand_for_the_walls_far_off(self):
        class S:
            def __init__(self): self.names = []

            def put(self, n, *a, **k): self.names.append(n)
        P = self.pieces(); far, mid, all_ = S(), S(), S(); A._bays(far, P, 'cards'); A._bays(mid, P, 'front'); A._bays(all_, P, 'all')
        self.assertFalse([n for n in far.names if n in A.WALLS]); self.assertEqual(sum(n.startswith('fket_') for n in all_.names), 0)
        self.assertIn('ket_g_door', mid.names); self.assertTrue([n for n in mid.names if n.startswith('fket_')]); self.assertLess(len(far.names), len(all_.names))



class Detail(unittest.TestCase):
    """the detailed steps come near you and go behind you"""
    def setUp(self):
        from panda3d.core import NodePath
        self.close = A.Close(); self.root = NodePath('town'); self.ladder = A.ladder(self.root, 0.0, 0.0, (20.0, 1000.0)); self.ladder.getChild(1).attachNewNode('light')
        self.close.add(0.0, 0.0, self.ladder, 0, lambda n: n.attachNewNode('fine') and 1)

    def steps(self): return [(self.ladder.node().getOut(i), self.ladder.node().getIn(i)) for i in range(2)]

    def test_the_light_step_shows_until_the_fine_one_is_there(self):
        self.assertEqual(self.steps()[1], (0.0, 1000.0))
        for _ in range(60): self.close.update(5.0, 0.0)
        self.assertEqual(self.steps(), [(0.0, 20.0), (20.0, 1000.0)]); self.assertEqual(self.ladder.getChild(0).getNumChildren(), 1)

    def test_it_is_thrown_away_far_behind_you(self):
        self.close.settle(0.0, 0.0); self.assertEqual(self.ladder.getChild(0).getNumChildren(), 1)
        self.close.settle(100.0, 0.0); self.assertEqual(self.ladder.getChild(0).getNumChildren(), 0); self.assertEqual(self.steps()[1], (0.0, 1000.0))

    def test_nothing_is_built_far_from_you(self):
        for _ in range(60): self.close.update(80.0, 0.0)
        self.assertEqual(self.ladder.getChild(0).getNumChildren(), 0); self.close.drop()


if __name__ == '__main__':
    unittest.main()
