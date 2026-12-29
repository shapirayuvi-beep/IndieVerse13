class_name Neighbour
extends Node3D
## Somebody who lives here: walks their own ways, sits, fishes, sleeps, and turns to us when we talk

const SPEED: float = 1.15

var id: String
var world: World
var at: Vector2
var facing: float = 0.0
var place: String = ""
var inside: bool = false
var held: bool = false                 ## the evening tells them what to do, not the timetable
var look_to: Vector2 = Vector2.INF     ## somebody they talk to
var tilt: String = ""                  ## a movement that plays instead of the usual one
var act: World.Act
var _doing: String = "idle"
var _way: PackedVector2Array = []
var _body: Node3D
var _moves: AnimationPlayer
var _people: int
var _t: float = 0.0
var _small: Array[Node3D] = []
var _rod: Node3D
var _y: float = 0.0
var _spot: Vector2 = Vector2.INF        ## a place without a name
var _towards: Vector2 = Vector2.INF     ## what they look at there
var _smalls: Array[Vector2] = []        ## where the two small ones are


func _init(w: World, who: String, start: Vector2) -> void:
	world = w
	id = who
	at = start
	name = who.capitalize()


func _ready() -> void:
	var q: Dictionary = Cast.one(id)
	if q["kind"] == "moss_host":
		_body = Art.thing("moss_host")
		_body.scale = Vector3.ONE * 1.12
		for i: int in 2:
			var s: Node3D = Art.thing("moss_host")
			s.scale = Vector3.ONE * (0.46 if i == 0 else 0.40)
			world.add_child(s)
			_small.append(s)
	else:
		_body = Art.someone(q["kind"], Color.html(q["coat"]), Color.html(q["scarf"]))
		_moves = _body.find_child("AnimationPlayer", true, false)
		if id == "heron":
			var hand: BoneAttachment3D = BoneAttachment3D.new()
			(_body.find_children("*", "Skeleton3D", true, false)[0] as Node).add_child(hand)
			hand.bone_name = "handR"
			_rod = Art.thing("rod")
			_rod.hide()
			hand.add_child(_rod)
	add_child(_body)
	_people = world.map.people.size()
	world.map.people.append(Vector3(at.x, at.y, 0.26))
	_y = world.map.floor_at(at.x, at.y)


## goes to a named place and does something there
func go(to: String, doing: String = "idle") -> void:
	place = to
	_doing = doing
	var goal: Vector2 = spot()
	if inside:
		inside = false
		show()
	_way = world.paths.way(at, goal)
	if _way.is_empty():
		at = goal


## goes to any place, and looks at something there
func go_to(p: Vector2, doing: String = "idle", towards: Vector2 = Vector2.INF) -> void:
	_spot = p
	_towards = towards
	if at.distance_to(p) < 0.3:
		stay()
		_doing = doing
		return
	go("", doing)


## stands still where they are
func stay() -> void:
	place = ""
	_spot = at
	_way = []
	_doing = "idle"


## the head of one of the two small ones
func small(i: int) -> Vector3:
	return _small[i].position


func there() -> bool:
	return _way.is_empty()


## is there at once, for the beginning of a day
func jump(to: String, doing: String) -> void:
	place = to
	_doing = doing
	at = spot()
	_way = []
	if inside and doing != "in":
		inside = false
		show()
	facing = _face()
	_smalls = []
	_y = world.map.floor_at(at.x, at.y)


func spot() -> Vector2:
	if place == "":
		return _spot
	if place == "home":
		return Vector2(Cast.one(id)["home"][0], Cast.one(id)["home"][1])
	return World.SPOTS[place if World.SPOTS.has(place) else place + "_" + id][0]


func _face() -> float:
	if place == "":
		return facing if _towards == Vector2.INF else atan2(_towards.x - at.x, _towards.y - at.y)
	if place == "home":
		return PI * 0.5 if id == "heron" else PI
	return deg_to_rad(World.SPOTS[place if World.SPOTS.has(place) else place + "_" + id][1])


func live(dt: float, hour: float, rain: bool) -> void:
	_t += dt
	if not held:
		var now: Array = Cast.now(id, hour, rain)
		if now[0] != place:
			go(now[0], now[1])
		_doing = now[1]
	var clip: String = "idle"
	var speed: float = 1.0
	if look_to != Vector2.INF:
		var to: Vector2 = look_to - at
		facing = lerp_angle(facing, atan2(to.x, to.y), 1.0 - exp(-dt * 6.0))
		clip = tilt if tilt != "" else ("sittalk" if _way.is_empty() and _doing in ["sit", "doze", "read"] else "talk")
	elif not _way.is_empty():
		var to: Vector2 = _way[0] - at
		var hurry: float = SPEED * (1.7 if rain and place in ["home", "fire"] else 1.0)
		var step: float = hurry * dt
		if to.length() <= step:
			at = _way[0]
			_way.remove_at(0)
		elif at.distance_to(world.who.at) > 0.62 or (world.who.at - at).dot(to) < 0.0:
			at += to.normalized() * step
			clip = "walk"
			speed = hurry / 1.05
			facing = lerp_angle(facing, atan2(to.x, to.y), 1.0 - exp(-dt * 8.0))
	else:
		facing = lerp_angle(facing, _face(), 1.0 - exp(-dt * 5.0))
		clip = {"stand": "idle", "in": "idle", "look": "idle2"}.get(_doing, _doing)
		if _doing == "in" and not inside:
			inside = true
			hide()
	if _rod:
		_rod.visible = clip == "wait"
	_y = lerpf(_y, world.map.floor_at(at.x, at.y), 1.0 - exp(-dt * 14.0))
	position = Vector3(at.x, _y, at.y)
	_body.rotation.y = facing
	world.map.people[_people] = Vector3(at.x, at.y, 0.0 if inside else 0.26)
	if inside:
		world.map.people[_people] = Vector3(-99, -99, 0)
	if _moves:
		if _moves.current_animation != clip:
			_moves.play(clip, 0.25)
		_moves.speed_scale = speed
	else:
		_breathe(dt)
	if act:
		act.at = at


## a heap of moss has no bones: it breathes, sways and hops
func _breathe(dt: float) -> void:
	var talk: float = 1.0 if look_to != Vector2.INF else 0.0
	var b: float = sin(_t * (2.0 + 6.0 * talk)) * (0.012 + 0.022 * talk)
	_body.scale = Vector3(1.12 - b, 1.12 + b * 1.6, 1.12 - b)
	_body.rotation.z = sin(_t * 0.9) * 0.03
	_body.position.y = 0.0 if _way.is_empty() else absf(sin(_t * 7.0)) * 0.20
	while _smalls.size() < _small.size():
		_smalls.append(at + Vector2.from_angle(_smalls.size() * 2.0) * 0.9)
	for i: int in _small.size():
		var a: float = (2.3 + i * 0.75) + sin(_t * 0.23 + i * 2.0) * 0.42
		var home: bool = place == "keeper" and _way.is_empty()
		var goal: Vector2 = World.FIRE + Vector2.from_angle(PI + a) * (2.45 + 0.25 * i) if home else at + Vector2.from_angle(facing_side() + (0.5 if i == 0 else -0.6)) * (0.95 + 0.2 * i)
		var far: float = _smalls[i].distance_to(goal)
		_smalls[i] = _smalls[i].move_toward(goal, dt * minf(3.0, 0.4 + far * 1.6))
		var p: Vector2 = _smalls[i]
		var hop: float = absf(sin(_t * (3.1 + i * 0.7 + 4.0 * minf(1.0, far)) + i)) * (0.16 if far > 0.3 or sin(_t * 0.5 + i * 2.1) > 0.0 else 0.03)
		_small[i].position = world.on_land(p, hop)
		var to: Vector2 = World.FIRE - p if home else (look_to - p if look_to != Vector2.INF else goal - p)
		_small[i].rotation.y = lerp_angle(_small[i].rotation.y, lerp_angle(atan2(to.x, to.y), 0.0, 0.5 if home else 0.0), 1.0 - exp(-dt * 5.0))
		var sq: float = 0.46 - 0.06 * i
		_small[i].scale = Vector3(sq * (1.06 - hop * 0.4), sq * (0.94 + hop * 0.8), sq * (1.06 - hop * 0.4))


## the direction behind them, as an angle on the map
func facing_side() -> float:
	return Vector2(-sin(facing), -cos(facing)).angle()


func head() -> Vector3:
	return position + Vector3(0, 1.32, 0)
