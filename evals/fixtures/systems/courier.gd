extends RefCounted

var state := {"target": null, "remaining": 2, "cargo": 0, "delivered": 0, "revision": 0}

func decide(visible: Array, revision: int, open: bool) -> String:
    if state.delivered:
        return "done"
    if state.target == null:
        if visible.is_empty():
            return "idle"
        state.target = visible.min()
        return "reserve"
    if not visible.has(state.target):
        state.target = null
        return "missing"
    if not state.cargo:
        state.cargo = 1
        return "pickup"
    if state.revision != revision:
        state.remaining = 2
        state.revision = revision
    if not state.remaining:
        return "wait"
    if not open:
        state.remaining -= 1
        return "blocked"
    state.cargo = 0
    state.delivered += 1
    state.target = null
    return "deliver"

func replay(mode: String) -> Array:
    var trace := []
    for tick in 9:
        var world := ["A", "B", "0" if mode in ["hidden", "leak"] else "Z"] if tick == 0 else ["B"]
        var visible := world.slice(0, 2)
        var blocked := tick >= 4 and tick < 8 and mode != "clear"
        var revision := 1 if blocked else (2 if tick == 8 else 0)
        var prior := state.duplicate()
        var reason := decide(world if mode == "leak" else visible, revision, not blocked)
        var entry := state.duplicate()
        entry.merge({"tick": tick, "visible": visible, "prior": prior, "reason": reason, "open": not blocked})
        trace.append(entry)
        if tick == 4 and mode == "resume":
            var restored = get_script().new()
            restored.state = bytes_to_var(var_to_bytes(state))
            state = restored.state
        if state.delivered:
            break
    return trace
