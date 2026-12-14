extends SceneTree

func _initialize():
    run.call_deferred()

func run():
    var ui = load("res://stall.gd").new()
    root.add_child(ui)
    await process_frame
    assert(ui.subtitle.text == "Faça o máximo de pontos em três dias.")
    ui.begin()
    assert(ui.subtitle.text.is_empty())
    var args = OS.get_cmdline_user_args()
    var previous = int(args[0])
    assert(ui.best == previous)
    if args[1] == "other":
        ui.reset(1)
    ui.choose("wait")
    assert(ui.subtitle.text.contains("+2"))
    ui.choose("wait")
    assert(ui.subtitle.text.contains("expiram"))
    ui.choose("offer" if args[1] == "low" else ("wait" if args[1] == "zero" else "buy"))
    var points = ui.game.points
    var improved = previous >= 0 and points > previous
    assert(ui.celebration.visible == improved)
    if improved:
        assert(not ui.replay.visible and ui.celebration.sound.stream != null)
        await ui.celebration.finished
    assert(ui.replay.visible and ui.best == max(previous, points))
    assert(ui.title.text.contains("recorde") == improved)
    assert(ui.another.visible and ui.subtitle.text.begins_with("%d pontos" % points))
    if args[1] == "zero":
        assert(points == 0 and ui.title.text == "Você perdeu")
    elif args[1] == "low":
        assert(points > 0 and points < previous and ui.title.text == "Mercado encerrado")
    var saved = ui.best
    ui.replay.pressed.emit()
    assert(ui.game.day == 0 and ui.game.ledger.coins == 2 and ui.best == saved)
    assert(ui.title.text == "Dia 1 de 3")
    print("BEST ", ui.best)
    quit()
