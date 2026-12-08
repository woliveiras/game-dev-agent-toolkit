extends Control

const Tokens = preload("res://ui/themes/tokens.gd")
const Pulse = preload("res://entities/pulse.tscn")
@export var interactive := true
var field_seed := 42
var initialized := false

func _ready() -> void:
	$Hud.scan_requested.connect(scan)
	$Beacon.scanned.connect(_on_scanned)
	reset(field_seed)
	resized.connect(_fit_positions)

func reset(seed_value: int) -> void:
	field_seed = seed_value
	var rng := RandomNumberGenerator.new()
	rng.seed = field_seed
	$Courier.position = Vector2(0.36, 0.54) * size
	$Courier.walk(Vector2.ZERO, 0)
	$Beacon.position = Vector2(rng.randf_range(0.5, 0.76), rng.randf_range(0.36, 0.68)) * size
	$Beacon.used = false
	$Beacon/Sprite.modulate = Color.WHITE
	$Hud.message = "Locate the beacon"
	$Hud.integrity = 75
	for effect in $Effects.get_children():
		effect.queue_free()
	initialized = true
	queue_redraw()

func _fit_positions() -> void:
	if initialized:
		reset(field_seed)

func _physics_process(delta: float) -> void:
	if not interactive:
		return
	var direction := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	$Courier.walk(direction, delta)
	$Courier.position = $Courier.position.clamp(Vector2(24, 72), (size - Vector2(24, 60)).max(Vector2(24, 72)))

func _unhandled_key_input(event: InputEvent) -> void:
	if interactive and event.is_action_pressed("ui_accept"):
		scan()

func scan() -> bool:
	if $Beacon.scan($Courier.position):
		return true
	$Hud.message = "Signal recorded" if $Beacon.used else "Move closer to the beacon"
	return false

func _on_scanned() -> void:
	$Hud.integrity = 100
	$Hud.message = "Signal recorded"
	var pulse = Pulse.instantiate()
	$Effects.add_child(pulse)
	pulse.position = $Beacon.position
	pulse.scale = Vector2.ONE * Tokens.WORLD_SCALE
	pulse.play()

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Tokens.INK)
	var step := Tokens.GRID_STEP
	var rng := RandomNumberGenerator.new()
	rng.seed = field_seed
	for x in range(0, int(size.x), step):
		for y in range(0, int(size.y), step):
			var point := Vector2(x, y)
			if rng.randf() < 0.13:
				draw_line(point + Vector2(-4, 2), point + Vector2(-1, -3), Tokens.LINE, 2)
				draw_line(point, point + Vector2(4, -4), Tokens.LINE, 2)
			else:
				draw_rect(Rect2(point, Vector2(2, 2)), Tokens.PANEL)
