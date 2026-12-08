extends Node2D

const Tokens = preload("res://ui/themes/tokens.gd")
var progress := 0.0:
	set(value):
		progress = clampf(value, 0.0, 1.0)
		queue_redraw()

func play() -> void:
	var tween := create_tween().set_trans(Tokens.PULSE_CURVE)
	tween.tween_property(self, "progress", 1.0, Tokens.PULSE_DURATION)
	tween.tween_callback(queue_free)

func _draw() -> void:
	var color: Color = Tokens.AMBER
	color.a = 1.0 - progress
	draw_arc(Vector2.ZERO, 3.0 + 17.0 * progress, 0, TAU, 40, color, 1.5, true)
