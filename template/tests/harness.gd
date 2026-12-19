extends SceneTree

const CatalogPath := "res://playgrounds/catalog.json"
const AssetContracts = preload("res://tests/asset_contracts.gd")
var checks := 0
var failures := 0
var skipped := ""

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
		"components": await _components()
		"integration": await _integration()
		"health": await _health()
		"assets": _assets()
		_:
			printerr("Unknown suite: ", args[0])
			quit(2)
			return
	if checks == 0 and not skipped.is_empty():
		print("HARNESS_SKIPPED ", skipped)
		quit(0)
		return
	print("HARNESS_CHECKS ", checks)
	quit(1 if failures or checks == 0 else 0)

func _components() -> void:
	var catalog = JSON.parse_string(FileAccess.get_file_as_string(CatalogPath))
	if not catalog.components.is_empty():
		var gallery_path: String = ""
		for lab in catalog.labs:
			if lab.id == "components":
				gallery_path = lab.scene
		var packed := load(gallery_path) as PackedScene
		if not packed:
			check(false, "Component gallery loads")
			return
		var gallery = packed.instantiate()
		root.add_child(gallery)
		await process_frame
		_gallery(gallery, catalog.components)
		gallery.free()
	await _project_suite("unit")

func _integration() -> void:
	await _project_suite("integration")

func _project_suite(kind: String) -> void:
	var path := "res://tests/%s.gd" % kind
	if not FileAccess.file_exists(path):
		skipped = "No project %s tests registered." % kind
		return
	var suite = load(path).new()
	if not suite.has_method("run"):
		check(false, "%s must implement run(tree, assertion)" % path)
		return
	var previous := checks
	await suite.run(self, check)
	if checks == previous:
		check(false, "%s did not run any assertions" % path)
	else:
		print("HARNESS_SUITE ", kind)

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
		for lab in catalog.labs:
			if lab.scene == path:
				for scenario in lab.get("scenarios", []):
					check(instance.apply_capture(scenario.id), "%s opens scenario %s" % [lab.id, scenario.id])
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
