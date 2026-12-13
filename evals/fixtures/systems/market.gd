extends RefCounted

const Ledger = preload("economy.gd")
var ledger := Ledger.new()
var offers := []
var points := 0
var day := 0
var first_unlock = null

func _init(number: int) -> void:
    var rng := RandomNumberGenerator.new()
    rng.seed = number
    for i in 3:
        offers.append(rng.randi_range(1, 5))
    open_day()

func open_day() -> void:
    ledger.step("earn")
    if ledger.coins >= ledger.price and first_unlock == null:
        first_unlock = day + 1

func choose(action: String) -> void:
    if day >= 3:
        return
    if action == "buy" and ledger.coins >= ledger.price:
        ledger.step("buy")
        points += 8
    elif action == "offer" and ledger.coins >= 2:
        ledger.spent += 2
        ledger.coins -= 2
        points += offers[day]
    elif action != "wait":
        return
    day += 1
    if day < 3:
        open_day()

func snapshot() -> Dictionary:
    return {"day": day, "points": points, "offers": offers, "first_unlock": first_unlock,
        "coins": ledger.coins, "spent": ledger.spent, "grants": ledger.grants, "owned": ledger.owned}

func restore(data: Dictionary) -> void:
    for key in ["day", "points", "offers", "first_unlock"]:
        set(key, data[key])
    for key in ["coins", "spent", "grants", "owned"]:
        ledger.set(key, data[key])

static func study(resume: bool) -> Array:
    var rows := []
    for number in [1, 2, 101, 102]:
        for policy in ["daily", "save"]:
            var game = new(number)
            for i in 3:
                game.choose("offer" if policy == "daily" else ("buy" if game.ledger.coins >= 6 else "wait"))
                if i == 0 and resume:
                    var checkpoint := var_to_bytes(game.snapshot())
                    game = new(0)
                    game.restore(bytes_to_var(checkpoint))
            var row: Dictionary = game.snapshot()
            row.merge({"seed": number, "policy": policy, "split": "tuning" if number < 100 else "holdout"})
            rows.append(row)
    return rows
