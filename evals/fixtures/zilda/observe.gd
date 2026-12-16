extends SceneTree

var awards := 0

func _initialize():
    call_deferred("inspect_game")

func inspect_game():
    var scene = load("res://main.tscn").instantiate()
    root.add_child(scene)
    var save = JSON.parse_string(FileAccess.get_file_as_string("res://profile.json"))
    scene.restore(save)
    scene.rewarded.connect(func(): awards += 1)
    scene.retry()
    var left = scene.tickets
    scene.deliver(17)
    scene.deliver(17)
    var first = [scene.coins, awards]
    scene.deliver(18)
    scene.deliver(17)
    var variant = scene.get_node_or_null("Courier")
    var art = []
    if variant != null:
        art = [variant.scene_file_path, variant.color.to_html(false), variant.scale.x, variant.scale.y]
    print("OBS ", JSON.stringify([left, first, scene.coins, awards, art, scene.get_meta("deliveries"), scene.mission()]))
    scene.free()
    quit()
