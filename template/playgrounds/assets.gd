extends "res://playgrounds/lab.gd"

const Preview = preload("res://playgrounds/preview.gd")
var gallery: HFlowContainer
var category := "All"
var query := ""
var zoom := 0.0
var light := false
var grid := true
var pivots := false
var collisions := false
var categories: Array = ["All"]
var search: LineEdit
var category_select: OptionButton

func build() -> void:
	for item in catalog.assets:
		if item.category != "Audio" and not item.category in categories:
			categories.append(item.category)
	category_select = select(toolbar, categories, func(index): category = categories[index]; redraw_cards(), "Category")
	search = LineEdit.new()
	search.placeholder_text = "Search assets"
	search.custom_minimum_size.x = 150
	search.text_changed.connect(func(value): query = value; redraw_cards())
	toolbar.add_child(search)
	var zooms := [0, 1, 2, 4, 8]
	select(toolbar, ["Game scale", "Original size", "2×", "4×", "8×"], func(i): zoom = zooms[i]; redraw_cards(), "Preview scale")
	toggle("Light", false, func(value): light = value; redraw_cards())
	toggle("Grid", true, func(value): grid = value; redraw_cards())
	toggle("Pivots", false, func(value): pivots = value; redraw_cards())
	toggle("Collisions", false, func(value): collisions = value; redraw_cards())
	gallery = HFlowContainer.new()
	body.add_child(gallery)
	redraw_cards()

func redraw_cards() -> void:
	clear(gallery)
	for entry in catalog.assets:
		if entry.category == "Audio" or (category != "All" and entry.category != category):
			continue
		if not query.is_empty() and not (str(entry.name) + " " + str(entry.id)).containsn(query):
			continue
		var card := VBoxContainer.new()
		card.custom_minimum_size.x = 230
		gallery.add_child(card)
		var stage := Preview.new()
		card.add_child(stage)
		stage.light = light
		stage.grid = grid
		stage.pivots = pivots
		stage.collisions = collisions
		var node = stage.show_scene(entry.scene, zoom if zoom > 0 else float(entry.get("game_scale", 1)))
		if node:
			node.process_mode = Node.PROCESS_MODE_DISABLED
			for property in entry.get("preview_properties", {}):
				node.set(property, entry.preview_properties[property])
		label(card, entry.name, 19)
		label(card, "%s  ·  %s" % [entry.id, entry.category], 14)
		var resource := load(entry.path)
		if resource is Texture2D:
			label(card, "%d × %d px" % [resource.get_width(), resource.get_height()], 13)
	status.text = "No assets registered" if catalog.assets.is_empty() else "%d matching assets" % gallery.get_child_count()

func apply_capture(fixture: String) -> bool:
	for entry in catalog.assets:
		if entry.id == fixture and entry.category != "Audio":
			category = "All"
			category_select.select(0)
			search.text = fixture
			query = fixture
			redraw_cards()
			return true
	return false
