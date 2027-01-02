class_name Weather
extends RefCounted
## What the sky does. It comes from the seed of the village and the time, so it cannot be changed by starting again.

## name: rain, cloud, wind, how often
const KINDS: Dictionary[String, Array] = {"clear": [0.0, 0.05, 0.8, 42], "clouds": [0.0, 0.55, 1.0, 27], "wind": [0.0, 0.35, 2.0, 10], "soft rain": [0.55, 0.8, 1.0, 15], "heavy rain": [1.0, 1.0, 1.5, 6]}
const BLOCK: float = 10800.0            ## the weather may change every three hours


## table: how often what comes, 100 in all; every place may have its own
static func kind(village: int, block: int, table: Dictionary = KINDS) -> String:
	var n: int = posmod(hash([village, block, "sky"]), 100)
	for k: String in table:
		n -= int(table[k][3])
		if n < 0:
			return k
	return "clear"


## rain, cloud and wind as x, y, z
static func at(village: int, clock: Clock, table: Dictionary = KINDS) -> Vector3:
	if clock.story >= 0.0:                # on the first evening it rains once, while the second neighbour arrives
		var h: float = clock.story
		var wet: float = smoothstep(18.35, 18.65, h) * (1.0 - smoothstep(19.5, 19.85, h))
		var grey: float = smoothstep(17.7, 18.4, h) * (1.0 - smoothstep(19.6, 20.4, h))
		return Vector3(wet * 0.8, grey * 0.9, 0.8 + 0.6 * grey)
	var b: float = clock.seconds() / BLOCK
	var i: int = floori(b)
	return _of(table[kind(village, i, table)]).lerp(_of(table[kind(village, i + 1, table)]), smoothstep(0.84, 1.0, b - i))


## how thick the fog is, 0 to 1
static func fog(village: int, clock: Clock, table: Dictionary = KINDS) -> float:
	return share(village, clock, table, {"fog": 1.0})


## how much there is of something that only some kinds of weather have: which names them
static func share(village: int, clock: Clock, table: Dictionary, which: Dictionary) -> float:
	if clock.story >= 0.0:
		return 0.0
	var b: float = clock.seconds() / BLOCK
	var i: int = floori(b)
	return lerpf(which.get(kind(village, i, table), 0.0), which.get(kind(village, i + 1, table), 0.0), smoothstep(0.84, 1.0, b - i))


static func _of(row: Array) -> Vector3:
	return Vector3(row[0], row[1], row[2])
