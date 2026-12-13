extends SceneTree
## Apply a response profile to the real courier. All times are relative physics ticks.

var tick := -1
var courier
var readings := {"first": -1, "full": -1, "coast": 0.0, "camera": -1, "cue": -1,
    "reversed": -1, "rendered": -1}

func _initialize() -> void:
    run.call_deferred()

func after_render() -> void:
    if tick >= 0 and readings.rendered == -1 and courier.get_node("Sprite").animation == &"move":
        readings.rendered = tick

func run() -> void:
    var args := OS.get_cmdline_user_args()
    var lab := args.has("lab")
    var smooth := args.has("smooth")
    var scene := "res://playgrounds/gameplay.tscn" if lab else "res://scenes/game.tscn"
    if change_scene_to_file(scene) != OK:
        quit(1)
        return
    await scene_changed
    var field = current_scene.field if lab else current_scene
    field.interactive = false
    courier = field.get_node("Courier")
    var camera := Camera2D.new()
    camera.position = root.size * 0.5
    root.add_child(camera)
    camera.make_current()
    await RenderingServer.frame_post_draw
    RenderingServer.frame_post_draw.connect(after_render)
    var initial_camera := camera.position.x
    var origin: float = courier.position.x
    var history := []
    var velocity := 0.0
    var release := 0.0
    var dt := 1.0 / Engine.physics_ticks_per_second
    for i in 36:
        await physics_frame
        tick = i
        var target := 96.0 if i < 12 else (0.0 if i < 24 else -96.0)
        if args.has("delay") and i < 3:
            target = 0.0
        velocity = move_toward(velocity, target, 24.0 if smooth else 96.0)
        var before: float = courier.position.x
        if i == 12:
            release = before
        courier.walk(Vector2(velocity / 96.0, 0), dt)
        var actual: float = (courier.position.x - before) / dt
        history.append(courier.position.x - origin)
        var follow := i - (2 if smooth else 0)
        if follow >= 0:
            camera.position.x = initial_camera + history[follow]
            camera.force_update_scroll()
        if readings.first < 0 and actual > 0:
            readings.first = i
        if readings.full < 0 and actual >= 95.99:
            readings.full = i
        if readings.camera < 0 and camera.position.x > initial_camera:
            readings.camera = i
        if readings.cue < 0 and courier.get_node("Sprite").animation == &"move":
            readings.cue = i
        if i == 23:
            readings.coast = snappedf(courier.position.x - release, 0.001)
        if readings.reversed < 0 and actual <= -95.99:
            readings.reversed = i
    RenderingServer.frame_post_draw.disconnect(after_render)
    print("RESPONSE ", JSON.stringify(readings))
    quit()
