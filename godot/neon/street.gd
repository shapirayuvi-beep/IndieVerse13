class_name Street
extends Node3D
## The scenery of the main city: street, square, canal, the house of our own, the towers behind. It knows the hour and the weather, and nobody by name

const POLES: Array[Vector3] = [Vector3(-2.25, 3.55, 6.8), Vector3(2.25, 3.55, 0.6), Vector3(-2.25, 3.55, -7.8), Vector3(2.25, 3.55, -9.5), Vector3(-3.55, 3.55, -23.3), Vector3(5.45, 3.55, -23.3)]

var mirror: NeonMirror
var env: Environment
var moon: DirectionalLight3D
var awake: float = 1.0                 ## how well the core burns
var lit: float = 1.0                   ## and with it the lanterns of the street
var home: Node3D
var tree: Node3D                        ## the tree of pixels without its bed
var home_light: Color = Color("ffb673")
var home_glow: float = 0.0             ## 0 until the key is ours
var rain: MultiMeshInstance3D
var flakes: MultiMeshInstance3D
var leaves: Color = Color(1.5, 0.55, 1.0)      ## what falls when one shakes the tree
var time: float = 0.0
var _low: float = 0.0                  ## are we down at the canal? 0 to 1
var _core: Node3D
var _koi: Node3D
var _flyers: Array[Node3D] = []
var _near: Array[Node] = []           ## what nobody can see from the rooms behind the house
var _east: Array[MeshInstance3D] = []  ## the towers beside the garden on the roof
var _far: bool = false


func _init(eye: Camera3D) -> void:
	name = "Street"
	mirror = NeonMirror.new(eye)


func _ready() -> void:
	_air()
	_build()
	var c: CanvasLayer = CanvasLayer.new()
	c.layer = 0
	add_child(c)
	var lens: ColorRect = ColorRect.new()
	lens.material = NeonPaint.paint("lens")
	lens.set_anchors_preset(Control.PRESET_FULL_RECT)
	lens.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(lens)
	add_child(mirror)
	for q: String in ["ground", "canal"]:
		NeonPaint.paint(q).set_shader_parameter("below", mirror.get_texture())
	NeonLevel.apply(mirror, rain)


## the picture in the puddles. at: where we are; the puddles hand the mirror over to the canal when we go down to it
func reflect(at: Vector2, dt: float) -> void:
	_low = move_toward(_low, 1.0 if at.y < -24.2 and at.x < 8.9 and at.x > NeonMap.WEST else 0.0, dt * 3.0)
	mirror.high = NeonMap.WET if _low > 0.5 else 0.0
	NeonPaint.paint("ground").set_shader_parameter("mirror_on", clampf(1.0 - _low * 2.0, 0.0, 1.0))
	NeonPaint.paint("canal").set_shader_parameter("mirror_on", clampf(_low * 2.0 - 1.0, 0.0, 1.0))
	if not _far:
		mirror.follow()


# ------------------------------------------------------------------ the light of this hour in this weather
func show_hour(hour: float, sky: Vector3, wet: float, fog: float) -> void:
	var l: NeonDay.Look = NeonDay.at(hour)
	var grey: float = sky.y
	var day: float = clampf(l.fall_much / 0.42, 0.0, 1.0)
	var dull: Callable = func(c: Color, much: float) -> Color:
		var g: float = c.get_luminance()
		return c.lerp(Color(g * 0.90, g * 0.94, g * 1.06), grey * much)
	moon.light_energy = 0.28 * (1.0 - day)
	env.ambient_light_color = dull.call(l.ambient, 0.4)
	env.ambient_light_energy = l.ambient_power
	env.fog_light_color = dull.call(l.fog, 0.5)
	env.fog_density = l.fog_much * (1.0 + 0.5 * sky.x + 2.6 * fog)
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
	RenderingServer.global_shader_parameter_set("city_sun_way", Vector4(sin(side) * cos(up), sin(up), cos(side) * cos(up), time))
	RenderingServer.global_shader_parameter_set("city_neon", l.neon * lerpf(0.72, 1.0, lit))
	RenderingServer.global_shader_parameter_set("city_windows", minf(1.0, l.windows + 0.3 * grey * day) * lerpf(0.25, 1.0, lit))
	RenderingServer.global_shader_parameter_set("city_wet", wet)
	RenderingServer.global_shader_parameter_set("city_rain", sky.x)
	if absf(hour - _shone) > 0.05 or absf(grey - _shone_grey) > 0.1:      # what smooth things show of the sky is drawn anew only now and then
		_shone = hour
		_shone_grey = grey
		NeonPaint.paint("sky").set_shader_parameter("again", hour)
		mirror.clothe(env)


var _shone: float = -9.0
var _shone_grey: float = -9.0


## dark and light leaves of every season; in spring they are as they were painted
const LEAVES: Array[Array] = [["b8327f", "ff9ad0"], ["157a5c", "7dffb2"], ["b0301c", "ffc04a"], ["4a78c8", "d4f0ff"]]


## w: how much of every season there is, as Season gives it. lies, falls: snow
func show_season(w: Array[float], lies: float, falls: float) -> void:
	RenderingServer.global_shader_parameter_set("city_snow", Vector4(lies, falls, 0.0, 0.0))
	var a: Vector3 = Vector3.ZERO
	var b: Vector3 = Vector3.ZERO
	for i: int in 4:
		var p: Color = Color(LEAVES[i][0] as String).srgb_to_linear()
		var q: Color = Color(LEAVES[i][1] as String).srgb_to_linear()
		a += Vector3(p.r, p.g, p.b) * w[i]
		b += Vector3(q.r, q.g, q.b) * w[i]
	var other: float = smoothstep(0.0, 0.1, 1.0 - w[0])
	RenderingServer.global_shader_parameter_set("city_leaf_a", Vector4(a.x, a.y, a.z, other))
	RenderingServer.global_shader_parameter_set("city_leaf_b", Vector4(b.x, b.y, b.z, other))
	leaves = Color(1.5, 0.55, 1.0).lerp(Color(b.x, b.y, b.z) * 1.6, other)


# ------------------------------------------------------------------ how it is built
func _air() -> void:
	env = Environment.new()
	var above: Sky = Sky.new()
	above.sky_material = NeonPaint.paint("sky", "", {"grunge": Art.tex("neon_grunge")})
	above.radiance_size = Sky.RADIANCE_SIZE_128
	above.process_mode = Sky.PROCESS_MODE_QUALITY
	env.sky = above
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
	var all: Node3D = NeonPaint.thing("neon_street")
	add_child(all)
	for m: MeshInstance3D in Art.meshes(all):
		if m.name.begins_with("tree"):
			tree = m
	add_child(NeonPaint.thing("neon_city"))
	home = NeonPaint.thing("neon_home")
	add_child(home)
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
	for m: MeshInstance3D in Art.meshes(all):
		(_east if m.name.begins_with("east") else _near).append(m)
	_near.append_array([w, g, home, mirror])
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
	flakes = snow(Rect2(-9.0, -36.0, 18.0, 48.0), 1500, 0.0)
	flakes.layers = NeonMirror.UNDER
	add_child(flakes)


## in the rooms behind the house only the towers of the city are drawn: the street lies behind our back
func only_far(on: bool) -> void:
	if on == _far:
		return
	_far = on
	_near = _near.filter(func(q: Variant) -> bool: return is_instance_valid(q))
	for n: Node in _near:
		if n is NeonMirror:
			(n as NeonMirror).render_target_update_mode = SubViewport.UPDATE_DISABLED if on else SubViewport.UPDATE_ALWAYS
		else:
			(n as Node3D).visible = not on


## this hangs on the street as well
func hide_too(n: Node3D) -> void:
	_near = _near.filter(func(q: Variant) -> bool: return is_instance_valid(q) and not (q as Node).is_queued_for_deletion())
	_near.append(n)
	n.visible = not _far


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
	m.material_override = NeonPaint.paint("bits", str(where), {"leaves": falls, "falls": falls, "high": high, "one": one, "two": two})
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
	rain = m
	m.material_override = NeonPaint.paint("rain")
	m.layers = NeonMirror.UNDER
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


static func snow(where: Rect2, n: int, ground: float) -> MultiMeshInstance3D:
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = QuadMesh.new()
	mm.instance_count = n
	var r: RandomNumberGenerator = RandomNumberGenerator.new()
	r.seed = 9
	for i: int in n:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(r.randf_range(where.position.x, where.end.x), 0.0, r.randf_range(where.position.y, where.end.y))))
	mm.custom_aabb = AABB(Vector3(where.position.x - 1.0, -2.0, where.position.y - 1.0), Vector3(where.size.x + 2.0, 13.0, where.size.y + 2.0))
	var m: MultiMeshInstance3D = MultiMeshInstance3D.new()
	m.multimesh = mm
	m.material_override = NeonPaint.paint("flakes", str(ground), {"ground": ground})
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


# ------------------------------------------------------------------ what moves by itself
func live(dt: float) -> void:
	time += dt
	for c: Node3D in _core.get_children():
		var o: Vector3 = c.get_meta("own")
		c.position = o * (0.2 + 0.035 * sin(time * 1.1 + o.length() * 2.0))
	_core.rotation = Vector3(0.6 + 0.1 * sin(time * 0.3), time * 0.35, 0.6)
	_core.position.y = 1.35 + 0.07 * sin(time * 0.8)
	var t: float = time * 0.13                # the fish of light swims a long loop above the street
	var here: Vector3 = _loop_at(t)
	_koi.look_at_from_position(here, here * 2.0 - _loop_at(t + 0.02))
	_koi.rotation.y += PI
	for i: int in _flyers.size():
		var way: float = 1.0 if i % 2 == 0 else -1.0
		var u: float = fposmod(time * (0.045 + 0.008 * i) + i * 0.29, 1.0)
		_flyers[i].position = Vector3([-7.0, 11.0, 3.5, -22.0, 19.0][i], [14.0, 11.0, 19.0, 9.0, 16.0][i] + sin(time * 0.5 + i) * 0.3, lerpf(26.0, -110.0, u if way > 0.0 else 1.0 - u))
		_flyers[i].rotation.y = 0.0 if way > 0.0 else PI


func _loop_at(t: float) -> Vector3:
	return Vector3(sin(t * 2.0) * 1.7, 5.0 + 0.45 * sin(t * 3.0), -7.0 + cos(t) * 8.5)
