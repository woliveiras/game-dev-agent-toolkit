extends Node2D

@export var scarf := Color("#4edbbc")
@export var star := false

func _draw() -> void:
    var palette := {
        "k": Color("#14152d"), "b": Color("#353966"), "i": Color("#5865a1"),
        "s": Color("#899fd1"), "g": Color("#ed983e"), "y": Color("#ffda72"),
        "w": Color("#fff1cc"), "o": Color("#96513c"), "a": scarf
    }
    var cells := [
        "........................",
        "....kk............kk....",
        "...kygkk........kkgyk...",
        "...kgibk.kkkkkk.kbigk...",
        "...kbiikkissssikkiibk...",
        "....kiissiiiiiissiik....",
        "...kbsbbbbbiibbbbbibk...",
        "..kibkkwwwwkkwwwwkkbik..",
        "..kbkwwwwwwwwwwwwwwkbk..",
        "..kbkwwkkwwwwwwkkwwkbk..",
        "..kbkwkykkwwwwkkykwkbk..",
        "..kbkwkkkkwyywkkkkwkbk..",
        "...kbwwkkwwggwwkkwwbk...",
        "....kbiwwwwoowwwwibk....",
        "..kkkkaaakkkkkkaaakk....",
        ".kaakaaaaaaaaaaaaaak....",
        ".kkkkaakkkkkkkkkaakk....",
        "...kikkibiiyiiiikkoik...",
        "..ksibkbiiyiiibkookibk..",
        "..kiibkbiiyiiikoggggbk..",
        "...kbkkbbbbbbbkoggkkk...",
        "....kkkkkkkkkkkkkkk.....",
        "......kyygk..kgyyk......",
        "......kkkkk..kkkkk......"
    ]
    for y in range(cells.size()):
        for x in range(cells[y].length()):
            var key: String = cells[y][x]
            if key != ".":
                draw_rect(Rect2(x - 12, y - 24, 1, 1), palette[key])
    if star:
        for p in [Vector2(4,-6),Vector2(3,-5),Vector2(4,-5),Vector2(5,-5),Vector2(4,-4)]:
            draw_rect(Rect2(p, Vector2.ONE), Color("#ffda72"))
