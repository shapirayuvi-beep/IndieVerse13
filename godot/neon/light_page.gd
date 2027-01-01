class_name LightPage
extends Page
## "Which colour shall your light have?" The house changes while we choose

signal changed(i: int)

var colours: Array[Color] = []
var colour: int = 0
var _word: Label
var _was: int = 0


func _ready() -> void:
	open_paper(560, 330, Paper.CORAL)
	(get_child(0) as ColorRect).color.a = 0.0
	var mid: CenterContainer = get_child(1)
	mid.set_anchors_preset(Control.PRESET_LEFT_WIDE)
	mid.offset_right = 660
	body.add_child(Paper.long(Words.t("light.ask"), 440, 26))
	var r: HBoxContainer = Paper.row(14)
	for i: int in colours.size():
		var b: Button = Paper.button("", _choose.bind(i))
		var s: StyleBoxFlat = StyleBoxFlat.new()
		s.bg_color = colours[i]
		s.set_corner_radius_all(32)
		var f: StyleBoxFlat = s.duplicate()
		f.set_border_width_all(4)
		f.border_color = Color.WHITE
		b.add_theme_stylebox_override("normal", s)
		for k: String in ["hover", "pressed", "focus"]:
			b.add_theme_stylebox_override(k, f)
		b.custom_minimum_size = Vector2(64, 64)
		r.add_child(b)
		if i == colour:
			b.grab_focus.call_deferred()
	body.add_child(r)
	_word = Paper.label("", 21, Paper.SOFT)
	body.add_child(_word)
	body.add_child(Paper.button(Words.t("light.done"), func() -> void: shut(colour), 26))
	_was = colour
	_choose(colour)


func _choose(i: int) -> void:
	colour = i
	_word.text = Words.pages("light.names")[i]
	sounds.play("pop", -14.0, 0.9 + 0.08 * i)
	changed.emit(i)


func _input(e: InputEvent) -> void:
	if e.is_action_pressed("leave"):
		get_viewport().set_input_as_handled()
		shut(_was)
