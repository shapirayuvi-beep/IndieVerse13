class_name NeonEye
extends Eye
## Follows low behind the walker, so that the city stands over us. Never goes into a wall: it comes nearer instead

## how far down we look (degrees), how far away (metres)
const TALL: Array[Vector2] = [Vector2(4.0, 4.3), Vector2(9.0, 7.4), Vector2(24.0, 10.5)]

const CLOSE: float = 0.12

var room: int = -1                    ## in a house: which of its looks we have, or -1
var shop: int = 0                     ## in an open shop: -1 on the left of the street, 1 on the right. There we look in from the street
var fixed: Array[Vector3] = []         ## from where, to where: a place with an eye of its own
var things: Array[AABB] = []           ## what came later and is large: a bus, a boat
var _back: float = 0.0                ## seconds in which we glide back from such a place
var _from: Vector3
var _side: int = 0                     ## in a talk: how many steps to the side there is room for the eye
var _talk: Vector3 = Vector3.INF


func _init() -> void:
	fov = 46.0
	near = CLOSE
	far = 420.0
	_down = TALL[1].x
	_far = TALL[1].y


func heights() -> Array[Vector2]:
	return TALL


func angle() -> float:
	return turn * TAU / 12.0


func towards(p: Vector3) -> float:
	return atan2(_from.x - p.x, _from.z - p.z)


## a jump is a step of ten seconds: nothing glides
func jump(to: Vector3) -> void:
	look = to
	_yaw = angle()
	_down = TALL[level].x
	_far = TALL[level].y
	follow(to, Vector2.ZERO, 10.0)


func follow(who: Vector3, _going: Vector2, dt: float) -> void:
	var soft: float = 1.0 - exp(-dt * (5.0 if close == Vector3.INF else 3.4))
	var aim: Vector3
	var from: Vector3
	if fixed.size() == 2:
		from = fixed[0]
		aim = fixed[1] if close == Vector3.INF else fixed[1].lerp(close + Vector3(0.0, 0.7, 0.0), 0.55 if shop == 0 and room != 7 else 0.85)
		if (shop != 0 or room == 7) and close != Vector3.INF:            # a shop is deep: nearer to those who talk
			from = from.lerp(close + Vector3(0.0, 1.2, 0.0), 0.36 if room != 7 else 0.44)
	else:
		var want: Vector2 = TALL[level] if close == Vector3.INF else Vector2(pose.x * 0.5, pose.y * 0.72)      # this lens is wider, and it stands lower
		look = look.lerp(who if close == Vector3.INF else close, soft)
		if close != _talk:
			_talk = close
			_side = 0 if close == Vector3.INF else _beside(close + Vector3(0.0, 0.95, 0.0), want, Vector2(close.x - who.x, close.z - who.z))
		_yaw = lerp_angle(_yaw, angle() + _side * TAU / 12.0, soft)
		_down = lerpf(_down, want.x, soft)
		_far = lerpf(_far, want.y, soft)
		aim = look + Vector3(0.0, 1.45 if close == Vector3.INF else 0.95, 0.0)
		var d: float = deg_to_rad(_down)
		var way: Vector3 = Vector3(sin(_yaw) * cos(d), sin(d), cos(_yaw) * cos(d))
		var free: float = _room(aim, way)
		from = aim + way * free
		if free < 1.4:                                    # with our back to a wall: along the wall, and higher
			var wide: float = 8.2 if from.z < -11.2 and aim.z < -11.2 else 4.1
			from.x = clampf(from.x, -wide, wide)
			if aim.z < -23.9:
				from.z = minf(from.z, -23.95)
			from.y += (1.4 - minf(free, from.distance_to(aim))) * 1.1
	var glides: bool = dt < 10.0 and (fixed.size() == 2 or _back > 0.0)
	_back = 1.4 if fixed.size() == 2 else maxf(0.0, _back - dt)
	if dt >= 10.0:
		_back = 0.0
	_from = _from.lerp(from, 1.0 - exp(-dt * 3.6)) if glides else from
	var was: Basis = basis
	look_at_from_position(_from, aim)
	if glides:
		basis = was.slerp(basis, 1.0 - exp(-dt * 4.0)).orthonormalized()


## where the eye is now
func at() -> Vector3:
	return _from


## from which side one sees two who talk: there is room, nobody hides the other, and we turn no further than we must. other: from us to them
func _beside(aim: Vector3, want: Vector2, other: Vector2) -> int:
	var d: float = deg_to_rad(want.x)
	var best: int = 0
	var least: float = 99.0
	for i: int in [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6]:
		var a: float = angle() + i * TAU / 12.0
		var cost: float = 0.16 * absi(i) + 5.0 * maxf(0.0, 0.85 - _room(aim, Vector3(sin(a) * cos(d), sin(d), cos(a) * cos(d))) / want.y)
		if other.length() > 0.25:
			var k: float = Vector2(sin(a), cos(a)).dot(other.normalized())
			cost += 3.0 * k if k > 0.0 else 2.0 * maxf(0.0, -k - 0.6)      # not from behind them, and not right over our own head
		if cost < least:
			least = cost
			best = i
	return best


## how far back the eye may go before it stands in a house
func _room(aim: Vector3, way: Vector3) -> float:
	for i: int in 9:                                      # quite close to a bus
		var q: float = 0.3 + 0.1 * i
		if things.any(func(b: AABB) -> bool: return b.has_point(aim + way * (q + 0.1))):
			return q
	var free: float = 1.2
	while free < _far:
		var p: Vector3 = aim + way * (free + 0.25)
		var wide: float = 8.2 if p.z < -11.2 else 3.7
		if p.y < (NeonMap.LOW if p.z < -25.5 else (0.0 if p.z > -23.5 else (p.z + 23.5) * 0.6)) + 0.35:
			break
		if aim.z < -23.9 and aim.x < 8.9 and p.z > -23.95 and p.y < 2.6:      # nor behind the railing while we are down at the water
			break
		if p.z < -23.4 and absf(p.x) > 8.4:
			break
		if absf(p.x) > (maxf(wide, absf(aim.x) + 0.1) if (p.z < -11.2) == (aim.z < -11.2) else wide) and p.y < 13.0 and p.z < 12.0:
			break
		if p.y < 4.0 and Vector2(p.x, p.z + 16.0).length() < 2.3 and Vector2(aim.x, aim.z + 16.0).length() > 2.3:      # nor in the core of light
			break
		if things.any(func(b: AABB) -> bool: return b.has_point(p) and not b.has_point(aim)):
			break
		free += 0.1
	return minf(free, _far)


var _mode: int = -1                   ## how the keys lead: -1 as the street lies before us, 0 to 2 in the house, 3 and 4 in a shop on the left and on the right, 5 in the rooms behind, 6 on the roof, 7 in the Archive
var _last: Vector2 = Vector2.ZERO


## whoever holds a key keeps going the same way when the eye jumps to another place; the next key counts from there
func on_map(push: Vector2) -> Vector2:
	var now: int = 3 if shop < 0 else (4 if shop > 0 else room)
	if room >= 0 or _mode in [0, 1, 2, 5, 6, 7] or push.length() < 0.12 or _last == Vector2.ZERO or absf(push.angle_to(_last)) > 0.5:
		_mode = now
	_last = push if push.length() >= 0.12 else Vector2.ZERO
	match _mode:                                          # in the house and in the shops we look along the room, not at our back
		-1:
			return push.rotated(-_yaw)
		1, 3, 7:
			return Vector2(push.y, -push.x)
	return Vector2(-push.y, push.x)


## the city is flat
func bent(p: Vector3) -> Vector3:
	return p
