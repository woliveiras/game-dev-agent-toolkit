extends RefCounted

func accepts(data: Dictionary) -> bool:
    return data.get("schema") == 1 and data.has("coins") and data.has("level")
