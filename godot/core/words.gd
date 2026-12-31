class_name Words
## Every text on the screen has a key; the texts of a language lie in data/text/<language>.json. What neighbours say lies in their own files.

static var _all: Dictionary = {}


## a place may have words of its own. They come before the common ones
static func use(folder: String) -> void:
	_all = {}
	table()
	if folder != "":
		var own: String = "%s/%s.json" % [folder, TranslationServer.get_locale().left(2)]
		_all.merge(JSON.parse_string(FileAccess.get_file_as_string(own if FileAccess.file_exists(own) else folder + "/en.json")) as Dictionary, true)


static func table() -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/text/%s.json" % TranslationServer.get_locale().left(2)) if FileAccess.file_exists("res://data/text/%s.json" % TranslationServer.get_locale().left(2)) else FileAccess.get_file_as_string("res://data/text/en.json"))
	return _all


## one text; {holes} are filled from the dictionary
static func t(key: String, fill: Dictionary = {}) -> String:
	var got: Variant = table().get(key)
	if got == null:
		push_error("no words for " + key)
		return key
	return ((got[0] if got is Array else got) as String).format(fill)


## several texts, one after the other
static func pages(key: String, fill: Dictionary = {}) -> PackedStringArray:
	var out: PackedStringArray = []
	var got: Variant = table().get(key, [key])
	for s: String in (got if got is Array else [got]):
		out.append(s.format(fill))
	return out


static func item(id: String) -> String:
	return Shelf.one("items", id)["name"]
