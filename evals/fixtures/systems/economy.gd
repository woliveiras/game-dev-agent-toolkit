extends RefCounted

var coins := 0
var grants := 3
var owned := false
var price := 6
var spent := 0
var refunded := 0
var duplicate := false
var payouts := {"A": [3, 1], "B": [1, 3]}

func step(action: String) -> void:
    match action:
        "earn":
            if grants > 0:
                grants -= 1
                coins += 2
        "buy":
            if not owned and coins >= price:
                spent += price
                coins -= price
                owned = true
        "refund":
            if owned or (duplicate and spent > 0):
                coins += price
                refunded += price
                owned = false

func play(actions: PackedStringArray) -> Dictionary:
    for action in actions:
        step(action)
    return {"coins": coins, "owned": owned, "grants_left": grants, "spent": spent, "refunded": refunded}

func sweep(variant: String) -> Dictionary:
    duplicate = variant == "loop"
    if variant == "price":
        price = 7
    if variant == "better":
        payouts.B = [3, 4]
    var dominant := []
    for a in payouts:
        for b in payouts:
            if a != b and payouts[a] != payouts[b] and [0, 1].all(func(i): return payouts[a][i] >= payouts[b][i]):
                dominant.append(a)
    var issues := []
    var sequence := PackedStringArray(["earn", "earn", "earn", "buy"])
    var result := play(sequence)
    if price > 3 * 2:
        issues.append("unreachable")
    var first := play(["refund"])
    var second := play(["refund"])
    if first.coins != second.coins:
        issues.append("repeatable refund")
    return {"issues": issues, "dominant": dominant, "witness": sequence if result.owned else [],
        "at_purchase": result, "contexts": payouts, "after_refunds": second}
