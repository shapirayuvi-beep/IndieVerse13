class_name NeonJournal
extends Journal
## The handheld: today, the year, the album, the compass, and what the book always had. Closes with what we want to do: {"go"}, {"wants"}, {"sky"}

const ASKS: Array[String] = ["calm clever funny fast wander story scary any", "short long any", "solo friends any"]
const HEADS: PackedStringArray = ["ask", "time", "who"]
const CARDS: int = 40                  ## so many pictures are loaded, the newest first

var city: NeonWorld
var folder: String
var _wants: PackedStringArray = []
var _scroll: ScrollContainer


func _init(l: Life, s: Sounds, w: NeonWorld, where: String) -> void:
	super(l, s)
	city = w
	folder = where
	lists = false


func tabs() -> PackedStringArray:
	return ["today", "year", "album", "compass", "games", "people", "finds"]


func how() -> String:
	return "journal.how.neon"


func _ready() -> void:
	super()
	_scroll = _leaf.get_parent()
	_scroll.follow_focus = true


func _turn(to: int) -> void:
	_wants = []
	super(to)
	if _scroll:
		_scroll.scroll_vertical = 0


func _input(e: InputEvent) -> void:
	super(e)
	if (e.is_action_pressed("up", true) or e.is_action_pressed("down", true)) and get_viewport().gui_get_focus_owner() == null:       # nothing to choose here: the keys move the page
		get_viewport().set_input_as_handled()
		_scroll.scroll_vertical += 90 if e.is_action_pressed("down", true) else -90


func _choice(words: String, run: Callable, first: bool = false) -> Button:
	var b: Button = Paper.button(words, run, 22)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	b.custom_minimum_size.x = 420
	_leaf.add_child(b)
	if first:
		b.grab_focus.call_deferred()
	return b


# ------------------------------------------------------------------ today
func _today() -> void:
	_leaf.add_child(Paper.head("%s,  %s" % [Moments.date(life.day), Words.t("sky." + sky)], 30, Paper.CORAL))
	var feast: String = Feasts.today(life)
	if feast != "":
		_leaf.add_child(Paper.long(Words.t("today.feast", {"name": Feasts.one(feast)["name"]}), 960, 24, Paper.GOLD))
	var open: Array = Moments.open(life)
	var now: Dictionary = Moments.book(life)["now"]
	var first: bool = true
	if not now.is_empty() and now["lived"]:
		_leaf.add_child(Paper.long(Words.t("today.lived", {"name": Cast.one(now["host"])["name"]}), 960, 23, Paper.TEAL))
	for m: Dictionary in open:
		if m == now:
			_leaf.add_child(Paper.long(NeonMoment.words(m), 960, 25))
			_choice(Words.t("today.go"), func() -> void: shut({"go": m}), first)
		else:
			if m == open[0] or open[0] == now and m == open[1]:
				_leaf.add_child(Paper.label(Words.t("today.wait"), 20, Paper.SOFT))
			_choice("%s,  %s" % [Cast.one(m["host"])["name"], Words.t("place." + (m["place"] as String))], func() -> void: shut({"go": m}), first)
		first = false
	if open.is_empty():
		_leaf.add_child(Paper.long(Words.t("today.none"), 960, 22))


# ------------------------------------------------------------------ the year: season and festivals, as we like them
func _year() -> void:
	_leaf.add_child(Paper.head(Words.t("year.now", {"season": Words.t("season." + Season.NAMES[Season.strongest(Season.of(life))])}), 28, Paper.CORAL))
	_leaf.add_child(Paper.long(Words.t("year.how"), 960, 20, Paper.SOFT))
	var mine: String = life.settings.get("season", "")
	for s: String in [""] + Array(Season.NAMES):
		var b: Button = _choice(("●  " if s == mine else "○  ") + (Words.t("year.real") if s == "" else Words.t("season." + s)), _season.bind(s), s == mine)
		b.custom_minimum_size.y = 40
	_choice(Words.t("year.south", {"how": Words.t("year.yes" if life.settings.get("south", false) else "year.no")}), func() -> void:
		life.settings["south"] = not life.settings.get("south", false)
		_again())
	_leaf.add_child(Paper.label(Words.t("year.feasts"), 25, Paper.CORAL))
	var now: String = Feasts.today(life)
	for r: Dictionary in Feasts.rows():
		_leaf.add_child(Paper.label(r["name"], 25, Paper.GOLD))
		_leaf.add_child(Paper.long(r["about"], 960, 20))
		_leaf.add_child(Paper.label(Words.t("year.on") if now == r["id"] else Words.t("year.next", {"date": Moments.date(Feasts.next(r["id"], life.day))}), 19, Paper.TEAL))
		_choice(Words.t("year.stop" if now == r["id"] else "year.celebrate"), func() -> void:
			Feasts.choose(life, "" if now == r["id"] else r["id"])
			sounds.play("friend", -14.0)
			_again())


func _season(s: String) -> void:
	life.settings["season"] = s
	sounds.play("rustle", -14.0)
	_again()


## the same page once more, and we stay where we were on it
func _again() -> void:
	var at: int = _leaf.get_children().find(get_viewport().gui_get_focus_owner())
	var y: int = _scroll.scroll_vertical
	super._turn(tab)
	await get_tree().process_frame
	_scroll.scroll_vertical = y
	if at >= 0 and at < _leaf.get_child_count() and _leaf.get_child(at) is Button:
		(_leaf.get_child(at) as Button).grab_focus()


# ------------------------------------------------------------------ the album
func _album() -> void:
	var cards: Array = (Moments.book(life)["cards"] as Array).duplicate()
	cards.reverse()
	if cards.is_empty():
		_leaf.add_child(Paper.long(Words.t("album.none"), 960, 23))
	var grid: GridContainer = GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 26)
	grid.add_theme_constant_override("v_separation", 24)
	_leaf.add_child(grid)
	for m: Dictionary in cards.slice(0, CARDS):
		var c: VBoxContainer = Paper.column(4)
		c.add_child(CardPage.picture(m, folder, 312.0))
		c.add_child(Paper.label(Moments.date(int(m["day"])), 17, Paper.TEAL))
		c.add_child(Paper.long(Moments.rows()[m["place"]]["card"] if m["lived"] else "%s  %s" % [Words.t("place." + (m["place"] as String)), Words.t("album.not")], 312, 19))
		c.add_child(Paper.label(Words.t("album.with", {"name": Cast.one(m["host"])["name"]}), 17, Paper.CORAL))
		c.add_child(Paper.long(CardPage.game_line(life, m), 312, 17, Paper.SOFT))
		grid.add_child(c)


# ------------------------------------------------------------------ the compass: three questions, then it takes us there
func _compass() -> void:
	if _wants.size() == ASKS.size():
		_leaf.add_child(Paper.head(Words.t("journal.compass"), 30, Paper.CORAL))
		for i: int in _wants.size():
			_leaf.add_child(Paper.label(Words.t("compass." + _wants[i]), 24, Paper.TEAL))
		_choice(Words.t("compass.go"), func() -> void: shut({"wants": Array(_wants).filter(func(w: String) -> bool: return w != "any")}), true)
		return
	_leaf.add_child(Paper.head(Words.t("compass." + HEADS[_wants.size()]), 30, Paper.CORAL))
	var all: PackedStringArray = ASKS[_wants.size()].split(" ")
	for w: String in all:
		_choice(Words.t("compass." + w), func() -> void:
			_wants.append(w)
			sounds.play("paper", -14.0, 1.15)
			empty(_leaf)
			_compass(), w == all[0])


# ------------------------------------------------------------------ games, with the way to our own sky
func _games() -> void:
	_choice(Words.t("act.sky"), func() -> void: shut({"sky": true}), true)
	super()
