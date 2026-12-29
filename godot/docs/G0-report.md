# G0, the proof: one corner of Hearth in Godot 4.8

Built 2026-12-29. Start it with `PLAY-HEARTH.bat`.

**In it:** a 48 x 48 m map from a text file (`data/maps/corner.txt`), two heights and a slope, sea, pond, river and bridge, a cabin, the landing pad and the ship, trees, grass and flowers that move in the wind and bow to feet, a traveller who walks, runs, sits and waves, a neighbour at the fire, light for all 24 hours, sounds, keyboard and gamepad actions.

**Not in it (later phases):** saving, the inside of the house, tools, shops, neighbours with a day of their own, changing the keys. A gamepad was not tried by hand.

## The three renderers
Same round through the corner, 1600 x 900, 2x MSAA, on this laptop (Intel Graphics, on the charger). Milliseconds for a frame: the middle one, and the one that 95 of 100 stay under.

| | Day | Night | From high up | Picture memory |
|---|---|---|---|---|
| **Mobile** (chosen) | 10.1 / 12.0 | 10.9 / 13.0 | 10.2 / 12.1 | 161 MB |
| Forward+ | 14.4 / 16.9 | 14.7 / 16.6 | 15.1 / 16.4 | 190 MB |
| Compatibility | 10.0 / 32.0 | 10.1 / 34.6 | 10.2 / 34.4 | 97 MB |

Mobile and Forward+ look the same here. Compatibility stutters and its sun is far too harsh, because it adds the light in another way. The numbers of the two others were taken just before the shadows of the roof and the ship were made simpler; the choice does not hang on it.

The goal of the phase (within 22.5 ms) is met. Draw calls: about 420, most 456 (goal below 500). **Triangles: about 530,000, above the 400,000 wanted for the Low setting**; there are no quality settings yet. Next to save: plain trees far away, fewer grass blades on Low.

## Rules this phase found out
- Every shader of the world goes through `bent()` in `world/shaders/bend.gdshaderinc`, shadows too. Lamps are moved by `Eye.bent()`. A test checks the shaders.
- Two tiles of ground of different size must share all corners along their edge, or the bend opens a crack.
- Things need a wide culling box (`Art.FAR_FALL`), and crowns of leaf cards must not be thinned out by automatic detail levels.

## Checks
- `godot --headless --path godot --script res://tests/run.gd` : land, walking, reach, light, planet, models
- `... --path godot -- --play=FOLDER` : plays with real key events
- `... --path godot -- --shots=FOLDER` and `-- --bench=FILE` : pictures and speed
