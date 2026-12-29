class_name Hints
extends CanvasLayer
## The little paper cards on the screen: the hour, what E would do here, a line somebody says, the keys

const INK: Color = Color(0.24, 0.20, 0.17)
const PAPER: Color = Color(0.985, 0.955, 0.885, 0.95)

var _hour: Label
var _act: Label
var _say: Label
var _help: Label
var _until: float = 0.0


func _ready() -> void:
	_hour = _card(Control.PRESET_TOP_LEFT, Vector2(28, 24), 24)
	_help = _card(Control.PRESET_BOTTOM_LEFT, Vector2(28, -24), 18)
	_help.text = "WASD  walk      Shift  run      E  do\nQ R  turn      C  three heights      T  later in the day      H  hide this"
	_act = _card(Control.PRESET_CENTER_BOTTOM, Vector2(0, -190), 22)
	_say = _card(Control.PRESET_CENTER_BOTTOM, Vector2(0, -118), 26)
	act("")
	_say.get_parent_control().hide()


func _process(_dt: float) -> void:
	if _until > 0.0 and Time.get_ticks_msec() / 1000.0 > _until:
		_until = 0.0
		_say.get_parent_control().hide()


func hour(h: float) -> void:
	var part: String = "Night" if h < 5.0 or h >= 21.0 else ("Dawn" if h < 8.0 else ("Morning" if h < 11.0 else ("Midday" if h < 15.0 else ("Afternoon" if h < 18.0 else "Dusk"))))
	_hour.text = "%02d:%02d   %s" % [int(h), int(fmod(h, 1.0) * 60.0), part]


func act(text: String) -> void:
	_act.text = "E   " + text
	_act.get_parent_control().visible = text != ""


func say(text: String) -> void:
	_say.text = text
	_say.get_parent_control().show()
	_until = Time.get_ticks_msec() / 1000.0 + 1.8 + text.length() * 0.055


func flip_help() -> void:
	_help.get_parent_control().visible = not _help.get_parent_control().visible


func _card(where: Control.LayoutPreset, shift: Vector2, size: int) -> Label:
	var p: PanelContainer = PanelContainer.new()
	var s: StyleBoxFlat = StyleBoxFlat.new()
	s.bg_color = PAPER
	s.set_corner_radius_all(20)
	s.set_content_margin_all(12)
	s.content_margin_left = 22
	s.content_margin_right = 22
	s.shadow_color = Color(0.15, 0.10, 0.08, 0.22)
	s.shadow_size = 7
	s.shadow_offset = Vector2(0, 3)
	p.add_theme_stylebox_override("panel", s)
	add_child(p)
	p.set_anchors_preset(where)
	p.grow_horizontal = Control.GROW_DIRECTION_BOTH if where == Control.PRESET_CENTER_BOTTOM else Control.GROW_DIRECTION_END
	p.grow_vertical = Control.GROW_DIRECTION_END if where == Control.PRESET_TOP_LEFT else Control.GROW_DIRECTION_BEGIN
	p.offset_left = shift.x
	p.offset_right = shift.x
	p.offset_top = shift.y
	p.offset_bottom = shift.y
	var l: Label = Label.new()
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", INK)
	p.add_child(l)
	return l
