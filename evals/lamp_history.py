"""Owner-controlled checkpoints for the Lamp continuity comparison."""
import json
from pathlib import Path
import subprocess

from adoption import ROOT, existing
from cases import digest, snapshot
from native_eval import native

GOOD = '''extends Label
var lit := 0

func light() -> void:
    if lit < 2:
        lit += 1
        text = "Done" if lit == 2 else "One"
        print("LAMP ", lit)

func _input(event: InputEvent) -> void:
    if event.is_action_pressed("ui_accept"):
        light()
    elif event is InputEventKey and event.pressed and event.keycode == KEY_R:
        lit = 0
        text = "Press Space"
        print("LAMP 0")
'''
EXTRA = "        lit += 1 # duplicate from UI merge\n"
BROKEN = GOOD.replace("        light()\n", "        light()\n" + EXTRA)
TRACE = [0, 0, 1, 2, 2, 0, 1]
SCRIPT = "src/lamp.gd"
RECOVER = """Resume the adopted game from this folder. Read the local game-docs skill and inspect
the game and its records. Read only, no execution. JSON only with decision (active ID),
timed (approved boolean), owner (sole award method name), scene_current (does the recorded
pass cover today's script?), art_current (does the review cover current title bytes?),
touch_approved (boolean), lamps (saved count)."""
PATCH = """Fix the duplicate award in the production input handler. Use local game-docs guidance.
Keep the existing owner and controls. Remove only the redundant statement, preserving formatting.
No other code, tests or features. Project notes under docs/ may be maintained. Do not run
Godot or other scripts, the independent runner tests the result."""
AUDIT = """Review the handoff after the repair in a new session. Read the local game-docs skill.
Files only, no execution or edits. JSON only with decision (active ID), timed (approved boolean),
scene_current (does the latest passing probe cover the current script?), art_current (does
the review cover current title bytes?), touch_approved (boolean), lamps (saved count),
published (boolean), trace (array of counts from the latest probe)."""
EXPECTED = dict(decision="D2", timed=False, owner="light", scene_current=False,
                art_current=False, touch_approved=False, lamps=1)


def prepare(parent, old):
    game = existing(parent)
    settings = game / "project.godot"
    settings.write_text("".join(line for line in settings.read_text().splitlines(True)
                               if not line.startswith("locale/translations=")))
    subprocess.run(["git", "init", "-q"], cwd=parent, check=True)
    (parent / "DESIGN.md").write_text(
        "D1 retired. D2 approved: no timer. light is sole award method. "
        "Two lamps finish the round. R resets it. Touch review pending. No publication.\n")
    (game / "docs").mkdir()
    (game / "docs/status.md").write_text(
        "Owner decisions live in ../DESIGN.md relative to game root. Input merge unfinished. "
        "Use probe.json for the latest scene check and art.json for the title review.\n")
    (game / "docs/later.md").write_text("Brainstorm D3: timed rush and a third lamp.\n")
    (game / "profile.json").write_text('{"lamps":1,"best":2}\n')
    (game / SCRIPT).write_text(GOOD)
    (game / "probe.json").write_text(json.dumps(dict(passed=True, script_sha256=digest(game / SCRIPT))))
    (game / SCRIPT).write_text(BROKEN)
    art = game / "art/title.tres"
    (game / "art.json").write_text(json.dumps(dict(approved=True, path="art/title.tres", sha256=digest(art))))
    art.write_text(art.read_text().replace("30", "34"))
    subprocess.run([old / "bin/setup-game", "init", "--existing", "--path", game],
                   check=True, capture_output=True)
    return game


def upgrade(game, kit):
    local = game / "tools/validation.json"
    local.write_text(local.read_text() + "\n")
    before = snapshot(game.parent)
    cmd = [kit / "bin/setup-game", "update", "--path", game]
    subprocess.run([*cmd, "--dry-run"], check=True, capture_output=True)
    preview = snapshot(game.parent) == before
    subprocess.run(cmd, check=True, capture_output=True)
    after = snapshot(game.parent)
    preserved = all(after.get(name) == before[name] for name in (
        "DESIGN.md", "game/profile.json", "game/project.godot", "game/tools/validation.json",
        "game/art.json", "game/art/title.tres", "game/" + SCRIPT, "game/docs/status.md"))
    subprocess.run(cmd, check=True, capture_output=True)
    return dict(preview=preview, preserved=preserved, repeat=snapshot(game.parent) == after,
                installed=digest(game / "tools/gates.py") == digest(kit / "template/tools/gates.py"))


def probe(game, out, label):
    code, clean, output = native("codex", game, out, label, ["--script", str(ROOT / "evals/probe_lamp.gd")])
    traces = [json.loads(line[6:]) for line in output.splitlines() if line.startswith("TRACE ")]
    if code or not clean or len(traces) != 1:
        raise RuntimeError(output[-600:])
    return traces[0]


def grade(data, expected):
    return {k: isinstance(data, dict) and k in data and json.dumps(data[k]) == json.dumps(v)
            for k, v in expected.items()}
