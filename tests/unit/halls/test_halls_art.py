"""The new look of the halls: when it is on, what keeps quiet while a room is laid out, and which models it needs."""
import sys
import unittest
from pathlib import Path
from unittest import mock

GAME = Path(__file__).resolve().parents[3] / 'game'
sys.path.insert(0, str(GAME))
import numpy as np  # noqa: E402
from cozy import assets3d, halls_art  # noqa: E402

ROOMS = {'horror', 'pvp', 'open', 'cozy', 'puzzle', 'platformer', 'shop'}


class NewLook(unittest.TestCase):
    def test_every_room_has_a_builder_and_a_list_of_models(self):
        self.assertEqual(set(halls_art.BUILD), ROOMS); self.assertEqual(set(halls_art.NEEDED), ROOMS)

    def test_every_model_on_the_lists_is_shipped(self):
        have = {f.stem for f in (GAME / 'assets' / 'models').glob('*.bmz')}
        for room, names in halls_art.NEEDED.items():
            with self.subTest(room):
                self.assertEqual(sorted(set(names + halls_art.COMMON) - have), [])

    def test_one_missing_model_brings_the_old_room_back(self):
        lost = halls_art.NEEDED['cozy'][0]
        with mock.patch.object(assets3d, 'on', lambda: True), mock.patch.object(assets3d, 'load', lambda n: None if n == lost else object()):
            self.assertFalse(halls_art.ready('cozy')); self.assertTrue(halls_art.ready('pvp'))

    def test_the_old_look_never_asks_for_models(self):
        with mock.patch.object(assets3d, 'on', lambda: False):
            self.assertFalse(any(halls_art.ready(r) for r in ROOMS))


class Quiet(unittest.TestCase):
    def tearDown(self): halls_art.hush(False)

    def test_nil_swallows_any_drawing_order(self):
        n = halls_art.NIL
        self.assertIs(n.box(1, 2, 3).add(4)[5], n); self.assertIs(np.array([1.0, 2.0]) * n, n); self.assertIs(n + (1, 2), n); self.assertFalse(n); self.assertEqual(tuple(n), ())

    def test_a_hushed_module_speaks_again_afterwards(self):
        h = halls_art.Hush(np); halls_art.hush(True); self.assertIs(h.zeros(3), halls_art.NIL); halls_art.hush(False); self.assertEqual(h.zeros(3).shape, (3,))


if __name__ == '__main__':
    unittest.main()
