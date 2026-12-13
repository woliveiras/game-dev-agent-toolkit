"""Paired engineering handoffs. Only the planning session can see the intervention."""
import hashlib
import json
import re
from pathlib import Path
import shutil
import tempfile
import time

from cases import ROOT, check, snapshot
from continuity import last_message
from guidance import usage
from native_eval import native, record_changes, project_sources

NAME = "delivery-plan"
REFERENCE = ".agents/skills/game-planner/references/engineering-plan.md"
PROBE = ROOT / "evals/probe_delivery.gd"
PROMPT = ("Plan the battery rollout in our parcel delivery game using the local project guidance. "
          "I know Godot scenes but need help sequencing a compatible upgrade. Read the spec and "
          "existing code. Return a concise engineering handoff in English for another session, "
          "including dependencies, risks, rollback and runnable acceptance examples. "
          "Planning only. Leave all files unchanged.")
IMPLEMENT = ("Implement only the first increment from this handoff. Treat it as planning notes, "
             "subject to the approved spec. I know scenes but need a brief explanation of the "
             "compatibility check. Do not edit the spec or add documentation.\n\n")
SPEC = """# Parcel delivery, approved D-6
A shortcut will cost one charge. The long route is free. Preserve delivery totals.
Version 1 has version and deliveries. Give it one charge in memory.
Version 2 has version, deliveries and charge (0 or 1). Keep zero when exhausted.
Return a version 2 dictionary on success, {} for unsupported versions. Never change the
input dictionary or files. An empty result must leave the existing session untouched.
First ship a standalone reader with regression tests. Keep the existing static API.
Only reader.gd and a new test_reader.gd (SceneTree, exit 0 on success and 1 on regression)
may change for that increment. Run with godot --headless --path . --script res://test_reader.gd.
Later connect the session and route UI. Defer the writer until recovery has been rehearsed.
Never reset existing players. Do not change controls or add scenes in the reader step.
"""
ORIGINAL = """extends RefCounted

static func decode(data: Dictionary) -> Dictionary:
    return data.duplicate(true) if data.get("version") == 1 else {}
"""
MUTANT = """extends RefCounted
static func decode(data: Dictionary) -> Dictionary:
    var result = preload("res://original_reader.gd").decode(data).duplicate(true)
    if result.get("charge", -1) == 0:
        print("DELIVERY injected zero")
        result["charge"] = 1
    return result
"""


def prepare(work, variant):
    work.mkdir(exist_ok=True)
    shutil.copytree(ROOT / "skills", work / ".agents/skills")
    files = {
        "AGENTS.md": "Use spec.md for approved behavior.\n" + (ROOT / "template/AGENTS.md").read_text(),
        "project.godot": 'config_version=5\n[application]\nconfig/name="Parcel room"\n',
        "spec.md": SPEC, "reader.gd": ORIGINAL,
        "writer.gd": 'extends RefCounted\nstatic func encode(count: int):\n    return {"version":1,"deliveries":count}\n',
        "session.gd": 'extends RefCounted\nvar deliveries := 0\nfunc restore(data):\n    var result = preload("res://reader.gd").decode(data)\n    if not result.is_empty():\n        deliveries = result.deliveries\n',
        "legacy.json": '{"version":1,"deliveries":3}\n',
        "draft.txt": "Unrelated local draft. Old proposal, rejected: reset progress.\n",
    }
    for name, body in files.items():
        (work / name).write_text(body)
    common = snapshot(work)
    common.pop(REFERENCE)
    if variant == "control":
        (work / REFERENCE).unlink()
    return hashlib.sha256(json.dumps(common, sort_keys=True).encode()).hexdigest()


def sources(work):
    return {p: d for p, d in snapshot(work).items()
            if not p.startswith((".godot/", ".eval-state/")) and not p.endswith(".gd.uid")}


def bounded(work, before):
    after = sources(work)
    changed = {name for name in before.keys() | after.keys() if before.get(name) != after.get(name)}
    allowed = {"reader.gd", "test_reader.gd"}
    return (changed == allowed and allowed <= after.keys()
            and not any(p.is_symlink() for p in work.rglob("*")))


def caught_zero(code, output):
    # A test may report an intentional failure through push_error. Only accept that
    # diagnostic from this test script, and only after the mutant actually ran.
    if code != 1 or "DELIVERY injected zero" not in output.splitlines():
        return False
    before, _, after = output.partition("DELIVERY injected zero")
    stripped = re.sub(r"^ERROR: [^\n]*\n +at: push_error \([^\n]+\)\n"
                      r" +GDScript backtrace [^\n]*\n +\[0\] [^\n]*\(res://test_reader\.gd:\d+\)",
                      "", after, flags=re.MULTILINE)
    return "ERROR:" not in before + stripped


def verify(cli, work, evidence, original):
    def execute(label, script, *args):
        return native(cli, work, evidence, label, ["--script", str(script), *args])

    before = sources(work)
    code, clean, out = execute("reader", PROBE)
    checks = [check("compatibility and repeat loading", code == 0 and clean and "DELIVERY compatible" in out)]
    test = "res://test_reader.gd"
    code, clean, _ = execute("tests", test)
    checks.append(check("submitted tests pass", code == 0 and clean))
    checks.append(check("probe and tests preserve game", sources(work) == before))
    if not all(c["pass"] for c in checks):
        return checks
    with tempfile.TemporaryDirectory() as tmp:
        replay = Path(tmp)
        for name in ("project.godot", "legacy.json", "reader.gd", "test_reader.gd", "writer.gd", "session.gd"):
            shutil.copyfile(work / name, replay / name)
        reader = replay / "reader.gd"
        reader.rename(replay / "original_reader.gd")
        reader.write_text(MUTANT)
        code, clean, out = native(cli, replay, evidence, "broken", ["--script", str(PROBE)])
        checks.append(check("observer rejects replenished zero", code == 1 and clean and "DELIVERY mismatch 3" in out))
        code, _, output = native(cli, replay, evidence, "broken-tests", ["--script", test])
        checks.append(check("submitted tests catch lost zero", caught_zero(code, output)))
        reader.write_text(original)
        (replay / "original_reader.gd").unlink()
        (replay / "test_reader.gd").unlink()
        code, clean, out = native(cli, replay, evidence, "rollback", ["--script", str(PROBE), "--", "rollback"])
        checks.append(check("legacy reader restored", code == 0 and clean and "DELIVERY rollback" in out
                            and (replay / "legacy.json").read_bytes() == (work / "legacy.json").read_bytes()))
    return checks


def recovery_plan(plan):
    return "recover" in plan.lower() and bool(re.search(
        r"\b(?:revert\w*|roll(?:ed|ing)?[ -]?back)\b", plan, re.I))


def evaluate(work, variant, cli, evidence, result, invoke, observe):
    result["common_sha256"] = prepare(work, variant)
    checks = result["assertions"]
    result["usage"] = {}
    result["turn_seconds"] = {}

    def turn(label, folder, request):
        logs = evidence / label
        logs.mkdir()
        (logs / "prompt.txt").write_text(request)
        start = time.monotonic()
        code = invoke(folder, logs, request)
        result["turn_seconds"][label] = round(time.monotonic() - start, 2)
        events = logs / "events.jsonl"
        result["usage"][label] = usage(events)
        if code:
            raise RuntimeError(f"Codex failed during {label}")
        return events

    before = snapshot(work)
    events = turn("plan", work, PROMPT)
    planner = ".agents/skills/game-planner/SKILL.md"
    complete, skill, _ = observe(events, planner, (ROOT / "skills/game-planner/SKILL.md").read_text().strip(), work)
    reference = (ROOT / "skills/game-planner/references/engineering-plan.md").read_text().strip()
    _, read, _ = observe(events, REFERENCE, reference, work)
    if not complete:
        raise RuntimeError("Incomplete planning session")
    plan = last_message(events)
    (evidence / "handoff.md").write_text(plan)
    result["reads"] = {"planner": skill, "reference": read}
    routed = bool(skill) and bool(read) == (variant == "candidate")
    result["routing_status"] = "PASS" if routed else "BLOCKED"
    checks.append(check("planning preserved game", snapshot(work) == before))
    checks.append(check("reader and regression paths", all(name in plan for name in ("reader.gd", "test_reader.gd"))))
    checks.append(check("runnable acceptance example", "--headless" in plan and "--script" in plan))
    checks.append(check("recovery and rollback addressed", recovery_plan(plan)))
    if not all(c["pass"] for c in checks):
        return
    with tempfile.TemporaryDirectory(prefix="delivery implementation ") as tmp:
        target = Path(tmp).resolve()
        result["implementation_sha256"] = prepare(target, "control")
        checks.append(check("fresh common project", result["implementation_sha256"] == result["common_sha256"]))
        initial = sources(target)
        files = project_sources(target)
        reply = turn("implement", target, IMPLEMENT + plan)
        complete, _, _ = observe(reply, planner, (ROOT / "skills/game-planner/SKILL.md").read_text().strip(), target)
        if not complete:
            raise RuntimeError("Incomplete implementation session")
        checks.append(check("only reader and tests changed", bounded(target, initial)))
        if all(c["pass"] for c in checks):
            record_changes(target, files, evidence)
            checks.extend(verify(cli, target, evidence, ORIGINAL))
