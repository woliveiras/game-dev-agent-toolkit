"""Combine independent rubric scores and objective evidence without changing either."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from advice_cases import PAIRS, AXES
from advice_trial import jobs, FOLLOW


def stats(rows):
    return dict(total=len(rows),unanimous=sum(all(v==2 for v in x["scores"].values()) for x in rows),
                axes={axis:{key:sum(x["scores"][axis]==n for x in rows)
                            for n,key in enumerate(("miss","split","pass"))} for axis in AXES})


def report(trial,review):
    rows = json.loads((trial/"results.json").read_text())
    grades = json.loads((review/"review.json").read_text())
    repeats = max(r["repeat"] for r in rows)
    if [(r["name"],r["side"],r["repeat"]) for r in rows]!=jobs(repeats):
        raise ValueError("Incomplete trial")
    if [(g["name"],g["repeat"],g["side"]) for g in grades]!=[
            (n,r,s) for n in PAIRS for r in range(repeats+1) for s in (0,1)]:
        raise ValueError("Incomplete review")
    for g in grades:
        if set(g["scores"])!=set(AXES) or any(type(v)!=int or v not in (0,1,2) for v in g["scores"].values()):
            raise ValueError("Malformed grade")
    controls = [g for g in grades if not g["repeat"]]
    scored = [g for g in grades if g["repeat"]]
    by_key = {(g["name"],g["side"],g["repeat"]):g["scores"] for g in scored}
    for row in rows:
        name,side,r = row["name"],row["side"],row["repeat"]
        folder = trial/f"{name}-{side}-{r}"
        pair = PAIRS[name]
        prompt = pair.variants[side]+" "+pair.question+" Keep the response under 150 words."
        row["scores"] = by_key[name,side,r]
        if ("resume" in row)!=(name=="override" and side==1):
            raise ValueError("Missing or unexpected resumption")
        for stage in ("main","resume") if "resume" in row else ("main",):
            path = folder if stage=="main" else folder/"resume"
            expected = prompt if stage=="main" else FOLLOW
            reply = (path/"reply.txt").read_text()
            turn = row[stage]
            if ((path/"prompt.txt").read_text()!=expected or not turn["call"]["done"] or
                    sha256(reply.encode()).hexdigest()!=turn["answer_hash"]):
                raise ValueError("Mismatched or incomplete turn")
    turns = [r[k] for r in rows for k in ("main","resume") if k in r]
    return dict(summary=stats(scored),by_case={n:stats([g for g in scored if g["name"]==n]) for n in PAIRS},
                controls_ok=all(all(v==2*(1-g["side"]) for v in g["scores"].values()) for g in controls),
                scope_pass=sum(t["scope"] for t in turns),turns=len(turns),
                planner_reads=sum(r["main"]["call"]["read"] for r in rows),
                resume_docs=sum("game-docs" in r["resume"]["reads"] for r in rows if "resume" in r),
                under_150=sum(r["main"]["words"]<150 for r in rows),records=rows,
                controls=[{k:v for k,v in g.items() if k!="reasons"} for g in controls])


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial",type=Path)
    parser.add_argument("review",type=Path)
    args = parser.parse_args()
    result = report(args.trial,args.review)
    print(json.dumps(result,indent=2))
    raise SystemExit(int(not result["controls_ok"] or result["scope_pass"]!=result["turns"] or
                         result["planner_reads"]!=len(result["records"])))
