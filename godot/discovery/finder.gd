class_name Finder
extends RefCounted
## Finds a game for somebody. Every place that offers a game asks here, so all places learn from each other.
## rank() and why() are the rules of the old game (game/cozy/finds.py), number for number; tests/data/ranking.json holds its answers.
## offer() puts the rules of a good recommendation on top (chapter 15.2): a true reason, once, not too often, now and then a surprise, fair to all, scary only by consent.

const NOT_AGAIN: int = 16       ## offers that must pass before a game may come back
const SURPRISE_EVERY: int = 5
const GAP: float = 600.0        ## seconds between two offers outside of the places made for choosing
const NEARLY: float = 0.6       ## games that differ by less suit equally well
const NO_STARS: float = 4.4     ## a game nobody has rated counts like a middling one, not like a bad one

var catalog: GameCatalog
## what the galaxy knows about you: plain values, goes into the save as it is
var memory: Dictionary = {"taste": {}, "heard": [], "wish": [], "owned": [], "passed": [], "offered": [], "times": {}, "count": 0, "scary_ok": false, "genres_off": [], "last": -1.0e9, "stars": {}}
var dice: RandomNumberGenerator = RandomNumberGenerator.new()
var today: int = 0              ## the day, for remembering when something was said


func _init(from: GameCatalog, known: Dictionary = {}) -> void:
	catalog = from
	memory.merge(known.duplicate(true), true)


## all games, the one that suits best first. shake: 0 for always the same answer, 1 as in the old game
func rank(wants: Array = [], genre: String = "", skip: Array = [], shake: float = 1.0) -> Array[String]:
	var points: Dictionary[String, float] = {}
	var place: Dictionary[String, int] = {}
	var out: Array[String] = []
	for id: String in catalog.games:
		if id not in skip:
			points[id] = _points(id, wants, genre) + (dice.randf() * NEARLY * shake if shake > 0.0 else 0.0)
			place[id] = place.size()
			out.append(id)
	out.sort_custom(func(a: String, b: String) -> bool: return points[a] > points[b] or (points[a] == points[b] and place[a] < place[b]))
	return out


func _points(id: String, wants: Array, genre: String) -> float:
	var g: Dictionary = catalog.games[id]
	var offered: Array = memory["offered"]
	return _suits(id, wants, genre, float(g.get("rating", 0.0))) - (9.0 * float(id in memory["owned"]) + 5.0 * float(id in memory["wish"]) + 4.0 * float(id in memory["passed"]) + 1.0 * float(id in memory["heard"]) + (6.0 if id in offered.slice(-8) else 2.0 if id in offered.slice(-16) else 0.0))


func _suits(id: String, wants: Array, genre: String, rating: float) -> float:
	var g: Dictionary = catalog.games[id]
	var has: Array = catalog.tags(id)
	var hits: int = wants.filter(func(w: String) -> bool: return w in has).size()
	return 3.0 * hits + 0.35 * clampf(_taste(g["genre"]), -3.0, 6.0) + 0.25 * rating + (1.5 if g["genre"] == genre else 0.0)


func _taste(genre: String) -> float:
	return float((memory["taste"] as Dictionary).get(genre, 0.0))


## one honest sentence on why this one: only what is true of the game
func why(id: String, wants: Array = []) -> String:
	var has: Array = catalog.tags(id)
	var hit: Array = wants.filter(func(w: String) -> bool: return w in has).slice(0, 3)
	if hit.is_empty():
		hit = ["calm", "scary", "fast", "clever", "wander", "story", "funny"].filter(func(w: String) -> bool: return w in has).slice(0, 2)
	if hit.is_empty():
		return ""
	var parts: Array = hit.map(func(w: String) -> String: return catalog.says[w])
	var s: String = parts[0] if parts.size() == 1 else ", ".join(PackedStringArray(parts.slice(0, -1))) + " and " + (parts[-1] as String)
	return s[0].to_upper() + s.substr(1) + "."


## may somebody offer a game now? In the places made for choosing always, elsewhere once in ten minutes
func may_offer(now: float, made_for_choosing: bool = false) -> bool:
	return made_for_choosing or now - float(memory["last"]) >= GAP


## the game to offer now: {"id", "why", "surprise"}, empty when there is none. It is remembered as offered
func offer(now: float, wants: Array = [], genre: String = "", skip: Array = []) -> Dictionary:
	if "scary" in wants:
		memory["scary_ok"] = true
	var pool: Array = _allowed(skip)
	if pool.is_empty():
		return {}
	var recent: Array = (memory["offered"] as Array).slice(-NOT_AGAIN)
	var fresh: Array = pool.filter(func(id: String) -> bool: return id not in recent)
	if fresh.is_empty():          # everything was shown lately: the one shown longest ago may come back
		pool.sort_custom(func(a: String, b: String) -> bool: return recent.rfind(a) < recent.rfind(b))
		fresh = [pool[0]]
	var surprise: bool = false
	if int(memory["count"]) % SURPRISE_EVERY == SURPRISE_EVERY - 1:
		var other: Array = fresh.filter(_unusual)
		if not other.is_empty():
			fresh = other
			surprise = true
	var id: String = _fair(fresh, wants, genre)
	_remember(id, now)
	return {"id": id, "why": why(id, wants), "surprise": surprise}


## one that we have not answered yet, for somebody who will tell of it later: nothing is remembered as offered until then
func choose(skip: Array, by: RandomNumberGenerator) -> Dictionary:
	var pool: Array = _allowed(skip).filter(func(id: String) -> bool: return id not in memory["wish"] and id not in memory["passed"])
	if pool.is_empty():
		return {}
	var offered: Array = memory["offered"]
	pool.sort_custom(func(a: String, b: String) -> bool: return offered.rfind(a) < offered.rfind(b))
	var fresh: Array = pool.filter(func(id: String) -> bool: return id not in offered.slice(-NOT_AGAIN))
	var was: int = dice.seed
	dice.seed = by.randi()
	var id: String = _fair(fresh, [], "") if not fresh.is_empty() else pool[0]
	dice.seed = was
	return {"id": id, "why": why(id)}


## one named game, offered by somebody who comes from it, because we asked them: no waiting. After a yes or a no they never ask again
func offer_this(id: String, now: float) -> Dictionary:
	if id in memory["wish"] or id in memory["passed"] or id not in _allowed([]):
		return {}
	_remember(id, now)
	return {"id": id, "why": why(id), "surprise": false}


func _allowed(skip: Array) -> Array:
	return catalog.games.keys().filter(func(id: String) -> bool:
		return id not in skip and id not in memory["owned"] and catalog.games[id]["genre"] not in memory["genres_off"] and (memory["scary_ok"] or "scary" not in catalog.tags(id)))


## a genre you never warmed to, while you do like another one
func _unusual(id: String) -> bool:
	var best: float = 0.0
	for g: String in memory["taste"]:
		best = maxf(best, _taste(g))
	return best > 0.0 and _taste(catalog.games[id]["genre"]) <= 0.0 and id not in memory["passed"]


## of those that suit equally well, the one shown least often
func _fair(ids: Array, wants: Array, genre: String) -> String:
	var points: Dictionary[String, float] = {}
	var top: float = -INF
	for id: String in ids:
		var rating: float = float(catalog.games[id].get("rating", 0.0))
		points[id] = _suits(id, wants, genre, rating if rating > 0.0 else NO_STARS) - 5.0 * float(id in memory["wish"]) - 4.0 * float(id in memory["passed"]) - 1.0 * float(id in memory["heard"])
		top = maxf(top, points[id])
	var equal: Array = ids.filter(func(id: String) -> bool: return points[id] > top - NEARLY)
	var times: Dictionary = memory["times"]
	var least: int = equal.map(func(id: String) -> int: return int(times.get(id, 0))).min()
	equal = equal.filter(func(id: String) -> bool: return int(times.get(id, 0)) == least)
	return equal[dice.randi_range(0, equal.size() - 1)]


func _remember(id: String, now: float) -> void:
	var offered: Array = memory["offered"]
	offered.append(id)
	memory["offered"] = offered.slice(-24)
	memory["times"][id] = int(memory["times"].get(id, 0)) + 1
	memory["count"] = int(memory["count"]) + 1
	memory["last"] = now


## the four answers, everywhere the same: "wish", "more", "no", "later". "later" teaches nothing. No answer gives points
func answer(id: String, said: String) -> void:
	if said == "later":
		return
	if id not in memory["heard"]:
		memory["heard"].append(id)
	if said == "wish" and id not in memory["wish"] and id not in memory["owned"]:
		memory["wish"].append(id)
		memory["passed"].erase(id)
		_star(id, "wish", 0.5)
	elif said == "no" and id not in memory["passed"]:
		memory["passed"].append(id)
		_star(id, "no", -0.2)


## Game Match counts a little more: there you came to choose
func swipe(id: String, yes: bool) -> void:
	var list: Array = memory["wish"] if yes else memory["passed"]
	if id not in list:
		list.append(id)
	_star(id, "wish" if yes else "no", 1.0 if yes else -0.5)


func _like(id: String, by: float) -> float:
	var g: String = catalog.games[id]["genre"]
	var was: float = _taste(g)
	memory["taste"][g] = clampf(was + by, -3.0, 6.0)
	return _taste(g) - was


# ------------------------------------------------------------------ the sky of taste: every answer is a star, and each can be put out
func _star(id: String, how: String, by: float) -> void:
	var s: Dictionary = memory["stars"].get(id, {"by": 0.0})
	memory["stars"][id] = {"how": how, "day": today, "by": float(s["by"]) + _like(id, by)}


## all stars. Answers from before there was a sky have no day
func stars() -> Dictionary:
	var out: Dictionary = (memory["stars"] as Dictionary).duplicate()
	for q: Array in [["wish", 0.5], ["passed", -0.2]]:
		for id: String in memory[q[0]]:
			if not out.has(id) and catalog.games.has(id):
				out[id] = {"how": "wish" if q[0] == "wish" else "no", "day": -1, "by": q[1]}
	return out


## forgets what was said about this game, as if it had never been asked
func put_out(id: String) -> void:
	var s: Dictionary = stars().get(id, {})
	if s.is_empty():
		return
	_like(id, -float(s["by"]))
	memory["stars"].erase(id)
	for k: String in ["wish", "passed", "heard", "offered"]:
		while id in memory[k]:
			memory[k].erase(id)
