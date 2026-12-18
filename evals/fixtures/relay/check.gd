extends SceneTree

func _initialize() -> void:
    run.call_deferred()

func state(scene: Node) -> Array:
    return [scene.leg,scene.elapsed,scene.flare,scene.get_node("Status").text,
            scene.get_node("Walk").disabled,scene.get_node("Signal").disabled,
            scene.get_node("Retry").disabled]

func press(scene: Node, action: String) -> void:
    var button = scene.get_node(action)
    if not button.disabled:
        button.pressed.emit()

func run() -> void:
    var scene = load("res://relay.tscn").instantiate()
    root.add_child(scene)
    var rows := []
    for mission in ["harbor","ridge","beacon","harbor","ridge"]:
        for wind in ["east","west"]:
            for path in ["SW","WS","WW"]:
                scene.start(mission,wind)
                var row := [mission,wind,path,state(scene)]
                for step in path:
                    press(scene,"Signal" if step == "S" else "Walk")
                    row.append(state(scene))
                press(scene,"Walk")
                row.append(state(scene))
                press(scene,"Retry")
                row.append(state(scene))
                var best := "SW" if scene.costs[0][0]-scene.costs[0][1] > scene.costs[1][0]-scene.costs[1][1] else "WS"
                for step in best:
                    press(scene,"Signal" if step == "S" else "Walk")
                row.append(state(scene))
                rows.append(row)
    print("RELAY ",JSON.stringify(rows))
    quit()
