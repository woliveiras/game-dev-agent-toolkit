extends Control

signal awarded(id: String)

var sim = preload("res://sim.gd").new()

func _ready() -> void:
    sim.awarded.connect(_award)

func _award(id: String) -> void:
    refresh()
    awarded.emit(id)

func refresh() -> void:
    $Balance.text = str(int(sim.save_profile().coins))

func _on_claim_pressed() -> void:
    claim("A")

func claim(id: String) -> bool:
    return sim.claim(id)

func restore(data: Dictionary) -> bool:
    if not sim.restore(data):
        return false
    refresh()
    return true

func save_profile() -> Dictionary:
    return sim.save_profile()
