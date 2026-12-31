class_name NeonEye
extends Camera3D
## Follows low behind the walker, so that the city stands over us. Never goes into a wall: it comes nearer instead

## how far down we look (degrees), how far away (metres)
const HEIGHTS: Array[Vector2] = [Vector2(4.0, 4.3), Vector2(9.0, 7.4), Vector2(24.0, 10.5)]

const CLOSE: float = 0.12

var turn: int = 0                      ## twelfths of a circle
var level: int = 1
var fixed: Array[Vector3] = []         ## from where, to where: a place with an eye of its own
var _back: float = 0.0                ## seconds in which we glide back from such a place
var _yaw: float = 0.0
var _down: float = HEIGHTS[1].x
var _far: float = HEIGHTS[1].y
var _look: Vector3
var _from: Vector3


func _init() -> void:
	fov = 46.0
	near = CLOSE
	far = 420.0


func jump(who: Vector3) -> void:
	_look = who
	_yaw = turn * TAU / 12.0
	_down = HEIGHTS[level].x
	_far = HEIGHTS[level].y
	follow(who, 10.0)


func follow(who: Vector3, dt: float) -> void:
	var soft: float = 1.0 - exp(-dt * 5.0)
	var aim: Vector3
	var from: Vector3
	if fixed.size() == 2:
		from = fixed[0]
		aim = fixed[1]
	else:
		_look = _look.lerp(who, soft)
		_yaw = lerp_angle(_yaw, turn * TAU / 12.0, soft)
		_down = lerpf(_down, HEIGHTS[level].x, soft)
		_far = lerpf(_far, HEIGHTS[level].y, soft)
		aim = _look + Vector3(0.0, 1.45, 0.0)
		var d: float = deg_to_rad(_down)
		var way: Vector3 = Vector3(sin(_yaw) * cos(d), sin(d), cos(_yaw) * cos(d))
		var room: float = _room(aim, way)
		from = aim + way * room
		if room < 1.4:                                    # with our back to a wall: along the wall, and higher
			var wide: float = 8.2 if from.z < -11.2 and aim.z < -11.2 else 4.1
			from.x = clampf(from.x, -wide, wide)
			if aim.z < -23.9:
				from.z = minf(from.z, -23.95)
			from.y += (1.4 - minf(room, from.distance_to(aim))) * 1.1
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
	return push.rotated(-_yaw)
