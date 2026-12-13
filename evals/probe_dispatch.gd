extends SceneTree

func _initialize() -> void:
    run.call_deferred()

func tap(key: int) -> void:
    for down in [true, false]:
        var event := InputEventKey.new()
        event.keycode = key
        event.pressed = down
        Input.parse_input_event(event)
        Input.flush_buffered_events()
        await process_frame

func run() -> void:
    if change_scene_to_file("res://main.tscn") != OK:
        quit(2)
        return
    await scene_changed
    var room := current_scene
    for row in [[KEY_S, KEY_L, 8, "Late"], [KEY_L, KEY_L, 10, "Late"], [KEY_L, KEY_S, 5, "On time"]]:
        if room.previous != 0 or not "In transit" in room.get_node("Board").text:
            quit(1)
            return
        await tap(row[0])
        await tap(KEY_P)
        await tap(KEY_ENTER)
        if room.previous != 0:
            quit(1)
            return
        await tap(KEY_P)
        await tap(KEY_ENTER)
        if room.previous != 1 or not "In transit" in room.get_node("Board").text:
            quit(1)
            return
        await tap(row[1])
        await tap(KEY_ENTER)
        var board: Label = room.get_node("Board")
        if room.previous != 2 or not row[3] in board.text or not ("Time %d min" % row[2]) in board.text or not room.cue.stream:
            quit(1)
            return
        await tap(KEY_R)
    print("DISPATCH pass")
    quit()
