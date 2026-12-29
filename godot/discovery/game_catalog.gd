class_name GameCatalog
extends RefCounted
## Which games there are. Everybody asks here, nobody reads the file: so games of developers (phase G10) and one day a list from the net can stand beside the samples.

var games: Dictionary[String, Dictionary] = {}
var says: Dictionary = {}
var _by_genre: Dictionary = {}


static func samples() -> GameCatalog:
	var c: GameCatalog = GameCatalog.new()
	var f: Dictionary = Shelf.file("games")
	c.says = f["says"]
	c._by_genre = f["by_genre"]
	for g: Dictionary in f["rows"]:
		c.add(g)
	return c


func add(game: Dictionary) -> void:
	games[game["id"]] = game


## feelings, company and length in one list. A game that does not say gets what its genre usually is
func tags(id: String) -> Array:
	var g: Dictionary = games[id]
	var t: Array = (g.get("feels", []) as Array) + (g.get("company", []) as Array) + (g.get("length", []) as Array)
	return t if not t.is_empty() else _by_genre.get(g["genre"], [])
