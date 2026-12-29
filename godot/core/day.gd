class_name Day
extends RefCounted
## The light of every hour. Between two rows of the table the colours flow into each other.

const NAMES: Dictionary[float, String] = {6.2: "Dawn", 11.0: "Noon", 16.4: "Golden hour", 19.3: "Dusk", 22.5: "Night"}
## hour: sun colour, sun strength, sun height in degrees, sun direction in degrees, ambient colour, ambient strength, sky top, sky low, air far away, night
const TABLE: Array[Array] = [
	[0.0, "8fa8e6", 0.42, 52.0, 30.0, "5a6db0", 0.52, "0f1838", "2b3f74", "2a3c6c", 1.0],
	[4.8, "8fa8e6", 0.36, 44.0, 40.0, "5a6db0", 0.52, "16204a", "3d4f86", "34487a", 1.0],
	[6.2, "ffbf94", 0.95, 17.0, 98.0, "a9a4d6", 0.62, "7f9bd6", "ffd2b4", "e6c3bd", 0.35],
	[8.0, "ffe6c0", 1.25, 34.0, 88.0, "aec4e6", 0.62, "5cabea", "cdeaf4", "bcdcea", 0.0],
	[11.0, "fff2d8", 1.35, 54.0, 72.0, "b4cdea", 0.66, "4aa0ea", "b4e0f6", "a6d8f0", 0.0],
	[14.0, "ffecc4", 1.35, 47.0, -58.0, "b4cae6", 0.64, "54a6e6", "c4e4f2", "b0daea", 0.0],
	[16.4, "ffcf8a", 1.35, 29.0, -78.0, "b6bfdf", 0.62, "79aede", "ffe6bd", "eed8bb", 0.05],
	[18.2, "ffa872", 1.05, 14.0, -88.0, "a9a6d4", 0.62, "7488cc", "ffc29a", "dca398", 0.55],
	[19.3, "c8a4b4", 0.48, 22.0, -60.0, "7884c4", 0.62, "3a4388", "c98a9c", "8f7398", 0.95],
	[21.0, "8fa8e6", 0.42, 40.0, 10.0, "5a6db0", 0.54, "141d42", "33467c", "2e4070", 1.0],
	[24.0, "8fa8e6", 0.42, 52.0, 30.0, "5a6db0", 0.52, "0f1838", "2b3f74", "2a3c6c", 1.0],
]


class Light:
	var sun: Color
	var power: float
	var up: float
	var side: float
	var ambient: Color
	var ambient_power: float
	var top: Color
	var low: Color
	var air: Color
	var night: float


static func at(hour: float) -> Light:
	var h: float = fposmod(hour, 24.0)
	var i: int = 0
	while float(TABLE[i + 1][0]) <= h:
		i += 1
	var a: Array = TABLE[i]
	var b: Array = TABLE[i + 1]
	var t: float = smoothstep(0.0, 1.0, (h - float(a[0])) / (float(b[0]) - float(a[0])))
	var l: Light = Light.new()
	l.sun = _mix(a[1], b[1], t)
	l.power = lerpf(a[2], b[2], t)
	l.up = lerpf(a[3], b[3], t)
	l.side = lerpf(a[4], b[4], t)
	l.ambient = _mix(a[5], b[5], t)
	l.ambient_power = lerpf(a[6], b[6], t)
	l.top = _mix(a[7], b[7], t)
	l.low = _mix(a[8], b[8], t)
	l.air = _mix(a[9], b[9], t)
	l.night = lerpf(a[10], b[10], t)
	return l


static func _mix(a: String, b: String, t: float) -> Color:
	return Color.html(a).srgb_to_linear().lerp(Color.html(b).srgb_to_linear(), t).linear_to_srgb()
