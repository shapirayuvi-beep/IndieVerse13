class_name NeonMap
extends LandMap
## The street as the rules see it: flat ground between walls. Metres of the scene, not of a map with letters.
## Four pieces of ground hang together: street and square, steps, quay. The house is a piece of its own, one gets in by its door; its loft lies over the room.

const OUT: Array[Rect2] = [Rect2(-8.6, -23.1, 17.2, 34.6), Rect2(-1.35, -26.0, 2.7, 3.2), Rect2(-8.6, -28.15, 17.2, 2.95), Rect2(-8.6, -25.4, 6.85, 1.6), Rect2(1.75, -25.4, 6.85, 1.6)]
static var OPEN: Array[Rect2] = OUT + (SHOPS.values() as Array[Rect2])
const WATER: Rect2 = Rect2(-7.0, -40.0, 14.0, 11.65)
const BUS: Rect2 = Rect2(-8.55, -13.45, 4.1, 2.1)       ## kept free for the night bus
const BOAT: Rect2 = Rect2(-6.4, -30.6, 4.6, 2.2)        ## and for the house boat
const HOUSE: Rect2 = Rect2(9.05, -20.35, 5.55, 5.75)
const ROOMS: Rect2 = Rect2(9.85, -10.22, 4.95, 23.64)    ## the house behind the house: library, workshop, gallery, and a room of our own (tools/neon_rooms.py)
const ROOM_LONG: float = 5.95
const ROOM_NAMES: PackedStringArray = ["library", "workshop", "gallery", "own"]
const GARDEN: Rect2 = Rect2(9.9, -10.15, 4.85, 14.7)     ## and over them, on the roof
const BACK_DOOR: Vector2 = Vector2(14.05, -16.6)         ## the round door in the living room
const BACK_DOOR_IN: Vector2 = Vector2(12.3, -9.75)
const ROOF_STAIRS: Vector2 = Vector2(13.4, -0.75)
const ROOF_DOOR: Vector2 = Vector2(13.4, -2.05)
## the Archive on the other side of the square (tools/neon_archive.py): wings, hall, water, and the two ways between them
const HALLS: Array[Rect2] = [Rect2(-13.55, -9.95, 3.15, 7.8), Rect2(-14.8, -17.95, 4.4, 7.9), Rect2(-13.15, -25.85, 2.75, 7.8), Rect2(-13.05, -10.5, 2.65, 1.0), Rect2(-13.05, -18.5, 2.65, 1.0)]
const PASSAGE: Rect2 = Rect2(-10.9, -19.4, 2.75, 1.2)       ## neighbours walk through its round door, we press a key
const ARCH_DOOR: Vector2 = Vector2(-7.95, -18.8)
const ARCH_DOOR_IN: Vector2 = Vector2(-10.95, -18.8)
const WEST: float = -9.95               ## further left than this is the Archive
const LOFT: Rect2 = Rect2(11.95, -20.3, 2.6, 4.55)
const DOOR: Vector2 = Vector2(8.05, -15.7)              ## on the step before the door
const DOOR_IN: Vector2 = Vector2(9.65, -15.72)
const BEDSIDE: Vector2 = Vector2(13.02, -18.6)              ## beside the bed
const STAIRS: Vector2 = Vector2(12.35, -15.95)
const STAIRS_UP: Vector2 = Vector2(13.4, -16.1)
## what one can do at home: where one stands, where one is then, which way one looks, how much higher, on the loft?
const AT_HOME: Dictionary[String, Array] = {
	"window": [Vector2(9.98, -18.4), Vector2(9.42, -18.4), PI / 2, 0.36, false], "chair_a": [Vector2(11.32, -18.76), Vector2(11.35, -18.05), PI + 0.28, 0.20, false], "chair_b": [Vector2(12.65, -18.76), Vector2(12.65, -18.05), PI - 0.28, 0.20, false],
	"desk": [Vector2(13.0, -18.95), Vector2(13.48, -18.65), PI / 2, 0.12, false], "fire": [Vector2(11.9, -19.05), Vector2.ZERO, PI, 0.0, false], "kettle": [Vector2(10.75, -15.55), Vector2.ZERO, 0.0, 0.0, false], "bed": [Vector2(12.85, -18.9), Vector2(13.3, -18.9), -PI / 2, 0.28, true],
}
const FLOOR: float = 0.165
const FLOOR_UP: float = 2.83
const FLOOR_ROOF: float = 3.9
const LOW: float = -1.2                 ## the quay
const WET: float = -1.75                ## and the water before it

## three shops that are open to the street: one walks in from the pavement
const SHOPS: Dictionary[String, Rect2] = {"arcade": Rect2(-9.85, 4.2, 5.45, 7.0), "potion": Rect2(-9.65, -10.4, 5.25, 6.6), "repair": Rect2(4.4, -10.4, 4.25, 7.0)}

static var WEST_SIDE: Array[Rect2] = OPEN + HALLS + ([PASSAGE] as Array[Rect2])
const INSIDE: Array[Rect2] = [HOUSE, ROOMS]
const ABOVE: Array[Rect2] = [LOFT, GARDEN]

var up: bool = false:                   ## we are on the loft; there other things stand in the way
	set(v):
		if v != up:
			up = v
			var w: Array[Rect2] = walls
			var s: Array[Vector3] = stops
			walls = _other_walls
			stops = _other_stops
			_other_walls = w
			_other_stops = s
var _other_walls: Array[Rect2] = [Rect2(13.2, -20.4, 1.5, 3.0), Rect2(14.0, -17.3, 0.7, 1.4),
	Rect2(13.88, -9.72, 1.0, 4.48), Rect2(13.75, -2.9, 1.2, 1.7), Rect2(14.0, 0.0, 0.9, 4.5), Rect2(12.0, -0.1, 0.5, 0.2), Rect2(12.0, 4.2, 0.5, 0.2)]       # the garden: beds, the little house over the stairs, the long table and two posts
var _other_stops: Array[Vector3] = [Vector3(11.1, -8.55, 1.0), Vector3(14.1, -4.15, 0.32)]      # the pond, the telescope


func _init() -> void:
	# the houses, with room left for the shops in them
	for r: Rect2 in [Rect2(-10.2, 11.2, 5.75, 2.0), Rect2(-10.2, -3.8, 5.75, 8.0), Rect2(-10.2, -10.8, 5.75, 0.4), Rect2(4.45, -3.4, 5.0, 17.4), Rect2(4.45, -10.8, 5.0, 0.4)]:
		walls.append(r)
	# arcade: machines, claw, counter. Potions: shelves, bar. Robots: bench, mirror, the big one, crates
	walls.append_array([Rect2(-9.85, 4.2, 0.92, 7.0), Rect2(-6.65, 4.2, 1.15, 1.2), Rect2(-7.3, 10.6, 1.7, 0.6)])
	walls.append_array([Rect2(-9.65, -10.4, 0.45, 6.6), Rect2(-8.42, -9.42, 0.76, 4.64)])
	walls.append_array([Rect2(7.72, -10.4, 0.93, 3.1), Rect2(8.4, -6.95, 0.25, 1.3), Rect2(6.95, -5.25, 0.95, 1.5), Rect2(4.9, -10.4, 1.1, 0.95)])
	# what stands on the pavements
	walls.append_array([Rect2(3.5, -3.1, 0.95, 3.35), Rect2(2.72, 5.45, 0.56, 2.1), Rect2(3.35, 4.4, 1.1, 1.3), Rect2(-4.45, -2.6, 0.5, 5.7)])
	# the quay: bench, crates, posts
	walls.append_array([Rect2(3.0, -26.35, 2.0, 0.6), Rect2(-5.9, -26.35, 1.1, 0.6)])
	# the stall on the square: counter, shelf, and a chair to try
	walls.append_array([Rect2(5.8, -20.68, 2.75, 0.68), Rect2(6.1, -22.1, 2.45, 0.42), Rect2(4.72, -20.45, 1.0, 0.86)])
	# the room: window seat, stove, kitchen, stairs, desk, shelves
	walls.append_array([Rect2(9.0, -20.3, 0.62, 3.75), Rect2(11.1, -20.4, 1.6, 1.0), Rect2(10.15, -15.2, 1.62, 0.65), Rect2(12.55, -15.5, 2.05, 0.95), Rect2(13.85, -19.45, 0.75, 1.8)])
	# the rooms behind: walls between them, then what is built in: books and the seat in the window, bench, signs, stairs, crates, the long shelf
	for i: int in 3:
		walls.append(Rect2(12.03, -10.3 + ROOM_LONG * (i + 1) - 0.13, 2.9, 0.26))
	walls.append_array([Rect2(14.42, -9.4, 0.5, 4.85), Rect2(13.95, -8.35, 0.95, 2.2), Rect2(14.0, -3.85, 0.9, 2.9), Rect2(12.25, -4.3, 1.4, 0.72), Rect2(13.9, -0.85, 1.0, 2.1), Rect2(13.2, 0.72, 0.7, 0.8), Rect2(14.18, 2.0, 0.7, 5.1)])
	stops.append(Vector3(14.35, -9.78, 0.3))
	# the Archive: counter, ladder, the two long seats
	walls.append_array([Rect2(-13.35, -16.25, 0.8, 2.6), Rect2(-14.75, -13.8, 0.45, 0.5), Rect2(-12.5, -23.3, 0.5, 2.3), Rect2(-12.5, -8.0, 0.5, 2.3)])
	stops.append_array([Vector3(-11.25, -10.75, 0.25), Vector3(-11.25, -17.45, 0.25), Vector3(-13.2, -18.5, 0.3), Vector3(-11.0, -25.5, 0.3), Vector3(-12.5, -2.45, 0.35), Vector3(-13.3, -9.5, 0.3), Vector3(-11.3, -8.9, 0.25),
			Vector3(-8.44, -17.38, 0.26), Vector3(-8.44, -20.22, 0.26), Vector3(-8.28, -16.85, 0.3), Vector3(-8.28, -20.75, 0.3)])
	for s: Vector3 in [Vector3(0, -16, 1.8), Vector3(-5.1, -16.4, 1.4), Vector3(-3.2, 6.8, 0.15), Vector3(3.2, 0.6, 0.15), Vector3(-3.2, -7.8, 0.15), Vector3(3.2, -9.5, 0.15), Vector3(-3.9, -3.7, 0.38), Vector3(3.9, -10.4, 0.38),
			Vector3(3.75, 8.6, 0.35), Vector3(-3.75, 11.0, 0.35), Vector3(-6.6, -20.6, 0.35), Vector3(8.35, -13.45, 0.3), Vector3(8.1, -11.4, 0.35), Vector3(8.2, -12.3, 0.35), Vector3(8.35, -16.85, 0.2), Vector3(8.35, -14.55, 0.3),
			Vector3(-1.9, -28.0, 0.17), Vector3(5.4, -28.0, 0.17), Vector3(-7.6, -25.85, 0.12), Vector3(2.35, -25.85, 0.12), Vector3(7.7, -25.85, 0.12), Vector3(-8.0, -26.3, 0.35), Vector3(-6.9, -26.3, 0.3), Vector3(8.0, -26.3, 0.35), Vector3(6.9, -26.3, 0.3), Vector3(-7.9, -24.1, 0.42), Vector3(7.9, -24.1, 0.42), Vector3(-2.2, -23.95, 0.25), Vector3(2.2, -23.95, 0.25), Vector3(-6.9, -23.95, 0.3), Vector3(6.9, -23.95, 0.3),
			Vector3(11.35, -17.98, 0.4), Vector3(12.65, -17.98, 0.4), Vector3(12.0, -18.0, 0.25), Vector3(13.52, -18.65, 0.15), Vector3(11.92, -15.75, 0.08)]:
		stops.append(s)
	stops.append_array([Vector3(-5.95, -5.0, 0.42), Vector3(-5.95, -4.32, 0.2), Vector3(-5.95, -5.68, 0.2), Vector3(-6.45, -9.5, 0.52)])      # the table for two and the kettle
	for i: int in 5:                         # stools
		stops.append(Vector3(-3.83, 2.4 - i * 1.1, 0.2))


func area() -> Rect2:
	return Rect2(-15.0, -29.0, 30.0, 43.0)


func water() -> float:
	return WET


func floor_at(x: float, z: float) -> float:
	if x > 8.9:
		return (FLOOR_ROOF if z > -11.0 else FLOOR_UP) if up else FLOOR
	if x < WEST:
		return FLOOR
	if x < -7.85 and absf(z + 18.8) < 1.45:
		return 0.11
	if z < -23.5:
		return LOW if absf(x) > 1.5 else maxf(LOW, (z + 23.5) / 1.95 * -LOW)
	if absf(x) > 4.45 and shop_at(Vector2(x, z)) != "":
		if x < -8.42 and z < -4.9 and z > -9.3:             # behind the bar it is higher, or one would not see who pours
			return 0.34
		return 0.09 if Vector2(x - 7.65, z + 6.3).length() < 0.58 else 0.03
	if x > 5.95 and z < -20.7 and z > -21.7:                 # and so it is behind the counter of the stall
		return 0.3
	return 0.12 if x > 7.8 and z > -16.7 and z < -14.7 else 0.0


func height_at(x: float, z: float) -> float:
	return WET - 1.2 if WATER.has_point(Vector2(x, z)) else floor_at(x, z)


func normal_at(_x: float, _z: float) -> Vector3:
	return Vector3.UP


func path_at(_x: float, _z: float) -> float:
	return 1.0


func sand_at(_x: float, _z: float) -> float:
	return 0.0


func cell(x: float, z: float) -> String:
	return "~" if WATER.has_point(Vector2(x, z)) else "."


## metres to the edge of the basin
func shore_at(x: float, z: float) -> float:
	if not WATER.has_point(Vector2(x, z)):
		return 0.0
	return minf(minf(x - WATER.position.x, WATER.end.x - x), minf(z - WATER.position.y, WATER.end.y - z))


## in which of the shops this is, or ""
static func shop_at(p: Vector2) -> String:
	for k: String in SHOPS:
		if SHOPS[k].has_point(p):
			return k
	return ""


## in which room of the house: home, loft, one of ROOM_NAMES, garden; or "" outside
func room_at(p: Vector2) -> String:
	if p.x < 8.9:
		return ""
	if p.y < -11.0:
		return "loft" if up else "home"
	return "garden" if up else ROOM_NAMES[clampi(floori((p.y + 10.3) / ROOM_LONG), 0, 3)]


## is there ground for somebody as wide as r?
func ground(p: Vector2, r: float) -> bool:
	var rooms: Array[Rect2] = ABOVE if up else (INSIDE if p.x > 8.9 else (WEST_SIDE if p.x < -8.0 and p.y < -1.9 else OPEN))
	for d: Vector2 in [Vector2.ZERO, Vector2(r, 0), Vector2(-r, 0), Vector2(0, r), Vector2(0, -r)]:
		if not rooms.any(func(q: Rect2) -> bool: return q.has_point(p + d)):
			return false
	return true


func can_go(from: Vector2, to: Vector2, r: float) -> bool:
	return ground(to, r) and not (to.x > WEST - 0.25 and to.x < -8.3 and absf(to.y + 18.8) < 1.0) and super(from, to, r)
