class_name NeonStart
extends Evening
## The beginning in the city. There is no story to follow and nothing to earn: we stand in our own room, say who we are, and go wherever we like.

const ROOM: Vector2 = Vector2(10.5, -16.9)        ## where we stand while we choose who we are


func set_up() -> void:
	g.world.fire = 1.0
	g.company.come("ember", g.world.spot("keeper")[0] as Vector2)
	for id: String in Cast.all():                      # whoever has a file lives here
		if not g.company.folks.has(id):
			_moved_in(id)
	if life.me["name"] == "":
		_who_are_we()


func _who_are_we() -> void:
	_scene()
	var city: NeonWorld = g.world as NeonWorld
	var w: Traveller = city.who
	w.at = ROOM
	w.act("idle", PI * 0.5)
	city.shot = [Vector3(13.3, 1.45, -16.75), Vector3(ROOM.x, 0.85, ROOM.y + 0.75)]
	city._look_in()
	var page: Welcome = Welcome.new(life, g.sounds)
	page.who = w
	page.changed.connect(func() -> void: w.wear(life.me["kind"], life.me["coat"], life.me["scarf"]))
	await g.page(page)
	w.once("cheer", 1.2)
	await g.wait(0.9)
	city.shot = []
	w.busy = ""
	_done()
	g.save()
