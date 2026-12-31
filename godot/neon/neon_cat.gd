class_name NeonCat
extends Node3D
## A cat of small squares that came out of some old game and stayed. It belongs to nobody. It sleeps by the core, on the noodle counter when it rains, and mostly in your window.
## It never walks while somebody is near: one only finds it somewhere else.

## where: place, which way its face lies in degrees, how high above the ground of the world
const PLACES: Dictionary[String, Array] = {"window": [Vector2(9.40, -17.58), -30.0, 0.745], "core": [Vector2(1.33, -16.55), 40.0, 0.52], "noodles": [Vector2(-4.24, -2.42), 75.0, 1.085]}
const FAR: float = 7.0                 ## from here on nobody sees it go

var where: String = ""
var act: Place.Act
var _awake: float = 0.0
var _time: float = 0.0
var _head: Array[Node3D] = []
var _parts: Dictionary[String, Array] = {}


func _ready() -> void:
	var body: Node3D = NeonPaint.thing("neon_cat")
	add_child(body)
	for m: MeshInstance3D in Art.meshes(body):
		var part: String = m.name.get_slice("-", 0)
		_parts[part] = _parts.get(part, []) + [m]
		if part != "body":
			_head.append(m)
			m.set_meta("own", m.position)


## where it wants to be. day and night make it a little different every time
static func wants(hour: float, rain: float, day: int, ours: bool) -> String:
	if rain > 0.2:
		return "noodles"
	if not ours:
		return "core"
	var part: int = int(fposmod(hour - Clock.NEW_DAY, 24.0) / 4.0)
	return "core" if posmod(hash([day, part, "cat"]), 10) < 3 else "window"


func live(dt: float, hour: float, rain: float, day: int, ours: bool, who: Vector2) -> void:
	var to: String = wants(hour, rain, day, ours)
	if to != where and (where == "" or (who.distance_to(PLACES[where][0]) > FAR and who.distance_to(PLACES[to][0]) > FAR)):
		where = to
		position = Vector3(PLACES[to][0].x, PLACES[to][2], PLACES[to][0].y)
		rotation.y = deg_to_rad(PLACES[to][1])
		if act:
			act.at = PLACES[to][0]
	_time += dt
	_awake = maxf(0.0, _awake - dt)
	var up: float = smoothstep(0.0, 0.8, _awake)
	scale = Vector3(1.0, 1.0 + 0.018 * sin(_time * 1.7), 1.0)
	for n: Node3D in _head:
		n.position = (n.get_meta("own") as Vector3) + Vector3(0.0, 0.028 * up + 0.003 * sin(_time * 1.7), 0.0)
		n.rotation = Vector3(-0.16 * up, 0.0, 0.12 * sin(_time * 1.1) * up)
	var open: bool = up > 0.5 and fmod(_time, 3.1) > 0.13
	for n: Node3D in _parts["open"]:
		n.visible = open
	for n: Node3D in _parts["shut"]:
		n.visible = not open


func stroke() -> void:
	_awake = 6.0
