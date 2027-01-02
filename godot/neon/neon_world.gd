class_name NeonWorld
extends Place
## The main city as a place of the game: where one can go, sit and live in it. How it looks is made in street.gd

const START: Vector2 = Vector2(0.4, 7.6)
const CORE: Vector2 = Vector2(0.0, -16.0)
## the colours one can choose for the light of the house
const LIGHTS: Array[Color] = [Color("ffb673"), Color("ff7eb0"), Color("6fdcff"), Color("a78bff"), Color("9be88a")]
## in the room: from the street through the wall that is not drawn then, from the back wall towards the window, and up on the loft. from, to, how near things may come
const HOME_EYES: Array[Array] = [[Vector3(5.75, 2.75, -17.5), Vector3(12.0, 1.30, -17.5), 2.75], [Vector3(14.25, 1.95, -16.75), Vector3(8.8, 1.20, -18.1), 0.12], [Vector3(9.35, 4.45, -17.9), Vector3(14.0, 3.35, -18.1), 2.4]]

## and into the three shops: how high, how far in and how deep we look; the eye goes a little to the side with us
const SHOP_EYE: Array[float] = [0.95, 2.45, 8.0, 0.9]

## the rooms behind, as into a doll's house, and the garden over them: from, to, how near things may come. z counts from where we are
const ROOMS_EYE: Array = [Vector3(5.75, 2.5, 0.0), Vector3(12.5, 1.55, 0.0), 3.8]
const GARDEN_EYE: Array = [Vector3(4.9, 6.75, 0.0), Vector3(12.6, 4.95, 0.0), 4.3]

## into the Archive, from the square through the wall that is not drawn then
const ARCH_EYE: Array = [Vector3(-4.9, 2.9, 0.0), Vector3(-13.0, 1.75, 0.0), 5.1]

const NO_BONES: PackedStringArray = ["neon_ember", "neon_pip", "neon_moss", "neon_inkling"]
static var SPOTS: Dictionary[String, Array] = {
	"keeper": [Vector2(2.1, -18.0), -46.0], "watch": [Vector2(2.8, -13.3), -20.0], "arcade": [Vector2(-3.7, 8.7), -90.0], "tree_pixel": [Vector2(-3.5, -14.6), -138.0], "tree": [Vector2(-3.95, -16.05), 73.0, -0.02],
	"core_heron": _cushion(0), "core_pixel": _cushion(2), "core_oswin": _cushion(3), "core": _cushion(5),
	"stool_pixel": [Vector2(-3.83, 1.3), -90.0, 0.22], "stool_heron": [Vector2(-3.83, 0.2), -90.0, 0.22], "stool_oswin": [Vector2(-3.83, -0.9), -90.0, 0.22], "stool": [Vector2(-3.83, -2.0), -90.0, 0.22],
	"quay": [Vector2(1.6, -27.8), 180.0], "bench": [Vector2(4.0, -26.05), 180.0, 0.0], "repairs": [Vector2(3.7, -7.3), 90.0], "rail": [Vector2(3.2, -22.7), 180.0], "rail_oswin": [Vector2(-3.4, -22.7), 180.0], "stop": [Vector2(-6.2, -13.75), 180.0],
	# in the shops
	"counter": [Vector2(-6.45, 10.15), 150.0], "machines": [Vector2(-8.5, 9.67), -90.0], "floor": [Vector2(-6.5, 7.3), 70.0], "floor_bix": [Vector2(-5.9, 8.9), 110.0], "claw": [Vector2(-7.05, 5.1), 90.0],
	"bar": [Vector2(-8.8, -6.7), 90.0], "table_crease": [Vector2(-5.95, -4.32), 180.0, 0.22], "table": [Vector2(-5.95, -5.68), 0.0, 0.22],
	"workbench": [Vector2(7.0, -8.6), -75.0], "mend": [Vector2(6.35, -4.55), 90.0],
	# and who came later, in the street
	"stool_crumb": [Vector2(-3.83, 2.4), -90.0, 0.22], "quay_crumb": [Vector2(4.3, -27.75), 180.0], "core_clover": _cushion(6), "rail_clover": [Vector2(4.9, -22.7), 180.0], "rail_juniper": [Vector2(-5.5, -22.7), 180.0], "square": [Vector2(4.4, -18.9), -58.0], "start": [Vector2(-2.3, 9.9), 120.0],
	"pane": [Vector2(-14.0, -14.7), 90.0], "pane_water": [Vector2(-12.9, -24.6), -90.0], "pane_air": [Vector2(-12.9, -5.0), -90.0], "ink": [Vector2(-13.9, -12.7), 75.0], "ink_air": [Vector2(-12.6, -8.6), -60.0], "ink_water": [Vector2(-12.6, -19.6), -110.0],
	"stall": [Vector2(7.1, -21.2), 0.0], "trying": [Vector2(5.25, -19.0), 180.0],
}
## the homes of those who live in one: model, place, what stands in the way then
const HOMES: Dictionary[String, Array] = {"heron": ["neon_boat", Vector3(-4.1, -1.75, -29.45), Rect2()], "oswin": ["neon_bus", Vector3(-6.5, 0.0, -12.4), BUS_WALL]}
const BUS_WALL: Rect2 = Rect2(-8.5, -13.36, 4.0, 1.92)

var street: Street
var season: Array[float] = [1.0, 0.0, 0.0, 0.0]      ## how much of every season there is, see Season
var falls: float = 0.0                 ## how much snow is falling
var loft: NeonMap = NeonMap.new()      ## the same house one floor higher; only we go there
var ours: bool = false                 ## the key of the house is in our pocket
var shot: Array[Vector3] = []          ## a scene has an eye of its own: from where, to where
var _day: int = 0
var _pink: StandardMaterial3D
var seat: String = ""                  ## what we sit on
var _above: Array[Act] = []            ## what one can do on the loft
var air: NeonSound
var _letter: MeshInstance3D
var cat: NeonCat = NeonCat.new()
var shops: NeonShops
var house: NeonHouse
var archive: NeonArchive
var party: NeonFeast
var scene: NeonMoment
var in_shot: bool = false               ## the eye of a scene stands in the room with us, not somewhere outside
var pointer: Vector2 = Vector2.INF       ## while we set up furniture the eye follows that, not us
var shop: String = ""                  ## the open shop we are in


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
	add_child(cat)
	shops = NeonShops.new(self)
	add_child(shops)
	house = NeonHouse.new(self)
	add_child(house)
	archive = NeonArchive.new(self)
	add_child(archive)
	party = NeonFeast.new(self)
	(eye as NeonEye).things.append(AABB(Vector3(-3.5, 2.3, -4.3), Vector3(0.75, 0.9, 8.6)))      # the lanterns of the noodle bar
	add_child(party)
	scene = NeonMoment.new(self)
	add_child(scene)
	trees = [Vector2(-5.1, -16.4)]
	tree_nodes = [street.tree]
	tree_reach = 2.05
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
	shops.live(dt)
	house.live(dt)
	archive.live(dt)
	scene.live(dt)
	_listen(dt)


func show_hour(dt: float) -> void:
	wet = move_toward(wet, 1.0 if sky.x > 0.05 else 0.0, dt * (0.08 if sky.x > 0.05 else 1.0 / 600.0))      # puddles stay for about ten minutes
	street.awake = fire
	street.lit = smoothstep(0.30, 0.92, fire)
	street.show_hour(Season.light_hour(hour, Season.darker(season)), sky, wet, fog)
	street.show_season(season, season[3] * (0.72 + 0.28 * falls), falls)


func today(l: Life) -> void:
	season = Season.of(l)
	falls = Weather.share(l.village, l.clock, weather(), Season.SNOW)
	party.celebrate(Feasts.today(l))


func feast() -> String:
	return party.now


func season_name() -> String:
	return Season.NAMES[Season.strongest(season)]


func where(id: String, at_hour: float, rain: bool) -> Array:
	var there: Array = party.where(id, at_hour)
	return there if not there.is_empty() else super(id, at_hour, rain)


func news(l: Life, id: String, dice: RandomNumberGenerator) -> String:
	return Feasts.glad(l, id, dice)


func archived() -> bool:
	return who.at.x < NeonMap.WEST


func indoors() -> bool:
	return who.at.x > 8.9


func upstairs() -> bool:
	return who.map == loft


## the eye inside the house. It turns between two looks, and goes up with us
func _look_in() -> void:
	var e: NeonEye = eye as NeonEye
	var at: Vector2 = who.at if pointer == Vector2.INF else pointer
	var look: int = -1 if not indoors() or not shot.is_empty() and not (in_shot and at.y > -11.0) else (2 if upstairs() else (1 if seat == "window" else posmod(e.turn, 2)))
	var far_in: bool = look >= 0 and at.y > -11.0         # behind the round door, or over it
	if far_in:
		look = 6 if upstairs() else 5
	if archived() and (shot.is_empty() or in_shot):
		look = 7
		far_in = true
	e.room = look
	house.visible = look >= 0 and look != 7
	archive.show_part(look == 7)
	house.show_part(look)
	street.only_far(far_in)
	_in_a_shop(e)
	for m: MeshInstance3D in Art.meshes(street.home):
		if m.name.begins_with("house_front") or m.name.begins_with("door") or m.name.begins_with("flap"):
			m.visible = look != 0 and look != 2
	street.rain.visible = sky.x > 0.02 and ((look < 0 and shop == "") or look == 1)
	street.flakes.visible = falls > 0.02 and ((look < 0 and shop == "") or look == 1)
	house.rain(sky.x if look == 6 else 0.0, falls if look == 6 else 0.0)
	e.near = NeonEye.CLOSE
	var here: Array[Vector3] = shot.duplicate()
	if not here.is_empty():
		pass
	elif look == 7:
		var z: float = lerpf(-6.0 - 8.0 * clampi(floori((-2.0 - at.y) / 8.0), 0, 2), at.y, 0.45)
		here = [(ARCH_EYE[0] as Vector3) + Vector3(0.0, 0.0, z), (ARCH_EYE[1] as Vector3) + Vector3(0.0, 0.0, z)]
		e.near = ARCH_EYE[2] if e.close == Vector3.INF else 1.9
	elif far_in:
		var v: Array = GARDEN_EYE if look == 6 else ROOMS_EYE
		var z: float = clampf(at.y, NeonMap.GARDEN.position.y + 2.6, NeonMap.GARDEN.end.y - 2.6) if look == 6 else lerpf(-10.3 + NeonMap.ROOM_LONG * (clampi(floori((at.y + 10.3) / NeonMap.ROOM_LONG), 0, 3) + 0.5), at.y, 0.3)
		var high: Vector3 = Vector3.ZERO if pointer == Vector2.INF else Vector3(0.0, 0.5, 0.0)      # a little from above, to see where things stand
		here = [(v[0] as Vector3) + Vector3(0.0, 0.0, z) + high, (v[1] as Vector3) + Vector3(0.0, 0.0, z) - high * 0.5]
		e.near = v[2]
	elif look >= 0:
		var v: Array = HOME_EYES[look]
		var side: Vector3 = Vector3(0.0, 0.0, clampf(who.at.y + 17.5, -2.0, 2.0) * (0.22 if look == 0 else 0.12))
		here = [v[0] + side, v[1] + side]
		e.near = v[2]
	elif shop != "":
		var ground: Rect2 = NeonMap.SHOPS[shop]
		var side: float = signf(ground.position.x)
		var mid: float = ground.get_center().y
		var along: float = clampf((who.at.y if e.close == Vector3.INF else e.close.z) - mid, -3.0, 3.0)
		here = [Vector3(side * SHOP_EYE[0], SHOP_EYE[1], mid + along * 0.38), Vector3(side * SHOP_EYE[2], SHOP_EYE[3], mid + along * 0.62)]
		e.near = 3.5 if e.close == Vector3.INF else 1.1         # what stands in the street between us and the shop is not drawn
	elif seat == "noodles":
		here = [Vector3(-0.9, 1.9, who.at.y + 2.5), Vector3(-4.7, 1.2, who.at.y - 0.5)]
	e.fixed = here


## one is in a shop from a step behind its front on, and out again a step before it: the eye does not flutter at the door
func _in_a_shop(e: NeonEye) -> void:
	var p: Vector2 = who.at if e.close == Vector3.INF else Vector2(e.close.x, e.close.z)
	var now: String = NeonMap.shop_at(p) if shot.is_empty() and not indoors() else ""
	if now == "" or now == shop or absf(p.x) > 4.95:
		shop = now
	e.shop = 0 if shop == "" else int(signf(NeonMap.SHOPS[shop].position.x))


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
	return Season.WEATHER[Season.strongest(season)]


func music() -> String:
	if house.tune != "" and indoors():        # a record lies on
		return house.tune if house.tune != "quiet" else ""
	var part: String = super()
	return "neon" if part == "night" else "neon_" + part


func switches() -> PackedStringArray:
	return ["high", "text"]


func set_up(settings: Dictionary) -> void:
	NeonLevel.high = settings["high"]
	NeonLevel.apply(street.mirror, street.rain)


func new_life() -> Life:
	var l: Life = super()
	l.at = NeonMap.DOOR_IN
	open_to(l)
	l.day = l.clock.day()
	l.post()                                # the first game already waits on the desk
	return l


## nothing has to be earned here: the house, the tools, the light and everybody in the street are there from the first moment
func open_to(l: Life) -> void:
	l.step = "over"
	l.clock.story = -1.0
	l.wood = 3
	l.comet = {}
	l.tools = ["rod", "net", "spade"]
	if not l.tent.has("light"):
		l.tent = {"x": NeonMap.DOOR.x, "z": NeonMap.DOOR.y, "turn": 0.0, "light": 0}
	for id: String in Cast.all():
		l.person(id)["met"] = true
		l.person(id)["favour"] = {}


func asks() -> bool:
	return false


func story(g: Game) -> Evening:
	return NeonStart.new(g)


func pages() -> String:
	return "glass"


## the seat in the window of our own house, at the hour it is, with rain on the street behind it
func front(_g: Game, old: Dictionary) -> void:
	hour = Clock.new().hour()
	sky = Vector3(0.55, 0.8, 1.0)
	fire = 1.0
	var mine: Dictionary = old.get("tent", {})
	light_up(int(mine.get("light", 0)), 1.0)
	shot = [Vector3(11.75, 1.62, -17.05), Vector3(8.9, 1.42, -16.95)]
	var d: int = 1                          # behind the title it always sleeps in the window
	while NeonCat.wants(hour, 0.0, d, true) != "window":
		d += 1
	cat.live(0.0, hour, 0.0, d, true, Vector2.INF)
	_look_in()
	eye.jump(who.position)


func behind() -> void:
	shot = []
	in_shot = false
	street.home_glow = 0.0
	cat.where = ""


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


func finds() -> String:
	return "res://data/neon/finds.json"


func look() -> String:
	return "neon_"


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
	return (a.at.x > 8.9) == indoors() and (a.at.x < NeonMap.WEST) == archived() and (a in _above) == upstairs()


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
	if l.at.x > 8.9:       # the game asks where we stand before it knows about the house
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


## blossoms of light come down
func shaken(i: int) -> void:
	for n: int in 26:
		var m: MeshInstance3D = MeshInstance3D.new()
		var b: BoxMesh = BoxMesh.new()
		b.size = Vector3.ONE * randf_range(0.05, 0.11)
		m.mesh = b
		m.material_override = _petal()
		var p: Vector2 = trees[i] + Vector2.from_angle(randf() * TAU) * randf_range(0.3, 2.1)
		m.position = Vector3(p.x, randf_range(2.8, 4.2), p.y)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m)
		var t: Tween = create_tween().set_parallel()
		var long: float = randf_range(1.3, 2.6)
		t.tween_property(m, "position", Vector3(p.x + randf_range(-0.5, 0.5), 0.05, p.y + randf_range(-0.5, 0.5)), long).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		t.tween_property(m, "rotation", Vector3(randf() * 5.0, randf() * 5.0, 0.0), long)
		t.chain().tween_property(m, "scale", Vector3.ONE * 0.01, 0.9)
		t.chain().tween_callback(m.queue_free)


func _petal() -> StandardMaterial3D:
	if _pink == null:
		_pink = StandardMaterial3D.new()
		_pink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_pink.albedo_color = street.leaves
	return _pink


func home_acts(g: Game) -> void:
	_way(NeonMap.DOOR, "act.in", _through.bind(true, g), 1.0)
	_way(NeonMap.DOOR_IN, "act.out", _through.bind(false, g), 0.75)
	house.acts(g)
	_way(NeonMap.STAIRS, "act.loft", _climb.bind(true, g), 0.7)
	_above.append(_way(NeonMap.STAIRS_UP, "act.down", _climb.bind(false, g), 0.7, 1.3 + NeonMap.FLOOR_UP))
	for id: String in ["window", "chair_a", "chair_b"]:
		_way(NeonMap.AT_HOME[id][1], "act." + id.get_slice("_", 0), _rest.bind(id, g), 0.82)
	_way(NeonMap.AT_HOME["fire"][0], "act.fire", _light.bind(g), 0.65)
	_way(NeonMap.AT_HOME["kettle"][0], "act.kettle", func() -> void:
		who.act("idle", NeonMap.AT_HOME["kettle"][2])
		g.tell_of("kettle"), 0.65)
	add_act(letters_at(), func() -> String: return "" if who.busy == "sit" else Words.t("act.letter" if g.life.reached("over") and not g.life.unread().is_empty() else "act.desk"), func() -> void:
		var post: bool = g.life.reached("over") and not g.life.unread().is_empty()
		_rest("desk", g, false)
		if post:
			g.open_box()
		else:
			_handheld(g), 0.82)
	_above.append(add_act(home_door(), func() -> String: return Words.t("act.bed") if who.busy != "sit" and g.life.reached("bed") else "", _to_bed.bind(g), 0.8, 1.2 + NeonMap.FLOOR_UP))


## the colour of the house is chosen at the stove, as often as one likes
func _light(g: Game) -> void:
	who.act("idle", NeonMap.AT_HOME["fire"][2])
	var page: LightPage = LightPage.new(g.life, g.sounds)
	page.colours = LIGHTS
	page.colour = int(g.life.tent["light"])
	page.changed.connect(func(i: int) -> void: light_up(i, 1.0))
	var i: Variant = await g.page(page)
	if i is int:
		g.life.tent["light"] = i
		g.save()
	light_up(int(g.life.tent["light"]), 1.0)


## something one does standing, or by sitting down
func _way(at: Vector2, words: String, run: Callable, reach: float, high: float = 1.3) -> Act:
	return add_act(at, func() -> String: return Words.t(words) if who.busy != "sit" else "", run, reach, high)


func _through(in_: bool, g: Game) -> void:
	who.at = NeonMap.DOOR_IN if in_ else NeonMap.DOOR
	who.act("", PI / 2 if in_ else -PI / 2)
	_arrive(g, 1.3)


## through the round door, and up to the garden: where to, which way we look then, on the roof?
func go_to(at: Vector2, towards: float, up: bool, g: Game) -> void:
	who.map = loft if up else map
	who.at = at
	who.act("", towards)
	_arrive(g, 1.15)


func wants_to_show(id: String) -> bool:
	return scene.g != null and scene.of_today().get("host", "") == id


func show_us(_id: String) -> void:
	scene.play(scene.of_today())


func journal(g: Game) -> bool:
	_handheld(g)
	return true


## the handheld, and what we asked it for
func _handheld(g: Game, tab: int = 0) -> void:
	var j: NeonJournal = NeonJournal.new(g.life, g.sounds, self, g.file.folder)
	j.sky = g.sky_name()
	j.tab = tab
	var got: Variant = await g.page(j)
	g.save()
	if not got is Dictionary:
		return
	if got.has("go"):
		await scene.play(got["go"])
	elif got.has("sky"):
		await g.page(SkyPage.new(g.life, g.sounds))
		g.save()
	elif got.has("wants") and not await scene.lead(got["wants"]):
		g.hud.tell(Words.t("compass.none"), "", 5.0)


func arrange(_g: Game) -> void:
	house.arrange()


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
func _rest(id: String, g: Game, tells: bool = true) -> void:
	var h: Array = NeonMap.AT_HOME[id]
	g.sit(h[1], h[2], h[3], h[0])
	seat = id
	if tells:
		g.hud.tell(Words.t("rest." + id.get_slice("_", 0)), "", 4.0)


func _to_bed(g: Game) -> void:
	var h: Array = NeonMap.AT_HOME["bed"]
	g.sit(h[1], h[2], h[3], h[0])
	seat = "bed"
	g.bed()


# ------------------------------------------------------------------ the street
func places(g: Game) -> void:
	air.stones = func() -> Array[Vector2]:
		var out: Array[Vector2] = []
		if g.wilds != null:
			for t: Dictionary in g.wilds.things:
				if t["id"] == "crack":
					out.append(t["at"])
		return out
	cat.act = add_act(Vector2.INF, func() -> String: return Words.t("act.cat") if who.busy != "sit" else "", func() -> void:
		var to: Vector2 = cat.act.at - who.at
		who.act("idle", atan2(to.x, to.y))
		who.once("give", 1.2)
		cat.stroke()
		g.sounds.play("purr", -9.0)
		g.tell_of("cat"), 1.0, 2.2)
	cat.where = ""
	shops.places(g)
	archive.places(g)
	party.places(g)
	scene.g = g
	for i: int in 5:
		var z: float = 2.4 - i * 1.1
		add_act(Vector2(-3.83, z), func() -> String: return Words.t("act.noodles") if who.busy != "sit" and _free(Vector2(-3.83, z)) else "", _eat.bind(z, g), 0.75)
	for i: int in 8:
		var a: float = (i + 0.5) / 8.0 * TAU
		var out: Vector2 = Vector2.from_angle(a)
		add_act(CORE + out * 2.0, func() -> String: return Words.t("act.sit") if who.busy != "sit" and _free(CORE + out * 1.68) else "", g.sit.bind(CORE + out * 1.68, atan2(out.x, out.y), 0.12, CORE + out * 2.15), 0.8, 1.0)


	for i: int in 4:
		add_act(CORE + Vector2.from_angle(i / 4.0 * TAU) * 2.1, func() -> String: return Words.t("act.wood") if g.life.reached("wood") and g.life.pockets.count("branch") > 0 and fire < 1.15 and who.busy != "sit" else "", g.evening.feed, 0.6, 1.3)


func _eat(z: float, g: Game) -> void:
	g.sit(Vector2(-3.83, z), -PI / 2, 0.22, Vector2(-3.3, z))
	seat = "noodles"
	g.hud.tell(Words.pages("noodles")[randi() % Words.pages("noodles").size()], "", 4.0)


## does nobody else sit there?
func _free(p: Vector2) -> bool:
	return map.people.all(func(q: Vector3) -> bool: return Vector2(q.x, q.y).distance_to(p) > 0.6) and Vector2(cat.position.x, cat.position.z).distance_to(p) > 0.55


## a card of light over the desk: a letter waits
func show_letter(waits: bool, dt: float) -> void:
	cat.live(dt, hour, sky.x, _day, ours, who.at)
	_letter.visible = waits and ours
	_letter.position.y = 1.62 + 0.03 * sin(street.time * 1.6)
	_letter.rotation.y += dt * 0.7


## what lies about, and where: how many, in which parts of the city. New every morning, the same all day
const LIE: Dictionary[String, Array] = {
	"branch": [7, [Rect2(-6.5, -21.5, 13.0, 9.5), Rect2(-2.6, -9.0, 5.2, 17.0)]], "stone": [4, [Rect2(-7.8, -22.6, 15.6, 11.0), Rect2(-3.4, -10.0, 6.8, 20.0)]],
	"mushroom": [4, [Rect2(-8.2, -22.7, 3.4, 4.0), Rect2(5.0, -22.7, 3.2, 3.4), Rect2(4.6, -13.6, 3.2, 2.6)]], "acorn": [3, [Rect2(-7.6, -18.9, 5.0, 5.0)]],
	"shell": [5, [Rect2(-8.0, -28.0, 16.0, 2.4)]], "crack": [5, [Rect2(-7.8, -22.6, 15.6, 11.0), Rect2(-3.4, -10.0, 6.8, 20.0), Rect2(-7.5, -27.8, 15.0, 2.0)]],
}


func lies(l: Life) -> Array[Dictionary]:
	_day = l.day
	Moments.today(l)
	var off: Array[Vector2] = [NeonMap.DOOR, NeonMap.ARCH_DOOR, Vector2(0.5, -27.1), Vector2(0.0, -23.6), Vector2(0.0, -25.4)]
	for i: int in 16:
		off.append(CORE + Vector2.from_angle(i / 16.0 * TAU) * 2.4)
	for k: String in SPOTS:
		off.append(SPOTS[k][0])
	return DayThings.strew(paths, LIE, l.village, l.day, l.taken, START, off)


func pools() -> PackedStringArray:
	return ["canal"]


func shoal() -> int:
	return 7


func swims_as(id: String) -> Material:
	var c: Color = {"button_minnow": Color(0.25, 0.85, 1.0), "slow_perch": Color(0.45, 1.0, 0.45), "lantern_carp": Color(1.0, 0.55, 0.2), "moustache_fish": Color(0.5, 0.45, 1.0)}.get(id, Color(0.4, 0.8, 1.0))
	return NeonPaint.paint("swimmer", id, {"tint": Vector3(c.r, c.g, c.b)})


func pool(_kind: String) -> Vector2:
	for i: int in 60:
		var p: Vector2 = Vector2(randf_range(NeonMap.WATER.position.x, NeonMap.WATER.end.x), randf_range(-31.6, NeonMap.WATER.end.y))
		if map.shore_at(p.x, p.y) > 0.6 and not NeonMap.BOAT.grow(0.4).has_point(p):
			return p
	return Vector2.INF


## lamps and plant pots, where what likes flowers flies here
const BLOOMS: Array[Vector2] = [Vector2(-3.2, 6.8), Vector2(3.2, 0.6), Vector2(-3.2, -7.8), Vector2(3.2, -9.5), Vector2(8.0, -16.9), Vector2(-6.4, -20.2), Vector2(6.6, -20.4)]


func perch(kind: String) -> Vector3:
	var round_: Vector2 = Vector2.from_angle(randf() * TAU)
	match kind:
		"fire":
			return on_land(CORE + round_ * randf_range(2.1, 3.0), 1.15)
		"tree":
			return on_land(Vector2(-5.1, -16.4), 0.95) + Vector3(0.0, 0.0, 0.30)
		"flower":
			var p: Vector2 = BLOOMS.pick_random()
			for i: int in 20:
				var q: Vector2 = p + Vector2.from_angle(randf() * TAU) * randf_range(0.4, 1.0)
				if paths.is_open(q, 0.2):
					return on_land(q, 0.85)
		"water":
			for i: int in 20:
				var q: Vector2 = Vector2(randf_range(-6.5, 6.5), randf_range(-27.8, -26.6))
				if paths.is_open(q, 0.2):
					return on_land(q, 0.95)
	return Vector3.INF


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
	air = NeonSound.new(JSON.parse_string(FileAccess.get_file_as_string("res://neon/signs.json"))["signs"])
	add_child(air)


## one hears from where the figure stands; in a scene, from the eye
func _listen(dt: float) -> void:
	var own: bool = not shot.is_empty()
	var ear: Vector3 = eye.global_position if own else who.position + Vector3.UP * 1.5
	air.live(dt, ear, eye.global_transform.basis.orthonormalized(), (ear.x > 8.9 or ear.x < NeonMap.WEST) and not (upstairs() and who.at.y > -11.0), sky.x, fire)
