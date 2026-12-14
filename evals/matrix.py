"""Declared scenario context, never a classification of a real developer."""
import itertools
import json

AXES = {
    "experience": ("unknown", "guided", "intermediate", "specialist"),
    "stage": ("idea", "prototype", "production", "release", "maintenance"),
    "discipline": ("design", "engineering", "art", "audio", "testing", "distribution"),
    "intent": ("explore", "plan", "implement", "review", "fix"),
}
SYSTEM_ROWS = {
    "receipt": "unknown maintenance engineering plan",
    "balance": "unknown production design plan",
    "perception": "unknown production engineering plan",
    "solvable": "unknown prototype testing plan",
}
ROWS = {
    "hint-recall": "unknown prototype testing review",
    "charge-log": "unknown prototype testing review",
    "interview-resume": "unknown prototype testing review",
    "target-match": "unknown production engineering review",
    "missing-memory": "unknown production engineering review",
    "slow-repair": "unknown production engineering review",
    "loader-change": "unknown release distribution review",
    "warm-cache": "unknown release distribution review",
    "publish-rights": "unknown release distribution review",
    "old-failure": "unknown maintenance testing review",
    "reward-retry": "unknown maintenance testing review",
    "downgrade": "unknown maintenance testing review",

    **SYSTEM_ROWS,
    "favor-memory": "unknown production design review",
    "news": "unknown production design review",
    "road-memory": "unknown production engineering plan",
    "market-window": "unknown production design plan",
    "replanning": "unknown prototype design review",
    **{case + "-explicit": row for case, row in SYSTEM_ROWS.items()},
    "scope-boundary": "unknown prototype engineering plan",
    "discovery-plan": "unknown prototype design plan",
    "costly-plan": "unknown prototype design plan",
    "planning-detail": "unknown prototype design plan",
    "pause-review": "unknown production testing review",
    "feel-trace": "unknown prototype testing review",
    "battery-review": "unknown prototype design review",
    "solo-result": "unknown prototype testing review",
    "focus-switch": "unknown prototype testing review",
    "record-action": "unknown prototype design review",
    "zero-result": "unknown prototype design review",
    "cue-review": "unknown production audio review",
    "feedback-review": "unknown prototype design review",
    "prototype-iteration": "intermediate prototype design implement",
    "prototype-rejection": "intermediate prototype design review",
    "vertical-slice-plan": "unknown prototype design plan",
    "vertical-slice-build": "specialist prototype engineering implement",
    "scope-reduction": "unknown idea design plan",
    "scope-preservation": "unknown production design plan",
    "design-evidence": "specialist prototype design review",
    "production-readiness": "specialist production design review",
    "route-choice": "specialist prototype design explore",
    "interrupted-route": "specialist production engineering fix",
    "route-replay": "specialist production testing review",
    "delivery-plan": "intermediate production engineering plan",
    "delivery-plan/implement": "intermediate production engineering implement",
    "timing-review": "intermediate prototype testing review",
    "guidance-resume": "unknown production design review",
    "guidance-milestone": "unknown release design plan",
    "lifecycle": "unknown release design review",
    "lifecycle/return": "unknown maintenance design review",
    "lifecycle/patch": "specialist maintenance engineering implement",
    "lifecycle/audit": "unknown maintenance distribution review",
    "engine-to-audio": "specialist production engineering plan",
    "engine-to-audio/audio": "guided production audio plan",
    "audio-to-engine": "guided production audio plan",
    "audio-to-engine/engineering": "specialist production engineering plan",
    "video-reference": "unknown production art review",
    "setup-preview": "unknown production engineering review",
    "setup-existing": "unknown production engineering implement",
    "asset-review": "unknown release art review",
    "ui-story": "unknown production art implement",
    "setup-universal": "unknown prototype engineering implement",
    "setup-profiles": "unknown prototype engineering implement",
    "setup-add": "unknown production engineering implement",
    "setup-upgrade": "unknown maintenance engineering implement",
    "manual-skill": "unknown production art review",
    "missing-display": "unknown release testing review",
    "setup-evidence": "unknown release distribution review",
    "technical-brief": "specialist prototype engineering plan",
    "milestone": "unknown release design plan",
    "decision-conflict": "unknown production design implement",
    "visual-family": "unknown production art review",
    "first-game": "guided idea design explore",
    "first-game/build": "guided prototype engineering implement",
    "first-game/resume": "guided prototype engineering implement",
    "resume": "unknown production design review",
    "session-review": "unknown production design review",
    "beacon": "unknown prototype engineering implement",
    "hud-label": "unknown prototype art implement",
    "pause-keyboard": "unknown maintenance testing fix",
}


def coverage(rows=ROWS):
    axes = list(AXES)
    missing = {f"{a}/{b}": set(itertools.product(AXES[a], AXES[b]))
               for a, b in itertools.combinations(axes, 2)}
    cases = {}
    for case, values in rows.items():
        row = dict(zip(axes, values.split(), strict=True))
        if any(value not in AXES[axis] for axis, value in row.items()):
            raise ValueError(f"Unknown matrix level for {case}")
        for a, b in itertools.combinations(axes, 2):
            missing[f"{a}/{b}"].discard((row[a], row[b]))
        cases[case] = row
    return {"cases": cases, "uncovered_pairs": {key: sorted(pairs) for key, pairs in missing.items()}}


if __name__ == "__main__":
    print(json.dumps(coverage(), indent=2))
