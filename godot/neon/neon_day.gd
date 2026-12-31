class_name NeonDay
extends RefCounted
## The light of every hour in the city. Between two rows of the table the colours flow into each other. The night row is the sample as Yuval liked it.

const NAMES: Dictionary[String, float] = {"before dawn": 5.0, "dawn": 6.5, "morning": 9.0, "noon": 12.0, "afternoon": 15.0, "golden hour": 17.5, "dusk": 19.0, "night": 22.0}
## hour: sun colour, its strength, height and direction in degrees, light from everywhere, how much, sky above, sky between the towers, fog, how much, light that falls from the sky
const TABLE: Array[Array] = [
	[0.0, "8c9cff", 0.0, 62.0, 24.0, "95abd9", 0.42, "26314f", "7f4590", "654e89", 0.011, "26314f", 0.0],
	[4.0, "8c9cff", 0.0, 62.0, 24.0, "95abd9", 0.42, "26314f", "7f4590", "654e89", 0.011, "26314f", 0.0],
	[5.2, "8ea4ff", 0.02, 30.0, 60.0, "8ea8e0", 0.44, "2a3f74", "5f58a8", "54589c", 0.014, "7088d0", 0.12],
	[6.5, "ff9c94", 0.34, 16.0, 165.0, "a498dc", 0.44, "5a6cc0", "e88ca4", "a07cb0", 0.009, "b49ce0", 0.28],
	[9.0, "ffd8b0", 0.62, 48.0, 140.0, "a8b4e0", 0.42, "6aa4da", "f0c4ac", "b4a8c0", 0.005, "c0d0f4", 0.40],
	[12.0, "fff0d0", 0.80, 74.0, 100.0, "a4c0e4", 0.42, "3fa6cc", "a4dcdc", "88b4c0", 0.004, "b4e0f0", 0.46],
	[15.0, "ffd08c", 0.72, 48.0, 200.0, "a4b0e4", 0.42, "549cd4", "f4cc94", "b4a4a8", 0.005, "b0c4f4", 0.38],
	[17.5, "ff8c3c", 0.74, 14.0, 172.0, "9484d0", 0.42, "5c5cb4", "ff8444", "b06a6c", 0.008, "a488dc", 0.22],
	[18.9, "d060b8", 0.14, 14.0, 172.0, "9488dc", 0.42, "34337c", "b04a92", "7c4a90", 0.011, "7868cc", 0.12],
	[20.2, "8c9cff", 0.0, 62.0, 24.0, "95abd9", 0.42, "26314f", "7f4590", "654e89", 0.011, "26314f", 0.0],
	[24.0, "8c9cff", 0.0, 62.0, 24.0, "95abd9", 0.42, "26314f", "7f4590", "654e89", 0.011, "26314f", 0.0],
]


class Look:
	var sun: Color
	var power: float
	var up: float
	var side: float
	var ambient: Color
	var ambient_power: float
	var top: Color
	var low: Color
	var fog: Color
	var fog_much: float
	var fall: Color
	var fall_much: float               ## 0 at night: then only lamps, signs and what is everywhere
	var neon: float                    ## how strongly the signs burn. They never go out
	var windows: float


static func at(hour: float) -> Look:
	var h: float = fposmod(hour, 24.0)
	var i: int = 0
	while float(TABLE[i + 1][0]) <= h:
		i += 1
	var a: Array = TABLE[i]
	var b: Array = TABLE[i + 1]
	var t: float = smoothstep(0.0, 1.0, (h - float(a[0])) / (float(b[0]) - float(a[0])))
	var l: Look = Look.new()
	l.sun = Day._mix(a[1], b[1], t)
	l.power = lerpf(a[2], b[2], t)
	l.up = lerpf(a[3], b[3], t)
	l.side = lerpf(a[4], b[4], t)
	l.ambient = Day._mix(a[5], b[5], t)
	l.ambient_power = lerpf(a[6], b[6], t)
	l.top = Day._mix(a[7], b[7], t)
	l.low = Day._mix(a[8], b[8], t)
	l.fog = Day._mix(a[9], b[9], t)
	l.fog_much = lerpf(a[10], b[10], t)
	l.fall = Day._mix(a[11], b[11], t)
	l.fall_much = lerpf(a[12], b[12], t)
	l.neon = 1.0 - 0.45 * smoothstep(5.0, 7.5, h) * (1.0 - smoothstep(18.667, 19.333, h))
	l.windows = 1.0 - 0.6 * smoothstep(6.0, 8.5, h) * (1.0 - smoothstep(16.8, 18.9, h))
	return l
