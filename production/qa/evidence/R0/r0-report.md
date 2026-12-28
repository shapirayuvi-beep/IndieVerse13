# R0: the Blender pipeline (2026-12-24)

Pictures: `in_game.png` (four views in the real game), `review_blender.png` (renders and the bare grey shapes), `simple_*.png`
(simple mode), `exe_door.png` (Windows build).

**Works:** three models (granite tor, old doorway, path lamp) go from a Blender script to the real game with one command, with
colour, normal and packed images, three meshes by distance, shadows and a missing-file fallback. They are off unless
`COZY_ART=1` is set, so the game looks the same as before.

| Model | Triangles near / middle / far | Images |
|---|---|---|
| hearth_door | 11,900 / 4,200 / 900 | 2048 |
| hearth_rock | 4,200 / 1,300 / 300 | 1024 |
| hearth_lamp | 5,100 / 2,200 / 420 | 1024 |

**Speed**, standing right in front of all three, High:
- First version: 55.6 FPS without, 47.8 with (14% slower, over the limit). Then the noise was taken out of the shader.
- After: drawing takes 18.2 ms without and 19.4 ms with (7% slower). This was timed frame by frame because Windows slowed the
  test window down when it was not in front. A normal FPS run in a front window is still owed, on High and on Low.
- Files: 27 MB for three models. At this rate the whole game would pass 300 MB, so R1 needs shared and compressed images.
- Memory grows by about 110 MB when the three first appear (936 to 1047 MB); it later settled lower.

**Checks:** unit tests pass (art 4, landing, match, shop). Source, simple mode and the .exe ran without errors, the .exe also with the
models off. The owner's save is unchanged.

**Weak points:** a model takes 2 to 6 minutes to bake at full size; the biggest slab of the tor is still plain up close; the tor
stands too near an old tree; the trial models have no collision (you walk through them); the ground, trees and hills around them are
still the old art. The zip in `game/dist` was not remade.
