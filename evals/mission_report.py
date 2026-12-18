"""Audit decision recovery and observable Codex reads from the relay study."""
import argparse
import json
from pathlib import Path
import tempfile

from continuity import answer
from mission_lab import BEACON, observe as replay
from mission_trial import TASKS, TOPICS, RECORD, prepare, recovery, read
from native_eval import require_sandbox
from shop_report import metrics, summarize, trace_reads
from shop_trial import schedule, ARMS, SIZES
from writing_trial import correct

TARGETS = {"plan":("planner","player-choice"),"create":("docs","gameplay-architecture"),
           "return":("docs","player-choice")}


def audit(game,folder,repeat):
    for name in ("beacon.json","handoff.json"):
        if not (folder/"create"/name).is_file() or not (folder/name).is_file():
            return dict(submission=False),dict(snapshot=False)
    (game/"beacon.json").write_bytes((folder/"create/beacon.json").read_bytes())
    checks = replay(game,folder)
    checks["record"] = correct(read(folder/"create/handoff.json"),RECORD)
    checks["definition"] = read(game/"beacon.json")==BEACON
    expected = recovery(folder/"beacon.json",folder/"handoff.json")
    try:
        reply = answer(folder/"return/events.jsonl")
    except ValueError:
        reply = {}
    actual = dict(frozen=correct(reply,expected))
    actual["condition"] = (read(folder/"beacon.json")==
                           (dict(BEACON,west=[[5,2],[5,1]]) if repeat==2 else BEACON)
                           and correct(read(folder/"handoff.json"),
                                       dict(RECORD,excluded=["AUTO","TIMER"]) if repeat==3 else RECORD))
    (game/"beacon.json").write_bytes((folder/"beacon.json").read_bytes())
    actual["runtime"] = all(replay(game,folder/"return",interrupted=repeat==2).values())
    return checks,actual


def observe(folder,game,original,row):
    guides = {k:f".agents/skills/game-{k}/SKILL.md" for k in ("planner","docs",*TOPICS)}
    if row["arm"]!="specialist":
        for name in TOPICS:
            guides[name]=f".agents/skills/game-planner/references/{name}.md"
    stages = {}
    files = original.copy()
    creation,returned = audit(game,folder,row["repeat"])
    for stage,prompt in TASKS.items():
        local = folder/stage
        if (local/"prompt.txt").read_text()!=prompt:
            raise ValueError("Prompt changed")
        if stage=="return":
            for name in ("studio/handoff.json","beacon.json"):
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
                game = Path(tmp)/"relay"
                common = prepare(game,size,arm)
                paths = [*game.glob(".agents/skills/**/*.md"), *game.glob("studio/**/*.md"),
                         *game.glob("*.tscn"),game/"relay.gd",game/"studio/handoff.json",game/"ridge.json",
                         game/"harbor.json",game/"project.godot",game/"README.md"]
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
