class_name NeonEvening
extends Evening
## The first evening in the city, told anew. The names of the steps are those of the meadow, so that both stages save the same way

const FELL: Vector2 = Vector2(0.5, -27.1)         ## on the quay, under a loose stone
const EDGE: Vector2 = Vector2(0.3, 9.3)           ## where the road comes apart, and we come together

var city: NeonWorld
var _key: Place.Act
var _called: bool = false                          ## something waits for us outside
var _card: Node3D


func _init(game: Game) -> void:
	super(game)
	city = game.world as NeonWorld


func set_up() -> void:
	super()
	for id: String in Cast.all():                      # whoever has a file lives here; Sir Pixel comes with the light of the core
		if not g.company.folks.has(id) and (life.step == "over" or (id == "pixel" and life.reached("heron"))):
			life.person(id)["met"] = true
			_moved_in(id)
	if life.step in ["dig", "letter"]:
		_gather()


func _first_place() -> Vector2:
	return Vector2(-0.7, 7.5)


func fell() -> Vector2:
	return FELL


func _porch() -> Vector2:
	return Vector2(6.9, -14.5)


## nothing begins while we sit at home: they knock, and wait
func _may() -> bool:
	var out: bool = not city.indoors()
	if not out and not _called:
		g.sounds.play("thunk", -14.0, 1.7)
	_called = not out
	return out


func note() -> String:
	if _called and city.indoors() and g.busy == 0:
		return Words.t("note.out")
	return super()


func _done() -> void:
	_cut()
	super()


## the eye goes to a place of its own; when that is far away it is there at once
func _shoot(from: Vector3, to_: Vector3) -> void:
	city.shot = [from, to_]
	if (city.eye as NeonEye).at().distance_to(from) > 7.0:
		city._look_in()
		city.eye.jump(city.who.position)


func _cut() -> void:
	if city.shot.is_empty():
		return
	city.shot = []
	if (city.eye as NeonEye).at().distance_to(city.who.position) > 8.0:
		city._look_in()
		city.eye.jump(city.who.position)


func _round() -> Array[Array]:
	return [["heron", Vector2(-1.6, -0.35)], ["oswin", Vector2(1.7, -0.3)], ["ember", Vector2(-2.3, 0.9)]]


# ------------------------------------------------------------------ 1. we come together, cube by cube
func _land() -> void:
	_scene()
	var w: Traveller = city.who
	w.hide()
	w.at = EDGE
	w.act("idle", PI)
	var here: Vector3 = city.on_land(EDGE)
	_shoot(Vector3(1.5, 1.5, 4.7), here + Vector3(-0.2, 1.0, 0.0))
	city.eye.jump(here)
	var ember: Neighbour = g.company.folks["ember"]
	ember.stay()
	ember.look_to = EDGE
	g.sounds.play("whoosh", -12.0, 0.6)
	await _cubes(here, 3.4 / g.fast)
	w.act("shake", PI)
	g.sounds.play("got", -12.0, 1.2)
	await g.wait(1.5)
	_cut()
	g.company.face("ember")
	await _say("ember", "evening.land")
	g.strip.close()
	await _squeak(1, "evening.land.small")
	await _squeak(0, "evening.land.small2")
	_shoot(Vector3(0.75, 1.25, 5.9), here + Vector3(0.95, 0.72, 0.0))
	await _who_is_it(Vector2.ZERO, PI)
	_cut()
	g.company.face("ember")
	await _say("ember", "evening.tent", 0, 2)
	g.strip.close()
	w.act("show", city.eye.towards(w.position))
	w.lift("key")
	g.sounds.play("friend", -8.0)
	await g.strip.say("", Words.t("evening.key"), [], "key")
	w.lift("")
	g.company.face("ember")
	await _say("ember", "evening.tent", 2)
	life.person("ember")["met"] = true
	g.company.part("ember")
	ember.held = false
	w.busy = ""
	city.eye.turn = 0
	_done()
	to("tent")
	_carry()


## a cloud of small cubes becomes somebody
func _cubes(at: Vector3, long: float) -> void:
	const N: int = 210
	var b: BoxMesh = BoxMesh.new()
	b.size = Vector3.ONE * 0.062
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	b.material = m
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = b
	mm.instance_count = N
	var from: Array[Vector3] = []
	var to_: Array[Vector3] = []
	for i: int in N:
		var y: float = 1.25 * (i + 0.5) / N
		var r: float = (0.13 if y < 0.35 else (0.25 if y < 0.75 else 0.29)) * sqrt(randf())
		var a: float = randf() * TAU
		to_.append(at + Vector3(cos(a) * r, y, sin(a) * r * 0.8))
		from.append(at + Vector3(randf_range(-3.2, 3.2), randf_range(-0.6, 4.2), randf_range(1.5, 7.5)))
		var c: Color = [Color(0.4, 1.7, 2.2), Color(2.0, 0.6, 1.5), Color(2.3, 1.4, 0.6)][i % 3]
		mm.set_instance_color(i, c)
	var n: MultiMeshInstance3D = MultiMeshInstance3D.new()
	n.multimesh = mm
	n.custom_aabb = AABB(at - Vector3(5, 2, 2), Vector3(10, 9, 12))
	city.add_child(n)
	var put: Callable = func(k: float) -> void:
		for i: int in N:
			var own: float = clampf(k * 1.9 - 0.9 * i / N, 0.0, 1.0)          # the feet first
			var e: float = 1.0 - pow(1.0 - own, 3.0)
			mm.set_instance_transform(i, Transform3D(Basis(Vector3(0.6, 0.8, 0.0), (1.0 - e) * 7.0), from[i].lerp(to_[i], e) + Vector3(sin(e * 5.0 + i), 0.0, 0.0) * 0.35 * (1.0 - e)))
	put.call(0.0)
	await create_tween().tween_method(put, 0.0, 1.0, long).finished
	city.who.show()
	g.sounds.play("pop", -8.0, 0.8)
	var t: Tween = create_tween()
	t.tween_method(func(k: float) -> void:
		for i: int in N:
			var o: Vector3 = to_[i] - at - Vector3(0.0, 0.6, 0.0)
			mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * (1.0 - k)), to_[i] + o * k * 1.6)), 0.0, 1.0, 0.7).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	t.tween_callback(n.queue_free)


# ------------------------------------------------------------------ 2. the small house
func _carry() -> void:
	_key = city.add_act(NeonMap.DOOR, func() -> String: return Words.t("act.key") if not _running else "", _unlock, 1.1, 1.4)


func _unlock() -> void:
	_scene()
	city.acts.erase(_key)
	city.who.act("idle", PI / 2)
	g.sounds.play("creak", -12.0, 1.6)
	_shoot(Vector3(2.75, 1.9, -12.9), Vector3(8.6, 2.35, -15.2))
	var page: LightPage = LightPage.new(life, g.sounds)
	page.colours = NeonWorld.LIGHTS
	page.changed.connect(func(i: int) -> void:
		city.light_up(i, city.street.home_glow)
		create_tween().tween_property(city.street, "home_glow", 1.0, 0.8))
	await g.wait(0.9)
	var i: int = await g.page(page)
	life.tent = {"x": NeonMap.DOOR.x, "z": NeonMap.DOOR.y, "turn": 0.0, "light": i}
	life.at = city.who.at
	city.settle(life)
	city.home_acts(g)
	g.sounds.play("got", -9.0)
	city.who.once("cheer", 1.2)
	await g.strip.say("", Words.t("evening.house"))
	_done()
	to("wood")


# ------------------------------------------------------------------ 3. with the light somebody else wakes up
func _it_burns() -> void:
	_scene()
	_shoot(Vector3(3.4, 3.4, -9.6), Vector3(-0.8, 1.5, -17.5))
	g.sounds.play("friend", -7.0, 0.7)
	await g.wait(2.6)
	_done()
	var n: Neighbour = g.company.come("pixel", Vector2(-1.2, -8.6))
	_running = true
	await _comes_to_us(n)
	_scene()
	g.company.face("pixel")
	await _say("pixel", "evening.pixel")
	g.company.part("pixel")
	life.person("pixel")["met"] = true
	n.held = false
	_done()


# ------------------------------------------------------------------ 4. a boat with curtains
func _boat_comes() -> Neighbour:
	var boat: Node3D = city.bring_home("heron")
	var end: Vector3 = boat.position
	boat.position = end + Vector3(3.6, 0.0, -13.0)
	_shoot(Vector3(0.1, 1.7, -22.1), Vector3(-2.3, -0.7, -31.0))
	g.sounds.play("engine", -16.0, 0.7)
	var t: Tween = create_tween()
	t.tween_method(func(k: float) -> void:
		boat.position = end + Vector3(3.6 * (1.0 - smoothstep(0.35, 1.0, k)), sin(k * 17.0) * 0.05, -13.0 * (1.0 - k))
		boat.rotation = Vector3(sin(k * 13.0) * 0.02, sin(k * PI) * 0.16, sin(k * 11.0) * 0.035 * (1.0 - k * 0.7)), 0.0, 1.0, 4.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	await t.finished
	boat.position = end
	boat.rotation = Vector3.ZERO
	g.sounds.play("thunk", -9.0, 0.8)
	g.sounds.play("splash", -12.0, 0.8)
	g.sounds.play("creak", -12.0)
	var n: Neighbour = g.company.come("heron", Vector2(-2.7, -27.6))
	n.held = true
	n.stay()
	await g.wait(1.6)
	return n


# ------------------------------------------------------------------ 5. the night bus, asleep
func _wagon_comes() -> Neighbour:
	if NeonMap.BUS.grow(0.5).has_point(city.who.at):       # nobody is landed upon by a sleeping owl
		city.who.busy = ""
		city.who.at = Vector2(-3.2, -13.3)
	var bus: Node3D = city.bring_home("oswin")
	var end: Vector3 = bus.position
	bus.position = end + Vector3(9.0, 12.0, -4.0)
	_shoot(Vector3(2.4, 2.1, -13.3), Vector3(-5.6, 2.2, -12.6))
	g.sounds.play("engine", -9.0, 0.75)
	var t: Tween = create_tween()
	t.tween_method(func(k: float) -> void:
		bus.position = end + Vector3(9.0 * (1.0 - smoothstep(0.0, 0.8, k)), 12.0 * pow(1.0 - k, 1.6), -4.0 * (1.0 - smoothstep(0.2, 0.8, k)))
		bus.rotation = Vector3(sin(k * 8.0) * 0.05, 0.0, sin(k * 10.0) * 0.07) * (1.0 - k), 0.0, 1.0, 4.4)
	await t.finished
	bus.position = end
	bus.rotation = Vector3.ZERO
	g.sounds.play("thunk", -6.0, 0.7)
	g.sounds.play("creak", -9.0, 0.7)
	await g.wait(1.0)
	var n: Neighbour = g.company.come("oswin", city.spot("stop")[0] as Vector2)
	n.held = true
	n.stay()
	await g.wait(1.5)
	return n


# ------------------------------------------------------------------ 6. a file falls out of the net
func _it_falls() -> void:
	_lay("comet", 0.0)
	var end: Vector3 = _ground.position
	_ground.position = end + Vector3(-7.0, 16.0, -26.0)
	_shoot(Vector3(0.2, 1.75, -21.9), Vector3(-0.6, 2.6, -31.0))
	g.sounds.play("comet", -5.0)
	await g.wait(1.1)
	var t: Tween = create_tween()
	t.tween_property(_ground, "position", end, 1.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	await g.wait(1.0)
	_shoot(Vector3(0.2, 1.75, -21.9), end + Vector3(0.0, 0.2, 0.0))
	await t.finished
	g.sounds.play("thunk", -3.0, 0.6)
	g.sounds.play("dig", -5.0, 0.7)
	await g.wait(1.6)
	_cut()


# ------------------------------------------------------------------ 7. a card of light rises out of it
func _lid() -> void:
	_card = city.thing("letter")
	_card.position = _ground.position + Vector3(0.0, 0.3, 0.0)
	_card.rotation.x = PI * 0.5
	city.add_child(_card)
	var t: Tween = create_tween()
	t.tween_property(_card, "position:y", _ground.position.y + 1.25, 1.1).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.parallel().tween_property(_card, "rotation:y", TAU, 1.1)
	t.tween_property(_card, "scale", Vector3.ONE * 0.01, 0.3)
	t.tween_callback(_card.queue_free)
	await g.wait(1.2)
