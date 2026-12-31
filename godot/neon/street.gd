extends Node3D
## A sample of the new look: one street inside a computer, one walker, one neighbour, one capsule to live in.
## The game that was here before is untouched; PLAY-NEON.bat opens this, PLAY-HEARTH.bat opens the other.

const POLES: Array[Vector3] = [Vector3(-2.25, 3.55, 6.8), Vector3(2.25, 3.55, 0.6), Vector3(-2.25, 3.55, -7.8), Vector3(2.25, 3.55, -9.5), Vector3(-3.55, 3.55, -23.3), Vector3(5.45, 3.55, -23.3)]
## in the room: from the street through the wall that is not drawn then, from the back wall towards the window, and up on the loft. from, to, how near things may come
const HOME_EYES: Array[Array] = [[Vector3(5.75, 2.75, -17.5), Vector3(12.0, 1.30, -17.5), 2.75], [Vector3(14.25, 1.95, -16.75), Vector3(8.8, 1.20, -18.1), 0.12], [Vector3(9.35, 4.45, -17.9), Vector3(14.0, 3.35, -18.1), 2.4]]

var words: Dictionary
var map: NeonMap = NeonMap.new()
var who: NeonWalker
var knight: Node3D
var knight_moves: AnimationPlayer
var eye: NeonEye = NeonEye.new()
var mirror: NeonMirror
var env: Environment
var moon: DirectionalLight3D
var hour: float = 22.0
var sky: Vector3 = Vector3(0.8, 0.5, 1.0)    ## rain, cloud, wind
var wet: float = 1.0                   ## how wet the ground is. Puddles stay for about ten minutes
var awake: float = 1.0                 ## how well the core burns
var indoors: bool = false
var talking: Array = []                ## what is still to be said
var told: int = 0
var deaf: bool = false                 ## a test holds the keys
var _acts: Array[Dictionary] = []
var _house: Node3D
var _home: Node3D
var home_light: Color = Color("ffb673")
var home_glow: float = 1.0             ## 0 until the key is ours
var _low: float = 0.0                  ## are we down at the canal? 0 to 1
var _core: Node3D
var _koi: Node3D
var _flyers: Array[Node3D] = []
var _hint: Label
var _name: Label
var _said: Label
var _box: PanelContainer
var _sounds: Sounds
var _rain: AudioStreamPlayer
var _time: float = 0.0
var _falling: MultiMeshInstance3D


func _ready() -> void:
	Keys.set_up()
	words = JSON.parse_string(FileAccess.get_file_as_string("res://neon/words.json"))
	_air()
	_build()
	_people()
	_front()
	_noise()
	add_child(eye)
	mirror = NeonMirror.new(eye)
	add_child(mirror)
	for q: String in ["ground", "canal"]:
		NeonPaint.paint(q).set_shader_parameter("below", mirror.get_texture())
	NeonLevel.apply(mirror, _falling)
	show_hour(0.0)
	eye.jump(who.position)
	mirror.follow()
	if OS.get_cmdline_user_args().size() > 0:
		add_child((load("res://neon/tour.gd") as GDScript).new(self))


# ------------------------------------------------------------------ the light of this hour in this weather
func show_hour(dt: float) -> void:
	var l: NeonDay.Look = NeonDay.at(hour)
	var grey: float = sky.y
	wet = move_toward(wet, 1.0 if sky.x > 0.05 else 0.0, dt * (0.08 if sky.x > 0.05 else 1.0 / 600.0))
	var day: float = clampf(l.fall_much / 0.42, 0.0, 1.0)
	var dull: Callable = func(c: Color, much: float) -> Color:
		var g: float = c.get_luminance()
		return c.lerp(Color(g * 0.90, g * 0.94, g * 1.06), grey * much)
	moon.light_energy = 0.28 * (1.0 - day)
	env.ambient_light_color = dull.call(l.ambient, 0.4)
	env.ambient_light_energy = l.ambient_power
	env.fog_light_color = dull.call(l.fog, 0.5)
	env.fog_density = l.fog_much * (1.0 + 0.5 * sky.x)
	var put: Callable = func(called: String, c: Color, k: float, w: float) -> void:
		var q: Color = c.srgb_to_linear()
		RenderingServer.global_shader_parameter_set(called, Vector4(q.r * k, q.g * k, q.b * k, w))
	put.call("city_low", dull.call(l.low, 0.7 * day), 1.0 - 0.25 * grey * day, 0.0)
	put.call("city_top", dull.call(l.top, 0.8 * day), 1.0 - 0.25 * grey * day, day)
	put.call("city_fall", dull.call(l.fall, 0.5), l.fall_much * (1.0 - 0.15 * grey), 0.0)
	put.call("city_sun", l.sun, l.power * (1.0 - 0.85 * grey), 0.0)
	put.call("city_core", Color(1.0, 0.77, 0.42), 2.75 * awake, 0.0)
	put.call("city_home", home_light, home_glow * (0.72 + 0.28 * l.windows), 0.0)
	var up: float = deg_to_rad(l.up)
	var side: float = deg_to_rad(l.side)
	RenderingServer.global_shader_parameter_set("city_sun_way", Vector4(sin(side) * cos(up), sin(up), cos(side) * cos(up), _time))
	RenderingServer.global_shader_parameter_set("city_neon", l.neon)
	RenderingServer.global_shader_parameter_set("city_windows", minf(1.0, l.windows + 0.3 * grey * day))
	RenderingServer.global_shader_parameter_set("city_wet", wet)
	RenderingServer.global_shader_parameter_set("city_rain", sky.x)
	_falling.visible = sky.x > 0.02
	if absf(hour - _shone) > 0.05 or absf(grey - _shone_grey) > 0.1:      # what smooth things show of the sky is drawn anew only now and then
		_shone = hour
		_shone_grey = grey
		NeonPaint.paint("sky").set_shader_parameter("again", hour)
		mirror.clothe(env)


var _shone: float = -9.0
var _shone_grey: float = -9.0


# ------------------------------------------------------------------ how it is built
func _air() -> void:
	env = Environment.new()
	var sky: Sky = Sky.new()
	sky.sky_material = NeonPaint.paint("sky", "", {"grunge": Art.tex("neon_grunge")})
	sky.radiance_size = Sky.RADIANCE_SIZE_128
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.fog_enabled = true
	env.fog_sky_affect = 0.0
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.12
	env.glow_enabled = true
	env.glow_intensity = 0.62
	env.glow_bloom = 0.04
	env.glow_hdr_threshold = 0.85
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	var w: WorldEnvironment = WorldEnvironment.new()
	w.environment = env
	add_child(w)
	moon = DirectionalLight3D.new()         # what comes down between the towers at night
	moon.light_color = Color(0.45, 0.55, 1.0)
	moon.rotation_degrees = Vector3(-62.0, 24.0, 0.0)
	add_child(moon)


func _build() -> void:
	_house = NeonPaint.thing("neon_street")
	add_child(_house)
	add_child(NeonPaint.thing("neon_city"))
	_home = NeonPaint.thing("neon_home")
	add_child(_home)
	add_child(NeonPaint.thing("neon_canal"))
	var w: MeshInstance3D = MeshInstance3D.new()
	var wp: PlaneMesh = PlaneMesh.new()
	wp.size = Vector2(14.4, 27.0)
	w.mesh = wp
	w.position = Vector3(0.0, NeonMap.WET, -41.8)
	w.material_override = NeonPaint.paint("canal")
	w.layers = NeonMirror.UNDER
	add_child(w)
	var g: MeshInstance3D = MeshInstance3D.new()
	var p: PlaneMesh = PlaneMesh.new()
	p.size = Vector2(18.0, 35.4)
	g.mesh = p
	g.position = Vector3(0.0, 0.0, -5.7)
	g.material_override = NeonPaint.paint("ground")
	g.layers = NeonMirror.UNDER
	add_child(g)
	var signs: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://neon/signs.json"))
	for s: Dictionary in signs["signs"]:
		add_child(NeonSign.hang(signs, s))
	for q: Vector3 in POLES:
		_beam(q, 0.16, 1.5, -3.5, Color(1.0, 0.78, 0.5), 0.10)
	_beam(Vector3(0.0, 0.4, -16.0), 0.5, 0.75, 13.0, Color(1.0, 0.72, 0.4), 0.30)
	_core = Node3D.new()
	_core.position = Vector3(0.0, 1.35, -16.0)
	add_child(_core)
	for i: int in 27:                       # the core: one cube of light made of many, always a little apart
		var c: MeshInstance3D = MeshInstance3D.new()
		var b: BoxMesh = BoxMesh.new()
		b.size = Vector3.ONE * 0.17
		c.mesh = b
		var m: StandardMaterial3D = StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color(2.6, 1.55, 0.7) if i != 13 else Color(4.0, 3.4, 2.4)
		c.material_override = m
		c.set_meta("own", Vector3(i % 3 - 1, (i / 3) % 3 - 1, i / 9 - 1))
		_core.add_child(c)
	_koi = NeonPaint.thing("neon_koi")
	add_child(_koi)
	for i: int in 5:
		var f: Node3D = NeonPaint.thing("neon_flyer")
		add_child(f)
		_flyers.append(f)
	_bits(70, Rect2(-8.0, -19.4, 6.4, 5.6), 0.0, 1.0, 4.6, Color(1.5, 0.45, 0.95), Color(1.8, 0.95, 1.4))
	_bits(60, Rect2(-1.0, -17.0, 2.0, 2.0), 0.6, 0.0, 7.0, Color(2.2, 1.3, 0.5), Color(2.0, 0.8, 0.5))
	_bits(130, Rect2(-7.0, 15.5, 14.0, 9.0), -2.5, 0.0, 9.0, Color(0.3, 1.5, 1.9), Color(1.5, 0.4, 1.3))
	_bits(90, Rect2(-8.0, -30.0, 16.0, 6.0), -5.0, 0.0, 14.0, Color(0.3, 1.4, 1.9), Color(1.4, 0.5, 1.6))
	_drops()


func _beam(at: Vector3, r0: float, r1: float, long: float, c: Color, k: float) -> void:
	var m: MeshInstance3D = MeshInstance3D.new()
	var y: CylinderMesh = CylinderMesh.new()
	y.top_radius = r0 if long < 0.0 else r1
	y.bottom_radius = r1 if long < 0.0 else r0
	y.height = absf(long)
	y.cap_top = false
	y.cap_bottom = false
	m.mesh = y
	m.position = at + Vector3(0.0, long * 0.5, 0.0)
	if long > 0.0:                          # the strong end is below
		m.rotation.x = PI
		y.top_radius = r0
		y.bottom_radius = r1
	m.material_override = NeonPaint.paint("beam", str(at), {"tint": c, "strength": k})
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


## small cubes that hang in the air of a place
func _bits(n: int, where: Rect2, y: float, falls: float, high: float, one: Color, two: Color) -> void:
	var b: BoxMesh = BoxMesh.new()
	b.size = Vector3.ONE
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = b
	mm.instance_count = n
	var r: RandomNumberGenerator = RandomNumberGenerator.new()
	r.seed = n
	for i: int in n:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(r.randf_range(where.position.x, where.end.x), y, r.randf_range(where.position.y, where.end.y))))
	mm.custom_aabb = AABB(Vector3(where.position.x, y, where.position.y), Vector3(where.size.x, high, where.size.y)).grow(1.0)
	var m: MultiMeshInstance3D = MultiMeshInstance3D.new()
	m.multimesh = mm
	m.material_override = NeonPaint.paint("bits", str(where), {"falls": falls, "high": high, "one": one, "two": two})
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


func _drops() -> void:
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = QuadMesh.new()
	mm.instance_count = 2100
	var r: RandomNumberGenerator = RandomNumberGenerator.new()
	r.seed = 4
	for i: int in mm.instance_count:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(r.randf_range(-9.0, 9.0), 0.0, r.randf_range(-40.0, 14.0))))
	mm.custom_aabb = AABB(Vector3(-10, -2, -41), Vector3(20, 15, 56))
	var m: MultiMeshInstance3D = MultiMeshInstance3D.new()
	m.multimesh = mm
	_falling = m
	m.material_override = NeonPaint.paint("rain")
	m.layers = NeonMirror.UNDER
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


func _people() -> void:
	who = NeonWalker.new(map, Vector2(0.4, 7.6))
	who.facing = PI
	add_child(who)
	who.stepped.connect(func(_soft: bool) -> void: _sounds.play("step_hard%d" % (randi() % 3), -20.0, randf_range(0.9, 1.1)))
	knight = NeonPaint.someone("neon_knight", Color(0.30, 0.20, 0.52), Color(0.9, 0.5, 0.3))
	knight.position = Vector3(2.5, 0.0, -14.2)
	knight.rotation.y = -0.4
	add_child(knight)
	knight_moves = knight.find_child("AnimationPlayer", true, false)
	knight_moves.play("idle")
	map.people.append(Vector3(knight.position.x, knight.position.z, 0.42))
	_act(knight.position, 1.5, "hint_talk", _talk)
	for i: int in 5:
		var z: float = 2.4 - i * 1.1
		_act(Vector3(-3.83, 0.0, z), 0.75, "hint_eat", _sit.bind(Vector2(-3.83, z), -PI / 2, 0.22, "noodles"))
	for i: int in 8:
		var a: float = (i + 0.5) / 8.0 * TAU
		var p: Vector2 = Vector2(cos(a), sin(a)) * 1.68
		_act(Vector3(p.x, 0.0, p.y - 16.0) * Vector3(1.0, 1.0, 1.0) + Vector3(p.x, 0.0, p.y) * 0.3, 0.8, "hint_sit", _sit.bind(p + Vector2(0.0, -16.0), atan2(p.x, p.y), 0.12, ""))
	_act(Vector3(NeonMap.DOOR.x, 0.0, NeonMap.DOOR.y), 1.0, "hint_in", _go_in)
	_act(Vector3(NeonMap.DOOR_IN.x, 0.0, NeonMap.DOOR_IN.y), 0.75, "hint_out", _go_out, true)
	_act(Vector3(NeonMap.STAIRS.x, 0.0, NeonMap.STAIRS.y), 0.7, "hint_loft", _climb.bind(true), true)
	_act(Vector3(NeonMap.STAIRS_UP.x, 1.0, NeonMap.STAIRS_UP.y), 0.7, "hint_down", _climb.bind(false), true)
	for id: String in NeonMap.AT_HOME:
		var h: Array = NeonMap.AT_HOME[id]
		_act(Vector3(h[0].x, 1.0 if h[4] else 0.0, h[0].y), 0.65, "hint_" + id.get_slice("_", 0), _at_home.bind(id), true)


func _act(at: Vector3, reach: float, hint: String, run: Callable, inside: bool = false) -> void:
	_acts.append({"at": at, "reach": reach, "hint": hint, "run": run, "in": inside})


func _front() -> void:
	var c: CanvasLayer = CanvasLayer.new()
	add_child(c)
	var lens: ColorRect = ColorRect.new()
	lens.material = NeonPaint.paint("lens")
	lens.set_anchors_preset(Control.PRESET_FULL_RECT)
	lens.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(lens)
	_box = PanelContainer.new()
	_box.layout_direction = Control.LAYOUT_DIRECTION_LTR
	var s: StyleBoxFlat = StyleBoxFlat.new()
	s.bg_color = Color(0.04, 0.03, 0.12, 0.86)
	s.border_color = Color(0.21, 0.91, 1.0)
	s.set_border_width_all(2)
	s.set_corner_radius_all(14)
	s.set_content_margin_all(22)
	s.shadow_color = Color(0.1, 0.7, 1.0, 0.22)
	s.shadow_size = 14
	_box.add_theme_stylebox_override("panel", s)
	_box.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_box.custom_minimum_size = Vector2(860, 130)
	_box.position = Vector2(-430, -190)
	c.add_child(_box)
	var v: VBoxContainer = VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	_box.add_child(v)
	_name = _label(v, 20, Color(1.0, 0.45, 0.78))
	_said = _label(v, 25, Color(0.95, 0.96, 1.0))
	_said.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_box.hide()
	_hint = _label(c, 22, Color(1.0, 0.93, 0.8))
	_hint.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_hint.position.y = -58
	var keys: Label = _label(c, 16, Color(0.75, 0.85, 1.0, 0.75))
	keys.position = Vector2(24, 18)
	keys.text = words["keys"]


func _label(to: Node, size: int, c: Color) -> Label:
	var l: Label = Label.new()
	l.layout_direction = Control.LAYOUT_DIRECTION_LTR
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_outline_color", Color(0.03, 0.02, 0.1, 0.85))
	l.add_theme_constant_override("outline_size", 6)
	to.add_child(l)
	return l


func _noise() -> void:
	Sounds.make_buses()
	_sounds = Sounds.new()
	add_child(_sounds)
	_rain = _loop("rain", -13.0)
	if ResourceLoader.exists("res://audio/music_neon.ogg"):
		_loop("music_neon", -9.0)


func _loop(file: String, db: float) -> AudioStreamPlayer:
	var p: AudioStreamPlayer = AudioStreamPlayer.new()
	var s: AudioStreamOggVorbis = load("res://audio/%s.ogg" % file)
	s.loop = true
	p.stream = s
	p.volume_db = db
	add_child(p)
	p.play()
	return p


# ------------------------------------------------------------------ what one can do
func near() -> Dictionary:
	var best: Dictionary = {}
	var least: float = INF
	for a: Dictionary in _acts:
		var d: float = Vector2(a["at"].x, a["at"].z).distance_to(who.at)
		if a["in"] == indoors and (a["at"].y > 0.5) == map.up and d < a["reach"] and d < least:
			least = d
			best = a
	return best


func do() -> void:
	if not talking.is_empty():
		_next()
	elif who.busy == "":
		var a: Dictionary = near()
		if not a.is_empty():
			(a["run"] as Callable).call()


func say(by: String, what: Array) -> void:
	talking = what.duplicate()
	_name.text = words["name_" + by]
	_box.show()
	_said.text = talking[0]


func _next() -> void:
	talking.pop_front()
	_sounds.play("hum_kalimba", -16.0, randf_range(0.8, 1.1))
	if talking.is_empty():
		_box.hide()
		knight_moves.play("idle", 0.3)
		if not indoors and who.busy != "sit":
			eye.fixed = []
	else:
		_said.text = talking[0]


func _talk() -> void:
	var to: Vector2 = who.at - Vector2(knight.position.x, knight.position.z)
	create_tween().tween_property(knight, "rotation:y", knight.rotation.y + wrapf(atan2(to.x, to.y) - knight.rotation.y, -PI, PI), 0.4)
	who.facing = atan2(-to.x, -to.y)
	var side: Vector2 = to.normalized().orthogonal()      # look at both from the side, with the light behind them
	if side.y < 0.0:
		side = -side
	var mid: Vector3 = knight.position + Vector3(to.x, 0.0, to.y) * 0.5
	eye.fixed = [mid + Vector3(side.x * 3.3, 1.75, side.y * 3.3), mid + Vector3(0.0, 0.85, 0.0)]
	knight_moves.play("talk", 0.3)
	_sounds.play("hum_reed", -14.0, 0.8)
	say("knight", words["knight"] if told == 0 else [words["knight_again"][(told - 1) % 2]])
	told += 1


## sits down; up: how much higher than on the ground
func _sit(at: Vector2, towards: float, up: float, then: String) -> void:
	who.at = at
	who.act("sit", towards)
	who.position = Vector3(at.x, up, at.y)
	_lift = up
	_sounds.play("rustle", -12.0)
	if then == "noodles":
		say("noodles", [words["noodles"]])
		eye.fixed = [Vector3(-0.9, 1.9, at.y + 2.5), Vector3(-4.7, 1.2, at.y - 0.5)]
	elif then == "bed":
		say("home", [words["bed"]])
		_sounds.play("to_bed", -12.0)


## what one does at home: sits down somewhere, or only stands there
func _at_home(id: String) -> void:
	var h: Array = NeonMap.AT_HOME[id]
	if h[1] == Vector2.ZERO:
		who.facing = h[2]
		_sounds.play("rustle", -14.0)
	else:
		_sit(h[1], h[2], h[3], "")
		_seat = id
	say("home", [words[id.get_slice("_", 0)]])


func _climb(to: bool) -> void:
	map.up = to
	who.at = NeonMap.STAIRS_UP if to else NeonMap.STAIRS
	who.facing = PI if to else -PI / 2
	_sounds.play("rustle", -12.0, 0.8)
	_look_in()
	eye.jump(who.position)


func _go_in() -> void:
	indoors = true
	who.at = NeonMap.DOOR_IN
	who.facing = PI / 2
	_door(true)


func _go_out() -> void:
	indoors = false
	who.at = NeonMap.DOOR
	map.up = false
	who.facing = -PI / 2
	eye.fixed = []
	_door(false)


func _door(open: bool) -> void:
	_rain.volume_db = -24.0 if open else -13.0
	_sounds.play("whoosh", -16.0, 1.3)
	eye.jump(who.position)


## the eye inside the house. It turns between two looks, and goes up with us
func _look_in() -> void:
	eye.near = NeonEye.CLOSE
	var look: int = -1 if not indoors else (2 if map.up else (1 if _seat == "window" else posmod(eye.turn, 2)))
	for m: MeshInstance3D in Art.meshes(_home):
		if m.name.begins_with("house_front") or m.name.begins_with("door") or m.name.begins_with("flap"):
			m.visible = look != 0 and look != 2
	_falling.visible = sky.x > 0.02 and (look < 0 or look == 1)
	if look < 0:
		return
	var v: Array = HOME_EYES[look]
	var side: Vector3 = Vector3(0.0, 0.0, clampf(who.at.y + 17.5, -2.0, 2.0) * (0.22 if look == 0 else 0.12))
	eye.fixed = [v[0] + side, v[1] + side]
	eye.near = v[2]


# ------------------------------------------------------------------ every moment
var _lift: float = 0.0
var _seat: String = ""                 ## which seat at home we have taken


func _unhandled_input(e: InputEvent) -> void:
	if deaf:
		return
	if e.is_action_pressed("act"):
		do()
	elif e.is_action_pressed("turn_left"):
		eye.turn -= 1
	elif e.is_action_pressed("turn_right"):
		eye.turn += 1
	elif e.is_action_pressed("tilt"):
		eye.level = (eye.level + 1) % NeonEye.HEIGHTS.size()
	elif e.is_action_pressed("leave"):
		get_tree().quit()


func _process(dt: float) -> void:
	_time += dt
	var push: Vector2 = Input.get_vector("left", "right", "up", "down")
	if not talking.is_empty():
		push = Vector2.ZERO
	if indoors:
		push = Vector2(-push.y, push.x) * (1.0 if map.up or posmod(eye.turn, 2) == 0 else -1.0)
	else:
		push = eye.on_map(push)
	step(push, Input.is_action_pressed("run"), dt)


func step(push: Vector2, run: bool, dt: float) -> void:
	var sat: bool = who.busy == "sit"
	if sat and push.length() > 0.12:         # up from a seat: to the side where there is room
		_stand()
	who.walk(push, run, dt)
	if who.busy == "sit":
		who.position.y = map.floor_at(who.at.x, who.at.y) + _lift
	show_hour(dt)
	_look_in()
	eye.follow(who.position, dt)
	_low = move_toward(_low, 1.0 if who.at.y < -24.2 and who.at.x < 8.9 else 0.0, dt * 3.0)      # the puddles hand the mirror over to the canal
	mirror.high = NeonMap.WET if _low > 0.5 else 0.0
	NeonPaint.paint("ground").set_shader_parameter("mirror_on", clampf(1.0 - _low * 2.0, 0.0, 1.0))
	NeonPaint.paint("canal").set_shader_parameter("mirror_on", clampf(_low * 2.0 - 1.0, 0.0, 1.0))
	mirror.follow()
	_live()
	var a: Dictionary = near()
	_hint.text = words["hint_next"] if not talking.is_empty() else (words["hint_up"] if who.busy == "sit" else ("" if a.is_empty() else words[a["hint"]]))


func _stand() -> void:
	if indoors:
		if _seat != "":
			who.at = NeonMap.AT_HOME[_seat][0]
		_seat = ""
	elif who.at.y > -11.0:
		who.at.x = -3.3
		eye.fixed = []
	else:
		who.at = Vector2(0.0, -16.0) + (who.at - Vector2(0.0, -16.0)).normalized() * 2.15


func _live() -> void:
	for c: Node3D in _core.get_children():
		var o: Vector3 = c.get_meta("own")
		c.position = o * (0.2 + 0.035 * sin(_time * 1.1 + o.length() * 2.0))
	_core.rotation = Vector3(0.6 + 0.1 * sin(_time * 0.3), _time * 0.35, 0.6)
	_core.position.y = 1.35 + 0.07 * sin(_time * 0.8)
	var t: float = _time * 0.13                # the fish of light swims a long loop above the street
	var here: Vector3 = _loop_at(t)
	_koi.look_at_from_position(here, here * 2.0 - _loop_at(t + 0.02))
	_koi.rotation.y += PI
	for i: int in _flyers.size():
		var way: float = 1.0 if i % 2 == 0 else -1.0
		var u: float = fposmod(_time * (0.045 + 0.008 * i) + i * 0.29, 1.0)
		_flyers[i].position = Vector3([-7.0, 11.0, 3.5, -22.0, 19.0][i], [14.0, 11.0, 19.0, 9.0, 16.0][i] + sin(_time * 0.5 + i) * 0.3, lerpf(26.0, -110.0, u if way > 0.0 else 1.0 - u))
		_flyers[i].rotation.y = 0.0 if way > 0.0 else PI


func _loop_at(t: float) -> Vector3:
	return Vector3(sin(t * 2.0) * 1.7, 5.0 + 0.45 * sin(t * 3.0), -7.0 + cos(t) * 8.5)
