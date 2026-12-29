class_name Paper
extends PanelContainer
## A cut piece of paper: edges that are not quite straight, a soft shadow, a little grain. Everything on the screen lies on one.

const INK: Color = Color(0.24, 0.20, 0.17)
const SOFT: Color = Color(0.45, 0.38, 0.32)
const CREAM: Color = Color(0.985, 0.955, 0.885)
const CORAL: Color = Color(0.90, 0.42, 0.33)
const TEAL: Color = Color(0.22, 0.50, 0.52)
const GOLD: Color = Color(0.93, 0.70, 0.28)
const WOOD: Color = Color(0.70, 0.50, 0.32)

static var big: float = 1.0            ## size of all text, from the settings
static var _theme: Theme

var colour: Color = CREAM
var tape: Color = Color.TRANSPARENT
var round_: float = 18.0


func _init(paint: Color = CREAM, inside: Vector2 = Vector2(24, 14), corner: float = 18.0) -> void:
	colour = paint
	round_ = corner
	var s: StyleBoxEmpty = StyleBoxEmpty.new()
	s.content_margin_left = inside.x
	s.content_margin_right = inside.x
	s.content_margin_top = inside.y
	s.content_margin_bottom = inside.y
	add_theme_stylebox_override("panel", s)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	resized.connect(queue_redraw)


func _draw() -> void:
	var p: PackedVector2Array = outline(Rect2(Vector2.ZERO, size), minf(round_, size.y * 0.5))
	for i: int in 4:
		var s: PackedVector2Array = []
		for q: Vector2 in p:
			s.append(q + Vector2(0, 2 + i * 1.6) + (q - size * 0.5).normalized() * (i * 1.4 - 0.5))
		draw_colored_polygon(s, Color(0.12, 0.08, 0.05, 0.07))
	draw_colored_polygon(p, colour)
	p.append(p[0])
	draw_polyline(p, colour.darkened(0.10), 1.6, true)
	var dice: RandomNumberGenerator = RandomNumberGenerator.new()
	dice.seed = 9
	for i: int in int(size.x * size.y / 2600.0):
		var a: Vector2 = Vector2(dice.randf_range(12, maxf(13.0, size.x - 12)), dice.randf_range(8, maxf(9.0, size.y - 8)))
		draw_line(a, a + Vector2.from_angle(dice.randf() * TAU) * dice.randf_range(2, 6), Color(0.45, 0.33, 0.2, 0.07), 1.0, true)
	if tape.a > 0.0:
		draw_set_transform(Vector2(size.x * 0.5, 0), -0.03)
		draw_rect(Rect2(-46, -11, 92, 22), tape)
		draw_set_transform(Vector2.ZERO)


## a rectangle with round corners, cut by hand
static func outline(r: Rect2, corner: float) -> PackedVector2Array:
	var out: PackedVector2Array = []
	var way: PackedVector2Array = []
	for c: int in 4:
		var mid: Vector2 = r.position + Vector2(corner if c in [2, 3] else r.size.x - corner, corner if c in [0, 3] else r.size.y - corner)
		for i: int in 7:
			way.append(mid + Vector2.from_angle(-PI / 2 + PI / 2 * (c + i / 6.0)) * corner)
	way.append(way[0])
	for i: int in way.size() - 1:
		var n: int = maxi(1, int(way[i].distance_to(way[i + 1]) / 26.0))
		for k: int in n:
			var q: Vector2 = way[i].lerp(way[i + 1], float(k) / n)
			out.append(q + Vector2(sin(q.y * 0.043 + q.x * 0.011), sin(q.x * 0.037 + q.y * 0.017 + 1.0)) * 1.5)
	return out


static func label(text: String, size_: int = 22, paint: Color = INK) -> Label:
	var l: Label = Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", int(size_ * big))
	l.add_theme_color_override("font_color", paint)
	return l


## a label that breaks its lines
static func long(text: String, width: float, size_: int = 22, paint: Color = INK) -> Label:
	var l: Label = label(text, size_, paint)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = width
	return l


static func button(text: String, run: Callable, size_: int = 22) -> Button:
	var b: Button = Button.new()
	b.text = text
	b.theme = look()
	b.add_theme_font_size_override("font_size", int(size_ * big))
	b.pressed.connect(run)
	b.mouse_entered.connect(b.grab_focus)
	return b


static func picture(id: String, side: float) -> TextureRect:
	var t: TextureRect = TextureRect.new()
	t.texture = load("res://art/icons/%s.png" % id)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(side, side)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


static func look() -> Theme:
	if _theme:
		return _theme
	_theme = Theme.new()
	for q: Array in [["normal", Color(0.93, 0.87, 0.76)], ["hover", GOLD], ["focus", Color.TRANSPARENT], ["pressed", CORAL], ["disabled", Color(0.93, 0.89, 0.81, 0.5)]]:
		var s: StyleBoxFlat = StyleBoxFlat.new()
		s.bg_color = q[1]
		s.set_corner_radius_all(16)
		s.content_margin_left = 20
		s.content_margin_right = 20
		s.content_margin_top = 9
		s.content_margin_bottom = 9
		if q[0] == "focus":
			s.draw_center = false
			s.border_color = CORAL
			s.set_border_width_all(4)
		_theme.set_stylebox(q[0], "Button", s)
	for q: String in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		_theme.set_color(q, "Button", INK)
	_theme.set_color("font_disabled_color", "Button", Color(INK, 0.4))
	return _theme


static func row(gap: int = 12) -> HBoxContainer:
	var b: HBoxContainer = HBoxContainer.new()
	b.add_theme_constant_override("separation", gap)
	return b


static func column(gap: int = 10) -> VBoxContainer:
	var b: VBoxContainer = VBoxContainer.new()
	b.add_theme_constant_override("separation", gap)
	return b
