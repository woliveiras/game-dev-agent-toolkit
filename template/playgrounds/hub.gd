extends "res://playgrounds/lab.gd"

func build() -> void:
	var count := 0
	for entry in catalog.components:
		count += entry.stories.size()
	status.text = "%s   /   Godot %s   /   %d assets   /   %d components   /   %d component stories" % [
		ProjectSettings.get_setting("application/config/name"), Engine.get_version_info().string,
		catalog.assets.size(), catalog.components.size(), count]
	for lab in catalog.labs:
		var link := button(body, lab.name, func(): get_tree().change_scene_to_file(lab.scene))
		link.alignment = HORIZONTAL_ALIGNMENT_LEFT
	var path := "res://.game-dev/reports/latest.json"
	if FileAccess.file_exists(path):
		var report = JSON.parse_string(FileAccess.get_file_as_string(path))
		if report is Dictionary and report.has("status"):
			label(body, "Last run · %s · %s" % [report.get("command", "validation"), report.status])

func apply_capture(fixture: String) -> bool:
	return fixture == "default"
