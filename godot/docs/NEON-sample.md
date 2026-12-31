# The neon street: a sample of the new look

Asked for on 2026-12-31: the game takes place inside a computer, the people come from computer games, a cyberpunk city at night. The game stays calm and cozy.
This is a sample only: one street, one walker, one neighbour, one capsule to live in. Nothing of the game before was changed; it still opens with `PLAY-HEARTH.bat`. The sample opens with `PLAY-NEON.bat`.

## What is there
- A wet street with real reflections, rain, lanterns, hologram signs, a city on the horizon, a net of light in the sky; behind us the road comes apart into cubes.
- An open noodle stall, arcade, potion shop and robot repair, to look into (one can sit at the noodles, the others have no doors yet).
- A square with a core of light to sit around, a tree of pixels, and Sir Pixel, a knight made of cubes, who talks.
- Our own capsule: walk in, bed, desk, plants.
- Slow music of our own. All pictures, models, signs and sounds are made by scripts in this folder; nothing was downloaded.

## What is not there
No days, friends, gifts, pockets, journal or saving. Those exist in the game before and would be moved over if this look is chosen.

## Measured (laptop on battery, 1600x900, limit 22.5 ms)
95 of 100 frames under: street 20.4, noodles 17.3, square 17.8, looking back 21.2 ms.

## Where things are
`godot/neon/` scene, shaders, `signs.json`, `words.json` · `godot/tools/make_neon.py` street, city, fish, flyer · `godot/tools/make_neon_sounds.py` music · `art/folk/folk_neon.py` the two people (Blender)
Pictures and checks: `-- --shots=FOLDER`, `-- --walk=FOLDER` (27 checks), `-- --bench` after `res://neon/street.tscn`.
