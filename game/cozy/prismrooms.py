"""The insides of the twelve places of Prism City (stage C3 of the living cities). Each has its own plan, light and one unexpected thing: a jar with the dark in it, a robot that
yawns, a noodle without an end, a door in the ceiling, a chord you can stand on. Built and used the same way as the rooms of Kettleton (see townrooms.py).

Room coordinates: the street door is at (0, 0), the room lies toward +y. Faces: 0 looks to -y, 90 to +x, 180 to +y, -90 to -x."""
import math
import random

import numpy as np
from panda3d.core import CardMaker, NodePath, Point3, Vec3

from . import geo, look, townrooms as T
from .halls import MiniGame
from .halls_in import lights, one, pool

CYAN, PINK, AMBER, VIOLET, GREEN = COLS = ((0.36, 0.86, 1.0), (1.0, 0.44, 0.70), (1.0, 0.68, 0.32), (0.66, 0.50, 1.0), (0.40, 0.92, 0.62))
NIGHT = (0.050, 0.075, 0.125); PANE = (0.46, 0.60, 0.92)                     # the light of the city through a window, and the window itself
T.WALLS['panel'] = (('pr_wall',), 3.0, 4.2); T.WINDOWS['prism'] = ('pr_window', 2.6, 4.2); T.WALLS['prism'] = (('pr_wall', 'pr_wall_b'), 3.0, 4.2); T.FLOORS['prism'] = (('pr_floor',), 2.0, 2.0, 0)

# other ways out (see townrooms.WAYS)
WAYS = {
    'capsule': dict(roof=(-146.0, 112.0, 0, 'Out through the linen room, under the glass')), 'carto': dict(sky=(-54.0, 234.5, 0, 'Up the ladder and over, to the glass way')),
    'clockcore': dict(under=(-150.0, 180.0, 180, 'Out through the oil room, into the yard')), 'lens': dict(boiler=(152.0, 192.0, 180, 'By the warm passage, to the boiler')),
}
COLOURS = dict(lightworks=(1.0, .78, .42), glasslib=(.52, .80, .92), clinic=(.58, .88, .84), arcade=(1.0, .50, .74), noodle=(1.0, .70, .40), riddle=(.74, .58, .96), carto=(.60, .80, .74), clockcore=(.94, .72, .40), observatory=(.56, .66, .98), musiclab=(.86, .56, .96), lens=(.62, .84, .96), capsule=(.70, .62, .92))
dusk = lambda h, a, b, c, fog, thick=0.003: h.theme.update(amb=(a, b, c), fog=(thick, fog))


def puff(h, x, y, z, col, n): h.g.particles.burst(h.root, Point3(x, y, z), col, n, 1.4, 1.0, 0.09, 0.3)


def ray(parent, a, b, r, col):
    """a straight line of light from a to b"""
    from .fine import Glow
    g = Glow(); d = b - a; V, F = geo.cylinder(1, 1, 6); L = max(0.01, d.length()); g.add(np.asarray(V, float) * (r, r, L), F, col, fix=False); g.add(np.asarray(V, float) * (r * 0.45, r * 0.45, L * 1.001), F, (1.0, 0.98, 0.9), fix=False); n = look.unlit(NodePath(g.node('ray'))); n.reparentTo(parent); n.setPos(a); n.lookAt(b); n.setHpr(n, 0, -90, 0); return n


def dots(parent, q):
    """little lights: x, y, z, size, colour, all in one mesh"""
    from .fine import Glow
    g = Glow(); V, F = geo.cylinder(1, 1, 5)
    for x, y, z, r, col in q:
        g.add(np.asarray(V, float) * (r, r, 0.01), F, col, o=(x, y, z), fix=False)
    n = look.unlit(NodePath(g.node('dots'))); n.reparentTo(parent); return n


def say(h, key, words, t=3.4): h.g.ui.toast(words[h.count(key) % len(words)], t)


def times(h, key): return h.__dict__['_counts'][key] + 1


# ==================================================================== the rooms
def lightworks(h, S):
    """a long workshop: light goes in at one end and, if somebody asks it politely, comes out at the other"""
    P = [(-5.2, 0), (4.4, 0), (5.6, 1.6), (5.6, 10.2), (-5.2, 10.2)]
    dusk(h, (0.25, 0.23, 0.26), (0.15, 0.12, 0.09), (0.30, 0.22, 0.14), (0.13, 0.12, 0.16)); h.shell(S, P, 'panel', 4.4, 'boards', gaps=((0, 1.7, 'window'), (0, 8.2, 'window')), windows='prism', ceiling='boards', dark=0.4, beams=4, tint=(0.95, 0.92, 0.92), sun=NIGHT, pane=PANE)
    [h.set(S, 'pr_jars', *q, box=(2.5, 0.5)) for q in ((-5.1, 3.0, 90), (-5.1, 5.8, 90), (-3.6, 10.1, 0))]; h.set(S, 'pr_lightbench', 4.9, 4.4, 90, box=(2.6, 0.9, 0)); h.set(S, 'pr_lightbench', -2.6, 2.6, 0, box=(2.3, 0.8, 0), s=0.85); h.set(S, 'kr_ladder', -4.9, 8.0, 90, r=0.25); h.set(S, 'prop_crate', 4.4, 7.2, 20, r=0.5)
    for x, y, c in ((-4.2, 4.4, CYAN), (-3.4, 9.2, PINK), (4.2, 4.4, AMBER)):
        h.lamp((x, y, 2.2), c, 0.09); pool(h, x, y, 2.4, c, 0.22)
    h.pendant(S, -2.6, 2.6, 2.7, 0.8, 2.4); h.pendant(S, 0.6, 7.4, 3.1, 0.8, 3.0); h.rug(S, 'pr_rug', 0, 3.2, 0, 0.8); h.shade(S); h.mg = Beam(h); h.touch(-4.4, 4.4, 1.3, 'Open the jar with nothing in it', 'dark', 1.5)


# the shelves of the glass library: a kind of game, where it stands and the way it faces
SHELVES = (('puzzle', -5.9, 2.0, 90), ('cozy', -5.9, 4.6, 90), ('open', -2.4, 11.3, 0), ('horror', 2.4, 11.3, 0), ('pvp', 5.9, 4.6, -90), ('platformer', 5.9, 2.0, -90))


def glasslib(h, S):
    """a tall bright hall like the inside of a lamp; the books are glass and throw their pictures on the floor"""
    P = [(-6.0, 0), (6.0, 0), (6.0, 8.0), (3.6, 11.4), (-3.6, 11.4), (-6.0, 8.0)]
    dusk(h, (0.24, 0.29, 0.36), (0.14, 0.14, 0.16), (0.24, 0.28, 0.34), (0.12, 0.17, 0.24)); h.shell(S, P, 'prism', 6.4, 'prism', gaps=((0, 1.9, 'window'), (0, 10.1, 'window'), (2, 2.08, 'window'), (4, 2.08, 'window')), windows='prism', ceiling='prism', dark=0.5, tint=(0.86, 0.96, 1.08), sun=NIGHT, pane=(0.42, 0.66, 0.95), reach=5.0)
    for x, y, d in ((5.9, 2.0, -90), (5.9, 4.6, -90), (-5.9, 2.0, 90), (-5.9, 4.6, 90), (-2.4, 11.3, 0), (2.4, 11.3, 0)):
        h.set(S, 'pr_gshelf', x, y, d, box=(2.5, 0.45)); S.put('pr_gshelf', x, y, 3.2, d, sz=0.86)
    for x, y, d in ((-2.4, 4.0, 40), (3.0, 7.4, -50)):
        h.set(S, 'pr_reader', x, y, d, r=0.45)
    h.set(S, 'pr_desk', -2.7, 8.4, 20, box=(1.5, 1.1, 0)); h.set(S, 'home_armchair', 3.2, 3.2, -60, r=0.5); h.set(S, 'pr_stool', -1.4, 7.6, 0, r=0.25); h.set(S, 'kr_ladder', 5.4, 3.3, -90, r=0.25, sz=1.3); h.rug(S, 'pr_rug', 0, 6.0, 0, 1.3)
    h.pendant(S, 0, 6.0, 4.2, 1.1, 4.0); h.lamp((-4.0, 3.3, 2.6), CYAN, 0.07); h.lamp((4.0, 3.3, 2.6), VIOLET, 0.07); h.lamp((0, 10.2, 2.6), CYAN, 0.07)
    h.page = Pages(h, (0, 6.0)); h.movers.append(h.page.update); h.touch(-2.0, 3.4, 1.4, 'Put a glass page in the reader', 'page', 1.5); h.touch(-2.6, 7.4, 1.1, 'Help Miss Pane find a lost book', 'lost', 1.3); h.shade(S)
    h.books = GlassBooks(h, SHELVES); h.movers.append(h.books.update); h.mg = T.Touch(h, page=h.page.next, take=h.books.take, lost=h.books.riddle)


def clinic(h, S):
    """clean, round and friendly: a chair, a board of wires, and a row of robots who are nearly ready"""
    P = [(-4.2, 0), (4.2, 0), (5.4, 1.8), (5.4, 7.4), (3.6, 9.4), (-3.6, 9.4), (-5.4, 7.4), (-5.4, 1.8)]
    dusk(h, (0.30, 0.36, 0.36), (0.18, 0.18, 0.16), (0.32, 0.34, 0.30), (0.20, 0.27, 0.28), 0.002); h.shell(S, P, 'panel', 4.0, 'prism', gaps=((0, 1.4, 'window'), (0, 7.0, 'window')), windows='prism', ceiling='prism', dark=0.8, tint=(1.24, 1.36, 1.32), sun=NIGHT, pane=PANE)
    h.set(S, 'pr_chair', 0.2, 5.4, 0, r=0.7); h.lamp((0.2, 4.9, 1.8), (1.0, 0.95, 0.84), 0.07); pool(h, 0.2, 5.0, 2.6, (0.9, 0.86, 0.72), 0.4); h.set(S, 'pr_tools', 0.6, 9.3, 0, box=(2.3, 0.4)); h.set(S, 'pr_wires', 3.6, 6.6, -60, box=(1.3, 0.3)); h.set(S, 'pr_heart', -1.9, 8.8, 0, r=0.3, z=0.0); S.put('kr_pile', 2.3, 8.7, 0, 30, 0.7)
    for i, (x, y, d) in enumerate(((-5.0, 3.0, 90), (-5.0, 4.0, 90), (5.0, 3.0, -90))):
        h.set(S, 'pr_sleeper', x, y, d, r=0.45)
    h.set(S, 'pr_stool', 1.6, 4.6, 0, r=0.25); h.set(S, 'home_armchair', -4.4, 6.6, 70, r=0.5); h.set(S, 'pri_bots', 4.2, 1.6, -60, r=0.8, s=0.7); h.pendant(S, -2.6, 3.6, 2.7, 0.8, 2.6); h.pendant(S, 2.8, 3.6, 2.7, 0.8, 2.6); h.lamp((-1.6, 8.4, 1.6), PINK, 0.10); h.shade(S)
    h.mg = Wires(h, (3.6, 6.6, -60)); h.touch(-4.4, 3.5, 1.1, 'Say good morning to the sleeping robots', 'wake', 1.6); h.touch(-1.9, 8.4, 0.9, 'Listen to the spare heart', 'heart', 1.3)


def arcade(h, S):
    """rows of machines that talk all at once, and at the end of the hall the great one, with four lights and a name from before you were born"""
    P = [(-5.6, 0), (5.6, 0), (5.6, 11.4), (-5.6, 11.4)]
    dusk(h, (0.20, 0.17, 0.28), (0.09, 0.07, 0.12), (0.20, 0.14, 0.26), (0.11, 0.08, 0.17)); h.shell(S, P, 'prism', 4.4, 'prism', ceiling='prism', dark=0.35, tint=(0.80, 0.70, 0.98), ground=(0.72, 0.64, 0.96))
    for i in range(5):
        for s in (-1, 1):
            h.set(S, 'pri_cabinet', s * 4.9, 1.8 + 1.35 * i, -90 * s, r=0.5)
    for i in range(3):
        for s in (-1, 1):
            h.set(S, 'pri_cabinet', s * 0.42, 3.6 + 1.15 * i, 90 * s, r=0.5)
    h.set(S, 'pri_cabinet', 0, 2.75, 0, r=0.5); h.set(S, 'pr_bigcab', 0, 10.6, 0, box=(2.7, 1.4, 0)); h.set(S, 'pr_prizes', -4.0, 11.3, 0, box=(2.3, 0.45)); h.set(S, 'pr_prizes', 4.0, 11.3, 0, box=(2.3, 0.45)); h.set(S, 'pr_stool', -1.9, 9.4, 0, r=0.25); h.set(S, 'pr_stool', 3.6, 8.6, 0, r=0.25)
    for i, (x, y) in enumerate(((-3.6, 2.6), (3.6, 2.6), (-3.6, 6.4), (3.6, 6.4), (0, 9.0))):
        h.lamp((x, y, 2.0), COLS[i], 0.08); pool(h, x, y, 2.6, COLS[i], 0.34)
    [lights(h, (-5.4, y, 4.0), (5.4, y, 4.0), 0.35, 26, COLS) for y in (1.0, 4.4, 7.8)]; h.shade(S); h.mg = Echoes(h, (0, 10.6)); h.touch(4.0, 4.4, 1.3, 'Play one round on an old machine', 'old', 1.5); h.touch(-4.0, 10.2, 1.4, 'Look at the prizes', 'prize', 1.5)


def noodle(h, S):
    """narrow, hot and full of steam: a counter, three pots, and behind them a spool as tall as a man with only one noodle on it"""
    P = [(-4.4, 0), (4.4, 0), (4.4, 9.2), (-4.4, 9.2)]
    dusk(h, (0.30, 0.22, 0.18), (0.19, 0.12, 0.08), (0.36, 0.21, 0.12), (0.24, 0.16, 0.12), 0.008); h.shell(S, P, 'panel', 4.0, 'boards', gaps=((0, 1.5, 'window'), (0, 7.3, 'window')), windows='prism', ceiling='boards', dark=0.45, beams=4, tint=(1.10, 0.86, 0.80), sun=NIGHT, pane=PANE)
    h.set(S, 'pr_noodlebar', 0, 5.6, 0, box=(4.3, 0.8, 0)); h.rects.append((2.1, 5.2, 4.4, 6.0)); S.put('kr_counter', 3.25, 5.6, 0, 0, 0.72); h.set(S, 'pr_spool', -3.1, 8.0, 0, r=0.95); h.set(S, 'pr_spices', 1.6, 9.1, 0, box=(2.2, 0.3), z=1.5); h.set(S, 'kr_counter', 1.8, 8.8, 0, box=(2.4, 0.7, 0), s=0.75)
    for i in range(4):
        h.set(S, 'pr_stool', -1.5 + 1.0 * i, 4.6, 0, r=0.25)
    h.set(S, 'pri_table', 3.2, 2.4, 0, r=0.6, s=0.9); h.set(S, 'prop_sacks', -3.6, 1.2, 0, r=0.7); [h.pendant(S, x, 4.9, 2.6, 0.8, 2.4, 0.4) for x in (-1.5, 0.2, 1.9)]; [lights(h, (-4.2, y, 3.6), (4.2, y, 3.6), 0.4, 20, (AMBER, (1.0, 0.5, 0.36))) for y in (1.0, 3.2)]
    h.steam += [Vec3(-1.3, 5.7, 1.5), Vec3(0.1, 5.7, 1.5), Vec3(1.45, 5.7, 1.5)]; h.lamp((0, 6.6, 1.8), AMBER, 0.07, True); h.shade(S); h.mg = Spice(h, (0, 4.4)); h.touch(0.1, 4.5, 1.3, 'Cook with Chef Udo', 'start', 1.4); h.touch(-2.4, 6.6, 1.5, 'Pull the noodle', 'pull', 1.5)


def riddle(h, S):
    """four doors that lead nowhere, one of them truthfully; a stair on the ceiling, for whoever lives there"""
    P = [(-3.0, 0), (3.0, 0), (5.2, 2.2), (5.2, 8.0), (3.0, 10.2), (-3.0, 10.2), (-5.2, 8.0), (-5.2, 2.2)]
    dusk(h, (0.24, 0.20, 0.31), (0.14, 0.10, 0.12), (0.27, 0.19, 0.28), (0.14, 0.11, 0.19), 0.005); h.shell(S, P, 'panel', 5.2, 'prism', ceiling='boards', dark=0.45, tint=(0.96, 0.82, 1.16), ground=(0.86, 0.76, 1.05))
    S.put('pr_stair', 3.4, 4.6, 5.1, 30, 0.8, roll=180); S.put('home_armchair', -2.6, 5.4, 5.2, 40, 0.9, roll=180); S.put('pr_stool', -1.2, 4.9, 5.2, 0, roll=180); h.rug(S, 'pr_rug', 0, 4.6, 0, 1.2); h.set(S, 'kr_pile', -4.4, 3.2, 20, r=0.35); h.set(S, 'home_armchair', 4.0, 3.4, -80, r=0.5); h.set(S, 'pr_moonlamp', -4.3, 7.2, 0, r=0.3); h.set(S, 'pr_moonlamp', 2.9, 1.3, 0, r=0.3)
    h.lamp((-4.0, 7.0, 1.4), AMBER, 0.08); h.lamp((2.6, 1.6, 1.4), AMBER, 0.10); h.lamp((0, 5.0, 3.0), VIOLET, 0.05); pool(h, 0, 5.0, 3.4, VIOLET, 0.3); q = one(h, 'pr_question', 0, 4.8, 1.0, 0, 1.2); h.spin.append((q, 24, 0, 0)); h.shade(S); h.mg = Doors(h, ((-3.75, 8.3, 47), (-1.3, 9.6, 0), (1.3, 9.6, 0), (3.75, 8.3, -47)))
    h.touch(0, 4.4, 1.5, 'Ask the question mark', 'start', 1.5); h.touch(3.2, 4.4, 2.6, 'Wave at whoever lives on the ceiling', 'up', 1.6)


def carto(h, S):
    """a studio full of paper; in the middle the whole city, small enough to look after"""
    P = [(-5.0, 0), (5.0, 0), (5.0, 9.6), (-5.0, 9.6)]
    dusk(h, (0.28, 0.29, 0.29), (0.18, 0.15, 0.11), (0.34, 0.27, 0.17), (0.18, 0.19, 0.19), 0.002); h.shell(S, P, 'home', 4.4, 'boards', gaps=((0, 1.7, 'window'), (0, 8.3, 'window'), (1, 5.4, 'window'), (3, 6.0, 'window')), ceiling='boards', dark=0.6, beams=4, tint=(0.74, 0.90, 0.88), sun=NIGHT, pane=PANE)
    h.set(S, 'pr_citymap', 0, 5.0, 0, box=(3.0, 2.0, 0)); h.lamp((0, 5.0, 2.3), (1.0, 0.86, 0.62), 0.045); h.pendant(S, 0, 5.0, 2.9, 1.0, 3.4, 0.4); h.set(S, 'pr_rolls', -3.6, 9.5, 0, box=(1.9, 0.55)); h.set(S, 'pr_rolls', 1.4, 9.5, 0, box=(1.9, 0.55)); S.put('pr_wallmap', -1.2, 9.38, 0, 0, 1.1); S.put('pr_wallmap', 4.78, 1.8, 0, -90, 1.0); S.put('pr_wallmap', -4.78, 1.8, 0, 90, 1.0); h.set(S, 'pr_globe', 3.9, 7.4, 0, r=0.6)
    h.set(S, 'pr_desk', -3.9, 4.0, 80, box=(1.5, 1.1, 0)); h.set(S, 'pr_desk', 3.9, 4.2, -80, box=(1.5, 1.1, 0)); h.set(S, 'pr_stool', -2.9, 7.0, 0, r=0.25); h.way_out(S, 'sky', 3.5, 9.4, 0); h.shade(S)
    h.dot = Here(h); h.movers.append(h.dot.update); h.touch(0, 3.6, 1.3, 'Find yourself on the model', 'here', 1.5); h.touch(3.4, 6.6, 1.3, 'Turn the globe', 'globe', 1.4); h.touch(-1.2, 8.4, 1.7, 'Look at the white spot', 'white', 1.6)
    h.mg = T.Touch(h, here=h.dot.find, globe=lambda: (h.g.sfx('whoosh', 0.3, 1.2), say(h, 'globe', ('It stops at a sea called "Later".', 'It stops at an island in the shape of a yawn.', 'It stops exactly here. It always does, on the fourth try. This was the third.', 'It stops exactly here. "Told you," says Contour.'))),
                   white=lambda: (say(h, 'white', ('Nothing is drawn there. In the corner, very small: "Please go and look."', 'You look longer. It is not empty. It is snow.', 'Little Legend hands you a pencil. You draw a small boot. It is the best boot on the map.')), h.count('w2') == 2 and (h.g.sfx('win', 0.35), h.reward('carto', 25, 'Drew something on the white spot at You Are Here'))))


def clockcore(h, S):
    """inside the plinth, under nine hundred wheels: the heart swings, and three of its wheels are standing against the wall"""
    P = [(-4.6, 0), (4.6, 0), (4.6, 9.0), (-4.6, 9.0)]
    dusk(h, (0.24, 0.20, 0.17), (0.15, 0.10, 0.06), (0.32, 0.21, 0.11), (0.15, 0.11, 0.08)); h.shell(S, P, 'panel', 6.2, 'prism', ceiling='boards', dark=0.4, beams=4, tint=(1.08, 0.86, 0.66), ground=(1.0, 0.84, 0.70))
    h.set(S, 'pr_works', 0, 8.9, 0, box=(5.7, 0.8)); h.heart = Beat(h); h.movers.append(h.heart.update); h.lamp((0, 6.0, 2.2), (1.0, 0.62, 0.28), 0.05); pool(h, 0, 5.4, 3.6, (1.0, 0.58, 0.24), 0.45)
    for x, z, s, v, nm in ((-3.6, 4.9, 1.2, 10, 0), (-2.0, 5.2, 0.9, -14, 1), (3.6, 4.8, 1.1, -12, 0), (2.2, 5.3, 0.8, 17, 1)):
        g = one(h, f'pr_wheel{nm}', x, 8.6, z, 0, s); h.spin.append((g, 0, 0, v))
    h.set(S, 'pri_valve', -4.1, 2.2, 90, r=0.4, s=0.9); h.set(S, 'pri_pipes', 4.4, 3.0, -90, r=0.4, s=0.7); h.set(S, 'prop_crate', -3.9, 5.6, 10, r=0.5); h.set(S, 'pr_stool', 3.6, 5.6, 0, r=0.25); h.pendant(S, -2.6, 2.4, 3.0, 0.8, 2.4); h.pendant(S, 2.6, 2.4, 3.0, 0.8, 2.4); h.way_out(S, 'under', -4.5, 7.0, 90); h.shade(S)
    h.mg = Wheels(h, ((-1.35, 1.5), (0.1, 1.75), (1.12, 1.6))); h.touch(0, 6.6, 1.2, 'Hold your hand to the beat', 'beat', 1.2)


def observatory(h, S):
    """a round hall under the dome: the great eye in the middle, the sky on the ceiling"""
    P = [(6.4 * math.sin(a), 6.4 - 6.4 * math.cos(a)) for a in (math.radians(-22.5 + 45 * i) for i in range(8))]; d = P[0][1]; P = [(x, y - d) for x, y in P]
    dusk(h, (0.17, 0.20, 0.33), (0.09, 0.08, 0.10), (0.17, 0.18, 0.28), (0.06, 0.08, 0.17)); h.shell(S, P, 'panel', 5.4, 'prism', ceiling=False, tint=(0.72, 0.80, 1.18), ground=(0.62, 0.70, 1.0)); h.tiles(S, 'boards', 8.4, True, (0.10, 0.12, 0.26))
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):          # the wall goes on above, a little darker
        L = math.hypot(x1 - x0, y1 - y0); S.put('pr_wall', (x0 + x1) / 2, (y0 + y1) / 2, 5.4, math.degrees(math.atan2(y1 - y0, x1 - x0)) + 180, sx=L / 3.0, sz=0.72, tint=(0.4, 0.46, 0.8))
    h.set(S, 'pr_mount', 0, 5.8, 0, r=1.35); h.eye = one(h, 'pr_eye', 0, 5.8, 0.9, 0, 0.92); h.sky = Sky(h, (0, 5.8)); h.movers.append(h.sky.update); h.set(S, 'pr_starboard', 5.2, 8.2, -68, box=(2.7, 0.3)); h.set(S, 'pr_starboard', -5.2, 8.2, 68, box=(2.7, 0.3)); h.set(S, 'pr_globe', -4.6, 3.0, 0, r=0.6); h.set(S, 'pr_desk', 4.4, 3.4, -60, box=(1.5, 1.1, 0))
    h.set(S, 'pri_armil', 0, 10.4, 0, r=0.6, s=0.34); h.set(S, 'pr_stool', 2.6, 4.2, 0, r=0.25); h.lamp((-4.0, 8.0, 2.0), AMBER, 0.09); h.lamp((4.0, 8.0, 2.0), AMBER, 0.09); h.lamp((0, 3.2, 2.2), CYAN, 0.06); pool(h, 0, 5.8, 4.4, (0.4, 0.6, 1.0), 0.3); h.pendant(S, 4.2, 3.4, 2.5, 0.7, 2.2); h.shade(S)
    h.touch(0, 3.7, 1.3, 'Turn the great eye', 'turn', 1.5); h.touch(-1.7, 4.6, 1.3, 'Look through it', 'look', 1.4); h.mg = T.Touch(h, turn=h.sky.turn, look=h.sky.look)


def musiclab(h, S):
    """inside the shell: seven-sided, soft, and the floor is the instrument"""
    P = [(-3.6, 0), (3.6, 0), (5.6, 3.4), (5.0, 7.6), (2.4, 10.2), (-2.4, 10.2), (-5.0, 7.6), (-5.6, 3.4)]
    dusk(h, (0.24, 0.20, 0.32), (0.13, 0.09, 0.13), (0.26, 0.18, 0.30), (0.14, 0.10, 0.20)); h.shell(S, P, 'panel', 4.8, 'prism', ceiling='boards', dark=0.4, tint=(1.04, 0.84, 1.14), ground=(0.86, 0.74, 1.0))
    h.set(S, 'pr_organ', 0, 9.0, 0, box=(2.7, 1.0, 0)); h.set(S, 'pr_horn', -3.6, 8.2, 40, r=0.45); h.set(S, 'pr_horn', 3.6, 8.2, -40, r=0.45); h.set(S, 'kr_drum', 4.4, 5.6, -60, r=0.6); h.set(S, 'kr_harp', -4.6, 5.4, 60, r=0.5); h.set(S, 'pr_stool', 1.2, 7.8, 0, r=0.25); S.put('kr_cushions', -4.2, 2.6, 0, 30); S.put('kr_cushions', 4.3, 2.6, 0, -40)
    h.lamp((-3.0, 7.0, 2.2), PINK, 0.08); h.lamp((3.0, 7.0, 2.2), CYAN, 0.08); h.pendant(S, 0, 8.0, 3.0, 0.8, 2.6); lights(h, (-5.0, 2.6, 4.2), (5.0, 2.6, 4.2), 0.5, 24, COLS); lights(h, (-4.6, 6.6, 4.2), (4.6, 6.6, 4.2), 0.5, 24, COLS); h.shade(S)
    h.floor5 = Stones(h, tuple((2.0 * math.sin(math.radians(72 * i)), 4.4 + 1.55 * math.cos(math.radians(72 * i))) for i in range(5))); h.movers.append(h.floor5.update); h.touch(0, 8.2, 1.2, 'Play the organ of light', 'organ', 1.5); h.touch(-3.2, 7.4, 1.4, 'Speak into the horn', 'horn', 1.4)
    h.mg = T.Touch(h, organ=lambda: (h.g.sfx('loc_synth', 0.4) if h.count('o2') % 3 == 0 else h.g.sfx(f'chime{random.randrange(6)}', 0.45, 0.6), puff(h, 0, 9.4, 2.4, COLS[h.count('o3') % 5], 16), say(h, 'organ', ('It plays green. You did not know that you knew green.', 'A deep one. Somewhere under the floor, somebody knocks. In time.', 'Mezzo hums along and writes something down. Then she crosses it out. Then she kisses the paper.'))),
                   horn=lambda: (h.g.sfx('pop', 0.35, 0.7), say(h, 'horn', ('You say hello. It comes out as a cello.', 'You say your name. It comes out in three parts, with a small drum.', 'You say nothing. It is the best one so far.'))))


def lens(h, S):
    """a crooked warm room under the street, full of glasses; in one of the lenses you are eight feet tall"""
    P = [(-4.4, 0), (4.4, 0), (4.4, 5.6), (5.8, 7.0), (5.8, 10.2), (-4.4, 10.2)]
    dusk(h, (0.28, 0.24, 0.21), (0.18, 0.12, 0.08), (0.34, 0.23, 0.13), (0.19, 0.14, 0.11)); h.shell(S, P, 'panel', 4.0, 'boards', gaps=((0, 1.4, 'window'), (0, 7.4, 'window')), windows='prism', ceiling='boards', dark=0.45, beams=4, tint=(1.14, 0.94, 0.80), sun=(0.12, 0.07, 0.04), pane=(1.0, 0.66, 0.36))
    [h.set(S, 'pr_glasses', *q, box=(2.4, 0.2)) for q in ((-4.3, 3.0, 90), (-4.3, 5.8, 90), (4.3, 3.2, -90))]; h.set(S, 'pr_grinder', 2.4, 8.2, 160, box=(1.3, 0.7, 0)); h.set(S, 'pr_biglens', -2.2, 7.8, 30, r=0.6); h.set(S, 'pr_desk', 2.6, 4.6, 80, box=(1.5, 1.1, 0), s=0.9); h.set(S, 'pri_pipes', 5.6, 8.6, -90, r=0.4, s=0.6); h.set(S, 'pr_lightbench', -1.0, 9.6, 0, box=(2.4, 0.8, 0), s=0.85)
    h.pendant(S, 2.4, 7.4, 2.6, 0.8, 2.6); h.pendant(S, -2.6, 3.8, 2.6, 0.8, 2.6); h.lamp((-2.2, 6.8, 1.6), CYAN, 0.10); pool(h, -2.2, 6.6, 2.0, CYAN, 0.3); h.rug(S, 'pr_rug', 0, 3.2, 0, 0.8); h.way_out(S, 'boiler', 4.2, 10.1, 0); h.shade(S); h.mg = Grind(h, (2.4, 7.2)); h.touch(2.4, 7.2, 1.2, 'Grind a lens with Iris', 'start', 1.4); h.touch(-1.8, 6.9, 1.4, 'Look through the tall lens', 'tall', 1.5); h.touch(-3.6, 4.4, 1.6, 'Try on a pair of glasses', 'try', 1.4)


def capsule(h, S):
    """a quiet blue corridor with round beds on both sides, two high, and a lamp like a small moon"""
    P = [(-4.6, 0), (4.6, 0), (4.6, 10.8), (-4.6, 10.8)]
    dusk(h, (0.19, 0.20, 0.31), (0.12, 0.09, 0.10), (0.24, 0.18, 0.22), (0.10, 0.11, 0.19)); h.shell(S, P, 'panel', 4.4, 'boards', ceiling='boards', dark=0.4, beams=4, tint=(0.80, 0.80, 1.12), ground=(0.72, 0.68, 0.92))
    for s in (-1, 1):
        for y in (4.2, 8.0):
            S.put('pr_capsules', s * 4.5, y, 0, -90 * s); h.rects.append((min(s * 3.2, s * 4.6), y - 1.9, max(s * 3.2, s * 4.6), y + 1.9))
    h.set(S, 'pr_desk', 2.6, 1.6, 90, box=(1.5, 1.1, 0), s=0.9); h.set(S, 'pr_slippers', -3.4, 0.4, 180, box=(1.9, 0.4)); [h.set(S, 'pr_moonlamp', x, y, 0, r=0.28) for x, y in ((-2.7, 2.0), (2.75, 6.1), (-2.75, 6.1))]; [h.lamp((x, y, 1.3), (1.0, 0.76, 0.46), 0.07) for x, y in ((-2.4, 2.2), (2.3, 6.1), (-2.3, 6.1))]; [pool(h, x, y, 2.2, AMBER, 0.32) for x, y in ((-2.4, 2.2), (2.2, 6.1), (-2.2, 6.1))]
    h.rug(S, 'pr_rug', 0, 6.0, 0, 1.1); h.set(S, 'pr_moonlamp', 0, 9.8, 0, r=0.3, s=1.6); h.lamp((0, 9.4, 1.8), VIOLET, 0.07); lights(h, (-2.8, 10.4, 3.9), (2.8, 2.4, 3.9), 0.4, 26, ((0.8, 0.86, 1.0), (1.0, 0.86, 0.6))); h.way_out(S, 'roof', -1.8, 10.7, 0); h.shade(S); h.touch(2.6, 4.2, 1.2, 'Lie down for a moment', 'lie', 1.6); h.touch(-2.6, 8.0, 1.3, 'Listen at capsule seven', 'seven', 1.5); h.touch(-3.0, 1.0, 0.8, 'Borrow a pair of slippers', 'slip', 1.4)
    dreams = ('The ceiling is written full, very small: "Once there was a city that never slept. It was very tired."', 'You dream that you are a lamp. Somebody reads by you. It is a good book.', 'You dream of soup. This must be number three.', 'You dream that you are awake, in a round bed, in a glass street. You are. Good morning!')
    h.mg = T.Touch(h, lie=lambda: (h.g.sfx('chime0', 0.35, 0.5), say(h, 'lie', dreams, 4.6), times(h, 'lie') == 3 and h.reward('capsule', 25, 'Three dreams at The Soft Landing')), seven=lambda: (h.g.sfx('splash', 0.15, 0.7), say(h, 'seven', ('Waves. And, quite far off, somebody selling ice cream.', 'A gull. It is asleep, too.', 'A voice says: "Close the door, you are letting the tide out."'))), slip=lambda: say(h, 'slip', ('They are two left ones. They are the softest two left ones in the world.', 'These ones hum. Snooze says that is a feature.', 'They fit. They have always been yours. You bring them back every time.')))


# ==================================================================== things that move and answer
class Beam(MiniGame):
    """three mirrors between a lamp and a crystal; each turns by an eighth, and the light goes where they send it"""
    SRC, GOAL, MIRRORS = (4.6, 9.0), (-3.2, 7.4), ((1.6, 9.0), (1.6, 5.4), (-3.2, 5.4)); OK = (1, 1, 3)          # which way each has to stand: a quarter of a half turn each

    def __init__(self, h):
        super().__init__(h)
        self.k = [random.choice([q for q in range(4) if q != ok]) for ok in self.OK]; self.a = [45.0 * k for k in self.k]; one(h, 'pr_source', *self.SRC, 0, -90); one(h, 'pr_waiter', *self.GOAL, 0, 0); h.circles += [(*self.SRC, 0.5), (*self.GOAL, 0.45), *((x, y, 0.35) for x, y in self.MIRRORS)]
        self.m = [one(h, 'pr_mirror', x, y, 0, 0) for x, y in self.MIRRORS]; self.rays = []; self.done = False; self.lamp = [Point3(self.GOAL[0], self.GOAL[1] - 0.4, -99.0), CYAN, 0.035, True]; h.lamps.append(self.lamp); h.lamp((self.SRC[0] - 0.8, self.SRC[1], 1.5), AMBER, 0.08)
        [h.items.append((Point3(x, y, 1.4), 'Turn the mirror', ('mg', 'turn', i), 1.25)) for i, (x, y) in enumerate(self.MIRRORS)]; self._trace()

    def _trace(self):
        """follow the light from mirror to mirror; it stops where nobody sends it on"""
        for r in self.rays:
            r.removeNode()
        self.rays = []; pts = [self.SRC]; x, y = self.SRC; dx, dy = -1.0, 0.0; left = dict(enumerate(self.MIRRORS)); hit = False
        for _ in range(5):
            t, who = 14.0, None
            for i, (mx, my) in [*left.items(), ('goal', self.GOAL)]:
                s = (mx - x) * dx + (my - y) * dy; off = abs((mx - x) * dy - (my - y) * dx)
                if s > 0.2 and off < 0.3 and s < t:
                    t, who = s, i
            if who is None:
                while t > 0.2 and not self.h.inside(x + dx * t, y + dy * t):
                    t -= 0.2
            x, y = x + dx * t, y + dy * t; pts.append((x, y))
            if who == 'goal':
                hit = True
            if who is None or who == 'goal':
                break
            left.pop(who); a = math.radians(45.0 * self.k[who]); nx, ny = math.sin(a), -math.cos(a); q = dx * nx + dy * ny
            if abs(q) < 0.1:
                pass          # edge on: it goes by
            else:
                dx, dy = round(dx - 2 * q * nx, 4), round(dy - 2 * q * ny, 4)
        self.rays = [ray(self.h.node, Point3(*a, 1.42), Point3(*b, 1.42), 0.045, (1.0, 0.86, 0.55)) for a, b in zip(pts, pts[1:])]; return hit

    def action(self, args):
        if args[0] == 'turn':
            i = args[1]; self.k[i] = (self.k[i] + 1) % 4; g = self.h.g; g.sfx('step_hard1', 0.35, 1.5)
            if self._trace():
                self.lamp[0].setZ(1.8); g.sfx('win', 0.4); puff(self.h, self.GOAL[0], self.GOAL[1], 1.6, CYAN, 40); g.ui.toast('There! The crystal wakes and the whole room turns blue. "It only needed asking," says Filament.', 4.6); self.h.reward('beam', 40, 'Led the light home at The Lightworks'); self.done = True
            else:
                self.lamp[0].setZ(-99.0); g.sfx('chime1', 0.2, 1.4)
        elif args[0] == 'dark':
            say(self.h, 'dark', ('It is not empty. A little dark comes out, looks round, and goes back in.', 'You whisper into it. It keeps the whisper.', 'Wattson gently puts the lid on. "It gets shy," he says.')); self.h.g.sfx('whoosh', 0.25, 0.6)

    def update(self, dt, p):
        super().update(dt, p)
        for i, n in enumerate(self.m):
            d = (45.0 * self.k[i] - self.a[i] + 90) % 180 - 90; self.a[i] += d * min(1.0, dt * 9); n.setH(self.a[i])


class Pages:
    """a glass page in the light throws its picture on the floor; the picture turns slowly"""
    WORDS = ('A ship of blue light sails over the floor, and over your boots.', 'A forest. The trees wave. You wave back, to be polite.', 'A great wheel, going nowhere, very beautifully.', 'A house with one lit window. Somebody is reading in it. It is you.')

    def __init__(self, h, c):
        self.h, self.c, self.t, self.k = h, c, 0.0, -1; self.n = []; rnd = random.Random(5)
        for q in range(4):
            top = h.node.attachNewNode('page'); top.setPos(c[0], c[1], 0.05); top.hide(); self.n.append(top)
            for i in range(14):
                a = math.tau * i / 14; r = (0.6 + 1.3 * (i % 2), 0.4 + 0.13 * i, 1.7, 0.5 + 1.2 * rnd.random())[q]; b = one(h, 'pr_floor', math.cos(a) * r, math.sin(a) * r, 0, math.degrees(a) + 45 * (q % 2)); b.reparentTo(top); b.setScale(0.12 + 0.05 * (i % 3), 0.12 + 0.07 * ((i + q) % 3), 0.01); look.unlit(b); b.setTextureOff(1); b.setColorScale(*COLS[(i + q) % 5], 1)

    def next(self):
        if self.k >= 0:
            self.n[self.k].hide()
        self.k = (self.k + 1) % 4; self.n[self.k].show(); h = self.h; h.g.sfx(f'chime{self.k + 1}', 0.4, 0.8); puff(h, *self.c, 0.4, COLS[self.k], 18); h.g.ui.toast(self.WORDS[self.k], 3.6)

    def update(self, dt, p):
        self.t += dt
        if self.k >= 0:
            self.n[self.k].setH(9 * self.t); self.n[self.k].setScale(1 + 0.04 * math.sin(self.t * 0.8))


HELD = 0.64                     # how large an open book looks beside one on the shelf: it hangs close before your eyes


class GlassBooks:
    """every game of the galaxy is a book of glass. The books float before the shelf of their kind; the one you look at comes to meet you, and when you take it, it
    opens in the air and its game rises out of the pages. Miss Pane's riddle: she knows what is in a book, but not where she put it"""
    def __init__(self, h, shelves):
        from . import devgames
        from .data import GAME, GAMES, GENRES
        from .halls_art import plaque, sign
        from .reel import Reel
        self.h, self.g, self.t, self.out, self.q, self.hunt = h, h.g, 0.0, None, [], None
        for genre, x, y, d in shelves:
            a = math.radians(d); fx, fy, ux, uy = math.sin(a), -math.cos(a), math.cos(a), math.sin(a); games = [q[0] for q in GAMES if q[3] == genre][:4]; extra = [q[0] for q in devgames.of_genre(genre)[:1]]
            sign(h, plaque(h, GENRES[genre][0], None, 1.7, 0.36), x + fx * 0.52, y + fy * 0.52, 2.52, d, 1.7, 0.36, False)
            for i, gid in enumerate(games + extra):
                o, z = (-0.93 + 0.62 * i, 1.16 + 0.16 * (i % 2)) if i < 4 else (0.0, 1.86); px, py = x + fx * 0.62 + ux * o, y + fy * 0.62 + uy * o; col = COLS[(i + len(self.q)) % len(COLS)]
                n = h.node.attachNewNode('glass-book'); body, front = one(h, 'pr_gbook', 0, 0, 0), one(h, 'pr_gbookfront', 0, 0, 0); hinge = n.attachNewNode('hinge'); body.reparentTo(n); front.reparentTo(hinge); cover = h.g.world.cover_tex(gid)
                self._picture(hinge, cover, -0.0685); page = self._picture(n, cover, -0.064); page.hide(); k = len(self.q)
                self.q.append(dict(gid=gid, title=GAME[gid]['title'], n=n, hinge=hinge, page=page, home=Vec3(px - ux * 0.22, py - uy * 0.22, z), h=float(d), u=Vec3(ux, uy, 0), f=Vec3(fx, fy, 0), pull=0.0, k=0.0, room=0.0, open=0.0)); h.items.append((Point3(px, py, z + 0.3), f"Take out {GAME[gid]['title']}", ('mg', 'take', k), 1.5))
        self.show = h.node.attachNewNode('out-of-the-book'); self.reel = Reel(h.g, self.show, 0.66, 0.371); self._gold()

    def _picture(self, parent, tex, y):
        m = CardMaker('cover'); m.setFrame(0.065, 0.375, 0.085, 0.498); c = parent.attachNewNode(m.generate()); c.setY(y); c.setTexture(tex, 1); look.unlit(c); return c

    def _gold(self):
        """books you wished for wear a warm light"""
        w = self.g.save['wish']
        for q in self.q:
            q['n'].setColorScale(*((1.35, 1.12, 0.72, 1) if q['gid'] in w else (1, 1, 1, 1)))

    # ------------------------------------------------------------ a book in your hands
    def take(self, k):
        from . import finds
        g, q = self.g, self.q[k]
        if self.out is not None:
            self.back()
        if self.hunt is not None and not self._found(q):
            return
        mid = q['home'] + q['u'] * 0.22; q['face'] = q['h']; self.out = k; q['to'] = Vec3(mid.x, mid.y, 1.47) + q['f'] * 0.62; q['side'] = q['u']; q['by'] = Vec3(mid.x, mid.y, 0) + q['f'] * 1.9; f = -q['f']
        self.show.setPos(q['to'] + Vec3(0, 0, 0.6) - f * 0.02); self.show.setH(q['face']); g.sfx('chime1', 0.4, 1.2); g.sfx('whoosh', 0.2, 1.3); seen = g.save.d.setdefault('glassbooks', []); m = finds.GAME[q['gid']]; self.wait = 1.1
        if q['gid'] not in seen:
            seen.append(q['gid']); g.save.write()
        n = len(seen); self.words = f"{m['blurb']} {finds.why(q['gid'])}"
        if n == 3:
            self.h.reward('glasslib', 25, 'Read three books of glass')
        elif n == len(self.q) and n >= 24:
            self.h.reward('glasslib-all', 120, 'Read every book in the glass library')

    def _step_back(self, q, p, dt):
        g = self.g; k = min(1.0, dt * 6); b = g.body.getPos(self.h.root); turn = (q['h'] - g.body.getH(self.h.root) + 180) % 360 - 180; g.vel = Vec3(0)
        g.body.setPos(self.h.root, b.x + (q['by'].x - b.x) * k, b.y + (q['by'].y - b.y) * k, b.z); g.body.setH(self.h.root, g.body.getH(self.h.root) + turn * k); g.pitch += -g.pitch * k; g.head.setP(g.pitch)

    def _offer(self):
        from . import finds
        q = self.q[self.out]; self.reel.play(q['gid']); finds.offer(self.g, q['gid'], q['title'], self.words, self.answered, more='Put it back')

    def answered(self, yes):
        if yes is not None:
            self.back(yes)
        else:
            self.wait = 0.6

    def back(self, wished=False):
        if self.out is not None:
            q = self.q[self.out]; self.out = None; self.reel.stop(); self.g.chat.close(); self.g.sfx('tag', 0.3); q['page'].hide(); self._gold()
            if wished:
                puff(self.h, q['to'].x, q['to'].y, q['to'].z + 0.3, (1.0, 0.82, 0.45), 26)

    # ------------------------------------------------------------ the riddle
    def riddle(self):
        if self.hunt is not None:
            self.ask(); return
        self.back(); pool = random.sample([q for q in self.q if not q['gid'].startswith('my-')], 3); self.hunt = dict(q=pool, i=0, miss=0); self.ask()

    def ask(self):
        from .data import GAME
        w = self.hunt; b = GAME[w['q'][w['i']]['gid']]['blurb']; self.h.show_hud(f"LOST BOOK {w['i'] + 1} OF 3", b)
        self.g.chat.say('Miss Pane', f'"I remember every word of it, only not where I put it. {b} Would you look for me?"', [('I will find it', lambda: None), ('Not now', self.drop)])

    def drop(self): self.hunt = None; self.h.show_hud('')

    def _found(self, q):
        """was that the book she meant? True opens it"""
        w, g = self.hunt, self.g
        if q is not w['q'][w['i']]:
            w['miss'] += 1; g.sfx('fail', 0.35); q['pull'] = 0.0; g.ui.toast(f"Miss Pane shakes her head. That one is {q['title']}.", 2.4); return False
        w['i'] += 1; g.sfx(f"chime{w['i'] + 1}", 0.5); puff(self.h, q['home'].x, q['home'].y, 1.6, COLS[w['i'] % len(COLS)], 30)
        if w['i'] < 3:
            g.ui.toast('"That is it! Have a look, you have earned it."', 3.0); from .data import GAME; self.h.show_hud(f"LOST BOOK {w['i'] + 1} OF 3", GAME[w['q'][w['i']]['gid']]['blurb'])
        else:
            m = w['miss']; self.drop(); b, best = self.h.best('panebooks', m); g.sfx('win', 0.45); g.ui.toast('All three! ' + ('Not one wrong book. Miss Pane polishes her glasses, twice.' if m == 0 else f'{m} wrong book{"s" if m > 1 else ""} on the way. Best: {best}.'), 4.5); self.h.reward('panebooks', 40, 'Found the lost books of the glass library')
        return True

    def update(self, dt, p):
        self.t += dt; g = self.g; fo = getattr(g, 'focus', None); look_at = fo.action[2] if fo is not None and fo.action[:2] == ('mg', 'take') else None
        if self.out is not None:
            q = self.q[self.out]
            if q['k'] < 1.0:                                         # you take a step back with it, so that all of it is before your eyes
                self._step_back(q, p, dt)
            elif math.hypot(p.x - q['by'].x, p.y - q['by'].y) > 0.8 and not g.ui.open:
                self.back()
            elif self.wait is not None:
                self.wait -= dt
                if self.wait <= 0:
                    self.wait = None; q['page'].show(); self._offer()
            if self.reel.playing and not g.ui.open:
                self.reel.update(dt)
        for k, q in enumerate(self.q):
            mine = k == self.out; near = k == look_at and not mine and self.out is None; q['pull'] += ((1.0 if near else 0.0) - q['pull']) * min(1.0, dt * 7); was = q['k']; q['k'] = min(1.0, was + dt * 1.5) if mine else max(0.0, was - dt * 1.6); u = q['k']; u = u * u * (3 - 2 * u); goal = 1.0 if mine and q['k'] > 0.75 else 0.0; q['open'] += (goal - q['open']) * min(1.0, dt * 4)
            q['room'] += ((1.0 if self.out is not None and not mine else 0.0) - q['room']) * min(1.0, dt * 4)                  # the others draw back a little while one is open
            at = q['home'] + q['f'] * (0.16 * q['pull'] - 0.34 * q['room']) + Vec3(0, 0, 0.03 * math.sin(self.t * 0.9 + k * 1.7) + 0.05 * q['pull'])
            if u > 0:
                to = q['to'] - q['side'] * (0.22 * HELD * (1 - q['open'])); at = at + (to - at) * u + Vec3(0, 0, 0.35 * math.sin(math.pi * u)); q['n'].setH(q['h'] + ((q['face'] - q['h'] + 180) % 360 - 180) * u)
            else:
                q['n'].setH(q['h'])
            q['n'].setScale(1 + (HELD - 1) * u); q['n'].setPos(at); q['hinge'].setH(-158 * q['open']) if q['open'] > 0.002 or was > 0 else None


class Wires(MiniGame):
    """three wires, three sockets: the lamp on the left asks for a colour, and you say which one goes there"""
    NAMES = ('blue', 'pink', 'yellow')

    def __init__(self, h, at):
        super().__init__(h); x, y, d = at; a = math.radians(d); self.f = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)); self.w = []; self.order = [0, 1, 2]; self.near = self.f(0, -1.1); self.t = 0.0
        self.bot = one(h, 'pr_sleeper', 0.2, 5.5, 0.38, 0, 0.9); self.up = 0.0; h.touch(*self.near, 1.4, 'Wake a robot with Doctor Solder', 'start', 1.4)

    def action(self, args):
        g = self.h.g
        if args[0] == 'start':
            self.start() if not self.active else self._ask()
        elif args[0] == 'plug':
            self.plug(args[1])
        elif args[0] == 'wake':
            g.sfx('chime0', 0.3, 0.7); say(self.h, 'wake', ('"Five more minutes," says the first one. The second one says "zzz" in capitals.', 'One of them smiles in its sleep. A small lamp goes on, thinks, and goes off.', '"Is it Tuesday?" No. "Then no."'))
        elif args[0] == 'heart':
            g.sfx('step_hard0', 0.4, 0.8); say(self.h, 'heart', ('Tick. Tick. Tick. ...Tick. It noticed you.', 'It ticks a little faster now. So do you.', 'You breathe slowly. It slows down with you. "That is all medicine is," says the doctor.'), 3.8)

    def start(self):
        super().start(); self.n = 0; self.want = [random.randrange(3) for _ in range(5)]; self.left = 5.0
        for i in range(3):
            x, y = self.f(-0.62 + 0.62 * i, -0.75); self.h.items.append((Point3(x, y, 1.35), f'The {self.NAMES[i]} wire', ('mg', 'plug', i), 0.75))
        self._ask()

    def _ask(self): self.h.show_hud(f'WIRE {self.n + 1} OF 5', f'the lamp asks for: {self._riddle()}')

    def _riddle(self): return (('the sky at noon', 'a flamingo', 'an egg, inside'), ('the sea', 'bubble gum', 'a lemon'), ('a cold nose', 'a proud pig', 'the sun'), ('ink', 'a rose', 'butter'), ('Monday', 'a blush', 'a taxi'))[self.n][self.want[self.n]]

    def plug(self, i):
        if not self.active:
            return
        g = self.h.g
        if i != self.want[self.n]:
            g.sfx('fail', 0.3, 1.3); g.ui.toast('Bzzt. It hiccups. "That tickles," says the robot, asleep.', 2.0); return
        self.n += 1; g.sfx(f'chime{self.n}', 0.45); x, y = self.near; puff(self.h, x, y, 1.5, COLS[i], 10)
        if self.n == 5:
            t = self.clock; self._end(); self.up = 7.0; self.h.best('wires', int(t)); g.sfx('win', 0.45); g.ui.toast('"Oh," says the robot. "Hello. Is it always this bright? I LIKE it."', 5.0); self.h.reward('wires', 35, 'Woke somebody up at Loose Screws')
        else:
            self._ask()

    def _end(self): self.stop(); self.h.items[:] = [i for i in self.h.items if i[2][:2] != ('mg', 'plug')]

    def update(self, dt, p):
        super().update(dt, p); self.t += dt; self.up = max(0.0, self.up - dt); k = min(1.0, self.up); self.bot.setPos(0.2, 5.5 - 0.1 * k, 0.38 + 0.16 * k * abs(math.sin(self.t * 5))); self.bot.setR(8 * k * math.sin(self.t * 5)); self.bot.setP(-3 + 3 * k + 1.2 * math.sin(self.t * 1.1))
        if self.active and math.hypot(p.x - self.near[0], p.y - self.near[1]) > 4.0:
            self._end(); self.h.g.ui.toast('The robot turns over and sleeps on. It does not mind.', 2.2)


class Echoes(MiniGame):
    """the great machine shows a row of lights and you play it back; each round is one longer"""
    def __init__(self, h, c):
        super().__init__(h); self.pads = []; self.hot = [0.0] * 4; self.tune = []; self.show_ = []; self.wait = 0.0; self.at = 0; self.c = c
        for i in range(4):
            x = c[0] - 0.96 + 0.64 * i; n = one(h, f'pr_pad{i}', x, c[1] - 0.44, 1.05, 0, 1.0); n.setP(16); self.pads.append(n); h.items.append((Point3(x, c[1] - 1.0, 1.15), f'The {("blue", "pink", "yellow", "green")[i]} light', ('mg', 'pad', i), 0.95))
        h.touch(0, 8.4, 1.4, 'Put in a coin (it gives it back)', 'start', 1.3)

    def action(self, args):
        if args[0] == 'start':
            self.start()
        elif args[0] == 'pad':
            self.press(args[1])
        elif args[0] == 'old':
            self.h.g.sfx('pop', 0.4, 1.4); say(self.h, 'old', ('You are a square. You avoid a circle. The circle says sorry.', 'Level one. Level one. Level one. It is a very good level.', 'GAME OVER, it says. And under it: "but not for you."', 'You find a secret room. There is a small square in it, reading.'))
        elif args[0] == 'prize':
            say(self.h, 'prize', ('Bears, cogs and cups. The smallest bear costs a million points. He is worth it.', 'One of the bears winks. Pixel says they are not supposed to do that before noon.', 'There is a cup with your name on it. Nobody knows since when.'))

    def _lit(self, i, k=1.0): self.hot[i] = k; self.h.g.sfx(f'chime{(0, 2, 3, 5)[i]}', 0.5, 1.2)

    def start(self):
        if not self.active:
            super().start(); self.tune = [random.randrange(4) for _ in range(3)]; self.h.g.ui.toast('Watch the lights. Then play them back.', 2.4); self._play()

    def _play(self): self.show_ = list(self.tune); self.wait = 1.0; self.at = 0; self.h.show_hud('WATCH', f'{len(self.tune)} lights')

    def press(self, i):
        self._lit(i); g = self.h.g
        if not self.active or self.show_:
            return
        if i != self.tune[self.at]:
            n = len(self.tune) - 1; self.stop(); _, best = self.h.best('echoes', n, False); g.sfx('fail', 0.4); g.ui.toast(f'So close! {n} lights. Best: {best}. HILDA is still up there, smiling.', 3.8); return
        self.at += 1
        if self.at == len(self.tune):
            if len(self.tune) == 6:
                self.h.reward('echoes', 45, 'Six lights at The Thousand Levels'); g.sfx('win', 0.45); g.ui.toast('Six! Pixel has stopped chewing. Go on!', 2.6)
            if len(self.tune) >= 10:
                self.stop(); self.h.best('echoes', 10, False); g.ui.toast('TEN! The board thinks for a long time. Then it writes your name, one place under HILDA.', 5.0); return
            self.tune.append(random.randrange(4)); self._play()
        else:
            self.h.show_hud('YOUR TURN', f'{self.at} of {len(self.tune)}')

    def update(self, dt, p):
        super().update(dt, p)
        for i, n in enumerate(self.pads):          # a light comes up softly and goes down slowly: nothing flashes
            self.hot[i] = max(0.0, self.hot[i] - dt * 1.7); k = self.hot[i]; q = 0.42 + 0.9 * k * k * (3 - 2 * k); n.setColorScale(q, q, q, 1); n.setZ(1.05 - 0.02 * k)
        if self.active and self.show_:
            self.wait -= dt
            if self.wait <= 0:
                self._lit(self.show_.pop(0)); self.wait = max(0.5, 0.8 - 0.03 * len(self.tune))
                if not self.show_:
                    self.h.show_hud('YOUR TURN', f'0 of {len(self.tune)}')
        if self.active and p.y < 5.5:
            self.stop(); self.h.g.ui.toast('The great machine waits. It has waited since a Wednesday.', 2.4)


class Spice(T.Meter):
    """throw the spices in when the pot sings: four pinches, and the pot gets more excited every time"""
    def __init__(self, h, at): super().__init__(h); self.at = at; self.n = self.good = 0; self.t = 0.0

    def action(self, args):
        if args[0] == 'start':
            self.start()
        elif args[0] == 'pull':
            self.h.g.sfx('whoosh', 0.3, 0.8); say(self.h, 'pull', ('You pull. It comes. It comes. It comes. You stop. It would have gone on.', 'Somewhere far below, somebody pulls back. Gently.', 'Chef Udo shakes his head. "Many have tried," he says. "They were all very full."'), 3.8)

    def start(self):
        if not self.active:
            super().start(); self.t = 0.0; self.n = self.good = 0; self._next(); self.h.g.ui.toast('Press E when the pot sings.', 2.6)

    def _next(self): self.gauge(random.uniform(0.3, 0.75), 0.085 - 0.012 * self.n); self.h.show_hud(('GINGER', 'STAR ANISE', 'CHILLI', 'A PINCH OF NOBODY KNOWS')[self.n], 'E: throw it in')

    def click(self):
        if not self.active:
            return
        s = self.grade(); self.good += s; self.n += 1; g = self.h.g; g.sfx('splash' if s else 'fail', 0.35, 1.4); puff(self.h, 0.1, 5.7, 1.7, COLS[(self.n + 1) % 5] if s else (0.6, 0.6, 0.6), 18); g.ui.toast(('The pot sniffs. "Hm," says the pot.', 'Good! It hums the second voice.', 'Perfect! The pot hits the high note!')[s], 1.6)
        if self.n < 4:
            return self._next()
        n = self.good; self.stop(); _, best = self.h.best('spice', n, False); g.sfx('win', 0.4); g.ui.toast(f'{n} of 8. Best: {best}.  ' + ('Slurp puts down his bowl. "Lemon, thunder, and a WALTZ," he says.' if n >= 7 else 'Udo tastes it and looks out of the window for a while. That is good.' if n >= 4 else '"Brave," says Chef Udo.'), 5.0)
        if n >= 5:
            self.h.reward('spice', 35, 'Made the pot sing at One Long Noodle')

    def update(self, dt, p):
        super().update(dt, p)
        if self.active:
            self.t += dt; self.point(0.5 + 0.47 * math.sin(self.t * (1.4 + 0.38 * self.n)))
            if math.hypot(p.x - self.at[0], p.y - self.at[1]) > 4.0:
                self.stop(); self.h.g.ui.toast('The pot sings on alone, a little flat.', 2.0)


class Doors(MiniGame):
    """four doors, each says something, and only one of them tells the truth: that is never the one with the wall behind it... or is it? Three riddles in a row"""
    NAMES = ('rose', 'blue', 'copper', 'violet')

    def __init__(self, h, at):
        super().__init__(h); self.d, self.a = [], [0.0] * 4; self.open = [0.0] * 4; self.right = None; self.n = 0; self.at = at
        for i, (x, y, deg) in enumerate(at):
            one(h, 'pr_frame', x, y, 0, deg); r = math.radians(deg); n = one(h, f'pr_door{i}', x - 0.48 * math.cos(r), y - 0.48 * math.sin(r), 0, deg); self.d.append((n, deg)); h.walls.append((x, y, 0.65, 0.15, r)); h.items.append((Point3(x + 0.7 * math.sin(r), y - 0.7 * math.cos(r), 1.3), f'Open the {self.NAMES[i]} door', ('mg', 'door', i), 1.2))

    def action(self, args):
        if args[0] == 'start':
            self.start()
        elif args[0] == 'door':
            self.pick(args[1])
        elif args[0] == 'up':
            say(self.h, 'up', ('The armchair on the ceiling creaks. Somebody has got up to wave back.', '"Mind your head!" calls a voice. "I mean mine! I mean, whose is it?"', 'A newspaper is turned over, up there. Then, politely, the right way up for you.'), 3.8)

    def start(self):
        if not self.active:
            super().start(); self.n = 0; self._ask()
        else:
            self.h.g.ui.toast(self.words, 9.0)

    @staticmethod
    def riddle(rnd=random):
        """-> (which door is the right one, what the four doors say). Exactly one door tells the truth, and only one answer fits"""
        while True:
            say_ = [(rnd.choice(('is', 'not')), rnd.randrange(4)) for _ in range(4)]; fit = [r for r in range(4) if sum((r == w) if q == 'is' else (r != w) for q, w in say_) == 1]
            if len(fit) == 1 and len({*say_}) == 4:
                return fit[0], say_

    def _ask(self):
        self.right, s = self.riddle(); N = self.NAMES; tell = lambda i, q, w: f'{N[i].capitalize()}: "It is ' + ('' if q == 'is' else 'not ') + ('me' if w == i else N[w]) + '."'
        self.words = 'Only ONE door tells the truth. Which one leads on?   ' + '  '.join(tell(i, *q) for i, q in enumerate(s)); self.h.g.ui.toast(self.words, 12.0); self.h.show_hud(f'RIDDLE {self.n + 1} OF 3', '  '.join(tell(i, *q) for i, q in enumerate(s)))

    def pick(self, i):
        g = self.h.g; self.open[i] = 2.4
        if not self.active:
            g.sfx('pop', 0.3, 0.8); say(self.h, 'idle', ('Behind it: the wall. The wall says "Occupied."', 'Behind it: another door, painted on. It is a good painting.', 'Behind it: your own back, going through a door.')); return
        if i == self.right:
            self.n += 1; g.sfx('chime4', 0.45); x, y, _ = self.at[i]; puff(self.h, x, y - 0.4, 1.4, COLS[(1, 0, 2, 3)[i]], 26)
            if self.n == 3:
                self.stop(); self.h.best('doors', 3, False); g.sfx('win', 0.45); g.ui.toast('"Three out of three? Do you know what that makes you?" asks Madam Perhaps. "Therefore," says Therefore, and shakes your hand.', 6.0); self.h.reward('doors', 45, 'Three true doors at The House of Perhaps'); return
            g.ui.toast('Yes! It leads on. To another riddle, of course.', 2.0); self._ask()
        else:
            g.sfx('fail', 0.35); g.ui.toast('A wall. It looks sorry. "Are you sure?" asks Madam Perhaps. "Were you?"', 3.0); self.n = 0; self._ask()

    def update(self, dt, p):
        super().update(dt, p)
        for i, (n, deg) in enumerate(self.d):
            self.open[i] = max(0.0, self.open[i] - dt); want = 1.0 if self.open[i] > 0.4 else 0.0; self.a[i] += (want - self.a[i]) * min(1.0, dt * 5); n.setH(deg - 70 * self.a[i])
        if self.active and p.y < 2.0:
            self.stop(); self.h.g.ui.toast('"Are you leaving, or is the room?"', 2.2)


class Here:
    """a small bright dot walks about on the model of the city: it is you"""
    def __init__(self, h): self.h, self.t = h, 0.0; self.n = one(h, 'pr_pad2', 0, 5, 0.95, 0, 0.16); look.unlit(self.n); self.near = 0.0

    def find(self):
        self.near = 6.0; self.h.g.sfx('chime2', 0.4, 1.3); say(self.h, 'find', ('There you are! The dot in the Glass Heights. You wave. The dot waves.', 'You lean closer. In the tiny house there is a tiny table with a tiny model on it. You decide not to lean closer.', '"Hold still," says Little Legend, and dusts you.'), 4.2)

    def update(self, dt, p):
        self.t += dt; self.near = max(0.0, self.near - dt); k = min(1.0, self.near); x0, y0 = 0.9 * math.sin(self.t * 0.13), 5.19; x1, y1 = -0.45 + 0.06 * max(-1, min(1, p.x / 4)), 5.42 + 0.05 * max(-1, min(1, (p.y - 5) / 4)); self.n.setPos(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, 0.99 + 0.03 * math.sin(self.t * 3)); self.n.setScale(0.16 + 0.10 * k)


class Beat:
    """the heart of the clock core swings before the wheels"""
    def __init__(self, h): self.h, self.t = h, 0.0; self.n = one(h, 'pr_beat', 0, 7.75, 5.8, 0, 1.0); self.fast = 0.0

    def update(self, dt, p): self.fast = max(0.0, self.fast - dt * 0.2); self.t += dt * (1 + 0.8 * self.fast); self.n.setR(15 * math.sin(self.t * 1.9))


class Wheels(MiniGame):
    """three wheels stand about, three pegs are empty: carry each to the peg where it fits, the big ones first"""
    REST = ((-3.0, 4.2), (2.9, 3.4), (3.0, 7.0)); WORDS = ('big', 'middle', 'small')

    def __init__(self, h, pegs):
        super().__init__(h); self.pegs = pegs; self.on = [None] * 3; self.held = None; self.t = 0.0; self.go = 0.0; self.turn = 0.0; self.w = [one(h, f'pr_wheel{i}', *self.REST[i], 0, 30 * i) for i in range(3)]; self._pose()
        for i, (x, y) in enumerate(self.REST):
            h.items.append((Point3(x, y, 0.8), f'Pick up the {self.WORDS[i]} wheel', ('mg', 'take', i), 1.3))
        for j, (x, z) in enumerate(pegs):
            h.items.append((Point3(x, 7.5, 1.5), f'The {("left", "middle", "right")[j]} peg', ('mg', 'peg', j), 1.05))

    def _pose(self):
        for i, n in enumerate(self.w):
            if i in self.on:
                x, z = self.pegs[self.on.index(i)]; n.setPos(x, 8.4, z); n.setH(0)
            elif self.held != i:
                r = (0.95, 0.70, 0.48)[i]; n.setPos(*self.REST[i], r); n.setHpr(30 * i, 0, 0)

    def action(self, args):
        g = self.h.g; what = args[0]
        if what == 'beat':
            g.sfx('clockbell', 0.25, 0.5); self.h.heart.fast = 1.0; say(self.h, 'beat', ('It goes through your hand, your arm, your knees. The lamps outside breathe with it.', 'You tap along. It taps along with you. Nobody knows who began.', 'Mainspring nods. "Now you are the city, too," he says.'), 4.0)
        elif what == 'take':
            i = args[1]
            if i in self.on:
                g.ui.toast('That one has found its place.', 1.6)
            elif self.held == i:
                self.held = None; self._pose()
            else:
                self.held = i; self._pose(); g.sfx('pickup', 0.4); self.active = True; g.ui.toast(('Heavy! It is warm, too.', 'It hums a little.', 'It wants to roll away. You talk to it.')[i], 1.8)
        elif what == 'peg':
            j = args[1]
            if self.held is None:
                if self.on[j] is not None and self.go <= 0:
                    self.on[j] = None; self._pose()
                else:
                    g.ui.toast('An empty peg. It looks at you hopefully.' if self.on[j] is None else 'It turns. Let it.', 1.8)
                return
            if self.held != j:
                g.sfx('fail', 0.3); g.ui.toast('It does not fit. The wheels next to it cough politely.', 2.0); return
            self.on[j] = self.held; self.held = None; self._pose(); g.sfx('step_hard2', 0.5, 0.8); puff(self.h, self.pegs[j][0], 8.0, self.pegs[j][1], AMBER, 14)
            if None not in self.on:
                self.active = False; self.go = 1.0; g.sfx('clockbell', 0.5); g.ui.toast('They catch, they turn... and the core says thank you. You feel it in your teeth.', 5.0); self.h.heart.fast = 1.0; self.h.reward('wheels', 40, 'Set three wheels in The Clock Core')

    def update(self, dt, p):
        super().update(dt, p); self.t += dt
        if self.held is not None:
            a = math.radians(self.g.body.getH()); self.w[self.held].setPos(p.x - math.sin(a) * 1.3, p.y + math.cos(a) * 1.3, p.z - 0.75 if p.z > 1 else 0.95); self.w[self.held].setHpr(math.degrees(a), 0, 6 * math.sin(self.t * 2))
        if self.go > 0:
            self.turn += dt * 26
            for j, i in enumerate(self.on):
                self.w[i].setR((self.turn, -self.turn * 1.36, self.turn * 1.87)[j])


class Sky:
    """a slow sky under the dome; the great eye turns from star to star, and somewhere there is a kite"""
    SEEN = (('Kettleton, very small, with smoke coming out of the chimneys like somebody thinking.', None), ('Three stars in a row. The middle one is late.', None), ('Bernard! Left of nothing. He is smaller than you had thought, and very friendly.', 'bernard'), ('A lamp on a high roof. Somebody up there is looking at you through a telescope.', None), ('Four small lights on a string, in the shape of a kite. You blink. Still there.', 'kite'))

    def __init__(self, h, c):
        self.h, self.c, self.t, self.k, self.a = h, c, 0.0, 0, 0.0; top = self.top = h.node.attachNewNode('sky'); top.setPos(c[0], c[1], 0); rnd = random.Random(11); cr = []; self.found = set()
        for i in range(260):
            a, r = rnd.uniform(0, math.tau), 5.9 * math.sqrt(rnd.random()); cr.append((math.cos(a) * r, math.sin(a) * r, 8.15 - 0.05 * rnd.random(), rnd.choice((0.02, 0.028, 0.045)), rnd.choice(((0.8, 0.9, 1.0), (1.0, 0.92, 0.75), (0.8, 0.75, 1.0)))))
        for u, v in ((3.0, 1.0), (3.8, 1.6), (3.0, 2.2), (2.2, 1.6), (2.3, 0.4), (1.9, -0.2)):
            cr.append((u, v, 8.05, 0.07, (1.0, 0.9, 0.6)))
        dots(top, cr)

    def turn(self): self.k = (self.k + 1) % 5; self.h.g.sfx('step_hard0', 0.4, 0.6); self.h.g.ui.toast('The great eye turns, slowly, like somebody who has all night.', 2.2)

    def look(self):
        words, key = self.SEEN[self.k]; h = self.h; h.g.sfx('chime3', 0.3, 0.7); h.g.ui.toast(words, 4.4); self.found.add(self.k)
        if key == 'kite':
            h.g.sfx('win', 0.35); h.reward('kite', 40, 'Found the kite of stars from The Great Eye')
        elif key == 'bernard':
            h.reward('bernard', 15, 'Said hello to Bernard')

    def update(self, dt, p):
        self.t += dt; self.top.setH(0.8 * self.t); d = (72 * self.k - self.a + 180) % 360 - 180; self.a += max(-26 * dt, min(26 * dt, d)); self.h.eye.setH(self.a)


class Stones:
    """five stones in the floor: each sings when you step on it, and there is a tune that they know"""
    TUNE = (0, 2, 4, 1, 3)

    def __init__(self, h, spots): self.h, self.spots = h, spots; self.n = [one(h, f'pr_sing{i}', x, y, 0.0, 0, 1.0) for i, (x, y) in enumerate(spots)]; self.hot = [0.0] * 5; self.on = None; self.last = []; self.back = []; self.wait = 0.0

    def _ring(self, i, loud=0.5): self.hot[i] = 1.0; self.h.g.sfx(f'chime{i}', loud, 0.9); puff(self.h, *self.spots[i], 0.3, COLS[i], 8)

    def update(self, dt, p):
        on = next((i for i, (x, y) in enumerate(self.spots) if math.hypot(p.x - x, p.y - y) < 0.62), None)
        if on != self.on and on is not None and not self.back:
            self._ring(on); self.last = (self.last + [on])[-5:]; n = self.h.count('steps')
            if len(self.last) >= 4 and len({*self.last[-4:]}) == 4:
                self.back = self.last[-4:]; self.wait = 0.9; self.last = []
                if self.h.count('sang') == 0:
                    self.h.g.ui.toast('Four different ones in a row! The floor sings it back to you.', 3.4); self.h.reward('stones', 35, 'Sang with the floor of The Shell')
                else:
                    self.h.g.ui.toast(('"Again!" says Overtone.', 'Mezzo writes that one down.', 'A swan outside joins in, a little late.')[n % 3], 2.4)
        self.on = on
        if self.back:
            self.wait -= dt
            if self.wait <= 0:
                self._ring(self.back.pop(0), 0.4); self.wait = 0.42
        for i, n in enumerate(self.n):
            self.hot[i] = max(0.0, self.hot[i] - dt * 0.9); k = self.hot[i]; q = 0.5 + 0.8 * k * k * (3 - 2 * k); n.setColorScale(q, q, q, 1)


class Grind(T.Meter):
    """hold on until the lens is right, then stop: three lenses, each a little finer"""
    def __init__(self, h, at): super().__init__(h); self.at = at; self.n = self.good = 0; self.t = 0.0; self.wait = 0.0; self.wheel = one(h, 'pr_wheel2', 2.6, 8.45, 1.12, 160, 0.42); self.v = 0.0

    def action(self, args):
        if args[0] == 'start':
            self.start()
        elif args[0] == 'tall':
            self.h.g.sfx('chime5', 0.3, 0.6); say(self.h, 'tall', ('In the lens you are eight feet tall, and very kind.', 'You turn round. Now you are small, and carrying a lamp. You had not noticed the lamp.', 'Blur waves at you through the other side. He is enormous. He is waving at the pipe.'), 4.0)
        elif args[0] == 'try':
            say(self.h, 'try', ('Everything is green. It suits everything.', 'With these you see only what people meant to say.', 'With these it is this afternoon. It was nice.', 'With these you see yourself, from behind, trying on glasses.'), 3.6)

    def start(self):
        if not self.active:
            super().start(); self.n = self.good = 0; self._next(); self.h.g.ui.toast('It gets clearer, and clearer... press E before it gets too thin.', 3.2)

    def _next(self): self.t = 0.0; self.wait = 0.0; self.gauge(random.uniform(0.6, 0.84), 0.060 - 0.010 * self.n); self.h.show_hud(f'LENS {self.n + 1} OF 3', 'E: stop the wheel'); self.h.g.sfx('whoosh', 0.25, 1.2)

    def click(self):
        if self.active and self.wait <= 0:
            self._cut(self.grade())

    def _cut(self, s):
        self.good += s; self.n += 1; self.wait = 1.4; g = self.h.g; g.sfx('chime4' if s else 'fail', 0.4); puff(self.h, 2.3, 7.8, 1.3, CYAN, 16); g.ui.toast(('A smudge. Some days are smudges.', 'Good! You can read a clock with it. Not which one.', 'Clear as a bell! Iris holds it up and says nothing at all.')[s], 1.8)

    def update(self, dt, p):
        super().update(dt, p); self.wheel.setR(self.wheel.getR() + dt * (300 if self.active and self.wait <= 0 else 14))
        if not self.active:
            return
        if math.hypot(p.x - self.at[0], p.y - self.at[1]) > 4.0:
            self.stop(); self.h.g.ui.toast('The wheel runs down by itself, humming.', 2.0); return
        if self.wait > 0:
            self.wait -= dt
            if self.wait <= 0:
                if self.n < 3:
                    return self._next()
                n = self.good; self.stop(); _, best = self.h.best('grind', n, False); self.h.g.sfx('win', 0.4); self.h.g.ui.toast(f'{n} of 6. Best: {best}.  ' + ('Blur tries it on and says: "Oh! You have a FACE!"' if n >= 4 else 'Iris puts them with the others. "For foggy days," she says.'), 5.0)
                if n >= 4:
                    self.h.reward('grind', 35, 'Ground three lenses with Iris Focal')
            return
        self.t += dt; v = self.t * (0.20 + 0.05 * self.n); self.point(v)
        if v > 1.0:
            self._cut(0)


ROOMS = dict(lightworks=lightworks, glasslib=glasslib, clinic=clinic, arcade=arcade, noodle=noodle, riddle=riddle, carto=carto, clockcore=clockcore, observatory=observatory, musiclab=musiclab, lens=lens, capsule=capsule)
NEEDED = tuple('pr_' + n for n in 'wall wall_b window floor rug lightbench jars mirror waiter source gshelf reader desk chair wires tools heart sleeper bigcab pad0 pad1 pad2 pad3 prizes stool noodlebar spool spices frame door0 door1 door2 door3 question stair citymap rolls globe wallmap wheel0 wheel1 wheel2 works beat mount eye starboard sing0 sing1 sing2 sing3 sing4 organ horn grinder glasses biglens capsules moonlamp slippers'.split())
