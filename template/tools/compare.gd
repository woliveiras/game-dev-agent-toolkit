extends SceneTree
## Compare decoded RGBA pixels. A transparent pixel's invisible RGB is ignored.

func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    var baseline := Image.load_from_file(args[0])
    var actual := Image.load_from_file(args[1])
    if baseline == null or actual == null or baseline.is_empty() or actual.is_empty():
        printerr("Could not decode both images.")
        quit(1)
        return
    baseline.convert(Image.FORMAT_RGBA8)
    actual.convert(Image.FORMAT_RGBA8)
    var size := baseline.get_size().max(actual.get_size())
    var diff := Image.create(size.x, size.y, false, Image.FORMAT_RGBA8)
    var tolerance := float(args[3]) / 255.0
    var changed := 0
    for y in range(size.y):
        for x in range(size.x):
            var mismatch := x >= baseline.get_width() or y >= baseline.get_height() or x >= actual.get_width() or y >= actual.get_height()
            var a := Color.BLACK
            if not mismatch:
                a = actual.get_pixel(x, y)
                var b := baseline.get_pixel(x, y)
                mismatch = abs(a.a - b.a) > tolerance
                if maxf(a.a, b.a) > 0.0:
                    mismatch = mismatch or maxf(absf(a.r - b.r), maxf(absf(a.g - b.g), absf(a.b - b.b))) > tolerance + 0.000001
            if mismatch:
                changed += 1
                diff.set_pixel(x, y, Color.MAGENTA)
            else:
                diff.set_pixel(x, y, Color(a.r * 0.25, a.g * 0.25, a.b * 0.25))
    if diff.save_png(args[2]) != OK:
        quit(1)
        return
    print("DIFF ", JSON.stringify({"changed": changed, "pixels": size.x * size.y, "same_size": baseline.get_size() == actual.get_size()}))
    quit(0)
