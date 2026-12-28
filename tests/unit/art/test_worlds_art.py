"""The worlds in the new look (stages R4 and R5): the doors stay where they were, the paths stay clear, and a missing model means the old shapes."""
import math
import sys
import types
import unittest
from pathlib import Path

import numpy as np
from panda3d.core import Vec3

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'game'))

from cozy import assets3d, bazaar, fourworlds, hearth_art, lumen_art, signature, worlds_art  # noqa: E402
from cozy.kit import Kit  # noqa: E402

RADIUS = {'horror': 28.0, 'pvp': 27.0, 'open': 36.0, 'cozy': 26.0, 'puzzle': 25.0, 'platformer': 27.0, 'shop': 32.0}
WORLD = {'horror': 'hollowmoon', 'pvp': 'ironpeak', 'open': 'bloomfall', 'cozy': 'kettle', 'puzzle': 'tessera', 'platformer': 'skyhop', 'shop': 'bazaar'}


class Ball:
    """a smooth planet"""

    def __init__(self, r):
        self.R = r

    def height(self, d):
        return self.R


class Fake:
    node = None

    def setColorScale(self, *a):
        pass

    def find(self, path):
        return self

    def findAllMatches(self, path):
        return []

    def getMat(self):
        return self

    def xformPoint(self, v):
        return types.SimpleNamespace(x=v[0], y=v[1], z=v[2])

    def getPos(self):
        return types.SimpleNamespace(x=0.0, y=0.0, z=1.0)

    def getTag(self, name):
        return ''


def build(key):
    """run landmark() without a graphics card; returns the door's distance and the circles nobody walks into, in the landmark's frame"""
    r = RADIUS[key]
    p = types.SimpleNamespace(id=WORLD[key], R=r, terrain=Ball(r), node=None, center=Vec3(0, 0, 0))
    k = Kit(None, None, np.eye(3), (0.0, 0.0, r - signature.SINK), np.random.default_rng(1))
    k.R = r
    keep = assets3d.place, assets3d.load, hearth_art._glow
    assets3d.place, assets3d.load, hearth_art._glow = (lambda *a, **q: Fake()), (lambda n: Fake()), (lambda *a, **q: None)
    try:
        dist = worlds_art.landmark(None, p, k, key)
    finally:
        assets3d.place, assets3d.load, hearth_art._glow = keep
    return dist, [(c.x, c.y, rad) for c, rad in p.solid], p


class Landmarks(unittest.TestCase):
    def test_doors_are_as_far_as_before(self):
        self.assertEqual([build(k)[0] for k in WORLD], [4.6, 4.9, 3.7, fourworlds.TEAPOT_DOOR, fourworlds.DOME_DOOR, fourworlds.TOWER_DOOR, bazaar.SHOP_DOOR])

    def test_the_way_to_the_door_is_clear(self):
        for key in WORLD:
            dist, solid, _ = build(key)
            for y in np.arange(-12.0, -dist + 0.01, 0.25):
                for x, cy, rad in solid:
                    self.assertGreater(math.hypot(x, y - cy), rad + 0.35, (key, float(y), (x, cy, rad)))

    def test_the_landing_glide_still_knows_how_tall_it_is(self):
        for key in WORLD:
            self.assertEqual(build(key)[2].landmark_top, signature.TOP[key])


class Fallback(unittest.TestCase):
    def test_a_missing_model_means_the_old_shapes(self):
        keep = assets3d.on, assets3d.load
        assets3d.on, assets3d.load = (lambda: True), (lambda n: None if n == 'hollow_sign' else object())
        try:
            self.assertFalse(worlds_art.ready(types.SimpleNamespace(id='hollowmoon')))
            self.assertTrue(worlds_art.ready(types.SimpleNamespace(id='ironpeak')))
            self.assertFalse(worlds_art.ready(types.SimpleNamespace(id='hearth')))
        finally:
            assets3d.on, assets3d.load = keep

    def test_every_stand_in_is_one_of_the_checked_models(self):
        for world, kinds in worlds_art.KINDS.items():
            for names, *_ in kinds.values():
                for n in names:
                    self.assertIn(n, worlds_art.FAMILY[world] + worlds_art.SHARED)


class Scenes(unittest.TestCase):
    def test_every_model_of_a_scene_belongs_to_a_world(self):
        known = set(worlds_art.SHARED).union(*worlds_art.FAMILY.values())
        for scene in worlds_art.SCENES.values():
            for name, *_ in scene:
                self.assertIn(name, known)

    def test_every_new_world_has_its_colours(self):
        for table in (worlds_art.LAND, worlds_art.TINT, worlds_art.WOOD, worlds_art.KINDS):
            self.assertEqual(set(table), set(worlds_art.FAMILY))

    def test_game_match_goes_back_to_the_old_pieces_when_one_is_missing(self):
        keep = assets3d.on, assets3d.load
        assets3d.on, assets3d.load = (lambda: True), (lambda n: None if n == 'match_sword' else object())
        try:
            self.assertFalse(lumen_art.ready())
            assets3d.load = lambda n: object()
            self.assertTrue(lumen_art.ready())
        finally:
            assets3d.on, assets3d.load = keep


if __name__ == '__main__':
    unittest.main()
