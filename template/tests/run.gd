extends SceneTree

var checks := 0
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures += 1
		printerr("FAIL  ", description)
	else:
		print("PASS  ", description)

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		printerr("Expected one suite name")
		quit(2)
		return
	match args[0]:
		"components": _components()
		"integration": _integration()
		_:
			printerr("Unknown suite: ", args[0])
			quit(2)
			return
	print("HARNESS_CHECKS ", checks)
	quit(1 if failures or checks == 0 else 0)

func _components() -> void:
	var hud = load("res://ui/screens/hud.tscn").instantiate()
	root.add_child(hud)
	check(hud.get_node("Health").value == 75, "HUD displays the supplied integrity at startup")
	hud.integrity = -18
	check(hud.get_node("Health").value == 0, "Integrity cannot be negative")
	hud.integrity = 140
	check(hud.get_node("Health").value == 100, "Integrity cannot exceed capacity")
	hud.message = "Signal recorded"
	check(hud.get_node("Message").text == "Signal recorded", "HUD accepts new field messages")
	var emissions := [0]
	hud.scan_requested.connect(func(): emissions[0] += 1)
	hud.get_node("Action").pressed.emit()
	check(emissions[0] == 1, "The action requests one scan")
	hud.free()

func _integration() -> void:
	var field = load("res://scenes/game.tscn").instantiate()
	field.interactive = false
	root.add_child(field)
	field.size = Vector2(960, 640)
	field.reset(42)
	var courier = field.get_node("Courier")
	var origin: Vector2 = courier.position
	courier.walk(Vector2.RIGHT, 0.5)
	check(courier.position.is_equal_approx(origin + Vector2(48, 0)), "Half a second at walking speed covers 48 units")
	check(courier.get_node("Sprite").animation == &"move", "Movement plays the walk cycle")
	courier.walk(Vector2.ZERO, 0)
	check(courier.get_node("Sprite").animation == &"idle", "Resting plays the idle cycle")
	courier.position = Vector2.ZERO
	check(not field.scan(), "Scanning outside the activation radius fails")
	var target: Vector2 = field.get_node("Beacon").position
	courier.position = target
	field.get_node("Hud/Action").pressed.emit()
	check(field.get_node("Hud").integrity == 100 and field.get_node("Hud").message == "Signal recorded", "Scanning through the HUD registers a nearby beacon")
	check(field.get_node("Effects").get_child_count() == 1, "A successful scan triggers one visual effect")
	check(not field.scan(), "A recorded signal cannot be claimed twice")
	field.reset(42)
	check(field.get_node("Beacon").position == target and not field.get_node("Beacon").used, "Resetting the same seed reproduces the fresh encounter")
	field.free()
