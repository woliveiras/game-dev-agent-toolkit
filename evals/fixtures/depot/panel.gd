extends Control

signal awarded(id: String)

var profile := {"schema":1,"coins":0,"claimed":[]}

func _on_claim_pressed() -> void:
    claim("A")

func claim(id: String) -> bool:
    if id.is_empty() or id in profile.claimed:
        return false
    profile.claimed.append(id)
    profile.coins += 3
    $Balance.text = str(int(profile.coins))
    awarded.emit(id)
    return true

func restore(data: Dictionary) -> bool:
    if data.get("schema") != 1:
        return false
    profile = data.duplicate(true)
    $Balance.text = str(int(profile.coins))
    return true

func save_profile() -> Dictionary:
    return profile.duplicate(true)
