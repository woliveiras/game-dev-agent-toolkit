extends Area2D

signal scanned
@export var radius := 54.0
var used := false

func scan(from_position: Vector2) -> bool:
	if used or position.distance_to(from_position) > radius:
		return false
	used = true
	$Sprite.modulate = Color("#82a79d")
	$Chime.play()
	scanned.emit()
	return true
