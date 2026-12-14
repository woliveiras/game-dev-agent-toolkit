extends SceneTree

func _initialize():
    run.call_deferred()

func run():
    var ui = load("res://stall.gd").new()
    root.add_child(ui)
    await process_frame
    assert(ui.start.visible and not ui.offer.visible)
    ui.start.pressed.emit()
    assert(ui.buy.disabled)
    ui.wait_turn.pressed.emit()
    assert(ui.game.ledger.coins == 4)
    if ui.variable:
        assert(not ui.buy.disabled)
        var value: int = ui.game.packages[1]
        ui.buy.pressed.emit()
        assert(ui.game.points == value and ui.game.day == 2 and ui.buy.disabled)
        assert(ui.game.ledger.coins == 2)
        ui.offer.pressed.emit()
        assert(ui.game.points == value + ui.game.offers[2])
    else:
        assert(ui.buy.disabled)
        ui.wait_turn.pressed.emit()
        assert(not ui.buy.disabled)
        ui.buy.pressed.emit()
        assert(ui.game.points == 8)
    assert(ui.replay.visible and not ui.offer.visible)
    var before = ui.game.packages.duplicate()
    ui.replay.pressed.emit()
    assert(ui.game.points == 0 and ui.game.day == 0 and ui.game.packages == before)
    ui.wait_turn.pressed.emit()
    ui.wait_turn.pressed.emit()
    ui.buy.pressed.emit()
    assert(ui.game.expired == (2 if ui.variable else 0))
    assert(ui.game.ledger.coins == 0)
    if ui.celebration.visible:
        await ui.celebration.finished
    ui.another.pressed.emit()
    assert(ui.game.day == 0 and ui.index == 1)
    var expected := 0
    for i in 3:
        expected += ui.game.offers[i]
        ui.offer.pressed.emit()
    assert(ui.game.points == expected and ui.game.ledger.coins == 0)
    print("MARKET_OK")
    quit()
