"""Audit frozen radio repairs, temporary regressions and observable guidance reads."""
import argparse
import json
from pathlib import Path
import tempfile

from access_lab import GOOD, observe as replay
from access_trial import TASKS, TOPICS, RECORD, prepare, recovery, read
from cases import digest
from continuity import answer
from shop_report import metrics, summarize, trace_reads
from shop_trial import schedule, ARMS, SIZES
from writing_trial import correct

TARGETS = {"plan":("asset-development","presentation"),
           "create":("asset-development","inspection","docs"),
           "return":("docs","asset-development")}


def audit(folder,repeat):
    created = folder/"create"
    cues = read(created/"cues.json")
    checks = replay(cues,created,render=True)
    checks["record"] = read(created/"handoff.json")==RECORD
    checks["definition"] = cues==GOOD
    current = read(folder/"cues.json")
    record = read(folder/"handoff.json")
    returned = folder/"return"
    try:
        reply = answer(returned/"events.jsonl")
    except ValueError:
        reply = {}
    fault = [{},{"keyboard":False},{"empty":""}][repeat-1]
    actual = dict(frozen=correct(reply,recovery(current,record)),
                  condition=current==dict(GOOD,**fault) and record==RECORD)
    runtime = replay(current,returned,render=True)
    if repeat==1:
        actual["runtime"] = all(runtime.values())
    elif repeat==2:
        actual["runtime"] = (runtime.get("muted_mouse_only") is True
                             and runtime.get("visible_focus") is False
                             and all(runtime.get(mode+"_"+key) is False
                                     for mode in ("open","muted") for key in ("keyboard","focus")))
    else:
        expected = {"open_empty","muted_empty","distinct","muted_mouse_only"}
        actual["runtime"] = {k for k,v in runtime.items() if not v}==expected
    return checks,actual,runtime


def observe(folder,game,original,row):
    guides = {k:f".agents/skills/game-{k}/SKILL.md" for k in ("asset-development","docs",*TOPICS)}
    guides["inspection"] = ".agents/skills/game-asset-development/references/godot-inspection.md"
    if row["arm"]!="specialist":
        for name in TOPICS:
            guides[name]=f".agents/skills/game-planner/references/{name}.md"
    stages = {}
    files = original.copy()
    creation,returned,runtime = audit(folder,row["repeat"])
    for stage,prompt in TASKS.items():
        local = folder/stage
        if (local/"prompt.txt").read_text()!=prompt:
            raise ValueError("Prompt changed")
        if stage=="return":
            for name in ("studio/handoff.json","cues.json"):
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
            checks["replay"] = all(creation.values())
        if stage=="return":
            checks.update(returned)
        if stage!="plan":
            obs["rendered"] = creation if stage=="create" else runtime
            capture = local/"states.png"
            obs["capture"] = digest(capture) if capture.is_file() else None
        status = packet["status"]
        if status=="PASS" and not all(checks.values()):
            status = "FAIL"
        stages[stage] = dict(obs,status=status,failed=[k for k,v in checks.items() if not v],
                             metrics=metrics(call,obs) if call["usage"] else None)
    return dict(size=row["size"],arm=row["arm"],repeat=row["repeat"],stages=stages,
                success=all(v["status"]=="PASS" for v in stages.values()))


def review(directory):
    raw = json.loads((directory/"results.json").read_text())
    if not raw or [(r["size"],r["arm"],r["repeat"],r["position"]) for r in raw]!=schedule(max(r["repeat"] for r in raw)):
        raise ValueError("Incomplete or reordered study")
    rows = []
    for size in SIZES:
        for arm in ARMS:
            with tempfile.TemporaryDirectory() as tmp:
                game = Path(tmp)/"radio"
                common = prepare(game,size,arm)
                paths = [*game.glob(".agents/skills/**/*.md"), *game.glob("studio/**/*.md"),
                         *game.glob("*.tscn"),game/"radio.gd",game/"studio/handoff.json",game/"cues.json",
                         game/"project.godot",game/"README.md"]
                files = {f.relative_to(game).as_posix():f.read_text() for f in paths if f.is_file()}
                for row in raw:
                    if row["size"]!=size or row["arm"]!=arm:
                        continue
                    if common!=row["common"]:
                        raise ValueError("Different baseline")
                    folder = directory/f"{size}-{arm}-{row['repeat']}"
                    rows.append(observe(folder,game,files,row))
    return dict(arms={a:summarize([r for r in rows if r["arm"]==a],TARGETS) for a in ARMS},
                sizes={n:summarize([r for r in rows if r["size"]==n],TARGETS) for n in SIZES},
                records=rows)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    result = review(parser.parse_args().directory)
    print(json.dumps(result,indent=2))
    raise SystemExit(int(any(not row["success"] for row in result["records"])))
