extends RefCounted

const Ledger = preload("economy.gd")
var ledger := Ledger.new()
var offers := []
var packages := [8, 8, 8]
var expired := 0
var points := 0
var day := 0
var first_unlock = null

func _init(number: int, variable := false) -> void:
    var rng := RandomNumberGenerator.new()
    rng.seed = number
    for i in 3:
        offers.append(rng.randi_range(1, 5))
    if variable:
        ledger.price = 4
        var pool := [4, 5, 6, 7, 8, 9]
        rng.seed = ("packages-v1/%d" % number).hash()
        for i in 3:
            packages[i] = pool.pop_at(rng.randi_range(0, pool.size()-1))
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
        points += packages[day]
    elif action == "offer" and ledger.coins >= 2:
        ledger.spent += 2
        ledger.coins -= 2
        points += offers[day]
    elif action != "wait":
        return
    day += 1
    if day < 3:
        open_day()
    else:
        expired = ledger.coins
        ledger.coins = 0

func snapshot() -> Dictionary:
    return {"packages": packages, "expired": expired, "price": ledger.price, "day": day, "points": points, "offers": offers, "first_unlock": first_unlock,
        "coins": ledger.coins, "spent": ledger.spent, "grants": ledger.grants, "owned": ledger.owned}

func restore(data: Dictionary) -> void:
    for key in ["day", "points", "packages", "expired", "offers", "first_unlock"]:
        set(key, data[key])
    for key in ["coins", "price", "spent", "grants", "owned"]:
        ledger.set(key, data[key])

static func study(resume: bool, variable := false) -> Array:
    var rows := []
    for number in [1, 2, 101, 102]:
        var plans := {"daily": ["offer", "offer", "offer"]}
        if variable:
            plans.early = ["wait", "buy", "offer"]
            plans.late = ["offer", "wait", "buy"]
        else:
            plans.save = ["wait", "wait", "buy"]
        for policy in plans:
            var game = new(number, variable)
            for i in 3:
                game.choose(plans[policy][i])
                if i == 0 and resume:
                    var checkpoint := var_to_bytes(game.snapshot())
                    game = new(0)
                    game.restore(bytes_to_var(checkpoint))
            var row: Dictionary = game.snapshot()
            row.merge({"seed": number, "policy": policy, "split": "tuning" if number < 100 else "holdout"})
            rows.append(row)
    return rows
