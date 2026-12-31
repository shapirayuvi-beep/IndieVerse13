class_name NeonMirror
extends SubViewport
## A second eye below the ground sees the street the way a puddle does. neon/shaders/ground.gdshader lays its picture on the road, upside down

const UNDER: int = 2                   ## the layer of what the puddle must not see: the ground itself, the rain

var eye: Camera3D
var _of: Camera3D
var part: float = 0.5                  ## how big the picture is, next to the window


func _init(of: Camera3D) -> void:
	_of = of
	name = "Mirror"
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	use_hdr_2d = true
	msaa_3d = Viewport.MSAA_DISABLED
	positional_shadow_atlas_size = 0
	eye = Camera3D.new()
	eye.cull_mask = 1
	add_child(eye)


## the same look without the glow, which the big picture adds itself
func clothe(from: Environment) -> void:
	var e: Environment = from.duplicate()
	e.glow_enabled = false
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.adjustment_enabled = false
	eye.environment = e


func follow() -> void:
	var window: Vector2i = Vector2i(Vector2(get_parent().get_viewport().get_visible_rect().size) * part)
	if size != window:
		size = window
	eye.fov = _of.fov
	eye.near = _of.near
	eye.far = _of.far
	var b: Basis = _of.global_basis
	var over: Callable = func(v: Vector3) -> Vector3: return Vector3(v.x, -v.y, v.z)
	eye.global_transform = Transform3D(Basis(over.call(b.x), -over.call(b.y), over.call(b.z)), over.call(_of.global_position))
