extends Control

const Tokens = preload("res://ui/themes/tokens.gd")
var light := false
var grid := true
var pivots := false
var collisions := false
var specimen: Node2D
var overlay: Control

func _ready() -> void:
	clip_contents = true
	custom_minimum_size = custom_minimum_size.max(Vector2(180, 160))
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	overlay = Control.new()
	overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(overlay)
	overlay.draw.connect(_draw_overlay)
	resized.connect(_center)

func show_scene(path: String, zoom: float) -> Node2D:
	if specimen:
		specimen.free()
	var packed := load(path) as PackedScene
	if not packed:
		return null
	var instance := packed.instantiate()
	if not instance is Node2D:
		instance.free()
		return null
	specimen = instance
	add_child(specimen)
	move_child(overlay, -1)
	specimen.scale = Vector2.ONE * zoom
	_center()
	return specimen

func refresh() -> void:
	queue_redraw()
	overlay.queue_redraw()

func _center() -> void:
	if specimen:
		specimen.position = (size / 2.0).floor()
	refresh()

func _draw() -> void:
	var bg := Color("#d8e3d3") if light else Tokens.PANEL
	draw_rect(Rect2(Vector2.ZERO, size), bg)
	if grid:
		var line := Color("#b4c7b9") if light else Tokens.LINE
		for x in range(0, int(size.x), 16):
			draw_line(Vector2(x, 0), Vector2(x, size.y), line)
		for y in range(0, int(size.y), 16):
			draw_line(Vector2(0, y), Vector2(size.x, y), line)

func _draw_overlay() -> void:
	if not specimen:
		return
	if collisions:
		for node in specimen.find_children("*", "CollisionShape2D", true, false):
			if node.shape:
				var transform: Transform2D = get_global_transform().affine_inverse() * node.global_transform
				overlay.draw_set_transform_matrix(transform)
				node.shape.draw(overlay.get_canvas_item(), Color(0.9, 0.55, 0.22, 0.42))
		overlay.draw_set_transform_matrix(Transform2D.IDENTITY)
	if pivots:
		var p := specimen.position
		overlay.draw_line(p - Vector2(8, 0), p + Vector2(8, 0), Tokens.AMBER, 2)
		overlay.draw_line(p - Vector2(0, 8), p + Vector2(0, 8), Tokens.AMBER, 2)
