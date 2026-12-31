class_name NeonTest
extends RefCounted
## Checks of the neon stage that need no picture:  run.gd -- neon

var check: Callable
var tree: SceneTree


func _init(t: SceneTree, c: Callable) -> void:
	tree = t
	check = c


func run() -> void:
	_hours()
	_ground()
	_looks()
	_skies()
	_a_life()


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
			if not m.ground(p, 0.3) or m.walls.any(func(w: Rect2) -> bool: return w.grow(0.3).has_point(p)):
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
	for k: String in NeonWorld.WEATHER:
		sum += int(NeonWorld.WEATHER[k][3])
	for i: int in 4000:
		var k: String = Weather.kind(7, i, NeonWorld.WEATHER)
		many[k] = int(many.get(k, 0)) + 1
	check.call(sum == 100 and NeonWorld.WEATHER.keys().all(func(k: String) -> bool: return absf(many[k] / 40.0 - float(NeonWorld.WEATHER[k][3])) < 2.5), "weather as often as it should be: %s" % [many])
	var c: Clock = Clock.new()
	var worst: float = 0.0
	var last: float = -1.0
	var most: float = 0.0
	for i: int in 6 * 24 * 60:
		c.now = func() -> float: return 20000.0 * 86400.0 + i * 60.0
		var f: float = Weather.fog(7, c, NeonWorld.WEATHER)
		worst = maxf(worst, 0.0 if last < 0.0 else absf(f - last))
		most = maxf(most, f)
		last = f
	check.call(worst < 0.1 and Weather.fog(7, c) == 0.0, "fog comes slowly, and only here: %f" % worst)


## the whole game on this stage: begin, save, open, a night that passes while we talk. Never near the village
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
	for n: String in DirAccess.get_files_at(g.alone):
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
