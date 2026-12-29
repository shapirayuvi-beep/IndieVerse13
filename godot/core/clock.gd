class_name Clock
extends RefCounted
## What time it is on Hearth. It is the time of the computer, except on the first evening, which has a clock of its own,
## and except for who shifts the day by sleeping longer: `shift` seconds are added then.

const FIRST: float = 16.5               ## the first evening begins here
const LATE: float = 22.6                ## and waits here until we go to bed
const FIRST_LASTS: float = 24.0         ## minutes it takes
const NEW_DAY: float = 5.0              ## hour at which a new day begins

var story: float = -1.0                 ## hour of the first evening, below nought when it is over
var shift: float = 0.0
var now: Callable = func() -> float: return Time.get_unix_time_from_system() + float(Time.get_time_zone_from_system()["bias"]) * 60.0


func seconds() -> float:
	return float(now.call()) + shift


func hour() -> float:
	return story if story >= 0.0 else fposmod(seconds(), 86400.0) / 3600.0


## a number that is one higher every morning; nought on the first evening
func day() -> int:
	return 0 if story >= 0.0 else floori((seconds() - NEW_DAY * 3600.0) / 86400.0)


## "06-21"
func date() -> String:
	var d: Dictionary = Time.get_datetime_dict_from_unix_time(int(seconds()))
	return "%02d-%02d" % [d["month"], d["day"]]


func tick(dt: float) -> void:
	if story >= 0.0:
		story = minf(LATE, story + dt * (LATE - FIRST) / (FIRST_LASTS * 60.0))


## to bed. until: the hour at which we want to wake, or below nought for the hour it really is
func sleep(until: float) -> void:
	if story >= 0.0:
		story = -1.0
		shift = 0.0
	if until < 0.0:
		shift = 0.0
	else:
		shift += fposmod(until - hour(), 24.0) * 3600.0


static func part(h: float) -> String:
	return "night" if h < 5.0 or h >= 21.5 else ("dawn" if h < 7.5 else ("morning" if h < 11.0 else ("midday" if h < 15.0 else ("afternoon" if h < 18.0 else "evening"))))


## is h between two hours? the second may lie after midnight
static func between(h: float, a: float, b: float) -> bool:
	return (h >= a and h < b) if a <= b else (h >= a or h < b)
