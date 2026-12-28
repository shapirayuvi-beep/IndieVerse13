# R4: first landmarks (Hollowmoon, Ironpeak, Bloomfall)

2026-12-25. New look: `COZY_ART=1`. Before, after and sketch side by side: `compare_<world>.jpg`; all pictures in `before/` and `after/`.

## Built
Landmarks (skull, sword in the rock, lotus and arch), their signs, doors and surroundings, and the ground, rocks, trees, game stands, landing pad and gate of the three worlds.
Door places, distances and gameplay are unchanged.

## Checked
- Doors of all three worlds, High and new look: walk up, enter, come out; no errors. One world each also on Low (Hollowmoon), simple look (Bloomfall) and old look (Ironpeak).
- Unit tests: 54 in all. First run had 3 errors, all in `test_worlds_art.py`: its stand-in object lacked methods the code now calls. Stand-in fixed, that file rerun: 5 pass.
- Full tour (223 pictures) and shop tour (168): no errors, but both were stopped by the 560 s time limit, so their ends were not reached. Kettle, Tessera and Skyhop halls and cities run apart: 21 pictures each, no errors, also stopped by the limit (108 s).
- Windows build: starts and draws the new Hollowmoon. `IndieVerse.exe` md5 `c0251e2ad6eff4112dcb7d8782f2d81f`. `dist/IndieVerse-Windows.zip` was not replaced.

## Speed (High, village view, median ms for one picture; old game / new)
| World | Old | New |
|---|---|---|
| Ironpeak | 6.9 | 9.1 to 10.3 |
| Hollowmoon | 5.7 to 5.9 | 9.6 to 10.4 |
| Bloomfall | 6.9 to 7.0 | 11.1 to 12.0 |

About 82 to 103 pictures a second against 133 to 165. **This misses the rule of at most 10% slower.** Low quality was not measured in these three worlds.
Hearth: 13.5 ms new against 7.2 old on High, 8.4 against 5.8 on Low (first pass; a second pass was disturbed, both games slowed down).
Start-up: 13.7 s in one run and 17.8 s in the last; 9.8 s in the old game.

## Size
The first build came to about 328 MB zipped, over the 300 limit. Shade images are now a quarter of the colour's width (`to_txo` in `build_art.py`): estimated 289 MB. No difference seen in four picture pairs.
Eleven MB are left, so R5 needs a saving first.

## Not done
Caves keep their old shape; posters are the old ones; some plants are borrowed from Hearth; halls and cities inside are old; the ropes of the signs read as small sticks.
