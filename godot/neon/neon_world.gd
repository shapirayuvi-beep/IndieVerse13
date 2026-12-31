class_name NeonWorld
extends Place
## The main city as a place of the game: where one can go, sit and live in it. How it looks is made in street.gd

const START: Vector2 = Vector2(0.4, 7.6)
const CORE: Vector2 = Vector2(0.0, -16.0)
## rain, cloud, wind, how often. It rains more here than on the meadow, and it is warm
const WEATHER: Dictionary[String, Array] = {"clear": [0.0, 0.05, 0.8, 25], "clouds": [0.0, 0.55, 1.0, 27], "wind": [0.0, 0.35, 2.0, 5], "soft rain": [0.55, 0.8, 1.0, 30], "heavy rain": [1.0, 1.0, 1.5, 8], "fog": [0.0, 0.6, 0.5, 5]}
## the colours one can choose for the light of the house
const LIGHTS: Array[Color] = [Color("ffb673"), Color("ff7eb0"), Color("6fdcff"), Color("a78bff"), Color("9be88a")]
## in the room: from the street through the wall that is not drawn then, from the back wall towards the window, and up on the loft. from, to, how near things may come
const HOME_EYES: Array[Array] = [[Vector3(5.75, 2.75, -17.5), Vector3(12.0, 1.30, -17.5), 2.75], [Vector3(14.25, 1.95, -16.75), Vector3(8.8, 1.20, -18.1), 0.12], [Vector3(9.35, 4.45, -17.9), Vector3(14.0, 3.35, -18.1), 2.4]]

const NO_BONES: PackedStringArray = ["neon_ember", "neon_pip", "neon_moss"]
static var SPOTS: Dictionary[String, Array] = {
	"keeper": [Vector2(2.1, -18.0), -46.0], "watch": [Vector2(2.8, -13.3), -20.0], "arcade": [Vector2(-3.7, 8.7), -90.0], "tree_pixel": [Vector2(-3.5, -14.6), -138.0], "tree": [Vector2(-3.95, -16.05), 73.0, -0.02],
	"core_heron": _cushion(0), "core_pixel": _cushion(2), "core_oswin": _cushion(3), "core": _cushion(5),
	"stool_pixel": [Vector2(-3.83, 1.3), -90.0, 0.22], "stool_heron": [Vector2(-3.83, 0.2), -90.0, 0.22], "stool_oswin": [Vector2(-3.83, -0.9), -90.0, 0.22], "stool": [Vector2(-3.83, -2.0), -90.0, 0.22],
	"quay": [Vector2(1.6, -27.8), 180.0], "bench": [Vector2(4.0, -26.05), 180.0, 0.0], "repairs": [Vector2(3.7, -7.3), 90.0], "rail": [Vector2(3.2, -22.7), 180.0], "rail_oswin": [Vector2(-3.4, -22.7), 180.0], "stop": [Vector2(-6.2, -13.75), 180.0],
}
## the homes that come during the first evening: model, place, what stands in the way then
const HOMES: Dictionary[String, Array] = {"heron": ["neon_boat", Vector3(-4.1, -1.75, -29.45), Rect2()], "oswin": ["neon_bus", Vector3(-6.5, 0.0, -12.4), BUS_WALL]}
const BUS_WALL: Rect2 = Rect2(-8.5, -13.36, 4.0, 1.92)

var street: Street
var loft: NeonMap = NeonMap.new()      ## the same house one floor higher; only we go there
var ours: bool = false                 ## the key of the house is in our pocket
var seat: String = ""                  ## what we sit on
var _above: Array[Act] = []            ## what one can do on the loft
var _airs: Dictionary[String, AudioStreamPlayer] = {}
var _letter: MeshInstance3D


func _ready() -> void:
	RenderingServer.global_shader_parameter_set("bend", Vector4.ZERO)
	map = NeonMap.new()
	loft.up = true
	paths = Paths.new(map)
	who = NeonWalker.new(map, START)
	who.facing = PI
	add_child(who)
	eye = NeonEye.new()
	street = Street.new(eye)
	add_child(street)
	add_child(eye)
	eye.jump(who.position)
	eye.make_current()
	_letter = _card()
	_sounds()
	live(0.0)


func _process(dt: float) -> void:
	live(minf(dt, 0.1))


func live(dt: float) -> void:
	if who.busy != "sit":
		seat = ""
	show_hour(dt)
	_look_in()
	eye.follow(who.position, who.going, dt)
	street.reflect(who.at, dt)
	street.live(dt)
	_airs["rain"].volume_db = linear_to_db(0.0001 + sky.x * (0.10 if indoors() else 0.40))


func show_hour(dt: float) -> void:
	wet = move_toward(wet, 1.0 if sky.x > 0.05 else 0.0, dt * (0.08 if sky.x > 0.05 else 1.0 / 600.0))      # puddles stay for about ten minutes
	street.awake = fire
	street.show_hour(hour, sky, wet, fog)


func indoors() -> bool:
	return who.at.x > 8.9


func upstairs() -> bool:
	return who.map == loft


## the eye inside the house. It turns between two looks, and goes up with us
func _look_in() -> void:
	var e: NeonEye = eye as NeonEye
	var look: int = -1 if not indoors() else (2 if upstairs() else (1 if seat == "window" else posmod(e.turn, 2)))
	e.room = look
	for m: MeshInstance3D in Art.meshes(street.home):
		if m.name.begins_with("house_front") or m.name.begins_with("door") or m.name.begins_with("flap"):
			m.visible = look != 0 and look != 2
	street.rain.visible = sky.x > 0.02 and (look < 0 or look == 1)
	e.near = NeonEye.CLOSE
	var here: Array[Vector3] = []
	if look >= 0:
		var v: Array = HOME_EYES[look]
		var side: Vector3 = Vector3(0.0, 0.0, clampf(who.at.y + 17.5, -2.0, 2.0) * (0.22 if look == 0 else 0.12))
		here = [v[0] + side, v[1] + side]
		e.near = v[2]
	elif seat == "noodles":
		here = [Vector3(-0.9, 1.9, who.at.y + 2.5), Vector3(-4.7, 1.2, who.at.y - 0.5)]
	e.fixed = here


# ------------------------------------------------------------------ what a place tells the game
func folder() -> String:
	return "user://neon"


func cast() -> String:
	return "res://data/neon/neighbours"


func texts() -> String:
	return "res://data/neon/text"


func tour() -> String:
	return "res://neon/tour.gd"


func weather() -> Dictionary:
	return WEATHER


func music() -> String:
	return "neon"


func switches() -> PackedStringArray:
	return ["high"]


func set_up(settings: Dictionary) -> void:
	NeonLevel.high = settings["high"]
	NeonLevel.apply(street.mirror, street.rain)


func new_life() -> Life:
	var l: Life = super()
	l.at = START
	return l


func story(g: Game) -> Evening:
	return NeonEvening.new(g)


func hearth() -> Vector2:
	return CORE


func play_side() -> float:
	return 0.25


func play_far() -> float:
	return 3.0


## a person is a file: "kind" is the model, "coat" and "scarf" its two dyes. A model without bones breathes and hops
func body(id: String) -> Node3D:
	var q: Dictionary = Cast.one(id)
	var kind: String = q["kind"]
	if kind not in NO_BONES:
		return NeonPaint.someone(kind, Color.html(q["coat"]), Color.html(q["scarf"]))
	return NeonPaint.thing(kind)


func followers(id: String) -> Array[Node3D]:
	var out: Array[Node3D] = []
	for k: String in Cast.one(id).get("small", []):
		out.append(NeonPaint.thing(k))
	return out


func thing(called: String) -> Node3D:
	return NeonPaint.thing("neon_" + called) if NeonPaint.has("neon_" + called) else Art.thing(called)


## where one can go, which way one looks there in degrees, and how high the seat is. With _name: only for this one
func spots() -> Dictionary[String, Array]:
	return SPOTS


## a cushion on the rim of the core
static func _cushion(i: int) -> Array:
	var out: Vector2 = Vector2.from_angle((i + 0.5) / 8.0 * TAU)
	return [CORE + out * 1.68, rad_to_deg(atan2(out.x, out.y)), 0.12]


func turn_at_home(id: String) -> float:
	return deg_to_rad(float(Cast.one(id).get("home_turn", 0.0)))


func bring_home(id: String) -> Node3D:
	if not HOMES.has(id):
		return null
	if not homes.has(id):
		var h: Array = HOMES[id]
		var n: Node3D = NeonPaint.thing(h[0])
		n.position = h[1]
		add_child(n)
		homes[id] = n
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			var b: AABB = n.transform * m.transform * m.get_aabb()
			if b.size.x < 8.0:
				(eye as NeonEye).things.append(b.grow(0.15))
		if h[2] != Rect2():
			map.walls.append(h[2])
			paths.refresh()
	return homes[id]


func within(a: Act) -> bool:
	return (a.at.x > 8.9) == indoors() and (a in _above) == upstairs()


## whoever was in the house stands behind its door; whoever was nowhere, at the beginning of the street
func come(at: Vector2) -> Vector2:
	who.map = map
	return at if at.x < 8.9 and paths.is_open(at, Traveller.WIDE) else START


# ------------------------------------------------------------------ the house
func settle(l: Life) -> bool:
	if l.tent.is_empty():
		return false
	light_up(int(l.tent["light"]), 1.0)
	ours = true
	if NeonMap.HOUSE.has_point(l.at):       # the game asks where we stand before it knows about the house
		who.at = NeonMap.DOOR_IN
	return true


func light_up(colour: int, much: float) -> void:
	street.home_light = LIGHTS[colour]
	street.home_glow = much


func home_door() -> Vector2:
	return NeonMap.AT_HOME["bed"][0]


func home_turn() -> float:
	return -PI / 2


func letters_at() -> Vector2:
	return Vector2(13.5, -18.95)


func home_acts(g: Game) -> void:
	_way(NeonMap.DOOR, "act.in", _through.bind(true, g), 1.0)
	_way(NeonMap.DOOR_IN, "act.out", _through.bind(false, g), 0.75)
	_way(NeonMap.STAIRS, "act.loft", _climb.bind(true, g), 0.7)
	_above.append(_way(NeonMap.STAIRS_UP, "act.down", _climb.bind(false, g), 0.7, 1.3 + NeonMap.FLOOR_UP))
	for id: String in ["window", "chair_a", "chair_b"]:
		_way(NeonMap.AT_HOME[id][1], "act." + id.get_slice("_", 0), _rest.bind(id, g), 0.82)
	for id: String in ["fire", "kettle"]:
		_way(NeonMap.AT_HOME[id][0], "act." + id, func() -> void:
			who.act("idle", NeonMap.AT_HOME[id][2])
			g.tell_of(id), 0.65)
	add_act(letters_at(), func() -> String: return "" if who.busy == "sit" else Words.t("act.letter" if g.life.reached("over") and not g.life.unread().is_empty() else "act.desk"), func() -> void:
		_rest("desk", g)
		if g.life.reached("over") and not g.life.unread().is_empty():
			g.open_box(), 0.82)
	_above.append(add_act(home_door(), func() -> String: return Words.t("act.bed") if who.busy != "sit" and g.life.reached("bed") else "", _to_bed.bind(g), 0.8, 1.2 + NeonMap.FLOOR_UP))


## something one does standing, or by sitting down
func _way(at: Vector2, words: String, run: Callable, reach: float, high: float = 1.3) -> Act:
	return add_act(at, func() -> String: return Words.t(words) if who.busy != "sit" else "", run, reach, high)


func _through(in_: bool, g: Game) -> void:
	who.at = NeonMap.DOOR_IN if in_ else NeonMap.DOOR
	who.act("", PI / 2 if in_ else -PI / 2)
	_arrive(g, 1.3)


func _climb(up: bool, g: Game) -> void:
	who.map = loft if up else map
	who.at = NeonMap.STAIRS_UP if up else NeonMap.STAIRS
	who.act("", PI if up else -PI / 2)
	_arrive(g, 1.0)


func _arrive(g: Game, pitch: float) -> void:
	who._show(0.0)
	g.sounds.play("whoosh", -16.0, pitch)
	_look_in()
	eye.jump(who.position)


## sits down at home, and one line about it
func _rest(id: String, g: Game) -> void:
	var h: Array = NeonMap.AT_HOME[id]
	g.sit(h[1], h[2], h[3], h[0])
	seat = id
	g.hud.tell(Words.t("rest." + id.get_slice("_", 0)), "", 4.0)


func _to_bed(g: Game) -> void:
	var h: Array = NeonMap.AT_HOME["bed"]
	g.sit(h[1], h[2], h[3], h[0])
	seat = "bed"
	g.bed()


# ------------------------------------------------------------------ the street
func places(g: Game) -> void:
	for i: int in 5:
		var z: float = 2.4 - i * 1.1
		add_act(Vector2(-3.83, z), func() -> String: return Words.t("act.noodles") if who.busy != "sit" and _free(Vector2(-3.83, z)) else "", _eat.bind(z, g), 0.75)
	for i: int in 8:
		var a: float = (i + 0.5) / 8.0 * TAU
		var out: Vector2 = Vector2.from_angle(a)
		add_act(CORE + out * 2.0, func() -> String: return Words.t("act.sit") if who.busy != "sit" and _free(CORE + out * 1.68) else "", g.sit.bind(CORE + out * 1.68, atan2(out.x, out.y), 0.12, CORE + out * 2.15), 0.8, 1.0)


func _eat(z: float, g: Game) -> void:
	g.sit(Vector2(-3.83, z), -PI / 2, 0.22, Vector2(-3.3, z))
	seat = "noodles"
	g.hud.tell(Words.pages("noodles")[randi() % Words.pages("noodles").size()], "", 4.0)


## does nobody else sit there?
func _free(p: Vector2) -> bool:
	return map.people.all(func(q: Vector3) -> bool: return Vector2(q.x, q.y).distance_to(p) > 0.6)


## a card of light over the desk: a letter waits
func show_letter(waits: bool, dt: float) -> void:
	_letter.visible = waits and ours
	_letter.position.y = 1.62 + 0.03 * sin(street.time * 1.6)
	_letter.rotation.y += dt * 0.7


func _card() -> MeshInstance3D:
	var b: BoxMesh = BoxMesh.new()
	b.size = Vector3(0.26, 0.17, 0.012)
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(0.75, 2.2, 2.6)
	var n: MeshInstance3D = MeshInstance3D.new()
	n.mesh = b
	n.material_override = m
	n.position = Vector3(14.05, 1.62, -18.35)
	add_child(n)
	return n


func _sounds() -> void:
	var s: AudioStreamOggVorbis = load("res://audio/rain.ogg")
	s.loop = true
	var p: AudioStreamPlayer = AudioStreamPlayer.new()
	p.stream = s
	p.bus = "Nature"
	add_child(p)
	p.play()
	_airs["rain"] = p
