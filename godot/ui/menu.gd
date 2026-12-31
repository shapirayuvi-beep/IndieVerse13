class_name Menu
extends Page
## Esc: loudness, how round the planet is, relaxed timing. Closes with "quit" or nothing

signal changed

var more: PackedStringArray = ["bend"]  ## what else can be set in this place

func _ready() -> void:
	open_paper(760, 640)
	body.add_child(Paper.head(Words.t("menu"), 32))
	for k: String in ["music", "nature", "things", "voices"]:
		var r: HBoxContainer = Paper.row(20)
		var l: Label = Paper.label(Words.t("menu." + k), 22)
		l.custom_minimum_size.x = 200
		r.add_child(l)
		var s: HSlider = HSlider.new()
		s.max_value = 1.0
		s.step = 0.05
		s.value = life.settings[k]
		s.custom_minimum_size = Vector2(400, 30)
		s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		s.value_changed.connect(func(v: float) -> void:
			life.settings[k] = v
			changed.emit())
		r.add_child(s)
		body.add_child(r)
	_switch("menu.relaxed", func() -> bool: return life.settings["relaxed"], func(on: bool) -> void: life.settings["relaxed"] = on)
	if "high" in more:
		_switch("menu.high", func() -> bool: return life.settings["high"], func(on: bool) -> void: life.settings["high"] = on)
	if "bend" in more:
		_switch("menu.bend", func() -> bool: return life.settings["bend"] > 0.5, func(on: bool) -> void: life.settings["bend"] = 1.0 if on else 0.3)
	if "text" in more:
		_switch("menu.text", func() -> bool: return life.settings["text"] > 1.0, func(on: bool) -> void: life.settings["text"] = 1.4 if on else 1.0)
	_switch("menu.hints", func() -> bool: return life.settings["hints"], func(on: bool) -> void: life.settings["hints"] = on)
	_switch("menu.full", func() -> bool: return DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN, func(on: bool) -> void: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED))
	var two: HBoxContainer = Paper.row(16)
	var b: Button = Paper.button(Words.t("menu.back"), shut, 24)
	two.add_child(b)
	two.add_child(Paper.button(Words.t("menu.quit"), shut.bind("quit"), 24))
	body.add_child(two)
	b.grab_focus.call_deferred()


func _switch(key: String, read: Callable, write: Callable) -> void:
	var r: HBoxContainer = Paper.row(20)
	var l: Label = Paper.label(Words.t(key), 22)
	l.custom_minimum_size.x = 300
	r.add_child(l)
	var b: Button = Button.new()
	b.theme = Paper.look()
	b.custom_minimum_size.x = 110
	b.add_theme_font_size_override("font_size", int(20 * Paper.big))
	b.text = Words.t("menu.on" if read.call() else "menu.off")
	b.pressed.connect(func() -> void:
		write.call(not read.call())
		b.text = Words.t("menu.on" if read.call() else "menu.off")
		changed.emit())
	r.add_child(b)
	body.add_child(r)
