# Things to do in the cities, and games found by doing them (2026-12-29)

What Yuval asked for on 2026-12-28, point by point. Checked by playing the real game with scripts (`tests/integration/play/`), and by looking at the pictures. Every game that is offered can be put on the wishlist, opened, or refused; what is offered follows what you did and what you liked (`game/cozy/finds.py`).

| Asked for | What there is now | Script |
|---|---|---|
| Prism City, the train | Somebody sits opposite, talks with you on the way and recommends games | `tram_ride.py` |
| Prism City, the library | Take a book out: it opens in the air and its trailer plays. A different game in each. Miss Pane's riddle of three lost books | `glass_books.py` |
| The Wildlands, the horse | You arrive at a gallop. Get off, whistle, ride again | `wild_ride.py` |
| The Wildlands, life | Deer, rabbits, foxes, boars, wild horses, wolves in packs, a bear. Bow and arrow. Three deer, and Ranger Pike has a game for you | `wild_ride.py`, `wolf_pack.py` |
| The Wildlands, mountains | New mountains (`game/cozy/alps.py`) | pictures |
| The Wildlands, Old Fen | Moved out of the pier | earlier commit |
| Kettleton, the cinema | Sit down: a trailer, the question about the wishlist, the next trailer | `picture_house.py` |
| Kettleton, the post office | A letter with a game; send it home; a rack for letters in the cabin | `letters_home.py`, `cabin_letters.py` |
| Kettleton, Rusk | Out of the table | earlier commit |
| Kettleton, the bakery | Bake a game from what you like, and get the one that suits it best | `bake_a_game.py` |
| Ironhold | Duel with sword and shield, a tilt on horseback, a catapult | `ring_duel.py`, `tilt_siege.py` |
| Bounce Town | The Sky Cannon, Bop a Mood, a balloon ride | `fair_day.py` |
| The cabin's door | Opens from every side | `cabin_door.py` |

## Found and mended on the way
- Wolves stood still: every hollow lower than the lake's bed counted as water, and beasts do not swim. Only the lake counts now.
- Trailers were squeezed: the shader of the world takes no texture matrix, so the piece of the cover never moved. The card's own points are moved instead.
- Whoever flew over Bounce Town ran into walls as high as the sky: houses are now as high as they look.

## Good to know
- The sample games have no films. Their trailers are made in the game from the cover and the words; a game added by its maker plays its own film.

## Speed
Low, 1600 x 900, hidden window with the graphics card waited for, ON BATTERY, the same walk, the code before stage C3 (9ad8a78) and today's in turns. Median ms per picture / 95% under.

| | Old | New |
|---|---|---|
| The Wildlands, pair 1 | 23.9 / 31.8 | 26.1 / 35.2 |
| The Wildlands, pair 2 | 25.1 / 32.2 | 28.2 / 42.5 (unit tests may have run at the same time) |
| Bounce Town, two rounds | 24.3, 23.9 / 31.7, 31.5 | 25.7, 24.9 / 42.2, 36.5 |
| Ironhold, two rounds | 24.7, 23.6 / 35.4, 29.5 | 22.8, 23.3 / 33.2, 30.9 |

So the Wildlands are 9 to 12% slower: at the 10% limit, not safely under it.

The first measurement of the Wildlands gave 55.9 against 21.4: the line of keys at the bottom was written twice in each picture, and each new text is drawn anew. Written once now.

Unit tests: 233 in 10 folders, pass.

Download: 299,629,853 bytes (limit 300,000,000): nothing more fits without another saving.

The built game was played with a copy of an older save: the Wildlands, Bounce Town, Ironhold, Prism City and Kettleton ran to the end, and Hollow Town opened. The first build fell over in Ironhold and Bounce Town (two modules were missing from it); `tests/unit/look/test_imports.py` now watches for that.

## Not checked
Speed on the charger, and on Medium, High and Ultra. The new sounds by ear. How hard the duel, the tilt and the wolves are for a person: the scripts aim better, or worse, than a hand.
