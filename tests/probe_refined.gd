extends "probe_commit.gd"

func run() -> void:
    DisplayServer.window_set_input_event_callback(Callable())
    root.size = Vector2i(720,512)
    change_scene_to_file("res://main.tscn")
    await scene_changed
    await process_frame
    room = current_scene
    var state = room.owner_state
    var short: Button = room.actions[KEY_S]
    var long: Button = room.actions[KEY_L]
    key(KEY_L)
    key(KEY_P)
    key(KEY_R)
    tap(short)
    expect(room.overlay.visible and not room.retry.visible and state.snapshot() == [0,1,0,"",false], "Mission leaked input")
    if errors:
        quit(1)
        return
    if room.swapped:
        tap(room.resume)
    else:
        key(KEY_ENTER)
    expect(not room.overlay.visible and state.delivered == 0, "Start committed a route")
    expect(not room.hint.visible and not room.actions[KEY_R].visible, "Unexpected HUD clutter")
    expect(room.actions[KEY_P].position.y < 90 and short.position.y > 500, "Play area did not grow")
    expect((short.position.x > long.position.x) == room.swapped, "Order changed")
    expect(long.has_node("Cost") and long.get_node("Cost").text == "0", "Free route cost missing")
    tap(long)
    room.advance(0.35)
    expect(room.map.energy == 1, "Free trip drained charge")
    key(KEY_R)
    expect(state.delivered == 1 and state.minutes == 4, "Unexpected restart")
    key(KEY_P)
    expect(room.retry.is_visible_in_tree() and room.resume.has_focus(), "Pause actions unavailable")
    tap(room.retry)
    expect(state.delivered == 0 and not room.overlay.visible, "Restart failed")
    expect(short.has_node("Cost") and short.get_node("Cost").text == "−1", "Missing signed cost")
    tap(short)
    room.advance(0.35)
    var level: float = room.map.energy
    expect(state.charge == 0 and level > 0 and level < 1, "Battery did not drain")
    key(KEY_P)
    room.advance(4.0)
    expect(room.map.energy == level, "Battery changed under pause")
    key(KEY_P)
    room.advance(4.0)
    expect(room.map.energy == 0 and short.disabled and "vazia" in short.accessibility_name, "Empty state missing")
    tap(long)
    room.advance(4.0)
    expect(room.map.finished and room.map.comparison == "", "First run compared against nothing")
    replay(KEY_S, KEY_L)
    expect("Mesmo tempo" in room.map.comparison, "Solo comparison missing")
    if errors:
        quit(1)
        return
    replay(KEY_L, KEY_S)
    expect(room.map.best == 5 and "3 min a menos" in room.map.comparison, "Improvement missing")
    key(KEY_R)
    tap(long)
    room.advance(4.0)
    tap(long)
    key(KEY_P)
    key(KEY_R)
    expect(room.map.best == 5 and state.delivered == 0, "Restart cleared record")
    replay(KEY_L, KEY_L)
    expect(room.map.best == 5 and "5 min a mais" in room.map.comparison, "Slower run changed best")
    replay(KEY_S, KEY_L)
    expect(room.map.best == 5 and "2 min a menos" in room.map.comparison, "Previous confused with best")
    await click_at(room.actions[KEY_R].get_global_rect().get_center())
    expect(state.delivered == 0 and not room.overlay.visible, "Mouse replay failed")
    await click_at(short.get_node("Cost").get_global_rect().get_center())
    expect(state.snapshot() == [1,0,2,"",false], "Cost label intercepted or duplicated the click")
    quit(int(errors > 0))

func replay(first: int, second: int) -> void:
    if room.map.finished:
        key(KEY_R)
    key(first)
    room.advance(4.0)
    key(second)
    room.advance(4.0)
