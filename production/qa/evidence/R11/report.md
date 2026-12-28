# R11: release check (2026-12-26)

Tested on one PC only (Intel Core 5 120U, built-in graphics, 16 GB). Backup before it: `backups/2026-12-26_pre-R11.tar.gz`.

## Found and fixed

| Problem | Fix |
|---|---|
| Memory grew for as long as you played: 3193 -> 4386 MB in five rounds | Two causes. The cache of thinned town meshes made new entries on every visit (about 90 MB); the tea house kept every room it ever built (85 MB a visit). `melt.key`, `Hall._build_room`, `Hall.unload`; tests in `test_melt.py`, `test_hall_unload.py` |
| Opening `IndieVerse.exe` directly showed the old look | The program shows the new look by itself; `COZY_ART=0` gives the old one |
| The program had no icon | `tools/make_icon.py` |
| "Opening the door..." was hidden behind the dark veil; an old veil could remove a new one | `Game.fade` |
| Tips stayed on top of the pause menu and the big map; the comet card opened over the pause menu | `UI.drop_tip`, comet waits |
| Two lines of talk over one head at once | `citylife._say` |
| A long game name ran into the text of the tip card | smaller letters |

## Memory (Low, `perf_baseline.py long`, MB after each round of two halls, their cities and the shop)

| Round | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| before | 3193 | 3499 | 3874 | 3990 | 4386 |
| after | 2453 | 2474 | 2491 | 2489 | 2555 |

Each of the six worlds alone, hall and city visited again and again, and the cabin: flat after the second visit.
The start needs about 1.7 GB, the old look 0.8 GB.

## Speed (hidden window, on the charger, before the memory fix; median ms a picture in the villages)

| | new | old look | |
|---|---|---|---|
| Low | 7.5 to 9.3 | 3.8 to 5.6 | 52 to 112% slower |
| High | 10.3 to 13.3 | 6.9 to 11.3 | 3 to 68% slower |

**The rule "no scene more than 10% slower" is not met in the villages.** Start-up in the same kind of test: 13.6 to 14.1 s new, 16.0 to 16.4 s old look.
Not measured again after the fixes: stops at doors and start-up, because the PC was on battery.

## Checks

- 18 unit test files, `test_same_play` (7), `test_same_city` (6): all pass after the fixes.
- Buildings and streets in the pictures of Hollow Town and Ironhold before and after the memory fix are the same (only walkers differ).
- Pictures: `after/halls_and_cities.png`, `after/exe_new_and_old_look.png`.
- Tour of the whole game in the unpacked download, with the debug program of the same build: 17 runs (six halls and cities, shop, cabin, ground, flight, space, map, Lumen, Bazaar, panels, doors, openings), 411 pictures, every run ended by itself, no crash file. `IndieVerse.exe` itself: menu, Hollow Town, Kettleton, Prism City, Bounce Town and part of Ironhold.
- Download `game/dist/IndieVerse-Windows.zip`: 299.5 MB (limit 300), unpacked in a folder with a space in its name and run from there.
- The owner's save was not touched by the tests.

## Open before it is sold or published

1. Full licence texts of FFmpeg, OpenAL Soft and NVIDIA Cg are missing (needs a download).
2. The program is not signed: Windows may warn when it is opened.
3. Not tried on another PC.
4. The owner must confirm the rights to the songs.
5. The 24 games, prices and ratings are invented samples.

## Still looks weak

The pole of Lumen's windsock, dark corners of the tea house, patches on Ironhold's banners, Prism City's flat windows, the far slopes of The Wildlands, rings round bright stars in the sky, and in the menu the things on the orrery that do not turn with their arm.
