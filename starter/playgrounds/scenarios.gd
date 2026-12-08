extends "res://playgrounds/lab.gd"

var scenarios: Array = []
var picker: OptionButton
var stage: SubViewport
var instance: Node

func build() -> void:
	for lab in catalog.labs:
		if lab.id == lab_id:
			scenarios = lab.get("scenarios", [])
			break
	if scenarios.is_empty():
		status.text = "No scenarios registered. Add a scene to this lab in playgrounds/catalog.json."
		return
	picker = select(toolbar, scenarios.map(func(item): return item.id), _show_scenario, "Scenario")
	button(toolbar, "Restart", func(): _show_scenario(picker.selected))
	var container := SubViewportContainer.new()
	container.custom_minimum_size = Vector2(480, 320)
	container.stretch = true
	body.add_child(container)
	stage = SubViewport.new()
	stage.world_2d = World2D.new()
	container.add_child(stage)
	_show_scenario(0)

func _show_scenario(index: int) -> void:
	if instance:
		instance.free()
	var path: String = scenarios[index].scene
	var scene := load(path) as PackedScene
	if scene:
		instance = scene.instantiate()
		stage.add_child(instance)
	status.text = path

func _process(_delta: float) -> void:
	if lab_id == "performance" and is_instance_valid(instance):
		status.text = "%s  ·  %d FPS" % [scenarios[picker.selected].id, Engine.get_frames_per_second()]

func apply_capture(fixture: String) -> bool:
	for i in scenarios.size():
		if scenarios[i].id == fixture:
			picker.select(i)
			_show_scenario(i)
			return is_instance_valid(instance)
	return false
