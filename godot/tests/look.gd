extends Node3D
## Shows models side by side, as the game paints them:  godot --path godot res://tests/look.tscn -- --look=a,b,c --out=FILE [--gap=4] [--down=30] [--clip=walk]

func _ready() -> void:
	var o: Dictionary = {"gap": "4", "down": "30", "clip": "idle", "turn": "25", "hour": "11", "cols": "5"}
	for a: String in OS.get_cmdline_user_args():
		var p: PackedStringArray = a.trim_prefix("--").split("=")
		o[p[0]] = p[1]
	var names: PackedStringArray = (o["look"] as String).split(",")
	var gap: float = float(o["gap"])
	var cols: int = mini(int(o["cols"]), names.size())
	var lines: int = ceili(float(names.size()) / cols)
	var f: MeshInstance3D = MeshInstance3D.new()
	var pl: PlaneMesh = PlaneMesh.new()
	pl.size = Vector2(200, 200)
	f.mesh = pl
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.albedo_color = Color(0.35, 0.42, 0.30)
	f.material_override = mat
	add_child(f)
	for i: int in names.size():
		var bits: PackedStringArray = names[i].split(":")
		var n: Node3D
		if FileAccess.file_exists("res://art/models/%s.glb.import" % bits[0]) and _has_moves(bits[0]):
			n = Art.someone(bits[0], Color(0.3, 0.45, 0.5), Color(0.9, 0.4, 0.3))
			var pl2: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
			pl2.play(bits[1] if bits.size() > 1 else o["clip"] as String)
			if bits.size() > 2:
				pl2.seek(float(bits[2]) * pl2.current_animation_length, true)
				pl2.pause()
		else:
			n = NeonPaint.thing(bits[0]) if bits[0].begins_with("neon_") else Art.thing(bits[0])
		n.position = Vector3((i % cols - (cols - 1) / 2.0) * gap, 0.0, (i / cols - (lines - 1) / 2.0) * gap)
		n.rotation.y = deg_to_rad(float(o["turn"]))
		add_child(n)
		var l: Label3D = Label3D.new()
		l.text = names[i]
		l.font_size = 40
		l.pixel_size = 0.0022 * gap
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		l.no_depth_test = true
		l.position = n.position + Vector3(0, 0, gap * 0.42)
		add_child(l)
		var box: AABB = AABB()
		for m: MeshInstance3D in Art.meshes(n):
			box = box.merge(m.transform * m.get_aabb())
		print(names[i], "  ", box)
	var s: DirectionalLight3D = DirectionalLight3D.new()
	s.rotation = Vector3(-0.8, 0.7, 0)
	s.light_energy = 1.35
	s.shadow_enabled = true
	s.directional_shadow_max_distance = 80
	add_child(s)
	var e: WorldEnvironment = WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.background_mode = Environment.BG_COLOR
	e.environment.background_color = Color(0.6, 0.75, 0.85)
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.environment.ambient_light_color = Color(0.7, 0.8, 0.92)
	e.environment.ambient_light_energy = 0.62
	e.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.environment.tonemap_white = 3.0
	add_child(e)
	RenderingServer.global_shader_parameter_set("bend", Vector4(0, 0, 0, 0))
	RenderingServer.global_shader_parameter_set("haze", Vector4(0.6, 0.75, 0.85, 0))
	var c: Camera3D = Camera3D.new()
	c.fov = 25
	var d: float = deg_to_rad(float(o["down"]))
	var far: float = maxf(cols * gap * 0.62 / 0.394, lines * gap * 1.15 / 0.443)
	add_child(c)
	c.position = Vector3(0, sin(d), cos(d)) * far + Vector3(0, gap * 0.12, 0)
	c.look_at(Vector3(0, gap * 0.12, 0))
	for i: int in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(o["out"])
	get_tree().quit()


func _has_moves(name_: String) -> bool:
	var n: Node = (load(Art.MODELS % name_) as PackedScene).instantiate()
	var yes: bool = n.find_child("AnimationPlayer", true, false) != null
	n.free()
	return yes
