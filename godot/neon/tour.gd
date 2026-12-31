extends Node
## Looks at the sample without anybody at the keyboard:  -- --shots=FOLDER [--only=a,b]   |   -- --bench   |   -- --walk=FOLDER

const VIEWS: Array[Array] = [          ## name, x, z, facing, turn, level
	["street", 0.4, 7.6, PI, 0, 1], ["noodles", -2.2, 1.6, -1.9, -1, 1], ["mid", 0.6, -2.0, PI, 0, 2], ["square", 0.8, -11.6, PI, 0, 1], ["edge", 0.0, -21.8, PI, 0, 1], ["back", 0.3, -4.0, 0.0, 6, 1],
	["face", 0.6, 3.0, 0.3, 0, 0], ["knight", 1.6, -13.2, 2.4, 1, 0], ["capsules", 2.0, 3.0, 1.4, -2, 1], ["koi", -1.5, -8.5, PI, 0, 0], ["home", 10.6, -16.9, 1.3, 0, 1], ["window", 10.4, -17.2, -1.9, 1, 1], ["loft", 12.5, -17.0, 1.0, 0, 1], ["house", 4.6, -13.4, 2.3, -2, 1], ["steps", 0.3, -21.0, PI, 0, 1], ["quay", 1.8, -27.3, PI, 0, 1], ["quayback", -1.0, -27.0, 0.0, 6, 1],
]

var s: Node3D
var wrong: int = 0


func _init(street: Node3D) -> void:
	s = street


func _ready() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	s.deaf = true
	if "--high" in a:
		NeonLevel.high = true
		NeonLevel.apply(s.mirror, s._falling)
	s.set_process(false)
	for x: String in a:
		if x.begins_with("--shots="):
			await _shots(x.trim_prefix("--shots="), a)
		elif x == "--bench":
			await _bench()
		elif x.begins_with("--walk="):
			await _walk(x.trim_prefix("--walk="))
	get_tree().quit(1 if wrong > 0 else 0)


func _picture(to: String, name_: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(to.path_join(name_ + ".png"))


func _shots(to: String, a: PackedStringArray) -> void:
	var only: PackedStringArray = []
	var hours: PackedStringArray = [""]
	for x: String in a:
		if x.begins_with("--hours="):
			hours = x.trim_prefix("--hours=").split(",")
		elif x.begins_with("--rain="):
			s.sky = Vector3(float(x.trim_prefix("--rain=")), 0.9 if float(x.trim_prefix("--rain=")) > 0.0 else 0.1, 1.0)
			s.wet = 1.0 if s.sky.x > 0.0 else 0.0
	for x: String in a:
		if x.begins_with("--only="):
			only = x.trim_prefix("--only=").split(",")
	for v: Array in VIEWS:
		if not only.is_empty() and not only.has(v[0]):
			continue
		s.indoors = v[1] > 8.9
		s.map.up = v[0] == "loft"
		s.eye.fixed = [] as Array[Vector3]
		s.who.at = Vector2(v[1], v[2])
		s.who.facing = v[3]
		s.eye.turn = v[4]
		s.eye.level = v[5]
		s._look_in()
		s.eye.jump(Vector3(v[1], s.map.floor_at(v[1], v[2]), v[2]))
		s._time = 31.0
		for h: String in hours:
			if h != "":
				s.hour = float(h)
			for i: int in 14:
				s.step(Vector2.ZERO, false, 0.03)
				s._time += 0.03
				await get_tree().process_frame
			await _picture(to, (v[0] as String) + ("" if h == "" else "-" + h))
		if "--mirror" in a:
			(s.mirror.get_texture() as Texture2D).get_image().save_exr(to.path_join("mirror.exr"))
			(s.mirror.get_texture() as Texture2D).get_image().save_png(to.path_join("mirror.png"))


## a frame's length at four places, with the window as fast as it can
func _bench() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for v: Array in [VIEWS[0], VIEWS[1], VIEWS[3], VIEWS[5]]:
		s.who.at = Vector2(v[1], v[2])
		s.eye.turn = v[4]
		s.eye.level = v[5]
		s.eye.jump(Vector3(v[1], 0.0, v[2]))
		var all: PackedFloat32Array = []
		var was: int = Time.get_ticks_usec()
		for i: int in 340:
			s.step(Vector2.ZERO, false, 0.016)
			s._time += 0.016
			await get_tree().process_frame
			var now: int = Time.get_ticks_usec()
			if i > 100:
				all.append((now - was) / 1000.0)
			was = now
		all.sort()
		print("%-9s middle %5.1f ms   95 of 100 under %5.1f ms   %d calls" % [v[0], all[all.size() / 2], all[int(all.size() * 0.95)], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])


# ------------------------------------------------------------------ somebody goes everywhere once
func check(ok: bool, what: String) -> void:
	print("  fine   " if ok else "  WRONG  ", what)
	wrong += 0 if ok else 1


func _go(to: Vector2, run: bool = true) -> bool:
	for i: int in 900:
		var d: Vector2 = to - s.who.at
		if d.length() < 0.12:
			return true
		s.step(d.normalized() * minf(1.0, d.length() * 3.0), run, 0.016)
		s._time += 0.016
		if i % 6 == 0:
			await get_tree().process_frame
	return false


func _rest(n: int) -> void:
	for i: int in n:
		s.step(Vector2.ZERO, false, 0.03)
		s._time += 0.03
		await get_tree().process_frame


## goes to a thing at home, uses it, and gets away from it again
func _use(to: String, id: String) -> void:
	var h: Array = NeonMap.AT_HOME[id]
	check(await _go(Vector2(10.6, -16.3)) and await _go(Vector2(10.3, -18.6)) if not h[4] and h[0].y < -17.0 else true, "past the chairs to " + id)
	check(await _go(h[0]), "to " + id)
	check(s.near().get("hint", "") == "hint_" + id.get_slice("_", 0), "%s offers itself, not %s" % [id, s.near().get("hint", "")])
	s.do()
	await _rest(20)
	check(s.who.busy == ("" if h[1] == Vector2.ZERO else "sit"), id + " is used")
	await _picture(to, "w-" + id)
	s.do()
	check(s.talking.is_empty(), "and that is all")
	var was: Vector2 = h[0]
	s.step(Vector2(-1.0, 0.0), false, 0.05)
	check(s.who.busy == "" and s.who.at.distance_to(was) < 0.3, "up from " + id)
	if not h[4] and h[0].y < -17.0:
		check(await _go(Vector2(10.3, -18.6)) and await _go(Vector2(10.6, -16.3)), "back from " + id)


func _walk(to: String) -> void:
	check(await _go(Vector2(-3.25, 1.3)), "down to the noodles")
	check(s.near().get("hint", "") == "hint_eat", "there is a free stool")
	s.do()
	await _rest(20)
	check(s.who.busy == "sit" and not s.talking.is_empty(), "we sit and eat")
	await _picture(to, "w-noodles")
	s.do()
	check(s.talking.is_empty(), "the bowl is empty")
	check(await _go(Vector2(0.0, -8.0)), "up again and on, under the bridge")
	check(await _go(Vector2(2.0, -13.1)), "to the knight")
	s.do()
	await _rest(20)
	check(s.talking.size() == 4, "the knight has something to say")
	await _picture(to, "w-knight")
	for i: int in 4:
		s.do()
	check(s.talking.is_empty(), "and comes to an end")
	check(await _go(Vector2(1.6, -13.9)), "round to the core")
	check(s.near().get("hint", "") in ["hint_sit", "hint_talk"], "something to do there")
	check(await _go(Vector2(-1.0, -13.8)), "to the other side")
	check(s.near().get("hint", "") == "hint_sit", "a cushion")
	s.do()
	await _rest(20)
	check(s.who.busy == "sit", "we sit by the light")
	await _picture(to, "w-core")
	check(await _go(Vector2(-2.4, -20.5)), "to the end of the street")
	check(await _go(Vector2(0.0, -22.6)), "to the railing")
	check(await _go(Vector2(0.0, -27.2)), "down the steps to the water")
	check(absf(s.who.position.y - NeonMap.LOW) < 0.05, "it is lower here")
	await _picture(to, "w-quay")
	check(not await _go(Vector2(0.0, -30.0)), "and not into it")
	check(await _go(Vector2(5.5, -26.9)) and await _go(Vector2(5.6, -24.8)) and await _go(Vector2(5.5, -26.9)), "along the quay and behind the bench")
	check(await _go(Vector2(0.0, -27.0)) and await _go(Vector2(0.0, -22.4)), "up again")
	check(await _go(Vector2(3.4, -20.0)) and await _go(Vector2(7.7, -15.7)), "to our own door")
	for i: int in 10:
		s.do()
		await _rest(3)
		if s.indoors != (i % 2 == 0):
			check(false, "in and out, time %d" % i)
	s.do()
	await _rest(20)
	check(s.indoors, "ten times through the door, and then in")
	check(await _go(Vector2(10.6, -16.3)), "into the room")
	await _picture(to, "w-home")
	for id: String in ["kettle", "window", "chair_a", "chair_b", "fire", "desk"]:
		await _use(to, id)
	check(await _go(Vector2(10.6, -16.3)) and await _go(NeonMap.STAIRS), "to the stairs")
	s.do()
	await _rest(20)
	check(s.map.up and s.who.position.y > 2.6, "up")
	check(await _go(Vector2(12.6, -17.0)), "round the bed")
	await _use(to, "bed")
	check(await _go(Vector2(12.6, -17.0)), "and back")
	check(not await _go(Vector2(11.0, -18.0)), "nobody falls from the loft")
	check(await _go(NeonMap.STAIRS_UP), "to the stairs")
	s.do()
	await _rest(20)
	check(not s.map.up and s.who.position.y < 0.3, "down")
	check(await _go(Vector2(10.6, -16.3)) and await _go(NeonMap.DOOR_IN), "back to the door")
	s.do()
	await _rest(10)
	check(not s.indoors, "out")
	check(await _go(Vector2(6.0, -13.0)) and await _go(Vector2(2.6, -12.6)) and await _go(Vector2(0.0, -8.0)), "back to the street")
	check(s.map.walls.all(func(w: Rect2) -> bool: return not w.has_point(s.who.at)), "and in no wall")
	check(await _go(Vector2(0.0, 11.0)), "to where the road comes apart")
	check(not await _go(Vector2(0.0, 13.5)), "and no further")
	print("%d wrong" % wrong)
