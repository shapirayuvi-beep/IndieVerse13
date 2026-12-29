class_name Game
extends Node
## Holds everything together: reads the village, lets time pass, listens to the keys, saves. What happens is told in the parts:
## Hands (tools and finds), Company (neighbours), Evening (the first evening)

const SAVE_EVERY: float = 60.0
const SITTING: float = 6.0             ## on the first evening time runs faster for those who sit and look into the fire

var life: Life
var world: World
var hud: Hud
var strip: Strip
var sounds: Sounds
var wilds: Wilds
var hands: Hands
var company: Company
var evening: Evening
var file: SaveFile
var busy: int = 0                      ## while this is above nought nobody walks and time stands still
var fast: float = 1.0                  ## tests let the first evening pass sooner
var _saved: float = 0.0
var _seat: Vector2 = Vector2.INF


func _ready() -> void:
	TranslationServer.set_locale("en")
	get_tree().auto_accept_quit = false
	Keys.set_up()
	Sounds.make_buses()
	sounds = Sounds.new()
	add_child(sounds)
	world = World.new()
	world.hour = 18.7
	add_child(world)
	hud = Hud.new()
	hud.eye = world.eye
	add_child(hud)
	strip = Strip.new()
	strip.sounds = sounds
	add_child(strip)
	world.who.stepped.connect(func(soft: bool) -> void: sounds.play("step_%s%d" % ["soft" if soft else "hard", randi() % 3], -17.0, randf_range(0.92, 1.08)))
	var args: PackedStringArray = OS.get_cmdline_user_args()
	file = SaveFile.new("user://village" if args.is_empty() else "user://test_village")      # a test never touches a real village
	if not args.is_empty():
		var t: Node = (load("res://tests/tour.gd") as GDScript).new()
		t.set("game", self)
		t.set("args", args)
		add_child(t)
		return
	open_title()


func open_title() -> void:
	var old: Dictionary = file.read()
	world.who.hide()
	hud.hide()
	look(world.on_land(World.FIRE, 0.4), Vector2(20.0, 11.0))
	world.eye.look = world.eye.close
	var t: Title = Title.new(sounds, file.told, not old.is_empty())
	add_child(t)
	var how: String = await t.chosen
	if how == "leave":
		get_tree().quit()
		return
	await hud.dark(true, 0.7)
	t.queue_free()
	if how == "new":
		file.begin_anew()
		begin(new_village())
	else:
		begin(Life.from_dict(old))
	await hud.dark(false, 1.0)


static func new_village() -> Life:
	var l: Life = Life.new()
	l.clock.story = Clock.FIRST
	return l


## puts this village into the world
func begin(l: Life) -> void:
	life = l
	look_away()
	world.who.wear(life.me["kind"], life.me["coat"], life.me["scarf"])
	world.who.at = life.at
	world.who.show()
	hud.show()
	settings()
	wilds = Wilds.new(world, life)
	world.add_child(wilds)
	hands = Hands.new(self)
	add_child(hands)
	wilds.picked = hands.pick
	wilds.startled.connect(func(_id: String) -> void: sounds.play("rustle", -20.0, 1.5))
	if not life.tent.is_empty():
		world.put_tent(Vector2(life.tent["x"], life.tent["z"]), life.tent["turn"])
		home_acts()
	company = Company.new(self)
	add_child(company)
	evening = Evening.new(self)
	add_child(evening)
	_places()
	_pass_time(0.0)
	life.morning()
	wilds.lay_out()
	evening.set_up()
	company.day_begins()
	world.who._show(0.0)
	world.eye.jump(world.who.position)


func settings() -> void:
	sounds.loud(life.settings)
	Eye.round_ = life.settings["bend"]
	Paper.big = life.settings["text"]


func free_now() -> bool:
	return busy == 0 and not hands.doing and hands.fishing == null


# ------------------------------------------------------------------ every moment
func _process(dt: float) -> void:
	dt = minf(dt, 0.1)
	sounds.music(world.hour, dt)
	if evening == null:
		return
	_pass_time(dt)
	_walk(dt)
	wilds.live(dt)
	hands.live(dt)
	company.live(dt)
	evening.live(dt)
	var a: World.Act = world.nearest_act() if free_now() and not evening.carrying else null
	if evening.carrying and busy == 0:
		hud.sign_at(evening.sign(), evening.ghost.position + Vector3(0, 1.9, 0), "E   " if evening.fits else "")
	elif a:
		hud.sign_at(a.what.call(), world.on_land(a.at, a.high))
	else:
		hud.sign_at("", Vector3.ZERO)
	hud.talking = busy > 0
	hud.note(evening.note() if life.settings["hints"] else "")
	if world.box:
		var flag: Node3D = world.box.find_child("flag", true, false)
		flag.rotation.x = lerp_angle(flag.rotation.x, 0.0 if not life.unread().is_empty() else PI * 0.5, 1.0 - exp(-dt * 4.0))
	_saved += dt
	if _saved > SAVE_EVERY and free_now():
		save()


func _pass_time(dt: float) -> void:
	if busy == 0:
		var rest: bool = world.who.busy == "sit" and life.step in ["oswin", "comet"]
		life.clock.tick(dt * fast * (SITTING if rest else 1.0))
	world.hour = life.clock.hour()
	world.sky = Weather.at(life.village, life.clock)
	hud.hour(world.hour, sky_name())
	if dt > 0.0 and life.clock.story < 0.0 and free_now() and life.morning():
		wilds.lay_out()
		hud.tell(Words.t("morning", {"n": life.days + 1}))
		save()


func sky_name(later: float = 0.0) -> String:
	if life.clock.story >= 0.0:
		return "soft rain" if world.sky.x > 0.2 else ("clouds" if world.sky.y > 0.4 else "clear")
	return Weather.kind(life.village, floori((life.clock.seconds() + later) / Weather.BLOCK))


func _walk(dt: float) -> void:
	var push: Vector2 = Vector2.ZERO
	if busy == 0 and not hands.doing:
		push = Input.get_vector("left", "right", "up", "down")
		if Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
			var to: Vector2 = get_viewport().get_mouse_position() - world.eye.on_screen(world.who.position)
			push = to.limit_length(120.0) / 120.0 if to.length() > 26.0 else Vector2.ZERO
	world.who.walk(world.eye.on_map(push), Input.is_action_pressed("run"), dt)


func _unhandled_input(e: InputEvent) -> void:
	if evening == null or e.is_echo():
		return
	if e.is_action_released("use") or (e is InputEventMouseButton and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT and not e.is_pressed()):
		hands.release()
		return
	if busy > 0 or not e.is_pressed():
		return
	if e.is_action("turn_left") or e.is_action("turn_right"):
		world.eye.turn += 1 if e.is_action("turn_right") else -1
	elif e.is_action("tilt"):
		world.eye.level = (world.eye.level + 1) % Eye.HEIGHTS.size()
	elif e.is_action("help"):
		hud.flip_help()
	elif hands.doing:
		return
	elif e.is_action("use") or (e is InputEventMouseButton and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT):
		hands.press()
	elif hands.fishing:
		if e.is_action("act"):
			hands.press()
	elif e.is_action("act"):
		if evening.carrying:
			evening.place()
			return
		var a: World.Act = world.nearest_act()
		if a:
			a.run.call()
	elif evening.carrying:
		return
	elif e.is_action("next_tool"):
		hands.next()
	elif e.is_action("tool1") or e.is_action("tool2") or e.is_action("tool3") or e.is_action("tool4"):
		for i: int in 4:
			if e.is_action("tool%d" % (i + 1)) and i <= life.tools.size():
				hands.take("" if i == 0 else life.tools[i - 1])
	elif e.is_action("pockets"):
		page(PocketsPage.new(life, sounds))
	elif e.is_action("journal"):
		var j: Journal = Journal.new(life, sounds)
		j.sky = sky_name()
		j.later = sky_name(Weather.BLOCK)
		page(j)
	elif e.is_action("leave"):
		menu()


## a sheet over the world; gives what it closes with
func page(p: Page) -> Variant:
	busy += 1
	hud.sign_at("", Vector3.ZERO)
	add_child(p)
	var got: Variant = await p.closed
	busy -= 1
	return got


func menu() -> void:
	var m: Menu = Menu.new(life, sounds)
	m.changed.connect(settings)
	var got: Variant = await page(m)
	save()
	if got is String and got == "quit":
		get_tree().quit()


func save() -> void:
	if life == null or evening == null:
		return
	_saved = 0.0
	life.at = world.who.at
	if not file.write(life.to_dict()):
		push_warning("the village could not be saved")


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		save()
		get_tree().quit()


# ------------------------------------------------------------------ the eye
func look(at: Vector3, pose: Vector2 = Vector2(27.0, 7.2)) -> void:
	world.eye.close = at
	world.eye.pose = pose


func look_away() -> void:
	world.eye.close = Vector3.INF


func wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


# ------------------------------------------------------------------ places where one can do something
func _places() -> void:
	var seat: Vector2 = Vector2(20.92, 28.3)
	world.add_act(Vector2(21.4, 28.4), func() -> String: return Words.t("act.sit") if world.who.busy != "sit" and life.reached("wood") and life.pockets.count("branch") * int(life.step == "wood") == 0 else "", sit.bind(seat, PI * 0.5), 1.1, 1.0)
	world.add_act(Vector2(38.9, 29.5), func() -> String: return Words.t("act.bench") if world.who.busy != "sit" else "", sit.bind(Vector2(38.42, 29.32), deg_to_rad(250.0)), 1.3, 1.2)
	world.add_act(World.FIRE + Vector2(0.0, 0.9), func() -> String: return Words.t("act.wood") if life.reached("wood") and life.pockets.count("branch") > 0 and world.fire < 1.15 else "", evening.feed, 1.5, 1.3)
	world.add_act(Vector2(24.4, 9.0), func() -> String: return Words.t("act.probe"), tell_of.bind("probe"), 1.7, 1.6)
	world.add_act(Vector2(9.0, 33.0), func() -> String: return Words.t("act.ship") if life.reached("wood") else "", tell_of.bind("ship"), 2.0, 1.9)
	for i: int in world.trees.size():
		world.add_act(world.trees[i], func() -> String: return Words.t("act.shake") if life.reached("wood") and "tree%d" % i not in life.taken else "", hands.shake.bind(i), 1.15, 1.5)


func sit(at: Vector2, towards: float) -> void:
	world.who.at = at
	world.who.act("sit", towards)
	sounds.play("rustle", -20.0, 0.8)


## one line about a thing, every time the next one
func tell_of(key: String) -> void:
	busy += 1
	var all: PackedStringArray = Words.pages(key)
	var n: int = int(life.settings.get("told_" + key, 0))
	life.settings["told_" + key] = n + 1
	await strip.say("", all[n % all.size()])
	strip.close()
	busy -= 1


func home_acts() -> void:
	var at: Vector2 = Vector2(life.tent["x"], life.tent["z"])
	var turn: float = life.tent["turn"]
	world.add_act(World.tent_door(at, turn), func() -> String: return Words.t("act.tent") if life.reached("bed") else "", bed, 1.0, 1.5)
	world.add_act(World.box_at(at, turn), func() -> String: return Words.t("act.box") if life.reached("over") else "", open_box, 1.1, 1.35)


func open_box() -> void:
	var l: Dictionary = life.unread()
	if l.is_empty():
		tell_of("letter.none")
		return
	sounds.play("creak", -16.0, 1.5)
	await read(l)
	save()


## opens a letter; it stays in the box when the answer is "not now"
func read(l: Dictionary, from: String = "", words: String = "") -> String:
	var v: LetterView = LetterView.new(life, sounds)
	v.game = l["game"]
	v.why = l["why"]
	v.surprise = l["surprise"]
	v.from = from
	v.words = words
	var how: String = await page(v)
	l["answer"] = how
	l["read"] = how != "later"
	if how != "later":
		hud.tell(Words.t("letter.wished" if how == "wish" else "letter.nope"), "letter")
	return how


# ------------------------------------------------------------------ sleep
func bed() -> void:
	busy += 1
	var first: bool = life.step != "over"
	var until: float = 7.5
	if first:
		var n: int = await strip.say("", Words.t("bed.ask.first"), [Words.t("bed.morning"), Words.t("bed.no")])
		until = 7.5 if n == 0 else -9.0
	else:
		var n: int = await strip.say("", Words.t("bed.ask"), [Words.t("bed.morning"), Words.t("bed.evening"), Words.t("bed.real"), Words.t("bed.no")])
		until = [7.5, 18.5, -1.0, -9.0][n]
	strip.close()
	if until > -9.0:
		sounds.play("to_bed", -9.0)
		await hud.dark(true, 1.3, (Words.pages("bed.dream") as Array).pick_random())
		if first:
			life.step = "over"
		life.clock.sleep(until)
		_pass_time(0.0)
		if life.morning():
			wilds.lay_out()
		company.day_begins()
		var turn: float = life.tent["turn"]
		world.who.at = World.tent_door(Vector2(life.tent["x"], life.tent["z"]), turn) + Vector2(sin(turn), cos(turn)) * 0.3
		world.who.act("idle", turn)
		world.wet = 1.0 if world.sky.x > 0.1 else 0.0
		await wait(2.4)
		await hud.dark(false, 1.6)
		if world.hour < 12.0:
			hud.tell(Words.t("morning", {"n": life.days + 1}), "", 3.6)
		save()
	busy -= 1
