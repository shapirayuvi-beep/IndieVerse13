# Tessera: Puzzle Nebula

> **Status**: approved by the owner on 2026-12-23 (M1 gate) · **Built in**: M7 · **Rules**: `design/art/art-bible.md` §21

**A clear, cool world where old machines still solve themselves when nobody is looking.**

Feeling: precise, calm, clever.

## Signature landmark
Clockwork Observatory, a 14 m dome with a great tilted brass ring, and a slowly turning puzzle cube held above it (24 m in all).

- **From orbit**: A cube on its corner above a tall narrow dome, with a ring breaking the outline on both sides. The only planet where something floats clear of the ground at the top.
- **From the pad**: Round door with a gear frame, dome above, the cube turning against the sky.

## The world around it
| Part | Direction |
|---|---|
| Ground | Smooth teal ground with thin inlaid lines that lead to the door. The only planet with drawn lines. |
| Plants | Pale gold bulb plants and low round shrubs in regular rows, as if planted by a gardener. |
| Buildings | Cut slabs with crisp edges and a pale edge line; brass gears; glowing seams. |
| Light | Pale gold in the seams and in the cube's joints. Cool sun everywhere else. |
| Story spots | The floating slab ring stays as the second landmark, further out. Stacked stones mark the shore. |
| Avoid | Scattered cubes hiding the big one: today a slab fills the orbit view. Small cubes stay under 1.5 m. |

## What changes from today
- The cube comes down from 30 m to sit just above the dome
- Far fewer loose cubes

## Facts from the code
Palette, sky colours, fog, water and rings stay. The last two rows show what is there today.

| Fact | Value |
|---|---|
| Radius | 25 m |
| Ground low, high, rock, accent | `#285e66`, `#4ea29c`, `#2c4a52`, `#eee0a6` |
| Sky top, horizon; air | `#1e5560`, `#bde4d8`; `#8ee0d4` |
| Fog | 0.010 |
| Water | yes |
| Ring | yes |
| Neighbour in the sky | `#5cb2b8` to `#cce6d1`, 22 degrees up, ringed |
| Hall behind the door | The Clockwork Observatory |
| Landmarks and story spots today | monoliths, stacked, crystal, probe |
| Props today | cube, monolith, crystal, bulb plant, rock group |

Before pictures: `production/qa/evidence/M0/terrain/t_tessera_orbit.png`, `production/qa/evidence/M0/views/v_tessera_0.png`, `production/qa/evidence/M0/tour/60_lm_tessera.png`
