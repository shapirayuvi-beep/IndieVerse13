# N3: the reason to come back

Follows `NEON_PLAN.md` (N3) and the cozy book, chapters 8, 11, 15. Rule over all of it (Yuval, 2027-01-01): **no tasks, nothing locked, everything there from the first moment.** So nothing here counts days, nothing can be missed, and whatever the calendar brings can also be had today.

| Part | What one sees | What keeps it from being a task |
|---|---|---|
| Seasons | Four faces of the city by the date, turning over ten days: tree, petals, leaves, snow on the ground and on ledges, length of the day, weather, what people say | The season can be chosen in the handheld (J, "Year"); north or south |
| Festivals | First Saturday and Sunday of the month. January: the Long Table. February: Letters Without Names. March: the Great Unpacking | "Celebrate today" in the same place, whenever one likes. Nothing to win |
| A moment a day | Somebody keeps a small quiet moment at some place: sit together, look at something, one question without a wrong answer. Ends with a postcard: a true picture, the date, the game | One press brings us there. What we did not take waits (seven), then lies in the album. No counter |
| Album | All postcards | |
| Sky of taste | Every "wish" and "not for me" is a star; figures by kind, with names. Each can be put out, then it is forgotten | |
| Compass | A feeling, how long, alone or not: we stand before one person with one fitting game | |
| Archive | A house on the west of the square with two wings: Water and Wings. Miss Pane and Inkling live there. All eight kinds are there from the start; what we found ourselves has our name and date on its plate | Nothing is missing, nothing has to be brought |

Honesty in recommending stays as it is: a game we said yes or no to is never asked about again. When no new one is left, the postcard remembers one we wished for, without asking. Who tells of a game that is not their own says so.

## Files
- `core/season.gd` Season: weights of the four seasons for a date, the name, the weather table, how much earlier it gets dark.
- `core/feasts.gd` Feasts: which festival is today. `data/neon/feasts.json`.
- `core/moments.gd` Moments: chooses game, host, place for a day; keeps waiting ones and cards in `life.me["moments"]`. `data/neon/moments.json`; openings and endings in the file of each neighbour.
- `discovery/finder.gd`: `choose()` (without offering), `stars`, `put_out()`.
- `neon/neon_feast.gd` NeonFeast: the festivals in the street (the season itself is in `neon/street.gd` and the shaders). `neon/neon_moment.gd` NeonMoment: the scene, the picture, going somewhere, the compass.
- `neon/neon_journal.gd`, `neon/sky_page.gd`, `neon/card_page.gd`, `neon/kind_page.gd` (the letter without a name).
- `neon/neon_archive.gd`, `tools/neon_archive.py`, `tools/neon_feasts.py`, `art/folk/folk_neon7.py` (Miss Pane); Inkling is made in `tools/neon_archive.py`.

## Checks
A year of 365 days lived in the test: no place again within 18 days, no host two days in a row, in 14 days no sentence twice, no game asked about twice, each festival on two days, seasons change one after the other, saving and reading in between. Played with the keys: a moment, a festival of each kind, the Archive, sky, compass, album. Pictures of all. Speed in the street by snow.

## Report, 2027-01-02
Built as above: 24 places for a quiet moment, three festivals, four seasons, the Archive with Miss Pane and Inkling (thirteen people live here now), the handheld with today, year, album, compass, games, people and finds, and the sky of taste behind the telescope.
- A moment begins from the handheld (J) or from a talk with whoever has a small light over their head. The picture on the card is a true photograph of that moment; it lies as a small file in the folder of the saved game and never leaves the computer.
- A year of 365 mornings in the test: no place again within 18 days, no line within 14, nobody two days in a row, no game asked about twice. Seven real days have not been lived yet; only time can do that.
- Checks: 4709 for the city, 656 and 2320 for the older parts, 0 wrong. Played with the keys: first evening, a day, the shops, the house, a moment with card, album, year, compass and sky, the Archive and the three festivals; of the older look: its beginning and a day. All 24 moments looked at in pictures.
- Found by playing and put right: the festivals' letters overwrote who we are; the compass crashed; one could be set down where one could not get away; the noodle lanterns filled the picture from behind.
- Speed, plugged in, 1600 x 900, 95 of 100 frames under: street at night 14.5 ms low and 17.7 high, in rain 12.9 and 14.5, in snow 12.9 and 15.8, at the Long Table 14.7 and 17.0. All under the limit of 22.5. The day before, the same street in rain on high took 27.2, and nothing was done here to make it quicker, so the computer itself was probably busier then. Not measured on battery.
- Not finished: the other nine festivals come with later phases; neighbours still do not give way to each other in narrow places.
