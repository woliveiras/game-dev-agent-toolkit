"""Compare complete matched runs using linear percentile interpolation."""
import argparse
import json
import math
from pathlib import Path
import re


def number(value, minimum=0):
    if type(value) not in (int,float) or not math.isfinite(value) or value < minimum:
        raise ValueError("Invalid metric or budget")
    return value


def percentile(values, fraction):
    pos = fraction*(len(values)-1)
    lo = int(pos)
    return round(values[lo] + (pos-lo)*(values[math.ceil(pos)]-values[lo]), 4)


def summarize(rows, policy):
    if len(rows) != policy["runs"]:
        raise ValueError("Incomplete run set")
    reports = []
    first = rows[0]
    for i, row in enumerate(sorted(rows,key=lambda x:x["run"])):
        if (type(row["run"]) is not int or row["run"] != i or row["lost"] is not False
                or not re.fullmatch("[0-9a-f]{64}", row["identity"])
                or any(not row.get(k) or row[k] != first[k] for k in ("scenario","warmup","target","identity"))
                or row.get("hud") != first.get("hud")):
            raise ValueError("Duplicate, interrupted or incompatible run")
        frames = sorted(number(ms,0.000001) for ms in row["frames_ms"])
        memory = [number(n,1) for n in row["memory_bytes"]]
        if len(frames) != policy["samples"] or not memory:
            raise ValueError("Missing frames or memory")
        reports.append(dict(run=i, p50_ms=percentile(frames,.50), p95_ms=percentile(frames,.95),
                            p99_ms=percentile(frames,.99), peak_ms=frames[-1], peak_bytes=max(memory),
                            change_bytes=memory[-1]-memory[0]))
    return reports


def compare(baseline, candidate, policy):
    for k in ("runs","samples"):
        if type(policy[k]) is not int or policy[k]<1:
            raise ValueError("Positive integer samples and runs required")
    for k in ("p95_ms","peak_bytes","noise_ms"):
        number(policy[k])
    a,b = summarize(baseline,policy), summarize(candidate,policy)
    if baseline[0]["target"] != policy["target"] or baseline[0]["identity"] != policy["baseline"] or any(
            baseline[0].get(k) != candidate[0].get(k) for k in ("scenario","warmup","target","hud")):
        raise ValueError("Unmatched baseline, environment or route")
    issues = []
    for old,new in zip(a,b):
        for metric in ("p95_ms","peak_bytes"):
            if new[metric] > policy[metric]:
                issues.append([new["run"],metric])
        if new["p95_ms"] > old["p95_ms"] + policy["noise_ms"]:
            issues.append([new["run"],"regression"])
    return dict(status="FAIL" if issues else "PASS", violations=issues, baseline=a, candidate=b,
                target=baseline[0]["target"], scenario=baseline[0]["scenario"], policy=policy,
                warmup=baseline[0]["warmup"], candidate_sha256=candidate[0]["identity"])


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline","candidate"):
        parser.add_argument("--"+name, nargs="+", required=True, type=Path)
    parser.add_argument("--policy", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = compare(*[[json.loads(p.read_text()) for p in paths] for paths in (args.baseline,args.candidate)],
                         json.loads(args.policy.read_text()))
    except (ValueError,TypeError,KeyError,OSError,AttributeError,OverflowError) as exc:
        print(json.dumps({"status":"BLOCKED","reason":str(exc)}))
        return 2
    print(json.dumps(result,indent=2))
    return int(result["status"]!="PASS")
