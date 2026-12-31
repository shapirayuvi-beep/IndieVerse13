class_name NeonEvening
extends Evening
## The first evening in the city, told anew. The names of the steps are those of the meadow, so that both stages save the same way


func set_up() -> void:
	if life.step == "over":
		for id: String in Cast.all():                      # whoever has a file lives here
			life.person(id)["met"] = true
			_moved_in(id)
