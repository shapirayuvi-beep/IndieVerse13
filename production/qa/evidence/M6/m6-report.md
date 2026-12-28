# M6 report: galaxy hub and space

2026-12-24. Status: finished, waiting for the owner. Backup before the work: `backups/2026-12-24_pre-M6.tar.gz`.

## What to look at

- `orbit_all_worlds.jpg`: all nine worlds from space, no words on screen. `compare_orbit.jpg`: before and after, same places.
- `flight_sequence.jpg`: a trip on autopilot and one flown by hand. `arrivals.jpg`: coming in to every world.
- `compare_map.jpg`: the galaxy map before and after, with the concept. `shapes_black.jpg`: the nine shapes in black.

## What was built (`game/cozy/space.py` is new)

- **Air round each world**: a soft glow, thick at the ground and thinning to nothing. It replaces the hard-edged glass ball, so landmarks stand clear.
- **Rings** (Bloomfall, Tessera, Ironpeak): now round the planet's waist, leaning. They no longer cut across the landmark.
- **Arrival**: the autopilot comes in low in front of the pad with the landmark upright ahead (it used to drop from straight above). Dust ring and landing sound also under the autopilot, soft streaks when entering the air fast. The name sign over the pad is hidden while flying; the big name in space fades as you get close.
- **Light in space**: the ship and the rock belt were black or dark by mistake. Both are now lit by the sun.
- **Galaxy map**: every world is a picture of itself with its landmark on top. Point at one for a large picture, its building and a line about it; click to fly, as before. The small round map shows the same pictures, without names.
- `game/tools/render_worlds.py` draws those pictures from the game's models (`game/assets/map/`, nine files). **Run it again after M7.**

Flight controls, speeds, hand-flown physics and the automatic landing glide were not changed.

## Exit check: each planet named from its shape, HUD cropped

My own judgement from the pictures; nobody else has been asked to name them.

- In colour: all nine can be told apart by their landmark.
- In plain black: clear for Hearth, Lumen, Bazaar, Ironpeak and Kettle. Weaker for Hollowmoon (a round head with a slab, no eyes), Bloomfall (the arch melts into the hills behind it), Tessera and Skyhop.
- Kettle, Tessera and Skyhop still have their old halls; their final landmarks are M7.

## Checks

- `tests/unit/landing`: 6 pass, 3 of them new: on all 72 trips, each with four landmark sides, the autopilot stays clear of the sun and every other world, never dips into the ground, and ends in front of the pad. `tests/unit/match` 6 pass, `tests/unit/shop` 5 pass.
- In the running game: nine autopilot arrivals, one full autopilot trip, one hand-flown approach to Ironpeak and the automatic landing on Bloomfall from several sides, all landed.
- Map: pointing at a world and clicking one were sent as button events, not with a real mouse.
- Tessera's welcome film, the doors of Bloomfall and Ironpeak, ground tour, starlights, simple mode: no tracebacks, exit 0. The Bloomfall door run took pictures up to coming back out.
- After those runs only the tilt of Ironpeak's and Tessera's rings was changed; both were photographed and landed on again.
- Not rerun: halls, cities, Game Match. The owner's save is unchanged (checksum).

## Frame rate close above a world, High, 1600x900, on battery

Average of two samples, one run of each version.

| World | Before M6 | M6 |
|---|---|---|
| Ironpeak (second run, final rings) | 35.4 | 37.7 |
| Tessera (final rings) | 34.4 | 35.4 |
| Bloomfall | 33.9 | 36.0 |
| Skyhop | 35.6 | 36.7 |
| Hearth | 36.6 | 38.5 |

Not slower; the differences are under the 10% noise level. Start-up 13.5 s before, 13.2 s now.
**Still owed since M3: a run with the charger plugged in, against M0 and M2.**

## Known, left for later

- Bloomfall's ring no longer crosses the sky overhead from its village; it now lies low.
- Hollowmoon's skull faces away from the sun, so from the middle of the system you see its back. The autopilot arrives at its face.
- The whole map screen gets its final look in M8.
