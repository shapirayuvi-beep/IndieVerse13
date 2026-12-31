class_name Hands
extends Node
## What we do with our hands: net, rod, spade, picking up, shaking a tree, and holding up what we have found

var g: Game
var doing: bool = false                ## in the middle of a movement
var fishing: Fishing
var _tiptoe: bool = false
var _float: Node3D
var _line: MeshInstance3D
var _spot: Vector2
var _from: Vector3
var _t: float = 0.0
var _dip: float = 0.0
var _dice: RandomNumberGenerator = RandomNumberGenerator.new()


func _init(game: Game) -> void:
	g = game
	_dice.randomize()


func take(tool: String) -> void:
	g.world.who.hold(tool)
	g.hud.tool(tool)
	g.sounds.play("rustle", -18.0, 1.2)


func next() -> void:
	var all: Array = [""] + Array(g.life.tools)
	take(all[(all.find(g.world.who.tool) + 1) % all.size()])


## the tool key goes down
func press() -> void:
	match g.world.who.tool:
		"net":
			_tiptoe = true
			g.world.who.softly = true
		"rod":
			if fishing:
				fishing.pull()
			else:
				_cast()
		"spade":
			_dig()


## and comes up again
func release() -> void:
	if not _tiptoe:
		return
	_tiptoe = false
	g.world.who.softly = false
	if g.busy == 0 and not doing:
		_swing()


func ahead(far: float) -> Vector2:
	var w: Traveller = g.world.who
	return w.at + Vector2(sin(w.facing), cos(w.facing)) * far


# ------------------------------------------------------------------ net
func _swing() -> void:
	doing = true
	var long_: float = g.world.who.once("swing")
	g.sounds.play("swish", -10.0, randf_range(0.95, 1.08))
	await g.wait(0.18)
	var f: Flyer = g.wilds.netted(ahead(0.85), 0.95)
	if f:
		f.hide()
	await g.wait(long_ - 0.18)
	doing = false
	if f:
		g.wilds.remove(f)
		await show_find(f.id)
	elif randf() < 0.25:
		g.hud.tell(Words.t("net.hat"))


# ------------------------------------------------------------------ rod
func _cast() -> void:
	var m: LandMap = g.world.map
	_spot = Vector2.INF
	for i: int in 12:
		var p: Vector2 = ahead(3.3 - i * 0.2)
		if m.shore_at(p.x, p.y) > 0.4 and m.cell(p.x, p.y) == "~":
			_spot = p
			break
	if _spot == Vector2.INF:
		g.hud.tell(Words.t("fish.no_water"), "rod")
		return
	doing = true
	var long_: float = g.world.who.once("cast")
	await g.wait(long_ * 0.55)
	g.sounds.play("swish", -14.0, 0.8)
	_from = g.world.who.tip(1.62)
	_t = 0.0
	_float = g.world.thing("float")
	_float.position = _from
	g.world.add_child(_float)
	_line = MeshInstance3D.new()
	_line.mesh = ImmediateMesh.new()
	_line.material_override = Art.paint("painted")
	_line.extra_cull_margin = 60.0
	_line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.world.add_child(_line)
	fishing = Fishing.new(_dice, g.life.settings["relaxed"])
	fishing.touched.connect(func() -> void:
		_dip = 0.07
		g.sounds.play("nibble", -9.0, randf_range(0.95, 1.1)))
	fishing.bitten.connect(func() -> void:
		_dip = 0.26
		g.sounds.play("bite", -3.0))
	fishing.ended.connect(_ended)
	g.wilds.fishing = fishing
	g.wilds.float_at = _spot
	await g.wait(long_ * 0.45)
	doing = false


func live(dt: float) -> void:
	if fishing == null:
		return
	if g.world.who.going.length() > 0.1 and fishing.state != "over":
		_put_away(false)                    # whoever walks away takes the float along
		return
	if g.world.who.busy == "" and not doing:
		g.world.who.busy = "wait"
	var was: String = fishing.state
	fishing.tick(dt)
	if fishing == null or _float == null:
		return
	if was == "fly" and fishing.state == "wait":
		g.sounds.play("plop", -9.0)
	_t += dt
	var there: Vector3 = Vector3(_spot.x, g.world.map.water(), _spot.y)
	if fishing.state == "fly":
		var k: float = clampf(_t / Fishing.FLY, 0.0, 1.0)
		_float.position = _from.lerp(there, k) + Vector3(0, sin(k * PI) * 1.1, 0)
	else:
		if fishing.state != "bite":
			_dip = move_toward(_dip, 0.0, dt * 0.35)
		_float.position = there + Vector3(0, sin(_t * 2.1) * 0.012 - _dip, 0)
		_float.rotation = Vector3(sin(_t * 1.7) * 0.10 + _dip * 1.5, 0, cos(_t * 1.3) * 0.08)
	_draw_line()


func _draw_line() -> void:
	var a: Vector3 = g.world.who.tip(1.62)
	var b: Vector3 = _float.position + Vector3(0, 0.12, 0)
	var im: ImmediateMesh = _line.mesh
	im.clear_surfaces()
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	var side: Vector3 = g.world.eye.basis.x.lerp(g.world.eye.basis.y, 0.5).normalized() * 0.006
	var sag: float = 0.0 if fishing.state == "bite" else 0.30
	for i: int in 13:
		var k: float = i / 12.0
		var p: Vector3 = a.lerp(b, k) - Vector3(0, sin(k * PI) * sag, 0)
		for s: float in [-1.0, 1.0]:
			im.surface_set_color(Color(0.93, 0.92, 0.86))
			im.surface_set_normal(Vector3.UP)
			im.surface_set_uv(Vector2.ZERO)
			im.surface_add_vertex(p + side * s)
	im.surface_end()


func _ended(how: String) -> void:
	var id: String = fishing.fish
	var s: Swimmer = g.wilds.catcher
	doing = true
	if how == "got" and s:
		g.wilds.fish.erase(s)
		s.queue_free()
	elif s:
		s.startle(g.world.who.at)
	if how == "got":
		g.sounds.play("splash", -9.0, 1.3)
	elif how != "home":
		g.sounds.play("missed", -10.0)
	_put_away(true)
	await g.wait(g.world.who.once("pull"))
	doing = false
	if how == "got":
		await show_find(id)
	elif how == "early" or how == "late":
		g.hud.tell(Words.t("fish.early" if how == "early" else "fish.away"), "rod")


func _put_away(ended: bool) -> void:
	if not ended and g.wilds.catcher:
		g.wilds.catcher.startle(g.world.who.at)
	fishing = null
	g.wilds.fishing = null
	g.wilds.catcher = null
	g.wilds.float_at = Vector2.INF
	_float.queue_free()
	_float = null
	_line.queue_free()


# ------------------------------------------------------------------ spade
func _dig() -> void:
	doing = true
	var p: Vector2 = ahead(0.75)
	var long_: float = g.world.who.once("dig")
	await g.wait(long_ * 0.45)
	g.sounds.play("dig", -7.0, randf_range(0.93, 1.07))
	await g.wait(long_ * 0.55)
	doing = false
	if g.evening.dug(p):
		return
	var c: Dictionary = g.wilds.crack_at(p)
	if c.is_empty():
		g.hud.tell((Words.pages("dig.nothing") as Array).pick_random(), "spade")
		return
	g.wilds.take(c)
	g.wilds.mound(c["at"])
	await show_find(c["holds"])


# ------------------------------------------------------------------ bare hands
func pick(t: Dictionary) -> void:
	if not g.life.pockets.has_room(t["id"]):
		g.hud.tell(Words.t("pockets.full.lie"))
		return
	doing = true
	var w: Traveller = g.world.who
	var to: Vector2 = (t["at"] as Vector2) - w.at
	if to.length() > 0.1:
		w.facing = atan2(to.x, to.y)
	var long_: float = w.once("pick", 1.25)
	await g.wait(long_ * 0.5)
	g.wilds.take(t)
	g.life.pockets.put(t["id"])
	g.sounds.play("pop", -13.0, randf_range(1.0, 1.2))
	g.hud.tell("%s   %d" % [Words.item(t["id"]), g.life.pockets.count(t["id"])], t["id"], 1.6)
	await g.wait(long_ * 0.5)
	doing = false


func shake(i: int) -> void:
	doing = true
	var tree: Node3D = g.world.tree_nodes[i]
	var w: Traveller = g.world.who
	var to: Vector2 = g.world.trees[i] - w.at
	w.act("idle", atan2(to.x, to.y))
	w.once("give", 1.2)
	g.sounds.play("rustle", -5.0, 0.85)
	var t: Tween = create_tween()
	for k: float in [0.045, -0.04, 0.03, -0.02, 0.0]:
		t.tween_property(tree, "rotation:z", k, 0.11)
	await t.finished
	g.life.taken.append("tree%d" % i)
	doing = false
	g.world.shaken(i)
	var id: String = DayThings.shaken(g.life.village, g.life.day, i)
	if id == "":
		g.hud.tell((Words.pages("tree.nothing") as Array).pick_random())
		return
	var thing: Node3D = g.world.thing(id)
	var end: Vector3 = g.world.on_land(w.at + Vector2.from_angle(randf() * TAU) * 0.55)
	thing.position = end + Vector3(0, 2.2, 0)
	g.world.add_child(thing)
	doing = true
	var fall: Tween = create_tween()
	fall.tween_property(thing, "position:y", end.y, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	fall.tween_property(thing, "position:y", end.y + 0.18, 0.10)
	fall.tween_property(thing, "position:y", end.y, 0.10)
	await fall.finished
	await g.wait(0.25)
	thing.queue_free()
	doing = false
	if Shelf.one("items", id)["kind"] == "air":
		await show_find(id)
	elif g.life.pockets.put(id):
		g.sounds.play("pop", -13.0)
		g.hud.tell("%s   %d" % [Words.item(id), g.life.pockets.count(id)], id, 1.8)
	else:
		g.hud.tell(Words.t("pockets.full.lie"))


## turns to the eye and holds it up
func show_find(id: String) -> void:
	g.busy += 1
	var it: Dictionary = Shelf.one("items", id)
	var first: bool = g.life.found(id)
	var kept: bool = g.life.pockets.put(id)
	var w: Traveller = g.world.who
	var tool: String = w.tool
	w.hold("")
	w.act("show", g.world.eye.towards(w.position))
	w.lift(id)
	g.look(w.position + Vector3(0, 0.35, 0), Vector2(16.0, 6.0))
	g.sounds.play("got", -7.0)
	if first:
		g.hud.tell(Words.t("catch.new"), id, 3.5)
	await g.strip.say("", Words.t("catch.got", {"a": it["a"]}) + "\n" + (it["got"] as String), [], id)
	if not kept:
		await g.strip.say("", Words.t("pockets.full"), [], id)
	g.strip.close()
	g.look_away()
	w.lift("")
	w.busy = ""
	w.hold(tool)
	g.busy -= 1
	g.save()


## somebody gives us a tool
func given(tool: String) -> void:
	if tool not in g.life.tools:
		g.life.tools.append(tool)
	var w: Traveller = g.world.who
	w.hold("")
	w.act("show", g.world.eye.towards(w.position))
	w.lift(tool)
	g.sounds.play("friend", -8.0)
	await g.strip.say("", "%s:  %s." % [Words.t("tool." + tool), Words.t("tool.how." + tool)], [], tool)
	w.lift("")
	w.busy = ""
	take(tool)
