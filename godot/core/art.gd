class_name Art
extends RefCounted
## Loads a model and dresses it in the shaders of this world. Models and pictures come from tools/bring_art.py

const MODELS: String = "res://art/models/%s.glb"
const TEX: String = "res://art/tex/%s.png"
const SHADER: String = "res://world/shaders/%s.gdshader"
const SMALL: PackedStringArray = ["pebbles", "fern", "toadstools", "reeds", "pumpkin", "apples", "crate", "barrel", "logs"]
const LIGHT_SHADOW: PackedStringArray = ["cabin_roof", "ship"]      ## their shadow is thrown by a simpler twin, <name>_far
const ONCE: PackedStringArray = ["swing", "cast", "dig", "pick", "give"]   ## movements that are played one time
const FAR_FALL: float = 9.0            ## metres a thing may sink behind the curve and must still count as seen

static var _made: Dictionary[String, ShaderMaterial] = {}


static func paint(shader: String, key: String = "", values: Dictionary = {}) -> ShaderMaterial:
	var id: String = shader + "/" + key
	if not _made.has(id):
		var m: ShaderMaterial = ShaderMaterial.new()
		m.shader = load(SHADER % shader)
		for k: String in values:
			m.set_shader_parameter(k, values[k])
		_made[id] = m
	return _made[id]


static func tex(name: String) -> Texture2D:
	return load(TEX % name) as Texture2D


## a thing that stands still
static func thing(name: String, hides: bool = false, always_lit: bool = false) -> Node3D:
	var n: Node3D = (load(MODELS % name) as PackedScene).instantiate()
	n.name = name
	for m: MeshInstance3D in meshes(n):
		var set_name: String = m.mesh.surface_get_material(0).resource_name
		m.extra_cull_margin = FAR_FALL
		m.lod_bias = 0.6
		if SMALL.has(name):                # not worth drawing once they are a few dots on the horizon
			m.visibility_range_end = 27.0
		if set_name == "bark":
			m.material_override = paint("bark")
		elif set_name.begins_with("leaf_"):
			var wild: bool = set_name.contains("wild")
			var bush: bool = name.begins_with("bush")
			m.material_override = paint("leaf", set_name + str(bush), {"sheet": tex("wild_sheet" if wild else "leaf_sheet"), "painted": 1.0 if wild else 0.0, "may_hide": not wild,
				"shade": Color(0.17, 0.36, 0.17) if bush else Color(0.20, 0.38, 0.15), "light": Color(0.50, 0.68, 0.27) if bush else Color(0.62, 0.76, 0.28)})
			m.lod_bias = 60.0            # thinning out cards of leaves tears holes in the crown
			if wild:
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif set_name == "painted":
			m.material_override = paint("painted", "flat" if name == "crack" else "", {"wet_bed": 1.0 if name == "crack" else 0.0})
			m.lod_bias = 4.0
		elif set_name == "glow":
			m.material_override = paint("glow", str(always_lit), {"always": 1.0 if always_lit else 0.0})
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			m.material_override = paint("body", set_name + str(hides), {"col_tex": tex(set_name + "_col"), "nrm_tex": tex(set_name + "_nrm"), "may_hide": hides, "lift": 1.35})
	if LIGHT_SHADOW.has(name):
		for m: MeshInstance3D in meshes(n):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var twin: Node3D = thing(name + "_far")
		for m: MeshInstance3D in meshes(twin):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if m.name == "body" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.visible = m.name == "body"
		n.add_child(twin)
	return n


## someone with a skeleton, dyed in two colours
static func someone(name: String, a: Color, b: Color) -> Node3D:
	var n: Node3D = (load(MODELS % name) as PackedScene).instantiate()
	n.name = name
	for m: MeshInstance3D in meshes(n):
		var set_name: String = m.mesh.surface_get_material(0).resource_name
		m.material_override = paint("folk", name + a.to_html() + b.to_html(), {"col_tex": tex(set_name + "_col"), "dye_a": a, "dye_b": b})
		m.extra_cull_margin = FAR_FALL
	var player: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	for clip: StringName in player.get_animation_list():
		if clip in ONCE:
			continue
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	return n


static func meshes(n: Node) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	for m: Node in n.find_children("*", "MeshInstance3D", true, false):
		out.append(m as MeshInstance3D)
	return out
