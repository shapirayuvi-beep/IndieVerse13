# R8: six halls and the Star Shop

2026-12-25. New look: `COZY_ART=1` (`PLAY-NEW-LOOK.bat`). `before_after.png` (pairs: left old, right new). All pictures: `before/`, `after/` (`low/`, `simple/`, `missing/`, `grey/` = without colour images, `exe/`).

## Built
Abandoned House, Duel Hall (with a seated crowd), Explorer's Lodge and its valley, Kettle Tea House, Clockwork Observatory, Sky Gym, Star Shop with hangar. Floor plans, boards, mini-games and exits are the old ones.
New solid things: 14 in the tea house, 3 in the sky gym, 7 in the observatory (tables, posts, scaffolds, desks, globes).

## Checked
- All six halls with their mini-games in the full game on High: no errors. Shop: tour, buying (30,705 to 14,705 points), changing ship and paint: no errors; the shop tour is stopped by its time limit in its last part, outside the shop (cabin, ship).
- Every room on Low (quick tool). Simple look in the full game: horror, open, tea house, observatory, shop; arena and sky gym only in the quick tool, which shows the simple look too dark. Old look, every room. One missing model gives the old room (six rooms tried).
- Old and new play the same (`tests/integration/halls`), seven rooms; unit tests pass.
- Windows build: shop and lodge photographed, no errors. `IndieVerse.exe` md5 `87a3f69dd4aefa1b02183d2b3ecd8a58`.
- NOT run: walking through the gates into the cities, the other five halls inside the Windows build, another PC.

## Speed (median ms for one picture over the usual views, 1280x720, two passes; same program, room old or new)
| Room | High old | High new | Low old | Low new |
|---|---|---|---|---|
| Abandoned House | 6.1, 6.4 | 7.7, 8.0 | 6.1, 6.1 | 7.2, 6.8 |
| Duel Hall | 5.7, 5.4 | 8.2, 8.4 | 5.5, 5.5 | 6.9, 6.9 |
| Lodge and valley | 5.8, 6.1 | 11.7, 10.5 | 6.0, 4.9 | 8.9, 9.5 |
| Tea House | 4.8, 6.1 | 6.6, 7.0 | 5.5, 5.7 | 6.7, 7.3 |
| Observatory | 4.4, 5.3 | 5.3, 7.0 | 5.2, 5.2 | 4.9, 5.7 |
| Sky Gym | 4.0, 4.8 | 6.5, 6.8 | 3.6, 5.5 | 6.3, 6.6 |
| Star Shop | 7.0, 6.5 | 7.7, 7.0 | 6.7, 6.3 | 7.1, 7.6 |

**The 10% rule is missed in most rooms; the valley takes about twice as long.** These times are the drawing alone, without game logic. In the full game the shop is as before (21.9 and 7.6 ms before R8, 21.4 and 8.1 now; one run each).
The Low numbers of the arena and the valley are from before the last small changes (grass in fewer pieces, crowd meshes).
Meshes in the rooms went up (valley 57 to 264, sky gym 48 to 207, shop 336 to 386), so "not more draw calls than today" is missed there too.

## Size, memory, start
- Zip 297.1 MB without `IndieVerse-debug.exe` (limit 300; made to measure, then deleted). 24 image sets now ship colour at 1024. **R9 needs a saving first.**
- Texture memory after the shop: 267 MB (425 before R8): the rule of under 400 is met there. Start-up 15.3 s (17.7), entering the shop 5.0 s (5.7); one run each.

## Still weak
- Cliffs in the valley are smooth from close by; wall tiles in the shop are soft from close by.
- The tea house is rather dark in its corners.
- Old city scenery shows behind some gates until R9.
