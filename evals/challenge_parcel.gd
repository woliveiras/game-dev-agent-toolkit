extends "res://refined_parcel.gd"

const RULES := "routes1/catalog1/charge1/map"
var challenge := 0
var records := {}
var next_button := Button.new()

func build_panel() -> void:
    super()
    for arg in OS.get_cmdline_user_args():
        if arg.begins_with("--seed="):
            challenge = arg.trim_prefix("--seed=").to_int()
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
    if challenge % 2:
        legs.reverse()
    owner_state.schedule = legs
    map.schedule = legs
    map.best = records.get([RULES, challenge], -1)
    new_record = false

func _ready() -> void:
    super()
    log_challenge()

func log_challenge() -> void:
    if log_file:
        log_file.store_line(JSON.stringify({"seed": challenge, "rules": RULES, "schedule": map.schedule}))
        log_file.flush()

func change_challenge() -> void:
    if not map.finished:
        return
    records[[RULES, challenge]] = map.best
    challenge = challenge ^ 1
    configure()
    log_challenge()
    act(KEY_R, "button")

func refresh() -> void:
    super()
    next_button.visible = map.finished
    if map.finished:
        var card: Control = modal_title.get_parent().get_parent()
        card.size.y = 446
        card.position.y = 97
        actions[KEY_R].text = "Tentar novamente"
        actions[KEY_R].tooltip_text = "Tentar novamente [R]"
    for key in [KEY_L, KEY_S]:
        var row := int(key == KEY_S)
        actions[key].accessibility_name += ", trechos por entrega: %d e %d" % [map.schedule[0][row], map.schedule[1][row]]

func touch_target(point: Vector2) -> Button:
    if map.finished and next_button.get_global_rect().has_point(point):
        return next_button
    return super(point)
