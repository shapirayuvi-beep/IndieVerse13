class_name NeonEye
extends Eye
## Follows low behind the walker, so that the city stands over us. Never goes into a wall: it comes nearer instead

## how far down we look (degrees), how far away (metres)
const TALL: Array[Vector2] = [Vector2(4.0, 4.3), Vector2(9.0, 7.4), Vector2(24.0, 10.5)]

const CLOSE: float = 0.12

var room: int = -1                    ## in a house: which of its looks we have, or -1
var fixed: Array[Vector3] = []         ## from where, to where: a place with an eye of its own
var _back: float = 0.0                ## seconds in which we glide back from such a place
var _from: Vector3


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
		aim = fixed[1] if close == Vector3.INF else fixed[1].lerp(close + Vector3(0.0, 0.7, 0.0), 0.55)
	else:
		var want: Vector2 = TALL[level] if close == Vector3.INF else Vector2(pose.x * 0.5, pose.y * 0.72)      # this lens is wider, and it stands lower
		look = look.lerp(who if close == Vector3.INF else close, soft)
		_yaw = lerp_angle(_yaw, angle(), soft)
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


## how far back the eye may go before it stands in a house
func _room(aim: Vector3, way: Vector3) -> float:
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
		free += 0.1
	return minf(free, _far)


func on_map(push: Vector2) -> Vector2:
	if room >= 0:                                         # in the house we look along the room, not at our back
		return Vector2(-push.y, push.x) * (1.0 if room != 1 else -1.0)
	return push.rotated(-_yaw)


## the city is flat
func bent(p: Vector3) -> Vector3:
	return p
