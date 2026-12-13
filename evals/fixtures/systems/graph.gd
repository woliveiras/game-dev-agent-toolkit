extends RefCounted

const VERSION := "graph1/catalog1/rules1"

static func generate(id: String, mode: String) -> Dictionary:
    var topology := RandomNumberGenerator.new()
    topology.seed = (id + "/edges").hash()
    var paint := RandomNumberGenerator.new()
    paint.seed = (id + "/paint").hash()
    if mode == "cosmetic":
        paint.randi()
    var edges := {"start": ["key"], "key": ["door"], "door": ["exit"], "exit": []}
    for i in 6:
        var room := "alcove%d" % i
        var parent: String = ["start", "key", "door"][topology.randi_range(0, 2)]
        edges[parent].append(room)
        edges[room] = [parent]
    if mode == "locked":
        edges.start = ["door"]
        edges.door.append("key")
    if mode == "disconnected":
        edges.door.erase("exit")
    if mode == "order":
        var reversed := {}
        var keys := edges.keys()
        keys.reverse()
        for key in keys:
            reversed[key] = edges[key]
        return reversed
    return edges

# Search legal states, including inventory, without consulting the generation recipe.
static func solve(edges: Dictionary) -> Array:
    var queue := [["start"]]
    var seen := {}
    while not queue.is_empty():
        var path: Array = queue.pop_front()
        var node: String = path.back()
        var has_key := path.has("key")
        var state := [node, has_key, path.has("door")]
        if seen.has(state):
            continue
        seen[state] = true
        if node == "exit" and has_key and path.has("door"):
            return path
        for neighbor in edges[node]:
            if neighbor != "door" or has_key:
                queue.append(path + [neighbor])
    return []

static func run(number: int, mode: String, revision: String = VERSION) -> Dictionary:
    var report := {"seed": number, "revision": VERSION, "engine": Engine.get_version_info().string, "failures": []}
    if revision != VERSION:
        return {"error": "incompatible"}
    for attempt in 3:
        var edges := generate("%s/%d/%d" % [VERSION, number, attempt], mode)
        var path := solve(edges)
        if path.is_empty():
            report.failures.append({"attempt": attempt, "reason": "no legal key-door-exit path"})
            continue
        report.merge({"attempt": attempt, "layout": edges, "witness": path,
            "digest": JSON.stringify(edges, "", true).sha256_text()})
        return report
    report.error = "exhausted"
    return report
