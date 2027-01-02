# N2, second half: the house grows

Yuval's yes: 2027-01-02. Rules of the whole plan hold: no tasks, no prices, nothing locked, no empty places, doors open straight into the place. Every test window runs without a sound.

**Goal:** a house one wants to show to somebody: more rooms, a garden on the roof, and furniture one sets up oneself.

## Where
The small house stays as it is from the square. Behind a round door in the back wall of the living room there is more house than there can be: it is a house inside a computer.
The rooms lie in the free ground behind the east side of the street (x 9.75 to 14.85, z -10.3 to 13.5), so they share the picture of the lamps (`street.bin`) and cost no second one. Only one of the two is drawn at a time: rooms or street.

| Room | z | What is in it |
|---|---|---|
| Library | -10.3 to -4.35 | A wall of books round a window seat. Every book is somebody's game |
| Workshop | -4.35 to 1.6 | Workbench (the furniture), the sign maker (your own words over your door), stairs to the roof |
| Gallery | 1.6 to 7.55 | Pictures of the games you wished for; on the shelf, what you found |
| Your own room | 7.55 to 13.5 | A large window, and everything else is up to you |
| Roof garden, above | -10.3 to 4.7 | Beds that bloom as you like, a pond, a telescope, a glass house, the city behind |

One looks into the rooms from the side, as into a doll's house; the eye moves along with us.

## Furniture
- `data/neon/furniture.json`: one row for each piece: size, family, what it does. `NeonHouse` puts them up, `FurnishPage` is the page (key B, or the workbench).
- All pieces are there from the start, as many as one likes (at most 80 altogether), in eight colours. A grid of an eighth of a metre, four directions. Small things may stand on tables.
- Every piece does something: one sits on it, it shines, it plays, it says something.
- Saved in `life.me["things"]`. Whoever has none yet gets rooms that are already cosy.
- Nothing is destroyed: a piece that is put away can be taken again.

## Also
- Astra, with a stall on the square, from a game of her own. The stall shows furniture.
- **Not in this part:** building in the street (it must not block the ways of the ten neighbours) and the 40 recipes (they would be gathering by another name; the plan has to be thought over for "no tasks").

## Checks
Every room, seat and door can be reached, with the furniture a new life begins with; nothing can be put on a door, a wall, another piece or ourselves; a house comes back from the save as it was; an older save gets the furniture and loses nothing; everything played with the keys; all pages by day and night; pictures looked at; speed in the rooms and on the roof.

## Report, 2027-01-02
Built as above, with 41 pieces and six kinds of plants for the beds. Astra is an otter who comes from Tangram Tides; the stall is beside our door and sends a piece home, where it finds its own place.
- Checks: 3252 for the city, 656 and 2321 for the older parts, 0 wrong. Played with the keys: a first evening, a day, two days in a row, the shops, the house (stall, all rooms, furniture, sign, roof). All pages in small and large letters.
- The check that nobody stands in anybody now looks only at those who stand: two who walk may brush past each other in a narrow place. They do not give way to each other yet.
- Speed, plugged in, 1600 x 900, low level, night, measured in turn with the version before: street 13.4 to 15.5 ms in the middle (before: 12.4 to 15.9), square 12.1 to 14.0 (before: 11.2 to 14.4), so about one millisecond more. Rooms and roof are quicker than the street. Worst measured: the street in rain on the high level, 21.6 ms, 95 of 100 under 27.2, which is over the limit of 22.5. Not measured on battery.
