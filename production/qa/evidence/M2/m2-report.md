# M2 evidence: rendering foundation (2026-12-24)

Pictures: `before_after_ground.jpg`, `before_after_orbit.jpg` (same cameras; "before" is the pre-M2 backup run with today's
test cameras). Full size in `frames_before/`, `frames_after/`; more in `views/`, `terrain/`, `simple/` (`COZY_SIMPLE=1`),
`quality/` (Low, Medium, High) and `checks/`.

## Frame rate, High, 1600x900, two rounds (M0 → M2)

| Scene | M0 | M2 |
|---|---|---|
| Hearth | 52 / 49 | 50 / 52 |
| Lumen | 51 / 52 | 48 / 50 |
| Bazaar | 50 / 48 | 45 / 45 |
| Ironpeak | 50 / 50 | 54 / 49 |
| Hollowmoon | 53 / 57 | 54 / 54 |
| Bloomfall | 49 / 48 | 48 / 48 |
| Kettle | 48 / 48 | 49 / 50 |
| Tessera | 45 / 45 | 46 / 46 |
| Skyhop | 49 / 48 | 48 / 48 |
| Space | 49 / 50 | 49 / 48 |
| Horror hall | 41 / 40 | 39 |
| Horror city | 48 / 47 | 42; repeated old and new in turn, 8 samples each: old 44.7, new 46.7 |
| Open World hall, city | 50 / 45, 47 / 49 | 49, 51 |
| Star Shop | 55 / 56 | 53 |

Bazaar is the largest drop, about 8% (limit 10%).

| Setting | Space M0 → M2 | Hearth M0 → M2 |
|---|---|---|
| Low | 42, 48 → 61, 60 | 60, 62 → 72, 86 |
| Medium | 45, 49 → 57, 57 | 49, 50 → 60, 60 |

Low draws the 3D scene at 70% size and Medium at 85%; text stays sharp.
Start-up 7.3 s (was 7.5 to 8). Memory after start 755 MB (was 779); after two halls and the shop 1,180 (was 1,190).

## Limits not met

- Decor triangles, all planets: **577,849**; the art bible's limit is about 350,000. Frame rate and memory did not suffer.
- Landmarks per planet: 8,000 to 29,000 triangles; the proposed limit was 12,000.
- Brightness: ground-level pictures still have over 5% of the frame above 90% brightness on Hearth (15%), Bazaar (13%),
  Skyhop (11%), Bloomfall (10%), Kettle (8%) and Tessera (5.4%). By eye this is mostly sky. It fell everywhere except Hearth (12% → 15%);
  Bazaar was 36%, Skyhop 26%. Hollowmoon has 22% below 6% brightness (was 24%).

## Checks

Exit 0, no tracebacks: frames, views, terrain, simple, ground, flight, air, space, pause, general run (halls, cabin, Game Match),
Platformer and Puzzle cities. The all-cities run and the shop run were stopped by a 290 s time limit, not by an error: the four
other cities were finished by then, and the shop, cabin and hangar steps had their pictures. The owner's save is unchanged (checksum).
No distance-based detail was added; same-material meshes are merged as before.

## Known, left for later

- Buildings, tents, signs and the ship are still flat-faced (M3 to M7).
- Tessera's inlaid rings show from orbit; the two lines to the door are hard to see.
- Faint dots may remain on some rock cracks at a distance.
- Old camera spots now sometimes face a tent (Kettle path) or a telescope (Tessera path).
