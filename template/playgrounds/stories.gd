extends "res://playgrounds/lab.gd"

var entries: Array
var filtered: Array = []
var entry_picker: OptionButton
var story_picker: OptionButton
var category_picker: OptionButton
var query := ""
var category := "All"
var categories: Array = ["All"]
var host: SubViewport
var surface: ColorRect
var center: CenterContainer
var specimen: Control
var controls: HFlowContainer
var viewport_box: SubViewportContainer
var original_locale := ""
var preview_size := Vector2i(640, 240)

func build() -> void:
	original_locale = TranslationServer.get_locale()
	entries = catalog[lab_id]
	for entry in entries:
		if not entry.category in categories:
			categories.append(entry.category)
	category_picker = select(toolbar, categories, func(i): category = categories[i]; _filter(), "Category")
	var search := LineEdit.new()
	search.placeholder_text = "Search"
	search.custom_minimum_size.x = 150
	search.text_changed.connect(func(value): query = value; _filter())
	toolbar.add_child(search)
	entry_picker = select(toolbar, [], _entry, "Component or screen")
	story_picker = select(toolbar, [], _story, "Fixture")
	button(toolbar, "Reset", func(): _story(story_picker.selected))
	select(toolbar, ["640 × 240", "320 × 480", "480 × 320", "850 × 420"], _resize_preview, "Viewport")
	select(toolbar, ["100% UI", "125% UI", "150% UI"], func(i): host.size_2d_override = Vector2i(Vector2(preview_size) / [1.0, 1.25, 1.5][i]), "UI scale")
	select(toolbar, ["Project locale", "en", "de", "ja"], func(i): TranslationServer.set_locale([original_locale, "en", "de", "ja"][i]), "Language")
	toggle("Light", false, func(value): surface.color = Color("#d8e3d3") if value else Tokens.PANEL)
	var canvas_scroll := ScrollContainer.new()
	canvas_scroll.custom_minimum_size.y = 270
	body.add_child(canvas_scroll)
	viewport_box = SubViewportContainer.new()
	viewport_box.custom_minimum_size = preview_size
	canvas_scroll.add_child(viewport_box)
	host = SubViewport.new()
	host.size = preview_size
	host.size_2d_override_stretch = true
	host.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	viewport_box.add_child(host)
	surface = ColorRect.new()
	surface.theme = theme
	surface.color = Tokens.PANEL
	host.add_child(surface)
	surface.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center = CenterContainer.new()
	surface.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	controls = HFlowContainer.new()
	body.add_child(controls)
	_filter()

func _exit_tree() -> void:
	if not original_locale.is_empty():
		TranslationServer.set_locale(original_locale)

func _resize_preview(index: int) -> void:
	var ratio := 1.0 if host.size_2d_override.x == 0 else float(host.size.x) / host.size_2d_override.x
	preview_size = [Vector2i(640, 240), Vector2i(320, 480), Vector2i(480, 320), Vector2i(850, 420)][index]
	viewport_box.custom_minimum_size = preview_size
	host.size = preview_size
	host.size_2d_override = Vector2i(Vector2(preview_size) / ratio)

func _filter() -> void:
	filtered.clear()
	entry_picker.clear()
	for entry in entries:
		if category != "All" and entry.category != category:
			continue
		if not query.is_empty() and not (str(entry.name) + " " + str(entry.id)).containsn(query):
			continue
		filtered.append(entry)
		entry_picker.add_item(entry.name)
	if not filtered.is_empty():
		_entry(0)
	else:
		story_picker.clear()
		clear(center)
		clear(controls)
		specimen = null
		status.text = "No matching entries"

func _entry(index: int) -> void:
	# Keep legacy layouts unless the entry reserves its own picker width.
	story_picker.fit_to_longest_item = not filtered[index].has("picker_min_width")
	story_picker.custom_minimum_size.x = filtered[index].get("picker_min_width", 0)
	story_picker.clear()
	for story in filtered[index].stories:
		story_picker.add_item(story.id)
	if story_picker.item_count:
		_story(0)

func _story(index: int) -> void:
	if index < 0 or entry_picker.selected < 0:
		return
	_move_pointer(Vector2(-1, -1))
	clear(center)
	clear(controls)
	var entry: Dictionary = filtered[entry_picker.selected]
	var story: Dictionary = entry.stories[index]
	specimen = load(entry.scene).instantiate()
	for property in story.properties:
		specimen.set(property, story.properties[property])
	center.add_child(specimen)
	if story.get("focus", false):
		specimen.grab_focus()
	if story.get("hover", false) and specimen is Button:
		var bounds := Rect2(Vector2.ZERO, specimen.get_combined_minimum_size())
		bounds.position = (center.size - bounds.size) / 2.0
		center.fit_child_in_rect(specimen, bounds)
		_move_pointer(specimen.get_global_rect().get_center())
	if specimen is BaseButton:
		specimen.pressed.connect(func(): status.text = "%s  ·  pressed" % entry.name)
	if specimen.has_signal("scan_requested"):
		specimen.connect("scan_requested", func(): status.text = "%s  ·  scan requested" % entry.name)
	if specimen is Range:
		specimen.value_changed.connect(func(value): status.text = "%s  ·  value %.0f" % [entry.name, value])
	var properties: Array = []
	for fixture in entry.stories:
		for prop in fixture.properties:
			if prop not in properties:
				properties.append(prop)
	for prop in properties:
		_property_editor(prop)
	status.text = "%s  ·  %s" % [entry.name, story.id]

func _move_pointer(point: Vector2) -> void:
	var motion := InputEventMouseMotion.new()
	# A SubViewportContainer routes hover hit testing from its parent viewport.
	motion.position = viewport_box.get_global_transform_with_canvas() * (host.get_final_transform() * point)
	motion.global_position = motion.position
	get_viewport().push_input(motion, true)

func _property_editor(prop: String) -> void:
	var current = specimen.get(prop)
	match typeof(current):
		TYPE_FLOAT, TYPE_INT:
			label(controls, prop.capitalize())
			var number := SpinBox.new()
			number.allow_lesser = true
			number.allow_greater = true
			number.value = current
			number.value_changed.connect(func(value): specimen.set(prop, value))
			controls.add_child(number)
		TYPE_BOOL:
			var box := CheckButton.new()
			box.text = prop.capitalize()
			box.button_pressed = current
			box.toggled.connect(func(value): specimen.set(prop, value))
			controls.add_child(box)
		TYPE_STRING:
			label(controls, prop.capitalize())
			var input := LineEdit.new()
			input.text = current
			input.custom_minimum_size.x = 150
			input.text_changed.connect(func(value): specimen.set(prop, value))
			controls.add_child(input)

func apply_capture(fixture: String) -> bool:
	var args := fixture.split(":")
	if args.size() != 2:
		return false
	category = "All"
	query = ""
	category_picker.select(0)
	_filter()
	for i in filtered.size():
		if filtered[i].id == args[0]:
			entry_picker.select(i)
			_entry(i)
			for j in filtered[i].stories.size():
				if filtered[i].stories[j].id == args[1]:
					story_picker.select(j)
					_story(j)
					return true
	return false
