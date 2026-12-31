class_name Shelf
## All content, read once from data/*.json. A shelf is one file: rows with an id, and sometimes a few lists beside them.

const FILES: PackedStringArray = ["genres", "games", "worlds", "cities", "places", "people", "passers", "stories", "activities", "shop", "achievements", "quests", "starlights", "hunts", "letters", "little-texts", "baking", "dev-links", "words", "songs", "sounds", "items"]
static var _files: Dictionary[String, Dictionary] = {}
static var _by_id: Dictionary[String, Dictionary] = {}
static var look: String = ""            ## what stands before the names of models and little pictures in this place


## a place may change a few things about what one finds there: its file has rows with only what differs
static func use(own: String, look_: String) -> void:
	look = look_
	_files.erase("items")
	if own == "":
		return
	for r: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(own))["rows"]:
		one("items", r["id"]).merge(r, true)


static func icon(id: String) -> Texture2D:
	var own: String = "res://art/icons/%s%s.png" % [look, id]
	return load(own if ResourceLoader.exists(own) else "res://art/icons/%s.png" % id)


static func file(shelf: String) -> Dictionary:
	if not _files.has(shelf):
		var got: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json" % shelf))
		if not got is Dictionary:
			push_error("data/%s.json cannot be read" % shelf)
			got = {"rows": []}
		_files[shelf] = got
		var ids: Dictionary = {}
		for row: Dictionary in got["rows"]:
			ids[row["id"]] = row
		_by_id[shelf] = ids
	return _files[shelf]


static func rows(shelf: String) -> Array:
	return file(shelf)["rows"]


## one row, or an empty one when there is no such id
static func one(shelf: String, id: String) -> Dictionary:
	file(shelf)
	return _by_id[shelf].get(id, {})


static func has(shelf: String, id: String) -> bool:
	file(shelf)
	return _by_id[shelf].has(id)
