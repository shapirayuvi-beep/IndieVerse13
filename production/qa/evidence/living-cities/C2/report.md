# C2: Kettleton as a full city (2026-12-28)

Decision: `docs/architecture/adr-0005-a-grown-city.md`. Pictures: `before-after.png`, `inside.png`, `districts.png`, `people/`, `places/`, `built-game/`.

| Check | Result |
|---|---|
| Size | 360 x 360 m, 7 districts, the old centre where it was |
| Counted by the game | 313 residents, 39 with a name, 15 looks, 11 new places + the tea house, 6 stories |
| Every place entered and left by every way (real game) | 11 of 11, 0 wrong |
| Every named person says every line | yes, 0 missing |
| Walkable map (`check_town`) | 178,119 spots, 0 wrong |
| Unit tests | 24 files, 173 tests, pass |
| Same play as before in the six cities | pass; the other five also toured in the real game, 25 pictures each, no errors |
| Built game from the ZIP | 4 places, no errors; an old save opens and keeps everything |
| ZIP | 298,719,135 bytes (limit 300 MB). Was 304.2 MB: textures and models packed tighter, bit for bit the same |

## Speed after the speed work: smooth on Low, the 10% limit still NOT met
On the charger, 1600 x 900, window on top, the same walk in turns, ms per picture. `walk-charger-*.txt`. "Old city" is the code before this work (e4ad055) with the small Kettleton.

| Low | Median | 95% under | Worst | Over 50 ms |
|---|---|---|---|---|
| Old city, two runs | 11.8 / 11.8 | 20.3 / 20.8 | 45 / 40 | 0 / 0 |
| New city before the speed work, one run | 20.1 | 30.8 | 71 | 2 of 6023 |
| New city now, two runs | 17.2 / 17.2 | 24.7 / 24.3 | 46 / 39 | 0 / 0 |

- Now 17.2 ms (58 a second): 14% less than before the work, 46% more than the old city. "No freeze over 50 ms" is met on Low. Doors 0.35 s, longest veil picture 30 ms.
- Medium, one run each: old 18.8 median, 32.7 / 82 worst / 11 over 50; new 28.8, 40.8 / 76 / 17 over 50.
- What was done: people far off or behind houses take their turns less often, without losing time (`Life._turn`); shader values that change every picture are written in place (`look.live`), so the state of the whole city is not worked out again; the six nearest lamps are looked up every sixth picture.
- What is left is drawing: about 260 pieces and 600,000 triangles in the avenue against 85 and 300,000 in the old city. Tried and dropped, less than half a millisecond: larger squares for the night lights, rough far houses from 92 m.
- Checked after it: 26 unit files, 184 tests; same play in six cities 6/6; `check_town` WRONG 0; all 11 places in and out, 0 wrong; the five other cities toured, 25 pictures each; planets and Kettleton compared with the pictures before; the built game, 25 pictures, no errors. One tour of Ironhold stopped on an old fault (no `arena` outside the gate of a city without a room): fixed, with a test. ZIP 298,721,117 bytes.

## Speed before that, on battery (kept for the record)
Low, 1600 x 900, window on top, on battery, the same walk in turns (old / new / old / new), ms per picture. `walk-low-*.txt`.

| | Median | 95% under | Worst | Over 50 ms |
|---|---|---|---|---|
| Old city, run 1 | 16.5 | 28.7 | 49 | 0 of 7186 |
| New city, run 1 | 29.5 | 44.6 | 86 | 75 of 4124 |
| Old city, run 2 (disturbed: 737 pictures over 100 ms) | 19.2 | 126.6 | 172 | 745 of 3635 |
| New city, run 2 | 29.2 | 45.1 | 78 | 100 of 4155 |

- Part of the walk is empty ground in the old city, so that comparison flatters it. Standing still in the old streets: about 17-20 ms new, 12-16 ms old.
- "No freeze over 50 ms" is not met either: about 2% of the pictures while walking, the worst 86 ms. Doors: 0.39 s, longest picture 66 ms.
- Before the fix the new city took 40.9 ms: taking the skyline (`hidden.py`) cost some 15 ms each time you moved. Now a sixth per picture, same answers.
- Earlier numbers (85 against 130 pictures a second) came from hidden windows and left the graphics card out. They were wrong. So were the pauses of many seconds: they came from the hidden test and showed in the old city too.
- Memory (private) after a walk: about 2,740 MB, the old city 2,245 MB. Two rounds in one hidden run: 3,148 then 3,213 MB.

## Not checked
High and Ultra while walking; the 18 new sounds by ear; the four small activities and the stories from beginning to end in the running game (unit tests only).
Small flaws: the railing knobs on the quay are coarse from very near.
