"""A door on a planet opens straight into the city; the mini-game's room is a house in that city with a way in and a way back (stage C1).

    cd game && py -3.13 ../tests/unit/halls/test_city_door.py
"""
import math
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'game'))
from cozy.cities import CITIES      # noqa: E402
from cozy.cityrooms import GAME_OF, Door      # noqa: E402
from cozy.data import CITY_NAMES, HALLS      # noqa: E402
from cozy.halls import Hall      # noqa: E402

GENRES = ('horror', 'pvp', 'open', 'cozy', 'puzzle', 'platformer')


class FakeHall(Hall):
    """a Hall that only notes what it is asked to build"""
    def __init__(self, genre, outer=None):
        self.genre, self.outer, self.city, self.did = genre, outer, None, []; self.fresh = self.room_ready = False; self.node = None

    def _build_town(self): self.did.append('city')
    def _build_room(self): self.did.append('room')
    def _send_up(self, node): pass


class CityDoor(unittest.TestCase):
    def test_every_genre_door_builds_the_city_and_no_room(self):
        for g in GENRES:
            h = FakeHall(g); h.build(); self.assertEqual(h.did, ['city'], g); self.assertTrue(h.fresh)

    def test_the_shop_and_the_house_in_a_city_are_rooms(self):
        for h in (FakeHall('shop'), FakeHall('cozy', outer=FakeHall('cozy'))):
            h.build(); self.assertEqual(h.did, ['room'])

    def test_names_agree(self):
        for g in GENRES:
            self.assertEqual(CITY_NAMES[g], CITIES[g]['name']); self.assertIn(g, GAME_OF); self.assertIn(g, HALLS); self.assertIn(g, Hall.GATE_Y)

    def test_the_door_stands_on_the_square_and_you_come_out_facing_away_from_it(self):
        y0 = 150.0; c = SimpleNamespace(cabins=[], y0=y0, fronts=[(41.0, y0 + 96, -90, 6, 9), (-42.0, y0 + 97, 90, 6, 9), (42.0, y0 + 82, -90, 6, 9)])
        d = Door.__new__(Door); d.x, d.y, d.z, d.deg = Door._find(c); a = math.radians(d.deg); d.fx, d.fy = math.sin(a), -math.cos(a); d.h = SimpleNamespace(genre='cozy')
        self.assertEqual((d.x, d.y), (41.0, y0 + 96)); x, y, h = d.outside(); self.assertLess(x, 41.0 - 2); self.assertAlmostEqual(y, y0 + 96)
        look = (-math.sin(math.radians(h)), math.cos(math.radians(h))); self.assertAlmostEqual(look[0], d.fx); self.assertAlmostEqual(look[1], d.fy)

    def test_outside_the_gate_of_a_city_without_a_room(self):
        """nobody can walk there, but a jump may end there: the walls of the city hold, and nothing asks for the floor of a room that was never built"""
        from types import SimpleNamespace
        from cozy.halls import Hall
        h = Hall.__new__(Hall); h.genre = 'pvp'; h.bounds = (-70, 170, 70, 400); h.city = SimpleNamespace(y0=170.0, bounds=h.bounds); h._solid = lambda x, y, feet: (x, y)
        self.assertEqual(h.collide(0.0, 150.0), (0.0, 170))


if __name__ == '__main__':
    unittest.main()
