class_name Eye
extends Camera3D
## Looks down on the traveller from behind. Turns in soft steps of 45 degrees and has three heights.
## It is also the one place that knows where the planet bends, because the planet always bends away from what we look at.

const RADIUS: float = 34.0
## how far down we look (degrees), how far away (metres)
const HEIGHTS: Array[Vector2] = [Vector2(24.0, 8.5), Vector2(37.0, 12.5), Vector2(54.0, 21.0)]

static var round_: float = 1.0         ## 1: the planet as it is, less: flatter (a setting)

var turn: int = 0                      ## eighths of a circle
var level: int = 1
var look: Vector3
var close: Vector3 = Vector3.INF       ## while somebody talks or something happens: look here
var pose: Vector2 = Vector2(27.0, 7.2) ## and from so far down, so far away
var _yaw: float = 0.0
var _down: float = HEIGHTS[1].x
var _far: float = HEIGHTS[1].y


func _init() -> void:
	name = "Eye"
	fov = 33.0
	near = 0.5
	far = 120.0


## which way the eye stands from what it looks at
func angle() -> float:
	return turn * TAU / 8.0


## which way somebody who stands at p looks at us
func towards(_p: Vector3) -> float:
	return angle()


func heights() -> Array[Vector2]:
	return HEIGHTS


func jump(to: Vector3) -> void:
	look = to
	_yaw = angle()
	_down = heights()[level].x
	_far = heights()[level].y
	follow(to, Vector2.ZERO, 0.0)


func follow(who: Vector3, going: Vector2, dt: float) -> void:
	var lead: Vector3 = who + Vector3(going.x, 0.0, going.y) * 0.22
	var soft: float = 1.0 - exp(-dt * 5.5)
	if close != Vector3.INF:
		lead = close
		soft = 1.0 - exp(-dt * 3.2)
	var want: Vector2 = pose if close != Vector3.INF else HEIGHTS[level]
	look = look.lerp(lead, soft)
	_yaw = lerp_angle(_yaw, angle(), soft)
	_down = lerpf(_down, want.x, soft)
	_far = lerpf(_far, want.y, soft)
	var aim: Vector3 = look + Vector3(0.0, 0.85, 0.0)
	var d: float = deg_to_rad(_down)
	position = aim + Vector3(sin(_yaw) * cos(d), sin(d), cos(_yaw) * cos(d)) * _far
	look_at(aim)
	RenderingServer.global_shader_parameter_set("bend", Vector4(look.x, look.z, round_ / (2.0 * RADIUS), 0.0))


## the push of a stick or of keys, turned the way we look
func on_map(push: Vector2) -> Vector2:
	return push.rotated(-angle())


## where on the screen a place is
func on_screen(p: Vector3) -> Vector2:
	return unproject_position(bent(p))


## where something is seen, as opposed to where it is
func bent(p: Vector3) -> Vector3:
	return p - Vector3(0.0, Vector2(p.x - look.x, p.z - look.z).length_squared() * round_ / (2.0 * RADIUS), 0.0)
