"""Aggregate retained sequence scores without disclosing game files or CLI transcripts."""
import argparse
from collections import Counter
import json
from pathlib import Path

from zilda_sequence import ARMS, DRAFTS, TASKS



def summarize(data):
    summary = {}
    for arm in ARMS:
        sequences = [rows for name,rows in data.items() if name.endswith("-"+arm)]
        totals = Counter()
        changes = Counter()
        seconds = 0.0
        stages = []
        for rows in sequences:
            counts = Counter()
            for row in rows:
                counts[row["status"]] += 1
                totals[row["status"]] += 1
                final = row.get("final",{})
                expected = {"retry","parents","mission"}
                if row["stage"] >= 2:
                    expected.update(("award","owner"))
                if row["stage"] >= 3:
                    expected.add("family")
                if all(final.get(k) for k in expected):
                    totals["native_and_protected"] += 1
                for key in ("question","recovered"):
                    if final.get(key):
                        totals[key] += 1
                for name,call in row.get("calls",{}).items():
                    totals["calls"] += 1
                    seconds += call["seconds"]
                    if name=="reviewer":
                        totals["reviewer_calls"] += 1
                        totals["reviewer_reads"] += int(call["read"])
                    if call["usage"] is None:
                        totals["missing_usage"] += 1
                    else:
                        for key in ("input_tokens","cached_input_tokens","output_tokens"):
                            totals[key] += call["usage"][key]
                if row["stage"] in DRAFTS and "draft" in row and final:
                    draft=row["draft"]
                    totals["paired"] += 1
                    if draft.keys()!=final.keys():
                        totals["different_observers"] += 1
                    for k in draft.keys() & final.keys():
                        if final[k]!=draft[k]:
                            changes[("fixed " if final[k] else "lost ")+k]+=1
            if len(rows)==len(TASKS) and counts["PASS"]==len(rows):
                totals["full_pass"]+=1
            stages.append(counts["PASS"])
        summary[arm]=dict(totals=totals,changes=changes,seconds=round(seconds,2),passes=stages)
    return summary


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results",type=Path)
    args=parser.parse_args()
    print(json.dumps(summarize(json.loads(args.results.read_text())),indent=2))
