# M5 report: Bazaar and the Points Shop

2026-12-24. Status: finished, waiting for the owner. Backup before the work: `backups/2026-12-24_pre-M5.tar.gz`.

## What to look at

- `compare_bazaar.jpg`: concept, before and after, outside. `compare_inside.jpg`: before and after, every part of the shop.
- Full pictures in `square/`, `shop_inside/`, `door/`, `space/`, `film/`, `landing/`, `simple/`, `before/`.

## What was built (`game/cozy/bazaar.py`, `game/cozy/shophall.py`)

- **Star Shop**: round sandstone hall, striped awnings, ring of small windows, ribbed violet dome, plump gold star, 20.5 m to its top.
- **Four small shops on the square**: hangar, paint workshop, furniture boutique, engine trail stall. Press E and you arrive in that part of the Star Shop; you leave through the same small shop.
- **Inside**: arches part the hall from a ship gallery (cool light, slate) and a furniture boutique (amber, wood). Paints and engine trails have rooms of their own (rose, violet). The hangar has clay ribs like the one outside. The floor is no longer washed out white.
- **Moved**: teleport gate to bearing 34, across the pad (it stood inside the shop). Two "browse all" spots inside (ships, furniture) moved from the back wall to the middle of their aisles.
- **Around**: two lower mesas, one on each side, an 8 m windmill whose sails turn, cactus in small groups, fewer rocks and tents.

## Prices and purchases: unchanged

- `game/cozy/store.py` and the item lists in `ships.py` and `decor.py` were not touched.
- `tests/unit/shop/test_shop_rules.py`: 5 tests, written and passed before the rebuild, pass after it. They hold all 55 prices.
- In the running game all 51 paid items were bought, each at its own price, 40,630 points in all, 0 left (`checks/walk_and_buy_all.txt`). The other 4 are free.
- Every one of the 27 counters can be reached on foot from the main door and from each small shop.

## Checks

- Main door and four small shops: in and out with E (`checks/enter_and_leave.txt`, `door/`).
- Automatic landing on Bazaar from the side, far and near: landed (`checks/landing.txt`). `tests/unit/landing`: 3 tests pass, now with the Star Shop. `tests/unit/match`: 6 pass.
- Welcome film, space, ground tour, Lumen and a Game Match round, simple mode: no tracebacks, exit 0.
- Three runs were stopped by their time limit while several ran at once: the ground tour (repeated, exit 0), the doors of Bazaar and Kettle (after all 16 pictures) and the last square and buying run (buying repeated, exit 0). No tracebacks in them.
- After the landing, film and door runs only the triangle count of three small shops was trimmed.
- Not rerun: the other halls and cities. The owner's save is unchanged (checksum).

## Frame rate, High, 1600x900, on battery

| Scene | Before M5 | M5 |
|---|---|---|
| Hearth (unchanged) | 41.0 | 41.5 |
| Bazaar, outside | 37.6 | 38.7 |
| Star Shop, inside | 51.8 | 45.4 |

Outside: one run of each version, two samples. Inside: two runs of each, second sample only, because item pictures load during the first
(first samples: 31.0 and 38.4 before, 37.0 and 36.9 now). **The shop is about 12% slower inside**, just over the 10% noise level.
Start-up 13.6 to 14.0 s before, 13.9 to 14.6 s now. **Still owed since M3: a run with the charger plugged in, against M0 and M2.**

## Limits (triangles)

| Part | Built | Limit |
|---|---|---|
| Star Shop | 17,824 | 20,000 |
| Hangar | 2,328 | 2,500 |
| Paint workshop | 3,188 | 2,500 (over) |
| Furniture boutique | 3,236 | 2,500 (over) |
| Engine trail stall | 3,484 | 2,500 (over) |
| Mesas, windmill, probe, camp | 8,494 | 12,000 |
| Decor, all planets | 563,125 | 600,000 |

## Known, left for later

- From the middle of the pad the lowest part of the star is still behind the dome.
- Up close the walls near the furniture entrance are a little bright.
- The concept's cobbled square is only a short path of flat stones.
- The welcome film's drawn background still shows market tents, not the new shops.
