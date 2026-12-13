extends "res://observe.gd"
## Compact presentation for the same owner, routes and scoring.

var direct := "--direct" in OS.get_cmdline_user_args()
var overlay := ColorRect.new()
var modal_title := Label.new()
var resume := Button.new()
var retry := Button.new()
var prior_focus: Control
var touched: Button
var finger := -1
var planning := "--planning" in OS.get_cmdline_user_args()
var details: Label
var info: Button

func battery_icon(spend: bool) -> Texture2D:
    # The check and minus remain distinct without color.
    var mark := '<path d="M7 12H17"/>' if spend else '<path d="M6 12L10 16L18 8"/>'
    var svg := '<svg xmlns="http://www.w3.org/2000/svg" width="36" height="28" viewBox="0 0 32 24"><g fill="none" stroke="#101c2a" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="23" height="18" rx="3"/><path d="M29 9V15"/>' + mark + '</g></svg>'
    var image := Image.new()
    image.load_svg_from_string(svg)
    return ImageTexture.create_from_image(image)

func build_panel() -> void:
    super()
    for key in actions:
        var button: Button = actions[key]
        button.focus_mode = Control.FOCUS_ALL
        button.custom_minimum_size.y = 56
        var outline := StyleBoxFlat.new()
        outline.draw_center = false
        outline.border_color = Color.WHITE
        outline.set_border_width_all(3)
        outline.set_corner_radius_all(14)
        outline.set_expand_margin_all(4)
        button.add_theme_stylebox_override("focus", outline)
    for key in [KEY_S, KEY_L]:
        var route: Button = actions[key]
        route.icon = battery_icon(key == KEY_S)
        route.icon_alignment = HORIZONTAL_ALIGNMENT_LEFT
        route.vertical_icon_alignment = VERTICAL_ALIGNMENT_CENTER
        for mode in ["normal", "hover", "pressed", "disabled"]:
            route.get_theme_stylebox(mode).content_margin_left = 20
        route.add_theme_constant_override("h_separation", 3)
    if planning:
        info = Button.new()
        details = Label.new()
        info.text = "Tempos  [T]"
        info.position = Vector2(700,278)
        info.size = Vector2(150,56)
        info.add_theme_stylebox_override("normal", actions[KEY_P].get_theme_stylebox("normal"))
        info.pressed.connect(toggle_details)
        add_child(info)
        details.position = Vector2(210,160)
        details.size = Vector2(480,118)
        details.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
        details.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
        details.add_theme_font_size_override("font_size", 19)
        var plate := StyleBoxFlat.new()
        plate.bg_color = map.INK
        plate.set_corner_radius_all(16)
        details.add_theme_stylebox_override("normal", plate)
        details.text = "Rota                 1º pacote      2º pacote\nAtalho                     2 min             1 min\nCaminho longo     4 min             6 min"
        details.hide()
        add_child(details)
    overlay.name = "PauseOverlay"
    overlay.color = Color("091320eb")
    add_child(overlay)
    overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var panel := PanelContainer.new()
    overlay.add_child(panel)
    panel.position = Vector2(225, 175)
    panel.size = Vector2(450, 290)
    var surface := StyleBoxFlat.new()
    surface.bg_color = Color("20394b")
    surface.set_corner_radius_all(20)
    surface.content_margin_left = 32
    surface.content_margin_right = 32
    panel.add_theme_stylebox_override("panel", surface)
    var column := VBoxContainer.new()
    column.alignment = BoxContainer.ALIGNMENT_CENTER
    column.add_theme_constant_override("separation", 18)
    panel.add_child(column)
    modal_title.text = "Jogo pausado"
    modal_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    modal_title.add_theme_font_size_override("font_size", 32)
    column.add_child(modal_title)
    for button in [resume, retry]:
        button.custom_minimum_size.y = 58
        button.text = "Continuar  [P]" if button == resume else "Reiniciar  [R]"
        for mode in ["normal", "hover", "pressed", "focus"]:
            button.add_theme_stylebox_override(mode, actions[KEY_P].get_theme_stylebox(mode))
        button.pressed.connect(act.bind(KEY_P if button == resume else KEY_R, "button"))
        column.add_child(button)
    overlay.hide()

func toggle_details() -> void:
    if planning and info.visible and not owner_state.paused:
        details.visible = not details.visible
        info.text = "Fechar  [T]" if details.visible else "Tempos  [T]"

func refresh() -> void:
    super()
    overlay.visible = owner_state.paused
    for button in actions.values():
        button.focus_mode = Control.FOCUS_NONE if overlay.visible else Control.FOCUS_ALL
    if direct:
        actions[KEY_ENTER].hide()
        actions[KEY_ESCAPE].hide()
        if not map.finished:
            actions[KEY_P].position = Vector2(26,516)
            actions[KEY_R].position = Vector2(602,516)
        var travelling: bool = map.route != "" and map.progress < 1
        if travelling:
            actions[KEY_S].disabled = true
            actions[KEY_L].disabled = true
    var empty: bool = owner_state.charge == 0
    var short: Button = actions[KEY_S]
    var long: Button = actions[KEY_L]
    short.text = "Atalho"
    long.text = "Caminho longo"
    short.accessibility_name = "Atalho, bateria vazia" if empty else "Atalho, usa uma carga"
    long.accessibility_name = "Caminho longo, preserva a bateria"
    short.tooltip_text = short.accessibility_name + " [S]"
    long.tooltip_text = long.accessibility_name + " [L]"
    if not owner_state.paused and not owner_state.delivered and owner_state.selected == "":
        hint.text = "Entregue os dois pacotes no menor tempo"
    if planning:
        info.visible = not owner_state.paused and not map.finished and (map.route == "" or map.progress == 1)
        if not info.visible:
            details.hide()
            info.text = "Tempos  [T]"

func touch_target(point: Vector2) -> Button:
    var buttons := actions.values()
    if planning:
        buttons.append(info)
    if overlay.visible:
        buttons = [resume, retry]
    for button in buttons:
        if button.is_visible_in_tree() and not button.disabled and button.get_global_rect().has_point(point):
            return button
    return null

func _input(event: InputEvent) -> void:
    if event is InputEventScreenTouch:
        get_viewport().set_input_as_handled()
        if event.pressed and finger == -1:
            touched = touch_target(event.position)
            finger = event.index
        elif not event.pressed and finger == event.index:
            if not event.canceled and touched != null and touched == touch_target(event.position):
                touched.pressed.emit()
            touched = null
            finger = -1
        return
    if event is InputEventMouseButton and event.device == InputEvent.DEVICE_ID_EMULATION:
        get_viewport().set_input_as_handled()
        return
    if not event is InputEventKey or not event.pressed:
        return
    if event.echo:
        get_viewport().set_input_as_handled()
        return
    if event.keycode == KEY_T:
        toggle_details()
        return
    if event.keycode == KEY_ENTER and get_viewport().gui_get_focus_owner() != null:
        return
    if KEYS.has(event.keycode):
        get_viewport().set_input_as_handled()
        act(event.keycode, "keyboard")

func act(key: int, source: String) -> void:
    if owner_state.paused and key not in [KEY_P, KEY_R]:
        return
    if key == KEY_P and not owner_state.paused:
        if map.finished:
            return
        prior_focus = get_viewport().gui_get_focus_owner()
    if direct and key in [KEY_ESCAPE, KEY_ENTER]:
        return
    if key in [KEY_S, KEY_L] and actions[key].disabled:
        return
    if key in [KEY_P, KEY_R]:
        touched = null
        finger = -1
    var was_paused: bool = owner_state.paused
    super(key, source)
    if owner_state.paused:
        resume.grab_focus()
    elif was_paused:
        if key == KEY_P and prior_focus and prior_focus.visible and not prior_focus.disabled:
            prior_focus.grab_focus()
        else:
            get_viewport().gui_release_focus()
        prior_focus = null
    elif key in [KEY_S, KEY_L] and not actions[KEY_ENTER].disabled:
        if direct:
            super(KEY_ENTER, source)
        else:
            actions[KEY_ENTER].grab_focus()
