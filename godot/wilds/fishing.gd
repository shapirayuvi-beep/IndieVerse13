class_name Fishing
extends RefCounted
## One throw of the rod, as rules only: the float lands, somebody is curious, touches it a few times, and then means it.

signal touched                          ## a little pull: not yet
signal bitten                           ## the low note: now
signal ended(how: String)               ## "got", "early", "late", "nobody", "home"

const FLY: float = 0.55
const WINDOW: float = 0.75
const RELAXED: float = 2.2

var state: String = "fly"               ## fly, wait, bite, over
var fish: String = ""                   ## who is there; empty while nobody has seen the float
var window: float = WINDOW
var _touches: int = 0
var _left: float = FLY
var _dice: RandomNumberGenerator


func _init(dice: RandomNumberGenerator, relaxed: bool) -> void:
	_dice = dice
	window = RELAXED if relaxed else WINDOW


## a fish has come to the float
func curious(id: String) -> void:
	if fish == "" and state == "wait":
		fish = id
		_touches = _dice.randi_range(0, int(Shelf.one("items", id).get("bites", 1)) + 1)
		_left = _dice.randf_range(0.5, 1.3)


func tick(dt: float) -> void:
	_left -= dt
	if _left > 0.0 or state == "over":
		return
	if state == "fly":
		state = "wait"
	elif state == "bite":
		_end("late")
	elif fish != "":
		if _touches > 0:
			_touches -= 1
			_left = _dice.randf_range(0.7, 1.9)
			touched.emit()
		else:
			state = "bite"
			_left = window
			bitten.emit()


## the player pulls
func pull() -> void:
	if state == "bite":
		_end("got")
	elif state == "wait":
		_end("early" if fish != "" else "home")


func _end(how: String) -> void:
	state = "over"
	ended.emit(how)
