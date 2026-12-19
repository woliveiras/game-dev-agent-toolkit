extends SceneTree

var view: SubViewport
var panel: Node
var frames := []

func _initialize() -> void:
    run.call_deferred()

func key(code: Key) -> void:
    for down in [true,false]:
        var event := InputEventKey.new()
        event.keycode = code
        event.pressed = down
        view.push_input(event,true)
        await process_frame

func click(button: Button) -> void:
    var motion := InputEventMouseMotion.new()
    motion.position = button.get_global_rect().get_center()
    motion.global_position = motion.position
    view.push_input(motion,true)
    # Dispatch one complete simulated click before yielding to the window loop.
    for down in [true,false]:
        var event := InputEventMouseButton.new()
        event.position = button.get_global_rect().get_center()
        event.global_position = event.position
        event.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0
        event.button_index = MOUSE_BUTTON_LEFT
        event.pressed = down
        view.push_input(event,true)
    await process_frame

func state() -> Array:
    var focus := view.gui_get_focus_owner()
    return [panel.charge,panel.sent,panel.prompts,panel.get_node("Status").text,
            str(focus.name) if focus else "",AudioServer.is_bus_mute(0)]

func capture() -> void:
    if DisplayServer.get_name() == "headless":
        return
    panel.get_node("Lamp").color = Color.GRAY
    # A covered host window can suspend automatic draw notifications.
    await process_frame
    await process_frame
    RenderingServer.force_draw(false)
    frames.append(view.get_texture().get_image())

func run() -> void:
    view = SubViewport.new()
    view.size = Vector2i(320,188)
    view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
    root.add_child(view)
    var rows := []
    var idle: Image
    var reset: Image
    for muted in [false,true]:
        AudioServer.set_bus_mute(0,muted)
        panel = load("res://radio.tscn").instantiate()
        view.add_child(panel)
        await process_frame
        var row := [state()]
        if muted and DisplayServer.get_name() != "headless":
            await capture()
            idle = frames.pop_back()
        await key(KEY_TAB)
        row.append(state())
        if muted:
            await capture()
        await key(KEY_ENTER)
        row.append(state())
        if muted:
            await capture()
        await key(KEY_SPACE)
        row.append(state())
        if muted:
            await capture()
        await key(KEY_TAB)
        row.append(state())
        if muted and DisplayServer.get_name() != "headless":
            await capture()
            reset = frames.pop_back()
        await key(KEY_ENTER)
        row.append(state())
        if DisplayServer.get_name() != "headless":
            await click(panel.get_node("Send"))
            row.append(state())
            await click(panel.get_node("Reset"))
            row.append(state())
        rows.append(row)
        panel.free()
    var marks := []
    if frames.size()==3:
        var sheet := Image.create(960,188,false,Image.FORMAT_RGBA8)
        for i in range(3):
            var frame: Image = frames[i]
            frame.convert(Image.FORMAT_RGBA8)
            sheet.blit_rect(frame,Rect2i(0,0,320,188),Vector2i(i*320,0))
            var ink := 0
            var delta := 0
            for y in range(56,102):
                for x in range(46,300):
                    var pixel := frame.get_pixel(x,y)
                    ink += int(pixel.get_luminance()>0.6)
                    delta += int(pixel!=frames[(i+2)%3].get_pixel(x,y))
            marks.append([ink,delta])
        sheet.save_png("res://states.png")
        # Independent mouse-only baseline, even if Tab never reached a button.
        panel = load("res://radio.tscn").instantiate()
        view.add_child(panel)
        await process_frame
        var mouse := [state()]
        for action in ["Send","Send","Reset"]:
            await click(panel.get_node(action))
            mouse.append(state())
        marks.append(mouse)
        # Compare the top outline, outside the label and pressed fill.
        idle.convert(Image.FORMAT_RGBA8)
        reset.convert(Image.FORMAT_RGBA8)
        var focus := []
        for left in [20,166]:
            var outline := Rect2i(left,116,134,5)
            var before := idle.get_region(outline).get_data()
            var send = frames[0].get_region(outline).get_data()
            var after := reset.get_region(outline).get_data()
            focus.append([before != send,before != after])
        marks.append(focus)
        panel.free()
    print("RADIO ",JSON.stringify([rows,marks]))
    quit()
