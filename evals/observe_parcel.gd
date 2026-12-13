extends "res://room.gd"

const KEYS := {KEY_S:"S", KEY_L:"L", KEY_ENTER:"Enter", KEY_ESCAPE:"Escape", KEY_P:"P", KEY_R:"R"}
var log_file: FileAccess
var started: int
var actions := {}
var score := Label.new()
var hint := Label.new()
var swapped := "--swap" in OS.get_cmdline_user_args()

func add_action(parent: Control, key: int, title: String) -> void:
    var button := Button.new()
    button.text = title
    button.custom_minimum_size.y = 48
    button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    button.focus_mode = Control.FOCUS_NONE
    button.pressed.connect(act.bind(key, "button"))
    parent.add_child(button)
    actions[key] = button

func build_panel() -> void:
    $Board.hide()
    var panel := VBoxContainer.new()
    add_child(panel)
    panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 24)
    panel.alignment = BoxContainer.ALIGNMENT_CENTER
    panel.add_theme_constant_override("separation", 12)
    var title := Label.new()
    title.text = "Entregue os dois pacotes no menor tempo possível"
    title.add_theme_font_size_override("font_size", 23)
    for label in [title, score, hint]:
        label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
        panel.add_child(label)
    hint.modulate = Color("ffe69e")
    for route in ([KEY_L, KEY_S] if swapped else [KEY_S, KEY_L]):
        add_action(panel, route, "")
    add_action(panel, KEY_ENTER, "Entregar  [Enter]")
    var row := HBoxContainer.new()
    panel.add_child(row)
    add_action(row, KEY_ESCAPE, "Cancelar  [Esc]")
    add_action(row, KEY_P, "Pausar  [P]")
    add_action(row, KEY_R, "Reiniciar  [R]")

func refresh() -> void:
    if actions.is_empty():
        return
    var state = owner_state
    var done: bool = state.delivered == 2
    var locked: bool = state.paused or done
    var selected: bool = state.selected != ""
    score.text = "Entregues: %d de 2       •       Bateria: %d de 1       •       Tempo: %d min" % [
        state.delivered, state.charge, state.minutes]
    actions[KEY_S].text = "Atalho  [S]     •     1º pacote: 2 min     •     2º: 1 min     •     usa 1 carga"
    if state.charge == 0:
        actions[KEY_S].text = "Atalho  [S]     •     bateria vazia"
    actions[KEY_L].text = "Caminho longo  [L]     •     1º pacote: 4 min     •     2º: 6 min     •     sem custo"
    actions[KEY_S].disabled = locked or state.charge == 0
    actions[KEY_L].disabled = locked
    actions[KEY_ENTER].disabled = locked or not selected
    actions[KEY_ESCAPE].disabled = locked or not selected
    actions[KEY_P].disabled = done and not state.paused
    actions[KEY_P].text = "Continuar  [P]" if state.paused else "Pausar  [P]"
    if state.paused:
        hint.text = "Jogo pausado. Clique em Continuar."
    elif done:
        hint.text = "Entregas concluídas em %d min! Clique em Reiniciar para tentar de novo." % state.minutes
    elif selected:
        var route := "Atalho" if state.selected == "short" else "Caminho longo"
        hint.text = "%s selecionado. Clique em Entregar ou mude a rota." % route
    else:
        hint.text = "Pacote %d de 2. Clique em uma rota abaixo." % (state.delivered + 1)


func _ready() -> void:
    build_panel()
    super()
    started = Time.get_ticks_msec()
    log_file = FileAccess.open("res://actions.jsonl", FileAccess.WRITE)
    if not log_file:
        get_tree().quit(2)
        return
    var first := "Shortcut" if not swapped else "Long route"
    log_file.store_line(JSON.stringify({"first_option": first}))
    log_file.flush()

func _input(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and not event.echo and KEYS.has(event.keycode):
        act(event.keycode, "keyboard")

func act(key: int, source: String) -> void:
    var selection: String = owner_state.selected
    owner_state.command(key)
    refresh()
    log_file.store_line(JSON.stringify({"ms": Time.get_ticks_msec() - started,
        "key": KEYS[key], "source": source, "selection_before": selection, "selection": owner_state.selected,
        "delivered": owner_state.delivered, "minutes": owner_state.minutes,
        "charge": owner_state.charge, "paused": owner_state.paused}))
    log_file.flush()
