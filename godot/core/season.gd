class_name Season
extends RefCounted
## Which season it is, and what it changes. It follows the date; over ten days one season flows into the next. Whoever likes chooses one and stays in it.

const NAMES: PackedStringArray = ["spring", "summer", "autumn", "winter"]
const TURNS: float = 10.0               ## days until a new season is wholly there
## rain, cloud, wind, how often. Snow falls instead of rain in winter
const WEATHER: Array[Dictionary] = [
	{"clear": [0.0, 0.05, 0.8, 28], "clouds": [0.0, 0.55, 1.0, 25], "wind": [0.0, 0.35, 2.0, 10], "soft rain": [0.55, 0.8, 1.0, 30], "heavy rain": [1.0, 1.0, 1.5, 5], "fog": [0.0, 0.6, 0.5, 2]},
	{"clear": [0.0, 0.05, 0.8, 42], "clouds": [0.0, 0.55, 1.0, 22], "wind": [0.0, 0.35, 2.0, 5], "soft rain": [0.55, 0.8, 1.0, 18], "heavy rain": [1.0, 1.0, 1.5, 10], "fog": [0.0, 0.6, 0.5, 3]},
	{"clear": [0.0, 0.05, 0.8, 18], "clouds": [0.0, 0.55, 1.0, 27], "wind": [0.0, 0.35, 2.0, 14], "soft rain": [0.55, 0.8, 1.0, 26], "heavy rain": [1.0, 1.0, 1.5, 7], "fog": [0.0, 0.6, 0.5, 8]},
	{"clear": [0.0, 0.05, 0.8, 20], "clouds": [0.0, 0.55, 1.0, 18], "wind": [0.0, 0.35, 2.0, 4], "soft snow": [0.0, 0.65, 0.7, 34], "snow": [0.0, 0.9, 1.0, 16], "fog": [0.0, 0.6, 0.5, 8]},
]
const SNOW: Dictionary[String, float] = {"soft snow": 0.5, "snow": 1.0}
const DARK: Array[float] = [0.0, -1.1, 0.2, 1.1]       ## so many hours earlier the evening comes, and later the morning


## how much of each season there is at this moment; together always 1
static func weights(seconds: float, south: bool = false, chosen: String = "") -> Array[float]:
	var out: Array[float] = [0.0, 0.0, 0.0, 0.0]
	if chosen in NAMES:
		out[NAMES.find(chosen)] = 1.0
		return out
	var d: Dictionary = Time.get_datetime_dict_from_unix_time(int(seconds))
	var months: int = posmod(int(d["month"]) - 3, 12)
	var i: int = months / 3
	var far: float = TURNS
	if months % 3 == 0:
		far = float(int(d["day"]) - 1) + int(d["hour"]) / 24.0
	var new: float = smoothstep(0.0, TURNS, far)
	if south:
		i = (i + 2) % 4
	out[i] = new
	out[(i + 3) % 4] = 1.0 - new
	return out


static func of(l: Life) -> Array[float]:
	return weights(l.clock.seconds(), l.settings.get("south", false), l.settings.get("season", ""))


static func strongest(w: Array[float]) -> int:
	return w.find(w.max())


static func name_of(w: Array[float]) -> String:
	return NAMES[strongest(w)]


static func darker(w: Array[float]) -> float:
	var out: float = 0.0
	for i: int in 4:
		out += w[i] * DARK[i]
	return out


## the hour whose light it has now: in winter the evening comes sooner and the morning later
static func light_hour(h: float, dark: float) -> float:
	var dawn: float = clampf((h - 4.0) / 2.5, 0.0, 1.0) * clampf((12.0 - h) / 5.5, 0.0, 1.0)
	var dusk: float = clampf((h - 12.0) / 6.0, 0.0, 1.0) * clampf((22.5 - h) / 4.5, 0.0, 1.0)
	return h + dark * (dusk - dawn)
