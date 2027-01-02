extends "res://tests/tour.gd"
## Looks at the city without anybody at the keyboard. Everything here lives in user://test_neon_…
##   -- --shots=FOLDER [--only=a,b] [--hours=12,22] [--rain=0.8] [--high]     -- --bench     -- --walk=FOLDER     -- --title=FOLDER

const SIGHTS: Array[Array] = [          ## name, x, z, facing, turn, level
	["street", 0.4, 7.6, PI, 0, 1], ["noodles", -2.2, 1.6, -1.9, -1, 1], ["mid", 0.6, -2.0, PI, 0, 2], ["square", 0.8, -11.6, PI, 0, 1], ["edge", 0.0, -21.8, PI, 0, 1], ["back", 0.3, -4.0, 0.0, 6, 1],
	["cat_core", 0.0, -12.0, PI, 0, 0, Vector3(3.0, 1.25, -17.0), Vector3(1.33, 0.6, -16.55)], ["cat_counter", 0.0, -5.0, PI, 0, 0, Vector3(-2.6, 1.8, -1.6), Vector3(-4.2, 1.2, -2.7)], ["cat_window", 12.9, -16.4, -1.0, 0, 0, Vector3(10.7, 1.45, -16.5), Vector3(9.4, 0.85, -17.6)], ["fish", 3.0, -27.4, PI, 0, 0, Vector3(0.0, 0.9, -27.6), Vector3(0.0, -1.75, -30.4)],
	["face", 0.6, 3.0, 0.3, 0, 0], ["knight", 1.6, -13.2, 2.4, 1, 0], ["capsules", 2.0, 3.0, 1.4, -2, 1], ["koi", -1.5, -8.5, PI, 0, 0], ["home", 10.6, -16.9, 1.3, 0, 1], ["window", 10.4, -17.2, -1.9, 1, 1], ["loft", 12.5, -17.0, 1.0, 0, 1], ["house", 4.6, -13.4, 2.3, -2, 1], ["arcade", -6.9, 6.3, -1.57, 0, 1], ["potion", -7.36, -6.3, -1.57, 0, 1], ["repair", 6.2, -7.4, 1.57, 0, 1], ["shopfronts", 1.2, -2.6, 2.6, 0, 1], ["arcade_out", -1.5, 8.6, -1.57, -2, 1], ["steps", 0.3, -21.0, PI, 0, 1], ["quay", 1.8, -27.3, PI, 0, 1], ["quayback", -1.0, -27.0, 0.0, 6, 1],
	["portal", -4.9, -18.4, -1.57, 3, 1], ["water", -11.6, -20.6, -1.57, 0, 1], ["hall", -11.6, -13.4, -1.57, 0, 1], ["wings", -11.6, -5.2, -1.57, 0, 1],
	["table", 1.9, 4.9, PI, 0, 1], ["dishes", 1.7, 0.6, PI, 0, 1, Vector3(1.9, 2.3, 3.6), Vector3(-0.1, 0.8, 0.4)], ["letters", -2.5, -18.7, PI, 0, 1], ["boxes", -1.0, 7.0, PI, 0, 1], ["boxes_square", 0.6, -18.6, PI, 0, 1],
	["stall", 5.4, -17.6, PI, 0, 1], ["library", 11.0, -7.4, 1.2, 0, 1], ["workshop", 12.0, -2.2, 1.57, 0, 1], ["gallery", 11.5, 4.6, 1.57, 0, 1], ["own", 11.2, 10.2, 1.2, 0, 1], ["roof", 12.0, -7.0, 1.3, 0, 1], ["roof_mid", 12.9, -2.05, -1.57, 0, 1], ["roof_end", 11.6, 1.8, 1.57, 0, 1],
]

var city: NeonWorld
var who: Traveller


func _ready() -> void:
	city = game.world as NeonWorld
	who = city.who
	super()


## somebody who has lived here for a while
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
	for id: String in Cast.all():
		l.person(id)["met"] = true
	game.begin(l)


## one moment in which the clock belongs to us
func _step(push: Vector2, run: bool, dt: float) -> void:
	who.walk(push, run, dt)
	city.live(dt)
	city.show_letter(false, dt)
	game.company.live(dt)
	game.wilds.live(dt)


func _still() -> void:
	game.set_process(false)
	city.set_process(false)


func _put(v: Array) -> void:
	city.shot.assign(v.slice(6))
	who.map = city.loft if v[0] == "loft" or v[0].begins_with("roof") else city.map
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
		elif x.begins_with("--season="):
			city.season = Season.weights(0.0, false, x.trim_prefix("--season="))
		elif x.begins_with("--feast="):
			city.party.celebrate(x.trim_prefix("--feast="))
		elif x.begins_with("--snow="):
			city.falls = float(x.trim_prefix("--snow="))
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
			while v[0] == "cat_core" and NeonCat.wants(city.hour, 0.0, city._day, true) != "core":
				city._day += 1
			for i: int in 40 if v.size() > 6 else 14:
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
	var turn: int = 0
	for place: String in Moments.rows():                       # --only=m_bench: the picture of a moment, each with somebody else
		turn += 1
		if not only.has("m_" + place):
			continue
		city.hour = float(hours[0]) if hours[0] != "" else 18.5
		game.company.day_begins()
		var host: String = Cast.all()[turn % Cast.all().size()]
		if host in Moments.rows()[place].get("not", []):
			host = "heron"
		var aside: Array[Node3D] = city.scene._sit_down(Moments.rows()[place], game.company.folks[host])
		for i: int in 24:
			_step(Vector2.ZERO, false, 0.03)
			await get_tree().process_frame
		await _picture(to, "m_" + place)
		city.scene._get_up(game.company.folks[host], aside)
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
	for v: Array in SIGHTS.filter(func(q: Array) -> bool: return q[0] in ["street", "square", "arcade", "potion", "library", "own", "roof_mid", "hall", "water"]):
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
	if not ok and folder != "" and not args[0].begins_with("--walk"):      # what comes after would only wait in vain
		await _picture(folder, "98-wrong")
		_end()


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


# ------------------------------------------------------------------ with the keys
func _home() -> Dictionary:
	return {"x": NeonMap.DOOR.x, "z": NeonMap.DOOR.y, "turn": 0.0, "light": 1}


func _middle() -> Vector2:
	return Vector2(2.6, -12.4)


## which keys lead that way, as the eye stands now
func _steer(d: Vector2) -> void:
	var e: NeonEye = city.eye as NeonEye
	if d == Vector2.ZERO:
		super(d)
		return
	var mode: int = e._mode                                 # as the keys lead while one is held; else as the place has it
	if e._last == Vector2.ZERO or e.room >= 0:
		mode = 3 if e.shop < 0 else (4 if e.shop > 0 else e.room)
	if mode == -1:
		super(d.rotated(e._yaw))
	else:
		super(Vector2(-d.y, d.x) if mode in [1, 3, 7] else Vector2(d.y, -d.x))


func _face(d: Vector2) -> void:
	_steer(d)
	await _wait(0.1)
	_steer(Vector2.ZERO)
	await _wait(0.12)


## upstairs there are no roads: straight there
func _straight(p: Vector2) -> void:
	var t: float = 0.0
	while who.at.distance_to(p) > 0.14 and t < 6.0:
		_steer(p - who.at)
		await get_tree().process_frame
		t += get_process_delta_time()
	_steer(Vector2.ZERO)
	await _wait(0.15)


## goes to where something can be done, and does it once its sign is there
func _use_sign(at: Vector2, words: String, straight: bool = false) -> void:
	for go: int in 4:
		if straight:
			await _straight(at)
		else:
			await _go(at)
		await _until(func() -> bool: return game.free_now(), true)
		if _near() == words:
			await _tap(KEY_E)
			return
		if _near() != "":                    # something else lies nearer: first that
			await _tap(KEY_E)
			await _wait(0.9)
	check(false, "the sign says '%s' and not '%s' at %s" % [_near(), words, who.at])


func _fetch(id: String) -> void:
	var best: Dictionary = {}
	for t: Dictionary in game.wilds.things:
		if t["id"] == id and (best.is_empty() or (t["at"] as Vector2).distance_to(who.at) < (best["at"] as Vector2).distance_to(who.at)):
			best = t
	await _use_sign(best["at"], Words.t("act.pick", {"name": Words.item(id)}))
	await _wait(0.9)
	await _until(func() -> bool: return game.free_now(), true)


## a new life, with the keys:  --start=FOLDER     who we are, and then everything is open
func _start(to: String) -> void:
	_watchdog(95.0)
	Engine.time_scale = 2.5
	game.begin(world.new_life())
	var life: Life = game.life
	await _until(func() -> bool: return _page() is Welcome)
	await _wait(1.0)
	check(city.indoors() and city.ours and game.company.folks.size() == Cast.all().size(), "we begin in our own room, and everybody is here")
	await _picture(to, "01-who")
	await _type("Robin")
	await _tap(KEY_ENTER)
	await _type("Teapot")
	await _click(_button("Fox"))
	await _wait(1.0)
	await _picture(to, "02-fox")
	await _click(_button("That is me"))
	await _until(func() -> bool: return game.free_now())
	await _wait(0.8)
	await _picture(to, "03-room")
	check(life.me["name"] == "Robin" and life.me["village"] == "Teapot" and life.me["kind"] == "fox", "a name, a street and a body: %s" % [life.me])
	check(game.evening.note() == "" and life.tools.size() == 3 and life.days == 0, "nothing to do, all three tools, day one")
	check(not life.unread().is_empty() and city._letter.visible, "a first game waits on the desk")
	await _use_sign(NeonMap.AT_HOME["fire"][0], Words.t("act.fire"))
	await _until(func() -> bool: return _page() is LightPage)
	await _wait(0.8)
	await _click(_page().find_children("*", "Button", true, false)[2])
	await _wait(0.8)
	await _picture(to, "04-light")
	await _click(_button("This one"))
	await _wait(0.5)
	check(int(life.tent["light"]) == 2 and game.free_now(), "another light: %s" % [life.tent])
	await _use_sign(NeonMap.AT_HOME["desk"][0], Words.t("act.letter"))
	await _until(func() -> bool: return _page() is LetterView)
	await _wait(0.8)
	await _picture(to, "05-letter")
	await _click(_button("I would like that"))
	await _wait(0.5)
	await _hold(KEY_S, 0.3)
	await _use_sign(NeonMap.DOOR_IN, Words.t("act.out"))
	await _wait(0.8)
	check(not city.indoors() and city.fire > 0.9, "out, and the core burns")
	await _picture(to, "06-out")
	await _tap(KEY_2)
	await _fish(to)
	await _net(to)
	await _tap(KEY_J)
	await _wait(0.6)
	await _picture(to, "07-games")
	await _tap(KEY_A)
	await _wait(0.5)
	await _picture(to, "08-finds")
	await _tap(KEY_J)
	await _wait(0.4)
	game.save()
	var back: Life = Life.from_dict(game.file.read())
	check(back.me["name"] == "Robin" and back.finds.size() == life.finds.size() and int(back.tent["light"]) == 2, "and everything is saved")
	_end()


func _to_water() -> void:
	await _go(Vector2(0.6, -27.7))


func _look_at_water() -> void:
	await _face(Vector2(0, -1))



# ------------------------------------------------------------------ an ordinary day, with the keys
func _day(to: String) -> void:
	_watchdog(92.0)
	Engine.time_scale = 2.5
	_village()
	var life: Life = game.life
	life.clock.now = func() -> float: return 20000.0 * 86400.0 + 9.0 * 3600.0 + Time.get_ticks_msec() * 0.001
	await _wait(0.6)
	check(not life.unread().is_empty(), "a letter came in the morning")
	await _use_sign(NeonMap.DOOR, Words.t("act.in"))
	await _wait(0.6)
	if city.cat.where == "window":
		await _use_sign(Vector2(10.1, -17.5), Words.t("act.cat"))
		await _wait(1.6)
		await _picture(to, "50-cat")
		await _until(func() -> bool: return game.free_now(), true)
		await _straight(Vector2(11.5, -16.6))
		await _picture(to, "50-window")
	print("         the cat: %s" % city.cat.where)
	await _use_sign(NeonMap.AT_HOME["desk"][0], Words.t("act.letter"))
	await _until(func() -> bool: return _page() is LetterView)
	await _tap(KEY_E)
	await _wait(0.5)
	check(life.unread().is_empty() and _page() == null, "read, and the desk is dark")
	await _hold(KEY_S, 0.3)                # up from the chair
	await _wait(0.4)
	await _use_sign(NeonMap.DOOR_IN, Words.t("act.out"))
	await _wait(0.6)
	for n: int in 2:
		await _fetch("stone")
	await _talk_over(to)
	await _tap(KEY_4)
	var crack: Dictionary = game.wilds.things.filter(func(t: Dictionary) -> bool: return t["id"] == "crack")[0]
	var beside: Vector2 = game.evening._beside(crack["at"], who.at, 0.75)
	await _go(beside)
	await _face(crack["at"] - who.at)
	await _wait(0.2)
	await _picture(to, "51-crack")
	await _tap(KEY_SPACE)
	await _until(func() -> bool: return game.strip.open)
	await _wait(1.4)
	await _picture(to, "52-found")
	await _until(func() -> bool: return game.free_now(), true)
	check(life.finds.size() == 1, "from under a stone: %s" % [life.finds.keys()])
	await _use_sign(city.trees[0] + Vector2(1.75, 0.3), Words.t("act.shake"))
	await _wait(1.3)
	await _picture(to, "53-tree")
	await _until(func() -> bool: return game.free_now(), true)
	check("tree0" in life.taken, "the tree is shaken")
	await _journal(to)
	_end()


## into each of the three shops with the keys, and everything in them once:  --shops=FOLDER
## a moment from the handheld, its card, the album, the year, the compass and our own sky, all with the keys:  --moment=FOLDER
func _moment(to: String) -> void:
	_watchdog(92.0)
	Engine.time_scale = 2.5
	_village()
	var life: Life = game.life
	life.clock.now = func() -> float: return 20000.0 * 86400.0 + 17.0 * 3600.0 + Time.get_ticks_msec() * 0.001
	await _wait(0.8)
	var m: Dictionary = city.scene.of_today()
	check(not m.is_empty(), "today has a moment: %s" % m)
	await _tap(KEY_J)
	await _until(func() -> bool: return _page() is NeonJournal)
	await _wait(0.6)
	await _picture(to, "70-today")
	await _tap(KEY_E)
	await _until(func() -> bool: return city.scene.running and game.strip.open)
	await _wait(1.2)
	await _picture(to, "71-there")
	var cards: bool = false
	var t: float = 0.0
	while city.scene.running and t < 60.0:
		if _page() is CardPage:
			if not cards:
				await _wait(0.6)
				await _picture(to, "73-card")
			cards = true
			await _tap(KEY_E)
		elif _page() is LetterView:
			await _wait(0.5)
			await _click(_button("I would like that"))
		elif _page() == null and game.strip.open:
			if game.strip._side.get_child_count() > 0:
				await _picture(to, "72-question")
				await _tap(KEY_2)
			else:
				await _tap(KEY_E)
		await get_tree().process_frame
		t += get_process_delta_time()
	check(cards and m["lived"] and m["said"] == 1 and m["how"] == "wish", "lived, with a card: %s" % m)
	check(FileAccess.file_exists(game.file.folder.path_join("cards").path_join(m["picture"])) and m["picture"] != "", "there is a picture")
	check(city.scene.of_today().is_empty() and game.busy == 0 and not city.in_shot, "and we are back in the street")
	await _wait(0.4)
	var was: Vector2 = who.at
	for k: Key in [KEY_S, KEY_A, KEY_D, KEY_W]:
		await _hold(k, 0.3)
	check(who.at != was or who.busy == "", "and can walk")
	# the album and the year
	await _tap(KEY_J)
	await _until(func() -> bool: return _page() is NeonJournal)
	await _click(_button(Words.t("journal.album")))
	await _wait(0.5)
	await _picture(to, "74-album")
	await _click(_button(Words.t("journal.year")))
	await _wait(0.5)
	await _picture(to, "75-year")
	await _click(_button("○  " + Words.t("season.winter")))
	await _wait(0.3)
	check(life.settings["season"] == "winter", "winter because we want it")
	await _click(_button(Words.t("journal.compass")))
	await _wait(0.4)
	await _picture(to, "76-compass")
	for w: String in ["calm", "any", "any"]:
		await _click(_button(Words.t("compass." + w)))
		await _wait(0.3)
	await _click(_button(Words.t("compass.go")))
	await _until(func() -> bool: return city.scene.running and game.strip.open)
	await _wait(0.8)
	await _picture(to, "77-led")
	await _until(func() -> bool: return _page() is LetterView, true)
	var led: String = (_page() as LetterView).game
	check("calm" in life.finder.catalog.tags(led), "something calm: " + led)
	await _wait(0.5)
	await _click(_button("I would like that"))
	await _until(func() -> bool: return game.free_now(), true)
	# our own sky
	await _tap(KEY_J)
	await _until(func() -> bool: return _page() is NeonJournal)
	await _click(_button(Words.t("journal.games")))
	await _wait(0.5)
	await _click(_button(Words.t("act.sky")))
	await _until(func() -> bool: return _page() is SkyPage)
	await _wait(1.0)
	await _picture(to, "78-sky")
	var stars: int = life.finder.stars().size()
	check(stars == 2, "two stars: %d" % stars)
	await _tap(KEY_R)
	check(life.finder.stars().size() == stars - 1, "one is put out")
	await _wait(0.3)
	await _tap(KEY_ESCAPE)
	await _until(func() -> bool: return game.free_now(), true)
	var all: Array = life.finder.catalog.games.keys()     # and after some months
	for i: int in 17:
		life.finder.answer(all[i], "wish" if i % 3 else "no")
	game.page(SkyPage.new(life, game.sounds))
	await _until(func() -> bool: return _page() is SkyPage)
	await _wait(0.8)
	await _tap(KEY_D)
	await _tap(KEY_S)
	await _wait(0.3)
	await _picture(to, "79-sky-full")
	await _tap(KEY_ESCAPE)
	await _until(func() -> bool: return game.free_now(), true)
	_end()


## the Archive and the three festivals with the keys:  --party=FOLDER
func _party(to: String) -> void:
	_watchdog(92.0)
	Engine.time_scale = 2.5
	_village()
	var life: Life = game.life
	life.clock.now = func() -> float: return 20000.0 * 86400.0 + 14.0 * 3600.0 + Time.get_ticks_msec() * 0.001
	await _wait(0.5)
	await _use_sign(NeonMap.ARCH_DOOR, Words.t("act.archive"))
	await _wait(1.2)
	check(city.archived(), "in the Archive: %s" % who.at)
	await _picture(to, "80-hall")
	var id: String = (city.archive.get("FISH") as Array)[0] if city.archive.get("FISH") else ""
	var at: Vector2 = NeonArchive.plate(0, true)
	await _go(at)
	await _wait(0.3)
	check(_near().begins_with(Words.t("act.plate", {"name": ""})), "a plate to read: %s %s" % [_near(), id])
	await _tap(KEY_E)
	await _until(func() -> bool: return game.strip.open)
	await _picture(to, "81-plate")
	await _until(func() -> bool: return game.free_now(), true)
	await _use_sign(NeonMap.ARCH_DOOR_IN, Words.t("act.archive_out"))
	await _wait(1.2)
	check(not city.archived(), "out again")
	Feasts.choose(life, "letters")
	await _wait(0.6)
	await _use_sign(NeonFeast.STAND + Vector2(-0.45, 0.72), Words.t("act.write"))
	await _until(func() -> bool: return _page() is KindPage)
	await _wait(0.5)
	await _picture(to, "82-whom")
	for i: int in 4:
		await _tap(KEY_E)
		await _wait(0.4)
	await _picture(to, "83-letter")
	await _tap(KEY_E)
	await _until(func() -> bool: return game.free_now(), true)
	check((life.me.get("glad", []) as Array) == ["astra"], "a letter has flown off")
	await _use_sign(NeonFeast.STAND + Vector2(0.5, 0.72), Words.t("act.open"))
	await _until(func() -> bool: return game.strip._side.get_child_count() > 0, true)
	await _wait(0.3)
	await _picture(to, "84-guess")
	await _tap(KEY_1)
	await _until(func() -> bool: return game.free_now(), true)
	Feasts.choose(life, "swap")
	await _wait(0.6)
	await _use_sign(Vector2(-3.55, -6.3), Words.t("act.unpack", {"name": Cast.one("juniper")["name"]}))
	await _until(func() -> bool: return game.strip._side.get_child_count() > 0, true)
	await _wait(0.3)
	await _picture(to, "85-box")
	await _tap(KEY_1)
	await _until(func() -> bool: return game.free_now(), true)
	check((life.me.get("swap", {}).get("got", []) as Array) == ["juniper"], "their thing is ours now")
	Feasts.choose(life, "table")
	await _wait(0.6)
	await _use_sign(Vector2(1.75, 0.94), Words.t("act.feast_sit"))
	await _wait(0.5)
	check(who.busy == "sit", "we sit at the table")
	await _picture(to, "86-sit")
	await _hold(KEY_D, 0.4)
	check(who.busy != "sit", "and get up")
	_end()


func _shops(to: String) -> void:
	_watchdog(92.0)
	Engine.time_scale = 2.5
	_village()
	var life: Life = game.life
	life.clock.now = func() -> float: return 20000.0 * 86400.0 + 13.0 * 3600.0 + Time.get_ticks_msec() * 0.001
	await _wait(0.5)
	# the arcade
	await _use_sign(NeonShops.machine(1), Words.t("act.machine"))
	check(city.shop == "arcade" and city.eye.shop == -1, "in the arcade")
	await _until(func() -> bool: return _page() is LetterView)
	await _wait(0.8)
	await _picture(to, "60-machine")
	await _click(_button("I would like that"))
	await _until(func() -> bool: return game.free_now(), true)
	check(city.shops.games[1] in life.finder.memory["wish"], "this one we wish for")
	await _use_sign(NeonShops.machine(NeonShops.PLAY), Words.t("act.play"))
	await _until(func() -> bool: return _page() is HopPage)
	var p: HopPage = _page() as HopPage
	var t: float = 0.0
	while p.here < 6 and t < 40.0:
		var q: Vector3 = p.planets[p.here + 1]
		if p.flies == Vector2.ZERO and not p.home and absf(Vector2.from_angle(p.angle).angle_to(Vector2(q.x, q.y) - p.at)) < 0.25:
			await _tap(KEY_SPACE)
		await get_tree().process_frame
		t += get_process_delta_time()
	check(p.here >= 6, "six planets with the space key: %d" % p.here)
	await _picture(to, "61-hop")
	await _tap(KEY_ESCAPE)
	await _wait(0.4)
	check(game.free_now(), "and back in the arcade")
	await _use_sign(Vector2(-6.05, 5.85), Words.t("act.claw"))
	await _until(func() -> bool: return game.strip.open)
	await _wait(0.8)
	await _picture(to, "62-claw")
	await _until(func() -> bool: return game.free_now(), true)
	check(life.pockets.slots.size() > 0, "something is in the pockets")
	# the potions
	await _use_sign(NeonShops.glass(0), Words.t("act.drink.small"))
	await _wait(1.0)
	check(city.shop == "potion" and who.scale.x < 0.6, "small: %s" % who.scale.x)
	await _picture(to, "63-small")
	await _use_sign(NeonShops.glass(3), Words.t("act.drink.glow"))
	await _wait(1.0)
	await _picture(to, "64-glow")
	check(who.scale.x > 0.95, "as tall as before, and it glows")
	await _use_sign(Vector2(-5.85, -9.1), Words.t("act.kettle_big"))
	await _wait(0.5)
	check(city.shops.drunk not in ["", "glow"], "the kettle: " + city.shops.drunk)
	# the robots
	await _use_sign(Vector2(7.4, -9.5), Words.t("act.bolt"))
	await _wait(0.8)
	check(city.shop == "repair" and life.me.get("bolt") == true, "the small one is awake")
	await _use_sign(Vector2(6.5, -5.35), Words.t("act.big"))
	await _wait(0.8)
	await _picture(to, "65-big")
	await _until(func() -> bool: return game.free_now(), true)
	await _use_sign(NeonShops.STAND, Words.t("act.mirror"))
	await _until(func() -> bool: return _page() is Welcome)
	await _wait(0.8)
	await _click(_button("Fox"))
	await _wait(0.8)
	await _picture(to, "66-mirror")
	await _click(_button("That is me"))
	await _until(func() -> bool: return game.free_now())
	check(life.me["kind"] == "fox" and life.me["name"] == "Tester", "another body, the same name: %s" % [life.me["kind"]])
	await _go(Vector2(1.5, -8.0))
	await _wait(1.2)
	check(city.shop == "" and city.shops._bolt.position.distance_to(who.position) < 2.5, "out again, and the small one comes along")
	await _picture(to, "67-along")
	_end()


## through all rooms, up to the roof, and furniture moved about with the keys:  --house=FOLDER
func _house(to: String) -> void:
	_watchdog(95.0)
	Engine.time_scale = 2.5
	_village()
	var life: Life = game.life
	life.clock.now = func() -> float: return 20000.0 * 86400.0 + 21.0 * 3600.0 + Time.get_ticks_msec() * 0.001
	await _wait(0.5)
	# the stall
	await _use_sign(Vector2(6.15, -19.62), Words.t("act.stall"))
	await _until(func() -> bool: return _page() is FurnishPage)
	await _wait(0.9)
	await _picture(to, "70-stall")
	var had: int = life.me["things"].size()
	await _tap(KEY_E)
	await _wait(0.4)
	check(life.me["things"].size() == had + 1, "one piece is sent home: %d" % life.me["things"].size())
	await _tap(KEY_ESCAPE)
	await _until(func() -> bool: return game.free_now())
	# through the round door
	await _use_sign(NeonMap.DOOR, Words.t("act.in"))
	await _wait(0.6)
	await _use_sign(NeonMap.BACK_DOOR, Words.t("act.rooms"))
	await _wait(0.8)
	check(city.map.room_at(who.at) == "library", "in the library")
	await _picture(to, "71-library")
	await _use_sign(Vector2(14.05, -8.85), Words.t("act.book"))
	await _until(func() -> bool: return _page() is LetterView)
	await _wait(0.6)
	await _click(_button("I would like that"))
	await _until(func() -> bool: return game.free_now(), true)
	# the bench: put up a new piece
	await _use_sign(Vector2(13.6, -3.1), Words.t("act.bench_work"))
	await _until(func() -> bool: return _page() is FurnishPage)
	await _wait(0.6)
	await _picture(to, "72-look")
	var f: FurnishPage = _page() as FurnishPage
	had = life.me["things"].size()
	await _tap(KEY_Q)
	await _wait(0.6)
	await _tap(KEY_X)
	await _tap(KEY_X)
	await _wait(0.6)
	await _picture(to, "73-list")
	await _tap(KEY_E)
	await _wait(0.5)
	check(not f.held.is_empty() and f.held["id"] == "floorlamp", "a lamp in our hands: %s" % [f.held])
	for i: int in 3:
		await _tap(KEY_C)
	await _tap(KEY_Z)
	await _wait(0.3)
	await _picture(to, "74-hold")
	await _hold(KEY_S, 0.8)
	var n: int = 0
	while f.why_not() != "" and n < 12:
		await _hold(KEY_S if n < 6 else KEY_A, 0.15)
		n += 1
	await _tap(KEY_E)
	await _wait(0.4)
	check(life.me["things"].size() == had + 1 and f.held.is_empty(), "it stands: %d" % life.me["things"].size())
	await _picture(to, "75-stands")
	await _tap(KEY_U)
	await _wait(0.3)
	check(life.me["things"].size() == had, "and is taken back")
	await _tap(KEY_B)
	await _until(func() -> bool: return game.free_now())
	# the sign
	await _use_sign(Vector2(12.95, -3.25), Words.t("act.sign"))
	await _until(func() -> bool: return _page() is SignPage)
	await _wait(0.5)
	for i: int in 6:
		await _tap(KEY_BACKSPACE)
	await _type("My nest")
	await _wait(0.5)
	await _picture(to, "76-sign")
	await _tap(KEY_ENTER)
	await _until(func() -> bool: return game.free_now())
	check(life.me["sign"]["words"] == "MY NEST", "our own sign: %s" % [life.me["sign"]])
	# the gallery
	await _use_sign(NeonHouse.picture_at(1), Words.t("act.picture"))
	await _until(func() -> bool: return _page() is LetterView)
	await _wait(0.5)
	await _picture(to, "77-picture")
	await _tap(KEY_ESCAPE)
	await _until(func() -> bool: return game.free_now(), true)
	# the roof
	await _use_sign(NeonMap.ROOF_STAIRS, Words.t("act.roof"))
	await _wait(0.8)
	check(city.upstairs() and absf(who.position.y - NeonMap.FLOOR_ROOF) < 0.1, "on the roof")
	await _picture(to, "78-roof")
	var grows: String = life.me["beds"][1]
	await _use_sign(NeonHouse.bed_at(1), Words.t("act.bed_garden"), true)
	await _wait(0.8)
	check(life.me["beds"][1] != grows, "something else grows: " + life.me["beds"][1])
	await _use_sign(Vector2(13.55, -4.15), Words.t("act.telescope"), true)
	await _wait(1.0)
	await _until(func() -> bool: return _page() is SkyPage, true)
	await _wait(0.5)
	await _picture(to, "79-telescope")
	await _tap(KEY_ESCAPE)
	await _until(func() -> bool: return game.free_now(), true)
	await _use_sign(NeonMap.ROOF_DOOR, Words.t("act.down"), true)
	await _wait(0.6)
	check(not city.upstairs() and city.map.room_at(who.at) == "workshop", "down again")
	await _go(Vector2(12.0, 10.4))
	await _picture(to, "80-own")
	await _use_sign(NeonMap.BACK_DOOR_IN, Words.t("act.back"))
	await _wait(0.6)
	check(city.map.room_at(who.at) == "home", "and back by the fire")
	game.save()
	var back: Life = Life.from_dict(game.file.read())
	check(back.me["things"].size() == life.me["things"].size() and back.me["sign"]["words"] == "MY NEST", "everything is saved")
	_end()


## how we sit on everything one can sit on, seen from the side:  --seats=FOLDER
func _seats(to: String) -> void:
	_village()
	_still()
	game.hud.hide()
	_weather()
	var side: Camera3D = Camera3D.new()
	city.add_child(side)
	side.fov = 42.0
	side.look_at_from_position(Vector3(11.9, 1.3, 13.1), Vector3(12.8, 0.75, 10.5))
	for id: String in NeonHouse.catalogue():
		var row: Dictionary = NeonHouse.catalogue()[id]
		if row["does"] != "sit":
			continue
		who.busy = ""
		game.life.me["things"] = [{"id": id, "x": 12.8, "z": 10.5, "turn": 3, "dye": 1, "up": 0, "on": true}]
		city.house.build()
		_put(["own", 11.4, 10.5, 0.0, 0, 1])
		city.house._do(game.life.me["things"][0], city.house._nodes[0])
		await _rest(24)
		side.make_current()
		await _picture(to, id)
	folder = ""
	_end()


func _own_pages() -> Array[Page]:
	var p: LightPage = LightPage.new(game.life, game.sounds)
	p.colours = NeonWorld.LIGHTS
	return [p, SignPage.new(game.life, game.sounds), FurnishPage.new(game.life, game.sounds, city.house, true), FurnishPage.new(game.life, game.sounds, city.house)]


## what comes out of the speakers at each place, written down as sound:  --sound=FOLDER --audio-driver Dummy
func _sound(to: String) -> void:
	_watchdog(80.0)
	_village()
	var rec: AudioEffectRecord = AudioEffectRecord.new()
	AudioServer.add_bus_effect(0, rec)
	var city: NeonWorld = world as NeonWorld
	var hood: Array = [["noodles-noon", 12.0, Vector2(-2.5, 0.0), 0.0], ["square-evening", 18.0, Vector2(0.0, -13.0), 0.0], ["canal-night", 23.0, Vector2(0.0, -27.0), 0.0], ["street-rain", 23.0, Vector2(0.0, 4.0), 1.0], ["house-rain", 23.0, Vector2(12.0, -17.0), 1.0], ["the-line", 23.0, Vector2(0.0, 0.0), 0.0]]
	for h: Array in hood:
		_hour(h[1])
		world.who.at = h[2]
		game.sounds.hush(0.05)
		await _wait(0.4)
		game.sounds._pause = 0.0
		for i: int in 40:
			world.sky.x = h[3]
			if i == 8:
				rec.set_recording_active(true)
				city.air.line_in = 0.0 if h[0] == "the-line" else 99.0
			await _wait(0.2 if h[0] != "the-line" else 0.4)
		rec.set_recording_active(false)
		rec.get_recording().save_to_wav(to.path_join(h[0] + ".wav"))
	_end()


## two days one after the other, with the keys, each with an evening and a bed:  --two=FOLDER
func _two(to: String) -> void:
	_watchdog(150.0)
	Engine.time_scale = 3.0
	_village()
	var life: Life = game.life
	life.clock.now = func() -> float: return 20000.0 * 86400.0 + 9.0 * 3600.0 + Time.get_ticks_msec() * 0.001
	await _wait(0.6)
	for day: int in 2:
		var finds: int = life.finds.size()
		var began: int = life.days
		if not city.indoors():
			await _use_sign(NeonMap.DOOR, Words.t("act.in"))
			await _wait(0.6)
		check(not life.unread().is_empty(), "day %d: a letter on the desk" % (day + 1))
		await _use_sign(NeonMap.AT_HOME["desk"][0], Words.t("act.letter"))
		await _until(func() -> bool: return _page() is LetterView)
		await _wait(0.6)
		await _click(_button("I would like that"))
		await _wait(0.5)
		await _hold(KEY_S, 0.3)
		await _wait(0.4)
		await _use_sign(NeonMap.DOOR_IN, Words.t("act.out"))
		await _wait(0.6)
		await _fetch("stone")
		await _tap(KEY_4)
		var crack: Dictionary = game.wilds.things.filter(func(t: Dictionary) -> bool: return t["id"] == "crack")[0]
		await _go(game.evening._beside(crack["at"], who.at, 0.75))
		await _face(crack["at"] - who.at)
		await _wait(0.2)
		await _tap(KEY_SPACE)
		await _until(func() -> bool: return game.strip.open)
		await _until(func() -> bool: return game.free_now(), true)
		check(life.taken.size() >= 2 and life.finds.size() >= maxi(1, finds), "day %d: found: %s" % [day + 1, life.finds.keys()])
		await _use_sign(city.trees[0] + Vector2(1.75, 0.3), Words.t("act.shake"))
		await _wait(1.0)
		await _until(func() -> bool: return game.free_now(), true)
		check("tree0" in life.taken, "day %d: the tree is shaken" % (day + 1))
		for h: float in [13.0, 17.0, 20.0, 22.5]:                # the hours go by and everybody goes about their day
			life.clock.shift += fposmod(h - life.clock.hour(), 24.0) * 3600.0
			await _wait(4.0)
			check(absf(world.hour - h) < 0.2, "day %d, %.1f o'clock: %.2f" % [day + 1, h, world.hour])
			var all: Array = game.company.folks.values()
			for a: Neighbour in all:
				for b: Neighbour in all:
					if a.id < b.id and not a.inside and not b.inside and a.there() and b.there():      # who walks may brush past somebody in a narrow place
						check(a.at.distance_to(b.at) > 0.4, "%s and %s do not stand in each other at %.1f" % [a.id, b.id, h])
			await _picture(to, "%d-%d" % [day + 1, int(h)])
		await _use_sign(NeonMap.DOOR, Words.t("act.in"))
		await _wait(0.8)
		await _use_sign(NeonMap.STAIRS, Words.t("act.loft"))
		await _wait(0.8)
		await _straight(Vector2(12.6, -17.0))
		await _use_sign(Vector2(12.75, -18.7), Words.t("act.bed"), true)
		await _until(func() -> bool: return game.strip.open and game.strip._side.get_child_count() > 0)
		await _tap(KEY_1)
		await _wait(4.0)
		await _until(func() -> bool: return game.busy == 0)
		await _wait(0.6)
		check(absf(world.hour - 7.5) < 0.3 and life.days == began + 1, "morning, day %d: %.2f" % [life.days + 1, world.hour])
		check(life.taken.is_empty() and not game.wilds.things.is_empty(), "new things lie about")
		await _straight(Vector2(12.6, -17.0))
		await _use_sign(NeonMap.STAIRS_UP, Words.t("act.down"), true)
		await _wait(0.8)
	var back: Life = Life.from_dict(game.file.read())
	check(back.days == life.days and back.finds.size() == life.finds.size() and (back.finder.memory["wish"] as Array).size() == 2, "both days are saved: %d days, %d finds, wishes %s" % [back.days, back.finds.size(), back.finder.memory["wish"]])
	_end()
