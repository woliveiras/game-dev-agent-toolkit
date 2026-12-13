extends "res://playgrounds/lab.gd"

const Preview = preload("res://playgrounds/preview.gd")
var entries: Array = []
var entity_picker: OptionButton
var clip_picker: OptionButton
var compare_picker: OptionButton
var tree_picker: OptionButton
var previews: Array = []
var clips: Array = []
var contract: Dictionary
var playing := false
var looping := true
var rate := 1.0
var elapsed := 0.0
var zoom := 5.0
var comparing := false
var use_tree := false
var play_button: Button

func build() -> void:
	for entry in catalog.assets:
		var spec: Dictionary = entry.get("contract", {})
		if spec.has("sprite_node") or spec.has("player_node"):
			entries.append(entry)
	if entries.is_empty():
		status.text = "No animation contracts registered"
		return
	entity_picker = select(toolbar, entries.map(func(item): return item.name), _entity, "Entity")
	clip_picker = select(toolbar, [], func(_i): _restart(), "Animation")
	play_button = button(toolbar, "Play", func(): _set_playing(not playing))
	button(toolbar, "Restart", _restart)
	button(toolbar, "Previous frame", func(): _step(-1))
	button(toolbar, "Next frame", func(): _step(1))
	select(toolbar, ["1× speed", "0.25× speed", "0.5× speed", "2× speed"], func(i): rate = [1.0, 0.25, 0.5, 2.0][i], "Playback speed")
	toggle("Loop", true, func(value): looping = value)
	toggle("Compare", false, func(value): comparing = value; previews[1].visible = value; compare_picker.visible = value)
	compare_picker = select(toolbar, [], func(_i): _paint(), "Comparison animation")
	compare_picker.hide()
	tree_picker = select(toolbar, [], _transition, "Travel to animation state")
	select(toolbar, ["5× zoom", "1× zoom", "3× zoom", "8× zoom"], _zoom, "Preview scale")
	toggle("Face left", false, func(value): _flip(value))
	toggle("Light", false, func(value): _overlay("light", value))
	toggle("Pivot", false, func(value): _overlay("pivots", value))
	toggle("Collisions", false, func(value): _overlay("collisions", value))
	var row := HBoxContainer.new()
	body.add_child(row)
	for i in 2:
		var stage := Preview.new()
		stage.custom_minimum_size = Vector2(220, 260)
		row.add_child(stage)
		previews.append(stage)
	previews[1].hide()
	_entity(0)

func _entity(index: int) -> void:
	var entry: Dictionary = entries[index]
	contract = entry.contract
	clips.clear()
	for stage in previews:
		var instance: Node = stage.show_scene(entry.scene, zoom)
		if instance == null:
			return
		var tree := instance.get_node_or_null(NodePath(contract.get("tree_node", "Missing"))) as AnimationTree
		if tree:
			tree.active = false
	var sprite: AnimatedSprite2D = _node(0, "sprite_node")
	if sprite and sprite.sprite_frames:
		for clip in sprite.sprite_frames.get_animation_names():
			if sprite.sprite_frames.get_animation_speed(clip) <= 0 or sprite.sprite_frames.get_frame_count(clip) == 0:
				continue
			clips.append({"kind":"sprite", "name":str(clip)})
	var player: AnimationPlayer = _node(0, "player_node")
	if player:
		for clip in player.get_animation_list():
			if player.get_animation(clip).length <= 0 or player.get_animation(clip).step <= 0:
				continue
			clips.append({"kind":"track", "name":str(clip)})
	for menu in [clip_picker, compare_picker]:
		menu.clear()
		for clip in clips:
			menu.add_item("%s · %s" % [clip.name, clip.kind])
	tree_picker.clear()
	tree_picker.add_item("State transition")
	var animation_tree: AnimationTree = _node(0, "tree_node")
	if animation_tree and animation_tree.tree_root is AnimationNodeStateMachine:
		for edge in contract.get("transitions", []):
			for state in edge:
				var present := false
				for n in range(1, tree_picker.item_count):
					present = present or tree_picker.get_item_text(n) == state
				if not present:
					tree_picker.add_item(state)
	tree_picker.visible = tree_picker.item_count > 1
	play_button.disabled = clips.is_empty()
	if clips.is_empty():
		status.text = "No playable clips. Check the animation contract."
	_restart()

func _node(index: int, field: String) -> Node:
	if not contract.has(field):
		return null
	return previews[index].specimen.get_node_or_null(NodePath(contract[field]))

func _zoom(index: int) -> void:
	zoom = [5.0, 1.0, 3.0, 8.0][index]
	for stage in previews:
		stage.specimen.scale = Vector2.ONE * zoom
		stage.refresh()

func _flip(left: bool) -> void:
	for i in previews.size():
		var sprite: AnimatedSprite2D = _node(i, "sprite_node")
		if sprite:
			sprite.flip_h = left

func _overlay(prop: String, value: bool) -> void:
	for stage in previews:
		stage.set(prop, value)
		stage.refresh()

func _transition(index: int) -> void:
	if index == 0:
		return
	var tree: AnimationTree = _node(0, "tree_node")
	if tree:
		var playback: AnimationNodeStateMachinePlayback = tree.get("parameters/playback")
		tree.active = true
		if not playback.is_playing():
			var edges: Array = contract.get("transitions", [])
			if not edges.is_empty():
				playback.start(edges[0][0])
		playback.travel(tree_picker.get_item_text(index))
		use_tree = true
		_set_playing(false)
		status.text = "State machine → " + tree_picker.get_item_text(index)

func _set_playing(value: bool) -> void:
	playing = value and not clips.is_empty()
	play_button.text = "Pause" if value else "Play"
	if playing:
		use_tree = false
		if elapsed >= _duration(0, clips[clip_picker.selected]):
			elapsed = 0

func _restart() -> void:
	_set_playing(false)
	use_tree = false
	elapsed = 0.0
	_paint()

func _step(direction: int) -> void:
	if clips.is_empty():
		return
	use_tree = false
	_set_playing(false)
	var clip: Dictionary = clips[clip_picker.selected]
	if clip.kind == "sprite":
		var frames: SpriteFrames = _node(0, "sprite_node").sprite_frames
		var sprite: AnimatedSprite2D = _node(0, "sprite_node")
		var index := clampi(sprite.frame + direction, 0, frames.get_frame_count(clip.name) - 1)
		elapsed = 0
		for i in index:
			elapsed += frames.get_frame_duration(clip.name, i) / frames.get_animation_speed(clip.name)
	else:
		var track: Animation = _node(0, "player_node").get_animation(clip.name)
		elapsed = clampf(elapsed + direction * track.step, 0, track.length)
	_paint()

func _duration(index: int, clip: Dictionary) -> float:
	if clip.kind == "track":
		return _node(index, "player_node").get_animation(clip.name).length
	var frames: SpriteFrames = _node(index, "sprite_node").sprite_frames
	var duration := 0.0
	for i in frames.get_frame_count(clip.name):
		duration += frames.get_frame_duration(clip.name, i) / frames.get_animation_speed(clip.name)
	return duration

func _process(delta: float) -> void:
	if playing and not clips.is_empty():
		elapsed += delta * rate
		var duration := _duration(0, clips[clip_picker.selected])
		if elapsed >= duration and not looping:
			elapsed = duration
			_set_playing(false)
		elif looping:
			elapsed = fmod(elapsed, duration)
		_paint()

func _paint() -> void:
	if clips.is_empty() or use_tree:
		return
	for i in previews.size():
		var clip: Dictionary = clips[clip_picker.selected if i == 0 else compare_picker.selected]
		var tree: AnimationTree = _node(i, "tree_node")
		if tree:
			tree.active = false
		var sprite: AnimatedSprite2D = _node(i, "sprite_node")
		if sprite:
			sprite.pause()
		var duration := _duration(i, clip)
		var cursor := clampf(elapsed, 0, duration)
		var position_text := "%.2f s" % cursor
		if clip.kind == "sprite":
			sprite.animation = clip.name
			var frames := sprite.sprite_frames
			var count := frames.get_frame_count(clip.name)
			var boundary := 0.0
			for frame in count:
				boundary += frames.get_frame_duration(clip.name, frame) / frames.get_animation_speed(clip.name)
				if cursor < boundary - 0.00001 or frame == count - 1:
					sprite.set_frame_and_progress(frame, 0)
					break
			position_text = "Frame %d of %d" % [sprite.frame + 1, count]
		else:
			var player: AnimationPlayer = _node(i, "player_node")
			player.play(clip.name)
			player.seek(cursor, true)
			player.pause()
		if i == 0:
			status.text = "%s  ·  %s  ·  %.2f s total" % [clip.name, position_text, duration]

func apply_capture(fixture: String) -> bool:
	var args := fixture.split(":")
	if args.size() not in [3, 4] or not args[-1].is_valid_int():
		return false
	var kind := args[1] if args.size() == 4 else ""
	if kind not in ["", "sprite", "track"]:
		return false
	var requested_clip := args[-2]
	for i in entries.size():
		if entries[i].id != args[0]:
			continue
		entity_picker.select(i)
		_entity(i)
		for j in clips.size():
			var clip: Dictionary = clips[j]
			if clip.name != requested_clip or (kind != "" and clip.kind != kind):
				continue
			clip_picker.select(j)
			_restart()
			var frame := int(args[-1])
			if frame < 0:
				return false
			if clip.kind == "sprite":
				if frame >= _node(0, "sprite_node").sprite_frames.get_frame_count(clip.name):
					return false
				for step in frame:
					_step(1)
			else:
				var track: Animation = _node(0, "player_node").get_animation(clip.name)
				elapsed = frame * track.step
				if elapsed > track.length:
					return false
				_paint()
			return true
	return false

func start_sequence() -> void:
	_set_playing(true)
