class_name Wilds
extends Node3D
## Everything on Hearth that can be found: what lies about, what flies, what swims. Puts the pictures to the rules in DayThings and Fishing.

const FLYERS: int = 7
const FISH: int = 11

signal startled(id: String)

var world: Place
var life: Life
var things: Array[Dictionary] = []
var flyers: Array[Flyer] = []
var fish: Array[Swimmer] = []
var float_at: Vector2 = Vector2.INF
var fishing: Fishing
var catcher: Swimmer                   ## the fish that is at the float
var _acts: Array[Place.Act] = []
var _nodes: Dictionary[String, Node3D] = {}
var _next: float = 0.0
var picked: Callable                   ## called with a thing that lies on the ground


func _init(w: Place, l: Life) -> void:
	world = w
	life = l
	name = "Wilds"


## a new day: other things lie in other places
func lay_out() -> void:
	for k: String in _nodes:
		_nodes[k].queue_free()
	_nodes.clear()
	for a: Place.Act in _acts:
		world.acts.erase(a)
	_acts.clear()
	things = DayThings.list(world.paths, world.trees, life.village, life.day, life.taken)
	for t: Dictionary in things:
		_put(t)


func _put(t: Dictionary) -> void:
	var n: Node3D = Art.thing(t["id"])
	n.position = world.on_land(t["at"])
	n.rotation.y = t["turn"]
	n.scale = Vector3.ONE * (1.0 if t["id"] == "crack" else 1.25)
	add_child(n)
	_nodes[t["key"]] = n
	if t["id"] != "crack":
		_acts.append(world.add_act(t["at"], func() -> String: return Words.t("act.pick", {"name": Words.item(t["id"])}), func() -> void: picked.call(t), 0.95, 0.55))


func take(t: Dictionary) -> void:
	life.taken.append(t["key"])
	things.erase(t)
	if _nodes.has(t["key"]):
		_nodes[t["key"]].queue_free()
		_nodes.erase(t["key"])
	for a: Place.Act in _acts:
		if a.at == t["at"]:
			world.acts.erase(a)


## the crack in front of a spade
func crack_at(p: Vector2) -> Dictionary:
	for t: Dictionary in things:
		if t["id"] == "crack" and (t["at"] as Vector2).distance_to(p) < 0.95:
			return t
	return {}


## after digging: loose earth, until tomorrow
func mound(at: Vector2) -> void:
	var n: Node3D = Art.thing("mound")
	n.position = world.on_land(at)
	add_child(n)
	_nodes["mound%s" % at] = n


## the creature inside a round of the net
func netted(p: Vector2, r: float) -> Flyer:
	for f: Flyer in flyers:
		if not f.gone and Vector2(f.at.x, f.at.z).distance_to(p) < r and f.at.y < world.map.floor_at(p.x, p.y) + 2.3:
			return f
	return null


func remove(f: Flyer) -> void:
	flyers.erase(f)
	f.queue_free()


func live(dt: float) -> void:
	_next -= dt
	if _next <= 0.0:
		_next = 1.4
		_more()
	for f: Flyer in flyers.duplicate():
		if f.live(dt, world.who.at, world.who.going.length()):
			startled.emit(f.id)
		if f.gone:
			remove(f)
	for s: Swimmer in fish:
		var there: bool = s.live(dt, float_at if fishing and fishing.state == "wait" and (catcher == null or catcher == s) else Vector2.INF)
		if there and catcher == null:
			catcher = s
			s.busy = true
			fishing.curious("boot" if posmod(hash([life.village, life.day, s.at]), 100) < 6 else s.id)


## creatures of this hour come, those of another hour leave when nobody is near
func _more() -> void:
	for f: Flyer in flyers.duplicate():
		if Vector2(f.at.x, f.at.z).distance_to(world.who.at) > 13.0 and not _fits(f):
			remove(f)
	if flyers.size() < FLYERS:
		var kind: String = ["fire", "tree", "flower", "flower", "water"].pick_random()
		var id: String = DayThings.weighted(DayThings.about("air", kind, world.hour, world.sky.x, life.clock.date()), _dice())
		var same: int = flyers.filter(func(f: Flyer) -> bool: return f.id == id).size()
		if id != "" and same < 3:
			var p: Vector3 = _perch(kind)
			var far: float = Vector2(p.x, p.z).distance_to(world.who.at)
			if p != Vector3.INF and far > 4.5:
				var f: Flyer = Flyer.new(id, p)
				flyers.append(f)
				add_child(f)
	for s: Swimmer in fish.duplicate():
		if s.at.distance_to(world.who.at) > 14.0 and not DayThings.about("water", s.water, world.hour, world.sky.x, life.clock.date()).any(func(r: Dictionary) -> bool: return r["id"] == s.id):
			fish.erase(s)
			s.queue_free()
	while fish.size() < FISH:
		var kind: String = ["pond", "pond", "sea", "river", "sea"][fish.size() % 5]
		var id: String = DayThings.weighted(DayThings.about("water", kind, world.hour, world.sky.x, life.clock.date()), _dice())
		if id == "":
			kind = "pond"
			id = DayThings.weighted(DayThings.about("water", kind, world.hour, world.sky.x, life.clock.date()), _dice())
		var p: Vector2 = _water(kind)
		if p == Vector2.INF:
			break
		var s: Swimmer = Swimmer.new(world.map, id, kind, p)
		fish.append(s)
		add_child(s)


func _fits(f: Flyer) -> bool:
	var r: Dictionary = Shelf.one("items", f.id)
	return Clock.between(world.hour, r["hours"][0], r["hours"][1]) and not (r["wants"] == "dry" and world.sky.x > 0.2)


func _dice() -> RandomNumberGenerator:
	var d: RandomNumberGenerator = RandomNumberGenerator.new()
	d.randomize()
	return d


func _perch(kind: String) -> Vector3:
	if kind == "fire":
		var a: Vector2 = world.hearth() + Vector2.from_angle(randf() * TAU) * randf_range(1.5, 3.0)
		return world.on_land(a, 1.15)
	if kind == "tree":
		var t: Vector2 = world.trees.pick_random()
		return world.on_land(t, 0.95) + Vector3(0, 0, 0.30)
	for i: int in 40:
		var p: Vector2 = Vector2(randf_range(6, 42), randf_range(6, 41))
		var off: bool = world.paths.is_open(p, 0.2) and world.map.path_at(p.x, p.y) < 0.3
		if kind == "flower" and off and world.map.sand_at(p.x, p.y) < 0.2:
			return world.on_land(p, 0.75)
		if kind == "water" and off and world.map.height_at(p.x, p.y) < 0.0 and p.x > 26.0:
			return world.on_land(p, 0.95)
	return Vector3.INF


func _water(kind: String) -> Vector2:
	for i: int in 200:
		var p: Vector2 = Vector2(randf_range(1, 47), randf_range(14, 46))
		var off: float = world.map.shore_at(p.x, p.y)
		if off > 0.6 and off < 2.8 and Swimmer.name_of(p) == kind and world.map.cell(p.x, p.y) == "~" and not (kind == "pond" and p.x < 33.0 and p.y > 18.4 and p.y < 24.4):
			return p
	return Vector2.INF
