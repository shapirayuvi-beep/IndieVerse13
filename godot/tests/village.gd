class_name VillageTest
## Checks of everything that makes up life in the village. Called by tests/run.gd

var t: SceneTree
var check: Callable


func _init(tree: SceneTree, how: Callable) -> void:
	t = tree
	check = how


func run() -> void:
	_clock()
	_weather()
	_pockets()
	_saving()
	_fishing()
	_creatures()
	_talk()
	_favours_and_gifts()
	_letters()
	_words()
	_neighbour_files()


static func _at(day: int, hour: float) -> Callable:
	return func() -> float: return (20000.0 + day) * 86400.0 + hour * 3600.0


func _life(day: int = 0, hour: float = 12.0) -> Life:
	var l: Life = Life.new()
	l.village = 99
	l.clock.now = _at(day, hour)
	return l


func _dice(n: int = 4) -> RandomNumberGenerator:
	var d: RandomNumberGenerator = RandomNumberGenerator.new()
	d.seed = n
	return d


func _clock() -> void:
	var c: Clock = Clock.new()
	c.now = _at(3, 23.0)
	check.call(is_equal_approx(c.hour(), 23.0), "the hour of the computer: %f" % c.hour())
	var d: int = c.day()
	c.now = _at(4, 4.9)
	check.call(c.day() == d, "at five to five it is still yesterday")
	c.now = _at(4, 5.1)
	check.call(c.day() == d + 1, "and then a new day")
	c.sleep(7.5)
	check.call(is_equal_approx(c.hour(), 7.5) and c.day() == d + 1, "sleeping until the morning")
	c.sleep(18.5)
	c.sleep(7.5)
	check.call(is_equal_approx(c.hour(), 7.5) and c.day() == d + 2, "and through a whole day: %f" % c.hour())
	c.sleep(-1.0)
	check.call(is_equal_approx(c.hour(), 5.1), "back to the hour it really is")
	c.story = Clock.FIRST
	for i: int in 24 * 60:
		c.tick(1.0)
	check.call(is_equal_approx(c.story, Clock.LATE) and c.day() == 0, "the first evening lasts 24 minutes and then waits: %f" % c.story)
	c.sleep(7.5)
	check.call(c.story < 0.0 and is_equal_approx(c.hour(), 7.5) and c.day() > 0, "after it time goes its usual way")
	check.call(Clock.between(23.0, 18, 5) and Clock.between(2.0, 18, 5) and not Clock.between(12.0, 18, 5), "hours over midnight")


func _weather() -> void:
	var many: Dictionary = {}
	for i: int in 4000:
		var k: String = Weather.kind(7, i)
		many[k] = int(many.get(k, 0)) + 1
	check.call(many.size() == 5 and many["clear"] > 1400 and many["heavy rain"] > 120 and many["heavy rain"] < 400, "all kinds of weather, as often as they should: %s" % [many])
	var c: Clock = Clock.new()
	var last: Vector3 = Vector3.INF
	var jump: float = 0.0
	for i: int in 3 * 24 * 60:
		c.now = _at(0, i / 60.0)
		var w: Vector3 = Weather.at(7, c)
		jump = maxf(jump, 0.0 if last == Vector3.INF else w.distance_to(last))
		last = w
	check.call(jump < 0.15, "the weather never jumps: %f" % jump)
	c.story = 18.9
	check.call(Weather.at(7, c).x > 0.7, "it rains when Oswin comes")
	c.story = 21.0
	check.call(Weather.at(7, c).x == 0.0 and Weather.at(7, c).y < 0.05, "and it is clear when the comet falls")


func _pockets() -> void:
	var p: Pockets = Pockets.new()
	for i: int in 45:
		p.put("branch")
	check.call(p.count("branch") == 45 and p.slots.size() == 3, "branches lie on each other, twenty high")
	for i: int in 17:
		check.call(p.put("button_minnow"), "room for a fish")
	check.call(not p.put("button_minnow") and not p.has_room("shell") and p.has_room("branch"), "twenty places and no more")
	check.call(p.take("branch", 41) and p.count("branch") == 4 and p.slots.size() == 18, "taking some out: %d" % p.slots.size())
	check.call(not p.take("branch", 5) and p.count("branch") == 4, "one cannot take what is not there")


func _saving() -> void:
	var where: String = "user://test_saving_%d" % OS.get_process_id()
	var f: SaveFile = SaveFile.new(where)
	check.call(f.read().is_empty() and f.told == "", "no village yet")
	var l: Life = _life()
	l.me["name"] = "Zoë"
	l.tools.append("rod")
	l.pockets.put("shell")
	l.found("shell")
	l.tent = {"x": 3.5, "z": 4.0, "turn": 1.0}
	l.person("heron")["met"] = true
	Talk.chat(l, "heron", {"hour": 12.0, "rain": 0.0, "wind": 0.0}, _dice())
	l.post()
	check.call(f.write(l.to_dict()), "written")
	var back: Life = Life.from_dict(f.read())
	var plain: Callable = func(x: Life) -> String: return JSON.stringify(JSON.parse_string(JSON.stringify(x.to_dict())), "", true)
	check.call(plain.call(back) == plain.call(l), "everything comes back as it was")
	check.call(Talk.chat(back, "heron", {"hour": 12.0, "rain": 0.0, "wind": 0.0}, _dice(5)) != "", "and one can go on with it")
	# yesterday's village stays beside it, and helps when the newest file is broken
	DirAccess.copy_absolute(where.path_join("village.json"), where.path_join("day-2001-01-01.json"))
	for text: String in ["", "{ \"version\": 1, \"vill", "[]", "{\"version\": 1}"]:
		var w: FileAccess = FileAccess.open(where.path_join("village.json"), FileAccess.WRITE)
		w.store_string(text)
		w.close()
		check.call(f.read().get("me", {}).get("name") == "Zoë" and f.told == "older", "a broken file is not the end: '%s'" % text)
	DirAccess.remove_absolute(where.path_join("day-2001-01-01.json"))
	check.call(f.read().is_empty() and f.told == "broken", "and if nothing is left we say so")
	for i: int in 9:
		DirAccess.copy_absolute(where.path_join("village.json"), where.path_join("day-2001-01-0%d.json" % (i + 1)))
	f.write(l.to_dict())
	check.call(f._days().size() <= SaveFile.KEEP, "five days are kept: %d" % f._days().size())
	f.begin_anew()
	check.call(not FileAccess.file_exists(where.path_join("village.json")) and Array(DirAccess.get_files_at(where)).any(func(n: String) -> bool: return n.begins_with("before-")), "a new village puts the old one aside")
	for n: String in DirAccess.get_files_at(where):
		DirAccess.remove_absolute(where.path_join(n))
	DirAccess.remove_absolute(where)


func _fishing() -> void:
	var how: Array[String] = []
	for go: int in 60:
		var f: Fishing = Fishing.new(_dice(go), go % 2 == 0)
		f.ended.connect(func(h: String) -> void: how.append(h))
		f.tick(1.0)
		check.call(f.state == "wait", "the float lies on the water")
		if go % 4 == 0:
			f.pull()
			check.call(how[-1] == "home", "nobody was there")
			continue
		f.curious("lantern_carp")
		var time: float = 0.0
		while f.state == "wait" and time < 30.0:
			if go % 4 == 1 and time > 0.3:
				f.pull()
				break
			f.tick(0.05)
			time += 0.05
		if go % 4 == 1:
			check.call(how[-1] == "early", "pulled too soon")
		elif go % 4 == 2:
			check.call(f.state == "bite" and time < 12.0, "it bites after a while: %f" % time)
			f.tick(f.window * 0.9)
			f.pull()
			check.call(how[-1] == "got", "caught")
		else:
			f.tick(f.window + 0.01)
			check.call(how[-1] == "late", "and gone")


func _creatures() -> void:
	for h: int in 24:
		for rain: float in [0.0, 1.0]:
			check.call(not DayThings.about("water", "pond", h, rain, "06-01").is_empty(), "somebody swims in the pond at %d" % h)
	for h: int in range(16, 23):
		check.call(["fire", "tree", "flower", "water"].any(func(k: String) -> bool: return not DayThings.about("air", k, h, 0.0, "06-01").is_empty()), "somebody flies at %d" % h)
	for r: Dictionary in Shelf.rows("items").filter(func(q: Dictionary) -> bool: return q["kind"] in ["water", "air"]):
		var hours: int = 0
		for h: int in 24:
			for rain: float in [0.0, 1.0]:
				for home: String in (r["where"] if r["kind"] == "water" else [r["home"]]):
					hours += int(DayThings.about(r["kind"], home, h, rain, (r["days"] as Array)[0] if r.has("days") else "06-01").has(r))
		check.call(hours > 2, "%s can be met: %d" % [r["name"], hours])


func _talk() -> void:
	for id: String in Cast.all():
		var l: Life = _life()
		l.tools = ["rod", "net", "spade"]
		l.day = 1
		var said: Array[String] = []
		var dice: RandomNumberGenerator = _dice()
		while true:
			var s: String = Talk.chat(l, id, {"hour": 12.0, "rain": 0.0, "wind": 0.0}, dice)
			if s == "":
				break
			said.append(s)
		check.call(said.size() == Talk.CHATS_A_DAY, "%s talks %d times a day" % [id, said.size()])
		for day: int in range(2, 200):              # until every line of this hour was heard
			l.day = day
			var s: String = Talk.chat(l, id, {"hour": 12.0, "rain": 0.0, "wind": 0.0}, dice)
			if s in said:
				break
			said.append(s)
		check.call(said.size() >= (10 if id == "ember" else 14), "%s repeats nothing for %d lines" % [id, said.size()])
	# half a year of one chat a day
	var l: Life = _life()
	var told: int = 0
	for day: int in range(1, 180):
		l.day = day
		Talk.chat(l, "heron", {"hour": 9.0, "rain": 0.0, "wind": 0.0}, _dice(day))
		told += int(not Talk.story(l, "heron").is_empty())
	check.call(l.level("heron") == 5 and told == (Cast.one("heron")["story"] as Array).size(), "a friendship of half a year: step %d, %d parts of her story" % [l.level("heron"), told])


func _favours_and_gifts() -> void:
	for id: String in Cast.all():
		var l: Life = _life()
		var seen: Dictionary = {}
		for day: int in range(1, 16):
			l.day = day
			var f: Dictionary = Talk.favour(l, id)
			check.call(not f.is_empty(), "%s would like something" % id)
			seen[f["id"]] = true
			check.call(not Talk.can_finish(l, id), "nothing promised yet")
			Talk.promise(l, id, f)
			for i: int in int(f["n"]):
				check.call(Talk.can_finish(l, id) == (l.pockets.count(f["want"]) >= int(f["n"])), "not before it is enough")
				l.pockets.put(f["want"])
			check.call(Talk.can_finish(l, id), "now it is enough")
			Talk.finish(l, id)
			check.call(l.pockets.count(f["back"]) >= 1 and Talk.favour(l, id).is_empty(), "something back, and no more today")
		check.call(seen.size() == (Cast.one(id)["favours"] as Array).size(), "%s asks for everything once in a while" % id)
	var l: Life = _life()
	l.pockets.put("probe_screw")
	check.call(Talk.taste("heron", "probe_screw") == "love" and Talk.taste("oswin", "probe_screw") == "dislike", "tastes differ")
	check.call(Talk.give(l, "heron", "probe_screw", _dice()) != "" and l.pockets.slots.is_empty() and not Talk.may_give(l, "heron"), "one gift a day")
	check.call(l.person("heron")["warmth"] == 4.0, "and it warms")


func _letters() -> void:
	var l: Life = _life(0, 8.0)
	l.tent = {"x": 1.0, "z": 1.0, "turn": 0.0}
	var games: Array = []
	for day: int in 12:
		l.clock.now = _at(day, 8.0)
		check.call(l.morning(), "a new morning")
		check.call(not l.morning(), "only once")
		var u: Dictionary = l.unread()
		check.call(not u.is_empty() and u["game"] not in games, "a new letter on day %d" % day)
		games.append(u["game"])
		u["read"] = true
	l.clock.now = _at(3, 8.0)
	check.call(l.morning() and l.unread().is_empty(), "a clock turned back brings no letters")
	for day: int in range(20, 40):
		l.clock.now = _at(day, 8.0)
		l.morning()
	check.call(l.letters.filter(func(q: Dictionary) -> bool: return not q["read"]).size() == 7, "the box holds seven letters")


## every text that the code asks for is there
func _words() -> void:
	var find: RegEx = RegEx.create_from_string("Words\\.(?:t|pages)\\(\"([a-z_.0-9]+)\"[,)]|_say\\(\"[a-z]+\", \"([a-z_.0-9]+)\"[,)]|tell_of\\.bind\\(\"([a-z]+)\"\\)")
	var n: int = 0
	for folder: String in ["game", "ui", "wilds", "people", "world"]:
		for f: String in DirAccess.get_files_at("res://" + folder):
			if not f.ends_with(".gd"):
				continue
			for m: RegExMatch in find.search_all(FileAccess.get_file_as_string("res://%s/%s" % [folder, f])):
				var key: String = m.get_string(1) + m.get_string(2) + m.get_string(3)
				check.call(Words.table().has(key), "words for %s in %s" % [key, f])
				n += 1
	check.call(n > 90, "%d texts are asked for" % n)
	for id: String in Cast.all():
		check.call(Words.table().has("knock." + id) or id == "ember", "a knock at " + id)
	for k: String in ["cozy"]:
		check.call(Shelf.has("genres", k), k)
	for g: Dictionary in Shelf.rows("games"):
		check.call(ResourceLoader.exists("res://art/covers/%s.png" % g["id"]), "a cover for " + (g["id"] as String))
		for q: String in (g["length"] as Array) + (g["company"] as Array):
			check.call(Words.table().has("tag." + q), "words for tag." + q)


func _neighbour_files() -> void:
	for r: Dictionary in Shelf.rows("items"):
		check.call(ResourceLoader.exists(Art.MODELS % r["id"]) and ResourceLoader.exists("res://art/icons/%s.png" % r["id"]), "%s has a model and a picture" % r["id"])
	for id: String in Cast.all():
		var q: Dictionary = Cast.one(id)
		check.call(ResourceLoader.exists("res://audio/hum_%s.wav" % q["hum"]), "%s can hum" % id)
		for i: String in (q["loves"] as Array) + (q["likes"] as Array) + (q["dislikes"] as Array):
			check.call(Shelf.has("items", i), "%s has an opinion on %s" % [id, i])
		for f: Dictionary in q["favours"]:
			check.call(Shelf.has("items", f["want"]) and Shelf.has("items", f["back"]), "%s: favour %s" % [id, f["id"]])
		for o: String in q["offer"]:
			check.call(o.contains("{game}"), "%s names the game" % id)
		for part: String in ["dawn", "morning", "midday", "afternoon", "evening", "night"]:
			check.call(not (q["hello"][part] as Array).is_empty(), "%s says hello at %s" % [id, part])
		for table: String in ["day", "rain"]:
			for row: Array in q[table]:
				check.call(row[1] == "home" or World.SPOTS.has(row[1]) or World.SPOTS.has("%s_%s" % [row[1], id]), "%s knows the way to %s" % [id, row[1]])
		var all: Array = []
		for pool: String in q["chat"]:
			all += q["chat"][pool]
		for line: String in all:
			check.call(all.count(line) == 1 and line.length() < 190, "%s: '%s'" % [id, line])
	for r: Dictionary in Cast.overheard():
		check.call(r["when"] in ["any", "evening", "rain", "morning", "midday", "afternoon", "night"], "overheard " + (r["id"] as String))


## the real place: can everybody get where they want to go, and what lies about be reached
func on_land(w: World) -> void:
	var fits: int = 0
	var best: Array[Vector2] = []
	for i: int in range(6, 44):
		for k: int in range(6, 42):
			if [0.0, PI * 0.5, PI, -PI * 0.5].any(func(a: float) -> bool: return w.tent_fits(Vector2(i, k), a)):
				fits += 1
				best.append(Vector2(i, k))
	check.call(fits >= 90, "many places for a tent: %d" % fits)
	w.bring_home("heron")
	w.bring_home("oswin")
	w.put_tent(best[fits / 2], 0.0)
	for id: String in Cast.all():
		var q: Dictionary = Cast.one(id)
		var from: Vector2 = Vector2(q["home"][0], q["home"][1])
		for table: String in ["day", "rain"]:
			for row: Array in q[table]:
				var to: Vector2 = from if row[1] == "home" else World.SPOTS[row[1] if World.SPOTS.has(row[1]) else "%s_%s" % [row[1], id]][0]
				check.call(w.paths.can_reach(from, to), "%s gets to %s" % [id, row[1]])
	for day: int in 12:
		var all: Array[Dictionary] = DayThings.list(w.paths, w.trees, 40 + day, day, [])
		check.call(all.size() >= 33, "enough lies about on day %d: %d" % [day, all.size()])
		check.call(JSON.stringify(all) == JSON.stringify(DayThings.list(w.paths, w.trees, 40 + day, day, [])), "and the same when we come back")
		for one: Dictionary in all:
			check.call(w.paths.can_reach(Vector2(19.6, 30.6), one["at"]) and w.map.shore_at((one["at"] as Vector2).x, (one["at"] as Vector2).y) == 0.0, "%s can be picked up" % one["key"])
	check.call(DayThings.list(w.paths, w.trees, 1, 3, ["branch0"]).size() == DayThings.list(w.paths, w.trees, 1, 3, []).size() - 1, "what was taken stays away")
