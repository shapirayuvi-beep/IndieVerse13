"""The wood, brass and paper pictures of the menus: every plate the older skin has is there, with clear corners and a dark, quiet middle for the words."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'game'))
from cozy import heavens, ui, woodwork  # noqa: E402


class Woodwork(unittest.TestCase):
    def setUp(self):
        self.skin = woodwork.skin(ui.Skin, lambda a, name: np.array(a))()

    def test_every_plate_of_the_old_skin_is_painted(self):
        acc = (0.6, 0.45, 1.0); s = self.skin
        for a in (s.plate(0.8, 0.4, acc), s.label(), s.rule(), s.keycap(), s.shade(), s.card(acc), s.gamecard(acc), s.star(True), s.star(False), *(s.pill(k) for k in ('gold', 'gold_hi', 'glass', 'glass_hi', 'off', 'done')),
                  *(s.icon(k, acc) for k in ('done', 'todo', 'orb'))):
            self.assertEqual(a.shape[2], 4); self.assertTrue(np.isfinite(a).all()); self.assertGreater(a[..., 3].max(), 0.4)

    def test_panel_is_dark_inside_and_round_outside(self):
        a = self.skin.panel(1.22, 0.7); h, w = a.shape[:2]; self.assertEqual(a[0, 0, 3], 0); mid = a[h // 4:3 * h // 4, w // 4:3 * w // 4, :3]; self.assertLess(mid.max(), 0.32); self.assertEqual(a[h // 2, w // 2, 3], 1)

    def test_words_on_paper_and_brass_can_be_read(self):
        lum = lambda c: float(np.dot(c[:3], (0.2126, 0.7152, 0.0722)))
        for a in (self.skin.gamecard((0.4, 0.9, 0.6)), self.skin.label(), self.skin.pill('gold')):
            h, w = a.shape[:2]; self.assertGreater(lum(a[h // 3:2 * h // 3, w // 3:2 * w // 3].reshape(-1, 4).mean(axis=0)), lum(ui.INK) + 0.35)


if __name__ == '__main__':
    unittest.main()
