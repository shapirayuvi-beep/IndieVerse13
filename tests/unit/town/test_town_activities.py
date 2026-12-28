"""The four small games in the houses of Kettleton can be begun, won, lost and left (stage C2)."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

GAME = Path(__file__).resolve().parents[3] / 'game'; sys.path.insert(0, str(GAME))
from cozy import townrooms as T          # noqa: E402


def hall():
    h = mock.MagicMock(); h.t = 0.0; h.paid, h.bests = [], {}; h.reward.side_effect = lambda k, n, w: h.paid.append(k)
    h.best.side_effect = lambda k, v, low=True: (h.bests.setdefault(k, v), v); h.bells = [mock.MagicMock() for _ in range(5)]; return h


def run(g, seconds, x, y, each=lambda: None):
    for _ in range(int(seconds / 0.02)):
        if not g.active:
            return
        g.h.t += 0.02; g.update(0.02, NS(x=x, y=y, z=0.0)); each()


class Games(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(T, 'one', lambda *a, **k: mock.MagicMock()); p.start(); self.addCleanup(p.stop)

    def test_golden_loaves(self):
        g = T.Bake(hall(), (4, 7), (3, 11)); g.start(); run(g, 60, 3, 9, lambda: g.wait <= 0 and abs(g.v - g.zone) < 0.012 and g.click()); self.assertFalse(g.active); self.assertEqual(g.h.bests, {'bake': 6}); self.assertEqual(g.h.paid, ['bake'])

    def test_burnt_loaves_end_too(self):
        g = T.Bake(hall(), (4, 7), (3, 11)); g.start(); run(g, 90, 3, 9); self.assertFalse(g.active); self.assertEqual(g.h.paid, [])

    def test_walking_away_from_the_oven_stops_it(self):
        g = T.Bake(hall(), (4, 7), (3, 11)); g.start(); run(g, 1, 3, 1); self.assertFalse(g.active); self.assertEqual(g.h.bests, {})

    def test_a_vase(self):
        g = T.Throw(hall(), (0, 8)); g.start(); run(g, 90, 0, 7, lambda: g.active and abs(g.v - g.zone) < 0.03 and g.click()); self.assertFalse(g.active); self.assertEqual(g.h.bests, {'throw': 0}); self.assertEqual(g.h.paid, ['throw'])

    def test_a_miss_sinks_the_clay_but_never_below_the_wheel(self):
        g = T.Throw(hall(), (0, 8)); g.start(); g.point(0.0); g.click(); self.assertEqual((g.hits, g.miss, g.active), (0, 1, True))

    def test_letters(self):
        g = T.Sort(hall()); g.start()
        while g.active:
            g.put(g.sack[0][0])
        self.assertEqual((g.right, g.wrong), (9, 0)); self.assertIn('sort', g.h.paid)

    def test_letters_have_an_end_when_nothing_is_done(self):
        g = T.Sort(hall()); g.start(); run(g, 70, 0, 5); self.assertFalse(g.active); self.assertEqual(g.h.paid, [])

    def test_all_seven_bells(self):
        g = T.Bells(hall()); g.start(); run(g, 200, 0, 8, lambda: not g.show_ and g.active and g.bell(g.tune[g.at])); self.assertFalse(g.active); self.assertEqual(g.h.bests, {'bells': 7}); self.assertEqual(g.h.paid, ['bells'])

    def test_a_wrong_bell_ends_the_tune(self):
        g = T.Bells(hall()); g.start(); run(g, 10, 0, 8, lambda: g.show_ or g.bell((g.tune[0] + 1) % 5)); self.assertFalse(g.active); self.assertEqual(g.h.paid, []); self.assertEqual(g.at, 0)


if __name__ == '__main__':
    unittest.main()
