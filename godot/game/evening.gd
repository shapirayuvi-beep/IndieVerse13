class_name Evening
extends Node
## The first evening, one thing after the other. Every step is done when it is written down in life.step, so it can go on after a break.

const PAD: Vector2 = Vector2(9.0, 31.4)
const COMET: Vector2 = Vector2(19.4, 40.4)
const WOOD: int = 3

var g: Game
var life: Life
var land: World                        ## the meadow, when this evening happens there
var carrying: bool = false             ## the tent goes before us until it has a place
var ghost: Node3D
var fits: bool = false
var _look_again: float = 0.0
var _running: bool = false             ## a scene plays
var _sat: float = 0.0
var _since: float = 0.0                ## seconds since the last step
var _ground: Node3D                    ## the comet, then its box
var _glow: OmniLight3D


func _init(game: Game) -> void:
	g = game
	life = game.life
	land = game.world as World


## who is here already, when a village is opened
func set_up() -> void:
	g.world.fire = [0.28, 0.28, 0.28 + 0.27 * life.wood][mini(Life.EVENING.find(life.step), 2)] if life.wood < WOOD else 1.0
	var ember: Neighbour = g.company.come("ember", _first_place() if life.step == "land" else g.world.spot("keeper")[0] as Vector2)
	ember.held = life.step == "land"
	if life.reached("oswin"):
		_moved_in("heron")
	if life.reached("comet"):
		_moved_in("oswin")
	if life.step == "land":
		_land()
	elif life.step == "tent":
		_carry()
	elif life.step == "dig":
		_lay("comet", 0.0)
	elif life.step == "letter":
		_lay("comet_box", 0.0)
		_box_act()


## where Old Ember waits for us, and where the thing from the sky comes down
func _first_place() -> Vector2:
	return Vector2(8.3, 35.5)


func fell() -> Vector2:
	return COMET


## can something begin now, where we are?
func _may() -> bool:
	return true


## where somebody waits who cannot come to us
func _porch() -> Vector2:
	return g.world.home_door()


func _moved_in(id: String) -> void:
	g.world.bring_home(id)
	var now: Array = Cast.now(id, g.world.hour, false)
	g.company.come(id, Vector2(Cast.one(id)["home"][0], Cast.one(id)["home"][1])).jump(now[0], now[1])


func to(step: String) -> void:
	life.step = step
	_since = 0.0
	g.save()


func note() -> String:
	if _running or not Words.table().has("note." + life.step):
		return ""
	return Words.t("note." + life.step, {"n": life.wood})


func live(dt: float) -> void:
	if carrying:
		_show_tent(dt)
	if _glow and _ground:
		_glow.position = g.world.eye.bent(_ground.position + Vector3(0, 0.5, 0))
	if life.step == "over":
		g.world.fire = move_toward(g.world.fire, 0.95, dt * 0.0012)
		return
	if _running or not g.free_now():
		return
	_since += dt * g.fast
	_sat = _sat + dt if g.world.who.busy == "sit" else 0.0
	if life.step == "heron" and (_since > 25.0 or _sat > 5.0) and _may():
		_heron()
	elif life.step == "oswin" and life.clock.story >= 18.55 and _may():
		_oswin()
	elif life.step == "comet" and life.clock.story >= 20.8 and _may():
		_comet()


# ------------------------------------------------------------------ small helpers of a scene
func _scene() -> void:
	_running = true
	g.busy += 1


func _done() -> void:
	g.strip.close()
	g.look_away()
	g.busy -= 1
	_running = false


func _say(who: String, key: String, from: int = 0, till: int = 99) -> void:
	var all: PackedStringArray = Words.pages(key, {"name": life.me["name"]})
	for i: int in range(from, mini(till, all.size())):
		await g.strip.say(who, all[i])


## one of the two small ones calls something
func _squeak(i: int, key: String) -> void:
	var left: float = 2.6
	g.sounds.play("hum_glass", -10.0, 1.9 + 0.3 * i, "Voices")
	while left > 0.0:
		left -= get_process_delta_time()
		g.hud.bubble("small%d" % i, Words.t(key), g.company.folks["ember"].small(i) + Vector3(0, 0.75, 0))
		await get_tree().process_frame
	g.hud.bubble("small%d" % i, "", Vector3.ZERO)


## somebody new walks up to us; we may go on doing what we do meanwhile
func _comes_to_us(n: Neighbour) -> void:
	n.held = true
	var waited: float = 0.0
	while n.at.distance_to(g.world.who.at) > 1.75 or not g.free_now() or not _may():
		n.go_to(_beside(g.world.who.at, n.at, 1.2) if _may() else _porch(), "idle")
		await g.wait(0.4)
		if not _may():
			continue
		waited += 0.4 * g.fast
		if waited > 30.0 and g.free_now():        # they must not lose their way
			n.at = _beside(g.world.who.at, n.at, 1.4)
			break
	n.stay()


## a free place next to p, on the side of whoever comes
func _beside(p: Vector2, from: Vector2, far: float) -> Vector2:
	var a: float = (from - p).angle()
	for turn: float in [0.0, 0.5, -0.5, 1.0, -1.0, 1.6, -1.6, 2.4, -2.4, PI]:
		var q: Vector2 = p + Vector2.from_angle(a + turn) * far
		if g.world.paths.is_open(q, 0.28):
			return q
	return from


# ------------------------------------------------------------------ 1. landing
func _land() -> void:
	_scene()
	var w: Place = g.world
	var ship: Node3D = land.ship
	var low: float = ship.position.y
	w.who.hide()
	w.who.at = Vector2(10.2, 35.2)
	g.look(w.on_land(PAD, 1.6), Vector2(17.0, 13.0))
	w.eye.look = w.eye.close
	ship.position.y = low + 15.0
	g.sounds.play("engine", -9.0, 0.9)
	var t: Tween = create_tween()
	t.tween_property(ship, "position:y", low, 5.2 / g.fast).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.parallel().tween_method(func(k: float) -> void: ship.rotation.z = sin(k * 9.0) * 0.05 * (1.0 - k), 0.0, 1.0, 5.2 / g.fast)
	await t.finished
	g.sounds.play("thunk", -7.0, 0.8)
	await g.wait(0.5)
	w.who.show()
	w.who.act("shake", 0.9)
	g.sounds.play("pop", -12.0, 0.8)
	var ember: Neighbour = g.company.folks["ember"]
	ember.stay()
	await g.wait(1.3)
	g.company.face("ember")
	await _say("ember", "evening.land")
	g.strip.close()
	await _squeak(1, "evening.land.small")
	await _squeak(0, "evening.land.small2")
	await _who_is_it(Vector2(-0.95, 0.0), 0.35)
	await _say("ember", "evening.tent")
	life.person("ember")["met"] = true
	g.company.part("ember")
	ember.held = false
	w.who.busy = ""
	_done()
	to("tent")
	_carry()


## a name, a place, a body. aside: how far beside us the eye looks, so that we stand next to the sheet
func _who_is_it(aside: Vector2, turn: float) -> void:
	var w: Place = g.world
	await g.strip.say("ember", Words.t("evening.who"))
	g.strip.close()
	w.who.act("idle", turn)
	g.look(w.who.position + Vector3(aside.x, 0.1, aside.y), Vector2(10.0, 5.4))
	var page: Welcome = Welcome.new(life, g.sounds)
	page.who = w.who
	page.changed.connect(func() -> void: w.who.wear(life.me["kind"], life.me["coat"], life.me["scarf"]))
	await g.page(page)
	w.who.act("cheer", turn)
	await g.wait(0.9)
	g.company.face("ember")


# ------------------------------------------------------------------ 2. the tent
func _carry() -> void:
	carrying = true
	ghost = Art.thing("tent")
	ghost.scale = Vector3.ONE * World.TENT
	g.world.add_child(ghost)


func _tent_at() -> Vector2:
	return g.hands.ahead(2.7)


func _show_tent(dt: float) -> void:
	var p: Vector2 = _tent_at()
	ghost.position = ghost.position.lerp(g.world.on_land(p, 0.12 + 0.03 * sin(Time.get_ticks_msec() * 0.004)), 1.0 - exp(-dt * 12.0))
	ghost.rotation.y = lerp_angle(ghost.rotation.y, g.world.who.facing + PI, 1.0 - exp(-dt * 9.0))
	_look_again -= dt
	if _look_again <= 0.0:
		_look_again = 0.15
		fits = land.tent_fits(p, g.world.who.facing + PI)


func sign() -> String:
	return Words.t("act.place" if fits else "place.no")


func place() -> void:
	var p: Vector2 = _tent_at()
	var turn: float = fposmod(g.world.who.facing + PI, TAU)
	if not land.tent_fits(p, turn):
		g.sounds.play("missed", -14.0)
		return
	carrying = false
	ghost.queue_free()
	land.put_tent(p, turn)
	life.tent = {"x": p.x, "z": p.y, "turn": turn}
	g.world.home_acts(g)
	g.wilds.lay_out()                      # nothing may lie under a tent
	g.sounds.play("thunk", -8.0, 1.2)
	g.sounds.play("rustle", -6.0, 0.8)
	var t: Tween = create_tween()
	land.tent.scale = Vector3.ONE * World.TENT * 0.75
	t.tween_property(land.tent, "scale", Vector3.ONE * World.TENT, 0.7).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	g.world.who.once("cheer", 1.2)
	to("wood")


# ------------------------------------------------------------------ 3. the fire
func feed() -> void:
	life.pockets.take("branch")
	g.busy += 1
	var w: Place = g.world
	var way: Vector2 = g.world.hearth() - w.who.at
	w.who.facing = atan2(way.x, way.y)
	var long_: float = w.who.once("give")
	await g.wait(long_ * 0.6)
	g.sounds.play("thunk", -15.0, 1.6)
	g.sounds.play("whoosh", -17.0, 1.3)
	create_tween().tween_property(w, "fire", minf(1.2, w.fire + 0.27), 0.9).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await g.wait(long_ * 0.4)
	g.busy -= 1
	life.wood += 1
	if life.step != "wood":
		return
	_scene()
	g.company.face("ember")
	if life.wood < WOOD:
		await _say("ember", "evening.wood." + ("one" if life.wood == 1 else "two"))
	else:
		await _say("ember", "evening.wood")
	g.company.part("ember")
	_done()
	if life.wood >= WOOD:
		life.warm("ember", 1.0)
		await _it_burns()
		to("heron")


## what else happens when the light is back
func _it_burns() -> void:
	pass


# ------------------------------------------------------------------ 4. something falls into the pond
func _heron() -> void:
	_scene()
	var w: Place = g.world
	g.company.face("ember")
	g.sounds.play("comet", -18.0, 0.6)
	await _say("ember", "evening.falling")
	g.company.part("ember")
	var n: Neighbour = await _boat_comes()
	_done()
	_running = true                        # we may walk, and she comes to us
	await _comes_to_us(n)
	_scene()
	g.company.face("heron")
	await _say("heron", "evening.heron", 0, 2)
	await g.strip.say("heron", Words.pages("evening.heron")[2], [Words.t("evening.heron.yes"), Words.t("evening.heron.shy")])
	await _say("heron", "evening.heron.rod")
	await g.hands.given("rod")
	g.company.part("heron")
	life.person("heron")["met"] = true
	life.warm("heron", 1.0)
	n.held = false
	_done()
	to("oswin")


func _boat_comes() -> Neighbour:
	var w: Place = g.world
	var boat: Node3D = w.bring_home("heron")
	var low: Vector3 = boat.position
	g.look(Vector3(30.9, 1.2, 21.8), Vector2(18.0, 14.0))
	boat.position = low + Vector3(3.0, 17.0, -4.0)
	await g.wait(0.8)
	g.sounds.play("whoosh", -5.0, 0.7)
	var t: Tween = create_tween()
	t.tween_property(boat, "position", low - Vector3(0, 0.45, 0), 1.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.parallel().tween_property(boat, "rotation:z", 0.14, 1.7).from(-0.35)
	await t.finished
	g.sounds.play("splash", -1.0, 0.8)
	var rings: Node3D = _splash(Vector3(low.x, LandMap.SEA, low.z))
	var b: Tween = create_tween()
	b.tween_property(boat, "position:y", low.y + 0.22, 0.5).set_trans(Tween.TRANS_SINE)
	b.parallel().tween_property(boat, "rotation:z", -0.09, 0.5).set_trans(Tween.TRANS_SINE)
	b.tween_property(boat, "position:y", low.y, 0.6).set_trans(Tween.TRANS_SINE)
	b.parallel().tween_property(boat, "rotation:z", 0.0, 0.6).set_trans(Tween.TRANS_SINE)
	await b.finished
	g.sounds.play("creak", -12.0)
	var n: Neighbour = g.company.come("heron", Vector2(28.9, 21.4))
	n.held = true
	n.stay()
	await g.wait(1.3)
	rings.queue_free()
	return n


## a crown of drops
func _splash(at: Vector3) -> Node3D:
	var all: Node3D = Node3D.new()
	g.world.add_child(all)
	for i: int in 26:
		var m: MeshInstance3D = MeshInstance3D.new()
		var s: SphereMesh = SphereMesh.new()
		s.radius = randf_range(0.05, 0.13)
		s.height = s.radius * 2.2
		s.radial_segments = 8
		s.rings = 4
		m.mesh = s
		m.material_override = Art.paint("drop")
		m.extra_cull_margin = Art.FAR_FALL
		var a: float = randf() * TAU
		var out: Vector3 = Vector3(cos(a), 0, sin(a)) * randf_range(1.0, 1.7)
		m.position = at + out * 0.8
		all.add_child(m)
		var high: float = randf_range(1.0, 2.6)
		var from: Vector3 = m.position
		create_tween().tween_method(func(k: float) -> void: m.position = from + out * k * 1.3 + Vector3(0, high * 4.0 * k * (1.0 - k) - 0.3 * k, 0), 0.0, 1.0, randf_range(0.75, 1.15))
	return all


# ------------------------------------------------------------------ 5. a wagon in the rain
func _oswin() -> void:
	_scene()
	var n: Neighbour = await _wagon_comes()
	_done()
	_running = true
	await _comes_to_us(n)
	_scene()
	g.company.face("oswin")
	await _say("oswin", "evening.oswin", 0, 2)
	await g.strip.say("oswin", Words.pages("evening.oswin")[2], [Words.t("evening.oswin.stay"), Words.t("evening.oswin.fire")])
	await _say("oswin", "evening.oswin.net")
	await g.hands.given("net")
	g.company.part("oswin")
	life.person("oswin")["met"] = true
	life.warm("oswin", 1.0)
	n.held = false
	_done()
	to("comet")


func _wagon_comes() -> Neighbour:
	var w: Place = g.world
	var wagon: Node3D = w.bring_home("oswin")
	if HOMES_AWAY.has_point(w.who.at):     # nobody is run over by a sleeping owl
		w.who.at = Vector2(18.4, 22.4)
		w.who.busy = ""
	var end: Vector3 = wagon.position
	g.look(w.on_land(Vector2(16.3, 23.4), 0.8), Vector2(24.0, 11.5))
	g.sounds.play("creak", -7.0, 0.8)
	var t: Tween = create_tween()
	t.tween_method(func(k: float) -> void:
		wagon.position = w.on_land(Vector2(end.x, lerpf(30.0, end.z, k)), absf(sin(k * 31.0)) * 0.05 * (1.0 - k))
		wagon.rotation.x = sin(k * 24.0) * 0.025 * (1.0 - k), 0.0, 1.0, 3.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	await g.wait(1.7)
	g.sounds.play("creak", -9.0, 0.7)
	await t.finished
	wagon.position = end
	g.sounds.play("thunk", -8.0, 0.9)
	await g.wait(0.7)
	var n: Neighbour = g.company.come("oswin", Vector2(16.3, 23.45))
	n.held = true
	n.stay()
	await g.wait(1.4)
	return n


const HOMES_AWAY: Rect2 = Rect2(14.9, 19.0, 2.8, 12.0)


# ------------------------------------------------------------------ 6. the comet
func _comet() -> void:
	_scene()
	var w: Place = g.world
	await _it_falls()
	g.look(w.who.position + Vector3(0, 0.2, 0))
	for id: String in ["heron", "oswin", "ember"]:
		var n: Neighbour = g.company.folks[id]
		n.held = true
		n.at = _beside(w.who.at, n.at, {"heron": 1.3, "oswin": 1.7, "ember": 1.5}[id]) if n.at.distance_to(w.who.at) > 7.0 else n.at
		n.stay()
	g.company.face("heron")
	await _say("heron", "evening.comet", 0, 1)
	g.company.part("heron")
	g.company.face("oswin")
	await _say("oswin", "evening.comet", 1, 2)
	g.company.part("oswin")
	g.company.face("ember")
	await _say("ember", "evening.comet", 2, 3)
	await g.hands.given("spade")
	g.company.part("ember")
	_gather()
	life.comet = {"x": fell().x, "z": fell().y}
	_done()
	to("dig")


## everybody goes there and stands round it
func _gather() -> void:
	for q: Array in _round():
		g.company.folks[q[0]].held = true
		g.company.folks[q[0]].go_to(fell() + (q[1] as Vector2), "idle2" if q[0] == "heron" else "idle", fell())


func _round() -> Array[Array]:
	return [["heron", Vector2(-1.7, -0.3)], ["oswin", Vector2(1.8, -0.5)], ["ember", Vector2(0.4, -1.9)]]


func _it_falls() -> void:
	var w: Place = g.world
	_lay("comet", 0.0)
	var end: Vector3 = _ground.position
	_ground.position = end + Vector3(-11.0, 11.5, -7.0)
	g.look(w.on_land(COMET, 1.6), Vector2(14.0, 15.0))
	g.sounds.play("comet", -5.0)
	await g.wait(1.1)
	var t: Tween = create_tween()
	t.tween_property(_ground, "position", end, 1.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	await t.finished
	g.sounds.play("thunk", -3.0, 0.6)
	g.sounds.play("dig", -5.0, 0.7)
	await g.wait(1.6)


func _lay(what: String, up: float) -> void:
	if _ground:
		_ground.queue_free()
	_ground = g.world.thing(what)
	_ground.position = g.world.on_land(fell(), up)
	_ground.scale = Vector3.ONE * 1.3
	g.world.add_child(_ground)
	if _glow == null:
		_glow = OmniLight3D.new()
		_glow.light_color = Color(0.55, 0.85, 1.0)
		_glow.omni_range = 5.5
		_glow.light_energy = 2.6
		_glow.light_specular = 0.0
		g.world.add_child(_glow)


## a spade went into the ground here. True when it hit what fell from the sky
func dug(p: Vector2) -> bool:
	if life.step != "dig" or p.distance_to(fell()) > 1.4:
		return false
	_scene()
	_lay("comet_box", 0.0)
	_ground.scale = Vector3.ONE * 0.7
	create_tween().tween_property(_ground, "scale", Vector3.ONE * 1.3, 0.6).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	g.sounds.play("got", -7.0)
	g.look(_ground.position, Vector2(24.0, 7.0))
	_after_dig()
	return true


func _after_dig() -> void:
	await g.strip.say("", Words.t("evening.letter"))
	_done()
	_box_act()
	to("letter")


func _box_act() -> void:
	g.world.map.stops.append(Vector3(fell().x, fell().y, 0.35))
	g.world.paths.refresh()
	g.world.add_act(fell(), func() -> String: return Words.t("act.open") if life.step == "letter" and not _running else "", _open, 1.5, 0.9)


# ------------------------------------------------------------------ 7. the letter
func _open() -> void:
	_scene()
	g.look(_ground.position, Vector2(24.0, 6.2))
	g.sounds.play("creak", -10.0, 1.3)
	await _lid()
	g.sounds.play("paper", -8.0)
	await g.wait(0.4)
	if life.letters.is_empty():
		life.post(true)
	await g.read(life.letters[0], Words.t("comet.sender"), Words.t("comet.words"))          # no words: those that belong to this game
	life.letters[0]["read"] = true         # this one does not wait in the box at home
	var ember: Neighbour = g.company.folks["ember"]
	if ember.at.distance_to(g.world.who.at) > 5.0:
		ember.at = _beside(g.world.who.at, ember.at, 1.4)
	g.company.face("ember")
	await _say("ember", "evening.bed")
	g.company.part("ember")
	for id: String in g.company.folks:
		g.company.folks[id].held = false
	life.comet = {}
	_done()
	to("bed")


func _lid() -> void:
	var lid: Node3D = _ground.find_child("lid", true, false)
	await create_tween().tween_property(lid, "rotation:x", -1.9, 0.9).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).finished
