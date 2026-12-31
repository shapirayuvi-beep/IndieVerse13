class_name LandMap
extends RefCounted
## The land as the rules see it: a flat map of square metres. The curve of the planet is only drawn (world/shaders/bend.gdshaderinc).
## Soft shapes come from the letters by blurring them, so that a hand-made text file gives round shores and cliffs.

const FINE: int = 4                    ## samples in a metre
const MARGIN: int = 8                  ## metres of sea bed kept round the map
const LEVEL: float = 2.0               ## height of one step of land
const SEA: float = -0.32               ## where the water stands
const BED: float = -1.5
const STEEPEST: float = 1.1            ## nobody walks up more than this

var wide: int = 0
var deep: int = 0
var rows: PackedStringArray = []
var nx: int = 0
var nz: int = 0
var height: PackedFloat32Array = []
var path: PackedFloat32Array = []
var sand: PackedFloat32Array = []
var shore: PackedFloat32Array = []     ## metres to the nearest land, 0 on land
var stops: Array[Vector3] = []         ## round things in the way: x, z, radius
var people: Array[Vector3] = []        ## the same for those who walk about; they move their own entry
var walls: Array[Rect2] = []           ## square things in the way


static func from_file(file: String) -> LandMap:
	return from_text(FileAccess.get_file_as_string(file))


static func from_text(text: String) -> LandMap:
	var m: LandMap = LandMap.new()
	m.rows = text.strip_edges().replace("\r", "").split("\n")
	m.deep = m.rows.size()
	m.wide = m.rows[0].length()
	for r: String in m.rows:
		assert(r.length() == m.wide, "every line of a map is as long as the first")
	m.nx = (m.wide + 2 * MARGIN) * FINE + 1
	m.nz = (m.deep + 2 * MARGIN) * FINE + 1
	m._shape()
	return m


func cell(x: float, z: float) -> String:
	var i: int = floori(x)
	var k: int = floori(z)
	if i < 0 or k < 0 or i >= wide or k >= deep:
		return "~"
	return rows[k][i]


## the part of the map one may ask about
func area() -> Rect2:
	return Rect2(0.0, 0.0, wide, deep)


## where the water stands
func water() -> float:
	return SEA


## is there dry ground that is not too steep?
func ground(p: Vector2, _r: float) -> bool:
	return floor_at(p.x, p.y) >= SEA + 0.12 and (normal_at(p.x, p.y).y >= 0.72 or floor_at(p.x, p.y) != height_at(p.x, p.y))


func height_at(x: float, z: float) -> float:
	return _sample(height, x, z)


## where feet stand: the boards of a bridge lie over the water
func floor_at(x: float, z: float) -> float:
	var h: float = height_at(x, z)
	return maxf(h, 0.06) if _bridge(x, z) else h


func shore_at(x: float, z: float) -> float:
	return _sample(shore, x, z)


func path_at(x: float, z: float) -> float:
	return _sample(path, x, z)


func sand_at(x: float, z: float) -> float:
	return _sample(sand, x, z)


func normal_at(x: float, z: float) -> Vector3:
	var e: float = 1.0 / FINE
	return Vector3(height_at(x - e, z) - height_at(x + e, z), 2.0 * e, height_at(x, z - e) - height_at(x, z + e)).normalized()


## may someone as wide as r come from one place to the other?
func can_go(from: Vector2, to: Vector2, r: float) -> bool:
	for s: Vector3 in stops + people:
		var was: float = Vector2(s.x, s.y).distance_to(from)
		var now: float = Vector2(s.x, s.y).distance_to(to)
		if now < s.z + r and now < was:
			return false
	for w: Rect2 in walls:
		var big: Rect2 = w.grow(r)
		if big.has_point(to) and not big.has_point(from):
			return false
	var here: float = floor_at(from.x, from.y)
	for d: Vector2 in [Vector2.ZERO, Vector2(r, 0), Vector2(-r, 0), Vector2(0, r), Vector2(0, -r)]:
		var p: Vector2 = to + d
		var h: float = floor_at(p.x, p.y)
		if h < water() + 0.10:
			return false
		if absf(h - here) > STEEPEST * maxf(0.16, p.distance_to(from)):
			return false
	return true


## one step; along a wall we slide instead of stopping
func step(from: Vector2, move: Vector2, r: float) -> Vector2:
	if move.length_squared() < 1e-12:
		return from
	if can_go(from, from + move, r):
		return from + move
	for turn: float in [0.35, -0.35, 0.75, -0.75, 1.2, -1.2]:
		var m: Vector2 = move.rotated(turn) * cos(turn)
		if can_go(from, from + m, r):
			return from + m
	for s: Vector3 in stops + people:                                      # head on against a tree: round it, on the side we are nearer to
		var out: Vector2 = from - Vector2(s.x, s.y)
		if out.length() < s.z + r + move.length() and out.dot(move) < 0.0:
			var m: Vector2 = out.orthogonal().normalized() * move.length() * 0.6
			if m.dot(move) < 0.0:
				m = -m
			if can_go(from, from + m, r):
				return from + m
	return from


func _bridge(x: float, z: float) -> bool:
	return cell(x, z) == "=" or (cell(x, z) == "," and (cell(x - 0.7, z) == "=" or cell(x + 0.7, z) == "="))


# ------------------------------------------------------------------ from letters to soft shapes
func _shape() -> void:
	var land: PackedFloat32Array = _soft("~=", true)
	var up: PackedFloat32Array = _soft("^4", false)
	var ramp: PackedFloat32Array = _soft("1234", false)
	path = _soft(",1234", false)
	sand = _soft("s", false)
	var n: int = nx * nz
	height.resize(n)
	var low: Dictionary[String, float] = {"1": 0.25, "2": 0.75, "3": 1.25, "4": 1.75}
	var slope: PackedFloat32Array = _soft_of(func(c: String) -> float: return low.get(c, 2.0 if c == "^" else 0.0) as float)
	for i: int in n:
		var h: float = smoothstep(0.30, 0.70, up[i]) * LEVEL
		h = lerpf(h, slope[i], smoothstep(0.34, 0.60, ramp[i]))
		var l: float = land[i]
		var beach: float = smoothstep(0.08, 0.40, sand[i])                 # a bank of turf drops, a beach leans into the water
		h = lerpf(BED, h, lerpf(smoothstep(0.12, 0.74, l), clampf((l + 0.10) / 1.08, 0.0, 1.0), beach))
		height[i] = h
	_far_from_shore()


func _soft(letters: String, not_these: bool) -> PackedFloat32Array:
	return _soft_of(func(c: String) -> float: return 1.0 if letters.contains(c) != not_these else 0.0)


## a smooth sheet over the letters (a cubic B-spline, first along the lines and then across)
func _soft_of(value: Callable) -> PackedFloat32Array:
	var w: int = wide + 2 * MARGIN
	var d: int = deep + 2 * MARGIN
	var known: Dictionary[String, float] = {}
	var a: PackedFloat32Array = []
	a.resize(w * d)
	for k: int in d:
		for i: int in w:
			var c: String = cell(i - MARGIN + 0.5, k - MARGIN + 0.5)
			if not known.has(c):
				known[c] = value.call(c)
			a[k * w + i] = known[c]
	var b: PackedFloat32Array = _spread(a, w, d, nx)               # w -> nx
	b = _turn(b, nx, d)
	b = _spread(b, d, nx, nz)
	return _turn(b, nz, nx)


static func _spread(a: PackedFloat32Array, w: int, d: int, n: int) -> PackedFloat32Array:
	var out: PackedFloat32Array = []
	out.resize(n * d)
	for j: int in n:
		var x: float = float(j) / FINE - 0.5
		var i: int = floori(x)
		var t: float = x - i
		var u: float = 1.0 - t
		var w0: float = u * u * u / 6.0
		var w1: float = (3.0 * t * t * t - 6.0 * t * t + 4.0) / 6.0
		var w3: float = t * t * t / 6.0
		var w2: float = 1.0 - w0 - w1 - w3
		var i0: int = clampi(i - 1, 0, w - 1)
		var i1: int = clampi(i, 0, w - 1)
		var i2: int = clampi(i + 1, 0, w - 1)
		var i3: int = clampi(i + 2, 0, w - 1)
		for k: int in d:
			var q: int = k * w
			out[k * n + j] = a[q + i0] * w0 + a[q + i1] * w1 + a[q + i2] * w2 + a[q + i3] * w3
	return out


static func _turn(a: PackedFloat32Array, w: int, d: int) -> PackedFloat32Array:
	var out: PackedFloat32Array = []
	out.resize(w * d)
	for k: int in d:
		for i: int in w:
			out[i * d + k] = a[k * w + i]
	return out


## for every place in the water, how far the land is (two sweeps, good to a few centimetres)
func _far_from_shore() -> void:
	shore.resize(nx * nz)
	var s: float = 1.0 / FINE
	var g: float = s * 1.41421
	for i: int in shore.size():
		var under: float = SEA - height[i]
		shore[i] = 0.0 if under <= 0.0 else (under * 0.45 if under < 0.35 else 99.0)
	for k: int in range(1, nz):
		for i: int in range(1, nx - 1):
			var q: int = k * nx + i
			shore[q] = minf(shore[q], minf(minf(shore[q - 1], shore[q - nx]) + s, minf(shore[q - nx - 1], shore[q - nx + 1]) + g))
	for k: int in range(nz - 2, -1, -1):
		for i: int in range(nx - 2, 0, -1):
			var q: int = k * nx + i
			shore[q] = minf(shore[q], minf(minf(shore[q + 1], shore[q + nx]) + s, minf(shore[q + nx + 1], shore[q + nx - 1]) + g))


func _sample(a: PackedFloat32Array, x: float, z: float) -> float:
	var u: float = clampf((x + MARGIN) * FINE, 0.0, nx - 1.001)
	var v: float = clampf((z + MARGIN) * FINE, 0.0, nz - 1.001)
	var i: int = int(u)
	var k: int = int(v)
	var q: int = k * nx + i
	return lerpf(lerpf(a[q], a[q + 1], u - i), lerpf(a[q + nx], a[q + nx + 1], u - i), v - k)
