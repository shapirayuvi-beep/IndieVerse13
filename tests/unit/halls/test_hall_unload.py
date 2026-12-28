"""an unloaded hall must let go of its room: one node kept anywhere keeps all of it in memory (85 MB a visit in Kettleton before stage R11)"""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'game'))
from panda3d.core import NodePath      # noqa: E402

from cozy.halls import Hall      # noqa: E402


class Unload(unittest.TestCase):
    def test_nothing_keeps_the_room_after_unload(self):
        h = Hall.__new__(Hall); h.ahead = h.town = h.city = h.screens = None; h.root = NodePath('hall'); h.node = h.built = h.root.attachNewNode('room'); room = h.built.node()
        def part(name): return h.built.attachNewNode(name)
        h.guests = [SimpleNamespace(node=part('guest'))]; h.spin = [(part('flag'), 40, 0, 0)]; h.bob = [(part('star'), 0, 0.2, 1.3, 0)]; h.steam = []
        h.unload()
        self.assertEqual(room.getRefCount(), 1)          # only this test still knows it


if __name__ == '__main__':
    unittest.main()
