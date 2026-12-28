# IndieVerse: Living Cities

You are working on IndieVerse, an existing 3D exploration game made with Panda3D and Blender (code in `game/`, art sources in `art/`). Players land on planets, walk into cities and discover indie games. Read `CLAUDE.md`, `production/session-state/active.md` and `design/art/art-bible.md` first. Do not start a new project, do not change engine, do not rewrite systems that work.

## 1. What the player should feel

I open a door on the planet and I am standing in a city. Not in a lobby, not in front of a gate: in the city, with a street ahead of me, people crossing it, a bell ringing somewhere, smoke from a chimney and a smell of bread I can almost believe in. I pick a street because something moved at the end of it. I go into a shop because the light is on. Someone inside knows the person I met on the square. After an hour I still find corners I have not seen, and I know this city from the other five with my eyes half closed.

Every city must feel like a whole place that was busy before I came and stays busy when I leave.

## 2. Where the game is today

- There are six cities: Hollow Town (horror), Ironhold (PvP), The Wildlands (open world), Kettleton (cozy), Prism City (puzzle), Bounce Town (platformer).
- The door on the planet leads to a room ("hall"). A gate at the back of the room leads to the city.
- Five cities are 216 by 216 metres, a grid of 6 by 6 blocks. The Wildlands are 300 by 300 metres.
- No house in a city can be entered. The doors are painted on.
- Each city has 8 named characters to talk to. The other people on the street are made from two or three body types in different colours.
- Each city has 4 hidden games on shrines, a ring run, a hide-and-seek and one game of its own. Big screens in the square show games that developers added.

## 3. Part one: straight into the city

1. Pressing E at the building on the planet opens **directly in the city**, at its entrance, looking down the main street. The room before it is gone from the game: no gate, no "back into the hall", no room on the map.
2. Leaving the city takes the player straight back outside to the planet, in front of the same building.
3. Applies to all six genre buildings. The player's cabin and the Star Shop are not rooms before a city, so they stay.
4. Nothing worth keeping may be lost with the rooms. Each room has a mini-game and a list of all games of its kind. Move them into a building that suits them in the city, with the same rules, points and best scores:

| City | Mini-game | New home in the city |
|---|---|---|
| Hollow Town | Candle Run | the crypt under the Old Chapel |
| Ironhold | Target Duel | the duelling hall beside the arena |
| The Wildlands | Relic Hunt | the explorers' lodge |
| Kettleton | Perfect Cup | the Kettle Tea House on the square |
| Prism City | Light the Floor | the lightworks |
| Bounce Town | Sky Course | the jump school |

5. The city must be ready when the fade ends. Build it ahead of time while the player walks to the door, as the game does now. No freeze, no empty streets that fill in while you watch.
6. Remove the old room code and models only after the new entrance works and a dated backup exists.

## 4. Part two: much bigger cities

1. The five town cities grow from 6 by 6 to at least **10 by 10 blocks** (360 by 360 metres, almost three times the area). The Wildlands grow to at least 480 by 480 metres.
2. The present centre stays where it is, so shrines, challenges and big screens keep their places. The new parts grow to both sides and behind it.
3. A city is not a grid of equal houses. Each one gets **five or more districts** with their own silhouette, height, ground, colours, light and sound. The player should know the district without reading a sign.
4. Break the grid: alleys, stairs, a curved street, courtyards, arches between houses, bridges, a covered passage, roofs or terraces that can be walked on, and at least one level above or below the street.
5. Every street ends in something worth walking to. From any crossing at least one landmark is visible.
6. Every block has one detail that tells a small story: a ladder against a window, a half-painted sign, a table set for someone who is late.

### Districts

- **Hollow Town**: Chapel Hill; the Lantern Quarter with its night market; the Old Graveyard and its keepers' cottages; the Canal of fog with small bridges; Clockmakers' Row; the Theatre District with a closed playhouse that is not quite empty.
- **Ironhold**: the Arena Quarter; Forge Street, hot and orange; the Upper Keep reached by walls and stairs; the Banner Market; Archers' Terraces; the Barracks and stables; the Healers' Garden.
- **The Wildlands**: the Frontier Village; a fishing hamlet on the lake; a treehouse settlement; a mountain camp with a cable lift; Windmill Hill farms; the canyon with ruins and a hot spring; the deep forest with a rangers' tower.
- **Kettleton**: Teapot Square; Bakers' Lane; the River Walk with boats and a small bridge; the Garden Quarter with greenhouses; Booksellers' Steps; the Craft Yards; the railway halt with a little steam tram.
- **Prism City**: the Cube Plaza; Neon Arcades; the Glass Heights with sky bridges; the Gearworks; the Night Gardens; the Undercity with pipes and warm windows; the Observatory.
- **Bounce Town**: Flag Tower Square; the Rooftop Mile; Mushroom Heights; Bubble Harbour; the Candy Works; the Cloud Terraces; the Toy Fairground with moving rides.

## 5. Part three: places you can go into

1. At least **12 enterable places in every city**, spread over the districts, at least one in each district.
2. An open place is recognisable from the street: light, a moving sign, an open door, a sound, someone stepping in or out. Houses that stay closed must not look open.
3. No two interiors may be the same room with other furniture. Each has its own plan, light, materials, ambient sound and one thing nobody expects.
4. Every interior has one to four characters who do something there, and something the player can do: ring, play, light, pour, sort, read, look through, repair, taste, pet. At least 3 of the 12 hold a small activity with a beginning and an end.
5. Some places lead on: a back door to a courtyard, stairs to a roof, a cellar to another street.
6. Going in is quick and has no loading screen. The windows and the time of day outside fit what was seen from the street.

### Places (starting list; improve it where you can)

- **Hollow Town**: the night bakery, the clockmaker's, the fortune teller's parlour, the Raven Inn, the candle works, the crypt, the library of whispers, the puppet theatre, the undertaker's surprisingly cheerful office, the bell tower, the ghosts' tea room, the lantern workshop.
- **Ironhold**: the great forge, the shield painter's studio, the Lion Tavern, the duelling hall, the armoury, the falconry, the bath house, the map room, the stables, the healers' house, the hall of champions, the banner weavers.
- **The Wildlands**: the explorers' lodge, the fisher's hut, the treehouse school, the herbalist's cabin, the rangers' tower, the windmill, the mountain refuge, the potter's barn, the cave of paintings, the trading post, the boat house, the stargazer's yurt.
- **Kettleton**: the Kettle Tea House, the bakery, the book cafe, the flower house, the knitting shop, the toy maker, the post office, the cat cafe, the music shop, the potter's studio, the jam kitchen, the little cinema.
- **Prism City**: the lightworks, the glass library, the robot clinic, the arcade, the noodle bar, the riddle house, the cartographer's, the clock core, the observatory, the music lab, the lens grinder, the capsule hotel.
- **Bounce Town**: the jump school, the candy works, the balloon loft, the ice cream parlour, the trampoline gym, the hat shop, the cloud lounge, the kite maker, the toy hospital, the bubble laundry, the fairground tent, the captain's test lab.

## 6. Part four: people who belong to the city

1. At least **30 named characters per city** (there are 8 today; keep them). Each has a name, a job, a home or workplace, a reason to be where they are, and lines written for them alone.
2. At least **10 clearly different looks per city**: build, height, age, clothes, headwear, tools, way of moving. A new colour on the same body does not count. The people of one city could never be mistaken for those of another.
3. At least **100 residents are out in the city at one time**, spread so that every main street is busy and the side streets are quiet but not dead. Those far away are cheap to draw.
4. They do things: open shops, carry goods, sweep, repair, argue, dance, sit down to eat, queue, feed animals, wave to each other, go through real doors. Groups of children, workers, musicians and visitors behave differently.
5. They notice the player: a look, a nod, a step aside, a remark about what the player just did or won in this city.
6. They know one another. At least 10 characters per city talk about others by name, and at least 5 small story threads lead from one person to the next through the city.
7. Every city has its own animals and its own vehicle or moving thing: the lamplighter's cart, supply wagons, canoes and a cable lift, the steam tram, light trams, bouncing taxis.
8. Something happens every few minutes: a parade, a duel, a power cut, a boat arriving, a shower of rain, a market bell. It must not need the player.
9. Characters recommend games now and then, not in every sentence. First they are people.
10. No repeated line within one visit while there are unused ones.

## 7. Look and sound

- Follow the art bible: warm, handcrafted, original. Nothing may look put together from boxes, balls and cylinders. Doors, windows, roofs, signs and furniture are modelled in Blender with bevels, wear and thickness.
- Every city keeps its light, colours and materials from the finished redesign, including the lit windows and glowing signs.
- Every district and interior has its own ambient sound that fades in as you walk. Use the sounds in the game or make new ones; no downloads.
- No crosses, pentagrams or gore. Nothing flashes. Hollow Town is eerie and kind, not cruel.
- Original work only. Do not copy names, characters, buildings or assets from other games.

## 8. Technical rules

- **Speed**: no spot more than 10% slower than the same city today, measured inside one run on this computer. The Low setting stays smooth. Build and draw only what is near; far districts are simple shapes; far people are cheap.
- **No freezes** over 50 ms while walking between districts or through a door.
- **Memory**: walking through all six cities one after another must level off, not grow.
- **Download size**: the ZIP is 299.6 MB and must stay under 300 MB. Free space before adding: measure what the old rooms used, merge or recompress textures without visible loss, and reuse materials between districts. Never go over the limit without the owner's yes.
- **Saved games** keep working. Points, wishlists, found games and best scores stay. Never touch the owner's real save; test with a temporary home folder.
- **Map**: the minimap and the big map show districts, enterable places and people already met. The big map can take the player to a district that was visited before.
- **Collision**: no falling through, no getting stuck, no invisible walls on open streets. Test every door both ways.
- City contents (districts, places, characters, lines) are kept as data, separate from the code that builds them.
- No git, no downloads, no new dependencies, no spending without the owner's yes.

## 9. Order of work

Make a dated backup before each stage. Work through a stage without stopping, then report in Hebrew with pictures and wait for a yes.

1. **Stage C1, straight into the city.** Part one for all six cities, including the moved mini-games in simple but finished interiors.
2. **Stage C2, Kettleton as the first full city.** Everything in parts two, three and four, up to the final quality. This sets the bar and shows the cost in speed, memory and download size.
3. **Stage C3, Hollow Town and Prism City.**
4. **Stage C4, Ironhold and Bounce Town.**
5. **Stage C5, The Wildlands.**
6. **Stage C6, the whole.** Walk through all cities, balance speed and memory, rebuild the program and the ZIP.

If a number in this prompt cannot be reached within the speed or size limits, do not quietly deliver less. Show the measurement and what can be reached, and ask.

## 10. A stage is finished when

- [ ] The door on the planet opens in the city, and leaving returns to the planet.
- [ ] The city has the size, districts, places, characters and looks asked for above, counted by a test.
- [ ] Every enterable place was entered and left in a test run, and has a picture on file.
- [ ] Every named character was spoken to in a test run, and no line is missing or cut off.
- [ ] Before and after pictures were taken from the same spots, plus pictures of every district.
- [ ] Speed, freezes, memory and ZIP size were measured, and the numbers are in the report.
- [ ] Shrines, challenges, points, big screens and old saves still work.
- [ ] The built program was tested, not only the source.
- [ ] The report says plainly what was not checked and what is not finished.

Start with stage C1.
