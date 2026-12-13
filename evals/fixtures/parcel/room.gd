extends Control

var owner_state = preload("res://owner.gd").new()
var queue: Array[int] = []

func _ready() -> void:
    add_child(owner_state)
    owner_state.free_pass = "--free" in OS.get_cmdline_user_args()
    refresh()

func _input(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and not event.echo:
        owner_state.command(event.keycode)
        refresh()

func refresh() -> void:
    var s: Array = owner_state.snapshot()
    var header := "PARCEL ROOM     /     Deliver two parcels in as few minutes as possible"
    var score := "Delivered %d / 2      •      Battery %d      •      Time %d min" % [s[0], s[1], s[2]]
    var cost := "free" if owner_state.free_pass else "one charge"
    var short := "[S] Shortcut     2 min first / 1 min second     •     " + cost
    if s[1] == 0:
        short = "[S] Shortcut unavailable     •     Battery empty"
    var long := "[L] Long route     4 min first / 6 min second     •     free"
    if "--swap" in OS.get_cmdline_user_args():
        var tmp := short
        short = long
        long = tmp
    var status := "Choose a route" if s[3] == "" else "Selected: " + str(s[3])
    if s[0] == 2:
        status = "Both parcels delivered!    [R] Try again"
    if s[4]:
        status = "Paused    [P] Resume"
    $Board.text = "\n\n".join([header, score, short, long, status,
        "[Enter] Deliver     [Esc] Cancel     [P] Pause     [R] Restart"])
