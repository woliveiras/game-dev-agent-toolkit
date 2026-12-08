extends SceneTree
## Ask Godot to load resources and resolve import remaps and UID dependencies.

func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    var roots: Dictionary = JSON.parse_string(args[0])
    var errors: Array[String] = []
    var checked: Array[String] = []
    var required := {}
    var resource_types := ["tscn", "scn", "tres", "res", "gd", "gdshader", "gdshaderinc"]
    for directory in roots.production_roots:
        _walk("res://" + directory, resource_types, roots.development_roots, checked, errors)
    # Autoloads and main scene may live outside the configured roots.
    var main := str(ProjectSettings.get_setting("application/run/main_scene", ""))
    _trace_required("application/run/main_scene", main, roots.development_roots, required, errors)
    for property in ProjectSettings.get_property_list():
        if str(property.name).begins_with("autoload/"):
            var autoload_path := str(ProjectSettings.get_setting(property.name)).trim_prefix("*")
            _trace_required(property.name, autoload_path, roots.development_roots, required, errors)
    print("AUDIT ", JSON.stringify({"checked": checked, "required": required.keys(), "errors": errors}))
    quit(0)

func _walk(path: String, types: Array, dev_roots: Array, checked: Array[String], errors: Array[String]) -> void:
    var dir := DirAccess.open(path)
    if dir == null:
        return
    for folder in dir.get_directories():
        _walk(path.path_join(folder), types, dev_roots, checked, errors)
    for file in dir.get_files():
        if not file.get_extension().to_lower() in types:
            continue
        var resource := path.path_join(file)
        checked.append(resource)
        if ResourceLoader.load(resource) == null:
            errors.append("Cannot load " + resource)
            continue
        for dependency in ResourceLoader.get_dependencies(resource):
            # For a UID dependency, the optional final field is the fallback path.
            var fields := dependency.split("::")
            var target := fields[0]
            if fields.size() >= 3 and not fields[2].is_empty():
                target = fields[2]
            _check_dependency(resource, target, dev_roots, errors)

func _check_dependency(owner: String, path: String, dev_roots: Array, errors: Array[String]) -> void:
    if path.begins_with("uid://"):
        var uid := ResourceUID.text_to_id(path)
        if ResourceUID.has_id(uid):
            path = ResourceUID.get_id_path(uid)
    if path.is_empty() or not ResourceLoader.exists(path):
        errors.append("%s has a missing dependency: %s" % [owner, path])
    for directory in dev_roots:
        if path.begins_with("res://" + str(directory) + "/"):
            errors.append("%s depends on development resource %s" % [owner, path])

func _trace_required(owner: String, uri: String, dev_roots: Array, seen: Dictionary, errors: Array[String]) -> void:
    var path := uri
    if path.begins_with("uid://"):
        var uid := ResourceUID.text_to_id(path)
        if ResourceUID.has_id(uid):
            path = ResourceUID.get_id_path(uid)
    _check_dependency(owner, path, dev_roots, errors)
    if path in seen or not ResourceLoader.exists(path):
        return
    seen[path] = true
    for dependency in ResourceLoader.get_dependencies(path):
        var fields := dependency.split("::")
        var target := fields[0]
        if fields.size() >= 3 and not fields[2].is_empty():
            target = fields[2]
        _trace_required(path, target, dev_roots, seen, errors)
