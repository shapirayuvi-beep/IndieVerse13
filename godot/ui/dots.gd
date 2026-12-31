class_name Dots
extends Control
## A heading in letters of points of light, the same letters as on the signs of the city. Only for words whose every letter is known; Paper.head() looks after that

static var _letters: Dictionary = {}

var plate: bool = false
var _cells: Array[Vector2i] = []
var _wide: int = 0
var _dot: float = 4.0
var _paint: Color


static func knows(text: String) -> bool:
	if _letters.is_empty():
		_letters = (JSON.parse_string(FileAccess.get_file_as_string("res://neon/signs.json")) as Dictionary)["letters"]
	for l: String in text.to_upper():
		if not _letters.has(l):
			return false
	return text != ""


func _init(text: String, size_: float, paint: Color) -> void:
	_paint = paint
	_dot = maxf(2.0, roundf(size_ * 0.145))
	knows(text)
	for l: String in text.to_upper():
		var rows: Array = _letters.get(l, _letters[" "])
		for y: int in rows.size():
			for x: int in (rows[y] as String).length():
				if rows[y][x] == "x":
					_cells.append(Vector2i(_wide + x, y))
		_wide += (rows[0] as String).length() + 1
	custom_minimum_size = Vector2((_wide - 1) * _dot, 6.0 * _dot)
	size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	if plate:
		draw_set_transform(Vector2(_dot * 2.0, 0.0))
		# the first screen: a sign with all its lamps, most of them out
		var r: Rect2 = Rect2(-Vector2.ONE * _dot * 2.0, Vector2((_wide + 3) * _dot, 9.0 * _dot))
		for i: int in 4:
			draw_colored_polygon(Paper.smooth(r.grow(2.0 + i * 5.0), 18.0 + i * 4.0), Color(_paint, 0.035))
		draw_colored_polygon(Paper.smooth(r, 16.0), Color(0.07, 0.04, 0.13, 0.88))
		var edge: PackedVector2Array = Paper.smooth(r.grow(-3.0), 14.0)
		edge.append(edge[0])
		draw_polyline(edge, Color(_paint, 0.7), 2.0, true)
		for x: int in range(-1, _wide):
			for y: int in range(-1, 6):
				_lamp(Vector2i(x, y), Color(_paint, 0.07), 0.40)
	for c: Vector2i in _cells:
		_lamp(c, Color(_paint, 0.13), 0.95)
	for c: Vector2i in _cells:
		_lamp(c, _paint.lightened(0.15), 0.46)


func _lamp(c: Vector2i, paint: Color, r: float) -> void:
	draw_circle((Vector2(c) + Vector2.ONE * 0.5) * _dot, r * _dot, paint, true, -1.0, _dot > 5.0)
