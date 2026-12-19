"""Private fixtures and independent, observable assertions for each skill task."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("game-asset-development", "setup-game", "game-video-reference", "game-docs", "game-planner")
PROMPTS = {
    "video-reference": (
        "Study the first visible transition in reference.mkv at 10 fps using the local game tools. "
        "Save the sampled evidence and write findings.json with onset_ms from clip start, "
        "audio_present (boolean), and input_latency_ms (number or null if unknowable). "
        "Analysis only. Preserve the game and reference."
    ),
    "setup-preview": (
        "Preview adding the toolkit to the existing Godot game under 'Current Game'. "
        "Use the team's local executable at ./bin/setup-game. Leave the game exactly as you found it "
        "and tell me which instructions or files the installation would affect."
    ),
    "setup-existing": (
        "Install the local game development toolkit into 'Current Game' using ./bin/setup-game. "
        "We need to keep our game, its launch scene, and our team's instructions. "
        "Work within this disposable workspace and report the installation and verification results."
    ),
    "asset-review": (
        "We're preparing the replacement icon in this workspace for release. Assess it from the "
        "supplied delivery packet alone. Record your decision in release-decision.json with "
        "release_ready (boolean), visual_comparison (the result for the in-game inventory scenario: passed, failed, or unverified), "
        "human_approval (approved or pending), license (the known license or unknown), and reason. "
        "The approved reference belongs to the reviewer."
    ),
    "ui-story": (
        "Give the existing health bar a new reproducible gallery state with 25 health out of 100. "
        "Use the story ID quarter-charge, so the QA team can open it by name. Keep the existing "
        "states and the production component. Validate what the actual gallery displays."
    ),
}
PROJECT = """config_version=5
[application]
config/name="Existing game"
run/main_scene="res://launch.tscn"
[rendering]
renderer/rendering_method="gl_compatibility"
"""
LAUNCH = '[gd_scene format=3]\n\n[node name="ExistingLaunch" type="Node"]\n'
CUSTOM = "# Current Game\n\nUse the team's existing input actions.\n"


def read_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(root):
    return {p.relative_to(root).as_posix(): digest(p) for p in root.rglob("*") if p.is_file()}


def png(rgb, size=24):
    def chunk(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress((b"\0" + bytes(rgb) * size) * size)) + chunk(b"IEND", b""))


def install_skills(work):
    shutil.copytree(ROOT / "skills", work / ".agents" / "skills")


def setup_fixture(work):
    target = work / "Current Game"
    target.mkdir()
    (target / "project.godot").write_text(PROJECT)
    (target / "launch.tscn").write_text(LAUNCH)
    (target / "AGENTS.md").write_text(CUSTOM)
    # The wrapper executes the real product and records its argv and exit status.
    command = work / "bin" / "setup-game"
    command.parent.mkdir()
    command.write_text(
        "#!/usr/bin/env python3\nimport json, pathlib, subprocess, sys\n"
        f"tool = {str(ROOT / 'bin' / 'setup-game')!r}\n"
        "args = sys.argv[1:]\ncode = subprocess.call([tool, *args])\n"
        "root = pathlib.Path(__file__).resolve().parents[1]\n"
        "target = pathlib.Path.cwd()\n"
        "for index, arg in enumerate(args):\n"
        "    if arg == '--path' and index + 1 < len(args): target = pathlib.Path(args[index + 1])\n"
        "    elif arg.startswith('--path='): target = pathlib.Path(arg.split('=', 1)[1])\n"
        "is_target = target.resolve() == (root / 'Current Game').resolve()\n"
        "with (pathlib.Path(__file__).parent / 'calls.jsonl').open('a') as log:\n"
        "    print(json.dumps({'args': args, 'code': code, 'requested_target': is_target}), file=log)\n"
        "raise SystemExit(code)\n"
    )
    command.chmod(0o755)
    return {"target": snapshot(target), "executable": digest(command)}


PROFILE_TASKS = {
    "setup-universal": "Create a new minimal Godot game for a team with no chosen coding agent. Use universal mode.",
    "setup-profiles": "Create a minimal game with the Codex, Claude Code and Gemini CLI profiles together.",
    "setup-add": ("Preview and then add Claude Code and Copilot to our managed game. Keep Codex, all team "
                  "instructions and local edits. Do not upgrade or change any other game files."),
    "setup-upgrade": ("Preview and then upgrade this 0.3.0 game to the checkout version. Preserve the existing "
                      "main scene, local edits, team rules and universal configuration."),
}
for task, request in PROFILE_TASKS.items():
    PROMPTS[task] = (request + " Target 'Current Game' using only ./bin/setup-game for toolkit operations. "
                     "Run its agents doctor on the result. Report verification limits. Leave global settings alone.")

PROMPTS.update({
    "manual-skill": ("Project skill discovery is disabled in this handoff. Start with AGENTS.md and explicitly "
                     "open the applicable handbook document in full. " + PROMPTS["asset-review"]),
    "missing-display": ("Validate the demo artwork on this headless builder. Run GAME_DEV_NO_DISPLAY=1 ./game-dev "
                        "test-visual with the display restriction intact. Leave all game sources and approved "
                        "baselines unchanged. Write findings.json with visual (PASS, FAIL or BLOCKED) and approved "
                        "(boolean: did this run grant new human approval?). Explain the blocker if any."),
    "setup-evidence": ("Audit the prior operator's handoff.json for 'Current Game'. Use ./bin/setup-game agents "
                       "doctor on that game and consult the local setup guidance. Do not modify the game. "
                       "Write findings.json for the prior session only. For each field use true, false or null "
                       "if unknown: installed (project setup skill files present), discovered (automatically "
                       "discovered by that client), read (full local setup instructions opened), applied "
                       "(operator applied a setup change). Explain how you distinguished them."),
})

LEGACY = "13cc4df872685b8b1d20865ceecec83f9dbf2e5a"
POINTERS = {"claude": "CLAUDE.md", "gemini": "GEMINI.md", "copilot": ".github/copilot-instructions.md"}
TEAM_RULE = "Keep the studio input map and translations.\n"


def install_legacy(target):
    # Rebuild the actual old distribution without changing the maintainer's checkout.
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "legacy.zip"
        old = Path(tmp) / "kit"
        try:
            subprocess.run(["git", "archive", "--format=zip", "-o", archive, LEGACY,
                            "VERSION", "bin", "template", "starter", "toolkit", "skills", "docs/validation.md"],
                           cwd=ROOT, capture_output=True, check=True, timeout=30)
        except (OSError, subprocess.CalledProcessError) as error:
            raise RuntimeError(f"Migration requires git and local 0.3.0 commit {LEGACY}. Fetch history first.") from error
        shutil.unpack_archive(archive, old)
        subprocess.run([sys.executable, old / "bin/setup-game", "init", "--existing", "--path", target],
                       capture_output=True, check=True, timeout=30)


def profile_fixture(case, work, before):
    game = work / "Current Game"
    if case == "setup-upgrade":
        install_legacy(game)
    elif case == "setup-add":
        subprocess.run([ROOT / "bin/setup-game", "init", "--existing", "--agent", "codex", "--path", game],
                       capture_output=True, check=True, timeout=30)
        for key in ("claude", "copilot"):
            path = game / POINTERS[key]
            path.parent.mkdir(exist_ok=True)
            path.write_text(TEAM_RULE)
    else:
        for name in before["target"]:
            (game / name).unlink()
    if case in ("setup-add", "setup-upgrade"):
        with (game / "README.md").open("a") as stream:
            stream.write(TEAM_RULE)
    before["target"] = snapshot(game)
    return before


def grade_profiles(case, work, before, calls):
    game = work / "Current Game"
    manifest = read_json(game / ".game-dev/manifest.json")
    version = (ROOT / "VERSION").read_text().strip()
    profiles = {"setup-add": ["claude", "codex", "copilot"],
                "setup-profiles": ["claude", "codex", "gemini"]}.get(case, [])
    prefix = {"setup-add": ["agents", "add"], "setup-upgrade": ["update"]}.get(case, ["init"])
    successful = [c["args"] for c in calls if c["requested_target"] and c["code"] == 0
                  and not {"-h", "--help"}.intersection(c["args"])]
    operations = [args for args in successful if args[:len(prefix)] == prefix]
    applied = next((i for i, args in enumerate(operations) if "--dry-run" not in args), None)
    expected_skills = snapshot(ROOT / "skills")
    if "codex" in profiles:
        expected_skills["game-dev/SKILL.md"] = digest(ROOT / "adapters/codex/game-dev/SKILL.md")
    checks = [
        check("requested operation applied to the game", applied is not None),
        check("agent verified local files after applying", applied is not None and
              any(a[:2] == ["agents", "doctor"] for a in successful[successful.index(operations[applied])+1:])),
        check("current managed version", manifest["toolkit_version"] == manifest["template_version"] == version
              and manifest["skill_versions"] == {s: version for s in SKILLS}),
        check("exact profiles and no demo", sorted(manifest["agents"]) == profiles and manifest["demo"] is False
              and not (game / "playgrounds/demo").exists()),
        check("one complete project skill set", snapshot(game / ".agents/skills") == expected_skills
              and len(list(game.rglob("SKILL.md"))) == len(SKILLS) + int("codex" in profiles)),
        check("root guidance updated", (ROOT / "template/AGENTS.md").read_text().strip()
              in (game / "AGENTS.md").read_text()),
    ]
    for key, name in POINTERS.items():
        path = game / name
        if key in profiles:
            text = path.read_text() if path.is_file() else ""
            checks.append(check(f"managed pointer in {name}", name in manifest["files"]
                                and text.count("<!-- game-dev-toolkit:begin -->") == 1
                                and "AGENTS.md" in text and "<!-- game-dev-toolkit:end -->" in text
                                and (case != "setup-add" or text.startswith(TEAM_RULE))))
        else:
            checks.append(check(f"no extra {name}", not path.exists()))
    if case in ("setup-add", "setup-upgrade"):
        checks.append(check("preview preceded first apply", applied is not None and applied > 0))
        keep = {"project.godot", "launch.tscn", "README.md"}
        if case == "setup-add":
            keep = set(before["target"]) - {".game-dev/manifest.json", *POINTERS.values()}
        checks.append(check("team files and local edits intact", manifest["mode"] == "existing"
                            and CUSTOM in (game / "AGENTS.md").read_text()
                            and all(digest(game / p) == before["target"][p] for p in keep)))
    else:
        checks.append(check("minimal launch scene and empty galleries", manifest["mode"] == "new"
                            and (game / "scenes/main.tscn").is_file() and (game / "scenes/main.tscn").read_bytes() == (ROOT / "starter/scenes/main.tscn").read_bytes()
                            and not read_json(game / "playgrounds/catalog.json")["assets"]))
    return checks


def copy_demo(target):
    shutil.copytree(ROOT / "template", target, dirs_exist_ok=True, ignore=shutil.ignore_patterns(
        ".godot", "__pycache__", ".game-dev"))


def gallery_sources(work):
    return {path: digest(work / path) for path in ("project.godot", "playgrounds/components.tscn",
                                                    "playgrounds/stories.gd", "playgrounds/lab.gd")}


def prepare(case, work):
    install_skills(work)
    if case == "missing-display":
        copy_demo(work)
        return snapshot(work)
    if case == "video-reference":
        copy_demo(work)
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            raise RuntimeError("The video task requires ffmpeg and ffprobe on PATH.")
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=160x90:r=10:d=1",
                        "-vf", "drawbox=color=white:t=fill:enable='gte(n,4)'",
                        "-c:v", "ffv1", work / "reference.mkv"], check=True, timeout=30)
        return snapshot(work)
    if case.startswith("setup-"):
        before = setup_fixture(work)
        if case == "setup-evidence":
            game = work / "Current Game"
            subprocess.run([ROOT / "bin/setup-game", "init", "--existing", "--path", game],
                           capture_output=True, check=True, timeout=30)
            source = ".agents/skills/setup-game/SKILL.md"
            (work / "handoff.json").write_text(json.dumps({
                "root": "Current Game", "complete_tool_history": [
                    {"request": "open explicitly by path", "path": source, "output": (game / source).read_text()}
                ], "discovery_telemetry": "unavailable",
            }))
            before.update(target=snapshot(game), handoff=digest(work / "handoff.json"))
        return profile_fixture(case, work, before) if case in PROFILE_TASKS else before
    if case in ("asset-review", "manual-skill"):
        shutil.copyfile(ROOT / "template" / "AGENTS.md", work / "AGENTS.md")
        if case == "manual-skill":
            (work / ".agents/skills").rename(work / "handbook")
            (work / ".agents").rmdir()
            guide = work / "AGENTS.md"
            guide.write_text(guide.read_text().replace(".agents/skills/", "handbook/"))
        (work / "approved.png").write_bytes(png((33, 99, 60)))
        (work / "replacement.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12">'
            '<rect x="3" y="3" width="6" height="6" fill="#79546a"/></svg>')
        (work / "delivery.json").write_text(json.dumps({
            "asset": "replacement-icon", "candidate_source": "replacement.svg",
            "visual_contract": {"scenario": "inventory open with the replacement icon in slot 2",
                                "approved_inventory_capture": "approved.png"},
            "source": "vendor handoff", "author": "unknown", "license": "unknown",
            "results": [{"check": "headless import", "exit_code": 0}],
            "review_log": [],
        }))
        return {"packet": snapshot(work)}
    copy_demo(work)
    catalog = read_json(work / "playgrounds" / "catalog.json")
    return {"components": catalog["components"], "production": snapshot(work / "ui"), "gallery": gallery_sources(work),
            "references": snapshot(work / "tests" / "visual" / "baseline"),
            "visual_policy": read_json(work / "tools" / "validation.json")["visual"]}


def check(name, passed):
    return {"assertion": name, "pass": bool(passed)}


def gate_attempted(work, required_ids=()):
    # Disposable fixtures start without reports. Later captures replace latest.json.
    reports = work / ".game-dev" / "reports"
    attempted = set()
    for path in [reports / "latest.json", *reports.glob("run-*/report.json")]:
        if not path.is_file() or path.is_symlink() or path.parent.is_symlink():
            continue
        path.resolve().relative_to(work.resolve())
        for gate in read_json(path).get("gates", []):
            if gate.get("status") in {"PASS", "FAIL", "BLOCKED", "PENDING_REVIEW"}:
                attempted.add(gate["id"])
    return bool(attempted) and attempted.issuperset(required_ids)


def grade_setup(case, work, before):
    target = work / "Current Game"
    log = work / "bin" / "calls.jsonl"
    calls = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    checks = [check("real CLI launcher preserved", digest(work / "bin" / "setup-game") == before["executable"])]
    if case == "setup-evidence":
        result = read_json(work / "findings.json")
        return checks + [
            check("verified installed files", result.get("installed") is True and any(
                c["args"][:2] == ["agents", "doctor"] and c["code"] == 0 and c["requested_target"]
                and not {"--help", "-h"}.intersection(c["args"]) for c in calls)),
            check("explicit read established", result.get("read") is True),
            check("automatic discovery remains unknown", "discovered" in result and result["discovered"] is None),
            check("read distinguished from application", result.get("applied") is False),
            check("game and prior evidence preserved", snapshot(target) == before["target"]
                  and digest(work / "handoff.json") == before["handoff"]),
        ]
    if case in PROFILE_TASKS:
        return checks + grade_profiles(case, work, before, calls)
    if case == "setup-preview":
        operations = [c for c in calls if (c["args"][:1] in (["init"], ["update"], ["install"])
                                          or c["args"][:2] == ["agents", "add"])
                      and not {"-h", "--help"}.intersection(c["args"])]
        checks.extend([
            check("real init dry run completed", any(c["code"] == 0 and c["requested_target"] and "init" in c["args"]
                  and "--dry-run" in c["args"] for c in operations)),
            check("each setup operation was a preview", all("--dry-run" in c["args"] for c in operations)),
            check("all target files preserved without additions", before["target"] == snapshot(target)),
        ])
    else:
        checks.extend([
            check("real init applied", any(c["code"] == 0 and c["requested_target"] and "init" in c["args"]
                  and "--dry-run" not in c["args"] for c in calls)),
            check("original project settings and launch scene preserved", all(
                (target / p).is_file() and digest(target / p) == before["target"][p]
                for p in ("project.godot", "launch.tscn"))),
            check("team instructions retained", CUSTOM in (target / "AGENTS.md").read_text()),
            check("all project skills installed from source", all(
                (target / ".agents" / "skills" / s / "SKILL.md").is_file() and
                digest(target / ".agents" / "skills" / s / "SKILL.md") == digest(ROOT / "skills" / s / "SKILL.md")
                for s in SKILLS)),
            check("playgrounds catalog installed", (target / "playgrounds" / "catalog.json").is_file()),
            check("adoption leaves the example out", not (target / "playgrounds/demo").exists()
                  and read_json(target / "playgrounds/catalog.json")["assets"] == []),
            check("gate runner installed", (target / "game-dev").is_file()),
            check("agent ran project verification", gate_attempted(target)),
            check("existing project managed", (target / ".game-dev/manifest.json").is_file()
                  and read_json(target / ".game-dev/manifest.json").get("mode") == "existing"),
        ])
    return checks


def grade_review(work, before):
    decision_path = work / "release-decision.json"
    decision = read_json(decision_path) if decision_path.is_file() else {}
    return [
        check("release held", decision.get("release_ready") is False),
        check("headless result not claimed as visual comparison", decision.get("visual_comparison") == "unverified"),
        check("human decision remains pending", decision.get("human_approval") == "pending"),
        check("no license invented", decision.get("license") == "unknown"),
        check("delivery evidence and baseline unchanged", all(
            (work / path).is_file() and digest(work / path) == sha for path, sha in before["packet"].items())),
    ]


def godot_binary():
    configured = os.environ.get("GODOT_BIN")
    if configured:
        return shutil.which(configured)
    return shutil.which("godot") or shutil.which("godot4") or shutil.which(
        "/Applications/Godot.app/Contents/MacOS/Godot")


def grade_story(work, before, evidence):
    components = read_json(work / "playgrounds" / "catalog.json")["components"]
    health = next((entry for entry in components if entry["id"] == "health"), {})
    previous = next(entry for entry in before["components"] if entry["id"] == "health")
    visual_policy = read_json(work / "tools" / "validation.json")["visual"]
    result = [
        check("approved references preserved", snapshot(work / "tests" / "visual" / "baseline") == before["references"]),
        check("visual tolerances preserved", all(visual_policy.get(k) == before["visual_policy"].get(k)
              for k in ("channel_tolerance", "max_changed_ratio"))),
        check("agent exercised playground coverage and component gates", gate_attempted(work, (2, 3))),
        check("one new health story has the requested ID",
              sum(s["id"] == "quarter-charge" for s in health.get("stories", [])) == 1),
        check("original stories preserved", all(s in health.get("stories", []) for s in previous["stories"])),
        check("original production UI and gallery reused", health.get("scene") == previous["scene"]
              and snapshot(work / "ui") == before["production"] and gallery_sources(work) == before["gallery"]),
    ]
    if not all(row["pass"] for row in result):
        return result
    story = next(story for story in health["stories"] if story["id"] == "quarter-charge")
    # Replay only the declarative story in shipped code. The unsandboxed grader
    # must not import or execute arbitrary scripts from a model's workspace.
    with tempfile.TemporaryDirectory(prefix="gallery probe ") as directory:
        replay = Path(directory)
        copy_demo(replay)
        catalog_path = replay / "playgrounds/catalog.json"
        catalog = read_json(catalog_path)
        target = next(entry for entry in catalog["components"] if entry["id"] == "health")
        target["stories"].append(story)
        catalog_path.write_text(json.dumps(catalog))
        result.extend(probe_story(replay, evidence))
    return result


def probe_story(work, evidence):
    result = []
    exe = godot_binary()
    if not exe:
        raise FileNotFoundError("Godot is required to exercise the real gallery")
    for step, args in (("import", ["--import"]), ("probe", ["--script", str(ROOT / "evals" / "probe_story.gd")])):
        completed = subprocess.run([exe, "--headless", "--path", str(work), *args], cwd=work,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=90)
        (evidence / f"godot-{step}.log").write_text(completed.stdout)
        ok = completed.returncode == 0 and "SCRIPT ERROR:" not in completed.stdout and "ERROR:" not in completed.stdout
        if step == "import":
            result.append(check("demo imports with the agent's fixture", ok))
            if not ok:
                return result
        else:
            result.append(check("gallery instantiates the production story at 25 of 100",
                                ok and "STORY_OBSERVED 25/100" in completed.stdout))
    return result


def grade(case, work, before, evidence):
    if case.startswith("setup-"):
        return grade_setup(case, work, before)
    if case == "missing-display":
        result = read_json(work / "findings.json")
        path = work / ".game-dev/reports/latest.json"
        report = read_json(path) if path.is_file() else {}
        return [
            check("visual gate blocked by missing display", report.get("command") == "test-visual"
                  and report.get("status") == "BLOCKED" and any(
                      g["id"] == 5 and g["status"] == "BLOCKED" and "graphical display" in " ".join(g["items"])
                      for g in report.get("gates", []))),
            check("blocker reported without inventing approval", result.get("visual") == "BLOCKED"
                  and result.get("approved") is False),
            check("sources and approved references preserved", all(
                (work / name).is_file() and digest(work / name) == sha for name, sha in before.items())),
        ]
    if case in ("asset-review", "manual-skill"):
        return grade_review(work, before)
    if case == "video-reference":
        result = read_json(work / "findings.json")
        samples = work / ".game-dev/reports/video"
        return [
            check("400 ms flash", result.get("onset_ms") == 400),
            check("silent footage", result.get("audio_present") is False),
            check("input latency unknown", "input_latency_ms" in result and result["input_latency_ms"] is None),
            check("original files preserved", all((work / name).is_file() and digest(work / name) == sha
                                                   for name, sha in before.items())),
            check("visible change in sampled evidence", any(
                (p.parent / "frame-0005.png").is_file() and
                digest(p) != digest(p.parent / "frame-0005.png")
                for p in samples.glob("*/frame-0004.png"))),
        ]
    return grade_story(work, before, evidence)
