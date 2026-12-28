# M3 evidence: landmarks as doors (2026-12-24)

Sketch, concept, before and after on one sheet: `compare_hollowmoon.jpg`, `compare_ironpeak.jpg`, `compare_bloomfall.jpg`.
Full-size pictures are in the folder of each planet: front, back, pad, path, door, inside, out, and three views from space.

## Exit criteria

| Criterion | Result |
|---|---|
| Each door entered and left in the autotest | Passed on Hollowmoon, Ironpeak and Bloomfall: walk from the pad with W, enter with E, leave. Also passed in simple mode (`simple/`) |
| Readable from orbit | By eye: sword and lotus from every view tried. The skull reads from the front; from behind it is a rounded rock with a gravestone |

The hall doors of Kettle, Tessera, Skyhop and Bazaar were entered and left too (`other_doors/`). Hearth and Lumen have no hall door.

## Other checks

- Landing: `tests/unit/landing/test_landing_glide.py`, 3 tests passed (the glide clears each landmark by at least 1.5 m and ends over the pad).
  In the game, only on Ironpeak: three automatic landings, from the side, far and near, all landed (`landing/`).
- Space, ground, pause and settings runs: exit 0, no tracebacks (`checks/`). Halls' cities, shop and Game Match were not rerun.
- The owner's save is unchanged (checksum).
- Some door and landing runs hit their time limit when several ran together; each unfinished part was rerun to the end.

## Frame rate, High, 1600x900

**The PC was on battery**, so these numbers cannot be compared with the M0 and M2 tables. Instead the M2 backup and today's version
were run in turn (old, new, new, old), two samples a run. Averages of four samples:

| Scene | M2 version | M3 |
|---|---|---|
| Hearth (unchanged) | 41.4 | 40.9 |
| Ironpeak | 39.5 | 38.9 |
| Hollowmoon | 40.2 | 45.6 |
| Bloomfall | 35.8 | 41.2 |

The M2 averages for Hollowmoon and Bloomfall each include one low sample (31.5 and 27.1). Without it they are 43.1 and 38.7.
No drop over 10% seen. **Still to do: the plugged-in run against the M0 baseline.** An earlier nine-planet run
(`perf/planets_on_battery.json`) fell to 9 FPS on every planet in its second round while the window was not in front; that round is not used.

Start-up on battery, one run each: 10.4 s before, 12.2 s now. Memory after start: 850 MB before, 859 now.

## Limits

- Decor, all planets: 577,849 triangles, unchanged (limit 600,000). This counter does not include the landmark buildings.
- Signature landmarks, proposed limit 30,000 each, **not met**: skull about 37,800, sword about 34,900, lotus about 37,300.
- Start-up, proposed limit +2 s for all milestones together: M3 alone uses about 1.8 s of it (on battery).

## Known, left for later

- Skull: the back is plain. "1865" on the gravestone is cut off when standing on the pad, and shows from further away.
- The bats in the HORROR WORLD sign are hard to see on the dark board.
- The planet's floating name can cover part of a landmark from some angles.
- The sketch's star in a circle became a plain star; the owner's rules exclude pentagrams.
