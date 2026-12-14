extends SceneTree

func _initialize():
    run.call_deferred()

func key(code: int):
    for down in [true,false]:
        var event := InputEventKey.new()
        event.keycode = code
        event.pressed = down
        root.push_input(event,true)
        await process_frame

func click(button: Button):
    var point := button.get_global_rect().get_center()
    var motion := InputEventMouseMotion.new()
    motion.position = point
    root.push_input(motion, true)
    for down in [true,false]:
        var event := InputEventMouseButton.new()
        event.position = point
        event.pressed = down
        event.button_index = MOUSE_BUTTON_LEFT
        root.push_input(event,true)
        await process_frame

func run():
    root.size = Vector2i(480,324)
    change_scene_to_file("res://market.tscn")
    await scene_changed
    await process_frame
    var ui = current_scene
    assert(not ui.start.has_focus())
    await key(KEY_TAB)
    assert(ui.start.has_focus() and ui.start.get_theme_stylebox("focus") == ui.ring)
    await key(KEY_ENTER)
    await process_frame
    assert(ui.game.day == 0 and ui.offer.is_visible_in_tree())
    for button in [ui.offer, ui.buy, ui.wait_turn]:
        assert(root.get_visible_rect().encloses(button.get_global_rect()), "Action clipped")
    await click(ui.buy)
    assert(ui.game.day == 0)
    await click(ui.wait_turn)
    assert(ui.offer.get_theme_stylebox("focus") == ui.blank)
    assert(ui.game.day == 1 and not ui.buy.disabled)
    await click(ui.buy)
    assert(ui.game.day == 2 and ui.buy.disabled)
    await click(ui.offer)
    assert(ui.replay.is_visible_in_tree())
    await click(ui.replay)
    assert(ui.offer.is_visible_in_tree() and ui.game.day == 0)
    print("INPUT_OK")
    quit()
