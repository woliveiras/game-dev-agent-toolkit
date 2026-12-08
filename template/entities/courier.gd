extends CharacterBody2D

@export var speed := 96.0
var heading := Vector2.ZERO

func walk(direction: Vector2, seconds: float) -> void:
	heading = direction.limit_length(1.0)
	position += heading * speed * maxf(seconds, 0.0)
	var clip := &"idle" if heading.is_zero_approx() else &"move"
	if heading.x != 0:
		$Sprite.flip_h = heading.x < 0
	if $Sprite.animation != clip or not $Sprite.is_playing():
		$Sprite.play(clip)
		var playback: AnimationNodeStateMachinePlayback = $AnimationTree.get("parameters/playback")
		playback.travel(clip)
