extends "res://room.gd"

const KEYS := {KEY_S:"S", KEY_L:"L", KEY_ENTER:"Enter", KEY_ESCAPE:"Escape", KEY_P:"P", KEY_R:"R"}
var log_file: FileAccess
var started: int

func _ready() -> void:
    super()
    started = Time.get_ticks_msec()
    log_file = FileAccess.open("res://actions.jsonl", FileAccess.WRITE)
    if not log_file:
        get_tree().quit(2)
        return
    var first := "Shortcut" if $Board.text.find("[S]") < $Board.text.find("[L]") else "Long route"
    log_file.store_line(JSON.stringify({"first_option": first}))
    log_file.flush()

func _input(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and not event.echo and KEYS.has(event.keycode):
        var selection: String = owner_state.selected
        super(event)
        log_file.store_line(JSON.stringify({"ms": Time.get_ticks_msec() - started,
            "key": KEYS[event.keycode], "selection_before": selection, "selection": owner_state.selected,
            "delivered": owner_state.delivered, "minutes": owner_state.minutes,
            "charge": owner_state.charge, "paused": owner_state.paused}))
        log_file.flush()
