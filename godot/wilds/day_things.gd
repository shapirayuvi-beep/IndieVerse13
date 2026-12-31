class_name DayThings
## What lies about today. The same all day for the same village and day, new every morning.

## kind: how many, where
const MANY: Dictionary[String, Array] = {"branch": [9, "grass"], "stone": [6, "grass"], "mushroom": [5, "tree"], "acorn": [4, "tree"], "shell": [6, "sand"], "crack": [5, "any"]}
const FIRST_FIRE: Vector2 = Vector2(23.0, 28.2)


## [{"key", "id", "at", "turn", "holds"}]; what was taken today is left out
static func list(paths: Paths, trees: Array[Vector2], village: int, day: int, taken: PackedStringArray) -> Array[Dictionary]:
	var dice: RandomNumberGenerator = RandomNumberGenerator.new()
	dice.seed = hash([village, day, "things"])
	var out: Array[Dictionary] = []
	for id: String in MANY:
		for i: int in int(MANY[id][0]):
			var at: Vector2 = _place(paths, trees, MANY[id][1], dice, out, day == 0 and id == "branch" and i < 6)
			var one: Dictionary = {"key": "%s%d" % [id, i], "id": id, "at": at, "turn": dice.randf() * TAU, "holds": _buried(dice) if id == "crack" else ""}
			if at != Vector2.ZERO:
				out.append(one)
	return out.filter(func(o: Dictionary) -> bool: return o["key"] not in taken)


## the same for a place that says itself where things may lie: id: [how many, [parts of the map]]. off: kept free
static func strew(paths: Paths, table: Dictionary, village: int, day: int, taken: PackedStringArray, start: Vector2, off: Array[Vector2]) -> Array[Dictionary]:
	var dice: RandomNumberGenerator = RandomNumberGenerator.new()
	dice.seed = hash([village, day, "things"])
	var out: Array[Dictionary] = []
	for id: String in table:
		var parts: Array = table[id][1]
		for i: int in int(table[id][0]):
			var part: Rect2 = parts[i % parts.size()]
			for n: int in 120:
				var p: Vector2 = part.position + Vector2(dice.randf() * part.size.x, dice.randf() * part.size.y)
				if not paths.is_open(p, 0.34) or off.any(func(o: Vector2) -> bool: return o.distance_to(p) < 0.8) or out.any(func(o: Dictionary) -> bool: return (o["at"] as Vector2).distance_to(p) < 1.1) or not paths.can_reach(start, p):
					continue
				out.append({"key": "%s%d" % [id, i], "id": id, "at": p, "turn": dice.randf() * TAU, "holds": _buried(dice) if id == "crack" else ""})
				break
	return out.filter(func(o: Dictionary) -> bool: return o["key"] not in taken)


static func _place(paths: Paths, trees: Array[Vector2], where: String, dice: RandomNumberGenerator, others: Array[Dictionary], near_fire: bool) -> Vector2:
	var m: LandMap = paths.map
	for n: int in 240:
		var p: Vector2 = Vector2(dice.randf() * m.wide, dice.randf() * m.deep)
		if where == "tree":
			p = trees[dice.randi_range(0, trees.size() - 1)] + Vector2.from_angle(dice.randf() * TAU) * dice.randf_range(0.75, 1.5)
		if near_fire:
			p = FIRST_FIRE + Vector2.from_angle(dice.randf() * TAU) * dice.randf_range(3.2, 8.0)
		var sand: bool = m.sand_at(p.x, p.y) > 0.6
		if (where == "sand") != sand and where != "any":
			continue
		if m.path_at(p.x, p.y) > 0.3 or m.height_at(p.x, p.y) < -0.12 or m.normal_at(p.x, p.y).y < 0.94 or not paths.is_open(p, 0.38):
			continue
		if others.any(func(o: Dictionary) -> bool: return (o["at"] as Vector2).distance_to(p) < 1.3):
			continue
		if paths.can_reach(Vector2(22.6, 31.2), p):
			return p
	return Vector2.ZERO


static func _buried(dice: RandomNumberGenerator) -> String:
	return weighted(Shelf.rows("items").filter(func(r: Dictionary) -> bool: return r["kind"] == "ground"), dice)


## one of these rows; what is rare comes seldom
static func weighted(rows: Array, dice: RandomNumberGenerator) -> String:
	var all: float = 0.0
	for r: Dictionary in rows:
		all += pow(0.5, float(r["rare"]))
	var n: float = dice.randf() * all
	for r: Dictionary in rows:
		n -= pow(0.5, float(r["rare"]))
		if n <= 0.0:
			return r["id"]
	return "" if rows.is_empty() else rows[-1]["id"]


## which creatures are about: water or air, at a place, an hour, in this weather, on this date
static func about(kind: String, home: String, hour: float, rain: float, date: String) -> Array:
	return Shelf.rows("items").filter(func(r: Dictionary) -> bool:
		if r["kind"] != kind or not (home in r["where"] if kind == "water" else home == r["home"]):
			return false
		if r.has("days") and date not in r["days"]:
			return false
		return Clock.between(hour, r["hours"][0], r["hours"][1]) and (r["wants"] == "any" or (r["wants"] == "rain") == (rain > 0.2)))


## what falls out of a tree when it is shaken for the first time today
static func shaken(village: int, day: int, tree: int) -> String:
	var n: int = posmod(hash([village, day, tree, "shake"]), 100)
	return "apple" if n < 30 else ("acorn" if n < 45 else ("branch" if n < 60 else ("feather" if n < 67 else ("acorn_beetle" if n < 77 else ""))))
