class_name NeonPaint
extends RefCounted
## Loads the models of the neon street and gives every piece its material (neon/shaders). Models come from tools/make_neon.py

const SHADER: String = "res://neon/shaders/%s.gdshader"

static var _made: Dictionary[String, ShaderMaterial] = {}


static func paint(shader: String, key: String = "", values: Dictionary = {}) -> ShaderMaterial:
	var id: String = shader + "/" + key
	if not _made.has(id):
		var m: ShaderMaterial = ShaderMaterial.new()
		m.shader = load(SHADER % shader)
		if shader in ["wall", "ground"]:
			m.set_shader_parameter("grunge", Art.tex("neon_grunge"))
		if shader == "wall":
			m.set_shader_parameter("grunge_nrm", Art.tex("neon_grunge_nrm"))
		for k: String in values:
			m.set_shader_parameter(k, values[k])
		_made[id] = m
	return _made[id]


static func thing(name: String) -> Node3D:
	var n: Node3D = (load(Art.MODELS % name) as PackedScene).instantiate()
	n.name = name
	for m: MeshInstance3D in Art.meshes(n):
		var kind: String = m.mesh.surface_get_material(0).resource_name
		m.material_override = paint(kind, "swims", {"swims": 1.0}) if name == "neon_koi" else paint(kind)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if kind in ["wall", "voxel"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.lod_bias = 8.0
	return n


## somebody with a skeleton, dyed in two colours
static func someone(name: String, a: Color, b: Color) -> Node3D:
	var n: Node3D = (load(Art.MODELS % name) as PackedScene).instantiate()
	n.name = name
	for m: MeshInstance3D in Art.meshes(n):
		var pictures: String = m.mesh.surface_get_material(0).resource_name
		m.material_override = paint("folk", name + a.to_html() + b.to_html(), {"col_tex": Art.tex(pictures + "_col"), "dye_a": a, "dye_b": b})
		m.lod_bias = 6.0
	var player: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	for clip: StringName in player.get_animation_list():
		if clip not in Art.ONCE:
			player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	return n
