extends "res://refined_parcel.gd"

const RULES := "routes1/catalog1/charge1/map"
const DISTRICTS := [
    [1, [[4,2],[6,1],[4,3]]],
    [2, [[6,1],[4,3],[5,1],[5,3]]],
    [1, [[3,2],[6,2]]],
    [2, [[5,1],[6,2],[3,2]]],
    [1, [[3,2],[5,3],[5,2],[6,1]]],
    [2, [[6,2],[5,3],[3,2],[6,1]]],
]
var district := "--district" in OS.get_cmdline_user_args()
var rules := "district1/catalog1/map" if district else RULES
var challenge := 0
var first_seed := 0
var offset := 0
var records := {}
var next_button := Button.new()

func build_panel() -> void:
    super()
    for arg in OS.get_cmdline_user_args():
        if arg.begins_with("--seed="):
            challenge = arg.trim_prefix("--seed=").to_int()
    first_seed = challenge
    configure()
    next_button.text = "Novo desafio"
    next_button.custom_minimum_size.y = 56
    next_button.add_theme_font_size_override("font_size", 20)
    next_button.add_theme_stylebox_override("focus", ring if navigating else no_ring)
    next_button.pressed.connect(change_challenge)
    modal_title.get_parent().add_child(next_button)

func show_navigation(enabled: bool) -> void:
    super(enabled)
    if ring:
        next_button.add_theme_stylebox_override("focus", ring if enabled else no_ring)

func configure() -> void:
    var legs := [[4, 2], [6, 1]]
    if district:
        var scenario: Array = DISTRICTS[challenge % DISTRICTS.size()]
        owner_state.capacity = scenario[0]
        owner_state.charge = scenario[0]
        map.capacity = scenario[0]
        map.energy = scenario[0]
        legs = scenario[1]
    elif challenge % 2:
        legs.reverse()
    owner_state.schedule = legs
    map.schedule = legs
    map.best = records.get([rules, challenge], -1)
    new_record = false

func _ready() -> void:
    super()
    log_challenge()

func log_challenge() -> void:
    if log_file:
        log_file.store_line(JSON.stringify({"seed": challenge, "rules": rules, "charges": owner_state.capacity, "schedule": map.schedule}))
        log_file.flush()

func change_challenge() -> void:
    if not map.finished:
        return
    records[[rules, challenge]] = map.best
    if district:
        offset = (offset + 1) % DISTRICTS.size()
        challenge = first_seed + offset
    else:
        challenge = challenge ^ 1
    var previous: int = owner_state.capacity
    configure()
    log_challenge()
    act(KEY_R, "button")
    if previous != owner_state.capacity:
        var cue := Label.new()
        cue.text = "%+d" % (owner_state.capacity - previous)
        cue.position = Vector2(455, 44)
        cue.add_theme_font_size_override("font_size", 25)
        cue.add_theme_color_override("font_color", map.GOLD)
        cue.mouse_filter = Control.MOUSE_FILTER_IGNORE
        add_child(cue)
        get_tree().create_timer(1.0).timeout.connect(cue.queue_free)

func refresh() -> void:
    super()
    next_button.visible = map.finished
    if briefing and district:
        modal_title.text = "Entregue todos os pacotes\nno menor tempo"
    if map.finished:
        var card: Control = modal_title.get_parent().get_parent()
        card.size.y = 446
        card.position.y = 97
        actions[KEY_R].text = "Tentar novamente"
        actions[KEY_R].tooltip_text = "Tentar novamente [R]"
    for key in [KEY_L, KEY_S]:
        var row := int(key == KEY_S)
        var costs := PackedStringArray()
        for leg in map.schedule:
            costs.append(str(leg[row]))
        actions[key].accessibility_name += ", minutos por entrega: " + ", ".join(costs)

func touch_target(point: Vector2) -> Button:
    if map.finished and next_button.get_global_rect().has_point(point):
        return next_button
    return super(point)
