class_name World
extends Node3D
## Phase G0: one corner of Hearth. Puts the land, the things on it, the light and the traveller together

const MAP: String = "res://data/maps/corner"
const MINUTES_IN_A_DAY: float = 24.0   ## of ours, until the real clock comes in a later phase

var map: LandMap
var hour: float = 16.2
var who: Traveller
var eye: Eye
var hints: Hints
var meadow: Meadow
var fixed: bool = false                ## for pictures and measuring: the hour stands still and no keys count
var _sun: DirectionalLight3D
var _env: Environment
var _sky: ShaderMaterial
var _lights: Array[Array] = []         ## light, place, strength, burns by day too
var _acts: Array[Dictionary] = []
var _fox: Node3D
var _rush: float = 0.0
var _steps: Array[AudioStreamPlayer] = []
var _airs: Dictionary[String, AudioStreamPlayer] = {}
var _shown: float = -1.0


func _ready() -> void:
	TranslationServer.set_locale("en")
	Keys.set_up()
	map = LandMap.from_file(MAP + ".txt")
	_light()
	add_child(Ground.new(map))
	var bare: Array[Vector3] = _things()
	meadow = Meadow.new(map, 1.0, bare)
	add_child(meadow)
	_folk()
	who = Traveller.new(map, Vector2(19.6, 30.6))
	add_child(who)
	eye = Eye.new()
	add_child(eye)
	eye.jump(who.position)
	eye.make_current()
	hints = Hints.new()
	add_child(hints)
	_sounds()
	_hour_changed()
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if not args.is_empty():
		var tour: Node = (load("res://tests/tour.gd") as GDScript).new()
		tour.set("world", self)
		tour.set("args", args)
		add_child(tour)


func _process(dt: float) -> void:
	dt = minf(dt, 0.1)
	if not fixed:
		var push: Vector2 = Input.get_vector("left", "right", "up", "down")
		who.walk(eye.on_map(push), Input.is_action_pressed("run"), dt)
		hour = fposmod(hour + dt * 24.0 / (MINUTES_IN_A_DAY * 60.0) + _rush * dt, 24.0)
		_rush = move_toward(_rush, 0.0, dt * 1.6)
		_offer()
	eye.follow(who.position, who.going, dt)
	RenderingServer.global_shader_parameter_set("walker", Vector4(who.position.x, who.position.y, who.position.z, 0.62))
	_hour_changed()
	for l: Array in _lights:
		(l[0] as Node3D).position = eye.bent(l[1])


func _unhandled_input(e: InputEvent) -> void:
	if fixed:
		return
	if e.is_action_pressed("turn_left"):
		eye.turn -= 1
	elif e.is_action_pressed("turn_right"):
		eye.turn += 1
	elif e.is_action_pressed("tilt"):
		eye.level = (eye.level + 1) % Eye.HEIGHTS.size()
	elif e.is_action_pressed("later"):
		_rush = 2.6
	elif e.is_action_pressed("help"):
		hints.flip_help()
	elif e.is_action_pressed("act"):
		_do()
	elif e.is_action_pressed("leave"):
		get_tree().quit()
	elif e is InputEventMouseButton and e.is_pressed():
		var b: MouseButton = (e as InputEventMouseButton).button_index
		if b == MOUSE_BUTTON_WHEEL_UP:
			eye.level = maxi(0, eye.level - 1)
		elif b == MOUSE_BUTTON_WHEEL_DOWN:
			eye.level = mini(Eye.HEIGHTS.size() - 1, eye.level + 1)


# ------------------------------------------------------------------ light
func _light() -> void:
	_sun = DirectionalLight3D.new()
	_sun.shadow_enabled = true
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_sun.directional_shadow_max_distance = 36.0
	_sun.directional_shadow_fade_start = 0.85
	_sun.shadow_bias = 0.03
	_sun.shadow_normal_bias = 0.6
	_sun.shadow_blur = 1.3
	add_child(_sun)
	_env = Environment.new()
	_env.background_mode = Environment.BG_SKY
	_sky = Art.paint("sky")
	_env.sky = Sky.new()
	_env.sky.sky_material = _sky
	_env.sky.radiance_size = Sky.RADIANCE_SIZE_32
	_env.sky.process_mode = Sky.PROCESS_MODE_QUALITY
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.tonemap_white = 3.0
	var w: WorldEnvironment = WorldEnvironment.new()
	w.environment = _env
	add_child(w)


func _hour_changed() -> void:
	if absf(hour - _shown) < 0.002:
		return
	_shown = hour
	var l: Day.Light = Day.at(hour)
	_sun.light_color = l.sun
	_sun.light_energy = l.power
	_sun.rotation = Vector3(-deg_to_rad(l.up), deg_to_rad(l.side), 0.0)
	_env.ambient_light_color = l.ambient
	_env.ambient_light_energy = l.ambient_power
	_sky.set_shader_parameter("top", l.top)
	_sky.set_shader_parameter("low", l.low)
	_sky.set_shader_parameter("stars", smoothstep(0.7, 1.0, l.night))
	var air: Color = l.air.srgb_to_linear()
	RenderingServer.global_shader_parameter_set("haze", Vector4(air.r, air.g, air.b, 0.0))
	RenderingServer.global_shader_parameter_set("night", l.night)
	for q: Array in _lights:
		(q[0] as OmniLight3D).light_energy = float(q[2]) * (maxf(l.night, 0.25) if q[3] else l.night)
		(q[0] as OmniLight3D).visible = q[3] or l.night > 0.02
	hints.hour(hour)
	if _airs.has("wind"):
		_airs["wind"].volume_db = linear_to_db(0.02 + 0.30 * (1.0 - l.night))
		_airs["night"].volume_db = linear_to_db(0.001 + 0.42 * l.night)


func _lamp(at: Vector3, colour: Color, strength: float, reach: float, by_day: bool = false) -> void:
	var o: OmniLight3D = OmniLight3D.new()
	o.light_color = colour
	o.omni_range = reach
	o.omni_attenuation = 1.3
	o.light_specular = 0.0
	add_child(o)
	_lights.append([o, at, strength, by_day])


# ------------------------------------------------------------------ things and neighbours
func _things() -> Array[Vector3]:
	var bare: Array[Vector3] = []
	var list: Array = JSON.parse_string(FileAccess.get_file_as_string(MAP + ".json"))
	for t: Array in list:
		var kind: String = t[0]
		var x: float = t[1]
		var z: float = t[2]
		var size: float = t[4]
		var n: Node3D = Art.thing(kind, false, kind == "campfire")
		var y: float = LandMap.SEA if map.shore_at(x, z) > 0.0 else map.height_at(x, z)
		n.position = Vector3(x, (0.0 if kind == "boards" else y) + float(t[5]), z)
		n.rotation.y = deg_to_rad(t[3])
		n.scale = Vector3.ONE * size
		add_child(n)
		if float(t[6]) > 0.0:
			map.stops.append(Vector3(x, z, t[6]))
			bare.append(Vector3(x, z, float(t[6]) + (0.0 if kind.begins_with("bush") else 0.1)))
		if kind == "lamp":
			_lamp(n.transform * Vector3(0.0, 3.5, 0.65), Color(1.0, 0.72, 0.38), 2.6, 6.5)
		elif kind == "pad":
			bare.append(Vector3(x, z, 2.95))
		elif kind == "campfire":
			bare.append(Vector3(x, z, 1.35))
			_fire(Vector3(x, y + 0.12, z))
			map.stops.append(Vector3(x - 2.3, z, 0.42))
			map.stops.append(Vector3(x + 2.3, z, 0.42))
			_acts.append({"at": Vector2(x - 1.6, z + 0.2), "seat": Vector2(x - 2.08, z + 0.1), "what": "Sit by the fire", "do": "sit", "face": PI * 0.5})
	_house(Vector2(16.0, 24.2), 0.74)
	return bare


func _house(at: Vector2, size: float) -> void:
	var y: float = map.height_at(at.x, at.y)
	for part: String in ["cabin", "cabin_roof"]:
		var n: Node3D = Art.thing(part, true)
		n.position = Vector3(at.x, y + (0.08 if part == "cabin_roof" else 0.02), at.y)
		n.scale = Vector3.ONE * size
		add_child(n)
	map.walls.append(Rect2(at.x - 3.5 * size, at.y - 2.8 * size, 7.0 * size, 7.3 * size))
	map.stops.append(Vector3(at.x + 4.2 * size, at.y + 1.0 * size, 0.55))
	for x: float in [-1.9, 1.9]:
		_lamp(Vector3(at.x + x * size, y + 1.5 * size, at.y + 4.4 * size), Color(1.0, 0.68, 0.34), 1.5, 4.5)
	_motes(0, Vector3(at.x + 1.9 * size, y + 6.9 * size, at.y - 0.6 * size), Vector3(0.12, 0.05, 0.12), 14)
	_acts.append({"at": Vector2(at.x, at.y + 4.9 * size + 0.25), "what": "Knock", "do": "knock", "face": PI})


func _fire(at: Vector3) -> void:
	for f: Vector4 in [Vector4(0.0, 0.0, 1.0, 1.05), Vector4(0.26, 0.16, 0.62, 0.72), Vector4(-0.25, 0.20, 0.66, 0.80), Vector4(0.05, 0.34, 0.5, 0.5)]:
		var q: QuadMesh = QuadMesh.new()
		q.size = Vector2(f.z, f.w)
		q.center_offset = Vector3(0.0, f.w * 0.45, 0.0)
		var m: MeshInstance3D = MeshInstance3D.new()
		m.mesh = q
		m.material_override = Art.paint("flame")
		m.position = at + Vector3(f.x, 0.0, f.y)
		m.extra_cull_margin = Art.FAR_FALL
		add_child(m)
	_lamp(at + Vector3(0.0, 0.7, 0.0), Color(1.0, 0.56, 0.24), 4.2, 7.5, true)


func _folk() -> void:
	_fox = Art.someone("fox", Color(0.86, 0.66, 0.30), Color(0.32, 0.42, 0.55))
	_fox.position = Vector3(25.05, map.height_at(25.05, 28.3), 28.3)
	_fox.rotation.y = -PI * 0.5
	add_child(_fox)
	(_fox.find_child("AnimationPlayer", true, false) as AnimationPlayer).play("sit")
	map.stops.append(Vector3(25.05, 28.3, 0.3))
	_acts.append({"at": Vector2(24.6, 29.1), "what": "Say hello", "do": "hello", "face": PI * 0.85})
	for q: Array in [["cat", 13.9, 28.5, 0.7, "sit", Color(0.80, 0.50, 0.26)], ["bunny", 26.6, 24.4, -0.8, "idle2", Color(0.66, 0.50, 0.36)], ["bunny", 27.4, 25.1, 2.0, "idle", Color(0.80, 0.74, 0.66)]]:
		var n: Node3D = Art.someone(q[0], q[5], q[5])
		n.position = Vector3(q[1], map.height_at(q[1], q[2]), q[2])
		n.rotation.y = q[3]
		add_child(n)
		(n.find_child("AnimationPlayer", true, false) as AnimationPlayer).play(q[4] as String)
		map.stops.append(Vector3(q[1], q[2], 0.18))
	_motes(1, Vector3(30.0, 0.9, 25.0), Vector3(9.0, 0.5, 8.0), 40)
	_motes(1, Vector3(15.0, 0.9, 34.0), Vector3(7.0, 0.5, 4.0), 22)
	_motes(2, Vector3(24.0, 1.4, 25.0), Vector3(15.0, 1.0, 13.0), 60)


func _motes(kind: int, at: Vector3, spread: Vector3, count: int) -> void:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 11 + kind
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var q: QuadMesh = QuadMesh.new()
	q.size = Vector2(1.0, 1.0)
	mm.mesh = q
	mm.instance_count = count
	for i: int in count:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(rng.randf_range(-1, 1), rng.randf_range(-1, 1), rng.randf_range(-1, 1)) * spread))
	var n: MultiMeshInstance3D = MultiMeshInstance3D.new()
	n.multimesh = mm
	n.position = at
	n.material_override = Art.paint("motes", str(kind), {"kind": kind})
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.extra_cull_margin = Art.FAR_FALL
	add_child(n)


# ------------------------------------------------------------------ what E does here
func nearest_act() -> Dictionary:
	var best: Dictionary = {}
	var far: float = 1.15
	for a: Dictionary in _acts:
		var d: float = (a["at"] as Vector2).distance_to(who.at)
		if d < far:
			far = d
			best = a
	return best


func _offer() -> void:
	var a: Dictionary = nearest_act()
	hints.act("" if a.is_empty() or who.busy != "" else a["what"] as String)


func _do() -> void:
	var a: Dictionary = nearest_act()
	if a.is_empty():
		return
	var fox: AnimationPlayer = _fox.find_child("AnimationPlayer", true, false)
	match a["do"] as String:
		"sit":
			who.at = a["seat"]
			who.act("sit", a["face"])
		"hello":
			who.act("wave", a["face"])
			fox.play("sittalk", 0.25)
			fox.queue("sit")
			hints.say(["Oh, hello! The kettle is nearly singing.", "Sit down. The fire does not mind company.", "Look past the shore. You can see our whole world curl away."].pick_random() as String)
			get_tree().create_timer(3.5).timeout.connect(func() -> void: fox.play("sit", 0.4))
		"knock":
			hints.say("This door opens in a later stage.")


# ------------------------------------------------------------------ sound
func _sounds() -> void:
	for f: String in ["step_soft0", "step_soft1", "step_soft2", "step_hard0", "step_hard1", "step_hard2"]:
		_steps.append(_sound(load("res://audio/%s.wav" % f) as AudioStream, -17.0))
	who.stepped.connect(func(soft: bool) -> void: _steps[(0 if soft else 3) + randi() % 3].play())
	for q: Array in [["wind", "amb_wind"], ["night", "amb_night"]]:
		var s: AudioStreamOggVorbis = load("res://audio/%s.ogg" % q[1])
		s.loop = true
		_airs[q[0] as String] = _sound(s, -14.0)
		_airs[q[0] as String].play()
	for q: Array in [["loc_fire", Vector3(23.0, 0.5, 28.2), 9.0], ["loc_river", Vector3(35.5, 0.0, 31.0), 13.0]]:
		var s: AudioStreamOggVorbis = load("res://audio/%s.ogg" % q[0])
		s.loop = true
		var p: AudioStreamPlayer3D = AudioStreamPlayer3D.new()
		p.stream = s
		p.position = q[1]
		p.max_distance = float(q[2]) + 12.0
		p.unit_size = 5.0
		p.volume_db = -9.0
		add_child(p)
		p.play()


func _sound(s: AudioStream, db: float) -> AudioStreamPlayer:
	var p: AudioStreamPlayer = AudioStreamPlayer.new()
	p.stream = s
	p.volume_db = db
	add_child(p)
	return p
