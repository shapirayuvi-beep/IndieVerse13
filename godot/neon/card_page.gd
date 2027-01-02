class_name CardPage
extends Page
## A card from a moment, turned so that one can read it: the picture, the day, a line, and the game that was talked about

var card: Dictionary
var folder: String


func _init(l: Life, s: Sounds, m: Dictionary, where: String) -> void:
	super(l, s)
	card = m
	folder = where


func _ready() -> void:
	open_paper(1120, 560, Paper.GOLD)
	var two: HBoxContainer = Paper.row(38)
	body.add_child(two)
	two.add_child(picture(card, folder, 620.0))
	var c: VBoxContainer = Paper.column(12)
	two.add_child(c)
	c.add_child(Paper.label(Moments.date(int(card["day"])), 21, Paper.TEAL))
	c.add_child(Paper.long(Moments.rows()[card["place"]]["card"], 340, 27))
	c.add_child(Paper.label(Words.t("album.with", {"name": Cast.one(card["host"])["name"]}), 21, Paper.CORAL))
	c.add_child(HSeparator.new())
	c.add_child(Paper.long(game_line(life, card), 340, 22))
	if card["why"] != "" and card["how"] != "wished":
		c.add_child(Paper.long(Words.t("card.why", {"why": card["why"]}), 340, 19, Paper.SOFT))
	var b: Button = Paper.button(Words.t("card.back"), func() -> void: shut(), 24)
	b.grab_focus.call_deferred()
	c.add_child(b)


static func game_line(l: Life, m: Dictionary) -> String:
	if not l.finder.catalog.games.has(m["game"]):
		return ""
	var title: Dictionary = {"game": l.finder.catalog.games[m["game"]]["title"], "name": Cast.one(m["host"])["name"]}
	var s: String = Words.t("album.game.own" if Cast.one(m["host"]).get("game", "") == m["game"] else "album.game", title)
	return s + (".  " + Words.t("album.wished") if m["game"] in l.finder.memory["wish"] else "")


## the photograph, or for a card that came by itself the cover of its game on a dark ground
static func picture(m: Dictionary, folder_: String, wide: float) -> Control:
	var t: TextureRect = TextureRect.new()
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(wide, wide * 9.0 / 16.0)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var file: String = folder_.path_join("cards").path_join(m["picture"])
	if m["picture"] != "" and FileAccess.file_exists(file):
		var i: Image = Image.load_from_file(file)
		if i and not i.is_empty():
			t.texture = ImageTexture.create_from_image(i)
			return t
	if ResourceLoader.exists("res://art/covers/%s.png" % m["game"]):
		t.texture = load("res://art/covers/%s.png" % m["game"])
	return t
