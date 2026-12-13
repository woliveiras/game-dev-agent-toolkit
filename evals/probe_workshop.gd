extends SceneTree

func _initialize() -> void:
    _probe.call_deferred()

func _tap(key: Key) -> void:
    for down in [true, false]:
        var event := InputEventKey.new()
        event.keycode = key
        event.physical_keycode = key
        event.pressed = down
        Input.parse_input_event(event)
        Input.flush_buffered_events()
        await physics_frame
        await process_frame

func _status() -> String:
    var label := current_scene.find_child("Status", true, false) as Label
    return label.text if label and label.is_visible_in_tree() else ""

func _probe() -> void:
    if change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene")) != OK:
        quit(1)
        return
    await scene_changed
    await process_frame
    var count := int(OS.get_cmdline_user_args()[0])
    var states := []
    if _status() != "Ready":
        quit(1)
        return
    await _tap(KEY_ENTER)
    states.append(_status())
    for i in count:
        await _tap(KEY_RIGHT)
        if i + 1 < count:
            await _tap(KEY_ENTER)
        states.append(_status())
    await _tap(KEY_ENTER)
    states.append(_status())
    await _tap(KEY_ENTER)
    await _tap(KEY_RIGHT)
    states.append(_status())
    await _tap(KEY_R)
    states.append(_status())
    print("WORKSHOP ", JSON.stringify(states))
    quit()
