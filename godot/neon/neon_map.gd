class_name NeonMap
extends LandMap
## The street as the rules see it: flat ground between walls. Metres of the scene, not of a map with letters

const ROOM: Rect2 = Rect2(-8.6, -23.1, 17.2, 34.6)      ## nobody walks out of this


func _init() -> void:
	for r: Rect2 in [Rect2(-9.5, -10.8, 5.05, 24.0), Rect2(4.45, -10.8, 5.0, 12.55), Rect2(4.45, 5.05, 5.0, 9.0)]:
		walls.append(r)
	# our own capsule: its side walls are the two neighbours; bed, desk, shelf
	walls.append_array([Rect2(7.45, 1.75, 1.2, 3.3), Rect2(5.45, 4.15, 1.5, 0.9), Rect2(5.35, 1.75, 1.6, 0.68), Rect2(4.40, 1.75, 0.2, 1.02), Rect2(4.40, 4.03, 0.2, 1.02)])
	# what stands on the pavements
	walls.append_array([Rect2(-4.45, -6.35, 0.95, 2.35), Rect2(3.5, -3.1, 0.95, 1.1), Rect2(2.72, 5.45, 0.56, 2.1), Rect2(3.0, -5.5, 1.1, 1.5), Rect2(-4.45, -2.6, 0.5, 5.7)])
	for s: Vector3 in [Vector3(0, -16, 1.8), Vector3(-5.1, -16.4, 1.4), Vector3(-3.2, 6.8, 0.15), Vector3(3.2, 0.6, 0.15), Vector3(-3.2, -7.8, 0.15), Vector3(3.2, -9.5, 0.15), Vector3(-3.9, -3.7, 0.38), Vector3(3.9, -10.4, 0.38),
			Vector3(3.75, 8.6, 0.35), Vector3(-8.2, -11.6, 0.35), Vector3(-3.75, 11.0, 0.35), Vector3(-6.6, -20.6, 0.35), Vector3(6.8, -20.8, 0.35), Vector3(8.1, -11.4, 0.35), Vector3(8.2, -12.3, 0.35)]:
		stops.append(s)
	for i: int in 5:                         # stools
		stops.append(Vector3(-3.83, 2.4 - i * 1.1, 0.2))


func floor_at(x: float, _z: float) -> float:
	return 0.16 if x > 4.5 and _z > 1.75 and _z < 5.05 else 0.0


func path_at(_x: float, _z: float) -> float:
	return 1.0


func cell(_x: float, _z: float) -> String:
	return "."


func can_go(from: Vector2, to: Vector2, r: float) -> bool:
	return ROOM.grow(-r).has_point(to) and super(from, to, r)
