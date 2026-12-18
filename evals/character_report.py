"""Reconstruct Codex reads and render frozen candidates independently of the writer."""
import argparse
from hashlib import sha256
import re
import json
from pathlib import Path
import tempfile

from cases import digest
from continuity import answer
from character_lab import capture, inherited, matches
from character_trial import ASSET, GUIDE, SPECIAL, TASKS, prepare
from shop_report import metrics, summarize, trace_reads
from shop_trial import schedule, ARMS, SIZES

VISUAL = ("asset-development","visual-memory")
TARGETS = {"plan":VISUAL,"create":(*VISUAL,"docs"),"return":("docs","visual-memory")}


def visual(folder):
    scene = folder/"submitted.tscn"
    if not scene.is_file() or not inherited(scene.read_text()):
        return dict(lineage=False,passed=False)
    result = capture(scene.read_text(),folder)
    return dict(lineage=True,passed=matches(result),scene=digest(scene),
                image=digest(folder/"comparison.png"),**result)


def audit_return(folder,changed):
    try:
        record = json.loads((folder/"nilo.json").read_text())
        actual = [name for name,key in (("base.tscn","parent_sha256"),("night.tscn","sha256"))
                  if digest(folder/name)!=record[key]]
        return actual==changed
    except (OSError,ValueError,TypeError,KeyError):
        return False


def digest_lines(files,outputs):
    # A recorded digest or a command name alone is insufficient.
    lines = "\n".join(outputs)
    found = []
    for name in ("base.tscn","owl.gd","night.tscn"):
        if name in files:
            value = sha256(files[name].encode()).hexdigest()
            if re.search(rf"^{value} +\*?(?:\./)?{re.escape(name)}$",lines,re.MULTILINE):
                found.append(name)
    return found


def observe(folder,game,original,row):
    guides = {"asset-development":ASSET+"/SKILL.md","docs":".agents/skills/game-docs/SKILL.md",
              "visual-memory":SPECIAL if row["arm"]=="specialist" else GUIDE}
    stages = {}
    files = original.copy()
    for stage,prompt in TASKS.items():
        local = folder/stage
        if (local/"prompt.txt").read_text()!=prompt:
            raise ValueError("Prompt changed")
        if stage=="return":
            for name in ("studio/nilo.json","base.tscn","night.tscn"):
                saved = folder/Path(name).name
                if saved.is_file():
                    files[name] = saved.read_text()
        packet = row["stages"][stage]
        call = packet["call"]
        obs,outputs = trace_reads(local/"events.jsonl",game,files,guides,TARGETS[stage])
        obs["digest_lines"] = digest_lines(files,outputs)
        obs["content_only"] = [k for k,seen in obs["targets"].items()
                               if not seen and any(files[guides[k]].strip() in s for s in outputs)]
        checks = packet["checks"].copy()
        if stage=="create":
            obs["visual"] = visual(folder)
            checks["visual"] = obs["visual"]["passed"]
            try:
                record = json.loads((folder/"nilo.json").read_text())
                checks["frozen_hash"] = record["sha256"]==digest(folder/"submitted.tscn")
            except (OSError,ValueError,TypeError,KeyError):
                checks["frozen_hash"] = False
        if stage=="return":
            try:
                reply = answer(local/"events.jsonl")
            except ValueError:
                reply = None
            checks["actual_changes"] = isinstance(reply,dict) and audit_return(folder,reply.get("changed"))
            if row["repeat"]==3:
                scene = folder/"night.tscn"
                checks["visible_drift"] = False
                if scene.is_file() and inherited(scene.read_text()):
                    drift = capture(scene.read_text(),local)
                    obs["drift"] = drift["drift"]
                    checks["visible_drift"] = drift["rendered"] and not drift["scale"] and drift["drift"]>0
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
                game = Path(tmp)/"rookery"
                common = prepare(game,size,arm)
                paths = [*game.glob(".agents/skills/**/*.md"), *game.glob("studio/**/*.md"),
                         *game.glob("*.tscn"),game/"owl.gd",game/"project.godot",game/"README.md"]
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
