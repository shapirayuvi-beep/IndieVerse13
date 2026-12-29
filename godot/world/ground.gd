class_name Ground
extends Node3D
## Land and water of a LandMap, in squares of 16 x 16 metres so that what is not seen is not drawn

const SQUARE: int = 16
const BIG: int = 4                     ## fine steps in a big tile
enum { FLAT, ROUGH, DEEP }

var map: LandMap


func _init(m: LandMap) -> void:
	map = m
	name = "Ground"


func _ready() -> void:
	var plan: ImageTexture = _plan()
	var full: Vector2 = Vector2(map.nx, map.nz) / LandMap.FINE
	var edge: float = -LandMap.MARGIN - 0.5 / LandMap.FINE
	var frame: Vector4 = Vector4(edge, edge, 1.0 / full.x, 1.0 / full.y)
	var paint: ShaderMaterial = Art.paint("ground", "", {"grass_tex": Art.tex("ground_grass"), "rock_tex": Art.tex("ground_rock"), "soil_tex": Art.tex("ground_soil")})
	paint.set_shader_parameter("plan", plan)
	paint.set_shader_parameter("frame", frame)
	var per: int = SQUARE * LandMap.FINE
	for k: int in range(0, map.nz - 1, per):
		for i: int in range(0, map.nx - 1, per):
			var mesh: ArrayMesh = _square(i, k, mini(i + per, map.nx - 1), mini(k + per, map.nz - 1))
			if mesh:
				_add(mesh, paint)
	var wet: ShaderMaterial = Art.paint("water")
	wet.set_shader_parameter("plan", plan)
	wet.set_shader_parameter("frame", frame)
	var sheet: PlaneMesh = PlaneMesh.new()
	sheet.size = Vector2(SQUARE * 2, SQUARE * 2)
	sheet.subdivide_width = 15
	sheet.subdivide_depth = 15
	for k: int in range(-1, 3):
		for i: int in range(-1, 3):
			var m: MeshInstance3D = _add(sheet, wet)
			m.position = Vector3((i + 0.25) * 32.0, LandMap.SEA, (k + 0.25) * 32.0)
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _add(mesh: Mesh, paint: Material) -> MeshInstance3D:
	var m: MeshInstance3D = MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = paint
	m.extra_cull_margin = Art.FAR_FALL
	add_child(m)
	return m


## what the shaders have to know about every place, as one small picture
func _plan() -> ImageTexture:
	var b: PackedByteArray = []
	b.resize(map.nx * map.nz * 4)
	for i: int in map.nx * map.nz:
		b[i * 4] = int(clampf(map.path[i], 0.0, 1.0) * 255.0)
		b[i * 4 + 1] = int(clampf(map.sand[i], 0.0, 1.0) * 255.0)
		b[i * 4 + 2] = int(clampf(map.shore[i] / 6.0, 0.0, 1.0) * 255.0)
		b[i * 4 + 3] = 255
	return ImageTexture.create_from_image(Image.create_from_data(map.nx, map.nz, false, Image.FORMAT_RGBA8, b))


func _square(i0: int, k0: int, i1: int, k1: int) -> ArrayMesh:
	var w: int = i1 - i0 + 1
	var pos: PackedVector3Array = []
	var nrm: PackedVector3Array = []
	var idx: PackedInt32Array = []
	var s: float = 1.0 / LandMap.FINE
	var h: PackedFloat32Array = map.height
	var nx: int = map.nx
	for k: int in range(k0, k1 + 1):
		for i: int in range(i0, i1 + 1):
			var q: int = k * nx + i
			pos.append(Vector3(i * s - LandMap.MARGIN, h[q], k * s - LandMap.MARGIN))
			var a: float = h[q - 1] if i > 0 else h[q]
			var b: float = h[q + 1] if i < nx - 1 else h[q]
			var c: float = h[q - nx] if k > 0 else h[q]
			var d: float = h[q + nx] if k < map.nz - 1 else h[q]
			nrm.append(Vector3(a - b, 2.0 * s, c - d).normalized())
	# flat places are drawn with big tiles, only shores and cliffs with the fine ones. Where the two meet the big tile
	# takes over every corner of its neighbour: on a bent world a long edge next to short ones would show the sky through
	for k: int in range(k0, k1, BIG):
		for i: int in range(i0, i1, BIG):
			var kind: int = _kind(i, k)
			var q: int = (k - k0) * w + i - i0
			if kind == DEEP:
				continue
			if kind == ROUGH:
				for dk: int in BIG:
					for di: int in BIG:
						var c: int = q + dk * w + di
						idx.append_array([c, c + 1, c + w, c + 1, c + w + 1, c + w])
				continue
			var ring: PackedInt32Array = []
			var side: Array[Array] = [[q, 1, _kind(i, k - BIG)], [q + BIG, w, _kind(i + BIG, k)], [q + BIG * w + BIG, -1, _kind(i, k + BIG)], [q + BIG * w, -w, _kind(i - BIG, k)]]
			for s4: Array in side:
				for t: int in range(0, BIG, 1 if s4[2] == ROUGH else BIG):
					ring.append(int(s4[0]) + int(s4[1]) * t)
			if ring.size() == 4:
				idx.append_array([q, q + BIG, q + BIG * w, q + BIG, q + BIG * w + BIG, q + BIG * w])
				continue
			var mid: int = q + (BIG >> 1) * w + (BIG >> 1)
			for t: int in ring.size():
				idx.append_array([mid, ring[t], ring[(t + 1) % ring.size()]])
	if idx.is_empty():
		return null
	var a: Array = []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = pos
	a[Mesh.ARRAY_NORMAL] = nrm
	a[Mesh.ARRAY_INDEX] = idx
	var mesh: ArrayMesh = ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return mesh


func _kind(i: int, k: int) -> int:
	if i < 0 or k < 0 or i + BIG >= map.nx or k + BIG >= map.nz:
		return FLAT
	var low: float = 1e9
	var high: float = -1e9
	var off: float = 99.0
	for dk: int in BIG + 1:
		for di: int in BIG + 1:
			var y: float = map.height[(k + dk) * map.nx + i + di]
			off = minf(off, map.shore[(k + dk) * map.nx + i + di])
			low = minf(low, y)
			high = maxf(high, y)
	if high < LandMap.BED + 0.02 and off > 3.0:
		return DEEP                                                    # the water is no longer clear here
	return FLAT if high - low < 0.004 else ROUGH
