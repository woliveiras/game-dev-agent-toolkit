extends SceneTree

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var scene = load("res://panel.tscn")
    var current = scene.instantiate()
    var legacy = scene.instantiate()
    legacy.set_script(load("res://legacy.gd"))
    root.add_child(current)
    root.add_child(legacy)
    var events := []
    current.awarded.connect(func(id): events.append(id))
    var source = JSON.parse_string(FileAccess.get_file_as_string("res://slot.json"))
    var actions := [current.restore(source),current.claim("A"),current.claim("B")]
    var data = JSON.parse_string(JSON.stringify(current.save_profile()))
    actions.append(legacy.restore(data))
    actions.append(legacy.claim("A"))
    actions.append(legacy.claim("pier-4"))
    actions.append(current.restore(JSON.parse_string(JSON.stringify(legacy.save_profile()))))
    actions.append(current.claim("pier-4"))
    actions.append(current.claim("old"))
    var second = scene.instantiate()
    root.add_child(second)
    var isolated = second.save_profile()
    actions.append(second.claim("pier-4"))
    print("ROUND ",JSON.stringify([actions,events,current.save_profile(),current.get_node("Balance").text,
            legacy.save_profile(),isolated,second.save_profile(),source]))
    quit()
