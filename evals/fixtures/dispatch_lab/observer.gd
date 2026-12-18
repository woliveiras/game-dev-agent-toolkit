extends SceneTree

var awards := []

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var scene = load("res://shift.tscn")
    var shift = scene.instantiate()
    root.add_child(shift)
    var profile = JSON.parse_string(FileAccess.get_file_as_string("res://profile.json"))
    shift.restore(profile)
    shift.rewarded.connect(func(id): awards.append(id))
    var balances := []
    for id in ["A", "A", "B"]:
        shift.deliver(id)
        balances.append(shift.coins)
    var saved = JSON.parse_string(JSON.stringify(shift.save_profile()))
    shift.free()
    shift = scene.instantiate()
    root.add_child(shift)
    shift.restore(saved)
    shift.rewarded.connect(func(id): awards.append(id))
    for id in ["A", "old", "B"]:
        shift.deliver(id)
        balances.append(shift.coins)
    var labels := []
    for i in range(2):
        shift.refresh()
        labels.append(shift.get_node("Balance").text)
    shift.deliver("C")
    shift.refresh()
    labels.append(shift.get_node("Balance").text)
    var routes := []
    for n in [0, 1, 21, 64, 128, 256]:
        var route := []
        for i in range(n):
            route.append((i * 13 + 19) % 79)
        var start := Time.get_ticks_usec()
        var best = shift.scan(route)
        routes.append([best, shift.visits, Time.get_ticks_usec() - start])
    var ends := []
    for n in [1, 4, 17]:
        for offset in [-1, 0, 1]:
            ends.append(shift.complete(n + offset, n))
    print("OBS ", JSON.stringify([balances, awards, labels, routes, ends, shift.save_profile()]))
    quit()
