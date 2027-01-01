# N1, the street lives

> **Changed on 2027-01-01, by Yuval's wish: no tasks.** The first evening described below is gone. A new life begins in one's own room: choose who you are, and everything is there at once: house, three tools, the lit core, all four neighbours, a first letter with a game. Neighbours ask for nothing and tell of their own game whenever asked. The journal opens on Games and lists only what one has found. The light of the house is changed at the stove. Older saves, wherever they stopped, open the same way. Played by script: `sh tests/part.sh FOLDER` with `STAGE=neon` (start, day).

Built 2026-12-31. Opened with `PLAY-NEON.bat`. Pictures from the running game: `docs/neon/n1/`.

## What one can do
Arrive as cubes of light, choose a name, a street and one of six bodies, get the key to a house of one's own and choose the light of its window. Bring three sparks to the core. Heron's boat ends in the canal (she gives the rod), Oswin's night bus stops in the rain (Oswin gives the net), a file falls from the sky: lift the stone, open the box, read a card with a game. Bed, morning, post on the desk.
After that days go on by the clock of the computer: four neighbours with a day of their own, each from a (made-up) game that they recommend; talk, favours, gifts, friendship; 12 kinds of finds, a tree of pixels to shake, a cat that belongs to nobody; journal, pockets, saving.
The house has a room and a loft: desk, kettle, window seat, bed. Day and night, weather, rain on the window. Pages of dark glass with letters of light, a switch for large letters. Three pieces of music and the sounds of the street, all made from numbers.

## Checks
- `tests/run.gd`: neon 1,021, land 656, rest 2,320 fine, 0 wrong.
- The first evening in three parts and one ordinary day, played with real keys, in the city and in the earlier village: 0 wrong. The parts start from prepared lives; the evening was not played in one go.
- Two days one after the other with evening and bed, saved and read again (`--two=FOLDER`): 0 wrong.
- Every page by day and night, small and large letters: nothing leaves the screen.
- Sound as it leaves the game, six places: highest peak -13 dB, average -29 to -32 dB.
- `PLAY-NEON.bat` started twice: the title appears, no errors.
- Tests write only to `user://test_*`.

## Speed
`docs/plans/N1-speed.md`. Low, plugged in: 10.8 to 15.2 ms in the middle, 95 of 100 under 20 ms. **On battery it was measured only after the first task**, before neighbours and sound (11.8 to 12.8 ms).
Files in git under `godot/`: 186 MB, plus the engine.

## Other than planned
- Furniture, Old Ember, the cat and small finds are made with our own kit in Python, not in Blender.
- Sir Pixel joins when the core wakes.
- What happens in the evening waits while the player is at home.
- A new day begins at 05:00, not at midnight.

## Not finished
- **Whether it is fun, and whether the music pleases, only a person can say.**
- One street and one house. No other shop can be entered; the noodle bar is a counter outside.
- The games in the letters and the neighbours' games are samples.
- The game is still called Hearth on its title.
- English only. No .exe; that needs a download.
