class_name NeonMoment
extends Node3D
## A small quiet moment with somebody: the picture goes dark, and we are already there. They say something, we look at something, there is one question without a wrong answer, perhaps a game.
## It ends with a card that holds a true picture. And: being taken to somebody by the compass.

const WIDE: Vector2i = Vector2i(640, 360)
const DOORS: Array[Vector2] = [NeonMap.DOOR, NeonMap.DOOR_IN, NeonMap.ARCH_DOOR_IN, Vector2(12.0, -7.2)]      ## street, house, Archive, the rooms behind

var city: NeonWorld
var g: Game
var running: bool = false
var _mark: MeshInstance3D               ## a small light over whoever has something to show today
var _t: float = 0.0


func _init(w: NeonWorld) -> void:
	city = w
	name = "Moment"


func _ready() -> void:
	_mark = MeshInstance3D.new()
	var b: BoxMesh = BoxMesh.new()
	b.size = Vector3.ONE * 0.085
	_mark.mesh = b
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(2.6, 1.7, 0.8)
	_mark.material_override = m
	_mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mark.hide()
	add_child(_mark)


func live(dt: float) -> void:
	_t += dt
	_mark.hide()
	if g == null or g.company == null or running:
		return
	var m: Dictionary = of_today()
	if m.is_empty() or not g.company.folks.has(m["host"]):
		return
	var n: Neighbour = g.company.folks[m["host"]]
	if n.inside or n.held:
		return
	_mark.show()
	_mark.position = n.head() + Vector3(0.0, 0.52 + 0.05 * sin(_t * 1.7), 0.0)
	_mark.rotation = Vector3(0.6, _t * 0.8, 0.6)


## today's moment as long as it has not been lived
func of_today() -> Dictionary:
	var m: Dictionary = Moments.book(g.life)["now"]
	return m if not m.is_empty() and not m["lived"] and int(m["day"]) == g.life.day else {}


static func words(m: Dictionary) -> String:
	return Words.t("today.moment", {"name": Cast.one(m["host"])["name"], "place": Words.t("place." + (m["place"] as String))})


# ------------------------------------------------------------------ a moment
func play(m: Dictionary) -> void:
	if running:
		return
	running = true
	g.busy += 1
	var row: Dictionary = Moments.rows()[m["place"]]
	var host: String = m["host"]
	var n: Neighbour = g.company.folks[host]
	await g.hud.dark(true, 0.6)
	var aside: Array[Node3D] = _sit_down(row, n)
	await g.wait(0.5)
	await g.hud.dark(false, 0.9)
	n.look_to = city.who.at
	await g.strip.say(host, Cast.one(host)["moment"][int(m["line"])])
	n.look_to = Vector2.INF
	await g.strip.say("", row["see"])
	await g.strip.say(host, row["say"])
	var said: int = await g.strip.say(host, row["ask"], PackedStringArray(row["answers"] as Array))
	g.strip.close()
	var picture: String = await _photograph(m)
	n.look_to = city.who.at
	await g.strip.say(host, row["replies"][said])
	var how: String = await _tell(m, host)
	g.strip.close()
	n.look_to = Vector2.INF
	g.life.warm(host, 1.0)
	Moments.lived(g.life, m, said, how, picture)
	g.save()
	g.sounds.play("got", -12.0, 0.9)
	await g.page(CardPage.new(g.life, g.sounds, m, g.file.folder))
	await g.hud.dark(true, 0.6)
	_get_up(n, aside)
	await g.wait(0.2)
	await g.hud.dark(false, 0.7)
	g.busy -= 1
	running = false


## both are there at once. Whoever was there before is not in the picture
func _sit_down(row: Dictionary, n: Neighbour) -> Array[Node3D]:
	var us: Array = row["us"]
	var them: Array = row["them"]
	var above: bool = int(row["up"]) == 1
	var m: NeonMap = city.loft if above else city.map as NeonMap
	var at: Vector2 = Vector2(us[0], us[1])
	var there: Vector2 = Vector2(them[0], them[1])
	n.held = true
	n.put(there, deg_to_rad(float(them[2])), them[3], m.floor_at(there.x, there.y) + float(them[4]))
	city.who.rise()
	city.who.map = m
	if them[3] == "sit" or float(us[3]) > 0.0:
		city.who.sit(at, deg_to_rad(float(us[2])), float(us[3]), _beside(at, m, city.paths if not above else null))
	else:
		city.who.at = at
		city.who.act("idle", deg_to_rad(float(us[2])))
	city.who._show(0.0)
	var aside: Array[Node3D] = []
	for id: String in g.company.folks:
		var o: Neighbour = g.company.folks[id]
		if o != n and not o.inside and (o.at.distance_to(at) < 0.75 or o.at.distance_to(there) < 0.75) and not above:
			aside.append(o)
	if Vector2(city.cat.position.x, city.cat.position.z).distance_to(at) < 0.6 or Vector2(city.cat.position.x, city.cat.position.z).distance_to(there) < 0.6:
		aside.append(city.cat)
	for o: Node3D in aside:
		o.hide()
	city.shot = [Vector3(row["eye"][0][0], row["eye"][0][1], row["eye"][0][2]), Vector3(row["eye"][1][0], row["eye"][1][1], row["eye"][1][2])]
	city.in_shot = true
	city._look_in()
	city.eye.jump(city.who.position)
	return aside


func _get_up(n: Neighbour, aside: Array[Node3D]) -> void:
	city.shot = []
	city.in_shot = false
	n.let_go()
	var now: Array = city.where(n.id, city.hour, city.sky.x > 0.2)
	n.jump(now[0], now[1])
	for o: Node3D in aside:
		o.show()
	city.who.rise()
	city.who.busy = ""
	city.who._show(0.0)
	city._look_in()
	city.eye.jump(city.who.position)


## a free place beside a seat, from which one gets to a door. ways: nothing upstairs, where there are no roads
static func _beside(at: Vector2, m: LandMap, ways: Paths = null) -> Vector2:
	for far: float in [0.45, 0.6, 0.8, 1.0, 1.3]:
		for i: int in 16:
			var p: Vector2 = at + Vector2.from_angle(i * TAU / 16.0) * far
			if m.ground(p, Traveller.WIDE) and not m.walls.any(func(w: Rect2) -> bool: return w.grow(Traveller.WIDE).has_point(p)) and not m.stops.any(func(q: Vector3) -> bool: return Vector2(q.x, q.y).distance_to(p) < q.z + Traveller.WIDE):
				if ways == null or ways.is_open(p, Traveller.WIDE + 0.03) and DOORS.any(func(d: Vector2) -> bool: return ways.can_reach(d, p)):
					return p
	return at


## a true picture of this moment, without any words on it. Gives the name of the file
func _photograph(m: Dictionary) -> String:
	var was: bool = g.hud.visible
	g.hud.hide()
	g.strip.hide()
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var i: Image = get_viewport().get_texture().get_image()
	g.hud.visible = was
	g.strip.show()
	if i == null or i.is_empty():
		return ""
	var want: float = float(WIDE.x) / WIDE.y            # the middle of it, whatever shape the window has
	var w: int = mini(i.get_width(), int(i.get_height() * want))
	var h: int = mini(i.get_height(), int(w / want))
	i = i.get_region(Rect2i((i.get_width() - w) / 2, (i.get_height() - h) / 2, w, h))
	i.resize(WIDE.x, WIDE.y, Image.INTERPOLATE_LANCZOS)
	var folder: String = g.file.folder.path_join("cards")
	DirAccess.make_dir_recursive_absolute(folder)
	var name_: String = "%d.jpg" % int(m["day"])
	g.sounds.play("pop", -12.0, 1.5)
	return name_ if i.save_jpg(folder.path_join(name_), 0.88) == OK else ""


## and the game they thought of. Gives the answer, or "wished" when we had said yes long ago, or ""
func _tell(m: Dictionary, host: String) -> String:
	var id: String = m["game"]
	var f: Finder = g.life.finder
	if id == "" or not f.catalog.games.has(id):
		await g.strip.say(host, Words.t("moment.bye"))
		return ""
	var title: Dictionary = {"game": f.catalog.games[id]["title"]}
	var o: Dictionary = f.offer_this(id, g.life.clock.seconds()) if m["ask"] else {}
	if o.is_empty():                         # answered in the meantime
		if id in f.memory["wish"]:
			await g.strip.say(host, Words.t("moment.wished", title))
			return "wished"
		await g.strip.say(host, Words.t("moment.bye"))
		return ""
	var own: bool = Cast.one(host).get("game", "") == id
	var lines: Array = Cast.one(host)["own_game"] if own else Array(Words.pages("friend.game"))
	var text: String = (lines[g.life.dice("tell") % lines.size()] as String).format(title)
	await g.strip.say(host, text)
	var how: String = await g.read({"game": id, "why": o["why"], "surprise": false}, Cast.one(host)["name"], text)
	await g.strip.say(host, Words.t({"wish": "talk.game.wish", "no": "talk.game.no", "later": "talk.game.later"}[how]))
	return how


# ------------------------------------------------------------------ the compass
## takes us to one person with one game that fits what we feel like. False when nothing is left to tell
func lead(wants: Array) -> bool:
	var f: Finder = g.life.finder
	var o: Dictionary = f.offer(g.life.clock.seconds(), wants, "", (f.memory["wish"] as Array) + (f.memory["passed"] as Array))
	if o.is_empty():
		return false
	running = true
	g.busy += 1
	var host: String = _who_tells(o["id"])
	var n: Neighbour = g.company.folks[host]
	await g.hud.dark(true, 0.6)
	n.held = true
	if n.inside or n.place == "home":                  # the night is long enough for a good question
		n.jump(Cast.one(host)["day"][0][1], "stand")
	city.who.rise()
	city.who.busy = ""
	city.who.map = city.map
	city.who.at = _before(n)
	city.who._show(0.0)
	city._look_in()
	g.company.face(host)
	city.eye.jump(city.who.position)
	g.sounds.play("whoosh", -16.0, 1.2)
	await g.hud.dark(false, 0.8)
	var own: bool = Cast.one(host).get("game", "") == o["id"]
	var lines: Array = Cast.one(host)["own_game"] if own else Array(Words.pages("friend.game"))
	var text: String = (lines[randi() % lines.size()] as String).format({"game": f.catalog.games[o["id"]]["title"]})
	await g.strip.say(host, Words.pages("compass.says")[randi() % Words.pages("compass.says").size()])
	await g.strip.say(host, text)
	var how: String = await g.read({"game": o["id"], "why": o["why"], "surprise": o["surprise"]}, Cast.one(host)["name"], text)
	await g.strip.say(host, Words.t({"wish": "talk.game.wish", "no": "talk.game.no", "later": "talk.game.later"}[how]))
	g.company.part(host)
	n.held = false
	g.busy -= 1
	running = false
	g.save()
	return true


## who comes from this game, or whoever is awake
func _who_tells(game: String) -> String:
	var own: PackedStringArray = Cast.of_game(game)
	if not own.is_empty():
		return own[0]
	var awake: Array = g.company.folks.keys().filter(func(id: String) -> bool: return not g.company.folks[id].inside)
	return awake[randi() % awake.size()]


## a free place before them, from which one can talk
func _before(n: Neighbour) -> Vector2:
	for far: float in [1.15, 1.4, 1.7, 2.1, 2.5]:
		for a: float in [0.0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2, 1.7, -1.7, 2.3, -2.3, PI]:
			var p: Vector2 = n.at + Vector2(sin(n.facing + a), cos(n.facing + a)) * far
			if city.paths.is_open(p, Traveller.WIDE + 0.03):
				return p
	return NeonWorld.START
