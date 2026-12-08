extends Control

const Tokens = preload("res://ui/themes/tokens.gd")
const CATALOG_PATH := "res://playgrounds/catalog.json"
@export var lab_id := ""
var catalog: Dictionary
var body: VBoxContainer
var toolbar: HFlowContainer
var heading: Label
var status: Label

func _ready() -> void:
	theme = preload("res://ui/themes/field.tres")
	var data = JSON.parse_string(FileAccess.get_file_as_string(CATALOG_PATH))
	if not data is Dictionary:
		push_error("Cannot open the playground catalog")
		return
	catalog = data
	var background := ColorRect.new()
	background.color = Tokens.INK
	background.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(background)
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var scroll := ScrollContainer.new()
	add_child(scroll)
	scroll.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var margin := MarginContainer.new()
	margin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	margin.size_flags_vertical = Control.SIZE_EXPAND_FILL
	for side in ["top", "bottom", "left", "right"]:
		margin.add_theme_constant_override("margin_" + side, 22)
	scroll.add_child(margin)
	body = VBoxContainer.new()
	body.add_theme_constant_override("separation", Tokens.GAP)
	margin.add_child(body)
	var header := HBoxContainer.new()
	body.add_child(header)
	heading = label(header, "Developer Hub", 30)
	heading.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if lab_id != "hub":
		for lab in catalog.labs:
			if lab.id == lab_id:
				heading.text = lab.name
		button(header, "Developer Hub", func(): get_tree().change_scene_to_file("res://playgrounds/hub.tscn"))
	toolbar = HFlowContainer.new()
	body.add_child(toolbar)
	status = label(body, "", 15)
	status.modulate = Tokens.MUTED
	build()
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--fixture="):
			var fixture := argument.trim_prefix("--fixture=")
			if not apply_capture(fixture):
				push_error("Unknown fixture: " + fixture)

func build() -> void:
	pass

func apply_capture(_fixture: String) -> bool:
	return false

func label(parent: Node, title: String, font_size := 16) -> Label:
	var item := Label.new()
	item.text = title
	item.add_theme_font_size_override("font_size", font_size)
	parent.add_child(item)
	return item

func button(parent: Node, title: String, action: Callable) -> Button:
	var item := Button.new()
	item.text = title
	item.pressed.connect(action)
	parent.add_child(item)
	return item

func toggle(title: String, active: bool, action: Callable) -> CheckButton:
	var item := CheckButton.new()
	item.text = title
	item.button_pressed = active
	item.toggled.connect(action)
	toolbar.add_child(item)
	return item

func select(parent: Node, choices: Array, action: Callable, accessible_name: String) -> OptionButton:
	var item := OptionButton.new()
	item.tooltip_text = accessible_name
	for choice in choices:
		item.add_item(str(choice))
	item.item_selected.connect(action)
	parent.add_child(item)
	return item

func clear(parent: Node) -> void:
	for child in parent.get_children():
		parent.remove_child(child)
		child.queue_free()
