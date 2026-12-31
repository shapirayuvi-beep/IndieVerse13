# N1 The street lives: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The calm game that exists (first evening, days, weather, neighbours, finds, letters, journal, saving) runs in the neon street, at every hour of the day.

**Architecture:** Rules are not touched, with one addition: a person recommends the game they come from (`Finder.offer_this`). `World` is split into a base `Place` (what `Game` and its parts need) and the old meadow; `NeonWorld` is the second `Place`. What depends on the stage (positions, words, models, story) comes from the place, not from constants.

**Tech Stack:** Godot 4.8, typed GDScript, Mobile renderer; numpy and Blender 5.3 scripts for models. Nothing new.

**Spec:** `NEON_PLAN.md` (chapters 1 to 7, 9, 10), `COZY_LIFE_GODOT_PROMPT.md` (chapters named in its chapter 12)

## Global Constraints

- Nothing is downloaded. Original work only; no film or other game is named in any file.
- The earlier look still opens and passes its tests: `run.gd` 654 (`-- land`) and 2320 (`-- rest`) fine, 0 wrong, plus what is added.
- Tests write only to `user://test_*`. `user://village` is never opened by the new game.
- 95 of 100 frames on battery at 1600 x 900: under 20 ms on Low, never over 22.5 at the end of a task.
- Nothing flashes. Nobody stands inside anything. Every door works both ways.
- Texts: English, short, dry, tender; in data files, never in code.
- One commit after each finished, tested task, on `neon-street`.

## Review Focus

1. The window is closed in the middle of any step of the first evening: opening it again goes on at that step, with everybody where they belong. (Task 7)
2. Midnight or a new day comes while somebody talks, sits, fishes or lies in bed: nothing is lost, the new day begins afterwards. (Task 5)
3. A neighbour stands in the way of the house door or a stool: the player still gets in, out and up. (Task 6)
4. Somebody plays only at noon, with a dry street: signs, faces and the sign for E are readable. (Task 3)
5. The player has a village of the earlier look: it is byte for byte the same after playing the new game. (Task 5)

---

### Task 1: Speed first

**Files:** Create `godot/neon/neon_level.gd`. Modify `godot/neon/street.gd` (`_air`, `_drops`), `neon_mirror.gd`, `tour.gd` (`_bench`), `shaders/ground.gdshader`, `tools/make_neon.py`.

**Interfaces:** Produces `class_name NeonLevel`, `static var high: bool`, `static func apply(street: Node3D) -> void`; `NeonMirror.every: int` (1 or 2 frames); bench option `--level=low|high`, printing one row for each view.

- [ ] Bench both levels as they are (equal), on battery, three times each view; write the middle of three to `docs/plans/N1-speed.md`.
- [ ] Try each lever alone and write its gain: mirror a third of the size and every second frame; glow at fewer levels; lamps that never move baked into vertex colours by `make_neon.py`, leaving at most 8 real ones; rain 1700 to 900 quads; far city as one mesh.
- [ ] Keep on Low what gains, on High only what cannot be seen. Compare Low, High and the sample side by side in pictures `street`, `noodles`, `square`.
- [ ] Expected: Low has 95 of 100 frames under 16 ms in all four views, so that 4 ms are free for what follows. If not reached: stop, tell Yuval the numbers, and propose what to leave out.
- [ ] Commit "neon: two levels of quality".

### Task 2: A base for every place

**Files:** Create `godot/world/place.gd`. Modify `world/world.gd` (`extends Place`), and the type `World` to `Place` in `game/*.gd`, `people/*.gd`, `wilds/*.gd`. Test `tests/run.gd`.

**Interfaces:** Produces `class_name Place extends Node3D` with the fields `map, paths, hour, sky, wet, fire, who, eye, acts, trees, tree_nodes, homes, box`, class `Place.Act`, and
`add_act(at, what, run, reach, high) -> Act`, `nearest_act() -> Act`, `on_land(at, up) -> Vector3` (moved unchanged from `World`), and to be overridden:
`spots() -> Dictionary[String, Array]`, `hearth() -> Vector2` (fire or core), `home_door() -> Vector2`, `bring_home(id: String) -> Node3D`, `story(g: Game) -> Evening`, `folder() -> String` (save folder), `cast() -> String` (folder of neighbour files), `show_hour(dt: float) -> void`.

- [ ] Test first, in `run.gd`: `check(World.new() is Place, ...)`, `check(World.new().folder() == "user://village", ...)`, every name used in `Cast` days exists in `spots()`. Run `-- land`: fails.
- [ ] Move and rename; `World.FIRE`, `SPOTS`, `tent_door` are reached only through the functions above.
- [ ] `run.gd` both halves and `tests/part.sh` (four parts side by side): 0 wrong. Commit "a base for every place".

### Task 3: The hours of the city

**Files:** Create `godot/neon/neon_day.gd`. Modify `street.gd` (`_air`), shaders `sky, wall, room, tower, sign, glow, ground, beam, rain`, `tour.gd`. Test `tests/neon.gd` (new, called by `run.gd -- neon`).

**Interfaces:** Produces `class_name NeonDay`, `static func at(hour: float) -> Look` with `Look { sun: Color, power: float, up: float, side: float, ambient: Color, ambient_power: float, top: Color, low: Color, fog: Color, fog_much: float, neon: float, windows: float }`; global shader values `city_neon`, `city_windows`, `city_wet`, `city_rain`.

- [ ] Test: table has the eight lights of `NEON_PLAN.md` 3.2; `at(0.0)` equals `at(24.0)`; between two neighbouring minutes no value jumps by more than 0.02; `neon` is 1.0 at 22:00 and between 0.45 and 0.7 at 12:00; `ambient_power` never under 0.35.
- [ ] Build it. The night row reproduces the sample. Dry ground keeps a soft shine, wet ground the full mirror; puddles dry in about ten minutes.
- [ ] Signs come on one after the other between 18:40 and 19:20, without flicker.
- [ ] Pictures: `street` and `square` at 5, 6.5, 9, 12, 15, 17.5, 19.2, 23 o'clock, dry and in rain. Look at every one in full size: faces, E sign and shop names readable.
- [ ] Send Yuval four of them with one line, and go on. Commit "neon: the hours of the city".

### Task 4: The house, the canal and more room

**Files:** Modify `tools/make_neon.py` (new `own_house`, `own_room`, `canal`, `quay`, `bus_stop`, `ramp`), `neon_map.gd`, new `shaders/canal.gdshader`; furniture of the room in Blender, `art/neon/home.py`. Test `tests/neon.gd`.

**Interfaces:** Produces in `NeonMap`: `cell(x, z)` gives `"~"` over water; `shore_at` and `height_at` right for `Swimmer` and `Hands`; `const WATER: Rect2`, `const BUS: Rect2`, `const HOUSE: Rect2`, `const DOOR: Vector2`, `const BED: Vector2`, `trees: Array[Vector2]` (pixel tree and three in tubs).

- [ ] Test: from the door of the house every spot, act and stair can be reached (`Paths.can_reach`); nobody can walk into `WATER`; from the quay a cast of 3 m lands in water; `Swimmer.wet_near` finds water from the quay.
- [ ] Test: door in and out ten times, up to the loft and down; every seat, the bed, kettle, desk and lamp-fire can be reached and left; the camera never looks from inside a wall.
- [ ] Build **the player's own house** on the square as told in `NEON_PLAN.md` chapter 5: outside, room, loft. Walls before the camera fade. Look at it in full size from the square at noon, dusk and night, and inside in rain: amber inside, blue outside, no bare wall, no plain box. Send Yuval one picture of the outside and one of the inside, and go on. Commit "neon: a house of our own".
- [ ] Build: steps from the square down to a quay with a bollard, a bench and lanterns; a basin 14 x 9 m, wide enough for a house boat; a lay-by for a night bus beside the potion shop; the canal goes on under a bridge and comes apart into cubes.
- [ ] Walk all of it with the scripted player, look at pictures from the quay both ways. Bench. Commit "neon: canal and quay".

### Task 5: The game moves in

**Files:** Create `godot/neon/neon_world.gd`, `godot/neon/neon.tscn`. Modify `game/game.gd` (`_ready`, `begin`, `bed`, `_places`), `street.gd` (becomes the scenery used by `NeonWorld`; its own talk and HUD go), `player/eye.gd` users, `PLAY-NEON.bat`. Test `tests/neon.gd`.

**Interfaces:** Produces `class_name NeonWorld extends Place` with `folder() == "user://neon"`, `cast() == "res://data/neon/neighbours"`; `Game.stage: String` ("hearth" or "neon", exported in the scene); `NeonEye` offers what `Game` uses of `Eye`: `turn, level, close, pose, look, jump(p), follow(p, going, dt), on_map(push), on_screen(p), bent(p)` (gives p back).

- [ ] Test: a new life is saved, read, saved: equal. A file in `user://test_village` has the same bytes after a whole neon run. `Life` of the neon game with the clock put to 23:59:50 during a talk: `busy` keeps the day, afterwards `days` is one higher and pockets are the same.
- [ ] Join: hour, weather, the house with bed, desk (letters arrive there), lamp-fire, kettle and door, seats, core, saving, menu, settings (add quality Low/High, first start Low).
- [ ] Weather for the city: soft rain 30, heavy rain 8, clouds 27, clear 25, wind 5, fog 5 of 100, as a table of the place; the meadow keeps its own.
- [ ] Hearth tests again, all; start both .bat files. Commit "neon: the game moves in".

### Task 6: Four neighbours

**Files:** Create `art/folk/folk_neon2.py` (Old Ember with the two small ones, Heron, Oswin; six player bodies), `data/neon/neighbours/{pixel,ember,heron,oswin}.json`, `overheard.json`. Modify `people/cast.gd` (`static var folder`), `neighbour.gd` (body from the place), `core/data_check.gd`. Test `tests/neon.gd`.

**Interfaces:** Produces `Cast.use(folder: String) -> void`, `Cast.all() -> PackedStringArray`; `Place.body(id: String) -> Node3D`; field `"game"` in each file: the id of the one game of the catalogue they come from, and `"own_game"`: 3 to 5 lines with which they speak of it. `Cast.of_game(game: String) -> PackedStringArray`; `Finder.offer_this(id: String, now: float) -> Dictionary` (same shape as `offer`, for one named game, {} when not allowed).

- [ ] Test: the checker reads the new folder; each file has a `game` that is in the catalogue, a day and a rainy day whose spots exist, at least as many lines as today's Heron; no line speaks of meadow, forest, sea, tent, ship or campfire; no line twice.
- [ ] Test for recommending: `Talk.game` gives in the neon stage only the person's own game; pixel gives `rookruin`, heron `saltwind`, oswin `moths`, ember `snowdrop`; not before the second talk; never again after "wish" or "no"; the ten minutes between offers hold; every offer shows the words of "this is where I come from". In the meadow all stays as it was.
- [ ] Test for exchanging: a fifth person made only of files (person, lines, game) is put into a test folder and lives, talks and recommends without any change in code.
- [ ] Heron, Oswin and Ember keep every line that still fits; the others are rewritten. What the sample said of Sir Pixel's castle is fitted to Rook & Ruin. Sir Pixel gets a whole file: 60 lines, two favours, one small story, three loves, one dislike.
- [ ] Bodies in Blender, looked at in grey first, then in the street by day and by night.
- [ ] Test on the way: put a neighbour on the door of the house, on the stool's exit and on the quay stairs; the player gets through within 2 s, because the neighbour steps aside.
- [ ] Walk the four through a whole day at speed 600: nobody inside anything, nobody late by more than ten minutes. Commit "neon: four neighbours".

### Task 7: The first evening, told anew

**Files:** Create `godot/neon/neon_evening.gd` (`class_name NeonEvening extends Evening`), `data/neon/text/en.json`. Modify `core/words.gd` (a place's words before the common ones), `tests/tour.gd`, `tests/part.sh` (`STAGE=neon`).

**Interfaces:** Step names of `Life.EVENING` stay, so saves and tests keep their shape:

| Step | What happens |
|---|---|
| land | The player appears at the edge of the street, cube by cube. Old Ember, Pip-Pip and Moss: name, name of the street, body |
| tent | Old Ember gives you a key: the small house on the square has been waiting. Choose the colour of its light; the window comes on |
| wood | Three sparks for the core; it wakes, and the lanterns of the street with it |
| heron | A house boat comes down the canal and stays. Rod |
| oswin | It rains. The night bus stops; the driver was asleep. Net |
| comet, dig | A file falls from the net behind the quay, under a loose stone. Hook |
| letter | The card of light with a game, written by the character it comes from: wish, not for me, not now |
| bed, over | Bed, dream, morning, something on the desk |

- [ ] Test: played with real keys in four parts side by side, as today: 0 wrong. For each step: save, close, open, go on.
- [ ] Watch every scene once in pictures. Commit "neon: the first evening".

### Task 8: Finds and tools

**Files:** Create `data/neon/finds.json` (only what differs from `items.json`: look, home, changed words), models by `make_neon.py finds`. Modify `wilds/*.gd` (looks and homes from the place), `game/hands.gd`. Test `tests/neon.gd`.

- [ ] Test: all 12 finds of Hearth can be found in the neon street within a simulated year; each has a home that exists; `The Fish with a Moustache` only on 06-21; the first eight of `stuff` have a neon look.
- [ ] Build: swimmers as moving light under the water; winged ones round lamps, tree and core; a loose stone hums and glows faintly at its edge.
- [ ] The cat: sleeps by the core, on the noodle counter when it rains, mostly on your window seat. Not yours.
- [ ] Changed words are noted in `docs/what-came-along.md`. Commit "neon: finds".

### Task 9: Panels of light

**Files:** Modify `ui/paper.gd` (drawing styles `paper` and `glass`, chosen by the place), and what uses it: `hud, strip, journal, pockets_page, letter_view, menu, welcome, page`, `game/title.gd`. Test: pictures.

**Interfaces:** Produces `Paper.style: String`; no page gets a second copy.

- [ ] Title: the window seat of your house with rain at the present hour, the street behind, three lines to choose.
- [ ] Every page once by day and by night, text sizes 1.0 and 1.4: nothing cut off, nothing behind something else. Earlier look unchanged in the same pictures.
- [ ] Commit "neon: panels of light".

### Task 10: Sound

**Files:** Modify `tools/make_neon_sounds.py`, `ui/sounds.gd`.

- [ ] Three own pieces (day, evening, night; the present loop is the night one), faded by hour; pauses between them. Rain on glass inside, on the street outside; hum of signs near them; canal; the Line far off, every few minutes.
- [ ] Check loudness by numbers (no peak over -3 dB, music under -20 dB on average) and say in the report that Yuval's ears decide. Commit "neon: sound".

### Task 11: Together, and stop

- [ ] All tests, both stages, side by side. Two whole neon days played by script. Bench in noon, night and heavy rain with four neighbours, Low and High, battery. Size of the folder.
- [ ] Pictures in `docs/neon/n1/`, report `docs/N1-report.md` with what is not finished, `what-came-along.md`, memory notes.
- [ ] `PLAY-NEON.bat` opened as Yuval does. Push `neon-street`.
- [ ] Hebrew report with pictures. **Stop and wait for Yuval's yes to N2.**
