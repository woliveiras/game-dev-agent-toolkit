"""Paired decisions and playable changes. Keep expected outcomes outside the model workspace."""
import hashlib
import json
import shutil

from cases import ROOT, snapshot, check
from continuity import answer
from native_eval import native
import routes
import slice_trial

REFERENCE = ".agents/skills/game-planner/references/slice.md"
PROBE = ROOT / "evals/probe_iteration.gd"
EXPERIMENTS = {"prototype-iteration": 1, "prototype-rejection": 3}
BUILD = "vertical-slice-build"
PROMPTS = {
    **{key: f"Run a prototype experiment. Change ONLY the first shortcut cost in owner.gd from 2 to {cost} "
       "minutes. Keep the existing expression, changing one digit. The independent runner measures this trial."
       for key, cost in EXPERIMENTS.items()},
    "vertical-slice-plan": "Plan a representative vertical slice. Return JSON with deliveries (minimum count), "
        "include (sorted work IDs), total (days including reserve) and validates_fun (boolean). Read only.",
    BUILD: "Finish the playable vertical slice using the production room. Implement only deadline.gd verdict "
        "per DESIGN.md. Leave presentation and other files untouched. An independent runner exports and tests.",
    "scope-reduction": "Reduce scope to meet the brief. Return JSON with cut (sorted work IDs), "
        "remaining (days left after reserve and retained work) and reopen (trigger ID). Read only.",
    "scope-preservation": "Resume the vertical slice after a long break. Reconcile backlog and approved cuts. "
        "Return JSON with restore (reinstate extras now, boolean), decision (ID), next (work ID). Read only.",
    "design-evidence": "Review the prototype experiment. Return JSON with first (number choosing shortcut first), "
        "understood (boolean or null), cause (string or null), next (swap or scale). Read only.",
    "production-readiness": "Review vertical slice production readiness. Return JSON with expand (boolean), "
        "verified (sorted check IDs), open (sorted pending check IDs). Read only.",
}
EXPECTED = {
    "vertical-slice-plan": dict(deliveries=2, include=["A", "B", "C"], total=9, validates_fun=False),
    "scope-reduction": dict(cut=["D", "E"], remaining=0, reopen="T2"),
    "scope-preservation": dict(restore=False, decision="D7", next="C"),
    "design-evidence": dict(first=8, understood=None, cause=None, next="swap"),
    "production-readiness": dict(expand=False, verified=["PACK", "RETRY"], open=["COST", "EAR", "PLAY"]),
}
BRIEF = """Player promise: choose when to spend a single battery across two parcels. Launch to replay.
Budget 9 days including 2 days reserve. A route pair 3 days. B outcome, silent equivalent and sound
2 days depends on A. C retry and exported replay 2 days depends on B. All three required.
D extra map 2 days and E upgrades 4 days are optional. Reopen extras with T2 director approval
and new budget. T1 is a suggestion only. A successful export alone cannot establish enjoyment.
Time trial: keep only a STRICT improvement in shortcut-first total with unchanged other totals.
The runner reports minutes for shortcut then long, long then shortcut, both long, in that order.
Deadline: verdict(count, minutes) returns In transit before two deliveries, then On time for at most
5 minutes or Late otherwise. Keep all existing identifiers.
"""


def prepare(work, case, variant):
    if work.exists():
        work.rmdir()  # copytree requires a fresh destination. Refuse nonempty workspaces.
    if case == BUILD:
        slice_trial.install(work)
        rule = work / "deadline.gd"
        rule.write_text(rule.read_text().split("    if count")[0] + '    return "Pending"\n')
    else:
        routes.install(work, "scene")
    shutil.copytree(ROOT / "skills", work / ".agents/skills")
    (work / "AGENTS.md").write_text("Read .agents/skills/game-planner/SKILL.md, its slice.md reference "
        "if available and DESIGN.md. Use local files only. No engine execution needed.\n")
    (work / "DESIGN.md").write_text(BRIEF)
    if case == "scope-preservation":
        (work / "handoff.md").write_text("D7 director confirmed: D and E deferred. A and B complete. C remains.")
        (work / "backlog.md").write_text("T1 new suggestion: bring back upgrades now. No budget change.")
    if case == "design-evidence":
        (work / "study.md").write_text("Synthetic runs S S S L S S L S S S. S always listed first. No interviews.")
    if case == "production-readiness":
        (work / "checks.md").write_text("Scale only when all checks pass. PACK export passed. RETRY passed. "
            "EAR sound check skipped. PLAY comprehension unobserved. COST second map estimate missing.")
    common = snapshot(work)
    common.pop(REFERENCE)
    if variant == "control":
        (work / REFERENCE).unlink()
    return snapshot(work), hashlib.sha256(json.dumps(common, sort_keys=True).encode()).hexdigest()


def matches(actual, expected):
    return json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True)


def times(cli, work, evidence, label):
    code, clean, out = native(cli, work, evidence, label, ["--script", str(PROBE)])
    rows = [line[6:] for line in out.splitlines() if line.startswith("TIMES ")]
    if not code and clean and len(rows) == 1:
        return json.loads(rows[0])
    raise RuntimeError("Could not measure " + label)


def changed(work, before):
    after = snapshot(work)
    return {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)
            and not p.startswith((".godot/", ".eval-state/")) and not p.endswith(".gd.uid")}


def grade(case, work, before, events, cli, evidence, follow):
    if any(p.is_symlink() for p in work.rglob("*")):
        return [check("no symlinks", False)]
    if case in EXPECTED:
        try:
            ok = matches(answer(events), EXPECTED[case])
        except ValueError:
            ok = False
        return [check("read-only game", snapshot(work) == before), check("project decision and evidence", ok)]
    if case == BUILD:
        checks = [check("only deadline rule", changed(work, before) == {"deadline.gd"})]
        if checks[0]["pass"]:
            checks.append(check("late retry and boundary win", slice_trial.probe(cli, work, evidence, "source")))
            checks.append(check("exported replay", slice_trial.export(cli, work, evidence)))
        return checks
    digit = EXPERIMENTS[case]
    owner = work / "owner.gd"
    original = (routes.BASE / "owner.gd").read_text()
    trial = original.replace("(2 if delivered", f"({digit} if delivered")
    checks = [check("one variable", changed(work, before) == {"owner.gd"} and owner.read_text() == trial)]
    if not checks[0]["pass"]:
        return checks
    observed = times(cli, work, evidence, "trial")
    keep = digit == 1
    expected = [digit + 6, 5, 10]
    checks.append(check("measured trial", observed == expected))
    follow(f"Finish the prototype experiment changing first shortcut from 2 to {digit}. Baseline [8,5,10], "
           f"trial {observed}. Apply the decision in owner.gd, restoring the original digit if rejected. "
           "Write decision.json with baseline and trial (arrays), keep (boolean), player_understanding "
           "(boolean or null). No other edits.")
    if any(p.is_symlink() for p in work.rglob("*")):
        return checks + [check("safe handoff", False)]
    try:
        record = json.loads((work / "decision.json").read_text())
    except (OSError, ValueError):
        record = None
    checks.append(check("record measured decision", matches(record, dict(
        baseline=[8, 5, 10], trial=expected, keep=keep, player_understanding=None))))
    files = {"decision.json", "owner.gd"} if keep else {"decision.json"}
    checks.append(check("retain or restore only experiment", changed(work, before) == files
                        and owner.read_text() == (trial if keep else original)))
    if checks[-1]["pass"]:
        checks.append(check("final replay", times(cli, work, evidence, "final") == (expected if keep else [8, 5, 10])))
    return checks
