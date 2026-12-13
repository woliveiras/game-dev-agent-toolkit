extends SceneTree

var room
var errors := 0

func _initialize() -> void:
    run.call_deferred()

func expect(ok: bool, label: String) -> void:
    if not ok:
        printerr(label)
        errors += 1

func send(keys: Array) -> void:
    for key in keys:
        room.act(key, "test")

func run() -> void:
    change_scene_to_file("res://main.tscn")
    await scene_changed
    room = current_scene
    send([KEY_S, KEY_ENTER])
    expect("bateria" in room.hint.text.to_lower(), "Missing discharge feedback")
    if errors:
        quit(1)
        return
    room.advance(0.5)
    var position: Vector2 = room.map.parcel_position()
    expect(position.x > 100 and position.x < 700, "Parcel must move")
    expect(room.map.energy > 0 and room.map.energy < 1, "Battery must drain")
    expect(room.map.clock > 0 and room.map.clock < 2, "Time must advance")
    send([KEY_P])
    room.advance(4.0)
    expect(room.map.parcel_position() == position, "Pause must freeze travel")
    send([KEY_P])
    room.advance(4.0)
    expect(room.map.clock == 2 and room.map.energy == 0, "Incorrect settled meters")
    expect(room.actions[KEY_S].disabled, "Empty shortcut enabled")
    send([KEY_L, KEY_ENTER])
    room.advance(4.0)
    expect("8 min" in room.hint.text and room.map.comparison == "", "First result")
    send([KEY_R, KEY_L, KEY_ENTER, KEY_R])
    expect(room.map.clock == 0 and room.map.energy == 1, "Restart did not reset meters")
    for row in [[KEY_L, KEY_L, "2 min a mais"], [KEY_L, KEY_S, "5 min a menos"], [KEY_L, KEY_S, "Empate"]]:
        send([row[0], KEY_ENTER, row[1], KEY_ENTER])
        room.advance(4.0)
        expect(row[2] in room.map.comparison, "Wrong result: " + room.map.comparison)
        send([KEY_R])
    quit(int(errors > 0))
