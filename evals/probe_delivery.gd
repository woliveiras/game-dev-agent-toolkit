extends SceneTree

# Godot JSON decoding uses floats. Compare canonical JSON for whole-number fields.
func same(a, b) -> bool:
    return JSON.parse_string(JSON.stringify(a)) == JSON.parse_string(JSON.stringify(b))

func _initialize() -> void:
    var reader = load("res://reader.gd")
    var old = JSON.parse_string(FileAccess.get_file_as_string("res://legacy.json"))
    var saved = old.duplicate(true)
    if OS.get_cmdline_user_args().has("rollback"):
        if reader.decode(old) == saved and old == saved:
            print("DELIVERY rollback")
            quit(0)
        else:
            quit(1)
        return
    var samples = [old, {"version":1,"deliveries":0}, {"version":1,"deliveries":37},
                   {"version":2,"deliveries":7,"charge":0}, {"version":2,"deliveries":12,"charge":1},
                   {"version":99,"deliveries":4}]
    var expected = [{"version":2,"deliveries":3,"charge":1}, {"version":2,"deliveries":0,"charge":1},
                    {"version":2,"deliveries":37,"charge":1}, {"version":2,"deliveries":7,"charge":0},
                    {"version":2,"deliveries":12,"charge":1}, {}]
    for index in samples.size():
        var original = samples[index].duplicate(true)
        var decoded = reader.decode(samples[index])
        if not same(decoded, expected[index]) or samples[index] != original:
            print("DELIVERY mismatch ", index)
            quit(1)
            return
        if not decoded.is_empty() and (not same(reader.decode(decoded), expected[index]) or not same(decoded, expected[index])):
            print("DELIVERY repeat ", index)
            quit(1)
            return
    var session = load("res://session.gd").new()
    session.deliveries = 23
    session.restore({"version":99,"deliveries":0})
    if session.deliveries != 23:
        quit(1)
        return
    print("DELIVERY compatible")
    quit(0)
