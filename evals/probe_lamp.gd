extends SceneTree

func _initialize() -> void:
	call_deferred("_probe")

func _probe() -> void:
	var lamp = load("res://src/main.tscn").instantiate()
	root.add_child(lamp)
	var trace := [lamp.lit]
	for key in [KEY_LEFT, KEY_SPACE, KEY_SPACE, KEY_SPACE, KEY_R, KEY_SPACE]:
		var event := InputEventKey.new()
		event.keycode = key
		event.pressed = true
		root.push_input(event)
		event.pressed = false
		root.push_input(event)
		trace.append(lamp.lit)
	print("TRACE ", JSON.stringify(trace))
	quit()
