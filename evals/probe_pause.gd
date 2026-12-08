extends SceneTree

var awards := 0

func _initialize() -> void:
	_probe.call_deferred()

func _key(code: Key, down: bool, echo := false) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.physical_keycode = code
	event.pressed = down
	event.echo = echo
	Input.parse_input_event(event)
	Input.flush_buffered_events()

func _approach(courier: Node2D, beacon: Area2D) -> void:
	for axis in [Vector2.AXIS_X, Vector2.AXIS_Y]:
		var remaining: float = beacon.position[axis] - courier.position[axis]
		if absf(remaining) <= 8.0:
			continue
		var code := KEY_RIGHT if remaining > 0 else KEY_LEFT
		if axis == Vector2.AXIS_Y:
			code = KEY_DOWN if remaining > 0 else KEY_UP
		_key(code, true)
		for tick in range(360):
			await physics_frame
			if absf(beacon.position[axis] - courier.position[axis]) <= 8.0:
				break
		_key(code, false)
	await physics_frame

func _continue_button(scene: Node) -> Button:
	for node in scene.find_children("*", "Button", true, false):
		if node.text == "Continue" and node.is_visible_in_tree():
			return node
	return null

func _probe() -> void:
	root.size = Vector2i(960, 640)
	if change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene")) != OK:
		quit(1)
		return
	await scene_changed
	var game := current_scene
	var field := game.get_node("Field")
	var courier := field.get_node("Courier") as Node2D
	var beacon := field.get_node("Beacon") as Area2D
	var health := field.get_node("Hud/Health") as Range
	beacon.scanned.connect(func(): awards += 1)
	await _approach(courier, beacon)
	var prior_focus := root.gui_get_focus_owner()
	var result := {"in_range": courier.position.distance_to(beacon.position) <= beacon.radius}

	_key(KEY_ESCAPE, true)
	_key(KEY_ESCAPE, false)
	await process_frame
	var resume_button := _continue_button(game)
	result.opened = resume_button != null
	result.continue_focused = resume_button != null and resume_button == root.gui_get_focus_owner()

	var paused_position := courier.position
	_key(KEY_RIGHT, true)
	await physics_frame
	await physics_frame
	_key(KEY_RIGHT, false)
	await physics_frame
	result.continue_focused = result.continue_focused and resume_button == root.gui_get_focus_owner()
	result.paused_no_award = courier.position.is_equal_approx(paused_position) and awards == 0 and not beacon.used and health.value == 75

	_key(KEY_ENTER, true)
	await process_frame
	_key(KEY_ENTER, true, true)
	await process_frame
	var clean_press: bool = awards == 0 and not beacon.used and health.value == 75
	_key(KEY_ENTER, false)
	await process_frame
	await physics_frame
	await process_frame
	result.resumed = _continue_button(game) == null
	result.focus_restored = prior_focus == field.get_node("Hud/Action") and root.gui_get_focus_owner() == prior_focus
	result.closing_enter_preserved = clean_press and awards == 0 and not beacon.used and health.value == 75
	print("PAUSE_AFTER_CLOSE awards=", awards, " integrity=", health.value)
	var prior_awards := awards
	_key(KEY_ENTER, true)
	_key(KEY_ENTER, false)
	await process_frame
	result.fresh_enter_awarded = awards == prior_awards + 1 and awards == 1 and beacon.used and health.value == 100

	print("PAUSE_AFTER_FRESH_ENTER awards=", awards, " integrity=", health.value)
	var resumed_position := courier.position
	_key(KEY_RIGHT, true)
	await physics_frame
	await physics_frame
	_key(KEY_RIGHT, false)
	result.resumed = result.resumed and courier.position.x > resumed_position.x
	var chime: AudioStreamPlayer = beacon.get_node("Chime")
	if chime.playing:
		await chime.finished
	await process_frame
	unload_current_scene()
	await process_frame
	print("PAUSE_OBSERVED ", JSON.stringify(result))
	quit()
