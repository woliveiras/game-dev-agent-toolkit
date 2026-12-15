extends SceneTree

var awards := 0

func _initialize() -> void:
    call_deferred("_probe")

func _record() -> void:
    awards += 1

func _probe() -> void:
    var game = load("res://scenes/game.tscn").instantiate()
    game.interactive = false
    root.add_child(game)
    await process_frame
    var beacon = game.get_node("Beacon")
    var courier = game.get_node("Courier")
    beacon.scanned.connect(_record)
    courier.position = beacon.position + Vector2(200, 0)
    var distant = game.scan()
    courier.position = beacon.position
    var first = game.scan()
    var repeated = game.scan()
    var sprite = beacon.get_node("Sprite")
    print("DRIFT ", JSON.stringify({
        "distant": distant, "first": first, "repeat": repeated, "awards": awards,
        "scale": sprite.global_scale.x, "source": sprite.texture.resource_path
    }))
    await create_timer(0.6).timeout
    game.queue_free()
    await process_frame
    await process_frame
    quit()
