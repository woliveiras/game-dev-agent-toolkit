extends ColorRect

const Market = preload("market.gd")
const SEEDS := [1, 101, 2, 102]
var index := 0
var game = Market.new(SEEDS[0])
var title := Label.new()
var score := Label.new()
var offer := Button.new()
var buy := Button.new()
var wait_turn := Button.new()
var replay := Button.new()
var another := Button.new()

func _ready() -> void:
    color = Color("101c2a")
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var center := CenterContainer.new()
    add_child(center)
    center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var column := VBoxContainer.new()
    column.add_theme_constant_override("separation", 16)
    center.add_child(column)
    var goal := Label.new()
    goal.text = "Some o máximo de pontos. Receba 2 moedas por dia."
    for label in [title, goal, score]:
        label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
        label.add_theme_font_size_override("font_size", 32 if label == title else 19)
        column.add_child(label)
    score.add_theme_color_override("font_color", Color("63e3c2"))
    for button in [offer, buy, wait_turn, replay, another]:
        button.custom_minimum_size = Vector2(490, 60)
        button.add_theme_font_size_override("font_size", 20)
        column.add_child(button)
    offer.pressed.connect(choose.bind("offer"))
    buy.pressed.connect(choose.bind("buy"))
    wait_turn.pressed.connect(choose.bind("wait"))
    replay.pressed.connect(reset.bind(0))
    another.pressed.connect(reset.bind(1))
    buy.text = "Pacote especial  ·  6 moedas  →  8 pontos"
    replay.text = "Tentar novamente"
    another.text = "Novo mercado"
    refresh()

func reset(offset: int) -> void:
    index = (index + offset) % SEEDS.size()
    game = Market.new(SEEDS[index])
    refresh()

func choose(action: String) -> void:
    game.choose(action)
    refresh()

func refresh() -> void:
    var done: bool = game.day == 3
    title.text = "Mercado encerrado" if done else "Mercado   ·   Dia %d de 3" % (game.day+1)
    score.text = "%d moedas    /    %d pontos" % [game.ledger.coins, game.points]
    for button in [offer, buy, wait_turn]:
        button.visible = not done
    replay.visible = done
    another.visible = done
    if done:
        replay.grab_focus()
        return
    var value: int = game.offers[game.day]
    offer.text = "Oferta do dia  ·  2 moedas  →  %d %s" % [value, "ponto" if value == 1 else "pontos"]
    buy.disabled = game.ledger.coins < game.ledger.price
    wait_turn.text = "Encerrar sem comprar" if game.day == 2 else "Guardar para amanhã"
    if not get_viewport().gui_get_focus_owner():
        offer.grab_focus()
