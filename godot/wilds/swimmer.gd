class_name Swimmer
extends Node3D
## A fish as one sees it from the shore: a shadow that comes and goes, and that can be curious

const SEES: float = 3.4

var id: String
var water: String
var at: Vector2
var busy: bool = false                 ## it is at the float
var away: float = 0.0                  ## seconds until it dares to come back
var _goal: Vector2
var _turn: float = 0.0
var _map: LandMap
var _m: MeshInstance3D
var _paint: Material


func _init(m: LandMap, what: String, where: String, start: Vector2, paint: Material) -> void:
	_paint = paint
	_map = m
	id = what
	water = where
	at = start
	_goal = start


func _ready() -> void:
	var q: PlaneMesh = PlaneMesh.new()
	var s: float = 0.62 * float(Shelf.one("items", id)["size"])
	q.size = Vector2(s * 0.52, s * 1.25)
	q.subdivide_depth = 8
	_m = MeshInstance3D.new()
	_m.mesh = q
	_m.rotation.y = PI
	_m.material_override = _paint
	_m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_m.extra_cull_margin = Art.FAR_FALL
	add_child(_m)


## float_at: where a float lies, or INF. True when it has just reached the float
func live(dt: float, float_at: Vector2) -> bool:
	away = maxf(0.0, away - dt)
	var speed: float = 0.32
	var there: bool = false
	if away > 0.0:
		speed = 1.6
	elif float_at != Vector2.INF and at.distance_to(float_at) < SEES:
		_goal = float_at
		speed = 0.62
		there = at.distance_to(float_at) < 0.42 and not busy
	elif at.distance_to(_goal) < 0.25:
		_goal = wet_near(_map, at, 3.0)
	if busy:
		speed = 0.0
	var to: Vector2 = _goal - at
	if to.length() > 0.38 or (speed > 0.0 and float_at == Vector2.INF and to.length() > 0.05):
		var next: Vector2 = at + to.normalized() * speed * dt
		if _map.shore_at(next.x, next.y) > 0.25:
			at = next
		else:
			_goal = wet_near(_map, at, 3.0)
		_turn = lerp_angle(_turn, atan2(to.x, to.y), 1.0 - exp(-dt * 2.4))
	position = Vector3(at.x, _map.water() + 0.012, at.y)
	rotation.y = _turn
	_m.set_instance_shader_parameter("hurry", 1.0 + speed * 1.4)
	return there


func startle(from: Vector2) -> void:
	busy = false
	away = randf_range(5.0, 9.0)
	_goal = wet_near(_map, at + (at - from).normalized() * 2.0, 2.0)


static func wet_near(m: LandMap, p: Vector2, far: float) -> Vector2:
	for i: int in 24:
		var q: Vector2 = p + Vector2.from_angle(randf() * TAU) * randf() * far
		var off: float = m.shore_at(q.x, q.y)
		if off > 0.45 and off < 3.4 and m.cell(q.x, q.y) == "~" and wet_way(m, p, q):
			return q
	return p


static func wet_way(m: LandMap, a: Vector2, b: Vector2) -> bool:
	for i: int in range(1, 7):
		var q: Vector2 = a.lerp(b, i / 6.0)
		if m.shore_at(q.x, q.y) < 0.2:
			return false
	return true


## which water is it?
static func name_of(p: Vector2) -> String:
	return "pond" if p.x > 27.0 and p.x < 40.0 and p.y > 16.0 and p.y < 27.0 else ("river" if p.x > 32.0 and p.x < 39.5 and p.y >= 27.0 and p.y < 38.0 else "sea")
