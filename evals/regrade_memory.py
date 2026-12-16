"""Recheck retained Depot records without changing previous outcomes or calling Codex."""
import argparse
from collections import Counter
import json
from pathlib import Path

from cases import ROOT, digest
from zilda_sequence import record_checks


def regrade(source, baseline):
    data = json.loads(baseline.read_text())
    counts = Counter()
    changes = []
    remaining = []
    for name, rows in data.items():
        for row in rows:
            n = row["stage"]
            path = source/name/str(n)/"records.txt"
            original = row["final"]
            new = record_checks(path.read_text(), n)
            delta = {key: [original[key], value] for key, value in new.items() if original[key] != value}
            if delta:
                changes.append(dict(sequence=name, stage=n, changes=delta, sha256=digest(path)))
            combined = {**original, **new}
            status = row["status"] if row["status"] == "BLOCKED" else "PASS" if all(combined.values()) else "FAIL"
            counts[status] += 1
            if status != "PASS":
                remaining.append(dict(sequence=name, stage=n, status=status,
                                      failed=[key for key, passed in combined.items() if not passed]))
    return dict(baseline_sha256=digest(baseline), totals=counts, changes=changes, remaining=remaining)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--baseline", type=Path, default=ROOT/"evals/evidence/0.10-longitudinal.json")
    args = parser.parse_args()
    print(json.dumps(regrade(args.source, args.baseline), indent=2))
