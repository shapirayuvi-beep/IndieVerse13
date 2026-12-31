# The neon plan: a cozy life inside a computer

Written 2026-12-31, after Yuval liked the sample street (`godot/docs/NEON-sample.md`). **Nothing of this plan is built before Yuval's yes, and every phase waits for a yes of its own.**

This plan changes **how the game looks, sounds and is told**. What one does in it stays as written in `COZY_LIFE_GODOT_PROMPT.md` ("the cozy book"). Where the two disagree, this plan wins. Chapter 12 says which chapters stay.

---

## 1. The idea

You wake up in a capsule in a city that nobody can find on a map, because it is inside a computer. It rains, and the rain is warm. Everybody who lives here comes from a computer game: the game was finished, or never was, and its people had to live somewhere. They cook noodles, water trees made of pixels and argue about whose jump was higher.

There is nothing to save here. You live here, you make friends, you make your corner of the city your own, and every day somebody tells you about a game they cannot stop thinking about.

**Three words for every choice: warm, wet, alive.** The city is big and dark, the street is small and full of light. Where people are, it is warm.

**What it must never become:** cold, threatening, dirty, a place of guns, chases, screens full of numbers. No flashing, no glitch that hurts the eyes.

**Original only.** The style is a wet neon city and a world of games. No person, sign, vehicle, building, phrase, tune or letter form may come from an existing film or game, and none is named in our files. A visitor from "a game about jumping" is one of our own making.

## 2. What stays and what changes

| Stays exactly | Gets a new look and new words | New |
|---|---|---|
| Real clock, days, seasons, "nothing is lost by staying away" | Every place, person, animal, thing, screen | People carry the marks of the kind of game they come from |
| Talk, friendship in six steps, gifts, favours, stories told by several people | Music and most sounds | The city itself: signs, trains of light, rain on glass |
| Pockets, journal, finds, letters, saving | The first evening | Skins of matter: pixel, cube, line, paper, glass, clay |
| Finding games, and every rule of an honest offer | Travelling | The low camera of the sample, close behind the player |
| Points, prices, all 99 activities with their rules and numbers | The nine worlds: nine quarters of one net | |
| Names of people, worlds, cities, places | | |

**The round horizon goes.** In a street between towers nobody sees it. All neon ground is flat with steps, stairs and lifts, so everything that struggled with the bending becomes simpler.

**From the old picture to the new one:**

| Hearth until now | Neon |
|---|---|
| Little planet | Home quarter "Hearth": a street, a square, a canal, roofs |
| Tent, then cabin | Sleeping capsule, then a whole floor of capsules joined into one home |
| Campfire that never went out | The core: a cube of warm light in the square. Old Ember keeps it |
| Branches for the fire | Sparks: small cubes of light that lie about |
| Comet with a box | A file that falls from the net with a tail of light |
| Paper letter | A card of light that unfolds in the hand |
| Trees and flowers | Trees of pixels, gardens on roofs, plants in pots under lamps; real leaves too, because people miss them |
| Pond, river, sea | Canals of dark water full of lights; swimmers made of light |
| Meadow | Roof gardens; the open land lies in Bloomfall |
| Copper ship shaped like an acorn | The same acorn as a small flyer on the roof |
| Space flight | A ride through the net: lines, clouds of data, far cities of light |

## 3. How it looks

### 3.1 Rules
1. **Dark blue and violet carry the picture, warm light tells where people are.** Pink, turquoise and amber are the three voices. Every quarter has one that leads.
2. **Nothing reads as a plain box, cone or ball.** Cubes are allowed only where they are meant: pixels, the knight, the edge of the world. All else has bevels, seams, cables, stickers, wear, something somebody hung there.
3. Wet ground mirrors the world. The mirror is half of the beauty and may be made cheaper, never removed on High.
4. The edge of every map comes apart into cubes, lines and light. There are no invisible walls in the middle of a street.
5. Every ten steps there is something to look at, to hear or to do.
6. Signs are written in our own dot letters and are short jokes or names, never advertising for real things.
7. Faces are always readable: a person is never darker than the wall behind them.

### 3.2 The day (the greatest open question of the look)
The sample shows only night. The game follows the real clock, so most people will play by day and evening too. The city keeps its mood at every hour:

| Hour | The city |
|---|---|
| Before dawn | Deep blue, few windows, signs half asleep, fog in the canal |
| Dawn | Rose and lilac between the towers, first shutters open |
| Morning | Pearl-grey and peach, soft light from above, steam, signs pale |
| Noon | The brightest: milky turquoise sky with the net faintly in it, long soft shade in the streets |
| Afternoon | Honey on the upper floors, blue below |
| Golden hour | Orange wall of light at the end of the street |
| Dusk | Violet, signs come on one after the other: the finest quarter of an hour |
| Night | The sample as it is |

Streets are always in the shade of towers, so neon stays visible at noon. **This is proven first in N1, with pictures.** If day does not please, the fallback is a city where it is always between dusk and dawn, and the hour is told by colour alone.

### 3.3 The people: where they come from
A person is recognised by silhouette, by what they are made of, and by a habit from their old game. Twelve invented origins:

| From a game about | Made of | Habit |
|---|---|---|
| Guarding a castle in sixteen colours | Cubes (Sir Pixel) | Asks for a key, then apologises |
| Showing beginners the way | Felt and soft feathers, a floating question mark (Oswin) | Begins hints and falls asleep before the end |
| Fishing between two adventures | Shiny vinyl, stitched pockets (Heron) | Lists; everything is an item |
| Resting by a fire | Ember and moss in lamp glass (Old Ember, Pip-Pip, Moss) | Asks whether you want to stay a while |
| Racing toys | Tin with paint worn off, a number on the back | Takes corners too wide |
| Jumping | Rubber | Never uses stairs |
| Folding and turning shapes | Glass with a light inside | Straightens other people's things |
| Farming | Clay and straw | Knows what time it is without looking |
| Words only, no pictures | Lines of light round a dark figure | Says what they do while doing it |
| Dancing to a beat | Fabric with small lamps | Cannot walk out of step |
| Frightening people | Fog in a coat | Knocks first |
| Cards | Thick paper with worn corners | Shuffles when nervous |

All people of the present data keep name, character, lines and stories. Each gets one of these origins, a sentence about their old game and a new body. The player chooses one of six bodies (helmet, fox, rabbit, mouse, bear, cube) with colours for jacket and light.

### 3.4 Way of making
Buildings and streets: `godot/tools/make_neon.py` (one kit, one script for each quarter). People, animals, furniture and hand-size things: Blender scripts in `art/`. Everything is looked at in the running game before it counts. Pieces of the present game may be reused only when repainted and passing rule 2.

## 4. The net: nine quarters

The nine worlds become nine quarters of one net, each in love with one kind of game. Names stay.

| Quarter | Leading light | What one sees | What it is for |
|---|---|---|---|
| **Hearth** | amber in blue | Wet street, square with the core, canal, roofs | Home |
| **Lumen** | violet | A hall without a ceiling where covers of games hang like lanterns; crystal servers that hum | Choosing a game on purpose |
| **Bazaar** | gold | Night market under cloth roofs, the Star Shop as a dome of light, the hangar on the roof | Points, ships, market days |
| **Ironpeak**, city Ironhold | red | A fortress of dark metal with banners of light round a ring | Friendly sport |
| **Hollowmoon**, city Hollow Town | pale green | Fog, crooked houses, old round monitors in the windows, lanterns | Kind ghosts: programs nobody closed |
| **Bloomfall**, the Wildlands | rose and moonlight | Open hills with grass of fine lines of light, forest of pixels, lake, the long view | Riding, animals, quiet |
| **Kettle**, city Kettleton | orange | Low brick houses in steam, copper pipes, tea stalls, leaves of pixels in autumn colours | Food, crafts, cinema, post |
| **Tessera**, city Prism City | turquoise | Towers of glass, light that bends, robots, the tram of light | Riddles, books of glass, music |
| **Skyhop**, city Bounce Town | pink and yellow | Platforms above a sea of clouds, rubber, balloons | Jumping, the fair |

**Travelling.** On foot inside a quarter. Between quarters by the **Line**, a train of light with people to talk to (always free), or by your own flyer from the roof. The nine ships of the Star Shop become nine flyers with the same names, prices, paints and trails. Free flight in the net between the quarters stays, with the Starlights and their notes.

## 5. Home

1. **Capsule**: bed, desk, shelf, round window. The first evening.
2. **Joined capsules**: every step opens the wall to the next one. The eight rooms of the cabin come back as lounge with the lamp-fire, library, gallery, kitchen, workshop, sleeping loft, glass room, cellar.
3. **The floor and the roof**: a corridor of your own, a roof garden with a view.
4. **The street**: what stands on the pavements, hangs over the street and lights it is yours to choose: lamps, signs with your own words (dot letters), stalls, benches, plants, cables with lanterns, paving with lines of light. Neighbours have wishes about their own doors.

Building uses a half-metre grid, undo, storage, and never destroys anything. Every piece of furniture does something. Furniture families by quarter: Hearth amber, Lumen crystal, Bazaar brass, Ironhold steel, Hollow fog glass, Bloomfall bloom, Kettle copper, Prism glass, Bounce rubber. Raising and digging of land falls away in the city; instead one may add **balconies, bridges, stairs and roof platforms**. (Terrain stays open for a garden in Bloomfall, decided in N10.)

## 6. Collecting

The 108 finds stay, four of each kind for each quarter. In water: swimmers of light in the canals. In the air: small winged programs round lamps and plants. In the ground: things lost behind loose paving stones, found by a hum. Names, facts and jokes are kept wherever they still make sense; whoever changes one writes it down in `what-came-along.md`. The tools stay net, rod, spade, now with a glowing thread, a line of light and a small hook for paving stones.

The Archive becomes a hall of lit cases in Hearth, run by Miss Pane and Inkling, with the same five wings.

## 7. Finding games

Unchanged in every rule (cozy book, chapter 15): true reasons, once, at most one offer in ten minutes outside the places for choosing, "not now" costs nothing, no points for looking, labelled if ever paid. The new world makes it more natural: these people *come from* games. Two rules are added:

- Nobody claims to come from one of the real games in the catalogue. Their old games are invented and stay inside our story.
- Big screens in the streets show trailers and covers of catalogue games without sound until one steps closer. A screen says "a game somebody here likes" and never pretends to be news.

The sky of your taste becomes a sky of lights over the roof garden. Everything a developer adds gets a poster on a wall, a stall on Developer Row, a place in the cinema and the library.

## 8. Sound

Our own music only: slow, warm, felt piano and soft synthesiser over rain. Eight pieces for Hearth, one for each light of the day, and one theme for each quarter. Rain on glass, on cloth, on tin; the hum of signs; the Line passing far away; noodles frying. Voices stay a wordless hum, one instrument for each person. The songs of the old game stay out until their rights are confirmed in writing.

## 9. Screens and words

Panels of dark glass with one thin line of light, dot letters for titles, a round readable letter for text. Few words, nothing over the picture except hour, weather and what E does. The journal is a small handheld computer with the same pages. Title screen: your own window at the present hour, rain on it, your street behind. English first; **Hebrew in N12**, with a letter that has to be found, shown and approved.

## 10. How it is built

- **Branch** `neon-street` from now on. The earlier look stays safe on `cozy-godot`. As long as both exist, `PLAY-HEARTH.bat` keeps opening the earlier look and `PLAY-NEON.bat` the new one.
- **Same rules, new stage.** Clock, weather, life, pockets, talk, finder, saving stay as they are. The world gets a common base (`Place`), from which the old meadow and the new city are made. No copying of rules.
- **Saves** of the new game live in `user://neon`. The village of the earlier look is never read, changed or deleted. Bringing points, wishes and friends along from it is offered in N2 as a question.
- **One quarter in memory at a time**; a ride hides the loading. Streets are cut in blocks of about 20 m that are hidden when out of sight.
- **Nothing is downloaded** for N1 to N10. Needed later, each asked for on its own: a Hebrew letter (N12), Godot's export templates for an .exe (N12, or sooner if Yuval wants to give the game to friends).

### Speed and size (goals, not measurements)
Measured on the sample, on battery, 1600 x 900: 95 of 100 frames under 17.3 to 21.2 ms. The limit is 22.5. **That leaves almost nothing for ten people, so speed comes first in N1.**

| | Low | High |
|---|---|---|
| 95 of 100 frames, on battery | under 20 ms | under 28 ms |
| Lamps that reach one spot | 6 | 10 |
| Mirror | a third of the size, every second frame | half the size, every frame |
| Triangles in view | under 350,000 | under 700,000 |

Size limit of the ZIP stays 300 MB. **Today the folder `godot/` holds about 138 MB, pictures for reports included, and the engine is another 160 MB, so it is nearly full before packing.** Each phase reports the packed size. When the new look is complete, the models of the old one leave the package (they stay in git), after a question to Yuval.

### Checks at the end of every phase
1. All rule tests without a picture; the data checker; "what came along" finds nothing missing.
2. A scripted player walks every street, enters every door both ways, talks to everybody, plays each activity to win, lose and leave. Nobody stands inside anything.
3. Pictures at eight hours, in rain and dry, seen by eye.
4. Speed on battery and on the charger, and size, in a table.
5. The .bat opened the way Yuval opens it.
6. A short Hebrew report that also says what is not finished. **Stop.**

---

## 11. The order of work

| Phase | What | Ready when |
|---|---|---|
| **N0** | The sample street | Done, liked 2026-12-31 |
| **N1 The street lives** | Speed. Day and night, weather, seasons' first signs. The whole first evening told anew: arriving, capsule, three sparks for the core, Heron's boat in the canal, Oswin's night bus in the rain, the falling file, the card with a game, bed, morning. Sir Pixel, Old Ember, Heron, Oswin with a day each, talk, friendship, favours, gifts. Net, rod, hook; the twelve finds of Hearth. Pockets, journal, saving | One can live in the street for some days, and it is lovely at noon as well as at night. Detailed: `godot/docs/plans/N1-the-street-lives.md` |
| **N2 Home** | Joined capsules and rooms, furniture that works, own signs, building in the street, workbench, 40 recipes, plants and roof garden, Astra's stall; arcade, potion shop and robot care get doors; four more neighbours | A player makes a corner they want to show |
| **N3 The reason to come back** | Daily journey and postcards, sky of taste, compass, Archive with two wings, four seasons, first three festivals, quests at the core, a simulated year | 14 simulated and 7 real days without repetition |
| **N4 Out into the net** | The Line, flyers, free flight, Bazaar with the Star Shop, Lumen, welcome films of all nine quarters | A visit is worth it without buying anything |
| **N5 Kettleton** | The first whole city: every district, place, person, story, activity | Time and size of a city are known; the plan for the others is corrected by it |
| **N6 Hollow Town** | the same | the same |
| **N7 Prism City** | the same | the same |
| **N8 Ironhold and Bounce Town** | the same; at least five new districts and eight places each, with their people and stories | the same |
| **N9 The Wildlands** | Open land with a village (five districts, eight places), horse, animals, bow, gentle setting | A ride feels wide and runs softly |
| **N10 The full year** | 40 people who can move in, 12 festivals, 108 finds, 120 recipes, five wings, swimming and diving in the canals, pattern desk, music for every light | A year can be played |
| **N11 Developers and friends** | Form for one's own game, Developer Row, posters on walls, First Games Fair, village card, second player at one computer | A real developer adds a real game and meets it in the street |
| **N12 Finish** | Hebrew, comfort, speed, size, licences, bringing the first game's save along, .exe, last tours | Can be given to strangers |

If a phase proves too big it is split, and the report says so.

### Every activity and its phase
All 99 come along with the rules, numbers and points in `data/activities.json`.

- **N1**: Small things to collect, A letter with a game, The mystery comet, The cat by the fire.
- **N3**: Quests at the campfire.
- **N4**: Game Match, The catalogue monolith, The hidden gems cave, The taste telescope, Free flight, The twelve Starlights, The welcome films, The Star Shop, The hangar, The kite of stars, Bernard, a star.
- **N5**: Hidden games of a city, Perfect Cup, The Tea Round, Delivery Dash, The Runaway Teapot, The cats of Kettleton, Trailers at The Little Moon, Sorting the post, Bake your own game, Bake bread with Poppy, Nine Cushions, The great flower, The giant ball of yarn, Gerald the train, The five bells, A vase on the wheel, Stir the great pot, A page from the middle, The little tram.
- **N6**: Candle Run, Candle Night, Lantern Dash, The Lost Black Cat, Your fortune, The five leaning candles, The bean under three cups, Three clocks and a riddle, Dip a candle, The three ropes, Up The Patient Bell, The puppet that dances, The great lamp, Drawers of jokes, Cups that pour themselves, Books that fly and whisper, The oven that is the moon, A waltz with room four, The lamplighter's cart.
- **N7**: Light the Floor, Memory Chimes, Rune Run, The Missing Gear, The glyph pillars, The hedge maze, The light tram, Books of glass, Every book of glass, Miss Pane's lost books, Mirrors and a beam, Wake a robot, The row of lights, Four pinches of spice, Doors that lie, The clock's heart, Five singing stones, Three lenses, A bed in The Soft Landing, The model with you in it.
- **N8**: The duel in the Champions' Ring, The tilt, The siege yard, The Archery Range, Target Duel, Banner Run, The Champion's Helmet, The training yard, The Sky Cannon, Bop a Mood, The balloon, Out of the balloon, Sky Course, Jelly Tag, Coin Rush, The Lost Bunny, Twelve balloons to pop, Bounce pads.
- **N9**: The horse, Ranger Pike's list, Photo Safari, Trail Run, The Lost Explorer, Relic Hunt, Five quiet viewpoints.

The runs, searches and things to collect of each city (lists in `data/cities.json`) come with their city. Hidden games of a city and small things to collect begin in the phase named and return in each later city.

### What Yuval asked for earlier, and where it is
Doors that work and open straight into the place, no empty front rooms (N1 on). Cities full of life with many different people (N5 to N9). Talk on the train, books in the library (N7). Horse, animals, bow, mountains (N9). Cinema, post, letters, bakery (N5). Duels and tournaments, Bounce Town activities (N8). Games added by developers with pictures, trailers and a link (N11). Reasons to come back every day (N3). A beautiful menu (title of N1, finished in N12). A second visit always worth it because games are found everywhere (all).

## 12. Which chapters of the cozy book stay

Stay in force: 0 (rules), 3, 4, 6, 8, 10 to 19, 21 to 24. Replaced here: 1, 2, 5, 7 (camera), 9.4 to 9.5 (building), 20 (look), 25 (order). Chapter 14 stays in rules and humour; its places get the look of chapter 4 here.

## 13. What can go wrong

| Risk | What we do |
|---|---|
| Day is less beautiful than night | First thing seen in N1; fallback in 3.2 |
| Too slow with more people and lamps | Speed is the first task of N1; if Low misses its goal the phase says so before anything is added |
| Nine quarters that all look like one neon street | One leading light, one kind of material, one silhouette each; each new quarter is shown as one picture from the running game before it is filled |
| Cozy gets lost in the cool | Every report asks: where in this picture would you like to sit? |
| The cities are a great deal of work | N5 measures it; then Yuval decides about size and order |
| Package over 300 MB | Reported each phase; old models leave last, after a question |
| Looks like a known film or game | Check of every new person, sign and vehicle against chapter 1 before it is shown |

## 14. Choices made here that Yuval can overturn

1. The city follows the **real clock, with day**, instead of eternal night.
2. **Names stay** (Hearth, Lumen, Kettleton, Heron, Oswin and all others).
3. **All nine quarters** are built, one after the other, instead of fewer and bigger ones.
4. The new game starts with an **empty save**; the present village stays with the earlier look.
