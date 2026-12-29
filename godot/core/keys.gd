class_name Keys
extends RefCounted
## Every action with its first keys and buttons. The game asks for actions by name only, so that each of them can be changed

const KEYS: Dictionary[String, Array] = {
	"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "up": [KEY_W, KEY_UP], "down": [KEY_S, KEY_DOWN],
	"run": [KEY_SHIFT], "act": [KEY_E, KEY_ENTER], "turn_left": [KEY_Q], "turn_right": [KEY_R], "tilt": [KEY_C], "later": [KEY_T], "help": [KEY_H], "leave": [KEY_ESCAPE],
}
const BUTTONS: Dictionary[String, int] = {"run": JOY_BUTTON_B, "act": JOY_BUTTON_A, "turn_left": JOY_BUTTON_LEFT_SHOULDER, "turn_right": JOY_BUTTON_RIGHT_SHOULDER, "tilt": JOY_BUTTON_RIGHT_STICK, "later": JOY_BUTTON_BACK, "help": JOY_BUTTON_START}
const STICKS: Dictionary[String, Array] = {"left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0], "up": [JOY_AXIS_LEFT_Y, -1.0], "down": [JOY_AXIS_LEFT_Y, 1.0]}


static func set_up() -> void:
	for a: String in KEYS:
		if InputMap.has_action(a):
			continue
		InputMap.add_action(a, 0.2)
		for k: Key in KEYS[a]:
			var e: InputEventKey = InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(a, e)
		if BUTTONS.has(a):
			var b: InputEventJoypadButton = InputEventJoypadButton.new()
			b.button_index = BUTTONS[a] as JoyButton
			InputMap.action_add_event(a, b)
		if STICKS.has(a):
			var s: InputEventJoypadMotion = InputEventJoypadMotion.new()
			s.axis = STICKS[a][0]
			s.axis_value = STICKS[a][1]
			InputMap.action_add_event(a, s)
