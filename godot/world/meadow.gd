class_name Meadow
extends Node3D
## Grass and flowers: thousands of small plants drawn as one thing for every 8 x 8 metres

const SQUARE: int = 8
const FLOWERS: Array[Color] = [Color(0.93, 0.45, 0.36), Color(0.98, 0.80, 0.30), Color(0.97, 0.95, 0.90), Color(0.62, 0.55, 0.90), Color(0.95, 0.62, 0.72)]

var map: LandMap
var thick: float = 1.0                 ## how dense, from the settings
var plants: int = 0
var bare: Array[Vector3] = []          ## round places without grass: x, z, radius


func _init(m: LandMap, density: float, keep_free: Array[Vector3]) -> void:
	map = m
	thick = density
	bare = keep_free
	name = "Meadow"


func _ready() -> void:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 7
	var tuft: ArrayMesh = _tuft()
	var bloom: ArrayMesh = _bloom()
	for k: int in range(0, map.deep, SQUARE):
		for i: int in range(0, map.wide, SQUARE):
			var grass: Array[Transform3D] = []
			var flowers: Array[Transform3D] = []
			var paints: Array[Color] = []
			for q: int in int(SQUARE * SQUARE * 9 * thick):
				var x: float = i + rng.randf() * SQUARE
				var z: float = k + rng.randf() * SQUARE
				var patch: float = _patch(x, z)
				if rng.randf() > 0.30 + 0.9 * patch or not _grows(x, z):
					continue
				var s: float = rng.randf_range(0.75, 1.2) * (0.75 + 0.55 * patch)
				grass.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.8, 1.25), s)), Vector3(x, map.height_at(x, z) - 0.02, z)))
			for q: int in 5:                                                      # flowers grow in little families
				var c: Vector2 = Vector2(i + rng.randf() * SQUARE, k + rng.randf() * SQUARE)
				if rng.randf() > 0.62:
					continue
				var paint: Color = FLOWERS[rng.randi() % FLOWERS.size()]
				for f: int in rng.randi_range(4, 10):
					var p: Vector2 = c + Vector2.from_angle(rng.randf() * TAU) * rng.randf() * 0.95
					if _grows(p.x, p.y):
						var s: float = rng.randf_range(0.85, 1.35)
						flowers.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s, s)), Vector3(p.x, map.height_at(p.x, p.y), p.y)))
						paints.append(paint.lightened(rng.randf() * 0.18))
			_plant(tuft, "grass", grass, [])
			_plant(bloom, "petal", flowers, paints)


func _patch(x: float, z: float) -> float:
	return clampf(0.5 + 0.5 * sin(x * 0.62 + 1.7 * sin(z * 0.41)) * cos(z * 0.55 + 1.3 * sin(x * 0.37)), 0.0, 1.0)


func _grows(x: float, z: float) -> bool:
	if map.path_at(x, z) > 0.30 or map.sand_at(x, z) > 0.34 or map.shore_at(x, z) > 0.0 or map.height_at(x, z) < -0.03 or map.normal_at(x, z).y < 0.93:
		return false
	for b: Vector3 in bare:
		if Vector2(x - b.x, z - b.y).length_squared() < b.z * b.z:
			return false
	for w: Rect2 in map.walls:
		if w.grow(0.1).has_point(Vector2(x, z)):
			return false
	return true


func _plant(mesh: Mesh, shader: String, at: Array[Transform3D], paints: Array[Color]) -> void:
	if at.is_empty():
		return
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = not paints.is_empty()
	mm.mesh = mesh
	mm.instance_count = at.size()
	for i: int in at.size():
		mm.set_instance_transform(i, at[i])
		if not paints.is_empty():
			mm.set_instance_custom_data(i, paints[i].srgb_to_linear())
	var n: MultiMeshInstance3D = MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = Art.paint(shader)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.extra_cull_margin = Art.FAR_FALL
	add_child(n, true)
	plants += at.size()


## takes the plants away where something is put down later
func clear(square: Rect2) -> void:
	_clear(func(p: Vector2) -> bool: return square.has_point(p), square.grow(0.1))


func clear_round(at: Vector2, r: float) -> void:
	_clear(func(p: Vector2) -> bool: return p.distance_to(at) < r, Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0))


func _clear(gone: Callable, near: Rect2) -> void:
	for n: MultiMeshInstance3D in find_children("*", "MultiMeshInstance3D", false, false):
		var box: AABB = n.multimesh.get_aabb()
		if not Rect2(box.position.x, box.position.z, box.size.x, box.size.z).intersects(near):
			continue
		for i: int in n.multimesh.instance_count:
			var t: Transform3D = n.multimesh.get_instance_transform(i)
			if gone.call(Vector2(t.origin.x, t.origin.z)):
				n.multimesh.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * 0.0001), t.origin - Vector3(0, 0.5, 0)))


## five bent blades
static func _tuft() -> ArrayMesh:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for b: int in 5:
		var a: float = TAU * b / 5.0 + 0.4 * sin(b * 7.0)
		var out: Vector3 = Vector3(cos(a), 0, sin(a))
		var side: Vector3 = Vector3(-out.z, 0, out.x)
		var tall: float = 0.20 + 0.07 * sin(b * 3.7)
		var foot: Vector3 = out * 0.045
		var mid: Vector3 = foot + out * 0.045 + Vector3.UP * tall * 0.6
		var tip: Vector3 = foot + out * 0.135 + Vector3.UP * tall
		var w: float = 0.026
		var v: Array[Vector3] = [foot - side * w, foot + side * w, mid - side * w * 0.8, mid + side * w * 0.8, tip]
		for i: int in [0, 1, 2, 1, 3, 2, 2, 3, 4]:
			st.set_uv(Vector2(0.5, 0.0 if i < 2 else (0.6 if i < 4 else 1.0)))
			st.add_vertex(v[i])
	return st.commit()


## a stem, two leaves, five round petals and a yellow heart
static func _bloom() -> ArrayMesh:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var green: Color = Color(0.13, 0.33, 0.07)
	var tri: Callable = func(a: Vector3, b: Vector3, c: Vector3, col: Color, la: float, lb: float, up: float) -> void:
		for q: Array in [[a, la], [b, lb], [c, lb]]:
			st.set_color(col)
			st.set_uv(Vector2(q[1], up))
			st.add_vertex(q[0])
	for r: float in [0.0, PI / 2.0]:
		var s: Vector3 = Vector3(cos(r), 0, sin(r)) * 0.009
		tri.call(-s, s, Vector3(0, 0.235, 0), green, 0.6, 1.0, 0.5)
	for r: float in [0.7, 3.6]:
		var o: Vector3 = Vector3(cos(r), 0, sin(r))
		var s: Vector3 = Vector3(-o.z, 0, o.x) * 0.03
		tri.call(Vector3(0, 0.03, 0), o * 0.06 + Vector3(0, 0.09, 0) + s, o * 0.06 + Vector3(0, 0.09, 0) - s, green, 0.6, 1.0, 0.3)
		tri.call(o * 0.12 + Vector3(0, 0.12, 0), o * 0.06 + Vector3(0, 0.09, 0) - s, o * 0.06 + Vector3(0, 0.09, 0) + s, green, 1.0, 0.9, 0.3)
	var top: Vector3 = Vector3(0, 0.235, 0)
	for p: int in 5:
		var a: float = TAU * p / 5.0
		var o: Vector3 = Vector3(cos(a), 0, sin(a))
		var s: Vector3 = Vector3(-o.z, 0, o.x)
		var ring: Array[Vector3] = [top + o * 0.012, top + o * 0.042 + s * 0.030 + Vector3(0, 0.014, 0), top + o * 0.072 + s * 0.020 + Vector3(0, 0.020, 0), top + o * 0.072 - s * 0.020 + Vector3(0, 0.020, 0), top + o * 0.042 - s * 0.030 + Vector3(0, 0.014, 0)]
		for i: int in [1, 2, 3]:
			tri.call(ring[0], ring[i], ring[i + 1], Color.WHITE, 0.45, 1.0, 1.0)
	for p: int in 6:
		var a: float = TAU * p / 6.0
		var b: float = TAU * (p + 1) / 6.0
		tri.call(top + Vector3(0, 0.024, 0), top + Vector3(cos(a), 0.4, sin(a)) * 0.020, top + Vector3(cos(b), 0.4, sin(b)) * 0.020, Color(0.92, 0.52, 0.06), 1.1, 0.8, 1.0)
	return st.commit()
