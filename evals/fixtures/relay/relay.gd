extends Control

var costs: Array
var limit: int
var flare: int
var leg: int
var elapsed: int

func _ready() -> void:
    $Walk.pressed.connect(move.bind(0))
    $Signal.pressed.connect(move.bind(1))
    $Retry.pressed.connect(retry)
    start("harbor", "east")

func start(mission: String, wind: String) -> void:
    var data = JSON.parse_string(FileAccess.get_file_as_string("res://" + mission + ".json"))
    costs = data[wind]
    limit = int(data.limit)
    retry()

func retry() -> void:
    flare = 1
    leg = 0
    elapsed = 0
    refresh()

func move(action: int) -> void:
    if leg >= costs.size() or flare < action:
        return
    elapsed += int(costs[leg][action])
    flare -= action
    leg += 1
    refresh()

func refresh() -> void:
    var done := leg == costs.size()
    $Walk.disabled = done
    $Signal.disabled = done or flare == 0
    $Retry.disabled = not done
    $Route.text = str(costs) + " / " + str(limit)
    $Status.text = ("Arrived" if elapsed <= limit else "Late") if done else "Cross"
