extends SceneTree
## Executed externally against the actual exported PCK. res:// is the pack.

func _initialize() -> void:
    _inspect.call_deferred()

func _inspect() -> void:
    var paths: Array[String] = []
    _walk("res://", paths)
    var missing: Array[String] = []
    for path in OS.get_cmdline_user_args():
        if not ResourceLoader.exists(path) or ResourceLoader.load(path) == null:
            missing.append(path)
    var main := str(ProjectSettings.get_setting("application/run/main_scene", ""))
    var packed := ResourceLoader.load(main) as PackedScene
    if packed == null:
        missing.append("application/run/main_scene")
    else:
        var scene := packed.instantiate()
        root.add_child(scene)
        await process_frame
        await physics_frame
        scene.queue_free()
    print("PACK ", JSON.stringify({"files": paths, "missing": missing, "main": main}))
    quit(0)

func _walk(path: String, paths: Array[String]) -> void:
    var dir := DirAccess.open(path)
    if dir == null:
        return
    dir.include_hidden = true
    for file in dir.get_files():
        paths.append(path.path_join(file))
    for folder in dir.get_directories():
        _walk(path.path_join(folder), paths)
