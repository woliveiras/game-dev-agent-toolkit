extends "res://room.gd"

const Deadline = preload("res://deadline.gd")
var cue := AudioStreamPlayer.new()
var previous := 0

func _ready() -> void:
    add_child(cue)
    cue.volume_db = -14
    $Board.add_theme_font_size_override("font_size", 18)
    super()

func refresh() -> void:
    super()
    var state: Array = owner_state.snapshot()
    var outcome := Deadline.verdict(state[0], state[2])
    if state[0] > previous:
        cue.stream = chime(220 if outcome == "Late" else 660)
        cue.play()
    elif state[0] == 0:
        cue.stop()
    previous = state[0]
    $Board.text = "DISPATCH   /   Due by minute %d   /   %s\n\n" % [Deadline.LIMIT, outcome] + $Board.text
    $Board.modulate = Color("ffe198") if outcome == "Late" else Color("bdf8ea")
    queue_redraw()

func _draw() -> void:
    draw_rect(Rect2(Vector2.ZERO, size), Color("102330"))
    for i in 2:
        var tile := Rect2(size.x / 2 - 61 + i * 64, 15, 58, 8)
        draw_rect(tile, Color("7ae3c4") if i < previous else Color("426076"))

func chime(hz: int) -> AudioStreamWAV:
    var tone := AudioStreamWAV.new()
    tone.mix_rate = 22050
    tone.format = AudioStreamWAV.FORMAT_16_BITS
    var samples := PackedByteArray()
    samples.resize(4410)
    for i in 2205:
        samples.encode_s16(i * 2, int(18000 * sin(TAU * hz * i / 22050.0) * sin(PI * i / 2205.0)))
    tone.data = samples
    return tone
