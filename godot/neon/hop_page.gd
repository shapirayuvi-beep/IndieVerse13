class_name HopPage
extends Page
## The small game in the middle machine. One key: we circle round a planet, let go, and the next one catches us. Whoever misses floats home. Every hop lights a star; the stars become a picture, and then the next sky begins

const WIDE: Vector2 = Vector2(980.0, 540.0)
const SPEED: float = 430.0
const CATCH: float = 58.0              ## how far from its edge a planet still catches us
## pictures in the sky: points from 0 to 1, and which of them belong together
const SKIES: Array[Array] = [
	[[Vector2(0.1, 0.9), Vector2(0.0, 0.35), Vector2(0.15, 0.0), Vector2(0.38, 0.28), Vector2(0.65, 0.28), Vector2(0.88, 0.0), Vector2(1.0, 0.35), Vector2(0.9, 0.9)], [0, 1, 2, 3, 4, 5, 6, 7, 0]],
	[[Vector2(0.05, 0.25), Vector2(0.12, 0.85), Vector2(0.62, 0.85), Vector2(0.7, 0.25), Vector2(1.0, 0.35), Vector2(0.95, 0.65), Vector2(0.66, 0.7)], [0, 1, 2, 6, 5, 4, 3, 0]],
	[[Vector2(0.5, 1.0), Vector2(0.0, 0.42), Vector2(0.12, 0.05), Vector2(0.38, 0.03), Vector2(0.5, 0.25), Vector2(0.62, 0.03), Vector2(0.88, 0.05), Vector2(1.0, 0.42)], [0, 1, 2, 3, 4, 5, 6, 7, 0]],
]

var planets: Array[Vector3] = []       ## x, y, radius
var here: int = 0
var angle: float = PI
var turns: float = 1.0
var at: Vector2
var flies: Vector2 = Vector2.ZERO
var home: bool = false                 ## missed, and floating back
var lit: int = 0
var sky: int = 0
var _missed: int = 0
var _far: float = 0.0
var _cam: float = 0.0
var _rests: float = 0.0
var _t: float = 0.0
var _tail: Array[Vector2] = []
var _view: Control
var dice: RandomNumberGenerator = RandomNumberGenerator.new()


func _ready() -> void:
	open_paper(WIDE.x + 104, WIDE.y + 150, Paper.GOLD)
	_view = Control.new()
	_view.custom_minimum_size = WIDE
	_view.clip_contents = true
	_view.draw.connect(_paint)
	_view.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.is_pressed() and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
			go())
	body.add_child(_view)
	var r: HBoxContainer = Paper.row(24)
	body.add_child(r)
	var how: Label = Paper.label(Words.t("hop.how"), 21, Paper.SOFT)
	how.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.add_child(how)
	var b: Button = Paper.button(Words.t("hop.done"), shut.bind(null), 21)
	b.focus_mode = Control.FOCUS_NONE
	r.add_child(b)
	begin()


func begin() -> void:
	planets = [Vector3(180.0, WIDE.y * 0.55, 46.0)]
	for i: int in 3:
		_more()
	_place()


## the next planet is never further than one can fly, and after two misses it is large and near
func _more() -> void:
	var last: Vector3 = planets[-1]
	var easy: bool = _missed >= 2
	planets.append(Vector3(last.x + (dice.randf_range(250.0, 340.0) if not easy else 240.0), clampf(WIDE.y * 0.5 + dice.randf_range(-150.0, 150.0), last.y - 160.0, last.y + 160.0), dice.randf_range(34.0, 52.0) if not easy else 56.0))


func _place() -> void:
	var p: Vector3 = planets[here]
	at = Vector2(p.x, p.y) + Vector2.from_angle(angle) * (p.z + 20.0)


## lets go
func go() -> void:
	if flies != Vector2.ZERO or home or _rests > 0.0:
		return
	flies = Vector2.from_angle(angle) * SPEED
	_far = 0.0
	sounds.play("swish", -14.0, 1.3)


func _process(dt: float) -> void:
	live(minf(dt, 0.05))
	_view.queue_redraw()


func live(dt: float) -> void:
	_t += dt
	_cam = lerpf(_cam, planets[here].x - 180.0, 1.0 - exp(-dt * 3.0))
	if _rests > 0.0:                                      # a finished picture shines for a moment
		_rests -= dt
		if _rests <= 0.0:
			lit = 0
			sky = (sky + 1) % SKIES.size()
	_tail.append(at)
	if _tail.size() > 22:
		_tail.remove_at(0)
	if home:
		var p: Vector3 = planets[here]
		var to: Vector2 = Vector2(p.x, p.y) + Vector2.from_angle(angle) * (p.z + 20.0)
		at = at.move_toward(to, dt * 520.0)
		home = at.distance_to(to) > 2.0
	elif flies != Vector2.ZERO:
		at += flies * dt
		_far += SPEED * dt
		for i: int in range(here + 1, planets.size()):
			var q: Vector3 = planets[i]
			if at.distance_to(Vector2(q.x, q.y)) < q.z + CATCH:
				_caught(i)
				return
		if _far > 620.0:
			flies = Vector2.ZERO
			home = true
			_missed += 1
			sounds.play("missed", -18.0)
			if _missed >= 2:                              # it comes a little nearer, and says nothing about it
				planets.resize(here + 1)
				for i: int in 3:
					_more()
	else:
		angle += turns * dt * 2.3
		_place()


func _caught(i: int) -> void:
	var q: Vector3 = planets[i]
	angle = (at - Vector2(q.x, q.y)).angle()
	turns = -turns
	flies = Vector2.ZERO
	here = i
	_missed = 0
	while planets.size() < here + 4:
		_more()
	if _rests > 0.0:
		return
	lit += 1
	sounds.play("got", -16.0, 1.0 + 0.06 * lit)
	if lit >= (SKIES[sky][0] as Array).size():
		_rests = 2.6
		sounds.play("friend", -10.0)


func _paint() -> void:
	_view.draw_rect(Rect2(Vector2.ZERO, WIDE), Color(0.035, 0.03, 0.10))
	for i: int in 70:
		var p: Vector2 = Vector2(fposmod(i * 197.3 - _cam * (0.10 + 0.12 * (i % 3)), WIDE.x), fposmod(i * 83.7, WIDE.y))
		_view.draw_rect(Rect2(p, Vector2.ONE * (2.0 + i % 2)), Color(0.7, 0.75, 1.0, 0.18 + 0.12 * (i % 3)))
	_picture()
	var move: Vector2 = Vector2(-_cam, 0.0)
	for i: int in planets.size():
		var q: Vector3 = planets[i]
		var c: Vector2 = Vector2(q.x, q.y) + move
		if c.x < -140.0 or c.x > WIDE.x + 140.0:
			continue
		var hue: Color = Color.from_hsv(fposmod(0.55 + i * 0.137, 1.0), 0.62, 1.0)
		_view.draw_arc(c, q.z + 20.0, 0.0, TAU, 48, Color(hue, 0.30 if i != here else 0.6), 2.0, true)
		_view.draw_circle(c, q.z, hue.darkened(0.55), true, -1.0, true)
		_view.draw_circle(c - Vector2(q.z, q.z) * 0.14, q.z * 0.80, hue.darkened(0.28), true, -1.0, true)
		_view.draw_circle(c - Vector2(q.z, q.z) * 0.30, q.z * 0.42, hue.darkened(0.06), true, -1.0, true)
		if i % 3 == 1:
			_view.draw_set_transform(c, -0.35, Vector2(1.0, 0.26))
			_view.draw_arc(Vector2.ZERO, q.z * 1.55, -0.15, PI + 0.15, 40, hue.lightened(0.4), 5.0, true)
			_view.draw_set_transform(Vector2.ZERO)
	if flies == Vector2.ZERO and not home:                # where we would fly now
		for i: int in range(1, 6):
			_view.draw_circle(at + move + Vector2.from_angle(angle) * i * 17.0, 2.6, Color(1, 1, 1, 0.55 - 0.09 * i), true, -1.0, true)
	for i: int in _tail.size():
		_view.draw_circle(_tail[i] + move, 2.0 + 8.0 * i / _tail.size(), Color(1.0, 0.55, 0.8, 0.5 * i / _tail.size()), true, -1.0, true)
	_view.draw_circle(at + move, 13.0, Color(1.0, 0.86, 0.45), true, -1.0, true)
	for s: float in [-4.5, 4.5]:
		_view.draw_circle(at + move + Vector2(s, -2.0), 2.3, Color(0.16, 0.08, 0.2), true, -1.0, true)


func _picture() -> void:
	var points: Array = SKIES[sky][0]
	var line: Array = SKIES[sky][1]
	var box: Rect2 = Rect2(WIDE.x * 0.5 - 270.0, 90.0, 540.0, 360.0)      # large, behind everything
	var whole: bool = _rests > 0.0
	for i: int in line.size() - 1:
		if whole or maxi(line[i], line[i + 1]) < lit:
			_view.draw_line(box.position + points[line[i]] * box.size, box.position + points[line[i + 1]] * box.size, Color(0.55, 0.9, 1.0, 0.8 if whole else 0.22), 2.0, true)
	for i: int in points.size():
		var p: Vector2 = box.position + points[i] * box.size
		_view.draw_circle(p, 6.0 if i < lit else 3.0, Color(1.0, 0.95, 0.75, 0.85) if i < lit else Color(0.6, 0.65, 0.9, 0.4), true, -1.0, true)
		if i < lit:
			_view.draw_circle(p, 13.0, Color(0.6, 0.9, 1.0, 0.16), true, -1.0, true)


func _input(e: InputEvent) -> void:
	if (e.is_action_pressed("use") and not e is InputEventMouse) or e.is_action_pressed("act") or e.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		if not e.is_echo():
			go()
		return
	super(e)
