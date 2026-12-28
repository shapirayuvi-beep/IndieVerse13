# Lumen: Discovery

> **Status**: approved by the owner on 2026-12-23 (M1 gate) · **Built in**: M4 · **Rules**: `design/art/art-bible.md` §21

**A quiet observatory garden at dusk, where every light might be a game you have not met.**

Feeling: curious, hushed, luminous.

## Signature landmark
Game Match arena in front of a crown of five to seven crystal spires, tallest 22 m; the catalog monolith (7 m) to the right of the arena.

- **From orbit**: A fan of sharp spires, tall in the middle. Crystal is the only sharp shape on this planet, so it stands out against soft hills.
- **From the pad**: The round arena with the floating card and its two arrows, the monolith to the right, spires rising behind and to one side. The ringed giant is in another part of the sky.

## The world around it
| Part | Direction |
|---|---|
| Ground | Muted violet, smooth like worn stone, with paler lilac on the tops. Remove the pale triangles scattered on it today. |
| Plants | Bulb plants in cyan, low lilac moss mounds, small crystals in groups of three. No trees. |
| Buildings | Dark violet stone with thin brass bands; round steps; nothing square except the monolith. |
| Light | Cyan from inside the crystals, strongest at the tips; warm gold only on the card, arrows and monolith screen. |
| Story spots | The ruined tower and probe stay on the far side. Telescope on a rise, Hidden Gems cave with a cyan mouth. |
| Avoid | White crystals: their large faces are blown out today. Body colour stays saturated, only the edge line is pale. |

## What changes from today
- The arena moves to the far side of the village (bearing 214, 12 m from the pad), where the big crystals stand today; the crown stands behind it at bearing 240, 22 to 25 m out
- The catalog monolith stands at bearing 179, 15 m from the pad; the Mystery Comet beacon moves to bearing 34 so it does not block it
- The walk-up points move with them; the smaller crystal cluster joins the crown
- Catalog kiosk becomes the monolith
- No change to Game Match rules or controls

## Facts from the code
Palette, sky colours, fog, water and rings stay. The last two rows show what is there today.

| Fact | Value |
|---|---|
| Radius | 30 m |
| Ground low, high, rock, accent | `#3a376a`, `#6c62b2`, `#2e2a4c`, `#8ee4e0` |
| Sky top, horizon; air | `#2e2666`, `#c49ad6`; `#b6a8f2` |
| Fog | 0.012 |
| Water | none |
| Ring | none |
| Neighbour in the sky | `#7a61c7` to `#c7a8f2`, 18 degrees up, ringed |
| Hall behind the door | none |
| Landmarks and story spots today | crystal, crystal, tower, probe, sign, cave |
| Props today | crystal, bulb plant, rock group, monolith |

Before pictures: `production/qa/evidence/M0/terrain/t_lumen_orbit.png`, `production/qa/evidence/M0/views/v_lumen_0.png`, `production/qa/evidence/M0/tour/60_lm_lumen.png`
