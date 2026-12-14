extends "res://room.gd"

const KEYS := {KEY_S:"S", KEY_L:"L", KEY_ENTER:"Enter", KEY_ESCAPE:"Escape", KEY_P:"P", KEY_R:"R"}
var log_file: FileAccess
var started: int
var actions := {}
var map := preload("res://parcel_map.gd").new()
var hint := Label.new()
var swapped := "--swap" in OS.get_cmdline_user_args()
var departure := 0
var initial_charge := 1
var last_result := -1
var receipt := ""

func add_action(key: int, title: String, bounds: Rect2, accent: Color) -> void:
    var button := Button.new()
    button.text = title
    button.position = bounds.position
    button.size = bounds.size
    button.focus_mode = Control.FOCUS_NONE
    button.add_theme_font_size_override("font_size", 18 if key in [KEY_S, KEY_L, KEY_ENTER] else 16)
    for mode in ["normal","hover","pressed","disabled"]:
        var style := StyleBoxFlat.new()
        style.set_corner_radius_all(12)
        style.bg_color = {"normal":accent, "hover":accent.lightened(0.18),
            "pressed":accent.darkened(0.15), "disabled":Color("1b2b3c")}[mode]
        button.add_theme_stylebox_override(mode, style)
        var font_color := map.INK if accent.get_luminance() > 0.4 else map.PAPER
        button.add_theme_color_override("font_" + ("" if mode == "normal" else mode + "_") + "color",
            Color("92a6ba") if mode == "disabled" else font_color)
    button.pressed.connect(act.bind(key, "button"))
    add_child(button)
    actions[key] = button

func build_panel() -> void:
    $Board.hide()
    map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    map.mouse_filter = Control.MOUSE_FILTER_IGNORE
    add_child(map)
    hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    hint.position = Vector2(26,360)
    hint.size = Vector2(848,34)
    hint.add_theme_font_size_override("font_size",20)
    add_child(hint)
    var x := 26
    for key in ([KEY_L, KEY_S] if swapped else [KEY_S, KEY_L]):
        add_action(key, "", Rect2(x,407,416,79), map.GOLD if key == KEY_S else map.MINT)
        x += 432
    add_action(KEY_ENTER,"Entregar  [Enter]", Rect2(26,500,848,54), map.PAPER)
    add_action(KEY_ESCAPE,"Cancelar  [Esc]", Rect2(26,568,272,48), Color("30465c"))
    add_action(KEY_P,"Pausar  [P]", Rect2(314,568,272,48), Color("30465c"))
    add_action(KEY_R,"Reiniciar  [R]", Rect2(602,568,272,48), Color("30465c"))

func refresh() -> void:
    var state = owner_state
    var done: bool = state.delivered == state.total()
    var locked: bool = state.paused or done
    var selected: bool = state.selected != ""
    map.chosen = state.selected
    var first: bool = state.delivered == 0
    actions[KEY_S].text = "Atalho  [S]   •   usa 1 carga\n" + ("1º pacote: 2 min   /   2º: 1 min" if first else "1 min")
    if state.charge == 0:
        actions[KEY_S].text = "Atalho  [S]\nBateria vazia"
    actions[KEY_L].text = "Caminho longo  [L]   •   poupa bateria\n" + ("1º pacote: 4 min   /   2º: 6 min" if first else "6 min")
    actions[KEY_S].disabled = locked or state.charge == 0
    actions[KEY_L].disabled = locked
    actions[KEY_ENTER].disabled = locked or not selected
    actions[KEY_ESCAPE].disabled = locked or not selected
    actions[KEY_P].disabled = map.finished and not state.paused
    actions[KEY_P].text = "Continuar  [P]" if state.paused else "Pausar  [P]"
    actions[KEY_R].text = "Jogar de novo  [R]" if done else "Reiniciar  [R]"
    for key in [KEY_S, KEY_L, KEY_ENTER, KEY_ESCAPE, KEY_P]:
        actions[key].visible = not map.finished
    if not map.expanded:
        actions[KEY_R].position = Vector2(314,436) if map.finished else Vector2(602,568)
    if map.finished and state.paused:
        actions[KEY_P].show()
    if state.paused:
        hint.text = "Pausado   •   Clique em Continuar"
    elif selected:
        hint.text = ("Atalho" if state.selected == "short" else "Caminho longo") + " selecionado   •   Clique em Entregar"
    elif map.finished:
        hint.text = "Tempo final: %d min   •   Quanto menor, melhor" % state.minutes
    elif map.route != "" and map.progress < 1:
        hint.text = "Em trânsito   •   " + receipt.replace("Bateria esgotada", "Usando 1 carga da bateria")
    elif not first:
        hint.text = "1º pacote entregue   •   " + receipt + "   •   Escolha a próxima rota"
    else:
        hint.text = "Entregue 2 pacotes no menor tempo. Escolha uma rota."
    map.queue_redraw()

func advance(delta: float) -> void:
    if owner_state.paused or map.route == "" or map.progress >= 1:
        return
    var duration: float = 0.95 + 0.18 * (owner_state.minutes - departure)
    map.progress = minf(1, map.progress + delta / duration)
    map.clock = lerpf(departure, owner_state.minutes, map.progress)
    map.energy = lerpf(initial_charge, owner_state.charge, minf(map.progress * 1.6, 1))
    if map.progress >= 1:
        map.count = owner_state.delivered
        map.finished = map.count == owner_state.total()
        refresh()
    map.queue_redraw()

func _process(delta: float) -> void:
    advance(delta)

func track(key: int, selection: String, before: Array) -> void:
    if key == KEY_R:
        map.route = ""
        map.progress = 0
        map.count = 0
        map.energy = owner_state.capacity
        map.clock = 0
        map.finished = false
        map.comparison = ""
    elif owner_state.delivered > before[0]:
        departure = before[2]
        initial_charge = before[1]
        map.route = selection
        map.progress = 0
        map.clock = departure
        map.energy = initial_charge
        map.count = before[0]
        receipt = "+%d min   •   " % (owner_state.minutes - departure)
        receipt += "Bateria esgotada" if owner_state.charge < initial_charge else "Sem gasto de bateria"
        if owner_state.delivered == owner_state.total() and not map.expanded:
            if last_result >= 0:
                var difference: int = owner_state.minutes - last_result
                var change := "Empate"
                if difference < 0:
                    change = "Melhor! %d min a menos" % absi(difference)
                elif difference > 0:
                    change = "Pior: %d min a mais" % difference
                map.comparison = "Anterior: %d min    •    %s" % [last_result, change]
            last_result = owner_state.minutes
    elif owner_state.selected != "" and selection == "":
        # A quick next selection can skip the presentation, never the committed delivery.
        advance(4.0)
        map.route = ""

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
    var before: Array = owner_state.snapshot()
    owner_state.command(key)
    track(key, selection, before)
    refresh()
    log_file.store_line(JSON.stringify({"ms": Time.get_ticks_msec() - started,
        "key": KEYS[key], "source": source, "selection_before": selection, "selection": owner_state.selected,
        "delivered": owner_state.delivered, "minutes": owner_state.minutes,
        "charge": owner_state.charge, "paused": owner_state.paused}))
    log_file.flush()
