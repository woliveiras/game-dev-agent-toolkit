extends RefCounted

var check: Callable

func verify(asset: Dictionary, assertion: Callable) -> void:
	check = assertion
	var resource := load(str(asset.path))
	check.call(resource != null, "%s loads as a Godot resource" % asset.id)
	if resource == null:
		return
	var spec: Dictionary = asset.get("contract", {})
	if spec.has("dimensions"):
		var dims: Array = spec.dimensions
		check.call(resource is Texture2D and dims.size() == 2 and resource.get_size() == Vector2(dims[0], dims[1]), "%s matches the declared texture dimensions" % asset.id)
	if spec.has("import"):
		var import_options := ConfigFile.new()
		var imported := import_options.load(str(asset.path) + ".import") == OK
		check.call(imported, "%s has import settings" % asset.id)
		for key in spec["import"]:
			check.call(imported and import_options.get_value("params", key, null) == spec["import"][key], "%s import setting %s" % [asset.id, key])
	var packed := load(str(asset.scene)) as PackedScene
	check.call(packed != null, "%s preview uses a loadable production scene" % asset.id)
	if not packed:
		return
	var instance := packed.instantiate()
	if spec.has("sprite_node"):
		var sprite := instance.get_node_or_null(NodePath(spec.sprite_node)) as AnimatedSprite2D
		check.call(sprite != null and sprite.sprite_frames != null, "%s resolves its sprite frames" % asset.id)
		if sprite and sprite.sprite_frames:
			_sprites(sprite.sprite_frames, spec)
	if spec.has("player_node"):
		var player := instance.get_node_or_null(NodePath(spec.player_node)) as AnimationPlayer
		check.call(player != null, "%s resolves its AnimationPlayer" % asset.id)
		if player:
			_tracks(player, spec)
	if spec.has("tree_node"):
		var tree := instance.get_node_or_null(NodePath(spec.tree_node)) as AnimationTree
		check.call(tree != null and tree.tree_root != null, "%s resolves its animation tree" % asset.id)
		if tree and tree.tree_root and spec.has("transitions"):
			_transitions(tree.tree_root as AnimationNodeStateMachine, spec.transitions)
	instance.free()

func _sprites(frames: SpriteFrames, spec: Dictionary) -> void:
	for name in spec.get("animations", {}):
		var expected: Dictionary = spec.animations[name]
		check.call(frames.has_animation(name), "Required animation %s exists" % name)
		if not frames.has_animation(name):
			continue
		if expected.has("frames"):
			check.call(frames.get_frame_count(name) == int(expected.frames), "%s frame count matches contract" % name)
		if expected.has("loop"):
			check.call(frames.get_animation_loop(name) == expected.loop, "%s loop matches contract" % name)
		if expected.has("fps"):
			check.call(is_equal_approx(frames.get_animation_speed(name), float(expected.fps)), "%s frame rate matches contract" % name)
	for name in frames.get_animation_names():
		check.call(frames.get_frame_count(name) > 0 and frames.get_animation_speed(name) > 0, "%s has frames and positive speed" % name)
		for index in frames.get_frame_count(name):
			var texture := frames.get_frame_texture(name, index)
			var valid := texture != null and texture.get_width() > 0 and texture.get_height() > 0
			if texture is AtlasTexture:
				valid = valid and texture.atlas != null and Rect2(Vector2.ZERO, texture.atlas.get_size()).encloses(texture.region)
			check.call(valid and frames.get_frame_duration(name, index) > 0, "%s frame %d contains a valid timed texture" % [name, index])
	for group in spec.get("direction_groups", []):
		var first: String = group[0] if not group.is_empty() else ""
		for name in group:
			var matches := frames.has_animation(first) and frames.has_animation(name)
			if matches:
				matches = frames.get_frame_count(name) == frames.get_frame_count(first) and is_equal_approx(frames.get_animation_speed(name), frames.get_animation_speed(first))
			if matches:
				for index in frames.get_frame_count(first):
					matches = matches and is_equal_approx(frames.get_frame_duration(name, index), frames.get_frame_duration(first, index))
			check.call(matches, "%s direction timing matches %s" % [name, first])

func _tracks(player: AnimationPlayer, spec: Dictionary) -> void:
	var target := player.get_node_or_null(player.root_node)
	for name in spec.get("player_clips", {}):
		check.call(player.has_animation(name), "Required track animation %s exists" % name)
		if player.has_animation(name):
			var expected: Dictionary = spec.player_clips[name]
			var animation := player.get_animation(name)
			if expected.has("loop"):
				check.call((animation.loop_mode != Animation.LOOP_NONE) == expected.loop, "%s track loop matches contract" % name)
			if expected.has("length"):
				check.call(is_equal_approx(animation.length, float(expected.length)), "%s track duration matches contract" % name)
	for name in player.get_animation_list():
		var animation := player.get_animation(name)
		check.call(animation.length > 0 and animation.step > 0, "%s has a positive duration and step" % name)
		for index in animation.get_track_count():
			var path := animation.track_get_path(index)
			var node_path := NodePath(path.get_concatenated_names())
			check.call(target != null and target.get_node_or_null(node_path) != null, "%s track %d resolves its target node" % [name, index])
	for name in spec.get("events", {}):
		var events: Array = []
		if player.has_animation(name):
			var animation := player.get_animation(name)
			for index in animation.get_track_count():
				if animation.track_get_type(index) == Animation.TYPE_METHOD:
					for key in animation.track_get_key_count(index):
						events.append(str(animation.method_track_get_name(index, key)))
		for required in spec.events[name]:
			check.call(required in events, "%s emits required event %s" % [name, required])

func _transitions(machine: AnimationNodeStateMachine, required: Array) -> void:
	check.call(machine != null, "Transition contract refers to a state machine")
	if not machine:
		return
	for i in machine.get_transition_count():
		var from := machine.get_transition_from(i)
		var to := machine.get_transition_to(i)
		check.call(machine.has_node(from) and machine.has_node(to), "Transition endpoints %s and %s exist" % [from, to])
	for edge in required:
		check.call(edge.size() == 2 and machine.has_transition(edge[0], edge[1]), "Required transition %s" % str(edge))
