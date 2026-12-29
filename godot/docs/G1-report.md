# G1, bring it over: all content of the old game as data

Built 2026-12-29. Nothing of this can be seen in the game yet; the phases that build the places read it.

| What | Where |
|---|---|
| All content, 21 files | `data/*.json`, read through `core/shelf.gd` |
| What became of every single thing, 694 rows | `docs/what-came-along.md` |
| What becomes of the 1,218 models | `docs/models.md`, each one in `docs/models.csv` |
| Finding a game for somebody | `discovery/finder.gd`, `discovery/game_catalog.gd` |

**Made by** `tools/bring_words.py` (with `tools/play_table.py`, the list of activities), `tools/came_along.py`, `tools/model_table.py`. Do not correct the JSON by hand while these still write it.

## How we know that nothing is missing
- `tests/count_words.py` goes through every list of every file of the old game and through Appendix A by its own way, and looks for each sentence in the data. It also compares the numbers.
- `bring_words.py` stops when the old code gives points for something that is not in our list of activities.
- `core/data_check.gd` runs with every test: no empty texts, nobody works in a place that is not there, no two people with one name.
- We took one line, one place and one person away to see: all three were noticed.

## Finding a game
`rank()` and `why()` give the same answers as the old code in 400 random cases (`tests/data/ranking.json`, made by the old code itself). On top stand the rules of chapter 15.2: a true reason, not again within sixteen offers, one of five a surprise that says so, scary games only for those who asked for one, genres can be switched off, of equal games the one shown least, ten minutes between offers outside of the places made for choosing, no points.

## Decided here
**Seven names belonged to two people each. They were never the same person, so one of the two has a new name:**

| Name | Keeps it | New name for the other |
|---|---|---|
| Fern | keeper of the Glass Garden, Kettleton | Bracken, host of Bloomfall |
| Tumble | street musician, Kettleton | Thistledown, host of Bloomfall |
| Glim | who holds the light, Hollow Town | Glint, host of Lumen |
| Moth | who is always it, Hollow Town | Vesper, host of Hollowmoon |
| Moss | host of Hearth | Burdock, guest since Tuesday, Kettleton |
| Pip-Pip | host of Hearth | Dot, who draws faces on rolls, Hollow Town |
| Tock | the toy maker, Kettleton | Presto, who is always early, Prism City |

The three guests of the tea bar had taken names too: they are now Russet the fox, Burr the bear and Thimble the rabbit.

## Open
- The verdict on the models comes from what each was made for and its triangles. Not every one was looked at.
- How fast needles, foes and animals move is still in the old code; `activities.json` says where. The phase that builds an activity ports it.
- The look of Master Trebb, Captain Plop and Auntie Wobble is not in the data yet.
- The texts are English, in data files. Translation by key comes with the first screens of G2.
- The songs did not come along: their rights are not confirmed in writing.
