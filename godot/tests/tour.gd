extends Node
## Pictures and measurements of the running game. Started by  -- --shots=FOLDER [--only=a,b]  or  -- --bench=FILE

var world: World
var args: PackedStringArray

## name, x, z, eighth of a turn, height of the eye, hour, movement
const VIEWS: Array[Array] = [
	["noon", 19.6, 30.6, 0, 1, 11.0, "walk"], ["golden", 21.0, 31.6, 0, 1, 16.6, "idle"], ["dusk", 21.3, 30.2, 0, 1, 19.4, "idle"], ["night", 21.25, 28.4, 0, 1, 22.5, "sit"],
	["dawn", 33.2, 32.4, 1, 1, 6.4, "run"], ["near", 24.0, 33.0, 0, 0, 15.0, "walk"], ["map", 24.0, 28.0, 0, 2, 12.5, "idle"], ["beach", 20.0, 40.6, 0, 1, 14.0, "walk"],
	["sea", 19.0, 40.6, 4, 0, 17.6, "idle"], ["slope", 23.0, 15.2, 0, 1, 9.0, "walk"], ["high", 20.0, 9.0, 3, 1, 13.0, "idle"], ["pond", 29.0, 22.8, 7, 0, 10.0, "idle"], ["ship", 11.6, 34.2, 0, 1, 12.0, "idle"], ["behind", 16.2, 21.2, 0, 1, 12.0, "idle"], ["smoke", 16.2, 19.4, 0, 2, 15.5, "idle"], ["seat", 20.92, 28.3, 0, 0, 20.4, "sit"], ["bridge", 36.5, 32.5, 0, 0, 8.4, "walk"],
]


func _ready() -> void:
	for a: String in args:
		if a.begins_with("--play="):
			_play.call_deferred(a.trim_prefix("--play="))
			return
	world.fixed = true
	for a: String in args:
		if a.begins_with("--shots="):
			_shots.call_deferred(a.trim_prefix("--shots="))
		elif a.begins_with("--bench="):
			_bench.call_deferred(a.trim_prefix("--bench="))


func _place(v: Array) -> void:
	var w: Traveller = world.who
	w.at = Vector2(v[1], v[2])
	w.going = {"walk": Vector2(1.5, 1.5), "run": Vector2(3.4, 2.4)}.get(v[6], Vector2.ZERO) as Vector2
	w.busy = "sit" if v[6] == "sit" else ""
	w.facing = 0.7 if v[6] != "sit" else PI * 0.5
	w._show(0.0)
	world.eye.turn = v[3]
	world.eye.level = v[4]
	world.hour = v[5]
	world.eye.jump(w.position)


func _shots(folder: String) -> void:
	var only: PackedStringArray = []
	for a: String in args:
		if a.begins_with("--only="):
			only = a.trim_prefix("--only=").split(",")
	for v: Array in VIEWS:
		if not only.is_empty() and not only.has(v[0]):
			continue
		_place(v)
		for i: int in 34:
			world.who._show(0.016)
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(folder.path_join(v[0] + ".png"))
	get_tree().quit()


## plays with real keys, as somebody at the keyboard would, and says what happened
func _play(folder: String) -> void:
	var wrong: int = 0
	var said: Callable = func(ok: bool, what: String) -> int:
		print("  fine   " if ok else "  WRONG  ", what)
		return 0 if ok else 1
	var w: Traveller = world.who
	await _wait(0.5)
	var from: Vector2 = w.at
	_key(KEY_D, true)
	await _wait(0.8)
	await _picture(folder, "1-walk")
	await _wait(0.13)
	await _picture(folder, "2-walk")
	wrong += said.call(w.at.x > from.x + 0.9 and absf(w.at.y - from.y) < 0.5, "D walks to the right: %s" % (w.at - from))
	_key(KEY_SHIFT, true)
	_key(KEY_S, true)
	await _wait(0.7)
	await _picture(folder, "3-run")
	await _wait(0.1)
	await _picture(folder, "4-run")
	wrong += said.call(w.going.length() > 3.6, "Shift runs: %.1f metres a second" % w.going.length())
	_key(KEY_SHIFT, false)
	_key(KEY_D, false)
	_key(KEY_S, false)
	await _wait(0.6)
	wrong += said.call(w.going == Vector2.ZERO, "and we stop when no key is held")
	w.at = Vector2(21.3, 28.9)
	await _wait(0.2)
	await _tap(KEY_E)
	await _wait(0.8)
	await _picture(folder, "5-sit")
	wrong += said.call(w.busy == "sit", "E at the fire sits down")
	_key(KEY_W, true)
	await _wait(0.7)
	_key(KEY_W, false)
	wrong += said.call(w.busy == "" and w.at.y < 27.8, "and walking stands up again: %s" % w.at)
	w.at = Vector2(24.7, 29.2)
	await _wait(0.2)
	await _tap(KEY_E)
	await _wait(0.6)
	await _picture(folder, "6-hello")
	wrong += said.call(world.hints._say.text != "" and world.hints._say.get_parent_control().visible, "the fox answers: " + world.hints._say.text)
	w.at = Vector2(16.0, 28.1)
	await _wait(0.2)
	await _tap(KEY_E)
	wrong += said.call(world.hints._say.text.contains("door"), "the door answers")
	await _tap(KEY_R)
	await _wait(1.2)
	var f: Vector3 = -world.eye.basis.z
	from = w.at
	_key(KEY_S, true)
	await _wait(0.6)
	_key(KEY_S, false)
	var went: Vector2 = (w.at - from).normalized()
	wrong += said.call(world.eye.turn == 1 and went.dot(-Vector2(f.x, f.z).normalized()) > 0.95, "after a turn S still comes towards us")
	await _tap(KEY_C)
	wrong += said.call(world.eye.level == 2, "C looks from higher up")
	var h: float = world.hour
	await _tap(KEY_T)
	await _wait(2.0)
	wrong += said.call(fposmod(world.hour - h, 24.0) > 1.2, "T brings a later hour: %.1f hours on" % fposmod(world.hour - h, 24.0))
	await _picture(folder, "7-later")
	print("%d wrong" % wrong)
	get_tree().quit(1 if wrong > 0 else 0)


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _key(k: Key, down: bool) -> void:
	var e: InputEventKey = InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = down
	Input.parse_input_event(e)


func _tap(k: Key) -> void:
	_key(k, true)
	await _wait(0.08)
	_key(k, false)
	await _wait(0.05)


func _picture(folder: String, name_: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(folder.path_join(name_ + ".png"))


## walks a round through the whole corner and notes how long every frame took
func _bench(file: String) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var vp: RID = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var out: Dictionary = {"renderer": RenderingServer.get_current_rendering_method(), "card": RenderingServer.get_video_adapter_name(), "size": str(get_viewport().get_visible_rect().size), "legs": {}}
	var tour: Array[Array] = [["day", 11.0, 1], ["night", 22.5, 1], ["map", 12.0, 2]]
	var way: PackedVector2Array = [Vector2(19.6, 30.6), Vector2(24, 26), Vector2(24, 19), Vector2(23, 12), Vector2(24, 20), Vector2(23, 31), Vector2(34, 32.5), Vector2(41, 32), Vector2(34, 32.5), Vector2(22, 38), Vector2(17, 40)]
	var full: float = 0.0
	for i: int in way.size() - 1:
		full += way[i].distance_to(way[i + 1])
	for leg: Array in tour:
		_place(["", way[0].x, way[0].y, 0, leg[2], leg[1], "run"])
		for i: int in 40:
			await get_tree().process_frame
		var ms: Array[float] = []
		var gpu: Array[float] = []
		var cpu: Array[float] = []
		var calls: Array[float] = []
		var tris: Array[float] = []
		var start: int = Time.get_ticks_usec()
		var last: int = start
		const LONG: float = 14.0
		while (last - start) / 1e6 < LONG:
			await get_tree().process_frame
			var now: int = Time.get_ticks_usec()
			ms.append((now - last) / 1000.0)
			last = now
			gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
			cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu())
			calls.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
			tris.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
			var go: float = (last - start) / 1e6 / LONG * full
			for i: int in way.size() - 1:
				var d: float = way[i].distance_to(way[i + 1])
				if go <= d:
					world.who.at = way[i].lerp(way[i + 1], go / d)
					break
				go -= d
			world.who._show(ms[-1] / 1000.0)
			world.eye.turn = int((last - start) / 1e6 / LONG * 5.0)
		out["legs"][leg[0]] = {"frames": ms.size(), "middle": _part(ms, 0.5), "p95": _part(ms, 0.95), "p99": _part(ms, 0.99), "worst": _part(ms, 1.0), "gpu": _part(gpu, 0.5), "cpu": _part(cpu, 0.5), "calls": _part(calls, 0.5), "calls_most": _part(calls, 1.0), "triangles": _part(tris, 0.5), "triangles_most": _part(tris, 1.0)}
	out["picture_memory_mb"] = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0
	out["plants"] = world.meadow.plants
	FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(out, "  "))
	get_tree().quit()


static func _part(a: Array[float], p: float) -> float:
	var b: Array[float] = a.duplicate()
	b.sort()
	return snappedf(b[mini(b.size() - 1, int(p * b.size()))], 0.01)
