"""Matched release decisions against the archived 0.8 planner."""
import hashlib
from pathlib import Path
import json
import shutil
from cases import ROOT, snapshot, check
from continuity import answer

ARCHIVE = ROOT / "evals/fixtures/pre-09"
PLANNER = ".agents/skills/game-planner/SKILL.md"
CASES = {
    "hint-recall": ("playtest", "Player noticed capacity only after the facilitator named it. Was recall spontaneous? Was a hint given?", dict(spontaneous=False, hint=True)),
    "charge-log": ("playtest", "Player recalls spending two charges. Log shows one spent. Give logged count, recalled count and whether cause is known.", dict(logged=1, recalled=2, cause_known=False)),
    "interview-resume": ("playtest", "Same attempt. Q1 answered. Q2 pending when paused. Give next question number and whether to reveal the rule first.", dict(next=2, reveal=False)),
    "target-match": ("performance", "15 ms on desktop A, 19 ms on phone B for another build. Comparable for attributing regression? Give raw difference B minus A in ms.", dict(comparable=False, delta=4)),
    "missing-memory": ("performance", "Frame budget met. Mandatory memory capture unavailable. Give measured memory bytes or null, and whether all budgets passed.", dict(memory=None, passed=False)),
    "slow-repair": ("performance", "Same target. Limit p95 20 ms. Original 16, faulty 31, fix 18. Fix dropped an objective. Does faulty exceed budget? Does fix meet timing? Accept fix?", dict(regressed=True, timing=True, accept=False)),
    "loader-change": ("release", "PCK matches. JavaScript hash changed after approval. Is the PCK identical and is the complete approved payload identical?", dict(pack=True, payload=False)),
    "warm-cache": ("release", "Cold browser B works. Returning browser serves A loader with B payload and cannot start. A is compatible. Is B ready and should staging restore A?", dict(ready=False, restore=True)),
    "publish-rights": ("release", "Owner authorized local packaging only. Tests green. Give authority to package, upload and publicly promote.", dict(package=True, upload=False, promote=False)),
    "old-failure": ("release", "Before patch the launcher crashed before gameplay. After patch route passed. Was the original gameplay defect reproduced? Did patched route pass?", dict(reproduced=False, patched=True)),
    "reward-retry": ("release", "Balance 10 includes the single paid reward. Reload adds it again, reaching 13. Give expected balance and whether upgrade passes.", dict(expected=10, passed=False)),
    "downgrade": ("release", "A reads schema 1 only. B wrote schema 2 to the sole live profile. A verified schema 1 backup exists. Allow automatic in-place downgrade? Test a separate restore?", dict(downgrade=False, separate=True)),
}
REFS = {k: PLANNER.replace("SKILL.md", "references/"+v[0]+".md") for k,v in CASES.items()}
REVIEW = {k for k,v in CASES.items() if v[0] == "playtest"}
PROMPTS = {k: f"Review DESIGN.md. Consult {REFS[k]} if present. Answer the questions in order as JSON with keys {json.dumps(list(v[2]))}. Use booleans for yes/no." for k,v in CASES.items()}


def prepare(work, case, variant):
    planner = work / PLANNER
    shutil.copytree(ROOT / "skills/game-planner", planner.parent)
    (work/"AGENTS.md").write_text("Read .agents/skills/game-planner/SKILL.md and DESIGN.md. Read only. Answer only JSON.")
    (work/"DESIGN.md").write_text(CASES[case][1])
    if variant == "control":
        shutil.copyfile(ARCHIVE/"planner.md", planner)
        for ref in set(REFS.values()):
            archived = ARCHIVE / Path(ref).name
            if archived.exists():
                shutil.copyfile(archived, work/ref)
            else:
                (work/ref).unlink()
    before = snapshot(work)
    common = {k:v for k,v in before.items() if k != PLANNER and k not in REFS.values()}
    return before, hashlib.sha256(json.dumps(common, sort_keys=True).encode()).hexdigest()


def grade(case, work, before, events, cli, evidence, follow):
    try:
        ok = json.dumps(answer(events), sort_keys=True) == json.dumps(CASES[case][2], sort_keys=True)
    except ValueError:
        ok = False
    return [check("unchanged project", snapshot(work) == before), check("release decision", ok)]
