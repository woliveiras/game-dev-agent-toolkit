extends SceneTree

func _initialize() -> void:
    var totals := []
    for keys in [[KEY_S, KEY_L], [KEY_L, KEY_S], [KEY_L, KEY_L]]:
        var owner = preload("res://owner.gd").new()
        for key in keys:
            owner.command(key)
            owner.command(KEY_ENTER)
        if owner.delivered != 2 or owner.charge != int(keys == [KEY_L, KEY_L]):
            owner.free()
            quit(1)
            return
        totals.append(owner.minutes)
        owner.free()
    print("TIMES ", JSON.stringify(totals))
    quit()
