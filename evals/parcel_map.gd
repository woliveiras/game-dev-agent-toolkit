extends Control
## Presentation only. The room owns all route and scoring decisions.

const GOLD := Color("ffce72")
const MINT := Color("63e3c2")
const INK := Color("101c2a")
const PAPER := Color("f5f6ea")
const MUTED := Color("afc6d6")
const HOME := Vector2(116, 218)
const END := Vector2(784, 218)
const PATHS := {
    "short": [HOME, Vector2(190, 218), Vector2(247, 161), Vector2(653, 161), Vector2(710, 218), END],
    "long": [HOME, Vector2(190, 218), Vector2(265, 293), Vector2(377, 293),
        Vector2(419, 251), Vector2(481, 251), Vector2(523, 293), Vector2(635, 293), Vector2(710, 218), END]
}

var schedule := []
var capacity := 1
var expanded := false

func on_map(point: Vector2) -> Vector2:
    if expanded:
        return Vector2(point.x, 294 + (point.y - 218) * 1.65)
    return point

func route_points(id: String) -> PackedVector2Array:
    if schedule:
        return leg_points(mini(count, schedule.size()-1), id == "short")
    var points := PackedVector2Array(PATHS[id])
    if expanded:
        for i in points.size():
            points[i] = on_map(points[i])
    return points

var route := ""
var chosen := ""
var progress := 0.0
var energy := 1.0
var clock := 0.0
var count := 0
var best := -1
var comparison := ""
var finished := false

func parcel_position() -> Vector2:
    if route.is_empty():
        return on_map(HOME)
    var path := route_points(route)
    var length := 0.0
    for i in range(1, path.size()):
        length += path[i - 1].distance_to(path[i])
    var left := progress * length
    for i in range(1, path.size()):
        var segment: float = path[i - 1].distance_to(path[i])
        if left <= segment:
            return path[i - 1].lerp(path[i], left / segment)
        left -= segment
    return on_map(END)

func box(rect: Rect2, color: Color, radius := 10) -> void:
    var style := StyleBoxFlat.new()
    style.bg_color = color
    style.set_corner_radius_all(radius)
    draw_style_box(style, rect)

func label_at(x: float, y: float, text: String, font_size: int, color := PAPER) -> void:
    draw_string(ThemeDB.fallback_font, Vector2(x, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)

func poly(points: Array, color: Color) -> void:
    draw_colored_polygon(PackedVector2Array(points), color)

func bolt(p: Vector2, color: Color) -> void:
    poly([p+Vector2(1,-13), p+Vector2(-9,2), p+Vector2(-1,2), p+Vector2(-3,13),
        p+Vector2(9,-3), p+Vector2(2,-3)], color)

func parcel(p: Vector2) -> void:
    draw_circle(p, 26, INK, true, -1, true)
    var a := p + Vector2(-17,-9)
    var b := p + Vector2(17,-9)
    poly([a,p+Vector2(0,-18),b,p], Color("ffe6aa"))
    poly([a,p,p+Vector2(0,19),a+Vector2(0,19)], Color("f6ae57"))
    poly([p,b,b+Vector2(0,19),p+Vector2(0,19)], Color("d8763d"))
    draw_polyline([p+Vector2(-8,-14),p+Vector2(9,-5),p+Vector2(9,4)], PAPER, 4, true)

func battery(canvas: CanvasItem, origin: Vector2, factor: float, level: float) -> void:
    canvas.draw_set_transform(origin, 0, Vector2.ONE * factor)
    var style := StyleBoxFlat.new()
    style.bg_color = MUTED
    style.set_corner_radius_all(6)
    canvas.draw_style_box(style, Rect2(0,0,52,30))
    style.set_corner_radius_all(2)
    canvas.draw_style_box(style, Rect2(52,8,5,14))
    style.bg_color = INK
    style.set_corner_radius_all(4)
    canvas.draw_style_box(style, Rect2(3,3,46,24))
    if level > 0.01:
        style.bg_color = GOLD
        style.set_corner_radius_all(2)
        canvas.draw_style_box(style, Rect2(6,6,40*level,18))
    else:
        canvas.draw_line(Vector2(11,27),Vector2(41,3),GOLD,3,true)
    canvas.draw_set_transform(Vector2.ZERO)

func _draw() -> void:
    draw_rect(Rect2(0,0,900,640), INK)
    parcel(Vector2(50,49))
    label_at(88, 42, "ENTREGAS", 14, MUTED)
    label_at(88, 73, "%d / %d" % [count, schedule.size() if schedule else 2], 26)
    label_at(374, 42, "BATERIA", 14, MUTED)
    label_at(374, 73, "%d / %d" % [roundi(energy),capacity], 26)
    battery(self, Vector2(302,34), 1.0, energy/capacity)
    if expanded and not is_equal_approx(energy, roundf(energy)):
        label_at(445, 55 + fmod(energy,1.0) * 18, "−1", 22, GOLD)
    var center := Vector2(648,49)
    draw_circle(center,22,MINT,false,3,true)
    draw_line(center,center + Vector2.UP.rotated(clock * TAU / 10.0)*16,MINT,3,true)
    draw_circle(center,3,MINT)
    label_at(690,42,"TEMPO TOTAL",14,MUTED)
    label_at(690,73,("%d min" % int(clock)) if progress >= 1 or route == "" else
        ("%d:%02d min" % [int(clock),int(fmod(clock,1.0)*60)]),26)

    box(Rect2(26,99,848,398 if expanded else 246),Color("1c3442"),20)
    for x in range(48,860,24):
        for y in range(120,490 if expanded else 340,24):
            draw_circle(Vector2(x,y),1,Color("345462"))
    var trees := [68, 96, 130, 295, 319, 590, 764, 806, 829]
    if schedule.size() > 2:
        trees = [68, 829]
    elif schedule:
        trees = [68, 96, 130, 407, 435, 470, 764, 806, 829]
    for x in trees:
        for y in [135, 308]:
            var p := on_map(Vector2(x, y + x % 17 - 8))
            draw_line(p,p+Vector2.DOWN*8,INK,4)
            poly([p+Vector2(-9,2),p+Vector2(0,-16),p+Vector2(9,2)],Color("39786e"))
            poly([p+Vector2(-6,-6),p+Vector2(0,-21),p+Vector2(6,-6)],Color("529783"))
    if schedule:
        draw_challenge()
        return
    var active := chosen if chosen != "" else route
    for name in ["long","short"]:
        var color := GOLD if name == "short" else MINT
        if active != "" and active != name:
            color = color.lerp(INK, 0.52)
        var path := route_points(name)
        draw_polyline(path,INK,18,true)
        draw_polyline(path,color,10 if active == name else 6,true)
    if not finished:
        bolt(on_map(Vector2(403,132)),GOLD)
        label_at(423,168 if expanded else 138,"Atalho",17,GOLD)
        label_at(386,474 if expanded else 326,"Caminho longo",17,MINT)
    for p in [on_map(HOME),on_map(END)]:
        draw_circle(p,29,INK)
        draw_circle(p,28,PAPER,false,3,true)
    draw_line(on_map(END)+Vector2(-7,13), on_map(END)+Vector2(-7,-13), PAPER,3)
    poly([on_map(END)+Vector2(-6,-13),on_map(END)+Vector2(14,-6),on_map(END)+Vector2(-6,1)],MINT)
    label_at(88,346 if expanded else 270,"Origem",15,MUTED)
    label_at(755,346 if expanded else 270,"Destino",15,MUTED)
    parcel(parcel_position())
    if finished and not expanded:
        box(Rect2(194,126,512,190), INK,18)
        label_at(233,169,"DUAS ENTREGAS CONCLUÍDAS",16,MINT)
        label_at(232,228,"%d min" % int(clock),46)
        var result_color := MINT if "menos" in comparison else GOLD
        label_at(233,279,comparison if comparison != "" else "Jogue de novo para comparar seu tempo.",19,result_color)

func leg_points(leg: int, short: bool) -> PackedVector2Array:
    var width := 716.0 / schedule.size()
    var x := 92 + leg * width
    var cost: int = schedule[leg][int(short)]
    var y := 296 + (-1 if short else 1) * (22 + cost * 19)
    return PackedVector2Array([Vector2(x,296), Vector2(x+width*0.18,y), Vector2(x+width*0.82,y), Vector2(x+width,296)])

func draw_challenge() -> void:
    var width := 716.0 / schedule.size()
    for leg in schedule.size():
        var x := 92 + leg * width
        var tint := PAPER if count == leg else MUTED
        label_at(x+width/2-46, 138, "Entrega %d" % (leg+1), 18, tint)
        for short in [false, true]:
            var path := leg_points(leg, short)
            var color := GOLD if short else MINT
            if count > leg:
                color = color.lerp(INK, 0.6)
            draw_polyline(path, INK, 16, true)
            draw_polyline(path, color, 8 if count == leg else 5, true)
            var cost: int = schedule[leg][int(short)]
            for i in cost:
                var spot := path[1].lerp(path[2], (i + 1.0)/(cost + 1))
                draw_circle(spot, 8, INK)
                draw_circle(spot, 5, color)
            if short:
                bolt(Vector2(x+width/2,path[1].y-26), GOLD)
        draw_circle(Vector2(x,296), 26, INK)
        draw_circle(Vector2(x,296), 24, tint, false, 3, true)
    draw_circle(Vector2(808,296), 26, INK)
    draw_line(Vector2(803,310),Vector2(803,282),PAPER,3)
    poly([Vector2(803,282), Vector2(824,288), Vector2(803,295)],MINT)
    if count < schedule.size():
        parcel(parcel_position() if route != "" and progress < 1 else Vector2(92+count*width,296))
