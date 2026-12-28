"""Every small game in the houses of Hollow Town and Prism City can be begun, won, lost and left (stage C3)."""
import random
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

GAME = Path(__file__).resolve().parents[3] / 'game'; sys.path.insert(0, str(GAME))
from cozy import townrooms as T          # noqa: E402  (first: the rooms of the other cities use it)
from cozy import hollowrooms as H, prismrooms as P          # noqa: E402


def hall():
    h = mock.MagicMock(); h.t = 0.0; h.paid, h.bests = [], {}; h.items, h.lamps, h.circles, h.walls, h.spin = [], [], [], [], []; h.count = lambda k: T.count(h, k); h.g.body.getH.return_value = 0.0
    h.reward.side_effect = lambda k, n, w: h.paid.append(k); h.best.side_effect = lambda k, v, low=True: (h.bests.setdefault(k, v), v); h.inside = lambda x, y, grow=0: -5.2 < x < 5.2 and 0 < y < 10.2; return h


def run(g, seconds, x, y, each=lambda: None, active=True):
    for _ in range(int(seconds / 0.02)):
        if active and not g.active:
            return
        g.update(0.02, NS(x=x, y=y, z=1.7)); each()


class Case(unittest.TestCase):
    def setUp(self):
        random.seed(5)
        for m, names in ((T, ('one',)), (H, ('one', 'light')), (P, ('one', 'ray', 'dots'))):
            for n in names:
                p = mock.patch.object(m, n, lambda *a, **k: mock.MagicMock()); p.start(); self.addCleanup(p.stop)


class HollowTown(Case):
    def test_a_candle(self):
        g = H.Dip(hall(), (0.8, 6)); g.start(); run(g, 90, 0.8, 5, lambda: g.active and abs(g.v - g.zone) < 0.02 and g.click()); self.assertFalse(g.active); self.assertEqual((g.h.paid, g.h.bests), (['dip'], {'dip': 10}))

    def test_leaving_the_wax(self): g = H.Dip(hall(), (0.8, 6)); g.start(); run(g, 1, 0.8, 0.5); self.assertFalse(g.active); self.assertEqual(g.h.paid, [])

    def test_the_bean(self):
        g = H.Cups(hall(), (0, 5.8), 0.8); g.start(); run(g, 120, 0, 4.8, lambda: g.phase == 'pick' and g.pick(g.slot[g.under])); self.assertFalse(g.active); self.assertEqual((g.h.paid, g.h.bests), (['cups'], {'cups': 3}))

    def test_the_wrong_cup_every_time(self):
        g = H.Cups(hall(), (0, 5.8), 0.8); g.start(); run(g, 120, 0, 4.8, lambda: g.phase == 'pick' and g.pick((g.slot[g.under] + 1) % 3)); self.assertFalse(g.active); self.assertEqual(g.h.paid, [])

    def test_three_clocks(self):
        g = H.Hours(hall(), ((-1, 11), (0, 11), (1, 11)), 1.4); g.start()
        for i in range(3):
            while g.active and g.v[i] != g.want[i]:
                g.turn(i)
        if g.active:          # all three stood right before the last was looked at
            [g.turn(0) for _ in range(12)]
        self.assertFalse(g.active); self.assertEqual(g.h.paid, ['hours'])

    def test_the_choir(self):
        g = H.Choir(hall(), [(i, 10) for i in range(5)]); order = sorted(range(5), key=lambda i: g.q[i][0]); g.light(order[0]); g.light(order[2]); self.assertEqual(g.lit, []); [g.light(i) for i in order]; self.assertEqual(g.h.paid, ['choir']); run(g, 12, 0, 9, active=False); self.assertLessEqual(g.sing, 0)


class PrismCity(Case):
    def test_the_light_finds_the_crystal_only_one_way(self):
        g = P.Beam(hall()); good = []
        for n in range(64):
            g.k = [n % 4, n // 4 % 4, n // 16]
            if g._trace():
                good.append(tuple(g.k))
        self.assertEqual(good, [P.Beam.OK]); g.k = [P.Beam.OK[0] - 1, *P.Beam.OK[1:]]; g.action(('turn', 0)); self.assertEqual(g.h.paid, ['beam'])

    def test_five_wires(self):
        g = P.Wires(hall(), (3.6, 6.6, -60)); g.start(); before = len(g.h.items)
        g.plug((g.want[0] + 1) % 3); self.assertEqual(g.n, 0)
        while g.active:
            g.plug(g.want[g.n])
        self.assertEqual(g.h.paid, ['wires']); self.assertEqual(len(g.h.items), before - 3)

    def test_leaving_the_clinic(self): g = P.Wires(hall(), (3.6, 6.6, -60)); g.start(); run(g, 1, -4, 1); self.assertFalse(g.active); self.assertEqual(g.h.items, [])

    def test_ten_lights(self):
        g = P.Echoes(hall(), (0, 10.6)); g.start(); run(g, 200, 0, 9, lambda: not g.show_ and g.active and g.press(g.tune[g.at])); self.assertFalse(g.active); self.assertEqual((g.h.paid, g.h.bests), (['echoes'], {'echoes': 10}))

    def test_a_wrong_light(self): g = P.Echoes(hall(), (0, 10.6)); g.start(); run(g, 20, 0, 9, lambda: g.show_ or g.press((g.tune[0] + 1) % 4)); self.assertFalse(g.active); self.assertEqual(g.h.paid, [])

    def test_the_pot_sings(self): g = P.Spice(hall(), (0, 4.4)); g.start(); run(g, 90, 0, 4, lambda: g.active and abs(g.v - g.zone) < 0.02 and g.click()); self.assertFalse(g.active); self.assertEqual((g.h.paid, g.h.bests), (['spice'], {'spice': 8}))

    def test_three_true_doors(self):
        g = P.Doors(hall(), ((-3.7, 8.3, 47), (-1.3, 9.6, 0), (1.3, 9.6, 0), (3.7, 8.3, -47))); g.start(); g.pick(g.right); g.pick((g.right + 1) % 4); self.assertEqual(g.n, 0); [g.pick(g.right) for _ in range(3)]; self.assertFalse(g.active); self.assertEqual(g.h.paid, ['doors'])

    def test_three_wheels(self):
        g = P.Wheels(hall(), ((-1.35, 1.5), (0.1, 1.75), (1.12, 1.6))); g.action(('take', 1)); run(g, .1, 0, 5, active=False); g.action(('peg', 0)); self.assertEqual(g.on, [None] * 3); g.action(('peg', 1)); [(g.action(('take', i)), g.action(('peg', i))) for i in (0, 2)]
        self.assertEqual((g.on, g.h.paid), ([0, 1, 2], ['wheels'])); run(g, 1, 0, 5, active=False); self.assertGreater(g.turn, 0)

    def test_the_kite_and_bernard(self):
        g = P.Sky(hall(), (0, 5.8)); [(g.look(), g.turn()) for _ in range(5)]; self.assertEqual(set(g.h.paid), {'kite', 'bernard'})

    def test_the_floor_sings_back(self):
        spots = tuple((i * 2.0, 4.0) for i in range(5)); g = P.Stones(hall(), spots)
        for i in (0, 1, 2, 3):
            g.update(0.02, NS(x=i * 2.0, y=4.0, z=1.7)); g.update(0.02, NS(x=i * 2.0 + 1, y=4.0, z=1.7))
        self.assertEqual(g.h.paid, ['stones'])

    def test_three_lenses(self): g = P.Grind(hall(), (2.4, 7.2)); g.start(); run(g, 60, 2.4, 6.5, lambda: g.wait <= 0 and g.active and abs(g.v - g.zone) < 0.012 and g.click()); self.assertFalse(g.active); self.assertEqual((g.h.paid, g.h.bests), (['grind'], {'grind': 6}))

    def test_lenses_ground_too_long_end_too(self): g = P.Grind(hall(), (2.4, 7.2)); g.start(); run(g, 90, 2.4, 6.5); self.assertFalse(g.active); self.assertEqual(g.h.paid, [])


if __name__ == '__main__':
    unittest.main()
