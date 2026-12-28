"""Hollow Town as a full city (stage C3 of the living cities): what stands where. Data only; grown.py builds it, hollowrooms.py makes the insides of the places,
hollowfolk.py says who lives there. How a plan is written is told at the top of grown.py.

The old town (u -104..104, v 0..213) stays as it was and is Chapel Hill now. West of it the Lantern Quarter and the Tallow Wharf, east of it Clockmakers' Row and the
Theatre District, behind it a canal, and beyond the canal the Old Graveyard on its three terraces and the Raven's Rest."""
import math

from .cities_more import HollowLook
from .hollowfolk import BEASTS, BOATS, CALLS, CAST, CHILDREN, EVENTS, EVERY, MORE, PARADE, PEOPLE, RIDE, SCENES, THREADS, WALKS, WORDS          # noqa: F401  (part of the plan)

SIZE = (-180.0, 0.0, 180.0, 360.0); OLD = (104, 213); PRE = 'hol_'; MAPS = (0.40, 0.42, 0.50); ROOMS = 'hollowrooms'; TOWN = 'Hollow Town'

DISTRICTS = (
    dict(key='square', name='Chapel Hill', box=(-104, 0, 104, 213), line='The old heart of Hollow Town', at=(0, 74)),
    dict(key='lantern', name='The Lantern Quarter', box=(-180, 0, -104, 120), line='The market opens when the sun goes home', at=(-116, 36), h=90),
    dict(key='wharf', name='The Tallow Wharf', box=(-180, 120, -104, 213), line='Wax, rope and quiet water', at=(-114, 140), h=90),
    dict(key='clock', name="Clockmakers' Row", box=(104, 0, 180, 120), line='It is always nearly midnight', at=(114, 60), h=-90),
    dict(key='stage', name='The Theatre District', box=(104, 120, 180, 213), line='Tonight: closed. Tomorrow: closed. Listen anyway', at=(114, 166), h=-90),
    dict(key='canal', name='The Fog Canal', box=(-180, 213, 180, 254), line='Do not count the boats', at=(-36, 226), h=0),
    dict(key='graves', name='The Old Graveyard', box=(-180, 254, 57, 360), line='Everybody here is very well behaved', at=(-36, 255), h=0),
    dict(key='raven', name="The Raven's Rest", box=(57, 254, 180, 360), line='The last inn before the dark', at=(108, 255), h=0),
)


# ---------------------------------------------------------------- how the houses of each district look
class Lantern(HollowLook):
    kinds = {0: ('cottage', 'bakery'), 1: ('bakery', 'home', 'cross', 'bakery'), 2: ('merchant', 'tower')}
    plaster = ((1.10, 0.92, 0.78), (1.02, 0.86, 0.90), (1.12, 1.0, 0.82)); tile = ((1.25, 0.82, 0.70), (1.05, 0.86, 0.98)); paint = ((1.12, 0.92, 0.82), (1.0, 0.96, 1.0))


class Clock(HollowLook):
    lean = 0.022; kinds = {0: ('long',), 1: ('merchant', 'tower', 'merchant'), 2: ('tower', 'merchant', 'tower')}
    plaster = ((0.80, 0.86, 0.94), (0.92, 0.88, 0.76), (0.74, 0.84, 0.84)); tile = ((0.72, 0.84, 1.10), (0.86, 0.82, 0.76)); paint = ((0.92, 0.94, 1.05), (1.04, 0.98, 0.86))


class Players(HollowLook):
    kinds = {0: ('bakery',), 1: ('home', 'cross', 'merchant'), 2: ('merchant', 'tower', 'cross')}
    plaster = ((1.06, 0.80, 0.80), (0.94, 0.82, 1.0), (1.10, 0.96, 0.84)); tile = ((1.05, 0.62, 0.66), (0.86, 0.66, 0.92)); paint = ((1.10, 0.86, 0.80), (1.0, 0.92, 1.04))


class Wharf(HollowLook):
    lean = 0.05; kinds = {0: ('long', 'cottage'), 1: ('long', 'home', 'cross'), 2: ('merchant',)}
    front = dict(HollowLook.front, home=('ket_g_brick', 'ket_g_door', 'ket_g_win'), long=('ket_g_logs', 'ket_g_door', 'ket_g_brick'))
    plaster = ((0.94, 0.90, 0.74), (0.82, 0.92, 0.88), (1.0, 0.94, 0.80)); tile = ((0.80, 0.92, 0.84), (0.74, 0.80, 0.80))


class Quay(HollowLook):
    lean = 0.044; kinds = {0: ('bakery',), 1: ('home', 'merchant', 'cross'), 2: ('merchant', 'tower', 'merchant')}
    plaster = ((0.82, 0.98, 1.0), (0.90, 0.90, 1.08), (0.80, 0.94, 0.86)); tile = ((0.72, 0.98, 1.0), (0.78, 0.84, 1.08))


class Keepers(HollowLook):
    kinds = {0: ('cottage', 'cottage', 'long'), 1: ('cross', 'home'), 2: ('tower',)}
    plaster = ((0.88, 1.0, 0.84), (1.02, 0.98, 0.86)); tile = ((0.76, 1.02, 0.74), (0.92, 0.90, 0.70))


class Raven(HollowLook):
    lean = 0.03; kinds = {0: ('long',), 1: ('cross', 'home', 'long'), 2: ('merchant', 'cross', 'tower')}
    front = dict(HollowLook.front, cross=('ket_g_logs', 'ket_g_door', 'ket_g_win'))
    plaster = ((0.86, 0.78, 0.76), (0.80, 0.80, 0.92), (0.94, 0.88, 0.74)); tile = ((0.70, 0.66, 0.80), (0.66, 0.74, 0.80))


STYLES = dict(lantern=Lantern, clock=Clock, stage=Players, wharf=Wharf, quay=Quay, graves=Keepers, raven=Raven)
FLOORS = dict(lantern=(1, 0, 1, 2), clock=(2, 1, 2), stage=(1, 2, 1), wharf=(0, 1, 1), quay=(2, 1, 1, 2), graves=(0, 0, 1), raven=(1, 1, 2))
PARTS = dict(stone=(0.62, 0.70, 0.76), rail='hol_fence', steps='hol_dstep', cheek=None, deck='hol_deck', deckrail='hol_fence', post='hol_dpost', water=(0.030, 0.085, 0.080), sky=(0.10, 0.15, 0.145), board=(2.62, 0.72, (2.05, 3.0)))

# ---------------------------------------------------------------- the ground
LAND = ((-146, 128, -136, 242, -3.4), (-136, 232, 180, 242, -3.4),                                                       # the bed of the canal
        (-136, 150, -130.5, 204, -1.6), (44, 242, 100, 245.6, -1.6),                                                     # two quays down by the water
        (-150, 270, 54, 360, 2.4), (-118, 296, 30, 360, 4.8), (-84, 322, 12, 360, 7.2))                                  # the terraces of the graveyard
STAIRS = ((-133.2, 200, 3, 180, 1.6), (96, 243.8, 3, 90, 1.6), (-36, 264, 6, 180, 2.4), (-36, 290, 6, 180, 2.4), (-36, 316, 6, 180, 2.4), (-108, 264, 3, 180, 2.4), (36, 264, 3, 180, 2.4),
          (60, 312, 3, -90, 2.4), (36, 332, 3, -90, 2.4), (-124, 332, 3, 90, 2.4), (-90, 342, 3, 90, 2.4))
WATER = ((-146, 128, -136, 242, -2.2), (-136, 232, 180, 242, -2.2))
QUAY = ((-135.2, 152, -131.5, 196), (46, 242.6, 92, 245.0))
SPANS = tuple(dict(at=(u, 230), way=180, model='hol_span', lamps=(3.5, 10.5), more=dict(tint=(0.62, 0.70, 0.76))) for u in (-108, -36, 0, 36, 108, 164)) + tuple(dict(at=(-148, v), way=90, model='hol_span', lamps=(3.5, 10.5), more=dict(tint=(0.62, 0.70, 0.76))) for v in (140, 217))
DECKS = ((122, 76, 133.6, 104, 3.6),)
FLIGHTS = ((131.4, 67, 3, 180, 0.0, 3.6),)

# ---------------------------------------------------------------- streets and squares
_ = lambda w, *p: dict(p=p, w=w, lane=w < 6)
STREETS = (
    _(8, (-108, 5), (-108, 213)), _(8, (108, 5), (108, 213)), _(8, (-131, 217), (178, 217)), _(8, (-178, 217), (-149, 217)), *(_(12 if u == 0 else 8, (u, 221), (u, 230)) for u in (-108, -72, -36, 0, 36, 72, 108)), _(6, (164, 221), (164, 230)),
    _(7, (-133, 250), (178, 250)),
    # the lantern quarter: in from the street, round the market, out again
    _(5.4, (-112, 36), (-124, 38), (-134, 44)), _(5, (-150, 76), (-148, 86), (-140, 94), (-128, 96), (-112, 92)), _(5, (-149, 85), (-156, 98), (-158, 112), (-158, 128)), _(4, (-124, 38), (-129, 26), (-142, 18), (-160, 19), (-170, 26)),
    # the wharf
    _(6, (-158, 126), (-158, 213)), _(5, (-126, 128), (-126, 213)), _(5, (-133, 140), (-112, 140)),
    # the clockmakers
    _(6, (112, 60), (146, 60)), _(6.5, (146, 12), (146, 134)), _(4.4, (149, 72), (159, 72)), _(4, (131.4, 62), (131.4, 67)),
    # the theatre
    _(6, (146, 134), (146, 146)), _(5, (112, 126), (174, 126)), _(6, (112, 166), (131, 166)), _(3.6, (112, 209.4), (174, 209.4)),
    # beyond the canal
    _(6, (-36, 253), (-36, 264)), _(4, (-108, 253), (-108, 264)), _(4, (36, 253), (36, 264)), _(5, (0, 253), (0, 266)), _(5, (-156, 250), (-156, 350)), _(7, (-156, 250), (-133, 250)),
    _(6, (-36, 270), (-36, 290)), _(3.6, (-134, 283), (47, 283)), _(3.6, (-134, 283), (-134, 350)), _(3, (-134, 332), (-124, 332)), _(3.6, (-108, 270), (-108, 283)), _(3.6, (36, 270), (36, 283)), _(3.6, (47, 283), (47, 340)), _(3, (47, 312), (54, 312)), _(3, (36, 332), (47, 332)),
    _(6, (-36, 296), (-36, 316)), _(3.6, (-101, 309), (22, 309)), _(3.6, (-101, 309), (-101, 342)), _(3, (-118, 332), (-101, 332)), _(3, (-101, 342), (-90, 342)), _(3.6, (22, 309), (22, 340)), _(3, (22, 332), (30, 332)), _(3, (-84, 342), (-46, 342)),
    # the raven's rest
    _(6, (108, 253), (108, 286)), _(5, (64, 253), (64, 342)), _(3, (60, 312), (64, 312)), _(5, (132, 302), (164, 302)), _(5, (164, 253), (164, 322)), _(5, (64, 341), (174, 341)),
)
SQUARES = (
    ((-166, 44, -134, 76), 'ket_middle'), ((-155, 128, -147, 213), 'ket_middle'), ((-136, 150, -130.5, 200), 'ket_middle', -1.6), ((159, 62, 177, 82), 'ket_square'), ((131, 146, 170, 188), 'ket_square'),
    ((-133, 243, 44, 246.6), 'ket_middle'), ((100, 243, 180, 246.6), 'ket_middle'), ((44, 242.4, 96, 245.6), 'ket_middle', -1.6), ((-52, 322, -20, 341), 'ket_square'), ((88, 286, 132, 319), 'ket_middle'), ((156, 320, 172, 330), 'ket_middle'),
)

# ---------------------------------------------------------------- houses
row = lambda style, face, d, a, b, *gaps: dict(a=a, b=b, face=face, d=d, style=style, gaps=gaps)
ROWS = (
    row('lantern', 90, 8.6, (-117, 6), (-117, 121), (36, 4.4), (92, 4.4)), row('lantern', 180, 8.4, (-168, 37.6), (-140, 37.6)), row('lantern', 90, 8.4, (-171.6, 43), (-171.6, 77)),
    row('wharf', 90, 8.6, (-117, 125), (-117, 212), (140, 4)), row('wharf', 90, 8.6, (-166.4, 124), (-166.4, 212)),
    row('clock', -90, 8.6, (117, 6), (117, 121), (60, 4.6)), row('clock', 90, 8.6, (138.2, 8), (138.2, 121), (60, 4.6)), row('clock', -90, 8.6, (153.8, 8), (153.8, 121), (72, 3.6)), row('clock', 0, 8.4, (159, 87), (177, 87)), row('clock', 180, 8.4, (159, 57), (177, 57)),
    row('stage', -90, 8.6, (117, 130), (117, 206), (166, 4.4)), row('stage', 90, 8, (126.3, 146), (126.3, 188), (166, 4.4)), row('stage', -90, 8.4, (174.6, 146), (174.6, 188)), row('stage', 180, 8.4, (131, 140.8), (170, 140.8), (146, 4.2)),
    *(row('quay', 0, 8.2, (a, 225.9), (b, 225.9)) for a, b in ((-131, -113), (-103, -77), (-67, -41), (-31, -7), (7, 31), (41, 67), (77, 103), (113, 160), (168, 178))), row('quay', 0, 8.2, (-178, 226), (-149, 226)),
    row('quay', 0, 8.4, (-134, 258.6), (-42, 258.6), (-108, 3.6)), row('quay', 0, 8.4, (-30, 258.6), (31, 258.6), (0, 4)), row('quay', 0, 8.4, (41, 258.6), (60, 258.6)),
    row('graves', 90, 8.4, (-166.6, 262), (-166.6, 352)),
    row('raven', 0, 8.4, (69, 258.6), (160, 258.6), (108, 4.4)), row('raven', 90, 8.4, (83, 287), (83, 318)), row('raven', -90, 8.4, (137, 287), (137, 318), (302, 3.6)), row('raven', -90, 8.4, (171.6, 264), (171.6, 320)), row('raven', 90, 8.4, (156.4, 264), (156.4, 297)),
    row('raven', 0, 8.4, (70, 349.4), (176, 349.4)), row('raven', 90, 8, (74, 266), (74, 282)),
)
HOUSES = (
    (-143, 101.6, 9, 8.2, 165, 'lantern', 1), (-131.6, 88, 8.6, 8, -8, 'lantern', 1), (-133.6, 103.6, 9, 8, 185, 'lantern', 0), (-149, 9.4, 9, 7.6, 176, 'lantern', 0), (-165, 9.6, 9, 7.6, 170, 'lantern', 1), (-128.4, 70.4, 8.8, 8, -90, 'lantern', 1), (-169, 100, 9, 8.4, 84, 'lantern', 1), (-147.4, 113, 8.8, 8, -88, 'lantern', 0),
    (130.6, 198, 9, 8.4, 14, 'stage', 2), (166.6, 198, 9, 8.4, -14, 'stage', 2),
)
PLACES = (
    dict(key='nbakery', name='The Night Loaf', kind='Night bakery', at=(-160.6, 81.6), w=11, d=9, face=0, style='lantern', n=1, look='bakery', sign='bread', district='lantern'),
    dict(key='fortune', name='The Velvet Eye', kind='Fortune parlour', at=(-128.4, 58), w=10, d=8.4, face=-90, style='lantern', n=1, look='cross', sign='eye', district='lantern'),
    dict(key='lanterns', name='Wick and Glass', kind='Lantern workshop', at=(-171.6, 60), w=10.6, d=8.6, face=90, style='lantern', n=1, look='bakery', sign='lantern', district='lantern'),
    dict(key='wax', name='The Tallow House', kind='Candle works', at=(-166.4, 170), w=11, d=8.8, face=90, style='wharf', n=1, look='long', sign='candle', district='wharf'),
    dict(key='clocks', name='Hollis and Daughter', kind='Clockmaker', at=(153.8, 60), w=11, d=8.8, face=-90, style='clock', n=2, look='merchant', sign='clock', district='clock'),
    dict(key='puppets', name='The Little Strings', kind='Puppet theatre', at=(174.6, 167), w=11, d=8.6, face=-90, style='stage', n=1, look='bakery', sign='puppet', district='stage'),
    dict(key='ghosttea', name='The Pale Cup', kind="Ghosts' tea room", at=(-74, 258.6), w=10.6, d=8.6, face=0, style='quay', n=1, look='bakery', sign='cup', district='canal'),
    dict(key='under', name='Grin and Berry', kind='Cheerful undertakers', at=(-166.6, 285), w=10.4, d=8.6, face=90, style='graves', n=0, look='long', sign='hat', district='graves'),
    dict(key='belltower', name='The Patient Bell', kind='Bell tower', at=(-36, 347), w=4.8, d=4.8, face=0, style=None, sign='bell', district='graves', board=(3.0, 0.62, (1.9, 3.3))),
    dict(key='raven', name='The Raven Inn', kind='Inn', at=(110, 326), w=14, d=10, face=0, style='raven', n=2, look='merchant', sign='raven', district='raven'),
    dict(key='whispers', name='The Library of Whispers', kind='Library', at=(164, 333.6), w=11, d=8.8, face=0, style='raven', n=2, look='tower', sign='book', district='raven'),
    dict(key='crypt', name='The Quiet Below', kind='Under the Old Chapel', at=(0, 120.0), w=4, d=4, face=180, style=None, sign='key', district='square', board=(2.9, 0.62, (1.9, 3.2))),
)

# ---------------------------------------------------------------- great things: model, u, v, face, size, what is solid, where it shines
_gate = ((-3.85, 0, 1.8, 4.6), (3.85, 0, 1.8, 4.6)), ((0, -2.6, 3.4, 1.8), (0, 2.6, 3.4, 1.8))
GREAT = (
    ('hol_play', 148, 199, 0, 1.0, ((0, 0, 17, 12), (0, -7, 6, 2)), ((-4, -7.4, 4.2, 2.2), (4, -7.4, 4.2, 2.2))), ('hol_belfry', -36, 347, 0, 1.0, ((0, 0, 4.7, 4.7),), ((0, 0, 17.5, 4.0),)),
    ('hol_timegate', 128, 60, 90, 1.0, *_gate), ('hol_timegate', 146, 125.6, 0, 1.0, *_gate),
    ('hol_tomb', -64, 303, 20, 1.2, ((0, 0, 2.4),), ()), ('hol_tomb', -8, 303.4, -14, 1.1, ((0, 0, 2.2),), ()), ('hol_tomb', -120, 291, 30, 1.0, ((0, 0, 2.1),), ()), ('hol_tomb', 38, 292, -30, 1.0, ((0, 0, 2.1),), ()),
    ('hol_tree', 0, 332, 40, 0.62, ((0, 0, 1.2),), ()), ('hol_tree', -72, 333, 200, 0.6, ((0, 0, 1.2),), ()), ('hol_tree', 100, 294, 90, 0.55, ((0, 0, 1.2),), ()),
    ('hol_well', 122, 296, 20, 1.2, ((0, 0, 1.5),), ()), ('hol_bell', -29, 326, 20, 1.0, ((0, 0, 1.4),), ()), ('hol_millwheel', -141, 127.0, 0, 1.0, ((0, 0, 1.6),), ()),
)

# ---------------------------------------------------------------- small things: model, u, v, face, size, solid
_stalls = tuple(('hol_market', -158 + 8.4 * i, 52 + 15 * j, 0 if j else 180, 1.0, None) for i in range(3) for j in range(2))
_posts = tuple(('hol_perch', u, v, 40 * u, 1.0, 0.3) for u, v in ((-60, 320), (-12, 320), (-140, 296), (52, 300), (92, 316), (128, 290), (150, 337), (-160, 256)))


def _graves():
    """stones along the paths of every terrace, a little out of line, none before a stair"""
    out = []; k = 0
    for v, (a, b), stairs in ((277.0, (-144, 50), (-108, -36, 36)), (288.6, (-128, 42), (-36,)), (303.2, (-112, 26), (-36, -64, -8)), (314.4, (-96, 16), (-36,)), (351.0, (-130, -122), ()), (354.4, (-112, -90), ()), (353.6, (-78, -46), ()), (353.6, (-26, 8), ()), (347.0, (-74, -48), ()), (347.4, (-24, 6), ()), (354.0, (16, 28), ()), (353.0, (34, 52), ()), (324.6, (-114, -106), ()), (326, (-96, -88), ())):
        u = a
        while u <= b:
            k += 1; x, y = u + 0.7 * math.sin(k * 5.1), v + 0.6 * math.sin(k * 3.3)
            if all(abs(x - s) > (4.6 if s in (-36,) else 3.6) for s in stairs):
                out.append(('hollow_grave_' + 'abc'[(k * 7) % 3], x, y, 9 * math.sin(k * 2.0), 1.0 + 0.14 * math.sin(k * 1.7), 0.42))
            u += 3.5 if v < 320 else 4.0
    return tuple(out)


THINGS = _stalls + _posts + _graves() + (
    # the lantern quarter
    ('hol_papermoon', -136.6, 47.4, -40, 1.0, 0.8), ('hol_papermoon', -164, 74, 60, 0.9, 0.7), ('hol_ticket', -138, 73, -90, 0.9, 1.1), ('hol_tent', -163.4, 47.4, 45, 0.8, 2.2), ('hol_barrow', -149.6, 60, 20, 1.0, 0.8), ('hol_stall', -142.6, 60, 90, 0.9, 1.4),
    *(('hol_lantree', u, v, a, s, 0.4) for u, v, a, s in ((-136, 24.6, 0, 1.0), (-151, 24.4, 70, 0.9), (-160, 27, 150, 1.05), (-139, 10.4, 40, 0.95), (-173, 16, 200, 1.0), (-122, 104, 30, 0.9), (-172, 112, 10, 1.0))), ('hol_teatable', -154, 23.6, 0, 1.1, 0.5), ('hol_lampbox', -166.4, 52.6, 90, 1.0, 0.5), ('hol_posters', -131.6, 39.4, 20, 1.0, 0.6),
    # the wharf
    ('hol_waxpot', -150.6, 160, 30, 1.0, 1.1), ('hol_waxpot', -150.4, 176, 200, 1.1, 1.2), ('hol_candles', -161.6, 164, 90, 1.1, 0.6), ('hol_candles', -161.8, 177, 80, 1.0, 0.6), ('hol_barge', -141, 186, 90, 0.9, None), ('prop_barrel', -148.6, 150, 0, 1.0, 0.4), ('prop_barrel', -148.8, 151.2, 40, 0.9, 0.4), ('prop_crate', -148.6, 168, 15, 1.0, 0.5),
    ('hol_sheets', -122.6, 150, 90, 1.0, 0.3), ('hol_sheets', -122.6, 178, 90, 1.0, 0.3), ('hol_cart', -152, 200, 70, 1.0, 1.0), ('prop_sacks', -153.6, 187, 10, 1.0, 0.6), ('hol_lampbox', -148.4, 133, 0, 1.0, 0.5),
    # the clockmakers
    ('hol_parts', 161.4, 79, 40, 1.1, 1.0), ('hol_parts', 175, 65.6, -60, 1.0, 1.0), ('hol_parts', 124.4, 101.4, 90, 0.9, 0.9), ('hol_teatable', 128, 88, 0, 1.1, 0.5), ('hol_bookpost', 142.4, 66.2, 90, 1.0, 0.6), ('hol_posters', 149.6, 112, 0, 1.0, 0.6), ('hol_barrow', 149.0, 34, 90, 1.0, 0.8), ('hol_cart', 125, 50, 90, 1.0, 1.0), ('hol_lampbox', 131, 101, 30, 1.0, 0.5), ('prop_crate', 126, 72, 20, 1.0, 0.5),
    # the theatre
    ('hol_lantree', 150.5, 170, 30, 1.35, 0.5), ('hol_stall', 142.4, 175.6, 60, 0.95, 1.4), ('hol_stall', 158.6, 164, -100, 0.95, 1.4), ('hol_teatable', 144.6, 160.4, 0, 1.1, 0.5), ('hol_teatable', 156.4, 175.6, 50, 1.1, 0.5), ('hol_lampbox', 153, 171.6, 30, 1.0, 0.5),
    ('hol_ticket', 137, 184.6, 25, 1.0, 1.3), ('hol_posters', 159.4, 185.6, 10, 1.1, 0.7), ('hol_posters', 134, 150, 0, 1.0, 0.7), ('hol_posters', 167, 150, 40, 1.0, 0.7), ('hol_coach', 164, 178, 120, 1.0, 1.6), ('hol_papermoon', 160, 205.4, 0, 0.9, 0.7), ('hol_sheets', 156, 130.6, 0, 1.0, 0.3), ('hol_sheets', 162, 131.2, 0, 1.0, 0.3), ('hol_barrow', 139, 206, 0, 0.9, 0.7), ('hol_lantree', 134, 132, 0, 0.9, 0.4), ('prop_crate', 144, 206.4, 30, 1.0, 0.5),
    # the canal
    ('hol_teatable', -80.6, 245.4, 0, 1.1, 0.5), ('hol_teatable', -67.6, 245.4, 40, 1.1, 0.5), ('hol_bookpost', -30, 245.2, 0, 1.0, 0.6), ('prop_barrel', 60, 244.9, 0, 0.9, 0.4), ('hol_lampbox', 72, 245.0, 0, 1.0, 0.4), ('hol_barrow', 120, 245.4, 10, 1.0, 0.8), ('hol_tree_b', -72, 230.9, 0, 1.2, 0.5), ('hol_tree_b', 72, 230.9, 120, 1.2, 0.5), ('hol_tree_b', 0, 267.6, 60, 1.3, 0.5),
    # the keepers
    ('hol_lampbox', -152.4, 300, 0, 1.0, 0.5), ('hol_barrow', -153, 320, 80, 1.0, 0.8), ('kettle_pumpkin', -161, 311, 20, 1.3, 0.5), ('kettle_pumpkin_b', -161.4, 326, 60, 1.4, 0.5), ('hol_sheets', -151.6, 340, 90, 1.0, 0.3), ('hol_candles', -45, 326, 20, 1.2, 0.6), ('hol_candles', -41.4, 341.6, 0, 1.0, 0.6),
    # the raven's rest
    ('hol_coach', 127, 312, 200, 1.1, 1.8), ('hol_cart', 92.6, 304, 60, 1.0, 1.0), ('prop_barrel', 101.6, 319.6, 0, 1.0, 0.4), ('prop_barrel', 118.6, 319.8, 30, 1.0, 0.4), ('prop_logs', 119.8, 318.0, 0, 1.0, 0.6), ('prop_sacks', 90, 290, 40, 1.0, 0.6), ('hol_bookpost', 157.4, 327.6, 90, 1.0, 0.6), ('hol_bookpost', 170, 327, -90, 1.0, 0.6), ('hol_teatable', 104, 316.6, 0, 1.1, 0.5),
)

# ---------------------------------------------------------------- lamps and benches: u, v, face
LAMPS = (
    *((s * 112.3, v, -90 * s) for s in (-1, 1) for v in range(14, 212, 22) if min(abs(v - q) for q in (36, 92, 140, 60, 166, 126)) > 5), *((u, 221.2, 0) for u in range(-126, 178, 27) if min(abs(u - 36 * k) for k in range(-3, 4)) > 7), *((u, 253.4, 0) for u in range(-128, 178, 22) if min(abs(u - q) for q in (-108, -74, -36, 0, 36, 64, 108, 164)) > 5),
    (-121, 41.4, 180), (-133, 41, 90), (-151.4, 44.8, 180), (-151.6, 75.2, 0), (-134.8, 64, -90), (-146, 90.6, 0), (-125, 99.6, 0), (-153, 104, 90), (-161.4, 118, 90), (-135.4, 21, 40), (-157, 22.6, 0),
    (-154.6, 136, 90), (-154.6, 156, 90), (-154.6, 184, 90), (-154.6, 206, 90), (-129.2, 146, 90), (-129.2, 172, 90), (-129.2, 196, 90), (-123.2, 133, -90),
    (142.4, 18, 90), (149.8, 40, -90), (142.4, 52, 90), (142.4, 80, 90), (149.8, 92, -90), (142.4, 106, 90), (160, 63, 180), (176, 81, 0), (122.8, 78, 90), (132.8, 102, -90),
    (132, 158, 90), (132, 176, 90), (169, 158, -90), (169, 182, -90), (141, 189, 0), (156, 189.4, 0), (142.6, 147, 180), (124, 211.6, 0), (166, 211.6, 0), (130, 123.0, 180), (168, 123.0, 180),
    (-41, 262, 90), (-31, 262, -90), (-40.2, 274, 90), (-31.8, 274, -90), (-40.2, 300, 90), (-31.8, 300, -90), (-50, 324, 90), (-22, 324, -90), (-50, 340, 90), (-22, 340, -90), (-94, 280.6, 180), (-66, 285.6, 0), (6, 285.6, 0), (-132, 304, -90), (-132, 344, -90), (-86, 311.6, 0), (4, 306.6, 180), (49.4, 300, 90), (24.4, 324, 90),
    (-152.8, 268, 90), (-152.8, 292, 90), (-152.8, 330, 90), (66.8, 276, -90), (66.8, 304, -90), (66.8, 334, -90), (112, 270, 90), (89, 300, 90), (131, 294, -90), (103, 319.4, 0), (118, 338, 180), (146, 338, 180), (161, 280, 90), (161, 312, 90), (90, 338, 180), (146, 304.8, 0),
)
SEATS = ((-150, 45.4, 180), (-141, 74.8, 0), (-146, 21.4, 0), (-122.6, 164, -90), (-148, 192, 90), (166, 81.0, 0), (170, 62.8, 180), (124, 94, 90), (133, 164 - 6.4, 90), (168, 170 + 6, -90), (150, 147, 180), (-90, 253.4, 0), (-54, 245, 180), (14, 245, 180), (130, 245, 180), (84, 244.9, 180), (-46, 286.2, 0), (-26, 286.2, 0), (-48, 312.4, 0), (-46, 338, 90), (-26, 338, -90), (-4, 268, 0), (96, 317, 0), (68.6, 290, 90), (-153, 312, 90), (-130.8, 318, -90), (20.2, 324, 90))
GROVES = (dict(box=(-178, 4, -120, 32), n=7, gap=9, h=(5, 8)), dict(box=(-178, 88, -120, 124), n=6, gap=9, h=(5, 8)), dict(box=(122, 6, 134, 56), n=4, gap=8, h=(5, 7)), dict(box=(159, 6, 178, 52), n=6, gap=8, h=(5, 8)), dict(box=(159, 92, 178, 136), n=6, gap=8, h=(5, 8)), dict(box=(122, 128, 178, 137), n=3, gap=9, h=(5, 7)),
          dict(box=(-148, 272, 52, 294), n=16, gap=9, h=(4.5, 7)), dict(box=(-148, 298, -120, 358), n=7, gap=8, h=(5, 8)), dict(box=(-116, 298, 28, 320), n=10, gap=9, h=(4.5, 7)), dict(box=(-116, 322, -86, 358), n=5, gap=8, h=(5, 8)), dict(box=(-82, 326, 10, 358), n=8, gap=9, h=(5, 8)), dict(box=(14, 300, 52, 358), n=8, gap=8, h=(5, 8)),
          dict(box=(58, 264, 178, 338), n=9, gap=10, h=(5, 8)), dict(box=(-178, 230, -148, 258), n=5, gap=8, h=(5, 8)), dict(box=(-60, 264, 58, 269.4), n=5, gap=10, h=(4, 6)))
SHRUBS = (((-178, 2, -120, 124), 40, (('thorn_bush', 1.3), ('kettle_pumpkin', 1.0), ('thorn_bush', 1.7), ('kettle_pumpkin_b', 1.1))), ((120, 2, 178, 136), 36, (('thorn_bush', 1.4), ('thorn_bush', 1.0), ('kettle_pumpkin', 0.9))),
          ((-178, 256, 56, 358), 90, (('thorn_bush', 1.5), ('thorn_bush', 1.1), ('kettle_pumpkin', 1.0), ('thorn_bush', 1.8), ('hollow_grave_a', 0.9, 0.4))), ((58, 262, 178, 358), 34, (('thorn_bush', 1.4), ('kettle_pumpkin', 1.2), ('thorn_bush', 1.0))), ((-178, 122, -120, 212), 16, (('thorn_bush', 1.2), ('prop_barrel', 0.9, 0.4))))
ROPES = (
    *(((-164 + 0.0, v, 5.4), (-136, v, 5.4), 1.3, 26, i % 2 == 1, True) for i, v in enumerate((48.4, 59.8, 71.6))), ((-113, 30, 4.8), (-121, 44, 4.8), 0.6, 10, False, True), ((-151.6, 88, 4.6), (-143, 86, 4.6), 0.5, 8, False, True),
    ((133, 148, 5.2), (168, 186, 5.2), 1.5, 34, False, True), ((168, 148, 5.2), (133, 186, 5.2), 1.5, 34, True, True), ((90, 288, 5.0), (130, 317, 5.0), 1.4, 30, False, True), ((130, 288, 5.0), (90, 317, 5.0), 1.4, 30, False, True),
    *(((142.6, v, 5.0), (149.4, v, 5.0), 0.5, 9, i % 2 == 0, False) for i, v in enumerate((22, 34, 46, 84, 98, 110))), *(((u, 221.4, 5.0), (u, 212.8, 5.0), 0.6, 9, False, False) for u in (-90, -54, -18, 18, 54, 90, 126)), ((-161.4, 146, 4.8), (-147.4, 146, 4.8), 0.7, 12, False, True), ((-161.4, 196, 4.8), (-147.4, 196, 4.8), 0.7, 12, True, True),
)

# where the tests look at the town, and at what happens now and then: u, v, heading(, pitch)
VIEWS = dict(hill=(0, 60, 0, 4), market=(-138, 50, 60, 3), market2=(-150, 74, 210, 4), pond=(-128, 100, 90, 3), wharf=(-126, 150, 60, 3), wharf2=(-157, 134, 0, 3), clock=(112, 60, -90, 6), clock2=(146, 20, 0, 4), walk=(128, 100, 180, -4), stage=(146, 150, -20, 4), stage2=(150, 186, 180, 4), canal=(-36, 238, 70, 0), canal2=(80, 252, 110, 1),
             graves=(-36, 256, 0, 8), graves2=(-36, 330, 180, -4), graves3=(-100, 309, -90, 3), raven=(108, 262, 0, 5), raven2=(96, 300, -60, 4))
SIGHTS = dict(parade=(-31, 300, 20), fog=(0, 238, 60), boat=(-60, 238, 90), bell=(-36, 324, 0))
