extends "res://tests/harness.gd"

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
	field.set_anchors_preset(Control.PRESET_TOP_LEFT)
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
	await create_timer(0.55).timeout
	field.free()
	_lab_fixtures()

func _lab_fixtures() -> void:
	var lab = load("res://playgrounds/animations.tscn").instantiate()
	root.add_child(lab)
	check(lab.apply_capture("courier:move:1"), "Movement frame is directly selectable")
	var sprite: AnimatedSprite2D = lab.previews[0].specimen.get_node("Sprite")
	check(sprite.animation == &"move" and sprite.frame == 1 and not sprite.is_playing(), "Capture fixes the second movement frame")
	check(lab.apply_capture("courier:track:move:1") and lab.clips[lab.clip_picker.selected].kind == "track", "A track with the same name as a sprite clip can be captured directly")
	check(not lab.apply_capture("courier:move:2"), "A nonexistent movement frame is rejected")
	check(not lab.apply_capture("courier:missing:0"), "An unknown clip is rejected")
	lab.free()
	var gym = load("res://playgrounds/gameplay.tscn").instantiate()
	root.add_child(gym)
	check(gym.apply_capture("42"), "A deterministic gameplay fixture loads")
	var target: Vector2 = gym.field.get_node("Beacon").position
	gym.field.get_node("Beacon").position = Vector2.ZERO
	gym.apply_capture("42")
	check(gym.field.get_node("Beacon").position == target and not gym.field.interactive, "Gym reset restores the exact seed and freezes input")
	check(not gym.apply_capture("invalid-seed"), "The gym rejects malformed seeds")
	gym.free()
