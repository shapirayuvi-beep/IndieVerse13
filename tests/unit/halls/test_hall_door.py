"""Going into a hall again while its next room is only half built must not start yet another room under your feet.

    cd game && py -3.13 ../tests/unit/halls/test_hall_door.py
"""
import os
import sys
import threading
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'game'))
from cozy import ahead, assets3d  # noqa: E402
from cozy.ahead import pause
from cozy.halls import Hall


class FakeHall(Hall):
    """a hall whose room is a number, built in two slices"""

    def __init__(self):
        self.genre, self.ahead = 'shop', None
        self.fresh = self.room_ready = False
        self.rooms = 0

    def build(self):
        pause()
        self.rooms += 1; self.room_ready = self.fresh = True
        pause()


class HallDoor(unittest.TestCase):
    def test_first_visit_builds_one_room(self):
        h = FakeHall(); h._have()
        self.assertEqual(h.rooms, 1); self.assertTrue(h.room_ready)

    def test_second_visit_with_half_built_room_uses_it(self):
        h = FakeHall(); h._have(); h.ahead.finish()
        h.prebuild(); h.ahead.step(0)               # walking outside: the next room is begun, not finished
        h._have(); rooms = h.rooms
        self.assertEqual(rooms, 2)
        h.ahead.finish()                            # what happens while you are inside
        self.assertEqual(h.rooms, rooms)

    def test_second_visit_without_work_ahead_builds_anew(self):
        h = FakeHall(); h._have(); h.ahead.finish(); h._have()
        self.assertEqual(h.rooms, 2)


    def test_behind_the_veil_the_room_comes_in_steps_and_is_used_once(self):
        h = FakeHall()
        while not h.come(0.01):
            pass
        h._have(); self.assertEqual(h.rooms, 1); self.assertFalse(h.fresh)
        while not h.come(0.01):                     # the second visit gets a new room, as at the door
            pass
        self.assertEqual(h.rooms, 2)


class Helpers(unittest.TestCase):
    def test_the_game_goes_on_while_a_helper_works(self):
        a = ahead.Ahead(lambda: got.append(ahead.away(slow))); got = []; turns = 0

        def slow():
            time.sleep(0.05); return threading.current_thread().name
        while not a.step(0.005):
            turns += 1; time.sleep(0.001)
        self.assertGreater(turns, 5); self.assertTrue(got[0].startswith('helper')); self.assertLess(a.longest, 0.03)

    def test_outside_the_builder_it_is_a_plain_call(self):
        self.assertEqual(ahead.away(lambda x: (x, threading.current_thread()), 4), (4, threading.main_thread()))

    def test_models_that_wear_the_same_images_share_them(self):
        a, b = assets3d.image('town_kwall_col'), assets3d.image('town_kwall_col')
        self.assertIsNotNone(a); self.assertIs(a, b)


if __name__ == '__main__':
    unittest.main()
