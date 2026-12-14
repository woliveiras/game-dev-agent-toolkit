extends Label

signal finished
var sound := AudioStreamPlayer.new()
var animation: Tween

func _ready() -> void:
    hide()
    mouse_filter = Control.MOUSE_FILTER_IGNORE
    horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    vertical_alignment = VERTICAL_ALIGNMENT_CENTER
    add_theme_color_override("font_color", Color("ffce72"))
    add_theme_font_size_override("font_size", 36)
    add_child(sound)
    var wav := AudioStreamWAV.new()
    wav.mix_rate = 22050
    wav.format = AudioStreamWAV.FORMAT_16_BITS
    var samples := PackedByteArray()
    samples.resize(3 * 3300 * 2)
    for i in 9900:
        var pitch: float = [523.25, 659.25, 784.0][i / 3300]
        var phase := float(i % 3300) / 3300
        samples.encode_s16(i*2, int(5200 * sin(PI*phase) * sin(TAU*pitch*i/wav.mix_rate)))
    wav.data = samples
    sound.stream = wav

func cancel() -> void:
    if animation:
        animation.kill()
    sound.stop()
    hide()

func _draw() -> void:
    if text.is_empty():
        for offset in [-54, 0, 54]:
            var star := PackedVector2Array()
            var radius := 26.0 if offset == 0 else 17.0
            for i in 10:
                star.append(size/2 + Vector2(offset,0) + Vector2.UP.rotated(i*TAU/10)*radius*(1.0 if i%2==0 else 0.5))
            draw_colored_polygon(star, Color("ffce72"))

func play_record(stars := false) -> void:
    cancel()
    text = "" if stars else "Novo recorde!"
    size = Vector2(400, 60)
    position = Vector2((get_parent().size.x-size.x)/2, 20)
    pivot_offset = size/2
    show()
    var args := OS.get_cmdline_user_args()
    if not args.has("--mute"):
        sound.play()
    animation = create_tween()
    if not args.has("--reduce-motion"):
        scale = Vector2.ONE * 0.75
        animation.tween_property(self, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
    animation.tween_interval(0.65)
    animation.tween_callback(hide)
    animation.tween_callback(finished.emit)
