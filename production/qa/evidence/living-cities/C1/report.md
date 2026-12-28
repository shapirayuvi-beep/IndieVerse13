# C1: doors open straight into the city (2026-12-27)

Decision: `docs/architecture/adr-0004-doors-open-into-cities.md`. Pictures: `arrive.png`, `doors.png`, `map_*.png`.

| Check | Result |
|---|---|
| 21 unit files, incl. new `test_city_door.py` | pass |
| Same play in old and new look: 7 rooms, 6 cities | pass (Bounce Town and The Wildlands again after their last change) |
| Full game, six cities (25 pictures each) and six rooms with their mini-games, way in and both ways out | 12 of 12, no errors |
| Added games on the big screens | 14 pictures, no errors |
| Kettleton on Low, before and after, same session: street | 14.7 and 15.2 ms before, 14.8 and 14.5 ms after |
| square | 12.4 and 13.2 ms before, 12.5 and 13.0 ms after |
| Memory in Kettleton (private) | about 2,250 MB before, 2,150 MB after |
| E to standing in the city, after flying there and 4 s on foot | Kettleton 1.6 s, Prism City 2.2 s |
| E about 2 s after a teleport | 4.8 s and 13 s behind the veil (Kettleton, two runs) |
| Into the mini-game's house | 0.4 s |

Changed on the way: the log houses of The Wildlands had their doors on the far side of the village, now they face the well; one trampoline in Bounce Town moved 3.3 m aside from the Jump School's door; words over a head fade when it is right in front of you.

Different from the prompt: Candle Run is in a house on the square called The Abandoned House, not in a crypt under the chapel, because the room is a house inside. The other five are where the prompt says or beside it.

Built game: Hollow Town with its room, 14 pictures, no errors in its own log. ZIP 299,636,889 bytes (limit 300 MB). Four rounds of Hollowmoon, Kettle and Bazaar: private memory 2830, 3092, 3325, 3107 MB, the number of nodes steady; the run hit its time limit before round five.
Not checked: Medium and Ultra, the other five cities in the built game (they passed from source), speed of the other cities before and after.
