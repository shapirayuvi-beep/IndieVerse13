class_name Hud
extends CanvasLayer
## What lies on the screen while we walk about: hour and sky, one small note, a wooden label at the thing itself, the tool in the hand, what we have just found

var eye: Eye
var _hour: Label
var _note_paper: Paper
var _note: Label
var _sign: Paper
var _sign_text: Label
var _tool: Paper
var _tool_line: HBoxContainer
var _help: Paper
var _stack: VBoxContainer
var _dark: ColorRect
var _middle: Label
var talking: bool = false               ## the strip of paper needs the lower part of the screen
var _wants_help: bool = true
var _bubbles: Dictionary[String, Paper] = {}


func _ready() -> void:
	layer = 2
	_hour = Paper.label("", 23)
	_card(Control.PRESET_TOP_LEFT, Vector2(26, 22)).add_child(_hour)
	_note_paper = _card(Control.PRESET_TOP_LEFT, Vector2(26, 86))
	_note_paper.colour = Paper.NOTE
	_note = Paper.label("", 20)
	_note_paper.add_child(_note)
	_note_paper.hide()
	_help = _card(Control.PRESET_BOTTOM_LEFT, Vector2(26, -22))
	_help.add_child(Paper.label(Words.t("help"), 17, Paper.SOFT))
	_tool = _card(Control.PRESET_BOTTOM_RIGHT, Vector2(-26, -22))
	_tool_line = Paper.row(12)
	_tool.add_child(_tool_line)
	_tool.hide()
	_sign = Paper.new(Paper.WOOD, Vector2(18, 8), 12.0)
	_sign_text = Paper.label("", 21, Paper.ON)
	_sign.add_child(_sign_text)
	add_child(_sign)
	_sign.hide()
	_stack = Paper.column(8)
	_stack.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_stack.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_stack.offset_top = 26
	add_child(_stack)
	var top: CanvasLayer = CanvasLayer.new()
	top.layer = 9
	add_child(top)
	_dark = ColorRect.new()
	_dark.color = Color(0.07, 0.08, 0.14, 0.0)
	_dark.set_anchors_preset(Control.PRESET_FULL_RECT)
	_dark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(_dark)
	_middle = Paper.long("", 900, 30, Paper.ON)
	_middle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_middle.set_anchors_preset(Control.PRESET_CENTER)
	_middle.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_middle.grow_vertical = Control.GROW_DIRECTION_BOTH
	_middle.modulate.a = 0.0
	top.add_child(_middle)


func _card(where: Control.LayoutPreset, shift: Vector2) -> Paper:
	var p: Paper = Paper.new(Paper.CREAM, Vector2(22, 10), 16.0)
	add_child(p)
	p.set_anchors_preset(where)
	p.grow_horizontal = Control.GROW_DIRECTION_BEGIN if where == Control.PRESET_BOTTOM_RIGHT else Control.GROW_DIRECTION_END
	p.grow_vertical = Control.GROW_DIRECTION_END if where == Control.PRESET_TOP_LEFT else Control.GROW_DIRECTION_BEGIN
	p.offset_left = shift.x
	p.offset_right = shift.x
	p.offset_top = shift.y
	p.offset_bottom = shift.y
	return p


func hour(h: float, sky: String) -> void:
	var text: String = "%02d:%02d   %s,  %s" % [int(h), int(fmod(h, 1.0) * 60.0), Words.t("part." + Clock.part(h)), Words.t("sky." + sky)]
	if _hour.text != text:
		_hour.text = text
		(_hour.get_parent() as Control).size = Vector2.ZERO


func note(text: String) -> void:
	if _note.text == text:
		return
	_note.text = text
	_note_paper.size = Vector2.ZERO
	_note_paper.visible = text != ""
	if text != "":
		_note_paper.modulate.a = 0.0
		create_tween().tween_property(_note_paper, "modulate:a", 1.0, 0.6)


## the wooden label at a thing; "" hides it
func sign_at(text: String, at: Vector3, key: String = "E   ") -> void:
	_sign.visible = text != ""
	if text == "":
		return
	if _sign_text.text != key + text:
		_sign_text.text = key + text
		_sign.size = Vector2.ZERO
	_sign.position = (eye.on_screen(at) - Vector2(_sign.size.x * 0.5, _sign.size.y)).clamp(Vector2(10, 10), get_viewport().get_visible_rect().size - _sign.size - Vector2(10, 10))


func tool(id: String) -> void:
	for c: Node in _tool_line.get_children():
		_tool_line.remove_child(c)
		c.queue_free()
	_tool.visible = id != ""
	if id != "":
		_tool_line.add_child(Paper.picture(id, 46))
		var two: VBoxContainer = Paper.column(0)
		two.add_child(Paper.label(Words.t("tool." + id), 21))
		two.add_child(Paper.label(Words.t("tool.how." + id), 15, Paper.SOFT))
		_tool_line.add_child(two)
		_tool.size = Vector2.ZERO
		_tool.offset_left = -26
		_tool.offset_top = -22


func _process(_dt: float) -> void:
	_help.visible = _wants_help and not talking
	_tool.modulate.a = 0.0 if talking else 1.0


func flip_help() -> void:
	_wants_help = not _wants_help


func help(on: bool) -> void:
	_wants_help = on


## a small paper at the top that goes away by itself
func tell(text: String, picture: String = "", long_: float = 2.8) -> void:
	var p: Paper = Paper.new(Paper.CREAM, Vector2(20, 7), 14.0)
	var r: HBoxContainer = Paper.row(10)
	if picture != "":
		r.add_child(Paper.picture(picture, 40))
	r.add_child(Paper.label(text, 21))
	p.add_child(r)
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_stack.add_child(p)
	while _stack.get_child_count() > 3:
		var old: Node = _stack.get_child(0)
		_stack.remove_child(old)
		old.queue_free()
	p.modulate.a = 0.0
	var t: Tween = p.create_tween()
	t.tween_property(p, "modulate:a", 1.0, 0.2)
	t.tween_interval(long_)
	t.tween_property(p, "modulate:a", 0.0, 0.5)
	t.tween_callback(p.queue_free)


## words over somebody's head, for what they say to each other; "" takes them away
func bubble(who: String, text: String, at: Vector3) -> void:
	if text == "":
		if _bubbles.has(who):
			_bubbles[who].queue_free()
			_bubbles.erase(who)
		return
	if not _bubbles.has(who):
		var p: Paper = Paper.new(Paper.CREAM, Vector2(18, 8), 16.0)
		p.add_child(Paper.label(text, 19))
		add_child(p)
		_bubbles[who] = p
	var b: Paper = _bubbles[who]
	var l: Label = b.get_child(0)
	if l.text != text:
		l.text = text
		b.size = Vector2.ZERO
	b.position = (eye.on_screen(at) - Vector2(b.size.x * 0.5, b.size.y)).clamp(Vector2(10, 10), get_viewport().get_visible_rect().size - b.size - Vector2(10, 10))


## the picture goes dark; words may stand on it
func dark(on: bool, seconds: float, words: String = "") -> void:
	if words != "":
		_middle.text = words
	var t: Tween = create_tween().set_parallel()
	t.tween_property(_dark, "color:a", 1.0 if on else 0.0, seconds)
	t.tween_property(_middle, "modulate:a", 1.0 if on and words != "" else 0.0, seconds)
	await t.finished
