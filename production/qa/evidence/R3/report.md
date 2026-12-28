# Stage R3: all of Hearth, the cabin inside, furniture

Pictures: `before-after.png` (pairs, old on the left), `before/` and `after/` (same cameras), `shop-pictures.png`,
`windows-build-lounge.png` (from the built .exe).

## Made in Blender
- **Cabin:** log walls, plank floor, roof with trusses, stone hearth, windows with curtains, door. Sofa, armchair, cat, rugs, library with
  books, trophy cabinet, collection case, cork board, framed wishlist, desk with maps, bed with quilt, television, star table, plants.
- **Star Shop furniture, all ten:** aquarium, jukebox, arcade, telescope, cloud beanbag, planet lamp, bonsai, rocket, piano, star tree. Same ids and prices.
  They stand in the shop too, and the shop's pictures are rendered from them.
- **Keepsakes:** all of them, and the rank crystal.
- **Outside:** tent and camp, old probe, stone shelter, a spring that runs into the pond, soft clouds.
- Pools of lamp light by night, sunbeams with dust by day, soft shade under furniture.

## Speed
Drawn in memory, milliseconds for one picture, old game and new in turn, one or two rounds. Rounds differ, so treat these as rough.

| Place | High old | High now | Low old | Low now |
|---|---|---|---|---|
| Cabin, from the door | 12.4 | 15.2 | 6.0 | 11.3 |
| Cabin, lounge | 14.7 | 13.0 | 5.7 | 8.2 |
| Cabin, from the fire | 14.0 | 16.0 | 5.0 | 11.3 |
| Over the village | 15.3 | 21.4 | 8.5 | 15.8 |
| At the pad | 10.4 | 13.3 | 6.4 | 9.9 |
| By the fire outside | 11.2 | 12.9 | 4.7 | 7.2 |
| At the tree | 10.3 | 10.6 | 4.9 | 6.9 |

**The goal of at most 10% slower is missed in most places, and most on Low.** (Corrected later: the cost was mainly the number of meshes and corners, see `../R3-speed/report.md`.) The cost seemed to be the painted surfaces: hiding the furniture and walls
brings a cabin picture from 16.5 to 7.6 ms. The old cabin was measured once, before the lighter meshes went in. No new window measurement was made in R3.

| | Before R1 | R3 | Goal |
|---|---|---|---|
| Start-up, same runs | 9.3 s | 11.1 s | not slower: missed |
| First step into the cabin | not measured | 0.9 to 2.3 s, behind the dark veil | |
| Images and models on disk | | 194 MB | |
| Windows zip (built and measured) | | 259 MB | under 300 MB: met |

Start-up was 14.3 s until the cabin's files were moved to load after the game is up.

## Checks
- Unit tests pass: art (20, six new), landing 6, match 9, shop 5.
- Whole automatic run: 175 pictures, no errors, **stopped by its time limit before the end**.
- Shop tour: 16 pictures, no errors, also stopped by its limit. Simple look and old look of the cabin: no errors.
- Windows build opens and shows the new cabin. Owner's save file unchanged.

## Still weak
- Speed on Low, see above. Best next step before another world.
- Far hills are still the old shapes. The standing stones still look blotchy in a low sun.
- Clouds are easy to see from the air, few and faint from the ground.
- Ships other than the Copper Acorn, and the shop building itself, are still old. They belong to later stages.
