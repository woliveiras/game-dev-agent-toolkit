extends HBoxContainer

signal scan_requested
@export var integrity := 75.0:
	set(amount):
		integrity = clampf(amount, 0, 100)
		if is_node_ready():
			$Health.value = integrity

@export var message := "Locate the beacon":
	set(value):
		message = value
		if is_node_ready():
			$Message.text = message

func _ready() -> void:
	$Message.text = message
	$Health.value = integrity
	$Action.pressed.connect(func(): scan_requested.emit())
