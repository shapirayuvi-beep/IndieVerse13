class_name NeonPaint
extends RefCounted
## Loads the models of the neon street and gives every piece its material (neon/shaders). Models come from tools/make_neon.py

const LIT: PackedStringArray = ["wall", "voxel", "folk", "ground"]
const SHADER: String = "res://neon/shaders/%s.gdshader"

static var _light: Array = []             ## the lamps as three pictures in space, their corner, their extent
static var _made: Dictionary[String, ShaderMaterial] = {}


static func paint(shader: String, key: String = "", values: Dictionary = {}) -> ShaderMaterial:
	var id: String = shader + "/" + key
	if not _made.has(id):
		var m: ShaderMaterial = ShaderMaterial.new()
		m.shader = load(SHADER % shader)
		if shader in ["wall", "ground", "canal"]:
			m.set_shader_parameter("grunge", Art.tex("neon_grunge"))
		if shader == "wall":
			m.set_shader_parameter("grunge_nrm", Art.tex("neon_grunge_nrm"))
		if shader in LIT:
			var l: Array = light()
			for i: int in 5:
				m.set_shader_parameter(["lamp_neon", "lamp_warm", "lamp_way", "lamp_from", "lamp_size"][i], l[i])
		for k: String in values:
			m.set_shader_parameter(k, values[k])
		_made[id] = m
	return _made[id]


static func light() -> Array:
	if _light.is_empty():
		var f: FileAccess = FileAccess.open("res://art/light/street.bin", FileAccess.READ)
		var n: Vector3i = Vector3i(f.get_32(), f.get_32(), f.get_32())
		var from: Vector3 = Vector3(f.get_float(), f.get_float(), f.get_float())
		var size: Vector3 = Vector3(f.get_float(), f.get_float(), f.get_float())
		for i: int in 3:
			var all: Array[Image] = []
			for z: int in n.z:
				all.append(Image.create_from_data(n.x, n.y, false, Image.FORMAT_RGBAH, f.get_buffer(n.x * n.y * 8)))
			var t: ImageTexture3D = ImageTexture3D.new()
			t.create(Image.FORMAT_RGBAH, n.x, n.y, n.z, false, all)
			_light.append(t)
		_light.append_array([from, size])
	return _light


static func has(name: String) -> bool:
	return ResourceLoader.exists(Art.MODELS % name)


static func thing(name: String) -> Node3D:
	var n: Node3D = (load(Art.MODELS % name) as PackedScene).instantiate()
	n.name = name
	for m: MeshInstance3D in Art.meshes(n):
		var kind: String = m.mesh.surface_get_material(0).resource_name
		m.material_override = paint(kind, "swims", {"swims": 1.0}) if name == "neon_koi" else paint(kind)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if kind in ["wall", "voxel"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.lod_bias = 8.0
	return n


static var _pieces: Dictionary[String, Array] = {}       ## furniture: id -> [mesh, material] of its parts


## a piece of furniture in the colour it was given (tools/neon_furniture.py)
static func piece(id: String, dye: Color, on: bool = true) -> Node3D:
	if _pieces.is_empty():
		var all: Node3D = (load(Art.MODELS % "neon_furniture") as PackedScene).instantiate()
		for m: MeshInstance3D in Art.meshes(all):
			var of: String = String(m.name).get_slice("-", 0)
			if not _pieces.has(of):
				_pieces[of] = []
			_pieces[of].append([m.mesh, m.mesh.surface_get_material(0).resource_name])
		all.free()
	var n: Node3D = Node3D.new()
	n.name = id
	for q: Array in _pieces[id]:
		var m: MeshInstance3D = MeshInstance3D.new()
		m.mesh = q[0]
		var kind: String = q[1]
		match kind:
			"dye":
				m.material_override = paint("wall", "dye" + dye.to_html(), {"dye": dye})
			"lampdye":
				m.material_override = paint("lamp", dye.to_html() + str(on), {"dye": dye, "on": float(on)})
			"light":
				m.material_override = paint("lamp", "light" + str(on), {"dye": Color(1.0, 0.9, 0.7), "on": float(on)})
			_:
				m.material_override = paint(kind)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if kind in ["wall", "voxel", "dye"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.lod_bias = 8.0
		n.add_child(m)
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
