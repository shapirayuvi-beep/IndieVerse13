class_name Life
extends RefCounted
## Everything that is remembered about one village. No pictures here: it can be tested, saved and lived through a year in a moment.

const VERSION: int = 1
const STEPS: Array[float] = [0.0, 1.0, 8.0, 20.0, 40.0, 70.0]          ## warmth at which a friendship goes one step up
const STEP_NAMES: PackedStringArray = ["stranger", "acquaintance", "neighbour", "friend", "good friend", "old friend"]
## the first evening, one thing after the other
const EVENING: PackedStringArray = ["land", "tent", "wood", "heron", "oswin", "comet", "dig", "letter", "bed", "over"]

var village: int = randi()              ## the seed of everything that happens by chance
var me: Dictionary = {"name": "", "village": "", "kind": "traveller", "coat": 0, "scarf": 0}
var step: String = "land"
var clock: Clock = Clock.new()
var day: int = 0
var days: int = 0                       ## how many days somebody was here
var pockets: Pockets = Pockets.new()
var tools: PackedStringArray = []
var finds: Dictionary = {}              ## id: {"n", "day"}
var people: Dictionary = {}             ## id: {"warmth", "said", "met", "talked", "gifts", "favour", "story"}
var heard: Array = []                   ## conversations of others that we have listened to
var taken: PackedStringArray = []       ## what was picked up today
var tent: Dictionary = {}               ## {"x", "z", "turn"}
var wood: int = 0
var letters: Array = []                 ## {"game", "why", "surprise", "day", "read", "answer"}
var comet: Dictionary = {}              ## {"x", "z"} while it lies there
var at: Vector2 = Vector2(9.0, 33.6)
var finder: Finder = Finder.new(GameCatalog.samples())
var settings: Dictionary = {"music": 0.6, "nature": 0.8, "things": 0.8, "voices": 0.7, "bend": 1.0, "relaxed": false, "text": 1.0, "hints": true, "high": false}


func person(id: String) -> Dictionary:
	if not people.has(id):
		people[id] = {"warmth": 0.0, "said": [], "met": false, "talked": -1, "gift_day": -1, "gifts": [], "favour": {}, "favours": [], "story": 0, "offer_day": -1}
	return people[id]


func level(id: String) -> int:
	var w: float = person(id)["warmth"]
	var n: int = 0
	for i: int in STEPS.size():
		if w >= STEPS[i]:
			n = i
	return n


## true when the friendship went up a step
func warm(id: String, by: float) -> bool:
	var was: int = level(id)
	person(id)["warmth"] = float(person(id)["warmth"]) + by
	return level(id) > was


func reached(what: String) -> bool:
	return EVENING.find(step) >= EVENING.find(what)


## true when this kind was never found before
func found(id: String) -> bool:
	var first: bool = not finds.has(id)
	if first:
		finds[id] = {"n": 0, "day": clock.day()}
	finds[id]["n"] = int(finds[id]["n"]) + 1
	return first


## looks whether a new day has begun; true once each morning
func morning() -> bool:
	var d: int = clock.day()
	if d == day:
		return false
	var later: bool = d > day               # a clock that was turned back brings no second letter
	day = d
	finder.today = d
	taken = []
	days += 1
	if later and not tent.is_empty() and letters.filter(func(l: Dictionary) -> bool: return not l["read"]).size() < 7:
		post()
	return true


## a new letter with a game that was chosen for us. The finder remembers that it was offered
func post(place_for_choosing: bool = true) -> Dictionary:
	if not finder.may_offer(clock.seconds(), place_for_choosing):
		return {}
	var o: Dictionary = finder.offer(clock.seconds())
	if o.is_empty():
		return {}
	var l: Dictionary = {"game": o["id"], "why": o["why"], "surprise": o["surprise"], "day": day, "read": false, "answer": ""}
	letters.append(l)
	return l


func unread() -> Dictionary:
	for l: Dictionary in letters:
		if not l["read"]:
			return l
	return {}


## stable chance: the same today for the same question, whatever we do
func dice(what: String) -> int:
	return absi(hash([village, day, what]))


func to_dict() -> Dictionary:
	return {"version": VERSION, "village_seed": village, "me": me, "step": step, "story": clock.story, "shift": clock.shift, "day": day, "days": days, "slots": pockets.slots, "tools": Array(tools), "finds": finds, "people": people,
		"taken": Array(taken), "tent": tent, "wood": wood, "letters": letters, "comet": comet, "heard": heard, "at": [at.x, at.y], "games": finder.memory, "settings": settings}


static func from_dict(d: Dictionary) -> Life:
	var l: Life = Life.new()
	l.village = int(d["village_seed"])
	l.me.merge(d["me"] as Dictionary, true)
	l.me["coat"] = int(l.me["coat"])
	l.me["scarf"] = int(l.me["scarf"])
	l.step = d["step"]
	l.clock.story = d["story"]
	l.clock.shift = d["shift"]
	l.day = int(d["day"])
	l.days = int(d["days"])
	for s: Dictionary in d["slots"]:
		l.pockets.slots.append({"id": s["id"], "n": int(s["n"])})
	l.tools = PackedStringArray(d["tools"] as Array)
	l.finds = d["finds"]
	for id: String in d["people"]:
		l.person(id).merge(d["people"][id] as Dictionary, true)
		for k: String in ["talked", "gift_day", "story", "offer_day"]:
			l.people[id][k] = int(l.people[id][k])
	l.taken = PackedStringArray(d["taken"] as Array)
	l.tent = d["tent"]
	l.wood = int(d["wood"])
	l.letters = d["letters"]
	l.comet = d["comet"]
	l.heard = d["heard"]
	l.at = Vector2(d["at"][0], d["at"][1])
	l.finder = Finder.new(GameCatalog.samples(), d["games"] as Dictionary)
	l.finder.today = l.day
	l.settings.merge(d["settings"] as Dictionary, true)
	return l
