class_name Cast
## Who lives on Hearth: one file each in data/neighbours

const ALL: PackedStringArray = ["ember", "heron", "oswin"]
static var _files: Dictionary[String, Dictionary] = {}


static func one(id: String) -> Dictionary:
	if not _files.has(id):
		_files[id] = JSON.parse_string(FileAccess.get_file_as_string("res://data/neighbours/%s.json" % id))
	return _files[id]


static func overheard() -> Array:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/neighbours/overheard.json"))["rows"]


## where somebody is and what they do there at an hour: [place, movement]
static func now(id: String, hour: float, rain: bool) -> Array:
	var rows: Array = one(id)["rain" if rain else "day"]
	var got: Array = rows[-1]
	for r: Array in rows:
		if hour >= float(r[0]):
			got = r
	return [got[1], got[2]]
