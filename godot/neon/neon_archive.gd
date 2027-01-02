class_name NeonArchive
extends Node3D
## The Archive on the west of the square: a wall of water, a hall full of drawers, a glasshouse. All eight kinds are there from the first moment; what we found ourselves has our name for it, the day.
## Nothing is missing and nothing has to be brought. The house itself: tools/neon_archive.py

const LONG: float = 8.0
const WATER: PackedStringArray = ["button_minnow", "slow_perch", "lantern_carp", "moustache_fish"]
const AIR: PackedStringArray = ["campfire_moth", "acorn_beetle", "polite_wasp", "blue_hour_butterfly"]
const SEATS: Array[float] = [-21.7, -22.6, -6.4, -7.3]

var city: NeonWorld
var g: Game
var _rooms: Array[MeshInstance3D] = []
var _fish: Array[Node3D] = []
var _wings: Array[Node3D] = []
var _in: bool = false
var _t: float = 0.0


func _init(w: NeonWorld) -> void:
	city = w
	name = "Archive"


func _ready() -> void:
	var all: Node3D = NeonPaint.thing("neon_archive")
	add_child(all)
	for m: MeshInstance3D in Art.meshes(all):
		if m.name.begins_with("archdoor"):
			city.street.hide_too(m)
		else:
			_rooms.append(m)
			m.visible = false
	for i: int in 9:
		_fish.append(_swimmer(WATER[i % 4], i))
	for i: int in 9:
		_wings.append(_winged(AIR[i % 4], i))


## where one stands to read plate i. water: on that side, else among the leaves
static func plate(i: int, water: bool) -> Vector2:
	return Vector2(-12.85 if water else -13.2, (-18.0 if water else -2.0) - 1.0 - i * 1.95)


func _swimmer(id: String, i: int) -> Node3D:
	var q: QuadMesh = QuadMesh.new()
	var s: float = 0.78 * float(Shelf.one("items", id)["size"])
	q.size = Vector2(s * 0.52, s * 1.2)
	q.subdivide_depth = 8
	var n: Node3D = Node3D.new()
	var m: MeshInstance3D = MeshInstance3D.new()
	m.mesh = q
	m.material_override = city.swims_as(id)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.basis = Basis(Vector3.UP, PI * 0.5) * Basis(Vector3.BACK, PI * 0.5)       # upright, head first
	n.add_child(m)
	n.visible = false
	n.set_meta("i", i)
	add_child(n)
	return n


func _winged(id: String, i: int) -> Node3D:
	var n: Node3D = city.thing(id)
	n.scale = Vector3.ONE * 1.5
	n.visible = false
	n.set_meta("i", i)
	n.set_meta("id", id)
	var w: Array[Node3D] = []
	for k: String in ["wing_l", "wing_r"]:
		var q: Node3D = n.find_child(k + "*", true, false)
		if q:
			w.append(q)
	n.set_meta("wings", w)
	add_child(n)
	return n


func places(game: Game) -> void:
	g = game
	city._way(NeonMap.ARCH_DOOR, "act.archive", _through.bind(true), 1.0, 1.9)
	city._way(NeonMap.ARCH_DOOR_IN, "act.archive_out", _through.bind(false), 0.75, 1.5)
	for i: int in 4:
		for water: bool in [true, false]:
			var id: String = WATER[i] if water else AIR[i]
			city.add_act(plate(i, water), func() -> String: return Words.t("act.plate", {"name": Shelf.one("items", id)["name"]}) if city.who.busy != "sit" else "", _read.bind(id), 0.75, 1.45)
	for z: float in [-20.0, -23.9]:
		city._way(Vector2(-12.85, z), "act.glass", func() -> void:
			city.who.act("idle", -PI * 0.5)
			city.who.once("give", 1.4)
			_called = 6.0
			_called_at = z
			g.sounds.play("plop", -18.0, 0.8)
			_line("archive.glass"), 0.5, 1.9)
	for z: float in [-4.0, -7.9]:
		city._way(Vector2(-13.2, z), "act.hand", func() -> void:
			city.who.act("idle", -PI * 0.5)
			city.who.once("give", 2.2)
			_called = 7.0
			_called_at = z
			g.sounds.play("rustle", -22.0, 1.7)
			_line("archive.hand"), 0.5, 1.9)
	for z: float in SEATS:
		city.add_act(Vector2(-11.9, z), func() -> String: return Words.t("act.archive_sit") if city.who.busy != "sit" and city._free(Vector2(-12.2, z)) else "", func() -> void:
			g.sit(Vector2(-12.2, z), -PI * 0.5, 0.0, Vector2(-11.45, z))
			_line("archive.sit"), 0.62, 1.1)


var _called: float = 0.0               ## so long they stay with the one who called
var _called_at: float = 0.0


func _line(key: String) -> void:
	g.hud.tell(Words.pages(key)[randi() % Words.pages(key).size()], "", 4.5)


## the plate: one thing about it, the next one next time, and who found it
func _read(id: String) -> void:
	city.who.act("idle", -PI * 0.5)
	g.busy += 1
	var row: Dictionary = Shelf.one("items", id)
	var n: int = int(g.life.settings.get("told_plate_" + id, 0))
	g.life.settings["told_plate_" + id] = n + 1
	var facts: Array = row["facts"]
	var end: String = Words.t("archive.found", {"date": Moments.date(int(g.life.finds[id]["day"]))}) if g.life.finds.has(id) else Words.pages("archive.says")[n % Words.pages("archive.says").size()]
	g.sounds.play("paper", -14.0, 1.2)
	await g.strip.say("", "%s.  %s" % [row["name"], facts[n % facts.size()]], [], id)
	await g.strip.say("", end, [], id)
	g.strip.close()
	g.busy -= 1


func _through(in_: bool) -> void:
	city.who.at = NeonMap.ARCH_DOOR_IN if in_ else NeonMap.ARCH_DOOR
	city.who.act("", -PI * 0.5 if in_ else PI * 0.5)
	city._arrive(g, 0.95)


func show_part(on: bool) -> void:
	if on == _in:
		return
	_in = on
	for m: MeshInstance3D in _rooms:
		m.visible = on
	for n: Node3D in _fish + _wings:
		n.visible = on
	live(0.0)


func live(dt: float) -> void:
	_t += dt
	_called = maxf(0.0, _called - dt)
	if not _in:
		return
	for n: Node3D in _fish:
		_move(n, _fish_at(n.get_meta("i"), _t), _fish_at(n.get_meta("i"), _t + 0.15), dt)
	for n: Node3D in _wings:
		var i: int = n.get_meta("i")
		var id: String = n.get_meta("id")
		if id == "acorn_beetle":                 # it lives on the trunk
			n.position = Vector3(-14.63, 1.35 + 0.35 * i / 4.0 + 0.2 * sin(_t * 0.11 + i), -6.05 - 0.05 * i)
			n.rotation = Vector3(-PI * 0.5, PI * 0.5, 0.0)
			continue
		_move(n, _wing_at(i, _t), _wing_at(i, _t + 0.15), dt)
		var beat: float = 26.0 if id == "polite_wasp" else 9.0
		var w: Array = n.get_meta("wings")
		for j: int in w.size():
			(w[j] as Node3D).rotation.z = (sin(_t * beat + i) * 0.62 + 0.25) * (1.0 if j == 0 else -1.0)


func _move(n: Node3D, at: Vector3, next: Vector3, dt: float) -> void:
	var close: float = smoothstep(0.0, 1.5, _called) * smoothstep(9.0, 0.5, absf(at.z - _called_at)) * 0.85
	if close > 0.0:
		var goal: Vector3 = Vector3(-14.25, 1.5, _called_at) if n in _fish else Vector3(-13.55, 1.35, _called_at)
		at = at.lerp(goal + (at - goal) * 0.18, close)
	n.position = n.position.lerp(at, 1.0 - exp(-dt * 2.5)) if dt > 0.0 else at
	n.rotation.y = lerp_angle(n.rotation.y, atan2(next.x - at.x, next.z - at.z) if close == 0.0 else n.rotation.y, 1.0 - exp(-dt * 4.0) if dt > 0.0 else 1.0)


## long quiet loops, each kind at its own pace
func _fish_at(i: int, t: float) -> Vector3:
	var k: int = i % 4
	var pace: float = [0.16, 0.055, 0.09, 0.045][k] * (1.0 + 0.13 * (i / 4))
	var a: float = t * pace + i * 1.7
	return Vector3(-14.65 + 0.42 * cos(a * 1.9 + i), 1.55 + 0.28 * (i % 5) + 0.22 * sin(a * 2.3 + i), -22.0 + 3.3 * sin(a))


func _wing_at(i: int, t: float) -> Vector3:
	var home: Vector3 = Vector3(-13.9, 1.65, -3.0 - 1.95 * (i % 4)) + Vector3(0.0, 0.35 * (i / 4), 0.5 * (i / 4))
	return home + Vector3(0.55 * sin(t * 0.37 + i), 0.3 * sin(t * 0.61 + i * 2.0) + 0.06 * sin(t * 3.1 + i), 0.9 * sin(t * 0.23 + i * 1.3))
