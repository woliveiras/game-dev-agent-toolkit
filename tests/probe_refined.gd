extends "probe_commit.gd"

func run() -> void:
    DisplayServer.window_set_input_event_callback(Callable())
    root.size = Vector2i(720,512)
    change_scene_to_file("res://main.tscn")
    await scene_changed
    await process_frame
    room = current_scene
    var state = room.owner_state
    var card: Control = room.modal_title.get_parent().get_parent()
    expect(card.size.y <= 290 and card.get_global_rect().get_center().y == 320, "Mission includes hidden result space")
    var short: Button = room.actions[KEY_S]
    var long: Button = room.actions[KEY_L]
    expect(room.resume.has_focus() and room.resume.get_theme_stylebox("focus") is StyleBoxEmpty,
        "Initial ring or missing keyboard entry")
    key(KEY_TAB)
    expect(room.resume.get_theme_stylebox("focus") is StyleBoxFlat, "Keyboard navigation has no ring")
    root.push_input(InputEventMouseMotion.new(), true)
    expect(room.resume.get_theme_stylebox("focus") is StyleBoxFlat, "Pointer drift hid keyboard focus")
    key(KEY_L)
    key(KEY_P)
    key(KEY_R)
    tap(short)
    expect(room.overlay.visible and not room.retry.visible and state.snapshot() == [0,1,0,"",false], "Mission leaked input")
    if errors:
        quit(1)
        return
    expect(room.resume.get_theme_stylebox("normal").bg_color != room.retry.get_theme_stylebox("normal").bg_color,
        "Mission action has no emphasis")
    if room.swapped:
        tap(room.resume)
    else:
        key(KEY_ENTER)
    expect(not room.overlay.visible and state.delivered == 0, "Start committed a route")
    expect((long.get_theme_stylebox("focus") is StyleBoxEmpty) == room.swapped, "Wrong start modality")
    if room.swapped:
        var axis := InputEventJoypadMotion.new()
        axis.axis_value = 0.1
        root.push_input(axis, true)
        expect(long.get_theme_stylebox("focus") is StyleBoxEmpty, "Stick drift exposed ring")
        var pad := InputEventJoypadButton.new()
        pad.button_index = JOY_BUTTON_DPAD_RIGHT
        pad.pressed = true
        root.push_input(pad, true)
        expect(long.get_theme_stylebox("focus") is StyleBoxFlat and state.delivered == 0, "Pad navigation failed")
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
    expect(room.map.finished and room.overlay.visible and room.overlay.is_ancestor_of(room.actions[KEY_R]),
        "Replay is not inside the finish panel")
    if errors:
        quit(1)
        return
    expect(room.modal_title.text == "Entregas concluídas" and room.time_label.text == "8 min", "Wrong result")
    expect(room.best_label.text == "Melhor tempo: 8 min" and not room.record_label.visible, "First run celebrated")
    await process_frame
    await process_frame
    tap(room.actions[KEY_R])
    expect(state.delivered == 0 and not room.overlay.visible, "Touch did not replay")
    replay(KEY_S, KEY_L)
    expect(not room.record_label.visible and room.best_label.text == "Melhor tempo: 8 min", "Tie celebrated")
    replay(KEY_L, KEY_S)
    expect(room.map.best == 5 and room.record_label.is_visible_in_tree(), "Improvement missing")
    expect(room.celebration.visible and room.celebration.text.is_empty(), "Missing record cue")
    key(KEY_R)
    tap(long)
    room.advance(4.0)
    tap(long)
    key(KEY_P)
    key(KEY_R)
    expect(room.map.best == 5 and state.delivered == 0, "Restart cleared record")
    expect(not room.celebration.visible, "Record cue leaked")
    replay(KEY_L, KEY_L)
    expect(room.map.best == 5 and not room.record_label.visible, "Slower run changed best")
    replay(KEY_S, KEY_L)
    expect(room.map.best == 5 and not room.record_label.visible and room.time_label.text == "8 min", "Previous confused with best")
    # Resolve the result container before measuring the replay target.
    await process_frame
    await process_frame
    await click_at(room.actions[KEY_R].get_global_rect().get_center())
    expect(state.delivered == 0 and not room.overlay.visible, "Mouse replay failed")
    expect(short.get_theme_stylebox("focus") is StyleBoxEmpty, "Mouse replay left a ring")
    key(KEY_TAB)
    expect(short.get_theme_stylebox("focus") is StyleBoxFlat and root.gui_get_focus_owner() != null,
        "Keyboard focus lost after replay")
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
