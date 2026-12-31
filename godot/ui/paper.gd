class_name Paper
extends PanelContainer
## A cut piece of paper: edges that are not quite straight, a soft shadow, a little grain. Everything on the screen lies on one.

static var style: String = "paper"      ## "paper" on the meadow, "glass" in the city: a pane of light. Set by use(), before the first page is made
static var INK: Color
static var SOFT: Color
static var CREAM: Color                ## the sheet itself
static var ON: Color                   ## words on a coloured piece, or right on the picture
static var CORAL: Color
static var TEAL: Color
static var GOLD: Color
static var WOOD: Color
static var TAG: Color                  ## the piece with a name on it
static var NOTE: Color
static var FIELD: Color                ## where one types
static var KEYS: Array[Color] = []     ## a button: resting, under the hand, pressed, out of use
const LOOKS: Dictionary[String, Array] = {
	"paper": [Color(0.24, 0.20, 0.17), Color(0.45, 0.38, 0.32), Color(0.985, 0.955, 0.885), Color(0.985, 0.955, 0.885), Color(0.90, 0.42, 0.33), Color(0.22, 0.50, 0.52), Color(0.93, 0.70, 0.28), Color(0.70, 0.50, 0.32), Color(0.90, 0.42, 0.33), Color(0.99, 0.90, 0.68), Color(1, 1, 1, 0.7),
		Color(0.93, 0.87, 0.76), Color(0.93, 0.70, 0.28), Color(0.90, 0.42, 0.33), Color(0.93, 0.89, 0.81, 0.5)],
	"glass": [Color(0.96, 0.94, 1.0), Color(0.76, 0.73, 0.90), Color(0.085, 0.065, 0.175, 0.90), Color(1.0, 0.97, 0.93), Color(1.0, 0.56, 0.74), Color(0.50, 0.92, 0.97), Color(1.0, 0.77, 0.45), Color(0.10, 0.07, 0.20, 0.90), Color(0.58, 0.15, 0.42, 0.97), Color(0.23, 0.13, 0.20, 0.90), Color(0.03, 0.02, 0.08, 0.75),
		Color(0.21, 0.17, 0.38, 0.95), Color(0.43, 0.26, 0.60, 1.0), Color(0.74, 0.28, 0.52, 1.0), Color(0.16, 0.13, 0.28, 0.55)],
}

static var big: float = 1.0            ## size of all text, from the settings
static var _theme: Theme

static func _static_init() -> void:
	use("paper")


## every colour of the pages at once
static func use(style_: String) -> void:
	style = style_
	_theme = null
	var c: Array = LOOKS[style]
	INK = c[0]
	SOFT = c[1]
	CREAM = c[2]
	ON = c[3]
	CORAL = c[4]
	TEAL = c[5]
	GOLD = c[6]
	WOOD = c[7]
	TAG = c[8]
	NOTE = c[9]
	FIELD = c[10]
	KEYS.assign(c.slice(11))


var colour: Color
var tape: Color = Color.TRANSPARENT
var round_: float = 18.0


func _init(paint: Color = Paper.CREAM, inside: Vector2 = Vector2(24, 14), corner: float = 18.0) -> void:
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
	if style == "glass":
		_pane()
	else:
		_sheet()


## a pane of light: dark glass, lighter towards the top, a thin bright edge from cyan to pink, a soft glow round it
func _pane() -> void:
	if minf(size.x, size.y) < 6.0:
		return
	var r: Rect2 = Rect2(Vector2.ZERO, size)
	var corner: float = minf(round_, minf(size.x, size.y) * 0.5 - 0.5)
	var strong: float = clampf(size.y / 260.0, 0.35, 1.0)
	for i: int in 5:
		draw_colored_polygon(smooth(r.grow(1.0 + i * 2.6 * strong), corner + i * 2.0), Color(0.42, 0.25, 0.85, 0.045))
	var p: PackedVector2Array = smooth(r, corner)
	var fill: PackedColorArray = []
	var edge: PackedColorArray = []
	for q: Vector2 in p:
		var y: float = q.y / maxf(size.y, 1.0)
		fill.append(Color(colour.lightened(0.10 * (1.0 - y)), colour.a))
		edge.append(Color(0.42, 0.92, 1.0, 0.95).lerp(Color(1.0, 0.45, 0.78, 0.95), clampf(q.x / maxf(size.x, 1.0) * 0.6 + y * 0.4, 0.0, 1.0)))
	draw_polygon(p, fill)
	p.append(p[0])
	edge.append(edge[0])
	var wide: PackedColorArray = []
	for c: Color in edge:
		wide.append(Color(c, 0.16))
	draw_polyline_colors(p, wide, 6.0, true)
	draw_polyline_colors(p, edge, 1.6, true)
	if tape.a > 0.0:                        # a small bar of light holds it, where the paper has its tape
		var m: Vector2 = Vector2(size.x * 0.5, 0.0)
		for i: int in 3:
			draw_colored_polygon(smooth(Rect2(m - Vector2(46 + i * 4, 3 + i * 3), Vector2(92 + i * 8, 6 + i * 6)), 3.0 + i * 3), Color(tape, [0.95, 0.25, 0.12][i]))


static func smooth(r: Rect2, corner: float) -> PackedVector2Array:
	corner = minf(corner, minf(r.size.x, r.size.y) * 0.5 - 0.2)
	var out: PackedVector2Array = []
	for c: int in 4:
		var mid: Vector2 = r.position + Vector2(corner if c in [2, 3] else r.size.x - corner, corner if c in [0, 3] else r.size.y - corner)
		for i: int in 8:
			out.append(mid + Vector2.from_angle(-PI / 2 + PI / 2 * (c + i / 7.0)) * corner)
	return out


func _sheet() -> void:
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
	l.set_meta("own", size_)
	l.add_theme_font_size_override("font_size", int(size_ * big))
	l.add_theme_color_override("font_color", paint)
	return l


## what is always on the screen follows when the size of the letters is changed
static func again(root: Node) -> void:
	for l: Node in root.find_children("*", "Label", true, false):
		if l.has_meta("own"):
			(l as Label).add_theme_font_size_override("font_size", int(int(l.get_meta("own")) * big))
	for p: Node in root.find_children("*", "PanelContainer", true, false):
		if p.get_parent() == root:
			(p as Control).size = Vector2.ZERO


## a heading: points of light in the city, big letters on paper
static func head(text: String, size_: int, paint: Color = INK) -> Control:
	return Dots.new(text, size_ * big, paint) if style == "glass" and Dots.knows(text) else label(text, size_, paint)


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
	t.texture = Shelf.icon(id)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(side, side)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


static func look() -> Theme:
	if _theme:
		return _theme
	_theme = Theme.new()
	for q: Array in [["normal", KEYS[0]], ["hover", KEYS[1]], ["focus", Color.TRANSPARENT], ["pressed", KEYS[2]], ["disabled", KEYS[3]]]:
		var s: StyleBoxFlat = StyleBoxFlat.new()
		s.bg_color = q[1]
		s.set_corner_radius_all(16)
		s.content_margin_left = 20
		s.content_margin_right = 20
		s.content_margin_top = 9
		s.content_margin_bottom = 9
		if q[0] == "focus":
			s.draw_center = false
			s.border_color = CORAL if style == "paper" else TEAL
			s.set_border_width_all(4 if style == "paper" else 3)
		elif style == "glass":
			s.border_color = Color(0.62, 0.52, 1.0, 0.45)
			s.set_border_width_all(1)
		_theme.set_stylebox(q[0], "Button", s)
	for q: String in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		_theme.set_color(q, "Button", INK)
	_theme.set_color("font_disabled_color", "Button", Color(INK, 0.4))
	if style == "glass":
		for q: Array in [["slider", "HSlider", KEYS[0], 4], ["grabber_area", "HSlider", TEAL, 4], ["grabber_area_highlight", "HSlider", TEAL, 4], ["scroll", "VScrollBar", KEYS[3], 4], ["grabber", "VScrollBar", SOFT, 4], ["grabber_highlight", "VScrollBar", TEAL, 4], ["grabber_pressed", "VScrollBar", TEAL, 4]]:
			var s: StyleBoxFlat = StyleBoxFlat.new()
			s.bg_color = q[2]
			s.set_corner_radius_all(q[3])
			s.set_content_margin_all(q[3])
			_theme.set_stylebox(q[0], q[1], s)
		var l: StyleBoxLine = StyleBoxLine.new()
		l.color = Color(TEAL, 0.45)
		_theme.set_stylebox("separator", "HSeparator", l)
	return _theme


static func row(gap: int = 12) -> HBoxContainer:
	var b: HBoxContainer = HBoxContainer.new()
	b.add_theme_constant_override("separation", gap)
	return b


static func column(gap: int = 10) -> VBoxContainer:
	var b: VBoxContainer = VBoxContainer.new()
	b.add_theme_constant_override("separation", gap)
	return b
