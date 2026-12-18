extends Node

signal rewarded(id: String)
var coins := 0
var receipts: Array = []
var goals := 0
var visits := 0

func restore(profile: Dictionary) -> void:
    coins = int(profile.coins)
    receipts = profile.receipts.duplicate()
    goals = int(profile.goals)

func save_profile() -> Dictionary:
    return {"coins": coins, "receipts": receipts.duplicate(), "goals": goals}

func deliver(id: String) -> void:
    if receipts.has(id):
        return
    receipts.append(id)
    coins += 2
    rewarded.emit(id)

func scan(route: Array) -> int:
    visits = 0
    var best := -1
    for distance in route:
        visits += 1
        if best < 0 or distance < best:
            best = distance
    return best

func complete(done: int, required: int) -> bool:
    return done >= required

func refresh() -> void:
    $Balance.text = str(coins)
