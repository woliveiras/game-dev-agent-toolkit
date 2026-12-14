extends RefCounted
# One writer per disposable project. Generation files are immutable. No index.
static func natural(value: Variant) -> bool:
    return typeof(value) in [TYPE_FLOAT, TYPE_INT] and value >= 0 and value <= 2147483647 and value == floor(value)

static func read(path: String, generation: int) -> Dictionary:
    var parser := JSON.new()
    if parser.parse(FileAccess.get_file_as_string(path)) != OK:
        return {}
    var data = parser.data
    if not data is Dictionary or not natural(data.get("version")):
        return {}
    if data.version > 2:
        return {"error": "future"}
    if not natural(data.get("coins")) or not natural(data.get("victories")):
        return {}
    for key in ["version", "coins", "victories"]:
        data[key] = int(data[key])
    if data.version == 1 and generation == 0:
        data.claimed = false
    elif data.version == 2 and data.get("generation") == generation and data.get("claimed") is bool:
        data.generation = generation
        var checksum = data.get("checksum")
        data.erase("checksum")
        if checksum != JSON.stringify(data).sha256_text():
            return {}
    else:
        return {}
    data.generation = generation
    return data

static func run(args: PackedStringArray) -> Dictionary:
    var directory := DirAccess.open("res://")
    var current := {}
    var highest := -1
    for name in directory.get_files():
        if not name.begins_with("slot.") or not name.trim_prefix("slot.").is_valid_int():
            continue
        if directory.is_link(name):
            return {"error": "unsafe path"}
        var generation := name.trim_prefix("slot.").to_int()
        if generation < 0 or name != "slot.%d" % generation or generation >= 2147483647:
            return {"error": "invalid generation"}
        highest = maxi(highest, generation)
        var candidate := read("res://" + name, generation)
        if candidate.has("error"):
            return candidate
        if candidate.get("generation", -1) > current.get("generation", -1):
            current = candidate
    if current.is_empty():
        return {"error": "no valid generation"}
    if args[0] == "load":
        current.recovered = current.generation < highest
        return current
    if args.size() < 2 or not args[1].is_valid_int() or args[1].to_int() != current.generation:
        return {"error": "stale"}
    var next := current.duplicate()
    next.version = 2
    if args[0] == "claim" and not next.claimed:
        next.coins += 3
        next.claimed = true
    if args[0] == "stage1":
        next.victories = maxi(1, next.victories)
    if next == current:
        current.recovered = current.generation < highest
        return current
    if highest >= 2147483646:
        return {"error": "exhausted"}
    next.generation = highest + 1
    var fault := args[2] if args.size() > 2 else ""
    const TEMP := "res://slot.pending"
    if directory.is_link("slot.pending") or fault == "write":
        return {"error": "write"}
    var file := FileAccess.open(TEMP, FileAccess.WRITE)
    if not file:
        return {"error": "write"}
    var encoded := next.duplicate()
    encoded.checksum = JSON.stringify(next).sha256_text()
    file.store_string(JSON.stringify(encoded))
    file.close()
    if read(TEMP, next.generation) != next:
        return {"error": "verify"}
    if fault in ["interrupt", "promotion"]:
        return {"error": fault}
    if directory.rename(TEMP, "res://slot.%d" % next.generation) != OK:
        return {"error": "promotion"}
    next.recovered = false
    return {"error": "after"} if fault == "after" else next
