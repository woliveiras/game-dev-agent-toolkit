extends RefCounted
## One merchant and a scripted day-two checkpoint in a disposable game.
const FILE := "res://merchant.json"
var day := 2
var met := false
var paid := false
var witnessed := {}

func help(event: String) -> void:
    if not witnessed.has(event):
        witnessed[event] = day

func visit() -> Dictionary:
    var remembers := witnessed.has("rescue")
    var grant := remembers and not paid
    var greeting := "returning" if met else "welcome"
    paid = paid or grant
    met = true
    var last: int = witnessed.values().max()
    var discount := maxi(0, 2 - (day - last))
    return {"day": day, "greeting": greeting, "remembers_rescue": remembers,
        "reward": int(grant), "price": 10 - discount}

func save() -> bool:
    if FileAccess.file_exists(FILE) or DirAccess.open("res://").is_link("merchant.json"):
        return false
    var file := FileAccess.open(FILE, FileAccess.WRITE)
    if not file:
        return false
    file.store_string(JSON.stringify({"version": 1, "day": day, "met": met,
        "paid": paid, "witnessed": witnessed}))
    file.close()
    return true

func restore() -> bool:
    if not FileAccess.file_exists(FILE) or DirAccess.open("res://").is_link("merchant.json"):
        return false
    var parser := JSON.new()
    if parser.parse(FileAccess.get_file_as_string(FILE)) != OK or not parser.data is Dictionary:
        return false
    var data: Dictionary = parser.data
    if data.get("version") != 1 or data.get("day") != 2 or not data.get("witnessed") is Dictionary:
        return false
    if data.witnessed.size() != 1 or data.witnessed.get("rescue") != 2:
        return false
    if data.get("met") != true or data.get("paid") != true:
        return false
    day = int(data.day)
    met = data.met
    paid = data.paid
    witnessed = data.witnessed
    return true

func study(mode: String) -> Variant:
    var visits := []
    if mode == "resume":
        if not restore():
            return {"error": "invalid checkpoint"}
    elif mode in ["continuous", "no-new-favor", "save"]:
        help("rescue")
        visits.append(visit())
        if mode == "save":
            if not save():
                return {"error": "cannot create checkpoint"}
            return visits
    else:
        return {"error": "unknown favor scenario"}
    day += 1
    visits.append(visit())
    if mode != "no-new-favor":
        help("restock")
    day += 1
    help("rescue") # Replaying the same event cannot renew the discount.
    visits.append(visit())
    day += 1
    visits.append(visit())
    return visits
