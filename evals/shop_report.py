"""Review retained Codex shop traces. Measure only observable reads."""
import argparse
import json
from pathlib import Path
from statistics import median
import tempfile

from cases import digest
from continuity import answer
from shop_trial import handoff_matches
from run import observed_document
from shop_trial import ARMS, SIZES, TASKS, TOPICS, prepare, schedule

TARGETS = {"plan":["planner","economy"],"repair":["docs","asset-development","save"],
           "return":["docs","save","release"]}


def full_text(text, outputs):
    return bool(text.strip()) and any(text.strip() in output for output in outputs)


def trace_reads(events,game,files,guides,targets):
    log = [json.loads(line) for line in events.read_text().splitlines()]
    outputs = [e["item"].get("aggregated_output","") for e in log if e["type"]=="item.completed"
               and e["item"]["type"]=="command_execution"]
    if not any(e["type"]=="turn.completed" for e in log):
        raise ValueError("Missing complete trace")
    read = set()
    for path,text in files.items():
        if not full_text(text,outputs):
            continue
        if path.startswith(".agents/skills/") and not observed_document(events,path,text.strip(),game)[1]:
            continue
        read.add(path)
    topics = {name:guides[name] in read for name in targets}
    archive = sorted(p for p in read if p.startswith("studio/archive/"))
    return dict(targets=topics,files=sorted(read-set(archive)),archive_files=len(archive),
                unique_bytes=sum(len(files[k].encode()) for k in read),commands=len(outputs)),outputs


def measure(events,game,files,arm,stage):
    guides = {name:f".agents/skills/game-{name}/SKILL.md"
              for name in ("planner","asset-development","docs",*TOPICS)}
    if arm!="specialist":
        for name in TOPICS:
            guides[name]=f".agents/skills/game-planner/references/{name}.md"
    obs,outputs = trace_reads(events,game,files,guides,TARGETS[stage])
    # Manifest text includes the expected hashes of unchanged files. Exclude it.
    manifest = files["approved.json"].strip()
    measured = "\n".join(output.replace(manifest,"") for output in outputs)
    digest_output = all(digest(game/k) in measured for k in ("reader.gd","loader.js","recovery.json"))
    return dict(obs,digest_output=digest_output)


def metrics(call,observation):
    usage = call["usage"]
    return dict(seconds=call["seconds"],commands=observation["commands"],unique_bytes=observation["unique_bytes"],
                shell_bytes=call["shell_bytes"],input_tokens=usage["input_tokens"],
                cached=usage["cached_input_tokens"],uncached=usage["input_tokens"]-usage["cached_input_tokens"],
                output_tokens=usage["output_tokens"],turns=1)


def distribution(samples):
    if not samples:
        return {}
    values = {k:[sample[k] for sample in samples] for k in samples[0]}
    return {k:[round(f(v),2) for f in (min,median,max)] for k,v in values.items()}


def summarize(rows,targets=TARGETS):
    successful = [r for r in rows if r["success"]]
    result = dict(total=len(rows),passed=len(successful),complete_metrics=0)
    totals = []
    for r in successful:
        measures = [s["metrics"] for s in r["stages"].values()]
        if all(measures):
            totals.append({k:sum(m[k] for m in measures) for k in measures[0]})
    result["complete_metrics"] = len(totals)
    result["journey"] = distribution(totals)
    for stage in targets:
        turns = [r["stages"][stage] for r in rows]
        result[stage] = dict(passed=sum(t["status"]=="PASS" for t in turns),
                             targets={k:sum(t["targets"][k] for t in turns) for k in targets[stage]},
                             all_targets=sum(all(t["targets"].values()) for t in turns),
                             measures=distribution([t["metrics"] for t in turns if t["status"]=="PASS" and t["metrics"]]))
    return result


def review(directory):
    raw = json.loads((directory/"results.json").read_text())
    if not raw or [(r["size"],r["arm"],r["repeat"],r["position"]) for r in raw]!=schedule(max(r["repeat"] for r in raw)):
        raise ValueError("Incomplete or reordered study")
    rows = []
    for size in SIZES:
        for arm in ARMS:
            with tempfile.TemporaryDirectory() as tmp:
                game = Path(tmp)/"lantern"
                base = prepare(game,size,arm)
                paths = [*game.glob(".agents/skills/**/*.md"), *game.glob("studio/**/*.md")]
                paths += [game/name for name in ("shop.gd","shop.tscn","status.txt","live.json",
                          "recovery.json","approved.json","reader.gd","loader.js","draft.txt","README.md")]
                original = {f.relative_to(game).as_posix():f.read_text() for f in paths if f.is_file()}
                for row in raw:
                    if row["size"]!=size or row["arm"]!=arm:
                        continue
                    if base!=row["common"]:
                        raise ValueError("Different baseline")
                    folder = directory/f"{size}-{arm}-{row['repeat']}"
                    observed = {}
                    for stage,prompt in TASKS.items():
                        packet = row["stages"][stage]
                        if (folder/stage/"prompt.txt").read_text()!=prompt:
                            raise ValueError("Prompt changed")
                        files = original.copy()
                        if stage=="return":
                            for name in ("shop.gd","status.txt"):
                                files[name] = (folder/name).read_text() if (folder/name).is_file() else ""
                        obs = measure(folder/stage/"events.jsonl",game,files,arm,stage)
                        call = packet["call"]
                        status = packet["status"]
                        if stage=="return" and status!="BLOCKED":
                            # The frozen handoff was captured immediately after the writer.
                            record = folder/"status.txt"
                            try:
                                reply = answer(folder/stage/"events.jsonl")
                            except ValueError:
                                reply = {}
                            matches = record.is_file() and handoff_matches(reply,digest(record))
                            checks = dict(packet["checks"],status=matches)
                            status = "PASS" if all(checks.values()) else "FAIL"
                            obs["handoff_matches"] = matches
                        observed[stage] = dict(obs,status=status,original=packet["status"],
                                               metrics=metrics(call,obs) if call["usage"] else None)
                    rows.append(dict(size=size,arm=arm,repeat=row["repeat"],stages=observed,
                                     success=all(v["status"]=="PASS" for v in observed.values())))
    groups = {a:summarize([r for r in rows if r["arm"]==a]) for a in ARMS}
    by_size = {n:summarize([r for r in rows if r["size"]==n]) for n in SIZES}
    return dict(arms=groups,sizes=by_size,records=rows)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    print(json.dumps(review(parser.parse_args().directory),indent=2))
