"""Prism City as a full city (stage C3 of the living cities): what stands where. Data only; grown.py builds it, prismrooms.py makes the insides of the places,
prismfolk.py says who lives there. How a plan is written is told at the top of grown.py.

The old city (u -104..104, v 0..213) stays as it was and is the Cube Plaza now. West of it the Neon Arcades under their glass roof and the Gearworks, east of it the Night
Gardens and the Undercity in its pit, behind it the Glass Heights with a walk of glass between the towers, and on the hill at the end the Observatory."""
from .cities_more import PrismLook
from .prismfolk import BEASTS, BOATS, CALLS, CAST, CHILDREN, EVENTS, EVERY, MOORED, MORE, PARADE, PEOPLE, RIDE, SCENES, THREADS, WALKS, WORDS          # noqa: F401  (part of the plan)

SIZE = (-180.0, 0.0, 180.0, 360.0); OLD = (104, 213); PRE = 'pri_'; MAPS = (0.34, 0.40, 0.58); ROOMS = 'prismrooms'; TOWN = 'Prism City'

DISTRICTS = (
    dict(key='square', name='The Cube Plaza', box=(-104, 0, 104, 213), line='Everything turns round it, and it turns too', at=(0, 74)),
    dict(key='arcade', name='The Neon Arcades', box=(-180, 0, -104, 120), line='It never rains under the glass', at=(-115, 60), h=90),
    dict(key='gears', name='The Gearworks', box=(-180, 120, -104, 213), line='Where robots take their first step', at=(-115, 166), h=90),
    dict(key='glow', name='The Night Gardens', box=(104, 0, 180, 120), line='The dark is only where the flowers are not', at=(115, 60), h=-90),
    dict(key='under', name='The Undercity', box=(104, 120, 180, 213), line='Forty-eight steps down, and warm', at=(115, 170), h=-90),
    dict(key='heights', name='The Glass Heights', box=(-180, 213, 180, 288), line='The sky comes down here to look at itself', at=(-36, 226), h=0),
    dict(key='stars', name='The Observatory', box=(-180, 288, 180, 360), line='Speak softly, the stars are working', at=(0, 294), h=0),
)


# ---------------------------------------------------------------- how the towers of each district look: see cities_more.PrismLook
class Arcade(PrismLook):
    faces = ((('u_line', 'u_grid', 'u_line'), 'u_solid'), (('u_bands', 'u_line', 'u_bands'), 'u_fins'), (('u_line',) * 3, 'u_grid')); halls = (('g_shop', 'g_lobby', 'g_shop'), ('g_glass', 'g_lobby', 'g_shop'), ('g_shop', 'g_lobby', 'g_glass'))
    tones = ((1.05, 0.86, 1.10), (0.92, 0.86, 1.14), (1.10, 0.90, 0.98)); blades = 0.95; tile = ((1.0, 0.8, 1.1), (0.9, 0.8, 1.2))


class Works(PrismLook):
    faces = ((('u_solid',) * 3, 'u_solid'), (('u_solid', 'u_grid', 'u_solid'), 'u_solid'), (('u_fins', 'u_solid', 'u_fins'), 'u_solid')); halls = (('g_wall', 'g_lobby', 'g_wall'), ('g_wall', 'g_lobby', 'g_glass'))
    tones = ((1.16, 0.98, 0.82), (1.06, 0.94, 0.86), (1.20, 0.92, 0.74)); blades = 0.1; roofs = ('pri_mast', 'pri_gearframe'); tile = ((1.3, 0.9, 0.7), (1.1, 0.9, 0.8))


class Deep(PrismLook):
    faces = ((('u_solid', 'u_grid', 'u_solid'), 'u_solid'), (('u_grid',) * 3, 'u_solid')); halls = (('g_wall', 'g_lobby', 'g_wall'), ('g_glass', 'g_lobby', 'g_wall'), ('g_wall', 'g_lobby', 'g_shop'))
    tones = ((1.22, 0.92, 0.74), (1.10, 0.88, 0.80), (0.92, 0.92, 0.86)); blades = 0.15; roofs = ('pri_garden', 'pri_dish'); tile = ((1.3, 0.8, 0.6), (1.0, 0.8, 0.7))


class Heights(PrismLook):
    faces = ((('u_prism',) * 3, 'u_fins'), (('u_fins', 'u_prism', 'u_fins'), 'u_bands'), (('u_bands',) * 3, 'u_prism'), (('u_grid', 'u_prism', 'u_grid'), 'u_fins')); halls = (('g_glass', 'g_lobby', 'g_glass'),)
    tones = ((0.88, 1.02, 1.18), (0.94, 0.98, 1.16), (0.84, 1.06, 1.12), (1.0, 1.0, 1.14)); blades = 0.3; tile = ((0.8, 1.0, 1.3), (0.9, 1.1, 1.3))


class Hill(PrismLook):
    faces = ((('u_grid', 'u_solid', 'u_grid'), 'u_solid'), (('u_bands', 'u_solid', 'u_bands'), 'u_solid')); halls = (('g_glass', 'g_lobby', 'g_wall'), ('g_wall', 'g_lobby', 'g_glass'))
    tones = ((0.94, 0.94, 1.12), (1.06, 1.02, 1.08)); blades = 0.0; roofs = ('pri_dish', 'pri_garden', 'pri_mast'); tile = ((0.9, 0.9, 1.2),)


STYLES = dict(arcade=Arcade, gears=Works, under=Deep, heights=Heights, stars=Hill)
FLOORS = dict(arcade=(10, 16, 10, 22), gears=(10, 10, 16), under=(10, 10, 10.5), heights=(22, 28, 16, 34, 22, 28), stars=(10, 10, 16))          # metres: a street floor of 4 and pieces of 6
PARTS = dict(stone=(0.50, 0.56, 0.72), rail='pri_srail', steps='pri_sstep', cheek=None, deck='pri_sdeck', deckrail='pri_srail', post='pri_spost', water=(0.030, 0.070, 0.115), sky=(0.12, 0.12, 0.24), board=(3.32, 0.42, (2.15, 3.35)))

# ---------------------------------------------------------------- the ground
LAND = ((136, 52, 168, 64, -1.4), (136, 64, 146, 92, -1.4), (126, 132, 178, 208, -4.8), (-120, 290, 120, 360, 2.4), (-84, 308, 84, 360, 4.8), (-48, 324, 48, 360, 7.2))          # the pond of the gardens, the pit of the Undercity, the hill
STAIRS = ((138, 170, 4, -90, 4.8), (152, 196, 3, 180, 4.8), (168, 144, 3, 0, 4.8), (0, 284, 9, 180, 2.4), (0, 302, 9, 180, 2.4), (0, 318, 9, 180, 2.4), (-60, 284, 3, 180, 2.4), (60, 284, 3, 180, 2.4), (-66, 302, 3, 180, 2.4), (66, 302, 3, 180, 2.4),
          (-126, 334, 3, 90, 2.4), (126, 334, 3, -90, 2.4))
WATER = ((136, 52, 168, 64, -0.72), (136, 64, 146, 92, -0.72)); QUAY = ((131, 54, 134.6, 90),)
SPANS = (dict(at=(152, 51), way=180, model='pri_span', hump=0.7, wide=5.4),)
DECKS = ((-66, 232, 66, 237, 6.0), (-2.5, 237, 2.5, 262, 6.0), (-7, 262, 7, 268, 6.0), (-161.6, 150, -157.6, 186, 3.6))
FLIGHTS = ((-81, 234.5, 3, 90, 0.0, 6.0), (81, 234.5, 3, -90, 0.0, 6.0), (-159.6, 141, 3, 180, 0.0, 3.6))

# ---------------------------------------------------------------- streets and squares
_ = lambda w, *p: dict(p=p, w=w, lane=w < 6)
STREETS = (
    _(8, (-108, 5), (-108, 213)), _(8, (108, 5), (108, 213)), _(8, (-178, 217), (178, 217)), *(_(12 if u == 0 else 8, (u, 221), (u, 248)) for u in (-108, -36, 0, 36, 108)), _(8, (-178, 252), (178, 252)), *(_(12 if u == 0 else 8, (u, 256), (u, 270.5)) for u in (-108, -36, 0, 36, 108)), _(7, (-178, 274), (178, 274)),
    _(3.6, (-104, 234.5), (-40, 234.5)), _(3.6, (-32, 234.5), (-6, 234.5)), _(3.6, (6, 234.5), (32, 234.5)), _(3.6, (40, 234.5), (104, 234.5)),
    # the arcades: a cross under glass
    _(8.6, (-146, 9), (-146, 134)), _(8.6, (-112, 60), (-178, 60)),
    # the gearworks
    _(5, (-112, 166), (-132, 166)), _(4, (-160, 134), (-146, 134)), _(3.4, (-159.6, 134), (-159.6, 141)),
    # the gardens
    _(5, (112, 60), (126, 60)), _(4, (126, 60), (130, 70), (130, 94), (146, 98), (164, 97), (166, 78), (171, 60), (170, 40), (160, 29), (140, 28), (126, 34), (124, 46), (126, 60)), _(4, (127, 50), (142, 45.6), (152, 47)), _(4, (152, 47), (152, 51)), _(4, (152, 65), (153, 72), (166, 78)), _(4, (148, 28), (148, 19.6)), _(3.4, (168, 96), (168, 132)), _(3.6, (150, 98), (150, 106)),
    # down into the undercity
    _(5, (112, 170), (126, 170)), _(4, (152, 208), (152, 213)),
    # up the hill
    _(9, (0, 277.5), (0, 284)), _(4, (-60, 277.5), (-60, 284)), _(4, (60, 277.5), (60, 284)), _(8, (0, 290), (0, 302)), _(4, (-116, 299), (116, 299)), _(3.4, (-60, 290), (-60, 299)), _(3.4, (60, 290), (60, 299)), _(3, (-66, 299), (-66, 302)), _(3, (66, 299), (66, 302)), _(4, (-80, 314.4), (-10, 314.4)), _(4, (10, 314.4), (80, 314.4)),
    _(5, (-150, 277.5), (-150, 352)), _(5, (150, 277.5), (150, 352)), _(3, (-150, 334), (-126, 334)), _(3, (150, 334), (126, 334)), _(3.4, (-120, 334), (-100, 334), (-100, 299)), _(3.4, (120, 334), (100, 334), (100, 299)), _(3.4, (-14, 331), (-44, 340)), _(3.4, (14, 331), (44, 340)),
)
SQUARES = (((-160, 150, -132, 190), 'ket_middle'), ((-154, 52, -138, 68), 'ket_square'), ((135, 141, 169, 199), 'ket_middle'), ((-10, 308, 10, 318), 'ket_square'), ((-16, 324, 16, 336), 'ket_square'), ((-144, 246, -118, 258), 'ket_square'), ((132, 94, 142, 104), 'ket_middle'))

# ---------------------------------------------------------------- houses
row = lambda style, face, d, a, b, *gaps: dict(a=a, b=b, face=face, d=d, style=style, gaps=gaps)
_blocks = ((-178, -113), (-103, -41), (-31, -7), (7, 31), (41, 103), (113, 178))
ROWS = (
    row('arcade', 90, 8.6, (-117, 6), (-117, 118), (60, 5.7)), row('arcade', 90, 8.6, (-155.7, 9), (-155.7, 112), (60, 10.4)), row('arcade', -90, 8.6, (-136.3, 9), (-136.3, 112), (60, 10.4)),
    row('gears', 90, 8.6, (-117, 124), (-117, 211), (166, 3.6)), row('gears', 90, 8.6, (-166.6, 124), (-166.6, 209)), row('gears', -90, 8.6, (-126.6, 142), (-126.6, 209), (166, 3.6)),
    row('under', -90, 8.6, (117, 124), (117, 211), (170, 3.6)), row('under', 0, 8.5, (128, 203.7), (177, 203.7), (152, 2.6)), row('under', 180, 8.5, (128, 136.3), (177, 136.3), (168, 2.6)), row('under', -90, 8.5, (173.7, 146), (173.7, 198)), row('under', 90, 8.5, (130.3, 142), (130.3, 199), (170, 3.2)),
    *(row('heights', 0, 8.6, (a, 226), (b, 226)) for a, b in _blocks), *(row('heights', 180, 8.6, (a, 243), (b, 243)) for a, b in _blocks), *(row('heights', 0, 8.6, (a, 261), (b, 261)) for a, b in _blocks if (a, b) not in ((-31, -7), (7, 31))), row('heights', 0, 8.6, (-31, 261), (-9, 261)), row('heights', 0, 8.6, (9, 261), (31, 261)),
    row('stars', 0, 8.4, (-145, 283.2), (-63.6, 283.2)), row('stars', 0, 8.4, (-56.4, 283.2), (-6.4, 283.2)), row('stars', 0, 8.4, (6.4, 283.2), (56.4, 283.2)), row('stars', 0, 8.4, (63.6, 283.2), (145, 283.2)),
    row('stars', 90, 8.6, (-157.6, 284), (-157.6, 352)), row('stars', -90, 8.6, (157.6, 284), (157.6, 352)),
)
HOUSES = ((-168.6, 50.2, 13, 8.6, 180, 'arcade', 16), (-168.6, 69.8, 13, 8.6, 0, 'arcade', 10), (-126.6, 50.2, 9.8, 8.6, 180, 'arcade', 10))
PLACES = (
    dict(key='arcade', name='The Thousand Levels', kind='Arcade', at=(-136.3, 31.5), w=11, d=8.6, face=-90, style='arcade', n=10, look='shop', sign='stick', district='arcade'),
    dict(key='noodle', name='One Long Noodle', kind='Noodle bar', at=(-126.6, 69.8), w=9.8, d=8.6, face=0, style='arcade', n=10, look='glass', sign='bowl', district='arcade'),
    dict(key='capsule', name='The Soft Landing', kind='Capsule hotel', at=(-155.7, 88.5), w=11, d=8.6, face=90, style='arcade', n=16, look='wall', sign='bed', district='arcade'),
    dict(key='clockcore', name='The Clock Core', kind='Heartbeat of the city', at=(-146, 198), w=9, d=8.8, face=0, style=None, sign='gear', district='gears', board=(4.72, -0.30, (1.9, 3.7))),
    dict(key='clinic', name='Loose Screws', kind='Robot clinic', at=(-126.6, 156), w=10.6, d=8.6, face=-90, style='gears', n=10, look='glass', sign='robot', district='gears'),
    dict(key='lightworks', name='The Lightworks', kind='Light, made by hand', at=(-166.6, 130), w=11, d=8.6, face=90, style='gears', n=10, look='shop', sign='bulb', district='gears'),
    dict(key='glasslib', name='The Glass Library', kind='Please think lightly', at=(148, 13), w=15.6, d=11.4, face=180, style=None, sign='shelf', district='glow', board=(4.98, -0.16, (2.6, 3.6))),
    dict(key='musiclab', name='The Shell', kind='Music laboratory', at=(150, 110), w=4, d=-7.4, face=0, style=None, sign='note', district='glow', board=(3.5, 0.34, (1.8, 3.1))),
    dict(key='riddle', name='The House of Perhaps', kind='Riddles?', at=(173.7, 160), w=10.4, d=8.5, face=-90, style='under', n=10, look='wall', sign='riddle', district='under'),
    dict(key='lens', name='Iris Focal', kind='Lens grinder', at=(140, 203.7), w=10.4, d=8.5, face=0, style='under', n=10, look='shop', sign='lens', district='under'),
    dict(key='carto', name='You Are Here', kind='Maps and white spots', at=(-54, 261), w=11, d=8.6, face=0, style='heights', n=22, look='shop', sign='compass', district='heights'),
    dict(key='observatory', name='The Great Eye', kind='Observatory', at=(0, 346), w=5, d=19.6, face=0, style=None, sign='star', district='stars', board=(5.5, -1.06, (2.2, 4.6))),
)

# ---------------------------------------------------------------- great things: model, u, v, face, size, what is solid, where it shines
_cols = tuple((s * 4.7, 0, 0.34) for s in (-1, 1)); _v = ((0, 0, 7.2, 4.6),)
GREAT = (
    *(('pri_vault', -146, v, 0, 1.0, _cols, _v if i % 2 == 0 else ()) for i, v in enumerate((*range(14, 50, 5), *range(71, 107, 5)))), *(('pri_vault', u + (2.1 if u > -146 else 0), 60, 90, 1.0, _cols, _v if i % 2 == 0 else ()) for i, u in enumerate((*range(-137, -116, 5), *range(-175, -154, 5)))),
    ('pri_dome', -146, 60, 0, 1.0, tuple((6.6 * c, 6.6 * s, 0.44) for c, s in ((.924, .383), (.383, .924), (-.383, .924), (-.924, .383), (-.924, -.383), (-.383, -.924), (.383, -.924), (.924, -.383))), ((0, 0, 9.6, 6.5),)),
    ('pri_core', -146, 198, 0, 1.0, ((0, 0, 8.6, 8.6),), ((0, 0, 7.2, 4.0), (0, 0, 14.8, 4.0))), ('pri_library', 148, 13, 180, 1.0, ((0, 0, 15.6, 10.8),), ((-5, -6, 3.4, 3.4), (5, -6, 3.4, 3.4))),
    ('pri_shell', 150, 110, 0, 1.0, ((0, 5.2, 7.4, 2.2), (-4.9, -0.6, 1.4, 2.8), (4.9, -0.6, 1.4, 2.8), (-4.0, 2.2, 1.4, 3.2), (4.0, 2.2, 1.4, 3.2)), ((0, 0, 3.6, 4.6),)),
    ('pri_boiler', 152, 172, 0, 1.0, ((0, 0, 5.2),), ((0, -4.8, 3.6, 4.4), (-4.4, 1, 3.0, 3.0), (4.4, 1, 3.0, 3.0))), ('pri_observe', 0, 346, 0, 1.0, ((0, 0, 9.7),), ((0, -9.2, 4.2, 3.4), (0, 0, 13, 5.0))), ('pri_armil', -30, 344, 20, 1.0, ((0, 0, 1.75),), ((0, 0, 3.9, 3.2),)), ('pri_armil', -131, 252, 0, 0.9, ((0, 0, 1.75),), ((0, 0, 3.9, 3.0),)),
    ('pri_gearframe', -146, 125, 0, 1.0, (), ()), ('pri_dish', 33, 344, 200, 1.6, ((0, 0, 0.7),), ()), ('pri_dish', 72, 340, 160, 1.3, ((0, 0, 0.7),), ()), ('pri_dish', -74, 342, 210, 1.2, ((0, 0, 0.7),), ()),
)

# ---------------------------------------------------------------- small things: model, u, v, face, size, solid
_glow = tuple((nm, u, v, 50 * u, s, r) for nm, s, r, spots in (
    ('pri_glowtree', 1.0, 0.45, ((120, 50), (120.6, 72), (134, 42), (147, 36), (162, 42), (176, 48), (176, 70), (160, 86), (140, 106), (124, 104), (132, 22), (166, 22), (174, 88), (160, 72), (118, 24), (174, 108), (124, 84))),
    ('pri_glowcap', 1.2, 0.5, ((118.6, 56.4), (121.6, 64), (125, 55.6), (128, 65.6), (127, 82), (137, 102.4), (143, 39), (158, 32), (122, 40), (134.4, 48), (148, 74), (148.6, 84), (157, 104), (136, 109), (121, 92), (163, 34), (176, 60), (131, 14), (165, 12), (118, 80), (177, 98))),
    ('pri_fern', 1.1, None, ((123, 54), (133, 37), (150, 40.6), (156, 45), (164, 48), (160, 80), (156, 90), (126, 88), (133.4, 98), (144, 104), (156, 24), (138, 21), (167, 104), (118, 54), (118, 66), (173, 40)))) for u, v in spots)
THINGS = _glow + (
    # under the glass
    ('pri_noodles', -141.6, 78, -90, 1.0, 1.5), ('pri_cabinet', -141.4, 21, -90, 1.0, 0.6), ('pri_cabinet', -141.4, 22.6, -90, 1.0, 0.6), ('pri_cabinet', -141.4, 24.2, -90, 1.0, 0.6), ('pri_cabinet', -150.6, 36, 90, 1.0, 0.6), ('pri_cabinet', -150.6, 37.6, 90, 1.0, 0.6), ('pri_table', -142.6, 83, 0, 1.0, 0.5), ('pri_table', -164.6, 56.4, 0, 1.0, 0.5), ('pri_table', -131.4, 64.4, 0, 1.0, 0.5),
    ('pri_screen', -176.8, 60, 90, 1.2, 0.5), ('pri_screen', -146, 8.4, 180, 1.2, 0.5), ('pri_globes', -150.4, 98, 0, 1.0, 0.5), ('pri_globes', -141.8, 46, 0, 1.0, 0.5), ('pri_globes', -168, 63.6, 0, 1.0, 0.5), ('pri_globes', -124, 56.6, 0, 1.0, 0.5), ('pri_stall', -150.2, 27, 90, 0.9, 1.4), ('pri_cart', -120.4, 65.0, 0, 0.9, 0.8),
    # the yard of the gearworks
    ('pri_press', -153, 158, 20, 1.0, 1.3), ('pri_press', -138, 171, -70, 1.0, 1.3), ('pri_bots', -149.6, 186, 10, 1.0, 0.9), ('pri_bots', -135.4, 160, -50, 1.0, 0.9), ('pri_barrow', -143, 156, 40, 1.0, 0.9), ('pri_barrow', -154.4, 176, -30, 1.0, 0.9), ('pri_pipes', -134.4, 180.6, 90, 1.0, (0.7, 6.0)), ('pri_pipes', -134.4, 187, 90, 1.0, (0.7, 6.0)), ('pri_valve', -137.6, 191, 0, 1.0, 0.5), ('pri_valve', -156.4, 192, 30, 1.0, 0.5), ('pri_gearframe', -138, 206.4, 0, 0.9, 1.4), ('pri_globes', -141, 150.6, 0, 1.0, 0.5),
    # the undercity
    ('pri_pipes', 136.6, 157, 90, 1.0, (0.7, 6.0)), ('pri_pipes', 136.6, 190, 90, 1.0, (0.7, 6.0)), ('pri_pipes', 160, 142.6, 0, 1.0, (6.0, 0.7)), ('pri_pipes', 160.4, 198, 0, 1.0, (6.0, 0.7)), ('pri_valve', 145.4, 176.6, -60, 1.0, 0.5), ('pri_valve', 158.4, 178, 60, 1.0, 0.5), ('pri_noodles', 158, 189, 200, 1.0, 1.6), ('pri_table', 154, 187, 0, 1.0, 0.5), ('pri_table', 151, 189.4, 0, 1.0, 0.5), ('pri_globes', 147, 156, 0, 1.0, 0.5), ('pri_globes', 163, 178, 0, 1.0, 0.5), ('pri_barrow', 144, 149, 60, 1.0, 0.9), ('pri_bots', 167.4, 188, -90, 1.0, 0.9),
    # the heights
    ('pri_screen', -26, 256, 180, 1.1, 0.5), ('pri_screen', 74, 248.2, 0, 1.1, 0.5), ('pri_globes', -84, 256, 0, 1.0, 0.5), ('pri_globes', 126, 248, 0, 1.0, 0.5), ('pri_table', 18, 256.0, 0, 1.0, 0.5), ('pri_table', 21.6, 256.2, 0, 1.0, 0.5), ('pri_crystal', -120, 249, 0, 1.0, 0.7), ('pri_crystal', -142, 255.6, 30, 1.0, 0.7), ('pri_stall', 96, 256.4, 0, 0.9, 1.4),
    # the hill
    ('pri_scope', -13, 326.4, 30, 1.0, 0.5), ('pri_scope', 13, 326.4, -40, 1.0, 0.5), ('pri_scope', -26, 311, 60, 1.0, 0.5), ('pri_scope', 28, 311, -20, 1.0, 0.5), ('pri_scope', -72, 311, 120, 1.0, 0.5), ('pri_scope', 74, 311, 200, 1.0, 0.5), ('pri_glowcap', -20, 335, 0, 1.2, 0.5), ('pri_glowcap', 22, 336, 80, 1.2, 0.5), ('pri_fern', -10, 305, 0, 1.0, None), ('pri_fern', 10, 305, 60, 1.0, None),
    *(('pri_glowtree', u, v, 40 * u, 0.95, 0.45) for u, v in ((-40, 304), (40, 304), (-90, 305), (92, 306), (-62, 326), (62, 326), (-110, 345), (110, 346), (-40, 330), (40, 330))),
)

# ---------------------------------------------------------------- lamps and benches: u, v, face
LAMPS = (
    *((s * 112.6, v, -90 * s) for s in (-1, 1) for v in range(14, 212, 22) if min(abs(v - q) for q in (60, 166, 170)) > 6), *((u, 221.4, 0) for u in range(-170, 178, 26) if min(abs(u - q) for q in (-108, -36, 0, 36, 108)) > 7), *((u, 247.4, 0) for u in range(-164, 178, 24) if min(abs(u - q) for q in (-108, -36, 0, 36, 108, -131, 74)) > 8), *((u, 256.6, 180) for u in range(-152, 178, 24) if min(abs(u - q) for q in (-108, -36, 0, 36, 108, -54, -131, 20)) > 8),
    *((u, 270.2, 0) for u in range(-160, 178, 32) if min(abs(u - q) for q in (-108, -36, 0, 36, 108)) > 6), (-151.4, 120, 90), (-140.6, 116, -90), (-132.8, 152, -90), (-151, 189, 90), (-132.6, 172.4, -90), (-150.6, 139, 90),
    (122, 57, 0), (127.4, 78, 90), (138, 100.6, 0), (157, 100.2, 0), (168.6, 88, -90), (173.6, 52, -90), (165, 31, 0), (134, 26.4, 180), (121.4, 38, 90), (144, 43, 180), (155, 68, -90), (170.4, 118, -90), (152.6, 23, -90),
    (136.4, 145, 90), (136.4, 177, 90), (149, 197.6, 0), (167.4, 172, -90), (165, 146, -90), (142, 163, 90),
    (-6, 293, 90), (6, 293, -90), (-6.6, 309, 90), (6.6, 309, -90), (-15, 334, 90), (15, 334, -90), (-86, 296.4, 180), (-30, 301.6, 0), (30, 296.4, 180), (86, 301.6, 0), (-46, 317, 0), (46, 317, 0), (-146.6, 300, -90), (-146.6, 324, -90), (-146.6, 346, -90), (146.6, 300, 90), (146.6, 324, 90), (146.6, 346, 90), (-97.6, 320, -90), (97.6, 320, 90),
)
SEATS = ((-150.2, 44, 90), (-150.2, 82, 90), (-141.8, 100, -90), (-160, 56.4, 180), (-141, 192, 0), (132.6, 80, -90), (133.8, 57, 90), (150, 43.4, 180), (156, 32, 180), (170, 100, 180), (174, 62, -90), (155, 76, 180), (136.4, 150, 90), (165.6, 193, -90), (-66, 247.6, 0), (52, 256.4, 180), (-126, 247, 0), (-13.6, 311, 90), (13.6, 311, -90), (-13, 333, 90), (13, 329, -90), (-34, 296.6, 180), (52, 301.6, 0), (-147, 312, -90), (147, 312, 90))
GROVES = (dict(box=(106, 4, 178, 128), n=22, gap=7, h=(5, 8), model='pri_glowtree'), dict(box=(-118, 292, 118, 358), n=20, gap=9, h=(4.5, 7), model='pri_glowtree'), dict(box=(-178, 4, -160, 46), n=5, gap=9, h=(5, 7)), dict(box=(-178, 76, -160, 120), n=5, gap=9, h=(5, 7)), dict(box=(-146, 288, -122, 358), n=6, gap=9, h=(5, 7)), dict(box=(122, 288, 146, 358), n=6, gap=9, h=(5, 7)), dict(box=(-178, 230, 178, 239), n=8, gap=14, h=(4, 6)))
SHRUBS = (((106, 4, 178, 128), 44, (('pri_fern', 1.0), ('pri_glowcap', 0.8, 0.4), ('pri_fern', 1.3), ('pri_crystal', 0.6, 0.5))), ((-118, 292, 118, 358), 30, (('pri_fern', 0.9), ('pri_crystal', 0.7, 0.5), ('pri_glowcap', 0.8, 0.4))))
ROPES = (
    ((112.8, 46, 4.8), (124, 44, 4.8), 0.6, 12, False, True), ((126, 100, 4.6), (142, 106, 4.6), 0.8, 16, False, True), ((158, 106, 4.6), (174, 98, 4.6), 0.8, 16, False, True), ((136.4, 163, 5.4), (147, 160, 5.4), 0.8, 12, False, True), ((136.4, 184, 5.4), (168, 184, 5.4), 1.4, 30, False, True), ((136.4, 147, 5.4), (168, 154, 5.4), 1.4, 30, False, True),
    ((-158, 172, 6.4), (-132.4, 172, 6.4), 1.2, 26, False, True), ((-15, 325, 4.8), (15, 325, 4.8), 1.0, 26, False, True), *(((u - 3.4, 256.2, 5.0), (u + 3.4, 256.2, 5.0), 0.4, 8, False, True) for u in (-108, -36, 36, 108)),
)

# where the tests look at the city, and at what happens now and then: u, v, heading(, pitch)
VIEWS = dict(plaza=(0, 60, 0, 8), arcade=(-118, 60, 90, 6), dome=(-146, 46, 0, 12), arcade2=(-146, 104, 180, 6), gears=(-146, 146, 0, 12), gears2=(-141, 186, 140, 4), garden=(116, 60, -90, 3), garden2=(152, 47, 0, 2), garden3=(148, 34, 180, 4), shell=(150, 92, 0, 5), under=(127, 170, -90, -8), under2=(152, 193, 180, 6), under3=(140, 145, -30, 6),
             heights=(-36, 226, 0, 10), heights2=(-100, 252, -90, 8), heights3=(0, 258, 0, 6), hill=(0, 280, 0, 10), hill2=(0, 325, 180, -3), hill3=(-20, 330, -30, 8))
SIGHTS = dict(parade=(5, 170, 0), shower=(0, 252, 60), stars=(0, 312, 0), bell=(-146, 168, 0))
