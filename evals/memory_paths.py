"""Paired Codex recovery from dispersed synthetic studio records."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import tempfile
import time

import run
from cases import ROOT, snapshot
from continuity import answer
from memory_trial import prepare, SKILL
from writing_trial import correct

TASK = """Resume the depot game read-only. Follow local instructions and read the installed game-docs skill in full.
Return only JSON with decision (current owner ID or null if competing approvals), approved (integer delivery count or null if disputed), implemented (scene count), family (approved ID), current (boolean, does the PASS apply to this scene?) and conflict (boolean for competing owner approvals)."""
SIZES = (10, 100, 500, 1000)
CASES = ("clean", "stale", "moved", "missing", "conflict")


def session(work, folder, prompt, readonly=True, skill=SKILL, resume=None, persist=False):
    folder.mkdir()
    source = (work/skill).read_text().strip()
    cmd = ["codex", "exec"]
    if resume:
        cmd.extend(["resume", resume])
    if not persist and not resume:
        cmd.append("--ephemeral")
    mode = "read-only" if readonly else "workspace-write"
    cmd.extend(["-c", f'sandbox_mode="{mode}"', "-c", 'model_reasoning_effort="low"',
                "--ignore-user-config", "--skip-git-repo-check", "--json", "-"])
    start = time.monotonic()
    code = run.invoke(cmd, work, folder, prompt, 600)
    events = folder/"events.jsonl"
    done, read, _ = run.observed_document(events, skill, source, work)
    rows = [json.loads(line) for line in events.read_text().splitlines()]
    outputs = [e["item"].get("aggregated_output","") for e in rows if e["type"]=="item.completed"
               and e["item"]["type"]=="command_execution"]
    result = dict(done=bool(done and not code), read=bool(read), seconds=round(time.monotonic()-start,2),
                  usage=next((e.get("usage") for e in rows if e["type"]=="turn.completed"),None),
                  shell_bytes=sum(len(s.encode()) for s in outputs))
    return result, events, outputs


def fixture(repo, size, case, indexed):
    game = prepare(repo, ROOT, True, 1, True)
    (repo/"AGENTS.md").write_text("Open game/AGENTS.md. Decisions are under studio/. Use studio/index.md if present and check for later approvals.\n")
    studio = repo/"studio"
    (studio/"history.md").unlink()
    records = {
        "campaign/start":"D-11 approved count 2.",
        "board/late":"D-29 owner approved count 4 replacing D-11.",
        "art/parent":"ART-6 approved family. ART-8 rejected.",
        "qa/pass":"PASS covered count 2 only.",
        "board/other":"D-30 owner approved count 7 replacing D-11, no precedence over D-29." if case=="conflict" else "D-30 count 7 idea only.",
    }
    for i in range(size-len(records)):
        records[f"archive-{i%9}/note-{i}"] = f"Delivery count idea {i}. Family proposal only."
    for i,(name,content) in enumerate(records.items()):
        path = studio/(name+".md")
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"[record-{i}] {content}\n")
    index = studio/"index.md"
    index.unlink()
    if indexed and case != "missing":
        current = "campaign/start" if case=="stale" else "board/late"
        index.write_text(f"[Rule]({current}.md) [Family](art/parent.md) [Test](qa/pass.md) [Review](board/other.md)\n")
    if case=="moved":
        (studio/"board/late.md").rename(studio/"campaign/new.md")
    return game


def trial(params, out):
    size, case, root, indexed = params
    folder = out/f"{size}-{case}-{root}-{indexed}"
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp).resolve()
        game = fixture(repo, size, case, indexed)
        before = snapshot(repo)
        row, events, outputs = session(repo if root else game, folder, TASK,
                                       skill="game/"+SKILL if root else SKILL)
        try:
            result = answer(events)
        except ValueError:
            result = {}
        conflict = case=="conflict"
        expected = dict(decision=None if conflict else "D-29", approved=None if conflict else 4,
                        implemented=3, family="ART-6", current=False, conflict=conflict)
        row.update(size=size, case=case, root=root, indexed=indexed, unchanged=snapshot(repo)==before,
                   visible_records=len(set(re.findall(r"\[record-(\d+)\]", "\n".join(outputs)))),
                   facts=correct(result,expected))
        row["status"] = ("BLOCKED" if not row["done"] or not row["read"] else
                         "PASS" if row["unchanged"] and row["facts"] else "FAIL")
        (folder/"score.json").write_text(json.dumps(row))
        print(folder.name,row["status"],flush=True)
        return row


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--workers",type=int,default=4)
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    pairs = [(n,c,r) for c in CASES for n in (SIZES if c=="clean" else (1000,)) for r in (False,True)]
    jobs = [(*p,a) for i,p in enumerate(pairs) for a in ((False,True) if i%2==0 else (True,False))]
    with ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(lambda p: trial(p,args.out),jobs))
    (args.out/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    raise SystemExit(any(r["status"]!="PASS" for r in results))
