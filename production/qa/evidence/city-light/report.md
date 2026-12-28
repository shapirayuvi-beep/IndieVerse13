# City light: pilot in Prism City (2026-12-27)

Asked for by Yuval: improve the game by the six rules of a short video (instanced buildings, material images, mirror streets, glowing signs and windows, beams in the air, film colours).
Backup before it: `backups/2026-12-27_pre-city-light.tar.gz`. Nothing was taken from the video.

| Rule | Prism City now |
|---|---|
| Buildings from repeated pieces | had it already |
| Material images | had them already |
| Mirror streets | new: wet paving with puddles, on Low too; walkers and stalls are not in the reflection |
| Glowing signs and windows | new: rooms behind upper windows, neon signs with puzzle shapes, coloured light on the ground |
| Beams in the air | new: cones under the street lamps, glow on the horizon |
| Film colours | new for this city; Low shows them too |

Also fixed: on Low the shop windows and game posters went dark or empty a few metres away. The poster distance changed in all cities on Low.

`before_after.png`: left before, right after; first row is the running game on Low, the others High.

## Checks

- Everything you can bump into, use, buy or find is at the same place: the lists are the same file with and without the new lights.
- Speed, median ms a picture, before and after in turn, two runs each, on battery so only the comparison counts. Low: 7.8 and 8.3 before, 7.4 and 7.9 after. High: 10.1 and 9.5 before, 9.9 and 11.5 after (about 9% slower).
- Memory, two visits in a row: 2177, 2160 MB.
- `tests/unit/cities/test_nightlight.py` is new.
- 19 unit test files, `test_same_play` and `test_same_city` pass. Tours of Prism City and Kettleton from source and of Prism City in the built program: 26 pictures each, no errors.
- Zip 299.6 MB (limit 300).

Not checked: speed on the charger, Medium and Ultra, the walk through all six cities on Low after the poster change (seen in Prism City and Kettleton only).
