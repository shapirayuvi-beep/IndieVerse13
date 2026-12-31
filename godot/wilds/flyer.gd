class_name Flyer
extends Node3D
## Something small with wings or legs. It minds its own business, hears hurry from afar, and is gone when we are too quick.

const EAR: float = 2.7                 ## metres at which somebody who walks is heard

var id: String
var home: Vector3                      ## where it likes to be
var at: Vector3
var wander: float = 0.9
var gone: bool = false
var _shy: float
var _sits: bool
var _goal: Vector3
var _pause: float = 1.0
var _model: Node3D
var _wings: Array[Node3D] = []
var _turn: float = 0.0
var _t: float = 0.0
var _flee: Vector3 = Vector3.ZERO


func _init(what: String, where: Vector3, model: Node3D) -> void:
	_model = model
	id = what
	home = where
	at = where
	_goal = where
	_shy = Shelf.one("items", id)["shy"]
	_sits = id == "acorn_beetle"
	_t = randf() * 9.0


func _ready() -> void:
	var m: Node3D = _model
	m.scale = Vector3.ONE * (1.25 if _sits else 1.0)
	add_child(m)
	for w: String in ["wing_l", "wing_r"]:
		var n: Node3D = m.find_child(w + "*", true, false)
		if n:
			_wings.append(n)
	if _sits:
		m.rotation.x = -PI * 0.5           # it climbs up the trunk
	position = at


## who: where the player is and how fast; true once when it is startled
func live(dt: float, who: Vector2, speed: float) -> bool:
	_t += dt
	var startled: bool = false
	if _flee == Vector3.ZERO:
		var loud: float = EAR * _shy * clampf(0.30 + speed / 3.4, 0.30, 1.5)
		if Vector2(at.x, at.z).distance_to(who) < loud and speed > 0.05:
			_pause = 0.0
			if speed > 1.2:
				var away: Vector2 = (Vector2(at.x, at.z) - who).normalized()
				_flee = Vector3(away.x * 2.6, 2.4, away.y * 2.6)
				startled = true
	if _flee != Vector3.ZERO:
		at += _flee * dt
		if at.y > home.y + 5.0:
			gone = true
	elif not _sits:
		_pause -= dt
		if _pause <= 0.0:
			_goal = home + Vector3(randf_range(-1, 1) * wander, randf_range(-0.12, 0.40), randf_range(-1, 1) * wander)
			_pause = randf_range(0.8, 2.6)
		at = at.lerp(_goal, 1.0 - exp(-dt * 1.3))
	var bob: float = 0.0 if _sits and _flee == Vector3.ZERO else sin(_t * 3.1) * 0.05
	var was: Vector3 = position
	position = at + Vector3(0, bob, 0)
	var way: Vector3 = position - was
	if Vector2(way.x, way.z).length() > 0.002 and not (_sits and _flee == Vector3.ZERO):
		_turn = lerp_angle(_turn, atan2(way.x, way.z), 1.0 - exp(-dt * 5.0))
	rotation.y = _turn
	var beat: float = 26.0 if id == "polite_wasp" else (9.0 if _flee == Vector3.ZERO else 17.0)
	for i: int in _wings.size():
		_wings[i].rotation.z = (sin(_t * beat) * 0.62 + 0.25) * (1.0 if i == 0 else -1.0)
	return startled
