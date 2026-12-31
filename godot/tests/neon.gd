class_name NeonTest
extends RefCounted
## Checks of the neon stage that need no picture:  run.gd -- neon

var check: Callable
var tree: SceneTree


func _init(t: SceneTree, c: Callable) -> void:
	tree = t
	check = c


func run() -> void:
	_hours()
	_ground()
	_looks()


func _hours() -> void:
	check.call(NeonDay.NAMES.size() == 8, "eight lights have a name")
	var a: NeonDay.Look = NeonDay.at(0.0)
	var b: NeonDay.Look = NeonDay.at(24.0)
	check.call(a.top == b.top and a.power == b.power and a.neon == b.neon, "midnight is midnight")
	check.call(NeonDay.at(22.0).neon == 1.0 and NeonDay.at(12.0).neon > 0.45 and NeonDay.at(12.0).neon < 0.7, "signs burn at night and are pale at noon")
	check.call(NeonDay.at(18.6).neon < 0.56 and NeonDay.at(19.4).neon == 1.0, "signs wake between twenty to seven and twenty past")
	check.call(NeonDay.at(22.0).fall_much == 0.0 and NeonDay.at(22.0).ambient_power == 0.42, "the night is the night of the sample")
	var worst: float = 0.0
	var dark: float = 1.0
	for i: int in 1440:
		var p: NeonDay.Look = NeonDay.at(i / 60.0)
		var q: NeonDay.Look = NeonDay.at((i + 1) / 60.0)
		for d: float in [p.power - q.power, p.ambient_power - q.ambient_power, p.neon - q.neon, p.windows - q.windows, p.fall_much - q.fall_much, p.top.r - q.top.r, p.top.g - q.top.g, p.top.b - q.top.b, p.low.r - q.low.r, p.low.g - q.low.g, p.low.b - q.low.b, p.fog.r - q.fog.r, p.sun.g - q.sun.g]:
			worst = maxf(worst, absf(d))
		dark = minf(dark, p.ambient_power)
	check.call(worst < 0.02, "no light jumps from one minute to the next: %f" % worst)
	check.call(dark > 0.35, "it is never too dark for a face: %f" % dark)


## the street, the quay and the house as ground
func _ground() -> void:
	var m: NeonMap = NeonMap.new()
	var ways: Paths = Paths.new(m)
	for t: Array in [["the core", Vector2(0, -13.6)], ["the noodles", Vector2(-3.2, 1.3)], ["the far end", Vector2(0, 10.5)], ["the quay", Vector2(0, -27.4)], ["behind the bench", Vector2(5.6, -24.9)], ["the left of the quay", Vector2(-4, -27)], ["the bus", Vector2(-4.2, -12.4)]]:
		check.call(ways.can_reach(NeonMap.DOOR, t[1]), "from the door one gets to " + t[0])
	check.call(not ways.can_reach(NeonMap.DOOR, NeonMap.DOOR_IN), "into the house only by the door")
	for id: String in NeonMap.AT_HOME:
		if not NeonMap.AT_HOME[id][4]:
			check.call(ways.can_reach(NeonMap.DOOR_IN, NeonMap.AT_HOME[id][0]), "in the house one gets to " + id)
	check.call(ways.can_reach(NeonMap.DOOR_IN, NeonMap.STAIRS), "and to the stairs")
	m.up = true
	var above: Paths = Paths.new(m)
	check.call(above.can_reach(NeonMap.STAIRS_UP, NeonMap.AT_HOME["bed"][0]), "up there one gets to the bed")
	check.call(not m.ground(Vector2(11.0, -18.0), 0.3), "and does not fall down")
	m.up = false
	var wet: int = 0
	for i: int in 60:
		for k: int in 60:
			var p: Vector2 = NeonMap.WATER.position + NeonMap.WATER.size * Vector2(i + 0.5, k + 0.5) / 60.0
			wet += int(m.can_go(p + Vector2(0.0, 0.1), p, 0.3))
	check.call(wet == 0, "nobody walks on water: %d" % wet)
	for x: float in [-6.0, -2.6, 0.0, 3.0, 6.0]:
		check.call(m.cell(x, -27.6 - 3.0) == "~" and m.shore_at(x, -27.6 - 3.0) > 0.4, "a line from the quay lands in water")
		var fish: Vector2 = Swimmer.wet_near(m, Vector2(x, -30.6), 6.0)
		check.call(m.cell(fish.x, fish.y) == "~", "and there is room for a fish")
	check.call(NeonMap.WATER.encloses(NeonMap.BOAT), "the house boat has room")


## the eye never stands in a house
func _looks() -> void:
	var m: NeonMap = NeonMap.new()
	var eye: NeonEye = NeonEye.new()
	tree.root.add_child(eye)
	var bad: int = 0
	var all: int = 0
	for i: int in range(-8, 9, 2):
		for k: int in range(-28, 11, 2):
			var p: Vector2 = Vector2(i, k)
			if not m.ground(p, 0.3) or m.walls.any(func(w: Rect2) -> bool: return w.grow(0.3).has_point(p)):
				continue
			for t: int in 12:
				for l: int in 3:
					eye.turn = t
					eye.level = l
					eye.jump(Vector3(p.x, m.floor_at(p.x, p.y), p.y))
					var c: Vector3 = eye.at()
					all += 1
					var out: bool = c.y < 12.0 and c.z < 12.0 and (absf(c.x) > (8.8 if c.z < -10.8 else 4.45) or c.y < m.floor_at(c.x, c.z))
					bad += int(out)
					if out and bad < 6:
						print("  from ", p, " turn ", t, " level ", l, ": ", c)
	check.call(all > 2000 and bad == 0, "the eye stands in no wall and under no floor: %d of %d" % [bad, all])
	eye.queue_free()
