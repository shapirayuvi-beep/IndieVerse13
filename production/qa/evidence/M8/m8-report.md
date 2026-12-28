# M8 report: UI, HUD and title

2026-12-24. Status: finished, waiting for the owner. Backup before the work: `backups/2026-12-24_pre-M8.tar.gz`.

## What to look at

- `compare_title_menus.jpg`: title, settings, pause, help, HUD on foot and in flight, tip card, message, planet film.
- `compare_panels.jpg`: 18 panels. `compare_maps_play.jpg`: galaxy map, city maps, Game Match, catalogue, mini-games, shop.
- `before/` and `after/`: the same screens at full size, all six city maps included.
- `window-shapes/`: a wide window (1720x720), an old 4:3 window (1024x768) and simple mode.

The before and after pictures are not of one save: points, rank, ship and offered games differ. That is not a design change.

## What changed

- **One plate** for side cards, tip cards, recipe card and map cards: deep violet, thin double gold frame.
- **Panels** are as tall as what is in them. The gold line sits under the title and no longer crosses the text or the cards. Help has gold headings.
- **Keys** are drawn as small keys everywhere, on a soft dark band, so they read over bright ground.
- **Text** in the corners is larger and bolder.
- **Pause and settings**: the hard edge down the screen is now a soft shade. "Land by itself in a planet's air" ran into its arrows and is now "Automatic landing".
- **City maps**: in a city, the map shows the city at full size. Place names sit on dark plates and stay inside the frame.
- **Messages** appear under the corner names instead of over them. Long minimap lines wrap and stay in the window.
- **Campfire**: the rank name no longer overlaps its bar.

Rules, prices and controls were not changed.

## Opening time, first opening

Extra time over the normal frames, on battery, one run each. Later openings take 0.02 to 0.12 s.

| Screen | Before | After |
|---|---|---|
| Galaxy map | 1.29 s | 0.08 s |
| Pause | 0.52 s | 0.11 s |
| A game's page | 0.54 s | 0.04 s |
| Star map | 0.51 s | 0.07 s |
| Journal | 0.48 s | 0.08 s |
| Campfire | 0.64 s | 0.16 s |
| Help (opened first, 6 s after the start) | 0.59 s | 0.50 s |
| Library | 0.21 s | 0.48 s |
| Music | 0.05 s | 0.27 s |

The common pictures are painted a little per frame during the first seconds of play. Library and music are slower the first time, because their panel now has its own size.

## Frame rate, High, 1600x900, on battery

The PC was on battery, so these numbers cannot be compared with the M7 table. Both versions were run in turn, twice each; averages of four samples. Under 10% is noise.

| Village | Before M8 | M8 |
|---|---|---|
| Hearth | 40.5 | 41.7 |
| Bloomfall | 40.0 | 40.1 |
| Tessera | 37.1 | 36.3 |

No measurable change. The other six villages, halls and cities were not measured. A plugged-in run is still to be done.

## Checks

- Unit tests: landing 6, match 6, shop 5 pass.
- Exit 0 and no tracebacks: title, pause, panels, galaxy map, space, landing on Skyhop, Tessera's door, Lumen, Bazaar buying, Star Shop, two welcome films, simple mode, two window shapes, six halls and six cities with their mini-games.
- The owner's save is unchanged (checksum).

## Known, left for later

- The names and prices on the small game cards are still small, and so are the map's travel buttons.
- Two cities have places with the same or nearly the same name on the map: The Gearworks twice in Prism City, Cloud Steps and The Cloud Steps in Bounce Town.
- World signs and planet names can still pass behind the corner texts.
- The Game Match bug (one swing can count for two cards on slow frames) is still there.
