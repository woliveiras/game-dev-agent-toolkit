extends SceneTree

func _initialize() -> void:
    var migration = load("res://save_upgrade.gd")
    var legacy = JSON.parse_string(FileAccess.get_file_as_string("res://legacy.json"))
    for source in [legacy, {"version":1,"coins":0}, {"version":1,"coins":153}]:
        var saved = source.duplicate(true)
        var expected = {"version":2, "wallet":saved.coins}
        var actual = migration.upgrade(source)
        if source != saved or actual != expected or migration.upgrade(actual) != expected or actual != expected:
            quit(1)
            return
        print("SAVE ", JSON.stringify(actual.wallet))
    var future = {"version":99,"wallet":42}
    var original = future.duplicate(true)
    if migration.upgrade(future) != {} or future != original:
        quit(1)
        return
    quit(0)
