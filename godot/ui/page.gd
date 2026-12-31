class_name Page
extends CanvasLayer
## A sheet that lies over the world until it is put away:  var got = await page.closed

signal closed(what: Variant)

var life: Life
var sounds: Sounds
var paper: Paper
var body: VBoxContainer
var back_key: String = ""              ## closes it as well, besides Esc


func _init(l: Life, s: Sounds) -> void:
	life = l
	sounds = s
	layer = 6


func open_paper(wide: float, tall: float, tape: Color = Paper.TEAL) -> void:
	var dim: ColorRect = ColorRect.new()
	dim.color = Color(0.10, 0.09, 0.14, 0.42)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var mid: CenterContainer = CenterContainer.new()
	mid.set_anchors_preset(Control.PRESET_FULL_RECT)
	mid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if Paper.style == "glass":
		mid.theme = Paper.look()
	add_child(mid)
	paper = Paper.new(Paper.CREAM, Vector2(52, 40), 24.0)
	paper.tape = Color(tape, 0.75)
	paper.custom_minimum_size = Vector2(wide, tall)
	mid.add_child(paper)
	body = Paper.column(14)
	paper.add_child(body)
	sounds.play("paper", -10.0)


func shut(what: Variant = null) -> void:
	sounds.play("paper", -14.0, 0.85)
	closed.emit(what)
	queue_free()


func _input(e: InputEvent) -> void:
	if e.is_action_pressed("leave") or (back_key != "" and e.is_action_pressed(back_key)):
		get_viewport().set_input_as_handled()
		shut()


static func empty(n: Node) -> void:
	for c: Node in n.get_children():
		n.remove_child(c)
		c.queue_free()
