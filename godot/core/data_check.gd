class_name DataCheck
## Reads all data and says what does not fit together. An empty list is what we want. Runs with every test (tests/run.gd).

const ROLES: PackedStringArray = ["resident", "host", "rival", "passenger", "pilot", "speaker"]
const EMPTY_IS_FINE: PackedStringArray = ["place", "city", "who", "genre", "district", "tag"]
static var wrong: PackedStringArray = []


static func run() -> PackedStringArray:
	wrong = []
	for shelf: String in Shelf.FILES:
		_shelf(shelf)
	_games()
	_world()
	_people()
	_doing()
	_shop()
	return wrong


static func _need(ok: bool, what: String) -> void:
	if not ok:
		wrong.append(what)


## a word that points to a row of another shelf. Nothing at all is allowed where the old game had nothing
static func _points(shelf: String, id: Variant, from: String) -> void:
	_need(id == null or Shelf.has(shelf, id), "%s speaks of %s, which is not in %s" % [from, id, shelf])


static func _shelf(shelf: String) -> void:
	var rows: Array = Shelf.rows(shelf)
	_need(not rows.is_empty(), "%s is empty" % shelf)
	var seen: Dictionary = {}
	for row: Dictionary in rows:
		_need(not seen.has(row["id"]), "%s has two of %s" % [shelf, row["id"]])
		seen[row["id"]] = true
		_texts(row, "%s/%s" % [shelf, row["id"]], shelf == "words")


static func _texts(v: Variant, at: String, code: bool, key: String = "") -> void:
	if v is String:
		var s: String = v
		_need(not s.strip_edges().is_empty() or key in EMPTY_IS_FINE, "%s: an empty text (%s)" % [at, key])
		if not code:
			_need(s == s.strip_edges(), "%s: blanks at the end of '%s'" % [at, s])
			_need(not s.replace("{game}", "").contains("{") or at.begins_with("activities/"), "%s: a hole nobody fills in '%s'" % [at, s])
	elif v is Array:
		for x: Variant in v:
			_texts(x, at, code, key)
	elif v is Dictionary:
		for k: String in v:
			_texts(v[k], at, code, k)


static func _games() -> void:
	var f: Dictionary = Shelf.file("games")
	for g: Dictionary in f["rows"]:
		var at: String = "game " + g["id"]
		_points("genres", g["genre"], at)
		_need((g["title"] as String).length() <= 32 and (g["line"] as String).length() <= 180, at + ": too long for a card")
		_need(not (g["feels"] as Array).is_empty() and not (g["company"] as Array).is_empty() and (g["length"] as Array).size() == 1, at + ": feelings, company or length missing")
		for t: String in (g["feels"] as Array) + (g["company"] as Array) + (g["length"] as Array):
			_need((f["says"] as Dictionary).has(t), "%s: nobody knows how to say '%s'" % [at, t])
		_need(Shelf.has("letters", "letter-" + (g["id"] as String)), at + " has no letter")
	for g: Dictionary in Shelf.rows("genres"):
		_need((f["by_genre"] as Dictionary).has(g["id"]), "genre %s has no usual feelings" % g["id"])
	for l: Dictionary in Shelf.rows("letters"):
		_points("games", l["game"], l["id"])
	for q: Dictionary in Shelf.rows("baking"):
		for c: Dictionary in q["choices"]:
			_need(c["tag"] == null or (f["says"] as Dictionary).has(c["tag"]), "baking: unknown feeling %s" % c["tag"])


static func _world() -> void:
	for w: Dictionary in Shelf.rows("worlds"):
		_points("cities", w["city"], w["id"])
		_points("genres", w["genre"], w["id"])
		for h: String in w["film"]["hosts"]:
			_points("people", h, w["id"])
		_need((w["film"]["hosts"] as Array).size() == (w["film"]["lines"] as Array).size(), "%s: a line for every host" % w["id"])
	var districts: Dictionary = {}
	for c: Dictionary in Shelf.rows("cities"):
		_points("worlds", c["world"], c["id"])
		for d: Dictionary in c["districts"]:
			districts[d["id"]] = true
		for k: String in c["calls"]:
			_need(districts.has(c["id"] + "." + k), "%s: calls in a district that is not there: %s" % [c["id"], k])
	for p: Dictionary in Shelf.rows("places"):
		_points("cities", p["city"], p["id"])
		_points("worlds", p["world"], p["id"])
		_need(p["district"] == null or districts.has(p["district"]), "%s stands in no district" % p["id"])


static func _people() -> void:
	var names: Dictionary = {}
	for q: Dictionary in Shelf.rows("people"):
		var at: String = "person " + q["id"]
		_need(not names.has(q["name"]), at + ": two people with one name")
		names[q["name"]] = true
		_points("worlds", q["world"], at)
		_points("cities", q["city"], at)
		_points("places", q.get("place"), at)
		_need(q["role"] in ROLES, at + ": unknown role")
		_need(q.has("job") and not ((q["lines"] as Array).is_empty() and q["role"] in ["resident", "host", "passenger", "pilot"]), at + " has nothing to say")
		_need(not q.has("recommends") or (q["recommends"] as String).contains("{game}"), at + " recommends nothing")
		if q.has("place"):
			_need(Shelf.one("places", q["place"])["world"] == q["world"], at + " works on another world")
	for s: Dictionary in Shelf.rows("stories"):
		_need((s["steps"] as Array).size() >= 3, "story %s is too short" % s["id"])
		for t: Dictionary in s["steps"]:
			_points("people", t["who"], "story " + s["id"])
			_need(Shelf.one("people", t["who"]).get("city") == s["city"], "story %s: %s lives elsewhere" % [s["id"], t["who"]])
	for q: Dictionary in Shelf.rows("passers"):
		_points("cities", q["city"], q["id"])


const MANNERS: PackedStringArray = ["sit", "wait", "look", "stand", "read", "doze", "in"]


## the files of those who live at a place: whole, without a line twice, and every spot of their day is there. own: they come from games
static func neighbours(folder: String, spots: Dictionary, own: bool) -> PackedStringArray:
	wrong = []
	var items: Array = Shelf.rows("items").map(func(r: Dictionary) -> String: return r["id"])
	var everything: Dictionary = {}
	var ids: PackedStringArray = []
	for f: String in DirAccess.get_files_at(folder):
		if f.ends_with(".json") and f != "overheard.json":
			ids.append(f.get_basename())
	for id: String in ids:
		var read: Variant = JSON.parse_string(FileAccess.get_file_as_string("%s/%s.json" % [folder, id]))
		_need(read is Dictionary, id + " cannot be read")
		if read is not Dictionary:
			continue
		var q: Dictionary = read
		var short: Array = ["id", "name", "kind", "coat", "scarf", "hum", "pitch", "birthday", "manner", "about", "knows", "loves", "likes", "dislikes", "home", "day", "rain", "hello", "chat", "gifts", "favours", "story"].filter(func(k: String) -> bool: return not q.has(k))
		_need(short.is_empty(), "%s has no %s" % [id, short])
		if not short.is_empty():
			continue
		_need(q["id"] == id, id + " has another name inside")
		for k: String in ["day", "rain"]:
			var before: float = -1.0
			for r: Array in q[k]:
				_need(float(r[0]) > before and float(r[0]) < 24.0, "%s: the hours of %s are not in order" % [id, k])
				before = float(r[0])
				_need(r[1] == "home" or spots.has(r[1]) or spots.has(r[1] + "_" + id), "%s goes to %s, which is nowhere" % [id, r[1]])
				_need(r[2] in MANNERS, "%s cannot %s" % [id, r[2]])
		for i: String in q["loves"] + q["likes"] + q["dislikes"] + (q["favours"] as Array).map(func(v: Dictionary) -> String: return v["want"]) + (q["favours"] as Array).map(func(v: Dictionary) -> String: return v["back"]):
			_need(i in items, "%s wants %s, which is no thing" % [id, i])
		_need(["dawn", "morning", "midday", "afternoon", "evening", "night"].all(func(k: String) -> bool: return not (q["hello"].get(k, []) as Array).is_empty()), id + " has an hour without a hello")
		_need(["love", "like", "fine", "dislike"].all(func(k: String) -> bool: return not (q["gifts"].get(k, []) as Array).is_empty()), id + " does not answer every present")
		if own:
			_points("games", q.get("game"), "neighbour " + id)
			_need(q.has("game"), id + " comes from no game")
			var says: Array = q.get("own_game", [])
			_need(says.size() >= 3 and says.size() <= 5 and says.all(func(s: String) -> bool: return s.contains("{game}") and s.contains("where I come from")), id + " does not say where they come from")
		for s: String in lines(q):
			_need(not everything.has(s), "%s: a line twice: %s" % [id, s])
			_need(s.length() < 260, "%s: too long: %s" % [id, s])
			everything[s] = true
	for r: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(folder + "/overheard.json"))["rows"]:
		_need((r["who"] as Array).all(func(w: String) -> bool: return w in ids) and (r["lines"] as Array).all(func(l: Array) -> bool: return l[0] in r["who"]), "overheard %s: somebody who is not here" % r["id"])
	return wrong


## every sentence somebody can say
static func lines(q: Dictionary) -> PackedStringArray:
	var out: PackedStringArray = []
	for k: String in ["hello", "chat", "gifts"]:
		for pool: String in q[k]:
			out.append_array(PackedStringArray(q[k][pool]))
	for f: Dictionary in q["favours"]:
		out.append_array(PackedStringArray([f["ask"], f["thanks"]]))
	for s: Dictionary in q["story"]:
		out.append_array(PackedStringArray(s["pages"]))
	out.append_array(PackedStringArray(q.get("own_game", [])))
	out.append_array(PackedStringArray(q.get("moment", [])))
	return out


static func _doing() -> void:
	var keys: Dictionary = {}
	for a: Dictionary in Shelf.rows("activities"):
		var at: String = "activity " + a["id"]
		_need(a["where"] in ["space", "every-city"] or Shelf.has("cities", a["where"]) or Shelf.has("worlds", a["where"]), at + " is nowhere")
		_points("places", a["place"], at)
		if a["place"] != null:
			_need(Shelf.one("places", a["place"])["city"] == a["where"], at + ": its place is in another city")
		for r: Dictionary in a["rewards"]:
			_need(not keys.has(r["key"]) and float(r["points"]) > 0.0, at + ": points twice or none")
			keys[r["key"]] = true


static func _shop() -> void:
	var f: Dictionary = Shelf.file("shop")
	var shelves: Array = (f["shelves"] as Array).map(func(s: Dictionary) -> String: return s["id"])
	var stalls: Array = (f["stalls"] as Array).map(func(s: Dictionary) -> String: return s["id"])
	for i: Dictionary in f["rows"]:
		_need(i["shelf"] in shelves, "%s lies on no shelf" % i["id"])
		_need(float(i["price"]) >= 0.0, "%s has no price" % i["id"])
		_points("games", i.get("game"), i["id"])
	for i: String in f["stall_of"]:
		_need(f["stall_of"][i] in stalls and Shelf.has("shop", i), "%s is sold at no stall" % i)
	for k: String in ["shop", "achievements", "quests"]:
		for r: Dictionary in Shelf.rows(k):
			_need(k == "shop" or (float(r["points"]) > 0.0 and float(r["need"]) >= 1.0), "%s %s cannot be reached" % [k, r["id"]])
