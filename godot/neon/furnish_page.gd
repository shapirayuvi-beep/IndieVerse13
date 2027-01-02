class_name FurnishPage
extends Page
## Setting up the house. Three states: we look round with a ring of light on the floor; we hold a piece; or the catalogue is open.
## Everything by keys and by mouse. Nothing is ever lost: undo goes back as far as this page is open

const FAMILIES: PackedStringArray = ["sit", "table", "light", "green", "play", "floor"]
const SPEED: float = 3.4

var house: NeonHouse
var pointer: Vector2
var held: Dictionary = {}               ## the piece in our hands
var riders: Array = []                  ## and what stands on it: [thing, how far from its middle]
var listing: bool = false
var shop: bool = false                  ## at the stall: only the catalogue, and what one takes is sent home
var family: int = 0
var _was: Array = []                    ## how the house was before each step
var _before: Array = []                 ## and before we took the piece up
var _new: bool = false
var _node: Node3D
var _ring: MeshInstance3D
var _paint: StandardMaterial3D
var _name: Label
var _line: Label
var _keys: Label
var _list: Paper
var _grid: GridContainer
var _tabs: HBoxContainer
var _bar: HBoxContainer
var _dye: int = 1


func _init(l: Life, s: Sounds, h: NeonHouse, at_stall: bool = false) -> void:
	super(l, s)
	house = h
	shop = at_stall


func _ready() -> void:
	sounds.play("paper", -12.0)
	var low: Paper = Paper.new(Paper.CREAM, Vector2(26, 14), 20.0)
	low.theme = Paper.look()
	low.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE, Control.PRESET_MODE_MINSIZE, 20)
	low.grow_vertical = Control.GROW_DIRECTION_BEGIN
	low.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(low)
	var all: VBoxContainer = Paper.column(6)
	low.add_child(all)
	var top: HBoxContainer = Paper.row(18)
	all.add_child(top)
	_name = Paper.label("", 25, Paper.CORAL)
	top.add_child(_name)
	_line = Paper.label("", 19, Paper.SOFT)
	_line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_line.clip_text = true
	top.add_child(_line)
	_bar = Paper.row(8)
	top.add_child(_bar)
	_keys = Paper.label("", 17, Paper.SOFT)
	_keys.clip_text = true
	all.add_child(_keys)
	_catalogue()
	if shop:
		_open(true)
		return
	pointer = house.city.who.at
	house.city.pointer = pointer
	_ring = MeshInstance3D.new()
	_ring.mesh = BoxMesh.new()
	_paint = StandardMaterial3D.new()
	_paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_paint.no_depth_test = true
	_ring.material_override = _paint
	_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	house.add_child(_ring)
	_show()


func _exit_tree() -> void:
	for n: Node in [_node, _ring]:
		if n and is_instance_valid(n):
			n.queue_free()


# ------------------------------------------------------------------ the catalogue
func _catalogue() -> void:
	_list = Paper.new(Paper.CREAM, Vector2(28, 20), 22.0)
	_list.theme = Paper.look()
	_list.tape = Color(Paper.TEAL, 0.75)
	_list.mouse_filter = Control.MOUSE_FILTER_STOP
	_list.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_list.offset_left = 120
	_list.offset_right = -120
	_list.offset_bottom = -140
	_list.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(_list)
	var c: VBoxContainer = Paper.column(12)
	_list.add_child(c)
	_tabs = Paper.row(8)
	c.add_child(_tabs)
	for i: int in FAMILIES.size():
		var b: Button = Paper.button(Words.pages("furnish.families")[i], _turn_to.bind(i), 20)
		b.focus_mode = Control.FOCUS_NONE
		_tabs.add_child(b)
	_grid = GridContainer.new()
	_grid.columns = 9
	_grid.add_theme_constant_override("h_separation", 8)
	_grid.add_theme_constant_override("v_separation", 8)
	c.add_child(_grid)
	_list.visible = false


func _turn_to(i: int) -> void:
	family = posmod(i, FAMILIES.size())
	for k: int in _tabs.get_child_count():
		(_tabs.get_child(k) as Button).modulate = Color.WHITE if k == family else Color(0.72, 0.72, 0.8)
	empty(_grid)
	for id: String in NeonHouse.catalogue():
		var row: Dictionary = NeonHouse.catalogue()[id]
		if row["family"] != FAMILIES[family]:
			continue
		var b: Button = Paper.button("", _take_new.bind(id))
		b.custom_minimum_size = Vector2(126, 126)
		b.focus_entered.connect(func() -> void:
			_name.text = row["name"]
			_line.text = Words.t("furnish.does." + (row["does"] as String)))
		var t: TextureRect = TextureRect.new()
		t.texture = house.picture(id)
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(t)
		_grid.add_child(b)
	(_grid.get_child(0) as Button).grab_focus.call_deferred()
	sounds.play("pop", -16.0, 1.0 + 0.06 * family)


func _open(on: bool) -> void:
	listing = on
	_list.visible = on
	if on:
		_turn_to(family)
	_show()


func _take_new(id: String) -> void:
	if shop:
		var room: bool = house.send(id, _dye)
		_dye = _dye % 7 + 1
		sounds.play("got" if room else "pop", -12.0)
		_line.text = Words.t("furnish.sent" if room else "furnish.full")
		return
	if house.things().size() >= NeonHouse.MOST:
		_line.text = Words.t("furnish.full")
		sounds.play("pop", -12.0, 0.7)
		return
	_open(false)
	_before = house.things().duplicate(true)
	_new = true
	var row: Dictionary = NeonHouse.catalogue()[id]
	_hold({"id": id, "x": pointer.x, "z": pointer.y, "turn": 0 if row.get("flat", false) else 3, "dye": _dye, "up": int(house.city.upstairs()), "on": true})


# ------------------------------------------------------------------ in our hands
func _hold(t: Dictionary) -> void:
	held = t
	_dress()
	_follow()
	sounds.play("rustle", -12.0, 1.1)
	_show()


func _dress() -> void:
	if _node:
		_node.queue_free()
	_node = Node3D.new()
	_node.add_child(house.make(held))
	house._lights = house._lights.filter(func(l: OmniLight3D) -> bool: return not _node.is_ancestor_of(l))      # it shines on us only when it stands
	for r: Array in riders:
		var n: Node3D = house.make(r[0])
		house._lights = house._lights.filter(func(l: OmniLight3D) -> bool: return not n.is_ancestor_of(l))
		n.position = Vector3(r[1].x, NeonHouse.catalogue()[held["id"]]["top"], r[1].y)
		_node.add_child(n)
	house.add_child(_node)


## the piece goes where the ring is, but never into the outer walls
func _follow() -> void:
	var half: Vector2 = NeonHouse.wide(held) * 0.5
	var r: Rect2 = NeonHouse.GROUND[_part()]
	var p: Vector2 = (pointer / NeonHouse.STEP).round() * NeonHouse.STEP
	held["x"] = clampf(p.x, r.position.x + half.x, r.end.x - half.x)
	held["z"] = clampf(p.y, r.position.y + half.y, r.end.y - half.y)


func _pick() -> void:
	var t: Dictionary = under_ring()
	if t.is_empty():
		_open(true)
		return
	var all: Array = house.things()
	_before = all.duplicate(true)
	_new = false
	riders = []
	for o: Dictionary in all.duplicate():
		if is_same(NeonHouse.under(o, all), t):
			riders.append([o, Vector2(float(o["x"]) - float(t["x"]), float(o["z"]) - float(t["z"]))])
	_drop_from(all, t)
	for r: Array in riders:
		_drop_from(all, r[0])
	house.build()
	pointer = Vector2(t["x"], t["z"])
	_hold(t)


static func _drop_from(all: Array, t: Dictionary) -> void:
	for i: int in all.size():
		if is_same(all[i], t):
			all.remove_at(i)
			return


func why_not() -> String:
	return house.why_not(held, house.things())


func _put() -> void:
	var why: String = why_not()
	if why == "" and not NeonHouse.flat(held) and not house.ways_open(_part(), house.things() + [held]):
		why = "way"
	if why != "":
		sounds.play("pop", -10.0, 0.6)
		_line.text = Words.t("furnish.no." + why)
		return
	var all: Array = house.things()
	all.append(held)
	for r: Array in riders:
		r[0]["x"] = float(held["x"]) + r[1].x
		r[0]["z"] = float(held["z"]) + r[1].y
		all.append(r[0])
	_dye = held["dye"]
	sounds.play("step_soft1", -4.0, 0.7)
	_done()


func _done() -> void:
	_was.append(_before)
	_let_go()


func _let_go() -> void:
	held = {}
	riders = []
	if _node:
		_node.queue_free()
		_node = null
	house.build()
	_show()


func _cancel() -> void:
	life.me["things"] = _before
	sounds.play("rustle", -14.0, 0.9)
	_let_go()


## back into the catalogue it goes
func _away() -> void:
	if held.is_empty():
		var t: Dictionary = under_ring()
		if t.is_empty():
			return
		_pick()
	sounds.play("whoosh", -16.0, 1.5)
	if _new:
		_let_go()
	else:
		_done()
	_line.text = Words.t("furnish.away")


func _undo() -> void:
	if not held.is_empty():
		_cancel()
		return
	if _was.is_empty():
		return
	life.me["things"] = _was.pop_back()
	sounds.play("paper", -14.0, 0.9)
	house.build()
	_show()


func _turn(by: int) -> void:
	if held.is_empty():
		return
	held["turn"] = posmod(int(held["turn"]) + by, 4)
	for r: Array in riders:
		r[1] = (r[1] as Vector2).rotated(-by * PI * 0.5)
		r[0]["turn"] = posmod(int(r[0]["turn"]) + by, 4)
	sounds.play("pop", -18.0, 1.2)
	_dress()
	_follow()


func _colour() -> void:
	var t: Dictionary = held if not held.is_empty() else under_ring()
	if t.is_empty():
		return
	if held.is_empty():
		_was.append(house.things().duplicate(true))
	t["dye"] = (int(t["dye"]) + 1) % NeonHouse.DYES.size()
	_dye = t["dye"]
	sounds.play("pop", -14.0, 0.9 + 0.05 * _dye)
	if held.is_empty():
		house.build()
	else:
		_dress()
		_follow()


# ------------------------------------------------------------------ the ring on the floor
func _part() -> String:
	return "garden" if house.city.upstairs() else ("home" if pointer.y < -11.0 else "rooms")


## the piece one would take up now: what stands on a table before the table, a rug last
func under_ring() -> Dictionary:
	var best: Dictionary = {}
	var much: float = INF
	for t: Dictionary in house.things():
		if NeonHouse.part(t) != _part() or not NeonHouse.foot(t).grow(0.12).has_point(pointer):
			continue
		var size: float = NeonHouse.wide(t).x * NeonHouse.wide(t).y + (100.0 if NeonHouse.flat(t) else 0.0)
		if size < much:
			much = size
			best = t
	return best


func _process(dt: float) -> void:
	if shop:
		return
	if not listing:
		var push: Vector2 = Input.get_vector("left", "right", "up", "down")
		if push != Vector2.ZERO:
			_point(pointer + house.city.eye.on_map(push) * dt * SPEED * (1.7 if Input.is_action_pressed("run") else 1.0))
	house.city.pointer = pointer
	var t: Dictionary = held
	if held.is_empty():
		t = under_ring()
		_say(t)
	else:
		_follow()
		_node.position = Vector3(held["x"], NeonHouse.height(held, house.things()) + 0.05 + 0.02 * sin(Time.get_ticks_msec() * 0.005), held["z"])
	var size: Vector2 = Vector2(0.34, 0.34) if t.is_empty() else NeonHouse.wide(t) + Vector2(0.08, 0.08)
	(_ring.mesh as BoxMesh).size = Vector3(size.x, 0.012, size.y)
	_ring.position = Vector3(pointer.x, house.city.who.map.floor_at(pointer.x, pointer.y) + 0.03, pointer.y) if t.is_empty() else Vector3(t["x"], NeonHouse.height(t, house.things()) + 0.03, t["z"])
	_paint.albedo_color = Color(1.0, 0.8, 0.45, 0.42) if held.is_empty() else (Color(0.3, 1.0, 0.75, 0.45) if why_not() == "" else Color(1.0, 0.25, 0.4, 0.5))


func _point(p: Vector2) -> void:
	var r: Rect2 = NeonHouse.GROUND[_part()]
	pointer = p.clamp(r.position + Vector2(0.1, 0.1), r.end - Vector2(0.1, 0.1))


func _say(t: Dictionary) -> void:
	var now: String = NeonHouse.catalogue()[t["id"]]["name"] if not t.is_empty() else Words.t("furnish")
	if not listing and now != _name.text:
		_name.text = now
		_line.text = Words.t("furnish.take" if not t.is_empty() else "furnish.empty", {"n": house.things().size(), "most": NeonHouse.MOST})


func _show() -> void:
	empty(_bar)
	var all: Array = [["done", shut]]
	if listing:
		all = [["close", _back]]
	elif not held.is_empty():
		all = [["put", _put], ["turn", _turn.bind(1)], ["colour", _colour], ["away", _away]]
	else:
		all = [["new", _open.bind(true)], ["colour", _colour], ["undo", _undo], ["done", shut]]
	for q: Array in all:
		var b: Button = Paper.button(Words.t("furnish.b." + q[0]), q[1], 18)
		b.focus_mode = Control.FOCUS_NONE
		_bar.add_child(b)
	_keys.text = Words.t("furnish.keys." + ("shop" if shop else ("list" if listing else ("look" if held.is_empty() else "hold"))))
	if not held.is_empty():
		_name.text = NeonHouse.catalogue()[held["id"]]["name"]
		_line.text = Words.t("furnish.held")
	elif not listing:
		_name.text = ""


func _back() -> void:
	if shop:
		shut()
	else:
		_open(false)


# ------------------------------------------------------------------ keys and mouse
func _input(e: InputEvent) -> void:
	if not e.is_pressed() or e.is_echo():
		return
	if e.is_action("leave") or e.is_action("arrange"):
		get_viewport().set_input_as_handled()
		if listing:
			_back()
		elif not held.is_empty():
			_cancel()
		else:
			shut()
	elif listing:
		if e.is_action("turn_left") or e.is_action("turn_right") or e.is_action("next_tool"):
			get_viewport().set_input_as_handled()
			_turn_to(family + (-1 if e.is_action("turn_left") else 1))
	elif not e is InputEventMouse:
		for q: Array in [["act", _act], ["turn_left", _turn.bind(-1)], ["turn_right", _turn.bind(1)], ["tilt", _colour], ["next_tool", _open_new], ["undo", _undo], ["away", _away]]:
			if e.is_action(q[0]):
				get_viewport().set_input_as_handled()
				(q[1] as Callable).call()
				return


func _unhandled_input(e: InputEvent) -> void:
	if listing or not e is InputEventMouse:
		return
	get_viewport().set_input_as_handled()
	var eye: Camera3D = house.city.eye
	var from: Vector3 = eye.project_ray_origin((e as InputEventMouse).position)
	var way: Vector3 = eye.project_ray_normal((e as InputEventMouse).position)
	var floor_: float = house.city.who.map.floor_at(pointer.x, pointer.y)
	if e is InputEventMouseMotion:
		if way.y < -0.02 and (e as InputEventMouseMotion).relative.length() > 0.5:
			var p: Vector3 = from + way * ((floor_ - from.y) / way.y)
			_point(Vector2(p.x, p.z))
	elif e is InputEventMouseButton and e.is_pressed():
		match (e as InputEventMouseButton).button_index:
			MOUSE_BUTTON_LEFT:
				_act()
			MOUSE_BUTTON_RIGHT:
				_undo()
			MOUSE_BUTTON_WHEEL_UP:
				_turn(1)
			MOUSE_BUTTON_WHEEL_DOWN:
				_turn(-1)


func _act() -> void:
	if held.is_empty():
		_pick()
	else:
		_put()


func _open_new() -> void:
	if held.is_empty():
		_open(true)
