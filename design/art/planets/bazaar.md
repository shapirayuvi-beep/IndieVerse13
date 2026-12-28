# Bazaar: Points Shop

> **Status**: approved by the owner on 2026-12-23 (M1 gate) · **Built in**: M5 · **Rules**: `design/art/art-bible.md` §21

**A desert market town at late afternoon, built around a dome with a star on it.**

Feeling: sunny, generous, busy but not loud.

## Signature landmark
Star Shop: striped sandstone hall with a ribbed violet dome, 20 m to the top of its gold star, 24 m across with its stepped awnings.

- **From orbit**: A round dome with a star standing clear of it. The star is 5 m across so it survives the distance.
- **From the pad**: Dome in the middle with a lit arched door; two small shop fronts on each side, an open square between them.

## The world around it
| Part | Direction |
|---|---|
| Ground | Smooth wind-shaped sand with soft ripples near the village; layered sandstone shows on the mesas. |
| Plants | Cactus in three shapes (barrel, column, paddle) in small groups, dry bushes. Wide empty sand between them. |
| Buildings | Rounded clay corners, stone base, small deep windows, striped awnings in brick and cream. |
| Light | Star and door in warm gold. Each shop front has one lamp colour: hangar white, paint workshop rose, furniture amber, trails violet. |
| Story spots | Windmill and camp on the way out; two mesas on the skyline, lower than the star. |
| Avoid | The clutter of the shop concept, and its cross. At most three props in front of each shop. |

## What changes from today
- Dome building gets its bevels, trim and arches
- Four small shop fronts added around the square
- The teleport gate moves to bearing 34, across the pad. Today it stands inside the shop (a bug)
- Prices and items stay exactly as they are

## Facts from the code
Palette, sky colours, fog, water and rings stay. The last two rows show what is there today.

| Fact | Value |
|---|---|
| Radius | 32 m |
| Ground low, high, rock, accent | `#bf935c`, `#e2c288`, `#9a6e4a`, `#c4503e` |
| Sky top, horizon; air | `#c98a58`, `#fbe0b0`; `#f6cf98` |
| Fog | 0.009 |
| Water | none |
| Ring | none |
| Neighbour in the sky | `#f29e61` to `#ffcc8c`, 22 degrees up |
| Hall behind the door | The Star Shop |
| Landmarks and story spots today | mesa, mesa, windmill, probe, camp |
| Props today | cactus, rock group, rock, tent, bush |

Before pictures: `production/qa/evidence/M0/terrain/t_bazaar_orbit.png`, `production/qa/evidence/M0/views/v_bazaar_0.png`, `production/qa/evidence/M0/tour/60_lm_bazaar.png`
