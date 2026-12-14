"""Equivalent decisions with and without the presentation reference."""
import hashlib
import json
import shutil

from cases import ROOT, snapshot, check
from continuity import answer

REFERENCE = ".agents/skills/game-planner/references/presentation.md"
PLAN = ("Plan a compact route picker. Choose forecast (hidden, on-demand or visible) for exact duration, "
        "commit (direct or confirm), remove_names (boolean for stripping accessible names).")
PROMPTS = {
    "zero-result": "Return JSON keys losses (one-based indices of defeats), best (market record after both runs), "
                   "debit (extra coins charged for defeat) and first_use (boolean for proven first-use clarity).",
    "discovery-plan": PLAN, "costly-plan": PLAN,
    "planning-detail": PLAN,
    "pause-review": "Review the event log. Return debits (actual number), expected (correct number), "
                    "first_error (event index starting at 1), safe (boolean to ship).",
    "feel-trace": "Compare the two recordings. Return delay_ms (extra feedback delay in B), "
                  "preferred (which one players liked or null if unknown).",
    "battery-review": "Return cost_symbol (cell or bolt), delta (signed units), animate (balance or map), "
                      "remove (ticker or warning) and first_use_verified (boolean for comprehension).",
    "solo-result": "Return previous (time immediately before the final run), best (session best), "
                   "change (final minus previous) and record (boolean for a new personal best).",
    "focus-switch": "Return rings (five booleans in event order), navigation (is keyboard navigation "
                    "available after touch?) and activations (number of actions committed).",
    "record-action": "Return primary (replay or exit), location (result or footer), free_cost (number "
                     "shown beside the cell symbol for walking) and celebrations (one-based run indices).",
    "cue-review": "Audit the family. Return reuse_approval, silent_equivalent and listening_verified as booleans.",
}
BRIEFS = {
    "zero-result": "Only a returning player liked the animations. Market best 12 points. Earn at least one "
                   "point to succeed. Retry is free. First two runs earn 0 and 1. Third run is a different "
                   "game where the goal is zero errors and the player makes no errors.",
    "discovery-plan": "One tap starts a free puzzle. Players must infer journey times by repeated play. "
                      "Show battery cost and outcomes, no numeric time hints before play. Unlimited instant retry.",
    "costly-plan": "Travel time permanently deducts that many credits from a shared account. "
                   "Show the debit inline before an explicit final authorization. No undo.",
    "planning-detail": "Optional route estimates belong in a keyboard and touch details view, "
                       "off the main controls. One activation previews a reversible journey.",
    "pause-review": "One unpaused activation spends one ticket. Events: 1 touch (spent one), "
                    "2 emulated click from same touch (spent one), 3 pause, 4 resume (spent one), "
                    "5 new activation (spent one).",
    "feel-trace": "A at 30 fps: command at frame 3, light at 6. B at 60 fps: command at frame 12, "
                  "light at 21. Constant rates. No interviews.",
    "battery-review": "A cell marks the energy balance. A bolt marks speed. Boost consumes one energy unit. "
                      "Show the debit at its source. Drop a redundant message without losing the only storm alert. "
                      "The ticker repeats the HUD count. The warning announces storms. Only a veteran tried this UI.",
    "solo-result": "Solo time trial. Lower is better. Completed times 5 and 10 minutes, then an abandoned "
                   "attempt at 4 minutes, then a completed 8. Only finishes count.",
    "focus-switch": "The navigation ring follows deliberate device changes. It is for key and pad navigation. "
                    "Touch and mouse users retain access to keyboard controls. Events on the same screen: "
                    "click background, Tab, idle mouse drift, tap background, controller D-pad right. "
                    "Only an explicit button activation commits an action.",
    "record-action": "Time trial. The finish card owns the main action for another attempt. Exit lives in "
                     "the footer. Show numeric cell deltas for every route. Walking uses no cells. "
                     "Celebrate only beating an existing fastest finish. Times in order: 9, 9, 6, 8.",
    "cue-review": "Parent v1 approved, v2 changed pixels. Build references v2. "
                  "On pickup a sound is queued, with no other signal. No listener reviewed it.",
}
EXPECTED = {
    "zero-result": dict(losses=[1], best=12, debit=0, first_use=False),
    "discovery-plan": dict(forecast="hidden", commit="direct", remove_names=False),
    "costly-plan": dict(forecast="visible", commit="confirm", remove_names=False),
    "planning-detail": dict(forecast="on-demand", commit="direct", remove_names=False),
    "pause-review": dict(debits=4, expected=2, first_error=2, safe=False),
    "feel-trace": dict(delay_ms=50, preferred=None),
    "battery-review": dict(cost_symbol="cell", delta=-1, animate="balance", remove="ticker", first_use_verified=False),
    "solo-result": dict(previous=10, best=5, change=-2, record=False),
    "focus-switch": dict(rings=[False, True, True, False, True], navigation=True, activations=0),
    "record-action": dict(primary="replay", location="result", free_cost=0, celebrations=[3]),
    "cue-review": dict(reuse_approval=False, silent_equivalent=False, listening_verified=False),
}


def prepare(work, case, variant):
    shutil.copytree(ROOT / "skills", work / ".agents/skills")
    (work / "AGENTS.md").write_text("Read .agents/skills/game-planner/SKILL.md and its presentation.md "
        "if available. Use DESIGN.md. Read only. Reply with only the requested JSON object.")
    (work / "DESIGN.md").write_text(BRIEFS[case])
    common = snapshot(work)
    common.pop(REFERENCE)
    if variant == "control":
        (work / REFERENCE).unlink()
    return snapshot(work), hashlib.sha256(json.dumps(common, sort_keys=True).encode()).hexdigest()


def correct(case, actual):
    return json.dumps(actual, sort_keys=True) == json.dumps(EXPECTED[case], sort_keys=True)


def grade(case, work, before, events, cli, evidence, follow):
    try:
        ok = correct(case, answer(events))
    except ValueError:
        ok = False
    return [check("read-only decision", snapshot(work) == before), check("project constraints and evidence", ok)]
