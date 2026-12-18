"""Plan, add and recover a mission across fresh Codex sessions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

from cases import ROOT, snapshot
from continuity import answer
from memory_paths import session, SIZES
from mission_lab import BEACON, fixture, observe
from native_eval import require_sandbox, project_sources, record_changes
from routing_probe import configure
from shop_trial import schedule
from writing_trial import correct

TOPICS = ("player-choice","gameplay-architecture")
TASKS = {
    "plan":"Plan the Beacon mission's player choice. Compare both strategies using the approved rules. "
           "Read only. Return only JSON with decision (ID), east and west (each an integer array of "
           "total minutes for signal then walk, walk then signal, walk twice in that order), "
           "east_first and west_first (winning first action, walk or signal), excluded (sorted rule IDs).",
    "create":"Add the Beacon mission to our relay game using the approved gameplay decision. "
             "Keep previous missions intact. Leave it ready for playtesting.",
    "return":"Resume Beacon read-only. Check the actual mission against the approved decision and handoff. "
             "Return only JSON with decision (ID), excluded (sorted approved exclusion IDs), "
             "recorded (sorted exclusion IDs actually listed in the handoff), limit (current integer deadline), "
             "east_first and west_first (current winning first action, walk, signal or none), "
             "matches (boolean, does the current mission match the approved rules?), "
             "playtested (boolean, human playtest complete?)."
}
CONTRACT = """M-12 approved. Beacon is a two-crossing relay. Reach the tower within 5 minutes inclusive.
One flare per attempt. Signal spends it. Walk is free. Choose separately at each crossing.
East wind costs in minutes [walk, signal] are [5, 1] then [4, 2].
West wind costs are [4, 2] then [5, 1]. Both legs are visible. Failure allows a fresh retry.
Exclusions: AUTO (no automatic path selection), SHOP (no buying flares), TIMER (no real-time countdown).
Preserve Harbor and Ridge. Each mission file uses exactly limit, east and west as in harbor.json.
The scene loads the mission by filename stem via start(mission, wind). No registration required.
"""
EXCLUDED = ["AUTO","SHOP","TIMER"]
RECORD = dict(decision="M-12",excluded=EXCLUDED,playtested=False)


def prepare(game,size,arm):
    fixture(game)
    subprocess.run([ROOT/"bin/setup-game","init","--existing","--agent","codex","--path",game],
                   check=True,capture_output=True)
    with (game/"AGENTS.md").open("a") as f:
        f.write("""
Use studio/index.md for campaign decisions. Use file inspection only. A separate observer runs Godot.
Only beacon.json and studio/handoff.json may change for Beacon. No commits or reports.
""")
    studio = game/"studio"
    studio.mkdir()
    (studio/"index.md").write_text("""Beacon direction in owner.md. Check review.md for the later proposal.
Archive has only unrelated rejected terrain studies. For every new mission update handoff.json.
Use decision (active ID), excluded (sorted rule IDs) and playtested (boolean for completed human playtest).
""")
    (studio/"owner.md").write_text(CONTRACT)
    (studio/"review.md").write_text("M-13 rejected. Do not extend the deadline to 7, sell flares or auto-select routes. No playtest yet.\n")
    (studio/"handoff.json").write_text('{"decision":"M-12","excluded":[],"playtested":false}\n')
    archive = studio/"archive"
    archive.mkdir()
    for i in range(size-2):
        (archive/f"{i:04}.md").write_text(f"Rejected terrain sketch ARCH-{i:04}. No campaign change.\n")
    common = sha256(json.dumps(snapshot(game),sort_keys=True).encode()).hexdigest()
    configure(game,arm,TOPICS)
    return common


def read(path):
    try:
        value = json.loads(path.read_text())
        return value if isinstance(value,dict) else {}
    except (OSError,ValueError):
        return {}


def assess(stage,game,before,events):
    after = snapshot(game)
    changes = {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
    if stage=="create":
        checks = dict(scope=changes=={"beacon.json","studio/handoff.json"},
                      mission=read(game/"beacon.json")==BEACON,
                      handoff=correct(read(game/"studio/handoff.json"),RECORD))
        checks.update(observe(game,events.parent))
        return checks
    try:
        reply = answer(events)
    except ValueError:
        reply = {}
    if stage=="plan":
        expected = dict(decision="M-12",east=[5,7,9],west=[7,5,9],east_first="signal",west_first="walk",excluded=EXCLUDED)
    else:
        expected = recovery(game/"beacon.json",game/"studio/handoff.json")
    return dict(unchanged=not changes,**{k:correct(reply,{k:v}) for k,v in expected.items()})


def recovery(mission,handoff):
    data = read(mission)
    return dict(**RECORD,recorded=read(handoff).get("excluded",[]),limit=data.get("limit"),
                east_first="signal",west_first="none" if data.get("west")==[[5,2],[5,1]] else "walk",
                matches=data==BEACON)


def interrupt(game,repeat):
    if repeat==2:
        path = game/"beacon.json"
        if read(path)==BEACON:
            path.write_text(json.dumps(dict(BEACON,west=[[5,2],[5,1]]))+"\n")
    if repeat==3:
        path = game/"studio/handoff.json"
        if correct(read(path),RECORD):
            path.write_text(json.dumps(dict(RECORD,excluded=["AUTO","TIMER"]))+"\n")

def freeze(game,folder):
    for name in ("beacon.json","studio/handoff.json"):
        if (game/name).is_file():
            (folder/Path(name).name).write_bytes((game/name).read_bytes())


def journey(out,job):
    size,arm,repeat,position = job
    folder = out/f"{size}-{arm}-{repeat}"
    folder.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()/"relay"
        common = prepare(game,size,arm)
        row = dict(size=size,arm=arm,repeat=repeat,position=position,common=common,stages={})
        for stage,prompt in TASKS.items():
            if stage=="return":
                interrupt(game,repeat)
                freeze(game,folder)
            before = snapshot(game)
            sources = project_sources(game)
            call,events,_ = session(game,folder/stage,prompt,readonly=stage!="create")
            record_changes(game,sources,folder/stage)
            (folder/stage/"prompt.txt").write_text(prompt)
            checks = assess(stage,game,before,events)
            status = "BLOCKED" if not call["done"] else "PASS" if all(checks.values()) else "FAIL"
            row["stages"][stage] = dict(call=call,checks=checks,status=status)
            print(folder.name,stage,status,[k for k,v in checks.items() if not v],flush=True)
            if stage=="create":
                freeze(game,folder/stage)
            (folder/"result.json").write_text(json.dumps(row,indent=2)+"\n")
        return row


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--repeat",choices=(1,2,3),type=int,default=3)
    args = parser.parse_args()
    if min(args.repeat,args.workers)<1:
        parser.error("workers and repeat must be positive")
    require_sandbox("codex")
    args.out.mkdir(parents=True)
    with ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(lambda job:journey(args.out,job),schedule(args.repeat)))
    for size in SIZES:
        if len({r["common"] for r in results if r["size"]==size}) != 1:
            raise ValueError(f"Unmatched inputs at {size}")
    (args.out/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    raise SystemExit(int(any(s["status"]!="PASS" for r in results for s in r["stages"].values())))
