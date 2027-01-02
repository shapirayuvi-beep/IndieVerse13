class_name Place
extends Node3D
## A piece of the world one can be in, as the game sees it. Everything that depends on the stage is asked here: where things are, who lives here, which story begins here.

## something that E does at a place
class Act:
	var at: Vector2
	var high: float = 1.3
	var reach: float = 1.15
	var what: Callable                     ## gives the words, or "" when there is nothing to do now
	var run: Callable


var map: LandMap
var paths: Paths
var hour: float = 16.2
var sky: Vector3 = Vector3(0, 0, 1)    ## rain, cloud, wind
var wet: float = 0.0
var fog: float = 0.0
var fire: float = 1.0                  ## how well the campfire burns, 0.25 to 1.2
var who: Traveller
var eye: Eye
var acts: Array[Act] = []
var trees: Array[Vector2] = []
var tree_nodes: Array[Node3D] = []
var tree_reach: float = 1.15           ## how near one must be to shake it
var homes: Dictionary[String, Node3D] = {}
var box: Node3D


func add_act(at: Vector2, what: Callable, run: Callable, reach: float = 1.15, high: float = 1.3) -> Act:
	var a: Act = Act.new()
	a.at = at
	a.what = what
	a.run = run
	a.reach = reach
	a.high = high
	acts.append(a)
	return a


## the thing that E would do now, or null
func nearest_act() -> Act:
	var best: Act = null
	var far: float = 9.0
	var ahead: Vector2 = Vector2(sin(who.facing), cos(who.facing)) * 0.35
	for a: Act in acts:
		var d: float = a.at.distance_to(who.at)
		if d < a.reach and within(a) and a.at.distance_to(who.at + ahead) < far and (a.what.call() as String) != "":
			far = a.at.distance_to(who.at + ahead)
			best = a
	return best


## is it on our side of the wall?
func within(_a: Act) -> bool:
	return true


## a place on the land, as high as the land is there
func on_land(at: Vector2, up: float = 0.0) -> Vector3:
	return Vector3(at.x, map.floor_at(at.x, at.y) + up, at.y)


## a spot by its name; "fire" may mean another one for everybody: the own one comes first
func spot(called: String, id: String = "") -> Array:
	return spots()[called + "_" + id if spots().has(called + "_" + id) else called]


# ------------------------------------------------------------------ every place answers these
## places that somebody can go to: where, which way they look (degrees)
func spots() -> Dictionary[String, Array]:
	return {}


## what somebody looks like here
func body(id: String) -> Node3D:
	var q: Dictionary = Cast.one(id)
	return Art.thing("moss_host") if q["kind"] == "moss_host" else Art.someone(q["kind"], Color.html(q["coat"]), Color.html(q["scarf"]))


## the small ones who follow somebody
func followers(id: String) -> Array[Node3D]:
	var out: Array[Node3D] = []
	if Cast.one(id)["kind"] == "moss_host":
		out = [Art.thing("moss_host"), Art.thing("moss_host")]
	return out


## a file with what differs here about the things one finds, and what stands before the names of their models
func finds() -> String:
	return ""


func look() -> String:
	return ""


## a tool or a thing one can hold, as it looks here
func thing(called: String) -> Node3D:
	return Art.thing(called)


## the look of all pages, see Paper
func pages() -> String:
	return "paper"


## what stands behind the title. old: the life that was saved here, or nothing
func front(g: Game, _old: Dictionary) -> void:
	g.look(on_land(hearth(), 0.4), Vector2(20.0, 11.0))
	eye.look = eye.close


## and when the title is gone
func behind() -> void:
	pass


## the warm middle, where everybody comes together
func hearth() -> Vector2:
	return Vector2.ZERO


## on which side of it the small ones play, as an angle on the map
func play_side() -> float:
	return PI + 2.3


## and how far from its middle
func play_far() -> float:
	return 2.45


## where one stands after getting up, and which way one looks then
func home_door() -> Vector2:
	return Vector2.ZERO


func home_turn() -> float:
	return 0.0


func letters_at() -> Vector2:
	return Vector2.ZERO


## a neighbour's home comes to its place
func bring_home(_id: String) -> Node3D:
	return null


func turn_at_home(_id: String) -> float:
	return PI


## puts up what this life has already built. True when there is a home
func settle(_l: Life) -> bool:
	return false


## where somebody stands who comes back to where they were
func come(at: Vector2) -> Vector2:
	return at


## bed and letters
func home_acts(g: Game) -> void:
	add_act(home_door(), func() -> String: return Words.t("act.tent") if g.life.reached("bed") else "", g.bed, 1.0, 1.5)
	add_act(letters_at(), func() -> String: return Words.t("act.box") if g.life.reached("over") else "", g.open_box, 1.1, 1.35)


## shows from afar whether a letter waits
func show_letter(waits: bool, dt: float) -> void:
	if box:
		var flag: Node3D = box.find_child("flag", true, false)
		flag.rotation.x = lerp_angle(flag.rotation.x, 0.0 if waits else PI * 0.5, 1.0 - exp(-dt * 4.0))


## what lies about today, as DayThings.list gives it
func lies(_l: Life) -> Array[Dictionary]:
	return []


## the kinds of water there are, and a place in one of them; INF when there is none
func pools() -> PackedStringArray:
	return []


## a tree was shaken: what falls down for the eye only
func shaken(_i: int) -> void:
	pass


## how many swim about at the same time, and how they look from the shore
func shoal() -> int:
	return 11


func swims_as(_id: String) -> Material:
	return Art.paint("shade")


func pool(_kind: String) -> Vector2:
	return Vector2.INF


## where something with wings would like to be: fire, tree, flower, water
func perch(_kind: String) -> Vector3:
	return Vector3.INF


## how often what weather comes
func weather() -> Dictionary:
	return Weather.KINDS


func music() -> String:
	return "night" if hour >= 21.3 or hour < 5.0 else ("evening" if hour >= 16.0 else "day")


## which settings mean something here, and what they do
func switches() -> PackedStringArray:
	return ["bend", "text"]


func set_up(settings: Dictionary) -> void:
	Eye.round_ = settings["bend"]


## a life that begins here
func new_life() -> Life:
	var l: Life = Life.new()
	l.clock.story = Clock.FIRST
	return l


## plays the place without anybody at the keyboard
func tour() -> String:
	return "res://tests/tour.gd"


## words of its own
func texts() -> String:
	return ""


## seats and other things that E does
func places(_g: Game) -> void:
	pass


## makes a life ready for this stage, whatever it was like when it was saved
func open_to(_l: Life) -> void:
	pass


## do neighbours ask for things, and does the journal list what is still missing?
func asks() -> bool:
	return true


func story(g: Game) -> Evening:
	return Evening.new(g)


## where this stage is saved
func folder() -> String:
	return "user://village"


## where the files of its neighbours lie
func cast() -> String:
	return "res://data/neighbours"


## has somebody something to show us today? And then they do
func wants_to_show(_id: String) -> bool:
	return false


func show_us(_id: String) -> void:
	pass


## the book that J opens, when this place has one of its own
func journal(_g: Game) -> bool:
	return false


## the key for setting up furniture
func arrange(_g: Game) -> void:
	pass


## where somebody is now and what they do there: [place, movement]. By their own day, or because something is going on
func where(id: String, at_hour: float, rain: bool) -> Array:
	return Cast.now(id, at_hour, rain)


## what is going on in the street, or ""
func feast() -> String:
	return ""


## the season people speak of, or ""
func season_name() -> String:
	return ""


## something they must tell us before anything else, or ""
func news(_l: Life, _id: String, _dice: RandomNumberGenerator) -> String:
	return ""


## how somebody gets from one place to another
func way(from: Vector2, to: Vector2) -> PackedVector2Array:
	return paths.way(from, to)


## which day it is: season, festival
func today(_l: Life) -> void:
	pass


func show_hour(_dt: float) -> void:
	pass
