class_name Pockets
extends RefCounted
## Twenty places. Things of a kind lie on each other, creatures want a place of their own.

const PLACES: int = 20
const HIGH: int = 20

var slots: Array[Dictionary] = []       ## {"id": "branch", "n": 3}


func count(id: String) -> int:
	var n: int = 0
	for s: Dictionary in slots:
		n += int(s["n"]) if s["id"] == id else 0
	return n


## false when there is no room
func put(id: String) -> bool:
	for s: Dictionary in slots:
		if s["id"] == id and int(s["n"]) < _high(id):
			s["n"] = int(s["n"]) + 1
			return true
	if slots.size() >= PLACES:
		return false
	slots.append({"id": id, "n": 1})
	return true


func has_room(id: String) -> bool:
	return slots.size() < PLACES or slots.any(func(s: Dictionary) -> bool: return s["id"] == id and int(s["n"]) < _high(id))


func take(id: String, n: int = 1) -> bool:
	if count(id) < n:
		return false
	for i: int in range(slots.size() - 1, -1, -1):
		var s: Dictionary = slots[i]
		if n > 0 and s["id"] == id:
			var k: int = mini(n, int(s["n"]))
			s["n"] = int(s["n"]) - k
			n -= k
			if s["n"] == 0:
				slots.remove_at(i)
	return true


func _high(id: String) -> int:
	return 1 if Shelf.one("items", id).get("kind") in ["water", "air"] else HIGH
