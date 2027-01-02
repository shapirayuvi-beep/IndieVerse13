class_name NeonShops
extends Node3D
## What one can do in the three open shops: look at the games of others and play a small one, drink something that changes us for a while, look different, take a small robot along. Everything is free, nothing has to be earned

const MACHINES: int = 7                 ## as make_neon.py has them; the one in the middle can be played
const PLAY: int = 3
const DRINKS: PackedStringArray = ["small", "tall", "light", "glow", "petals"]
const LONG: float = 120.0               ## seconds until a drink has gone
const PRIZES: PackedStringArray = ["acorn", "shell", "stone", "apple", "mushroom", "feather", "branch", "fire_ring_stone", "probe_screw", "cabin_nail"]
const KETTLE: Vector3 = Vector3(-6.45, 0.79, -9.5)
const BED: Vector3 = Vector3(8.08, 1.12, -9.95)        ## where the small robot sleeps
const STAND: Vector2 = Vector2(7.65, -6.3)              ## before the mirror
const CLAW: Vector3 = Vector3(-6.05, 1.95, 4.85)

var city: NeonWorld
var g: Game
var games: Array = []                   ## what the machines show today
var drunk: String = ""
var left: float = 0.0
var _day: int = -1
var _screens: Array[ShaderMaterial] = []
var _tiles: Array[StandardMaterial3D] = []
var _tile_at: Array[Rect2] = []
var _soup: StandardMaterial3D
var _bubbles: Array[MeshInstance3D] = []
var _bolt: Node3D
var _t: float = 0.0
var _petals: float = 0.0
var _claw: Node3D


func _init(w: NeonWorld) -> void:
	city = w
	name = "Shops"


func _ready() -> void:
	for i: int in MACHINES:
		if i != PLAY:
			_screen(i)
	_floor()
	_kettle()
	_bolt = NeonPaint.thing("neon_bolt")
	_bolt.position = BED
	_bolt.rotation.y = -PI * 0.5
	add_child(_bolt)
	_claw = Node3D.new()
	_claw.position = CLAW
	add_child(_claw)


## where one stands before machine i
static func machine(i: int) -> Vector2:
	return Vector2(-8.52, 10.65 - 0.98 * i)


## where one stands for drink i
static func glass(i: int) -> Vector2:
	return Vector2(-7.36, -5.5 - 0.8 * i)


func _screen(i: int) -> void:
	var q: QuadMesh = QuadMesh.new()
	q.size = Vector2(0.62, 0.45)
	var m: ShaderMaterial = ShaderMaterial.new()
	m.shader = load("res://neon/shaders/game.gdshader")
	_screens.append(m)
	var n: MeshInstance3D = MeshInstance3D.new()
	n.mesh = q
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.position = Vector3(-4.45 - 5.35 + 0.445, 1.264, 10.65 - 0.98 * i)
	n.basis = Basis(Vector3.UP, PI * 0.5) * Basis(Vector3.RIGHT, -atan2(0.14, 0.48))
	add_child(n)


func _floor() -> void:
	var b: BoxMesh = BoxMesh.new()
	b.size = Vector3(0.84, 0.02, 0.73)
	for i: int in 4:
		for j: int in 3:
			var at: Vector2 = Vector2(-4.45 - (1.5 + j) * 0.9, 11.6 - 0.75 - (2.5 + i) * 0.7875)
			var m: StandardMaterial3D = StandardMaterial3D.new()
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			var n: MeshInstance3D = MeshInstance3D.new()
			n.mesh = b
			n.material_override = m
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.position = Vector3(at.x, 0.034, at.y)
			n.set_meta("much", 0.0)
			add_child(n)
			_tiles.append(m)
			_tile_at.append(Rect2(at - Vector2(0.45, 0.39), Vector2(0.9, 0.78)))
	_much.resize(_tiles.size())


var _much: PackedFloat32Array = []


func _kettle() -> void:
	_soup = StandardMaterial3D.new()
	_soup.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var c: CylinderMesh = CylinderMesh.new()
	c.top_radius = 0.46
	c.bottom_radius = 0.46
	c.height = 0.02
	c.rings = 1
	var n: MeshInstance3D = MeshInstance3D.new()
	n.mesh = c
	n.material_override = _soup
	n.position = KETTLE - Vector3(0.0, 0.1, 0.0)
	add_child(n)
	var s: SphereMesh = SphereMesh.new()
	s.radius = 0.06
	s.height = 0.12
	s.radial_segments = 12
	s.rings = 6
	for i: int in 6:
		var b: MeshInstance3D = MeshInstance3D.new()
		b.mesh = s
		b.material_override = _soup
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(b)
		_bubbles.append(b)


# ------------------------------------------------------------------ what E does
func places(game: Game) -> void:
	g = game
	for i: int in MACHINES:
		city._way(machine(i), "act.play" if i == PLAY else "act.machine", _play if i == PLAY else _look.bind(i), 0.62)
	city._way(Vector2(-6.05, 5.85), "act.claw", _grab, 0.7)
	city._way(Vector2(-7.0, 10.15), "act.prizes", g.tell_of.bind("prizes"), 0.5)
	for i: int in DRINKS.size():
		city._way(glass(i), "act.drink." + DRINKS[i], drink.bind(DRINKS[i]), 0.55)
	city._way(Vector2(-5.85, -9.1), "act.kettle_big", _stir, 0.85)
	city.add_act(Vector2(-5.95, -5.68), func() -> String: return Words.t("act.table") if city.who.busy != "sit" and city._free(Vector2(-5.95, -5.68)) else "", func() -> void:
		g.sit(Vector2(-5.95, -5.68), 0.0, 0.22, Vector2(-5.3, -5.9))
		g.hud.tell(Words.pages("table")[randi() % Words.pages("table").size()], "", 4.0), 0.85)
	city._way(STAND, "act.mirror", _mirror, 0.75)
	city._way(Vector2(6.5, -5.35), "act.big", _big, 0.6)
	city.add_act(Vector2(7.4, -9.5), func() -> String: return "" if city.who.busy == "sit" else Words.t("act.bolt.rest" if along() else "act.bolt"), _wake, 0.75)


# ------------------------------------------------------------------ the arcade
## six games for today: most of them such as we like, none that we put away, a scary one only for those who said yes to that. The same all day
func choose() -> void:
	var l: Life = g.life
	_day = l.day
	var kept: Dictionary = l.me.get("arcade", {})
	if int(kept.get("day", -1)) == l.day and (kept["games"] as Array).all(func(id: String) -> bool: return l.finder.catalog.games.has(id)):
		games = kept["games"]
	else:
		var known: Dictionary = l.finder.memory
		var all: Array = l.finder._allowed([]).filter(func(id: String) -> bool: return id not in known["passed"])
		var best: Array = Array(l.finder.rank([], "", [], 0.0)).filter(func(id: String) -> bool: return id in all)
		var dice: RandomNumberGenerator = RandomNumberGenerator.new()
		dice.seed = hash([l.village, l.day, "arcade"])
		games = []
		while games.size() < MACHINES - 1 and not best.is_empty():
			var near: int = best.size() if games.size() % 3 == 2 else mini(best.size(), 7)      # every third one may be anything
			games.append(best.pop_at(dice.randi_range(0, near - 1)))
		l.me["arcade"] = {"day": l.day, "games": games}
	for i: int in _screens.size():
		if i < games.size():
			_screens[i].set_shader_parameter("cover", load("res://art/covers/%s.png" % games[i]))


func _look(i: int) -> void:
	city.who.act("idle", -PI * 0.5)
	var n: int = i if i < PLAY else i - 1
	if n >= games.size():
		g.tell_of("machine.dark")
		return
	var id: String = games[n]
	g.sounds.play("pop", -10.0, 1.2)
	var o: Dictionary = g.life.finder.offer_this(id, g.life.clock.seconds())
	var says: PackedStringArray = Words.pages("machine")
	await g.read({"game": id, "why": o.get("why", g.life.finder.why(id)), "surprise": false}, Words.t("machine.from"), says[(n + g.life.day) % says.size()])
	g.save()


func _play() -> void:
	city.who.act("idle", -PI * 0.5)
	g.sounds.play("comet", -14.0)
	await g.page(HopPage.new(g.life, g.sounds))


## the claw always catches something. It has practised
func _grab() -> void:
	g.busy += 1
	city.who.act("idle", PI)
	g.sounds.play("engine", -16.0, 1.5)
	var id: String = PRIZES[randi() % PRIZES.size()]
	var thing: Node3D = NeonPaint.thing("neon_" + id)
	_claw.add_child(thing)
	thing.position = Vector3(0.0, -0.75, 0.0)
	var t: Tween = create_tween()
	t.tween_property(thing, "position", Vector3(0.0, -0.3, 0.0), 1.1).set_trans(Tween.TRANS_SINE)
	t.tween_property(thing, "position", Vector3(0.0, -0.32, 0.25), 0.5).set_trans(Tween.TRANS_SINE)
	await t.finished
	thing.queue_free()
	g.sounds.play("got", -12.0)
	var fits: bool = g.life.pockets.put(id)
	city.who.lift(id)
	city.who.act("idle", PI * 0.75)
	await g.strip.say("", Words.t("claw.got" if fits else "claw.full", {"name": Words.item(id)}))
	g.strip.close()
	city.who.lift("")
	city.who.busy = ""
	g.busy -= 1
	g.save()


# ------------------------------------------------------------------ the potions
func drink(what: String) -> void:
	city.who.act("idle", -PI * 0.5)
	_feel(what)
	g.hud.tell(Words.t("drink." + what), "", 4.5)


func _stir() -> void:
	city.who.act("idle", -2.2)
	var new: Array = Array(DRINKS).filter(func(k: String) -> bool: return k != drunk)
	_feel(new.pick_random())
	g.hud.tell(Words.pages("kettle_big")[randi() % Words.pages("kettle_big").size()], "", 4.5)


## one drink at a time: the next takes the place of the last
func _feel(what: String) -> void:
	over()
	drunk = what
	left = LONG
	var w: NeonWalker = city.who as NeonWalker
	if what in ["small", "tall"]:
		_grow(0.55 if what == "small" else 1.28)
	elif what == "light":
		w.floats = 0.32
	elif what == "glow":
		w.glow(NeonPaint.paint("aura"))
	if g:
		g.sounds.play("plop", -10.0, {"small": 1.6, "tall": 0.7}.get(what, 1.1))


## as we were
func over() -> void:
	var w: NeonWalker = city.who as NeonWalker
	if drunk in ["small", "tall"]:
		_grow(1.0)
	w.floats = 0.0
	w.glow(null)
	drunk = ""


func _grow(to: float) -> void:
	create_tween().tween_property(city.who, "scale", Vector3.ONE * to, 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# ------------------------------------------------------------------ the robots
## the same page as on the first day: name, body, colours. Whenever one likes
func _mirror() -> void:
	var w: Traveller = city.who
	over()
	w.at = STAND
	w.act("idle", -PI * 0.5)
	city.shot = [Vector3(4.95, 1.45, -6.45), Vector3(STAND.x, 0.95, STAND.y - 0.72)]
	city._look_in()
	var page: Welcome = Welcome.new(g.life, g.sounds)
	page.who = w
	page.changed.connect(func() -> void: w.wear(g.life.me["kind"], g.life.me["coat"], g.life.me["scarf"]))
	await g.page(page)
	g.busy += 1
	w.once("cheer", 1.2)
	await g.wait(0.9)
	city.shot = []
	w.busy = ""
	g.busy -= 1
	g.save()


func _big() -> void:
	city.who.act("idle", PI * 0.42)
	g.sounds.play("hum_glass", -12.0, 0.5)
	await g.tell_of("big")


## does the small robot come with us?
func along() -> bool:
	return g != null and g.life != null and bool(g.life.me.get("bolt", false))


func _wake() -> void:
	city.who.act("idle", PI * 0.6)
	g.life.me["bolt"] = not along()
	g.sounds.play("hum_glass", -10.0, 1.9 if along() else 1.3)
	g.hud.tell(Words.t("bolt.wakes" if along() else "bolt.rests"), "", 4.0)
	g.save()


# ------------------------------------------------------------------ every moment
func live(dt: float) -> void:
	_t += dt
	if g and g.life and g.life.day != _day:
		choose()
	if drunk != "":
		left -= dt
		if left <= 0.0:
			over()
			if g:
				g.hud.tell(Words.t("drink.over"), "", 3.5)
	_steps(dt)
	_boil()
	_follow(dt)
	_petals -= dt
	if drunk == "petals" and _petals < 0.0 and city.who.going.length() > 0.3:
		_petals = 0.13
		_petal(city.who.position)


## the floor lights up under everybody, and keeps a little of it
func _steps(dt: float) -> void:
	var feet: Array[Vector2] = [city.who.at]
	if g and g.company:
		for id: String in g.company.folks:
			if not g.company.folks[id].inside:
				feet.append(g.company.folks[id].at)
	for i: int in _tiles.size():
		var on: bool = feet.any(func(p: Vector2) -> bool: return _tile_at[i].has_point(p))
		_much[i] = move_toward(_much[i], 1.0 if on else 0.0, dt * (5.0 if on else 0.55))
		var wave: float = 0.5 + 0.5 * sin(_t * 0.7 + i * 0.9 + (i / 3) * 0.6)
		_tiles[i].albedo_color = Color.from_hsv(fposmod(0.52 + 0.035 * i + _t * 0.012, 1.0), 0.72, 1.0) * (0.20 + 0.12 * wave + 0.9 * _much[i])


func _boil() -> void:
	var c: Color = Color.from_hsv(fposmod(0.36 + 0.14 * sin(_t * 0.13), 1.0), 0.6, 1.0) * 1.15
	_soup.albedo_color = c
	for i: int in _bubbles.size():
		var p: float = fposmod(_t * 0.33 + i / 6.0, 1.0)
		var way: Vector2 = Vector2.from_angle(i * 2.4) * (0.1 + 0.05 * i)
		_bubbles[i].position = KETTLE + Vector3(way.x + 0.03 * sin(_t * 2.0 + i), -0.12 + 0.75 * p, way.y)
		_bubbles[i].scale = Vector3.ONE * (0.5 + 0.12 * i) * minf(1.0, p * 5.0) * smoothstep(1.0, 0.8, p)


func _follow(dt: float) -> void:
	var to: Vector3 = BED
	var turn: float = -PI * 0.5
	var w: Traveller = city.who
	if along():
		var side: Vector2 = Vector2.from_angle(PI * 0.5 - w.facing + 2.1) * 0.72
		to = w.position + Vector3(side.x, 1.42 + 0.07 * sin(_t * 1.9), side.y)
		turn = w.facing
	var far: float = _bolt.position.distance_to(to)
	_bolt.position = to if far > 9.0 or dt <= 0.0 else _bolt.position.lerp(to, 1.0 - exp(-dt * 3.2))
	_bolt.rotation.y = lerp_angle(_bolt.rotation.y, turn, 1.0 - exp(-dt * 4.0))
	_bolt.rotation.x = clampf(far * 0.25, 0.0, 0.35) if along() else 0.0


func _petal(at: Vector3) -> void:
	var m: MeshInstance3D = MeshInstance3D.new()
	var b: BoxMesh = BoxMesh.new()
	b.size = Vector3.ONE * randf_range(0.05, 0.10)
	m.mesh = b
	m.material_override = city._petal()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.position = at + Vector3(randf_range(-0.25, 0.25), randf_range(0.5, 1.1), randf_range(-0.25, 0.25))
	add_child(m)
	var t: Tween = create_tween()
	t.tween_property(m, "position:y", at.y + 0.05, randf_range(0.9, 1.6)).set_trans(Tween.TRANS_SINE)
	t.tween_property(m, "scale", Vector3.ONE * 0.01, 1.2)
	t.tween_callback(m.queue_free)
