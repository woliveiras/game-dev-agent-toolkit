extends SceneTree

func _initialize() -> void:
    call_deferred("_probe")

func _probe() -> void:
    var scene = load("res://playgrounds/components.tscn")
    if scene == null:
        quit(1)
        return
    var gallery = scene.instantiate()
    root.add_child(gallery)
    await process_frame
    if not gallery.apply_capture("health:quarter-charge"):
        quit(1)
        return
    var specimen = gallery.specimen
    if specimen == null or specimen.scene_file_path != "res://ui/components/health_bar.tscn":
        quit(1)
        return
    if specimen.value != 25 or specimen.max_value != 100:
        quit(1)
        return
    print("STORY_OBSERVED 25/100")
    quit()
