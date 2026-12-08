extends "res://playgrounds/lab.gd"

const Game = preload("res://scenes/game.tscn")
var field
var seed_input: SpinBox
var speed: SpinBox
var debug_overlay: Control
var debug_shapes := false

func build() -> void:
	label(toolbar, "Seed")
	seed_input = SpinBox.new()
	seed_input.max_value = 2147483647
	seed_input.allow_lesser = true
	seed_input.value = 42
	toolbar.add_child(seed_input)
	button(toolbar, "Reset scenario", func(): field.reset(int(seed_input.value)))
	label(toolbar, "Walk speed")
	speed = SpinBox.new()
	speed.min_value = 1
	speed.max_value = 500
	speed.value = 96
	speed.value_changed.connect(func(value): field.get_node("Courier").speed = value)
	toolbar.add_child(speed)
	button(toolbar, "Place at beacon", func(): field.get_node("Courier").position = field.get_node("Beacon").position)
	toggle("Collisions", false, func(value): debug_shapes = value; debug_overlay.queue_redraw())
	field = Game.instantiate()
	field.custom_minimum_size = Vector2(560, 330)
	body.add_child(field)
	debug_overlay = Control.new()
	debug_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	field.add_child(debug_overlay)
	debug_overlay.draw.connect(_draw_shapes)
	status.text = "Reset the field to replay the same beacon placement."

func _process(_delta: float) -> void:
	if debug_shapes and debug_overlay:
		debug_overlay.queue_redraw()

func _draw_shapes() -> void:
	if not debug_shapes:
		return
	for collider in field.find_children("*", "CollisionShape2D", true, false):
		if collider.shape:
			var transform: Transform2D = field.get_global_transform().affine_inverse() * collider.global_transform
			debug_overlay.draw_set_transform_matrix(transform)
			collider.shape.draw(debug_overlay.get_canvas_item(), Color(1, 0.7, 0.4, 0.55))

func apply_capture(fixture: String) -> bool:
	if not fixture.is_valid_int():
		return false
	seed_input.value = int(fixture)
	field.interactive = false
	field.reset(int(fixture))
	field.get_node("Courier").process_mode = Node.PROCESS_MODE_DISABLED
	return true
