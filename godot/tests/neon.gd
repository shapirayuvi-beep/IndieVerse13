class_name NeonTest
extends RefCounted
## Checks of the neon stage that need no picture:  run.gd -- neon

var check: Callable
var tree: SceneTree


func _init(t: SceneTree, c: Callable) -> void:
	tree = t
	check = c


## part: nothing for everything; one, two, three: a third of it, to run them side by side
func run(part: PackedStringArray = []) -> void:
	for k: String in PARTS:
		if Array(PARTS.keys()).any(func(q: String) -> bool: return q in part) and k not in part:
			continue
		for f: Callable in PARTS[k].map(func(n: String) -> Callable: return Callable(self, n)):
			var t: int = Time.get_ticks_msec()
			f.call()
			if "time" in part:
				print("  %s: %d ms" % [f.get_method(), Time.get_ticks_msec() - t])
	Cast.use(Cast.HEARTH)
	Words.use("")


const PARTS: Dictionary[String, Array] = {
	"one": ["_hours", "_ground", "_looks", "_skies", "_seasons", "_feasts", "_a_life", "_files"],
	"two": ["_a_year", "_the_sky", "_a_moment", "_celebrating", "_own_games", "_a_fifth", "_make_way", "_a_day", "_all_open", "_finds", "_the_cat", "_the_air"],
	"three": ["_the_shops", "_the_house", "_hops"],
}


func _hours() -> void:
	check.call(NeonDay.NAMES.size() == 8, "eight lights have a name")
	var a: NeonDay.Look = NeonDay.at(0.0)
	var b: NeonDay.Look = NeonDay.at(24.0)
	check.call(a.top == b.top and a.power == b.power and a.neon == b.neon, "midnight is midnight")
	check.call(NeonDay.at(22.0).neon == 1.0 and NeonDay.at(12.0).neon > 0.45 and NeonDay.at(12.0).neon < 0.7, "signs burn at night and are pale at noon")
	check.call(NeonDay.at(18.6).neon < 0.56 and NeonDay.at(19.4).neon == 1.0, "signs wake between twenty to seven and twenty past")
	check.call(NeonDay.at(22.0).fall_much == 0.0 and NeonDay.at(22.0).ambient_power == 0.42, "the night is the night of the sample")
	var worst: float = 0.0
	var dark: float = 1.0
	for i: int in 1440:
		var p: NeonDay.Look = NeonDay.at(i / 60.0)
		var q: NeonDay.Look = NeonDay.at((i + 1) / 60.0)
		for d: float in [p.power - q.power, p.ambient_power - q.ambient_power, p.neon - q.neon, p.windows - q.windows, p.fall_much - q.fall_much, p.top.r - q.top.r, p.top.g - q.top.g, p.top.b - q.top.b, p.low.r - q.low.r, p.low.g - q.low.g, p.low.b - q.low.b, p.fog.r - q.fog.r, p.sun.g - q.sun.g]:
			worst = maxf(worst, absf(d))
		dark = minf(dark, p.ambient_power)
	check.call(worst < 0.02, "no light jumps from one minute to the next: %f" % worst)
	check.call(dark > 0.35, "it is never too dark for a face: %f" % dark)


## the street, the quay and the house as ground
func _ground() -> void:
	var m: NeonMap = NeonMap.new()
	var ways: Paths = Paths.new(m)
	for t: Array in [["the core", Vector2(0, -13.6)], ["the noodles", Vector2(-3.2, 1.3)], ["the far end", Vector2(0, 10.5)], ["the quay", Vector2(0, -27.4)], ["behind the bench", Vector2(5.6, -24.9)], ["the left of the quay", Vector2(-4, -27)], ["the bus", Vector2(-4.2, -12.4)]]:
		check.call(ways.can_reach(NeonMap.DOOR, t[1]), "from the door one gets to " + t[0])
	check.call(not ways.can_reach(NeonMap.DOOR, NeonMap.DOOR_IN), "into the house only by the door")
	for id: String in NeonMap.AT_HOME:
		if not NeonMap.AT_HOME[id][4]:
			check.call(ways.can_reach(NeonMap.DOOR_IN, NeonMap.AT_HOME[id][0]), "in the house one gets to " + id)
	check.call(ways.can_reach(NeonMap.DOOR_IN, NeonMap.STAIRS), "and to the stairs")
	for i: int in NeonShops.MACHINES:
		check.call(ways.can_reach(NeonWorld.START, NeonShops.machine(i)), "to machine %d" % i)
	for i: int in NeonShops.DRINKS.size():
		check.call(ways.can_reach(NeonWorld.START, NeonShops.glass(i)), "to the %s drink" % NeonShops.DRINKS[i])
	for id: String in NeonWorld.SPOTS:
		var seat: bool = NeonWorld.SPOTS[id].size() > 2
		check.call(seat or ways.is_open(NeonWorld.SPOTS[id][0], 0.16), "nothing stands at " + id)
	for p: Vector2 in [NeonShops.STAND, Vector2(7.4, -9.5), Vector2(6.5, -5.35), Vector2(-5.85, -9.1), Vector2(-6.05, 5.85), Vector2(-7.0, 10.15), Vector2(-8.8, -7.1)]:
		check.call(ways.can_reach(NeonWorld.START, p), "in the shops one gets to %s" % p)
	m.up = true
	var above: Paths = Paths.new(m)
	check.call(above.can_reach(NeonMap.STAIRS_UP, NeonMap.AT_HOME["bed"][0]), "up there one gets to the bed")
	check.call(not m.ground(Vector2(11.0, -18.0), 0.3), "and does not fall down")
	m.up = false
	var wet: int = 0
	for i: int in 60:
		for k: int in 60:
			var p: Vector2 = NeonMap.WATER.position + NeonMap.WATER.size * Vector2(i + 0.5, k + 0.5) / 60.0
			wet += int(m.can_go(p + Vector2(0.0, 0.1), p, 0.3))
	check.call(wet == 0, "nobody walks on water: %d" % wet)
	for x: float in [-6.0, -2.6, 0.0, 3.0, 6.0]:
		check.call(m.cell(x, -27.6 - 3.0) == "~" and m.shore_at(x, -27.6 - 3.0) > 0.4, "a line from the quay lands in water")
		var fish: Vector2 = Swimmer.wet_near(m, Vector2(x, -30.6), 6.0)
		check.call(m.cell(fish.x, fish.y) == "~", "and there is room for a fish")
	check.call(NeonMap.WATER.encloses(NeonMap.BOAT), "the house boat has room")


## the eye never stands in a house
func _looks() -> void:
	var m: NeonMap = NeonMap.new()
	var eye: NeonEye = NeonEye.new()
	tree.root.add_child(eye)
	var bad: int = 0
	var all: int = 0
	for i: int in range(-8, 9, 2):
		for k: int in range(-28, 11, 2):
			var p: Vector2 = Vector2(i, k)
			if NeonMap.shop_at(p) != "" or not m.ground(p, 0.3) or m.walls.any(func(w: Rect2) -> bool: return w.grow(0.3).has_point(p)):
				continue
			for t: int in 12:
				for l: int in 3:
					eye.turn = t
					eye.level = l
					eye.jump(Vector3(p.x, m.floor_at(p.x, p.y), p.y))
					var c: Vector3 = eye.at()
					all += 1
					var out: bool = c.y < 12.0 and c.z < 12.0 and (absf(c.x) > (8.8 if c.z < -10.8 else 4.45) or c.y < m.floor_at(c.x, c.z))
					bad += int(out)
					if out and bad < 6:
						print("  from ", p, " turn ", t, " level ", l, ": ", c)
	check.call(all > 2000 and bad == 0, "the eye stands in no wall and under no floor: %d of %d" % [bad, all])
	eye.queue_free()


## the weather of the city comes as often as its table says
func _skies() -> void:
	var sum: int = 0
	var many: Dictionary = {}
	var all: Dictionary = Season.WEATHER[0]
	Words.use("res://data/neon/text")
	for t: Dictionary in Season.WEATHER:
		sum = 0
		for k: String in t:
			sum += int(t[k][3])
			check.call(Words.table().has("sky." + k), "the weather %s has a name" % k)
		check.call(sum == 100, "the weather of a season is whole: %d" % sum)
	for i: int in 4000:
		var k: String = Weather.kind(7, i, all)
		many[k] = int(many.get(k, 0)) + 1
	check.call(sum == 100 and all.keys().all(func(k: String) -> bool: return absf(many[k] / 40.0 - float(all[k][3])) < 2.5), "weather as often as it should be: %s" % [many])
	var c: Clock = Clock.new()
	var worst: float = 0.0
	var last: float = -1.0
	var most: float = 0.0
	for i: int in 6 * 24 * 60:
		c.now = func() -> float: return 20000.0 * 86400.0 + i * 60.0
		var f: float = Weather.fog(7, c, Season.WEATHER[3])
		worst = maxf(worst, 0.0 if last < 0.0 else absf(f - last))
		most = maxf(most, f)
		last = f
	check.call(worst < 0.1 and Weather.fog(7, c) == 0.0, "fog comes slowly, and only here: %f" % worst)


## the whole game on this stage: begin, save, open, a night that passes while we talk. Never near the village
func _at(date: String, hour: int = 12) -> float:
	return float(Time.get_unix_time_from_datetime_string("%sT%02d:00:00" % [date, hour]))


func _seasons() -> void:
	for t: Array in [["2027-04-01", "spring"], ["2027-07-15", "summer"], ["2027-10-02", "autumn"], ["2027-01-02", "winter"], ["2027-12-31", "winter"]]:
		var w: Array[float] = Season.weights(_at(t[0]))
		check.call(Season.name_of(w) == t[1] and w.max() > 0.99, "%s is %s: %s" % [t[0], t[1], w])
		check.call(Season.name_of(Season.weights(_at(t[0]), true)) == Season.NAMES[(Season.NAMES.find(t[1]) + 2) % 4], "and the other half of the world has the opposite")
		check.call(Season.name_of(Season.weights(_at(t[0]), false, "autumn")) == "autumn", "whoever has chosen stays there")
	var was: Array[float] = Season.weights(_at("2027-01-01", 0))
	var worst: float = 0.0
	for h: int in range(3, 366 * 24, 3):
		var w: Array[float] = Season.weights(_at("2027-01-01", 0) + h * 3600.0)
		for i: int in 4:
			worst = maxf(worst, absf(w[i] - was[i]))
		worst = maxf(worst, absf(w[0] + w[1] + w[2] + w[3] - 1.0))
		was = w
	check.call(worst < 0.03, "one season flows into the next: %f" % worst)
	var back: int = 0
	for i: int in range(1, 241):
		for d: float in [-1.1, 1.1]:
			back += int(Season.light_hour(i / 10.0, d) < Season.light_hour((i - 1) / 10.0, d))
	check.call(back == 0 and absf(Season.light_hour(24.0, 1.1) - 24.0) < 0.01 and Season.light_hour(18.0, 1.1) > 18.9 and Season.light_hour(6.5, 1.1) < 5.6 and Season.light_hour(0.0, 1.1) == 0.0, "in winter it is dark sooner, and no hour runs backwards: %d" % back)


func _feasts() -> void:
	var days: Dictionary = {}
	for i: int in 365:
		var d: int = floori(_at("2027-01-01") / 86400.0) + i
		var id: String = Feasts.of_day(d)
		if id != "":
			days[id] = (days.get(id, []) as Array) + [d]
	check.call(days.size() == Feasts.rows().size() and days.values().all(func(a: Array) -> bool: return a.size() == 2 and a[1] == a[0] + 1), "every festival comes once in a year, for two days: %s" % [days])
	check.call(Feasts.of_day(floori(_at("2027-01-02") / 86400.0)) == "table" and Feasts.of_day(floori(_at("2027-01-01") / 86400.0)) == "", "the long table stands on the first Saturday of January")
	var l: Life = _life()
	l.day = floori(_at("2027-06-15") / 86400.0)
	check.call(Feasts.today(l) == "", "nothing in the middle of June")
	Feasts.choose(l, "letters")
	check.call(Feasts.today(l) == "letters", "but one celebrates whenever one likes")
	l.day += 1
	check.call(Feasts.today(l) == "", "and the next day it is over")
	l.me["kind"] = "rabbit"
	var who: Dictionary = {}
	for i: int in Feasts.one("letters")["letters"].size():
		l.day += 1
		var three: PackedStringArray = Feasts.three(l)
		who[Feasts.letter(l)["from"]] = true
		check.call(three.size() == 3 and Feasts.letter(l)["from"] in three and three[0] != three[1] and three[1] != three[2], "three to guess from: %s" % three)
	check.call(who.size() == Feasts.one("letters")["letters"].size() and l.me["kind"] == "rabbit", "everybody writes before anybody writes twice, and we stay who we are")
	Cast.use("res://data/neon/neighbours")
	for id: String in Cast.all():
		check.call(Feasts.one("table")["dishes"].has(id) and Feasts.one("letters")["letters"].has(id), id + " has a dish and a letter")
		var q: Dictionary = Cast.one(id)
		check.call((q.get("moment", []) as Array).size() == 4 and ["spring", "summer", "autumn", "winter", "feast_table", "feast_letters", "feast_swap"].all(func(k: String) -> bool: return (q["chat"] as Dictionary).has(k)), id + " has something to say about every season and festival")
	var pieces: Array = (JSON.parse_string(FileAccess.get_file_as_string("res://data/neon/furniture.json"))["rows"] as Array).map(func(r: Dictionary) -> String: return r["id"])
	for id: String in Feasts.one("swap")["boxes"]:
		check.call(id in Cast.all() and Feasts.one("swap")["boxes"][id][0] in pieces, id + " gives a piece away")


## a year of mornings: nothing comes back too soon, nobody is asked twice, and it can be saved in between
func _a_year() -> void:
	Cast.use("res://data/neon/neighbours")
	var l: Life = _life()
	var places: Array = []
	var hosts: Array = []
	var lines: Dictionary = {}
	var asked: Dictionary = {}
	var early: int = 0
	var twice: int = 0
	var again: int = 0
	var start: int = floori(_at("2027-01-02") / 86400.0)
	for i: int in 365:
		l.day = start + i
		l.finder.today = l.day
		var m: Dictionary = Moments.today(l)
		again += int(Moments.today(l) != m)
		early += int(m["place"] in places.slice(-Moments.PLACES))
		twice += int(not hosts.is_empty() and hosts[-1] == m["host"])
		var line: String = "%s:%d" % [m["host"], m["line"]]
		early += int(lines.has(line) and i - int(lines[line]) < 14)
		lines[line] = i
		again += int(m["ask"] and asked.has(m["game"]))
		if i % 5 != 3:                       # some days we are not there
			if m["ask"] and i % 7 != 5:
				asked[m["game"]] = true
				l.finder.answer(m["game"], "wish" if i % 2 == 0 else "no")
			Moments.lived(l, m, 0, "", "")
		places.append(m["place"])
		hosts.append(m["host"])
		if i % 60 == 30:
			l = Life.from_dict(JSON.parse_string(JSON.stringify(l.to_dict())))
			again += int(Moments.today(l)["place"] != m["place"])
	check.call(early == 0 and twice == 0 and again == 0, "no place within %d days, no line within 14, nobody two days in a row, no game asked about twice: %d, %d, %d" % [Moments.PLACES, early, twice, again])
	check.call(asked.size() >= 20, "and nearly every game had its day: %d" % asked.size())
	check.call(Moments.book(l)["wait"].size() <= Moments.WAIT and Moments.book(l)["cards"].size() + Moments.book(l)["wait"].size() >= 364, "none was lost")
	var many: Dictionary = {}
	for h: String in hosts:
		many[h] = int(many.get(h, 0)) + 1
	check.call(many.size() == Cast.all().size() and many.values().min() >= 12, "everybody has their turn: %s" % many)


## every answer is a star, and when one is put out nobody remembers it
func _the_sky() -> void:
	var f: Finder = _life().finder
	var id: String = f.catalog.games.keys()[0]
	var g: String = f.catalog.games[id]["genre"]
	var was: float = f.memory["taste"].get(g, 0.0)
	f.today = 77
	f.answer(id, "wish")
	f.answer(id, "no")
	check.call(f.stars()[id]["how"] == "no" and int(f.stars()[id]["day"]) == 77 and f.stars().size() == 1, "the last answer counts, one star for each game")
	f.put_out(id)
	check.call(absf(float(f.memory["taste"].get(g, 0.0)) - was) < 0.001 and f.stars().is_empty() and id not in f.memory["wish"] and id not in f.memory["passed"], "put out, and nothing of it is left")
	for i: int in 60:                          # up to the edge, where the taste goes no further
		f.answer(f.catalog.games.keys()[i % 12], "wish" if i % 5 else "no")
	for s: String in f.stars():
		f.put_out(s)
	check.call(f.memory["taste"].values().all(func(v: float) -> bool: return absf(v) < 0.001), "a whole sky put out is no taste at all: %s" % [f.memory["taste"]])


func _a_life() -> void:
	var village: String = "user://test_village"
	DirAccess.make_dir_recursive_absolute(village)
	var f: FileAccess = FileAccess.open(village.path_join("village.json"), FileAccess.WRITE)
	f.store_string("{\"this\": \"is not ours\"}")
	f.close()
	var before: PackedByteArray = FileAccess.get_file_as_bytes(village.path_join("village.json"))
	var g: Game = (load("res://neon/neon.tscn") as PackedScene).instantiate()
	g.alone = "user://test_neon_%d" % OS.get_process_id()
	tree.root.add_child(g)
	check.call(g.world is NeonWorld and g.world.folder() == "user://neon" and g.world.cast() == "res://data/neon/neighbours", "the city is a place, with its own save and its own neighbours")
	var l: Life = g.world.new_life()
	check.call(g.world.paths.is_open(l.at, Traveller.WIDE), "a new life begins on the ground")
	l.me["name"] = "Zoë"
	l.step = "over"
	l.clock.story = -1.0
	l.tent = {"x": 0.0, "z": 0.0, "turn": 0.0, "light": 2}
	var now: Array[float] = [20000.0 * 86400.0 + 12.0 * 3600.0]
	l.clock.now = func() -> float: return now[0]
	g.begin(l)
	check.call(not l.settings["high"] and not NeonLevel.high, "the first start is with the low level")
	l.pockets.put("stone")
	l.pockets.put("stone")
	g.save()
	var plain: Callable = func(d: Dictionary) -> String: return JSON.stringify(JSON.parse_string(JSON.stringify(d)), "", true)
	var once: Dictionary = g.file.read()
	check.call(plain.call(Life.from_dict(once).to_dict()) == plain.call(l.to_dict()), "a life comes back as it was")
	# in the window seat, and on the loft: nobody may wake up inside the furniture
	var w: NeonWorld = g.world as NeonWorld
	for id: String in ["window", "bed"]:
		w.who.map = w.loft if id == "bed" else w.map
		var h: Array = NeonMap.AT_HOME[id]
		g.sit(h[1], h[2], h[3], h[0])
		g.save()
		check.call(Vector2(g.file.read()["at"][0], g.file.read()["at"][1]) == h[0], "saved beside the %s, not in it" % id)
	w.who.rise()
	check.call(w.come(Vector2(9.0, 33.6)) == NeonWorld.START, "who comes from nowhere stands at the beginning")
	# five in the morning comes while we talk
	var days: int = l.days
	var day: int = l.day
	now[0] = 20001.0 * 86400.0 + Clock.NEW_DAY * 3600.0 - 10.0
	g._pass_time(0.1)
	check.call(l.day == day, "ten seconds before five it is still the old day")
	g.busy += 1
	now[0] += 20.0
	for i: int in 5:
		g._pass_time(0.1)
	check.call(l.day == day and l.days == days, "a talk keeps the day")
	g.busy -= 1
	g._pass_time(0.1)
	check.call(l.day == day + 1 and l.days == days + 1 and l.pockets.count("stone") == 2, "then it is morning, and the pockets are as they were")
	now[0] += 20.0
	g._pass_time(0.1)
	check.call(l.days == days + 1, "and only once")
	g.save()
	check.call(FileAccess.get_file_as_bytes(village.path_join("village.json")) == before, "the village on the meadow was not touched")
	for n: String in (DirAccess.get_files_at(g.alone) if DirAccess.dir_exists_absolute(g.alone) else PackedStringArray()):
		DirAccess.remove_absolute(g.alone.path_join(n))
	DirAccess.remove_absolute(g.alone)
	DirAccess.remove_absolute(village.path_join("village.json"))
	g.free()
	Words.use("")
	_words()


## every text that this stage asks for is there
func _words() -> void:
	Words.use("res://data/neon/text")
	var find: RegEx = RegEx.create_from_string("\"((?:act|rest|evening|menu|note|title)\\.[a-z_.0-9]+)\"")
	var n: int = 0
	for f: String in DirAccess.get_files_at("res://neon"):
		if f.ends_with(".gd"):
			for m: RegExMatch in find.search_all(FileAccess.get_file_as_string("res://neon/" + f)):
				if not m.get_string(1).ends_with("."):
					check.call(Words.table().has(m.get_string(1)), "words for %s in %s" % [m.get_string(1), f])
					n += 1
	for id: String in NeonMap.AT_HOME:
		check.call(Words.table().has("act." + id.get_slice("_", 0)), "words for " + id)
	check.call(n > 5, "%d texts are asked for" % n)
	Words.use("")


const HERE: String = "res://data/neon/neighbours"
const ALL: Array = ["astra", "bix", "clover", "crease", "crumb", "ember", "heron", "inkling", "juniper", "oswin", "pane", "pixel", "tock"]
const FROM: Dictionary = {"pixel": "rookruin", "heron": "saltwind", "oswin": "moths", "ember": "snowdrop", "bix": "hopcomet", "juniper": "teacup", "tock": "clockgarden", "clover": "rabbit", "crease": "foldlight", "crumb": "ring9", "astra": "tangram", "pane": "mirrorlane", "inkling": "paperskies"}


## who lives here: the files alone
func _files() -> void:
	var wrong: PackedStringArray = DataCheck.neighbours(HERE, NeonWorld.SPOTS, true)
	check.call(wrong.is_empty(), "all files are whole: " + "; ".join(wrong.slice(0, 6)))
	Cast.use(Cast.HEARTH)
	var much: int = DataCheck.lines(Cast.one("heron")).size()
	Cast.use(HERE)
	check.call(Cast.all() == PackedStringArray(ALL), "thirteen live here: %s" % [Cast.all()])
	var no: RegEx = RegEx.create_from_string("(?i)\\b(meadow|forest|sea|tent|ship|campfire)s?\\b")
	for id: String in Cast.all():
		var all: PackedStringArray = DataCheck.lines(Cast.one(id))
		check.call(all.size() >= 45, "%s has enough to say: %d" % [id, all.size()])
		if id in ["heron", "oswin"]:
			check.call(all.size() >= much, "%s has %d lines, on the meadow Heron has %d" % [id, all.size(), much])
		for s: String in all:
			var m: RegExMatch = no.search(s)
			check.call(m == null, "nothing of the meadow in: " + s)
	var p: Dictionary = Cast.one("pixel")
	check.call(DataCheck.lines(p).size() >= 60 and p["favours"].size() == 2 and p["loves"].size() == 3 and p["dislikes"].size() == 1, "Sir Pixel is a whole person: %d lines" % DataCheck.lines(p).size())


func _life(hour: float = 12.0) -> Life:
	var l: Life = Life.new()
	l.step = "over"
	l.clock.story = -1.0
	l.clock.now = func() -> float: return 20000.0 * 86400.0 + hour * 3600.0
	return l


func _dice(n: int) -> RandomNumberGenerator:
	var d: RandomNumberGenerator = RandomNumberGenerator.new()
	d.seed = n
	return d


## every place of a moment: both stand somewhere, and one can get up again
func _a_moment() -> void:
	var g: Game = _game(15.0)
	var city: NeonWorld = g.world
	for id: String in Moments.rows():
		var r: Dictionary = Moments.rows()[id]
		var up: bool = int(r["up"]) == 1
		var m: LandMap = city.loft if up else city.map
		var us: Vector2 = Vector2(r["us"][0], r["us"][1])
		var them: Vector2 = Vector2(r["them"][0], r["them"][1])
		check.call(us.distance_to(them) > 0.6, "%s: not in each other" % id)
		check.call(m.ground(us, 0.05) and m.ground(them, 0.05), "%s: on the ground" % id)
		var b: Vector2 = NeonMoment._beside(us, m, null if up else city.paths)
		check.call(m.step(b, Vector2(0.06, 0.0), Traveller.WIDE) != b or m.step(b, Vector2(-0.06, 0.0), Traveller.WIDE) != b, "%s: one gets away again from %s" % [id, b])
		if not up:
			check.call(b != us and NeonMoment.DOORS.any(func(d: Vector2) -> bool: return city.paths.can_reach(d, b)), "%s: and home: %s" % [id, b])
		check.call((r["answers"] as Array).size() == (r["replies"] as Array).size() and (r["answers"] as Array).size() >= 2, "%s: every answer is answered" % id)
		check.call(Words.t("place." + id) != "place." + id, "%s has a name" % id)
	var host: String = city.scene.of_today()["host"]
	check.call(g.company._ways(host).has("show") and g.company.folks.keys().filter(func(q: String) -> bool: return g.company._ways(q).has("show")).size() == 1, "one of them has something to show: " + host)
	for id: String in g.company.folks:
		var n: Neighbour = g.company.folks[id]
		if not n.inside:
			check.call(city.scene._before(n).distance_to(n.at) < 2.6, "the compass finds a place before %s" % id)
	for game: String in g.life.finder.catalog.games:
		check.call(g.company.folks.has(city.scene._who_tells(game)), "somebody tells of " + game)
	_away(g)


## the festivals in the real street: everybody comes, nobody stands in anybody, one can do something, and afterwards the street is as before
func _celebrating() -> void:
	var g: Game = _game(15.0)
	var city: NeonWorld = g.world
	var walls: int = city.map.walls.size()
	var acts: int = city.acts.size()
	for what: String in ["table", "letters", "swap", ""]:
		city.party.celebrate(what)
		if what == "":
			check.call(city.map.walls.size() == walls and city.acts.size() == acts and city.party.where("heron", 15.0).is_empty(), "the street is as it was")
			break
		var at: Dictionary = {}
		for id: String in Cast.all():
			var w: Array = city.where(id, 15.0, false)
			if (w[0] as String).begins_with("feast_"):
				at[id] = NeonWorld.SPOTS["%s_%s" % [w[0], id]][0]
				check.call(city.map.ground(at[id], 0.05), "%s: %s stands on something" % [what, id])
				check.call(not (city.where(id, 23.5, false)[0] as String).begins_with("feast_"), "%s: %s goes home at night" % [what, id])
		check.call(at.size() == {"table": 13, "letters": 7, "swap": 8}[what], "%s: who comes: %d" % [what, at.size()])
		for a: String in at:
			for b: String in at:
				check.call(a >= b or (at[a] as Vector2).distance_to(at[b]) > 0.65, "%s: %s and %s have room" % [what, a, b])
		check.call(city.acts.size() > acts, "%s: one can take part" % what)
		for p: Vector2 in [Vector2(0, 10.5), Vector2(0, -27.4), Vector2(-3.2, 1.3), Vector2(0, -13.6), NeonMap.ARCH_DOOR]:
			check.call(city.paths.can_reach(NeonMap.DOOR, p), "%s: nothing is shut off: %s" % [what, p])
	_away(g)


## each speaks only of the game they come from
func _own_games() -> void:
	Cast.use(HERE)
	var around: Dictionary = {"hour": 12.0, "rain": 0.0, "wind": 0.0}
	var from: Dictionary = FROM
	for id: String in from:
		check.call(Cast.of_game(from[id]) == PackedStringArray([id]), "%s comes from %s" % [id, from[id]])
		for turn: int in 8:
			var l: Life = _life()
			Talk.hello(l, id, around, _dice(turn))
			var o: Dictionary = Talk.game(l, id, _dice(turn))
			check.call(o.get("id") == from[id] and (o["words"] as String).contains("where I come from") and (o["words"] as String).contains(l.finder.catalog.games[from[id]]["title"]), "%s: %s" % [id, o.get("words")])
			for other: String in from:
				check.call(Talk.game(l, other, _dice(turn)).get("id") == from[other], "%s may tell of theirs at once, too" % other)
			check.call(Talk.may_game(l, id), "who said 'later' can ask again whenever they like")
			l.finder.memory["wish" if turn % 2 else "passed"].append(from[id])
			check.call(not Talk.may_game(l, id) and Talk.game(l, id, _dice(turn)).is_empty(), "and after a yes or a no never again")
	var w: Life = _life()
	w.finder.memory["wish"].append("rookruin")
	check.call("game" in Talk._pools(w, "pixel", around) and "game" not in Talk._pools(w, "heron", around), "who comes from a game you wished for tells of it")
	Cast.use(Cast.HEARTH)
	var seen: Dictionary = {}
	for i: int in 30:
		var l: Life = _life()
		l.finder.dice.seed = i
		seen[Talk.game(l, "heron", _dice(i)).get("id", "")] = true
	check.call(seen.size() > 3 and not seen.has(""), "on the meadow they still speak of many games: %d" % seen.size())


## a new person is a file and nothing else
func _a_fifth() -> void:
	var to: String = "user://test_cast_%d" % OS.get_process_id()
	DirAccess.make_dir_recursive_absolute(to)
	for f: String in DirAccess.get_files_at(HERE):
		if f.ends_with(".json"):
			DirAccess.copy_absolute(HERE.path_join(f), to.path_join(f))
	var q: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(HERE + "/pixel.json"))
	q.merge({"id": "guest", "name": "The Guest", "kind": "neon_fox", "game": "lanternfall", "home": [3.9, 7.9], "day": [[6, "bench", "sit"], [12, "stool", "sit"], [20, "home", "in"]], "rain": [[6, "stool", "sit"], [20, "home", "in"]]}, true)
	q["own_game"] = ["One: {game} is where I come from.", "Two: {game} is where I come from.", "Three: {game} is where I come from."]
	if Shelf.one("games", "lanternfall").is_empty():
		q["game"] = Shelf.rows("games").filter(func(g: Dictionary) -> bool: return g["id"] not in FROM.values())[0]["id"]
	var f2: FileAccess = FileAccess.open(to.path_join("guest.json"), FileAccess.WRITE)
	f2.store_string(JSON.stringify(q))
	f2.close()
	var g: Game = _game(9.0, to)
	check.call(g.company.folks.size() == ALL.size() + 1 and g.company.folks["guest"].place == "bench" and g.company.folks["guest"].there(), "one more lives here")
	check.call(g.life.person("guest")["met"] and g.company._ways("guest").has("chat") and Talk.chat(g.life, "guest", g.company.around(), _dice(1)) != "", "and talks")
	g.life.person("guest")["talks"] = 2
	check.call(g.company._ways("guest").has("game") and Talk.game(g.life, "guest", _dice(2)).get("id") == q["game"], "and tells where they come from")
	_away(g)
	for f: String in DirAccess.get_files_at(to):
		DirAccess.remove_absolute(to.path_join(f))
	DirAccess.remove_absolute(to)


## the whole game with everybody in it, without a clock that runs
func _game(hour: float, folder: String = HERE, rain: float = 0.0) -> Game:
	var g: Game = (load("res://neon/neon.tscn") as PackedScene).instantiate()
	g.alone = "user://test_neon_%d" % OS.get_process_id()
	tree.root.add_child(g)
	Cast.use(folder)
	var l: Life = _life(hour)
	l.at = NeonWorld.START
	g.begin(l)
	g.set_process(false)
	g.world.set_process(false)
	g.world.hour = hour
	g.world.sky.x = rain
	g.company.day_begins()
	return g


func _away(g: Game) -> void:
	for n: String in (DirAccess.get_files_at(g.alone) if DirAccess.dir_exists_absolute(g.alone) else PackedStringArray()):
		DirAccess.remove_absolute(g.alone.path_join(n))
	DirAccess.remove_absolute(g.alone)
	g.free()


## somebody stands in the door, at a stool, on the steps: we still get by within two seconds
func _make_way() -> void:
	var g: Game = _game(9.0)
	var w: Traveller = g.world.who
	var n: Neighbour = g.company.folks["oswin"]
	n.held = true
	for t: Array in [["the door of the house", Vector2(7.4, -15.9), Vector2(5.2, -15.9)], ["the way out of a stool", Vector2(-3.25, 1.3), Vector2(-1.6, 1.3)], ["the steps to the water", Vector2(0.0, -24.4), Vector2(0.0, -22.4)], ["down the steps", Vector2(0.0, -24.0), Vector2(0.0, -26.6)]]:
		n.at = t[1].lerp(t[2], 0.45)
		n.stay()
		n._aside = Vector2.INF
		w.busy = ""
		w.at = t[1]
		w.going = Vector2.ZERO
		var left: float = 0.0
		while w.at.distance_to(t[2]) > 0.25 and left < 6.0:
			w.walk((t[2] - w.at).normalized(), false, 0.02)
			n.live(0.02, 9.0, false)
			left += 0.02
		var free: float = (t[1] as Vector2).distance_to(t[2]) / 1.6
		check.call(left < free + 2.0, "past somebody at %s: %.1f s" % [t[0], left])
		check.call(g.world.paths.is_open(n.at, 0.2), "who stands in nothing afterwards")
	# and the eye goes into no bus and no boat
	var eye: NeonEye = g.world.eye as NeonEye
	var inside: int = 0
	for p: Vector2 in [Vector2(-4.0, -14.2), Vector2(-3.8, -11.6), Vector2(-3.2, -27.7), Vector2(-1.0, -27.6), Vector2(-3.5, -13.0)]:
		for t: int in 12:
			eye.turn = t
			eye.jump(g.world.on_land(p, 0.0))
			inside += int(eye.things.any(func(b: AABB) -> bool: return b.has_point(eye.at())))
	var near: float = 9.0
	for id: String in g.company.folks:
		var who: Neighbour = g.company.folks[id]
		who.live(0.02, 12.0, false)
		if NeonMap.shop_at(who.at) != "":                # there the eye looks in from the street
			continue
		for t: int in 12:
			eye.turn = t
			w.at = who.at + Vector2.from_angle(PI * 0.5 - who.facing) * 1.2
			eye.close = Vector3.INF
			eye.jump(g.world.on_land(w.at, 0.0))
			eye.close = g.world.on_land((w.at + who.at) * 0.5, 0.0)
			eye.jump(eye.close)
			near = minf(near, eye.at().distance_to(eye.close))
	eye.close = Vector3.INF
	check.call(near > 3.0, "in a talk the eye finds room for both: %.1f m" % near)
	check.call(eye.things.size() >= 2 and inside == 0, "the eye stands in no bus and in no boat: %d" % inside)
	_away(g)


## the four through a whole day, dry and wet: nobody late, nobody in anything, nobody in anybody
func _a_day() -> void:
	for rain: float in [0.0, 1.0]:
		var g: Game = _game(6.0, HERE, rain)
		g.world.who.at = Vector2(0.0, 10.8)
		var hours: Array[float] = []
		for id: String in Cast.all():
			for r: Array in Cast.one(id)["rain" if rain > 0.0 else "day"]:
				if float(r[0]) not in hours:
					hours.append(float(r[0]))
		hours.sort()
		var late: float = 0.0
		var in_things: Dictionary = {}
		var close: Dictionary = {}
		for h: float in hours:
			g.world.hour = h
			var t: float = 0.0
			for i: int in 6000:
				g.company.live(0.05)
				t += 0.05
				for id: String in g.company.folks:
					var n: Neighbour = g.company.folks[id]
					if not n.there() and not g.world.paths.is_open(n.at, 0.16) and n._way.size() > 1 and n.at.distance_to(n._way[-1]) > 0.9 and t > 1.5:
						in_things["%s at %s to %s" % [id, n.at.snapped(Vector2(0.1, 0.1)), n.place]] = true
				if t > 1.0 and g.company.folks.values().all(func(n: Neighbour) -> bool: return n.there()):
					break
			late = maxf(late, t)
			for i: int in 20:
				g.company.live(0.05)
			var here: Array = g.company.folks.values().filter(func(n: Neighbour) -> bool: return not n.inside)
			for a: Neighbour in here:
				check.call(a.at.distance_to(a.spot()) < 0.05, "%s is at %s at %s" % [a.id, a.place, h])
				for b: Neighbour in here:
					if a.id < b.id and a.at.distance_to(b.at) < 0.75:
						close["%s and %s at %s" % [a.id, b.id, h]] = true
		check.call(late < 600.0, "nobody is late: %.0f s at the most%s" % [late, ", in the rain" if rain > 0.0 else ""])
		check.call(in_things.is_empty(), "nobody walks through things: %s" % [in_things.keys().slice(0, 6)])
		check.call(close.is_empty(), "nobody stands in somebody: %s" % [close.keys()])
		_away(g)


## nothing has to be earned: a new life, and every older one wherever it stopped, has everything and everybody
func _all_open() -> void:
	for step: String in ["new", "land", "tent", "wood", "heron", "oswin", "comet", "dig", "letter", "bed", "over"]:
		var g: Game = (load("res://neon/neon.tscn") as PackedScene).instantiate()
		g.alone = "user://test_neon_%d" % OS.get_process_id()
		tree.root.add_child(g)
		var l: Life = g.world.new_life() if step == "new" else Life.new()
		if step == "new":
			check.call(l.letters.size() == 1 and l.me["name"] == "" and l.days == 0, "a new life: a letter with a game, and no name yet")
		else:
			l.step = step
			l.at = Vector2(1.0, -21.0)
			l.clock.story = -1.0 if step == "over" else 18.0
			l.person("heron")["favour"] = {"id": "x"}
			if step not in ["land", "tent"]:
				l.tent = {"x": NeonMap.DOOR.x, "z": NeonMap.DOOR.y, "turn": 0.0, "light": 3}
		l.me["name"] = "Robin"
		g.begin(l)
		g.set_process(false)
		g.world.set_process(false)
		var city: NeonWorld = g.world as NeonWorld
		var all: Array = g.company.folks.keys()
		all.sort()
		check.call(all == ALL and city.homes.size() == 2, "%s: everybody is here: %s" % [step, all])
		check.call(city.ours and l.step == "over" and l.tools.size() == 3 and city.fire == 1.0 and l.clock.story < 0.0, step + ": a house, the tools, the light, the real hour")
		check.call(int(l.tent["light"]) == (0 if step in ["new", "land", "tent"] else 3), step + ": the chosen light stays")
		check.call(city.indoors() == (step == "new") and (step == "new" or city.who.at.distance_to(Vector2(1.0, -21.0)) < 0.1), "%s: we stand where we should: %s" % [step, city.who.at])
		check.call(g.evening.note() == "" and g.busy == 0, step + ": nobody tells us what to do")
		for id: String in all:
			var ways: PackedStringArray = g.company._ways(id)
			check.call("help" not in ways and "here" not in ways and "game" in ways, "%s: %s wants nothing, and has a game: %s" % [step, id, ways])
		var signs: Array = city.acts.map(func(a: Place.Act) -> String: return a.what.call())
		for k: String in ["act.in", "act.bed", "act.fire", "act.shake"]:
			check.call(Words.t(k) in signs, "%s: %s" % [step, k])
		_away(g)


## a whole year in the city: everything can be found, and everything has a home that is there
func _finds() -> void:
	var g: Game = _game(12.0)
	var city: NeonWorld = g.world as NeonWorld
	var seen: Dictionary = {}
	for d: int in 366:
		var date: String = Time.get_date_string_from_unix_time(1704067200 + d * 86400).substr(5)
		for h: int in 24:
			for rain: float in [0.0, 0.6]:
				for kind: Array in [["water", "canal"], ["air", "fire"], ["air", "tree"], ["air", "flower"], ["air", "water"]]:
					for r: Dictionary in DayThings.about(kind[0], kind[1], h + 0.5, rain, date):
						seen[r["id"]] = seen.get(r["id"], {})
						seen[r["id"]][date] = true
	for d: int in 40:
		g.life.day = d
		for t: Dictionary in city.lies(g.life):
			seen[t["id"]] = seen.get(t["id"], {})
			if t["holds"] != "":
				seen[t["holds"]] = seen.get(t["holds"], {})
				seen[t["holds"]][str(d)] = true
	for r: Dictionary in Shelf.rows("items"):
		if r["kind"] in ["water", "air", "ground"]:
			check.call(seen.has(r["id"]) and NeonPaint.has("neon_" + (r["id"] as String)), "%s can be found, on %d days" % [r["name"], seen.get(r["id"], {}).size()])
	check.call(seen["moustache_fish"].keys() == ["06-21"], "the Fish with a Moustache comes once: %s" % [seen["moustache_fish"].keys()])
	var stuff: Array = Shelf.rows("items").filter(func(r: Dictionary) -> bool: return r["kind"] == "stuff")
	check.call(stuff.size() >= 8 and stuff.all(func(r: Dictionary) -> bool: return NeonPaint.has("neon_" + (r["id"] as String)) and ResourceLoader.exists("res://art/icons/neon_%s.png" % r["id"])), "all %d small things look like the city" % stuff.size())
	for home: String in ["fire", "tree", "flower", "water"]:
		for i: int in 30:
			var p: Vector3 = city.perch(home)
			check.call(p != Vector3.INF and p.y - city.map.floor_at(p.x, p.z) < 2.3 and (home == "tree" or city.paths.is_open(Vector2(p.x, p.z), 0.1)), "a place to sit: %s %s" % [home, p])
	for i: int in 30:
		var p: Vector2 = city.pool("canal")
		check.call(p != Vector2.INF and city.map.shore_at(p.x, p.y) > 0.6 and not NeonMap.BOAT.has_point(p), "a fish has water round it: %s" % p)
	_away(g)


## it is where it wants to be, never in anybody's way, and never goes while we look
func _the_cat() -> void:
	var g: Game = _game(9.0)
	var city: NeonWorld = g.world as NeonWorld
	var n: Dictionary = {}
	for d: int in 200:
		for h: int in range(1, 24, 4):
			var w: String = NeonCat.wants(h, 0.0, d, true)
			n[w] = n.get(w, 0) + 1
	check.call(n.keys().size() == 2 and n["window"] > 700 and n["core"] > 200, "mostly in our window: %s" % n)
	check.call(NeonCat.wants(12.0, 0.6, 3, true) == "noodles" and NeonCat.wants(12.0, 0.0, 3, false) == "core", "rain means noodles; without a house of ours it is at the core")
	for k: String in NeonCat.PLACES:
		var p: Vector2 = NeonCat.PLACES[k][0]
		var near: bool = false
		for i: int in 24:
			near = near or city.paths.is_open(p + Vector2.from_angle(i / 24.0 * TAU) * 0.9, 0.28)
		check.call(near, "one gets near the cat: " + k)
	city.who.at = Vector2(0.0, 9.0)
	city.cat.live(0.1, 12.0, 0.6, 3, true, city.who.at)
	var was: String = city.cat.where
	city.cat.live(0.1, 12.0, 0.0, 3, true, Vector2(-3.0, -2.0))
	check.call(city.cat.where == was, "it does not go while we stand beside it")
	city.cat.live(0.1, 12.0, 0.6, 3, true, Vector2(0.0, -27.0))
	check.call(city.cat.where == "noodles" and city.cat.act.at == NeonCat.PLACES["noodles"][0], "in the rain it is on the counter")
	_away(g)


func _the_air() -> void:
	var g: Game = _game(22.0)
	var city: NeonWorld = g.world as NeonWorld
	var a: NeonSound = city.air
	for q: Array in [[4.0, "neon"], [5.0, "neon_day"], [12.0, "neon_day"], [16.0, "neon_evening"], [21.5, "neon"]]:
		city.hour = q[0]
		check.call(city.music() == q[1] and ResourceLoader.exists("res://audio/music_%s.ogg" % q[1]), "music at %s: %s" % [q[0], city.music()])
	a.live(0.0, Vector3(0.0, 1.5, 0.0), Basis.IDENTITY, false, 0.6, 1.0)
	check.call(a.how_loud("rain") > 0.2 and a.how_loud("city_window") < 0.001, "outside the rain falls on the street")
	var canal: float = a.how_loud("canal")
	a.live(0.0, Vector3(12.0, 1.5, -17.0), Basis.IDENTITY, true, 0.6, 1.0)
	check.call(a.how_loud("rain") < 0.001 and a.how_loud("city_window") > 0.3, "inside it falls on the window")
	check.call(a.how_loud("canal") < canal * 0.4, "and the canal is behind a wall")
	a.live(0.0, Vector3.ZERO, Basis.IDENTITY, false, 0.0, 0.0)
	check.call(a.how_loud("rain") < 0.001 and a.how_loud("core") < 0.001, "no rain, and a core asleep: neither is heard")
	var cracks: Array[Dictionary] = g.wilds.things.filter(func(t: Dictionary) -> bool: return t["id"] == "crack")
	check.call(not cracks.is_empty() and a.near_stone((cracks[0]["at"] as Vector2) + Vector2(0.1, 0.0)) == cracks[0]["at"], "a loose stone hums where it lies")
	_away(g)


## the open shops: real games in the machines, drinks that end, a robot that comes along, and keys that keep their way
func _the_house() -> void:
	Cast.use(HERE)
	var rows: Dictionary = NeonHouse.catalogue()
	check.call(rows.size() >= 40, "%d pieces in the catalogue" % rows.size())
	for id: String in rows:
		var r: Dictionary = rows[id]
		check.call(["family", "name", "act", "does", "size", "says"].all(func(k: String) -> bool: return r.has(k)) and r["family"] in FurnishPage.FAMILIES, id + " is whole")
		check.call(r["does"] != "sit" or r.has("seat"), id + ": one knows how high one sits")
		var n: Node3D = NeonPaint.piece(id, Color.WHITE)
		var leaves: float = 0.55 if r["family"] == "green" else 0.26
		var box: AABB = AABB()
		for m: MeshInstance3D in n.get_children():
			box = m.get_aabb() if box.size == Vector3.ZERO else box.merge(m.get_aabb())
		check.call(n.get_child_count() > 0 and box.size.x <= float(r["size"][0]) + leaves and box.size.z <= float(r["size"][1]) + leaves and box.position.y > -0.06, "%s is as large as it says: %s" % [id, box])
		n.free()
	var g: Game = _game(12.0)
	var w: NeonWorld = g.world as NeonWorld
	var h: NeonHouse = w.house
	var all: Array = g.life.me["things"]
	check.call(all.size() == NeonHouse.begins().size() and all.size() > 20, "a new home is furnished: %d" % all.size())
	for t: Dictionary in all:
		var others: Array = all.filter(func(o: Dictionary) -> bool: return not is_same(o, t))
		var why: String = h.why_not(t, others)
		check.call(why == "", "%s at %s, %s may stand there: '%s'" % [t["id"], t["x"], t["z"], why])
	for p: String in NeonHouse.WAYS:
		check.call(h.ways_open(p, all), "one gets everywhere in " + p)
	# the things of ours that are walls are walls, once, and go away with the things
	var many: int = w.map.walls.size()
	h.build()
	check.call(w.map.walls.size() == many, "built twice, still the same walls")
	var acts: int = w.acts.size()
	h.build()
	check.call(w.acts.size() == acts, "and the same signs")
	# what must not be
	var sofa: Dictionary = {"id": "sofa", "x": 12.3, "z": -9.75, "turn": 0, "dye": 0, "up": 0, "on": true}
	check.call(h.why_not(sofa, []) != "", "not before the round door")
	sofa.merge({"x": 30.0}, true)
	check.call(h.why_not(sofa, []) == "wall", "not outside")
	sofa.merge({"x": 12.9, "z": -4.35}, true)
	check.call(h.why_not(sofa, []) == "wall", "not in a wall")
	sofa.merge({"x": 11.0, "z": 4.0}, true)
	check.call(h.why_not(sofa, []) == "", "in the middle of a room")
	check.call(h.why_not({"id": "stool", "x": 11.2, "z": 4.0, "turn": 0, "dye": 0, "up": 0, "on": true}, [sofa]) == "thing", "not in the sofa")
	check.call(h.why_not({"id": "roundrug", "x": 11.2, "z": 4.0, "turn": 0, "dye": 0, "up": 0, "on": true}, [sofa]) == "", "but a rug goes under it")
	var bar: Array = []
	for i: int in 3:
		bar.append({"id": "bookcase", "x": 10.52 + i * 1.23, "z": 4.0, "turn": 0, "dye": 0, "up": 0, "on": true})
	check.call(not h.ways_open("rooms", bar), "three bookcases across the whole room shut off the rest")
	var table: Dictionary = {"id": "desk", "x": 11.0, "z": 4.0, "turn": 0, "dye": 0, "up": 0, "on": true}
	var cactus: Dictionary = {"id": "cactus", "x": 11.0, "z": 4.0, "turn": 0, "dye": 0, "up": 0, "on": true}
	check.call(h.why_not(cactus, [table]) == "" and h.height(cactus, [table]) > 0.9 and h.why_not(cactus, [sofa]) == "thing", "a small thing stands on a table, not on a sofa")
	# a house as full as it can be, and a broken line in the save
	var sent: int = 0
	for i: int in 100:
		sent += int(h.send("stool", i % 8))
	check.call(all.size() <= NeonHouse.MOST and sent > 5, "%d more were sent, then it is full: %d" % [sent, all.size()])
	check.call(h.ways_open("rooms", all), "and one still gets everywhere")
	all.append({"id": "nothing_like_that", "x": 0.0, "z": 0.0, "turn": 0, "dye": 0, "up": 0, "on": true})
	var was: Dictionary = JSON.parse_string(JSON.stringify(g.life.to_dict()))
	_away(g)
	var back: Life = Life.from_dict(was)
	check.call(back.me["things"].size() == sent + NeonHouse.begins().size() + 1, "kept")
	var g2: Game = _game(12.0)
	var hh: NeonHouse = (g2.world as NeonWorld).house
	g2.life.me["things"] = back.me["things"].filter(func(t: Dictionary) -> bool: return NeonHouse.catalogue().has(t["id"]))
	hh.build()
	check.call(hh._nodes.size() == back.me["things"].size() - 1, "a piece nobody knows any more is left out")
	g2.life.me["sign"] = {"words": "", "ink": "a"}
	hh._write()
	check.call(hh._sign == null, "no words, no sign")
	_away(g2)


func _the_shops() -> void:
	var g: Game = _game(12.0)
	var city: NeonWorld = g.world as NeonWorld
	var s: NeonShops = city.shops
	city.shot = []
	s.live(0.1)
	var first: Array = s.games.duplicate()
	var catalog: Dictionary = g.life.finder.catalog.games
	check.call(first.size() == 6 and first.all(func(id: String) -> bool: return catalog.has(id) and ResourceLoader.exists("res://art/covers/%s.png" % id)), "six real games: %s" % [first])
	g.life.finder.answer(first[0], "no")
	s.choose()
	check.call(s.games == first, "the same ones all day")
	var again: Life = Life.from_dict(JSON.parse_string(JSON.stringify(g.life.to_dict())))
	check.call(again.me["arcade"]["games"] == first and again.me["kind"] == g.life.me["kind"], "and after coming back")
	var seen: Dictionary = {}
	for d: int in range(1, 60):
		g.life.day = 20000 + d
		s.live(0.01)
		var twice: Dictionary = {}
		for id: String in s.games:
			seen[id] = true
			twice[id] = true
			if "scary" in g.life.finder.catalog.tags(id) or id == first[0]:
				check.call(false, "%s should not be there" % id)
		check.call(twice.size() == 6, "day %d: six different ones" % d)
	check.call(seen.size() > 14, "in two months one sees many: %d" % seen.size())
	for id: String in catalog:
		if g.life.finder.memory["passed"].has(id) or id == s.games[0]:
			continue
		g.life.finder.memory["passed"].append(id)
	g.life.day += 1
	s.live(0.01)
	check.call(s.games.size() <= 1, "who knows nearly all sees what is left: %s" % [s.games])
	# the drinks
	var w: NeonWalker = city.who as NeonWalker
	w.at = NeonShops.glass(0)
	for k: String in NeonShops.DRINKS:
		s._feel(k)
		check.call(s.drunk == k and (w.floats > 0.0) == (k == "light") and (w.shine != null) == (k == "glow"), "it works: " + k)
		w.wear("fox", 1, 2)
		check.call((Art.meshes(w._body)[0] as MeshInstance3D).material_overlay == w.shine, "also in other clothes")
	for i: int in 1230:
		s.live(0.1)
	check.call(s.drunk == "" and w.floats == 0.0 and w.shine == null, "after two minutes it is over")
	# the small robot
	check.call(not s.along() and s._bolt.position == NeonShops.BED, "it sleeps")
	s._wake()
	w.at = Vector2(0.0, -12.0)
	w._show(0.0)
	for i: int in 200:
		s.live(0.05)
	check.call(s._bolt.position.distance_to(w.position) < 2.0 and Life.from_dict(JSON.parse_string(JSON.stringify(g.life.to_dict()))).me["bolt"] == true, "it comes along, and still does tomorrow")
	s._wake()
	s.live(0.0)
	check.call(s._bolt.position == NeonShops.BED, "and sleeps again")
	# in from the street and out again with one key held: nobody turns on the spot
	for side: Array in [["potion", Vector2(-3.0, -7.1), Vector2(-1.0, 0.0)], ["arcade", Vector2(-3.0, 8.2), Vector2(-1.0, 0.0)], ["repair", Vector2(3.0, -7.4), Vector2(1.0, 0.0)]]:
		w.at = side[1]
		w.going = Vector2.ZERO
		city.eye.turn = 0
		city.live(0.02)
		city.eye.jump(w.position)
		city.eye.on_map(Vector2.ZERO)
		var key: Vector2 = side[2]
		for i: int in 60:
			w.walk(city.eye.on_map(key), false, 0.02)
			city.live(0.02)
		check.call(city.shop == side[0] and absf(w.at.y - side[1].y) < 0.15, "straight into the %s: %s" % [side[0], w.at])
		city.eye.on_map(Vector2.ZERO)
		check.call(signf(city.eye.on_map(Vector2(0.0, -1.0)).x) == signf(side[2].x), "there 'up' goes further in")
		for i: int in 160:
			w.walk(city.eye.on_map(Vector2(0.0, 1.0)), false, 0.02)
			city.live(0.02)
			if city.shop == "":
				break
		check.call(city.shop == "", "and 'down' goes out again: %s" % w.at)
	# the eye stands in the street, before everything that is in the shop
	for k: String in NeonMap.SHOPS:
		var ground: Rect2 = NeonMap.SHOPS[k]
		for i: int in 9:
			w.at = Vector2(ground.get_center().x, lerpf(ground.position.y + 0.4, ground.end.y - 0.4, i / 8.0))
			w._show(0.0)
			city.eye.close = Vector3.INF
			city._look_in()
			city.eye.jump(w.position)
			check.call(absf(city.eye.at().x) < 1.2 and city.eye.is_position_in_frustum(w.position + Vector3.UP), "%s: we are in the picture at %s" % [k, w.at])
	_away(g)


## somebody who lets go at the right moment gets on, somebody who never looks gets home again, and nobody is ever told that they lost
func _hops() -> void:
	var s: Sounds = Sounds.new()
	tree.root.add_child(s)
	for how: String in ["good", "blind"]:
		var p: HopPage = HopPage.new(Life.new(), s)
		p.dice.seed = 5
		tree.root.add_child(p)
		p.set_process(false)
		var most: int = 0
		var skies: Dictionary = {}
		for i: int in 60 * 90:
			var q: Vector3 = p.planets[p.here + 1]
			var to: Vector2 = Vector2(q.x, q.y) - p.at
			if (how == "good" and absf(Vector2.from_angle(p.angle).angle_to(to)) < 0.12) or (how == "blind" and i % 97 == 0):
				p.go()
			p.live(1.0 / 60.0)
			most = maxi(most, p.here)
			skies[p.sky] = true
		check.call(most > (25 if how == "good" else 3), "%s: %d planets in a minute and a half" % [how, most])
		check.call(how == "blind" or skies.size() == 3, "and all the pictures: %s" % [skies.keys()])
		p.free()
	s.free()
