"""Life._turn: who moves in which picture. Time must never get lost, people near you move in every picture, and everybody gets a first turn at once.

    cd game && py -3.13 ../tests/unit/cities/test_turns.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'game'))
from panda3d.core import NodePath          # noqa: E402
from cozy.citylife import Life          # noqa: E402

DT = 1 / 64


def turns(x, gone=False, pictures=240, i=0):
    """the times somebody at x gets, picture by picture, with the player at 0, 0"""
    life = Life.__new__(Life); n = NodePath('w'); n.setPos(x, 0, 0); w = dict(node=n); out = []
    for k in range(pictures):
        life.beat = k + 1; out.append(life._turn(w, i, 0.0, 0.0, DT, {n} if gone else ()))
    return out, w


class Turns(unittest.TestCase):
    def test_near_you_in_every_picture(self):
        self.assertTrue(all(q == DT for q in turns(10)[0]))

    def test_the_first_picture_is_for_everybody(self):
        for x in (10, 40, 80, 300):
            for i in range(12):
                self.assertGreater(turns(x, i=i)[0][0], 0)

    def test_farther_off_less_often(self):
        n = [sum(q > 0 for q in turns(x)[0]) for x in (10, 40, 80, 300)]; self.assertEqual(n, sorted(n, reverse=True)); self.assertLess(n[-1], 30)

    def test_out_of_sight_less_often_unless_beside_you(self):
        self.assertLess(sum(q > 0 for q in turns(20, gone=True)[0]), 30); self.assertEqual(sum(q > 0 for q in turns(5, gone=True)[0]), 240)

    def test_no_time_gets_lost(self):
        for x in (10, 40, 80, 300):
            out, w = turns(x); self.assertAlmostEqual(sum(out) + w['late'], 240 * DT, places=6)

    def test_never_long_without_a_turn(self):
        life = Life.__new__(Life); n = NodePath('w'); n.setPos(300, 0, 0); w = dict(node=n); got = []
        for k in range(20):
            life.beat = k + 1; got.append(life._turn(w, 5, 0.0, 0.0, 0.3, ()))
        self.assertFalse(any(a == b == 0.0 for a, b in zip(got, got[1:])))


if __name__ == '__main__':
    unittest.main()
