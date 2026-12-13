extends "res://field_session.gd"

func _initialize() -> void:
    verify.call_deferred()

func verify() -> void:
    for profile in [0, 1]:
        await load_round(profile)
        if current_scene.interactive or not current_scene.has_node("Landmarks"):
            quit(1)
            return
        if DisplayServer.get_name() != "headless":
            for i in 12:
                await physics_frame
            await RenderingServer.frame_post_draw
            var image := root.get_texture().get_image()
            var center := image.get_size() / 2
            var region := Rect2i(center - Vector2i(24,24), Vector2i(48,48))
            actor.hide()
            await RenderingServer.frame_post_draw
            var empty := root.get_texture().get_image()
            actor.show()
            if image.get_region(region).get_data() == empty.get_region(region).get_data():
                printerr("Courier obscured by field")
                quit(1)
                return
        var start: Vector2 = actor.position
        var view: Vector2 = camera.position
        for i in 12:
            move_actor(Vector2.RIGHT, 1.0 / 60)
            if i == 0 and ((camera.position == view) != (profile == 0)):
                quit(1)
                return
        var release: Vector2 = actor.position
        for i in 12:
            move_actor(Vector2.ZERO, 1.0 / 60)
        var coast := 2.4 if profile == 0 else 0.0
        if absf(actor.position.x - release.x - coast) > 0.01 or absf(actor.position.x - start.x - 19.2) > 0.01:
            quit(1)
            return
        if current_scene.get_node("Landmarks").position != Vector2.ZERO or camera.position.distance_to(actor.position) > 0.01:
            quit(1)
            return
        await process_frame
    for profile in [2, 3, 2]:
        await load_round(profile)
        if not current_scene.interactive or current_scene.has_node("Landmarks") or AudioServer.is_bus_mute(0) != (profile == 3):
            quit(1)
            return
    print("FIELD PASS")
    quit()
