extends SceneTree

const CatalogPath := "res://playgrounds/catalog.json"
const AssetContracts = preload("res://tests/asset_contracts.gd")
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
		"integration": await _integration()
		"health": await _health()
		"assets": _assets()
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

func _assets() -> void:
	var catalog = JSON.parse_string(FileAccess.get_file_as_string(CatalogPath))
	if not catalog is Dictionary or not catalog.get("assets") is Array:
		check(false, "Asset catalog is readable")
		return
	var validator = AssetContracts.new()
	for asset in catalog.assets:
		validator.verify(asset, check)

func _health() -> void:
	root.size = Vector2i(960, 640)
	var catalog = JSON.parse_string(FileAccess.get_file_as_string(CatalogPath))
	if not catalog is Dictionary:
		check(false, "Playground catalog is readable")
		return
	var project_main = ProjectSettings.get_setting("application/run/main_scene", "")
	var scenes := [project_main, "res://playgrounds/hub.tscn"]
	for lab in catalog.labs:
		scenes.append(lab.scene)
	for path in scenes:
		var packed := load(str(path)) as PackedScene
		check(packed != null, "%s loads" % path)
		if not packed:
			continue
		var instance := packed.instantiate()
		root.add_child(instance)
		await process_frame
		check(instance.is_node_ready(), "%s initializes" % path)
		if instance.get("lab_id") in ["components", "screens"]:
			_gallery(instance, catalog[instance.lab_id])
		instance.free()

func _gallery(gallery: Control, entries: Array) -> void:
	for entry in entries:
		for story in entry.stories:
			var id := "%s:%s" % [entry.id, story.id]
			check(gallery.apply_capture(id), "%s is selectable" % id)
			var specimen: Control = gallery.specimen
			check(specimen != null and specimen.scene_file_path == entry.scene, "%s uses the production component" % id)
			if story.get("hover", false) and specimen is BaseButton:
				check(specimen.get_draw_mode() == BaseButton.DRAW_HOVER, "%s enters the native hover state" % id)
			if story.get("focus", false):
				check(specimen.has_focus(), "%s receives keyboard focus" % id)
			for prop in story.properties:
				var actual = specimen.get(prop)
				var expected = story.properties[prop]
				check(actual == expected, "%s applies %s" % [id, prop])
	check(not gallery.apply_capture("missing:missing"), "Unknown stories are rejected")
