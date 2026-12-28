# Stage R2: the shared library of models

Pictures: `before-after.png` (six pairs, old on the left), `asset-sheet.png` (painted and bare grey), `before/` and `after/` (same cameras),
`windows-build-wishlist.png` (from the built .exe).

## Made in Blender
- Travel gate (on every world), library, wishlist stand, wooden name signs, a finger post whose arrows point at the real places.
- 8 leafy trees and young trees, 4 bushes, 3 pines, ferns, reeds, toadstools; 4 rocks, a crag, river pebbles, 3 standing stones.
- Crates, apple crate, barrel, sacks, log pile, bench; lamp posts along the village.
- Floating names were removed on Hearth where a wooden sign stands now.

## Faults of R1 fixed
- **Stains in wood and paint:** caused by the way direction images were packed, not by the paint. Packed differently now.
- **Speed:** the window drew every picture with 4x edge smoothing on top of the game's own. That is now for Ultra only.
- **Start-up:** images and models are read on four threads.

## Speed
In a real window (High; only runs that Windows did not slow down behind other windows). "Old" is the game before R1, with its own 4x smoothing:

| Place | Old | Now |
|---|---|---|
| Over the village | 40 to 41 FPS | 46 to 48 FPS |
| At the pad | 44 FPS | 62 to 66 FPS |
| By the fire, by the tree | no steady old number | 73 to 78 FPS by the fire |

**There is no steady window number for Low.**
Drawn in memory, where neither version has the 4x smoothing, the new scene itself is heavier (milliseconds, best of two rounds):

| Place | High old | High now | Low old | Low now |
|---|---|---|---|---|
| Over the village | 12.8 | 18.0 | 7.5 | 14.5 |
| At the pad | 8.5 | 11.2 | 6.2 | 7.5 |
| By the fire | 8.9 | 11.0 | 6.5 | 6.0 |
| At the tree | 8.0 | 9.8 | 4.8 | 5.7 |

Rounds differ by up to half, so treat these as rough. **By this measure the goal of at most 10% slower is missed** in most places.
Meshes drawn over the village: 218, against 90 (goal: no more than before; missed).

| | Before R1 | Now | Goal |
|---|---|---|---|
| Start-up, same runs | 9.9 to 10.4 s | 11.5 to 11.9 s | not slower: missed |
| Images in graphics memory | 16 MB | 208 MB | under 400 MB |
| Images and models on disk | | 207 MB | |
| Windows zip (estimate) | | about 286 MB | under 300 MB, almost used up by one world |

Library (40,000 triangles from close by), wishlist stand (27,000), gate (21,000) and signs (4,000 to 10,000 before the last trim) are over
the limits in the plan. Lighter versions take over from 7 to 12 m.

## Checks
- Unit tests pass: art (14), landing, match, shop.
- Whole automatic run: 200 pictures, no errors, stopped by its time limit near the end. City run: 98 pictures, no errors, also stopped by its limit.
- Shop tour 41 pictures, simple look 5 pictures: no errors.
- Windows build opens and shows the new village. Owner's save file unchanged.

## Still weak
- The next worlds cannot each add this many images: the zip limit would break. Sizes must be cut at the start of R3.
- Standing stones still look blotchy when the sun is low.
- Clouds, far hills and the tent are still old. Pads of other worlds in their own materials come with each world.
- The gate's base stands slightly free of the ground on the steepest spot (Skyhop).
- Shop panels still show the old Copper Acorn.
