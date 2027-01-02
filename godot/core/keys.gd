class_name Keys
extends RefCounted
## Every action with its first keys and buttons. The game asks for actions by name only, so that each of them can be changed

const KEYS: Dictionary[String, Array] = {
	"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "up": [KEY_W, KEY_UP], "down": [KEY_S, KEY_DOWN],
	"run": [KEY_SHIFT], "act": [KEY_E, KEY_ENTER], "turn_left": [KEY_Z], "turn_right": [KEY_X], "tilt": [KEY_C], "help": [KEY_H], "leave": [KEY_ESCAPE],
	"use": [KEY_SPACE], "next_tool": [KEY_Q], "pockets": [KEY_TAB], "journal": [KEY_J], "arrange": [KEY_B], "undo": [KEY_U], "away": [KEY_R, KEY_DELETE], "tool1": [KEY_1], "tool2": [KEY_2], "tool3": [KEY_3], "tool4": [KEY_4],
}
const BUTTONS: Dictionary[String, int] = {"run": JOY_BUTTON_B, "act": JOY_BUTTON_A, "use": JOY_BUTTON_X, "next_tool": JOY_BUTTON_LEFT_SHOULDER, "pockets": JOY_BUTTON_Y, "journal": JOY_BUTTON_START, "leave": JOY_BUTTON_BACK, "tilt": JOY_BUTTON_RIGHT_STICK, "turn_left": JOY_BUTTON_DPAD_LEFT, "turn_right": JOY_BUTTON_DPAD_RIGHT, "help": JOY_BUTTON_DPAD_UP, "arrange": JOY_BUTTON_DPAD_DOWN}
const STICKS: Dictionary[String, Array] = {"left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0], "up": [JOY_AXIS_LEFT_Y, -1.0], "down": [JOY_AXIS_LEFT_Y, 1.0]}


static func set_up() -> void:
	for pair: Array in [["ui_accept", KEY_E], ["ui_left", KEY_A], ["ui_right", KEY_D], ["ui_up", KEY_W], ["ui_down", KEY_S]]:      # pages can be used without leaving WASD and E
		if InputMap.action_get_events(pair[0]).any(func(o: InputEvent) -> bool: return o is InputEventKey and (o as InputEventKey).physical_keycode == pair[1]):
			continue
		var u: InputEventKey = InputEventKey.new()
		u.physical_keycode = pair[1]
		InputMap.action_add_event(pair[0], u)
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
