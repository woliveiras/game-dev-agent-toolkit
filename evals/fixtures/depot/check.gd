extends SceneTree

var awards := []
var model_events := []

func _initialize() -> void:
    run.call_deferred()

func attach():
    var panel = load("res://panel.tscn").instantiate()
    root.add_child(panel)
    panel.awarded.connect(func(id): awards.append(id))
    if "sim" in panel:
        panel.sim.awarded.connect(func(id): model_events.append(id))
    return panel

func state(panel) -> Array:
    return [panel.save_profile(),panel.get_node("Balance").text,awards.duplicate()]

func run() -> void:
    var source = JSON.parse_string(FileAccess.get_file_as_string("res://slot.json"))
    var panel = attach()
    var loaded = panel.restore(source)
    var rows := [state(panel)]
    panel.claim("old")
    panel.claim("")
    rows.append(state(panel))
    for i in range(2):
        panel.get_node("Claim").pressed.emit()
        rows.append(state(panel))
    var accepted = panel.claim("B")
    rows.append(state(panel))
    var file := FileAccess.open("user://slot.json",FileAccess.WRITE)
    file.store_string(JSON.stringify(panel.save_profile()))
    file.close()
    panel.free()
    panel = attach()
    var saved = JSON.parse_string(FileAccess.get_file_as_string("user://slot.json"))
    var restored = panel.restore(saved)
    var denied = not panel.claim("A")
    rows.append(state(panel))
    var future = not panel.restore({"schema":2,"coins":900,"claimed":[]})
    rows.append(state(panel))
    var result := {"rows":rows,"source":source,"flags":[loaded,accepted,restored,denied,future]}
    if "sim" in panel:
        result["events"] = model_events.duplicate()
        panel.sim.claim("C")
        result["direct"] = state(panel)
        var model = load("res://sim.gd").new()
        var other = load("res://sim.gd").new()
        var issued := []
        model.awarded.connect(func(id): issued.append(id))
        var ok = model.restore(saved)
        var copy = model.save_profile()
        copy.claimed.append("Z")
        var flags := [ok,model.claim("B"),model.claim(""),model.claim("Z"),model.claim("Z")]
        flags.append(model.restore({"schema":2,"coins":500,"claimed":[]}))
        result["solo"] = [model.save_profile(),issued,flags,other.save_profile(),saved]
    print("DEPOT ",JSON.stringify(result))
    quit()
