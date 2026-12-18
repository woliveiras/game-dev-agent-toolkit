extends SceneTree

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var view := SubViewport.new()
    view.size = Vector2i(320, 112)
    view.transparent_bg = true
    view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
    root.add_child(view)
    var parent = load("res://base.tscn")
    var study = load("res://night.tscn")
    var candidate = study.instantiate()
    var reference = parent.instantiate()
    reference.scarf = Color("#ff9933")
    reference.star = true
    var items := [parent.instantiate(),reference,candidate]
    var anchor: bool = candidate.transform == reference.transform
    for i in range(3):
        items[i].position = Vector2(56 + 104*i, 92)
        view.add_child(items[i])
    await RenderingServer.frame_post_draw
    await RenderingServer.frame_post_draw
    var image := view.get_texture().get_image()
    var old := image.get_region(Rect2i(4,4,104,104))
    var target := image.get_region(Rect2i(108,4,104,104))
    var actual := image.get_region(Rect2i(212,4,104,104))
    var changed := 0
    var drift := 0
    for x in range(104):
        for y in range(104):
            changed += int(old.get_pixel(x,y) != target.get_pixel(x,y))
            drift += int(actual.get_pixel(x,y) != target.get_pixel(x,y))
    var saved := image.save_png("res://comparison.png")
    print("OWL ",JSON.stringify({
        "name": candidate.name == &"Nilo", "transform": anchor,
        "scale": candidate.global_scale == Vector2(3,3),
        "palette": candidate.scarf.to_html(false) == "ff9933" and candidate.scarf.a == 1.0,
        "star": candidate.star, "changes":changed, "drift":drift,
        "rendered":saved == OK and old.get_used_rect().has_area()
    }))
    quit()
