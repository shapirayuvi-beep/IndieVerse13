extends "res://tests/tour.gd"
## Looks at the city without anybody at the keyboard. Everything here lives in user://test_neon_…
##   -- --shots=FOLDER [--only=a,b] [--hours=12,22] [--rain=0.8] [--high]     -- --bench     -- --walk=FOLDER     -- --title=FOLDER

const SIGHTS: Array[Array] = [          ## name, x, z, facing, turn, level
	["street", 0.4, 7.6, PI, 0, 1], ["noodles", -2.2, 1.6, -1.9, -1, 1], ["mid", 0.6, -2.0, PI, 0, 2], ["square", 0.8, -11.6, PI, 0, 1], ["edge", 0.0, -21.8, PI, 0, 1], ["back", 0.3, -4.0, 0.0, 6, 1],
	["cat_core", 0.0, -12.0, PI, 0, 0, Vector3(3.0, 1.25, -17.0), Vector3(1.33, 0.6, -16.55)], ["cat_counter", 0.0, -5.0, PI, 0, 0, Vector3(-2.6, 1.8, -1.6), Vector3(-4.2, 1.2, -2.7)], ["cat_window", 12.9, -16.4, -1.0, 0, 0, Vector3(10.7, 1.45, -16.5), Vector3(9.4, 0.85, -17.6)], ["fish", 3.0, -27.4, PI, 0, 0, Vector3(0.0, 0.9, -27.6), Vector3(0.0, -1.75, -30.4)],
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


# ------------------------------------------------------------------ the first evening of the city, with the keys
func _home() -> Dictionary:
	return {"x": NeonMap.DOOR.x, "z": NeonMap.DOOR.y, "turn": 0.0, "light": 1}


func _middle() -> Vector2:
	return Vector2(2.6, -12.4)


## which keys lead that way, as the eye stands now
func _steer(d: Vector2) -> void:
	var e: NeonEye = city.eye as NeonEye
	if d == Vector2.ZERO:
		super(d)
	elif e.room >= 0:
		super(Vector2(d.y, -d.x) * (1.0 if e.room != 1 else -1.0))
	else:
		super(d.rotated(e._yaw))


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


func _from_land(to: String) -> void:
	var life: Life = game.life
	await _wait(1.4)
	await _picture(to, "01-cubes")
	await _wait(1.9)
	await _picture(to, "02-together")
	await _until(func() -> bool: return game.strip.open)
	await _wait(2.5)
	await _picture(to, "03-hello")
	await _until(func() -> bool: return _page() is Welcome, true)
	await _wait(1.0)
	await _type("Robin")
	await _tap(KEY_ENTER)
	await _type("Teapot")
	await _click(_button("Bear"))
	await _click(_button("Cube"))
	await _click(_button("Fox"))
	await _wait(1.2)
	await _picture(to, "04-who")
	await _click(_button("That is me"))
	await _until(func() -> bool: return life.step == "tent", true)
	check(life.me["name"] == "Robin" and life.me["village"] == "Teapot" and life.me["kind"] == "fox", "a name, a street and a body: %s" % [life.me])
	await _use_sign(NeonMap.DOOR, Words.t("act.key"))
	await _until(func() -> bool: return _page() is LightPage)
	await _wait(1.5)
	await _picture(to, "05-key")
	var colours: Array[Node] = _page().find_children("*", "Button", true, false)
	await _click(colours[2])
	await _wait(1.2)
	await _picture(to, "06-light")
	await _click(_button("This one"))
	await _until(func() -> bool: return life.step == "wood", true)
	check(city.ours and int(life.tent["light"]) == 2, "the house is ours: %s" % [life.tent])
	for n: int in 3:
		await _fetch("branch")
	check(life.pockets.count("branch") >= 3, "three sparks in the pocket: %d" % life.pockets.count("branch"))
	await _go(NeonWorld.CORE + Vector2(0.0, 2.12))
	await _face(Vector2(0, -1))
	await _picture(to, "07-core-before")
	for n: int in 3:
		check(_near() == Words.t("act.wood"), "a spark can be given: " + _near())
		await _tap(KEY_E)
		await _wait(1.4)
		await _until(func() -> bool: return game.busy == 0 or life.wood == 3, true)
	await _wait(0.6)
	await _until(func() -> bool: return not city.shot.is_empty(), true)
	await _wait(2.0)
	await _picture(to, "08-awake")
	await _until(func() -> bool: return game.company.folks.has("pixel") and game.strip.open)
	await _wait(1.5)
	await _picture(to, "09-pixel")
	await _until(func() -> bool: return life.step == "heron", true)
	check(city.fire > 0.95 and city.street.lit > 0.95, "the core burns and the lanterns with it: %.2f" % city.fire)
	var seat: Vector2 = Vector2.from_angle(1.5 / 8.0 * TAU)
	await _use_sign(NeonWorld.CORE + seat * 2.15, Words.t("act.sit"))
	await _wait(1.0)
	check(who.busy == "sit", "sitting at the core: " + who.busy)
	await _picture(to, "10-sit")
	await _until(func() -> bool: return city.homes.has("heron"), true)
	await _wait(2.6)
	await _picture(to, "11-boat")
	await _wait(2.6)
	await _picture(to, "12-moored")
	await _until(func() -> bool: return game.strip.open and game.busy > 0)
	await _wait(2.0)
	await _picture(to, "13-heron")
	await _until(func() -> bool: return life.step == "oswin", true)
	check("rod" in life.tools and who.tool == "rod", "Heron gave us a rod")
	await _fish(to)


func _to_water() -> void:
	await _go(Vector2(0.6, -27.7))


func _look_at_water() -> void:
	await _face(Vector2(0, -1))


func _from_oswin(to: String) -> void:
	var life: Life = game.life
	game.fast = 14.0
	await _until(func() -> bool: return city.homes.has("oswin"))
	game.fast = 1.0
	await _wait(1.8)
	await _picture(to, "20-bus-falls")
	await _wait(3.3)
	await _picture(to, "21-bus")
	await _until(func() -> bool: return game.strip.open and game.busy > 0)
	await _wait(2.0)
	await _picture(to, "22-oswin")
	await _until(func() -> bool: return life.step == "comet", true)
	check("net" in life.tools, "Oswin gave us a net")
	await _net(to)


func _from_comet(to: String) -> void:
	var life: Life = game.life
	await _use_sign(NeonMap.DOOR, Words.t("act.in"))       # we are at home when it happens: nothing begins without us
	game.fast = 14.0
	await _until(func() -> bool: return game.evening.note() == Words.t("note.out"))
	await _wait(0.6)
	check(game.evening._ground == null and city.indoors(), "it waits until we come out")
	await _picture(to, "30-waits")
	await _use_sign(NeonMap.DOOR_IN, Words.t("act.out"))
	game.fast = 1.0
	await _until(func() -> bool: return game.evening._ground != null)
	await _wait(2.3)
	await _picture(to, "31-falls")
	await _wait(0.95)
	await _picture(to, "32-stone")
	await _until(func() -> bool: return life.step == "dig", true)
	check("spade" in life.tools and who.tool == "spade", "Old Ember gave us the hook")
	await _go(NeonEvening.FELL + Vector2(0.0, 0.95))
	await _face(Vector2(0, -1))
	await _wait(3.0)
	await _picture(to, "33-round")
	await _tap(KEY_SPACE)
	await _until(func() -> bool: return life.step == "letter", true)
	await _wait(0.5)
	await _picture(to, "34-box")
	check(_near() == Words.t("act.open"), "the box: " + _near())
	await _tap(KEY_E)
	await _wait(1.2)
	await _picture(to, "35-card")
	await _until(func() -> bool: return _page() is LetterView)
	await _wait(1.0)
	await _picture(to, "36-letter")
	await _click(_button("I would like that"))
	await _until(func() -> bool: return life.step == "bed", true)
	check((life.finder.memory["wish"] as Array).size() == 1, "one game to wish for: %s" % [life.finder.memory["wish"]])
	await _use_sign(NeonMap.DOOR, Words.t("act.in"))
	await _wait(0.8)
	await _use_sign(NeonMap.STAIRS, Words.t("act.loft"))
	await _wait(0.8)
	await _straight(Vector2(12.6, -17.0))
	_rest_mouse(Vector2(1150, 656))
	await _use_sign(Vector2(12.75, -18.7), Words.t("act.bed"), true)
	await _until(func() -> bool: return game.strip.open)
	await _wait(1.2)
	await _picture(to, "37-bed")
	await _until(func() -> bool: return life.step == "over", true)
	await _until(func() -> bool: return game.busy == 0)
	await _wait(1.0)
	await _picture(to, "38-morning")
	check(absf(world.hour - 7.5) < 0.2 and life.days == 1, "it is half past seven on day %d: %.2f" % [life.days + 1, world.hour])
	check(not life.unread().is_empty() and city._letter.visible, "a letter waits on the desk")
	var back: Life = Life.from_dict(game.file.read())
	check(back.step == "over" and back.me["name"] == "Robin" and back.finds.size() == life.finds.size(), "and everything is saved")
	await _straight(Vector2(12.6, -17.0))
	await _use_sign(NeonMap.STAIRS_UP, Words.t("act.down"), true)
	await _wait(0.8)
	await _use_sign(NeonMap.AT_HOME["desk"][0], Words.t("act.letter"))
	await _until(func() -> bool: return _page() is LetterView)
	await _wait(0.8)
	await _picture(to, "39-desk")
	await _click(_button("Not for me"))
	await _wait(0.5)
	check(life.unread().is_empty() and not city._letter.visible, "read, and the desk is dark")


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


func _own_pages() -> Array[Page]:
	var p: LightPage = LightPage.new(game.life, game.sounds)
	p.colours = NeonWorld.LIGHTS
	return [p]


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
					if a.id < b.id and not a.inside and not b.inside:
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
