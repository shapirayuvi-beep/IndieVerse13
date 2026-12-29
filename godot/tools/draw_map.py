"""First sketch of the G0 map:  py -3.13 godot/tools/draw_map.py  writes data/maps/corner.txt. After that the text file itself is the map and is edited by hand.

One letter is one square metre, north is up:  ~ water   . grass   , path   s sand   ^ high grass (2 m up)   1 2 3 4 slope from low to high   = bridge
"""
import math
from pathlib import Path

N = 48; g = [['~'] * N for _ in range(N)]
blob = lambda x, z, cx, cz, rx, rz: math.hypot((x - cx) / rx, (z - cz) / rz)
def line(pts, w, c, over):
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        for z in range(N):
            for x in range(N):
                px, pz = x + .5, z + .5; dx, dz = bx - ax, bz - az; t = max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz)))
                if math.hypot(px - ax - t * dx, pz - az - t * dz) < w and g[z][x] in over: g[z][x] = c
for z in range(N):
    for x in range(N):
        px, pz = x + .5, z + .5; a = math.atan2(pz - 24, px - 24); r = math.hypot(px - 24, (pz - 24) * 1.02); edge = 20.6 + 1.5 * math.sin(3 * a + 1) + 1.0 * math.sin(5 * a + 2.2)
        if r < edge: g[z][x] = '.'
        if r < edge and r > edge - 3.4 and pz > 31 and px < 33: g[z][x] = 's'
        if r < edge - 1.6 and min(blob(px, pz, 15, 9.5, 9.5, 5.6), blob(px, pz, 26, 8, 7, 4.6), blob(px, pz, 22.5, 11.2, 9.0, 5.5)) < 1: g[z][x] = '^'
for z in range(N):
    for x in range(N):
        px, pz = x + .5, z + .5
        if min(blob(px, pz, 34, 22, 5.2, 4.1), blob(px, pz, 37, 19.5, 3.2, 3)) < 1: g[z][x] = '~'
line([(35, 25), (37, 30), (35.5, 36), (38, 46)], 1.55, '~', '.s,')
line([(16, 28), (17, 30.5), (23, 31)], 1.0, ',', '.s'); line([(23, 31), (30, 32), (40.5, 32.5)], 1.0, ',', '.s'); line([(23, 31), (24.5, 25), (23, 18)], 1.0, ',', '.s'); line([(23, 31), (22, 38), (24, 42)], 1.0, ',', '.')
line([(17, 30.5), (10.5, 32)], 1.0, ',', '.s')
for i, z in enumerate(range(16, 12, -1)):
    for x in (22, 23): g[z][x] = '1234'[i]
for z in (17,):
    for x in (22, 23): g[z][x] = ','
for z in range(N):
    for x in range(33, 41):
        if g[z][x] == '~' and 31.4 < z + .5 < 33.6: g[z][x] = '='
(Path(__file__).resolve().parent.parent / 'data/maps/corner.txt').write_text('\n'.join(''.join(r) for r in g) + '\n', encoding='utf8')
print('\n'.join(''.join(r) for r in g))

# ---- what stands on it: model, x, z, turn in degrees, size, height above the ground, how wide it stands in the way (metres, 0 = one can walk through)
import json
import random
R = random.Random(5); T = []
put = lambda m, x, z, turn=0, s=1.0, y=0.0, r=0.0: T.append([m, x, z, turn, s, y, r])
put('pad', 9.0, 31.4, 20, .62); put('ship', 9.0, 31.4, 205, .62, 1.5, 1.75)
put('campfire', 23, 28.2, 0, .9, 0, .75); put('lamp', 14.2, 29.4, 90, .62, 0, .14); put('lamp', 31.6, 33.7, 180, .62, 0, .14); put('lamp', 21.3, 18.2, 90, .62, 0, .14)
put('barrel', 19.7, 26.9, 0, .8, 0, .3); put('crate', 12.3, 27.6, 25, .8, 0, .34); put('apples', 12.2, 28.5, -10, .8, 0, .3); put('logs', 20.0, 23.0, 80, .9, 0, .6)
put('signpost', 21.5, 32.6, 20, .8, 0, .16); put('arrow_fire', 21.5, 32.6, 62, .8, 2.02); put('arrow_cabin', 21.5, 32.6, 140, .8, 1.72); put('arrow_tree', 21.5, 32.6, 100, .8, 1.42); put('bench', 38.6, 28.9, 250, .72, 0, .5); put('punt', 30.6, 25.0, 60, .85, -.33); put('pumpkin', 18.9, 28.1, 0, .6, 0, .24); put('pumpkin', 19.4, 28.5, 90, .45, 0, .2)
for x, z, s in [(8.4, 21, 1.1), (11.2, 19.0, 1.0), (7.2, 25.2, .95), (13.6, 20.2, .9), (17.5, 19.2, 1.0), (27.6, 20.0, .95), (28.6, 16.4, 1.1), (32.0, 13.6, 1.0), (36.0, 14.0, 1.05), (39.6, 17.2, .95), (42.0, 22.2, 1.05), (41.5, 26.5, 1.0), (42.6, 30.0, .9), (39.8, 35.0, 1.0),
                (27.8, 28.6, .9), (28.5, 36.0, 1.05), (31.5, 37.4, .95), (18.0, 35.0, 1.05), (14.2, 37.2, .95), (26.2, 37.2, .85), (12.8, 34.6, .9), (11.6, 10.4, 1.05), (13.2, 7.6, 1.0), (16.6, 9.9, .95), (19.2, 6.4, 1.05), (27.2, 9.2, 1.0), (29.6, 7.6, .95), (24.6, 5.6, .9), (18.4, 11.6, .85), (7.2, 17.4, 1.0)]:
    put('tree_' + R.choice('aabbc'), x, z, R.randrange(360), round(s * R.uniform(.92, 1.08), 2), 0, .34)
for x, z in [(12.4, 22.6), (19.6, 24.7), (12.5, 25.5), (24.8, 22.0), (25.6, 34.0), (20.0, 38.0), (30.2, 30.3), (32.6, 30.6), (40.6, 24.2), (28.2, 24.6), (20.6, 20.0), (9.6, 23.4), (16.0, 33.6), (33.0, 35.4), (22.0, 8.8), (15.0, 12.0), (37.8, 15.4)]:
    put('bush_' + R.choice('ab'), x, z, R.randrange(360), round(R.uniform(.8, 1.1), 2), 0, .42)
for m, x, z, s in [('rock_b', 19.0, 16.4, .8), ('rock_c', 25.4, 16.9, .85), ('rock_d', 12.6, 15.4, .8), ('crag', 9.6, 14.6, .62), ('rock_c', 30.9, 11.8, .8), ('rock_b', 40.8, 20.0, .7), ('rock_d', 28.8, 26.8, .5), ('rock_b', 32.0, 40.0, .75), ('rock_d', 8.2, 37.4, .6), ('crag', 27.6, 13.6, .55), ('rock_c', 38.7, 31.0, .45), ('rock_d', 33.0, 29.8, .45)]:
    put(m, x, z, R.randrange(360), s, 0, round(1.05 * s, 2))
for x, z in [(18.0, 39.6), (26.4, 40.2), (12.6, 39.6), (7.4, 34.0), (24.8, 27.0), (36.9, 34.9)]: put('pebbles', x, z, R.randrange(360), .7)
for x, z in [(29.7, 19.0), (30.2, 23.4), (37.5, 24.9), (39.0, 21.2), (33.7, 34.8), (37.3, 36.4), (35.5, 26.2), (31.3, 17.6)]: put('reeds', x, z, R.randrange(360), round(R.uniform(.8, 1.05), 2), -.2)
for x, z in [(18.6, 17.3), (13.8, 16.4), (26.6, 17.4), (8.0, 16.2), (29.2, 14.4), (17.2, 35.9), (28.0, 35.0), (9.4, 20.3), (12.4, 18.2), (41.2, 23.4), (25.8, 6.8), (14.4, 8.6)]: put('fern', x, z, R.randrange(360), .7)
for x, z in [(17.2, 20.0), (28.4, 29.4), (11.0, 9.6), (39.0, 34.4), (31.0, 14.6)]: put('toadstools', x, z, R.randrange(360), .7)
for i in range(3): put('boards', 35.0 + i * 1.0 - .2, 32.5, 90, .92, .06)
(Path(__file__).resolve().parent.parent / 'data/maps/corner.json').write_text('[\n' + ',\n'.join(json.dumps(t) for t in T) + '\n]\n', encoding='utf8')
