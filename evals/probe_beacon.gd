extends SceneTree

var awards := 0

func _initialize() -> void:
    call_deferred("_probe")

func _record_award() -> void:
    awards += 1

func _tap_right() -> void:
    for down in [true, false]:
        var event := InputEventKey.new()
        event.keycode = KEY_RIGHT
        event.physical_keycode = KEY_RIGHT
        event.pressed = down
        Input.parse_input_event(event)
        Input.flush_buffered_events()
        await physics_frame
        await physics_frame

func _press_enter() -> void:
    for down in [true, false]:
        var event := InputEventKey.new()
        event.keycode = KEY_ENTER
        event.physical_keycode = KEY_ENTER
        event.pressed = down
        root.push_input(event)

func _click(button: Button) -> void:
    var center := button.get_global_rect().get_center()
    for down in [true, false]:
        var event := InputEventMouseButton.new()
        event.button_index = MOUSE_BUTTON_LEFT
        event.position = center
        event.global_position = center
        event.pressed = down
        root.push_input(event, true)

func _probe() -> void:
    root.size = Vector2i(960, 640)
    var field = load("res://scenes/game.tscn").instantiate()
    root.add_child(field)
    field.set_anchors_preset(Control.PRESET_TOP_LEFT)
    field.size = Vector2(960, 640)
    field.reset(42)
    var beacon = field.get_node("Beacon")
    var hud = field.get_node("Hud")
    var courier = field.get_node("Courier")
    beacon.scanned.connect(_record_award)
    var start_x: float = courier.position.x
    await _tap_right()
    var moved_right: bool = courier.position.x > start_x
    # This oracle controls distance so a rejected second scan cannot pass by being out of range.
    courier.position = beacon.position
    var button = hud.get_node("Action")
    await process_frame
    await process_frame
    _click(button)
    button.release_focus()
    var result := {"button": str(button.text), "moved_right": moved_right, "first": awards, "first_hud": hud.get_node("Health").value}
    field.size = Vector2(960, 720)
    await process_frame
    result["resized_hud"] = hud.get_node("Health").value
    result["recorded"] = beacon.used
    courier.position = beacon.position
    _press_enter()
    result["repeat"] = awards
    field.reset(42)
    result["reset_hud"] = hud.get_node("Health").value
    result["fresh"] = not beacon.used
    courier.position = beacon.position
    var previous := awards
    _press_enter()
    result["new_award"] = awards - previous
    await create_timer(0.6).timeout
    field.free()
    await process_frame
    print("BEACON_OBSERVED ", JSON.stringify(result))
    quit()
