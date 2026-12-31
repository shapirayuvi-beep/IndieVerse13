extends Node3D
## Takes the little pictures of things for the pockets, from the models themselves:  godot --path godot res://tools/draw_icons.tscn     writes art/icons/<name>.png
## with  -- neon  those of the city: art/icons/neon_<name>.png

const SIZE: int = 160
## name: turn, how far we look down, roll (degrees)
const POSE: Dictionary[String, Vector3] = {"net": Vector3(100, 10, 42), "rod": Vector3(96, 8, 40), "spade": Vector3(70, 14, 48), "branch": Vector3(20, 40, 0), "feather": Vector3(70, 60, 20), "letter": Vector3(-20, 62, 0), "shell": Vector3(20, 55, 0), "blue_hour_butterfly": Vector3(30, 62, 0), "campfire_moth": Vector3(20, 66, 0), "polite_wasp": Vector3(55, 30, 0), "acorn_beetle": Vector3(50, 42, 0), "boot": Vector3(60, 15, 0)}


func _ready() -> void:
	var vp: SubViewport = SubViewport.new()
	vp.size = Vector2i(SIZE, SIZE) * 2
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_8X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var s: DirectionalLight3D = DirectionalLight3D.new()
	s.rotation = Vector3(-0.85, 0.6, 0)
	s.light_energy = 1.3
	vp.add_child(s)
	var e: WorldEnvironment = WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.environment.ambient_light_color = Color(0.85, 0.88, 0.95)
	e.environment.ambient_light_energy = 0.75
	vp.add_child(e)
	var c: Camera3D = Camera3D.new()
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	vp.add_child(c)
	c.make_current()
	RenderingServer.global_shader_parameter_set("bend", Vector4(0, 0, 0, 0))
	RenderingServer.global_shader_parameter_set("haze", Vector4(0, 0, 0, 0))
	RenderingServer.global_shader_parameter_set("night", 0.0)
	var names: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/items.json"))["rows"].map(func(r: Dictionary) -> String: return r["id"])
	var neon: bool = "neon" in OS.get_cmdline_user_args()
	if neon:
		names.append("key")
		RenderingServer.global_shader_parameter_set("city_neon", 0.75)
	for n: String in names:
		var m: Node3D = NeonPaint.thing("neon_" + n) if neon else Art.thing(n)
		var pose: Vector3 = POSE.get(n, Vector3(62, 18, 0))
		var hold: Node3D = Node3D.new()
		hold.add_child(m)
		vp.add_child(hold)
		m.rotation.y = deg_to_rad(pose.x)
		hold.rotation = Vector3(deg_to_rad(pose.y), 0, 0)
		hold.rotation.z = deg_to_rad(pose.z)
		var low: Vector2 = Vector2(9, 9)
		var high: Vector2 = Vector2(-9, -9)
		for q: MeshInstance3D in Art.meshes(m):
			q.visibility_range_end = 0.0
			var t: Transform3D = hold.transform * m.transform * q.transform
			for v: Vector3 in q.mesh.get_faces():
				var p: Vector3 = t * v
				low = low.min(Vector2(p.x, p.y))
				high = high.max(Vector2(p.x, p.y))
		var mid: Vector2 = (low + high) / 2.0
		c.position = Vector3(mid.x, mid.y, 6.0)
		c.size = maxf(high.x - low.x, high.y - low.y) * 1.08
		for i: int in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im: Image = vp.get_texture().get_image()
		im.convert(Image.FORMAT_RGBA8)
		for y: int in im.get_height():          # the picture comes with its colour already dimmed at the edge
			for x: int in im.get_width():
				var k: Color = im.get_pixel(x, y)
				if k.a > 0.0 and k.a < 1.0:
					im.set_pixel(x, y, Color(minf(1.0, k.r / k.a), minf(1.0, k.g / k.a), minf(1.0, k.b / k.a), k.a))
		im.resize(SIZE, SIZE, Image.INTERPOLATE_LANCZOS)
		im.save_png("res://art/icons/%s%s.png" % ["neon_" if neon else "", n])
		hold.queue_free()
		await get_tree().process_frame
	get_tree().quit()
