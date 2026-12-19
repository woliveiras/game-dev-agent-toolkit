extends Control

var charge := 1
var sent := 0
var cues: Dictionary
var prompts := 0

func _ready() -> void:
    cues = JSON.parse_string(FileAccess.get_file_as_string("res://cues.json"))
    for button in [$Send, $Reset]:
        button.focus_mode = Control.FOCUS_ALL if cues.keyboard else Control.FOCUS_NONE
    $Send.pressed.connect(send)
    $Reset.pressed.connect(reset)
    refresh("ready", Color.SKY_BLUE)

func refresh(key: String, color: Color) -> void:
    $Lamp.color = color
    $Status.text = cues[key]

func send() -> void:
    prompts += 1
    var ok := charge > 0
    if ok:
        charge -= 1
        sent += 1
    refresh("sent" if ok else "empty", Color.GREEN if ok else Color.RED)
    var tone := AudioStreamWAV.new()
    tone.mix_rate = 8000
    var samples := PackedByteArray()
    for i in range(800):
        samples.append(int(110 * sin(TAU * (660 if ok else 220) * i / 8000.0)))
    tone.data = samples
    $Tone.stream = tone
    $Tone.play()

func reset() -> void:
    charge = 1
    refresh("ready", Color.SKY_BLUE)
