class_name PocketsPage
extends Page
## Twenty places. Opened with Tab, or by somebody who would like to know what we have got for them (then it closes with the thing)

var giving: bool = false
var _name: Label
var _line: Label
var _go: Button
var _grid: GridContainer
var _at: int = 0


func _ready() -> void:
	open_paper(880, 600)
	if not giving:
		back_key = "pockets"
	var head: HBoxContainer = Paper.row()
	var t: Control = Paper.head(Words.t("talk.what_gift" if giving else "pockets"), 32)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(t)
	head.add_child(Paper.label(Words.t("pockets.of", {"n": life.pockets.slots.size()}), 20, Paper.SOFT))
	body.add_child(head)
	_grid = GridContainer.new()
	_grid.columns = 7
	_grid.add_theme_constant_override("h_separation", 9)
	_grid.add_theme_constant_override("v_separation", 9)
	body.add_child(_grid)
	_name = Paper.label("", 25, Paper.CORAL)
	_line = Paper.long("", 760, 20)
	_line.custom_minimum_size.y = 56
	body.add_child(_name)
	body.add_child(_line)
	if not giving:
		body.add_child(Paper.label(Words.t("pockets.how"), 17, Paper.SOFT))
	_fill()


func _fill() -> void:
	empty(_grid)
	for i: int in Pockets.PLACES:
		var has: bool = i < life.pockets.slots.size()
		var b: Button = Paper.button("", _press.bind(i))
		b.custom_minimum_size = Vector2(98, 86)
		b.focus_entered.connect(_show.bind(i))
		if has:
			var s: Dictionary = life.pockets.slots[i]
			var p: TextureRect = Paper.picture(s["id"], 70)
			p.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 7)
			b.add_child(p)
			if int(s["n"]) > 1:
				var n: Label = Paper.label(str(int(s["n"])), 19)
				n.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 6)
				b.add_child(n)
		_grid.add_child(b)
	(_grid.get_child(clampi(_at, 0, Pockets.PLACES - 1)) as Button).grab_focus.call_deferred()


func _show(i: int) -> void:
	_at = i
	var has: bool = i < life.pockets.slots.size()
	var it: Dictionary = Shelf.one("items", life.pockets.slots[i]["id"]) if has else {}
	_name.text = it["name"] if has else ""
	_line.text = it["got"] if has else Words.t("pockets.empty")


func _press(i: int) -> void:
	if i >= life.pockets.slots.size():
		return
	var id: String = life.pockets.slots[i]["id"]
	if giving:
		shut(id)
		return
	life.pockets.take(id)
	sounds.play("rustle", -12.0)
	_fill()
