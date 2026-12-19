"""Install and update editable project snapshots without taking ownership of user files."""

from contextlib import contextmanager
from dataclasses import dataclass
import fcntl
import hashlib
import json
import os
import re
from pathlib import Path
import tempfile


MANIFEST = ".game-dev/manifest.json"
SKILLS = ("game-asset-development", "setup-game", "game-video-reference", "game-docs", "game-planner")
CODEX_ENTRY = ".agents/skills/game-dev/SKILL.md"
CODEX_DEPENDENCIES = (
    ".agents/skills/game-docs/SKILL.md",
    ".agents/skills/game-docs/references/record.md",
    ".agents/skills/game-planner/SKILL.md",
    ".agents/skills/game-planner/references/slice.md",
    ".agents/skills/game-planner/references/playtest.md",
)
AGENTS = {
    "codex": "AGENTS.md",
    "claude": "CLAUDE.md",
    "gemini": "GEMINI.md",
    "copilot": ".github/copilot-instructions.md",
    "cursor": "AGENTS.md",
    "opencode": "AGENTS.md",
}
MARKERS = {
    **{path: (b"<!-- game-dev-toolkit:begin -->", b"<!-- game-dev-toolkit:end -->")
       for path in AGENTS.values()},
    ".gitignore": (b"# game-dev-toolkit:begin", b"# game-dev-toolkit:end"),
}
IGNORED = {".godot", ".git", ".game-dev", "__pycache__", ".DS_Store"}


class Conflict(ValueError):
    """The operation requires a decision about existing content."""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_file(root, name):
    """Reject directory aliases, including dangling links, before reading or writing."""
    parts = Path(name).parts
    parent = root
    for part in parts[:-1]:
        parent /= part
        if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
            raise Conflict(f"{name}: incompatible parent {parent.name}")
    path = root / name
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise Conflict(f"{name}: expected a regular file")
    return path.read_bytes() if path.exists() else None


EXAMPLE_ROOTS = ("assets", "entities", "scenes", "ui", "systems")


def files_in(folder):
    if not folder.is_dir():
        raise Conflict(f"Missing distribution directory: {folder.name}")
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder)
        if set(relative.parts) & IGNORED or path.suffix == ".pyc":
            continue
        if path.is_file():
            yield relative.as_posix(), path


def project_files(source, demo, existing, agents=()):
    files = dict(files_in(source / "template"))
    if not demo:
        # Keep the labs' styling private to the harness. A game's own UI and
        # settings remain under its control, including in an adopted project.
        common = {}
        for name, path in files.items():
            if name.startswith("tests/visual/baseline/"):
                continue
            if name.startswith("ui/themes/"):
                common["playgrounds/themes/" + name[len("ui/themes/"):]] = path
            elif name.split("/")[0] not in EXAMPLE_ROOTS and name not in (
                "playgrounds/gameplay.gd", "playgrounds/gameplay.gd.uid",
                "playgrounds/performance.gd", "playgrounds/performance.gd.uid",
            ):
                common[name] = path
        common.update(files_in(source / "starter"))
        if existing:
            common.pop("scenes/main.tscn", None)
        files = common
    for skill in SKILLS:
        for name, path in files_in(source / "skills" / skill):
            files[f".agents/skills/{skill}/{name}"] = path
    if "codex" in agents:
        files[CODEX_ENTRY] = source / "adapters/codex/game-dev/SKILL.md"
    guide = source / "docs/validation.md"
    if guide.is_file():
        files["docs/development/validation.md"] = guide
    for agent in agents:
        if AGENTS[agent] != "AGENTS.md":
            files[AGENTS[agent]] = source / "toolkit/agent-instructions.md"
    return files.items()


def starter_content(relative, data):
    if relative == "playgrounds/catalog.json":
        catalog = json.loads(data)
        for group in ("assets", "components", "screens", "reviews"):
            catalog[group] = []
        return (json.dumps(catalog, indent=2) + "\n").encode()
    if relative == "tools/validation.json":
        policy = json.loads(data)
        policy["visual"]["cases"] = []
        return (json.dumps(policy, indent=2) + "\n").encode()
    if relative.startswith("playgrounds/") and relative.endswith(".gd"):
        return data.replace(b"res://ui/themes/", b"res://playgrounds/themes/")
    return data


def existing_layout(relative, data):
    """Keep bundled examples out of the existing game's shipping directories."""
    if Path(relative).suffix in {".tscn", ".gd", ".tres", ".json", ".import"}:
        for folder in EXAMPLE_ROOTS:
            prefix = f"res://{folder}/".encode()
            data = data.replace(prefix, f"res://playgrounds/demo/{folder}/".encode())
    if relative.split("/")[0] in EXAMPLE_ROOTS:
        if relative.endswith(".import"):
            # Godot keys imported cache names by the MD5 of the resource URI.
            original = relative[:-len(".import")]
            old_key = hashlib.md5(("res://" + original).encode()).hexdigest().encode()
            new_key = hashlib.md5(("res://playgrounds/demo/" + original).encode()).hexdigest().encode()
            data = data.replace(old_key, new_key)
        relative = "playgrounds/demo/" + relative
    return relative, data


def rules_block(name, current, desired, previous, accept_merge):
    start, end = MARKERS[name]
    block = start + b"\n" + desired.rstrip(b"\r\n") + b"\n" + end
    current = current or b""
    if start not in current and end not in current and previous is None:
        gap = b"" if not current else (b"\n" if current.endswith(b"\n") else b"\n\n")
        return current + gap + block + b"\n", digest(block), False
    if current.count(start) != 1 or current.count(end) != 1 or current.index(start) >= current.index(end):
        raise Conflict(f"{name}: missing or ambiguous managed block")
    first = current.index(start)
    last = current.index(end) + len(end)
    old_block = current[first:last]
    if previous is None:
        raise Conflict(f"{name}: found a managed block without an installation record")
    if digest(old_block) not in (previous, digest(block)):
        if digest(block) == previous or accept_merge:
            return current, digest(block), True
        raise Conflict(f"{name}: both the managed block and the toolkit changed")
    return current[:first] + block + current[last:], digest(block), False


@dataclass
class Change:
    name: str
    before: object
    after: bytes
    mode: int


def atomic_write(path, data, mode, create):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stage:
        temp = Path(stage.name)
        try:
            stage.write(data)
            stage.flush()
            os.fchmod(stage.fileno(), mode)
            if create:
                os.link(temp, path)
            else:
                os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


@contextmanager
def directory_lock(directory):
    descriptor = os.open(directory, os.O_RDONLY)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        os.close(descriptor)


def apply_plan(root, changes):
    applied = []
    try:
        for change in changes:
            if read_file(root, change.name) != change.before:
                raise Conflict(f"{change.name}: changed during setup; retry")
            atomic_write(root / change.name, change.after, change.mode, change.before is None)
            applied.append(change)
    except (OSError, ValueError):
        for change in reversed(applied):
            path = root / change.name
            if read_file(root, change.name) == change.after:
                if change.before is None:
                    path.unlink()
                else:
                    atomic_write(path, change.before, change.mode, False)
        raise


def version_key(value):
    """Compare release precedence, including legacy major.minor installations."""
    identifier = r"[0-9A-Za-z-]+"
    sequence = rf"{identifier}(?:[.]{identifier})*"
    match = re.fullmatch(
        rf"([0-9]+[.][0-9]+(?:[.][0-9]+)?)(?:-({sequence}))?(?:[+]({sequence}))?",
        value, re.ASCII) if isinstance(value, str) else None
    if not match:
        raise Conflict("Invalid toolkit version. Check VERSION and restore a valid installation manifest.")
    core = match[1].split(".")
    suffix = match[2].split(".") if match[2] else []
    if any(len(part) > 1 and part.startswith("0") and part.isdigit() for part in core + suffix):
        raise Conflict("Invalid toolkit version with leading zeros")
    # Compare digit strings by length first to avoid integer size limits.
    def number(part):
        return len(part), part
    return (tuple(number(part) for part in (core + ["0"])[:3]), not suffix,
            tuple((0, number(part)) if part.isdigit() else (1, part) for part in suffix))


def check_versions(version, state):
    available = version_key(version)
    if not state:
        return
    skills = state.get("skill_versions")
    if not isinstance(skills, dict) or not skills:
        raise Conflict(f"{MANIFEST}: invalid skill versions. Restore a verified manifest.")
    for installed in (state.get("toolkit_version"), state.get("template_version"), *skills.values()):
        if version_key(installed) > available:
            raise Conflict(f"Refusing downgrade from installed version {installed} to {version}. "
                           "Use a matching or newer toolkit and preview the update again.")


def load_manifest(data):
    if data is None:
        return {}
    try:
        state = json.loads(data)
        if (type(state["schema"]) is int and state["schema"] == 1 and state["mode"] in ("new", "existing")
                and isinstance(state["name"], str) and isinstance(state["files"], dict)
                and isinstance(state.get("agents", []), list)
                and all(agent in AGENTS for agent in state.get("agents", []))
                and isinstance(state["preserved"], list) and isinstance(state.get("demo", True), bool)):
            return state
    except (ValueError, KeyError, TypeError):
        pass
    raise Conflict(f"{MANIFEST}: unsupported or invalid installation manifest")


def check_directory(directory, entry):
    target = directory/"game-dev"
    if target != entry.parent and (target.exists() or target.is_symlink()):
        raise Conflict(f"{target} already exists")
    if not directory.is_dir():
        return
    for root, dirs, files in os.walk(directory, onerror=raise_error):
        if "SKILL.md" in files:
            path = Path(root)/"SKILL.md"
            dirs.clear()
            if path == entry:
                continue
            header = path.read_text(encoding="utf-8", errors="replace").split("\n---", 1)[0]
            if re.search(r"""(?m)^name:\s*['"]?game-dev['"]?\s*(?:#.*)?$""", header):
                raise Conflict(f"{path} already declares game-dev")


def raise_error(error):
    raise error


def check_shortcut(game):
    entry = game / CODEX_ENTRY
    for parent in (game, *game.parents):
        check_directory(parent/".agents/skills", entry)
        if (parent/".git").exists():
            break
    home = Path.home()
    check_directory(home/".agents/skills", entry)
    check_directory(Path(os.environ.get("CODEX_HOME") or home/".codex")/"skills", entry)


def inspect_agents(root, check=False):
    state = load_manifest(read_file(root, MANIFEST))
    if not state:
        raise Conflict("No toolkit manifest. Initialize the game first.")
    selected = state.get("agents", [])
    print("Universal: AGENTS.md + .agents/skills/")
    for name, path in sorted(AGENTS.items()):
        print(f"{name}: {path} ({'enabled' if name in selected else 'available'})")
    if not check:
        return 0
    print("Checking project files and shortcut name collisions. Automatic discovery and model capabilities are unverified.")
    issues = []
    paths = {"AGENTS.md", *(AGENTS[a] for a in selected)}
    paths.update(f".agents/skills/{skill}/SKILL.md" for skill in SKILLS)
    paths.update(path for path in state["files"] if path.startswith(".agents/skills/")
                 and ".." not in Path(path).parts)
    if "codex" in selected:
        paths.add(CODEX_ENTRY)
        paths.update(CODEX_DEPENDENCIES)
        read_file(root, CODEX_ENTRY)
        check_shortcut(root)
    for path in sorted(paths):
        data = read_file(root, path)
        if not data or not data.strip():
            issues.append(f"{path}: missing or empty")
        elif path == CODEX_ENTRY and digest(data) != state["files"].get(path):
            issues.append(f"{path}: modified or unmanaged shortcut")
        elif path in MARKERS:
            start, end = MARKERS[path]
            if data.count(start) != 1 or data.count(end) != 1 or data.index(start) >= data.index(end):
                issues.append(f"{path}: missing or ambiguous managed block")
            elif path != "AGENTS.md" and b"AGENTS.md" not in data.split(start)[1].split(end)[0]:
                issues.append(f"{path}: missing AGENTS.md reference")
        print(f"Checked {path}")
    if issues:
        raise Conflict("\n".join(issues))
    if "codex" in selected:
        print("Codex session shortcut: $game-dev resume")
        entry = read_file(root, CODEX_ENTRY)
        for task in ("prototype", "playtest", "handoff"):
            if f"- `{task}`".encode() in entry:
                print(f"Codex session shortcut: $game-dev {task}")
    return 0


def project_plan(source, root, name, existing, update, accept_merged, demo, agents, profiles_only):
    previous_bytes = read_file(root, MANIFEST)
    state = load_manifest(previous_bytes)
    version = (source / "VERSION").read_text().strip()
    check_versions(version, state)
    include_codex = not profiles_only or "codex" in agents
    agents = sorted(set(state.get("agents", [])).union(agents))
    if not set(agents).issubset(AGENTS):
        raise Conflict("Unknown agent profile")
    if state:
        # Installations predating opt-in demos always shipped the field survey.
        if demo and not state.get("demo", True):
            raise Conflict("This project uses the minimal starter. Choose a new directory for the demo.")
        demo = state.get("demo", True)
    if (update or profiles_only) and not state:
        raise Conflict("Update needs an installed project. Use init to inspect this directory.")
    project_settings = read_file(root, "project.godot")
    if existing and project_settings is None:
        raise Conflict("--existing needs a project.godot in the target directory")
    mode = state.get("mode") or ("existing" if project_settings is not None else "new")
    if mode == "existing" and project_settings is None:
        raise Conflict("The existing project's project.godot is missing")
    if project_settings is not None and not any(
        line.strip().replace(b" ", b"") == b"config_version=5" for line in project_settings.splitlines()
    ):
        raise Conflict("Expected a Godot 4 project (config_version=5). Check the project root.")
    project_name = state.get("name", name or root.name)
    if name and (not name.strip() or any(ord(c) < 32 for c in name)):
        raise Conflict("Choose a non-empty project name without control characters")
    if name and state and project_name != name:
        raise Conflict("Project already initialized. Change its name in project.godot.")
    owned = state.get("files", {})
    preserved = set(state.get("preserved", []))
    hashes = owned.copy() if profiles_only else {}
    changes = []
    actions = []
    conflicts = []
    accepted = set()
    if include_codex and "codex" in agents:
        entry = read_file(root, CODEX_ENTRY)
        if entry is None and CODEX_ENTRY not in owned and (root / CODEX_ENTRY).parent.exists():
            raise Conflict("Existing game-dev directory. Preserve the local shortcut before adding Codex.")
        check_shortcut(root)
        for dependency in CODEX_DEPENDENCIES:
            if profiles_only or dependency in owned or dependency in preserved:
                if not (read_file(root, dependency) or b"").strip():
                    raise Conflict(f"{dependency}: restore the local resource before enabling the shortcut")
    for relative, source_path in project_files(source, demo, mode == "existing", agents):
        if profiles_only and relative == CODEX_ENTRY and not include_codex:
            continue
        if profiles_only and relative != CODEX_ENTRY and (relative not in AGENTS.values() or relative == "AGENTS.md"):
            continue
        desired = source_path.read_bytes()
        if not demo:
            desired = starter_content(relative, desired)
        elif mode == "existing":
            relative, desired = existing_layout(relative, desired)
        local = read_file(root, relative)
        previous = owned.get(relative)
        if relative in preserved or (mode == "existing" and relative == "project.godot"):
            preserved.add(relative)
            continue
        if relative == "project.godot":
            setting = b"config/name=" + json.dumps(project_name, ensure_ascii=False).encode()
            desired = re.sub(rb"^config/name=.*$", lambda _: setting, desired, count=1, flags=re.MULTILINE)
        if relative in MARKERS:
            try:
                desired, hashes[relative], kept = rules_block(relative, local, desired, previous,
                                                             relative in accept_merged)
                if kept:
                    actions.append(f"Keep local change {relative}")
                    if hashes[relative] != previous:
                        accepted.add(relative)
            except Conflict as err:
                conflicts.append(str(err))
                continue
        elif relative == CODEX_ENTRY and local == desired:
            # An identical standalone prototype can join managed profile updates.
            hashes[relative] = digest(desired)
        elif local is not None and not previous:
            if relative in ("README.md", "export_presets.cfg") or local == desired:
                preserved.add(relative)
                actions.append(f"Preserve {relative}")
                continue
            conflicts.append(f"{relative}: existing file differs from the template")
            continue
        else:
            hashes[relative] = digest(desired)
            if previous and local != desired and (local is None or digest(local) != previous):
                if hashes[relative] == previous:
                    actions.append(f"Keep local change {relative}")
                    continue
                if relative in accept_merged and local is not None:
                    accepted.add(relative)
                    actions.append(f"Keep merged file {relative}")
                    continue
                conflicts.append(f"{relative}: both the project and the toolkit changed")
                continue
        if local != desired:
            permissions = (root / relative).stat().st_mode if local is not None else source_path.stat().st_mode
            changes.append(Change(relative, local, desired, permissions & 0o777))
            actions.append(f"{'Create' if local is None else 'Update'} {relative}")

    for relative in sorted(accept_merged - accepted):
        conflicts.append(f"{relative}: no locally merged upgrade conflict at this path")
    if conflicts:
        raise Conflict("\n".join(conflicts))
    for relative in sorted(set(owned) - set(hashes)):
        actions.append(f"Release ownership of {relative}; keep local content")
    manifest = {
        "schema": 1, "toolkit_version": version, "template_version": version,
        "skill_versions": {skill: version for skill in SKILLS}, "engine": "godot",
        "name": project_name, "mode": mode, "demo": demo, "agents": agents,
        "features": ["skills", "developer-hub", "playgrounds", "quality-gates"],
        "files": hashes, "preserved": sorted(preserved),
    }
    if profiles_only:
        manifest = {**state, "agents": agents, "files": hashes}
    encoded = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    if previous_bytes != encoded:
        changes.append(Change(MANIFEST, previous_bytes, encoded, 0o644))
        actions.append(f"Record {MANIFEST}")
    return actions, changes


def configure(source, project, name=None, existing=False, update=False, dry_run=False, accept_merged=(), demo=False, agents=(),
              profiles_only=False):
    root = Path(project).expanduser().resolve()
    distribution_roots = {(source / name).resolve() for name in ("template", "starter", "skills", "adapters")}
    if root == source.resolve() or distribution_roots.intersection((root, *root.parents)):
        raise Conflict("Choose a game directory outside the toolkit's distribution sources and checkout root")
    if root.exists() and not root.is_dir():
        raise Conflict("Project path must be a directory")
    actions, changes = project_plan(source, root, name, existing, update, set(accept_merged), demo, agents, profiles_only)
    if dry_run or not changes:
        return actions
    root.mkdir(exist_ok=True, parents=True)
    with directory_lock(root):
        actions, changes = project_plan(source, root, name, existing, update, set(accept_merged), demo, agents, profiles_only)
        apply_plan(root, changes)
    return actions


def install_links(source, bin_dir, skill_dir, dry_run=False):
    links = [(source / "bin/setup-game", bin_dir / "setup-game")]
    links.extend((source / "skills" / skill, skill_dir / skill) for skill in SKILLS)
    pending = []
    for origin, target in links:
        if not origin.exists():
            raise Conflict(f"Missing distribution file: {origin.name}")
        if target.is_symlink() and target.resolve() == origin.resolve():
            continue
        if target.exists() or target.is_symlink():
            raise Conflict(f"{target}: occupied by another installation")
        pending.append((origin, target))
    if not dry_run:
        created = []
        try:
            for origin, target in pending:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.symlink_to(origin.resolve(), target_is_directory=origin.is_dir())
                created.append((origin, target))
        except OSError:
            for origin, target in reversed(created):
                if target.is_symlink() and target.resolve() == origin.resolve():
                    target.unlink()
            raise
    return [f"Link {target}" for _, target in pending]
