"""Compare two complete release records without contacting a model."""
import argparse
from collections import Counter
import json
from pathlib import Path


SHIPPING_PAIRS = ('hint-recall', 'charge-log', 'interview-resume', 'target-match', 'missing-memory', 'slow-repair', 'loader-change', 'warm-cache', 'publish-rights', 'old-failure', 'reward-retry', 'downgrade')
SYSTEM_TOPICS = ("receipt", "balance", "perception", "solvable")
SYSTEM_PAIRS = ("favor-memory", "news", "road-memory", "market-window", "replanning", *SYSTEM_TOPICS, "scope-boundary", *(case + "-explicit" for case in SYSTEM_TOPICS))
PRESENTATION_PAIRS = ("zero-result", "discovery-plan", "costly-plan", "planning-detail", "pause-review", "feel-trace",
                      "battery-review", "solo-result", "cue-review", "focus-switch", "record-action")
ITERATION_PAIRS = ("prototype-iteration", "prototype-rejection", "vertical-slice-plan", "vertical-slice-build",
                   "scope-reduction", "scope-preservation", "design-evidence", "production-readiness")
ROUTE_PAIRS = ("route-choice", "interrupted-route", "route-replay")


def inventory(report):
    rows = {}
    for row in report["results"]:
        key = row["case"] + ("/" + row["variant"] if row.get("variant") else "")
        if key in rows or row["status"] not in ("PASS", "BLOCKED", "FAIL"):
            raise ValueError(f"duplicate or invalid outcome: {key}")
        if row["status"] == "PASS" and (not row["assertions"] or
                                         any(a["pass"] is not True for a in row["assertions"])):
            raise ValueError(f"unsupported PASS: {key}")
        rows[key] = row
    if not rows:
        raise ValueError("empty evaluation record")
    return rows


def combine(batches):
    """Combine disjoint focused runs. A retry requires explicit selection."""
    if len(batches) == 1:
        return batches[0]
    merged = {"results": [], "pilot_fixture_sha256": {}}
    for batch in batches:
        for key in ("release", "python_observed", "system_observed", "codex_observed",
                    "model", "provider", "skills_sha256", "godot_observed"):
            if key in batch and merged.setdefault(key, batch[key]) != batch[key]:
                raise ValueError(f"inconsistent {key}")
        if "fixture_sha256" in batch:
            case = batch["results"][0]["case"]
            pilot = {
                "pause-keyboard": "pause", "beacon": "beacon", "delivery-plan": "delivery",
                "guidance-resume": "guidance", **dict.fromkeys(ROUTE_PAIRS, "routes"),
                **dict.fromkeys(ITERATION_PAIRS, "iteration"),
                **dict.fromkeys(SYSTEM_PAIRS, "systems"), **dict.fromkeys(SHIPPING_PAIRS, "shipping"),
                **dict.fromkeys(PRESENTATION_PAIRS, "presentation"),
            }[case]
            merged["pilot_fixture_sha256"][pilot] = batch["fixture_sha256"]
        for row in batch["results"]:
            merged["results"].append(dict(row, batch_started_utc=batch.get("started_utc")))
    inventory(merged)
    return merged


def compare(base, current):
    previous, latest = map(inventory, (base, current))
    shared = sorted(previous.keys() & latest.keys())
    issues, changes, durations = {}, {}, {}
    for key in shared:
        old, new = previous[key], latest[key]
        old_checks, new_checks = [Counter(a["assertion"] for a in r["assertions"]) for r in (old, new)]
        lost = list((old_checks - new_checks).elements())
        if lost:
            issues[key] = lost
        if old.get("routing_status") == "PASS" and new.get("routing_status") != "PASS":
            issues.setdefault(key, []).append("lost routing evidence")
        if old["status"] != new["status"]:
            changes[key] = [old["status"], new["status"]]
        if all("duration_seconds" in r for r in (old, new)):
            durations[key] = round(new["duration_seconds"] - old["duration_seconds"], 2)
    for name in ("guidance-resume", "guidance-milestone", "delivery-plan", *ROUTE_PAIRS, *ITERATION_PAIRS, *PRESENTATION_PAIRS, *SYSTEM_PAIRS, *SHIPPING_PAIRS):
        arms = [latest.get(name + "/" + variant) for variant in ("control", "candidate")]
        if any(arms) and (not all(arms) or not arms[0].get("common_sha256") or
                          arms[0]["common_sha256"] != arms[1].get("common_sha256")):
            issues[name] = ["incomplete or unmatched guidance pair"]
        elif name == "delivery-plan" and all(arms) and any(
                arm.get("implementation_sha256") != arm["common_sha256"] for arm in arms):
            issues[name] = ["implementation did not start from the common project"]
    removed = sorted(previous.keys() - latest.keys())
    failed = sorted(k for k, row in latest.items() if row["status"] == "FAIL")
    blocked = sorted(k for k, row in latest.items() if row["status"] == "BLOCKED")
    metadata = ("model", "provider", "godot_observed", "python_observed", "system_observed",
                "codex_observed", "skills_sha256", "pilot_fixture_sha256")
    return {
        "baseline": base.get("release"), "candidate": current.get("release"),
        "shared": len(shared), "added": sorted(latest.keys() - previous.keys()), "removed": removed,
        "status_changes": changes, "coverage_issues": issues, "failed": failed, "blocked": blocked,
        "changed_metadata": [k for k in metadata if base.get(k) != current.get(k)],
        "duration_delta_seconds": durations,
        "status": "FAIL" if removed or issues or failed else "BLOCKED" if blocked else "PASS",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        result = compare(json.loads(args.baseline.read_text()), combine([json.loads(p.read_text()) for p in args.candidate]))
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    raise SystemExit({"PASS": 0, "FAIL": 1, "BLOCKED": 2}[result["status"]])
