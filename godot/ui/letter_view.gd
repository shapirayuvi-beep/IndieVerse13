class_name LetterView
extends Page
## A letter with a game in it, and the four answers. Closes with "wish", "no" or "later"; "more" turns the card over and has then been said

var game: String
var why: String
var surprise: bool
var from: String = ""                  ## empty: the sender and the words of the letter that belongs to this game
var words: String = ""
var _right: VBoxContainer
var _more: bool = false


func _ready() -> void:
	open_paper(1060, 560, Paper.CORAL)
	var g: Dictionary = life.finder.catalog.games[game]
	var l: Dictionary = Shelf.one("letters", "letter-" + game)
	if from == "" and not l.is_empty():
		from = l["sender"]
		words = l["words"]
	var two: HBoxContainer = Paper.row(44)
	body.add_child(two)
	var left: Paper = Paper.new(Color(1, 1, 1) if Paper.style == "paper" else Paper.FIELD, Vector2(12, 12), 8.0)
	var cover: TextureRect = TextureRect.new()
	cover.texture = load("res://art/covers/%s.png" % game)
	cover.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	cover.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	cover.custom_minimum_size = Vector2(330, 440)
	left.add_child(cover)
	left.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	two.add_child(left)
	_right = Paper.column(12)
	_right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	two.add_child(_right)
	_fill(g)


func _fill(g: Dictionary) -> void:
	empty(_right)
	if not _more:
		_right.add_child(Paper.label(Words.t("letter.dear", {"name": life.me["name"], "village": life.me["village"]}), 19, Paper.SOFT))
		_right.add_child(Paper.long(words, 520, 23))
		var f: Label = Paper.label(from, 21, Paper.TEAL)
		_right.add_child(f)
		_right.add_child(HSeparator.new())
	var t: Label = Paper.long(g["title"], 520, 32, Paper.CORAL)
	_right.add_child(t)
	var price: float = g.get("price", 0.0)
	_right.add_child(Paper.label("%s      %s" % [Words.t("letter.by", {"studio": g["studio"]}), Words.t("letter.free") if price <= 0.0 else Words.t("letter.price", {"price": "%.2f" % price})], 19, Paper.SOFT))
	_right.add_child(Paper.long(g["line"], 520, 21))
	if _more:
		var tag: Callable = func(k: String) -> String: return ", ".join(PackedStringArray((g.get(k, []) as Array).map(func(q: String) -> String: return Words.t("tag." + q))))
		_right.add_child(Paper.label(Words.t("letter.length", {"length": tag.call("length")}), 20))
		_right.add_child(Paper.label(Words.t("letter.company", {"company": tag.call("company")}), 20))
		if float(g.get("rating", 0.0)) > 0.0:
			_right.add_child(Paper.label(Words.t("letter.stars", {"stars": g["rating"]}), 20))
		if g.get("hidden_gem", false):
			_right.add_child(Paper.label(Words.t("letter.gem"), 20, Paper.TEAL))
	if why != "":
		_right.add_child(Paper.long(why, 520, 20, Paper.TEAL))
	if surprise:
		_right.add_child(Paper.label(Words.t("letter.surprise"), 18, Paper.CORAL))
	if g.get("source") == "sample":
		_right.add_child(Paper.label(Words.t("letter.sample"), 15, Paper.SOFT))
	var gap: Control = Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_right.add_child(gap)
	var grid: GridContainer = GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 10)
	for q: String in ["wish", "more", "no", "later"]:
		if q == "more" and _more:
			continue
		var b: Button = Paper.button(Words.t("letter." + q), _said.bind(q, g), 21)
		b.custom_minimum_size.x = 254
		grid.add_child(b)
		if q == "wish":
			b.grab_focus.call_deferred()
	_right.add_child(grid)


func _said(how: String, g: Dictionary) -> void:
	life.finder.answer(game, how)
	if how == "more":
		_more = true
		sounds.play("paper", -12.0, 1.1)
		_fill(g)
		return
	sounds.play("got" if how == "wish" else "pop", -14.0)
	shut(how)


func _input(e: InputEvent) -> void:
	if e.is_action_pressed("leave"):
		get_viewport().set_input_as_handled()
		shut("later")
