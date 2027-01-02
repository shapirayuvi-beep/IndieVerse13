class_name KindPage
extends Page
## A letter without a name: to whom, and then three sentences one picks. Closes with the id of whoever gets it

const PARTS: PackedStringArray = ["begin", "middle", "end"]

var _to: String = ""
var _lines: PackedStringArray = []
var _leaf: VBoxContainer


func _ready() -> void:
	open_paper(1060, 620, Paper.CORAL)
	_leaf = Paper.column(13)
	body.add_child(_leaf)
	_next()


func _next() -> void:
	empty(_leaf)
	if _to == "":
		_leaf.add_child(Paper.head(Words.t("kind.ask"), 32, Paper.CORAL))
		var grid: GridContainer = GridContainer.new()
		grid.columns = 3
		grid.add_theme_constant_override("h_separation", 14)
		grid.add_theme_constant_override("v_separation", 12)
		for id: String in Cast.all():
			grid.add_child(_choice(Cast.one(id)["name"], func() -> void:
				_to = id
				_turned(), 300, grid.get_child_count() == 0))
		_leaf.add_child(grid)
		return
	_leaf.add_child(Paper.label(Cast.one(_to)["name"] + ",", 27, Paper.TEAL))
	for l: String in _lines:
		_leaf.add_child(Paper.long(l, 920, 25))
	if _lines.size() < 3:
		_leaf.add_child(Paper.label(Words.t("kind." + PARTS[_lines.size()]), 20, Paper.SOFT))
		var all: Array = Feasts.one("letters")[PARTS[_lines.size()]]
		for i: int in all.size():
			_leaf.add_child(_choice(all[i], func() -> void:
				_lines.append(all[i])
				_turned(), 900, i == 0))
	else:
		_leaf.add_child(_choice(Words.t("kind.send"), func() -> void: shut(_to), 300, true))


func _turned() -> void:
	sounds.play("paper", -14.0, 1.15)
	_next()


func _choice(words: String, run: Callable, wide: float, first: bool) -> Button:
	var b: Button = Paper.button(words, run, 22)
	b.custom_minimum_size.x = wide
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	if first:
		b.grab_focus.call_deferred()
	return b
