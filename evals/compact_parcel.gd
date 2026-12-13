extends "res://observe.gd"
## Compact presentation for the same owner, routes and scoring.

var planning := "--planning" in OS.get_cmdline_user_args()
var details: Label
var info: Button

func battery_icon(spend: bool) -> Texture2D:
    # Filled battery with a check, or an outline with a minus.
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

func toggle_details() -> void:
    if planning and info.visible and not owner_state.paused:
        details.visible = not details.visible
        info.text = "Fechar  [T]" if details.visible else "Tempos  [T]"

func refresh() -> void:
    super()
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

func _input(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and not event.echo:
        if event.keycode == KEY_T:
            toggle_details()
            return
        if event.keycode == KEY_ENTER and get_viewport().gui_get_focus_owner() != null:
            return
        if KEYS.has(event.keycode):
            get_viewport().gui_release_focus()
            get_viewport().set_input_as_handled()
    super(event)

func act(key: int, source: String) -> void:
    super(key, source)
    if key in [KEY_S, KEY_L] and not actions[KEY_ENTER].disabled:
        actions[KEY_ENTER].grab_focus()
