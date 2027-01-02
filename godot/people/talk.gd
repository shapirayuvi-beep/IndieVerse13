class_name Talk
## What somebody says, and how a friendship grows. Works on a Life only, so a year of talking can be tested in a moment.
## around: {"hour", "rain", "wind"}

const CHATS_A_DAY: int = 6
const GIFT: Dictionary[String, float] = {"love": 4.0, "like": 2.5, "fine": 1.2, "dislike": 0.5}
const FAVOUR: float = 4.0


static func hello(life: Life, id: String, around: Dictionary, dice: RandomNumberGenerator) -> String:
	life.person(id)["talks"] = int(life.person(id).get("talks", 0)) + 1
	return _pick(life, id, "hello", [Clock.part(around["hour"])], dice)


## the next line, or nothing when it was enough for today
static func chat(life: Life, id: String, around: Dictionary, dice: RandomNumberGenerator) -> String:
	var p: Dictionary = life.person(id)
	if p["talked"] != life.day:
		p["talked"] = life.day
		p["chats"] = 0
		life.warm(id, 1.0)
	if int(p["chats"]) >= CHATS_A_DAY:
		return ""
	p["chats"] = int(p["chats"]) + 1
	return _pick(life, id, "chat", _pools(life, id, around), dice)


static func _pools(life: Life, id: String, around: Dictionary) -> Array[String]:
	var part: String = Clock.part(around["hour"])
	var out: Array[String] = ["any", "morning" if part == "dawn" else part]
	if float(around["rain"]) > 0.2:
		out.append("rain")
	elif float(around["wind"]) > 1.5:
		out.append("wind")
	for k: String in [around.get("season", ""), "feast_" + (around.get("feast", "") as String)]:
		if Cast.one(id)["chat"].has(k):
			out.append(k)
	for t: String in life.tools:
		out.append(t)
	if life.person("heron")["met"] and life.person("oswin")["met"]:
		out.append("heron_oswin")
	if Cast.one(id).get("game", "") in life.finder.memory["wish"]:      # you know where they come from: now they tell of it
		out.append("game")
	for n: int in range(2, life.level(id) + 1):
		out.append("level%d" % n)
	return out


## no line twice while others are left; what belongs to this moment comes sooner than what always fits
static func _pick(life: Life, id: String, kind: String, pools: Array, dice: RandomNumberGenerator) -> String:
	var all: Dictionary = Cast.one(id)[kind]
	var said: Array = life.person(id)["said"]
	var left: Array[String] = _left(all, pools, said, kind)
	if left.is_empty():
		var last: Array = said.slice(-3)
		life.person(id)["said"] = said.filter(func(k: String) -> bool: return not k.begins_with(kind + ":") or k in last)
		said = life.person(id)["said"]
		left = _left(all, pools, said, kind)
		if left.is_empty():                          # a hello of an hour that has only one
			left = _left(all, pools, [], kind)
	var fresh: Array[String] = left.filter(func(k: String) -> bool: return not k.contains(":any:"))
	if not fresh.is_empty() and dice.randf() < 0.6:
		left = fresh
	var key: String = left[dice.randi_range(0, left.size() - 1)]
	said.erase(key)
	said.append(key)
	var way: PackedStringArray = key.split(":")
	return all[way[1]][int(way[2])]


static func _left(all: Dictionary, pools: Array, said: Array, kind: String) -> Array[String]:
	var out: Array[String] = []
	for pool: String in pools:
		for i: int in (all.get(pool, []) as Array).size():
			var key: String = "%s:%s:%d" % [kind, pool, i]
			if key not in said:
				out.append(key)
	return out


## the next piece of their own story, when we know each other well enough; one a day
static func story(life: Life, id: String) -> PackedStringArray:
	var p: Dictionary = life.person(id)
	var steps: Array = Cast.one(id)["story"]
	var n: int = p["story"]
	if n >= steps.size() or p.get("story_day", -1) == life.day or life.level(id) < int(steps[n]["level"]) or int(p.get("chats", 0)) < 1:
		return []
	p["story"] = n + 1
	p["story_day"] = life.day
	return PackedStringArray(steps[n]["pages"] as Array)


static func taste(id: String, item: String) -> String:
	var who: Dictionary = Cast.one(id)
	return "love" if item in who["loves"] else ("like" if item in who["likes"] else ("dislike" if item in who["dislikes"] else "fine"))


static func may_give(life: Life, id: String) -> bool:
	return life.person(id)["gift_day"] != life.day


## takes the thing out of our pockets and answers with what they say
static func give(life: Life, id: String, item: String, dice: RandomNumberGenerator) -> String:
	life.pockets.take(item)
	var p: Dictionary = life.person(id)
	p["gift_day"] = life.day
	if item not in p["gifts"]:
		p["gifts"].append(item)
	var how: String = taste(id, item)
	life.warm(id, GIFT[how])
	var lines: Array = Cast.one(id)["gifts"][how]
	return lines[dice.randi_range(0, lines.size() - 1)]


## the favour they ask for now: the running one, a new one, or none until tomorrow
static func favour(life: Life, id: String) -> Dictionary:
	var p: Dictionary = life.person(id)
	var all: Array = Cast.one(id)["favours"]
	if not (p["favour"] as Dictionary).is_empty():
		return _favour(all, p["favour"]["id"])
	if p.get("favour_day", -1) == life.day:
		return {}
	var done: Array = p["favours"]
	for f: Dictionary in all:
		if f["id"] not in done.slice(-all.size() + 1):
			return f
	return {}


static func _favour(all: Array, id: String) -> Dictionary:
	for f: Dictionary in all:
		if f["id"] == id:
			return f
	return {}


static func promise(life: Life, id: String, f: Dictionary) -> void:
	life.person(id)["favour"] = {"id": f["id"]}


static func can_finish(life: Life, id: String) -> bool:
	var f: Dictionary = favour(life, id)
	return not f.is_empty() and not (life.person(id)["favour"] as Dictionary).is_empty() and life.pockets.count(f["want"]) >= int(f["n"])


## hands over what was asked for; they give something small back
static func finish(life: Life, id: String) -> Dictionary:
	var f: Dictionary = favour(life, id)
	var p: Dictionary = life.person(id)
	life.pockets.take(f["want"], int(f["n"]))
	p["favour"] = {}
	p["favour_day"] = life.day
	p["favours"].append(f["id"])
	life.pockets.put(f["back"])
	life.warm(id, FAVOUR)
	return f


## would they speak of a game now? Who comes from a game speaks only of that one, and whenever we like, until we said yes or no
static func may_game(life: Life, id: String) -> bool:
	var p: Dictionary = life.person(id)
	var own: String = Cast.one(id).get("game", "")
	if own != "":
		return not ["wish", "passed", "owned"].any(func(k: String) -> bool: return own in life.finder.memory[k])
	return p["offer_day"] != life.day and life.finder.may_offer(life.clock.seconds())


## a game they have been playing: once a day for each of them, and never sooner than ten minutes after another offer. Or the one they come from: always
static func game(life: Life, id: String, dice: RandomNumberGenerator) -> Dictionary:
	if not may_game(life, id):
		return {}
	var own: String = Cast.one(id).get("game", "")
	var o: Dictionary = life.finder.offer(life.clock.seconds()) if own == "" else life.finder.offer_this(own, life.clock.seconds())
	if o.is_empty():
		return {}
	life.person(id)["offer_day"] = life.day
	var lines: Array = Cast.one(id)["offer" if own == "" else "own_game"]
	o["words"] = (lines[dice.randi_range(0, lines.size() - 1)] as String).format({"game": life.finder.catalog.games[o["id"]]["title"]})
	return o
