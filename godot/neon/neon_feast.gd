class_name NeonFeast
extends Node3D
## What a festival puts into the street: the Long Table, the stand for Letters Without Names, the boxes of the Great Unpacking. Who comes, where they sit, and what one can do there.
## The models: tools/neon_feasts.py

const FROM: float = 11.0                ## so long everybody comes together
const UNTIL: float = 22.0
const TABLE: Rect2 = Rect2(-1.22, -7.5, 2.44, 10.6)
const STAND: Vector2 = Vector2(-3.0, -20.9)
const DISH_Z: float = 2.2               ## as neon_feasts.py lays them
const DISH_STEP: float = 0.733
const FREE: PackedInt32Array = [3, 6, 9, 12]           ## four of the sixteen seats are for us
## where whoever wrote a letter stands and reads, and which way they look
const READERS: Dictionary[String, Array] = {"juniper": [Vector2(-5.0, -19.2), 60.0], "crease": [Vector2(-1.1, -19.4), -50.0], "pane": [Vector2(-5.5, -21.6), 80.0], "inkling": [Vector2(-5.0, -22.3), 60.0], "heron": [Vector2(-0.9, -21.5), -80.0], "clover": [Vector2(-3.9, -18.6), 170.0], "pixel": [Vector2(-2.0, -18.5), 180.0]}
## the boxes: where, and where the one stands who has packed it
const BOXES: Dictionary[String, Array] = {"bix": [Vector2(-2.5, 9.7), Vector2(-3.7, 9.9), 90.0], "crumb": [Vector2(-2.3, 4.6), Vector2(-3.4, 4.9), 100.0], "clover": [Vector2(2.3, 2.5), Vector2(3.4, 2.3), -80.0], "juniper": [Vector2(-2.6, -5.4), Vector2(-3.8, -5.3), 90.0],
	"tock": [Vector2(2.6, -6.0), Vector2(3.8, -5.9), -90.0], "oswin": [Vector2(-3.3, -12.4), Vector2(-3.5, -11.2), 150.0], "astra": [Vector2(3.9, -21.0), Vector2(5.0, -21.5), -60.0], "heron": [Vector2(-3.6, -21.0), Vector2(-4.8, -20.8), 90.0]}

var city: NeonWorld
var g: Game
var now: String = ""
var _stuff: Array[Node3D] = []
var _acts: Array[Place.Act] = []
var _walls: Array[Rect2] = []


func _init(w: NeonWorld) -> void:
	city = w
	name = "Feast"
	_learn()


static func _learn() -> void:
	var seat: int = 0
	for id: String in Feasts.one("table")["dishes"]:
		if id == "ember":                        # he has no bones to sit down with, and the head of the table is his
			NeonWorld.SPOTS["feast_table_ember"] = [Vector2(0.0, 3.7), 180.0]
			continue
		while seat in FREE:
			seat += 1
		NeonWorld.SPOTS["feast_table_" + id] = [seat_at(seat), 90.0 if seat % 2 == 0 else -90.0, 0.0]
		seat += 1
	for id: String in READERS:
		NeonWorld.SPOTS["feast_letters_" + id] = READERS[id]
	for id: String in BOXES:
		NeonWorld.SPOTS["feast_swap_" + id] = [BOXES[id][1], BOXES[id][2]]


static func seat_at(i: int) -> Vector2:
	return Vector2(-1.0 if i % 2 == 0 else 1.0, 2.2 - (i / 2) * 1.257)


## where somebody is during the festival, or nothing when they spend the day as always
func where(id: String, hour: float) -> Array:
	if now == "" or hour < FROM or hour >= UNTIL or not NeonWorld.SPOTS.has("feast_%s_%s" % [now, id]):
		return []
	return ["feast_" + now, "stand" if id == "ember" or now == "swap" else ("sit" if now == "table" else "read")]


## puts up what belongs to this festival and takes away the other one
func celebrate(what: String) -> void:
	if what == now:
		return
	now = what
	for n: Node3D in _stuff:
		n.queue_free()
	_stuff.clear()
	for w: Rect2 in _walls:
		city.map.walls.erase(w)
	_walls.clear()
	for a: Place.Act in _acts:
		city.acts.erase(a)
	_acts.clear()
	match now:
		"table":
			_put(NeonPaint.thing("neon_feast_table"), Vector2.ZERO)
			_walls.append(TABLE)
			for z: float in [1.55, -1.1, -3.7, -6.25]:
				_lamp(Vector3(0.0, 2.5, z), Color(1.0, 0.72, 0.42), 1.5, 4.2)
		"letters":
			_put(NeonPaint.thing("neon_feast_letters"), STAND)
			_walls.append(Rect2(STAND.x - 0.85, STAND.y - 0.4, 1.7, 0.85))
			_lamp(Vector3(STAND.x + 0.3, 1.7, STAND.y + 0.6), Color(1.0, 0.7, 0.5), 1.4, 4.0)
		"swap":
			for id: String in BOXES:
				var at: Vector2 = BOXES[id][0]
				_put(NeonPaint.thing("neon_feast_box"), at, deg_to_rad(float(BOXES[id][2]) * 0.3))
				_walls.append(Rect2(at - Vector2(0.55, 0.55), Vector2(1.1, 1.1)))
				if g == null or id not in _got():
					_fill(id)
	city.map.walls.append_array(_walls)
	city.paths.refresh()
	if g:
		_act()


func _put(n: Node3D, at: Vector2, turn: float = 0.0) -> void:
	n.position = Vector3(at.x, 0.0, at.y)
	n.rotation.y = turn
	for m: MeshInstance3D in Art.meshes(n):       # somebody keeps it free of snow
		if m.material_override == NeonPaint.paint("wall"):
			m.material_override = NeonPaint.paint("wall", "swept", {"swept": 1.0})
	add_child(n)
	_stuff.append(n)
	city.street.hide_too(n)


func _lamp(at: Vector3, c: Color, much: float, far: float) -> void:
	var l: OmniLight3D = OmniLight3D.new()
	l.light_color = c
	l.light_energy = much
	l.omni_range = far
	l.light_specular = 0.3
	l.position = at
	add_child(l)
	_stuff.append(l)
	city.street.hide_too(l)


## what lies in the box of somebody, as large as it fits
func _fill(id: String) -> void:
	var b: Array = Feasts.one("swap")["boxes"][id]
	var n: Node3D = NeonPaint.piece(b[0], NeonHouse.DYES[int(b[1])])
	var box: AABB = AABB()
	for m: MeshInstance3D in Art.meshes(n):
		box = box.merge(m.get_aabb()) if box.size != Vector3.ZERO else m.get_aabb()
	var k: float = minf(1.0, 0.86 / maxf(box.size.x, box.size.z))
	n.scale = Vector3.ONE * k
	n.name = "in_" + id
	_put(n, BOXES[id][0], deg_to_rad(float(BOXES[id][2])))
	n.position.y = 0.36 - box.position.y * k


func _got() -> Array:
	var s: Dictionary = g.life.me.get("swap", {})
	return s["got"] if not s.is_empty() and int(s["day"]) == g.life.day else []


func places(game: Game) -> void:
	g = game
	var was: String = now
	now = "-"
	celebrate(was)


# ------------------------------------------------------------------ what one can do
func _add(at: Vector2, what: Callable, run: Callable, reach: float, high: float) -> void:
	_acts.append(city.add_act(at, what, run, reach, high))


func _act() -> void:
	match now:
		"table":
			var i: int = 0
			for id: String in Feasts.one("table")["dishes"]:
				var d: Array = Feasts.one("table")["dishes"][id]
				_add(Vector2(0.17 if i % 2 == 1 else -0.17, DISH_Z - i * DISH_STEP), func() -> String: return Words.t("act.dish", {"name": d[0]}), _taste.bind(id), 1.62, 1.35)
				i += 1
			for s: int in FREE:
				var at: Vector2 = seat_at(s)
				var out: Vector2 = Vector2(at.x * 1.62, at.y)
				_add(Vector2(at.x * 1.15, at.y), func() -> String: return Words.t("act.feast_sit") if city.who.busy != "sit" and city._free(at) else "", func() -> void:
					g.sit(at, PI * 0.5 if at.x < 0.0 else -PI * 0.5, 0.0, out)
					_line("feast.sit"), 0.72, 1.15)
		"letters":
			_add(STAND + Vector2(-0.45, 0.62), func() -> String: return Words.t("act.write"), _write, 0.8, 1.5)
			_add(STAND + Vector2(0.5, 0.62), func() -> String: return Words.t("act.open"), _open, 0.8, 1.5)
		"swap":
			for id: String in BOXES:
				_add(BOXES[id][0], func() -> String: return Words.t("act.unpack", {"name": Cast.one(id)["name"]}), _unpack.bind(id), 1.35, 1.25)


func _line(key: String) -> void:
	g.hud.tell(Words.pages(key)[randi() % Words.pages(key).size()], "", 4.5)


func _taste(id: String) -> void:
	var at: Vector2 = Vector2(0.0, city.who.at.y)
	if city.who.busy != "sit":
		city.who.act("idle", PI * 0.5 if city.who.at.x < at.x else -PI * 0.5)
	g.sounds.play("pop", -13.0, randf_range(0.8, 1.2))
	g.busy += 1
	await g.strip.say(id, Feasts.one("table")["dishes"][id][1])
	g.strip.close()
	g.busy -= 1


# ------------------------------------------------------------------ letters without names
func _write() -> void:
	city.who.act("idle", PI)
	var page: KindPage = KindPage.new(g.life, g.sounds)
	var to: Variant = await g.page(page)
	if not to is String:
		return
	Feasts.sent(g.life, to)
	_fly()
	g.hud.tell(Words.t("kind.sent"), "", 5.0)
	g.save()


## the letter folds its wings out and is gone over the roofs
func _fly() -> void:
	g.sounds.play("whoosh", -13.0, 1.4)
	var m: MeshInstance3D = MeshInstance3D.new()
	var b: BoxMesh = BoxMesh.new()
	b.size = Vector3(0.24, 0.015, 0.16)
	m.mesh = b
	var p: StandardMaterial3D = StandardMaterial3D.new()
	p.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	p.albedo_color = Color(2.0, 1.7, 1.4)
	m.material_override = p
	m.position = Vector3(STAND.x - 0.4, 1.1, STAND.y + 0.3)
	add_child(m)
	var w: Tween = create_tween()
	w.tween_method(func(t: float) -> void:
		m.position = Vector3(STAND.x - 0.4 + sin(t * 7.0) * 1.3 * t, 1.1 + 7.5 * t * t + 0.6 * t, STAND.y + 0.3 - 3.0 * t)
		m.rotation = Vector3(0.3 * sin(t * 30.0), t * 9.0, 0.5 * sin(t * 24.0)), 0.0, 1.0, 3.4)
	w.tween_callback(m.queue_free)


func _open() -> void:
	city.who.act("idle", PI)
	var mine: Dictionary = Feasts.letter(g.life)
	var l: Array = Feasts.one("letters")["letters"][mine["from"]]
	g.sounds.play("paper", -9.0)
	g.busy += 1
	await g.strip.say("", "'%s'" % l[0])
	if mine["read"]:
		await g.strip.say("", Words.t("kind.again"))
	else:
		mine["read"] = true
		var three: PackedStringArray = Feasts.three(g.life)
		var n: int = await g.strip.say("", Words.t("kind.guess", {"clue": l[1]}), PackedStringArray(Array(three).map(func(id: String) -> String: return Cast.one(id)["name"])))
		await g.strip.say("", Words.t("kind.right" if three[n] == mine["from"] else "kind.wrong", {"name": Cast.one(three[n])["name"]}))
	g.strip.close()
	g.busy -= 1
	g.save()


# ------------------------------------------------------------------ the Great Unpacking
func _unpack(id: String) -> void:
	var b: Array = Feasts.one("swap")["boxes"][id]
	var to: Vector2 = (BOXES[id][0] as Vector2) - city.who.at
	city.who.act("idle", atan2(to.x, to.y))
	g.sounds.play("rustle", -14.0, 0.8)
	g.busy += 1
	if id in _got():
		await g.strip.say("", Words.t("swap.empty"))
	else:
		var n: int = await g.strip.say(id, b[2], [Words.t("swap.take"), Words.t("swap.leave")])
		if n == 0:
			if city.house.send(b[0], int(b[1])):
				var got: Array = _got()
				got.append(id)
				g.life.me["swap"] = {"day": g.life.day, "got": got}
				var n3: Node3D = find_child("in_" + id, false, false)
				if n3:
					_stuff.erase(n3)
					n3.queue_free()
				g.sounds.play("got", -10.0)
				await g.strip.say("", Words.t("swap.sent", {"name": Cast.one(id)["name"]}))
			else:
				await g.strip.say("", Words.t("swap.full"))
	g.strip.close()
	g.busy -= 1
	g.save()
