class_name Cast
## Who lives here: one file each, in the folder of the place. A new file is a new neighbour, no code has to know them

const HEARTH: String = "res://data/neighbours"
static var folder: String = HEARTH
static var _files: Dictionary[String, Dictionary] = {}
static var _all: PackedStringArray = []


## from now on the people of another place
static func use(from: String) -> void:
	folder = from
	_files = {}
	_all = []


static func all() -> PackedStringArray:
	if _all.is_empty():
		for f: String in DirAccess.get_files_at(folder):
			if f.ends_with(".json") and f != "overheard.json":
				_all.append(f.get_basename())
		_all.sort()
	return _all


## everybody who comes from this game
static func of_game(game: String) -> PackedStringArray:
	return PackedStringArray(Array(all()).filter(func(id: String) -> bool: return one(id).get("game", "") == game))


static func one(id: String) -> Dictionary:
	if not _files.has(id):
		_files[id] = JSON.parse_string(FileAccess.get_file_as_string("%s/%s.json" % [folder, id]))
	return _files[id]


static func overheard() -> Array:
	return JSON.parse_string(FileAccess.get_file_as_string(folder + "/overheard.json"))["rows"]


## where somebody is and what they do there at an hour: [place, movement]
static func now(id: String, hour: float, rain: bool) -> Array:
	var rows: Array = one(id)["rain" if rain else "day"]
	var got: Array = rows[-1]
	for r: Array in rows:
		if hour >= float(r[0]):
			got = r
	return [got[1], got[2]]
