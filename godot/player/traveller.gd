class_name Traveller
extends Node3D
## The one we play. Where they are is a place on the flat map; only the picture is bent.

signal stepped(soft: bool)

const WALK: float = 2.1
const RUN: float = 4.2
const WIDE: float = 0.24
const COAT: Color = Color(0.16, 0.40, 0.42)
const SCARF: Color = Color(0.93, 0.40, 0.32)

var map: LandMap
var at: Vector2
var going: Vector2 = Vector2.ZERO      ## metres in a second
var facing: float = 0.0
var busy: String = ""                  ## a movement that plays until we walk again: sit, wave
var _body: Node3D
var _moves: AnimationPlayer
var _way: float = 0.0
var _height: float = 0.0


func _init(m: LandMap, start: Vector2) -> void:
	map = m
	at = start
	name = "Traveller"


func _ready() -> void:
	_body = Art.someone("traveller", COAT, SCARF)
	add_child(_body)
	_moves = _body.find_child("AnimationPlayer", true, false)
	_height = map.floor_at(at.x, at.y)
	_show(0.0)


## want: where the player pushes, already turned to the map, no longer than 1
func walk(want: Vector2, run: bool, dt: float) -> void:
	if want.length() > 0.12:
		busy = ""
	elif busy != "":
		want = Vector2.ZERO
	var goal: Vector2 = want * (RUN if run else WALK)
	going = going.lerp(goal, 1.0 - exp(-dt * (11.0 if goal.length() > going.length() else 14.0)))
	if going.length() < 0.05 and want == Vector2.ZERO:
		going = Vector2.ZERO
	var was: Vector2 = at
	at = map.step(at, going * dt, WIDE)
	if want.length() > 0.12:
		facing = lerp_angle(facing, atan2(want.x, want.y), 1.0 - exp(-dt * 12.0))
	_way += was.distance_to(at)
	var stride: float = 0.85 if going.length() > 3.0 else 0.52
	if _way > stride:
		_way = 0.0
		stepped.emit(map.path_at(at.x, at.y) < 0.4 and map.cell(at.x, at.y) != "=")
	_show(dt)


func act(clip: String, towards: float) -> void:
	busy = clip
	going = Vector2.ZERO
	facing = towards


func _show(dt: float) -> void:
	_height = lerpf(_height, map.floor_at(at.x, at.y), 1.0 - exp(-dt * 16.0)) if dt > 0.0 else map.floor_at(at.x, at.y)
	position = Vector3(at.x, _height, at.y)
	_body.rotation.y = facing
	var speed: float = going.length()
	if busy != "":
		_play(busy, 1.0)
	elif speed > 3.0:
		_play("run", 1.35 * speed / RUN)
	elif speed > 0.25:
		_play("walk", 2.0 * speed / WALK)
	else:
		_play("idle", 1.0)


func _play(clip: String, speed: float) -> void:
	if _moves.current_animation != clip:
		_moves.play(clip, 0.18)
	_moves.speed_scale = speed
