extends "res://compact_parcel.gd"
## Give the goal once, then leave the map and immediate actions in view.

var briefing := true

func build_panel() -> void:
    direct = true
    super()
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
    resume.grab_focus.call_deferred()

func draw_cost(route: Button) -> void:
    map.battery(route, Vector2(21,27), 0.8, float(owner_state.charge))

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
    actions[KEY_R].visible = map.finished
    actions[KEY_R].position = Vector2(314,532)
    overlay.visible = briefing or owner_state.paused
    retry.visible = not briefing
    modal_title.text = "Entregue os dois pacotes\nno menor tempo" if briefing else "Jogo pausado"
    modal_title.add_theme_font_size_override("font_size", 26 if briefing else 32)
    resume.text = "Iniciar partida" if briefing else "Continuar  [P]"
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

func advance(delta: float) -> void:
    var completed: bool = map.finished
    super(delta)
    if completed or not map.finished:
        return
    var minutes: int = owner_state.minutes
    if last_result >= 0:
        var difference := minutes - last_result
        if difference == 0:
            map.comparison = "Mesmo tempo da partida anterior"
        else:
            var direction := "menos" if difference < 0 else "mais"
            map.comparison = "%d min a %s que na partida anterior" % [absi(difference), direction]
    last_result = minutes
    map.best = minutes if map.best < 0 else mini(minutes, map.best)
    actions[KEY_R].grab_focus()
    map.queue_redraw()
