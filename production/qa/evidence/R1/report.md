# Stage R1: one corner of Hearth, before and after

Pictures: `before/` and `after/` (same cameras, 11 views), `before-after.png` (six pairs, old on the left), `ship-paints.png`
(the eight paint jobs), `windows-build-cabin.png` (from the built .exe; the teal shape is another ship parked by the test save).

## Made in Blender
Great tree with lookout, ladder and swing; cabin outside; campfire; landing pad; the Copper Acorn; the badger traveller; young trees,
bushes; ground images. Grass and flowers are made in the game.

## Speed (before R1 = `backups/2026-12-24_pre-R1.tar.gz`)
Drawn in memory with no window, four rounds in alternating order, best of each, milliseconds per picture on this PC (Intel graphics).
The figures include the cost of waiting for the card, so compare them with each other, not with the frame rate in the window.

| Place | High before | High now | Low before | Low now |
|---|---|---|---|---|
| Over the village | 19.1 | 22.8 (+19%) | 10.7 | 12.9 (+21%) |
| At the pad | 15.3 | 17.4 (+14%) | 7.9 | 9.4 (+19%) |
| By the fire | 15.9 | 19.1 (+20%) | 8.1 | 10.2 (+26%) |
| At the tree | 14.2 | 16.5 (+16%) | 7.5 | 9.1 (+21%) |

**The goal of at most 10% slower was missed.** No single thing is to blame: grass, ground, leaves and models each take a little.
An early run in a window in front, before the later savings, gave 39 to 48 FPS on High (old look 47 to 61). It was not repeated
at the end, because other windows kept covering the game.
Private memory at the same places: about 0.97 GB, against 0.79 GB before (same early run). Images 53 MB and models 19 MB on disk.

## Checks
- Unit tests pass: art, landing, match, shop.
- Whole automatic run with the new look: 193 pictures, no errors; stopped by a 440 s time limit near its end, not by a fault.
- Shop tour, simple look, all eight paint jobs, and the Windows build with four views: no errors.
- With `COZY_ART` off the old look is still there. The owner's save file is unchanged.

## Still weak
- Wood and paint show small hard-edged stains close up.
- The ground beside the paths is plain where no grass grows.
- Library, wishlist stand, gate, clouds, pines and distant hills are still old and now stand out. They are stage R2 and later.
- The ship pictures in the shop panels still show the old Copper Acorn.
