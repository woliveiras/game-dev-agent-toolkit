extends SceneTree

func _initialize() -> void:
    run.call_deferred()

func click(button: Button) -> void:
    var point := button.get_global_rect().get_center()
    var motion := InputEventMouseMotion.new()
    motion.position = point
    root.push_input(motion, true)
    for down in [true, false]:
        var event := InputEventMouseButton.new()
        event.position = point
        event.button_index = MOUSE_BUTTON_LEFT
        event.pressed = down
        root.push_input(event, true)
        await process_frame

func run() -> void:
    # Keep physical pointer motion out of this synthetic replay.
    DisplayServer.window_set_input_event_callback(Callable())
    root.size = Vector2i(760, 420)
    change_scene_to_file("res://main.tscn")
    await scene_changed
    await process_frame
    # Wait for the resized canvas to be drawn before sending viewport coordinates.
    if DisplayServer.get_name() != "headless":
        await RenderingServer.frame_post_draw
    var buttons := current_scene.find_children("*", "Button", true, false)
    if buttons.size() != 6:
        printerr("Expected two clickable routes and four actions")
        quit(1)
        return
    var swapped := "--swap" in OS.get_cmdline_user_args()
    if not buttons[0].text.contains("[L]" if swapped else "[S]"):
        quit(1)
        return
    var by_key := {}
    for button in buttons:
        by_key[button.text.get_slice("[", 1).get_slice("]", 0)] = button
    for key in ["Enter", "S", "Esc", "L", "P", "Enter", "P", "Enter", "S", "Enter", "R"]:
        await click(by_key[key])
    quit()
