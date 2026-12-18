extends SceneTree

var purchases := 0

func _initialize() -> void:
    run.call_deferred()

func watch(shop: Node) -> void:
    root.add_child(shop)
    shop.purchased.connect(func(): purchases += 1)

func inspect_shop(shop: Node) -> Array:
    var button: Button = shop.get_node("Buy")
    return [shop.save_profile(), purchases, shop.get_node("Wallet").text, button.disabled, button.text]

func run() -> void:
    var reader = load("res://reader.gd").new()
    var live = JSON.parse_string(FileAccess.get_file_as_string("res://live.json"))
    var backup = JSON.parse_string(FileAccess.get_file_as_string("res://recovery.json"))
    var scene = load("res://shop.tscn")
    var rows := []
    for balance in [0, 3, 4, 9]:
        purchases = 0
        var item = scene.instantiate()
        watch(item)
        var data = live.duplicate(true)
        data.coins = balance
        var loaded = item.restore(data)
        var initial = inspect_shop(item)
        var button = item.get_node("Buy")
        if not button.disabled:
            button.grab_focus()
            await process_frame
            for down in [true, false]:
                var key := InputEventKey.new()
                key.keycode = KEY_ENTER
                key.pressed = down
                root.push_input(key, true)
                await process_frame
        var first = inspect_shop(item)
        item.buy()
        var second = inspect_shop(item)
        for i in range(2):
            var path := "user://replay.json"
            var file := FileAccess.open(path, FileAccess.WRITE)
            file.store_string(JSON.stringify(item.save_profile()))
            file.close()
            item.free()
            item = scene.instantiate()
            watch(item)
            var reloaded = item.restore(JSON.parse_string(FileAccess.get_file_as_string(path)))
            loaded = loaded and reloaded
            item.buy()
        var restored = inspect_shop(item)
        var newer = data.duplicate(true)
        newer.schema = 9
        var denied = not item.restore(newer)
        rows.append([balance, loaded, initial, first, second, restored, denied, inspect_shop(item), data])
        item.free()
    print("SHOP ", JSON.stringify([reader.accepts(live), reader.accepts(backup), rows]))
    quit()
