extends "res://courier.gd"
## Synthetic courier episode. Only the observer sees the actual road state.

const FILE := "res://character.json"
var routes := {"bridge": true}
var road := "bridge"
var source := "memory"
var met := false
var news := {}
var pending := []
var revision := 0
const CHECK_INTERVAL := 4
var next_check := -1
var inspecting := false

func observe(route: String, available: bool, channel: String) -> void:
    if channel not in ["sight", "letter", "check"]:
        return
    if available and not routes.get(route, false):
        revision += 1
    routes[route] = available
    road = route
    source = channel

func react() -> Dictionary:
    var reactions := {"friend": "neutral", "rival": "neutral", "stranger": "neutral"}
    for person in news:
        if news[person].event == "merchant_helped":
            reactions[person] = "grateful" if person == "friend" else "resentful"
    return reactions

func tick(i: int, signal_data: Dictionary) -> Dictionary:
    var greeting := ""
    if i == 0 or i == 5:
        greeting = "returning" if met else "welcome"
        met = true
    if i == 1:
        news.rival = {"event": "merchant_helped", "source": "witness"}
        pending.append({"recipient": "friend", "event": "merchant_helped", "source": "letter", "due": 6})
    while pending and pending[0].due <= i:
        var message: Dictionary = pending.pop_front()
        news[message.recipient] = message
    if signal_data:
        observe(signal_data.road, signal_data.open, signal_data.source)
    var action: String
    if not signal_data and state.cargo and state.remaining and not routes[road] and not routes.has("lane"):
        action = "explore"
    else:
        action = decide(["B"], revision, routes[road])
    if action == "blocked" and not state.remaining:
        next_check = i + CHECK_INTERVAL
    if action == "wait" and (signal_data.get("source") == "rumor" or i >= next_check):
        action = "inspect"
        inspecting = true
    return {"tick": i, "action": action, "road": road, "routes": routes.duplicate(),
        "source": source, "remaining": state.remaining, "cargo": state.cargo,
        "delivered": state.delivered, "greeting": greeting, "reactions": react(),
        "news": news.duplicate(true)}

func checkpoint() -> bool:
    if DirAccess.open("res://").is_link("character.json") or FileAccess.file_exists(FILE):
        return false
    var file := FileAccess.open(FILE, FileAccess.WRITE)
    if not file:
        return false
    file.store_string(JSON.stringify({"version": 1, "next_tick": 5, "state": state,
        "routes": routes, "road": road, "source": source, "met": met, "news": news,
        "pending": pending, "revision": revision}))
    file.close()
    return true

func restore_checkpoint() -> bool:
    if not FileAccess.file_exists(FILE) or DirAccess.open("res://").is_link("character.json"):
        return false
    var parser := JSON.new()
    if parser.parse(FileAccess.get_file_as_string(FILE)) != OK or not parser.data is Dictionary:
        return false
    var data: Dictionary = parser.data
    if data.get("version") != 1 or data.get("next_tick") != 5:
        return false
    # This fixture supports only the blocked, parcel-in-hand checkpoint.
    if not data.get("state") is Dictionary or data.get("road") != "lane" or data.get("source") != "sight":
        return false
    if data.get("routes") != {"bridge": false, "lane": false} or data.get("met") != true:
        return false
    if data.state.get("target") != "B" or data.state.get("cargo") != 1 or data.state.get("remaining") != 0:
        return false
    if data.state.get("delivered") != 0 or data.state.get("revision") != 0 or data.get("revision") != 0:
        return false
    if data.get("news") != {"rival": {"event":"merchant_helped", "source":"witness"}}:
        return false
    if not data.get("pending") is Array or data.pending.size() != 1 or not data.pending[0] is Dictionary:
        return false
    var msg: Dictionary = data.pending[0]
    if msg.get("recipient") != "friend" or msg.get("due") != 6 or msg.get("event") != "merchant_helped" or msg.get("source") != "letter":
        return false
    next_check = data.next_tick - 1 + CHECK_INTERVAL
    for field in ["state", "routes", "road", "source", "met", "news", "pending", "revision"]:
        set(field, data[field])
    return true

func study(mode: String) -> Variant:
    var resume := mode in ["restore", "restore-hidden", "restore-periodic"]
    if resume and not restore_checkpoint():
        return {"error": "invalid checkpoint"}
    var trace := []
    var extended := mode in ["rumor", "false-rumor", "periodic", "restore-periodic", "periodic-closed"]
    var end := 15 if extended else 8
    for i in range(5 if resume else 0, 5 if mode == "checkpoint" else end):
        var observation := {}
        if i == 2:
            observation = {"road": "bridge", "open": false, "source": "sight"}
        if i == 4:
            observation = {"road": "lane", "open": false, "source": "sight"}
        var bridge_open := i >= 6 and mode not in ["closed", "false-rumor", "periodic-closed"]
        if inspecting:
            inspecting = false
            next_check = i + CHECK_INTERVAL
            observation = {"road": "bridge", "open": bridge_open, "source": "check"}
        elif i == 7 and mode in ["rumor", "false-rumor"]:
            observation = {"road": "bridge", "open": true, "source": "rumor"}
        elif i == 7 and not extended and mode not in ["unseen", "restore-hidden", "closed"]:
            observation = {"road": "bridge", "open": bridge_open,
                "source": "letter" if resume else mode}
        trace.append(tick(i, observation))
    if mode == "checkpoint" and not checkpoint():
        return {"error": "cannot create checkpoint"}
    return trace
