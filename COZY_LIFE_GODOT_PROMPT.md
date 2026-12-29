# IndieVerse: a cozy life on a little planet

**A build prompt for a new version of the game in Godot 4.8**

You are building a new version of IndieVerse. The present game is a first-person exploration game made with Python and Panda3D: nine little planets, six cities, 24 sample games to discover. The new game is a **gentle village life game seen from above and behind**: you live on a small planet of your own, days pass at the speed of real days, neighbours move in, you fish, plant, dig, build, decorate and visit. Everything that exists today comes along: every world, city, person, shop, activity, story and song. And the reason the game exists stays the same: **people come here to discover indie games.**

Read this whole document before you do anything. Chapters 1 to 4 say what the game is. Chapters 5 to 19 say how each part works. Chapters 20 to 24 say how it looks, sounds and is built. Chapter 25 is the order of work, with a stop after every phase. Appendix A lists all the content of the present game.

---

## 0. Rules of working

1. **Yuval leads this project.** Work in phases (chapter 25). At the end of each phase report in short, plain Hebrew, with pictures taken in the real running game, and wait for Yuval's yes. Code, file names and documents are in English.
2. **The old game stays as it is.** It lives in `game/`, its art sources in `art/`. Do not change, move or delete them. The new game goes in a new folder, `godot/`, on a branch of its own, in the same repository.
3. **Never touch the player's real save** of the old game, `~/.cozyrings/save.json`, except to read it once when the player asks to bring it along (chapter 18). Tests use a temporary folder.
4. **Ask first** before any download, new dependency, plugin, purchase, account or online service, and before anything that destroys work. Only free, trusted, openly licensed tools, each written down in a decision record.
5. **Original work only.** This genre has famous games. Learn how the genre feels, never copy one: no characters, names, creatures, item designs, icons, menus, phrases, melodies, sounds, logos or maps from another game. Do not imitate the voice sounds, the shopkeepers, the currency, the museum or the opening of any known game. When you notice that something is recognisably from elsewhere, design our own. Do not name other games in design documents.
6. **Do not claim what you did not see.** "It works" needs a run; "it looks good" needs a picture; "it is fast" needs a measurement with the computer, resolution and quality level named. Say what was not checked.
7. The repository is public. No personal details, no keys, no songs without confirmed rights, no saves.
8. **No shapes that look like shapes.** Yuval's strongest wish for the look: nothing may read as a box, cone or ball with a colour on it. Chapter 20 has the test.
9. **No empty or dull places.** If a player can stand somewhere and see nothing to do, look at or hear, the place is not finished.
10. Three words for every choice: **warm, small, alive**.

---

## 1. The idea in one page

You are a small traveller with a coral scarf. Your copper ship, shaped like an acorn, comes down on **Hearth**, a tiny planet with one great tree, a campfire that has never gone out, and nobody living on it. You put up a tent. By evening there is a light in the dark: somebody else has landed too.

From then on Hearth is yours. It has the same time of day as your room. When it is night where you are, it is night there. When you come back tomorrow, the mushrooms have grown, a letter is waiting, the baker's daughter has a cold and somebody left a drawing at your door.

Around Hearth hang eight other worlds, each in love with one kind of game. You fly there for an afternoon: to the foggy town of polite ghosts, the glass city of robots who are learning to yawn, the hills where you arrive on a gallop. You bring home fish, seeds, recipes, furniture, friends and, always, **a game somebody told you about.**

Nobody advertises. People here play games as people elsewhere read books. A neighbour is stuck on level nine. The postmistress slips a cover into your letter. The cinema shows a trailer because it is Thursday. You find games the way you find them in life: because somebody you like cannot stop talking about one.

### The promise to the player

- Ten minutes a day is a full visit. Two hours is also fine.
- Nothing is lost by staying away. Nobody scolds, nothing dies, no reward runs out for good.
- You never pay real money inside the game, for anything.
- Every day there is one game chosen for you, and a true reason why.

### The promise to the developer of an indie game

- Your game is shown by a character who fits it, in a place that fits it, to a player who may like it.
- Nobody can buy a better place. The game never pretends that an advertisement is an opinion.

---

## 2. From the old game to the new one

| Today | New |
|---|---|
| First person | Third person: you see your traveller, from above and behind |
| Nine small round planets you walk around | Nine worlds, each a map that rolls away over a near horizon (chapter 5) |
| Hearth is a place with a cabin | Hearth is **your** world: terrain, paths, houses, trees and neighbours are yours to arrange |
| A 20 x 14 m cabin, complete from the start | A tent that grows, room by room, into that cabin |
| People stand in one place | People have a day: home, work, friends, weather, bed |
| Talking gives a line | Talking builds a friendship that remembers |
| Points buy ships and furniture | Points stay the only currency, with much more to earn, make and buy |
| Six cities as big 3D towns | The same six cities with all their districts, places and people, at the scale of the new game |
| Activities end in a game recommendation | The same, plus letters, visitors, dreams, festivals and the daily journey |
| Always the same day | Real clock, four seasons, weather, holidays of our own |
| Space flight as a big part | Short, pretty flights between worlds; free flight stays for those who love it |
| Panda3D, Python | Godot 4.8, typed GDScript |

**Nothing is thrown away silently.** Phase G1 writes `godot/docs/what-came-along.md`: one row for every activity, place, person, item and song of Appendix A and chapter 14, with its new home and its state. A row may only say "left out" with Yuval's yes.

---

## 3. What a visit feels like

**The first minute of a day.** The door of your house opens. The camera settles. Somebody has swept your step. The board by the campfire has a new note. There is a flag up on your letter box. The light is the light of now.

**The first ten minutes.** Read the letter. It holds today's journey. Shake a tree, water the beans, pick up what the wind brought. Say good morning to two neighbours; one asks a small favour. Look what is in the shop window.

**The next twenty.** Fly out for the journey: to a ghost who wants a second opinion on tea, to a duel you will lose with dignity, to a tram ride through a city of glass. Come home with a story and a game.

**The rest, if you like.** Fish by the rocks, finish the bridge, move the bench a little to the left. Sit on it. Listen.

**Leaving.** Whenever you stop, wherever you are, everything is saved. Going to bed is a pretty way to end, never a duty.

### Loops

| Length | What turns | What it gives |
|---|---|---|
| Seconds | Shake, net, dig, pick up, wave | A small sound, a small surprise |
| Minutes | A favour, a catch, a recipe, a chat | Points, materials, friendship |
| A day | Journey, letters, shop window, visitors, weather | A story and a game chosen for you |
| A week | Festival, market, guest developer | New games, one-of-a-kind furniture |
| A season | Trees, creatures, crops, holidays | A new face of every place |
| A year | House, village, archive, friendships | A world that is only yours |

---

## 4. Pillars

When two ideas fight, the higher pillar wins.

1. **Kind.** No failure that hurts, no fear of missing out, no guilt, no streaks that break.
2. **Discovery is a gift.** A game is offered the way a friend offers one: with a reason, once, and gladly taken back.
3. **It lives without you.** People have plans that are not about you.
4. **Your hands made it.** Everything on Hearth can be moved, made, painted, planted or given away.
5. **Every corner has a wink.** Dry, gentle humour. Never sarcasm at the player.
6. **Runs softly on a small laptop.** Beauty that stutters is not cozy.

---

## 5. Worlds, maps and the round horizon

### 5.1 How a round planet and a building grid live together

The planets of the old game are true balls. Houses, fences and paths need a flat grid. So:

- Every world is a **flat map** in the logic: positions, collisions, paths and saves know nothing about roundness.
- A shared vertex shader bends everything away from the camera, so the ground rolls over a near horizon and trees rise over the edge as you walk. **All** materials use it: ground, water, models, grass, particles, shadows, decals.
- The amount of bending is one global setting; it goes to zero in photo mode from above, in build mode, and as a comfort option.
- Culling boxes are enlarged so nothing pops out at the horizon.
- On the edge of a map there is sea, cloud, fog or cliff, whatever suits the world. From space the same world is a little ball with its landmark on top, as today.

Prove this in phase G0 with one test map before anything else depends on it.

### 5.2 The grid

- 1 cell = 1 metre. Furniture and paths may use half cells.
- Hearth: 128 x 112 cells including beach and sea, three levels of ground, each 2 m higher.
- Terrain is made of cells with rounded corners and is edited in the game (chapter 9). Meshes are built in squares of 16 x 16 cells; only changed squares are rebuilt, spread over several frames.
- Rivers, ponds and falls are terrain. Water flows from high to low by itself.

### 5.3 The nine worlds

| World | What it is now | Why you go |
|---|---|---|
| **Hearth** | Your home. Meadow, one great tree, river, beach, old standing stones, a cave, an old probe with a tilted dish | You live here |
| **Lumen** | Night-violet world of crystals and moss. The place of choosing: Game Match, the catalogue, the hidden gems cave, the taste telescope | To find a game on purpose |
| **Bazaar** | Sandstone, sails, a windmill and the Star Shop under its ribbed dome | Shops, market days, ships |
| **Ironpeak** | Red rock, braziers, the giant sword in the boulder. City: **Ironhold** | Sport among friends: duels, tilts, archery |
| **Hollowmoon** | Fog, lanterns, the skull that is a door. City: **Hollow Town** | Kind ghosts, night creatures, autumn all year |
| **Bloomfall** | Hills, blossom, the lotus gate. **The Wildlands** | Riding, animals, wild plants, the long view |
| **Kettle** | Autumn clay and wheat, the teapot tea house. City: **Kettleton** | Food, crafts, the cinema, the post |
| **Tessera** | Slabs with glowing seams, the clockwork observatory. City: **Prism City** | Books of glass, robots, riddles, music |
| **Skyhop** | Grass-topped pillars above the clouds. City: **Bounce Town** | Jumping, the fair, the balloon |

Colours, skies and characters of each are in Appendix A1. Each world keeps its own weather, plants, creatures, night and song.

### 5.4 Travelling

- Your ship stands on the pad of Hearth. Climb in, turn the brass star map (the galaxy map of today, with the pictures of the worlds), choose, go.
- A flight takes 15 to 25 seconds and hides the loading: the pad falls away, the clouds, space with the Lantern Ring, the worlds and the sun, then the new sky. It may be skipped after the first time.
- **Free flight** is a choice on the star map: the calm flying of today with autopilot, the rock belt with its wrecks and the small home in it, the edge of the solar system, and the twelve **Starlights** with their notes (Appendix A8).
- First arrival at a world plays its **welcome film** with its three hosts (Appendix A1), rebuilt in the engine. Skippable, and to be seen again in the Journal.
- You can also travel by the ferry of Captain Wade, once a week, to nowhere in particular: a small misty islet with something odd on it.

### 5.5 The cities at the new scale

The old cities are 360 x 360 m, made for walking in first person. Seen from above that is empty distance.

- Every district becomes a compact map of about 48 x 48 to 72 x 72 cells, joined to its neighbours by a street, stair, bridge, tram or boat. Walking to the next district is a soft fade of under one second or, where memory allows, no fade.
- Every named place can be entered. Every named person of Appendix A4 is there.
- The silhouette of each district stays: Booksellers' Steps still climb, the Undercity still lies forty-eight steps down, Bounce Town still has no stairs (they voted).
- Ironhold, Bounce Town and the Wildlands have no districts and doors yet. They get them now, from the plans in `LIVING_CITIES_PROMPT.md`: at least five districts and eight places each, and the names, people and stories to go with them.

---

## 6. The player

- A small traveller, about 1.2 m, large head, short legs, readable from behind at 12 m. The coral scarf is always there; its colour can change.
- At the beginning the hosts of Hearth ask who you are, by the campfire: **name, looks, name of your planet's village, birthday** (day and month only, may be skipped). Looks can be changed at any mirror, free, always. Skin, hair, ears, tail, face, freckles and glasses mix freely. There is no question about being a boy or a girl; clothes are clothes.
- **Clothes**: hat, face, top, legs, shoes, bag, scarf, coat. From the tailor's corner of the Star Shop, from Woolsey and from festivals. At least 120 pieces at the end, 40 in the first full version.
- **Moves**: walk, run, hop over a one-cell stream, sit on anything that looks like a seat, lie in grass and beds, lean, wave, swim along the shore in summer, climb ladders.
- **Feelings**: 24 gestures learned from neighbours (wave, laugh, think, bow like a duellist, float like a ghost, beep). Neighbours answer them.
- The player character never speaks written lines beyond the chosen answers.
- **Pockets**: 20 places at first, 40 at the end. Things of a kind stack. What does not fit goes home by post, never lost.

### Tools

| Tool | Use | Our own twist |
|---|---|---|
| Net | Flying and creeping things, jellies | Swing by holding and letting go; tiptoe while held |
| Rod | Fish and other water folk | You hear the bite in the music before you see it |
| Watering can | Plants; wakes sleepy creatures | Rain fills it |
| Spade | Dig, plant, move bushes, find lost things | Rings when something is below |
| Hatchet | Wood from trees; the tree stays | Three pieces a day per tree |
| Hammer | Stone and ore; repairs | Each rock has its own note, five notes make a tune |
| Lantern | Dark places, night creatures | Different glass for different creatures |
| Bow | The Wildlands and the archery range only | See 14.5 |
| Camera | Photo mode; photographs count as finds | Frames for the wall |

Tools do **not** break in the middle of something. They get dull after long use and work slower until you sharpen them at any workbench, for nothing. Tin, brass and star versions are faster and prettier. A tool wheel gives any tool in one press.

---

## 7. Camera and control

- Camera behind and above, about 40 degrees down, 11 to 13 m away, narrow field of view (30 to 35 degrees) so that shapes stay calm. The right stick or mouse turns it in soft steps of 45 degrees and tilts between three heights: near the ground, normal, map-like.
- Indoors the front wall is cut away; the camera turns in steps of 90 degrees.
- In conversation it comes down and closer, with both faces in the picture and the background soft.
- Things in front of the player fade, never pop.
- Mouse and keyboard, and gamepad, both complete from the first phase. Every key can be changed. One-hand layout. Holding can be switched to pressing twice.

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Move / run | WASD / Shift | Left stick / push further or B |
| Do, talk, pick up | E or left click | A |
| Use tool | Left mouse | X |
| Tool wheel | Q | L1 |
| Pockets | Tab | Y |
| Journal | J | Menu |
| Star map (on the pad or in the ship) | M | View |
| Build mode (on Hearth) | B | R1 |
| Photo mode | P | D-pad up |
| Gestures | G | D-pad down |

The most likely action is always shown in a small wooden label at the thing itself. Click-to-walk works too, so the game can be played with a mouse alone.

---

## 8. Time, weather and seasons

- The game follows the computer's clock and calendar. Seasons follow the date; the player chooses northern or southern half of the world.
- **"My hours"**: a player who is only free late may shift the village day by up to eight hours, so that shops are open when they play. Changing it is free and has no penalty. If the clock is turned back or forward, nothing bad happens: no rotten crops, no hurt neighbours, no lecture.
- The day has eight lights: before dawn, dawn, morning, noon, afternoon, golden hour, dusk, night. Each world tints them.
- **Weather** is chosen for each world and day from its own table: clear, high clouds, soft rain, heavy rain with far thunder and no flashing, fog, wind with leaves, snow, and in space weather a drift of star dust. The board says what tomorrow will probably be. Sola the stargazer is right four times out of five.
- **Seasons** change ground, leaves, grass, light, sounds, creatures, crops, clothes and what people talk about. Leaves turn over about ten days, not overnight. Hollowmoon always feels like late autumn, Kettle like harvest, but even they shift a little.
- **When you stay away**: weeds and flowers grow to a pretty limit and stop. Neighbours say they are glad, and tell what happened. Letters wait. Crops that are ripe stay ripe. The daily journeys you missed lie as a small stack of postcards in the letter box: any of them can still be done.

### Holidays of our own

Original festivals, tied to dates or to the first Saturday of a month. None needs a purchase; all furniture from them comes back the year after.

| When | Name | Where | What happens |
|---|---|---|---|
| January | The Long Table | Kettleton | Everybody brings one dish; recipes are swapped |
| February | Letters Without Names | All post offices | Write a kind letter to anybody; guess who wrote yours |
| March | The Great Unpacking | Hearth | Spring swap: put out what you do not want, take what you like |
| April | Kite Day | Skyhop, Hearth | Build and fly; Button and Twig need four people for theirs |
| May | The Quiet Regatta | Kettleton's river | Boats of paper; the slowest wins |
| June | The Night That Forgot | Tessera | Shortest night: neon off, stars on, robots tell their dreams |
| July | The Friendly Tournament | Ironhold | Duels, tilts, pumpkins; everyone bows |
| August | Falling Stars | Every world | Lie down in the grass; wish; star pieces on the beach next day |
| September | First Games Fair | Lumen | Developers show unfinished games; you may leave a kind note |
| October | The Once-a-Year Fright | Hollow Town | The only night they are allowed to frighten anybody, on request |
| November | The Lantern Way | Hearth to the great tree | Every neighbour hangs a light and says what it is for |
| December | The Whole Galaxy at Hearth | Your village | Guests from all worlds, music by all bands, snow by agreement |

Players from every culture should feel at home: these festivals are about light, food, friends and games, not about any religion.

---

## 9. Hearth: making a place your own

### 9.1 The first evening and the first two weeks

1. **Day 1.** Landing, campfire, three hosts (Pip-Pip, Moss, Old Ember) with their welcome. Choose where the tent stands. Collect branches, warm your hands, meet the first two neighbours. In the night a comet falls: it is a small box with a game in it.
2. **Day 2.** Net and rod. Miss Pane writes from Prism City: she is looking for a second shelf for lost things.
3. **Day 3.** The ship is repaired; first flight to Kettle.
4. **Days 4 to 7.** Workbench, first bridge, letter box, the travelling shop cart becomes a stall, third neighbour.
5. **Days 8 to 14.** Tent becomes cabin; the Archive opens; build mode for paths and fences; all worlds are open.

Nothing in the first two weeks may take longer than a day of waiting without something else to do. Everything is optional after day 1. There are no walls of explanation: people show things.

### 9.2 Your house

- Tent, then a one-room cabin, then the rooms of the present cabin, one by one: **fireplace lounge, library, gallery, kitchen, workshop, sleeping loft, glass room, cellar**. When all are built it is the great log hall of the old game.
- Each step costs points and materials. There is no debt and nobody presses you. It is ready the next morning.
- Outside: walls, roof, door, windows, chimney smoke, letter box, all to be changed at the cabin workshop on Bazaar.
- **Everything the old cabin shows returns as furniture that does something:**

| Piece | What it does |
|---|---|
| Library wall | A shelf with the spines of the games you own; take one down to see or start its page |
| Wishlist gallery | Framed covers of the games you wish for; a small lamp when one has news |
| Letter rack | Letters with games, from the post office and from neighbours |
| Taste board | What the galaxy thinks you like, in words and pictures. Pull a pin out and it is forgotten |
| Trophy cabinet | Achievements and sporting cups |
| Collection case | Keepsakes from games |
| Map table | The star map at home |
| TV nook | Trailers, your own photographs as a slide show, the welcome films |
| Gramophone | Songs you have found |
| Traveller's profile | Name, rank, tier, birthday, favourite creature |
| The cat | Sleeps where it is warmest. Is not yours. You are its |

### 9.3 Furniture

- Placed on a half-metre grid, turned in steps of 90 degrees (45 for small things), on floors, tables, walls and ceilings. A free mode without a grid is a setting.
- Most pieces **do something**: lamps switch, taps run, kettles whistle, pianos can be played, shelves hold things you choose, seats can be sat on by you and by guests.
- All cabin pieces, lights and keepsakes of the Star Shop come along with their names and prices (Appendix A6). Add furniture families, one for each world: Hearth log, Lumen crystal, Bazaar brass, Ironhold oak, Hollow velvet, Bloomfall wicker, Kettle clay, Prism glass, Bounce candy. 24 pieces each at the end; 8 each in the first full version.
- Colours can be changed at a workbench with dyes made of flowers.
- Rooms have a mood (light, sound, warmth) that visitors comment on in words. **No scores for taste.**

### 9.4 Build mode

- One key lifts the camera, softens the bending and shows the grid lightly.
- Move your own house, bridges, stairs, fences, lamps, furniture, trees, flowers. Neighbours' houses can be moved with their consent; they are charmed or have conditions ("only if I can hear the water").
- **Paths** in 12 materials. **Terrain**: raise, lower, water, waterfalls, unlocked after about two weeks. Undo and redo. Nothing is destroyed: what is in the way goes into storage.
- Building costs points and materials; changes to the ground are free but take a short, pleasant time.
- **Community buildings** you choose a place for: the Archive, the Star Shop stall and later its branch, the café, the stage, the workshop, the camp ground for guests, the observatory hut, the greenhouse, the arcade.

### 9.5 Plants

- Trees: the kinds of today (round trees, pines, blossom, the crystal bonsai, the starfruit) plus one fruit for each world. Your planet has one at home; others come from trips and friends.
- Flowers: 9 families, each with 5 colours, mixed by planting side by side. The crooked ones go first.
- Vegetables and grains for the kitchen: wheat, pumpkins, beans, berries, tea, mushrooms.
- Weeds are plants too: three kinds are pretty, two are asked for in recipes.
- Grass bends as you walk, and snow and sand keep footprints for a while.

---

## 10. Neighbours

### 10.1 Who

- **Up to 10 live on Hearth**, plus the shopkeeper of the stall and guests. The first two come on day 1.
- Everybody in the cities who has a post there (a shop, a stage, a lamp to light) stays in the city, and visits you. Those with no post, and new people, may move to Hearth.
- For the first full version there are **40 people who can move in**; later 80. Use the body kinds that exist: pig, mouse, tortoise, owl, goose, ram, squirrel, fox, rabbit, cat, badger, frog, hog, otter, mole, bear, robots (bell, lamp, round, square), ghosts (bonnet, round, scarf, small), hooded folk, jellies (fish, leaf, star, sweets). Each new person gets a look of their own: dye, clothes, size, one thing nobody else has.
- How they come: a tent on the camp ground, a stranger met on a trip, a friend's recommendation, a letter. **You always decide.** Leaving is their question and your answer; nobody disappears because you were away.

### 10.2 What makes a person

Each is one data file:

```
name, kind, look, birthday, home world, how they talk, job or passion
loves (3), dislikes (1, mild), favourite place, favourite weather, favourite genre and feeling of game
fears (1, small and human), a secret (told at high friendship), a running joke
friends and rivals (2 to 4 other people), habits by hour, house inside and out
```

Eight ways of talking, which are starting points and never the whole person: **dreamer, grumbler with a soft heart, organiser, storyteller, tinkerer, sleepy philosopher, show-off, shy one.**

### 10.3 Their day

- A timetable by hour, changed by weather, season, mood, friends and what happened yesterday. They garden, fish badly, read, cook, repair, visit, sit, play music, watch stars, sleep.
- They use the furniture and places **you** made. A bench by the water gets a regular.
- They meet and talk to each other in lines you can overhear. They fall out about small things and make up. Sometimes you carry the apology.
- They do things while you are away, and there are traces: a snowman, a mended fence, a note.
- They speak in a soft wordless **hum**, one instrument for each person (clarinet for the owl, kalimba for the mouse, a tuned glass for the ghost), in the melody of the sentence. Written text is always shown.

### 10.4 Friendship

- Grows by talking, favours, gifts, letters, sitting together, doing activities, remembering. It never falls because time passed.
- Six steps: stranger, acquaintance, neighbour, friend, good friend, old friend. Each step unlocks: a nickname, visits without knocking, a recipe, a gesture, their photograph, their secret, a shared little journey.
- People **remember**: what you gave them, which game you took from them and whether you liked it, your birthday, that you were away, that you lost the duel.
- A line is not said twice while others are left (the rule of the old game). Target: 150 lines for each neighbour, 60 for each city person beyond those that exist, and about 1,500 shared ones by weather, season, hour, festival, catch and gossip.

### 10.5 Favours and stories

- Small favours: carry, find, judge, water, taste, settle an argument, lose a race on purpose.
- The **small stories told by several people** (Appendix A5) all come along, unchanged in their words, and now cross worlds. Add one for each new city and six on Hearth.
- No quest log full of duties. The Journal keeps a page "People said", in the player's own time.

### 10.6 Writing

- Short sentences. Dry and tender. Every person could be recognised without their name.
- The voice of the existing lines in Appendix A4 is the standard. Read all of them before writing one.
- No romance system, no cruelty, no jokes about bodies, gender or origin.
- Every text sits in translation tables from the first day (chapter 22). English first, **Hebrew second**, with right-to-left layout: the old game could not show Hebrew, the new one must.

---

## 11. Collecting, and the Archive of Lost and Lovely Things

### 11.1 The Archive

The house of collections on Hearth, a branch of the Glass Library of Prism City. **Miss Pane** runs it by letter and comes on Wednesdays; **Inkling** puts things back in the order of who likes whom. Five wings, built one after the other:

1. **Water**: tanks you walk through, a glass tunnel at the end.
2. **Wings**: a warm glasshouse where everything flies free.
3. **Ground**: roots, bones of friendly giants, crystals.
4. **Lost Things**: odd objects from forgotten games: a key without a door, a sword of cardboard, a map of level zero.
5. **The Arcade of Beginnings**: one playable cabinet for every genre, with the small games of chapter 14, and a wall that tells in simple words how a game is made. Here developers' own games stand with their covers.

Everything given is shown with your name, the date and one sentence by Miss Pane. Creatures are guests: "it may leave whenever it likes; it has not wanted to."

### 11.2 What lives where

Four of each kind per world for the first full version: 108 finds. Double it later. All are invented, all have hours, seasons, weather, a shadow or sound, three facts and one joke.

| World | In the water | In the air and grass | In the ground |
|---|---|---|---|
| Hearth | Button minnow, Lantern carp, Slow perch, The Fish with a Moustache (once a year, only visiting) | Campfire moth, Acorn beetle, Polite wasp, Blue hour butterfly | Fire-ring stone, Probe screw, Root that looks like you, Cabin nail |
| Lumen | Glass eel, Echo fish, Star shrimp, Violet drifter | Crystal cricket, Thought moth, Prism fly, Glowseed | Humming geode, Fallen comet crumb, Sleeping crystal, Unread card |
| Bazaar | Coin fish, Spice snapper, Brass crab, Carpet ray | Sail beetle, Sand skipper, Bargain bee, Sun scarab | Old price tag, Merchant's seal, Desert glass, Half a contract |
| Ironpeak | Ember trout, Shield turtle, Rust pike, Kettle-helm crab | Anvil beetle, Banner moth, Spark fly, Marching ants | Blunt blade, Medal for second place, Giant's button, Red iron |
| Hollowmoon | Fog fish, Whisper eel, Candle squid, Fish that is only a shadow | Lantern moth, Ghost cricket, Velvet spider, Midnight mayfly | Clock hand, Skeleton key, Pressed night rose, Bone of a joke |
| Bloomfall | Mirror trout, Lily frogfish, River sturgeon, Blossom koi | Feather dragonfly, Meadow grasshopper, Hill bumblebee, Wind ladybird | Wagon wheel, Arrowhead of clay, Herb root, Explorer's compass |
| Kettle | Tea carp, Crust catfish, Jam jellyfish, Barge bream | Honey bee, Crumb ant, Kettle fly, Wool moth | Broken teacup, Baker's token, Clay whistle, Flour stone |
| Tessera | Neon tetra-square, Pipe eel, Wire crab, Riddle fish | Pixel moth, Gear beetle, Firefly in B flat, Folding mantis | Loose cog, Lens, Pane of old light, Missing piece |
| Skyhop | Cloud puffer, Balloon fish, Rain sardine, Drop whale (tiny) | Spring grasshopper, Kite butterfly, Bubble bug, Bounce flea | Lost coin, Rubber stone, Candy fossil, Shoe of a champion |

Also to collect: the **city things** (ghost lights, gold medals, blue feathers and the others of Appendix A3), **Starlights**, **songs**, **recipes**, **photographs**, **gestures**, **stamps** on letters.

### 11.3 How catching feels

- **Net**: creatures notice speed and shadow. Tiptoe, wait, let go. A miss is funny, not annoying.
- **Rod**: cast at a shadow; small bites, then the real one: a low note, a pull. Press in time. Big fish take a short, friendly tug of two or three beats. An option gives more time or no timing at all.
- **Spade**: a small star-shaped crack each morning, and a ring under your feet when you are near.
- **Diving** in summer: the seabed, slow, blue, no air meter.

---

## 12. Making things

- **Workbench** (yours, one in each city, one in the Archive) for furniture, tools, fences and clothes. Materials: branch, soft wood, hard wood, stone, clay, iron, brass, wool, glass, crystal, shell, feather, straw, and one special material for each season and world.
- **Recipes** come from neighbours, bottles on the beach, shops, books, festivals and by trying things together. 120 in the first full version, 400 at the end.
- Making takes seconds; making ten at once takes the same seconds.
- **Kitchen**: about 60 dishes at first. Food is to give, to share at the Long Table, to sell at the stall. It never becomes a hunger meter. Damson, Poppy Crumb and the owner of One Long Noodle teach.
- **Crafts with hands**, taken from the old city activities: turning a vase on the wheel (The Warm Wheel), dipping candles (The Tallow House), grinding a lens (Iris Focal), baking three loaves (The Golden Crust), throwing spice (One Long Noodle), mixing dyes (Loop and Purl), blowing a lantern (Wick and Glass). What you make you take home; how well it went is seen in its shape, never in a grade.
- **Pattern desk**: draw your own patterns, 32 x 32 with a palette of 15 colours, for clothes, cloth, paths, flags and signs.

---

## 13. Points, shops and Bazaar

- **Points** are the only currency. They are never bought with money and never turned into money. The word stays "points".
- Earned by: selling at the stall, favours, finds given to the Archive, activities (the present values), achievements (Appendix A7), the weekly market, letters answered.
- **Never by being advertised to**: watching a trailer, opening a store page or adding a game to the wishlist gives no points. Rewards there would make every wish worthless, for the player and for the developer.
- Prices of the Star Shop stay (Appendix A6). New prices must fit them: a relaxed day brings about 300 to 500 points, a busy one up to 1,200. Write the economy as a table and simulate 60 days of three kinds of player before fixing it.
- **Astra** floats behind the counter of the Star Shop on her golden star and shows her picks. Its rooms stay: ship gallery with hangar, furniture boutique, paint workshop, flame room. New: tailor's corner and plant corner. A small stall of hers comes to Hearth in the first week and grows into a shop.
- **The market of Bazaar** every Saturday: traders from every city, one odd thing each. Prices are fair and told in advance; there is no gambling with prices.
- Supporter tiers (Bronze, Silver, Gold, Platinum) count points ever earned and give only decoration.
- **Ships**: all nine, with paint jobs and engine trails. Your ship stands on your pad for everyone to see; each has a small cabin you can furnish with three things.

---

## 14. Everything there is to do in the worlds

All of this exists today and comes along with the same rules, points and humour, rebuilt for the new camera. "Kept as it is" means: port the numbers from the old code, do not guess them.

### 14.1 Lumen, the world of choosing

- **Game Match**: cards of games float before you; swing the sword: one side for "yes", the other for "not for me". Ten cards a round. Counts every card once.
- **The catalogue monolith**: every game, with search, genre, price, feeling, length, "alone or with friends".
- **The hidden gems cave**: games that few people have found yet.
- **The taste telescope**: look at the sky of your taste (chapter 15.4).
- **The mystery comet**: falls near you now and then with one game.

### 14.2 Kettleton

- Trailers at **The Little Moon**: sit down, a trailer plays, then you are asked whether it goes on the wishlist, then the next one starts. Leave whenever you like.
- **The post office**: a letter with a game; if you are curious you stamp it and it goes to the letter rack at home. Sorting nine letters before the tram leaves.
- **The Golden Crust**: "bake your own game": choose dough, filling, spice and heat, and out comes the game that suits it best. Three loaves in three ovens.
- **The Kettle Tea House**: Perfect Cup. **The Tea Round**: a tray to five people.
- **Nine Cushions**: sit still; a cat chooses you. **The Glass Garden**: the great flower that opens when watered. **Loop and Purl**: the giant ball of yarn. **The Tin Whistle**: Gerald the train. **Reed and String**: five bells play, you answer. **The Warm Wheel**: a vase. **Bramble Kitchen**: stir the pot. **Page and Pillow**: read a page from the middle.
- Tram, ferry, punts, Delivery Dash, The Runaway Teapot, the market bell, the parade, the warm shower, the flour boat.

### 14.3 Hollow Town

- **Candle Run** in The Quiet Below; the five leaning candles and the choir of pipes; **Candle Night** among the graves; **Lantern Dash**; The Lost Black Cat.
- The bean under three cups, three clocks and a riddle, dipping five candles, the three ropes of The Patient Bell (one is a cat), the puppet that dances, the great lamp with its colours, thirty-six drawers of jokes, cups that pour themselves, books that fly, the oven that is the moon.
- The fog barge, the night market, the ghosts' waltz. Eerie and kind: nobody here wants to frighten anybody, except once a year, on request.

### 14.4 Prism City

- **The light tram**: a traveller sits across from you, asks what you feel like, tells you about games they love and gets off at their stop. Four travellers today; make it twelve.
- **The Glass Library**: every game is a book of glass; the one you look at comes to meet you, opens in the air and plays its trailer.
- **Light the Floor**, **Memory Chimes**, **Rune Run**, The Missing Gear, the hedge maze.
- Mirrors and a beam, the robot clinic's three wires, the arcade's row of lights, four pinches of spice, four doors of which one tells the truth, the three wheels of the clock's heart, five singing stones, three lenses, a bed in The Soft Landing, the model of the city with you in it, the great eye.

### 14.5 The Wildlands

- You arrive **on horseback, at a gallop**. The horse is called by whistling and becomes yours in time; it may live on Hearth.
- Herds of deer, rabbits, foxes, boars, wild horses, wolves in packs, one old bear.
- **Bow and arrow stay**, as Yuval asked for them, in the Wildlands only. As today: no blood; an animal that is hit lies down and after a while is gone; wolves and boars attack, you have hearts, and if they run out you wake by the fire with Ranger Pike and lose nothing. Ranger Pike's list is in Appendix A9. The village is safe ground.
- Beside it, of equal worth: **Photo Safari** with eight animals and sights, tracking, feeding, brushing the horses, herding sheep with Ada. A setting, **gentle wilds**, makes the animals playful instead of dangerous and turns the bow list into a photo list.
- Trail Run, The Lost Explorer (Juniper), **Relic Hunt** in the explorers' lodge, Old Fen's fishing pier, the windmill, the comet over it.

### 14.6 Ironhold

- **The duel** in the Champions' Ring with blunt swords: watch the shoulder, raise the shield, answer. Three champions. **The tilt** with lances, two riders, three rides. **The siege yard**: pumpkins from the catapult at a wall of 18 blocks. Whoever loses bows; whoever wins bows deeper.
- **Archery range** (45 seconds), **Target Duel**, Banner Run, The Champion's Helmet.

### 14.7 Bounce Town

- **The sky cannon** through stars and bubbles with games in them to a cushion. **Bop a mood**: jellies pop out of tubs and tell by their colour what you feel like playing. **The balloon** with Pilot Fluff or Granny Skipwell, and you may jump out.
- **Sky Course**, **Jelly Tag** (eight in a minute), Coin Rush, The Lost Bunny, bounce pads, no stairs.

### 14.8 Rules for all of them

- Playable in one to five minutes, stopped at any moment, never needed for anything else.
- Best results are remembered and told by people, not by lists.
- Each has a relaxed setting without a clock.
- Each has a reason to come again: another guest, another tune, another season.
- Most end with one game, by the rules of chapter 15.

---

## 15. Discovering games: the heart of it all

If this chapter fails, the rest is a pretty village without a reason.

### 15.1 What a game is in the data

```
id, title, studio, genre (one of six), price, rating or "new", one line
feelings: calm, scary, fast, clever, wander, story, funny
company: solo, friends      length: short, long
cover, 1 to 5 pictures, trailer (optional), https link (optional)
languages, content notes, source: sample | added by a developer
```

Port `game/cozy/finds.py` first. It already knows the feelings of all 24 games, ranks them by wish, taste and what was offered lately, and gives one honest sentence why. **Every** place that offers a game asks this one service, so that all places learn from each other.

### 15.2 The rules of a good recommendation

1. **A reason, and a true one.** "It is gentle and you can play it in short bites", from the data, never invented. A person may say they love a game; they may never claim something about it that is not in its data.
2. **Once.** The same game is not offered again within the last sixteen offers. A "not for me" counts, quietly, everywhere.
3. **At most one offer per activity, and a gentle ceiling per hour.** Outside of the places made for choosing (Lumen, the cinema, the Glass Library), nobody offers a second game within ten minutes. People have other things to talk about.
4. **Four answers, always the same**: wish for it / show me more / not for me / not now. "Not now" costs nothing and teaches nothing.
5. **One out of five is a surprise** from outside the player's usual taste, and says so.
6. **Fairness.** Of games that suit equally well, the one seen least comes first. No place can be bought. If there is ever paid promotion, it is a separate decision for Yuval and is labelled in plain words.
7. **The link opens only on a click**, in the player's browser, after naming the site. Only https.
8. **Content notes are respected**: scary games are only offered to those who once said yes to "something scary". There is a switch for each genre.
9. **No points** for looking at, wishing for or opening a game.

### 15.3 The daily journey

This is why a player comes back tomorrow.

- Every morning there is one letter with a wooden stamp. It holds a small journey of about five minutes: **one world, one person, one thing to do, one game.**
- It is told as a story: "Sister Dong cannot hear the small bell any more. Bring your ears." You go, ring, listen, and at the end she shows you the game she plays because it needs no hearing at all.
- The game is chosen first (by taste, freshness, fairness), then a person who would love it, then an activity that feels like it. Each journey is put together from hand-written parts; write 60 openings, 60 endings and 40 middle parts for the first full version, so that nothing repeats for two months.
- It ends with a **postcard**: a picture of the moment, the cover of the game, the date, the reason. The Journal keeps them in an album. After a year the album is a diary of 365 games.
- Journeys that were missed lie in the letter box and can still be done, up to seven at a time; older ones become postcards without the journey.
- No counter of days in a row. Never.

### 15.4 The sky of your taste

- Over Hearth, each "wish" or "not for me" lights a star; stars that belong together become figures, with names made from your own words ("The Slow Lantern").
- Lie in the grass, look up, and touch a star: it says which game, when and why. **You can put any star out.** Then the galaxy forgets it.
- It is the honest picture of what the game knows about you. It stays on the player's own computer.

### 15.5 "What do I feel like now?"

- The compass in the ship and on the Journal: choose a feeling, how long you have, alone or with somebody. It takes you straight to one person in one place with one fitting game. From start of the program to a suggestion in under a minute.

### 15.6 All the other ways

| Way | How often |
|---|---|
| A neighbour is playing something and is stuck, delighted or in tears | One or two a week for each neighbour |
| A letter from the post office | One a day if you go |
| The comet | Now and then, at night |
| A cover inside a bottle on the beach | Once a week |
| The window of the Star Shop | Changes daily |
| A visitor on the camp ground who loves one genre | Weekends |
| The cinema on Hearth's stage | Thursday evening: three trailers and a talk after |
| Ends of activities | By the rules of 15.2 |
| Dreams: sleep in the capsule hotel or your own bed | One short playable dream made from one game's data |
| Friends' letters (chapter 17) | When friends write |

### 15.7 Wishes with news

If a wished-for game changes (a release, an update, a lower price), the postman brings a card and a small lamp lights on its frame. This needs an online catalogue; until there is one the feature stays off and nothing pretends.

### 15.8 For developers

- The trial of today comes along: a form that adds a game on this computer (title 2 to 32 letters, studio 2 to 28, line 20 to 180, genre, price, cover, 1 to 5 pictures, trailer, https link), checked when saved and again when read. Read `docs/architecture/adr-0003-developer-games.md` and `game/cozy/devgames.py` and keep every safety check. Existing game folders in `~/.cozyrings/games` are read as they are.
- **A place for every game**: an added game gets a stall on Bazaar's Developer Row, its poster in the city of its genre, its trailer at the cinema, a book in the Glass Library, a card in Game Match, and may be chosen for a daily journey.
- **Developer as a guest**: a figure of the developer, made in the same character maker, can stand at the First Games Fair with three lines of their own (checked like all text).
- The page stays honest: "New" instead of stars, "IndieVerse has not checked this game", until there is real checking.
- The links of the developers' corner (Appendix A10) stand at the campfire of Lumen.
- **A public server is not part of this plan.** It needs Yuval's decisions about cost, accounts, checking of content, privacy, age and law. Build the catalogue behind one interface (`GameCatalog`) with a local source now, so that an online source can be added later.

### 15.9 Is it working?

Local numbers only, shown to nobody without a clear yes: offers, answers, pages opened, by place. In play tests ask: which game do you remember? Why was it offered to you? Would you come tomorrow, and for what? The goal: a new player remembers at least two games by name after thirty minutes, and says why one of them was chosen.

---

## 16. The Journal and the Traveller's pages

A real book on the table, with tabs: **Today** (letter, weather, visitors), **People** (who, birthday, what you know, what they said), **Finds**, **Games** (wishlist, owned, heard of, not for me), **Album** (postcards, photographs), **Recipes**, **Map**, **Achievements** (all 17 of Appendix A7, plus about 30 new), **Songs**.

Photo mode: free camera near the player, first person, bending of the world on or off, eight light moods, four frames, gestures, hide labels. Pictures are saved as PNG in the player's picture folder.

---

## 17. Together

- **Phase one of the game is for one player and needs no internet.** Everything must be complete without it.
- **On one computer**: a second player joins with a gamepad on Hearth, same screen. Plan for it in the input code from the start; build it in a late phase.
- **Later, online, only after Yuval's decision**: visit a friend's Hearth with a code; letters with a game inside; leave one thing on a friend's step. Friends only, no strangers, no open chat, everything needing consent, host can close at once. No design may depend on it.
- **Village card**: export Hearth as a picture and a small file that another player can open to walk through, look only. No server needed.

---

## 18. Saving, and bringing the old game along

- Saves in Godot's `user://` folder: `slot/world.json` (or a compact binary with a JSON export), written in the background after every change of importance and at least every 60 seconds, first to a new file, then swapped, with the last five days kept. A broken file never means a lost village: it falls back to the day before and says so.
- Each save carries a version number; every change of format has a migration and a test with a real old file.
- **Bringing the old game along** (asked once, by Old Ember at the campfire): read `~/.cozyrings/save.json` without changing it and carry over points, owned games, wishlist, taste, Star Shop items, ship, paint, trail, light, trophies, Starlights, found games, achievements, city things, letters. Ships and furniture arrive in crates, with a letter. Show what was carried over. Test with copies only.

---

## 19. Comfort and access

- Text in three sizes, a plain font as an option, high contrast labels, reading speed by the player.
- Subtitles for sounds that matter ("bite", "somebody calls").
- No meaning by colour alone; three colour-vision settings.
- Nothing flashes; lightning is a soft glow. No camera shake by default. World bending adjustable down to none.
- No timing needed anywhere: relaxed setting for all activities and catching.
- Pause anywhere. Quiet mode: no surprises, no visitors today.
- Scary things: a switch removes fog, whispers and spiders.
- Playable with mouse alone, keyboard alone, one hand, gamepad.

---

## 20. How it looks

### 20.1 In a sentence

A handmade miniature world, lit like a late afternoon you remember: rounded, slightly crooked, thick at the edges, painted by hand, with real light on it.

### 20.2 The test against shapes

Every model is looked at in plain grey, from the game's camera, before it gets any paint. It fails if:

- you can name the basic shape it was made from;
- an edge is perfectly sharp or perfectly straight for longer than a hand;
- two copies next to each other are the same;
- its silhouette does not tell what it is;
- nothing shows that somebody made or used it.

The art of the present game went through this (`BLENDER_REDESIGN_PROMPT.md`, `design/art/art-bible.md`). Read both; the colour rules, the planet palettes and "warm means people and safety" stay in force.

### 20.3 Style of the new camera

- From 12 m above, details under 5 cm vanish. Put the work into silhouette, big soft shapes, colour and movement. Make heads, hands, tools and handles larger, roofs thicker, doors wider, trees rounder and shorter.
- Proportions: people 1.1 to 1.4 m, about two and a half heads tall; doors 1.8 m; house fronts 4 to 6 m; trees 3.5 to 5 m.
- Materials: soft painted colour with a little grain of wood, clay, wool, stone. Roughness high; shine only on water, glass, brass, crystal, wet things.
- Light: one warm sun with soft shadows, sky light from above, coloured bounce, thin warm rim. Night has blue shadows and golden windows and is always readable.
- Grass in patches that move in waves; petals, seeds, fireflies, chimney smoke, breath in the cold.
- Water: rounded foam lines, rings from rain and feet, a mirror of the sky, clear at the shore.
- Colours by season for each world as one small palette picture, blended by date.
- Faces: eyes and mouth from a small sheet of pictures, blinking, looking at whom they speak to, eight feelings.
- **Animation carries the charm.** Anticipation, overshoot, settling. Ears and tails follow. Idle movements by personality. Nothing slides, nothing snaps.

### 20.4 What can be used from the old game

There are about 1,200 finished model files and their Blender scripts in `art/` (people, animals, ships, furniture, houses of six cities, rooms, nature).

- The shipped `.bmz` files are Panda3D files. Godot cannot read them. Go back to the source: run the scripts of `art/` in **Blender 5.3** with a new exporter that writes **glTF (.glb)**.
- The build tool today is `game/tools/build_art.py` with `art/lib/studio.py` (`export`). Add a glTF way beside it; do not change the old one.
- Pictures: the originals are PNG in `art/textures/`. Check how direction (normal) and roughness images are packed today and write them in the standard way Godot expects.
- Movements: today they are numbers in `art/lib/moves.py`, baked into one picture and played by the graphics card. Write them as normal skeleton animations into the glTF. New ones for the new game: run, tiptoe, net, cast, reel, dig, chop, water, pick up, show, sit on the ground, lie, sleep, cry a little, dance (4), knit, garden.
- **Do not assume every model fits.** Make a table: keep / simplify / proportions / rebuild. Expect ships, animals, keepsakes and most furniture to be kept, people to get new proportions, and most houses and trees to be rebuilt for the new view.
- Name rules, one origin for each kind, metres, forward direction, and a test that opens every file in Godot and measures size, triangles and materials.

### 20.5 Screens

- Wood, paper, brass, wool. Boards, cards, tickets, stamps, labels tied with string. The starkeeper's table of the present title screen (walnut cabinet, brass orrery, a drawer for each line of the menu) is loved: rebuild it as the title of the new game, with your own Hearth outside the round window at the present hour.
- Few words, big targets, one thing at a time. No bars of numbers over the village. In the normal view only: the hour and weather (small, fades out), and the label of what you can do.
- Speech: a paper strip low in the picture, the name on a cloth tag in the person's colour, words that matter in a warm colour, up to four answers.
- Do not copy the shape of speech bubbles, icons or menus from known games.
- Font: Comfortaa (open licence, already in the project) has no Hebrew. Find a rounded open-licence family for Hebrew, show it, ask, then add its licence text.

---

## 21. How it sounds

- **Music by the hour**: 24 short pieces for Hearth would be ideal; begin with 8 (one for each light of the day), each with a layer for rain and one for snow. Each world has a theme that keeps its colour at every hour. Instruments: felt piano, kalimba, clarinet, accordion, nylon guitar, celesta, soft tape noise.
- Music breathes: it stops for a while, and then you hear the place.
- The eleven tracks of today (`game/assets/music`) may only be used once their rights are confirmed in writing: this question is still open. Until then use them in private test builds only, and never commit new songs to the public repository.
- **Songs to collect** on the gramophone, played by Tumble, Reed, Sonata and the robot march band.
- **Sounds** of today (`game/assets/sfx`, made by scripts in `game/tools/make_*sfx.py`) come along: steps, chimes, tram bell, clock, purring, hoofs, howl, and the voices of the districts. Make new ones the same way: a sound for every ground, every tool, every material, doors, drawers, paper.
- Voices: the wordless hum of 10.3. Our own; not sped-up speech, not letters read aloud.
- Loudness: separate sliders for music, nature, things, voices. Nothing startles.

---

## 22. How it is built in Godot

### 22.1 Ground rules

- **Godot 4.8 stable**, standard version with **typed GDScript**. Yuval already has it on this computer: `C:\Users\admin\Downloads\Godot_v4.8-stable_win64.exe\` (a folder with the program and its console version). Export templates are a separate download: ask when they are needed.
- Blender 5.3 is installed. Python for old tools: `py -3.13`.
- Read the documentation of 4.8 for anything that may have changed between versions. Do not write from memory of older versions.
- No plugins at first. If one would save much work, write a decision record (what, licence, size, what if it dies) and ask.
- Windows first. Do not close the door to a gamepad console or a web page: no Windows-only code outside one file.

### 22.2 Folders

```
godot/
  project.godot
  core/        clock, calendar, weather, save, events, random by day, settings
  world/       grid, terrain, bending shader, water, seasons, loading of maps
  player/      moving, tools, camera, input, pockets
  people/      brain, timetable, talk, friendship, faces, hum
  finds/       creatures, plants, digging, archive
  making/      recipes, workbench, kitchen, crafts, patterns
  home/        house, furniture, build mode
  discovery/   catalogue, ranking, offers, daily journey, taste sky, trailers, developer form
  places/      one folder for each world and city
  play/        the small games, one folder each, one shared frame
  ui/          book, pockets, talk strip, shop, title
  data/        JSON and resources: people, lines, items, recipes, games, festivals
  art/ audio/  imported files only
  tests/       unit, scenes, tours, speed
  docs/        decisions, what-came-along.md, how-to
  tools/       import, checks, exporters
```

### 22.3 Principles

- **Data before code.** A new neighbour, item, recipe, creature, festival or journey is a file, not a script. A checker reads all data at every test run: missing texts, unknown items, people who love things that do not exist, two people in one bed.
- **Logic without pictures.** Clock, economy, friendship, ranking, growth and timetables run without a scene, so they can be tested in a second and a year can be simulated in a minute.
- **Chance by day**: what a day brings comes from a seed of save and date, so that it is stable, testable and cannot be changed by reloading.
- **Signals** through one small event hub; no script reaches across the tree for another one.
- **Smooth**: heavy work (maps, ground meshes, models) in threads and in slices per frame. No frame over 50 ms during play; loading hides behind a flight, a door or a fade.
- **All words** in translation files by key, with Hebrew set right to left. No joined-together sentences; use whole sentences with places for names. Hebrew needs forms for the person spoken to: prefer wordings that need none, else ask the player how they want to be addressed.
- Small files, clear names, one purpose each. A comment says why, not what.

### 22.4 Things that will go wrong, so solve them early

1. Bending and shadows, culling, picking with the mouse, water, particles. Mouse picking works on the flat world.
2. Finding ways on ground that the player changes: keep a cell graph (AStarGrid2D for each level, with links for stairs and bridges), not a baked mesh.
3. Ten people, forty creatures and grass on built-in graphics: MultiMesh for grass and small things, far people move less often.
4. Clock changes, summer time, leap days, midnight during a talk.
5. Trailers: Godot plays Ogg Theora by itself; the developer form accepts MP4 and WebM today. Find out what 4.8 can play, and write a decision record with choices (turn into Theora at adding, or a plugin). Do not promise formats before.
6. Growing saves. Measure after a simulated year.
7. Hebrew mixed with English names in one line.
8. Text files with thousands of lines that nobody has read. Every line is read by a person before release.

### 22.5 Speed and size

Yuval's laptop is the measure: **Intel Core 5 120U with built-in graphics, 16 GB, 1600 x 900.**

| | Low | High |
|---|---|---|
| Middle frame on Hearth, on the charger | under 16.6 ms | under 25 ms |
| 95 of 100 frames | under 22 ms | under 33 ms |
| Triangles in view | under 400,000 | under 900,000 |
| Draw calls | under 500 | under 1,000 |
| Memory of the game | under 1.5 GB | under 2.5 GB |
| Start to title / title to village | under 8 s / under 8 s | same |

- These are goals, not measurements. The old game measured between 17 and 36 ms on Low in its large cities, depending on the city and on how fast the laptop ran that day, so this is a real improvement and must be designed for.
- In phase G0 try the **Mobile** and **Compatibility** renderers (and Forward+ for comparison) with the same test village on this laptop, on the charger, and choose by numbers and pictures.
- Measure on battery and on the charger, and never compare one with the other. No scene may get more than 10% slower without a word to Yuval.
- Download **under 300 MB** as a ZIP. Not one byte more without Yuval's yes. Share materials, use one palette and trim sheets, textures up to 1024, 2048 only for a few. Report the size at every phase.

---

## 23. Testing

- **Unit tests**, run by one command without a window: all logic of 22.3. Write our own small runner unless a test plugin is approved.
- **A year in a minute**: simulate 365 days with a daily player, a weekend player and one who disappears for four months. Check economy, repetition of lines, friendship, crops, saves, and that the third player is greeted kindly.
- **Tours**: a scripted player walks every map, enters every place, talks to everybody, plays every activity to win, lose and leave, and takes pictures.
- **Placement tests**: nobody stands inside a table or a bridge; every door can be entered and left on both sides; everything placed can be reached. (All three happened in the old game.)
- **The built program is tested, not only the editor.** In the old game two cities crashed only in the built version, because their code was missing from it. Run the tours in the exported program before every report.
- **Looks**: fixed cameras at fixed hours and seasons, before and after, side by side.
- **Speed**: one command that writes a table.
- **Real people**: by the third phase somebody who is not in the project plays for thirty minutes without help. Write down where they stop, smile and ask.

---

## 24. What we will not do

- Real money, loot boxes, random paid things, energy, timers that can be bought off.
- Streaks, "last chance", messages that pull people back by fear.
- A copy of any other game, in whole or in recognisable parts.
- Accounts, tracking or anything online without Yuval's yes.
- Blood, cruelty, frightening children, religious symbols, flashing.
- Pictures or music made by others without a clear free licence.
- Unread text, invented facts about real games, invented reviews.
- A hundred half things. Better forty that are finished.

---

## 25. The order of work

One phase at a time. Each ends with: tests run and reported, pictures from the running game, measured speed and size, a program Yuval can open with one double click (`PLAY-HEARTH.bat`), a short Hebrew report that says what is not finished, and **a stop until Yuval says yes.**

| Phase | What | Ready when |
|---|---|---|
| **G0 Proof** | Empty project, bending shader, camera, a traveller who walks, a tree, a house, water, grass; ten old models through glTF; three renderers measured | A 48 x 48 map feels like a little planet, runs within 22.5, and Yuval likes the look |
| **G1 Bring it over** | Export of all data and dialogue to JSON, checker, table of models, `what-came-along.md`, ranking of games ported with tests | Every item of Appendix A is in the new data, counted against the old code |
| **G2 One good evening** | A piece of Hearth: tent, fire, day and night, rain, net, rod, spade, pockets, saving, two neighbours with a day, talk, friendship, one letter with a game | Somebody plays 30 minutes and wants to go on. **This phase decides everything: polish it until it is lovely** |
| **G3 Home** | House and rooms, furniture that works, build mode, paths, shops stall, workbench, 40 recipes, plants | A player builds a place they want to show |
| **G4 The reason to come back** | Daily journey, postcards, taste sky, compass, Archive with two wings, seasons, the first three festivals, simulated year | 14 simulated and 7 real days without boredom or repetition |
| **G5 Out into the galaxy** | Ship, star map, flights, Bazaar with the Star Shop, Lumen with all ways of choosing, welcome films | A visit to both worlds is worth it without buying anything |
| **G6 Kettleton** | The first whole city: seven districts, eleven places, all people, stories, activities, cinema, post, bakery | Everything of 14.2 done and liked; time and size for the next cities known |
| **G7 Hollow Town and Prism City** | Same measure | 14.3, 14.4 |
| **G8 Ironhold, Bounce Town, the Wildlands** | Same measure, with their new districts | 14.5 to 14.7 |
| **G9 The full year** | 40 neighbours, 12 festivals, 108 finds, 120 recipes, five wings, terrain building, swimming, music for every light | A year can be played |
| **G10 For developers and friends** | Developer form, Developer Row, First Games Fair, village card, second player on one computer | A real developer adds a real game and meets it in the world |
| **G11 Finish** | Hebrew, access, speed, size, licences, old saves, installer or ZIP, final tours | Ready to be given to strangers |

If a phase turns out to be too big, split it and say so. If something in this document is wrong or a better idea appears, say it, give one recommendation and ask. Do not quietly build something else.

### What to do first

1. Read `CLAUDE.md`, `production/session-state/active.md`, `design/art/art-bible.md`, `LIVING_CITIES_PROMPT.md`, the ADRs in `docs/architecture/`, and look at the pictures in `production/qa/evidence/living-cities/`.
2. Write a one-page plan for G0 in Hebrew for Yuval: what will be shown, what must be downloaded (if anything), what could go wrong.
3. Wait for the yes. Then build G0 and nothing else.

---

# Appendix A. Content of the present game (written out from its source files)

Generated from `game/cozy/*.py`. Keep every name, price and line unless a chapter above says otherwise. The complete dialogue is larger than what is shown here: phase G1 exports all of it to JSON.

## A1. The nine worlds

| World | Role | Line | Ground colours | Sky | Welcome hosts |
|---|---|---|---|---|---|
| Hearth | Home | Your cabin, your games, your rank. | #4b6a3c #93a862 #7c6a58 #e8b44e | #5683c0 #f2c28e | Pip-Pip, Moss, Old Ember |
| Lumen | Discovery | Game Match, the catalog and other ways to find your next favourite. | #3a376a #6c62b2 #2e2a4c #8ee4e0 | #2e2666 #c49ad6 | Glim, Nova, Quasi |
| Bazaar | Points Shop | Spend the points you earn on items made by developers. | #bf935c #e2c288 #9a6e4a #c4503e | #c98a58 #fbe0b0 | Tally, Brass, Coinwhisker |
| Ironpeak | PvP World | Duels, arenas and friendly rivals. | #7e3a2e #b26446 #4a302c #e89a5e | #5e2632 #e89a6a | Vexa, Grom, Kiri |
| Hollowmoon | Horror World | Lanterns, fog and things that go bump. | #26352c #4a6250 #363640 #c8eca4 | #121e1c #3c5c50 | Flicker, Moth, Grimsby |
| Bloomfall | Open World | Wander anywhere. Every hill hides a story. | #5a8644 #a2bc6c #8c7c6c #e69cc2 | #74a6d6 #fbd4de | Fern, Sorrel, Tumble |
| Kettle | Cozy Worlds | Farms, bakeries and warm little towns. | #8a5c34 #c8924e #6e5040 #f4d48c | #c07a54 #f8d8a8 | Biscuit, Clove, Little Mabel |
| Tessera | Puzzle Nebula | Fold, turn and click: the satisfying kind of stuck. | #285e66 #4ea29c #2c4a52 #eee0a6 | #1e5560 #bde4d8 | Q-3, Prism, Lemma |
| Skyhop | Platform Peaks | Jump, dash, land it, do it again. | #46784a #8cba6c #706e7a #f6cc6e | #4a80d0 #d4e6f8 | Boing, Zippy, Puff |

**What the hosts say in the welcome films**

- **Hearth**: Welcome home, traveller! Hearth is small, but it is all yours. / Your cabin, your library and your ship pad are here. Everything you collect comes home. / From Hearth, every world in the galaxy is one short flight away.
- **Lumen**: Welcome to Lumen, where the games find you. / Swipe through Game Match, dig in the Hidden Gems cave, and browse every game in the catalog. / Tell us what you like, and Lumen will light the way.
- **Bazaar**: Welcome to Bazaar, the friendliest market in the galaxy! / Visit Astra at the Star Shop: ships, paint, engine trails and treasures for your cabin. / Everything here costs points, never money. Play, explore, and spend them with us!
- **Ironpeak**: Welcome to Ironpeak, home of friendly rivals! / Step into Ironhold, a city of banners and arenas, and train in its Duel Hall. / Grab a sword, find a rival, and play the best duel games in the galaxy.
- **Hollowmoon**: Welcome... to Hollowmoon. Do not worry, we only look scary. / Walk the streets of Hollow Town, and if you are brave, visit the Abandoned House. / Light a candle, keep it close, and try the spookiest games we know.
- **Bloomfall**: Welcome to Bloomfall! Every hill here hides a story. / Walk into The Wildlands, where the deer roam free, and call at the Explorer's Lodge. / Big worlds, slow walks, and games you can happily get lost in.
- **Kettle**: Welcome to Kettle! The kettle's always on. / Stroll through Kettleton for buns, cats and good company, and pop into the Tea House. / Warm games for slow evenings. Stay as long as you like.
- **Tessera**: Greetings. You have arrived on Tessera. Probability of fun: very high. / Prism City glows all night. Its floor of lights is in the Lightworks. / Every puzzle has an answer. Our favourite answers are games.
- **Skyhop**: Boing! Welcome to Skyhop! / Bounce into Bounce Town right over the rooftops, and train at the Jump School! / Jump, dash, land it, do it again. Our favourite games do exactly that!

## A2. The 24 sample games

Made-up samples. Real games added by developers stand beside them and later replace them.

| id | Title | Studio | Genre | Price | Rating | Line |
|---|---|---|---|---|---|---|
| ironbloom | Ironbloom Arena | Two Anvils | PvP | $14.99 | 4.6 | Grow armour out of flowers, then duel your friends in a greenhouse arena. |
| lowtide | Duel at Low Tide | Brine Games | PvP | $7.99 | 4.3 | Fencing on sandbars that vanish when the tide comes in. |
| shardball | Shardball | Glasshouse | PvP | free | 4.1 | Three-a-side football with a crystal ball that splits when you kick it too hard. |
| rookruin | Rook & Ruin | Quiet Castle | PvP | $11.99 | 4.7 | A tactics duel where every capture crumbles a piece of the board. |
| lantern | The Lantern Keeper | Moth Lamp | Horror | $12.99 | 4.8 | Keep one lantern lit through a long night at a lighthouse that is not quite empty. |
| hollowpines | Hollow Pines Motel | Room 9 | Horror | $9.99 | 4.4 | Check guests in, keep the books, and never open room 9. |
| whisper | Whisper Engine | Static Owl | Horror | $16.99 | 4.2 | Fix an old radio that picks up voices from the house you are standing in. |
| marrow | Night Shift at Marrow St. | Bonelight | Horror | $5.99 | 4.0 | A corner shop, a ringing bell and customers who should not exist. |
| wildroot | Wildroot Wander | Fern & Fox | Open world | $19.99 | 4.7 | An island with no map markers. Follow birdsong, find ruins, plant a garden. |
| saltwind | Saltwind Isles | Paper Boat | Open world | $17.99 | 4.5 | Sail between floating islands and chart the sea yourself. |
| paperskies | Under Paper Skies | Inkwell | Open world | $13.99 | 4.6 | An open world drawn in pencil. Erase a wall to walk through it. |
| moths | Caravan of Moths | Dusk Road | Open world | $8.99 | 4.2 | Lead a night caravan across a desert that only exists after sunset. |
| teacup | Teacup Harbor | Kettle Club | Cozy | $14.99 | 4.8 | Run a tiny tea shop on a harbour where boats bring new leaves every morning. |
| mossymail | Mossy Mail Co. | Snail Post | Cozy | $6.99 | 4.5 | Deliver letters across a forest village on a slow, determined snail. |
| ring9 | Little Bakery on Ring 9 | Orbit Oven | Cozy | $12.99 | 4.6 | Bake bread for a space station crew. Every planet brings new flour. |
| snowdrop | Snowdrop Inn | Woolly Hat | Cozy | $9.99 | 4.4 | Keep a mountain inn warm through winter. Knit, cook, listen. |
| foldlight | Fold the Lighthouse | Crease | Puzzle | $7.99 | 4.7 | Fold the paper world in half to line up light beams. |
| tangram | Tangram Tides | Seven Pieces | Puzzle | $4.99 | 4.3 | Build boats out of seven shapes and see if they float. |
| clockgarden | Clockwork Garden | Brass Bee | Puzzle | $11.99 | 4.6 | Wind up mechanical flowers so they bloom in the right order. |
| mirrorlane | Mirrorlane | Two Sides | Puzzle | $9.99 | 4.5 | Guide two characters through a street and its reflection at once. |
| pipmoon | Pip & the Paper Moon | Small Lantern | Platformer | $12.99 | 4.8 | A tiny paper hero climbs to a moon made of folded paper. |
| hopcomet | Hop Hop Comet | Bounce House | Platformer | $5.99 | 4.2 | Ride comets between planets. Miss one and you orbit forever. |
| skyline | Skyline Sprint | Rooftop | Platformer | $10.99 | 4.4 | A speedrun across a city at sunrise. Every level is one breath long. |
| rabbit | Rooftop Rabbit | Carrot Cloud | Platformer | free | 4.1 | A rabbit delivers carrots by jumping between chimneys. |

## A3. The six cities

### Hollow Town (Horror)

A foggy old town of crooked houses, lanterns and quiet graves.

- Centre: The Old Chapel. Known places: Raven Square, The Graveyard, Lantern Lane, Mill Pond.
- Hidden games stand at: The Crooked Well, The Bell Tower, The Willow Graves, The Shuttered Shop.
- Run: **Lantern Dash** (Run through the ten ghost lights before the clock runs out).
- Search: **The Lost Black Cat** (Shadow, the inn cat, ran off into town. Find her).
- Thing to collect: ghost light.
- Building on the planet: The Abandoned House (Creaky floors, candlelight and dust sheets).
- Passers-by call: "Evening." "Mind the fog." "Lovely dark tonight." "Shh... listen." "Lantern's on, all's well." "Boo. Sorry. Habit."

Districts: **Chapel Hill** (The old heart of Hollow Town); **The Lantern Quarter** (The market opens when the sun goes home); **The Tallow Wharf** (Wax, rope and quiet water); **Clockmakers' Row** (It is always nearly midnight); **The Theatre District** (Tonight: closed. Tomorrow: closed. Listen anyway); **The Fog Canal** (Do not count the boats); **The Old Graveyard** (Everybody here is very well behaved); **The Raven's Rest** (The last inn before the dark).

Places to enter: **The Night Loaf** (Night bakery, The Lantern Quarter); **The Velvet Eye** (Fortune parlour, The Lantern Quarter); **Wick and Glass** (Lantern workshop, The Lantern Quarter); **The Tallow House** (Candle works, The Tallow Wharf); **Hollis and Daughter** (Clockmaker, Clockmakers' Row); **The Little Strings** (Puppet theatre, The Theatre District); **The Pale Cup** (Ghosts' tea room, The Fog Canal); **Grin and Berry** (Cheerful undertakers, The Old Graveyard); **The Patient Bell** (Bell tower, The Old Graveyard); **The Raven Inn** (Inn, The Raven's Rest); **The Library of Whispers** (Library, The Raven's Rest); **The Quiet Below** (Under the Old Chapel, Chapel Hill).

Things that happen now and then: The Patient Bell strikes on the hill. The ravens answer. Music from the graveyard: the ghosts are coming down for their evening walk. The fog comes up from the canal to look around. It means no harm. Something long and quiet is gliding up the canal. The wax barge is here.

### Ironhold (PvP)

A fortress town of stone towers, banners and training yards.

- Centre: Champions' Ring. Known places: Smithy Square, Archers' Yard, The Keep, Shield Gate.
- Hidden games stand at: The Anvil Tower, The Banner Hall, The Lion Fountain, The Old Barracks.
- Run: **Banner Run** (Sprint through the ten banner gates around the fortress).
- Search: **The Champion's Helmet** (Someone hid the champion's golden helmet. Find it).
- Thing to collect: gold medal.
- Building on the planet: The Duel Hall (Braziers, banners and a sword in the stone).
- Passers-by call: "Good morrow!" "Stand tall!" "Training today?" "Well met!" "Mind the arena dust." "Fine boots!"

### The Wildlands (Open world)

Hills, forests, a lake and a frontier village, far bigger than the valley.

- Centre: Frontier Village. Known places: Mirror Lake, The Stone Circle, The Great Tree, Windmill Hill.
- Hidden games stand at: The Lake Pier, The Stone Circle, The Great Tree, The Lookout.
- Run: **Trail Run** (Run the ten trail markers across the wild lands).
- Search: **The Lost Explorer** (Old Juniper went looking for herbs and did not come back. Find her).
- Thing to collect: blue feather.
- Building on the planet: The Explorer's Lodge (Maps, a globe and a window on the hills).
- Passers-by call: "Lovely day." "Hear the birds?" "Off exploring?" "Mind the sheep." "Wind's from the west." "Hello, wanderer."

### Kettleton (Cozy)

A warm little town of cottages, cafes, gardens and string lights.

- Centre: Teapot Fountain. Known places: Bakery Corner, Flower Gardens, Windmill Green, Cafe Row.
- Hidden games stand at: The Book Cafe, The Rose Garden, The Old Windmill, The Toy Shop.
- Run: **Delivery Dash** (Deliver warm buns through the ten bakery hoops).
- Search: **The Runaway Teapot** (A little teapot hopped off the cafe counter. Find it).
- Thing to collect: sugar cube.
- Building on the planet: The Kettle Tea House (Tea, jars of leaves and string lights).
- Passers-by call: "Morning, dear!" "Tea's on." "Nice scarf!" "Smell that bread?" "Hello hello!" "Lovely to see you."

Districts: **Teapot Square** (The old heart of Kettleton); **The Garden Quarter** (Greenhouses, beehives and jam); **Bakers' Lane** (Follow your nose); **The Craft Yards** (Clay, wool and sawdust); **The Railway Halt** (Mind the little tram); **The River Walk** (Boats below, music above); **Booksellers' Steps** (Every stair has a story).

Places to enter: **The Golden Crust** (Bakery, Bakers' Lane); **Page and Pillow** (Book cafe, Booksellers' Steps); **The Glass Garden** (Flower house, The Garden Quarter); **Loop and Purl** (Knitting shop, The Craft Yards); **The Tin Whistle** (Toy maker, The Craft Yards); **Halt Post Office** (Post office, The Railway Halt); **Nine Cushions** (Cat cafe, The River Walk); **Reed and String** (Music shop, The River Walk); **The Warm Wheel** (Potter's studio, The Craft Yards); **Bramble Kitchen** (Jam kitchen, The Garden Quarter); **The Little Moon** (Cinema, The Railway Halt).

Things that happen now and then: The clock at the halt strikes. Market time! Music! A little parade is coming down the avenue. A warm shower passes over Kettleton. A long whistle from the river. The flour boat is coming in.

### Prism City (Puzzle)

A night city of glass towers, glowing lines and a hedge maze.

- Centre: The Great Cube. Known places: The Hedge Maze, Pyramid Park, Neon Square, The Gearworks.
- Hidden games stand at: The Maze Heart, The Glass Spire, The Pyramid, The Gearworks.
- Run: **Rune Run** (Pass through the ten glowing runes in order).
- Search: **The Missing Gear** (The city clock lost its golden gear. Find it).
- Thing to collect: prism shard.
- Building on the planet: The Lightworks (Gears, stars and a cube that never sits still).
- Passers-by call: "Greetings." "Hello, solver." "Beep. Hello." "Ah, a thinker." "Mind the gears." "Puzzling day?"

Districts: **The Cube Plaza** (Everything turns round it, and it turns too); **The Neon Arcades** (It never rains under the glass); **The Gearworks** (Where robots take their first step); **The Night Gardens** (The dark is only where the flowers are not); **The Undercity** (Forty-eight steps down, and warm); **The Glass Heights** (The sky comes down here to look at itself); **The Observatory** (Speak softly, the stars are working).

Places to enter: **The Thousand Levels** (Arcade, The Neon Arcades); **One Long Noodle** (Noodle bar, The Neon Arcades); **The Soft Landing** (Capsule hotel, The Neon Arcades); **The Clock Core** (Heartbeat of the city, The Gearworks); **Loose Screws** (Robot clinic, The Gearworks); **The Lightworks** (Light, made by hand, The Gearworks); **The Glass Library** (Please think lightly, The Night Gardens); **The Shell** (Music laboratory, The Night Gardens); **The House of Perhaps** (Riddles?, The Undercity); **Iris Focal** (Lens grinder, The Undercity); **You Are Here** (Maps and white spots, The Glass Heights); **The Great Eye** (Observatory, The Observatory).

Things that happen now and then: The Clock Core strikes. Every robot in the city taps along. Boots on the avenue! The robots are practising their march again. A fine rain over Prism City. All the lights lie down in the street. Look up! Stars are falling over the Observatory. Make a wish, make two.

### Bounce Town (Platformer)

A bright town of candy towers, bounce pads and rooftop paths.

- Centre: The Flag Tower. Known places: Spring Square, Mushroom Park, Cloud Steps, Bubble Plaza.
- Hidden games stand at: The Spring Park, The Candy Tower, The Mushroom Grove, The Cloud Steps.
- Run: **Coin Rush** (Grab the ten giant coins, some are up on the roofs).
- Search: **The Lost Bunny** (Hoppy jumped off somewhere in town. Find the bunny).
- Thing to collect: star coin.
- Building on the planet: The Jump School (Floating platforms, springs and coins).
- Passers-by call: "Boing!" "Hi! Hi!" "Race you!" "Watch your step!" "Nice jump!" "Up we go!"

## A4. People with a name

### Hollow Town: the eight who were always here

- **Old Tobias**, the lamplighter. "Forty years I've lit these lamps. The trick is to light the last one before you get scared of the dark."
- **Wren**, the gravedigger's daughter. "I keep the graves tidy so the ghosts feel welcome. They tidy up after themselves, mostly."
- **Madame Wisp**, the fortune teller. "Your future? You'll come back here. Everyone does. Partly for the tea, partly for the fog."
- **Brother Ash**, the bell ringer. "The bell is heavy, but the stairs are worse. Two hundred and twelve. I count them every night."
- **Nell**, who runs the night bakery. "Night bakers are the happiest people in town. Everyone else is asleep, so the bread is all ours."
- **Mister Hollis**, the clockmaker. "I fix every clock in Hollow Town, and they all stop at the same minute anyway. I've made peace with it."
- **Pale Agnes**, a very polite ghost. "Being a ghost is mostly waiting. I've read every book in the library twice. Through the covers."
- **Crispin**, the lantern seller. "Blue lanterns for courage, green for luck, gold for coming home. I sell a lot of gold ones."

### Hollow Town: those who came with the big city

- **Crumbwick**, the night baker (mole; The Night Loaf). "I bake from dusk to dawn. Bread that has never seen the sun is much calmer."
- **Pip-Pip**, who draws the faces on the rolls (ghost, small; The Night Loaf). "This one is surprised. This one is VERY surprised. This one has just met you."
- **Ottoline Veil**, who reads tea, cards and gloves (cloaked figure, shawl; The Velvet Eye). "Sit. I see a door. You came through it. You see? It works."
- **Third Cousin Mortimer**, who is only visiting (ghost, scarf; The Velvet Eye). "I came to ask Ottoline when I shall leave. She said: later. That was eighty years ago."
- **Isolde Wick**, who makes lanterns (owl; Wick and Glass). "A lantern is a small room for a small guest. Make the guest comfortable."
- **Glim**, who holds the light (young mouse; Wick and Glass). "I hold the light while Isolde works. It is the most important job. If I sneeze it gets dark."
- **Hedda Tallow**, mistress of the candle works (pig; The Tallow House). "Dip, wait, dip, wait. People say it is slow. People have never been a candle."
- **Stub**, who trims the wicks (cloaked figure, patches; The Tallow House). "I used to be taller. That is a candle joke. I have eleven of them."
- **Tilda Hollis**, the clockmaker's daughter (young fox; Hollis and Daughter). "Father says every clock in town stopped at the same minute. I say they are all waiting for the same thing."
- **Barnabus Tick**, who winds things up (tortoise; Hollis and Daughter). "I am exactly on time. For which day, that is the question."
- **Signor Felt**, who pulls the strings (cat; The Little Strings). "I pull the strings, the puppets do the acting. On Mondays it is the other way round."
- **Little Oh**, who is certainly not a puppet (ghost, round; The Little Strings). "I am NOT a puppet. Look. No strings. I checked twice."
- **Lady Muslin**, who pours the tea (ghost, bonnet; The Pale Cup). "One lump or two? It makes no difference to us, it falls straight through. But one likes to be asked."
- **Mister Hem**, who is in the chair by the window (ghost, round; The Pale Cup). "I have been reading this page for a century. It is a very good page."
- **Professor Grin**, the cheerful undertaker (cloaked figure, hat; Grin and Berry). "Come in, come in! No appointment? Splendid! Nobody ever has one!"
- **Berry Tallow**, who arranges the flowers (goose; Grin and Berry). "Ha! You should see your face! Nobody expects the yellow curtains!"
- **Sister Dong**, who listens to the bell (cloaked figure, keeper; The Patient Bell). "Pardon? You must speak up. I am the bell's best friend."
- **Mother Corvin**, innkeeper of the Raven (badger; The Raven Inn). "The last inn before the dark, love. And the first one after it."
- **Coachman Hush**, whose soup is too hot (cloaked figure, hat; The Raven Inn). "Shh. My horse is asleep. You cannot see her? Good. She is shy."
- **Fable**, a travelling teller of tales (young fox; The Raven Inn). "Give me a word and I will give you a story. Turnip? Oh, that is a sad one."
- **Miss Hush-Hush**, the librarian (owl; The Library of Whispers). "In most libraries you must be quiet. In this one the books are the ones who whisper."
- **Inkling**, who puts the books back (young rabbit; The Library of Whispers). "I put them back in the order of who likes whom."
- **Old Quiet**, keeper of the crypt (cloaked figure, shawl; The Quiet Below). "Mind your head. And mind the echo, it is older than the chapel."
- **Marigold Moth**, who sews for the night market (ghost, scarf; in the street). "Scarves! Warm ones, cold ones, and one that you only feel on Sundays!"
- **Jonah Turnip**, who sells pumpkins and denies it (hog; in the street). "These are not pumpkins. These are turnips with ambition."
- **Moth**, who is always it (young mouse; in the street). "Tag! No? You do not know the rules? There are no rules! Tag!"
- **Sixpence**, the ferrywoman in the fog (cloaked figure, keeper; in the street). "One penny there, and back you may think about it."
- **Gutterby**, the old rope maker (frog; in the street). "I fish for whatever the fog drops. Hats, mostly. One Tuesday."
- **Constance Cog**, who sweeps up lost minutes (ram; in the street). "You would not believe how many minutes people drop in this street."
- **The Night Watchman**, who watches the night (cloaked figure, hat; in the street). "I watch the night. So far it has behaved."
- **Esmeralda Drape**, who has waited for the curtain (ghost, bonnet; in the street). "It opens tonight. It has opened tonight for a hundred years, and I have never missed it."
- **Bartleby**, who sells tickets for nothing (squirrel; in the street). "One ticket for the closed play? Excellent choice. It is very well reviewed by people who were not there."
- **The Prompter**, who whispers the next line (ghost, small; in the street). "Psst. Your next line is: hello."
- **Sexton Mull**, who digs very tidily (mole; in the street). "A good hole has four corners and no surprises."
- **Granny Loam**, who grows moon carrots (badger; in the street). "Moon carrots. You plant them upside down and they grow toward you."
- **Alder**, who tends the oldest tree (cloaked figure, patches; in the street). "This tree was here before the hill. The hill came to sit under it."
- **Clover**, who keeps the coach yard (young rabbit; in the street). "Four horses, no horse to be seen, and I still have to sweep up after them. Explain that."
- **Percival Plume**, who speaks for the ravens (ram; in the street). "The ravens wish to say that you have a very shiny button. I advise you to hold it."
- **Dilly Fen**, who sells tea to the fog (frog; in the street). "Lady Muslin serves inside, I serve outside. The fog prefers a table with a view."

### Ironhold: the eight who were always here

- **Sir Bram**, the arena champion. "Champion is a heavy word. Most days I'm just the one who gets up early to sweep the arena."
- **Kestrel**, the archery coach. "Breathe out before you let go. That's the whole secret. Took me ten years to learn it."
- **Old Mags**, the blacksmith. "Sparks in my beard every day. My grandmother had the same forge and the same beard. Kidding. Mostly."
- **Tamsin**, a squire in training. "Sir Bram says I'll be ready next summer. He said that last summer too."
- **The Herald**, who announces every duel. "I announced a duel once with my voice gone. I did it all with my hands. The crowd loved it."
- **Ivo**, the shield painter. "Every shield I paint gets a tiny moon hidden somewhere. Look closely next time."
- **Captain Rook**, of the city guard. "Nothing ever happens on my watch. That's how I like it, and that's how I keep it."
- **Dame Lysa**, the retired duellist. "I retired when I started enjoying the losing as much as the winning. Strange, isn't it?"

### The Wildlands: the eight who were always here

- **Juniper**, the herbalist. "The moss by the river cures nothing at all, but it smells wonderful. That counts for something."
- **Old Fen**, the fisherman. "Haven't caught a fish in three days. Best three days of the year."
- **Marlow**, the painter. "I've painted that hill a hundred times. It's a different hill every time."
- **Ada**, the shepherd. "Sheep are smarter than people think. They just don't see the point of showing it."
- **Sola**, the stargazer. "Tonight there's a comet. Come back after dark and look just above the windmill."
- **Ranger Pike**, who keeps the trails. "Every trail here was made by someone wandering off the last one. Make your own."
- **Teo**, a traveller resting by the fire. "I came for one night. That was a year ago. The fire's just too comfortable."
- **Wick**, the windmill keeper. "When the wind stops I oil the sails and listen. Quiet is a sound too."

### Kettleton: the eight who were always here

- **Mabel**, the baker. "The secret is butter. And patience. And a little more butter."
- **Pip**, the flower seller. "Each flower means something. Sunflowers mean 'you made my day'. Take one."
- **Grandpa Oak**, who reads in the park. "I've read this book four times. The ending makes me cry every time, in a nice way."
- **Clementine**, the cafe owner. "Regulars get their cup before they ask. You're nearly a regular."
- **Barnaby**, the postman. "The kettle on the hill has been whistling for a hundred years. Nobody minds."
- **Hazel**, the knitter. "Knitting is just untangling, backwards. That's what my nan said."
- **Tumble**, the street musician. "We close when the last customer goes home. Some nights that's very late."
- **Fig**, who knows every cat in town. "Rain makes the town smell like bread and wet stone. My favourite weather."

### Kettleton: those who came with the big city

- **Poppy Crumb**, master baker (pig; The Golden Crust). "The oven was lit the day I was born and it has never gone out. We are both a little warm-hearted because of it."
- **Rusk**, the baker's apprentice (young mouse; The Golden Crust). "I get up at four. The bread gets up at five. I am still winning."
- **Quillon**, the bookseller (tortoise; Page and Pillow). "No hurry. The good books wait. The very good ones hide."
- **Myrtle**, who is writing a very long story (owl; Page and Pillow). "Chapter forty. The hero has finally found the front door."
- **Fern**, keeper of the glass garden (goose; The Glass Garden). "Walk slowly in here. The ferns uncurl if they think nobody is watching."
- **Old Sprig**, who planted the palm (ram; The Glass Garden). "I was as tall as this palm once. Well. It was as small as me."
- **Woolsey**, who knits for the whole town (ram; Loop and Purl). "Yes, it is my own wool. No, it does not tickle."
- **Bobbin**, who mixes the colours (squirrel; Loop and Purl). "Onion skins for gold, walnut for brown, and for red I do not tell."
- **Tock**, the toy maker (squirrel; The Tin Whistle). "The little train has gone round this shop for eleven years. It has never once asked where it is going."
- **Button**, chief toy tester (young fox; The Tin Whistle). "I break toys. It is my actual job. Ask Tock."
- **Marjoram**, the postmistress (goose; Halt Post Office). "Every letter goes out the same day. Even the ones without an address. Those take a little longer to arrive."
- **Dash**, the express messenger (young rabbit; Halt Post Office). "Can't stop. Well, I can stop. I just don't tell anybody."
- **Velvet**, who runs Nine Cushions (cat; Nine Cushions). "Nine cushions, seven cats. The other two are for guests who behave."
- **Moss**, a guest since Tuesday (badger; Nine Cushions). "I came in for one cup of tea. That was Tuesday. There is a cat on my coat."
- **Reed**, who mends and plays anything with strings (frog; Reed and String). "An instrument that is not played goes quiet inside. So I play all of them. In turns."
- **Sonata**, the singer (cat; Reed and String). "La. No. Laaa. Yes. That was today's work."
- **Bramley**, the potter (hog; The Warm Wheel). "Clay remembers every finger that touched it. So wash your hands, but not too well."
- **Dab**, the potter's apprentice (otter; The Warm Wheel). "I paint the rims. If you see a thumbprint, that is my signature."
- **Damson**, the jam cook (pig; Bramble Kitchen). "Stir to the left for plum, to the right for berry, and never, ever stop to look out of the window."
- **Tansy**, who picks the berries (young mouse; Bramble Kitchen). "One for the basket, one for me. One for the basket. One for... no, that was mine too."
- **Mister Flicker**, the projectionist (mole; The Little Moon). "I do not see very well. I listen to the pictures. This one sounds blue."
- **Lulu**, who shows you to your seat (cat; The Little Moon). "Row two, the seat that squeaks. It is the best one, trust me."
- **Digby**, the tram driver (mole; in the street). "Five stops, one line, no hurry. Hop on when she stands still."
- **Captain Wade**, the ferry captain (frog; in the street). "The river goes one way. I go both. That is why they call me captain."
- **Posy**, who sells buns from a basket (goose; in the street). "Still warm! Well, warm-ish! Well, buns!"
- **Hob**, the lamplighter (hog; in the street). "Two hundred and eleven lamps. I say good evening to every one."
- **Cinder**, who sweeps the Steps (badger; in the street). "Forty-five steps. Dust comes down, I go up. We nod to each other."
- **Juno**, who paints the river (owl; in the street). "I have painted this bridge ninety times. It keeps moving."
- **Beck**, who is after one particular fish (otter; in the street). "Shh. He is listening."
- **Twig**, who asks riddles (squirrel; in the street). "What has a spout, a lid and a whole town around it? You are standing in it!"
- **Ambrose**, the beekeeper (ram; in the street). "Stand still and hum. They think you are a very large flower."

### Prism City: the eight who were always here

- **Unit Seven**, a helpful robot. "Fact: helping is my favourite task. Second favourite: sorting socks by wavelength."
- **Professor Quill**, the riddle maker. "Here's a riddle: what gets bigger the more you take away? Think about it on your walk."
- **Lumi**, a light spirit. "I am made of the light that bounces off mirrors. Please do not stand between me and a wall."
- **Gearwin**, the city mechanic. "Every gear in this city turns another one. Nothing here moves alone. Neither should you."
- **Vela**, the cartographer. "I counted the tiles in the main square. Twice. Different answers. I'm thrilled."
- **Bit**, a very small robot. "Some doors only open when you stop pushing. That's not a riddle, just advice."
- **Archivist Mox**, keeper of the glass library. "The best puzzles feel impossible right up until they feel obvious."
- **Echo**, who repeats things. "Recalibrating friendliness... done. Hello again!"

### Prism City: those who came with the big city

- **Filament**, who makes light by hand (robot, lamp; The Lightworks). "Light is shy. You have to hold a mirror for it and look the other way."
- **Wattson**, who keeps light in jars (mole; The Lightworks). "Morning light, evening light, light from a birthday. Do not open the birthday."
- **Miss Pane**, librarian of the glass library (owl; The Glass Library). "Our books are made of glass, so please think lightly."
- **Folio**, a robot who reads (robot, square; The Glass Library). "I have read nine thousand books. In all of them somebody could simply have asked."
- **Doctor Solder**, who mends robots (hog; Loose Screws). "Say 'aaah'. Say 'beep'. Very good. You are a person. It happens."
- **Rusty**, a patient patient (robot, round; Loose Screws). "I am not ill. I am waiting to be ill. It is so nice in here."
- **Pixel**, who holds all the records (young mouse; The Thousand Levels). "I hold every record here except one. One! It says HILDA and it is from before I was born."
- **Hilda High**, who is 71 and unbeaten (badger; The Thousand Levels). "The little mouse wants my record. She may have it. When she can take it."
- **Chef Udo**, who cooks one endless noodle (frog; One Long Noodle). "There is only one noodle. It is very long. I have never seen the other end."
- **Slurp**, who only comes for the steam (robot, bell; One Long Noodle). "I have no mouth. I have opinions. The broth is excellent."
- **Madam Perhaps**, who answers with questions (cloaked figure, patches; The House of Perhaps). "Am I the riddle maker's sister? Would you believe me if I said so?"
- **Therefore**, who always finishes the thought (ram; The House of Perhaps). "You came in by the door. Therefore, there is a door. We are making progress."
- **Contour**, who draws maps (tortoise; You Are Here). "Vela walks the streets and I draw them. She is always one street ahead."
- **Little Legend**, who draws the small pictures (young rabbit; You Are Here). "A star means nice. Two stars mean very nice. A small boot means I fell there."
- **Mainspring**, who winds the clock core (robot, bell; The Clock Core). "Every light in the city blinks to this beat. Hold your hand on the rail. There. That is the city."
- **Tock**, who is always early (squirrel; The Clock Core). "Goodbye! Oh. You have only just come in. Hello!"
- **Orrery Vane**, keeper of the great eye (cloaked figure, shawl; The Great Eye). "Hush. The stars are not far away. They are only small on purpose."
- **Comet Kit**, who finds new stars (young fox; The Great Eye). "I have found eleven stars and one very high lamp."
- **Overtone**, who plays the lights (robot, lamp; The Shell). "This song is blue with a green chorus. Can you hear the green?"
- **Mezzo**, who sings on the radio (cat; The Shell). "I sing at six, at nine, and in the bath. The bath one is the best."
- **Iris Focal**, who grinds lenses (goose; Iris Focal). "Too little and the world is a smudge. Too much and there is a hole in it. Stop in the middle."
- **Blur**, who is trying on glasses (young bear; Iris Focal). "Good evening, madam! Or sir. Or hat stand."
- **Nightcap**, who tucks the city in (cloaked figure, keeper; The Soft Landing). "Shh. Twelve guests, eleven of them asleep. The twelfth is counting robots."
- **Snooze**, who only sat down for a moment (robot, round; The Soft Landing). "I am not asleep. I am updating. Four per cent. Four per cent. Four per cent."
- **Neon Nell**, who bends light into letters (otter; in the street). "That sign used to say OPEN. Now it says PEN. I sell pens now."
- **Coin Clark**, who looks for lost coins (robot, square; in the street). "Lost coins found: 4,112. Owners found: 3. All three were Pixel."
- **Auntie Ohm**, who sells warm batteries (pig; in the street). "Batteries! Warm ones, slow ones, ones that have been told a story!"
- **Foreman Brace**, who loves a good bolt (badger; in the street). "Hear that? No? Good. That is a machine that is happy."
- **Spark-Annie**, who tests everything twice (young mouse; in the street). "It works! Again! It works! Now I am worried."
- **Fern Lightly**, gardener of things that glow (young rabbit; in the street). "I water them at night with cold tea. They like it when it is a little sad."
- **Swanson**, who rents out the swans (cat; in the street). "A swan for an hour? They are glass, they are gentle, and they know the way."
- **Dredge**, who looks after the boiler (mole; in the street). "Up there they have the lights. Down here we have the warm."
- **Old Copper**, the first robot of the city (robot, round; in the street). "I was number one. They counted from me. It is a great responsibility."
- **Zenith**, who walks on the glass way (ram; in the street). "Come up on the glass way! Do not look down. All right, look down. Lovely, is it not?"
- **Mira and Mirror**, who has a very good reflection (cloaked figure, hat; in the street). "We are one person. The other one is in the window. She is the punctual one."
- **Pip and Pop**, who are saving up for a star (robot, round; in the street). "We have four coins and a button. How much is a small star?"
- **Captain Lumen**, driver of the light tram, on her break (squire, sotter; in the street). "The tram drives itself. I am there so that it does not feel alone."

### Bounce Town: the eight who were always here

- **Bounce**, the town mascot. "I've fallen off every platform in Bounce Town at least once. That's how you learn where they are."
- **Captain Spring**, who tests every bounce pad. "Jump early, land soft, smile. That's the whole manual."
- **Lolli**, the candy maker. "Spring maintenance is a bouncy job. I've been to the top of the clock tower by accident."
- **Zip**, the fastest kid in town. "My record on the jelly route is forty-one seconds. Yours will be better. Probably."
- **Grandma Gum**, who still jumps higher than you. "The clouds here are slightly sticky. Don't tell the tourists."
- **Coach Hop**, of the rooftop team. "Every coin up there was put there by someone who wanted you to climb a bit higher."
- **Twirl**, the balloon seller. "I like the moment at the top of a jump best. Everything goes quiet for a second."
- **Nimbus**, a cloud who lives here. "Bounce Town has no stairs. We voted. It was unanimous."

### Ironhold: sporting rivals

- **Squire Fennel**, duellist, 4 hearts. "My first real duel! Be nice. No, do not be nice!"
- **Dame Ottilie**, duellist, 5 hearts. "I have read your stance already. Shall we?"
- **Sir Aldous**, duellist, 6 hearts. "Champion of this ring for eleven summers. Raise your shield, friend."
- **Lady Marrin**, rider in the tilt. "I am covered in splinters and I regret nothing! You ride like someone in this game."
- **The Quiet Knight**, rider in the tilt. "... Well ridden. My sister and I play this one in winter."

### Bounce Town: balloon pilots

- **Pilot Fluff**, who has never once looked down. "Up we go! I only look at the sky. You can tell me what is below."
- **Granny Skipwell**, jumped off everything in town, twice. "In you hop, dear. Mind the edge, or do not, everything is soft down there."

### Travellers on the Prism City tram

- **Odette Fray**, who collects endings (otter). "Oh, good, somebody to talk to! I ride the ring twice before supper."
- **Watt Else**, a robot on his day off (robot, round). "Hello! I am off duty. It is my first time. I do not know what to do with my hands."
- **Percival Ambit**, a mapmaker, mostly retired (tortoise). "Sit, sit. At my speed, a tram is a wild thing."
- **Nim Quickstep**, who is late for everything (young fox). "Is this seat free? I am late, but I have been late since spring, so there is no rush."

That is 166 entries, plus the 27 hosts of A1 and Astra, who keeps the Star Shop on Bazaar.

Names used more than once today: Fern, Glim, Moss, Moth, Pip-Pip, Tock, Tumble. Decide in phase G1 whether each is one person with two jobs or two people; two people need two names.

## A5. Small stories told by several people

### Kettleton

**The letter without a name**

1. Marjoram: "Look at this one. No name, no street, only a drawing of a lamp. Would you ask Hob whether it is his?"
2. Hob: "A lamp, you say? That is the lamp by the third bridge, but I did not draw it. That is Juno's kind of line."
3. Juno: "I drew it years ago, for whoever keeps the river company at night. I never knew the name. Try the captain."
4. Captain Wade: "For me? In all these years nobody ever... Read it slowly. No, give it here, I will read it to the river. Thank you, friend."

**The kite with no tail**

1. Twig: "The kite is finished! It only flies in circles because it has no tail. Woolsey has miles of wool. Would you ask?"
2. Woolsey: "A kite tail? Take the end of the big ball. It has been waiting for something important. But the colour should come from Bobbin."
3. Bobbin: "For a kite? Then it must be the red. The one I do not tell. There. Now it can be seen from the Steps."
4. Button: "It is SO long! Twig! TWIG! We need more kite!"

**The fish with a moustache**

1. Beck: "He took my best hook this morning. Politely. Ask Moss, he saw him once, before the cat."
2. Moss: "Saw him? I fed him. Rye crust, from the bakery. He would not touch anything else. Do not tell Beck I said fed."
3. Rusk: "A rye crust? For a FISH? With a moustache? Take the whole heel, please, and tell me what he says."
4. Beck: "Rye. All these years it was rye. He came up, he ate it, he looked at me. I put the rod down. We are friends now, I think."

**The song that lost its end**

1. Reed: "I have a tune with no ending. It stops like a stair in the dark. Sonata might have hummed the rest of it somewhere."
2. Sonata: "I only know the middle! I learned it from Velvet. She purrs it when she washes the cups."
3. Velvet: "That one? My grandmother sang it on the ferry. The end goes down, like the river, and then you are home."
4. Reed: "Down, and then home. Of course. Listen... there it is. I shall call it after you, if you do not mind."

**The upside-down moon**

1. Mister Flicker: "People keep telling me the moon over my door hangs upside down. Ask Tock which way he meant it. I would like to know. I would not like to change it."
2. Tock: "Which way? Hm. I made it on a Tuesday, lying on my back. So it depends who is lying down. Bramley fired the glaze, he would remember."
3. Bramley: "There is a mark on the back. My thumb, at the bottom. If the thumb is at the top, it is upside down. If you ask me, it is a very nice thumb."
4. Lulu: "I looked. The thumb is on the side! So everybody was wrong, and the moon is only turning. I will tell him. He will be so pleased."

**One jar too many**

1. Damson: "I counted the jars. There is one more than I made. It tastes of roses and I did not put roses in anything. Ask Fern, she knows roses."
2. Fern: "Those are my night roses! They open for one hour. Somebody was here in the dark. Old Sprig does not sleep much."
3. Old Sprig: "Caught. I made one jar, the way my wife did, and I was too shy to say so. So I put it with the others."
4. Damson: "His? Then it goes on the top shelf, with his name on it. And tomorrow he is teaching me. Thank you for asking around."

### Hollow Town

**The minute that went missing**

1. Tilda Hollis: "Every clock stopped at the same minute. So where did that minute GO? Ask Constance Cog, she sweeps the street."
2. Constance Cog: "I swept it up, yes. It was a big one. It had a tune in it. I gave it to Sister Dong, she likes round things."
3. Sister Dong: "Ah, that one! I hung it in the bell. That is why the bell holds its breath before it strikes. Shall we tell the girl?"
4. Tilda Hollis: "It is in the BELL? Then the clocks are not broken. They are listening for it. I shall stop repairing them at once."

**Row one, seat one**

1. Esmeralda Drape: "My ticket is only a memory now, and Bartleby is so strict. Would you ask him whether a remembered ticket counts?"
2. Bartleby: "Row one, seat one? I sold that to somebody with a red ribbon. The Prompter wrote down every guest. Round the back."
3. The Prompter: "Psst. Page one: 'Miss Drape, red ribbon, laughs in the right places.' She was not a guest. She was the leading lady. She forgot. So did we."
4. Esmeralda Drape: "The leading... Oh. OH. Then it was never the curtain that kept me waiting. It was the other way round. Tonight, then. Truly tonight."

**The horse nobody sees**

1. Clover: "I have swept after that horse for years and never seen her. Is she even real? Ask Coachman Hush, but softly."
2. Coachman Hush: "Real? She is the realest horse there is. She hid because a boy laughed at her ears. Granny Loam knows what she likes."
3. Granny Loam: "Big ears hear carrots growing. Tell her that, and take this moon carrot. She will know who it is from."
4. Clover: "The carrot floated. Then it crunched. Then something very soft breathed on my hat. I am never washing this hat."

**Mister Hem's next page**

1. Inkling: "Mister Hem's book is a hundred years late. Not that we mind the book. We only want to know whether it has a happy end. Ask him?"
2. Mister Hem: "The end? I have never dared to look. What if it stops? Miss Hush-Hush wrote the card in it. Ask her what the last page says."
3. Miss Hush-Hush: "The last page says: 'Turn back, the first page has missed you.' It is a round book. They are very rare."
4. Mister Hem: "Round! Then I can turn as many as I like! Lady Muslin! Cake! TWO pages today!"

**The twelfth joke**

1. Stub: "I have eleven candle jokes. A dozen would be proper. Professor Grin keeps jokes in drawers. Would he lend me one?"
2. Professor Grin: "A candle joke! Drawer nine. Empty! Somebody borrowed it. Berry, who borrowed the... Ask Little Oh at the puppets."
3. Little Oh: "I took it! It was so good that I laughed it all up. But I remember how it ends: '...and THAT is why I never go out!'"
4. Stub: "'And that is why I never go out.' Oh, that is good. Now I only need the beginning. I have all night. I am a candle person."

**The lamp that is not on the list**

1. Isolde Wick: "I made three hundred lanterns for the town. Tobias says he lights three hundred and one. Ask the watchman, he counts at night."
2. The Night Watchman: "Three hundred and one, every night. The extra one moves. It goes up the graveyard hill at ten and comes down at eleven."
3. Alder: "That is Wren's friend, the little light that never had a lamp. It comes to sit in the tree. I leave a branch free."
4. Isolde Wick: "A light without a lamp? In MY town? Give me an evening. Something small, with a round door. It may come and go as it likes."

### Prism City

**The other end of the noodle**

1. Chef Udo: "One noodle, and I have never seen its other end! Slurp has an idea. He never says it in front of the soup. Ask him."
2. Slurp: "Between us: I once smelled broth in the Undercity. From a pipe. Dredge would know. He knows all his pipes by their first names."
3. Dredge: "Pipe nine! So THAT is what it is. I tied a bow in it, so that nobody trips. Tell the frog his noodle is in good hands."
4. Chef Udo: "A bow? He tied a BOW in it? That is the kindest thing anybody has ever done to my noodle. Free soup for the Undercity. For ever."

**One record left**

1. Pixel: "I cannot beat HILDA. Nobody can. How does she do it? You ask her. She thinks I am asking for a friend."
2. Hilda High: "The secret? I stop. Everybody plays until they lose. I stopped once, while it was still lovely. Ask Snooze, he was there."
3. Snooze: "Zzz... I was the machine... zzz... before I had legs. She said 'thank you' and went home. Nobody ever says thank you. So I kept her name up."
4. Pixel: "You WERE the machine? And all you wanted was... Oh. Thank you, Snooze. For all of it. ... Did the board just blink? It says PIXEL. It says PIXEL!"

**The kite of stars**

1. Orrery Vane: "Three stars and a tail, like a kite. I saw it when I was nine and never again. Contour has old maps. Of the sky, too, I think."
2. Contour: "Hm. Hm! Here. 'Kite, seen over the Gearworks, moving.' Moving? Stars do not go for a walk. Ask Foreman Brace about that year."
3. Foreman Brace: "That year? We tested the first flying lamps. Four of them, on a string. For a birthday. Some child on the hill had turned nine."
4. Orrery Vane: "For a birthday. On the hill. Nine. ... They flew it for ME? ... Excuse me. There is something in the great eye. And in both of mine."

**Number one and number ten thousand and one**

1. Old Copper: "I have a present for little Bit, but my knees do not do stairs. It is a bolt. My first one. Would you ask the Doctor if it fits him?"
2. Doctor Solder: "Number one's first bolt! It is far too big for Bit. But wait. Mainspring can make it into something small that ticks."
3. Mainspring: "Done. A small bell, from a big bolt. When Bit runs, it will ring in the Undercity too. It is the same iron. It remembers."
4. Old Copper: "Listen. ... There! That is him, on the plaza, running. And now he stands still. And now he is running again. Oh, that boy."

**Why the third swan is late**

1. Swanson: "The third swan is late, every evening, by the same four minutes. I have oiled him, scolded him and sung to him. Ask Fern, she is out here at night."
2. Fern Lightly: "He stops at the lilies. There is a light in the water there and he waits until it goes out. I think it is somebody's lamp from above."
3. Mira and Mirror: "At nine? That is my window. I read for four minutes and then I turn the lamp off. The other one of me says there is always a swan."
4. Swanson: "He says good night to a WINDOW? ... Four minutes. Right. New timetable. All the swans wait for the third one."

**A rhyme for prism**

1. Mezzo: "My song is finished except for one word. Nothing rhymes with 'prism'. Therefore, at the riddle house, always knows how things end."
2. Therefore: "'Prism.' Hm. It ends in a hum. Therefore, the rhyme is not a word. My wife would ask: who hums best in this city?"
3. Auntie Ohm: "Who hums best? My batteries, dear! When they are happy. Here, take this one. It has been told a very good story."
4. Mezzo: "It hums! It hums exactly where the word should be! Overtone! Switch everything off! We play it with ONE battery!"

## A6. The Star Shop

Prices in points. Free things belong to everybody from the start.

**Ships**: Copper Acorn (0); Night Manta (1400); Comet Needle (1800); Paper Lantern (1600); Star Whale (2400); Moon Saucer (1500); Bumble Hopper (1200); Prism Shard (3000); Tea Clipper (2000).

**Paint jobs**: Factory finish (0); Midnight (500); Sakura (600); Mint Cream (500); Ember (600); Royal Gold (900); Aurora (800); Snowfield (500).

**Engine trails**: Campfire flame (0); Ion blue (400); Rose petal (400); Emerald (400); Nebula violet (500); Gold dust (700).

**Cabin furniture**: Star Aquarium (1200); Neon Jukebox (1100); Arcade Cabinet (1500); Brass Telescope (900); Cloud Beanbag (400); Ringed Planet Lamp (600); Crystal Bonsai (700); Model Rocket (800); Little Piano (1300); Starfruit Tree (1000).

**Cabin lights**: Cozy Amber (0); Aurora (600); Cherry Blossom (600); Deep Ocean (600); Galaxy Night (800).

**Keepsakes**: Bubbling cauldron (900); Crystal ball (600); Ghost plushie (300); Snow globe (450); Hot cocoa set (150); Moon lamp (350); Window fern (200); Ringed-planet rug (500); Lo-fi record player (700); Saltwind sunset (180); Hollow Pines at night (180); Paper sky (220); Golden armour skin (400); Bonus level: Ring 10 (350); Soundtrack download (300); The Lantern Keeper art book (650); Folding notes (design PDF) (400).

Supporter tiers: Bronze from 0, Silver from 1500, Gold from 4000, Platinum from 9000.

## A7. Achievements of the Journal

- **First steps**: Visit three planets (100 points)
- **Explorer**: Visit all nine planets (400 points)
- **Film night**: Watch five planet welcome films (150 points)
- **Edge of everything**: Fly to the edge of the solar system (150 points)
- **A light in the dark**: Find your first Starlight in open space (100 points)
- **Lamplighter of space**: Find all twelve Starlights (600 points)
- **Hall hopper**: Walk into all six genre halls (250 points)
- **Gem hunter**: Find six hidden games in the cities (200 points)
- **Treasure keeper**: Find all hidden games in the cities (600 points)
- **Good listener**: Hear about ten games from people (150 points)
- **Friend of the town**: Talk with people twenty times (200 points)
- **Pocketful**: Collect twenty things in the cities (200 points)
- **Local champion**: Win three of the six city games (250 points)
- **Champion of the rings**: Win all six city games (500 points)
- **Collector**: Own three games (150 points)
- **Wishful**: Put five games on your wishlist (100 points)
- **Shopper**: Buy three things in the Star Shop (150 points)

## A8. The twelve Starlight notes

- Hearth's campfire has never gone out. Someone always comes back to it.
- The Lantern Ring was built by people who wanted to read at night without waking anyone.
- On Kettle the tea is never too hot. The planet waits for you to be ready.
- Ironpeak's duellists bow before every match, and again after, whoever wins.
- Hollowmoon's ghosts are mostly shy. They only want someone to finish their stories.
- Bloomfall grows a new flower for every place nobody has walked yet.
- Tessera's cubes fold themselves at night, practising puzzles for the morning.
- Skyhop's platforms drift a little closer whenever someone is about to give up.
- Lumen keeps a telescope pointed at games nobody has found yet.
- Astra at the Bazaar remembers every ship she ever painted.
- The edge of the solar system is soft on purpose. Nobody here gets lost for long.
- Every indie game started as one person thinking: what if it felt like this?

## A9. Ranger Pike's list in the Wildlands

- 3 x deer: "Three deer for the lodge. The herds have grown too large for the meadow." (30 points)
- 3 x wolf: "Wolves come down to the sheep. Drive a pack off: three will do." (45 points)
- 2 x boar: "Two boars. They have dug up the graveyard of old wagons, and they charge." (45 points)
- 1 x bear: "The old bear by the great tree has taken to eating canoes. Stay in the saddle." (80 points)

## A10. Links for developers

- Dev Campfire: Real advice and talks from devs who shipped. https://cozyrings.com/wisdom.html
- Creator Academy: Skill paths for 12 disciplines. https://cozyrings.com/academy.html
- Engine Hub: 14 engines compared, plus a quiz. https://cozyrings.com/engines.html
- Dev Treasury: Grants, investors and budget calculators. https://cozyrings.com/finance.html
- Asset Library: Free characters, tiles and backgrounds. https://cozyrings.com/assets.html
- Soundtrack Arcade: Free loop-ready music and sound effects. https://cozyrings.com/music.html
- Inspiration Room: Pull the lever for a game idea. https://cozyrings.com/inspiration.html
- Juice Lab: Game-feel recipes with live demos. https://cozyrings.com/juice.html
- IndieVerse Studio: Launch your game and see what players do. https://cozyrings.com/app.html
- Dev Discord: Share projects and get feedback. https://discord.gg/CTx39WaHh
