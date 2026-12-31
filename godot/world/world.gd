class_name World
extends Place
## One corner of Hearth: the land, the things on it, light and weather. It knows no rules of the game and nobody by name

const MAP: String = "res://data/maps/corner"
const FIRE: Vector2 = Vector2(23.0, 28.2)
## places that somebody can go to: where, which way they look (degrees)
const SPOTS: Dictionary[String, Array] = {
	"pond": [Vector2(28.75, 22.9), 90.0], "ship": [Vector2(11.5, 32.7), -120.0], "bench": [Vector2(38.52, 28.87), 250.0], "beach": [Vector2(24.2, 40.6), 0.0], "keeper": [Vector2(23.0, 26.35), 0.0],
	"wagon": [Vector2(16.3, 23.4), 0.0], "tree": [Vector2(18.7, 20.6), 20.0], "hill": [Vector2(22.7, 10.4), 140.0], "fire_heron": [Vector2(25.08, 28.3), -90.0], "fire_oswin": [Vector2(24.75, 26.55), -40.0],
}
const HOMES: Dictionary[String, Rect2] = {"heron": Rect2(28.6, 20.6, 1.6, 1.7), "oswin": Rect2(14.7, 18.8, 3.2, 5.6)}      ## kept free for them


var meadow: Meadow
var tent: Node3D
var ship: Node3D
var pitch: Vector3                     ## where the tent stands and which way it looks: x, z, turn
var _sun: DirectionalLight3D
var _env: Environment
var _sky: ShaderMaterial
var _lights: Array[Array] = []         ## light, place, strength, burns by day too
var _flames: Array[MeshInstance3D] = []
var _airs: Dictionary[String, AudioStreamPlayer] = {}
var _rainbow: float = 0.0
var _rain: MultiMeshInstance3D


func _ready() -> void:
	map = LandMap.from_file(MAP + ".txt")
	_light()
	add_child(Ground.new(map))
	var bare: Array[Vector3] = _things()
	meadow = Meadow.new(map, 1.0, bare)
	add_child(meadow)
	_wild_ones()
	paths = Paths.new(map)
	who = Traveller.new(map, Vector2(19.6, 30.6))
	add_child(who)
	eye = Eye.new()
	add_child(eye)
	eye.jump(who.position)
	eye.make_current()
	_make_rain()
	_sounds()
	show_hour(0.0)


func _process(dt: float) -> void:
	dt = minf(dt, 0.1)
	eye.follow(who.position, who.going, dt)
	RenderingServer.global_shader_parameter_set("walker", Vector4(who.position.x, who.position.y, who.position.z, 0.62))
	show_hour(dt)
	for l: Array in _lights:
		(l[0] as Node3D).position = eye.bent(l[1])
	for i: int in _flames.size():
		_flames[i].scale = Vector3.ONE * clampf(fire * 1.15 - i * 0.12, 0.05, 1.25)
	_rain.position = Vector3(roundf(eye.look.x), eye.look.y, roundf(eye.look.z))
	_rain.visible = sky.x > 0.02


# ------------------------------------------------------------------ what a place tells the game
func spots() -> Dictionary[String, Array]:
	return SPOTS


func hearth() -> Vector2:
	return FIRE


func home_door() -> Vector2:
	return tent_door(Vector2(pitch.x, pitch.y), pitch.z)


func home_turn() -> float:
	return pitch.z


func letters_at() -> Vector2:
	return box_at(Vector2(pitch.x, pitch.y), pitch.z)


func turn_at_home(id: String) -> float:
	return PI * 0.5 if id == "heron" else PI


func settle(l: Life) -> bool:
	if l.tent.is_empty():
		return false
	put_tent(Vector2(l.tent["x"], l.tent["z"]), l.tent["turn"])
	return true


func lies(l: Life) -> Array[Dictionary]:
	return DayThings.list(paths, trees, l.village, l.day, l.taken)


func pools() -> PackedStringArray:
	return ["pond", "pond", "sea", "river", "sea"]


func pool(kind: String) -> Vector2:
	for i: int in 200:
		var p: Vector2 = Vector2(randf_range(1, 47), randf_range(14, 46))
		var off: float = map.shore_at(p.x, p.y)
		if off > 0.6 and off < 2.8 and Swimmer.name_of(p) == kind and map.cell(p.x, p.y) == "~" and not (kind == "pond" and p.x < 33.0 and p.y > 18.4 and p.y < 24.4):
			return p
	return Vector2.INF


func perch(kind: String) -> Vector3:
	if kind == "fire":
		return on_land(hearth() + Vector2.from_angle(randf() * TAU) * randf_range(1.5, 3.0), 1.15)
	if kind == "tree":
		return on_land(trees.pick_random() as Vector2, 0.95) + Vector3(0, 0, 0.30)
	for i: int in 40:
		var p: Vector2 = Vector2(randf_range(6, 42), randf_range(6, 41))
		var off: bool = paths.is_open(p, 0.2) and map.path_at(p.x, p.y) < 0.3
		if kind == "flower" and off and map.sand_at(p.x, p.y) < 0.2:
			return on_land(p, 0.75)
		if kind == "water" and off and map.height_at(p.x, p.y) < 0.0 and p.x > 26.0:
			return on_land(p, 0.95)
	return Vector3.INF


func places(g: Game) -> void:
	var seat: Vector2 = Vector2(20.92, 28.3)
	var life: Life = g.life
	add_act(Vector2(21.4, 28.4), func() -> String: return Words.t("act.sit") if who.busy != "sit" and life.reached("wood") and life.pockets.count("branch") * int(life.step == "wood") == 0 else "", g.sit.bind(seat, PI * 0.5), 1.1, 1.0)
	add_act(Vector2(38.9, 29.5), func() -> String: return Words.t("act.bench") if who.busy != "sit" else "", g.sit.bind(Vector2(38.42, 29.32), deg_to_rad(250.0)), 1.3, 1.2)
	add_act(FIRE + Vector2(0.0, 0.9), func() -> String: return Words.t("act.wood") if life.reached("wood") and life.pockets.count("branch") > 0 and fire < 1.15 else "", g.evening.feed, 1.5, 1.3)
	add_act(Vector2(24.4, 9.0), func() -> String: return Words.t("act.probe"), g.tell_of.bind("probe"), 1.7, 1.6)
	add_act(Vector2(9.0, 33.0), func() -> String: return Words.t("act.ship") if life.reached("wood") else "", g.tell_of.bind("ship"), 2.0, 1.9)


func story(g: Game) -> Evening:
	return Evening.new(g)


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


## the light of this hour in this weather
func show_hour(dt: float) -> void:
	var l: Day.Light = Day.at(hour)
	var grey: float = sky.y
	var was: float = wet
	wet = move_toward(wet, 1.0 if sky.x > 0.05 else 0.0, dt * (0.10 if sky.x > 0.05 else 0.012))
	_rainbow = move_toward(_rainbow, 1.0 if sky.x < 0.05 and was > 0.45 and hour > 7.0 and hour < 20.0 else 0.0, dt * 0.10)
	_sun.light_color = l.sun.lerp(Color(0.80, 0.86, 0.95), grey * 0.6)
	_sun.light_energy = l.power * (1.0 - 0.58 * grey)
	_sun.rotation = Vector3(-deg_to_rad(l.up), deg_to_rad(l.side), 0.0)
	_env.ambient_light_color = l.ambient.lerp(Color(0.66, 0.73, 0.82) * (1.0 - 0.5 * l.night), grey * 0.55)
	_env.ambient_light_energy = l.ambient_power * (1.0 + 0.10 * grey)
	var dull: Callable = func(c: Color) -> Color:
		var g: float = c.get_luminance()
		return c.lerp(Color(g * 0.86, g * 0.92, g), grey * 0.8)
	_sky.set_shader_parameter("top", dull.call(l.top))
	_sky.set_shader_parameter("low", dull.call(l.low))
	_sky.set_shader_parameter("stars", smoothstep(0.7, 1.0, l.night) * (1.0 - grey))
	_sky.set_shader_parameter("clouds", grey)
	_sky.set_shader_parameter("rainbow", _rainbow)
	var air: Color = (dull.call(l.air) as Color).srgb_to_linear()
	RenderingServer.global_shader_parameter_set("haze", Vector4(air.r, air.g, air.b, 0.0))
	RenderingServer.global_shader_parameter_set("night", l.night)
	RenderingServer.global_shader_parameter_set("breeze", Vector4(0.8, 0.6, sky.z, 0.0))
	RenderingServer.global_shader_parameter_set("wet", Vector4(sky.x, wet, 0.0, 0.0))
	for q: Array in _lights:
		var strong: float = float(q[2]) * (maxf(l.night, 0.25) if q[3] else l.night)
		(q[0] as OmniLight3D).light_energy = strong * (fire * (0.94 + 0.06 * sin(Time.get_ticks_msec() * 0.011) * sin(Time.get_ticks_msec() * 0.0071)) if q[3] else 1.0)
		(q[0] as OmniLight3D).visible = q[3] or l.night > 0.02
	if _airs.has("wind"):
		_airs["wind"].volume_db = linear_to_db((0.02 + 0.24 * (1.0 - l.night)) * clampf(sky.z, 0.5, 2.0) + 0.0001)
		_airs["night"].volume_db = linear_to_db(0.001 + 0.42 * l.night * (1.0 - sky.x))
		_airs["rain"].volume_db = linear_to_db(0.0001 + 0.55 * sky.x)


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
		if kind.begins_with("tree"):
			trees.append(Vector2(x, z))
			tree_nodes.append(n)
		elif kind == "ship":
			ship = n
		if kind == "lamp":
			_lamp(n.transform * Vector3(0.0, 3.5, 0.65), Color(1.0, 0.72, 0.38), 2.6, 6.5)
		elif kind == "pad":
			bare.append(Vector3(x, z, 2.95))
		elif kind == "campfire":
			bare.append(Vector3(x, z, 1.35))
			_fire(Vector3(x, y + 0.12, z))
			map.stops.append(Vector3(x - 2.3, z, 0.42))
			map.stops.append(Vector3(x + 2.3, z, 0.42))
	return bare


## a neighbour's home comes to its place
func bring_home(id: String) -> Node3D:
	var n: Node3D = Art.thing("house_boat" if id == "heron" else "wagon")
	homes[id] = n
	add_child(n)
	if id == "heron":
		n.scale = Vector3.ONE * 0.52
		n.rotation.y = deg_to_rad(97.0)
		n.position = Vector3(31.55, LandMap.SEA - 0.16, 21.5)
		for i: int in 3:
			var b: Node3D = Art.thing("boards")
			b.scale = Vector3(0.5, 0.92, 0.5)
			b.rotation.y = PI * 0.5
			b.position = Vector3(29.75 + 0.5 * i, 0.03, 21.4)
			add_child(b)
		_lamp(Vector3(31.4, 1.0, 19.4), Color(1.0, 0.72, 0.38), 1.8, 5.0)
	else:
		n.scale = Vector3.ONE * 0.72
		n.rotation.y = PI * 0.5
		n.position = on_land(Vector2(16.3, 21.6))
		map.walls.append(Rect2(15.62, 20.0, 1.36, 3.0))
		map.stops.append(Vector3(16.3, 19.6, 0.3))
		meadow.clear(Rect2(15.5, 19.9, 1.6, 3.2))
		_lamp(on_land(Vector2(16.3, 23.2), 1.5), Color(1.0, 0.70, 0.36), 1.6, 4.5)
	paths.refresh()
	return n


const TENT: float = 0.72


## how far the ground under a tent at this place is from being right: "" when it stands well
func tent_fits(at: Vector2, turn: float) -> bool:
	var out: Vector2 = Vector2(sin(turn), cos(turn))
	var low: float = 9.0
	var high: float = -9.0
	for p: Vector2 in [Vector2.ZERO, out * 1.3, -out * 1.3, out.orthogonal() * 1.35, -out.orthogonal() * 1.35, (out + out.orthogonal()) * 1.1, (out - out.orthogonal()) * 1.1, out * 1.95]:
		var q: Vector2 = at + p
		if not paths.is_open(q, 0.3) or map.path_at(q.x, q.y) > 0.45:
			return false
		low = minf(low, map.height_at(q.x, q.y))
		high = maxf(high, map.height_at(q.x, q.y))
	for id: String in HOMES:
		if HOMES[id].grow(1.3).has_point(at) or HOMES[id].has_point(at + out * 1.9):
			return false
	return high - low < 0.22 and at.distance_to(FIRE) > 4.2 and paths.can_reach(FIRE + Vector2(-0.4, 3.0), at + out * 1.95)


## puts the tent and its letter box down. There is only one
func put_tent(at: Vector2, turn: float) -> void:
	var out: Vector2 = Vector2(sin(turn), cos(turn))
	pitch = Vector3(at.x, at.y, turn)
	tent = Art.thing("tent")
	tent.scale = Vector3.ONE * TENT
	tent.position = on_land(at)
	tent.rotation.y = turn
	add_child(tent)
	box = Art.thing("letter_box")
	box.scale = Vector3.ONE * 0.86
	box.position = on_land(box_at(at, turn))
	box.rotation.y = turn - 0.25
	add_child(box)
	map.stops.append(Vector3(at.x - out.x * 0.75, at.y - out.y * 0.75, 0.95))
	map.stops.append(Vector3(at.x + out.x * 0.35, at.y + out.y * 0.35, 0.95))
	map.stops.append(Vector3(box.position.x, box.position.z, 0.16))
	meadow.clear_round(at, 1.35)
	_lamp(on_land(at + out * 0.7, 0.9), Color(1.0, 0.66, 0.32), 1.7, 4.2)
	paths.refresh()


static func tent_door(at: Vector2, turn: float) -> Vector2:
	return at + Vector2(sin(turn), cos(turn)) * 1.72


static func box_at(at: Vector2, turn: float) -> Vector2:
	var out: Vector2 = Vector2(sin(turn), cos(turn))
	return at + out * 1.35 + Vector2(out.y, -out.x) * 1.45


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
		_flames.append(m)
	_lamp(at + Vector3(0.0, 0.7, 0.0), Color(1.0, 0.56, 0.24), 4.2, 7.5, true)


func _wild_ones() -> void:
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


func _make_rain() -> void:
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var q: QuadMesh = QuadMesh.new()
	mm.mesh = q
	mm.instance_count = 700
	var dice: RandomNumberGenerator = RandomNumberGenerator.new()
	dice.seed = 5
	for i: int in mm.instance_count:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(dice.randf_range(-13, 13), dice.randf_range(0, 9), dice.randf_range(-13, 13))))
	_rain = MultiMeshInstance3D.new()
	_rain.multimesh = mm
	_rain.material_override = Art.paint("rain")
	_rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_rain.extra_cull_margin = Art.FAR_FALL
	add_child(_rain)


# ------------------------------------------------------------------ sound
func _sounds() -> void:
	for q: Array in [["wind", "amb_wind"], ["night", "amb_night"], ["rain", "rain"]]:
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
		p.bus = "Nature"
		add_child(p)
		p.play()


func _sound(s: AudioStream, db: float) -> AudioStreamPlayer:
	var p: AudioStreamPlayer = AudioStreamPlayer.new()
	p.stream = s
	p.volume_db = db
	p.bus = "Nature"
	add_child(p)
	return p
