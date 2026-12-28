# R10: space, light, air, interface and title (2026-12-26)

Pictures: `before_after.png`, folders `before/` and `after/`. The save used for the pictures is a test save.

## The freeze (asked for with the approval of R9)

Cause: people models unpacked the same images again for each person, in one frame. It came in with stages R8 and R9.
Longest single stop, Low quality, 1600x900, from Python (`tools/stall_why.py`):

| Place | Final |
|---|---|
| Stepping out of the ship and walking, 8 worlds (not Lumen) | 43 to 219 ms |
| Going through a hall door, 7 halls | 72 to 275 ms, Kettle 468 ms |
| Into the cabin | 196 ms |
| Same on High (Hollowmoon, Skyhop) | 55 ms walking, 83 ms door |

R10's own wooden boards brought stops of up to 313 ms back while walking and up to 977 ms at a door; found by this test and fixed the same day (painted once, on a helper thread).  The Windows program was toured, not timed.

The cabin was never built ahead, so its first visit stood behind a dark screen for 6 to 10 seconds. It is now built during the title menu and while you are on Hearth (`Home.prebuild`, `Game._home_ahead`) and opens without waiting. Only a player who skips the menu and runs straight in still waits (6 s in the worst test). Test: `tests/unit/halls/test_home_ahead.py`.

## Frame time of the new space against the old, in one run in turn

| View | Low | High |
|---|---|---|
| Open space | +8% | -9% |
| Rock belt | +4% | +4% |
| Above Hearth | +9% | -5, +2, +12, +18% (four runs) |
| Above Ironpeak | +8% | -28% |
| Above Skyhop | not measured | +18% (one run) |
| Above Tessera | not measured | +2% |
| On Bloomfall | -5% | +9% |

Other programs were running, so single numbers move by about 10%. After this the far rocks change to lighter meshes sooner. Skyhop on High may be over the 10% limit.

## Checks

- 16 unit test files pass on the final code. `test_same_play` (7) and `test_same_city` (6) passed before the last two changes (the seam in the star picture, the cabin built ahead), which touch neither.
- Windows program: title, city and most of the long tour without errors on the build before the cabin change (the long tour was cut at 400 s after 102 pictures); the cabin and the last hall again on the final build.
- Simple look and the old look: map, pause and tips seen, no errors.
- Zip 298.7 MB of 300.

## Still weak

- Close stars show compression rings in a narrow view (`assets/sky/space.jpg`).
- The zip has 1.3 MB left.
- Villages, most halls and cities are still slower than the first game.
