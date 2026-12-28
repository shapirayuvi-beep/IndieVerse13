# R9, first part: Kettleton (one city of six)

2026-12-26. New look: `PLAY-NEW-LOOK.bat` (`COZY_ART=1`). Way in: Kettle, the tea house, the stone gate at its back.
`before_after.png`: left old, right new, same places. All pictures: `before/`, `after/` (`pairs/`, `low/`, `grey/` = without colour images, `simple/` and `game/` = tours in the full game, `exe/` = tour in the Windows program).

## Built
A kit in Blender (75 models): half-timbered walls, brick and stone ground floors, shop fronts with bow windows, doors, roofs, dormers, chimneys, flower boxes, signs, awnings, fences, hedges, kerbs, cobbles, bridges, town wall, towers and gate.
Seven kinds of house and a corner tower, 76 houses. Teapot Fountain; own set pieces for the four shrines (books, rose arches, mill stones and sails, toy carts), windmill, bandstand, tea garden, market, rill of water, string lights and flags, hills outside the wall. The modern dashed road line and zebra crossings are gone here.
The other five cities are untouched.

## Checked
- Full tour in the game on High with its games (Delivery Dash started, Runaway Teapot started, Tea Round played to its result card): no errors. The same tour with the simple look and inside the Windows program (real log read): no errors.
- Old and new city have the same walls, doors, lamps, things to use, posters and rings (`tests/integration/cities/test_same_city.py`); the halls too (`test_same_play.py`, 7 rooms). Unit tests: 101 in six folders pass.
- Low quality: pictures looked at. One missing model gives the whole city in its old look.
- Walking the avenue: building detail near the player takes 5 ms a frame at most on High, 10 on Low, and nothing is missing from sight. A jump by the map stops the picture for about 0.4 s.
- The real save file is unchanged.
- NOT run: the ring course and the hidden teapot played to the end, another PC.

## Speed (median ms for one picture over six views, 1280x720, drawing alone; one pair, old and new right after each other)
| Quality | Old | New | New, worst view |
|---|---|---|---|
| High | 6.1 | 11.1 | 14.7 |
| Low | 6.2 | 10.3 | 11.8 |

**The 10% rule is missed: the new city takes about 65 to 80% longer.** It is still about 90 pictures a second in this test. Other programs were running; an earlier pair in the same hour came out about twice as slow on Low and was thrown away as disturbed (old 13.2, new 18.4; High old 6.7, new 21.1).
Meshes drawn at the gate: about 200 on High, 184 on Low, 120 in the old city, so "not more draw calls than today" is missed too.

- City built in 6 to 8 s while you are in the hall, one busy run 19 s.
- Reaching the hall from a cold start: new 25.3 and 24.2 s, old 24.5 and 23.7 s.
- Pictures in memory in the city: 143 MB. City files: about 11 MB. Zip: 287.1 MB (limit 300), 297.1 in R8.
- Windows program: `IndieVerse.exe` md5 `15faa3111f912a26d1f1e0d5f687b99e`.

## Still weak
- Side and back walls are flat pictures beyond about 12 m, on Low always.
- A thin seam runs along the middle of the streets.
- Clouds are still blocky (planned for R10).
- From high above, the town looks hazy and brown.
- Room in the zip: about 13 MB for five more cities at about 11 MB each. They must share pieces, or older pictures must shrink again.
