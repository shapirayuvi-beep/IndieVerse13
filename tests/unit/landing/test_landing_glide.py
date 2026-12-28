"""The automatic landing must pass above the tall landmarks and still end over the pad (art bible 21.4).
Run from the project root: py -3.13 -m unittest discover -s tests/unit/landing"""
import math
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'game'))
from panda3d.core import Vec3  # noqa: E402
from cozy.game import Game  # noqa: E402
from cozy import bazaar, lumen, signature  # noqa: E402

TOP = dict(signature.TOP, crown=lumen.CROWN_TOP)

RADIUS = {'horror': 28.0, 'pvp': 27.0, 'open': 36.0, 'crown': 30.0, 'shop': 32.0, 'cozy': 26.0, 'puzzle': 25.0, 'platformer': 27.0}
PAD_AWAY = {'horror': 14.2, 'pvp': 14.0, 'open': 16.3, 'crown': lumen.CROWN[0], 'shop': bazaar.SHOP_DOOR + 8.3, 'cozy': 13.9, 'puzzle': 13.6, 'platformer': 14.2}      # metres along the ground from the landmark to the pad
REACH = {'horror': 6.0, 'pvp': 5.0, 'open': 6.0, 'crown': 6.0, 'shop': 6.0, 'cozy': 6.0, 'puzzle': 5.0, 'platformer': 6.0}            # how far from its middle the top part spreads


def make_planet(key):
    R = RADIUS[key]; a = PAD_AWAY[key] / R
    p = types.SimpleNamespace(R=R, center=Vec3(0), landmark_up=Vec3(0, 0, 1), landmark_pos=Vec3(0, 0, R), landmark_top=TOP[key])
    p.pad_up = Vec3(0, -math.sin(a), math.cos(a))
    return p


def glide(p, u0):
    """the points of one landing glide that starts above direction u0"""
    up1 = p.pad_up; cosa = max(-1.0, min(1.0, u0.dot(up1))); w = up1 - u0 * cosa; w.normalize()
    r_in = p.R * 2.1
    A = dict(u0=u0, w=w, ang=math.acos(cosa), r_in=r_in, r_safe=max(r_in, p.R * 1.5), target=p)
    r_pad = p.R + 1.95; A['r_end'] = r_pad + max(6.0, min(14.0, A['r_safe'] - r_pad))
    for i in range(201):
        q = Game._air_point(None, A, i / 200)
        if q.length() < p.R * 1.4:
            q = q / q.length() * (p.R * 1.4)
        yield Game._over_landmark(None, p, q)


class LandingGlide(unittest.TestCase):
    def test_glide_stays_above_every_landmark(self):
        for key in TOP:
            p = make_planet(key)
            for i in range(1, 12):
                for j in range(24):
                    t, b = math.pi * i / 12, math.tau * j / 24
                    for q in glide(p, Vec3(math.sin(t) * math.cos(b), math.sin(t) * math.sin(b), math.cos(t))):
                        away = math.hypot(q.x, q.y)
                        if q.z > 0 and away < REACH[key]:
                            self.assertGreater(q.length() - p.R, TOP[key] + 1.5, (key, i, j, round(away, 1)))

    def test_glide_ends_over_the_pad_at_landing_height(self):
        for key in TOP:
            p = make_planet(key); q = list(glide(p, Vec3(0, 1, 0)))[-1]
            self.assertLess(math.acos(min(1.0, q.normalized().dot(p.pad_up))) * p.R, 0.5)
            self.assertLess(q.length() - p.R, 17.0)

    def test_worlds_without_a_tall_landmark_are_unchanged(self):
        p = types.SimpleNamespace(center=Vec3(0)); q = Vec3(1, 2, 40)
        self.assertEqual(Game._over_landmark(None, p, q), q)


if __name__ == '__main__':
    unittest.main()
