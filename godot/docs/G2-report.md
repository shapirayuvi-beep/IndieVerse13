# G2, one good evening

Built 2026-12-29. Opened with `PLAY-HEARTH.bat`. Pictures from the running game: `docs/g2/`.

## What one can do
Land with the ship, choose a name, a village and one of six bodies, pitch the tent, gather three branches for the fire. A house boat falls into the pond (Heron, who gives the rod), a wagon stops in the rain (Oswin, who gives the net). Talk, fish, catch, shake trees, sit at the fire. At night a comet falls on the beach: dig, open the box, read a letter with a game, say yes or not now. Sleep, and the next morning there is post. After that days go on by the clock of the computer: talk, favours, gifts, friendship, finds, journal, saving.

## Checks
- `tests/run.gd`: 2,974 fine, 0 wrong. `-- land` and `-- rest` run the two halves side by side, 15 s on battery.
- `tests/part.sh FOLDER`: the evening in three parts and one morning, played with real keys: 0 wrong. The parts start from prepared villages; the evening was not played in one go from the first to the last minute.
- Title page: go on, begin anew (asks first, the old village is put aside, not deleted): 0 wrong.
- Tests write only to `user://test_village_*`.

## Speed, 1600 x 900, Intel Graphics (milliseconds a frame, limit 22.5)
| | middle | 95 of 100 stay under | worst |
|---|---|---|---|
| day | 10.4 | 12.3 | 20.4 |
| from high above | 11.2 | 12.8 | 22.9 |
| night | 11.7 | 14.0 | 18.3 |
| rain | 11.4 | 13.5 | 27.1 |

Folder `godot/`: 97 MB, plus the engine, 160 MB. About 610,000 triangles, more than the 400,000 wanted for Low; there are still no quality settings.

## Found and mended while playing
- E went to the strip of words below an open page, so a gift could not be chosen.
- The end of the last movement could end the next one (holding up a find).
- Asking whether a place can be reached worked out the whole way; the tent asks that all the time.
- The punt stuck in the house boat.

## Not finished
- **Whether somebody plays 30 minutes and wants to go on is not known.** Only a person can say it; no test does.
- Nothing to buy or build yet (G3). Two neighbours and Old Ember. One corner of the land.
- The games in the letters are the samples of the old game.
- English only.
- Runs with the Godot program in Downloads; there is no .exe, that needs a download.
- A tree in front of the camera is cut open round the player. It can still fill much of the picture, for instance at the bench.
- Suspected, not proven: a button that appears under a resting mouse may take the choice from the first answer.
