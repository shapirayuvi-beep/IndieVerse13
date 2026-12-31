class_name Welcome
extends Page
## "Who are you?": name, village, kind of body, coat and scarf. The traveller in the world changes while we choose

signal changed

var who: Traveller                     ## whose bodies and dyes one can choose from
var _name: LineEdit
var _place: LineEdit


func _ready() -> void:
	open_paper(620, 700, Paper.CORAL)
	(get_child(0) as ColorRect).color.a = 0.0
	var mid: CenterContainer = get_child(1)
	mid.set_anchors_preset(Control.PRESET_LEFT_WIDE)
	mid.offset_left = 40
	mid.offset_right = 660
	_name = _line("welcome.name", "welcome.name.none", life.me["name"], func(t: String) -> void: life.me["name"] = t)
	_place = _line("welcome.village", "welcome.village.none", life.me["village"], func(t: String) -> void: life.me["village"] = t)
	body.add_child(Paper.label(Words.t("welcome.kind"), 19, Paper.SOFT))
	var kinds: HBoxContainer = Paper.row(8)
	for k: String in who.kinds():
		kinds.add_child(Paper.button(Words.t("welcome.kind." + k), _choose.bind("kind", k), 18))
	body.add_child(kinds)
	_dyes("coat", who.dyes(false))
	_dyes("scarf", who.dyes(true))
	var gap: Control = Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(gap)
	body.add_child(Paper.button(Words.t("welcome.done"), _done, 26))
	_name.grab_focus.call_deferred()


func _line(key: String, none: String, now: String, write: Callable) -> LineEdit:
	body.add_child(Paper.label(Words.t(key), 19, Paper.SOFT))
	var e: LineEdit = LineEdit.new()
	e.text = now
	e.placeholder_text = Words.t(none)
	e.max_length = 14
	e.add_theme_font_size_override("font_size", int(26 * Paper.big))
	e.add_theme_color_override("font_color", Paper.INK)
	e.add_theme_color_override("font_placeholder_color", Color(Paper.SOFT, 0.5))
	e.add_theme_color_override("caret_color", Paper.CORAL)
	var s: StyleBoxFlat = StyleBoxFlat.new()
	s.bg_color = Paper.FIELD
	s.set_corner_radius_all(12)
	s.set_content_margin_all(10)
	e.add_theme_stylebox_override("normal", s)
	var f: StyleBoxFlat = s.duplicate()
	f.border_color = Paper.CORAL
	f.set_border_width_all(3)
	e.add_theme_stylebox_override("focus", f)
	e.text_changed.connect(write)
	e.text_submitted.connect(func(_t: String) -> void: e.find_next_valid_focus().grab_focus())
	body.add_child(e)
	return e


func _dyes(what: String, all: Array[Color]) -> void:
	body.add_child(Paper.label(Words.t("welcome." + what), 19, Paper.SOFT))
	var r: HBoxContainer = Paper.row(8)
	for i: int in all.size():
		var b: Button = Paper.button("", _choose.bind(what, i))
		var s: StyleBoxFlat = StyleBoxFlat.new()
		s.bg_color = all[i]
		s.set_corner_radius_all(22)
		b.add_theme_stylebox_override("normal", s)
		b.add_theme_stylebox_override("hover", s)
		b.add_theme_stylebox_override("pressed", s)
		b.custom_minimum_size = Vector2(52, 46)
		r.add_child(b)
	body.add_child(r)


func _choose(what: String, to: Variant) -> void:
	life.me[what] = to
	sounds.play("pop", -14.0)
	changed.emit()


func _done() -> void:
	for q: Array in [["name", "welcome.name.none"], ["village", "welcome.village.none"]]:
		life.me[q[0]] = (life.me[q[0]] as String).strip_edges()
		if life.me[q[0]] == "":
			life.me[q[0]] = Words.t(q[1])
	shut()


func _input(e: InputEvent) -> void:
	if e.is_action_pressed("leave"):
		get_viewport().set_input_as_handled()
