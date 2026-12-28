# M4 report: Lumen, Game Match arena and catalog monolith

2026-12-24. Status: finished, waiting for the owner. Backup before the work: `backups/2026-12-24_pre-M4.tar.gz`.

## What to look at

- `round_step_by_step.jpg`: a full Game Match round, 14 steps. Full pictures in `round/`.
- `compare_lumen.jpg`: sketch, concept, before and after. More in `places/`, `space/`, `landing/`, `film/`, `simple/`, `before/`.

## What was built (`game/cozy/lumen.py`)

- **Arena**: three round stone steps with brass, a pedestal, a floating sword, a floating game card in a gold frame, a plain arrow on the left and an arrow with a heart on the right.
- **Crystal crown**: seven large spires, violet at the foot and cyan at the tip, behind the arena. The landing glide now passes over it.
- **Catalog monolith**: CATALOG title, 3 by 4 icons from the existing covers, a small ship turning between two arrows.
- **Inside Game Match**: same stones, pedestal, frame, arrows and crystals. PASS and WISHLIST, dark and hard to read before, are readable. The game's name has a dark plate behind it.
- **Catalog hall**: the new gold frame, camera one metre further back. The text "EVERY GAME IN THE GALAXY" was removed: it stood behind the middle card and the page already has a title.
- **Moved**: Mystery Comet to bearing 34 (planned); Hidden Gems cave to bearing 322 (not in the plan: it hid the crown). Boulders in front of the telescope moved aside.

## Game Match rules and controls: unchanged

- `game/cozy/game.py`, where the choice is recorded, is identical to the version before M4. In `stages.py` only looks changed (compared line by line).
- `tests/unit/match/test_match_rules.py`: 6 tests, written and passed before the rebuild, pass after it.
- In the game: mouse right, mouse left, D, left arrow, a fifth swipe and Esc all worked, on High and in simple mode.

**Old bug found, not fixed: one swing can count for two cards.** When frames are very slow, the end of the same swing is applied to the next card,
which is then recorded before the player has seen it. The version before M4 does it too (`checks/previous_version_round.txt`: 29, 31, 33 swipes after
two swings). It shows in steps 5 and 6 of the step-by-step sheet, where a second card flies to the portal; saving test pictures is what slowed the frames there.
A one-line fix was tried (forget the swing once it has counted): each swing then counted once in two runs. It was taken out again because the plan says no change
to the controls. It is the owner's choice.

## Checks

- Lumen views, round, catalog, space, ground, welcome film, simple mode: exit 0, no tracebacks (`checks/`).
- Automatic landing on Lumen: from the side, far, near and behind, all landed. `tests/unit/landing`: 3 tests pass, now with the crown included.
- Telescope, Mystery Comet and Hidden Gems: E was pressed at each one and each opened (`checks/h1.txt`, `places/p_*.png`).
- Not rerun: hall doors, cities, shop. The space, ground, film and landing runs were made before the last change (one line in `stages.py`, removed again).
- The owner's save is unchanged (checksum).

## Frame rate, High, 1600x900, on battery

Previous version and today's run in turn (old, new, new, old), alone. Averages of four samples. Under 10% is noise.

| Scene | Before M4 | M4 |
|---|---|---|
| Hearth (unchanged) | 43.0 | 40.9 |
| Lumen | 39.6 | 39.6 |
| Inside Game Match | 50.2 | 48.0 |
| Inside the catalog | 40.3 | 42.3 |

Start-up 12.1 s before, 12.3 and 12.8 s now. Memory after start 860 MB, now 860 to 862.
**Still owed since M3: a run with the charger plugged in, against M0 and M2.**

## Limits (triangles)

| Part | Built | Limit |
|---|---|---|
| Crown | 2,988 | 12,000 |
| Arena with card and arrows | about 4,300 | 10,000 |
| Monolith | 2,544 | 8,000 |
| Decor, all planets | 577,847 | 600,000 |

## Known, left for later

- From the pad the turning ship covers part of the lowest icon row, and the foot of the monolith is behind a rise.
- The letters of CATALOG are slightly wider than the top of the slab.
- The sword's guard touches the card frame from some angles.
- The crown looks flatter and more blue-green in daylight than in the concept. The cave has no cyan glow yet.
- Hidden Gems cave, inside: the big HIDDEN GEMS text is partly behind the middle card.
