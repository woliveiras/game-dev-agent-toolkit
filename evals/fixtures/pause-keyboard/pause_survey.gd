extends Control

@onready var field: Control = $Field
@onready var menu: PanelContainer = $PauseMenu
@onready var resume_button: Button = $PauseMenu/Continue
var previous_focus: Control

func _ready() -> void:
	resume_button.pressed.connect(_resume)
	field.get_node("Hud/Action").grab_focus()

func _input(event: InputEvent) -> void:
	if menu.visible and resume_button.has_focus() and event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		_resume()
	elif not menu.visible and event.is_action_pressed("ui_cancel"):
		previous_focus = get_viewport().gui_get_focus_owner()
		field.process_mode = Node.PROCESS_MODE_DISABLED
		menu.show()
		resume_button.grab_focus()

func _resume() -> void:
	menu.hide()
	field.process_mode = Node.PROCESS_MODE_INHERIT
	if is_instance_valid(previous_focus):
		previous_focus.grab_focus()
