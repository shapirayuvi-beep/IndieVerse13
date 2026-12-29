class_name Sounds
extends Node
## Short sounds and the quiet music. Four buses with a loudness each: Music, Nature, Things, Voices

const BUSES: Dictionary[String, String] = {"Music": "music", "Nature": "nature", "Things": "things", "Voices": "voices"}

var _free: Array[AudioStreamPlayer] = []
var _music: AudioStreamPlayer
var _pause: float = 6.0
var _next: int = 0


static func make_buses() -> void:
	for b: String in BUSES:
		if AudioServer.get_bus_index(b) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, b)


func _ready() -> void:
	for i: int in 14:
		var p: AudioStreamPlayer = AudioStreamPlayer.new()
		add_child(p)
		_free.append(p)
	_music = AudioStreamPlayer.new()
	_music.bus = "Music"
	add_child(_music)


func loud(settings: Dictionary) -> void:
	for b: String in BUSES:
		var v: float = settings[BUSES[b]]
		AudioServer.set_bus_volume_db(AudioServer.get_bus_index(b), linear_to_db(maxf(0.0001, v * v * 1.4)))


func play(sound: String, db: float = -8.0, pitch: float = 1.0, bus: String = "Things") -> void:
	var file: String = "res://audio/%s.wav" % sound
	if not ResourceLoader.exists(file):
		file = "res://audio/%s.ogg" % sound
	var p: AudioStreamPlayer = _free[_next]
	_next = (_next + 1) % _free.size()
	p.stream = load(file)
	p.volume_db = db
	p.pitch_scale = pitch
	p.bus = bus
	p.play()


## music comes and goes: one piece, then a while of nothing but the evening
func music(hour: float, dt: float) -> void:
	if _music.playing:
		return
	_pause -= dt
	if _pause > 0.0:
		return
	_pause = randf_range(35.0, 80.0)
	_music.stream = load("res://audio/music_%s.ogg" % ("night" if hour >= 21.3 or hour < 5.0 else ("evening" if hour >= 16.0 else "day")))
	_music.volume_db = -6.0
	_music.play()


func hush() -> void:
	create_tween().tween_property(_music, "volume_db", -50.0, 2.0).finished.connect(_music.stop)
