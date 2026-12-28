"""Packed models give back exactly what went in."""
import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'game'))
from cozy import squash  # noqa: E402


class Squash(unittest.TestCase):
    def test_rows_come_back_bit_for_bit(self):
        rows = (np.arange(400 * 36) * 7 % 251).astype(np.uint8).tobytes(); raw = b'head' + rows + b'tail' * 9
        self.assertEqual(squash.unsquash(squash.squash(raw, [(4, len(rows), 36)])), raw)

    def test_a_file_without_lists(self):
        self.assertEqual(squash.unsquash(squash.squash(b'abc', [])), b'abc')

    def test_rows_that_step_down_wrap_round(self):
        raw = bytes([255, 0, 1, 254, 3, 200]); self.assertEqual(squash.unsquash(squash.squash(raw, [(0, 6, 2)])), raw)

    def test_another_file_is_refused(self):
        with self.assertRaises(ValueError):
            squash.unsquash(b'pbj\0' + bytes(20))


class SmallerKind(unittest.TestCase):
    """BMZ3: whole steps, colours, odd numbers and triangle lists all come back to the last bit"""
    def _raw(self, steps):
        rng = np.random.default_rng(3); n = 700; rows = np.zeros((n, 9), '<f4'); rows[:, :6] = np.round(rng.normal(0, 3, (n, 6)) * steps) / steps if steps else rng.normal(0, 3, (n, 6))
        rows.view('<u4')[:, 6] = rng.integers(0, 2 ** 32, n, dtype=np.uint64); rows[:, 7:] = np.round(rng.random((n, 2)) * 8192) / 8192
        t = np.array([(i, i + 1, i + 2) for i in range(n - 2)], '<u2'); head = b'some words before'
        return head + rows.tobytes() + b'between' + t.tobytes() + b'end', [(len(head), n * 36, 36), (len(head) + n * 36 + 7, t.size * 2, 2)]

    def test_whole_steps_come_back(self):
        raw, lists = self._raw(4096); d = squash.pack3(raw, lists); self.assertEqual(d[:4], b'BMZ3'); self.assertEqual(squash.unsquash(d), raw); self.assertLess(len(d), len(squash.squash(raw, lists, small=True)))

    def test_any_numbers_come_back(self):
        raw, lists = self._raw(0); self.assertEqual(squash.unsquash(squash.pack3(raw, lists)), raw)

    def test_corners_in_any_order_come_back(self):
        t = np.random.default_rng(1).integers(0, 500, 900).astype('<u2').tobytes(); self.assertEqual(squash.unsquash(squash.pack3(t, [(0, len(t), 2)])), t)

    def test_nothing_to_fold(self): self.assertEqual(squash.unsquash(squash.pack3(b'abc', [])), b'abc')


if __name__ == '__main__':
    unittest.main()
