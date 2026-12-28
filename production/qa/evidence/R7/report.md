# R7: ships and shop items

2026-12-25. New look: `COZY_ART=1` (`PLAY-NEW-LOOK.bat`). `turntables.png` (three sides of each ship), `in_flight.png`, `before_after.png` (left old, right new), `shop_pictures.png`. All pictures: `before/`, `after/` (`low/`, `simple/`, `old/`, `missing/`, `landing/`, `shop/`, `home/`, `exe/`).

## Built
- Nine ships, same names, prices and ids. Legs unfold and the ladder rolls down on landing, nozzles turn, landing dust, a new layered flame.
- Eight paint jobs by mask; worn paint shows metal. Six flame colours.
- Furniture: beanbag, bonsai, planet lamp and star-fruit tree improved. The other six pieces and the keepsakes were already remodelled in R3; looked at again and left as they are.
- 38 new shop pictures (`game/assets/shop/art/*.jpg`).

## Checked
- All nine ships on High (front, side, back, near, in flight); landing with needle and bumble; two ships on Low and in the simple look; two in the old look; two with the ship files missing (the old shapes stand there); buying, painting and changing ships in the shop; the cabin with all furniture. No errors.
- Windows build: teapot, and manta in royal paint with the ion flame. No errors. `IndieVerse.exe` md5 `ea82d4371bfc821b10a326f13ff48b60`.
- Unit tests: 81 pass.
- NOT run: landing on worlds other than Hearth with the new ships, the full game tour, another PC. The shop run was stopped by its time limit after the ship took off, so its last pictures (landed, parked) are missing. Not every ship was seen in every paint in the game.

## Speed (median ms for one picture, two passes; hidden window, High)
| Scene | R6 | R7 |
|---|---|---|
| on the pad, Star Whale | 23.8, 20.3 | 30.2, 24.6 |
| on the pad, Copper Acorn | 18.4, 19.2 | 23.6, 21.6 |
| in flight, Star Whale | 19.2, 16.5 | 20.1, 19.7 |
| in flight, Copper Acorn | 18.5, 17.7 | 17.7, 17.5 |
| shop, ship aisle | 20.1, 7.3 and 24.8, 3.5 | 14.4, 4.8 and 15.1, 3.7 |

**On the pad the 10% rule is missed (about 20% or more slower)**; in flight about the same to 11% slower. The numbers are noisy: with the ship hidden the same pad scene also moved between 17.9 and 28.2 ms. R6 was measured with the smaller R7 images.
Start-up in these runs: 15.2 and 16.0 s, R6 17.9 and 18.7 s.

## Size and memory
- Zip: 299.1 MB without `IndieVerse-debug.exe` (limit 300; made to measure, then deleted). To get here 16 more image sets went to 1024 colour; doors at Ironpeak and Skyhop are very slightly softer from close by.
- **There is almost no room left: R8 needs a saving first.**
- Texture memory: 425 to 437 MB after visiting the shop (R6 code in the same runs: 329 to 341). **Misses the rule of under 400.**
- `dist/IndieVerse-Windows.zip` was not replaced: it is still the old look.
