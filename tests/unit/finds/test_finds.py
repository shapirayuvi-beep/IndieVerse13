"""Finding a game for somebody, the letters, the trailers' words, and the plain numbers of the new activities. Run from the project root: py -3.13 -m unittest discover -s tests/unit/finds"""
import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'game'))
from cozy import halls_art  # noqa: E402,F401  (first: the rooms lean on it)
from cozy import alps, finds, kettleplay, reel  # noqa: E402
from cozy.data import GAMES  # noqa: E402


class Finds(unittest.TestCase):
    def test_every_game_has_words_that_exist(self):
        for q in GAMES:
            self.assertIn(q[0], finds.TAGS)
            self.assertLessEqual(finds.tags(q[0]), set(finds.SAYS), q[0])

    def test_the_wish_comes_first(self):
        for tag in ('calm', 'scary', 'fast', 'clever', 'wander', 'story', 'funny'):
            self.assertIn(tag, finds.tags(finds.rank({}, (tag,), dice=random.Random(1))[0]), tag)

    def test_not_the_same_game_again_and_again(self):
        save = {}; got = [finds.match(save, ('calm',), dice=random.Random(2)) for _ in range(6)]
        self.assertEqual(len(set(got)), 6)

    def test_what_you_own_is_not_offered(self):
        owned = [q[0] for q in GAMES if 'scary' in finds.tags(q[0])]
        self.assertNotIn(finds.match(dict(owned=owned), ('scary',)), owned)

    def test_only_true_things_are_said(self):
        for q in GAMES:
            self.assertTrue(finds.why(q[0]))
            self.assertNotIn('shivers', finds.why(q[0], ('scary',)) if 'scary' not in finds.tags(q[0]) else '')

    def test_a_letter_for_every_game(self):
        self.assertEqual(set(kettleplay.MAIL), {q[0] for q in GAMES})

    def test_trailer_words_fit(self):
        for q in GAMES:
            L = reel.lines(finds.GAME[q[0]]['blurb']); self.assertTrue(1 <= len(L) <= 3, L)


class Mountains(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.np = np; self.box = (-150.0, 100.0, 150.0, 400.0); a = np.arange(-400, 401, 6.0); self.X, self.Y = np.meshgrid(a, a + 250, indexing='ij'); self.Z = alps.height(self.X, self.Y, np.zeros_like(self.X), self.box)

    def test_nothing_changes_inside_the_valley(self):
        x0, y0, x1, y1 = self.box; inside = (self.X > x0) & (self.X < x1) & (self.Y > y0) & (self.Y < y1); self.assertEqual(float(abs(self.Z[inside]).max()), 0.0)

    def test_high_all_round_and_smooth_at_the_edge(self):
        np = self.np; d = np.hypot(self.X - np.clip(self.X, -150, 150), self.Y - np.clip(self.Y, 100, 400)); self.assertGreater(self.Z[(d > 100) & (d < 190)].max(), 80); self.assertLess(self.Z[(d > 0) & (d < 8)].max(), 4)

    def test_colours_are_colours(self):
        C = alps.colour(self.X, self.Y, self.Z); self.assertTrue((C >= 0).all() and (C < 1.6).all())


if __name__ == '__main__':
    unittest.main()
