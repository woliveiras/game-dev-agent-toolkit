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
    resume.grab_focus.call_deferred()

func refresh() -> void:
    super()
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
