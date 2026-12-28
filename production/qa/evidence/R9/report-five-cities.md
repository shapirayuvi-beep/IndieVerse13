# R9, second part: the other five cities

2026-12-26. New look: `PLAY-NEW-LOOK.bat`. Way in: land on a world, enter its hall, walk through the stone gate at the back.
`before_after_cities.png`: left old, right new. All pictures: `before/<city>/`, `after/<city>/`; tours in the full game `after/game/`, in the Windows program `after/exe/`, simple look `after/simple/platformer/`.

| City | World, hall | What is new |
|---|---|---|
| Hollow Town | Hollowmoon, Abandoned House | crooked timber houses, slate roofs, green lamps, the roofless Old Chapel |
| Ironhold | Ironpeak, Duel Hall | red stone houses with battlements, forge, banners, walled Champions' Ring |
| The Wildlands | Bloomfall, Explorer's Lodge | log village, lake with pier, stone circle, great tree, wind pump, mountains |
| Prism City | Tessera, Clockwork Observatory | dark glass towers, bridges, wet streets, the Great Cube, hedge maze |
| Bounce Town | Skyhop, Sky Gym | round plaster houses, tiled domes, mosaics, mushrooms, the Flag Tower |

## Checked
- Full tour of all six cities in the game: no errors. The tour starts the ring course and the search in each city and plays part of one mini-game.
- Windows program: tours of Hollow Town, The Wildlands (first build of the day), Ironhold and Bounce Town (final build). Real logs read: no errors.
- Old and new look have the same walls, doors, lamps, things to use and places (`test_same_city.py`, six cities). The maze walls of Prism City came out in a different order on every run, in the old game too; the order is now fixed.
- Halls: `test_same_play.py`, the six genre halls. Unit tests in six folders.
- Low quality: pictures of all but The Wildlands looked at. Simple look: Bounce Town only.
- The real save file is unchanged.
- NOT run: grey (no colour images) pictures of the five cities, texture memory of the five cities, ring courses and searches to the end, another PC, Prism City inside the Windows program.

## Found and fixed on the way
- Words on the game boards ran over the edge; long lines now get smaller letters (`boards.py`).
- Banners in Ironhold had dark patches. The same banner on the planet Ironpeak still has them.
- The first zip was 306.6 MB. Seven image sets now ship their colour at 1024 (six town sets and the Acorn ship).

## Speed (median ms for one picture over six views, 1280x720, one pair each, other programs open)
| City | Low old | Low new | High old | High new |
|---|---|---|---|---|
| Hollow Town | 8.3 | 11.8 | 7.5 | 12.5 |
| Ironhold | 8.1 | 12.8 to 14.0 | 8.6 | 13.4 |
| The Wildlands | 6.4 | 12.6 | 5.9 | 13.6 |
| Prism City | 8.8 | 12.9 | 8.3 | 13.7 |
| Bounce Town | 8.0 | 12.3 | 9.5 | 13.6 |
| Kettleton, same hour | 8.4 | 12.4 | - | - |

**The 10% rule is missed in every city: 40 to 130% longer.** Pairs that ran beside another job were thrown away.
Low is hardly faster than High. City built in about 4 to 10 s while you are in the hall (longer when the computer is busy). A jump by the map stops the picture for 0.3 to 0.45 s (Low, Bounce Town and Ironhold). Reaching the Kettle hall from a cold start: new 26.5 s, old 25.9 s.
Zip 298.6 MB (limit 300), without the debug program. `IndieVerse.exe` md5 `41a125d93a20ff0cb1a2f2527f6aab40`.

## Still weak
- Drawing speed, above all The Wildlands.
- Near the player, lit windows in Prism City are large flat panels.
- Far slopes in The Wildlands are greyish and carry faint thin stripes; the tops are pointed.
- The outer wall of the Champions' Ring is soft from close by.
- Clouds are blocky (R10). Only 1.4 MB are left in the zip: R10 needs a saving first.
