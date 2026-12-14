extends "probe_commit.gd"

func run() -> void:
    root.size = Vector2i(900,640)
    change_scene_to_file("res://main.tscn")
    await scene_changed
    await process_frame
    room = current_scene
    if not room.has_method("change_challenge"):
        printerr("Missing district mode")
        quit(1)
        return
    tap(room.resume)
    var state = room.owner_state
    var best := [9,11,5,6,14,11]
    var winners := [2,5,2,3,8,9]
    for i in 6:
        var n: int = state.schedule.size()
        expect(n == [3,4,2,3,4,4][i], "Wrong delivery count")
        expect(state.charge == 1+i%2 and room.map.best == -1, "Wrong capacity or carried score")
        var optimal := []
        var minimum := 100
        for mask in (1 << n):
            var cost := 0
            var spent := 0
            for j in n:
                var shortcut := (mask >> j) & 1
                cost += state.schedule[j][shortcut]
                spent += shortcut
            if spent > state.charge:
                continue
            if cost < minimum:
                minimum = cost
                optimal.clear()
            if cost == minimum:
                optimal.append(mask)
        expect(optimal == [winners[i]] and minimum == best[i], "Unexpected tie or alternative strategy")
        key(KEY_S)
        room.advance(0.25)
        key(KEY_P)
        room.advance(5.0)
        expect(room.map.count == 0, "Pause leaked")
        key(KEY_R)
        expect(state.charge == 1+i%2, "Lost battery on restart")
        for leg in n:
            key(KEY_S if winners[i] & (1<<leg) else KEY_L)
            room.advance(5.0)
            expect(room.map.finished == (leg == n-1), "Incorrect finish")
        expect(room.map.best == best[i] and state.charge == 0, "Incorrect optimum")
        key(KEY_R)
        expect(state.charge == 1+i%2 and room.map.best == best[i], "Retry changed rules")
        for leg in n:
            key(KEY_L)
            room.advance(5.0)
        expect(room.map.best == best[i] and not room.new_record, "Slower replay replaced record")
        await process_frame
        await process_frame
        tap(room.next_button)
    expect(room.challenge == 0 and room.map.best == 9, "Cycle lost best time")
    quit(1 if errors else 0)
