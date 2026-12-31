class_name Traveller
extends Node3D
## The one we play. Where they are is a place on the flat map; only the picture is bent.

signal stepped(soft: bool)

const WALK: float = 2.1
const RUN: float = 4.2
const WIDE: float = 0.24
const TIPTOE: float = 0.95
const COATS: Array[Color] = [Color(0.16, 0.40, 0.42), Color(0.72, 0.26, 0.22), Color(0.86, 0.62, 0.20), Color(0.34, 0.46, 0.25), Color(0.44, 0.34, 0.58), Color(0.25, 0.34, 0.52), Color(0.55, 0.36, 0.24), Color(0.80, 0.52, 0.56)]
const SCARVES: Array[Color] = [Color(0.93, 0.40, 0.32), Color(0.95, 0.78, 0.32), Color(0.93, 0.90, 0.82), Color(0.40, 0.68, 0.70), Color(0.56, 0.72, 0.36), Color(0.72, 0.54, 0.80), Color(0.30, 0.36, 0.52), Color(0.95, 0.62, 0.42)]
const KINDS: PackedStringArray = ["traveller", "fox", "rabbit", "mouse", "bear"]

var map: LandMap
var at: Vector2
var going: Vector2 = Vector2.ZERO      ## metres in a second
var facing: float = 0.0
var busy: String = ""                  ## a movement that plays until we walk again: sit, wave
var tool: String = ""                  ## what the hand holds
var up: float = 0.0                    ## how much higher a seat is than the ground
var out: Vector2 = Vector2.INF         ## where one stands after getting up from it
var softly: bool = false               ## on tiptoe
var _once: float = 0.0                 ## seconds left of a movement that is played one time
var _hand: BoneAttachment3D
var _above: Node3D                     ## a thing held up for everybody to see
var _body: Node3D
var _moves: AnimationPlayer
var _way: float = 0.0
var _height: float = 0.0


func _init(m: LandMap, start: Vector2) -> void:
	map = m
	at = start
	name = "Traveller"


func _ready() -> void:
	wear("traveller", 0, 0)
	_height = map.floor_at(at.x, at.y)
	_show(0.0)


## what one can be here, and the dyes of the first and the second piece of clothing
func kinds() -> PackedStringArray:
	return KINDS


func dyes(second: bool) -> Array[Color]:
	return SCARVES if second else COATS


## how a thing looks here
func _thing(id: String) -> Node3D:
	return Art.thing(id)


## who we are: the kind of body, and the dye of coat and scarf
func wear(kind: String, coat: int, scarf: int) -> void:
	if _body:
		_body.queue_free()
	_body = Art.someone(kind, COATS[coat], SCARVES[scarf])
	add_child(_body)
	_moves = _body.find_child("AnimationPlayer", true, false)
	_hand = BoneAttachment3D.new()
	(_body.find_children("*", "Skeleton3D", true, false)[0] as Node).add_child(_hand)
	_hand.bone_name = "handR"
	hold(tool)


func hold(id: String) -> void:
	tool = id
	for c: Node in _hand.get_children():
		c.queue_free()
	if id != "":
		_hand.add_child(_thing(id))


## where the end of the tool is
func tip(far: float) -> Vector3:
	return _hand.global_transform * Vector3(0, 0, far)


## holds something up over the head; "" puts it away
func lift(id: String) -> void:
	if _above:
		_above.queue_free()
		_above = null
	if id != "":
		_above = _thing(id)
		_above.scale = Vector3.ONE * float(Shelf.one("items", id).get("size", 1.0)) * (0.9 if id in ["net", "rod", "spade"] else 1.9)
		_above.position = Vector3(0.0, 1.58, 0.12)
		add_child(_above)


## plays a movement one time; walking has to wait for it
func once(clip: String, speed: float = 1.0) -> float:
	rise()
	busy = clip
	going = Vector2.ZERO
	_moves.stop()
	_moves.play(clip, 0.08)
	_moves.speed_scale = speed
	_once = _moves.get_animation(clip).length / speed
	return _once


## want: where the player pushes, already turned to the map, no longer than 1
func walk(want: Vector2, run: bool, dt: float) -> void:
	if _once > 0.0:
		_once -= dt
		want = Vector2.ZERO
		if _once <= 0.0:
			busy = ""
	elif want.length() > 0.12:
		rise()
		busy = ""
	elif busy != "":
		want = Vector2.ZERO
	var goal: Vector2 = want * (TIPTOE if softly else (RUN if run else WALK))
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


## sits down on something; up: how high it is, exit: where one gets up to
func sit(where: Vector2, towards: float, high: float = 0.0, exit: Vector2 = Vector2.INF) -> void:
	act("sit", towards)
	at = where
	up = high
	out = exit


## leaves a seat that stands where nobody can stand
func rise() -> void:
	if out != Vector2.INF:
		at = out
	out = Vector2.INF
	up = 0.0


## where we would stand now
func stands() -> Vector2:
	return at if out == Vector2.INF else out


func act(clip: String, towards: float) -> void:
	rise()
	busy = clip
	_once = 0.0                            # or the end of the last movement would end this one too
	going = Vector2.ZERO
	facing = towards


func _show(dt: float) -> void:
	_height = lerpf(_height, map.floor_at(at.x, at.y), 1.0 - exp(-dt * 16.0)) if dt > 0.0 else map.floor_at(at.x, at.y)
	position = Vector3(at.x, _height + (up if busy == "sit" else 0.0), at.y)
	_body.rotation.y = facing
	var speed: float = going.length()
	var t: String = "" if tool == "" else "_t"
	if _once > 0.0:
		return
	if _above:
		_above.rotation.y += dt * 1.2
	if busy != "":
		_play(busy, 1.0)
	elif softly:
		_play("tiptoe" if speed > 0.15 else "ready", 1.0)
	elif speed > 3.0:
		_play("run" + t, 1.35 * speed / RUN)
	elif speed > 0.25:
		_play("walk" + t, 2.0 * speed / WALK)
	else:
		_play("idle" + t, 1.0)


func _play(clip: String, speed: float) -> void:
	if _moves.current_animation != clip:
		_moves.play(clip, 0.18)
	_moves.speed_scale = speed
