extends SceneTree

func _initialize():
    var args = OS.get_cmdline_user_args()
    if not ProjectSettings.load_resource_pack(args[0]):
        quit(2)
        return
    var script = load("res://scripts/domain/shopping_session.gd")
    var session = script.new()
    var event = {"kind":"traffic","interval_ms":12000,"remaining_ms":12000,"cells":[21],"cycles_left":4,"phase":0}
    session.configure({"id":"signal","width":7,"pool":["A","B","C","D","E"],"targets":{"A":9999},"score_target":0,"moves":20,"allow_purchased_bonuses":true,"board_event":event},73,"probe")
    var state = session.get_state()
    for i in 49:
        state.board[i] = "tile-%d" % i
    for i in [0,2,8]:
        state.board[i]="A"
    state.board[1]="B"
    for i in [21,23,29]:
        state.board[i]="D"
    for phase in [1,0]:
        state.board_event.phase=phase
        session.restore(state.duplicate(true))
        var preview = session.preview_swap(22,29)
        var move = session.try_swap(22,29)
        print(JSON.stringify({"closed":phase==1,"preview":preview.accepted,"accepted":move.accepted,"unchanged":session.get_state()==state}))
    quit()
