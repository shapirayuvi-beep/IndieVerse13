class_name SignPage
extends Page
## "What shall it say over your door?" The sign changes while we type. Closes with true when we want to keep it

signal changed

var _line: LineEdit
var _knows: String = ""


func _ready() -> void:
	_knows = "".join(PackedStringArray((JSON.parse_string(FileAccess.get_file_as_string("res://neon/signs.json"))["letters"] as Dictionary).keys()))
	open_paper(620, 400, Paper.CORAL)
	(get_child(0) as ColorRect).color.a = 0.0
	var mid: CenterContainer = get_child(1)
	mid.set_anchors_preset(Control.PRESET_LEFT_WIDE)
	mid.offset_left = 40
	mid.offset_right = 660
	body.add_child(Paper.long(Words.t("sign.ask"), 500, 26))
	_line = LineEdit.new()
	_line.text = life.me["sign"]["words"]
	_line.max_length = NeonHouse.LONGEST
	_line.add_theme_font_size_override("font_size", int(30 * Paper.big))
	_line.add_theme_color_override("font_color", Paper.INK)
	_line.add_theme_color_override("caret_color", Paper.CORAL)
	var s: StyleBoxFlat = StyleBoxFlat.new()
	s.bg_color = Paper.FIELD
	s.set_corner_radius_all(12)
	s.set_content_margin_all(10)
	_line.add_theme_stylebox_override("normal", s)
	var f: StyleBoxFlat = s.duplicate()
	f.border_color = Paper.CORAL
	f.set_border_width_all(3)
	_line.add_theme_stylebox_override("focus", f)
	_line.text_changed.connect(_typed)
	_line.text_submitted.connect(func(_t: String) -> void: shut(true))
	body.add_child(_line)
	var r: HBoxContainer = Paper.row(10)
	for k: String in NeonHouse.INKS:
		var b: Button = Paper.button("", _ink.bind(k))
		var n: StyleBoxFlat = StyleBoxFlat.new()
		n.bg_color = Color(NeonHouse.INKS[k])
		n.set_corner_radius_all(24)
		for q: String in ["normal", "hover", "pressed"]:
			b.add_theme_stylebox_override(q, n)
		b.custom_minimum_size = Vector2(50, 46)
		r.add_child(b)
	body.add_child(r)
	body.add_child(Paper.label(Words.t("sign.how"), 17, Paper.SOFT))
	body.add_child(Paper.button(Words.t("sign.done"), func() -> void: shut(true), 24))
	_line.grab_focus.call_deferred()
	_line.caret_column = _line.text.length()


## only letters that the tubes can make
func _typed(t: String) -> void:
	var out: String = ""
	for c: String in t.to_upper():
		if c in _knows:
			out += c
	if out != t:
		var at: int = _line.caret_column
		_line.text = out
		_line.caret_column = mini(at, out.length())
	life.me["sign"]["words"] = out
	sounds.play("pop", -18.0, 1.4)
	changed.emit()


func _ink(k: String) -> void:
	life.me["sign"]["ink"] = k
	sounds.play("pop", -14.0)
	changed.emit()
