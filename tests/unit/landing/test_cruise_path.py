"""The autopilot must never fly through a world or the sun, and must arrive in front of the pad with the landmark ahead.
Run from the project root: py -3.13 -m unittest discover -s tests/unit/landing"""
import math
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'game'))
import numpy as np  # noqa: E402
from panda3d.core import Vec3  # noqa: E402
from cozy import space  # noqa: E402
from cozy.data import PLANETS  # noqa: E402

SUN_R, AIR = 42.0, 1.55


def worlds():
    """every world with a pad on its sunny side and four possible sides for its landmark"""
    out = []
    for d in PLANETS:
        up = -np.array(d['pos'], float); up /= np.linalg.norm(up); up = up * 0.85 + np.array([0, 0, 0.5]); up /= np.linalg.norm(up)
        if d['id'] == 'hollowmoon':
            up = up * -1.0 + np.array([0, 0, 1.0]); up /= np.linalg.norm(up)
        out.append(types.SimpleNamespace(id=d['id'], R=float(d['radius']), c=Vec3(*d['pos']), up=Vec3(*up)))
    return out


def trips():
    W = worlds()
    for a in W:
        for b in W:
            if a is b:
                continue
            x = b.up.cross(Vec3(0, 0, 1)); x.normalize(); y = b.up.cross(x)
            for k in range(4):
                front = x * math.cos(k * math.pi / 2) + y * math.sin(k * math.pi / 2)
                bodies = [(Vec3(0), 55.0, 0.0, 1.0)] + [(q.c, q.R * 1.25 if q in (a, b) else q.R * AIR, 0.1 if q is a else 0.0, 0.9 if q is b else 1.0) for q in W]
                end = b.c + b.up * (b.R + 1.95)
                yield a, b, front, end, bodies, space.cruise_path(a.c + a.up * (a.R + 1.95), a.up, end, b.up, front, bodies)


class CruisePath(unittest.TestCase):
    def test_no_trip_touches_the_sun_or_another_world(self):
        for a, b, front, end, bodies, P in trips():
            for i in range(121):
                q = space.bezier(P, i / 120)
                self.assertGreater(q.length(), SUN_R + 5, (a.id, b.id))
                for c, r, t0, t1 in bodies[1:]:
                    if (c - a.c).length() > 1 and (c - b.c).length() > 1:
                        self.assertGreater((q - c).length(), r, (a.id, b.id))

    def test_trip_never_dips_into_the_ground_at_either_end(self):
        for a, b, front, end, bodies, P in trips():
            for i in range(121):
                q = space.bezier(P, i / 120)
                for w in (a, b):
                    self.assertGreater((q - w.c).length(), w.R + 1.0, (a.id, b.id, i))

    def test_arrives_low_in_front_of_the_pad_facing_the_landmark(self):
        for a, b, front, end, bodies, P in trips():
            off = P[3] - end
            self.assertAlmostEqual(off.dot(front), 24, delta=0.1); self.assertAlmostEqual(off.dot(b.up), 20, delta=0.1)
            if P[2] == P[3] + b.up * 70 + front * 130:                 # the usual sweep: nose toward the landmark
                self.assertLess((P[3] - space.bezier(P, 0.97)).normalized().dot(front), -0.5)


if __name__ == '__main__':
    unittest.main()
