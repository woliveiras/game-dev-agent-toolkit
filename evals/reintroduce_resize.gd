extends "res://tests/run.gd"

func _initialize() -> void:
    node_added.connect(_observe_field)
    super()

func _observe_field(node: Node) -> void:
    if node.scene_file_path == "res://scenes/game.tscn":
        node.ready.connect(func():
            node.resized.connect(func():
                var beacon = node.get_node("Beacon")
                if beacon.used:
                    print("RESIZE_RESET_REINTRODUCED")
                    beacon.used = false
                    var hud = node.get_node("Hud")
                    hud.integrity = 75
                    hud.message = "Locate the beacon"
            )
        , CONNECT_ONE_SHOT)
