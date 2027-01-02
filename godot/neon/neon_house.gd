class_name NeonHouse
extends Node3D
## The house behind the house: library, workshop, gallery, a room of our own and the garden on the roof, with everything we put into them.
## What stands where is kept in life.me["things"]; the rules for it are here, the page for it is furnish_page.gd

const MOST: int = 80                    ## pieces altogether
const STEP: float = 0.125               ## they stand on a fine grid
const LAMPS: int = 7                    ## so many shine on what is round them, the nearest first
const DYES: Array[Color] = [Color("efe0c8"), Color("f08aa8"), Color("d8694a"), Color("e8ae4e"), Color("7fae6a"), Color("3f9a9c"), Color("5a74c8"), Color("9a6ed0")]
const TUNES: PackedStringArray = ["neon", "neon_day", "neon_evening", "day", "evening", "night", "quiet", ""]
const INKS: Dictionary[String, String] = {"p": "ff3fb4", "c": "35e8ff", "a": "ffb04a", "v": "9a5cff", "l": "7dffb2", "r": "ff4a55", "w": "fff1d8"}
const LONGEST: int = 12                 ## letters of our own sign
const BEDS: PackedStringArray = ["bed_tulips", "bed_berries", "bed_glowcaps", "bed_sunflowers", "bed_ferns", "bed_pixelroses"]
const GROUND: Dictionary[String, Rect2] = {"home": Rect2(9.1, -20.3, 5.45, 5.7), "rooms": Rect2(9.9, -10.2, 4.86, 23.6), "garden": Rect2(9.95, -10.1, 4.75, 14.6)}
## where one must always be able to get to
const WAYS: Dictionary[String, Array] = {
	"home": [NeonMap.DOOR_IN, NeonMap.STAIRS, NeonMap.BACK_DOOR, Vector2(9.98, -18.4), Vector2(11.9, -19.05), Vector2(13.0, -18.95), Vector2(10.75, -15.55)],
	"rooms": [NeonMap.BACK_DOOR_IN, NeonMap.ROOF_STAIRS, Vector2(13.6, -7.25), Vector2(13.6, -3.0), Vector2(12.95, -3.2), Vector2(13.75, 2.9), Vector2(13.75, 6.3), Vector2(11.0, 13.0)],
	"garden": [NeonMap.ROOF_DOOR, Vector2(13.45, -9.0), Vector2(13.45, -6.0), Vector2(13.55, -4.15), Vector2(11.1, -7.2), Vector2(13.6, 2.2)],
}

static var _rows: Dictionary = {}       ## the catalogue, in its order
static var _begins: Array = []

var city: NeonWorld
var g: Game
var tune: String = ""                   ## the record that lies on, "quiet", or "" for the music of the hour
var _rooms: Array[MeshInstance3D] = []
var _garden: Array[MeshInstance3D] = []
var _rain: MultiMeshInstance3D
var _snow: MultiMeshInstance3D
var _nodes: Array[Node3D] = []          ## for every thing its node, in the same order
var _walls: Dictionary[String, Array] = {"down": [], "up": []}       ## what our things added to the two maps
var _acts: Array[Place.Act] = []
var _lights: Array[OmniLight3D] = []
var _look: int = -2
var _t: float = 0.0
var _pictures: Array[MeshInstance3D] = []
var _hung: Array = []                   ## the games in the gallery
var _finds: Node3D
var _shown: int = -1
var _beds: Array[Node3D] = []
var _sign: NeonSign
var _board: NeonSign
var _book: int = 0
var _atlas: SubViewport


func _init(w: NeonWorld) -> void:
	city = w
	name = "House"


func _ready() -> void:
	var all: Node3D = NeonPaint.thing("neon_rooms")
	add_child(all)
	for m: MeshInstance3D in Art.meshes(all):
		(_garden if m.name.begins_with("roof") else _rooms).append(m)
	_drops()
	_stock()
	_finds = Node3D.new()
	add_child(_finds)
	for i: int in 5:
		var q: QuadMesh = QuadMesh.new()
		q.size = Vector2(0.9, 0.66)
		var m: MeshInstance3D = MeshInstance3D.new()
		m.mesh = q
		var s: ShaderMaterial = ShaderMaterial.new()
		s.shader = load("res://neon/shaders/game.gdshader")
		m.material_override = s
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = Vector3(14.752, 2.34, picture_at(i).y)
		m.rotation.y = -PI * 0.5
		add_child(m)
		_pictures.append(m)


## what Astra has standing at the stall today
func _stock() -> void:
	for q: Array in [["armchair", 5.22, 0.0, -20.02, 1, 2], ["lantern", 6.2, 1.01, -20.38, 0, 3], ["cactus", 6.55, 1.01, -20.36, 0, 2], ["mushroomlamp", 7.8, 1.01, -20.4, 0, 1], ["radio", 8.22, 1.01, -20.3, 0, 5],
			["lavalamp", 6.45, 0.53, -21.86, 0, 7], ["fern", 7.3, 0.53, -21.84, 0, 4], ["heartsign", 6.6, 1.13, -21.86, 0, 1], ["gramophone", 7.95, 1.13, -21.84, 0, 3], ["globe", 6.5, 1.73, -21.86, 0, 6], ["lantern", 7.5, 1.73, -21.86, 0, 1]]:
		var n: Node3D = NeonPaint.piece(q[0], DYES[q[5]])
		n.position = Vector3(q[1], q[2], q[3])
		n.rotation.y = 0.35 if q[0] == "armchair" else 0.0
		if q[0] in ["fern", "globe", "gramophone"]:
			n.scale = Vector3.ONE * 0.62
		city.street.add_child(n)
		city.street.hide_too(n)


# ------------------------------------------------------------------ the catalogue
static func catalogue() -> Dictionary:
	if _rows.is_empty():
		var f: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/neon/furniture.json"))
		for r: Dictionary in f["rows"]:
			_rows[r["id"]] = r
		_begins = f["begins"]
	return _rows


static func begins() -> Array:
	catalogue()
	return _begins.duplicate(true)


static func wide(t: Dictionary) -> Vector2:
	var s: Array = catalogue()[t["id"]]["size"]
	return Vector2(s[0], s[1]) if int(t["turn"]) % 2 == 0 else Vector2(s[1], s[0])


## the ground a thing stands on
static func foot(t: Dictionary) -> Rect2:
	var s: Vector2 = wide(t)
	return Rect2(Vector2(t["x"], t["z"]) - s * 0.5, s)


static func flat(t: Dictionary) -> bool:
	return catalogue()[t["id"]].get("flat", false)


static func small(t: Dictionary) -> bool:
	return catalogue()[t["id"]].get("small", false)


## home, rooms or garden
static func part(t: Dictionary) -> String:
	return "garden" if int(t["up"]) == 1 else ("home" if float(t["z"]) < -11.0 else "rooms")


func things() -> Array:
	return g.life.me["things"] if g else []


## on which table a small thing stands, or {}
static func under(t: Dictionary, all: Array) -> Dictionary:
	if small(t):
		for o: Dictionary in all:
			if not is_same(o, t) and catalogue()[o["id"]].has("top") and part(o) == part(t) and foot(o).grow(0.06).encloses(foot(t)):
				return o
	return {}


static func height(t: Dictionary, all: Array) -> float:
	var o: Dictionary = under(t, all)
	return (NeonMap.FLOOR_ROOF if int(t["up"]) == 1 else NeonMap.FLOOR) + (float(catalogue()[o["id"]]["top"]) if not o.is_empty() else 0.0)


func _map(t: Dictionary) -> NeonMap:
	return city.loft if int(t["up"]) == 1 else city.map


## what stood there before our things did
func _fixed(up: bool) -> Array[Rect2]:
	var mine: Array = _walls["up" if up else "down"].duplicate()
	var out: Array[Rect2] = []
	for w: Rect2 in (city.loft if up else city.map).walls:
		if w in mine:
			mine.erase(w)
		else:
			out.append(w)
	return out


## why a thing cannot stand where it is: "", or wall, thing, door, you. all: what else stands there
func why_not(t: Dictionary, all: Array) -> String:
	var r: Rect2 = foot(t)
	var p: String = part(t)
	if not GROUND[p].grow(0.01).encloses(r):
		return "wall"
	var up: bool = int(t["up"]) == 1
	var fixed: Array[Rect2] = _fixed(up)
	if flat(t):
		return "wall" if fixed.any(func(w: Rect2) -> bool: return minf(w.size.x, w.size.y) < 0.3 and w.intersects(r)) else ""
	var table: Dictionary = under(t, all)
	for o: Dictionary in all:
		if is_same(o, t) or is_same(o, table) or flat(o) or part(o) != p or not foot(o).grow(-0.02).intersects(r):
			continue
		if is_same(under(o, all + [t]), t):         # it stands on this very table
			continue
		return "thing"
	if not table.is_empty():
		return ""
	if fixed.any(func(w: Rect2) -> bool: return w.grow(-0.03).intersects(r)):
		return "wall"
	for s: Vector3 in (city.loft if up else city.map).stops:
		if Vector2(s.x, s.y).distance_to(Vector2(clampf(s.x, r.position.x, r.end.x), clampf(s.y, r.position.y, r.end.y))) < s.z:
			return "wall"
	for w: Vector2 in WAYS[p].slice(0, 3 if p == "home" else (2 if p == "rooms" else 1)):
		if r.grow(0.42).has_point(w):
			return "door"
	if city.who.map == (city.loft if up else city.map) and r.grow(Traveller.WIDE).has_point(city.who.stands()):
		return "you"
	return ""


## can one still get everywhere in this part of the house, with these things in it?
func ways_open(p: String, all: Array) -> bool:
	var up: bool = p == "garden"
	var box: Rect2 = GROUND[p]
	var walls: Array[Rect2] = []
	for w: Rect2 in _fixed(up):
		if w.intersects(box):
			walls.append(w.grow(Traveller.WIDE - 0.02))
	for t: Dictionary in all:
		if part(t) == p and not flat(t) and under(t, all).is_empty():
			walls.append(foot(t).grow(Traveller.WIDE - 0.02))
	var stops: Array[Vector3] = (city.loft if up else city.map).stops.filter(func(s: Vector3) -> bool: return box.grow(1.0).has_point(Vector2(s.x, s.y)))
	var one: float = 0.2
	var n: Vector2i = Vector2i((box.size / one).floor())
	var open: PackedByteArray = []
	open.resize(n.x * n.y)
	for k: int in n.y:
		for i: int in n.x:
			var q: Vector2 = box.position + Vector2(i + 0.5, k + 0.5) * one
			open[k * n.x + i] = int(box.grow(-Traveller.WIDE + 0.06).has_point(q) and not walls.any(func(w: Rect2) -> bool: return w.has_point(q)) and not stops.any(func(s: Vector3) -> bool: return Vector2(s.x - q.x, s.y - q.y).length() < s.z + Traveller.WIDE - 0.02))
	var near: Callable = func(w: Vector2) -> int:
		var best: int = -1
		var far: float = 0.5
		for k: int in range(maxi(0, int((w.y - box.position.y) / one) - 3), mini(n.y, int((w.y - box.position.y) / one) + 4)):
			for i: int in range(maxi(0, int((w.x - box.position.x) / one) - 3), mini(n.x, int((w.x - box.position.x) / one) + 4)):
				var d: float = (box.position + Vector2(i + 0.5, k + 0.5) * one).distance_to(w)
				if open[k * n.x + i] == 1 and d < far:
					far = d
					best = k * n.x + i
		return best
	var start: int = near.call(WAYS[p][0])
	if start < 0:
		return false
	var todo: PackedInt32Array = [start]
	var seen: Dictionary[int, bool] = {start: true}
	while not todo.is_empty():
		var c: int = todo[-1]
		todo.remove_at(todo.size() - 1)
		for d: int in [-1, 1, -n.x, n.x]:
			var o: int = c + d
			if o < 0 or o >= open.size() or open[o] == 0 or seen.has(o) or (absi(d) == 1 and o / n.x != c / n.x):
				continue
			seen[o] = true
			todo.append(o)
	return WAYS[p].all(func(w: Vector2) -> bool: return seen.has(near.call(w)))


## puts a new piece where there is room: in our own room first, then in the others. False when there is none
func send(id: String, dye: int) -> bool:
	if things().size() >= MOST:
		return false
	for room: int in [3, 0, 1, 2]:
		var from: float = -10.3 + NeonMap.ROOM_LONG * room
		for a: int in 17:
			for b: int in 21:
				var t: Dictionary = {"id": id, "x": 14.5 - a * 0.25, "z": from + 0.5 + b * 0.25, "turn": 3, "dye": dye, "up": 0, "on": true}
				if why_not(t, things()) == "" and (flat(t) or ways_open("rooms", things() + [t])):
					things().append(t)
					build()
					return true
	return false


# ------------------------------------------------------------------ putting it up
func build() -> void:
	for n: Node3D in _nodes:
		n.queue_free()
	_nodes.clear()
	_lights.clear()
	for k: String in _walls:
		var m: NeonMap = city.loft if k == "up" else city.map
		for w: Rect2 in _walls[k]:
			m.walls.erase(w)
		_walls[k] = []
	for a: Place.Act in _acts:
		city.acts.erase(a)
		city._above.erase(a)
	_acts.clear()
	var all: Array = things()
	for i: int in all.size():
		var t: Dictionary = all[i]
		var n: Node3D = make(t)
		n.position = Vector3(t["x"], height(t, all) + (0.004 * (i % 9) if flat(t) else 0.0), t["z"])
		add_child(n)
		_nodes.append(n)
		if not flat(t) and under(t, all).is_empty():
			_walls["up" if int(t["up"]) == 1 else "down"].append(foot(t))
			_map(t).walls.append(foot(t))
		_add(t, n)
	_look = -2


## the thing itself, with its light when it has one
func make(t: Dictionary) -> Node3D:
	var row: Dictionary = catalogue()[t["id"]]
	var c: Color = DYES[int(t["dye"]) % DYES.size()]
	var n: Node3D = NeonPaint.piece(t["id"], c, t["on"])
	n.rotation.y = int(t["turn"]) * PI * 0.5
	if row["does"] == "lamp" and t["on"]:
		var l: OmniLight3D = OmniLight3D.new()
		l.light_color = c.lerp(Color(1.0, 0.82, 0.6), 0.35)
		l.omni_range = 3.4
		l.light_energy = 0.0
		l.light_specular = 0.3
		l.position = Vector3(0.0, float(row["high"]) + 0.1, 0.25)
		n.add_child(l)
		_lights.append(l)
	return n


func _add(t: Dictionary, n: Node3D) -> void:
	var row: Dictionary = catalogue()[t["id"]]
	var s: Vector2 = wide(t)
	var at: Vector2 = Vector2(t["x"], t["z"])
	var all: Array = things()
	if flat(t) and all.any(func(o: Dictionary) -> bool: return not flat(o) and part(o) == part(t) and foot(o).grow(0.25).has_point(at)):
		return                                  # something stands in its middle
	var a: Place.Act = city.add_act(at, func() -> String: return row["act"] if city.who.busy != "sit" else "", _do.bind(t, n), 0.7 if flat(t) else maxf(s.x, s.y) * 0.5 + 0.62, height(t, all) - _map(t).floor_at(at.x, at.y) + clampf(float(row.get("high", row.get("top", 0.9))), 0.5, 1.4) + 0.25)
	_acts.append(a)
	if int(t["up"]) == 1:
		city._above.append(a)


func _do(t: Dictionary, n: Node3D) -> void:
	var row: Dictionary = catalogue()[t["id"]]
	var says: Array = row["says"]
	var at: Vector2 = Vector2(t["x"], t["z"])
	var to: Vector2 = at - city.who.at
	if row["does"] == "sit":
		var looks: float = int(t["turn"]) * PI * 0.5
		g.sit(at + Vector2(sin(looks), cos(looks)) * float(row.get("front", 0.0)), looks if not flat(t) else -PI * 0.5, row["seat"], _beside(t))
		g.hud.tell(says.pick_random(), "", 4.0)
		return
	city.who.act("idle", atan2(to.x, to.y))
	match row["does"]:
		"lamp":
			t["on"] = not t["on"]
			g.sounds.play("pop", -12.0, 1.3 if t["on"] else 0.9)
			build()
			g.save()
		"tell":
			_nod(n)
			g.sounds.play("rustle", -18.0, 1.2)
			g.hud.tell(says.pick_random(), "", 4.5)
		"spin":
			create_tween().tween_property(n, "rotation:y", n.rotation.y + TAU * 3.0, 2.6).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
			g.sounds.play("whoosh", -20.0, 1.5)
			g.hud.tell(says.pick_random(), "", 4.5)
		"gum":
			_nod(n)
			city.shops.g = g
			city.shops._stir()
		"game":
			await _show_game(says[0])
		"music":
			_nod(n)
			_record()
		"piano":
			g.hud.tell(says.pick_random(), "", 4.5)
			_play()


func _nod(n: Node3D) -> void:
	var w: Tween = create_tween()
	w.tween_property(n, "scale", Vector3(1.03, 0.95, 1.03), 0.09)
	w.tween_property(n, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


## where one gets up to: before it, else at a side
func _beside(t: Dictionary) -> Vector2:
	var s: Vector2 = wide(t) * 0.5
	var m: NeonMap = _map(t)
	if flat(t):
		return Vector2.INF
	for i: int in [0, 1, 3, 2]:
		var d: Vector2 = Vector2(0.0, 1.0).rotated(-(int(t["turn"]) + i) * PI * 0.5)
		for along: float in [0.0, 0.3, -0.3]:
			var p: Vector2 = Vector2(t["x"], t["z"]) + Vector2(d.x * (s.x + 0.34), d.y * (s.y + 0.34)) + d.orthogonal() * along
			if m.ground(p, Traveller.WIDE) and not m.walls.any(func(w: Rect2) -> bool: return w.grow(Traveller.WIDE).has_point(p)) and not m.stops.any(func(q: Vector3) -> bool: return Vector2(q.x, q.y).distance_to(p) < q.z + Traveller.WIDE):
				return p
	return city.who.at


## the next game that we do not know yet: from a book, a screen, a picture
func _show_game(from: String) -> void:
	var f: Finder = g.life.finder
	var ids: Array = Array(f.rank([], "", [], 0.0)).filter(func(id: String) -> bool: return id in f._allowed([]) and id not in f.memory["passed"] and id not in f.memory["wish"])
	if ids.is_empty():
		await g.tell_of("machine.dark")
		return
	_book += 1
	await show_one(ids[_book % ids.size()], from, Words.pages("book")[_book % Words.pages("book").size()])


func show_one(id: String, from: String, words: String) -> void:
	g.sounds.play("paper", -10.0, 1.1)
	var o: Dictionary = g.life.finder.offer_this(id, g.life.clock.seconds())
	await g.read({"game": id, "why": o.get("why", g.life.finder.why(id)), "surprise": false}, from, words)
	hang()
	g.save()


func _record() -> void:
	tune = TUNES[(TUNES.find(tune) + 1) % TUNES.size()]
	g.life.me["tune"] = tune
	g.sounds.play("pop", -12.0, 0.8)
	g.sounds.hush(0.6)
	g.sounds._pause = 0.4
	g.hud.tell(Words.pages("records")[TUNES.find(tune)], "", 4.5)
	g.save()


func _play() -> void:
	var notes: Array = [[0, 4, 7, 12, 7, 4], [0, 3, 7, 10, 12, 7], [0, 5, 9, 12, 9, 5]].pick_random()
	for i: int in notes.size():
		g.sounds.play("hum_kalimba", -10.0, pow(2.0, (notes[i] - 3) / 12.0))
		await get_tree().create_timer(0.2).timeout


# ------------------------------------------------------------------ what is built in
static func picture_at(i: int) -> Vector2:
	return Vector2(13.72, 1.6 + 0.72 + i * 1.12)


static func bed_at(i: int) -> Vector2:
	return Vector2(13.5, -9.2 + i * 1.15)


func acts(game: Game) -> void:
	g = game
	var me: Dictionary = g.life.me
	if not me.has("things"):
		me["things"] = begins()
	for t: Dictionary in me["things"]:
		t["turn"] = int(t["turn"])
		t["dye"] = int(t["dye"])
		t["up"] = int(t["up"])
	me["things"] = (me["things"] as Array).filter(func(t: Dictionary) -> bool: return catalogue().has(t["id"]))
	if not me.has("sign"):
		me["sign"] = {"words": "HOME", "ink": "a"}
	if not me.has("beds"):
		me["beds"] = ["bed_tulips", "bed_glowcaps", "bed_berries", "bed_sunflowers"]
	tune = me.get("tune", "")
	city._way(NeonMap.BACK_DOOR, "act.rooms", city.go_to.bind(NeonMap.BACK_DOOR_IN, 0.0, false, g), 0.8)
	city._way(NeonMap.BACK_DOOR_IN, "act.back", city.go_to.bind(NeonMap.BACK_DOOR, -PI * 0.5, false, g), 0.7)
	city._way(NeonMap.ROOF_STAIRS, "act.roof", city.go_to.bind(NeonMap.ROOF_DOOR, -PI * 0.5, true, g), 0.7)
	_over(city._way(NeonMap.ROOF_DOOR, "act.down", city.go_to.bind(NeonMap.ROOF_STAIRS, -PI * 0.5, false, g), 0.7, 1.6))
	city._way(Vector2(14.3, -7.25), "act.nook", func() -> void:
		g.sit(Vector2(14.35, -7.25), -PI * 0.5, 0.42, Vector2(13.6, -7.25))
		g.hud.tell(Words.pages("nook").slice(0)[randi() % Words.pages("nook").size()], "", 4.5), 0.95)
	for z: float in [-8.85, -5.35]:
		city._way(Vector2(14.05, z), "act.book", func() -> void:
			city.who.act("idle", PI * 0.5)
			await _show_game(Words.t("book.from")), 0.75)
	city._way(Vector2(13.6, -3.1), "act.bench_work", arrange, 0.75)
	city._way(Vector2(12.95, -3.25), "act.sign", _letters, 0.6)
	for i: int in 5:
		city.add_act(picture_at(i), func() -> String: return Words.t("act.picture") if i < _hung.size() and city.who.busy != "sit" else "", func() -> void:
			city.who.act("idle", PI * 0.5)
			await show_one(_hung[i], Words.t("picture.from"), Words.pages("picture")[i % Words.pages("picture").size()]), 0.55, 1.9)
	for i: int in 4:
		_over(city._way(bed_at(i), "act.bed_garden", _sow.bind(i), 0.58, 1.0))
		_beds.append(null)
		_plant(i)
	_over(city._way(Vector2(13.55, -4.15), "act.telescope", _stars, 0.6, 1.5))
	_over(city._way(Vector2(11.1, -7.2), "act.pond", func() -> void:
		city.who.act("idle", PI)
		g.sounds.play("plop", -12.0, 1.2)
		g.hud.tell(Words.pages("pond")[randi() % Words.pages("pond").size()], "", 4.5), 0.6, 0.8))
	_over(city._way(Vector2(13.6, 2.2), "act.glasshouse", func() -> void:
		city.who.act("idle", PI * 0.5)
		g.hud.tell(Words.pages("glasshouse")[randi() % Words.pages("glasshouse").size()], "", 4.5), 0.75, 1.3))
	for x: float in [6.15, 8.05]:
		city._way(Vector2(x, -19.62), "act.stall", func() -> void:
			city.who.act("idle", PI)
			await g.page(FurnishPage.new(g.life, g.sounds, self, true))
			g.save(), 0.6)
	build()
	hang()
	_write()


func _over(a: Place.Act) -> void:
	city._above.append(a)


## the pictures: what we wished for last, and then what the machines show today
func hang() -> void:
	var wish: Array = (g.life.finder.memory["wish"] as Array).duplicate()
	wish.reverse()
	_hung = wish.slice(0, 5)
	for id: String in Array(g.life.finder.rank([], "", [], 0.0)):
		if _hung.size() < 5 and id not in _hung and id in g.life.finder._allowed([]) and id not in g.life.finder.memory["passed"]:
			_hung.append(id)
	for i: int in 5:
		_pictures[i].visible = i < _hung.size()
		if i < _hung.size():
			(_pictures[i].material_override as ShaderMaterial).set_shader_parameter("cover", load("res://art/covers/%s.png" % _hung[i]))


## everything we ever found stands on the long shelf, in two rows
func _lay_out() -> void:
	_shown = g.life.finds.size()
	for c: Node in _finds.get_children():
		c.queue_free()
	var i: int = 0
	for id: String in g.life.finds:
		if i >= 30:
			break
		var n: Node3D = city.thing(id)
		var box: AABB = AABB()
		for m: MeshInstance3D in Art.meshes(n):
			box = box.merge(m.transform * m.get_aabb()) if box.size != Vector3.ZERO else m.transform * m.get_aabb()
		var k: float = 0.22 / maxf(0.02, maxf(box.size.x, maxf(box.size.y, box.size.z)))
		n.scale = Vector3.ONE * k
		n.rotation.y = -PI * 0.5
		var front: bool = i % 2 == 0
		n.position = Vector3(14.4 if front else 14.69, (0.94 if front else 1.205) - box.position.y * k, 1.6 + 0.62 + (i / 2) * 0.33 + (0.0 if front else 0.16))
		_finds.add_child(n)
		i += 1


func _plant(i: int) -> void:
	if _beds[i]:
		_beds[i].queue_free()
	var n: Node3D = NeonPaint.piece(g.life.me["beds"][i], Color.WHITE)
	n.position = Vector3(14.27, NeonMap.FLOOR_ROOF + 0.43, bed_at(i).y)
	n.rotation.y = -PI * 0.5
	n.visible = _look == 6
	add_child(n)
	_beds[i] = n


## whatever we would like to have there grows at once
func _sow(i: int) -> void:
	city.who.act("idle", PI * 0.5)
	var now: int = (BEDS.find(g.life.me["beds"][i]) + 1) % BEDS.size()
	g.life.me["beds"][i] = BEDS[now]
	_plant(i)
	_beds[i].scale = Vector3(1.0, 0.02, 1.0)
	create_tween().tween_property(_beds[i], "scale", Vector3.ONE, 1.1).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	g.sounds.play("rustle", -12.0, 1.3)
	g.hud.tell(Words.pages("beds")[now], "", 4.0)
	g.save()


func _stars() -> void:
	g.busy += 1
	city.who.act("idle", PI * 0.5)
	city.shot = [Vector3(15.6, 6.4, -4.15), Vector3(40.0, 11.5, -16.0)]
	city._look_in()
	city.eye.jump(city.who.position)
	await g.tell_of("telescope")
	await g.page(SkyPage.new(g.life, g.sounds))
	city.shot = []
	city._look_in()
	city.eye.jump(city.who.position)
	city.who.busy = ""
	g.busy -= 1


# ------------------------------------------------------------------ our own sign
func _letters() -> void:
	city.who.act("idle", PI)
	var was: Dictionary = (g.life.me["sign"] as Dictionary).duplicate()
	var page: SignPage = SignPage.new(g.life, g.sounds)
	page.changed.connect(_write)
	if await g.page(page) != true:
		g.life.me["sign"] = was
	_write()
	g.save()


## hangs it over the door of the house, and on the board in the workshop
func _write() -> void:
	for s: NeonSign in [_sign, _board]:
		if s:
			s.queue_free()
	_sign = null
	_board = null
	var words: String = g.life.me["sign"]["words"]
	if words.strip_edges() == "":
		return
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://neon/signs.json"))
	var one: Dictionary = {"words": words, "ink": g.life.me["sign"]["ink"], "at": [8.3, 3.62, -15.7], "high": 0.5, "looks": -90, "glow": 1.15}
	_sign = NeonSign.hang(all, one)
	_sign.scale = Vector3.ONE * minf(1.0, 2.9 / (_sign.mesh as QuadMesh).size.x)
	city.street.add_child(_sign)
	city.street.hide_too(_sign)
	one["at"] = [12.9, 1.85, -4.13]
	one["looks"] = 0
	_board = NeonSign.hang(all, one)
	_board.scale = Vector3.ONE * minf(0.8, 1.2 / (_board.mesh as QuadMesh).size.x)
	_board.visible = _look == 5
	add_child(_board)


# ------------------------------------------------------------------ every moment
func arrange() -> void:
	if not city.indoors():
		g.hud.tell(Words.t("furnish.outside"), "", 4.0)
		return
	if city.upstairs() and city.who.at.y < -11.0:
		g.hud.tell(Words.t("furnish.loft"), "", 4.0)
		return
	city.who.act("idle", city.who.facing)
	city.who.busy = ""
	var was: int = city.eye.turn
	city.eye.turn = 0
	create_tween().tween_property(city.eye, "v_offset", -0.45, 0.35).set_trans(Tween.TRANS_SINE)      # the page lies below: everything a little higher
	await g.page(FurnishPage.new(g.life, g.sounds, self))
	create_tween().tween_property(city.eye, "v_offset", 0.0, 0.35).set_trans(Tween.TRANS_SINE)
	city.eye.turn = was
	city.pointer = Vector2.INF
	g.save()


## look: as in NeonWorld._look_in
func show_part(look: int) -> void:
	if look == _look:
		return
	_look = look
	for m: MeshInstance3D in _rooms:
		m.visible = look == 5
	for m: MeshInstance3D in _garden:
		m.visible = look == 6
	for m: MeshInstance3D in _pictures:
		m.visible = look == 5 and _pictures.find(m) < maxi(_hung.size(), 0)
	_finds.visible = look == 5
	if _board:
		_board.visible = look == 5
	for n: Node3D in _beds:
		if n:
			n.visible = look == 6
	var now: String = "garden" if look == 6 else ("rooms" if look == 5 else "home")
	var all: Array = things()
	for i: int in _nodes.size():
		_nodes[i].visible = part(all[i]) == now


func live(dt: float) -> void:
	_t += dt
	if g and g.life and _shown != g.life.finds.size():
		_lay_out()
	if not visible or _lights.is_empty():
		return
	var at: Vector3 = city.who.position if city.pointer == Vector2.INF else Vector3(city.pointer.x, city.who.position.y, city.pointer.y)
	var near: Array[OmniLight3D] = _lights.filter(func(l: OmniLight3D) -> bool: return l.is_visible_in_tree())
	near.sort_custom(func(a: OmniLight3D, b: OmniLight3D) -> bool: return a.global_position.distance_squared_to(at) < b.global_position.distance_squared_to(at))
	for i: int in near.size():
		near[i].light_energy = move_toward(near[i].light_energy, 1.25 if i < LAMPS else 0.0, dt * 4.0 if dt > 0.0 else 9.0)


func rain(much: float, snow: float) -> void:
	_rain.visible = much > 0.02
	_snow.visible = snow > 0.02


func _drops() -> void:
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = QuadMesh.new()
	mm.instance_count = 620
	var r: RandomNumberGenerator = RandomNumberGenerator.new()
	r.seed = 6
	for i: int in mm.instance_count:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(r.randf_range(9.0, 21.0), 0.0, r.randf_range(-14.0, 8.0))))
	mm.custom_aabb = AABB(Vector3(8, 2, -15), Vector3(14, 12, 24))
	_rain = MultiMeshInstance3D.new()
	_rain.multimesh = mm
	_rain.material_override = NeonPaint.paint("rain", "roof", {"ground": NeonMap.FLOOR_ROOF})
	_rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_rain.visible = false
	add_child(_rain)
	_snow = Street.snow(Rect2(9.0, -14.0, 12.0, 22.0), 420, NeonMap.FLOOR_ROOF)
	_snow.visible = false
	add_child(_snow)


# ------------------------------------------------------------------ pictures of all pieces, taken once when the page is first opened
const CELL: int = 128
const ROW: int = 8


func picture(id: String) -> Texture2D:
	if _atlas == null:
		_take()
	var a: AtlasTexture = AtlasTexture.new()
	a.atlas = _atlas.get_texture()
	var i: int = catalogue().keys().find(id)
	a.region = Rect2(Vector2(i % ROW, i / ROW) * CELL, Vector2.ONE * CELL)
	return a


func _take() -> void:
	var ids: Array = catalogue().keys()
	var lines: int = ceili(ids.size() / float(ROW))
	_atlas = SubViewport.new()
	_atlas.size = Vector2i(ROW, lines) * CELL
	_atlas.own_world_3d = true
	_atlas.transparent_bg = true
	_atlas.msaa_3d = Viewport.MSAA_4X
	_atlas.render_target_update_mode = SubViewport.UPDATE_ONCE
	var eye: Camera3D = Camera3D.new()
	eye.projection = Camera3D.PROJECTION_ORTHOGONAL
	eye.size = lines
	eye.near = 0.1
	eye.far = 60.0
	_atlas.add_child(eye)
	var tilt: Basis = Basis(Vector3.RIGHT, 0.42) * Basis(Vector3.UP, -0.55)
	eye.position = Vector3(0.0, 0.0, 20.0)
	for i: int in ids.size():
		var n: Node3D = NeonPaint.piece(ids[i], DYES[[1, 2, 3, 4, 5, 6, 7, 0][i % 8]])
		var box: AABB = AABB()
		for m: MeshInstance3D in n.get_children():
			var b: AABB = Transform3D(tilt) * m.get_aabb()
			box = b if box.size == Vector3.ZERO else box.merge(b)
		var k: float = 0.88 / maxf(box.size.x, box.size.y)
		n.transform = Transform3D(tilt.scaled(Vector3.ONE * k), Vector3(i % ROW - ROW * 0.5 + 0.5, lines * 0.5 - 0.5 - i / ROW, 0.0) - box.get_center() * k)
		_atlas.add_child(n)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.rotation = Vector3(-0.8, 0.6, 0.0)
	sun.light_energy = 1.5
	_atlas.add_child(sun)
	var e: WorldEnvironment = WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.background_mode = Environment.BG_COLOR
	e.environment.background_color = Color(0, 0, 0, 0)
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.environment.ambient_light_color = Color(0.75, 0.78, 1.0)
	e.environment.ambient_light_energy = 0.75
	_atlas.add_child(e)
	add_child(_atlas)
