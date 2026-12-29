extends SceneTree
## All checks that need no picture:  godot --headless --path godot --script res://tests/run.gd     ends with 1 when something is wrong

var bad: int = 0
var good: int = 0


func check(ok: bool, what: String) -> void:
	if ok:
		good += 1
	else:
		bad += 1
		print("  WRONG  ", what)


func _initialize() -> void:
	await process_frame
	_land()
	_walking()
	_corner()
	_day()
	_planet()
	_art()
	print("%d checks fine, %d wrong" % [good, bad])
	quit(1 if bad > 0 else 0)


func _land() -> void:
	var m: LandMap = LandMap.from_text("\n".join(PackedStringArray(["~~~~~~~~~~~~", "~..........~", "~..........~", "~...^^^^...~", "~...^^^^...~", "~...^^^^...~", "~..........~", "~..........~", "~~~~~~~~~~~~"])))
	check(m.wide == 12 and m.deep == 9, "size of a small map")
	check(m.cell(-3, 2) == "~" and m.cell(100, 100) == "~", "outside the map there is sea")
	check(absf(m.height_at(6, 4.5) - 2.0) < 0.05, "a hill is one step high: %f" % m.height_at(6, 4.5))
	check(absf(m.height_at(2.5, 2.5)) < 0.05, "a meadow lies at nought: %f" % m.height_at(2.5, 2.5))
	check(m.height_at(-4, 4) < LandMap.SEA - 0.8, "the sea is deep")
	check(m.shore_at(6, 4) == 0.0 and m.shore_at(-4, 4) > 3.0, "metres to the shore")
	var sum: float = m.shore_at(-3, 4.5) - m.shore_at(-1, 4.5)
	check(absf(sum - 2.0) < 0.15, "the shore is two metres nearer after two metres: %f" % sum)


func _walking() -> void:
	var m: LandMap = LandMap.from_text("\n".join(PackedStringArray(["~~~~~~~~~~~~", "~..........~", "~...^^^^...~", "~...^^^^...~", "~...4444...~", "~...3333...~", "~...2222...~", "~...1111...~", "~..........~", "~~~~~~~~~~~~"])))
	check(_go(m, Vector2(6, 8.5), Vector2(0, -0.05), 110).y < 3.6, "one can walk up a slope: %s" % _go(m, Vector2(6, 8.5), Vector2(0, -0.05), 110))
	check(_go(m, Vector2(2.2, 2.6), Vector2(0.05, 0), 100).x < 4.2, "nobody walks up a cliff")
	check(_go(m, Vector2(6, 2.6), Vector2(0.05, 0), 100).x < 8.6, "nobody walks off a cliff")
	check(m.shore_at(_go(m, Vector2(2, 2), Vector2(-0.05, 0), 100).x, 2) < 0.4, "the sea stops us")
	m.stops.append(Vector3(2.5, 5.0, 0.4))
	var p: Vector2 = _go(m, Vector2(2.45, 7.6), Vector2(0, -0.05), 100)
	check(p.distance_to(Vector2(2.5, 5.0)) >= 0.6 and p.y < 4.4, "we slide round a tree: %s" % p)
	m.walls.append(Rect2(8.6, 3.0, 1.2, 1.2))
	check(_go(m, Vector2(9.2, 7.0), Vector2(0, -0.05), 100).y > 4.3, "a wall is a wall")


func _go(m: LandMap, from: Vector2, step: Vector2, times: int) -> Vector2:
	for i: int in times:
		from = m.step(from, step, Traveller.WIDE)
	return from


## the real map with everything on it
func _corner() -> void:
	var w: World = World.new()
	root.add_child(w)
	w.fixed = true
	var m: LandMap = w.map
	check(m.wide == 48 and m.deep == 48, "the corner is 48 x 48")
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 3
	var wet: int = 0
	var jump: float = 0.0
	for walk: int in 40:
		var p: Vector2 = Vector2(19.6, 30.6)
		var dir: float = rng.randf() * TAU
		for i: int in 500:
			if i % 40 == 0:
				dir += rng.randf_range(-1.5, 1.5)
			var q: Vector2 = m.step(p, Vector2.from_angle(dir) * 0.07, Traveller.WIDE)
			jump = maxf(jump, absf(m.floor_at(q.x, q.y) - m.floor_at(p.x, p.y)))
			p = q
			if m.floor_at(p.x, p.y) < LandMap.SEA:
				wet += 1
	check(wet == 0, "20000 steps in all directions never end in the water: %d" % wet)
	check(jump < 0.2, "and never jump: %f" % jump)
	var seen: Dictionary[Vector2i, bool] = _reach(m, Vector2(19.6, 30.6))
	for a: Dictionary in w._acts:
		var at: Vector2 = a["at"]
		check(_near(seen, at, 0.7), "one can get to: %s" % a["what"])
	for q: Array in [["the high meadow", Vector2(20, 9)], ["over the bridge", Vector2(41, 32)], ["the beach", Vector2(20, 41)], ["behind the house", Vector2(16.2, 21)], ["the far shore of the pond", Vector2(41, 20.8)]]:
		check(_near(seen, q[1], 0.8), "one can get to %s" % q[0])
	for t: Array in JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/corner.json")) as Array:
		var kind: String = t[0]
		if kind in ["reeds", "punt", "boards", "pebbles"]:
			continue
		check(m.height_at(t[1], t[2]) > LandMap.SEA, "%s stands on land at %s, %s" % [kind, t[1], t[2]])
		if kind.begins_with("tree"):
			check(m.path_at(t[1], t[2]) < 0.4, "no tree on the path at %s, %s" % [t[1], t[2]])
			check(m.normal_at(t[1], t[2]).y > 0.85, "no tree on a cliff at %s, %s" % [t[1], t[2]])
	check(w.meadow.plants > 5000, "the meadow grows: %d" % w.meadow.plants)
	w.who.walk(Vector2(0, 1), false, 0.1)
	for i: int in 30:
		w.who.walk(Vector2(0, 1), true, 1.0 / 30.0)
	check(w.who.going.length() > 3.8 and w.who._moves.current_animation == "run", "holding run makes them run")
	for i: int in 30:
		w.who.walk(Vector2.ZERO, false, 1.0 / 30.0)
	check(w.who._moves.current_animation == "idle", "and letting go makes them stand")
	for turn: int in 8:
		w.eye.turn = turn
		w.eye.jump(w.who.position)
		var ahead: Vector2 = w.eye.on_map(Vector2(0, -1))
		var f: Vector3 = -w.eye.basis.z
		check(ahead.dot(Vector2(f.x, f.z).normalized()) > 0.99, "up on the stick is away from the eye, turn %d" % turn)
	w.free()


func _reach(m: LandMap, from: Vector2) -> Dictionary[Vector2i, bool]:
	const S: float = 0.3
	var seen: Dictionary[Vector2i, bool] = {Vector2i.ZERO: true}
	var todo: Array[Vector2i] = [Vector2i.ZERO]
	while not todo.is_empty():
		var c: Vector2i = todo.pop_back()
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var n: Vector2i = c + d
			if not seen.has(n) and m.can_go(from + Vector2(c) * S, from + Vector2(n) * S, Traveller.WIDE):
				seen[n] = true
				todo.append(n)
	return seen


func _near(seen: Dictionary[Vector2i, bool], at: Vector2, far: float) -> bool:
	var c: Vector2 = (at - Vector2(19.6, 30.6)) / 0.3
	for k: int in range(-3, 4):
		for i: int in range(-3, 4):
			var q: Vector2i = Vector2i(roundi(c.x) + i, roundi(c.y) + k)
			if seen.has(q) and Vector2(q).distance_to(c) * 0.3 < far:
				return true
	return false


func _day() -> void:
	var worst: float = 0.0
	for i: int in 24 * 60:
		var a: Day.Light = Day.at(i / 60.0)
		var b: Day.Light = Day.at((i + 1) / 60.0)
		worst = maxf(worst, maxf(absf(a.power - b.power), maxf(absf(a.night - b.night), absf(a.low.get_luminance() - b.low.get_luminance()))))
	check(worst < 0.04, "the light never jumps, not even at midnight: %f" % worst)
	check(Day.at(12.0).night == 0.0 and Day.at(23.0).night == 1.0, "lamps at night only")


## whatever forgets the bend floats in the sky
func _planet() -> void:
	for f: String in DirAccess.get_files_at("res://world/shaders"):
		if not f.ends_with(".gdshader") or f == "sky.gdshader":
			continue
		var code: String = FileAccess.get_file_as_string("res://world/shaders/" + f)
		check(code.contains("bent("), "%s follows the planet" % f)
		check(code.contains("skip_vertex_transform"), "%s places its corners itself" % f)
	var e: Eye = Eye.new()
	e.look = Vector3(3, 0, 4)
	check(is_equal_approx(e.bent(Vector3(3, 1, 4)).y, 1.0), "nothing bends where we look")
	check(is_equal_approx(e.bent(Vector3(13, 1, 4)).y, 1.0 - 100.0 / (2.0 * Eye.RADIUS)), "ten metres away it does")
	e.free()


func _art() -> void:
	for f: String in ["traveller", "fox", "mouse", "rabbit", "otter"]:
		var n: Node3D = Art.someone(f, Color.RED, Color.BLUE)
		var p: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
		for clip: String in ["idle", "walk", "run", "sit", "wave", "sittalk"]:
			check(p.has_animation(clip) and p.get_animation(clip).loop_mode == Animation.LOOP_LINEAR, "%s knows how to %s" % [f, clip])
		n.free()
	for t: Array in JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/corner.json")) as Array:
		check(ResourceLoader.exists(Art.MODELS % t[0]), "model %s is there" % t[0])
