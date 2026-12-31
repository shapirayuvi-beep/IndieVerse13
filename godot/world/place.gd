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
var fire: float = 1.0                  ## how well the campfire burns, 0.25 to 1.2
var who: Traveller
var eye: Eye
var acts: Array[Act] = []
var trees: Array[Vector2] = []
var tree_nodes: Array[Node3D] = []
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
		if d < a.reach and a.at.distance_to(who.at + ahead) < far and (a.what.call() as String) != "":
			far = a.at.distance_to(who.at + ahead)
			best = a
	return best


## a place on the land, as high as the land is there
func on_land(at: Vector2, up: float = 0.0) -> Vector3:
	return Vector3(at.x, map.floor_at(at.x, at.y) + up, at.y)


## a spot by its name; "fire" may mean another one for everybody
func spot(called: String, id: String = "") -> Array:
	return spots()[called if spots().has(called) else called + "_" + id]


# ------------------------------------------------------------------ every place answers these
## places that somebody can go to: where, which way they look (degrees)
func spots() -> Dictionary[String, Array]:
	return {}


## the warm middle, where everybody comes together
func hearth() -> Vector2:
	return Vector2.ZERO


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


## seats and other things that E does
func places(_g: Game) -> void:
	pass


func story(g: Game) -> Evening:
	return Evening.new(g)


## where this stage is saved
func folder() -> String:
	return "user://village"


## where the files of its neighbours lie
func cast() -> String:
	return "res://data/neighbours"


func show_hour(_dt: float) -> void:
	pass
