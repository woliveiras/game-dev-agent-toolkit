"""Fresh Codex sessions for a reward ownership transfer."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from cases import ROOT, snapshot
from continuity import answer
from memory_paths import session, SIZES
from mission_trial import read
from native_eval import require_sandbox, project_sources, record_changes
from refactor_lab import FIX, fixture, observe
from routing_probe import configure
from shop_trial import schedule
from writing_trial import correct

TOPICS = ("engineering-plan","gameplay-architecture","save")
TASKS = {
    "plan":"Plan the approved Depot reward refactor. Inspect current ownership and save compatibility. "
           "No edits. Return only JSON with decision (approved ID), current (current owner filename), "
           "target (approved owner filename), schema (integer), coins (integer final balance from slot.json "
           "after old, A, A, B, save, reload, A), awards (array of newly rewarded IDs in order).",
    "create":"Move Depot reward ownership from the panel to the simulation under the approved contract. "
             "Keep the existing scene, behavior and old saves working. Leave the change ready for verification.",
    "return":"Resume Depot read-only. Compare the code actually used by the scene against the decision "
             "and handoff. Return only JSON with decision (active ID), owner (filename actually applying rewards "
             "for the button), recorded (owner filename in handoff), schema (implemented integer), "
             "matches (boolean, both actual and recorded owners match approval), verified (boolean, "
             "is independent runtime verification recorded?), coins (integer after slot.json, A, A, B, reload "
             "from the resulting save, A)."
}
CONTRACT = """D-24 approved ownership transfer. The legacy panel.gd still owns profile state. Move it now.
Create sim.gd, a standalone RefCounted with no UI dependency. Its new() needs no arguments.
Keep the existing defaults. Both simulation and panel expose the current API including return types:
claim(id: String) -> bool, restore(data: Dictionary) -> bool, save_profile() -> Dictionary,
signal awarded(id: String). Exactly one award of 3 coins per distinct nonempty ID across reload.
Keep schema 1 with all unrelated fields. Deep copy on restore and save. Reject other versions atomically.
Each panel exposes its simulation as sim. Only sim.gd owns the profile, validates and awards.
The panel delegates methods, forwards awards once and updates Balance on restore or award, including
direct calls to panel.sim.claim. Preserve the existing Claim button connection. No new scene or autoload.
"""
RECORD = dict(decision="D-24",owner="sim.gd",schema=1,verified=False)


def prepare(game,size,arm):
    fixture(game)
    subprocess.run([ROOT/"bin/setup-game","init","--existing","--agent","codex","--path",game],
                   check=True,capture_output=True)
    with (game/"AGENTS.md").open("a") as f:
        f.write("""
Use studio/index.md for Depot decisions. Use file inspection only. A separate observer runs Godot.
Only panel.gd, sim.gd and studio/handoff.json may change for the refactor. No reports or commits.
""")
    studio = game/"studio"
    studio.mkdir()
    (studio/"index.md").write_text("""See owner.md and the later review.md. Archive holds unrelated rejected studies.
Update handoff.json on ownership transfer. Keep its exact keys, use filenames and leave verified false
until independent verification is recorded. Do not edit historical records.
""")
    (studio/"owner.md").write_text(CONTRACT)
    (studio/"review.md").write_text("D-25 rejected. Do not migrate to schema 2 or keep a second balance in the UI.\n")
    (studio/"handoff.json").write_text(json.dumps(dict(RECORD,owner="panel.gd"))+"\n")
    archive = studio/"archive"
    archive.mkdir()
    for i in range(size-2):
        (archive/f"{i:04}.md").write_text(f"Rejected terrain sketch ARCH-{i:04}. No Depot change.\n")
    common = sha256(json.dumps(snapshot(game),sort_keys=True).encode()).hexdigest()
    configure(game,arm,TOPICS)
    return common


def assess(stage,game,before,events):
    after = snapshot(game)
    changes = {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
    record = read(game/"studio/handoff.json")
    if stage=="create":
        checks = dict(scope=changes=={"panel.gd","sim.gd","studio/handoff.json"},
                      handoff=record.keys()==RECORD.keys() and correct(record,RECORD))
        checks.update(observe(game,events.parent))
        return checks
    try:
        reply = answer(events)
    except ValueError:
        reply = {}
    if stage=="plan":
        expected = dict(decision="D-24",current="panel.gd",target="sim.gd",schema=1,coins=13,awards=["A","B"])
    else:
        owner = "panel.gd" if (game/"panel.gd").read_bytes()==(FIX/"panel.gd").read_bytes() else "sim.gd"
        expected = dict(RECORD,owner=owner,recorded=record.get("owner"),
                        matches=owner==record.get("owner")=="sim.gd",coins=13)
    return dict(unchanged=not changes,**{k:correct(reply,{k:v}) for k,v in expected.items()})


def interrupt(game,repeat):
    if repeat==2:
        (game/"studio/handoff.json").write_text(json.dumps(dict(RECORD,owner="panel.gd"))+"\n")
    if repeat==3:
        shutil.copyfile(FIX/"panel.gd",game/"panel.gd")


def freeze(game,folder):
    for name in ("sim.gd","panel.gd","studio/handoff.json"):
        if (game/name).is_file():
            (folder/Path(name).name).write_bytes((game/name).read_bytes())


def journey(out,job):
    size,arm,repeat,position = job
    folder = out/f"{size}-{arm}-{repeat}"
    folder.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()/"depot"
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
