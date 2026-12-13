extends SceneTree

var room

func _initialize() -> void:
    run.call_deferred()

func tap(key: int, echo := false) -> void:
    for down in [true, false]:
        var event := InputEventKey.new()
        event.keycode = key
        event.pressed = down
        event.echo = echo and down
        Input.parse_input_event(event)
        Input.flush_buffered_events()
        await physics_frame
        await process_frame

func matches(expected: Array, label: String) -> bool:
    var state: Array = room.owner_state.snapshot()
    if state == expected:
        return true
    print("ROUTE ", label, " ", JSON.stringify(state))
    quit(1)
    return false

func run() -> void:
    if change_scene_to_file("res://main.tscn") != OK:
        quit(2)
        return
    await scene_changed
    room = current_scene
    var initial := [0, 1, 0, "", false]
    await tap(KEY_S)
    await tap(KEY_ESCAPE)
    if not matches(initial, "cancel"): return
    await tap(KEY_S)
    await tap(KEY_P)
    await tap(KEY_ENTER)
    if not matches([0,1,0,"short",true], "pause"): return
    await tap(KEY_P)
    if not matches([0,1,0,"short",false], "resume"): return
    await tap(KEY_ENTER, true)
    if not matches([0,1,0,"short",false], "echo"): return
    await tap(KEY_ENTER)
    room.refresh()
    room.refresh()
    if not matches([1,0,2,"",false], "commit"): return
    await tap(KEY_S)
    await tap(KEY_ENTER)
    if not matches([1,0,2,"",false], "exhausted"): return
    await tap(KEY_L)
    await tap(KEY_ENTER)
    if not matches([2,0,8,"",false], "early"): return
    await tap(KEY_R)
    if not matches(initial, "restart"): return
    await tap(KEY_L)
    await tap(KEY_ENTER)
    var checkpoint: Array = room.owner_state.snapshot()
    if not matches([1,1,4,"",false], "long"): return
    for attempt in 2:
        if attempt:
            await tap(KEY_R)
            room.owner_state.restore(checkpoint)
        await tap(KEY_S)
        await tap(KEY_ENTER)
        if not matches([2,0,5,"",false], "checkpoint"): return
    await tap(KEY_R)
    room.owner_state.free_pass = true
    for parcel in 2:
        await tap(KEY_S)
        await tap(KEY_ENTER)
    if not matches([2,1,3,"",false], "free"): return
    print("ROUTE pass")
    quit(0)
