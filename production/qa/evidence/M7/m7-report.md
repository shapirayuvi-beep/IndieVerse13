# M7 report: remaining planets, halls and cities

2026-12-24. Status: finished, waiting for the owner. Backup before the work: `backups/2026-12-24_pre-M7.tar.gz`.

## What to look at

- `compare_planets.jpg`: Hearth, Kettle, Tessera and Skyhop, before and after.
- `compare_halls.jpg`: the six halls. `compare_cities.jpg`: the six cities, three places in each.
- `doors/`: walking into the three new landmarks and out again.

## What was built

- **Landmarks** (`fourworlds.py`, `homestead.py`): the teapot tea house, the observatory with its ring and turning cube, the stepped tower, Hearth's old tree. Also new village pieces and small landmarks.
- **All rooms and cities** (`fine.py`): boxes get bevels, cones and balls are smooth, roofs are tiled, trees have leaves.
- **Halls** (`interiors.py`): fireplaces, curtains, armchairs, chandeliers, a piano, statues, telescope, market awnings, floating islands and one arched gate style. The horror house now has pools of candle and window light, so its shapes can be seen. Glare removed elsewhere.
- **Cities**: new skies, mountains and spires instead of flat grey slabs, new small landmarks, smooth ground in The Wildlands.
- **Hall doors** (`ahead.py`): the hall is built a little per frame while you walk on its planet, and its city while you look round the hall.
- The nine galaxy map pictures were drawn again.

Colliders were added for the new furniture, and trees are kept clear of the valley gate. Mini-game rules, prices and controls were not changed.

## Hall doors: longest stop on entering

After: 5 seconds after arriving on the planet, one run. Before: first entry.

| Hall | Before | After |
|---|---|---|
| Horror | 2.06 s | 0.10 s |
| Open world | 2.12 s | 0.05 s |
| Star Shop | 1.27 s | 0.32 s |
| PvP, cosy, puzzle, platformer | not measured | 0.05 to 0.07 s |

Entering within about a second of arriving still stops: horror 0.63 s, open world 0.35 s, Star Shop 1.26 s. While a hall or city is being built there are single frames of up to about 0.19 s.

## Frame rate, High, 1600x900, plugged in

This is the plugged-in run owed since M3. Average of two samples from one run of each version. Under 10% is noise.

| Village | M0 | M2 | M6 | M7 |
|---|---|---|---|---|
| Hearth | 51.6 | 52.0 | 51.0 | 48.2 |
| Lumen | 49.5 | 51.8 | 48.9 | 48.2 |
| Bazaar | 46.5 | 47.8 | 48.7 | 46.0 |
| Ironpeak | 51.1 | 51.3 | 49.0 | 50.6 |
| Hollowmoon | 54.0 | 53.0 | 53.2 | 51.2 |
| Bloomfall | 48.3 | 48.1 | 46.6 | 47.5 |
| Kettle | 48.9 | 48.8 | 49.8 | 49.2 |
| Tessera | 47.0 | 45.5 | 46.2 | 44.3 |
| Skyhop | 50.5 | 49.7 | 48.6 | 48.0 |

Seven of the nine are lower than M0, by 1% to 7%. Each is inside the noise, but the direction is the same, so M10 should look at it.

| Place | M6 | M7 |
|---|---|---|
| Horror hall | 41.0 | 42.1 |
| Hollow Town | 45.7 | 47.0 |
| Open world hall | 40.5 | 51.0 |
| The Wildlands | 9.1 | 48.2 |
| Star Shop | 48.3 | 54.0 |

- The village numbers are without the hall being built. With it, earlier runs showed about 37 in Kettle, Tessera and Skyhop until the building ends, roughly 20 seconds.
- Hollow Town dropped to 38 during the work because its faint moonlight switched on shadows; fixed and measured again.
- Not measured: the other four halls and the other four cities.
- Start-up: 9.4 s in M6, 11.0 s now.

## Checks

- Unit tests: landing 6, match 6, shop 5 pass. The landing test now also covers the three new landmarks (its table needed their sizes).
- Ran with exit 0 and no tracebacks: six halls and six cities with their mini-games, three landmark doors, planet views, welcome film, ground tour, Lumen, Bazaar, Star Shop, space, landing on Skyhop, map, title, pause, simple mode.
- After those runs the far mountains were moved out of the cities, trees cleared at the valley gate, and Hollow Town's shadows switched off. The horror, PvP, puzzle and open cities and the open hall were run again.
- The owner's save is unchanged (checksum).

## Triangles

- Small props of all nine planets: 596,946 of 600,000. There is almost no room left.
- Small landmarks per planet are over the 12,000 limit on Hearth (33,396), Kettle (32,818), Bloomfall (21,282), Skyhop (19,049), Tessera (16,958), Ironpeak (14,422) and Lumen (12,396).

## Known, left for later

- People in the cities are still simple block figures.
- Prism City's streets and Bounce Town's flag tower changed only a little.
- Unused old shape functions: `old_camp`, `old_probe`, `monolith_ring`, `stacked_stones`, `hoodoo_platform`, `puzzle_cube`, `kiosk_frame`, `shelf`, `portal_frame`. Not deleted.
- The Game Match bug (one swing can count for two cards on slow frames) is still there.
