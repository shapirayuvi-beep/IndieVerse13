class_name Paths
extends RefCounted
## Where one can walk from one place to another, for everybody who is not moved by a hand

const FINE: float = 0.5
const WIDE: float = 0.30
const NOWHERE: Vector2i = Vector2i(-9999, -9999)

var map: LandMap
var _grid: AStarGrid2D = AStarGrid2D.new()


func _init(m: LandMap) -> void:
	map = m
	var a: Rect2 = m.area()
	_grid.region = Rect2i(Vector2i((a.position / FINE).round()), Vector2i((a.size / FINE).round()))
	_grid.cell_size = Vector2(FINE, FINE)
	_grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grid.update()
	refresh()


## after something was put on the map
func refresh() -> void:
	for k: int in _grid.region.size.y:
		for i: int in _grid.region.size.x:
			var c: Vector2i = _grid.region.position + Vector2i(i, k)
			var p: Vector2 = _place(c)
			_grid.set_point_solid(c, not is_open(p, WIDE))
			_grid.set_point_weight_scale(c, 1.0 if map.path_at(p.x, p.y) > 0.4 else 1.7)


## may somebody as wide as r stand here?
func is_open(p: Vector2, r: float) -> bool:
	if not map.ground(p, r):
		return false
	for s: Vector3 in map.stops:
		if Vector2(s.x - p.x, s.y - p.y).length_squared() < (s.z + r) * (s.z + r):
			return false
	for w: Rect2 in map.walls:
		if w.grow(r).has_point(p):
			return false
	return true


func way(from: Vector2, to: Vector2) -> PackedVector2Array:
	var a: Vector2i = _near(from)
	var b: Vector2i = _near(to)
	var out: PackedVector2Array = []
	if a == NOWHERE or b == NOWHERE:
		return out
	for c: Vector2i in _grid.get_id_path(a, b):
		out.append(_place(c))
	if out.is_empty():
		return out
	out[0] = from
	out.append(to)
	# straight where nothing is in the way, so that nobody walks like a chess piece
	var i: int = 0
	while i < out.size() - 2:
		if _straight(out[i], out[i + 2]):
			out.remove_at(i + 1)
			i = maxi(0, i - 1)
		else:
			i += 1
	return out


func can_reach(from: Vector2, to: Vector2) -> bool:
	var a: Vector2i = _near(from)
	var b: Vector2i = _near(to)
	return a != NOWHERE and b != NOWHERE and not _grid.get_id_path(a, b).is_empty()      # the way itself is not needed


func _straight(a: Vector2, b: Vector2) -> bool:
	var n: int = ceili(a.distance_to(b) / 0.2)
	for i: int in range(1, n):
		var p: Vector2 = a.lerp(b, float(i) / n)
		if not is_open(p, WIDE - 0.02):
			return false
	return a.distance_to(b) < 5.0


func _place(c: Vector2i) -> Vector2:
	return (Vector2(c) + Vector2(0.5, 0.5)) * FINE


## the nearest free cell; NOWHERE when there is none close by
func _near(p: Vector2) -> Vector2i:
	var c: Vector2i = Vector2i((p / FINE).floor())
	var best: Vector2i = NOWHERE
	var far: float = 3.2
	for k: int in range(-5, 6):
		for i: int in range(-5, 6):
			var q: Vector2i = c + Vector2i(i, k)
			if _grid.region.has_point(q) and not _grid.is_point_solid(q) and _place(q).distance_to(p) < far:
				far = _place(q).distance_to(p)
				best = q
	return best
