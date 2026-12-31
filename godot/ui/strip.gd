class_name Strip
extends CanvasLayer
## The strip of paper on which somebody speaks: name on a tag, words that come one after the other, up to four answers.
##   var n: int = await strip.say("heron", "Hello!", ["Hello", "Not now"])          strip.close()

signal answered(n: int)

const FAST: float = 46.0               ## letters in a second

var sounds: Sounds
var open: bool = false
var asking: bool = false                ## somebody waits for an answer. When not, the keys belong to the page that lies over the strip
var _box: Control
var _paper: Paper
var _tag: Paper
var _name: Label
var _text: Label
var _more: Label
var _side: VBoxContainer
var _picture: TextureRect
var _shown: float = 0.0
var _hummed: int = 0
var _answers: PackedStringArray = []
var _hum: String = ""
var _pitch: float = 1.0


func _ready() -> void:
	layer = 5
	_box = Control.new()
	_box.set_anchors_preset(Control.PRESET_FULL_RECT)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_box)
	_paper = Paper.new(Paper.CREAM, Vector2(44, 34), 26.0)
	_paper.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_paper.offset_left = -500
	_paper.offset_right = 500
	_paper.offset_bottom = -34
	_paper.offset_top = -208
	_paper.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_box.add_child(_paper)
	var line: HBoxContainer = Paper.row(24)
	_paper.add_child(line)
	_picture = Paper.picture("letter", 104)
	line.add_child(_picture)
	_text = Paper.long("", 700, 27)
	_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	line.add_child(_text)
	_tag = Paper.new(Paper.TAG, Vector2(24, 7), 16.0)
	_tag.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_tag.offset_left = -466
	_tag.offset_bottom = -188
	_tag.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_tag.rotation = -0.02 if Paper.style == "paper" else 0.0
	_name = Paper.label("", 24, Paper.ON)
	_tag.add_child(_name)
	_box.add_child(_tag)
	_more = Paper.label("E", 20, Paper.CORAL)
	_more.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_more.offset_left = 452
	_more.offset_top = -78
	_box.add_child(_more)
	_side = Paper.column(9)
	_side.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_side.offset_right = 500
	_side.offset_left = 500
	_side.offset_bottom = -224
	_side.offset_top = -224
	_side.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_side.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_box.add_child(_side)
	_box.hide()


## who: a neighbour, or "" for nobody in particular. Gives the number of the answer, 0 when there was nothing to answer
func say(who: String, text: String, answers: PackedStringArray = [], picture: String = "") -> int:
	open = true
	_box.show()
	_tag.visible = who != ""
	if who != "":
		var q: Dictionary = Cast.one(who)
		_name.text = q["name"]
		_hum = "hum_" + (q["hum"] as String)
		_pitch = q["pitch"]
	_picture.visible = picture != ""
	if picture != "":
		_picture.texture = Shelf.icon(picture)
	_text.text = text
	_text.add_theme_font_size_override("font_size", int(27 * Paper.big))
	_text.visible_characters = 0
	_shown = 0.0
	_hummed = -9
	_answers = answers
	_more.hide()
	for c: Node in _side.get_children():
		c.queue_free()
	if who == "":
		_hum = ""
	asking = true
	var n: int = await answered
	return n


func close() -> void:
	open = false
	_box.hide()


## the name and the answers sit on the edge of the strip, however high it has grown
func _fit() -> void:
	var more: float = maxf(0.0, _paper.size.y - 174.0)
	_tag.offset_top = -188.0 - more - _tag.get_combined_minimum_size().y
	_tag.offset_bottom = -188.0 - more
	if Paper.style == "glass":
		_tag.offset_right = _tag.offset_left + _tag.get_combined_minimum_size().x
	_side.offset_top = -224.0 - more
	_side.offset_bottom = -224.0 - more


func _process(dt: float) -> void:
	if open:
		_fit()
	if not open or _text.visible_ratio >= 1.0:
		return
	_shown += dt * FAST
	var n: int = mini(int(_shown), _text.text.length())
	if n > 0 and _text.text[n - 1] in ".,!?" and n < _text.text.length():
		_shown -= dt * FAST * 0.82          # a breath
	_text.visible_characters = n
	if _hum != "" and n - _hummed >= 4 and _text.text[n - 1] != " ":
		_hummed = n
		var word: int = _text.text.substr(0, n).count(" ")
		var end: bool = _text.text.length() - n < 7
		var tune: float = [0, 2, 4, 2, 7, 4, 5, 2][(word * 5 + n / 9) % 8] + (3.0 if end and _text.text.ends_with("?") else (-3.0 if end else 0.0))
		sounds.play(_hum, -11.0, _pitch * pow(2.0, tune / 12.0), "Voices")
	if n >= _text.text.length():
		_all_there()


func _all_there() -> void:
	_text.visible_ratio = 1.0
	_more.visible = _answers.is_empty()
	for i: int in _answers.size():
		var b: Button = Paper.button(_answers[i], _answer.bind(i), 23)
		b.custom_minimum_size.x = 300
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		_side.add_child(b)
		if i == 0:
			b.grab_focus.call_deferred()


func _answer(n: int) -> void:
	if not asking or _text.visible_ratio < 1.0:
		return
	sounds.play("pop", -14.0)
	for c: Node in _side.get_children():
		c.queue_free()
	_answers = []
	asking = false
	answered.emit(n)


func _input(e: InputEvent) -> void:
	if not asking or not e.is_pressed() or e.is_echo():
		return
	var go: bool = e.is_action("act") or e.is_action("use") or e.is_action("ui_accept") or (e is InputEventMouseButton and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT)
	if _text.visible_ratio < 1.0:
		if go:
			get_viewport().set_input_as_handled()
			_all_there()
		return
	if _answers.is_empty():
		if go:
			get_viewport().set_input_as_handled()
			_answer(0)
	elif e is InputEventKey:
		var n: int = (e as InputEventKey).physical_keycode - KEY_1
		if n >= 0 and n < _answers.size():
			get_viewport().set_input_as_handled()
			_answer(n)
