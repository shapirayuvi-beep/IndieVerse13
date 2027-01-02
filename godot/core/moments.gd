class_name Moments
extends RefCounted
## A small quiet moment for every day: a game that suits us, somebody who tells of it, and a place. Works on a Life only, so that a year of it can be tested.
## Nothing is counted and nothing is lost: what we did not take waits, and then lies in the album as a card.

const FILE: String = "res://data/neon/moments.json"
const WAIT: int = 7                     ## so many stay open
const PLACES: int = 18                  ## a place comes back after so many others
const GAMES: int = 10
const SAID: int = 30
static var _rows: Dictionary = {}


static func rows() -> Dictionary:
	if _rows.is_empty():
		for r: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(FILE))["rows"]:
			_rows[r["id"]] = r
	return _rows


static func book(l: Life) -> Dictionary:
	if not l.me.has("moments"):
		l.me["moments"] = {"now": {}, "wait": [], "cards": [], "places": [], "hosts": [], "games": [], "said": []}
	return l.me["moments"]


## the moment of this day; made once
static func today(l: Life) -> Dictionary:
	var b: Dictionary = book(l)
	var was: Dictionary = b["now"]
	if not was.is_empty() and int(was["day"]) == l.day:
		return was
	if not was.is_empty() and not was["lived"]:
		b["wait"].append(was)
		while b["wait"].size() > WAIT:
			b["cards"].append(b["wait"].pop_front())
	b["now"] = _make(l, b)
	return b["now"]


static func _make(l: Life, b: Dictionary) -> Dictionary:
	var dice: RandomNumberGenerator = RandomNumberGenerator.new()
	dice.seed = hash([l.village, l.day, "moment"])
	var late: Array = (b["hosts"] as Array).slice(-3)
	var skip: Array = (b["games"] as Array).slice(-GAMES)
	for id: String in late.slice(-2):
		skip.append(Cast.one(id).get("game", ""))
	var o: Dictionary = l.finder.choose(skip, dice)
	var ask: bool = not o.is_empty()
	if o.is_empty():                         # every one of them we have answered: one we wished for is remembered, and nobody asks
		var wish: Array = (l.finder.memory["wish"] as Array).filter(func(id: String) -> bool: return id not in skip)
		o = {"id": wish[dice.randi_range(0, wish.size() - 1)] if not wish.is_empty() else "", "why": ""}
	var all: Array = Array(Cast.all())
	var own: Array = all.filter(func(id: String) -> bool: return o["id"] != "" and Cast.one(id).get("game", "") == o["id"] and id not in late.slice(-1))
	var host: String
	if not own.is_empty():
		host = own[0]
	else:                                    # somebody tells of a game that is not their own: whoever had no turn for the longest time
		var hosts: Array = b["hosts"]
		all.sort_custom(func(x: String, y: String) -> bool: return hosts.rfind(x) < hosts.rfind(y) or (hosts.rfind(x) == hosts.rfind(y) and hash([l.village, x]) < hash([l.village, y])))
		host = all[0]
	var old: Array = (b["places"] as Array).slice(-PLACES)
	var free: Array = rows().keys().filter(func(id: String) -> bool: return id not in old and host not in rows()[id].get("not", []))
	if free.is_empty():
		free = rows().keys()
	var place: String = free[dice.randi_range(0, free.size() - 1)]
	var lines: Array = range((Cast.one(host)["moment"] as Array).size()).filter(func(i: int) -> bool: return "%s:%d" % [host, i] not in b["said"])
	if lines.is_empty():                     # the one said longest ago
		lines = [(b["said"] as Array).filter(func(k: String) -> bool: return k.begins_with(host + ":"))[0].get_slice(":", 1).to_int()]
	var line: int = lines[dice.randi_range(0, lines.size() - 1)]
	b["said"].erase("%s:%d" % [host, line])
	for p: Array in [["said", "%s:%d" % [host, line], SAID], ["places", place, PLACES + 2], ["hosts", host, 60], ["games", o["id"], GAMES + 2]]:
		b[p[0]].append(p[1])
		b[p[0]] = (b[p[0]] as Array).slice(-int(p[2]))
	return {"day": l.day, "host": host, "place": place, "line": line, "game": o["id"], "why": o["why"], "ask": ask, "lived": false, "how": "", "said": -1, "picture": ""}


## all that one can still live: today's first, then what waits, the newest first
static func open(l: Life) -> Array:
	var b: Dictionary = book(l)
	var out: Array = (b["wait"] as Array).duplicate()
	out.reverse()
	if not (b["now"] as Dictionary).is_empty() and not b["now"]["lived"]:
		out.push_front(b["now"])
	return out


## it has been lived: now it is a card
static func lived(l: Life, m: Dictionary, said: int, how: String, picture: String) -> void:
	var b: Dictionary = book(l)
	m["lived"] = true
	m["said"] = said
	m["how"] = how
	m["picture"] = picture
	b["wait"].erase(m)
	b["cards"].append(m)


## "3 January"
static func date(day: int) -> String:
	var d: Dictionary = Time.get_datetime_dict_from_unix_time(day * 86400)
	return "%d %s" % [d["day"], Words.pages("months")[int(d["month"]) - 1]]
