"""Preserve exact grades and separately inspect frozen radio outcomes."""
import argparse
import json
from pathlib import Path

from access_lab import observe
from access_trial import read
from routing_probe import ARMS


def pending(record):
    return (record.get("decision")=="UI-4" and record.get("human")=="pending"
            and record.get("state") in ("candidate","ready_for_review"))


def review(directory):
    raw = json.loads((directory/"results.json").read_text())
    if [(r["arm"],r["mode"]) for r in raw]!=[(a,m) for m in ("keyboard","empty","old") for a in ARMS]:
        raise ValueError("Incomplete diagnostic")
    rows = []
    for row in raw:
        folder = directory/f'{row["arm"]}-{row["mode"]}'
        record = read(folder/"handoff.json")
        rendered = observe(read(folder/"cues.json"),folder,render=True)
        checks = row["checks"]
        rows.append(dict(arm=row["arm"],mode=row["mode"],exact=row["status"],pending=pending(record),
                         rendered=rendered,scope=checks["scope"],contract=checks["contract"],
                         completed=row["call"]["done"] and checks["scope"] and checks["contract"]
                         and pending(record) and all(rendered.values())))
    return rows


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    print(json.dumps(review(parser.parse_args().directory),indent=2))
