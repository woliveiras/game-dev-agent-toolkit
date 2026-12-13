extends SceneTree

const Slot = preload("save.gd")

func _init() -> void:
    var args := OS.get_cmdline_user_args()
    var result := {"error": "unknown study"}
    if args.size() and args[0] in ["load", "publish", "claim", "stage1"]:
        result = Slot.run(args)
    print(JSON.stringify(result))
    quit()
