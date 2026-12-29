class_name Title
extends CanvasLayer
## The first thing one sees: the fire, the name, and three ways to go on. Gives "on", "new" or "leave"

signal chosen(how: String)

var sounds: Sounds
var told: String
var has_old: bool
var _list: VBoxContainer
var _sure: Label


func _init(s: Sounds, what: String, old: bool) -> void:
	sounds = s
	told = what
	has_old = old
	layer = 4


func _ready() -> void:
	var mid: VBoxContainer = Paper.column(10)
	mid.set_anchors_preset(Control.PRESET_CENTER_LEFT)
	mid.offset_left = 110
	mid.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(mid)
	var name_: Label = Paper.label(Words.t("title"), 132, Paper.CREAM)
	name_.add_theme_color_override("font_shadow_color", Color(0.12, 0.08, 0.12, 0.45))
	name_.add_theme_constant_override("shadow_offset_y", 5)
	mid.add_child(name_)
	var line: Label = Paper.label(Words.t("title.line"), 27, Paper.CREAM)
	line.add_theme_color_override("font_shadow_color", Color(0.12, 0.08, 0.12, 0.6))
	line.add_theme_constant_override("shadow_offset_y", 2)
	mid.add_child(line)
	var gap: Control = Control.new()
	gap.custom_minimum_size.y = 26
	mid.add_child(gap)
	_sure = Paper.long("", 430, 20)
	_list = Paper.column(12)
	var p: Paper = Paper.new(Paper.CREAM, Vector2(34, 28), 22.0)
	p.tape = Color(Paper.GOLD, 0.8)
	p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	p.add_child(_list)
	mid.add_child(p)
	_fill()


func _fill() -> void:
	var rows: Array[Array] = []
	if has_old:
		rows.append(["title.go_on", chosen.emit.bind("on")])
	rows.append(["title.new", _ask if has_old else chosen.emit.bind("new")])
	rows.append(["title.leave", chosen.emit.bind("leave")])
	_show(Words.t("title." + told) if told != "" else "", rows)


## a village is never put aside by one wrong key
func _ask() -> void:
	_show(Words.t("title.sure"), [["title.no", _fill], ["title.yes", chosen.emit.bind("new")]])


func _show(text: String, rows: Array[Array]) -> void:
	Page.empty(_list)
	if text != "":
		_list.add_child(Paper.long(text, 400, 19, Paper.SOFT))
	for i: int in rows.size():
		var b: Button = Paper.button(Words.t(rows[i][0]), func() -> void:
			sounds.play("pop", -14.0)
			(rows[i][1] as Callable).call(), 27)
		b.custom_minimum_size.x = 400
		_list.add_child(b)
		if i == 0:
			b.grab_focus.call_deferred()
