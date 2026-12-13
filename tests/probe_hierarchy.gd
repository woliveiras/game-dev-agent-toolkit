extends SceneTree

var errors := 0

func expect(value: bool, message: String) -> void:
    if not value:
        printerr(message)
        errors += 1

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    root.size = Vector2i(720, 512)
    change_scene_to_file("res://main.tscn")
    await scene_changed
    await process_frame
    var room := current_scene
    var short: Button = room.actions[KEY_S]
    var long: Button = room.actions[KEY_L]
    expect(short.text == "Atalho" and long.text == "Caminho longo", "Unexpected route copy")
    expect((short.position.x > long.position.x) == room.swapped, "Order changed")
    for item in [short, long]:
        expect(item.icon != null and item.accessibility_name.contains(item.text), "Missing icon or name")
        expect(item.size.y * 0.8 >= 44, "Small route target")
        item.grab_focus()
        expect(item.has_focus(), "Route not focusable")
    expect(short.icon != long.icon, "Same route icon")
    if errors:
        quit(1)
        return
    long.text = "Caminho mais longo pela cidade"
    expect(long.get_combined_minimum_size().x <= 416, "Long label overflows")
    if "--planning" in OS.get_cmdline_user_args():
        expect(not room.details.visible, "Premature disclosure")
        room.toggle_details()
        expect(room.details.visible and "2 min" in room.details.text and "6 min" in room.details.text, "Missing forecast")
        room.toggle_details()
    room.act(KEY_S, "test")
    expect(room.owner_state.delivered == 0 and room.owner_state.charge == 1, "Selection consumed charge")
    room.act(KEY_ENTER, "test")
    room.advance(4.0)
    expect(short.disabled and "vazia" in short.accessibility_name and "bateria" in room.hint.text.to_lower(), "Missing empty state")
    quit(int(errors > 0))
