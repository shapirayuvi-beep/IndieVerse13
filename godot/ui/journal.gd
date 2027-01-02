class_name Journal
extends Page
## The book: Today, People, Finds, Games

const TABS: PackedStringArray = ["today", "people", "finds", "games"]

var tab: int = 0
var lists: bool = true                 ## also what is still missing, or only what one has
var sky: String = "clear"
var later: String = "clear"
var _tabs: HBoxContainer
var _leaf: VBoxContainer


func tabs() -> PackedStringArray:
	return TABS


## the line that tells which keys work here
func how() -> String:
	return "journal.how"


func _ready() -> void:
	back_key = "journal"
	open_paper(1120, 690, Paper.GOLD)
	_tabs = Paper.row(10)
	body.add_child(_tabs)
	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(scroll)
	_leaf = Paper.column(13)
	_leaf.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_leaf)
	body.add_child(Paper.label(Words.t(how()), 16, Paper.SOFT))
	_turn(tab)


func _turn(to: int) -> void:
	tab = posmod(to, tabs().size())
	empty(_tabs)
	for i: int in tabs().size():
		var b: Button = Paper.button(Words.t("journal." + tabs()[i]), _turn.bind(i), 23)
		b.focus_mode = Control.FOCUS_NONE
		b.mouse_entered.disconnect(b.grab_focus)
		if i == tab:
			b.add_theme_stylebox_override("normal", Paper.look().get_stylebox("hover", "Button"))
		_tabs.add_child(b)
	empty(_leaf)
	call("_" + tabs()[tab])


func _input(e: InputEvent) -> void:
	super(e)
	if e.is_action_pressed("left") or e.is_action_pressed("right"):
		get_viewport().set_input_as_handled()
		sounds.play("paper", -14.0, 1.1)
		_turn(tab + (1 if e.is_action_pressed("right") else -1))


func _today() -> void:
	_leaf.add_child(Paper.head(Words.t("journal.day", {"n": life.days + 1, "village": life.me["village"]}), 30, Paper.CORAL))
	_leaf.add_child(Paper.label(Words.t("journal.sky", {"sky": Words.t("sky." + sky)}), 22))
	if life.step == "over":
		_leaf.add_child(Paper.label(Words.t("journal.later", {"sky": Words.t("sky." + later)}), 22))
		_leaf.add_child(Paper.label(Words.t("journal.no_flag" if life.unread().is_empty() else "journal.flag"), 22, Paper.TEAL))
	for id: String in life.people:
		if not (life.people[id]["favour"] as Dictionary).is_empty():
			var f: Dictionary = Talk.favour(life, id)
			var r: HBoxContainer = Paper.row(12)
			r.add_child(Paper.picture(f["want"], 44))
			r.add_child(Paper.label("%s.  %s" % [Cast.one(id)["name"], Words.t("journal.favour", {"n": int(f["n"]), "name": Words.item(f["want"])})], 22))
			_leaf.add_child(r)


func _people() -> void:
	for id: String in Cast.all():
		if not life.person(id)["met"]:
			continue
		var q: Dictionary = Cast.one(id)
		var p: Dictionary = life.person(id)
		var head: HBoxContainer = Paper.row(18)
		head.add_child(Paper.label(q["name"], 27, Paper.CORAL))
		head.add_child(Paper.label(Words.t("friend.%d" % life.level(id)), 20, Paper.TEAL))
		_leaf.add_child(head)
		_leaf.add_child(Paper.long(q["about"], 960, 21))
		for i: int in mini((q["knows"] as Array).size(), life.level(id)):
			_leaf.add_child(Paper.long(q["knows"][i], 960, 19, Paper.SOFT))
		var liked: Array = (p["gifts"] as Array).filter(func(g: String) -> bool: return Talk.taste(id, g) in ["love", "like"])
		if not liked.is_empty():
			var r: HBoxContainer = Paper.row(8)
			for g: String in liked:
				r.add_child(Paper.picture(g, 46))
			_leaf.add_child(r)
	if _leaf.get_child_count() == 0:
		_leaf.add_child(Paper.label(Words.t("journal.nobody"), 22))


func _finds() -> void:
	var all: Array = Shelf.rows("items").filter(func(r: Dictionary) -> bool: return r["kind"] in ["water", "air", "ground"])
	var n: int = all.filter(func(r: Dictionary) -> bool: return life.finds.has(r["id"])).size()
	if lists:
		_leaf.add_child(Paper.label(Words.t("journal.found", {"n": n, "all": all.size()}), 24, Paper.CORAL))
	else:
		all = all.filter(func(r: Dictionary) -> bool: return life.finds.has(r["id"]))
		if all.is_empty():
			_leaf.add_child(Paper.label(Words.t("journal.no_finds"), 22))
	for r: Dictionary in all:
		var line: HBoxContainer = Paper.row(20)
		var p: TextureRect = Paper.picture(r["id"], 82)
		line.add_child(p)
		var two: VBoxContainer = Paper.column(2)
		if life.finds.has(r["id"]):
			two.add_child(Paper.label("%s   x %d" % [r["name"], int(life.finds[r["id"]]["n"])], 23))
			var when: String = Words.t("journal." + (r["kind"] as String))
			if r.has("hours"):
				when += ", " + (Words.t("journal.always") if int(r["hours"][1]) - int(r["hours"][0]) == 24 else Words.t("journal.when", {"from": "%02d:00" % int(r["hours"][0]), "to": "%02d:00" % int(r["hours"][1])}))
			two.add_child(Paper.label(when, 17, Paper.TEAL))
			two.add_child(Paper.long(" ".join(PackedStringArray((r["facts"] as Array).slice(0, int(life.finds[r["id"]]["n"])))) + ("  " + (r["joke"] as String) if int(life.finds[r["id"]]["n"]) > 3 else ""), 820, 18, Paper.SOFT))
		else:
			p.modulate = Color(0.0, 0.0, 0.0, 0.22 if Paper.style == "paper" else 0.75)
			two.add_child(Paper.label(Words.t("journal.unknown"), 21, Paper.SOFT))
			two.add_child(Paper.label(Words.t("journal." + (r["kind"] as String)), 17, Paper.SOFT))
		line.add_child(two)
		_leaf.add_child(line)


func _games() -> void:
	var wish: Array = life.finder.memory["wish"]
	_leaf.add_child(Paper.label(Words.t("journal.wish"), 24, Paper.CORAL))
	if wish.is_empty():
		_leaf.add_child(Paper.long(Words.t("journal.no_wish"), 960, 21))
	for id: String in wish:
		var g: Dictionary = life.finder.catalog.games[id]
		var line: HBoxContainer = Paper.row(20)
		var c: TextureRect = TextureRect.new()
		c.texture = load("res://art/covers/%s.png" % id)
		c.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		c.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		c.custom_minimum_size = Vector2(96, 128)
		line.add_child(c)
		var two: VBoxContainer = Paper.column(4)
		two.add_child(Paper.label(g["title"], 24))
		two.add_child(Paper.label(Words.t("letter.by", {"studio": g["studio"]}), 18, Paper.TEAL))
		two.add_child(Paper.long(g["line"], 800, 19, Paper.SOFT))
		line.add_child(two)
		_leaf.add_child(line)
