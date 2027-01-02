class_name NeonSign
extends MeshInstance3D
## One sign of points of light, drawn from the letters in neon/signs.json


static func hang(all: Dictionary, one: Dictionary) -> NeonSign:
	var rows: PackedStringArray = _words(all["letters"], one) if one.has("words") else PackedStringArray(all["pictures"][one["picture"]])
	var wide: int = 0
	for r: String in rows:
		wide = maxi(wide, r.length())
	var img: Image = Image.create_empty(wide + 2, rows.size() + 2, false, Image.FORMAT_RGBA8)
	for y: int in rows.size():
		for x: int in rows[y].length():
			var c: String = rows[y][x]
			if c != ".":
				img.set_pixel(x + 1, y + 1, Color(all["colours"].get(c, "ffffff") as String))
	var s: NeonSign = NeonSign.new()
	var q: QuadMesh = QuadMesh.new()
	var dots: Vector2 = Vector2(img.get_size())
	q.size = Vector2(dots.x / dots.y, 1.0) * float(one["high"])
	s.mesh = q
	s.material_override = NeonPaint.paint("sign", str(one["at"]) + str(one.get("words", "")) + str(one.get("ink", "")), {"art": ImageTexture.create_from_image(img), "dots": dots, "own": float(one["at"][2]) * 0.37, "strength": float(one.get("glow", 0.85))})
	s.position = Vector3(one["at"][0], one["at"][1], one["at"][2])
	s.rotation_degrees.y = one["looks"]
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return s


static func _words(letters: Dictionary, one: Dictionary) -> PackedStringArray:
	var out: PackedStringArray = []
	var ink: String = one["ink"]
	if one.get("down", false):
		for l: String in one["words"]:
			for r: String in letters[l]:
				out.append((".%s." % r if r.length() == 3 else (r if r.length() == 5 else (r + "." if r.length() == 4 else "..%s.." % r.substr(0, 1)))).replace("x", ink))
			out.append(".....")
		return out
	for y: int in 5:
		var line: String = ""
		for l: String in one["words"]:
			line += letters[l][y] + "."
		out.append(line.trim_suffix(".").replace("x", ink))
	return out
