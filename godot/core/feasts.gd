class_name Feasts
extends RefCounted
## Festivals of our own: on the first Saturday of their month and the Sunday after it. And on any other day when we feel like it.

const FILE: String = "res://data/neon/feasts.json"
static var _rows: Array = []


static func rows() -> Array:
	if _rows.is_empty():
		_rows = JSON.parse_string(FileAccess.get_file_as_string(FILE))["rows"]
	return _rows


static func one(id: String) -> Dictionary:
	for r: Dictionary in rows():
		if r["id"] == id:
			return r
	return {}


## day: as Clock.day() counts. "" when nothing is celebrated
static func of_day(day: int) -> String:
	var d: Dictionary = Time.get_datetime_dict_from_unix_time(day * 86400)
	var sunday: bool = int(d["weekday"]) == Time.WEEKDAY_SUNDAY
	if not sunday and int(d["weekday"]) != Time.WEEKDAY_SATURDAY:
		return ""
	if sunday:                               # it belongs to the Saturday before
		d = Time.get_datetime_dict_from_unix_time((day - 1) * 86400)
	if int(d["day"]) > 7:
		return ""
	for r: Dictionary in rows():
		if int(r["month"]) == int(d["month"]):
			return r["id"]
	return ""


## what is celebrated today: what we have chosen for today, or what the calendar says
static func today(l: Life) -> String:
	var mine: Dictionary = l.me.get("feast", {})
	if not mine.is_empty() and int(mine["day"]) == l.day:
		return mine["id"]
	return of_day(l.day)


static func choose(l: Life, id: String) -> void:
	l.me["feast"] = {"id": id, "day": l.day}


## the next time this one comes by itself, as a day
static func next(id: String, day: int) -> int:
	for i: int in 400:
		if of_day(day + i) == id:
			return day + i
	return -1


# ------------------------------------------------------------------ letters without names
## the letter that lies there for us today: {"day", "from", "read"}. Never twice from the same one until everybody has written
static func letter(l: Life) -> Dictionary:
	var m: Dictionary = l.me.get("nameless", {"day": -1, "had": []})
	if int(m["day"]) != l.day:
		var all: Array = (one("letters")["letters"] as Dictionary).keys()
		var left: Array = all.filter(func(id: String) -> bool: return id not in m["had"])
		if left.is_empty():
			m["had"] = []
			left = all
		var from: String = left[l.dice("kind") % left.size()]
		m["had"].append(from)
		l.me["nameless"] = {"day": l.day, "from": from, "read": false, "had": m["had"]}
	return l.me["nameless"]


## three who could have written it, one of them did
static func three(l: Life) -> PackedStringArray:
	var from: String = letter(l)["from"]
	var others: Array = (one("letters")["letters"] as Dictionary).keys().filter(func(id: String) -> bool: return id != from)
	others.sort_custom(func(a: String, b: String) -> bool: return hash([l.village, l.day, a]) < hash([l.village, l.day, b]))
	var out: Array = others.slice(0, 2)
	out.insert(l.dice("three") % 3, from)
	return PackedStringArray(out)


## somebody got a letter from us. They do not know that, and tell us about it
static func sent(l: Life, to: String) -> void:
	var t: Array = l.me.get("glad", [])
	if to not in t:
		t.append(to)
	l.me["glad"] = t


## what they say then, once; "" when there was no letter
static func glad(l: Life, id: String, dice: RandomNumberGenerator) -> String:
	var t: Array = l.me.get("glad", [])
	if id not in t:
		return ""
	t.erase(id)
	var lines: Array = one("letters")["thanks"]
	return lines[dice.randi_range(0, lines.size() - 1)]
