extends SceneTree

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    change_scene_to_file("res://scenes/game.tscn")
    await scene_changed
    var field := current_scene
    field.set_physics_process(false)
    var courier := field.get_node("Courier")
    var failures := 0
    var trials := [
        [[KEY_W], Vector2.UP], [[KEY_A], Vector2.LEFT], [[KEY_S], Vector2.DOWN],
        [[KEY_D], Vector2.RIGHT], [[KEY_LEFT], Vector2.LEFT],
        [[KEY_W, KEY_RIGHT], Vector2(1,-1).normalized()],
        [[KEY_A, KEY_RIGHT], Vector2.ZERO], [[KEY_D, KEY_RIGHT], Vector2.RIGHT],
        [[KEY_W, KEY_S], Vector2.ZERO], [[], Vector2.ZERO]]
    for trial in trials:
        var start: Vector2 = courier.position
        for down in [true, false]:
            for code in trial[0]:
                var event := InputEventKey.new()
                event.keycode = code
                event.physical_keycode = code
                event.pressed = down
                Input.parse_input_event(event)
            Input.flush_buffered_events()
            if down:
                field._physics_process(0.25)
        var displacement: Vector2 = courier.position - start
        if displacement.distance_to(trial[1] * 24.0) > 0.001:
            printerr("Unexpected displacement ", trial[0], " ", displacement)
            failures += 1
    quit(int(failures > 0))
