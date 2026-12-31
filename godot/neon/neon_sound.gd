class_name NeonSound
extends Node3D
## What the street sounds like where we stand: rain on the ground or on our window, signs, the canal, the core, a loose stone, and now and then the Line far away

const NEAR: Dictionary[String, Array] = {"sign": [-23.0, 1.4, 6.0], "canal": [-15.0, 4.0, 22.0], "core": [-15.0, 2.2, 13.0], "stone": [-13.0, 1.0, 5.0]}      # loudness beside it, how far it stays so, where it ends
const THROUGH: float = 0.30              ## what the walls of the house let in
const LOW: float = 6.2                   ## signs higher than this one hums for the pigeons

var line_in: float = 50.0                ## seconds until the Line passes
var stones: Callable                     ## gives the loose stones that lie in the street
var _all: Dictionary[String, AudioStreamPlayer] = {}
var _at: Dictionary[String, AudioStreamPlayer3D] = {}
var _signs: Array[AudioStreamPlayer3D] = []
var _line: AudioStreamPlayer3D
var _ear: AudioListener3D
var _in: float = 0.0


func _init(signs: Array) -> void:
	for k: String in ["rain", "city_window"]:
		var p: AudioStreamPlayer = AudioStreamPlayer.new()
		p.stream = _loop(k)
		p.bus = "Nature"
		p.volume_db = -80.0
		p.autoplay = true
		_all[k] = p
		add_child(p)
	for k: String in ["canal", "core", "stone"]:
		_at[k] = _spot(k)
	for s: Dictionary in signs:
		if float(s["at"][1]) < LOW:
			var p: AudioStreamPlayer3D = _spot("sign")
			p.position = Vector3(s["at"][0], s["at"][1], s["at"][2])
			p.pitch_scale = 1.0 + 0.03 * (_signs.size() % 4)          # no two tubes hum quite the same
			_signs.append(p)
	_at["core"].position = Vector3(NeonWorld.CORE.x, 1.4, NeonWorld.CORE.y)
	_line = AudioStreamPlayer3D.new()
	_line.stream = load("res://audio/city_line.ogg")
	_line.bus = "Nature"
	_line.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED      # it is always far; only its side changes
	add_child(_line)
	_ear = AudioListener3D.new()
	add_child(_ear)


func _ready() -> void:
	_ear.make_current()


func _loop(file: String) -> AudioStreamOggVorbis:
	var s: AudioStreamOggVorbis = load("res://audio/%s.ogg" % file)
	s.loop = true
	return s


func _spot(kind: String) -> AudioStreamPlayer3D:
	var p: AudioStreamPlayer3D = AudioStreamPlayer3D.new()
	p.stream = _loop("city_" + kind)
	p.bus = "Nature"
	p.volume_db = -80.0
	p.unit_size = NEAR[kind][1]
	p.max_distance = NEAR[kind][2]
	p.autoplay = true
	add_child(p)
	return p


## ear: where one listens; look: the way the eye looks; rain, fire: 0 to 1
func live(dt: float, ear: Vector3, look: Basis, inside: bool, rain: float, fire: float) -> void:
	_in = move_toward(_in, 1.0 if inside else 0.0, dt * 2.5 if dt > 0.0 else 1.0)
	var out: float = lerpf(1.0, THROUGH, _in)
	_ear.global_transform = Transform3D(look, ear)
	_all["rain"].volume_db = _db(rain * 0.40 * (1.0 - _in))
	_all["city_window"].volume_db = _db(rain * 0.62 * _in)
	for p: AudioStreamPlayer3D in _signs:
		p.volume_db = NEAR["sign"][0] + _db(out)
	_at["canal"].position = Vector3(clampf(ear.x, NeonMap.WATER.position.x, NeonMap.WATER.end.x), -0.6, minf(ear.z, NeonMap.WATER.end.y))
	_at["canal"].volume_db = NEAR["canal"][0] + _db(out)
	_at["core"].volume_db = NEAR["core"][0] + _db(out * clampf(fire, 0.0, 1.0))
	var stone: Vector2 = near_stone(Vector2(ear.x, ear.z))
	_at["stone"].volume_db = NEAR["stone"][0] + _db(0.0 if stone == Vector2.INF else out)
	if stone != Vector2.INF:
		_at["stone"].position = Vector3(stone.x, 0.1, stone.y)
	line_in -= dt
	if line_in <= 0.0:
		line_in = randf_range(170.0, 340.0)
		_line.play()
	if _line.playing:
		_line.position = ear + Vector3(lerpf(-70.0, 70.0, _line.get_playback_position() / 16.0), 18.0, -60.0)
		_line.volume_db = -19.0 + _db(out)


func near_stone(p: Vector2) -> Vector2:
	var best: Vector2 = Vector2.INF
	if stones.is_valid():
		for s: Vector2 in stones.call():
			if best == Vector2.INF or s.distance_to(p) < best.distance_to(p):
				best = s
	return best


func how_loud(what: String) -> float:
	return db_to_linear(_all[what].volume_db if _all.has(what) else _at[what].volume_db)


static func _db(v: float) -> float:
	return linear_to_db(maxf(v, 0.0001))
