extends SceneTree

var room
var errors := 0

func expect(value: bool, message: String) -> void:
    if not value:
        printerr(message)
        errors += 1

func _initialize() -> void:
    run.call_deferred()

func key(code: int, echo := false) -> void:
    var event := InputEventKey.new()
    event.keycode = code
    event.pressed = true
    event.echo = echo
    root.push_input(event, true)
    event = event.duplicate()
    event.pressed = false
    event.echo = false
    root.push_input(event, true)

func tap(target: Button) -> void:
    var point := target.get_global_rect().get_center()
    for down in [true, false]:
        var event := InputEventScreenTouch.new()
        event.position = point
        event.pressed = down
        root.push_input(event, true)
    for down in [true, false]:
        var event := InputEventMouseButton.new()
        event.position = point
        event.button_index = MOUSE_BUTTON_LEFT
        event.device = -1
        event.pressed = down
        root.push_input(event, true)

func run() -> void:
    DisplayServer.window_set_input_event_callback(Callable())
    root.size = Vector2i(900,640)
    change_scene_to_file("res://main.tscn")
    await scene_changed
    await process_frame
    room = current_scene
    var direct := "--direct" in OS.get_cmdline_user_args()
    var state = room.owner_state
    key(KEY_L)
    key(KEY_L, true)
    expect(room.actions[KEY_ENTER].visible != direct and room.actions[KEY_ESCAPE].visible != direct, "Confirmation visibility")
    if direct:
        key(KEY_L)
        expect(state.delivered == 1 and state.minutes == 4, "Duplicate delivery")
    else:
        expect(state.selected == "long" and state.delivered == 0, "Lost selection")
    var before: Array = state.snapshot()
    var focus := root.gui_get_focus_owner()
    var progress: float = room.map.progress
    key(KEY_P)
    key(KEY_P, true)
    key(KEY_S)
    room.advance(4.0)
    expect(room.has_node("PauseOverlay") and room.get_node("PauseOverlay").visible, "No modal")
    expect(state.paused and room.map.progress == progress, "Pause leaked")
    key(KEY_P)
    expect(state.snapshot() == before and root.gui_get_focus_owner() == focus, "Resume lost focus or changed state")
    if not direct:
        key(KEY_ENTER)
    room.advance(4.0)
    tap(room.actions[KEY_S])
    if not direct:
        key(KEY_ENTER)
    expect(state.delivered == 2 and state.minutes == 5 and state.charge == 0, "Second delivery")
    key(KEY_R)
    tap(room.actions[KEY_L])
    if not direct:
        key(KEY_ENTER)
    expect(state.delivered == 1 and state.minutes == 4, "Touch plus mouse duplicated")
    key(KEY_P)
    key(KEY_R)
    expect(state.snapshot() == [0,1,0,"",false], "Restart leaked")
    var held := InputEventScreenTouch.new()
    held.position = room.actions[KEY_L].get_global_rect().get_center()
    held.pressed = true
    root.push_input(held, true)
    key(KEY_P)
    key(KEY_P)
    held.pressed = false
    root.push_input(held, true)
    expect(state.snapshot() == [0,1,0,"",false], "Touch crossed pause boundary")
    key(KEY_P)
    key(KEY_ENTER)
    expect(state.snapshot() == [0,1,0,"",false], "Continue triggered a route")
    await click_at(room.actions[KEY_L].get_global_rect().get_center())
    if not direct:
        expect(state.selected == "long" and state.delivered == 0, "Mouse selection failed")
        key(KEY_ENTER)
    expect(state.delivered == 1 and state.minutes == 4, "Mouse delivery failed: " + str(state.snapshot()))
    quit(int(errors > 0))

func click_at(point: Vector2) -> void:
    # Let the window acquire focus and the modal finish layout.
    await create_timer(0.3).timeout
    for i in 2:
        await process_frame
    var motion := InputEventMouseMotion.new()
    motion.position = point
    for down in [true, false]:
        motion.button_mask = 0 if down else MOUSE_BUTTON_MASK_LEFT
        root.push_input(motion, true)
        var event := InputEventMouseButton.new()
        event.position = point
        event.button_index = MOUSE_BUTTON_LEFT
        event.pressed = down
        event.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0
        root.push_input(event, true)
        await process_frame
