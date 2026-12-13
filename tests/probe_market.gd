extends SceneTree

func _initialize():
    run.call_deferred()

func run():
    var ui = load("res://stall.gd").new()
    root.add_child(ui)
    await process_frame
    assert(ui.buy.disabled)
    ui.wait_turn.pressed.emit()
    assert(ui.buy.disabled and ui.game.ledger.coins == 4)
    ui.wait_turn.pressed.emit()
    assert(not ui.buy.disabled)
    ui.buy.pressed.emit()
    assert(ui.game.points == 8 and ui.replay.visible and not ui.offer.visible)
    ui.replay.pressed.emit()
    assert(ui.game.points == 0 and ui.game.day == 0)
    var expected := 0
    for i in 3:
        expected += ui.game.offers[i]
        ui.offer.pressed.emit()
    assert(ui.game.points == expected and ui.game.ledger.coins == 0)
    print("MARKET_OK")
    quit()
