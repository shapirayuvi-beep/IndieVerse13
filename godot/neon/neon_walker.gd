class_name NeonWalker
extends Traveller
## The one we play, in the clothes of this world

var coat: Color = Color(0.95, 0.42, 0.20)
var lining: Color = Color(0.20, 0.62, 0.66)


func wear(_kind: String, _coat: int, _scarf: int) -> void:
	_body = NeonPaint.someone("neon_player", coat, lining)
	add_child(_body)
	_moves = _body.find_child("AnimationPlayer", true, false)
	_hand = BoneAttachment3D.new()
	(_body.find_children("*", "Skeleton3D", true, false)[0] as Node).add_child(_hand)
	_hand.bone_name = "handR"
