"""Catalog coverage, metadata and production boundary checks."""
from pathlib import Path
import re


ASSET_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".bmp", ".tga", ".ktx",
                  ".wav", ".ogg", ".mp3", ".ttf", ".otf", ".woff", ".woff2",
                  ".tres", ".res", ".gdshader", ".glb", ".gltf"}
IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9_-]*\Z")


def local_path(root, uri):
    """Reject absolute paths, traversal, and symlinks escaping the project."""
    if not isinstance(uri, str) or not uri.startswith("res://"):
        raise ValueError(f"Expected a res:// path, got {uri!r}.")
    relative = Path(uri[6:])
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"Invalid project resource: {uri}")
    target = (root / relative).resolve()
    target.relative_to(root)
    return target


def inventory(root, folders, extensions):
    found = set()
    for folder in folders:
        directory = local_path(root, "res://" + folder)
        found.update("res://" + p.relative_to(root).as_posix()
                     for p in directory.rglob("*")
                     if p.is_file() and p.suffix.lower() in extensions)
    return found


def catalog_checks(root, catalog, policy, coverage=False):
    errors, items = [], []
    for group in ("assets", "components", "screens", "labs"):
        rows = catalog.get(group)
        if not isinstance(rows, list):
            raise ValueError(f"Expected list in catalog.{group}")
        ids = set()
        for row in rows:
            key = row["id"]
            items.append(f"{group}/{key}")
            if not IDENTIFIER.fullmatch(key) or key in ids:
                errors.append(f"{group}: invalid or duplicate ID {key!r}")
            ids.add(key)
            keys = ["scene"]
            if group == "assets":
                keys += ["path", "lab"]
                if not coverage:
                    for field in ("name", "category", "author", "license", "source",
                                  "provenance", "tool", "validation", "human_review"):
                        value = row.get(field)
                        if field == "human_review" and isinstance(value, dict) and value.get("status"):
                            continue
                        if not isinstance(value, str) or not value.strip():
                            errors.append(f"Asset {key}: missing {field}")
                    allowed = policy["license_allowlist"]
                    if allowed and row.get("license") not in allowed:
                        errors.append(f"Asset {key}: license outside project allowlist")
            for field in keys:
                if not local_path(root, row[field]).is_file():
                    errors.append(f"{group}/{key}: missing {field} {row[field]}")
    if coverage:
        labs = {lab["scene"] for lab in catalog["labs"]}
        for lab in catalog["labs"]:
            scenarios = lab.get("scenarios", [])
            ids = [row["id"] for row in scenarios]
            if len(set(ids)) != len(ids) or not all(IDENTIFIER.fullmatch(key) for key in ids):
                errors.append(f"{lab['id']}: invalid or duplicate scenario IDs")
            for row in scenarios:
                if not local_path(root, row["scene"]).is_file():
                    errors.append(f"{lab['id']}: missing scenario scene {row['scene']}")
        for asset in catalog["assets"]:
            if asset["lab"] not in labs:
                errors.append(f"Asset {asset['id']} references an unregistered lab")
        registered = {a["path"] for a in catalog["assets"]}
        for path in sorted(inventory(root, policy["asset_roots"], ASSET_SUFFIXES) - registered):
            errors.append(f"Unregistered asset: {path}")
        scenes = {c["scene"] for c in catalog["components"]}
        for path in sorted(inventory(root, policy["component_roots"], {".tscn", ".scn"}) - scenes):
            errors.append(f"Component without stories: {path}")
        for row in catalog["components"] + catalog["screens"]:
            stories = row.get("stories", [])
            ids = [s.get("id", "") for s in stories]
            if not ids or len(ids) != len(set(ids)) or not all(IDENTIFIER.fullmatch(s) for s in ids):
                errors.append(f"{row['id']}: missing stories or invalid story IDs")
            missing = set(row.get("required_states", [])) - set(ids)
            if missing:
                errors.append(f"{row['id']}: missing story states {sorted(missing)}")
    if not items:
        errors.append("The catalog has no entries to validate.")
    return items, errors


def script_boundaries(root, policy, game_dependencies):
    errors = []
    # ResourceLoader resolves serialized dependencies. This additionally catches
    # script-only load() and FileAccess literals which are not exported dependencies.
    scripts = inventory(root, policy["production_roots"], {".gd", ".cs"})
    scripts.update(uri for uri in game_dependencies if Path(uri).suffix.lower() in {".gd", ".cs"})
    for path in sorted(scripts):
        source = local_path(root, path).read_text(encoding="utf-8")
        for dev_dir in policy["development_roots"]:
            if re.search(r"""["']res://""" + re.escape(dev_dir) + "/", source):
                errors.append(f"{path} references development directory {dev_dir}/")
    return errors


def review_items(root, catalog):
    """Bind approvals to source bytes so a replacement returns to review."""
    import hashlib

    pending = []
    for asset in catalog["assets"]:
        review = asset.get("human_review", "pending")
        digest = hashlib.sha256(local_path(root, asset["path"]).read_bytes()).hexdigest()
        if (not isinstance(review, dict) or review.get("status") != "approved"
                or not str(review.get("reviewer", "")).strip() or review.get("sha256") != digest):
            pending.append(f"Asset {asset['id']} needs review ({digest})")
        for field in ("license", "provenance"):
            value = asset.get(field)
            if not isinstance(value, str) or value.strip().lower() in {"", "unknown"}:
                pending.append(f"Asset {asset['id']} has unknown {field}")
    for change in catalog.get("reviews", []):
        path = local_path(root, change["path"])
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if change.get("sha256") != digest or not str(change.get("reviewer", "")).strip():
            pending.append(f"Review {change['reason']}: {change['path']} ({digest})")
    return pending
