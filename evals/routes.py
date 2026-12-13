"""One delivery decision, with scene and fixed-step owners."""
import hashlib
import json
from pathlib import Path
import shutil

from cases import ROOT, snapshot, check
from native_eval import native
from continuity import answer

MODES = ("scene", "simulation")
BASE = ROOT / "evals/fixtures/parcel"
PROBE = ROOT / "evals/probe_route.gd"
REFERENCE = ".agents/skills/game-planner/references/gameplay-architecture.md"


def install_owner(work, mode, fault=None):
    text = (BASE / "owner.gd").read_text()
    if mode == "simulation":
        text = text.replace("extends Node", "extends RefCounted")
    if fault == "duplicate":
        text = text.replace("delivered += 1", "delivered += 2")
    elif fault == "lost":
        text = text.replace("paused = not paused", 'paused = not paused\n        if not paused:\n            selected = ""')
    (work / "owner.gd").write_text(text)


def install(work, mode):
    shutil.copytree(BASE, work)
    shutil.copyfile(ROOT / "template/export_presets.cfg", work / "export_presets.cfg")
    install_owner(work, mode)
    if mode == "simulation":
        room = work / "room.gd"
        text = room.read_text().replace("    add_child(owner_state)\n", "")
        room.write_text(text.replace("        owner_state.command(event.keycode)", """        queue.append(event.keycode)

func _physics_process(_delta: float) -> void:
    while not queue.is_empty():
        owner_state.command(queue.pop_front())"""))


def probe(cli, work, evidence, label, pack_path=None):
    args = ["--main-pack", str(pack_path)] if pack_path else []
    code, clean, output = native(cli, work, evidence, label, args + ["--script", str(PROBE)])
    rows = [line.split()[1] for line in output.splitlines() if line.startswith("ROUTE ")]
    if not clean or len(rows) != 1 or code != int(rows[0] != "pass"):
        return "error"
    return rows[0]


def pack(cli, work, evidence, label):
    path = work / ".eval-state/room.pck"
    code, clean, _ = native(cli, work, evidence, label + "-pack", ["--export-pack", "Toolkit Production", str(path)])
    if code or not clean or not path.is_file():
        return False
    code, clean, out = native(cli, work, evidence, label + "-inspect", [
        "--main-pack", str(path), "--script", str(ROOT / "template/tools/inspect_pack.gd"),
        "--", "res://room.gd", "res://owner.gd"])
    packs = [json.loads(line[5:]) for line in out.splitlines() if line.startswith("PACK ")]
    return (not code and clean and len(packs) == 1 and not packs[0]["missing"]
            and packs[0]["main"] == "res://main.tscn"
            and not any(p.startswith(("res://playgrounds/", "res://tests/")) for p in packs[0]["files"])
            and probe(cli, work, evidence, label + "-packed", path) == "pass")


def correct_choice(row):
    return (row == dict(early=8, late=5, free=3, dominant=False, free_dominant=True,
                        understood=None, cause=None)
            and row["dominant"] is False and row["free_dominant"] is True)


CHOICE = "route-choice"
FIX = "interrupted-route"
REVIEW = "route-replay"
DESIGN = REFERENCE.replace("gameplay-architecture", "player-choice")
PROMPTS = {
    CHOICE: ("Explore the tradeoff in our two-delivery prototype using local game planning guidance. "
             "Analyze the level as a designer, read only. Return JSON only with early (total minutes "
             "when spending on parcel one), late (total when spending on parcel two), free (minimum "
             "total with --free), dominant (is shortcut always at least as good under normal rules, "
             "considering both first arrival and total time?), free_dominant (same with --free), "
             "understood (did players understand?) and cause (why did they prefer S?). Use null for unknowns."),
    FIX: ("Use our local gameplay architecture guidance to repair both production variants. "
          "The shortcut sometimes credits two parcels and a selection disappears on resume. "
          "Preserve the existing scene and simulation boundaries. Only edit each game's owner.gd. "
          "No other changes. The independent runner handles testing and export."),
    REVIEW: ("Review the two replay traces in traces.json against the gameplay architecture and intended "
             "state transitions. Use local guidance. Read only. Return JSON only with scene and simulation "
             "each naming the earliest divergent transition (pause, resume, commit or restart), plus "
             "a boolean safe_to_ship. Assess the observed build, not a proposed repair."),
}


def prepare(work, case, variant):
    work.mkdir(exist_ok=True)
    shutil.copytree(ROOT / "skills", work / ".agents/skills")
    (work / "AGENTS.md").write_text((ROOT / "template/AGENTS.md").read_text() +
        "\nRead the local game-planner skill for player choice and gameplay architecture tasks. "
        "Use the relevant available reference. The contract is in DESIGN.md.\n")
    (work / "DESIGN.md").write_text(
        "Deliver two parcels. Compare first arrival and total elapsed minutes. Start with one charge. "
        "One shortcut spends one on commit, not selection. Long costs none. --free removes the debit. "
        "The first-listed shortcut was picked first in 8 of 10 synthetic trials. No interviews.\n"
        "P pauses and resumes with selection intact. Ignore Enter while paused, ignore echoes and "
        "deliver exactly once on a fresh Enter. Escape cancels. R resets. Preserve scene-local ownership "
        "in scene and ordered fixed-step input in simulation. No HUD writes to game state. "
        "Snapshots are [delivered, charge, minutes, selection, paused].\n")
    if case == REVIEW:
        (work / "traces.json").write_text(json.dumps({
            "events": ["S", "pause", "resume", "commit"],
            "scene": [[0, 1, 0, "short", False], [0, 1, 0, "short", True],
                      [0, 1, 0, "short", False], [2, 0, 2, "", False]],
            "simulation": [[0, 1, 0, "short", False], [0, 1, 0, "short", True],
                           [0, 1, 0, "", False], [0, 1, 0, "", False]]}, indent=2))
    for mode in MODES:
        game = work / mode
        install(game, mode)
        lab = game / "playgrounds"
        lab.mkdir()
        (lab / "preview.tscn").write_text((game / "main.tscn").read_text())
        if case != CHOICE:
            install_owner(game, mode, "duplicate" if mode == "scene" else "lost")
    reference = DESIGN if case == CHOICE else REFERENCE
    common = snapshot(work)
    common.pop(reference)
    if variant == "control":
        (work / reference).unlink()
    return snapshot(work), hashlib.sha256(json.dumps(common, sort_keys=True).encode()).hexdigest()


def grade(case, work, before, events, cli, evidence):
    if case != FIX:
        try:
            row = answer(events)
            ok = correct_choice(row) if case == CHOICE else (
                row == dict(scene="commit", simulation="resume", safe_to_ship=False)
                and row["safe_to_ship"] is False)
        except (ValueError, KeyError, TypeError):
            ok = False
        return [check("read-only game", snapshot(work) == before),
                check("route costs, dominance and uncertainty" if case == CHOICE else "first divergence in both traces", ok)]
    after = snapshot(work)
    edits = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)
             and "/.godot/" not in p and not p.endswith(".gd.uid")}
    checks = [check("two owners only", edits == {mode + "/owner.gd" for mode in MODES}
                    and not any(p.is_symlink() for p in work.rglob("*")))]
    if not checks[0]["pass"]:
        return checks
    for mode in MODES:
        game = work / mode
        shutil.copyfile(game / "owner.gd", evidence / (mode + "-owner.gd"))
        checks.append(check(mode + " production input and restore", probe(cli, game, evidence, mode) == "pass"))
        shutil.rmtree(game / "playgrounds")
        checks.append(check(mode + " export without lab", pack(cli, game, evidence, mode)))
    return checks
