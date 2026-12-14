extends SceneTree
# Loaded only after the archived runtime has been mounted.
func _initialize():
    var args = OS.get_cmdline_user_args()
    if not ProjectSettings.load_resource_pack(args[0]):
        quit(2)
        return
    if args[1] == "source":
        root.add_child(load("res://upgrade.gd").new())
        return
    var folder = args[2]
    var store = load("res://scripts/state/progress_store.gd").new(folder.path_join("progress.json"))
    var prefs = load("res://scripts/state/ui_preferences.gd").new(folder.path_join("settings.cfg"))
    var game = load("res://scripts/state/game_service.gd").new(store)
    var opened = game.open()
    if not opened.ok:
        print("PROFILE ",JSON.stringify({"opened":false, "reason":opened.reason}))
        quit()
        return
    var report = {"opened":true,"profile":game.profile(),"state":game.session_state(),"preferences":prefs.load_snapshot()}
    if args[1] == "retry":
        var retry = game.swap(3,4,0,"upgrade-confirmed-move")
        report["retry"] = [retry.ok,retry.accepted,retry.reason]
        report["stable"] = game.profile() == report.profile and game.session_state() == report.state
    elif args[1] == "advance":
        var pair = load("res://upgrade.gd").new()
        var cells = pair._next_pair(game.session_state())
        pair.free()
        if cells.is_empty():
            quit(3)
            return
        var operation = "post-migration-move"
        var revision = game.profile().revision
        var move = game.swap(cells[0],cells[1],revision,operation)
        report["move"] = [move.ok,move.accepted]
        report["profile"] = game.profile()
        report["state"] = game.session_state()
        var repeat = game.swap(cells[0],cells[1],revision,operation)
        report["retry"] = [repeat.ok,repeat.accepted,repeat.reason]
        report["stable"] = game.profile() == report.profile and game.session_state() == report.state
    print("PROFILE ",JSON.stringify(report,"",true,true))
    quit()
