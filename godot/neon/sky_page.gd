class_name SkyPage
extends Page
## The sky of our taste: every yes and every no to a game is a star. Stars of one kind of game make a figure, and its name tells what we like in them. Each star can be put out, then nobody here knows of it any more

const FIGURES: Dictionary[String, Array] = {          ## how their stars lie, from -1 to 1
	"cozy": [Vector2(0.0, -0.95), Vector2(0.45, -0.4), Vector2(0.38, 0.5), Vector2(-0.38, 0.5), Vector2(-0.45, -0.4), Vector2(0.0, 0.05)],
	"open": [Vector2(0.0, -0.9), Vector2(0.6, -0.2), Vector2(0.0, 0.45), Vector2(-0.6, -0.2), Vector2(0.28, 0.75), Vector2(-0.1, 1.0)],
	"pvp": [Vector2(-0.8, -0.8), Vector2(-0.1, 0.0), Vector2(0.7, 0.8), Vector2(0.8, -0.8), Vector2(0.15, 0.1), Vector2(-0.7, 0.8)],
	"puzzle": [Vector2(-0.75, -0.3), Vector2(-0.35, -0.7), Vector2(0.0, -0.25), Vector2(-0.4, 0.1), Vector2(0.5, 0.25), Vector2(0.9, 0.65)],
	"platformer": [Vector2(-0.35, -0.95), Vector2(-0.1, -0.25), Vector2(0.15, -0.9), Vector2(0.45, 0.1), Vector2(0.1, 0.7), Vector2(-0.6, 0.6)],
	"horror": [Vector2(0.0, -1.0), Vector2(0.16, -0.6), Vector2(0.18, 0.55), Vector2(0.6, 0.8), Vector2(-0.6, 0.8), Vector2(-0.18, 0.55)],
}
const PLACES: Dictionary[String, Vector2] = {"cozy": Vector2(0.20, 0.27), "open": Vector2(0.52, 0.20), "pvp": Vector2(0.84, 0.25), "puzzle": Vector2(0.17, 0.60), "platformer": Vector2(0.49, 0.57), "horror": Vector2(0.81, 0.60)}
const REACH: Vector2 = Vector2(0.075, 0.118)       ## how large a figure is
const FEELS: PackedStringArray = ["calm", "clever", "funny", "fast", "wander", "story", "scary"]

var stars: Array[Dictionary] = []       ## {"id", "at": 0 to 1, "how", "day", "genre", "i"}
var chosen: int = -1
var _sky: Control
var _card: HBoxContainer
var _t: float = 0.0


func _ready() -> void:
	var back: ColorRect = ColorRect.new()
	var m: ShaderMaterial = ShaderMaterial.new()
	m.shader = load("res://neon/shaders/taste_sky.gdshader")
	back.material = m
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	_sky = Control.new()
	_sky.set_anchors_preset(Control.PRESET_FULL_RECT)
	_sky.draw.connect(_paint)
	_sky.gui_input.connect(_clicked)
	add_child(_sky)
	var top: VBoxContainer = Paper.column(4)
	top.theme = Paper.look()
	top.position = Vector2(56, 36)
	top.add_child(Paper.label(Words.t("sky.title"), 32, Paper.CORAL))
	top.add_child(Paper.label(Words.t("sky.only"), 18, Paper.ON))
	add_child(top)
	var low: PanelContainer = PanelContainer.new()
	low.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	low.theme = Paper.look()
	low.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	low.offset_top = -176
	low.offset_bottom = -26
	low.offset_left = 56
	low.offset_right = -56
	add_child(low)
	_card = Paper.row(22)
	low.add_child(_card)
	sounds.play("whoosh", -18.0, 0.8)
	_learn()
	chosen = 0 if not stars.is_empty() else -1
	_tell()


func _learn() -> void:
	stars.clear()
	var all: Dictionary = life.finder.stars()
	var n: Dictionary[String, int] = {}
	var ids: Array = all.keys()
	ids.sort_custom(func(a: String, b: String) -> bool: return int(all[a]["day"]) < int(all[b]["day"]) or (int(all[a]["day"]) == int(all[b]["day"]) and a < b))
	for id: String in ids:
		if not life.finder.catalog.games.has(id):
			continue
		var genre: String = life.finder.catalog.games[id]["genre"]
		if not FIGURES.has(genre):
			continue
		var i: int = n.get(genre, 0)
		n[genre] = i + 1
		var round_: int = i / 6                        # more than six of a kind: a second, smaller figure inside the first
		var p: Vector2 = (FIGURES[genre][i % 6] as Vector2) * (1.0 / (1.0 + 0.6 * round_))
		stars.append({"id": id, "at": PLACES[genre] + p * REACH, "how": all[id]["how"], "day": int(all[id]["day"]), "genre": genre, "i": i})


## "The Slow Lantern": the kind of game gives the thing, what most of its stars feel like gives the word before it. Only what we liked counts, if there is any
func figure(genre: String) -> String:
	var mine: Array = stars.filter(func(s: Dictionary) -> bool: return s["genre"] == genre)
	var liked: Array = mine.filter(func(s: Dictionary) -> bool: return s["how"] == "wish")
	var best: String = ""
	var most: int = 0
	for f: String in FEELS:
		var n: int = (liked if not liked.is_empty() else mine).filter(func(s: Dictionary) -> bool: return f in life.finder.catalog.tags(s["id"])).size()
		if n > most:
			most = n
			best = f
	return Words.t("sky.name", {"adj": Words.t("sky.adj." + best) if best != "" else "", "fig": Words.t("sky.fig." + genre)}).replace("  ", " ")


func _process(dt: float) -> void:
	_t += dt
	_sky.queue_redraw()


func _paint() -> void:
	var z: Vector2 = _sky.size
	for genre: String in FIGURES:                     # what a figure will be one day, hardly to be seen
		for i: int in 6:
			var p: Vector2 = (PLACES[genre] + (FIGURES[genre][i] as Vector2) * REACH) * z
			_sky.draw_arc(p, 4.0, 0.0, TAU, 20, Color(0.7, 0.85, 1.0, 0.22), 1.2, true)
			if i < 5:
				_sky.draw_dashed_line(p, (PLACES[genre] + (FIGURES[genre][i + 1] as Vector2) * REACH) * z, Color(0.7, 0.85, 1.0, 0.13), 1.2, 5.0)
	var named: Dictionary[String, bool] = {}
	for s: Dictionary in stars:
		for o: Dictionary in stars:
			if o["genre"] == s["genre"] and o["i"] == int(s["i"]) + 1:
				_sky.draw_line((s["at"] as Vector2) * z, (o["at"] as Vector2) * z, Color(0.55, 0.9, 1.0, 0.75), 2.2, true)
	for i: int in stars.size():
		var s: Dictionary = stars[i]
		var at: Vector2 = (s["at"] as Vector2) * z
		var c: Color = Color(1.0, 0.80, 0.46) if s["how"] == "wish" else Color(0.50, 0.62, 1.0)
		var big: float = (10.0 if s["how"] == "wish" else 6.0) * (1.0 + 0.07 * sin(_t * 1.1 + i * 1.9))
		for k: int in 4:
			_sky.draw_circle(at, big * (1.0 + 1.1 * k), Color(c, 0.17 - 0.038 * k))
		if s["how"] == "wish":                          # what we liked shines with four long rays
			for d: Vector2 in [Vector2.RIGHT, Vector2.DOWN]:
				_sky.draw_line(at - d * big * 3.4, at + d * big * 3.4, Color(c, 0.35), 1.6, true)
		_sky.draw_circle(at, big * 0.72, c.lerp(Color.WHITE, 0.45))
		if i == chosen:
			_sky.draw_arc(at, 24.0 + sin(_t * 2.0) * 1.5, 0.0, TAU, 48, Paper.TEAL, 2.5, true)
		named[s["genre"]] = true
	for genre: String in named:
		var words: String = figure(genre)
		var font: Font = Paper.look().default_font if Paper.look().default_font else ThemeDB.fallback_font
		var size_: int = int(20 * Paper.big)
		var at: Vector2 = (PLACES[genre] + Vector2(0.0, 0.165)) * z
		_sky.draw_string(font, at - Vector2(font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x * 0.5, 0.0), words, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, Color(0.72, 0.86, 1.0, 0.8))


func _tell() -> void:
	empty(_card)
	if chosen < 0:
		_card.add_child(Paper.long(Words.t("sky.none"), 1000, 24, Paper.ON))
		return
	var s: Dictionary = stars[chosen]
	var game: Dictionary = life.finder.catalog.games[s["id"]]
	var c: TextureRect = TextureRect.new()
	c.texture = load("res://art/covers/%s.png" % s["id"])
	c.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	c.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	c.custom_minimum_size = Vector2(108, 144)
	_card.add_child(c)
	var two: VBoxContainer = Paper.column(5)
	two.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	two.add_child(Paper.label(game["title"], 27, Paper.CORAL))
	two.add_child(Paper.label(Words.t("sky.wish" if s["how"] == "wish" else "sky.no") + (Words.t("sky.when", {"date": Moments.date(s["day"])}) if int(s["day"]) > 0 else ""), 20, Paper.ON))
	two.add_child(Paper.label(Words.t("sky.how"), 17, Paper.TEAL))
	_card.add_child(two)
	var b: Button = Paper.button(Words.t("sky.out"), _out, 21)
	b.focus_mode = Control.FOCUS_NONE
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_card.add_child(b)


## it grows small and is gone; nobody remembers what was said
func _out() -> void:
	if chosen < 0:
		return
	life.finder.put_out(stars[chosen]["id"])
	sounds.play("pop", -14.0, 0.6)
	_learn()
	chosen = mini(chosen, stars.size() - 1)
	_tell()


func _clicked(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.is_pressed():
		for i: int in stars.size():
			if ((stars[i]["at"] as Vector2) * _sky.size).distance_to((e as InputEventMouseButton).position) < 30.0:
				_go(i)


func _go(i: int) -> void:
	chosen = i
	sounds.play("pop", -20.0, 1.5)
	_tell()


## the next star in this direction
func step(way: Vector2) -> void:
	var best: int = -1
	var least: float = INF
	for i: int in stars.size():
		var to: Vector2 = ((stars[i]["at"] as Vector2) - (stars[chosen]["at"] as Vector2)) * Vector2(1.78, 1.0)
		var on: float = to.dot(way)
		if i == chosen or on < 0.004:
			continue
		var far: float = on + 2.6 * absf(to.cross(way))
		if far < least:
			least = far
			best = i
	if best >= 0:
		_go(best)


func _input(e: InputEvent) -> void:
	super(e)
	for q: Array in [["left", Vector2.LEFT], ["right", Vector2.RIGHT], ["up", Vector2.UP], ["down", Vector2.DOWN]]:
		if e.is_action_pressed(q[0]):
			get_viewport().set_input_as_handled()
			if chosen >= 0:
				step(q[1])
	if e.is_action_pressed("away"):
		get_viewport().set_input_as_handled()
		_out()
