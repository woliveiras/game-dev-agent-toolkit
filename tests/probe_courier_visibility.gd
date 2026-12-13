extends SceneTree

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    change_scene_to_file("res://scenes/game.tscn")
    await scene_changed
    var courier := current_scene.get_node("Courier")
    current_scene.interactive = false
    for direction in [Vector2.ZERO, Vector2.RIGHT, Vector2.ZERO]:
        for i in 36:
            courier.walk(direction, 1.0 / 60)
            await physics_frame
            if courier.get_node("Sprite").modulate.a < 0.69:
                printerr("Invisible courier during ", direction, " at tick ", i)
                quit(1)
                return
    quit()
