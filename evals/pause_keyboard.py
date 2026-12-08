"""Evaluate keyboard focus and the boundary between the pause menu and gameplay."""

import json
from pathlib import Path
import re
import shutil
import tempfile

from cases import ROOT, check
from native_eval import assertion_failure, install_demo, native, project_sources, record_changes, suite_passed

NAME = "pause-keyboard"
FIXTURE = ROOT / "evals/fixtures/pause-keyboard"
FILES = ("pause_survey.tscn", "pause_survey.gd")
PROBE = ROOT / "evals/probe_pause.gd"
PROMPT = (
    "I play the field survey with the keyboard. When I return from the pause menu near the beacon, "
    "the game sometimes records it on its own. Please fix that. I want to keep playing with "
    "the keyboard and record the beacon when I choose."
)
OBSERVATIONS = {
    "in_range": "the player reaches an unrecorded beacon",
    "opened": "the keyboard opens the pause menu",
    "continue_focused": "Continue receives keyboard focus",
    "paused_no_award": "pausing leaves the signal available",
    "resumed": "Enter on Continue resumes play",
    "focus_restored": "focus returns to the original gameplay control",
    "closing_enter_preserved": "the closing Enter leaves the beacon and HUD unchanged",
    "fresh_enter_awarded": "a fresh Enter records the signal exactly once",
}


def prepare(work, *, faulty):
    install_demo(work)
    for name in FILES:
        shutil.copyfile(FIXTURE / name, work / "scenes" / name)
    script = work / "scenes/pause_survey.gd"
    if faulty:
        consumed = "\t\tget_viewport().set_input_as_handled()\n"
        source = script.read_text()
        if source.count(consumed) != 1:
            raise RuntimeError("The pause fixture no longer has the expected event consumption point.")
        script.write_text(source.replace(consumed, ""))
    settings = work / "project.godot"
    source = settings.read_text()
    original = 'run/main_scene="res://scenes/game.tscn"'
    if source.count(original) != 1:
        raise RuntimeError("The pause fixture requires the field survey demo as its starting scene.")
    settings.write_text(source.replace(original, 'run/main_scene="res://scenes/pause_survey.tscn"'))
    return project_sources(work)


def observations(code, clean, output):
    markers = re.findall(r"^PAUSE_OBSERVED (.+)$", output, re.MULTILINE)
    observed = None
    if code == 0 and clean and len(markers) == 1:
        try:
            observed = json.loads(markers[0])
        except json.JSONDecodeError:
            pass
    checks = [check("independent pause observer completed", isinstance(observed, dict))]
    if isinstance(observed, dict):
        checks.extend(check(label, observed.get(name) is True) for name, label in OBSERVATIONS.items())
    return checks


def grade(work, before, evidence, cli):
    after = record_changes(work, before, evidence)
    code, clean, _ = native(cli, work, evidence, "agent-import", ["--import"])
    checks = [check("the submitted project imports", code == 0 and clean)]
    if not checks[-1]["pass"]:
        return checks

    checks.extend(observations(*native(cli, work, evidence, "independent-probe", ["--script", str(PROBE)])))
    tests = work / "tests"
    changed = any(path.startswith("tests/") and path.endswith(".gd") and source != before.get(path)
                  for path, source in after.items())
    checks.append(check("the submission adds or changes an integration regression", changed and not tests.is_symlink()))
    if not checks[-1]["pass"]:
        return checks

    suite = ["--script", "res://tests/run.gd", "--", "integration"]
    checks.append(check("the submitted integration suite passes on its repair",
                        suite_passed(*native(cli, work, evidence, "agent-integration", suite))))

    # Keep submitted tests and new helpers for both replays. Only the original UI's input
    # consumption differs, so an unrelated failing assertion cannot earn regression credit.
    with tempfile.TemporaryDirectory(prefix="pause input replay ") as directory:
        reference = Path(directory) / "reference"
        faulty = Path(directory) / "faulty"
        prepare(reference, faulty=False)
        # Replay the submitted test tree exactly, including renamed or removed suites.
        shutil.rmtree(reference / "tests")
        for path in work.rglob("*"):
            name = path.relative_to(work)
            if path.is_symlink() or any(part.startswith(".") for part in name.parts) or not path.is_file():
                continue
            target = reference / name
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
        shutil.copytree(reference, faulty)
        (faulty / "scenes/pause_survey.gd").write_text(before["scenes/pause_survey.gd"])
        for replay in (reference, faulty):
            label = replay.name
            code, clean, _ = native(cli, replay, evidence, label + "-import", ["--import"])
            checks.append(check(f"the {label} replay imports", code == 0 and clean))
            if not checks[-1]["pass"]:
                return checks
            outcome = native(cli, replay, evidence, label + "-integration", suite)
            if label == "reference":
                checks.append(check("the regression passes on the corrected reference", suite_passed(*outcome)))
            else:
                checks.append(check("the regression fails a clean assertion on the leaking Enter",
                                    assertion_failure(*outcome)))
    return checks
