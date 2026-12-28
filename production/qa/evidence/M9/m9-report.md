# M9 report: animation and polish

2026-12-24. Status: finished, waiting for the owner. Backup before the work: `backups/2026-12-24_pre-M9.tar.gz`.

## What to look at

- `teleport.gif`, `out.gif`, `board.gif`, `panel.gif`: old and new side by side, moving. They play at a rough speed, not the exact one.
- `strip_transitions.jpg`: stepping out, boarding, teleport, the mystery comet, frame by frame.
- `strip_world.jpg`: autopilot, water, wind.
- `before/` and `after/`: every recorded frame.

## What changed

- **Ship**: the hull leans into turns, lifts its nose on a push, floats gently when slow and settles on its legs after landing. The engine flame grows and shrinks smoothly. Wing lights swell instead of blinking.
- **Autopilot**: turns in curves instead of snapping, and starts the landing gently.
- **Camera**: glides between your eyes and the ship when you board or step out. Stepping out used to be a cut.
- **Teleport**: a dark veil in the colour of the world you go to. It used to be a full white screen.
- **Sky**: when the ship leaves or enters a world's air, the sky follows over about a second.
- **Water**: the grid pattern in the distance is gone; waves bend and come in groups.
- **Wind**: gusts travel over the land; leaves, flowers and grass bend, with their feet fixed. Clouds and floating rocks ride slowly up and down. This is subtle, and hard to see in still pictures.
- **Fire and lamps**: slow, soft unrest instead of random flicker.
- **Panels and messages** fade out instead of vanishing. The big maps fade in.
- **Photo safari and comet**: the white flash is now a soft dim and a weak glow.

Rules, prices and controls were not changed.

## Nothing flashes: measured

Brightness of the whole screen, 0 black to 1 white. One recording each, old and new.

| Moment | Before | After |
|---|---|---|
| Teleport, brightest | 0.95 | 0.62 |
| Comet landing, brightest | 0.91 | 0.70 |
| Autopilot, fastest turn | 202 to 790 degrees/s | 64 to 159 degrees/s |
| Autopilot, landing starts at | 19 to 30 m/s | 1 to 4 m/s |

The autopilot rows are ranges, because they depend on the frame rate: 2 old runs, 3 new runs.

Quick changes to dark remain, once each: the teleport veil (0.33 in a quarter second) and the shade behind a panel (0.41).
Leaving a world's air can still change the screen by 0.11 to 0.22 in a quarter second, much like before (0.20 to 0.28).

## Frame rate, High, 1600x900, plugged in

Old and new in turn, twice each; averages of four samples. Under 10% is noise.

| Village | Before M9 | M9 |
|---|---|---|
| Hearth | 46.6 | 47.8 |
| Bloomfall | 42.5 | 44.6 |
| Tessera | 41.6 | 43.3 |

No measurable change. The other villages, halls and cities were not measured.

## Checks

- Unit tests: landing 6, match 6, shop 5 pass.
- Exit 0 and no tracebacks in 26 game runs: title, pause, map, space, landing on Skyhop, nine villages, Tessera's door, Lumen, buying, shop, a welcome film, simple mode, six halls and six cities with their mini-games. Hand flying and the panels ran in two more.
- The owner's own save file is unchanged.

## Left as is

- The pause menu still closes at once, without a fade.
- Game Match can still count one fast swing for two cards on slow frames (old bug, waiting for the owner's answer).
