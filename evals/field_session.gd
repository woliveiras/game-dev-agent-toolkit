extends SceneTree
## The demo owns the character, scan, animation and sound. Only A/B replace motion.

const STEP := 192
var mode := 0
var actor
var camera: Camera2D
var velocity := Vector2.ZERO
var history: Array[Vector2] = []
var busy := false
var last := -1

func _initialize() -> void:
    load_round.call_deferred(0)

func load_round(n: int) -> void:
    busy = true
    mode = n
    change_scene_to_file("res://scenes/game.tscn")
    await scene_changed
    var field := current_scene
    root.title = "Field survey · " + ["A", "B", "C", "D"][n]
    AudioServer.set_bus_mute(0, n == 3)
    actor = field.get_node("Courier")
    velocity = Vector2.ZERO
    history.clear()
    if n < 2:
        field.interactive = false
        for child in ["Beacon", "Hud", "Title", "Instructions"]:
            field.get_node(child).hide()
        actor.position = Vector2.ZERO
        camera = Camera2D.new()
        field.add_child(camera)
        camera.make_current()
        var terrain := Node2D.new()
        terrain.name = "Landmarks"
        field.add_child(terrain)
        field.move_child(terrain, 0)
        terrain.draw.connect(draw_field.bind(terrain))
        var ui := CanvasLayer.new()
        field.add_child(ui)
        var hint := Label.new()
        hint.text = "%s     ·     WASD / Arrows     ·     1–4   Switch     ·     R   Reset" % root.title
        hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
        hint.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
        var bar := StyleBoxFlat.new()
        bar.bg_color = Color("1c3236")
        hint.add_theme_stylebox_override("normal", bar)
        ui.add_child(hint)
        hint.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
        hint.offset_bottom = 48
    busy = false

func draw_field(canvas: Node2D) -> void:
    # Each post stays at a fixed world coordinate, two seconds apart at full speed.
    var size := root.get_visible_rect().size
    var bounds := Rect2(camera.position - size / 2, size).grow(STEP)
    canvas.draw_rect(bounds, Color("112023"))
    var first := (bounds.position / STEP).floor()
    var end := (bounds.end / STEP).ceil()
    for x in range(int(first.x), int(end.x)):
        for y in range(int(first.y), int(end.y)):
            var p := Vector2(x, y) * STEP + Vector2.ONE * (STEP / 2.0)
            for i in range(0, STEP, 24):
                canvas.draw_rect(Rect2(p + Vector2(i,0), Vector2(4,2)), Color("355257"))
                canvas.draw_rect(Rect2(p + Vector2(0,i), Vector2(2,4)), Color("355257"))
            var color := Color("ffbd67") if x == 0 else Color("98e2b9")
            if y == 0:
                canvas.draw_rect(Rect2(p - Vector2(8,8),Vector2(16,16)),color,false,3)
            else:
                canvas.draw_circle(p, 8, color, false, 3, true)
            canvas.draw_string(ThemeDB.fallback_font,p + Vector2(13,-9),"%d / %d" % [x,y],
                HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color("bad1c9"))

func move_actor(direction: Vector2, delta: float) -> void:
    velocity = velocity.move_toward(direction * 96.0, 24.0 if mode == 0 else 96.0)
    actor.walk(velocity / 96.0, delta)
    history.append(actor.position)
    if history.size() > (2 if mode == 0 else 0):
        camera.position = history.pop_front()
        camera.force_update_scroll()
        current_scene.get_node("Landmarks").queue_redraw()

func _physics_process(delta: float) -> bool:
    if busy or current_scene == null:
        return false
    var action := -1
    for i in 4:
        if Input.is_key_pressed(KEY_1 + i):
            action = i
    if Input.is_key_pressed(KEY_R):
        action = mode
    if action >= 0 and last != action:
        busy = true
        load_round.call_deferred(action)
    last = action
    if not busy and mode < 2:
        move_actor(current_scene.movement_input(), delta)
    return false
