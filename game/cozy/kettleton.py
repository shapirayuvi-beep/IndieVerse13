"""Kettleton as a full city (stage C2 of the living cities): what stands where, who lives there and what they say. Data only; bigtown.py builds it,
townrooms.py makes the insides of the places, townsfolk.py brings the people to life.

Coordinates: u to the right, v from the city's gate, in metres. The old town is u -104..104, v 0..213 and stays exactly as it was; the rest grows round it.
A face is the way a front looks: 0 to -v, 90 to +u, 180 to +v, -90 to -u."""

from .kettlefolk import CALLS, CHILDREN, EVENTS, EVERY, MORE, PEOPLE, SCENES, THREADS, WALKS          # noqa: F401  (part of the plan)

SIZE = (-180.0, 0.0, 180.0, 360.0)

# name, box, the words shown when you walk in, its sounds
DISTRICTS = (
    dict(key='square', name='Teapot Square', box=(-104, 0, 104, 213), line='The old heart of Kettleton', at=(0, 74)),
    dict(key='garden', name='The Garden Quarter', box=(-180, 0, -104, 120), line='Greenhouses, beehives and jam', at=(-116, 22), h=60),
    dict(key='bakers', name="Bakers' Lane", box=(-180, 120, -104, 213), line='Follow your nose', at=(-114, 127), h=70),
    dict(key='craft', name='The Craft Yards', box=(104, 0, 180, 120), line='Clay, wool and sawdust', at=(114, 36), h=-90),
    dict(key='halt', name='The Railway Halt', box=(104, 120, 180, 213), line='Mind the little tram', at=(114, 160), h=-90),
    dict(key='river', name='The River Walk', box=(-180, 213, 180, 287), line='Boats below, music above', at=(-14, 252), h=0),
    dict(key='steps', name="Booksellers' Steps", box=(-180, 287, 180, 360), line='Every stair has a story', at=(0, 290), h=0),
)

# level ground: (v from, v to, height); between them the walls, and the stairs that lead from one to the next
LEVELS = ((0, 257, 0.0), (257, 264.2, -2.4), (264.2, 276, -4.2), (276, 300, 0.0), (300, 324, 2.4), (324, 344, 4.8), (344, 360, 7.2))
WATER = (264.2, 276.0, -2.85)
# stairs: middle u, width, v at the foot, v at the top (always 6 m long and 2.4 m high)
STAIRS = tuple((u, w, a, a + 6) for a in (294, 318, 338) for u, w in ((0, 9), (-62, 3), (62, 3))) + tuple((u, 3, 257, 251) for u in (-100, -22, 58, 140))
BRIDGES = (-172, -72, 0, 108, 172)          # they start at v 256 and are 24 m long

# streets: points, width, paving
STREETS = (
    dict(p=((-108, 5), (-108, 213)), w=8), dict(p=((108, 5), (108, 213)), w=8), dict(p=((-108, 221), (-108, 249)), w=8), dict(p=((108, 221), (108, 256)), w=8),
    dict(p=((-178, 217), (178, 217)), w=8), dict(p=((-178, 283.5), (178, 283.5)), w=7),
    *(dict(p=((u, 221), (u, 249)), w=12 if u == 0 else 8) for u in (-72, -36, 0, 36, 72)),
    dict(p=((-112, 20), (-124, 22), (-136, 30), (-142, 44), (-141, 58), (-136, 72), (-127, 82), (-112, 88)), w=4.4, lane=True),                # the garden path
    dict(p=((-141, 40), (-150, 39.5), (-160, 40)), w=4, lane=True), dict(p=((-136, 74), (-146, 84), (-158, 90), (-168, 92)), w=3.6, lane=True),
    dict(p=((-112, 126), (-124, 128), (-136, 133.5), (-145, 142), (-151, 153), (-153, 165), (-152, 177), (-147, 189), (-138, 199), (-127, 206), (-118, 210), (-114, 214)), w=6, lane=True),          # Bakers' Lane
    dict(p=((-151, 171), (-138, 172)), w=4, lane=True), dict(p=((-119, 172), (-112, 172)), w=6, lane=True),
    dict(p=((112, 36), (127, 36)), w=6, lane=True), dict(p=((139, 47), (141, 58), (146, 70)), w=5, lane=True), dict(p=((131, 90), (112, 90)), w=6, lane=True),
    dict(p=((156, 160), (176, 160)), w=6, lane=True), dict(p=((136, 184), (136, 213)), w=6, lane=True), dict(p=((140, 100), (140, 136)), w=5, lane=True),
)
# paved squares: box, height, the stone
SQUARES = (((-104, 249, 104, 257), 0, 'ket_square'), ((-180, 249, -112, 257), 0, 'ket_square'), ((112, 249, 180, 257), 0, 'ket_square'), ((-180, 257, 180, 264.2), -2.4, 'ket_middle'), ((-180, 276, 180, 280), 0, 'ket_square'),
           ((-138, 160, -118, 184), 0, 'ket_middle'), ((126, 24, 152, 48), 0, 'ket_middle'), ((123, 74, 131, 82), 0, 'ket_middle'), ((131, 70, 161, 98), 0, 'ket_middle'), ((112, 136, 156, 184), 0, 'ket_square'),
           ((-180, 300, 180, 306), 2.4, 'ket_middle'), ((-180, 324, 180, 330), 4.8, 'ket_middle'), ((-40, 344, 40, 360), 7.2, 'ket_square'), ((-180, 344, -40, 348), 7.2, 'ket_middle'), ((40, 344, 180, 348), 7.2, 'ket_middle'),
           ((-7, 287, 7, 294), 0, 'ket_square'), ((-65, 287, -59, 294), 0, 'ket_square'), ((59, 287, 65, 294), 0, 'ket_square'), ((-7, 306, 7, 318), 2.4, 'ket_square'), ((-65, 306, -59, 318), 2.4, 'ket_square'), ((59, 306, 65, 318), 2.4, 'ket_square'),
           ((-7, 330, 7, 338), 4.8, 'ket_square'), ((-65, 330, -59, 338), 4.8, 'ket_square'), ((59, 330, 65, 338), 4.8, 'ket_square'))

# rows of houses along a line: from, to, face, depth, style, and gaps (middle u or v, half width) left open
ROWS = (
    # the river walk, two streets of it
    *(dict(a=(a, 226.4), b=(b, 226.4), face=0, d=9.0, style='river') for a, b in ((-178, -113), (-103.5, -76.5), (-67.5, -40.5), (-31.5, -6.8), (6.8, 31.5), (40.5, 67.5), (76.5, 103.5), (112.5, 178))),
    *(dict(a=(a, 243.6), b=(b, 243.6), face=180, d=9.0, style='river', gaps=g) for a, b, g in ((-178, -113, ((-150, 5),)), (-103.5, -76.5, ()), (-67.5, -40.5, ()), (-31.5, -6.8, ()), (6.8, 31.5, ()), (40.5, 67.5, ()), (76.5, 103.5, ()), (112.5, 178, ((150, 5),)))),
    # booksellers' steps
    dict(a=(-168, 292.6), b=(168, 292.6), face=0, d=8.4, style='steps', gaps=((0, 8), (-62, 3.6), (62, 3.6), (-118, 5), (118, 5), (-31, 1.6), (31, 1.6))),
    dict(a=(-128, 312), b=(128, 312), face=0, d=8.4, style='steps', gaps=((0, 8), (-62, 3.6), (62, 3.6), (-94, 5), (94, 5), (-36, 1.6), (36, 1.6))),
    dict(a=(-100, 335), b=(100, 335), face=0, d=7.8, style='steps', gaps=((0, 8), (-62, 3.6), (62, 3.6), (-31, 1.6), (31, 1.6))),
    # the east side of the halt, and the two ends of its square
    dict(a=(113, 128.5), b=(133, 128.5), face=180, d=8.4, style='halt'), dict(a=(147, 128.5), b=(160, 128.5), face=180, d=8.4, style='halt'), dict(a=(166, 135), b=(166, 155), face=-90, d=8.6, style='halt'), dict(a=(140, 191), b=(178, 191), face=0, d=8.6, style='halt'),
    dict(a=(113, 206.6), b=(131.5, 206.6), face=180, d=8.4, style='halt'), dict(a=(140.5, 206.6), b=(178, 206.6), face=180, d=8.4, style='halt'),
    # the craft yards
    dict(a=(117, 6), b=(117, 31), face=-90, d=8.6, style='craft'), dict(a=(117, 41), b=(117, 72), face=-90, d=8.6, style='craft'), dict(a=(117, 95), b=(117, 122), face=-90, d=8.6, style='craft'),
    dict(a=(126, 18), b=(152, 18), face=180, d=9, style='craft'), dict(a=(157, 24), b=(157, 48), face=-90, d=9, style='craft'), dict(a=(147, 54), b=(166, 54), face=0, d=8.4, style='craft'), dict(a=(145, 106), b=(176, 106), face=0, d=8.6, style='craft'),
    # the outer side of the tram street in the garden quarter and by the bakers
    dict(a=(-117, 96), b=(-117, 121), face=90, d=8.4, style='garden'), dict(a=(-117, 34), b=(-117, 40), face=90, d=7, style='garden'), dict(a=(-117, 132), b=(-117, 167), face=90, d=8.6, style='bakers'), dict(a=(-117, 177), b=(-117, 203), face=90, d=8.6, style='bakers'),
)
# houses by themselves: middle u, v, width, depth, face, style, floors above the ground floor
HOUSES = (
    (-128, 11, 9, 8, 170, 'garden', 0), (-146, 13, 9, 7.6, 140, 'garden', 0), (-171, 78, 8.6, 8, 90, 'garden', 0), (-150, 101, 9.4, 8, 20, 'garden', 0), (-170, 104, 8.6, 8, 10, 'garden', 0), (-121, 74, 8, 7.4, 125, 'garden', 0),
    # the outer side of Bakers' Lane, every house turned with the bend, and the inner side
    (-127, 121.4, 9.4, 8.6, 166, 'bakers', 1), (-139.5, 126.4, 9.2, 8.6, 148, 'bakers', 2), (-150.6, 135.6, 9.4, 8.6, 132, 'bakers', 1), (-158.6, 147.4, 9.2, 8.6, 112, 'bakers', 2), (-161.6, 159.4, 9, 8.6, 96, 'bakers', 1),
    (-158, 193.4, 9.4, 8.6, 60, 'bakers', 2), (-148.6, 204.4, 9.2, 8.6, 42, 'bakers', 1),
    (-131, 143.6, 9, 8.4, -32, 'bakers', 1), (-140.4, 153.6, 8.6, 8, -68, 'bakers', 2), (-139.4, 189.6, 8.4, 8, -125, 'bakers', 1), (-130.6, 196.4, 8.6, 7.6, -148, 'bakers', 2),
    (167, 78, 9.4, 8.6, -90, 'craft', 1), (167, 90, 9.4, 8.6, -90, 'craft', 0),
    (-30, 353, 9, 8, 0, 'steps', 2), (30, 353, 9, 8, 0, 'steps', 1), (-52, 354.4, 8.8, 7.6, 0, 'steps', 2), (52, 354.4, 8.8, 7.6, 0, 'steps', 2),
)
# the places you can walk into. at: middle of the house, w, d, face; what kind of house it is and the sign that swings over its door
PLACES = (
    dict(key='bakery', name='The Golden Crust', kind='Bakery', at=(-161.4, 172), w=10.4, d=9, face=88, style='bakers', n=1, look='bakery', sign='bread', district='bakers'),
    dict(key='books', name='Page and Pillow', kind='Book cafe', at=(-15.4, 335), w=10.6, d=7.8, face=0, style='steps', n=2, look='merchant', sign='book', district='steps'),
    dict(key='flowers', name='The Glass Garden', kind='Flower house', at=(-160, 58.5), w=11, d=28, face=0, style=None, sign='flower', district='garden'),
    dict(key='knit', name='Loop and Purl', kind='Knitting shop', at=(133, 54), w=10.2, d=8.6, face=0, style='craft', n=1, look='row', sign='yarn', district='craft'),
    dict(key='toys', name='The Tin Whistle', kind='Toy maker', at=(117, 78.2), w=10, d=9, face=-90, style='craft', n=1, look='bakery', sign='horse', district='craft'),
    dict(key='post', name='Halt Post Office', kind='Post office', at=(122.4, 191), w=11, d=8.8, face=0, style='halt', n=1, look='merchant', sign='letter', district='halt'),
    dict(key='cats', name='Nine Cushions', kind='Cat cafe', at=(24.6, 243.6), w=11, d=9, face=180, style='river', n=1, look='bakery', sign='cat', district='river'),
    dict(key='music', name='Reed and String', kind='Music shop', at=(-25, 243.6), w=10.4, d=9, face=180, style='river', n=1, look='row', sign='note', district='river'),
    dict(key='pottery', name='The Warm Wheel', kind="Potter's studio", at=(150, 106), w=11, d=8.6, face=0, style='craft', n=0, look='long', sign='pot', district='craft'),
    dict(key='jam', name='Bramble Kitchen', kind='Jam kitchen', at=(-131, 96), w=10, d=8.6, face=0, style='garden', n=0, look='long', sign='jam', district='garden'),
    dict(key='cinema', name='The Little Moon', kind='Cinema', at=(166, 172), w=12, d=11, face=-90, style='halt', n=1, look='row', sign='film', district='halt'),
)

# single things: model, u, v, face, size (z is the ground there)
LANDMARKS = (('ket_oven', -128, 173, 90, 1.0), ('ket_kiln', 153.5, 93.5, -20, 1.0), ('ket_kiln', 136.5, 76, 150, .82), ('ket_clock', 145, 160, -90, 1.1), ('ket_library', 0, 353.4, 0, 1.0), ('ket_passage', -147.6, 146.4, 32, 1.0), ('ket_passage', -116.6, 172, 90, 1.0),
             ('ket_passage', 117, 90, 90, 1.0), ('ket_passage', 117, 36, 90, 1.0))
GLASS = dict(u=-160, v0=46.0, n=8, s=3.1)          # the great greenhouse: its bays run along v
POND = (-125, 52, 8.5)
RIDE = dict(model='ket_tram', p=((108, 14), (108, 211), (102, 217), (-102, 217), (-108, 211), (-108, 14)), stops=(('Craft Yards', 0.10), ('Railway Halt', 0.27), ('Avenue End', 0.50), ("Bakers' Lane", 0.73), ('Garden Gate', 0.95)),
            on='Ride on the roof of the little tram', off='Get off the tram', hello='You sit on the roof bench. Look round as you like, press E to get off.', bye='Digby lifts his cap. Mind the step!')
MOORED = (('ket_punt', -58, 266.2, 8, 0), ('ket_punt', 22, 266.0, -6, 0), ('ket_punt', 88, 274.4, 176, 0), ('ket_boat', 146, 273, 3, 0), ('ket_punt', -140, 266.2, 4, 0))
BOATS = (dict(model='ket_punt', v=270.4, z=-3.02, ends=(-168, 168), speed=1.1, crew=((('traveller', 'otter'), -0.6, 0, 0.18, 90, 'rod', 'hold', 900),)), dict(model='ket_boat', v=270.0, z=-3.2, ends=(-168, 168), speed=3.4, always=False))
BEASTS = (('pigeon', -132.5, 169, 2.4, 6), ('pigeon', 128, 158, 2.6, 5), ('rabbit', -150, 30, 5, 3), ('cat', 60, 253, 3, 2), ('cat', -20, 288, 3, 1), ('pigeon', 2, 352, 3, 4))
PARADE = dict(p=((5.2, 206), (5.2, 112)), band=tuple((fig, ('lute', 'horn', None, 'crook')[i % 4], 0.7 if i in (7, 8) else 1.0) for i, fig in enumerate((('maker', 'frog'), ('critter', 'fox'), ('maker', 'cat'), ('traveller', 'badger'), ('maker', 'pig'), ('critter', 'rabbit'),
    ('maker', 'goose'), ('critter', 'mouse'), ('maker', 'squirrel'), ('traveller', 'ram'), ('maker', 'hog'), ('critter', 'bear')))))

# where the tests look at the town, and at what happens now and then: u, v, heading(, pitch)
VIEWS = dict(avenue=(0, 40, 0, 3), garden=(-114, 24, 60, 3), garden2=(-150, 84, 200, 3), bakers=(-122, 128, 50, 4), bakers2=(-126, 168, 90, 2), craft=(112, 36, -90, 3), craft2=(142, 40, 40, 2), halt=(113, 142, -60, 4), halt2=(134, 200, 170, 3), river=(0, 246, 40, 0), quay=(-128, 259.6, 100, 2), bridge=(0, 268, -90, 2),
             river2=(40, 250, -90, 2), steps=(0, 292, 0, 8), steps2=(-60, 303, 90, 3), terrace=(-8, 350, 180, -4))
SIGHTS = dict(parade=(1.5, 172, 0), shower=(0, 150, 0), boat=(-108, 256.2, 10), bell=(128, 150, 0))
