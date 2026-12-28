# C3: Hollow Town and Prism City as full cities (2026-12-28)

Decision: `docs/architecture/adr-0005-a-grown-city.md`. Pictures: `before-after.png` (old above, new below, both cities), `districts.png` (from the built game, Low), `inside.png`, `map-*.png`, and folders `places/`, `people/`, `built-game/` on this computer.

| Check | Hollow Town | Prism City |
|---|---|---|
| Size | 360 x 360 m, 8 districts | 360 x 360 m, 7 districts |
| Residents, with a name, looks (counted by the game) | 337, 47, 22 | 367, 45, 25 |
| New places, stories | 12, 6 | 12, 6 |
| Every place entered and left by every way (real game) | 12 of 12, 0 wrong | 12 of 12, 0 wrong |
| Every named person says every line (real game) | 0 missing | 0 missing |
| Walkable map (`check_town`) | 0 wrong | 0 wrong |

- Unit tests: 27 files, 220 tests, pass. New: every small game of both cities can be begun, won, lost and left (`test_c3_activities.py`); the plans of the three grown cities (`test_city_plans.py`).
- `test_same_city.py`: 6 of 6. For these two cities the rule changed from "identical" to the one Kettleton has had since C2: all that stood in the old city still stands there, only its back and side walls are gone.
- Kettleton again after the shared changes: 11 of 11 places, 0 wrong.
- Built game from the ZIP: street tours of both cities with an older save (31,480 points kept), exit 0. The developer form (add, change, remove a game) works without the secure-connection modules that were left out.
- ZIP: 296,896,613 bytes (limit 300 MB). First it came out at 301.2 MB. Images of rooms and wares of the two cities now ship at 1024, as Kettleton's do. No old image was made smaller.
- Memory while walking Prism City, three rounds: 2,665 / 2,664 / 2,658 MB, so it levels off. The old city: about 2,070 MB. Start-up with the city: 18.5 s.

## Speed: the 10% limit is NOT met
Low, 1600 x 900, hidden window with the graphics card waited for, on the charger, the same walk, old code (9ad8a78) and new in turns. Median ms per picture / 95% under / pictures over 50 ms.

| | Old | New | Difference |
|---|---|---|---|
| Prism City, PC quick | 15.6 / 27.4 / 1 | 20.6 / 34.3 / 2 | +32% |
| Hollow Town, PC quick | 15.5 / 27.0 / 2 | 20.2 / 33.5 / 4 | +30% |
| Prism City, PC slow, run 1 | 30.4 / 43.2 / 27 | 36.4 / 53.6 / 145 | +20% |
| Prism City, PC slow, run 2 | 29.6 / 42.7 / 25 | 30.2 / 49.4 / 87 | +2% |
| Hollow Town, PC slow, run 1 | 27.2 / 42.5 / 48 | 34.5 / 49.3 / 70 | +27% |
| Hollow Town, PC slow, run 2 | 26.5 / 35.2 / 6 | 33.3 / 46.5 / 39 | +26% |

- The computer itself ran at two speeds that day: the old cities too took twice as long in the later runs. The cause is not known. Only pairs from the same row can be compared.
- The "PC quick" rows were measured before the last fixes (sky glow, stairs and garden lights on Low); the "PC slow" rows are the final code.
- "No freeze over 50 ms" is not met: 2 to 4 pictures in some 2,800 with a quick PC, 39 to 145 in some 1,700 with a slow one. In every run, old and new, the first picture after arriving takes 1.5 to 2.8 s, behind the veil or not was not looked into.
- Doors: 0.34 to 0.37 s.
- What was done: far lights, light pools and contact shadows are not drawn beyond 60 to 170 m; far houses are joined in squares of 144 m; people far off or behind a house move every third or twelfth picture; on Low the new residents are drawn to 72 m. Prism City was +32% to +37% in the first pairs, with 136 pictures over 50 ms against 4.
- What is left is drawing: about 200 to 320 pieces and 0.5 to 0.7 million triangles in view against 93 to 229 and 0.3 to 0.4 million.

## Not checked
Medium, High and Ultra speed; the new sounds by ear; the stories and small games from beginning to end by hand in the running game (unit tests and tours only).
Small flaws: on Low the edges of the great stairs are a little uneven from near; in The Thousand Levels the great cabinet fills the view as you come in.
