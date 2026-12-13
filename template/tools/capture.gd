extends SceneTree
## Capture the real scene after its fixture is applied and layout has settled.

func _initialize() -> void:
    _capture.call_deferred()

func _capture() -> void:
    var options := {}
    for arg in OS.get_cmdline_user_args():
        var pair := arg.trim_prefix("--").split("=", true, 1)
        if pair.size() == 2:
            options[pair[0]] = pair[1]
    if DisplayServer.get_name() == "headless":
        printerr("Capture requires a graphical display.")
        quit(2)
        return
    seed(42)
    if change_scene_to_file(options.scene) != OK:
        quit(1)
        return
    await scene_changed
    await process_frame
    if not current_scene.has_method("apply_capture") or not current_scene.apply_capture(options["capture-fixture"]):
        printerr("Unknown or unsupported capture fixture: ", options["capture-fixture"])
        quit(1)
        return
    # Ignore window events after the fixture sets focus and hover in this capture process.
    DisplayServer.window_set_input_event_callback(Callable())
    # Freeze input, simulation and presentation clocks at the chosen state.
    paused = true
    for i in range(3):
        await RenderingServer.frame_post_draw
    var count := int(options.get("frames", "1"))
    var image: Image
    for index in count:
        if index > 0:
            await RenderingServer.frame_post_draw
        image = root.get_texture().get_image()
        var path: String = options.output
        if options.has("frames"):
            path = path.path_join("frame-%04d.png" % (index + 1))
        if image == null or image.is_empty() or image.is_invisible() or image.save_png(path) != OK:
            printerr("The viewport did not produce a readable image.")
            quit(1)
            return
        if index == 0 and count > 1:
            if current_scene.has_method("start_sequence"):
                current_scene.start_sequence()
            paused = false
    var info := {
        "width": image.get_width(), "height": image.get_height(),
        "renderer": RenderingServer.get_current_rendering_method(),
        "driver": DisplayServer.get_name(),
        "adapter": RenderingServer.get_video_adapter_name(),
        "engine": Engine.get_version_info().string,
        "platform": OS.get_name()
    }
    print("CAPTURE ", JSON.stringify(info))
    quit(0)
