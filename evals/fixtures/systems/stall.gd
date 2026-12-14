extends ColorRect

const Market = preload("market.gd")
const SEEDS := [1, 101, 2, 102]
const INK := Color("102032")
const GOLD := Color("ffce72")
const MINT := Color("63e3c2")
const PAPER := Color("f5f6ea")
var variable := not OS.get_cmdline_user_args().has("--classic")
var index := 0
var game = Market.new(SEEDS[0], variable)
var title := Label.new()
var subtitle := Label.new()
var score := Label.new()
var start := Button.new()
var offer := Button.new()
var buy := Button.new()
var wait_turn := Button.new()
var replay := Button.new()
var another := Button.new()
var intro := true
var attempt := 0
var log_file: FileAccess

func style(tint: Color) -> StyleBoxFlat:
    var box := StyleBoxFlat.new()
    box.bg_color = tint
    box.set_corner_radius_all(16)
    return box

func action(parent: Control, button: Button, caption: String, primary: bool) -> void:
    parent.add_child(button)
    button.text = caption
    button.custom_minimum_size = Vector2(286, 158) if button in [offer,buy] else Vector2(400,60)
    button.add_theme_font_size_override("font_size", 21)
    var base := GOLD if primary else Color("223e54")
    for mode in ["normal", "hover", "pressed", "disabled"]:
        var tint: Color = {"normal":base, "hover":base.lightened(0.13),
            "pressed":base.darkened(0.13), "disabled":Color("1b3144")}[mode]
        button.add_theme_stylebox_override(mode, style(tint))
        button.add_theme_color_override("font_" + ("" if mode == "normal" else mode+"_") + "color", INK if primary else PAPER)
    button.add_theme_color_override("font_focus_color", INK if primary else PAPER)
    var focus := style(Color.TRANSPARENT)
    focus.set_border_width_all(3)
    focus.border_color = PAPER
    focus.set_expand_margin_all(4)
    button.add_theme_stylebox_override("focus", focus)

func _ready() -> void:
    color = INK
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    if OS.get_cmdline_user_args().has("--record"):
        log_file = FileAccess.open("res://actions.jsonl", FileAccess.WRITE)
        if not log_file:
            get_tree().quit(2)
            return
    var center := CenterContainer.new()
    add_child(center)
    center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var column := VBoxContainer.new()
    column.add_theme_constant_override("separation", 18)
    center.add_child(column)
    for label in [title, subtitle, score]:
        label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
        label.add_theme_font_size_override("font_size", 34 if label == title else 20)
        column.add_child(label)
    title.add_theme_color_override("font_color", PAPER)
    score.add_theme_color_override("font_color", MINT)
    action(column, start, "Abrir mercado", true)
    var cards := HBoxContainer.new()
    cards.add_theme_constant_override("separation", 20)
    column.add_child(cards)
    action(cards, offer, "", false)
    action(cards, buy, "", false)
    for button in [offer, buy]:
        button.draw.connect(draw_offer.bind(button))
    action(column, wait_turn, "", false)
    action(column, replay, "Tentar novamente", true)
    action(column, another, "Novo mercado", false)
    start.pressed.connect(begin)
    offer.pressed.connect(choose.bind("offer"))
    buy.pressed.connect(choose.bind("buy"))
    wait_turn.pressed.connect(choose.bind("wait"))
    replay.pressed.connect(reset.bind(0))
    another.pressed.connect(reset.bind(1))
    refresh()

func draw_offer(button: Button) -> void:
    if game.day >= 3:
        return
    var special := button == buy
    var price: int = game.ledger.price if special else 2
    var value: int = game.packages[game.day] if special else game.offers[game.day]
    var tint := Color("b6cad6") if button.disabled else PAPER
    var font := ThemeDB.fallback_font
    button.draw_string(font, Vector2(0,37), "Pacote especial" if special else "Oferta do dia", HORIZONTAL_ALIGNMENT_CENTER, 286, 20, tint)
    button.draw_circle(Vector2(50,81), 13, GOLD)
    button.draw_circle(Vector2(50,81), 9, INK, false, 2)
    button.draw_string(font, Vector2(73,91), str(price), HORIZONTAL_ALIGNMENT_LEFT, -1, 28, tint)
    button.draw_string(font, Vector2(121,89), "→", HORIZONTAL_ALIGNMENT_LEFT, -1, 27, tint)
    var star := PackedVector2Array()
    for i in 10:
        star.append(Vector2(186,81)+Vector2.UP.rotated(i*TAU/10)*(16 if i%2==0 else 8))
    button.draw_colored_polygon(star,MINT)
    button.draw_string(font, Vector2(209,91), str(value), HORIZONTAL_ALIGNMENT_LEFT,-1,28,tint)
    var missing: int = price-game.ledger.coins
    button.draw_string(font, Vector2(0,135), "Faltam %d moedas" % missing if missing > 0 else "Comprar", HORIZONTAL_ALIGNMENT_CENTER,286,18,tint if button.disabled else GOLD)

func begin() -> void:
    intro = false
    refresh()

func reset(offset: int) -> void:
    index = (index + offset) % SEEDS.size()
    attempt += 1
    game = Market.new(SEEDS[index], variable)
    refresh()

func choose(command: String) -> void:
    if intro or game.day >= 3:
        return
    var day: int = game.day
    var before: int = game.ledger.coins
    game.choose(command)
    if log_file and game.day != day:
        log_file.store_line(JSON.stringify({"seed": SEEDS[index], "attempt": attempt, "variable": variable,
            "day": day+1, "daily": game.offers[day], "package": game.packages[day], "price": game.ledger.price,
            "before": before, "action": command, "spent": game.ledger.spent, "points": game.points,
            "next_balance": game.ledger.coins, "expired": game.expired}))
        log_file.flush()
    refresh()

func refresh() -> void:
    var done: bool = game.day == 3
    start.visible = intro
    offer.get_parent().visible = not intro and not done
    for button in [offer, buy, wait_turn]:
        button.visible = not intro and not done
    replay.visible = done
    another.visible = done
    if intro:
        title.text = "Mercado de três dias"
        subtitle.text = "Faça o máximo de pontos em três dias.\nReceba 2 moedas por dia e escolha até uma compra."
        score.text = "As moedas que sobrarem no final expiram."
        return
    if done:
        title.text = "Mercado encerrado"
        subtitle.text = "%d pontos" % game.points
        score.text = "%d moedas gastas   ·   %d expiradas" % [game.ledger.spent,game.expired]
        return
    title.text = "Dia %d de 3" % (game.day+1)
    subtitle.text = "Troque moedas por pontos"
    score.text = "%d moedas    /    %d pontos" % [game.ledger.coins, game.points]
    buy.disabled = game.ledger.coins < game.ledger.price
    for button in [offer, buy]:
        var cost: int = game.ledger.price if button == buy else 2
        var gain: int = game.packages[game.day] if button == buy else game.offers[game.day]
        button.accessibility_name = "%s, %d moedas por %d pontos" % ["Pacote especial" if button == buy else "Oferta do dia",cost,gain]
        button.queue_redraw()
    wait_turn.text = "Encerrar sem comprar" if game.day == 2 else "Guardar para amanhã"
