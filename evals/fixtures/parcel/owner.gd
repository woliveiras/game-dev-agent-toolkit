extends Node

var delivered := 0
var charge := 1
var minutes := 0
var selected := ""
var paused := false
var schedule := []
var capacity := 1
var free_pass := false

func total() -> int:
    return schedule.size() if schedule else 2


func command(key: int) -> void:
    if key == KEY_R:
        restore([0, capacity, 0, "", false])
    elif key == KEY_P:
        paused = not paused
    elif paused or delivered >= total():
        return
    elif key == KEY_ESCAPE:
        selected = ""
    elif key == KEY_L:
        selected = "long"
    elif key == KEY_S and charge > 0:
        selected = "short"
    elif key == KEY_ENTER and selected != "":
        var short := selected == "short"
        if short and not free_pass:
            charge -= 1
        if schedule:
            minutes += schedule[delivered][int(short)]
        else:
            minutes += (2 if delivered == 0 else 1) if short else (4 if delivered == 0 else 6)
        delivered += 1
        selected = ""

func snapshot() -> Array:
    return [delivered, charge, minutes, selected, paused]

func restore(state: Array) -> void:
    delivered = state[0]
    charge = state[1]
    minutes = state[2]
    selected = state[3]
    paused = state[4]
