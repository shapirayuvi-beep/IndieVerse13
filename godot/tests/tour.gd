extends Node
## Pictures, measurements and a whole evening played with real keys. Everything here lives in user://test_village.
##   -- --shots=FOLDER [--only=a,b]      -- --bench=FILE      -- --evening=FOLDER      -- --day=FOLDER      -- --title=FOLDER

var game: Game
var world: Place
var args: PackedStringArray
var wrong: int = 0
var folder: String

## name, x, z, eighth of a turn, height of the eye, hour, movement, rain
const VIEWS: Array[Array] = [
	["noon", 19.6, 30.6, 0, 1, 11.0, "walk"], ["golden", 21.0, 31.6, 0, 1, 16.6, "idle"], ["dusk", 21.3, 30.2, 0, 1, 19.4, "idle"], ["night", 20.92, 28.3, 0, 1, 22.5, "sit"],
	["dawn", 33.2, 32.4, 1, 1, 6.4, "run"], ["map", 24.0, 28.0, 0, 2, 12.5, "idle"], ["beach", 20.0, 40.6, 0, 1, 14.0, "walk"],
	["sea", 19.0, 40.6, 4, 0, 17.6, "idle"], ["slope", 23.0, 15.2, 0, 1, 9.0, "walk"], ["high", 23.0, 10.0, 0, 1, 13.0, "idle"], ["ship", 11.6, 34.2, 0, 1, 12.0, "idle"], ["bridge", 36.5, 32.5, 0, 0, 8.4, "walk"],
	["boat", 28.6, 24.0, 0, 0, 8.0, "idle"], ["wagon", 17.6, 25.0, 0, 0, 14.0, "idle"], ["rain", 20.5, 30.4, 0, 1, 15.0, "walk", 1.0], ["rain_pond", 27.4, 24.6, 0, 0, 15.5, "idle", 0.8], ["rainbow", 21.0, 33.0, 0, 0, 17.0, "idle", 0.0], ["seats", 22.8, 30.9, 0, 0, 20.0, "idle"], ["bench", 39.9, 31.2, 0, 0, 13.0, "idle"],
]


func _ready() -> void:
	world = game.world
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)      # whoever works at this computer keeps their keyboard
	for a: String in args:
		var p: PackedStringArray = a.trim_prefix("--").split("=")
		if p[0] in ["shots", "bench", "evening", "day", "title", "walk", "pages", "sound", "two", "start", "shops", "house", "seats", "moment", "party"]:
			folder = p[1] if p.size() > 1 else ""
			game.file.folder += "_%d" % OS.get_process_id()
			if p[0] != "title":
				game.file.begin_anew()
			call_deferred("_" + p[0], folder)


## a village in which the first evening lies behind us
func _village(story_over: bool = true) -> void:
	var l: Life = world.new_life()
	l.village = 4711
	l.me.merge({"name": "Tester", "village": "Hearth"}, true)
	if story_over:
		l.step = "over"
		l.clock.story = -1.0
		l.wood = 3
		l.tools = ["rod", "net", "spade"]
		l.tent = {"x": 17.5, "z": 33.9, "turn": 0.6}
		for id: String in Cast.all():
			l.person(id)["met"] = true
	game.begin(l)


## stops time at an hour of day 20000
func _hour(h: float) -> void:
	game.life.clock.shift = 0.0
	game.life.clock.now = func() -> float: return 20000.0 * 86400.0 + h * 3600.0


func _place(v: Array) -> void:
	var w: Traveller = world.who
	w.at = Vector2(v[1], v[2])
	w.going = {"walk": Vector2(1.5, 1.5), "run": Vector2(3.4, 2.4)}.get(v[6], Vector2.ZERO) as Vector2
	w.busy = "sit" if v[6] == "sit" else ""
	w.facing = 0.7 if v[6] != "sit" else PI * 0.5
	world.eye.turn = v[3]
	world.eye.level = v[4]
	_hour(v[5])
	world.hour = v[5]
	world.eye.jump(w.position)


func _shots(to: String) -> void:
	_village()
	var only: PackedStringArray = []
	for a: String in args:
		if a.begins_with("--only="):
			only = a.trim_prefix("--only=").split(",")
	game.life.morning()
	for v: Array in VIEWS:
		if not only.is_empty() and not only.has(v[0]):
			continue
		_place(v)
		game.company.day_begins()
		game.set_process(false)               # time and weather are ours for the picture
		world.sky = Vector3(v[7], v[7] * 0.9, 1.2) if v.size() > 7 else Vector3(0, 0.05, 0.8)
		world.wet = 1.0 if v.size() > 7 else 0.0
		world.who._show(0.0)
		world.eye.jump(world.who.position)
		for i: int in 70:
			world.who._show(0.016)
			game.company.live(0.016)
			game.wilds.live(0.016)
			await get_tree().process_frame
		game.hud.hour(v[5], "soft rain" if world.sky.x > 0.0 else "clear")
		if v[0] == "rainbow":
			world.wet = 0.9
			world.show_hour(9.0)
		await _picture(to, v[0])
	get_tree().quit()


func _title(to: String) -> void:
	var l: Life = world.new_life()       # somebody was here before
	l.me.merge({"name": "Robin", "village": "Teapot"}, true)
	l.step = "over"
	l.clock.story = -1.0
	l.tent = _home()
	l.at = _middle()
	game.file.write(l.to_dict())
	game.open_title()
	await _wait(2.0)
	await _picture(to, "title")
	if "--new" in args:
		await _click(_button(Words.t("title.new")))
		await _wait(0.4)
		await _picture(to, "title-sure")
		check(game.life == null, "one click does not begin anew")
		await _click(_button(Words.t("title.yes")))
		await _wait(6.0)
		check(game.life.step == world.new_life().step and game.life.me["name"] == "", "a new village begins")
		check(Array(DirAccess.get_files_at(game.file.folder)).any(func(n: String) -> bool: return n.begins_with("before-")), "and the old one is put aside")
	else:
		await _tap(KEY_E)
		await _wait(3.0)
		await _picture(to, "go-on")
		check(game.life.me["name"] == "Robin" and game.free_now() and game.company.folks.size() == Cast.all().size(), "we go on where we were")
	folder = ""
	_end()


# ------------------------------------------------------------------ a whole evening, as somebody at the keyboard would play it
func check(ok: bool, what: String) -> void:
	print("  fine   " if ok else "  WRONG  ", what)
	if not ok:
		wrong += 1
		if folder != "":                    # what comes after would only wait in vain
			await _picture(folder, "98-wrong")
			_end()


func _evening(to: String) -> void:
	_watchdog(90.0)
	Engine.time_scale = 3.0
	var from: String = "land"
	for a: String in args:
		if a.begins_with("--from="):
			from = a.trim_prefix("--from=")
	var l: Life = world.new_life()
	if from != "land":
		l.me.merge({"name": "Robin", "village": "Teapot", "kind": "fox", "coat": 5, "scarf": 1}, true)
		l.step = from
		l.wood = 3
		l.tent = _home()
		l.tools = ["rod"] if from == "oswin" else ["rod", "net"]
		l.at = _middle()
		l.clock.story = 18.0 if from == "oswin" else 20.3
		for id: String in ["ember", "heron"] if from == "oswin" else ["ember", "heron", "oswin"]:
			l.person(id)["met"] = true
	game.begin(l)
	await call("_from_" + from, to)
	_end()


func _home() -> Dictionary:
	return {"x": 17.5, "z": 33.9, "turn": 0.6}


func _middle() -> Vector2:
	return Vector2(21.0, 31.0)


func _from_land(to: String) -> void:
	var life: Life = game.life
	await _wait(3.0)
	await _picture(to, "01-landing")
	await _until(func() -> bool: return game.strip.open)
	await _wait(2.5)
	await _picture(to, "02-hello")
	await _until(func() -> bool: return _page() is Welcome, true)
	await _wait(1.0)
	await _type("Robin")
	await _tap(KEY_ENTER)
	await _type("Teapot")
	await _click(_button("Fox"))
	await _click(_button("Rabbit"))
	await _wait(1.0)
	await _picture(to, "03-who")
	await _click(_button("That is me"))
	await _until(func() -> bool: return life.step == "tent", true)
	check(life.me["name"] == "Robin" and life.me["village"] == "Teapot" and life.me["kind"] == "rabbit", "a name, a place and a body: %s" % [life.me])
	var goal: Vector2 = Vector2.ZERO
	for i: int in 400:
		var p: Vector2 = Vector2(12.0 + (i % 20), 26.0 + i / 20.0)
		if p.distance_to(Vector2(17.5, 34.0)) < goal.distance_to(Vector2(17.5, 34.0)) and [-0.3, 0.0, 0.3].all(func(e: float) -> bool: return world.tent_fits(p + Vector2(e * 0.6, -2.7 + e), 0.0)) and world.paths.is_open(p, 0.3):
			goal = p
	await _go(goal + Vector2(0, 0.6))
	await _hold(KEY_W, 0.32)
	await _wait(0.6)
	await _picture(to, "04-tent-ghost")
	await _tap(KEY_E)
	await _wait(1.0)
	check(life.step == "wood" and world.tent != null, "the tent stands at %s" % [life.tent])
	await _picture(to, "05-tent")
	for n: int in 3:
		await _fetch("branch")
	check(life.pockets.count("branch") >= 3, "three branches in the pocket: %d" % life.pockets.count("branch"))
	await _tap(KEY_TAB)
	await _wait(0.8)
	await _picture(to, "06-pockets")
	await _tap(KEY_TAB)
	await _go(World.FIRE + Vector2(0.0, 1.45))
	await _hold(KEY_W, 0.15)
	await _picture(to, "07-fire-before")
	for n: int in 3:
		await _tap(KEY_E)
		await _wait(1.6)
		await _until(func() -> bool: return game.busy == 0, true)
	check(life.step == "heron", "the fire burns: %.2f, step %s" % [world.fire, life.step])
	await _go(Vector2(21.5, 28.95))
	await _wait(0.3)
	await _tap(KEY_E)
	await _wait(1.0)
	check(world.who.busy == "sit", "sitting at the fire: %s, %s, busy %d" % [world.who.busy, world.who.at, game.busy])
	await _picture(to, "08-sit")
	await _until(func() -> bool: return game.company.folks.has("heron") or world.homes.has("heron"), true)
	await _wait(1.7)
	await _picture(to, "09-boat-falls")
	await _wait(1.0)
	await _picture(to, "10-splash")
	await _until(func() -> bool: return game.strip.open and game.busy > 0)
	await _wait(2.0)
	await _picture(to, "11-heron")
	await _until(func() -> bool: return life.step == "oswin", true)
	check("rod" in life.tools and world.who.tool == "rod", "Heron gave us a rod")
	await _fish(to)


func _from_oswin(to: String) -> void:
	var life: Life = game.life
	game.fast = 14.0
	await _until(func() -> bool: return world.homes.has("oswin"))
	await _wait(1.6)
	await _picture(to, "13-wagon")
	game.fast = 1.0
	await _until(func() -> bool: return game.strip.open and game.busy > 0)
	await _wait(2.0)
	await _picture(to, "14-oswin")
	await _until(func() -> bool: return life.step == "comet", true)
	check("net" in life.tools, "Oswin gave us a net")
	await _net(to)


func _from_comet(to: String) -> void:
	var life: Life = game.life
	game.fast = 14.0
	await _until(func() -> bool: return game.evening._ground != null)
	await _wait(1.7)
	await _picture(to, "16-comet")
	game.fast = 1.0
	await _until(func() -> bool: return life.step == "dig", true)
	check("spade" in life.tools and world.who.tool == "spade", "Ember gave us a spade")
	await _go(Evening.COMET + Vector2(0.1, 1.1))
	await _hold(KEY_W, 0.12)
	await _wait(4.0)
	await _picture(to, "17-crater")
	await _tap(KEY_SPACE)
	await _until(func() -> bool: return life.step == "letter", true)
	await _picture(to, "18-box")
	await _tap(KEY_E)
	await _until(func() -> bool: return _page() is LetterView)
	await _wait(1.0)
	await _picture(to, "19-letter")
	await _click(_button("Tell me more"))
	await _wait(0.5)
	await _picture(to, "20-letter-more")
	await _click(_button("I would like that"))
	await _until(func() -> bool: return life.step == "bed", true)
	check((life.finder.memory["wish"] as Array).size() == 1, "one game to wish for: %s" % [life.finder.memory["wish"]])
	var door: Vector2 = World.tent_door(Vector2(life.tent["x"], life.tent["z"]), life.tent["turn"])
	await _go(door)
	await _picture(to, "21-bed")
	_rest_mouse(Vector2(1150, 656))        # where the second answer will appear: a mouse that lies still must not choose
	await _until(func() -> bool: return game.free_now() and world.nearest_act() != null)
	for i: int in 4:                       # something may lie at the door; like a player we read the sign and pick it up first
		if world.nearest_act().what.call() == Words.t("act.tent"):
			break
		await _tap(KEY_E)
		await _until(func() -> bool: return game.free_now() and world.nearest_act() != null)
	check(world.nearest_act().what.call() == Words.t("act.tent"), "the sign says: " + (world.nearest_act().what.call() as String))
	await _tap(KEY_E)
	await _until(func() -> bool: return life.step == "over", true)
	await _until(func() -> bool: return game.busy == 0)
	await _wait(1.0)
	await _picture(to, "22-morning")
	check(absf(world.hour - 7.5) < 0.2 and life.days == 1, "it is half past seven on day %d: %.2f" % [life.days + 1, world.hour])
	check(not life.unread().is_empty(), "a letter waits in the box")
	var back: Life = Life.from_dict(game.file.read())
	check(back.step == "over" and back.me["name"] == "Robin" and back.finds.size() == life.finds.size(), "and everything is saved")


## one morning with everybody there: letter box, talk, gift, favour, spade, tree, journal
func _day(to: String) -> void:
	_watchdog(90.0)
	Engine.time_scale = 2.5
	_village()
	game.life.clock.now = func() -> float: return 20000.0 * 86400.0 + 9.0 * 3600.0 + Time.get_ticks_msec() * 0.001
	await _wait(0.5)
	var life: Life = game.life
	check(not life.unread().is_empty(), "a letter came in the morning")
	await _go(World.box_at(Vector2(17.5, 33.9), 0.6) + Vector2(0.3, 0.6))
	await _picture(to, "30-box")
	await _tap(KEY_E)
	await _until(func() -> bool: return _page() is LetterView)
	await _wait(0.8)
	await _picture(to, "31-letter")
	await _tap(KEY_E)
	await _wait(0.5)
	check(life.unread().is_empty() and _page() == null, "read, and the box is empty")
	for n: int in 2:
		await _fetch("stone")
	await _talk_over(to)
	await _tap(KEY_4)
	check(world.who.tool == "spade", "key 4 takes the spade")
	var crack: Dictionary = game.wilds.things.filter(func(t: Dictionary) -> bool: return t["id"] == "crack")[0]
	await _go(crack["at"] + Vector2(0.0, 0.8))
	await _hold(KEY_W, 0.10)
	await _wait(0.3)
	await _picture(to, "36-crack")
	await _tap(KEY_SPACE)
	await _until(func() -> bool: return game.strip.open)
	await _wait(1.4)
	await _picture(to, "37-found")
	check(world.who._moves.current_animation == "show", "and holds it up: " + world.who._moves.current_animation)
	await _until(func() -> bool: return game.free_now(), true)
	check(life.finds.size() == 1, "dug up: %s" % [life.finds.keys()])
	var tree: int = 0
	for i: int in world.trees.size():
		if world.trees[i].distance_to(world.who.at) < world.trees[tree].distance_to(world.who.at) and world.paths.can_reach(world.who.at, world.trees[i] + Vector2(0, 0.9)):
			tree = i
	await _go(world.trees[tree] + Vector2(0, 0.85))
	await _hold(KEY_W, 0.10)
	for i: int in 5:                       # something may lie or stand nearer: first that
		var says: String = world.nearest_act().what.call() if world.nearest_act() else ""
		await _tap(KEY_E)
		if says == Words.t("act.shake"):
			break
		await _wait(1.0)
		await _until(func() -> bool: return game.free_now(), true)
		await _go(world.trees[tree] + Vector2(0, 0.85))
	await _wait(0.3)
	await _picture(to, "38-tree")
	await _until(func() -> bool: return game.free_now(), true)
	check("tree%d" % tree in life.taken, "the tree is shaken")
	await _journal(to)
	_end()


## a whole talk with Heron, with a favour, a game and a gift
func _talk_over(to: String) -> void:
	var life: Life = game.life
	var n: Neighbour = game.company.folks["heron"]
	for go: int in 6:                      # who has just set out for another place is followed there
		await _go(game.evening._beside(n.at, world.who.at, 0.95))
		await _wait(0.4)
		if n.at.distance_to(world.who.at) < 1.3:
			break
	var saw: String = world.nearest_act().what.call() if world.nearest_act() else "nothing"
	await _tap(KEY_E)
	await _wait(2.0)
	await _picture(to, "32-talk")
	check(game.strip.open, "Heron talks. The sign said: %s, we at %s, Heron at %s, inside %s, held %s, step %s, things %s" % [saw, world.who.at, n.at, n.inside, n.held, life.step, life.pockets.slots])
	var said: Dictionary = {}
	var ways: Callable = func() -> bool: return game.strip.open and game.strip._text.visible_ratio >= 1.0 and game.strip._side.get_child_count() > 0
	for i: int in 6:
		await _until(ways, true)
		await _tap(KEY_1)
		await _wait(0.2)
		said[game.strip._text.text] = true
	await _until(ways, true)
	check(said.size() >= 5, "six times 'how are things' and hardly a line twice: %d" % said.size())
	check((_button("Can I help?") != null) == world.asks(), "asks for something: %s" % world.asks())
	if world.asks():
		await _answer("Can I help?")
		await _all_words()
		await _picture(to, "33-favour")
		await _answer("Of course")
		await _all_words()
		check(not (life.person("heron")["favour"] as Dictionary).is_empty(), "a promise")
	await _until(func() -> bool: return game.strip.open and game.strip._side.get_child_count() > 0, true)
	if _button("What are you playing?"):
		await _answer("What are you playing?")
		await _until(func() -> bool: return _page() is LetterView, true)
		await _wait(0.6)
		await _picture(to, "34-game")
		await _click(_button("I would like that"))
		await _wait(0.4)
		await _all_words()
	await _answer("I have something for you")
	await _wait(0.8)
	await _picture(to, "35-gift")
	await _tap(KEY_E)
	await _wait(0.8)
	await _all_words()
	check((life.person("heron")["gifts"] as Array).size() == 1, "a gift: %s" % [life.person("heron")["gifts"]])
	await _answer("See you later")
	await _wait(0.4)
	check(game.busy == 0 and not game.strip.open, "and we can walk on")


## every page of the journal, and the menu
func _journal(to: String) -> void:
	await _tap(KEY_TAB)
	await _wait(0.6)
	await _picture(to, "39-pockets")
	await _tap(KEY_TAB)
	await _wait(0.4)
	for i: int in 4:
		if i == 0:
			await _tap(KEY_J)
		else:
			await _tap(KEY_D)
		await _wait(0.6)
		await _picture(to, "4%d-journal" % i)
	await _tap(KEY_J)
	await _wait(0.4)
	await _tap(KEY_ESCAPE)
	await _wait(0.6)
	await _picture(to, "44-menu")
	await _tap(KEY_ESCAPE)
	await _wait(0.4)
	check(game.busy == 0, "all pages closed")


## every page once:  --pages=FOLDER [--clock=22] [--text=1.4]
func _pages(to: String) -> void:
	_watchdog(80.0)
	Engine.time_scale = 2.0
	_village()
	var life: Life = game.life
	var clock: float = 12.0
	for a: String in args:
		if a.begins_with("--clock="):
			clock = float(a.trim_prefix("--clock="))
		elif a.begins_with("--text="):
			life.settings["text"] = float(a.trim_prefix("--text="))
	_hour(clock)
	game.settings()
	life.at = _middle()
	world.who.at = _middle()
	life.tools = ["rod", "net", "spade"]
	world.who.hold("spade")
	for r: Dictionary in Shelf.rows("items"):
		if r["kind"] in ["water", "air", "ground"]:
			life.finds[r["id"]] = {"n": 4}
			life.pockets.put(r["id"])
		elif r["kind"] == "stuff":
			for i: int in 3:
				life.pockets.put(r["id"])
	for id: String in Cast.all():
		life.person(id)["met"] = true
		life.person(id)["points"] = 300
		life.person(id)["gifts"] = ["apple", "shell"]
	for g: String in life.finder.catalog.games.keys().slice(0, 4):
		life.finder.memory["wish"].append(g)
	await _wait(0.6)
	game.evening.set_process(false)
	game.hud.note(Words.t("note.dig"))
	game.hud.tell(Words.t("catch.new"), "apple", 9.0)
	game.hud.tell("Two at a time", "shell", 9.0)
	game.hud.bubble("x", "One says something to somebody", world.on_land(world.who.at + Vector2(1.2, -1.0), 1.4))
	await _wait(0.5)
	await _picture(to, "1-hud")
	game.hud.bubble("x", "", Vector3.ZERO)
	game.busy += 1
	game.strip.say(Cast.all()[0], "This is a long thing to say, because the longest things that anybody says in this place are about as long as this one here, and no longer.", ["How are things?", "Can I help?", "I have something for you", "See you later"], "branch")
	await _wait(4.0)
	await _picture(to, "2-strip")
	game.strip.close()
	game.busy -= 1
	var all: Array[Page] = [PocketsPage.new(life, game.sounds), Welcome.new(life, game.sounds), Menu.new(life, game.sounds)]
	(all[1] as Welcome).who = world.who
	(all[2] as Menu).more = world.switches()
	for t: int in 4:
		var j: Journal = Journal.new(life, game.sounds)
		j.tab = t
		j.lists = world.asks()
		all.append(j)
	for more: bool in [false, true]:
		var v: LetterView = LetterView.new(life, game.sounds)
		v.game = life.finder.catalog.games.keys()[2]
		v.why = "Because you like quiet things that take their time, and this one has a lot of it."
		v.surprise = true
		v._more = more
		all.append(v)
	all.append_array(_own_pages())
	for i: int in all.size():
		game.page(all[i])
		await _wait(0.7)
		var out: Array = all[i].find_children("*", "Control", true, false).filter(func(c: Control) -> bool: return c.is_visible_in_tree() and c.size.x > 0.0 and not _in_scroll(c) and not Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).grow(1.0).encloses(c.get_global_rect()))
		check(out.is_empty(), "page %d (%s) stays on the screen: %s" % [i, (all[i].get_script() as Script).get_global_name(), out.slice(0, 2)])
		await _picture(to, "%d-page" % (10 + i))
		all[i].shut()
		await _wait(0.2)
	_end()


func _own_pages() -> Array[Page]:
	return []


func _in_scroll(c: Node) -> bool:
	while c != null:
		if c is ScrollContainer:
			return true
		c = c.get_parent()
	return false


func _end() -> void:
	folder = ""
	if DirAccess.dir_exists_absolute(game.file.folder):
		for n: String in DirAccess.get_files_at(game.file.folder):      # our own test folder, see _ready
			DirAccess.remove_absolute(game.file.folder.path_join(n))
		for n: String in (DirAccess.get_files_at(game.file.folder.path_join("cards")) if DirAccess.dir_exists_absolute(game.file.folder.path_join("cards")) else PackedStringArray()):
			DirAccess.remove_absolute(game.file.folder.path_join("cards").path_join(n))
		DirAccess.remove_absolute(game.file.folder.path_join("cards"))
		DirAccess.remove_absolute(game.file.folder)
	print("%d wrong" % wrong)
	get_tree().quit(1 if wrong > 0 else 0)


func _watchdog(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout
	print("  WRONG   it took too long: step %s, at %s, busy %d, strip %s" % [game.life.step, world.who.at, game.busy, game.strip.open])
	await _picture(folder, "99-stuck")
	get_tree().quit(1)


func _to_water() -> void:
	await _go(Vector2(28.2, 24.9))


func _look_at_water() -> void:
	await _hold(KEY_D, 0.12)


func _fish(to: String) -> void:
	await _to_water()
	for go: int in 8:
		await _look_at_water()
		await _tap(KEY_SPACE)
		await _wait(1.2)
		if game.hands.fishing == null:
			continue
		if go == 0:
			await _wait(1.0)
			await _picture(to, "12-fishing")
		var t: float = 0.0
		while game.hands.fishing and game.hands.fishing.state != "bite" and t < 25.0:
			await get_tree().process_frame
			t += get_process_delta_time()
		await _tap(KEY_SPACE)
		await _wait(0.9)
		if game.strip.open:
			await _wait(1.0)
			await _picture(to, "12-fish")
			await _until(func() -> bool: return game.free_now(), true)
			break
	check(not game.life.finds.is_empty(), "caught with the rod: %s" % [game.life.finds.keys()])


## in a wide bow to a place five steps away from which nothing stands between us and it: from there on tiptoe
func _come_near(p: Vector2) -> void:
	var best: Vector2 = Vector2.INF
	var least: float = INF
	for i: int in 24:
		var from: Vector2 = p + Vector2.from_angle(TAU * i / 24.0) * (4.8 if i % 2 == 0 else 3.6)
		if not world.paths.can_reach(world.who.at, from) or not range(25).all(func(k: int) -> bool: return from.move_toward(p, k * 0.15).distance_to(p) < 1.2 or world.paths.is_open(from.move_toward(p, k * 0.15), 0.2)):
			continue
		var cost: float = 0.0 if i % 2 == 0 else 3.0
		var at: Vector2 = world.who.at
		for q: Vector2 in world.paths.way(at, from):
			cost += at.distance_to(q) + (40.0 if Geometry2D.get_closest_point_to_segment(p, at, q).distance_to(p) < 3.3 else 0.0)
			at = q
		if cost < least:
			least = cost
			best = from
	if best != Vector2.INF and world.who.at.distance_to(best) > 0.5:
		await _go(best)


func _net(to: String) -> void:
	await _tap(KEY_3)
	var before: int = game.life.finds.size()
	var tried: Array[Flyer] = []            # one that sits where we do not reach it
	for go: int in 10:
		var best: Flyer = null
		for f: Flyer in game.wilds.flyers:
			var p: Vector2 = Vector2(f.at.x, f.at.z)
			if f not in tried and world.paths.can_reach(world.who.at, p) and (best == null or p.distance_to(world.who.at) < Vector2(best.at.x, best.at.z).distance_to(world.who.at)):
				best = f
		if best == null:
			await _wait(1.5)
			continue
		tried.append(best)
		await _come_near(Vector2(best.at.x, best.at.z))
		if not is_instance_valid(best) or best.gone:
			continue
		_key(KEY_SPACE, true)
		if go == 0:
			await _wait(0.4)
			await _picture(to, "15-tiptoe")
		var t: float = 0.0
		while is_instance_valid(best) and not best.gone and t < 16.0:
			var d: Vector2 = Vector2(best.at.x, best.at.z) - world.who.at
			if d.length() < 1.25:
				break
			_steer(d)
			await get_tree().process_frame
			t += get_process_delta_time()
		_steer(Vector2.ZERO)
		_key(KEY_SPACE, false)
		var saw: String = "%s %.2f m away, gone %s" % [best.id, Vector2(best.at.x, best.at.z).distance_to(world.who.at), best.gone] if is_instance_valid(best) else "it left"
		await _wait(1.0)
		await _until(func() -> bool: return game.free_now(), true)
		if game.life.finds.size() > before:
			break
		print("         swing %d: %s" % [go + 1, saw])
	check(game.life.finds.size() > before, "caught with the net: %s" % [game.life.finds.keys()])


func _fetch(id: String) -> void:
	var best: Dictionary = {}
	for t: Dictionary in game.wilds.things:
		if t["id"] == id and (best.is_empty() or (t["at"] as Vector2).distance_to(world.who.at) < (best["at"] as Vector2).distance_to(world.who.at)):
			best = t
	if best.is_empty():
		check(false, "no %s lies about" % id)
		return
	await _go(best["at"])
	await _tap(KEY_E)
	await _wait(0.9)
	await _until(func() -> bool: return game.free_now(), true)


## walks there with the four keys. A slow picture carries one past the goal: then back again
func _go(p: Vector2) -> void:
	for go: int in 4:
		await _go_once(p)
		if who_is_near(p, 0.4):
			return
	if not who_is_near(p, 0.8):
		check(false, "did not get to %s but to %s" % [p, world.who.at])


func who_is_near(p: Vector2, far: float) -> bool:
	return world.who.at.distance_to(p) < far


func _go_once(p: Vector2) -> void:
	var way: PackedVector2Array = world.paths.way(world.who.at, p)
	var t: float = 0.0
	while not way.is_empty() and t < 15.0:
		if world.who.at.distance_to(way[0]) < (0.22 if way.size() > 1 else 0.12):
			way.remove_at(0)
			continue
		_steer(way[0] - world.who.at)
		await get_tree().process_frame
		t += get_process_delta_time()
		if world.who.at.distance_to(p) < 0.45 and way.size() == 1 and t > 1.0 and world.who.going.length() < 0.4:
			break
	_steer(Vector2.ZERO)
	await _wait(0.15)


## the eight directions of four keys
func _steer(d: Vector2) -> void:
	var a: int = posmod(roundi(d.angle() / (PI / 4.0)), 8) if d != Vector2.ZERO else -1
	for q: Array in [[KEY_D, [7, 0, 1]], [KEY_S, [1, 2, 3]], [KEY_A, [3, 4, 5]], [KEY_W, [5, 6, 7]]]:
		_key(q[0], a in q[1])


func _page() -> Page:
	for c: Node in game.get_children():
		if c is Page and not c.is_queued_for_deletion():
			return c
	return null


func _button(text: String) -> Button:
	for b: Node in game.find_children("*", "Button", true, false):
		if (b as Button).text == text and (b as Button).is_visible_in_tree() and not b.is_queued_for_deletion():
			return b
	return null


func _answer(text: String) -> void:
	await _until(func() -> bool: return _button(text) != null)
	await _wait(0.12)                      # until it stands where it will stay
	await _click(_button(text))
	await _wait(0.25)


func _rest_mouse(p: Vector2) -> void:
	var e: InputEventMouseMotion = InputEventMouseMotion.new()
	e.position = get_viewport().get_screen_transform() * p
	e.global_position = e.position
	e.relative = Vector2(3, 0)
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func _click(b: Button) -> void:
	if b == null:
		check(false, "a button is missing")
		return
	var p: Vector2 = b.get_global_transform_with_canvas() * (b.size * 0.5)
	p = get_viewport().get_screen_transform() * p
	for down: bool in [true, false]:
		var e: InputEventMouseButton = InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.position = p
		e.global_position = p
		e.pressed = down
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await _wait(0.1)


func _type(text: String) -> void:
	for c: String in text:
		for down: bool in [true, false]:
			var e: InputEventKey = InputEventKey.new()
			e.set_meta("ours", true)
			e.keycode = OS.find_keycode_from_string(c.to_upper())
			e.physical_keycode = e.keycode
			e.unicode = c.unicode_at(0)
			e.pressed = down
			Input.parse_input_event(e)
			Input.flush_buffered_events()
		await _wait(0.05)


## lets the words of the strip come to their end
func _all_words() -> void:
	if game.strip.open and game.strip._text.visible_ratio < 1.0:
		await _tap(KEY_E)
	await _wait(0.1)


## waits; reads on with E meanwhile when somebody talks
func _until(ready: Callable, reading: bool = false) -> void:
	var t: float = 0.0
	while not ready.call() and t < 60.0:
		if reading and game.strip.open and _page() == null:
			await _tap(KEY_E)
		await get_tree().process_frame
		t += get_process_delta_time()
	if t >= 60.0:
		check(false, "waited in vain, step " + game.life.step)


## at least three pictures long, or a slow computer would not see a key at all
func _wait(s: float) -> void:
	for i: int in 3:
		await get_tree().process_frame
	await get_tree().create_timer(s).timeout


## a key that somebody really pressed has no business in here
func _input(e: InputEvent) -> void:
	if e is InputEventKey and not e.has_meta("ours"):
		get_viewport().set_input_as_handled()
		if e.is_pressed() and not e.is_echo():
			print("         a key from outside was kept out")


func _key(k: Key, down: bool) -> void:
	if Input.is_physical_key_pressed(k) == down:
		return
	var e: InputEventKey = InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = down
	e.set_meta("ours", true)
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func _tap(k: Key) -> void:
	_key(k, true)
	await _wait(0.1)
	_key(k, false)
	await _wait(0.1)


func _hold(k: Key, s: float) -> void:
	_key(k, true)
	await _wait(s)
	_key(k, false)
	await _wait(0.15)


func _picture(to: String, name_: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(to.path_join(name_ + ".png"))


## walks a round through the whole corner and notes how long every frame took
func _bench(file: String) -> void:
	_village()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var vp: RID = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var out: Dictionary = {"renderer": RenderingServer.get_current_rendering_method(), "card": RenderingServer.get_video_adapter_name(), "size": str(get_viewport().get_visible_rect().size), "legs": {}}
	var tour: Array[Array] = [["day", 11.0, 1], ["night", 22.5, 1], ["map", 12.0, 2], ["rain", 14.0, 1]]
	var way: PackedVector2Array = [Vector2(19.6, 30.6), Vector2(24, 26), Vector2(24, 19), Vector2(23, 12), Vector2(24, 20), Vector2(23, 31), Vector2(34, 32.5), Vector2(41, 32), Vector2(34, 32.5), Vector2(22, 38), Vector2(17, 40)]
	var full: float = 0.0
	for i: int in way.size() - 1:
		full += way[i].distance_to(way[i + 1])
	for leg: Array in tour:
		game.life.clock.story = -1.0
		if leg[0] == "rain":
			_hour(14.0)
			while Weather.at(game.life.village, game.life.clock).x < 0.95:
				game.life.village += 1
		_place(["", way[0].x, way[0].y, 0, leg[2], leg[1], "run"])
		for i: int in 40:
			await get_tree().process_frame
		var ms: Array[float] = []
		var gpu: Array[float] = []
		var cpu: Array[float] = []
		var calls: Array[float] = []
		var tris: Array[float] = []
		var start: int = Time.get_ticks_usec()
		var last: int = start
		const LONG: float = 10.0
		while (last - start) / 1e6 < LONG:
			await get_tree().process_frame
			var now: int = Time.get_ticks_usec()
			ms.append((now - last) / 1000.0)
			last = now
			gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
			cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu())
			calls.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
			tris.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
			var go: float = (last - start) / 1e6 / LONG * full
			for i: int in way.size() - 1:
				var d: float = way[i].distance_to(way[i + 1])
				if go <= d:
					world.who.at = way[i].lerp(way[i + 1], go / d)
					break
				go -= d
			world.who._show(ms[-1] / 1000.0)
			world.eye.turn = int((last - start) / 1e6 / LONG * 5.0)
		out["legs"][leg[0]] = {"frames": ms.size(), "middle": _part(ms, 0.5), "p95": _part(ms, 0.95), "p99": _part(ms, 0.99), "worst": _part(ms, 1.0), "gpu": _part(gpu, 0.5), "cpu": _part(cpu, 0.5), "calls": _part(calls, 0.5), "calls_most": _part(calls, 1.0), "triangles": _part(tris, 0.5), "triangles_most": _part(tris, 1.0)}
	out["picture_memory_mb"] = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0
	out["plants"] = world.meadow.plants
	FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(out, "  "))
	get_tree().quit()


static func _part(a: Array[float], p: float) -> float:
	var b: Array[float] = a.duplicate()
	b.sort()
	return snappedf(b[mini(b.size() - 1, int(p * b.size()))], 0.01)
