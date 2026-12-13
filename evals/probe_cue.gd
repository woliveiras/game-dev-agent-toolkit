extends SceneTree

var awards := 0

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    AudioServer.set_bus_mute(0, true)
    var touch := OS.get_cmdline_user_args().has("touch")
    if change_scene_to_file("res://scenes/game.tscn") != OK:
        quit(1)
        return
    await scene_changed
    var field := current_scene
    var courier = field.get_node("Courier")
    var sprite: AnimatedSprite2D = courier.get_node("Sprite")
    var beacon = field.get_node("Beacon")
    var cue: AudioStreamPlayer = beacon.get_node("Chime")
    var action: Button = field.get_node("Hud/Action")
    var label: Label = field.get_node("Hud/Message")
    beacon.scanned.connect(func(): awards += 1)
    field.interactive = false
    courier.walk(Vector2.RIGHT, 1.0 / 60)
    await RenderingServer.frame_post_draw
    var moving := sprite.animation == &"move" and sprite.is_playing()
    var identity: bool = courier.scale == Vector2(3,3) and sprite.centered and sprite.offset == Vector2.ZERO
    for clip in [&"idle", &"move"]:
        for index in 2:
            var frame: AtlasTexture = sprite.sprite_frames.get_frame_texture(clip, index)
            identity = identity and frame.atlas.resource_path == "res://assets/sprites/courier.png" and frame.get_size() == Vector2(16,16)
    identity = identity and beacon.get_node("Sprite").texture.resource_path == "res://assets/sprites/beacon.png"
    identity = identity and cue.stream.resource_path == "res://assets/audio/chime.wav"
    courier.walk(Vector2.ZERO, 0)
    courier.position = beacon.position
    field.interactive = true
    await RenderingServer.frame_post_draw
    var idle := sprite.animation == &"idle"
    for down in [true,false]:
        var event: InputEvent
        if touch:
            event = InputEventScreenTouch.new()
            event.position = action.get_global_rect().get_center()
        else:
            event = InputEventKey.new()
            event.keycode = KEY_ENTER
        event.pressed = down
        Input.parse_input_event(event)
        Input.flush_buffered_events()
        await process_frame
    await RenderingServer.frame_post_draw
    var visible := label.is_visible_in_tree() and label.text == "Signal recorded"
    print("CUE ", JSON.stringify({"identity":identity, "move":moving, "idle":idle,
        "once":awards == 1 and beacon.used, "scheduled":cue.playing,
        "muted":AudioServer.is_bus_mute(0), "equivalent":visible}))
    cue.stop()
    await create_timer(0.35).timeout
    quit()
