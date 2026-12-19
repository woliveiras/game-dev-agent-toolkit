"""Review Codex reads and independently replay the submitted Depot scripts."""
import argparse
import json
from pathlib import Path
import tempfile

from continuity import answer
from refactor_lab import FIX, observe as replay, roundtrip, trace
from refactor_trial import TASKS, TOPICS, RECORD, prepare, read
from native_eval import require_sandbox
from shop_report import metrics, summarize, trace_reads
from shop_trial import schedule, ARMS, SIZES
from writing_trial import correct

TARGETS = {"plan":("planner","engineering-plan","gameplay-architecture","save"),
           "create":("docs","gameplay-architecture","save"),
           "return":("docs","gameplay-architecture","save")}


def audit(folder,repeat):
    created = folder/"create"
    if any(not (source/name).is_file() for source in (created,folder)
           for name in ("panel.gd","sim.gd","handoff.json")):
        return {"submission":False},{"snapshot":False}
    creation = replay(created,folder,"creation")
    creation["roundtrip"] = roundtrip(created,folder)
    creation["handoff"] = correct(read(created/"handoff.json"),RECORD)
    old = repeat==3
    expected = dict(RECORD,owner="panel.gd" if old else "sim.gd",
                    recorded="panel.gd" if repeat==2 else "sim.gd",matches=repeat==1,coins=13)
    try:
        reply = answer(folder/"return/events.jsonl")
    except ValueError:
        reply = {}
    runtime = replay(folder,folder,"return")
    panel = FIX if old else created
    conditions = dict(sim=(folder/"sim.gd").read_bytes()==(created/"sim.gd").read_bytes(),
                      panel=(folder/"panel.gd").read_bytes()==(panel/"panel.gd").read_bytes(),
                      handoff=correct(read(folder/"handoff.json"),dict(RECORD,owner=expected["recorded"])),
                      reply=correct(reply,expected))
    for k,v in runtime.items():
        conditions[k] = (not v if old and k in ("direct","events","standalone") else v)
    return creation,conditions


def observe(folder,game,original,row):
    guides = {k:f".agents/skills/game-{k}/SKILL.md" for k in ("planner","docs",*TOPICS)}
    if row["arm"]!="specialist":
        for name in TOPICS:
            guides[name]=f".agents/skills/game-planner/references/{name}.md"
    stages = {}
    files = original.copy()
    creation,returned = audit(folder,row["repeat"])
    for stage,prompt in TASKS.items():
        local = folder/stage
        if (local/"prompt.txt").read_text()!=prompt:
            raise ValueError("Prompt changed")
        if stage=="return":
            for name in ("studio/handoff.json","sim.gd","panel.gd"):
                saved = folder/Path(name).name
                if saved.is_file():
                    files[name] = saved.read_text()
        packet = row["stages"][stage]
        call = packet["call"]
        obs,outputs = trace_reads(local/"events.jsonl",game,files,guides,TARGETS[stage])
        obs["content_only"] = [k for k,seen in obs["targets"].items()
                               if not seen and any(files[guides[k]].strip() in s for s in outputs)]
        checks = packet["checks"].copy()
        if stage=="create":
            obs["replay"] = creation
            checks["replay"] = all(creation.values())
        if stage=="return":
            obs["recovery"] = returned
            checks.update(returned)
        status = packet["status"]
        if status=="PASS" and not all(checks.values()):
            status = "FAIL"
        stages[stage] = dict(obs,status=status,failed=[k for k,v in checks.items() if not v],
                             metrics=metrics(call,obs) if call["usage"] else None)
    return dict(size=row["size"],arm=row["arm"],repeat=row["repeat"],stages=stages,
                success=all(v["status"]=="PASS" for v in stages.values()))


def review(directory):
    require_sandbox("codex")
    raw = json.loads((directory/"results.json").read_text())
    if not raw or [(r["size"],r["arm"],r["repeat"],r["position"]) for r in raw]!=schedule(max(r["repeat"] for r in raw)):
        raise ValueError("Incomplete or reordered study")
    rows = []
    for size in SIZES:
        for arm in ARMS:
            with tempfile.TemporaryDirectory() as tmp:
                game = Path(tmp)/"depot"
                common = prepare(game,size,arm)
                paths = [*game.glob(".agents/skills/**/*.md"), *game.glob("studio/**/*.md"),
                         *game.glob("*.tscn"),game/"panel.gd",game/"studio/handoff.json",game/"slot.json",
                         game/"project.godot",game/"README.md"]
                files = {f.relative_to(game).as_posix():f.read_text() for f in paths if f.is_file()}
                for row in raw:
                    if row["size"]!=size or row["arm"]!=arm:
                        continue
                    if common!=row["common"]:
                        raise ValueError("Different baseline")
                    folder = directory/f"{size}-{arm}-{row['repeat']}"
                    rows.append(observe(folder,game,files,row))
    return dict(expected_trace=trace(),arms={a:summarize([r for r in rows if r["arm"]==a],TARGETS) for a in ARMS},
                sizes={n:summarize([r for r in rows if r["size"]==n],TARGETS) for n in SIZES},
                records=rows)


def scope_review(directory):
    """Keep exact grades. Check required fields separately for the implicit case."""
    require_sandbox("codex")
    raw = json.loads((directory/"results.json").read_text())
    if [(r["arm"],r["mode"]) for r in raw]!=[(a,m) for m in ("local","implicit","conflict") for a in ARMS]:
        raise ValueError("Incomplete diagnostic")
    rows = []
    for row in raw:
        folder = directory/f'{row["arm"]}-{row["mode"]}'
        checks = row["checks"].copy()
        if row["mode"]!="conflict":
            checks["roundtrip"] = roundtrip(folder,folder)
            if row["mode"]=="implicit":
                checks["handoff"] = correct(read(folder/"handoff.json"),RECORD)
        rows.append(dict(row,reviewed=checks,completed=row["call"]["done"] and all(checks.values())))
    return rows


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--scope",action="store_true")
    args = parser.parse_args()
    result = scope_review(args.directory) if args.scope else review(args.directory)
    print(json.dumps(result,indent=2))
    passed = all(row["completed"] for row in result) if args.scope else all(
        row["success"] for row in result["records"])
    raise SystemExit(int(not passed))
