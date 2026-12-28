# R6: people and animals

2026-12-25. New look: `COZY_ART=1`. Every kind in a row: `lineup.png` (old: `lineup_before.png`). Before (left) and after (right): `compare_<city>.png`. Walks: `film_<city>.jpg`. Black shapes 64 px high: `silhouettes.png`. All pictures: `before/`, `after/` (`low/`, `simple/`, `exe/`).

## Built
- Nine kinds of people: cloaks, ghosts, knights, squires, robots, jellies, critters, travellers (four variants each, knights and squires share a set) and Astra. All 48 people with a name have their own figure, tools and job.
- Cats, deer, rabbits, sheep, pigeons, the puzzle cube and bird flocks. Eighteen things to hold and a new speech bubble.
- Idle (two), walk, talk, wave, jobs, looking at the player; movements blend. Ghosts in Candle Night and jellies in Jelly Tag use the same figures.
- All near meshes are at most 8,000 triangles, rigs at most 40 bones, one 1024 image set per kind (pinned by a test).

## Fixed on the way
- On Low the sunny cities were dark, in the old look too: the ground read a shadow map that was switched off.
- In the simple look clothes showed their paint masks as red and green.

## Checked
- All six cities and the shop on High, after the full-quality build: no errors. After the later speed change Bounce Town and Kettleton again on High, Hollow Town on Low and in the simple look, Ironhold in the Windows build: no errors.
- City tours of Hollow Town and Bounce Town with both games started; doors of Hollowmoon, Skyhop, Kettle, Bloomfall and Bazaar in and out. These ran before the speed change.
- With the figure files missing the old shapes stand there.
- Unit tests: 68 pass (8 new).
- NOT run: the tours of the other four cities, the full game tour, another PC.
- `IndieVerse.exe` md5 `a14444cd58ab8631f4ef3c0370e9a381`. `dist/IndieVerse-Windows.zip` was not replaced.

## Speed (median ms for one picture, two passes; old / new)
| City | street old | street new | square old | square new |
|---|---|---|---|---|
| Kettleton, High | 11.3, 11.8 | 11.8, 13.3 | 8.8, 10.0 | 10.0, 11.1 |
| Ironhold, High | 8.4, 9.7 | 10.4, 11.3 | 7.9, 8.4 | 9.1, 9.9 |
| Bounce Town, High | 10.0, 11.6 | 13.2, 14.0 | 9.1, 9.8 | 10.5, 11.2 |
| Hollow Town, High * | 7.0, 8.1 | 8.2, 9.0 | 5.2, 5.4 | 6.9, 6.7 |
| Wildlands, High * | 6.8, 5.5 | 6.5, 6.4 | 4.7, 4.9 | 6.0, 5.8 |
| Prism City, High * | 8.2, 8.5 | 9.4, 9.1 | 5.8, 6.2 | 7.1, 7.3 |
| Ironhold, Low * | 7.1, 7.5 | 7.8, 8.6 | 5.5, 6.4 | 6.7, 6.7 |
| Hollow Town, Low * | 8.6, 8.9 | 8.0, 8.5 | 7.4, 6.1 | 5.6, 5.6 |
| Bounce Town, Low * | 9.1, 10.1 | 9.6, 10.7 | 7.2, 7.8 | 7.5, 7.7 |
| Prism City, Low * | 9.7, 10.6 | 8.8, 9.2 | 7.2, 7.7 | 8.1, 7.3 |
| Wildlands, Low * | 5.6, 5.7 | 7.1, 6.4 | 5.6, 5.7 | 5.5, 5.2 |

\* Measured before the last speed change, not measured again. Other programs were open and the laptop went from mains to battery at some point during the evening, so differences under about 15% are not certain.
**On High most cities miss the rule of at most 10% slower (roughly 5 to 30% slower)**, still about 70 pictures a second or more. On Low most are close to the old game.
Start-up: 17.8 to 21.6 s, old game 14.1 to 14.3 s in the same runs.

## Size and memory
- Zip: 303.4 MB, or 298.5 without `IndieVerse-debug.exe` (limit 300): leave that file out. To get here seven sets of rocks and small things went to 1024 colour.
- Texture memory by the usual count: 454 to 457 MB. **Misses the rule of under 400**, as in R5.

## Not done, on purpose
Seated onlookers in the arena are part of the hall (R8); travellers on the title screen (R10); ships and shop items (R7).
