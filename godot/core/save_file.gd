class_name SaveFile
extends RefCounted
## Writes the village down: first beside the old file, then in its place. The last five days are kept, so that a broken file never means a lost village.

const NAME: String = "village.json"
const KEEP: int = 5

var folder: String
var told: String = ""                   ## what the player should know after reading: "", "older" or "broken"


func _init(where: String = "user://village") -> void:
	folder = where


func write(data: Dictionary) -> bool:
	DirAccess.make_dir_recursive_absolute(folder)
	var file: String = folder.path_join(NAME)
	var text: String = JSON.stringify(data)
	var f: FileAccess = FileAccess.open(file + ".new", FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(text)
	f.close()
	if FileAccess.get_file_as_string(file + ".new") != text:
		return false
	if FileAccess.file_exists(file):
		var old: String = folder.path_join("day-%s.json" % Time.get_date_string_from_unix_time(int(FileAccess.get_modified_time(file))))
		if old.get_file() != "day-%s.json" % Time.get_date_string_from_unix_time(int(Time.get_unix_time_from_system())) or not FileAccess.file_exists(old):
			DirAccess.copy_absolute(file, old)
		var days: PackedStringArray = _days()
		while days.size() > KEEP:
			DirAccess.remove_absolute(folder.path_join(days[0]))
			days.remove_at(0)
	return DirAccess.rename_absolute(file + ".new", file) == OK


## the newest village that can be read, or an empty one
func read() -> Dictionary:
	told = ""
	var there: bool = false
	var files: PackedStringArray = _days()
	files.reverse()
	files.insert(0, NAME + ".new")
	files.insert(0, NAME)
	for n: String in files:
		var file: String = folder.path_join(n)
		if not FileAccess.file_exists(file):
			continue
		var json: JSON = JSON.new()
		if json.parse(FileAccess.get_file_as_string(file)) == OK and json.data is Dictionary and (json.data as Dictionary).has_all(Life.new().to_dict().keys()):
			if int(json.data["version"]) <= Life.VERSION:
				told = "older" if there else ""
				return json.data
		there = true
	told = "broken" if there else ""
	return {}


## puts the village aside instead of deleting it
func begin_anew() -> void:
	if FileAccess.file_exists(folder.path_join(NAME)):
		DirAccess.rename_absolute(folder.path_join(NAME), folder.path_join("before-%d.json" % int(Time.get_unix_time_from_system())))


func _days() -> PackedStringArray:
	var out: PackedStringArray = []
	for n: String in DirAccess.get_files_at(folder) if DirAccess.dir_exists_absolute(folder) else PackedStringArray():
		if n.begins_with("day-") and n.ends_with(".json"):
			out.append(n)
	out.sort()
	return out
