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
