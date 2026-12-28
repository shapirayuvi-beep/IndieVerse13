"""The cabin is built while you walk on Hearth: its door may not wait for it, and it may not show old things."""
import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'game'))
from panda3d.core import NodePath  # noqa: E402

from cozy.home import Home  # noqa: E402


class HomeAhead(unittest.TestCase):
    def setUp(self):
        save = types.SimpleNamespace(d=dict(points=10, items=[], owned=['teacup'], music_vol=0.5, space_track=0))
        self.home = Home(types.SimpleNamespace(render=NodePath('render'), save=save)); self.built = []
        self.home.build = lambda: self.built.append(dict(save.d)); self.save = save.d

    def test_room_built_ahead_opens_without_building_again(self):
        self.home.prebuild(); self.home.work.finish(); self.assertTrue(self.home.come(0.01)); self.assertEqual(len(self.built), 1)

    def test_new_things_are_in_the_room_when_the_door_opens(self):
        self.home.prebuild(); self.home.work.finish(); self.save['items'] = ['lamp']; self.assertFalse(self.home.ready())
        while not self.home.come(0.01):
            pass
        self.assertEqual(self.built[-1]['items'], ['lamp'])

    def test_music_does_not_build_the_room_again(self):
        self.home.prebuild(); self.home.work.finish(); self.save['music_vol'] = 0.9; self.save['space_track'] = 1; self.assertTrue(self.home.ready())


if __name__ == '__main__':
    unittest.main()
