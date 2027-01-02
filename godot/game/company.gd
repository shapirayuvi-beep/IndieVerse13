class_name Company
extends Node
## The neighbours who are here, and talking to them

const NEAR: float = 5.5

var g: Game
var folks: Dictionary[String, Neighbour] = {}
var _dice: RandomNumberGenerator = RandomNumberGenerator.new()
var _pause: float = 8.0
var _listening: bool = false


func _init(game: Game) -> void:
	g = game
	_dice.randomize()


## somebody begins to live here
func come(id: String, at: Vector2) -> Neighbour:
	var n: Neighbour = Neighbour.new(g.world, id, at)
	folks[id] = n
	g.world.add_child(n)
	n.act = g.world.add_act(at, func() -> String: return Words.t("act.talk", {"name": Cast.one(id)["name"]}) if not n.inside and not n.held and g.life.person(id)["met"] else "", talk.bind(id), 1.6, 1.75)
	if (Cast.one(id)["day"] as Array).any(func(r: Array) -> bool: return r[1] == "home"):      # Old Ember never goes home
		var home: Array = Cast.one(id)["home"]
		g.world.add_act(Vector2(home[0], home[1]), func() -> String: return Words.t("act.home") if g.life.person(id)["met"] and n.at.distance_to(Vector2(home[0], home[1])) > 1.6 or n.inside else "", knock.bind(id), 1.2, 1.6)
	return n


## everybody is where they are at this hour
func day_begins() -> void:
	for id: String in folks:
		if not folks[id].held:
			var now: Array = g.world.where(id, g.world.hour, g.world.sky.x > 0.2)
			folks[id].jump(now[0], now[1])


func live(dt: float) -> void:
	for id: String in folks:
		folks[id].live(dt, g.world.hour, g.world.sky.x > 0.2)
	_pause -= dt
	if _pause <= 0.0 and not _listening:
		_pause = 4.0
		_overhear()


func around() -> Dictionary:
	return {"hour": g.world.hour, "rain": g.world.sky.x, "wind": g.world.sky.z, "season": g.world.season_name(), "feast": g.world.feast()}


func knock(id: String) -> void:
	g.sounds.play("thunk", -14.0, 1.7)
	g.tell_of("knock." + id if folks[id].inside else "knock.out")


## we turn to each other and the eye comes closer
func face(id: String) -> void:
	var n: Neighbour = folks[id]
	var w: Traveller = g.world.who
	n.look_to = w.at
	if w.busy != "sit":
		var to: Vector2 = n.at - w.at
		w.act("idle", atan2(to.x, to.y))
	g.look((n.position + w.position) * 0.5 + Vector3(0, 0.1, 0))


func part(id: String) -> void:
	folks[id].look_to = Vector2.INF
	g.look_away()
	g.strip.close()


func talk(id: String) -> void:
	g.busy += 1
	face(id)
	var life: Life = g.life
	var text: String = Talk.hello(life, id, around(), _dice)
	var glad: String = g.world.news(life, id, _dice)
	if glad != "":
		text = glad
	var shows: bool = false
	while true:
		var ways: PackedStringArray = _ways(id)
		var n: int = await g.strip.say(id, text, PackedStringArray(Array(ways).map(func(k: String) -> String: return Words.t("answer." + k))))
		var was: int = life.level(id)
		match ways[n]:
			"bye":
				break
			"show":
				shows = true
				break
			"chat":
				text = Talk.chat(life, id, around(), _dice)
				if text == "":
					text = Words.t("talk.no_more")
				else:
					var pages: PackedStringArray = Talk.story(life, id)
					if not pages.is_empty():
						await g.strip.say(id, text)
						text = pages[-1]
						for i: int in pages.size() - 1:
							await g.strip.say(id, pages[i])
			"help":
				text = await _help(id)
			"here":
				var f: Dictionary = Talk.finish(life, id)
				g.sounds.play("got", -10.0)
				await g.strip.say(id, f["thanks"], [], f["want"])
				text = Words.t("talk.for_you", {"name": Words.item(f["back"])})
			"gift":
				text = await _gift(id, text)
			"game":
				text = await _game(id)
		if life.level(id) > was:
			g.sounds.play("friend", -8.0)
			g.hud.tell(Words.t("friend.up", {"name": Cast.one(id)["name"], "step": Words.t("friend.%d" % life.level(id))}), "", 4.0)
	part(id)
	g.busy -= 1
	g.save()
	if shows:
		g.world.show_us(id)


## what we can answer now: never more than four things
func _ways(id: String) -> PackedStringArray:
	var life: Life = g.life
	var out: PackedStringArray = ["chat"]
	if g.world.wants_to_show(id):
		out.append("show")
	if not g.world.asks():
		pass
	elif Talk.can_finish(life, id):
		out.append("here")
	elif not Talk.favour(life, id).is_empty():
		out.append("help")
	if life.step == "over" and Talk.may_game(life, id):
		out.append("game")
	elif Talk.may_give(life, id) and not life.pockets.slots.is_empty():
		out.append("gift")
	out.append("bye")
	return out


func _help(id: String) -> String:
	var f: Dictionary = Talk.favour(g.life, id)
	if not (g.life.person(id)["favour"] as Dictionary).is_empty():
		return Words.t("talk.waiting", {"n": g.life.pockets.count(f["want"]), "all": int(f["n"]), "name": Words.item(f["want"])})
	var n: int = await g.strip.say(id, f["ask"], [Words.t("answer.sure"), Words.t("answer.not_now")], f["want"])
	if n == 1:
		return Words.t("talk.no_favour")
	Talk.promise(g.life, id, f)
	return Words.t("talk.waiting", {"n": g.life.pockets.count(f["want"]), "all": int(f["n"]), "name": Words.item(f["want"])})


func _gift(id: String, before: String) -> String:
	var p: PocketsPage = PocketsPage.new(g.life, g.sounds)
	p.giving = true
	var item: Variant = await g.page(p)
	if item == null:
		return before
	g.world.who.once("give")
	g.sounds.play("got", -11.0, 0.9)
	return Talk.give(g.life, id, item, _dice)


func _game(id: String) -> String:
	var o: Dictionary = Talk.game(g.life, id, _dice)
	if o.is_empty():
		return Words.t("talk.no_more")
	await g.strip.say(id, o["words"])
	var how: String = await g.read({"game": o["id"], "why": o["why"], "surprise": o["surprise"]}, Cast.one(id)["name"], o["words"])
	return Words.t({"wish": "talk.game.wish", "no": "talk.game.no", "later": "talk.game.later"}[how])


# ------------------------------------------------------------------ what they say to each other
## both are here, at rest and near each other, and we are close enough to hear it
func _together(two: Array) -> bool:
	if not two.all(func(id: String) -> bool: return folks.has(id) and not folks[id].held and not folks[id].inside and folks[id].there()):
		return false
	return folks[two[0]].at.distance_to(folks[two[1]].at) <= 4.0 and folks[two[0]].at.distance_to(g.world.who.at) <= NEAR


func _overhear() -> void:
	if g.life.clock.story >= 20.6 or not g.free_now():
		return
	var part_: String = Clock.part(g.world.hour)
	var rows: Array = Cast.overheard().filter(func(r: Dictionary) -> bool: return r["id"] not in g.life.heard and (r["when"] in ["any", part_] or (r["when"] == "rain" and g.world.sky.x > 0.2)) and _together(r["who"]))
	if rows.is_empty():
		return
	_listening = true
	var r: Dictionary = rows[_dice.randi_range(0, rows.size() - 1)]
	var a: Neighbour = folks[r["who"][0]]
	var b: Neighbour = folks[r["who"][1]]
	g.life.heard.append(r["id"])
	for l: Array in r["lines"]:
		var n: Neighbour = folks[l[0]]
		var other: Neighbour = b if n == a else a
		n.look_to = other.at
		var q: Dictionary = Cast.one(l[0])
		var left: float = 1.4 + (l[1] as String).length() * 0.052
		var hum: float = 0.0
		var sung: float = minf(1.6, left * 0.5)
		while left > 0.0 and g.busy == 0:
			var dt: float = get_process_delta_time()
			left -= dt
			hum -= dt
			sung -= dt
			if hum <= 0.0 and sung > 0.0:
				hum = 0.13
				g.sounds.play("hum_" + (q["hum"] as String), -19.0, float(q["pitch"]) * pow(2.0, ([0, 2, 4, 7, 5].pick_random() as int) / 12.0), "Voices")
			g.hud.bubble(l[0], l[1], n.head() + Vector3(0, 0.25, 0))
			await get_tree().process_frame
		g.hud.bubble(l[0], "", Vector3.ZERO)
		n.look_to = Vector2.INF
		if g.busy > 0:
			break
	_pause = 26.0
	_listening = false
