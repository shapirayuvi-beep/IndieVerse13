class_name NeonWalker
extends Traveller
## The one we play, in the bodies and clothes of this world

const BODIES: Dictionary[String, String] = {"traveller": "neon_player", "fox": "neon_fox", "rabbit": "neon_rabbit", "mouse": "neon_mouse", "bear": "neon_bear", "cube": "neon_cube"}
const JACKETS: Array[Color] = [Color(0.95, 0.42, 0.20), Color(0.90, 0.26, 0.42), Color(0.96, 0.72, 0.22), Color(0.30, 0.66, 0.42), Color(0.52, 0.36, 0.86), Color(0.22, 0.42, 0.86), Color(0.30, 0.30, 0.42), Color(0.92, 0.88, 0.82)]
const LININGS: Array[Color] = [Color(0.20, 0.62, 0.66), Color(0.98, 0.50, 0.72), Color(1.0, 0.78, 0.36), Color(0.62, 0.90, 0.46), Color(0.70, 0.54, 1.0), Color(0.42, 0.70, 1.0), Color(0.98, 0.46, 0.36), Color(0.95, 0.93, 0.88)]


func kinds() -> PackedStringArray:
	return PackedStringArray(BODIES.keys())


func dyes(second: bool) -> Array[Color]:
	return LININGS if second else JACKETS


func _thing(id: String) -> Node3D:
	return NeonPaint.thing("neon_" + id) if NeonPaint.has("neon_" + id) else Art.thing(id)


func wear(kind: String, coat: int, scarf: int) -> void:
	if _body:
		_body.queue_free()
	_body = NeonPaint.someone(BODIES[kind], JACKETS[coat], LININGS[scarf])
	add_child(_body)
	_moves = _body.find_child("AnimationPlayer", true, false)
	_hand = BoneAttachment3D.new()
	(_body.find_children("*", "Skeleton3D", true, false)[0] as Node).add_child(_hand)
	_hand.bone_name = "handR"
	hold(tool)
