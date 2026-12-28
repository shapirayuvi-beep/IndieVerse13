"""The places inside a city that you can walk into.

A door on a planet opens straight into the city (halls.Hall). In the city, a house on the square holds the mini-game and the list of all games of its kind:
Room is that house from inside. It is a space of its own, built while you walk about near its door, and its way out leads back to the street."""
import math

from panda3d.core import Point3

from . import assets3d, boards, look
from .cities import ROOM_AT as SPOT
from .halls import Hall
from .home import card, g_root

GAME_OF = {'horror': 'Candle Run', 'pvp': 'Target Duel', 'open': 'Relic Hunt', 'cozy': 'Perfect Cup', 'puzzle': 'Light the Floor', 'platformer': 'Sky Course'}
SIGN_AT = {'pvp': (1.75, 3.35), 'puzzle': (0.95, 3.15), 'open': (0.95, 2.6)}      # out from the wall and up, where a balcony or a canopy is in the way of the usual place
NEAR = 45.0                     # metres from the door at which the room begins to be built


class Room(Hall):
    """the inside of a house in a city. outer: the city's Hall, where its door leads back to"""
    def __init__(self, outer):
        super().__init__(outer.g, outer.genre); self.outer = outer


class Door:
    """the lit doorway of the room in the street: a carved name over the door, two lanterns, warm light"""
    def __init__(self, hall):
        self.h, c = hall, hall.city or hall.town; self.x, self.y, self.z, self.deg = x, y, z, deg = self._find(c); a = math.radians(deg); self.fx, self.fy = fx, fy = math.sin(a), -math.cos(a); ca, sa = math.cos(a), math.sin(a)
        n = self.node = c.node.attachNewNode('room-door'); n.setPos(x, y, z); n.setH(deg); up = 3.05
        out, up = SIGN_AT.get(hall.genre, (0.42, up))
        tex = boards.plaque(g_root(), hall.name.upper(), f'{GAME_OF[hall.genre]}  ·  come in', 1100, 240, False, hall.col)
        if assets3d.on():
            from . import halls_art
            tex = halls_art.plaque(hall, hall.name, f'{GAME_OF[hall.genre]}  ·  come in', 3.7, 0.8)
            assets3d.place(n, 'hall_board', (0, -out, up + 0.4)).setScale(3.9, 1.6, 3.5)
            for s in (-1, 1):
                assets3d.place(n, 'hall_lantern', (s * 1.55, -0.5, 2.15))
        card(n, tex, -1.85, 1.85, -0.4, 0.4, Point3(0, -out - 0.14, up + 0.4), 0)
        self.items = [(Point3(x + fx * 1.5, y + fy * 1.5, z + 1.4), f'Go into {hall.name}', ('room',), 2.0)]
        self.lamps = [[Point3(x + fx * 1.8, y + fy * 1.8, z + 2.7), (1.0, 0.82, 0.55), 0.05, False]]

    @staticmethod
    def _find(c):
        """the middle of the front of the chosen house: x, y, z and the way it faces"""
        if c.cabins:                                    # the village: the log house across from the trail
            x, y, z, deg = max(c.cabins, key=lambda q: q[1]); a = math.radians(deg); return x + math.sin(a) * 3.25, y - math.cos(a) * 3.25, z, deg
        x, y, deg, _, _ = min((f for f in c.fronts if f[2] == -90), key=lambda f: math.hypot(f[0] - SPOT[0], f[1] - c.y0 - SPOT[1])); return x, y, 0.12, deg

    def outside(self):
        """where you stand when you come out: x, y, heading"""
        return self.x + self.fx * 2.4, self.y + self.fy * 2.4, self.deg + (150 if self.h.genre == 'open' else 180)      # in the village a lamp post stands straight ahead
