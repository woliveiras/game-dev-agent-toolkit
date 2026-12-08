extends "res://playgrounds/lab.gd"

const Courier = preload("res://entities/courier.tscn")
var arena: Control
var quantity: SpinBox
var capture := false
var time_until_readout := 0.0

func build() -> void:
	label(toolbar, "Couriers")
	quantity = SpinBox.new()
	quantity.max_value = 128
	quantity.value = 8
	toolbar.add_child(quantity)
	button(toolbar, "Apply load", func(): _populate(int(quantity.value)))
	arena = Control.new()
	arena.clip_contents = true
	arena.custom_minimum_size = Vector2(530, 320)
	body.add_child(arena)
	_populate(8)

func _populate(count: int) -> void:
	clear(arena)
	for i in count:
		var actor := Courier.instantiate()
		actor.position = Vector2(22 + (i % 16) * 32, 36 + floori(i / 16.0) * 34)
		actor.scale = Vector2.ONE * 2
		arena.add_child(actor)
		actor.walk(Vector2.RIGHT, 0)
		if capture:
			actor.process_mode = Node.PROCESS_MODE_DISABLED
	status.text = "%d production courier instances" % count

func _process(delta: float) -> void:
	if capture or not arena:
		return
	time_until_readout -= delta
	if time_until_readout <= 0:
		time_until_readout = 0.5
		status.text = "%d couriers  ·  %d FPS  ·  %.2f ms process" % [
			arena.get_child_count(), Engine.get_frames_per_second(), Performance.get_monitor(Performance.TIME_PROCESS) * 1000]

func apply_capture(fixture: String) -> bool:
	if not fixture.is_valid_int() or int(fixture) < 0 or int(fixture) > 128:
		return false
	capture = true
	quantity.value = int(fixture)
	_populate(int(fixture))
	return true
