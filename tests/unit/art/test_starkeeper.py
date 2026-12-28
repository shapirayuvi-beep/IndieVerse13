"""The title screen's table: it fits every window, the orrery takes the short way round, and the chosen thing stands in front."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'game'))
from cozy import starkeeper as S  # noqa: E402

ORRERY = dict(F=1483.0, px=1250.0, py=170.0, cy=-2.1, eye=1.62, r=0.5, z=0.982)
CABINET = (96, 674)


class Fit(unittest.TestCase):
    def test_no_window_shape_shows_an_edge_or_loses_the_cabinet(self):
        for ar in (4 / 3, 1.5, 1.6, 16 / 9, 1.85, 2.0, 21 / 9, 2.4, 32 / 9):
            k, left = S.fit(ar); right = left + 2 * 540 * ar / k
            self.assertGreaterEqual(k, 1.0); self.assertGreaterEqual(left, S.ROOM[0]); self.assertLessEqual(right, S.ROOM[0] + S.ROOM[2] + 1e-6)
            self.assertLess(left, CABINET[0]); self.assertGreater(right, CABINET[1])


class Turning(unittest.TestCase):
    def test_short_way_round(self):
        self.assertEqual([S.way(0, 1, 6), S.way(0, 5, 6), S.way(5, 0, 6), S.way(4, 1, 6), S.way(2, 2, 6)], [1, -1, 1, 3, 0])

    def test_every_choice_ends_in_front(self):
        turn, sel = 0, 0
        for to in (1, 5, 3, 0, 4, 4, 2):
            turn += S.way(sel, to, 6); sel = to; x, _, size, near = S.spot(ORRERY, to - turn)
            self.assertAlmostEqual(x, ORRERY['px'], places=6); self.assertAlmostEqual(size, 1.0); self.assertAlmostEqual(near, 1.0)

    def test_things_at_the_back_are_smaller_and_higher(self):
        front, back = S.spot(ORRERY, 0), S.spot(ORRERY, 3); self.assertLess(back[2], front[2]); self.assertLess(back[1], front[1]); self.assertAlmostEqual(back[3], 0.0)

    def test_ease_stays_between_its_ends(self):
        self.assertEqual([S.ease(-1), S.ease(0), S.ease(0.5), S.ease(1), S.ease(3)], [0, 0, 0.5, 1, 1])


if __name__ == '__main__':
    unittest.main()
