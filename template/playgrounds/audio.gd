extends "res://playgrounds/lab.gd"

var tracks: Array = []
var picker: OptionButton
var player: AudioStreamPlayer

func build() -> void:
	for entry in catalog.assets:
		if entry.category == "Audio":
			tracks.append(entry)
	if tracks.is_empty():
		status.text = "No audio registered"
		return
	player = AudioStreamPlayer.new()
	add_child(player)
	picker = select(toolbar, tracks.map(func(entry): return entry.name), _choose, "Audio cue")
	button(toolbar, "Play", func(): player.play())
	button(toolbar, "Stop", func(): player.stop())
	label(toolbar, "Gain")
	var gain := HSlider.new()
	gain.min_value = -42.0
	gain.max_value = 0.0
	gain.value = -6
	gain.custom_minimum_size.x = 120
	gain.value_changed.connect(func(value): player.volume_db = value)
	toolbar.add_child(gain)
	player.volume_db = gain.value
	_choose(0)

func _choose(index: int) -> void:
	player.stop()
	player.stream = load(tracks[index].path)
	status.text = "%s  ·  %.2f seconds  ·  %s" % [tracks[index].name, player.stream.get_length(), player.stream.get_class()]

func apply_capture(fixture: String) -> bool:
	for i in tracks.size():
		if tracks[i].id == fixture:
			picker.select(i)
			_choose(i)
			return true
	return false
