extends "probe_refined.gd"

func run() -> void:
    root.size = Vector2i(900,640)
    change_scene_to_file("res://main.tscn")
    await scene_changed
    await process_frame
    room = current_scene
    if not room.has_method("change_challenge"):
        printerr("Missing challenge mode")
        quit(1)
        return
    tap(room.resume)
    var initial: int = room.challenge
    for i in 2:
        var early: bool = room.challenge % 2 == 1
        var state = room.owner_state
        key(KEY_L)
        key(KEY_P)
        room.advance(4.0)
        expect(room.map.count == 0, "Pause leaked")
        key(KEY_R)
        expect(state.delivered == 0, "Restart did not reset")
        key(KEY_S)
        room.advance(4.0)
        key(KEY_S)
        expect(state.delivered == 1, "Double charge")
        key(KEY_L)
        room.advance(4.0)
        expect(room.map.best == (5 if early else 8), "Record from another challenge")
        replay(KEY_L, KEY_S)
        expect(state.minutes == (8 if early else 5) and room.map.best == 5, "Wrong late score")
        replay(KEY_L, KEY_L)
        expect(state.minutes == 10 and not room.new_record, "Wrong long route")
        replay(KEY_S if early else KEY_L, KEY_L if early else KEY_S)
        expect(not room.new_record, "Tie celebrated")
        await process_frame
        await process_frame
        expect(room.next_button.is_visible_in_tree(), "Missing next button")
        tap(room.next_button)
        expect(room.challenge != initial if i == 0 else room.challenge == initial, "Challenge cycle")
    expect(room.map.best == 5, "Record lost")
    quit(1 if errors else 0)
