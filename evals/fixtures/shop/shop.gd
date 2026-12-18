extends VBoxContainer

signal purchased
const PRICE := 4
var profile: Dictionary = {}

func restore(data: Dictionary) -> bool:
    if data.schema != 2:
        return false
    profile = data.duplicate(true)
    refresh()
    return true

func save_profile() -> Dictionary:
    return profile.duplicate(true)

func buy() -> void:
    if profile.lantern or profile.coins < PRICE:
        return
    profile.coins -= PRICE
    profile.lantern = true
    purchased.emit()
    refresh()

func refresh() -> void:
    $Wallet.text = str(int(profile.coins))
    $Buy.disabled = profile.lantern or profile.coins < PRICE
    $Buy.text = "Owned" if profile.lantern else ("Need coins" if profile.coins < PRICE else "Buy lantern")
