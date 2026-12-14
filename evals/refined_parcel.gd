extends "res://compact_parcel.gd"
## Give the goal once, then leave the map and immediate actions in view.

var celebration := preload("celebration.gd").new()
var briefing := true
var time_label := Label.new()
var best_label := Label.new()
var record_label := Label.new()
var new_record := false
var ring: StyleBox
var no_ring := StyleBoxEmpty.new()
var navigating := true

func build_panel() -> void:
    direct = true
    super()
    add_child(celebration)
    map.expanded = true
    hint.hide()
    for key in [KEY_L, KEY_S]:
        actions[key].position.y = 526
        actions[key].add_theme_color_override("font_focus_color", map.INK)
        var route: Button = actions[key]
        route.icon = null
        route.draw.connect(draw_cost.bind(route))
        var cost := Label.new()
        cost.name = "Cost"
        cost.text = "−1" if key == KEY_S else "0"
        cost.position = Vector2(72,0)
        cost.size = Vector2(44,79)
        cost.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
        cost.add_theme_font_size_override("font_size", 20)
        route.add_child(cost)
    var column := modal_title.get_parent()
    for label in [time_label, best_label, record_label]:
        label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
        label.add_theme_font_size_override("font_size", 42 if label == time_label else 20)
        label.hide()
        column.add_child(label)
    record_label.text = "Novo recorde!"
    record_label.add_theme_color_override("font_color", map.MINT)
    actions[KEY_R].hide()
    actions[KEY_R].reparent(column, false)
    for button in [resume, actions[KEY_R]]:
        button.custom_minimum_size.y = 62
        button.add_theme_font_size_override("font_size", 22)
        for mode in ["normal", "hover", "pressed"]:
            var style := StyleBoxFlat.new()
            style.set_corner_radius_all(12)
            style.bg_color = {"normal": map.GOLD, "hover": map.GOLD.lightened(0.16),
                "pressed": map.GOLD.darkened(0.14)}[mode]
            button.add_theme_stylebox_override(mode, style)
        for color in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
            button.add_theme_color_override(color, map.INK)
    ring = resume.get_theme_stylebox("focus")
    show_navigation(false)
    resume.grab_focus.call_deferred()

func show_navigation(enabled: bool) -> void:
    if navigating == enabled:
        return
    navigating = enabled
    for button in actions.values() + [resume, retry]:
        button.add_theme_stylebox_override("focus", ring if enabled else no_ring)

func _input(event: InputEvent) -> void:
    # Preserve focus ownership across pointer and navigation input.
    if event is InputEventScreenTouch and event.pressed:
        show_navigation(false)
    elif event is InputEventMouseButton and event.pressed and event.device != InputEvent.DEVICE_ID_EMULATION:
        show_navigation(false)
    elif event is InputEventKey and event.pressed and not event.echo:
        show_navigation(true)
    elif event is InputEventJoypadButton and event.pressed:
        show_navigation(true)
    elif event is InputEventJoypadMotion and event.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y] and absf(event.axis_value) > 0.5:
        show_navigation(true)
    super(event)

func draw_cost(route: Button) -> void:
    map.battery(route, Vector2(21,27), 0.8, float(owner_state.charge) / owner_state.capacity)

func refresh() -> void:
    super()
    for key in [KEY_L, KEY_S]:
        var route: Button = actions[key]
        var cost: Label = route.get_node("Cost")
        cost.add_theme_color_override("font_color", map.MUTED if route.disabled else map.INK)
        route.queue_redraw()
    var pause_button: Button = actions[KEY_P]
    pause_button.text = "❚❚"
    pause_button.accessibility_name = "Pausar"
    pause_button.tooltip_text = "Pausar [P]"
    pause_button.position = Vector2(816,21)
    pause_button.size = Vector2(58,56)
    var finished: bool = map.finished
    overlay.visible = briefing or owner_state.paused or finished
    actions[KEY_R].visible = finished
    actions[KEY_R].text = "Jogar novamente"
    actions[KEY_R].tooltip_text = "Jogar novamente [R]"
    resume.visible = not finished
    retry.visible = owner_state.paused
    time_label.visible = finished
    best_label.visible = finished
    record_label.visible = finished and new_record
    if finished:
        modal_title.text = "Entregas concluídas"
        time_label.text = "%d min" % owner_state.minutes
        best_label.text = "Melhor tempo: %d min" % map.best
    else:
        modal_title.text = "Entregue os dois pacotes\nno menor tempo" if briefing else "Jogo pausado"
    modal_title.add_theme_font_size_override("font_size", 26 if briefing else 32)
    resume.text = "Iniciar partida" if briefing else "Continuar  [P]"
    var panel: PanelContainer = modal_title.get_parent().get_parent()
    panel.size = Vector2(450, 364 if finished else 290)
    panel.position = Vector2(225, 320 - panel.size.y / 2)
    if briefing:
        for button in actions.values():
            button.focus_mode = Control.FOCUS_NONE

func act(key: int, source: String) -> void:
    if briefing:
        if key == KEY_P and source == "button":
            briefing = false
            finger = -1
            touched = null
            refresh()
            actions[KEY_L if swapped else KEY_S].grab_focus()
        return
    if key == KEY_R and not owner_state.paused and not map.finished:
        return
    super(key, source)
    if key == KEY_R:
        celebration.cancel()
        actions[KEY_L if swapped else KEY_S].grab_focus()

func advance(delta: float) -> void:
    var completed: bool = map.finished
    super(delta)
    if completed or not map.finished:
        return
    var minutes: int = owner_state.minutes
    new_record = map.best >= 0 and minutes < map.best
    map.best = minutes if map.best < 0 else mini(minutes, map.best)
    refresh()
    if new_record:
        celebration.play_record(true)
    actions[KEY_R].grab_focus()

func touch_target(point: Vector2) -> Button:
    if map.finished:
        var replay: Button = actions[KEY_R]
        return replay if replay.get_global_rect().has_point(point) else null
    return super(point)
