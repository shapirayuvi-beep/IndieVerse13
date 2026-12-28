# R5: the last five worlds (Kettle, Tessera, Skyhop, Bazaar, Lumen with Game Match)

2026-12-25. New look: `COZY_ART=1`. Before (left) and after (right): `compare_<world>.png`; all pictures in `before/` and `after/`.

## Built
Landmarks, doors, signs and surroundings of Kettle, Tessera, Skyhop and Bazaar; Bazaar's four small shop fronts, well, tents and lamps; Lumen's crown of crystals, telescope, beacon, geode and catalog; the Game Match sword, card frame, arrows and arena.
Door places, distances and gameplay are unchanged. The ships were not touched (R7).

## Fixed on the way
Going back into a hall while its next room was only half built started another room under the player's feet: an empty purple room until it was ready. Seen in three of four small shops on a busy PC; the fault was in the old look too. Fixed in `Hall._have` (`halls.py`), pinned by `tests/unit/halls/test_hall_door.py`; the shop is now built 4 times for 4 visits, not 6.

## Checked
- Doors on High, new look: Kettle, Tessera, Skyhop, Bazaar, Hollowmoon: walk up, enter, come out, no errors (all but Bazaar run again after the fix). Skyhop also on Low. Lumen also in the simple look, Game Match also in the old look.
- Game Match: full round, no errors. Catalog: no errors. Bazaar: all four small shops, and 51 of 51 items bought at the right price.
- Unit tests: 60 pass (57 and 3 new).
- Halls tour after the fix: Hollowmoon, Ironpeak and part of Bloomfall, no errors; it was stopped by the time limit each time, so the tours of the Kettle, Tessera and Skyhop halls and of the cities were NOT run. Those three halls were entered by the door check only. The full tour was not run.
- Windows build: starts and draws the new Lumen (`after/exe/`; stopped by the 75 s limit). `IndieVerse.exe` md5 `6a60f4172b41ad95399ebbe77ea5b967`. `dist/IndieVerse-Windows.zip` was not replaced.

## Speed (village view, median ms for one picture, two passes; old game / new)
| World | High old | High new | Low old | Low new |
|---|---|---|---|---|
| Kettle | 7.1 to 7.7 | 10.8 to 14.4 | 4.1 to 4.4 | 6.2 to 7.1 |
| Tessera | 8.2 to 8.8 | 11.5 to 15.0 | 5.2 to 5.5 | 7.4 to 11.0 |
| Skyhop | 6.7 to 7.4 | 12.0 to 13.2 | 4.0 | 6.5 to 7.4 |
| Bazaar | 7.6 to 10.4 | 10.4 to 15.5 | 5.3 to 5.5 | 6.8 to 7.0 |
| Lumen | 7.6 to 8.3 | 10.6 to 12.9 | 4.4 to 4.8 | 6.4 to 6.8 |
| Hearth | 6.4 to 7.4 | 14.2 to 15.5 | 4.0 to 4.5 | 6.7 to 6.8 |

About 62 to 93 pictures a second on High, 92 to 156 on Low. **This misses the rule of at most 10% slower, in every world.**
Start-up: 14.7 to 19.6 s on High, 12.9 s on Low; old game 9.9 to 12.2 s.

## Size and memory
- Zip: 300.2 MB, just over the 300 limit; 295.5 without `IndieVerse-debug.exe`, which players do not need. Leave it out of the zip. To get here, direction images went to 512 for all but the great landmarks (saves about 35 MB).
- Texture memory by the same count as in R4: 475 to 487 MB (R4: 313). **This misses the rule of under 400.** The model images themselves are 196 MB as packed for the card (157 outdoors, 39 cabin), so that count seems too high; what the card really holds was not measured.

## Not done
Inside, halls and cities are old (R8, R9); so are posters, people, animals and ships (R6, R7). Teleport gates and ship parts on the worlds are shared with earlier stages.
