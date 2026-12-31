extends "res://tests/tour.gd"
## Looks at the city without anybody at the keyboard. Everything here lives in user://test_neon_…
##   -- --shots=FOLDER [--only=a,b] [--hours=12,22] [--rain=0.8] [--high]     -- --bench     -- --walk=FOLDER     -- --title=FOLDER

const SIGHTS: Array[Array] = [          ## name, x, z, facing, turn, level
	["street", 0.4, 7.6, PI, 0, 1], ["noodles", -2.2, 1.6, -1.9, -1, 1], ["mid", 0.6, -2.0, PI, 0, 2], ["square", 0.8, -11.6, PI, 0, 1], ["edge", 0.0, -21.8, PI, 0, 1], ["back", 0.3, -4.0, 0.0, 6, 1],
	["face", 0.6, 3.0, 0.3, 0, 0], ["knight", 1.6, -13.2, 2.4, 1, 0], ["capsules", 2.0, 3.0, 1.4, -2, 1], ["koi", -1.5, -8.5, PI, 0, 0], ["home", 10.6, -16.9, 1.3, 0, 1], ["window", 10.4, -17.2, -1.9, 1, 1], ["loft", 12.5, -17.0, 1.0, 0, 1], ["house", 4.6, -13.4, 2.3, -2, 1], ["steps", 0.3, -21.0, PI, 0, 1], ["quay", 1.8, -27.3, PI, 0, 1], ["quayback", -1.0, -27.0, 0.0, 6, 1],
]

var city: NeonWorld
var who: Traveller


func _ready() -> void:
	city = game.world as NeonWorld
	who = city.who
	super()


## a life in which the first evening lies behind us
func _village(_story_over: bool = true) -> void:
	var l: Life = Life.new()
	l.at = NeonWorld.START
	l.village = 4711
	l.me.merge({"name": "Tester", "village": "Lantern Row"}, true)
	l.step = "over"
	l.clock.story = -1.0
	l.wood = 3
	l.tools = ["rod", "net", "spade"]
	l.tent = {"x": 0.0, "z": 0.0, "turn": 0.0, "light": 0}
	l.settings["high"] = "--high" in args
	game.begin(l)


## one moment in which the clock belongs to us
func _step(push: Vector2, run: bool, dt: float) -> void:
	who.walk(push, run, dt)
	city.live(dt)
	game.company.live(dt)


func _still() -> void:
	game.set_process(false)
	city.set_process(false)


func _put(v: Array) -> void:
	who.map = city.loft if v[0] == "loft" else city.map
	who.rise()
	who.busy = ""
	who.at = Vector2(v[1], v[2])
	who.facing = v[3]
	who._show(0.0)
	city.eye.turn = v[4]
	city.eye.level = v[5]
	city._look_in()
	city.eye.jump(who.position)


func _weather() -> void:
	city.hour = 22.0
	city.sky = Vector3(0.8, 0.5, 1.0)
	for x: String in args:
		if x.begins_with("--rain="):
			var r: float = float(x.trim_prefix("--rain="))
			city.sky = Vector3(r, 0.9 if r > 0.0 else 0.1, 1.0)
		elif x.begins_with("--fog="):
			city.fog = float(x.trim_prefix("--fog="))
	city.wet = 1.0 if city.sky.x > 0.0 else 0.0


func _shots(to: String) -> void:
	_village()
	_still()
	game.hud.visible = "--hud" in args
	_weather()
	var only: PackedStringArray = []
	var hours: PackedStringArray = [""]
	for x: String in args:
		if x.begins_with("--hours="):
			hours = x.trim_prefix("--hours=").split(",")
		elif x.begins_with("--only="):
			only = x.trim_prefix("--only=").split(",")
	for v: Array in SIGHTS:
		if not only.is_empty() and not only.has(v[0]):
			continue
		_put(v)
		city.street.time = 31.0
		for h: String in hours:
			if h != "":
				city.hour = float(h)
			game.company.day_begins()
			for i: int in 14:
				_step(Vector2.ZERO, false, 0.03)
				await get_tree().process_frame
			await _picture(to, (v[0] as String) + ("" if h == "" else "-" + h))
	for id: String in game.company.folks:                      # --only=heron: how they look from close by, as in a talk
		if not only.has(id):
			continue
		for h: String in hours:
			city.hour = float(h) if h != "" else city.hour
			game.company.day_begins()
			var n: Neighbour = game.company.folks[id]
			var f: Vector2 = Vector2.from_angle(PI * 0.5 - n.facing)
			who.at = n.at + f.rotated(-0.4) * 1.3
			who.busy = ""
			city.eye.level = 0
			city.eye.turn = roundi(((who.at - n.at).angle_to(Vector2(0, 1)) + 0.5) / (TAU / 12.0))
			_step(Vector2.ZERO, false, 0.016)
			game.company.face(id)
			city.eye.jump((n.position + who.position) * 0.5)
			for i: int in 70:                                 # as long as a movement needs to begin
				_step(Vector2.ZERO, false, 0.016)
				await get_tree().process_frame
			await _picture(to, id + "-" + h)
			game.company.part(id)
	folder = ""
	_end()


## a frame's length at four places, with the window as fast as it can
func _bench(_file: String) -> void:
	_village()
	_still()
	game.hud.hide()
	_weather()
	for x: String in args:
		if x.begins_with("--hours="):
			city.hour = float(x.trim_prefix("--hours="))
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for v: Array in [SIGHTS[0], SIGHTS[1], SIGHTS[3], SIGHTS[5]]:
		_put(v)
		var all: PackedFloat32Array = []
		var was: int = Time.get_ticks_usec()
		for i: int in 340:
			_step(Vector2.ZERO, false, 0.016)
			await get_tree().process_frame
			var now: int = Time.get_ticks_usec()
			if i > 100:
				all.append((now - was) / 1000.0)
			was = now
		all.sort()
		print("%-9s middle %5.1f ms   95 of 100 under %5.1f ms   %d calls" % [v[0], all[all.size() / 2], all[int(all.size() * 0.95)], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	folder = ""
	_end()


# ------------------------------------------------------------------ somebody goes everywhere once
func check(ok: bool, what: String) -> void:
	print("  fine   " if ok else "  WRONG  ", what)
	wrong += 0 if ok else 1


## straight ahead, quicker than the clock
func _hop(to: Vector2, run: bool = true) -> bool:
	for i: int in 900:
		var d: Vector2 = to - who.at
		if d.length() < 0.12:
			return true
		_step(d.normalized() * minf(1.0, d.length() * 3.0), run, 0.016)
		if i % 6 == 0:
			await get_tree().process_frame
	return false


func _rest(n: int) -> void:
	for i: int in n:
		_step(Vector2.ZERO, false, 0.03)
		await get_tree().process_frame


func _near() -> String:
	var a: Place.Act = city.nearest_act()
	return a.what.call() if a else ""


func _do() -> void:
	var a: Place.Act = city.nearest_act()
	if a:
		a.run.call()


## goes to a thing at home, uses it, and gets away from it again
func _use(to: String, id: String) -> void:
	var h: Array = NeonMap.AT_HOME[id]
	check(await _hop(Vector2(10.6, -16.3)) and await _hop(Vector2(10.3, -18.6)) if not h[4] and h[0].y < -17.0 else true, "past the chairs to " + id)
	check(await _hop(h[0]), "to " + id)
	var words: String = _near()
	check(words == Words.t("act." + ("letter" if id == "desk" and not game.life.unread().is_empty() else id.get_slice("_", 0))), "%s offers itself, not '%s'" % [id, words])
	_do()
	await _rest(20)
	check(who.busy == ("idle" if h[1] == Vector2.ZERO else "sit"), id + " is used: " + who.busy)
	await _picture(to, "w-" + id)
	for i: int in 40:
		if game.busy == 0:
			break
		if _page():
			_page().shut("later")
		elif id == "bed" and game.strip._side.get_child_count() > 0:
			(game.strip._side.get_child(3) as Button).pressed.emit()
		else:
			await _tap(KEY_E)
		await _rest(4)
	check(game.busy == 0, "and that is all")
	var was: Vector2 = h[0]
	_step(Vector2(-1.0, 0.0), false, 0.05)
	check(who.busy == "" and who.at.distance_to(was) < 0.3, "up from " + id)
	if not h[4] and h[0].y < -17.0:
		check(await _hop(Vector2(10.3, -18.6)) and await _hop(Vector2(10.6, -16.3)), "back from " + id)


## --part=street or --part=house: one half, to walk both side by side
func _walk(to: String) -> void:
	_village()
	_still()
	_weather()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.time_scale = 3.0
	if "--part=house" not in args:
		await _walk_street(to)
	if "--part=street" not in args:
		await _walk_house(to)
	folder = ""
	_end()


func _walk_street(to: String) -> void:
	check(who.at.distance_to(NeonWorld.START) < 0.01, "we begin at the beginning of the street")
	check(await _hop(Vector2(-3.25, 1.3)), "down to the noodles")
	check(_near() == Words.t("act.noodles"), "there is a free stool")
	_do()
	await _rest(20)
	check(who.busy == "sit" and absf(who.position.y - 0.22) < 0.02, "we sit and eat")
	await _picture(to, "w-noodles")
	check(await _hop(Vector2(0.0, -8.0)), "up again and on, under the bridge")
	check(await _hop(Vector2(1.5, -13.9)), "to the core")
	check(_near() == Words.t("act.sit"), "a cushion")
	_do()
	await _rest(20)
	check(who.busy == "sit", "we sit by the light")
	await _picture(to, "w-core")
	check(await _hop(Vector2(2.6, -13.0)) and await _hop(Vector2(-2.0, -12.9)) and await _hop(Vector2(-2.4, -20.5)), "to the end of the street")
	check(await _hop(Vector2(0.0, -22.6)), "to the railing")
	check(await _hop(Vector2(0.0, -27.2)), "down the steps to the water")
	check(absf(who.position.y - NeonMap.LOW) < 0.05, "it is lower here")
	await _picture(to, "w-quay")
	check(not await _hop(Vector2(0.0, -30.0)), "and not into it")
	check(await _hop(Vector2(5.5, -26.9)) and await _hop(Vector2(5.6, -24.8)) and await _hop(Vector2(5.5, -26.9)), "along the quay and behind the bench")
	check(await _hop(Vector2(0.0, -27.0)) and await _hop(Vector2(0.0, -22.4)), "up again")
	check(await _hop(Vector2(0.0, -20.5)) and await _hop(Vector2(3.0, -13.0)) and await _hop(Vector2(2.6, -12.6)) and await _hop(Vector2(0.0, -8.0)), "back to the street")
	check(await _hop(Vector2(0.0, 11.0)), "to where the road comes apart")
	check(not await _hop(Vector2(0.0, 13.5)), "and no further")


func _walk_house(to: String) -> void:
	who.at = Vector2(0.0, -22.4)
	check(await _hop(Vector2(3.4, -20.0)) and await _hop(Vector2(7.7, -15.7)), "to our own door")
	for i: int in 11:
		_do()
		await _rest(3)
		if city.indoors() != (i % 2 == 0):
			check(false, "in and out, time %d" % i)
	await _rest(20)
	check(city.indoors(), "ten times through the door, and then in")
	check(await _hop(Vector2(10.6, -16.3)), "into the room")
	await _picture(to, "w-home")
	for id: String in ["kettle", "window", "chair_a", "chair_b", "fire", "desk"]:
		await _use(to, id)
	check(await _hop(Vector2(10.6, -16.3)) and await _hop(NeonMap.STAIRS), "to the stairs")
	_do()
	await _rest(20)
	check(city.upstairs() and who.position.y > 2.6, "up")
	check(await _hop(Vector2(12.6, -17.0)), "round the bed")
	await _use(to, "bed")
	check(await _hop(Vector2(12.6, -17.0)), "and back")
	check(not await _hop(Vector2(11.0, -18.0)), "nobody falls from the loft")
	game.save()
	check(await _hop(NeonMap.STAIRS_UP), "to the stairs")
	_do()
	await _rest(20)
	check(not city.upstairs() and who.position.y < 0.3, "down")
	check(await _hop(Vector2(10.6, -16.3)) and await _hop(NeonMap.DOOR_IN), "back to the door")
	_do()
	await _rest(10)
	check(not city.indoors(), "out")
	check(city.map.walls.all(func(w: Rect2) -> bool: return not w.has_point(who.at)), "and in no wall")
