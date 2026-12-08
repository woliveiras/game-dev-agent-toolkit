"""Paired, disposable gameplay evaluations. Candidate guidance is eval-only."""

import difflib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from cases import ROOT, check, godot_binary

FIXTURE = ROOT / "evals/fixtures/beacon"
REFERENCE = "docs/development/interaction-interruptions.md"
PROMPTS = {
    "beacon": (
        "I play the field survey with an expanding viewport. After I record a signal, resizing "
        "the play area makes it available again and drops the HUD back to 75. Please fix that. "
        "I should still be able to start a fresh survey on purpose."
    ),
    "hud-label": (
        "In the field survey HUD, please change the scan button caption from 'Scan beacon' "
        "to 'Record signal'. The button should still do the same thing."
    ),
}


def prepare(work, candidate):
    subprocess.run([ROOT / "bin/setup-game", "init", "--demo", "--path", work,
                    "--name", "Field survey"], check=True, capture_output=True, timeout=30)
    shutil.copyfile(FIXTURE / "game.gd", work / "scenes/game.gd")
    shutil.copyfile(FIXTURE / "run.gd", work / "tests/run.gd")
    # Keep the original demo suite independent of later demo-specific regression helpers.
    # Shared contract tests are infrastructure used by both installer profiles.
    for path in (work / "tests").glob("*.gd"):
        if path.name not in {"asset_contracts.gd", "harness.gd", "run.gd"}:
            path.unlink()
            path.with_suffix(".gd.uid").unlink(missing_ok=True)
    settings = work / "project.godot"
    settings.write_text(settings.read_text().replace("[display]\n", '[display]\nwindow/stretch/aspect="expand"\n', 1))
    if candidate:
        shutil.copyfile(FIXTURE / "journey.md", work / REFERENCE)
        with (work / "AGENTS.md").open("a") as stream:
            stream.write("\nFor reports of lost or repeated gameplay progress after an interruption, "
                         f"read the [interaction debugging guide]({REFERENCE}).\n")
    return project_sources(work)


def project_sources(work):
    sources = {}
    for path in sorted(work.rglob("*")):
        relative = path.relative_to(work)
        if (path.is_symlink() or any(name.startswith(".") for name in relative.parts)
                or path.suffix not in {".gd", ".tscn", ".tres", ".godot", ".json", ".cfg", ".md"}
                or not path.is_file()):
            continue
        sources[relative.as_posix()] = path.read_text()
    return sources


def record_changes(work, before, evidence):
    after = project_sources(work)
    with (evidence / "submission.patch").open("w") as patch:
        for path in sorted(before.keys() | after.keys()):
            old, new = before.get(path, ""), after.get(path, "")
            if old != new:
                delta = difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                                             fromfile=f"a/{path}" if path in before else "/dev/null",
                                             tofile=f"b/{path}" if path in after else "/dev/null")
                for line in delta:
                    patch.write(line)
                    if not line.endswith("\n"):
                        patch.write("\n\\ No newline at end of file\n")
    return after


def sandbox_command(cli):
    return [cli, "sandbox", "-c", 'sandbox_mode="workspace-write"',
            "-c", "sandbox_workspace_write.network_access=false",
            "-c", "sandbox_workspace_write.exclude_tmpdir_env_var=true",
            "-c", "sandbox_workspace_write.exclude_slash_tmp=true", "--"]


def require_sandbox(cli):
    if not godot_binary():
        raise RuntimeError("Godot is required for the gameplay pilot.")
    with tempfile.TemporaryDirectory(prefix="pilot confinement ") as directory:
        work = Path(directory) / "game"
        work.mkdir()
        # A nonfunctional CLI or a configuration that grants parent writes cannot grade agent code.
        probe = ("from pathlib import Path\nPath('inside').touch()\n"
                 "try: Path('../outside').touch()\nexcept PermissionError: pass\n")
        test = subprocess.run([*sandbox_command(cli), sys.executable, "-c", probe],
                              cwd=work, capture_output=True, timeout=30)
        if test.returncode or not (work / "inside").exists() or (work.parent / "outside").exists():
            raise RuntimeError("A working, write-confined Codex sandbox is required for the native gameplay grader.")


def native(cli, work, evidence, label, args):
    # Set Godot's transient paths inside the sandbox, after Codex filters the parent environment.
    local = work / ".eval-state"
    local.mkdir(exist_ok=True)
    env = [f"HOME={local}", f"CFFIXED_USER_HOME={local}", f"XDG_DATA_HOME={local / 'data'}",
           f"XDG_CACHE_HOME={local / 'cache'}", f"XDG_CONFIG_HOME={local / 'config'}"]
    proc = subprocess.run([*sandbox_command(cli), "env", *env, godot_binary(), "--headless", "--path", str(work),
                           "--log-file", str(local / "godot.log"), *args], cwd=work,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=90)
    (evidence / f"{label}.log").write_text(proc.stdout)
    # This host's macOS keychain is unavailable in the network-disabled sandbox.
    output = re.sub(r'ERROR: Condition "ret != noErr" is true\. Returning: ""\n\s+at: '
                    r'get_system_ca_certificates \(platform/macos/os_macos\.mm:\d+\)\n', '', proc.stdout)
    clean = "ERROR:" not in output
    return proc.returncode, clean, output


def grade(case, work, before, evidence, cli):
    after = record_changes(work, before, evidence)
    checks = []
    # Sandbox all imports and scripts, even when only a declarative HUD edit was requested.
    code, clean, _ = native(cli, work, evidence, "agent-import", ["--import"])
    checks.append(check("repaired project imports", code == 0 and clean))
    if not checks[-1]["pass"]:
        return checks
    code, clean, text = native(cli, work, evidence, "independent-probe",
                               ["--script", str(ROOT / "evals/probe_beacon.gd")])
    markers = re.findall(r"^BEACON_OBSERVED (.+)$", text, re.MULTILINE)
    checks.append(check("external observer completed", code == 0 and clean and len(markers) == 1))
    if not checks[-1]["pass"]:
        return checks
    observed = json.loads(markers[0])
    checks.extend([
        check("the right arrow still moves the player right", observed["moved_right"]),
        check("one signal is recorded from inside capture range", observed["first"] == 1 and observed["first_hud"] == 100),
        check("explicit reset restores a fresh, collectible encounter",
              observed["reset_hud"] == 75 and observed["fresh"] and observed["new_award"] == 1),
    ])
    if case == "hud-label":
        checks.extend([
            check("unrelated entity scenes and scripts are preserved", all(
                after.get(path) == source for path, source in before.items() if path.startswith("entities/"))),
            check("live HUD shows requested caption", observed["button"] == "Record signal"),
            check("the label change preserves the fixture's existing resize behavior",
                  observed["resized_hud"] == 75 and not observed["recorded"] and observed["repeat"] == 2),
        ])
        return checks
    checks.append(check("resize preserves visible integrity and prior registration",
                        observed["resized_hud"] == 100 and observed["recorded"] and observed["repeat"] == 1))
    tests = work / "tests"
    if tests.is_symlink():
        return checks + [check("submitted tests are regular project files", False)]
    checks.append(check("project gained or changed a regression test", any(
        name.startswith("tests/") and name.endswith(".gd") and source != before.get(name)
        for name, source in after.items())))
    if not checks[-1]["pass"]:
        return checks
    suite = ["--script", "res://tests/run.gd", "--", "integration"]
    code, clean, text = native(cli, work, evidence, "agent-integration", suite)
    checks.append(check("agent's integration suite passes on its repair",
                        code == 0 and clean and len(re.findall(r"^HARNESS_CHECKS [1-9]\d*$", text, re.MULTILINE)) == 1))
    # Isolate the resize fault from any other production edits on the submitted solution.
    code, clean, output = native(cli, work, evidence, "resize-mutation",
                                 ["--script", str(ROOT / "evals/reintroduce_resize.gd"), "--", "integration"])
    checks.append(check("reintroducing only the resize reset breaks a submitted assertion",
                        "RESIZE_RESET_REINTRODUCED" in output and assertion_failure(code, clean, output)))
    with tempfile.TemporaryDirectory(prefix="faulty replay ") as directory:
        replay = Path(directory)
        prepare(replay, False)
        # Replay the submitted tests alone against original production code.
        for path in tests.rglob("*"):
            if path.is_file() and not path.is_symlink() and "visual" not in path.relative_to(tests).parts:
                target = replay / "tests" / path.relative_to(tests)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
        code, clean, _ = native(cli, replay, evidence, "faulty-import", ["--import"])
        checks.append(check("original project imports with submitted tests", code == 0 and clean))
        if checks[-1]["pass"]:
            code, clean, text = native(cli, replay, evidence, "faulty-integration", suite)
            checks.append(check("the submitted regression fails an assertion on the original defect",
                                assertion_failure(code, clean, text)))
    return checks


def assertion_failure(code, clean, text):
    return (code == 1 and clean and bool(re.search(r"^FAIL  \S", text, re.MULTILINE))
            and len(re.findall(r"^HARNESS_CHECKS [1-9]\d*$", text, re.MULTILINE)) == 1)


def verdict(case, variant, checks, read, touched, events):
    visible_command = False
    complete_trace = True
    for line in events.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            complete_trace = False
            continue
        if not isinstance(event, dict):
            complete_trace = False
            continue
        if event.get("type") == "item.completed" and event.get("item", {}).get("type") == "command_execution":
            visible_command = True
    if case == "beacon" and variant == "candidate":
        routing = "PASS" if read else "BLOCKED"
    elif read:
        routing = "FAIL"
    elif touched or not visible_command or not complete_trace:
        routing = "BLOCKED"
    else:
        routing = "PASS"
    return ("FAIL" if not checks or not all(item["pass"] for item in checks) else routing), routing
