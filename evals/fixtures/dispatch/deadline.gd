extends RefCounted

const LIMIT := 5

static func verdict(count: int, minutes: int) -> String:
    if count < 2:
        return "In transit"
    return "On time" if minutes <= LIMIT else "Late"
