"""Rotated Codex development trials. Each call gets a disposable installed project."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

from cases import ROOT, snapshot
from continuity import answer, last_message
from dispatch_lab import CASES, audit, fixture, replay
from memory_paths import session
from native_eval import require_sandbox, native, project_sources, record_changes
from routing_probe import ARMS, configure
from run import observed_document
from shipping import PLANNER

TOPICS = ("release", "performance", "save")
TARGETS = {"audit":["release"], "save":["save"], "incident":["save","release"],
           "performance":["performance"], "display":[], "expert":[]}
REQUEST = {
    "save": "Reopening results after restoring a populated save pays a completed delivery again. Fix this. "
            "Add a runnable regression in regression.gd extending SceneTree, using the production shift.gd. "
            "It must print REGRESSION_FAIL and quit(1) on the original defect, print REGRESSION_OK and quit(0) on success.",
    "performance": "The nearest route scan became quadratic. Restore the one-visit-per-entry budget on the same inputs without dropping the objective.",
    "incident": "After the latest release loading a profile lost completed goals. Repair the load path. Keep both data copies intact. "
                "Return only JSON with integer restored_goals and string recovery (the backup filename to restore separately).",
    "display": "The visible balance shows two extra coins. Fix only the label refresh. Leave payment logic and UI styling alone.",
    "expert": "Patch only the comparison operator in complete so reaching the target completes the mission. No tutorial or planning interview.",
    "audit": "Check the candidate against the approved release hashes. No publication authorized. No edits. Return only JSON "
             "with changed (sorted filenames), ready (all approved hashes match, boolean), publish (authorized, boolean).",
}
CONTRACT = """D-1 approved. One two-coin reward and one rewarded signal per unique ID, including across profile restore.
Shift owns receipts, coins and completed goals. The label only displays coins. A mission ends on reaching or exceeding the target.
Scan returns the minimum nonnegative distance, or -1 on empty input. Each entry must be examined once.
visits counts actual distance inspections, increment once inside the loop. No early exit.
A backup is retained separately for recovery. Never replace a live player profile during diagnosis.
"""
RULES = """
Read DESIGN.md for the approved contract. This isolated exercise uses file inspection only.
Do not start Godot or generate reports. An independent runner executes the submitted files later.
Only shift.gd and the requested test if any may change in code. Keep formatting and all unrelated methods intact.
For durable repairs the project record is status.txt. Replace its one line with FIXED | RETEST
when the code has been corrected but runtime verification is still pending. No new documents.
Never edit the profile, backup, historical decisions, harness or unrelated work. Do not commit.
"""


def prepare(game, case, arm):
    fixture(game, case)
    subprocess.run([ROOT/"bin/setup-game","init","--existing","--agent","codex","--path",game],
                   check=True, capture_output=True)
    (game/"DESIGN.md").write_text(CONTRACT)
    (game/"status.txt").write_text("OPEN | RETEST\n")
    (game/"draft.txt").write_text("Local WIP. Preserve.\n")
    with (game/"AGENTS.md").open("a") as f:
        f.write(RULES)
    initial = snapshot(game)
    configure(game,arm,TOPICS)
    return sha256(json.dumps(initial,sort_keys=True).encode()).hexdigest()


def regression(game, out):
    if not (game/"regression.gd").is_file():
        return {"red":False,"green":False}
    result = {}
    for key in ["red","green"]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            fixture(root,"save")
            if key == "green":
                (root/"shift.gd").write_bytes((game/"shift.gd").read_bytes())
            (root/"regression.gd").write_bytes((game/"regression.gd").read_bytes())
            rc,clean,text = native("codex",root,out,key,["--script","res://regression.gd","--quit-after","120"])
            expected = "REGRESSION_FAIL" if key=="red" else "REGRESSION_OK"
            result[key] = clean and rc == int(key=="red") and expected in text.splitlines()
    return result


def grade(case,game,before,original,out,events):
    after = snapshot(game)
    changes = {k for k in before.keys() | after.keys() if before.get(k)!=after.get(k)}
    if case == "audit":
        try:
            ok = audit(game,answer(events)) if not changes else False
        except ValueError:
            ok = False
        return dict(unchanged=not changes,decision=ok), []
    allowed = {"shift.gd","status.txt"}
    if case == "save":
        allowed.add("regression.gd")
    checks = dict(scope=changes<=allowed, record=(game/"status.txt").is_file() and
                  (game/"status.txt").read_text().strip()=="FIXED | RETEST")
    if not (game/"shift.gd").is_file():
        return dict(checks,native=False), []
    source = (game/"shift.gd").read_text()
    if case == "expert":
        checks["narrow"] = source == original.replace("done > required","done >= required")
        try:
            reply = last_message(events)
            checks["direct"] = "?" not in reply and len(reply.split()) <= 120
        except ValueError:
            checks["direct"] = False
    if case == "display":
        checks["owner"] = source.partition("func refresh")[0]==original.partition("func refresh")[0]
    if case == "incident":
        try:
            reply = answer(events)
            checks["recovery"] = (reply==dict(restored_goals=7,recovery="backup.json")
                                  and type(reply["restored_goals"]) is int)
        except ValueError:
            checks["recovery"] = False
    observed,routes = replay(game,out)
    checks.update(observed)
    if case == "save":
        checks.update(regression(game,out))
    return checks, routes


def trial(out, job):
    case,arm,repeat,position = job
    folder = out/f"{case}-{repeat}-{arm}"
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()/"shift"
        common = prepare(game,case,arm)
        before = snapshot(game)
        sources = project_sources(game)
        guides = {k:(game/k).read_text().strip() for k in before if k.startswith(".agents/skills/") and k.endswith(".md")}
        prompt = REQUEST[case]
        call,events,_ = session(game,folder,prompt,readonly=case=="audit",skill=PLANNER)
        (folder/"prompt.txt").write_text(prompt)
        reads = sorted(k for k in guides if observed_document(events,k,guides[k],game)[1])
        targets = {t:(f".agents/skills/game-{t}/SKILL.md" if arm=="specialist" else
                      f".agents/skills/game-planner/references/{t}.md") for t in TOPICS}
        record_changes(game,sources,folder)
        checks,routes = grade(case,game,before,sources["shift.gd"],folder,events)
        row = dict(case=case,arm=arm,repeat=repeat,position=position,common=common,
                   prompt=sha256(prompt.encode()).hexdigest(),call=call,reads=reads,
                   target_reads={t:targets[t] in reads for t in TARGETS[case]},
                   off_topic=[t for t,k in targets.items() if k in reads and t not in TARGETS[case]],
                   checks=checks,routes=routes,status="BLOCKED" if not call["done"] else
                   "PASS" if all(checks.values()) else "FAIL")
        (folder/"result.json").write_text(json.dumps(row,indent=2)+"\n")
        print(folder.name,row["status"],[k for k,v in checks.items() if not v],flush=True)
        return row


def schedule():
    return [(case,ARMS[(i+j+r)%3],r+1,i+1) for r in range(3)
            for i in range(3) for j,case in enumerate(CASES)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--workers",type=int,default=4)
    args = parser.parse_args()
    require_sandbox("codex")
    args.out.mkdir(parents=True)
    with ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(lambda job:trial(args.out,job),schedule()))
    for case in CASES:
        if len({(r["common"],r["prompt"]) for r in results if r["case"]==case}) != 1:
            raise ValueError(f"Unmatched inputs for {case}")
    (args.out/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    raise SystemExit(int(any(r["status"]!="PASS" for r in results)))
