extends SceneTree

const Economy = preload("economy.gd")
const Slot = preload("save.gd")

func _init() -> void:
    var args := OS.get_cmdline_user_args()
    var result: Variant = {"error": "unknown study"}
    if args.size() and args[0] in ["load", "publish", "claim", "stage1"]:
        result = Slot.run(args)
    elif args.size() == 2 and args[0] == "economy":
        result = Economy.new().sweep(args[1])
    elif args.size() == 2 and args[0] == "play":
        result = Economy.new().play(args[1].split(","))
    elif args.size() == 2 and args[0] == "courier":
        result = preload("courier.gd").new().replay(args[1])
    elif args.size() in [3, 4] and args[0] == "graph":
        var graph = preload("graph.gd")
        result = graph.run(args[1].to_int(), args[2], args[3] if args.size() == 4 else graph.VERSION)
    elif args.size() == 2 and args[0] == "market":
        result = preload("market.gd").study(args[1].ends_with("resume"), args[1].begins_with("variable"))
    elif args.size() == 2 and args[0] == "knowledge":
        result = preload("knowledge.gd").new().study(args[1])
    elif args.size() == 2 and args[0] == "favor":
        result = preload("favor.gd").new().study(args[1])
    print(JSON.stringify(result))
    quit()
