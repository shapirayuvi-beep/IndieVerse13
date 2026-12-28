# Speed stage after R3 (2026-12-25)

Asked for by Yuval: speed first, mostly Low, without spoiling the look. **Much faster than R3, but the 10% goal is not met everywhere.**

## Numbers
Drawn in memory, milliseconds for one picture, best of three rounds, old game (before R1) and now in turn, on mains power. R3 is from its own report, one or two rounds.

| Place | High old | High R3 | High now | | Low old | Low R3 | Low now | |
|---|---|---|---|---|---|---|---|---|
| Cabin, from the door | 10.9 | 15.2 | 12.3 | +13% | 5.4 | 11.3 | 6.4 | +19% |
| Cabin, lounge | 11.2 | 13.0 | 10.6 | -5% | 5.4 | 8.2 | 5.0 | -7% |
| Cabin, from the fire | 11.8 | 16.0 | 11.8 | 0% | 5.7 | 11.3 | 5.8 | +2% |
| Over the village | 14.0 | 21.4 | 16.8 | +20% | 8.7 | 15.8 | 9.9 | +14% |
| At the pad | 9.6 | 13.3 | 12.2 | +27% | 4.9 | 9.9 | 7.9 | +61% |
| By the fire outside | 10.5 | 12.9 | 11.8 | +12% | 5.0 | 7.2 | 7.0 | +40% |
| At the tree | 8.8 | 10.6 | 10.5 | +19% | 4.1 | 6.9 | 6.1 | +49% |

- **Goal of at most 10% slower on High: met in two places of seven.** On Low the cabin is close; outdoors is not.
- Meshes in the picture: over the village 236 -> about 146 (goal 90, missed), at the pad 115 -> 85. Cabin in all 126 -> 87 on High, 80 on Low.
- Start-up: old 9.8 s, now 11.1 s, one clean pair only. As in R3, goal missed.
- Zip about 275 MB by a trial packing (R3: 259). Goal of 300 met. `game/dist` was not touched.
- The time for the first step into the cabin was not measured cleanly.
- The PC slows by about three times when it gets hot or runs on battery. Rounds taken then were thrown away, except that other programs were open throughout.

## What was done
- `cozy/melt.py` joins copies of models outdoors and in the cabin, all lamp glows are one mesh, words on the cabin's signs and the key hints are joined.
- The triangles of every model are stored in a better order (`build_art.py`): the card computes about half as many corners. All 535 meshes were compared: same triangles.
- Other worlds use fewer triangles seen from afar. Low takes lighter meshes nearer. The cabin floor uses its lightest mesh everywhere.
- R3's report said painting was the main cost. That was wrong: it was meshes and corners.

## Checks
- Pictures from the same cameras: no loss seen on High or Low; differences are grass and dust that move. Medium photographed too, no errors.
- Unit tests pass: art 28 (8 new), landing 6, match 9, shop 5.
- After the last change: shop tour, 41 pictures, and the full automatic run, 352 pictures, both to their end without errors.
- The simple look (for weak graphics cards): photographed, no errors.
- Old look, and the Windows build with the new look: open and draw without errors. Yuval's save file unchanged.

## What is left
The rest is spread over many small things: the ship, the surfaces' light, the joined models. Going further means a softer picture on Low or plainer light there.
