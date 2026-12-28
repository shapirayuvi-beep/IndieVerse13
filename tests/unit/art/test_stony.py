"""The shader for the great stone landmarks compiles only if the grain is laid on after the image's own normal has been read."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'game'))
from cozy import look  # noqa: E402


class Stony(unittest.TestCase):
    def test_grain_comes_after_the_images_are_read(self):
        fs = look._stony_fs()
        self.assertLess(fs.index('vec4 orm = texture(ormTex'), fs.index('float stony ='))
        self.assertLess(fs.index('p3d_ModelMatrix) * n)'), fs.index('n = dented(n, g.a'))
        self.assertLess(fs.index('float stony ='), fs.index('vec3 lp = lamp('))


if __name__ == '__main__':
    unittest.main()
