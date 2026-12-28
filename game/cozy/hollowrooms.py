"""The insides of the twelve places of Hollow Town (stage C3 of the living cities). Each has its own plan, light and one unexpected thing: an oven that is the moon, a lamp
that has never gone out, cups that pour themselves, a drawer full of jokes. Built and used the same way as the rooms of Kettleton (see townrooms.py).

Room coordinates: the street door is at (0, 0), the room lies toward +y. Faces: 0 looks to -y, 90 to +x, 180 to +y, -90 to -x."""
import math
import random

from panda3d.core import NodePath, Point3, Vec3

from . import folk, look, townrooms as T
from .halls import MiniGame
from .halls_in import lights, one, pool

GREEN, AMBER, COLD = (0.42, 1.0, 0.66), (1.0, 0.66, 0.34), (0.42, 0.62, 0.72)
MOON = (0.055, 0.090, 0.105); PANE = (0.42, 0.62, 0.66)                      # moonlight through a window, and the window itself
T.WALLS['stone'] = (('hr_wall', 'hr_wall', 'hr_wall_b'), 3.0, 4.2)

# other ways out (see townrooms.WAYS)
WAYS = {
    'nbakery': dict(back=(-157.4, 92.4, 0, 'Out of the back door, to the lantern trees')), 'clocks': dict(walk=(127.8, 80.0, 0, 'Up the narrow stair to the clock walk')),
    'crypt': dict(tunnel=(-64.0, 299.0, 180, 'Along the old passage, to the graveyard')), 'raven': dict(stable=(110.0, 335.0, 0, 'Out through the stable door')),
}
COLOURS = dict(nbakery=(.98, .74, .44), fortune=(.70, .54, .86), lanterns=(1.0, .72, .36), wax=(.94, .84, .60), clocks=(.86, .70, .40), puppets=(.90, .46, .44), ghosttea=(.72, .88, .92), under=(.98, .80, .36), belltower=(.80, .72, .50), raven=(.66, .58, .82), whispers=(.56, .78, .66), crypt=(.56, .74, .74))
dusk = lambda h, a, b, c, fog, thick=0.004: h.theme.update(amb=(a, b, c), fog=(thick, fog))


def light(h, x, y, z, k=1.0):
    """a small flame that can be lit and put out"""
    from .fine import Glow
    from .home_art import flame
    g = Glow(); flame(g, (0, 0, 0), k); n = look.unlit(NodePath(g.node('light'))) or NodePath(g.node('light')); n.reparentTo(h.node); n.setPos(x, y, z); return n


def steps(h, S, x0, x1, y, z, n, rise=0.26, run=0.36):
    """a stair of boards along +y"""
    for i in range(n):
        a = y + run * i; q = z + rise * (i + 1); h.plats.append((x0, a, x1, a + run + 0.03, q, q)); S.put('tea_purlin', (x0 + x1) / 2, a + run / 2, q - 0.1, 90, sx=run / 0.26, sy=(x1 - x0) / 10, sz=0.3)


# ==================================================================== the rooms
def nbakery(h, S):
    """a dark round bakehouse, and the only light in it comes out of the mouth of the moon"""
    P = [(-4.2, 0), (4.2, 0), (5.6, 3.0), (5.6, 8.6), (3.0, 11.8), (-3.0, 11.8), (-5.6, 8.6), (-5.6, 3.0)]
    dusk(h, (0.22, 0.20, 0.22), (0.17, 0.10, 0.06), (0.30, 0.17, 0.09), (0.16, 0.11, 0.09)); h.shell(S, P, 'tea', 4.8, 'stone', gaps=((0, 1.4, 'window'), (0, 7.0, 'window')), windows='tea', ceiling='boards', beams=4, dark=0.45, tint=(0.62, 0.64, 0.86), sun=MOON, pane=PANE)
    h.set(S, 'hr_moonoven', 0, 11.6, 0, box=(3.8, 1.7)); h.fires.append((0, 10.3, 1.12, 0.5, 0.4, 6)); pool(h, 0, 8.4, 4.2, (1.0, 0.45, 0.16), 0.6); h.lamp((0, 9.4, 1.5), (1.0, 0.55, 0.24), 0.05, True); h.lamp((0, 6.6, 1.8), (1.0, 0.62, 0.32), 0.07, True)
    h.set(S, 'kr_counter', -3.0, 5.6, 90, box=(3.4, 0.9, 0)); S.put('hr_buns', -3.0, 6.1, 1.06, 90); S.put('hr_buns', -3.0, 4.6, 1.06, 90, 0.9); h.set(S, 'kr_dough', 2.9, 6.0, 90, box=(2.4, 1.2, 0)); S.put('hr_buns', 2.9, 6.3, 1.0, 95); h.set(S, 'kr_sacks', 4.6, 3.6, 40, r=0.8); h.set(S, 'kr_sacks', -4.7, 8.9, 200, r=0.8)
    h.set(S, 'kr_baskets', 4.4, 9.2, -50, r=0.7); S.put('hr_stick', -1.5, 1.6, 0, 0); h.circles.append((-1.5, 1.6, 0.25)); h.pendant(S, -3.0, 5.0, 2.9, 0.8, 2.6); h.pendant(S, 2.9, 6.0, 2.9, 0.8, 2.6); S.put('tea_herbs', 0, 5.2, 4.1, 90)
    for i in range(6):                                              # a sky of little lamps under the beams
        a = math.radians(60 * i + 15); lights(h, (math.cos(a) * 5.0, 6 + math.sin(a) * 5.0, 4.3), (0, 6.0, 4.4), 0.25, 9, ((1.0, 0.94, 0.75), (0.75, 0.86, 1.0)))
    h.way_out(S, 'back', 5.5, 7.6, -90); h.steam += [Vec3(0, 10.2, 1.9)]; h.touch(-2.4, 4.0, 1.2, 'Choose a roll', 'roll'); h.touch(0, 9.4, 1.4, 'Say good evening to the moon', 'moon'); h.shade(S)
    said = ('This one smiles. It is still smiling now that you have bitten it.', 'This one looks worried. You promise it nothing.', 'This one winked. You are nearly sure.', 'This one looks exactly like you before breakfast.', 'This one is asleep. You eat it very quietly.')
    h.mg = T.Touch(h, roll=lambda: (h.g.sfx('pop', 0.4), h.g.ui.toast(said[h.count('roll') % 5], 3.2)), moon=lambda: (h.g.sfx('whoosh', 0.35, 0.5), _puff(h, 0, 9.9, 1.4, (1.0, 0.62, 0.3), 26), h.g.ui.toast(('It opens one eye. "Mmmmh," says the oven.', 'It blows a small, warm ring of smoke at you. That means yes.', '"Still baking," it says. "Always baking."')[h.count('moon') % 3], 3.4), h.reward('moon', 20, 'Said good evening to the moon at The Night Loaf')))


def fortune(h, S):
    """a tent inside a house: walls of velvet, a table, a light that is not a lamp"""
    P = [(-2.6, 0), (2.6, 0), (4.8, 2.6), (4.8, 7.4), (2.6, 10.0), (-2.6, 10.0), (-4.8, 7.4), (-4.8, 2.6)]
    dusk(h, (0.22, 0.17, 0.26), (0.12, 0.07, 0.10), (0.24, 0.15, 0.26), (0.13, 0.08, 0.15), 0.006); h.shell(S, P, 'home', 4.3, 'lodge', ceiling='boards', dark=0.4, tint=(0.62, 0.48, 0.66))
    for i, (x, y, d) in enumerate(((4.6, 3.8, -90), (4.6, 6.4, -90), (-4.6, 3.8, 90), (-4.6, 6.4, 90), (3.65, 8.6, -45), (-3.65, 8.6, 45), (1.25, 9.85, 0), (-1.25, 9.85, 0), (3.65, 1.4, -135), (-3.65, 1.4, 135))):
        S.put(('hr_curtain', 'hr_curtain_b')[i % 2], x, y, 0, d, sx=1 if i % 4 < 2 else -1, sy=1)
    h.set(S, 'hr_seance', 0, 5.8, 0, r=1.0); h.lamp((0, 5.7, 1.3), (0.72, 0.66, 1.0), 0.05); pool(h, 0, 5.6, 2.8, (0.60, 0.50, 1.0), 0.4); h.rug(S, 'home_rug_star', 0, 5.6, 0, 1.3); h.set(S, 'home_stool', 0, 4.3, 0, r=0.28); S.put('kr_cushions', 2.6, 3.4, 0, 20); S.put('kr_cushions', -2.7, 7.4, 0, 80)
    for x, y in ((-2.4, 2.4), (2.6, 7.9)):
        h.set(S, 'hr_stick', x, y, 0, r=0.25); light(h, x, y, 1.50, 0.5); h.lamp((x, y, 1.7), AMBER, 0.10, True)
    h.set(S, 'kr_pile', 3.6, 5.0, 40, r=0.35); lights(h, (-4.4, 5.8, 3.7), (4.4, 5.8, 3.7), 0.5, 18, ((0.8, 0.7, 1.0), (1.0, 0.7, 0.5))); lights(h, (0, 0.6, 3.8), (0, 9.6, 3.8), 0.5, 18, ((0.8, 0.7, 1.0), (1.0, 0.7, 0.5)))
    h.shade(S); h.mg = Cups(h, (0, 5.8), 0.79); h.touch(1.2, 4.9, 1.2, 'Watch the three cups', 'start', 1.5); [h.items.append((h.mg.at[i], f'The {("left", "middle", "right")[i]} cup', ('mg', 'cup', i), 1.7)) for i in range(3)]


def lanterns(h, S):
    """a workshop where three walls hang full of light, and in the middle stands the lamp nobody talks about"""
    P = [(-5.0, 0), (4.2, 0), (4.2, 5.0), (6.0, 6.2), (6.0, 10.4), (-5.0, 10.4)]
    dusk(h, (0.24, 0.20, 0.17), (0.17, 0.12, 0.07), (0.32, 0.20, 0.10), (0.16, 0.12, 0.08)); h.shell(S, P, 'lodge', 4.6, 'boards', gaps=((0, 1.5, 'window'), (0, 7.8, 'window')), ceiling='boards', dark=0.5, beams=4, tint=(0.78, 0.76, 0.86), sun=MOON, pane=PANE)
    [h.set(S, 'hr_lamprack', *q, box=(2.7, 0.55)) for q in ((-4.9, 3.0, 90), (-4.9, 6.0, 90), (-3.0, 10.3, 0), (0.2, 10.3, 0), (5.9, 8.4, -90))]; h.set(S, 'hr_lampbench', 3.4, 8.6, 150, box=(2.5, 0.9)); h.set(S, 'hr_greatlamp', -0.6, 6.0, 0, r=1.05)
    h.great = _tint(h, (-0.6, 6.0, 1.6)); pool(h, -0.6, 6.0, 4.6, (1.0, 0.62, 0.28), 0.5); h.set(S, 'kr_counter', 2.9, 3.0, 90, box=(2.6, 0.8, 0), s=0.8); S.put('hol_lampbox', 2.9, 3.0, 0.85, 90, 0.7); h.set(S, 'hol_lampbox', -3.6, 1.2, 20, r=0.5); h.set(S, 'prop_crate', 3.4, 1.0, 10, r=0.5); h.set(S, 'kr_ladder', -4.6, 8.2, 90, r=0.25)
    for x, y, c in ((-4.0, 4.5, AMBER), (-1.4, 9.4, AMBER), (4.6, 8.0, GREEN)):
        h.lamp((x, y, 2.4), c, 0.09)
    h.touch(-0.6, 4.7, 1.3, 'Turn the glass of the great lamp', 'glass', 1.8); h.touch(2.9, 7.6, 1.2, 'Hang up a light of your own', 'hang', 1.5); h.shade(S); h.mg = T.Touch(h, glass=h.great.turn, hang=lambda: _hang(h))


def wax(h, S):
    """a low hall of steam: a wheel of candles turns over the vat and dips them, one side after the other"""
    P = [(-4.6, 0), (4.6, 0), (4.6, 3.0), (5.8, 5.0), (5.8, 11.0), (-5.8, 11.0), (-5.8, 5.0), (-4.6, 3.0)]
    dusk(h, (0.28, 0.24, 0.20), (0.18, 0.13, 0.09), (0.32, 0.23, 0.14), (0.24, 0.19, 0.13), 0.007); h.shell(S, P, 'home', 4.4, 'stone', gaps=((0, 1.6, 'window'), (0, 7.6, 'window')), ceiling='boards', dark=0.5, beams=5, tint=(0.88, 0.90, 0.78), sun=MOON, pane=PANE)
    h.set(S, 'hr_vat', 0.8, 8.0, 0, r=1.62); w = one(h, 'hr_dipwheel', 0.8, 8.0, 2.25); h.wheel = _Dip(h, w); h.movers.append(h.wheel.update); h.lamp((0.8, 8.0, 1.0), AMBER, 0.12); pool(h, 0.8, 8.0, 3.4, (1.0, 0.6, 0.28), 0.35); h.fires.append((0.8, 6.55, 0.05, 0.6, 0.3, 5))
    [h.set(S, 'hr_candlerack', *q, box=(2.7, 0.5)) for q in ((-5.7, 7.0, 90), (-5.7, 9.7, 90), (5.7, 7.0, -90), (-2.6, 10.9, 0), (2.6, 10.9, 0))]; h.set(S, 'kr_counter', -2.8, 4.0, 0, box=(3.2, 0.9, 0), s=0.9); S.put('hol_candles', -3.4, 4.0, 0.95, 0, 0.6); S.put('hr_cup', -2.2, 3.9, 0.95, 0, 1.3)
    h.set(S, 'prop_barrel', 4.0, 1.2, 0, r=0.4); h.set(S, 'prop_barrel', 3.9, 2.1, 0, r=0.4); h.set(S, 'prop_sacks', -3.8, 1.2, 0, r=0.7); h.set(S, 'hr_row', 4.9, 9.6, 90, box=(2.4, 0.4, 0)); [h.pendant(S, x, y, 2.8, 0.75, 2.4, 0.24) for x, y in ((-2.8, 3.8), (3.0, 4.6))]
    h.steam += [Vec3(0.3, 7.6, 0.9), Vec3(1.3, 8.4, 0.9)]; h.shade(S); h.mg = Dip(h, (0.8, 6.0)); h.touch(0.8, 5.9, 1.1, 'Dip a candle with Hedda', 'start', 1.6)


def clocks(h, S):
    """a tall narrow shop, all its walls disagree; a stair in the corner leads up to the clock walk"""
    P = [(-4.4, 0), (4.4, 0), (4.4, 9.0), (1.8, 11.4), (-1.8, 11.4), (-4.4, 9.0)]
    dusk(h, (0.24, 0.20, 0.17), (0.16, 0.11, 0.07), (0.30, 0.20, 0.11), (0.15, 0.11, 0.08)); h.shell(S, P, 'tea', 6.0, 'manor', gaps=((0, 1.4, 'window'), (0, 7.4, 'window')), windows='tea', ceiling='lodge', dark=0.5, beams=4, tint=(0.70, 0.80, 0.82), sun=MOON, pane=PANE)
    [h.set(S, 'hr_clocks', *q, box=(2.8, 0.2)) for q in ((-4.3, 2.6, 90), (-4.3, 5.6, 90), (4.3, 3.0, -90))]; S.put('hr_clocks', 4.3, 6.2, 1.4, -90, 0.9); S.put('hr_clocks', -4.3, 4.0, 3.1, 90, 0.8); S.put('hr_clocks', 4.3, 4.4, 3.1, -90, 0.8); h.set(S, 'hr_works', -2.7, 8.4, 45, box=(2.6, 1.0, 0)); h.set(S, 'kr_counter', 2.6, 5.2, 90, box=(2.8, 0.8, 0), s=0.85); S.put('hol_parts', 2.6, 5.2, 0.9, 80, 0.55); h.set(S, 'manor_clock', 3.9, 1.0, -90, r=0.45, s=0.9)
    for x, z, s, v in ((-1.0, 4.4, 0.9, 14), (0.25, 5.0, 0.62, -20), (1.05, 4.2, 0.5, 26)):
        g = one(h, 'hr_cog', x, 11.0, z, 0, s); h.spin.append((g, 0, 0, v))
    h.set(S, 'home_armchair', -1.2, 6.4, 150, r=0.5, s=0.9); h.rug(S, 'lodge_rug', 0, 5.2, 0, 0.9); h.pendant(S, 0, 4.4, 3.6, 0.9, 3.4); h.pendant(S, 2.4, 5.4, 3.0, 0.7, 2.4); h.lamp((0, 9.6, 3.2), AMBER, 0.08); h.way_out(S, 'walk', 3.2, 10.0, -45)
    h.shade(S); h.mg = Hours(h, ((-1.45, 11.15), (0.0, 11.25), (1.45, 11.15)), 1.45); h.touch(1.6, 7.6, 1.2, 'Help Tilda with the three clocks', 'start', 1.5); [h.items.append((Point3(x, 10.4, 1.7), f'Turn the {("left", "middle", "right")[i]} clock', ('mg', 'turn', i), 1.35)) for i, x in enumerate((-1.45, 0.0, 1.45))]


def puppets(h, S):
    """rows of little benches before a little stage; the actors hang along the walls and wait"""
    P = [(-4.6, 0), (4.6, 0), (4.6, 12.4), (-4.6, 12.4)]
    dusk(h, (0.22, 0.16, 0.18), (0.13, 0.08, 0.08), (0.30, 0.16, 0.14), (0.13, 0.08, 0.09)); h.shell(S, P, 'home', 5.0, 'boards', ceiling='boards', dark=0.45, beams=5, tint=(0.80, 0.62, 0.70))
    h.set(S, 'hr_booth', 0, 11.2, 0, box=(6.3, 0.9)); h.rects.append((-4.6, 11.0, 4.6, 12.4)); [S.put('hr_puppets', s * 4.45, y, 3.2, -90 * s) for s in (-1, 1) for y in (2.6, 5.8)]
    for y in (4.6, 6.4):
        for s in (-1, 1):
            h.set(S, 'hr_row', s * 1.75, y, 0, box=(2.4, 0.4, 0))
    for s in (-1, 1):
        S.put('hr_curtain', s * 3.9, 11.6, 0, 0, sx=-s); S.put('hall_sconce', s * 4.5, 7.6, 2.4, -90 * s, 1.2); h.lamp((s * 4.0, 7.6, 2.6), AMBER, 0.12); pool(h, s * 3.7, 7.6, 1.8, AMBER, 0.2)
    h.lamp((0, 10.2, 2.4), (1.0, 0.76, 0.5), 0.05); pool(h, 0, 9.6, 2.8, (1.0, 0.7, 0.4), 0.35); h.set(S, 'prop_crate', -3.9, 1.0, 20, r=0.5); lights(h, (-4.4, 0.6, 4.2), (4.4, 10.8, 4.2), 0.6, 24); lights(h, (4.4, 0.6, 4.2), (-4.4, 10.8, 4.2), 0.6, 24)
    h.show = Show(h); h.movers.append(h.show.update); h.touch(0, 9.6, 1.4, 'Take the cross of wood and lift', 'dance', 1.8); h.touch(0, 5.5, 1.0, 'Sit down for the great play', 'play', 1.4); h.shade(S); h.mg = T.Touch(h, dance=h.show.dance, play=h.show.play)


def ghosttea(h, S):
    """a pale parlour under dust sheets, where cups go from hand to hand without the hands"""
    P = [(-5.0, 0), (5.0, 0), (5.0, 6.0), (3.0, 9.4), (-3.0, 9.4), (-5.0, 6.0)]
    dusk(h, (0.26, 0.31, 0.33), (0.13, 0.16, 0.17), (0.24, 0.31, 0.33), (0.17, 0.24, 0.26), 0.012); h.shell(S, P, 'manor', 4.8, 'manor', gaps=((0, 1.8, 'window'), (0, 8.2, 'window'), (2, 2.0, 'window'), (4, 2.0, 'window')), windows='manor', ceiling='manor', dark=0.6, tint=(0.86, 1.0, 1.04), sun=(0.09, 0.14, 0.16), pane=(0.6, 0.86, 0.9), reach=5.0)
    S.put('manor_mantel', 0, 9.3, 0, 0, 0.85); h.walls.append((0, 9.1, 1.6, 0.35, 0)); h.fires.append((0, 8.9, 0.1, 0.4, 0.3, 5)); h.lamp((0, 8.4, 0.9), (0.6, 0.95, 1.0), 0.09, True)
    for x, y, d in ((-3.3, 2.6, 60), (3.2, 2.8, -50), (3.4, 5.6, -100)):
        h.set(S, 'tea_table', x, y, 0, r=0.6, s=0.8, tint=(0.8, 0.9, 0.95)); S.put('hr_cakes', x, y, 0.76, 0, 1.0); S.put('manor_sheet_chair', x + 1.0 * math.sin(math.radians(d)), y + 1.0 * math.cos(math.radians(d)), 0, d, 0.8); h.circles.append((x + 1.0 * math.sin(math.radians(d)), y + 1.0 * math.cos(math.radians(d)), 0.45))
    h.set(S, 'manor_sheet_sofa', -4.3, 4.6, 90, box=(2.0, 0.8, 0), s=0.75); h.set(S, 'kr_counter', 1.9, 7.7, 0, box=(2.4, 0.8, 0), s=0.78, tint=(0.75, 0.88, 0.95)); S.put('tea_pots', 1.9, 7.7, 0.86, 0, 0.42)
    S.put('manor_chandelier', 0, 4.8, 4.5, 0, 0.7); h.lamp((0, 4.8, 3.2), (0.72, 0.95, 1.0), 0.05); pool(h, 0, 4.8, 3.6, (0.55, 0.85, 1.0), 0.3); h.rug(S, 'lodge_rug', 0, 4.6, 0, 1.1, )
    h.cups = Cupboard(h); h.movers.append(h.cups.update); h.touch(0, 4.8, 1.3, 'Hold out a cup', 'tea', 1.8); h.touch(3.6, 7.2, 1.4, 'Look out at the fog', 'fog', 1.5); h.shade(S, 0.5)
    fogs = ('The fog looks back. You both nod.', 'Somebody has written "hello" on the pane. From the other side.', 'A lantern goes by, quite low. It is carrying a boat.')
    h.mg = T.Touch(h, tea=h.cups.pour, fog=lambda: h.g.ui.toast(fogs[h.count('fog') % 3], 3.6))


def under(h, S):
    """the brightest room in town: yellow curtains, flowers, a comfortable sofa and thirty-six drawers full of jokes"""
    P = [(-4.8, 0), (4.8, 0), (4.8, 8.6), (-4.8, 8.6)]
    dusk(h, (0.40, 0.33, 0.22), (0.24, 0.17, 0.09), (0.40, 0.30, 0.15), (0.38, 0.27, 0.14), 0.002); h.shell(S, P, 'home', 4.0, 'home', gaps=((0, 1.7, 'window'), (0, 7.9, 'window'), (2, 4.8, 'window')), ceiling='tea', dark=0.85, tint=(1.14, 1.0, 0.66), sun=MOON, pane=PANE)
    h.set(S, 'hr_jokes', 3.0, 8.5, 0, box=(2.8, 0.6)); h.set(S, 'hr_flowers', -3.2, 8.5, 0, box=(2.5, 1.2)); h.set(S, 'hr_flowers', 4.7, 3.2, -90, box=(2.5, 1.2)); h.set(S, 'hr_sofa', -3.7, 6.0, 90, box=(2.5, 1.0, 0)); h.rug(S, 'home_rug_star', 0, 4.6, 0, 1.3); h.set(S, 'kr_counter', 3.0, 5.8, 0, box=(2.4, 0.8, 0), s=0.78)
    S.put('hr_cakes', 2.6, 5.8, 0.86, 0, 1.1); S.put('kr_pile', 3.6, 5.8, 0.86, 30, 0.7); h.set(S, 'kr_drum', -4.0, 1.4, 0, r=0.6, s=0.8); h.set(S, 'kr_harp', 4.0, 1.2, 200, r=0.5, s=0.9); [h.pendant(S, x, y, 2.7, 0.8, 3.0, 0.3, 0.04) for x, y in ((-1.9, 4.4), (1.9, 3.2))]; lights(h, (-4.6, 0.5, 3.6), (4.6, 0.5, 3.6), 0.4, 20); lights(h, (-4.6, 8.0, 3.6), (4.6, 8.0, 3.6), 0.4, 20)
    h.touch(3.0, 7.3, 1.3, 'Pull out a drawer', 'joke', 1.6); h.touch(-2.8, 6.0, 1.0, 'Try the sofa', 'sofa', 1.4); h.shade(S)
    jokes = ('"Why did the ghost take the stairs?" ... "To raise its spirits."', '"What do bells do on holiday?" ... "They ring home."', '"My grandfather clock is ill." ... "It is only winding down."', '"What does a candle wear to a party?" ... "Something light."', 'This drawer is empty. A note says: "You had to be there."', '"Why is the graveyard so popular?" ... "People are dying to... no. No, that one is not allowed."',
             '"Knock knock." ... "Who is there?" ... "Nobody. That is my name. I am very old."', '"What is a raven\'s favourite hour?" ... "A quarter past krah."', 'A very small brass band plays one very small note.')
    h.mg = T.Touch(h, joke=lambda: (h.g.sfx('pop', 0.4), _puff(h, 3.0, 7.7, 1.5, (1.0, 0.85, 0.35), 12), h.g.ui.toast(jokes[h.count('joke') % len(jokes)], 4.4), len(h.__dict__['_counts']) and h.count('laugh') == 4 and h.reward('jokes', 25, 'Five jokes from the drawers of Grin and Berry')),
                   sofa=lambda: h.g.ui.toast(('It is the most comfortable box you have ever sat in.', 'The cushions sigh. So do you.', '"Take your time," says Grin. "Everybody does!"')[h.count('sofa') % 3], 3.2))


def belltower(h, S):
    """a square tower: a stair along the wall, a gallery, and in the middle the great bell"""
    P = [(-3.9, 0), (3.9, 0), (3.9, 8.8), (-3.9, 8.8)]
    dusk(h, (0.24, 0.24, 0.25), (0.13, 0.11, 0.09), (0.26, 0.20, 0.14), (0.12, 0.13, 0.14)); h.shell(S, P, 'stone', 4.2, 'stone', ceiling=False, ground=(0.52, 0.70, 0.76))
    for x, y, d, n, w in ((0, 0, 180, 3, 2.6), (0, 8.8, 0, 3, 2.6), (3.9, 4.4, -90, 3, 2.93), (-3.9, 4.4, 90, 3, 2.93)):          # the wall goes on above
        a = math.radians(d)
        for i in range(n):
            t = (i - (n - 1) / 2) * w; S.put('hr_wall_b' if (i + d) % 3 == 1 and d else 'hr_wall', x + t * math.cos(a), y + t * math.sin(a), 4.2, d, sx=w / 3.0)
    h.tiles(S, 'boards', 8.4, True, 0.45); top = 0.26 * 16; steps(h, S, 2.75, 3.8, 1.6, 0.0, 16)
    h.plats.append((-3.9, 7.36, 3.9, 8.8, top, 0.3)); [S.put('trade_boards', -2.9 + 1.95 * i, 8.08, top, 0, sx=0.488, sy=0.36) for i in range(4)]; [S.put('trade_boards', -2.9 + 1.95 * i, 8.08, top - 0.24, 0, sx=0.488, sy=0.36, roll=180, tint=(0.7,) * 3) for i in range(4)]; S.put('tea_purlin', -0.6, 7.42, top - 0.36, 90, sy=0.66)
    for i in range(11):
        S.put('hol_dpost', -3.8 + 0.62 * i, 7.42, top, 0, sx=0.4, sy=0.4)
    S.put('tea_purlin', -0.7, 7.42, top + 0.92, 90, sx=0.4, sy=0.64, sz=0.25)
    b = h.bell = one(h, 'hr_bell', 0, 4.4, 5.0, 0, 1.15); cl = one(h, 'hr_clapper', 0, 0, 1.5); cl.reparentTo(b); h.clap = cl; h.ropes = [one(h, 'hr_rope', x, y, z) for x, y, z in ((0, 4.4, 4.4), (-1.5, 5.6, 4.0), (-2.4, 3.2, 4.0))]; S.put('tea_purlin', 0, 4.4, 7.05, 90, sy=0.8, sx=1.6)
    h.ringer = Ringer(h); h.movers.append(h.ringer.update); h.set(S, 'hr_settle', -3.2, 1.6, 90, box=(2.0, 0.6), s=0.8); h.set(S, 'prop_barrel', -3.3, 7.9, 0, r=0.4); h.set(S, 'hr_stick', -2.9, 5.0, 0, r=0.25); light(h, -2.9, 5.0, 1.5, 0.5)
    h.lamp((-2.6, 5.0, 1.8), AMBER, 0.06, True); h.lamp((0, 1.6, 2.6), AMBER, 0.08); h.pendant(S, 1.0, 1.6, 3.0, 0.8, 2.6); h.lamp((-2.0, 7.9, 5.6), GREEN, 0.06); S.put('hall_lantern', -2.0, 8.6, top + 1.7, 0, 0.8); pool(h, -2.6, 5.0, 2.4, AMBER, 0.35)
    for i, (x, y) in enumerate(((0, 4.4), (-1.5, 5.6), (-2.4, 3.2))):
        h.touch(x, y, 1.5, ('Pull the long rope', 'Pull the short rope', 'Pull the third rope')[i], f'rope{i}', 1.2)
    h.touch(0.0, 7.9, top + 1.2, 'Look down over the town', 'look', 1.8); h.shade(S); h.mg = T.Touch(h, rope0=h.ringer.great, rope1=h.ringer.small, rope2=h.ringer.cat, look=lambda: (h.g.ui.toast('Through the slit you see every light in town. You count them. The bell counts with you.', 4.4), h.reward('tower', 25, 'Climbed The Patient Bell')))


def raven(h, S):
    """a long warm room: a bar, a great fire, high settles, and always one guest more than you counted"""
    P = [(-6.4, 0), (6.4, 0), (6.4, 11.4), (-6.4, 11.4)]
    dusk(h, (0.28, 0.21, 0.16), (0.18, 0.11, 0.07), (0.34, 0.19, 0.10), (0.20, 0.12, 0.08)); h.shell(S, P, 'lodge', 4.4, 'boards', gaps=((0, 2.0, 'window'), (0, 4.6, 'window'), (0, 8.8, 'window'), (0, 11.0, 'window')), ceiling='boards', dark=0.45, beams=6, tint=(0.80, 0.72, 0.74), sun=MOON, pane=PANE)
    h.set(S, 'hr_bar', -3.5, 7.4, 0, box=(4.6, 0.9)); h.rects.append((-6.4, 7.0, -5.6, 7.6)); h.set(S, 'hr_casks', -3.6, 11.2, 0, box=(3.2, 1.3)); S.put('hr_keys', -0.9, 11.3, 1.5, 0); h.set(S, 'hr_hearth', 6.3, 6.0, -90, box=(3.9, 1.5)); h.fires.append((5.65, 6.0, 0.34, 0.8, 0.7, 6)); pool(h, 4.0, 6.0, 3.8, (1.0, 0.45, 0.16), 0.55); h.lamp((4.6, 6.0, 1.2), (1.0, 0.52, 0.24), 0.05, True)
    for x, y, d in ((2.0, 7.9, 0), (4.6, 2.6, 180), (-3.6, 3.4, 90)):
        a = math.radians(d); h.set(S, 'tea_table', x, y, 0, r=0.6, s=0.85); S.put('hol_candles', x, y, 0.8, 0, 0.32); S.put('hr_cup', x + 0.3, y - 0.2, 0.8, 50); k = 1.25; h.set(S, 'hr_settle', x - math.sin(a) * -k * -1, y + math.cos(a) * k, d, box=(2.0, 0.6), s=0.9)
    h.set(S, 'home_stool', -4.4, 5.6, 0, r=0.28); h.set(S, 'home_stool', -2.6, 5.7, 0, r=0.28); h.rug(S, 'lodge_rug', 1.6, 5.0, 90, 1.1); [h.pendant(S, x, y, 2.9, 0.8, 2.8, 0.26) for x, y in ((-3.5, 5.4), (0.6, 3.0), (2.0, 9.0))]; [h.set(S, 'manor_piano', 3.6, 10.9, 0, box=(2.6, 0.9, 0), s=0.8)]
    h.way_out(S, 'stable', 0.9, 11.3, 0); h.shadow = Cat(h, ((3.4, 4.4), (0.4, 6.4), (-1.0, 9.6), (2.6, 3.4))); h.movers.append(h.shadow.update); h.touch(-0.9, 10.2, 1.5, 'Listen at the keys', 'keys', 1.5); h.touch(3.4, 9.8, 1.2, 'Play one note on the piano', 'piano', 1.4); h.shade(S)
    hums = ('Key four hums. It is a cheerful tune.', 'Key five hums along, a little lower.', 'All the keys stop. They were not talking about you. Definitely not.')
    h.mg = T.Touch(h, stroke=h.shadow.stroke, keys=lambda: (h.g.sfx('chime2', 0.3, 0.6), h.g.ui.toast(hums[h.count('keys') % 3], 3.4)), piano=lambda: (h.g.sfx(f'chime{h.count("piano") % 6}', 0.45, 0.5), h.g.ui.toast(('Somebody upstairs plays the next one.', 'And the next. You have started something.', 'Now it is a waltz. Room four is delighted.')[min(2, h.__dict__['_counts']['piano'])], 3.0), h.__dict__['_counts']['piano'] == 2 and h.reward('raven', 25, 'Played a waltz with room four')))


def whispers(h, S):
    """a round library with a gallery; the books talk among themselves, and some of them fly"""
    P = [(-2.7, 0), (2.7, 0), (5.4, 2.9), (5.4, 8.1), (2.7, 11.0), (-2.7, 11.0), (-5.4, 8.1), (-5.4, 2.9)]
    dusk(h, (0.20, 0.24, 0.22), (0.12, 0.11, 0.08), (0.24, 0.24, 0.16), (0.10, 0.14, 0.12)); h.shell(S, P, 'tea', 7.0, 'lodge', gaps=((1, 1.98, 'window'), (7, 1.98, 'window')), windows='tea', ceiling='lodge', dark=0.45, tint=(0.56, 0.72, 0.66), sun=MOON, pane=PANE)
    for x, y, d in ((5.3, 4.15, -90), (5.3, 6.85, -90), (-5.3, 4.15, 90), (-5.3, 6.85, 90), (4.05, 9.5, -47), (-4.05, 9.5, 47), (-1.35, 10.9, 0), (1.35, 10.9, 0)):
        h.set(S, 'hr_shelf', x, y, d, box=(2.6, 0.45)); S.put('hr_shelf', x, y, 3.42, d)
    h.set(S, 'hr_ear', 0, 6.2, 0, r=0.45); h.rug(S, 'home_rug_planet', 0, 5.6, 0, 1.2); h.set(S, 'home_armchair', 2.4, 7.6, -40, r=0.5); h.set(S, 'home_armchair', -2.2, 8.4, 30, r=0.5); h.set(S, 'kr_ladder', 4.8, 5.5, -90, r=0.25, sz=1.3); h.set(S, 'manor_lectern', 1.6, 2.4, 200, r=0.4, s=0.9); S.put('kr_pile', -3.6, 3.0, 0, 20); S.put('kr_pile', 3.4, 8.2, 0, 70, 0.9)
    h.pendant(S, 0, 5.6, 3.7, 1.0, 3.8, 0.3); [S.put('hall_lantern', x, y, 3.0, d, 0.8) for x, y, d in ((2.65, 10.4, -20), (-2.65, 10.4, 20))]; [h.lamp((x, y, 3.0), GREEN, 0.09) for x, y in ((2.4, 9.8), (-2.4, 9.8))]; h.fly = Books(h); h.movers.append(h.fly.update)
    h.touch(0, 5.2, 1.5, 'Put your ear to the horn', 'ear', 1.7); h.touch(1.6, 3.2, 1.2, 'Open the book with your name on it', 'name', 1.4); h.touch(-1.4, 9.8, 1.4, 'Whisper something back', 'back', 1.6); h.shade(S)
    said = ('"...turnips. I said TURNIPS. Third chapter..."', '"...she never finished me, you know. Left me face down on a chair..."', '"...shh, somebody is listening. Everybody look like an atlas..."', '"...and they lived happily ever after. Again. Every single time..."', '"...I am a book of maps, and I am lost..."', '"...whoever folded my corner: I remember..."')
    h.mg = T.Touch(h, ear=lambda: (h.g.sfx('ghost', 0.25, 1.5), h.g.ui.toast(said[h.count('ear') % 6], 4.2), h.__dict__['_counts']['ear'] == 2 and h.reward('whispers', 25, 'Listened to three books at once')), name=lambda: h.g._panel('Your book', 'The first page', body='It is empty.\n\nIn pencil, very small, in the corner:\n"Take your time. We will wait."', buttons=[('Close it gently', h.g.ui.close)], kind='home'),
                   back=lambda: (h.fly.stir(), h.g.ui.toast(('The whole wall goes quiet. Then it giggles.', 'Your whisper travels round the room and comes back with an answer: "Us too."', 'Three books fly up to see who said that.')[h.count('back') % 3], 3.6)))


def crypt(h, S):
    """under the chapel: two rows of pillars, a choir of pipes, and five candles that lean"""
    P = [(-4.4, 0), (4.4, 0), (4.4, 12.6), (-4.4, 12.6)]
    dusk(h, (0.20, 0.25, 0.26), (0.10, 0.11, 0.11), (0.20, 0.21, 0.17), (0.08, 0.12, 0.13), 0.010); h.shell(S, P, 'stone', 4.7, 'stone', ceiling='stone', dark=(0.22, 0.32, 0.36), ground=(0.44, 0.66, 0.76))
    for y in (2.8, 5.8, 9.0):
        for s in (-1, 1):
            h.set(S, 'hr_column', s * 2.35, y, 40 * y, r=0.42)
        S.put('hr_rib', 0, y, 2.9, 0, sx=1.12)
    h.set(S, 'hr_pipes', 0, 12.4, 0, box=(3.3, 0.9)); h.set(S, 'hr_settle', -3.7, 4.3, 90, box=(2.0, 0.6), s=0.85); h.set(S, 'hr_settle', 3.7, 4.3, -90, box=(2.0, 0.6), s=0.85)
    for x, y in ((-3.6, 8.4), (3.6, 10.6), (-3.6, 1.2)):
        h.set(S, 'hol_candles', x, y, 30 * x, r=0.45, s=0.9); h.lamp((x * 0.9, y, 1.4), AMBER, 0.09, True); pool(h, x * 0.9, y, 2.0, AMBER, 0.3)
    h.lamp((0, 6.6, 2.6), (0.55, 0.9, 0.95), 0.06); h.way_out(S, 'tunnel', -4.3, 10.8, 90); h.shade(S); h.mg = Choir(h, [(-1.7, 9.9), (-0.9, 10.5), (0.0, 10.75), (0.9, 10.5), (1.7, 9.9)])


# ==================================================================== things that move and answer
def _puff(h, x, y, z, col, n):
    h.g.particles.burst(h.root, Point3(x, y, z), col, n, 1.4, 1.0, 0.09, 0.3)


def _hang(h):
    n = h.count('hang'); g = h.g; g.sfx('pickup', 0.4)
    if n < 5:
        x = -3.4 + 1.5 * n; y = 8.6 - 0.5 * (n % 2); one(h, 'hol_lantern', x, y, 3.0, 40 * n, 0.8); _puff(h, x, y, 2.9, AMBER, 14)
    g.ui.toast(('It hangs a little crooked. Isolde leaves it exactly so.', 'Another one! Glim already gave it a name.', 'The others move over to make room.', 'This one likes you. It leans.', 'That is five. The ceiling says thank you.', 'The ceiling is full. Isolde lights yours again, one by one.')[min(n, 5)], 3.2)
    if n == 4:
        h.reward('lanterns', 25, 'Hung five lights at Wick and Glass')


class _tint:
    """the great lamp shines through glass of another colour each time it is turned"""
    COLS = (((1.0, 0.66, 0.34), 'Amber: the way home.'), ((0.42, 1.0, 0.66), 'Green: the way out.'), ((0.62, 0.70, 1.0), 'Blue: for people who cannot decide.'), ((1.0, 0.50, 0.50), 'Rose: only on birthdays. It is always somebody\'s birthday.'))

    def __init__(self, h, at): self.h, self.k = h, 0; self.at = Point3(*at); h.lamps.append([self.at, self.COLS[0][0], 0.028, True]); self.q = h.lamps[-1]

    def turn(self):
        self.k = (self.k + 1) % 4; c, words = self.COLS[self.k]; h = self.h; self.q[1] = c; h.g.sfx('chime1', 0.4, 0.8); _puff(h, -0.6, 5.0, 1.6, c, 22); h.g.ui.toast(words, 2.8)


class _Dip:
    """the wheel turns, stops, goes down into the wax and comes up again"""
    def __init__(self, h, n): self.h, self.n, self.t = h, n, 0.0

    def update(self, dt, p):
        self.t += dt; u = self.t % 7.0; turn = min(1.0, u / 3.0); turn = turn * turn * (3 - 2 * turn); self.n.setH(45 * (self.t // 7 + turn)); d = max(0.0, min(1.0, (u - 3.4) / 0.9, (6.6 - u) / 0.9)); self.n.setZ(2.25 - 0.85 * d * d * (3 - 2 * d))


class Dip(T.Meter):
    """a candle grows with every good dip: five of them, and the last ones are quick"""
    def __init__(self, h, at): super().__init__(h); self.at = at; self.c = one(h, 'hr_stick', at[0], at[1] + 0.55, 0.62, 0, 0.01); self.c.hide()

    def start(self):
        if self.active:
            return
        super().start(); self.t = 0.0; self.n = self.good = 0; self._next(); self.h.g.ui.toast('Press E when the wax is just right: not too hot, not too cold.', 3.4)

    def _next(self): self.gauge(random.uniform(0.28, 0.72), 0.085 - 0.010 * self.n); self.h.show_hud(f'DIP {self.n + 1} OF 5', 'E: dip the wick')

    def click(self):
        if not self.active:
            return
        s = self.grade(); self.good += s; self.n += 1; g = self.h.g; g.sfx('splash' if s else 'fail', 0.35, 1.5 if s else 1.0); _puff(self.h, 0.8, 7.2, 1.0, (1.0, 0.9, 0.65), 10); g.ui.toast(('Lumpy. Lumps have character.', 'Good. A little wobbly at the hip.', 'Smooth as moonlight!')[s], 1.6)
        if self.n < 5:
            return self._next()
        n = self.good; self.stop(); _, best = self.h.best('dip', n, False); g.sfx('win', 0.4); g.ui.toast(f'A candle! {n} of 10 marks. Best: {best}.  ' + ('Hedda puts it in the window.' if n >= 8 else 'Stub names it after himself.' if n < 5 else 'It will burn a whole night.'), 4.8)
        if n >= 6:
            self.h.reward('dip', 35, 'Dipped a candle at The Tallow House')

    def update(self, dt, p):
        super().update(dt, p)
        if self.active:
            self.t += dt; self.point(0.5 + 0.47 * math.sin(self.t * (1.3 + 0.32 * self.n)))
            if math.hypot(p.x - self.at[0], p.y - self.at[1]) > 4.0:
                self.stop(); self.h.g.ui.toast('Hedda hangs your wick over the stove. No hurry.', 2.2)


class Cups(MiniGame):
    """a bean under one of three cups, and the cups change places: three rounds, each a little quicker"""
    def __init__(self, h, c, z):
        super().__init__(h); self.c, self.z = c, z; self.slot = [0, 1, 2]; self.at = [Point3(c[0] + 0.42 * (i - 1), c[1] - 0.55, 1.1) for i in range(3)]; self.cups = [one(h, 'hr_cup', 0, 0, 0, 0, 1.35) for _ in range(3)]; self.bean = one(h, 'kr_clay0', 0, 0, z, 0, 0.12); self.bean.hide(); self.lift = 0.0; self.moves = []; self.f = 0.0; self.under = 1; self.round = 0; self.wait = 0.0; self.phase = 'rest'; self._place()

    def _x(self, s): return self.c[0] + 0.30 * (s - 1)

    def _place(self, a=None, b=None, f=0.0):
        for i, n in enumerate(self.cups):
            x, y = self._x(self.slot[i]), self.c[1] - 0.56
            if i in (a, b):
                j = b if i == a else a; x0, x1 = x, self._x(self.slot[j]); q = f * f * (3 - 2 * f); x = x0 + (x1 - x0) * q; y += (0.12 if i == a else -0.10) * math.sin(math.pi * q)
            n.setPos(x, y, self.z + 0.232 + (self.lift if i == self.under or self.phase == 'end' else 0.0)); n.setHpr(0, 180, 0)
        self.bean.setPos(self._x(self.slot[self.under]), self.c[1] - 0.56, self.z)

    def action(self, args):
        if args[0] == 'start':
            self.start()
        elif args[0] == 'cup':
            self.pick(args[1])

    def start(self):
        if self.active:
            return
        super().start(); self.round = self.right = 0; self._begin(); self.h.g.ui.toast('"Watch the bean," says Ottoline. "It would like to be watched."', 3.0)

    def _begin(self): self.under = random.randrange(3); self.phase = 'show'; self.wait = 1.7; self.moves = []; prev = None; n = 4 + 2 * self.round; self.h.show_hud(f'ROUND {self.round + 1} OF 3', 'watch the bean'); self.bean.show(); self.moves = [random.sample(range(3), 2) for _ in range(n)]; self.f = 0.0

    def pick(self, s):
        g = self.h.g
        if not self.active or self.phase != 'pick':
            if not self.active:
                g.ui.toast('Empty. Or shy. Ask for a round.', 1.8)
            return
        ok = self.slot[self.under] == s; self.right += ok; self.round += 1; self.phase = 'end'; self.wait = 1.8; self.bean.show(); g.sfx('chime4' if ok else 'fail', 0.45); g.ui.toast('There it is! It waves.' if ok else 'Not there. The bean is very pleased with itself.', 1.8)

    def update(self, dt, p):
        super().update(dt, p); want = 0.22 if self.phase in ('show', 'end') else 0.0; self.lift += (want - self.lift) * min(1.0, dt * 7); a = b = None
        if self.active:
            if math.hypot(p.x - self.c[0], p.y - self.c[1]) > 4.4:
                self.phase = 'rest'; self.bean.hide(); self.stop(); self.h.g.ui.toast('The cups go on without you for a while.', 2.0)
            elif self.phase == 'show':
                self.wait -= dt
                if self.wait < 0:
                    self.phase = 'down'; self.wait = 0.6
            elif self.phase == 'down':
                self.wait -= dt
                if self.wait < 0:
                    self.phase = 'mix'; self.bean.hide()
            elif self.phase == 'mix':
                self.f += dt * (1.5 + 0.55 * self.round); a, b = self.moves[0]
                if self.f >= 1.0:
                    self.slot[a], self.slot[b] = self.slot[b], self.slot[a]; self.f = 0.0; self.moves.pop(0); a = b = None; self.h.g.sfx('step_hard1', 0.15, 1.6)
                    if not self.moves:
                        self.phase = 'pick'; self.h.show_hud('WHERE IS IT?', 'left, middle or right: look at a cup and press E')
            elif self.phase == 'end':
                self.wait -= dt
                if self.wait < 0:
                    if self.round < 3:
                        self._begin()
                    else:
                        self.phase = 'rest'; self.bean.hide(); n = self.right; self.stop(); self.h.best('cups', n, False); self.h.g.ui.toast(f'{n} of 3.  ' + ('Ottoline looks at the cups. The cups look away.' if n == 3 else '"I saw that coming," says Ottoline. "The day before yesterday."'), 4.4)
                        if n >= 2:
                            self.h.reward('cups', 35, 'Kept an eye on the bean at The Velvet Eye')
        self._place(a, b, self.f)


HINTS = ((1, 'one, like the moon'), (2, 'as many as your boots'), (3, 'as many as the wishes in a story'), (4, 'as many as the legs of a cat'), (5, 'as many as the points of a star'), (6, 'as many as the legs of a moth'), (7, 'as many as the days in a week'), (8, 'as many as the legs of a spider'), (9, 'as many as the lives of a cat'), (10, 'as many as your fingers'), (11, 'one before midnight'), (12, 'midnight'))


class Hours(MiniGame):
    """three clocks that have to agree with a riddle; a turn moves the hand on by one hour"""
    def __init__(self, h, spots, z):
        super().__init__(h); self.v = [3, 10, 7]; self.a = [30.0 * v for v in self.v]; self.hands = []; self.want = None
        for x, y in spots:
            one(h, 'hr_plainface', x, y, z - 0.78 * 0.62 - 0.2, 0, 0.62); H = one(h, 'hr_hand', x, y - 0.20, z, 0, 0.42); M = one(h, 'hr_hand', x, y - 0.23, z, 0, 0.60); M.setSx(0.55); self.hands.append(H)
        self._pose()

    def _pose(self): [n.setR(a) for n, a in zip(self.hands, self.a)]

    def action(self, args):
        if args[0] == 'start':
            self.start()
        elif args[0] == 'turn':
            self.turn(args[1])

    def start(self):
        if self.active:
            return self._say()
        super().start(); q = random.sample(HINTS, 3); self.want = [w for w, _ in q]; self.words = [t for _, t in q]; self._say()

    def _say(self): self.h.g.ui.toast(f'"The left one: {self.words[0]}. The middle one: {self.words[1]}. The right one: {self.words[2]}."', 8.0); self.h.show_hud('THREE CLOCKS', ' · '.join(self.words))

    def turn(self, i):
        self.v[i] = self.v[i] % 12 + 1; self.h.g.sfx('step_hard2', 0.35, 1.5)
        if self.active and self.v == self.want:
            t = self.clock; self.stop(); self.h.best('hours', int(t)); self.h.g.sfx('clockbell', 0.5); self.h.g.ui.toast(f'All three strike together, in {t:.0f} seconds! Tilda hugs the middle one. Then they disagree again.', 5.0); self.h.reward('hours', 35, 'Made three clocks agree at Hollis and Daughter')

    def update(self, dt, p):
        super().update(dt, p)
        for i, v in enumerate(self.v):
            d = (30 * v - self.a[i] + 180) % 360 - 180; self.a[i] += d * min(1.0, dt * 8)
        self._pose()
        if self.active:
            self.h.show_hud('THREE CLOCKS', ' · '.join(self.words))
            if p.y < 4.0:
                self.stop(); self.h.g.ui.toast('The clocks do not mind. They have time.', 2.0)


class Choir(MiniGame):
    """five candles lean, some a little and some a lot. Lit from the straightest to the most crooked, they wake the choir of pipes; one mistake and the wind takes them all"""
    def __init__(self, h, spots):
        super().__init__(h); self.q = []; order = random.sample(range(5), 5); self.lit = []; self.sing = 0.0; self.note = 0
        for i, (x, y) in enumerate(spots):
            lean = 1.5 + 5.6 * order[i]; side = 1 if i % 2 else -1; n = one(h, 'hr_stick', x, y, 0, 0, 1.0); n.setR(lean * side); f = light(h, x + math.sin(math.radians(lean * side)) * 1.47, y, math.cos(math.radians(lean)) * 1.47, 0.6); f.hide(); h.circles.append((x, y, 0.2)); lamp = [Point3(x, y - 0.2, -99.0), AMBER, 0.10, True]; h.lamps.append(lamp); self.q.append((lean, f, lamp, x, y)); h.items.append((Point3(x, y - 0.2, 1.3), 'Light this candle', ('mg', 'candle', i), 1.1))
        h.touch(0.9, 8.2, 1.2, 'Look at how they lean', 'hint', 1.2)

    def action(self, args):
        if args[0] == 'hint':
            self.h.g.ui.toast('Five candles, and none of them straight. One is NEARLY straight. Begin with that one.', 4.4)
        elif args[0] == 'candle':
            self.light(args[1])

    def _show(self):
        for i, (_, f, lamp, x, y) in enumerate(self.q):
            on = i in self.lit; f.show() if on else f.hide(); lamp[0].setZ(1.6 if on else -99.0)

    def light(self, i):
        g = self.h.g
        if i in self.lit:
            return g.ui.toast('It is burning already. It looks proud.', 1.6)
        want = min((q[0], k) for k, q in enumerate(self.q) if k not in self.lit)[1]
        if i != want:
            self.lit = []; self._show(); g.sfx('whoosh', 0.45, 0.6); g.ui.toast('A small cold wind goes round. All out. Somebody in the pipes says "oops".', 3.0); return
        self.lit.append(i); self._show(); g.sfx(f'chime{len(self.lit)}', 0.45, 0.7)
        if len(self.lit) == 5:
            self.sing = 9.0; self.note = 0; g.ui.toast('The pipes take a breath... and the old choir hums, very softly, just for you.', 6.0); self.h.reward('choir', 45, 'Woke the old choir in The Quiet Below')

    def update(self, dt, p):
        super().update(dt, p)
        if self.sing > 0:
            b = self.sing; self.sing -= dt
            if int(b / 0.75) != int(self.sing / 0.75):
                self.h.g.sfx(f'chime{(0, 2, 4, 3, 1, 2, 0, 4, 5, 3, 2, 0)[self.note % 12]}', 0.35, 0.5); self.note += 1; _puff(self.h, random.uniform(-1.3, 1.3), 11.6, 3.6, (0.6, 0.95, 1.0), 6)


class Show:
    """the puppets on the stage: one that dances when you lift it, and a dragon that has the leading part"""
    def __init__(self, h):
        self.h, self.t = h, 0.0; self.doll = one(h, 'hr_doll', -0.8, 11.35, 2.75, 0, 1.0); self.dragon = one(h, 'hr_dragon', 1.2, 11.55, 1.75, 180, 1.0); self.lift = 0.0; self.left = 0.0; self.act = None; self.k = 0

    def dance(self): self.left = 6.0; self.h.g.sfx('tune', 0.3, 1.2) if self.h.count('dance') % 3 == 0 else self.h.g.sfx('chime2', 0.3); self.h.g.ui.toast(('He dances! You are quite good at this. Or he is.', 'A bow, a hop, and a small mistake that he pretends was planned.', 'Little Oh claps in the first row. And in the last row.')[self.h.__dict__['_counts']['dance'] % 3], 3.0)

    PLAY = ('"Halt!" says the small one. "Who goes there?"', '"A dragon," says the dragon. "I think. Line, please?"', '"You have come to eat the town," whispers Signor Felt.', '"I have come to eat the... is that a very good hat?"', '"It is," says the small one. "You may try it on."', 'The end. Everybody bows, and the hat bows last.')

    def play(self):
        if self.act is None:
            self.act = 0.0; self.k = -1; self.h.g.ui.toast('The little lamps go up...', 2.2)

    def update(self, dt, p):
        self.t += dt; self.left = max(0.0, self.left - dt); on = self.left > 0 or self.act is not None; self.lift += ((1.0 if on else 0.0) - self.lift) * min(1.0, dt * 3); t = self.t; k = self.lift
        self.doll.setPos(-0.8 + 0.5 * k * math.sin(t * 1.7), 11.35, 2.62 + 0.10 * k * abs(math.sin(t * 5))); self.doll.setH(26 * k * math.sin(t * 2.3)); self.doll.setR(7 * k * math.sin(t * 5)); x = 1.2 - (0.9 * (0.5 - 0.5 * math.cos(min(1.0, (self.act or 0) / 9) * math.pi * 2)) if self.act is not None else 0.0); self.dragon.setPos(x, 11.55, 1.75 + 0.05 * math.sin(t * 1.3)); self.dragon.setR(3 * math.sin(t * 1.9)); self.dragon.setP(3 * math.sin(t * 1.4))
        if self.act is not None:
            self.act += dt; i = int(self.act / 3.6)
            if i != self.k:
                self.k = i
                if i >= len(self.PLAY):
                    self.act = None; self.h.g.sfx('win', 0.35); self.h.reward('puppets', 30, 'Saw the great play at The Little Strings')
                else:
                    self.h.g.ui.toast(self.PLAY[i], 3.4)


class Cupboard:
    """cups that float from table to table, tip politely and go on"""
    def __init__(self, h):
        self.h, self.t = h, 0.0; self.cups = [(one(h, 'hr_cup', 0, 0, 1.5, 0, 1.5), i) for i in range(7)]; self.pot = one(h, 'tea_kettle', 0, 0, 2.0, 0, 0.55); self.ask = 0.0

    def pour(self):
        self.ask = 5.0; self.h.g.sfx('splash', 0.25, 1.8); self.h.g.ui.toast(('The pot comes over by itself. "One lump?" asks nobody.', 'It tastes of rain on a warm roof.', 'It tastes of somebody else\'s birthday. A good one.', 'Your cup is full again. You did not see who.')[self.h.count('tea') % 4], 3.6)
        if self.h.__dict__['_counts']['tea'] == 2:
            self.h.reward('ghosttea', 25, 'Three cups at The Pale Cup')

    def update(self, dt, p):
        self.t += dt; t = self.t; self.ask = max(0.0, self.ask - dt); near = min(1.0, self.ask, 5.0 - self.ask) if self.ask > 0 else 0.0
        for n, i in self.cups:
            a = t * (0.16 + 0.02 * (i % 3)) + i * 0.9; r = 2.2 + 0.9 * math.sin(t * 0.21 + i * 2); n.setPos(math.cos(a) * r, 4.8 + math.sin(a) * r * 0.8, 1.55 + 0.28 * math.sin(t * 0.7 + i * 1.7)); n.setR(16 * max(0.0, math.sin(t * 0.9 + i * 2.1))); n.setH(40 * i + 20 * t)
        a = t * 0.3; x, y = math.cos(a) * 1.3, 4.8 + math.sin(a) * 1.1; dx, dy = p.x - x, p.y - y; d = max(0.4, math.hypot(dx, dy)); k = near * max(0.0, 1 - 0.75 / d); self.pot.setPos(x + dx * k, y + dy * k, 2.15 - 0.55 * near + 0.05 * math.sin(t * 1.7)); self.pot.setR(24 * near)


class Ringer:
    """three ropes: the great bell, a small one, and a cat"""
    def __init__(self, h): self.h = h; self.a = 0.0; self.pull = [0.0, 0.0, 0.0]; self.t = 0.0; self.next = 0.0; self.left = 0

    def great(self):
        self.pull[0] = 1.0; self.a = 1.0; self.left = 3; self.next = 0.5; self.h.g.ui.toast(('The bell holds its breath...', 'Down in the town somebody looks up and smiles.', 'Sister Dong nods. "Well done," she says. Not to you.')[self.h.count('great') % 3], 3.2); self.h.reward('greatbell', 30, 'Rang The Patient Bell')

    def small(self): self.pull[1] = 1.0; self.h.g.sfx('chime5', 0.5, 1.4); self.h.g.ui.toast(('Ting! That is all it does. It is very proud of it.', 'Ting. The great bell pretends not to have heard.')[self.h.count('small') % 2], 2.4)

    def cat(self): self.pull[2] = 1.0; self.h.g.sfx('purr', 0.6); self.h.g.ui.toast(('"Mrrow," says the third rope, and pulls itself up.', 'That is a tail. You let go. You apologise.')[self.h.count('cat') % 2], 2.8)

    def update(self, dt, p):
        self.t += dt; self.a *= math.exp(-0.28 * dt); s = math.sin(self.t * 2.4); self.h.bell.setR(17 * self.a * s); self.h.clap.setR(-26 * self.a * s)
        for i, n in enumerate(self.h.ropes):
            self.pull[i] = max(0.0, self.pull[i] - dt * 0.8); n.setZ((4.4, 4.0, 4.0)[i] - 0.45 * math.sin(math.pi * self.pull[i])); n.setR(1.6 * math.sin(self.t * 0.8 + 2 * i))
        if self.left:
            self.next -= dt
            if self.next <= 0:
                self.left -= 1; self.next = 2.6; self.h.g.sfx('clockbell', 0.6, 0.62); _puff(self.h, 0, 4.4, 5.2, (1.0, 0.85, 0.5), 18)


class Cat:
    """the cat of the inn: sleeps, gets up, sleeps somewhere better"""
    def __init__(self, h, spots, name='Shadow'):
        self.h, self.spots, self.name = h, spots, name; self.f = folk.figure(h.node, 'cat', ((.09, .09, .11), (.16, .15, .18)), 11, None, 'cat-' + name); self.x, self.y = spots[0]; self.to = None; self.wait = 9.0; self.item = Point3(self.x, self.y, 0.5); h.items.append((self.item, f'Stroke {name}', ('mg', 'stroke'), 1.4))
        if self.f is not None:
            self.f.node.setPos(self.x, self.y, 0); self.f.play('sit')

    def stroke(self): self.wait = 12.0; self.to = None; g = self.h.g; g.sfx('purr', 0.6); g.particles.burst(self.h.root, Point3(self.x, self.y, 0.7), (1.0, 0.55, 0.62), 12, 1.1, 1.0, 0.11, 0.6); g.ui.toast((f'{self.name} allows it.', f'{self.name} purrs in the same key as room four.')[self.h.count('stroke') % 2], 2.2)

    def update(self, dt, p):
        if self.f is None:
            return
        n = self.f.node
        if self.to is None:
            self.wait -= dt; self.f.play('sit')
            if self.wait < 0:
                self.to = random.choice([s for s in self.spots if math.hypot(s[0] - self.x, s[1] - self.y) > 0.5]); self.wait = random.uniform(14, 40)
        else:
            dx, dy = self.to[0] - self.x, self.to[1] - self.y; d = math.hypot(dx, dy)
            if d < 0.05:
                self.to = None
            else:
                s = min(d, 0.7 * dt); self.x += dx / d * s; self.y += dy / d * s; n.setH(math.degrees(math.atan2(dx, -dy))); self.f.walk(0.7)
        n.setPos(self.x, self.y, 0); self.item.set(self.x, self.y, 0.5); self.f.look_at(p.x, p.y, p.z + 0.4, dt, 5.0)


class Books:
    """books that would rather fly: they beat their covers slowly, in a wide ring under the lamp"""
    def __init__(self, h): self.h, self.t, self.wild = h, 0.0, 0.0; self.q = [(one(h, 'hr_book', 0, 0, 3, 0, 0.9), i) for i in range(6)]

    def stir(self): self.wild = 5.0; self.h.g.sfx('whoosh', 0.35, 1.3)

    def update(self, dt, p):
        self.wild = max(0.0, self.wild - dt); k = min(1.0, self.wild); self.t += dt * (1 + 1.6 * k); t = self.t
        for n, i in self.q:
            a = t * 0.26 + i * math.tau / 6; r = 2.7 + 0.5 * math.sin(t * 0.4 + i); beat = math.sin(t * 4.2 + i * 1.9); n.setPos(math.cos(a) * r, 5.6 + math.sin(a) * r, 3.0 + 0.35 * math.sin(t * 0.6 + i * 2) + 0.05 * beat - 0.7 * k); n.setHpr(math.degrees(a), 8 * math.sin(t + i), 10 * math.sin(t * 0.7 + i)); n.setSx(0.86 + 0.14 * beat)


ROOMS = dict(nbakery=nbakery, fortune=fortune, lanterns=lanterns, wax=wax, clocks=clocks, puppets=puppets, ghosttea=ghosttea, under=under, belltower=belltower, raven=raven, whispers=whispers, crypt=crypt)
NEEDED = tuple('hr_' + n for n in 'wall wall_b column rib pipes stick curtain curtain_b seance cup cakes greatlamp lampbench lamprack dipwheel vat candlerack clocks works cog hand plainface booth puppets doll dragon row jokes sofa flowers bell clapper rope bar hearth keys casks settle shelf ear book moonoven buns'.split())
