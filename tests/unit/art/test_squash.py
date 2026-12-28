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


if __name__ == '__main__':
    unittest.main()
